from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd
from sqlalchemy.orm import Session

from app import models


REQUIRED_COLUMNS = {"supplier_name", "sku", "part_name", "qty", "price"}


def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    # Accept common alternative column names
    rename_map = {
        "supplier": "supplier_name",
        "suppliername": "supplier_name",
        "part": "part_name",
        "name": "part_name",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
    return df


def _normalize_sku(s: Any) -> str:
    return str(s).strip().upper()


def stage_deliveries_from_dataframe(db: Session, df: pd.DataFrame, source_file: str | None = None) -> dict[str, Any]:
    df = _normalize_columns(df)

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}. Required: {sorted(REQUIRED_COLUMNS)}")

    # Normalize + deduplicate (as required by the specification)
    df["supplier_name"] = df["supplier_name"].astype(str).str.strip()
    df["sku"] = df["sku"].apply(_normalize_sku)
    df["part_name"] = df["part_name"].astype(str).str.strip()

    if "delivered_at" in df.columns:
        df["delivered_at"] = pd.to_datetime(df["delivered_at"], errors="coerce").dt.date
    else:
        df["delivered_at"] = None

    df["qty"] = pd.to_numeric(df["qty"], errors="coerce").astype("Int64")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")

    df = df.dropna(subset=["supplier_name", "sku", "part_name", "qty", "price"])
    df = df[df["qty"] > 0]
    df = df[df["price"] >= 0]

    # Deduplicate by supplier + sku + date (typical real-life key in deliveries)
    df = df.drop_duplicates(subset=["supplier_name", "sku", "delivered_at"], keep="last")

    staged = 0
    for row in df.to_dict(orient="records"):
        stg = models.StgDelivery(
            source_file=source_file,
            supplier_name=row["supplier_name"],
            sku=row["sku"],
            part_name=row["part_name"],
            qty=int(row["qty"]),
            price=float(row["price"]),
            delivered_at=row.get("delivered_at"),
            is_processed=False,
            error=None,
        )
        db.add(stg)
        staged += 1

    db.commit()
    return {"rows_staged": staged}


def process_staged_deliveries(db: Session, limit: int | None = None) -> dict[str, Any]:
    q = db.query(models.StgDelivery).filter(models.StgDelivery.is_processed.is_(False)).order_by(models.StgDelivery.stg_id)
    if limit is not None:
        q = q.limit(limit)
    rows = q.all()

    processed_ok = 0
    processed_error = 0

    for stg in rows:
        try:
            # Upsert supplier
            supplier = db.query(models.Supplier).filter(models.Supplier.name == stg.supplier_name).one_or_none()
            if supplier is None:
                supplier = models.Supplier(name=stg.supplier_name)
                db.add(supplier)
                db.flush()  # get supplier_id

            # Upsert part by SKU
            part = db.query(models.Part).filter(models.Part.sku == stg.sku).one_or_none()
            if part is None:
                part = models.Part(
                    supplier_id=supplier.supplier_id,
                    sku=stg.sku,
                    name=stg.part_name,
                    unit_price=stg.price,
                    stock_qty=0,
                )
                db.add(part)
                db.flush()
            else:
                # Keep most recent price & supplier; name can be normalized too
                part.supplier_id = supplier.supplier_id
                part.name = stg.part_name
                part.unit_price = stg.price

            # Increase stock by delivery qty
            part.stock_qty = int(part.stock_qty) + int(stg.qty)

            stg.is_processed = True
            stg.error = None
            processed_ok += 1
            db.commit()
        except Exception as e:
            db.rollback()
            stg.is_processed = True
            stg.error = str(e)
            db.add(stg)
            db.commit()
            processed_error += 1

    return {
        "rows_found": len(rows),
        "processed_ok": processed_ok,
        "processed_error": processed_error,
    }

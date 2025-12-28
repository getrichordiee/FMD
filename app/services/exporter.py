from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from app import models


def _json_safe(v: Any) -> Any:
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (datetime, )):
        return v.isoformat()
    if hasattr(v, "isoformat"):
        try:
            return v.isoformat()
        except Exception:
            return v
    return v


def _to_dict(obj) -> dict[str, Any]:
    data = {}
    for col in obj.__table__.columns:
        data[col.name] = _json_safe(getattr(obj, col.name))
    return data


def export_all_to_json(db: Session) -> dict[str, Any]:
    tables = {
        "customers": db.query(models.Customer).all(),
        "devices": db.query(models.Device).all(),
        "technicians": db.query(models.Technician).all(),
        "suppliers": db.query(models.Supplier).all(),
        "parts": db.query(models.Part).all(),
        "support_tickets": db.query(models.SupportTicket).all(),
        "repair_orders": db.query(models.RepairOrder).all(),
        "repair_part": db.query(models.RepairPart).all(),
        "stg_deliveries": db.query(models.StgDelivery).all(),
        "stg_warranty": db.query(models.StgWarranty).all(),
    }

    payload = {name: [_to_dict(o) for o in rows] for name, rows in tables.items()}

    meta = {
        "generated_at": datetime.utcnow(),
        "tables": list(tables.keys()),
        "note": "Export for exchange / backup demonstration (JSON).",
    }

    return {"meta": meta, "data": payload}

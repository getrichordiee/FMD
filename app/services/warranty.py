from __future__ import annotations

from typing import Any

import httpx
from sqlalchemy.orm import Session

from app import models


def _fetch_warranty(base_url: str, serial_no: str) -> dict[str, Any]:
    url = f"{base_url.rstrip('/')}/warranty/{serial_no}"
    with httpx.Client(timeout=10.0) as client:
        r = client.get(url)
        r.raise_for_status()
        return r.json()


def sync_warranty_for_all_devices(db: Session, base_url: str) -> dict[str, Any]:
    devices = db.query(models.Device).order_by(models.Device.device_id).all()
    ok = 0
    err = 0

    for d in devices:
        try:
            payload = _fetch_warranty(base_url=base_url, serial_no=d.serial_no)
            stg = models.StgWarranty(
                serial_no=d.serial_no,
                warranty_status=payload.get("warranty_status"),
                expires_at=payload.get("expires_at"),
                raw_json=payload,
                error=None,
            )
            db.add(stg)
            db.commit()
            ok += 1
        except Exception as e:
            db.rollback()
            stg = models.StgWarranty(
                serial_no=d.serial_no,
                warranty_status=None,
                expires_at=None,
                raw_json=None,
                error=str(e),
            )
            db.add(stg)
            db.commit()
            err += 1

    return {"devices_total": len(devices), "synced_ok": ok, "synced_error": err}

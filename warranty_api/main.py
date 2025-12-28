from __future__ import annotations

from datetime import date, timedelta

from fastapi import FastAPI


app = FastAPI(title="Mock Warranty API", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


def _hash_serial(serial_no: str) -> int:
    return sum(ord(ch) for ch in serial_no) % 1000


@app.get("/warranty/{serial_no}")
def get_warranty(serial_no: str):
    h = _hash_serial(serial_no)
    in_warranty = (h % 2 == 0)

    today = date.today()
    if in_warranty:
        expires = today + timedelta(days=365 - (h % 180))
        status = "IN_WARRANTY"
    else:
        expires = today - timedelta(days=30 + (h % 60))
        status = "OUT_OF_WARRANTY"

    return {
        "serial_no": serial_no,
        "warranty_status": status,
        "expires_at": expires.isoformat(),
        "provider": "mock-warranty-api",
    }

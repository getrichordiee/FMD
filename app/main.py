from __future__ import annotations

from datetime import datetime
import io
from typing import Any

import pandas as pd
import httpx
from fastapi import Depends, FastAPI, HTTPException, UploadFile, File
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.core.database import get_db
from app.core.config import settings
from app import models
from app.schemas import (
    CustomerCreate, CustomerRead,
    DeviceCreate, DeviceRead,
    TechnicianCreate, TechnicianRead,
    SupplierCreate, SupplierRead,
    PartCreate, PartRead,
    TicketCreate, TicketRead,
    RepairCreate, RepairRead, RepairStatusUpdate, RepairClose,
    RepairPartCreate, RepairPartRead,
    AvgRepairTimeResponse, StatusDistributionResponse, TopPartsResponse,
    WaitingPartShareResponse, BottlenecksResponse,
    ExportJsonResponse,
)

from app.services.deliveries import stage_deliveries_from_dataframe, process_staged_deliveries
from app.services.warranty import sync_warranty_for_all_devices
from app.services.analytics import (
    get_avg_repair_time,
    get_status_distribution,
    get_top_parts,
    get_waiting_part_share,
    get_bottlenecks_by_status,
)
from app.services.exporter import export_all_to_json
from app.services.rdf_export import export_all_to_turtle


app = FastAPI(
    title="Service Center Repair Electronics",
    version="1.0.0",
    description="PostgreSQL + FastAPI + SQLAlchemy + ETL (CSV) + Warranty API + OWL/RDF export",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


# -----------------------
# Customers
# -----------------------
@app.post("/customers", response_model=CustomerRead)
def create_customer(payload: CustomerCreate, db: Session = Depends(get_db)):
    customer = models.Customer(**payload.model_dump())
    db.add(customer)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(customer)
    return customer


@app.get("/customers", response_model=list[CustomerRead])
def list_customers(db: Session = Depends(get_db)):
    return db.query(models.Customer).order_by(models.Customer.customer_id).all()


@app.get("/customers/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    customer = db.get(models.Customer, customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


# -----------------------
# Devices
# -----------------------
@app.post("/devices", response_model=DeviceRead)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    # Ensure customer exists
    if not db.get(models.Customer, payload.customer_id):
        raise HTTPException(status_code=404, detail="Customer not found")
    device = models.Device(**payload.model_dump())
    db.add(device)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(device)
    return device


@app.get("/devices", response_model=list[DeviceRead])
def list_devices(db: Session = Depends(get_db)):
    return db.query(models.Device).order_by(models.Device.device_id).all()


@app.get("/devices/{device_id}", response_model=DeviceRead)
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = db.get(models.Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


# -----------------------
# Technicians
# -----------------------
@app.post("/technicians", response_model=TechnicianRead)
def create_technician(payload: TechnicianCreate, db: Session = Depends(get_db)):
    tech = models.Technician(**payload.model_dump())
    db.add(tech)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(tech)
    return tech


@app.get("/technicians", response_model=list[TechnicianRead])
def list_technicians(db: Session = Depends(get_db)):
    return db.query(models.Technician).order_by(models.Technician.technician_id).all()


# -----------------------
# Suppliers / Parts
# -----------------------
@app.post("/suppliers", response_model=SupplierRead)
def create_supplier(payload: SupplierCreate, db: Session = Depends(get_db)):
    supplier = models.Supplier(**payload.model_dump())
    db.add(supplier)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(supplier)
    return supplier


@app.get("/suppliers", response_model=list[SupplierRead])
def list_suppliers(db: Session = Depends(get_db)):
    return db.query(models.Supplier).order_by(models.Supplier.supplier_id).all()


@app.post("/parts", response_model=PartRead)
def create_part(payload: PartCreate, db: Session = Depends(get_db)):
    if payload.supplier_id is not None and not db.get(models.Supplier, payload.supplier_id):
        raise HTTPException(status_code=404, detail="Supplier not found")
    part = models.Part(**payload.model_dump())
    db.add(part)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(part)
    return part


@app.get("/parts", response_model=list[PartRead])
def list_parts(db: Session = Depends(get_db)):
    return db.query(models.Part).order_by(models.Part.part_id).all()


# -----------------------
# Support tickets
# -----------------------
@app.post("/tickets", response_model=TicketRead)
def create_ticket(payload: TicketCreate, db: Session = Depends(get_db)):
    if not db.get(models.Device, payload.device_id):
        raise HTTPException(status_code=404, detail="Device not found")
    ticket = models.SupportTicket(**payload.model_dump())
    db.add(ticket)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(ticket)
    return ticket


@app.get("/tickets", response_model=list[TicketRead])
def list_tickets(db: Session = Depends(get_db)):
    return db.query(models.SupportTicket).order_by(models.SupportTicket.ticket_id).all()


# -----------------------
# Repairs
# -----------------------
@app.post("/repairs", response_model=RepairRead)
def create_repair(payload: RepairCreate, db: Session = Depends(get_db)):
    if not db.get(models.Device, payload.device_id):
        raise HTTPException(status_code=404, detail="Device not found")
    if payload.technician_id is not None and not db.get(models.Technician, payload.technician_id):
        raise HTTPException(status_code=404, detail="Technician not found")
    if payload.ticket_id is not None and not db.get(models.SupportTicket, payload.ticket_id):
        raise HTTPException(status_code=404, detail="Ticket not found")

    repair = models.RepairOrder(**payload.model_dump())
    db.add(repair)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(repair)
    return repair


@app.get("/repairs", response_model=list[RepairRead])
def list_repairs(db: Session = Depends(get_db)):
    return db.query(models.RepairOrder).order_by(models.RepairOrder.repair_id).all()


@app.get("/repairs/{repair_id}", response_model=RepairRead)
def get_repair(repair_id: int, db: Session = Depends(get_db)):
    repair = db.get(models.RepairOrder, repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail="Repair not found")
    return repair


@app.patch("/repairs/{repair_id}/status", response_model=RepairRead)
def update_repair_status(repair_id: int, payload: RepairStatusUpdate, db: Session = Depends(get_db)):
    repair = db.get(models.RepairOrder, repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail="Repair not found")
    repair.status = payload.status
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(repair)
    return repair


@app.post("/repairs/{repair_id}/close", response_model=RepairRead)
def close_repair(repair_id: int, payload: RepairClose, db: Session = Depends(get_db)):
    repair = db.get(models.RepairOrder, repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail="Repair not found")

    repair.closed_at = payload.closed_at or datetime.utcnow()
    if payload.labor_cost is not None:
        repair.labor_cost = payload.labor_cost
    repair.status = "DONE"

    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(repair)
    return repair


@app.post("/repairs/{repair_id}/parts", response_model=RepairPartRead)
def writeoff_part(repair_id: int, payload: RepairPartCreate, db: Session = Depends(get_db)):
    repair = db.get(models.RepairOrder, repair_id)
    if not repair:
        raise HTTPException(status_code=404, detail="Repair not found")
    part = db.get(models.Part, payload.part_id)
    if not part:
        raise HTTPException(status_code=404, detail="Part not found")

    price_at_use = payload.price_at_use if payload.price_at_use is not None else float(part.unit_price)

    usage = models.RepairPart(
        repair_id=repair_id,
        part_id=payload.part_id,
        qty=payload.qty,
        price_at_use=price_at_use,
    )
    db.add(usage)
    try:
        db.commit()  # stock is decremented by DB trigger
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    db.refresh(usage)
    return usage


# -----------------------
# Integration: deliveries (CSV) and warranty API
# -----------------------
@app.post("/integration/deliveries/upload")
async def upload_deliveries(file: UploadFile = File(...), db: Session = Depends(get_db)) -> dict[str, Any]:
    raw = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(raw))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"CSV parse error: {e}")

    staged = stage_deliveries_from_dataframe(db=db, df=df, source_file=file.filename)
    processed = process_staged_deliveries(db=db)
    return {"staged": staged, "processed": processed}


@app.post("/integration/warranty/sync")
def sync_warranty(db: Session = Depends(get_db)) -> dict[str, Any]:
    result = sync_warranty_for_all_devices(db=db, base_url=settings.warranty_api_base_url)
    return result


# -----------------------
# Analytics
# -----------------------
@app.get("/analytics/avg-repair-time", response_model=AvgRepairTimeResponse)
def avg_repair_time(db: Session = Depends(get_db)):
    return get_avg_repair_time(db)


@app.get("/analytics/status-distribution", response_model=StatusDistributionResponse)
def status_distribution(db: Session = Depends(get_db)):
    return get_status_distribution(db)


@app.get("/analytics/top-parts", response_model=TopPartsResponse)
def top_parts(limit: int = 10, db: Session = Depends(get_db)):
    return get_top_parts(db, limit=limit)


@app.get("/analytics/waiting-part-share", response_model=WaitingPartShareResponse)
def waiting_part_share(db: Session = Depends(get_db)):
    return get_waiting_part_share(db)


@app.get("/analytics/bottlenecks", response_model=BottlenecksResponse)
def bottlenecks(db: Session = Depends(get_db)):
    return get_bottlenecks_by_status(db)


# -----------------------
# Export
# -----------------------
@app.get("/export/json", response_model=ExportJsonResponse)
def export_json(db: Session = Depends(get_db)):
    return export_all_to_json(db)


@app.get("/export/rdf", response_class=PlainTextResponse)
def export_rdf(db: Session = Depends(get_db)):
    ttl = export_all_to_turtle(db)
    return PlainTextResponse(ttl, media_type="text/turtle")


# Convenience: read enriched view
@app.get("/reports/repairs-enriched")
def list_repairs_enriched(limit: int = 100, db: Session = Depends(get_db)):
    rows = db.execute(text("SELECT * FROM v_repairs_enriched ORDER BY repair_id DESC LIMIT :limit"), {"limit": limit}).mappings().all()
    return {"items": [dict(r) for r in rows]}

from pydantic import BaseModel, ConfigDict
from datetime import datetime, date


class DeliveryStageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    stg_id: int
    loaded_at: datetime
    source_file: str | None
    supplier_name: str
    sku: str
    part_name: str
    qty: int
    price: float
    delivered_at: date | None
    is_processed: bool
    error: str | None


class WarrantyStageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    stg_id: int
    checked_at: datetime
    serial_no: str
    warranty_status: str | None
    expires_at: date | None
    error: str | None

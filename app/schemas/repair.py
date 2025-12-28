from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


class RepairBase(BaseModel):
    device_id: int
    technician_id: int | None = None
    ticket_id: int | None = None
    status: str = "NEW"
    labor_cost: float = Field(default=0, ge=0)


class RepairCreate(RepairBase):
    pass


class RepairStatusUpdate(BaseModel):
    status: str


class RepairClose(BaseModel):
    closed_at: datetime | None = None
    labor_cost: float | None = Field(default=None, ge=0)


class RepairRead(RepairBase):
    model_config = ConfigDict(from_attributes=True)

    repair_id: int
    received_at: datetime
    closed_at: datetime | None = None


class RepairPartCreate(BaseModel):
    part_id: int
    qty: int = Field(gt=0)
    price_at_use: float | None = Field(default=None, ge=0)


class RepairPartRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    use_id: int
    repair_id: int
    part_id: int
    qty: int
    price_at_use: float

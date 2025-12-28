from pydantic import BaseModel, ConfigDict, Field


class PartBase(BaseModel):
    supplier_id: int | None = None
    sku: str
    name: str
    unit_price: float = Field(ge=0)
    stock_qty: int = Field(ge=0)


class PartCreate(PartBase):
    pass


class PartRead(PartBase):
    model_config = ConfigDict(from_attributes=True)

    part_id: int

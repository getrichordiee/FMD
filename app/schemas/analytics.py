from pydantic import BaseModel


class AvgRepairTimeResponse(BaseModel):
    avg_hours: float | None
    repairs_closed: int
    explanation: str


class StatusDistributionItem(BaseModel):
    status: str
    count: int


class StatusDistributionResponse(BaseModel):
    total: int
    items: list[StatusDistributionItem]
    explanation: str


class TopPartItem(BaseModel):
    part_id: int
    sku: str
    name: str
    total_qty: int


class TopPartsResponse(BaseModel):
    items: list[TopPartItem]
    explanation: str


class WaitingPartShareResponse(BaseModel):
    waiting_part: int
    total: int
    share: float | None
    explanation: str


class BottleneckItem(BaseModel):
    status: str
    avg_hours: float | None
    repairs_closed: int


class BottlenecksResponse(BaseModel):
    items: list[BottleneckItem]
    explanation: str

from pydantic import BaseModel
from datetime import datetime


class ExportMeta(BaseModel):
    generated_at: datetime
    tables: list[str]
    note: str


class ExportJsonResponse(BaseModel):
    meta: ExportMeta
    data: dict

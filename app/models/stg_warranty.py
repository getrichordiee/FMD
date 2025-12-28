from sqlalchemy import Column, Integer, Text, Date, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func

from app.core.database import Base


class StgWarranty(Base):
    __tablename__ = "stg_warranty"

    stg_id = Column(Integer, primary_key=True, index=True)
    checked_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    serial_no = Column(Text, nullable=False)
    warranty_status = Column(Text, nullable=True)
    expires_at = Column(Date, nullable=True)

    raw_json = Column(JSONB, nullable=True)
    error = Column(Text, nullable=True)

from sqlalchemy import Column, Integer, Text, Date, DateTime, Boolean, Numeric
from sqlalchemy.sql import func

from app.core.database import Base


class StgDelivery(Base):
    __tablename__ = "stg_deliveries"

    stg_id = Column(Integer, primary_key=True, index=True)
    loaded_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    source_file = Column(Text, nullable=True)

    supplier_name = Column(Text, nullable=False)
    sku = Column(Text, nullable=False)
    part_name = Column(Text, nullable=False)
    qty = Column(Integer, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    delivered_at = Column(Date, nullable=True)

    is_processed = Column(Boolean, nullable=False, default=False)
    error = Column(Text, nullable=True)

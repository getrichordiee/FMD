from sqlalchemy import Column, Integer, Text, ForeignKey, Numeric
from sqlalchemy.orm import relationship

from app.core.database import Base


class Part(Base):
    __tablename__ = "parts"

    part_id = Column(Integer, primary_key=True, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.supplier_id", ondelete="SET NULL"), nullable=True)
    sku = Column(Text, nullable=False, unique=True, index=True)
    name = Column(Text, nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False, default=0)
    stock_qty = Column(Integer, nullable=False, default=0)

    supplier = relationship("Supplier", back_populates="parts")
    usages = relationship("RepairPart", back_populates="part")

from sqlalchemy import Column, Integer, ForeignKey, Numeric
from sqlalchemy.orm import relationship

from app.core.database import Base


class RepairPart(Base):
    __tablename__ = "repair_part"

    use_id = Column(Integer, primary_key=True, index=True)
    repair_id = Column(Integer, ForeignKey("repair_orders.repair_id", ondelete="CASCADE"), nullable=False)
    part_id = Column(Integer, ForeignKey("parts.part_id", ondelete="RESTRICT"), nullable=False)
    qty = Column(Integer, nullable=False)
    price_at_use = Column(Numeric(10, 2), nullable=False)

    repair = relationship("RepairOrder", back_populates="parts")
    part = relationship("Part", back_populates="usages")

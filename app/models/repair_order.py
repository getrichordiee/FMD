from sqlalchemy import Column, Integer, Text, ForeignKey, DateTime, Numeric
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.core.database import Base


class RepairOrder(Base):
    __tablename__ = "repair_orders"

    repair_id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.device_id", ondelete="RESTRICT"), nullable=False)
    technician_id = Column(Integer, ForeignKey("technicians.technician_id", ondelete="SET NULL"), nullable=True)
    ticket_id = Column(Integer, ForeignKey("support_tickets.ticket_id", ondelete="SET NULL"), nullable=True, unique=True)

    received_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    closed_at = Column(DateTime(timezone=True), nullable=True)

    status = Column(Text, nullable=False, default="NEW")
    labor_cost = Column(Numeric(10, 2), nullable=False, default=0)

    device = relationship("Device", back_populates="repairs")
    technician = relationship("Technician", back_populates="repairs")
    ticket = relationship("SupportTicket", back_populates="repair_order")
    parts = relationship("RepairPart", back_populates="repair", cascade="all, delete-orphan")

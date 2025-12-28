from sqlalchemy import Column, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class Device(Base):
    __tablename__ = "devices"

    device_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.customer_id", ondelete="CASCADE"), nullable=False)
    brand = Column(Text, nullable=False)
    model = Column(Text, nullable=False)
    serial_no = Column(Text, nullable=False, unique=True, index=True)

    customer = relationship("Customer", back_populates="devices")
    tickets = relationship("SupportTicket", back_populates="device", cascade="all, delete-orphan")
    repairs = relationship("RepairOrder", back_populates="device")

from sqlalchemy import Column, Integer, Text, Boolean
from sqlalchemy.orm import relationship

from app.core.database import Base


class Technician(Base):
    __tablename__ = "technicians"

    technician_id = Column(Integer, primary_key=True, index=True)
    fullname = Column(Text, nullable=False)
    phone = Column(Text, nullable=True)
    email = Column(Text, nullable=True, unique=True)
    is_active = Column(Boolean, nullable=False, default=True)

    repairs = relationship("RepairOrder", back_populates="technician")

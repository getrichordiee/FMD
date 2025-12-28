from sqlalchemy import Column, Integer, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    fullname = Column(Text, nullable=False)
    phone = Column(Text, nullable=True)
    email = Column(Text, nullable=True, unique=True)

    devices = relationship("Device", back_populates="customer", cascade="all, delete-orphan")

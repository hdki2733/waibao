from sqlalchemy import Column, Integer, String, Enum, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database import Base

class RoleEnum(str, enum.Enum):
    admin = "admin"
    technician = "technician"
    client = "client"

class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(50))
    phone = Column(String(20))
    email = Column(String(100))
    role = Column(Enum(RoleEnum), nullable=False)
    is_active = Column(Boolean, default=True)
    version = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    technician_profile = relationship("TechnicianProfile", back_populates="user", uselist=False)
    orders_as_client = relationship("Order", back_populates="client", foreign_keys="[Order.client_id]")
    orders_as_admin = relationship("Order", back_populates="assigned_by_admin", foreign_keys="[Order.assigned_by]")

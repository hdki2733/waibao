from sqlalchemy import Column, Integer, String, Text, Enum, Numeric, ForeignKey, DateTime, BigInteger
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database import Base

class OrderTypeEnum(str, enum.Enum):
    homework = "homework"
    thesis = "thesis"
    commercial = "commercial"
    hardware = "hardware"
    non_cs = "non_cs"

class DifficultyEnum(str, enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"
    expert = "expert"

class OrderStatusEnum(str, enum.Enum):
    draft = "draft"
    pending = "pending"
    assigned = "assigned"
    in_progress = "in_progress"
    submitted = "submitted"
    completed = "completed"
    cancelled = "cancelled"

class AssignmentStatusEnum(str, enum.Enum):
    pending = "pending"
    accepted = "accepted"
    rejected = "rejected"
    working = "working"
    completed = "completed"
    failed = "failed"

class LogActionEnum(str, enum.Enum):
    created = "created"
    reviewed = "reviewed"
    assigned = "assigned"
    accepted = "accepted"
    rejected = "rejected"
    submitted = "submitted"
    approved = "approved"
    rejected_delivery = "rejected_delivery"
    cancelled = "cancelled"

class FileTypeEnum(str, enum.Enum):
    requirement = "requirement"
    deliverable = "deliverable"
    reference = "reference"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    type = Column(Enum(OrderTypeEnum), nullable=False)
    difficulty = Column(Enum(DifficultyEnum), nullable=False)
    status = Column(Enum(OrderStatusEnum), default=OrderStatusEnum.draft, nullable=False)
    budget = Column(Numeric(10, 2), nullable=True)
    final_price = Column(Numeric(10, 2), nullable=True)
    client_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=True) # Optional now
    assigned_by = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"), nullable=True)
    version = Column(Integer, default=1, nullable=False)
    deadline = Column(DateTime(timezone=True))
    wechat_qr_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    client = relationship("User", back_populates="orders_as_client", foreign_keys=[client_id])
    assigned_by_admin = relationship("User", back_populates="orders_as_admin", foreign_keys=[assigned_by])
    skill_requirements = relationship("OrderSkillReq", back_populates="order", cascade="all, delete-orphan")
    assignments = relationship("OrderAssignment", back_populates="order", cascade="all, delete-orphan")
    logs = relationship("OrderLog", back_populates="order", cascade="all, delete-orphan")
    attachments = relationship("OrderAttachment", back_populates="order", cascade="all, delete-orphan")

class OrderAssignment(Base):
    __tablename__ = "order_assignment"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"))
    technician_id = Column(Integer, ForeignKey("technician_profile.id", ondelete="CASCADE"))
    status = Column(Enum(AssignmentStatusEnum), default=AssignmentStatusEnum.pending)
    quote_price = Column(Numeric(10, 2), nullable=True)
    admin_score = Column(Numeric(3, 2))
    reject_reason = Column(Text)
    admin_remark = Column(Text)
    version = Column(Integer, default=1, nullable=False)
    assigned_at = Column(DateTime(timezone=True), server_default=func.now())
    accepted_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))

    # Relationships
    order = relationship("Order", back_populates="assignments")
    technician = relationship("TechnicianProfile", back_populates="assignments")

class OrderLog(Base):
    __tablename__ = "order_log"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"))
    operator_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"))
    action = Column(Enum(LogActionEnum), nullable=False)
    remark = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    order = relationship("Order", back_populates="logs")
    operator = relationship("User")

class OrderAttachment(Base):
    __tablename__ = "order_attachment"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"))
    uploader_id = Column(Integer, ForeignKey("user.id", ondelete="SET NULL"))
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(BigInteger)
    file_type = Column(Enum(FileTypeEnum), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    order = relationship("Order", back_populates="attachments")
    uploader = relationship("User")

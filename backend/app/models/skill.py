from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class SkillTag(Base):
    __tablename__ = "skill_tag"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)
    category = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    technician_links = relationship("TechSkill", back_populates="skill")
    order_links = relationship("OrderSkillReq", back_populates="skill")

class OrderSkillReq(Base):
    __tablename__ = "order_skill_req"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"))
    skill_id = Column(Integer, ForeignKey("skill_tag.id", ondelete="CASCADE"))
    is_required = Column(Boolean, default=True)

    # Relationships
    order = relationship("Order", back_populates="skill_requirements")
    skill = relationship("SkillTag", back_populates="order_links")

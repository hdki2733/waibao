from sqlalchemy import Column, Integer, String, Enum, Numeric, ForeignKey, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.database import Base

class LevelEnum(str, enum.Enum):
    junior = "junior"
    mid = "mid"
    senior = "senior"
    expert = "expert"

class DirectionEnum(str, enum.Enum):
    cs_basic = "cs_basic"
    cs_advanced = "cs_advanced"
    hardware = "hardware"
    non_cs = "non_cs"
    commercial = "commercial"

class TechSkill(Base):
    __tablename__ = "tech_skill"

    id = Column(Integer, primary_key=True, index=True)
    technician_id = Column(Integer, ForeignKey("technician_profile.id", ondelete="CASCADE"))
    skill_id = Column(Integer, ForeignKey("skill_tag.id", ondelete="CASCADE"))
    proficiency = Column(Enum("beginner", "intermediate", "advanced", "expert", name="proficiency_enum"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    technician = relationship("TechnicianProfile", back_populates="skills")
    skill = relationship("SkillTag", back_populates="technician_links")

class TechnicianProfile(Base):
    __tablename__ = "technician_profile"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), unique=True)
    level = Column(Enum(LevelEnum))
    direction = Column(Enum(DirectionEnum))
    credit_score = Column(Numeric(5, 2), default=60.00)
    total_orders = Column(Integer, default=0)
    completed_orders = Column(Integer, default=0)
    failed_orders = Column(Integer, default=0)
    avg_score = Column(Numeric(3, 2), default=0.00)
    bio = Column(String(1000))
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    user = relationship("User", back_populates="technician_profile")
    skills = relationship("TechSkill", back_populates="technician")
    assignments = relationship("OrderAssignment", back_populates="technician")

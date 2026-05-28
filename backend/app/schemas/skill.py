from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.technician import LevelEnum, DirectionEnum

class SkillTagBase(BaseModel):
    name: str
    category: Optional[str] = None

class SkillTagCreate(SkillTagBase):
    pass

class SkillTagInDB(SkillTagBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class TechSkillBase(BaseModel):
    skill_id: int
    proficiency: str

class TechSkillInDB(TechSkillBase):
    id: int
    technician_id: int
    created_at: datetime
    skill: Optional[SkillTagInDB] = None

    class Config:
        from_attributes = True

class OrderSkillReqBase(BaseModel):
    skill_id: int
    is_required: bool = True

class OrderSkillReqInDB(OrderSkillReqBase):
    id: int
    order_id: int
    skill: Optional[SkillTagInDB] = None

    class Config:
        from_attributes = True

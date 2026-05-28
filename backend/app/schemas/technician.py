from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from app.models.technician import LevelEnum, DirectionEnum
from app.schemas.user import UserInDB
from app.schemas.skill import TechSkillInDB

class TechnicianProfileBase(BaseModel):
    level: LevelEnum
    direction: DirectionEnum
    bio: Optional[str] = None
    is_available: bool = True

class TechnicianProfileCreate(TechnicianProfileBase):
    user_id: int

class TechnicianProfileUpdate(BaseModel):
    level: Optional[LevelEnum] = None
    direction: Optional[DirectionEnum] = None
    bio: Optional[str] = None
    is_available: Optional[bool] = None

class TechnicianProfileInDB(TechnicianProfileBase):
    id: int
    user_id: int
    credit_score: float
    total_orders: int
    completed_orders: int
    failed_orders: int
    avg_score: float
    created_at: datetime
    updated_at: Optional[datetime] = None

    user: Optional[UserInDB] = None
    skills: List[TechSkillInDB] = []

    class Config:
        from_attributes = True

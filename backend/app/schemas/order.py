from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
from app.models.order import OrderTypeEnum, DifficultyEnum, OrderStatusEnum, AssignmentStatusEnum, LogActionEnum, FileTypeEnum
from app.schemas.user import UserInDB
from app.schemas.skill import OrderSkillReqInDB

class OrderBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: str
    type: OrderTypeEnum
    difficulty: DifficultyEnum
    budget: Optional[float] = None
    deadline: Optional[datetime] = None
    wechat_qr_url: Optional[str] = None

class OrderCreate(OrderBase):
    skill_reqs: List[int] = []  # List of skill_id

class OrderUpdate(BaseModel):
    status: Optional[OrderStatusEnum] = None
    final_price: Optional[float] = None
    version: int

class OrderLogBase(BaseModel):
    action: LogActionEnum
    remark: Optional[str] = None

class OrderLogInDB(OrderLogBase):
    id: int
    order_id: int
    operator_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class OrderAssignmentBase(BaseModel):
    technician_id: int
    quote_price: Optional[float] = None

class OrderAssignmentInDB(OrderAssignmentBase):
    id: int
    order_id: int
    status: AssignmentStatusEnum
    admin_score: Optional[float] = None
    reject_reason: Optional[str] = None
    admin_remark: Optional[str] = None
    version: int
    assigned_at: datetime
    accepted_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class OrderInDB(OrderBase):
    id: int
    status: OrderStatusEnum
    final_price: Optional[float] = None
    client_id: Optional[int] = None
    assigned_by: Optional[int] = None
    version: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    client: Optional[UserInDB] = None
    assigned_by_admin: Optional[UserInDB] = None
    skill_requirements: List[OrderSkillReqInDB] = []
    assignments: List[OrderAssignmentInDB] = []

    class Config:
        from_attributes = True

class OrderDetail(OrderInDB):
    logs: List[OrderLogInDB] = []

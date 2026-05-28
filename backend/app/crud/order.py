from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, desc, func
from typing import List, Optional

from app.models.order import Order, OrderLog, LogActionEnum, OrderStatusEnum
from app.models.skill import OrderSkillReq
from app.schemas.order import OrderCreate
from app.models.technician import TechnicianProfile, TechSkill
from app.models.user import User

async def create_order(db: AsyncSession, order_in: OrderCreate, client_id: int) -> Order:
    db_order = Order(
        title=order_in.title,
        description=order_in.description,
        type=order_in.type,
        difficulty=order_in.difficulty,
        budget=order_in.budget,
        deadline=order_in.deadline,
        client_id=client_id,
        status=OrderStatusEnum.draft
    )
    db.add(db_order)
    await db.flush()

    for skill_id in order_in.skill_reqs:
        req = OrderSkillReq(order_id=db_order.id, skill_id=skill_id)
        db.add(req)
    
    log = OrderLog(order_id=db_order.id, operator_id=client_id, action=LogActionEnum.created)
    db.add(log)
    
    await db.commit()
    await db.refresh(db_order)
    return db_order

async def get_order(db: AsyncSession, order_id: int) -> Optional[Order]:
    result = await db.execute(select(Order).where(Order.id == order_id))
    return result.scalar_one_or_none()

from sqlalchemy.orm import selectinload

async def get_orders(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Order]:
    stmt = (
        select(Order)
        .options(
            selectinload(Order.skill_requirements),
            selectinload(Order.assignments),
            selectinload(Order.client),
            selectinload(Order.assigned_by_admin),
            selectinload(Order.logs)
        )
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_recommended_technicians(db: AsyncSession, order_id: int) -> List[dict]:
    # Smart recommendation query
    # 1. Get required skills for this order
    reqs_result = await db.execute(select(OrderSkillReq.skill_id).where(OrderSkillReq.order_id == order_id))
    required_skills = reqs_result.scalars().all()
    
    if not required_skills:
        # Fallback if no skills requested
        result = await db.execute(
            select(TechnicianProfile, User)
            .join(User, TechnicianProfile.user_id == User.id)
            .where(TechnicianProfile.is_available == True)
            .where(TechnicianProfile.credit_score >= 60)
            .order_by(desc(TechnicianProfile.credit_score))
            .limit(5)
        )
        techs = result.all()
        return [{"technician": t[0], "user": t[1], "matched_skills": 0} for t in techs]

    # Find technicians matching skills
    # Count how many required skills each technician has
    stmt = (
        select(
            TechnicianProfile, 
            User,
            func.count(TechSkill.skill_id).label("matched_skills")
        )
        .join(User, TechnicianProfile.user_id == User.id)
        .join(TechSkill, TechnicianProfile.id == TechSkill.technician_id)
        .where(TechSkill.skill_id.in_(required_skills))
        .where(TechnicianProfile.is_available == True)
        .where(TechnicianProfile.credit_score >= 60)
        .group_by(TechnicianProfile.id, User.id)
        .order_by(
            desc("matched_skills"),
            desc(TechnicianProfile.credit_score),
            desc(TechnicianProfile.completed_orders)
        )
        .limit(5)
    )
    result = await db.execute(stmt)
    techs = result.all()
    return [{"technician": t[0], "user": t[1], "matched_skills": t[2]} for t in techs]

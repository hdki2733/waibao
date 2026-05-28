from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional

from app.models.user import User
from app.schemas.user import UserCreate
from app.core.security import get_password_hash

async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.username == username))
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, user: UserCreate) -> User:
    db_user = User(
        username=user.username,
        password_hash=get_password_hash(user.password),
        real_name=user.real_name,
        phone=user.phone,
        email=user.email,
        role=user.role
    )
    db.add(db_user)
    await db.flush()  # Get db_user.id

    from app.models.user import RoleEnum
    if db_user.role == RoleEnum.technician:
        from app.models.technician import TechnicianProfile
        tech_profile = TechnicianProfile(
            user_id=db_user.id,
            credit_score=100,  # default score
            is_available=True
        )
        db.add(tech_profile)

    await db.commit()
    await db.refresh(db_user)
    return db_user

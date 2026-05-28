from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update
from sqlalchemy.orm import selectinload
from typing import Any, List

from app.database import get_db
from app.models.order import Order, OrderStatusEnum, OrderLog, LogActionEnum, OrderAssignment, AssignmentStatusEnum
from app.schemas.order import OrderCreate, OrderInDB, OrderDetail
from app.crud.order import create_order, get_order, get_orders, get_recommended_technicians
from app.core.deps import get_current_user, get_current_admin, get_current_client
from app.schemas.user import UserInDB
from app.models.user import RoleEnum

router = APIRouter()

@router.post("/", response_model=OrderInDB, status_code=201)
async def create_new_order(
    order_in: OrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user)
) -> Any:
    # Only admins can create orders now
    if current_user.role != RoleEnum.admin:
        raise HTTPException(status_code=403, detail="Only admins can create orders")
    
    # We pass None for client_id since there are no clients
    order = await create_order(db, order_in, client_id=None)
    # Automatically set it to pending since it's ready to be dispatched
    order.status = OrderStatusEnum.pending
    await db.commit()
    await db.refresh(order)
    return order

@router.get("/", response_model=List[OrderDetail])
async def read_orders(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user)
) -> Any:
    if current_user.role == RoleEnum.technician:
        from app.models.technician import TechnicianProfile
        tech_prof = await db.execute(select(TechnicianProfile).where(TechnicianProfile.user_id == current_user.id))
        tech_prof = tech_prof.scalar_one_or_none()
        if not tech_prof:
            return []
        from sqlalchemy.orm import selectinload
        # Return pending orders + orders assigned to this tech
        stmt = (
            select(Order)
            .outerjoin(OrderAssignment)
            .options(
                selectinload(Order.skill_requirements),
                selectinload(Order.assignments),
                selectinload(Order.client),
                selectinload(Order.assigned_by_admin),
                selectinload(Order.logs)
            )
            .where(
                (Order.status == OrderStatusEnum.pending) |
                (OrderAssignment.technician_id == tech_prof.id)
            )
            .distinct()
            .offset(skip).limit(limit)
        )
        orders = await db.execute(stmt)
        return orders.scalars().all()
    else:
        orders = await get_orders(db, skip=skip, limit=limit)
        return orders

@router.get("/{order_id}/recommend", response_model=List[dict])
async def recommend_techs(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_admin)
) -> Any:
    techs = await get_recommended_technicians(db, order_id=order_id)
    return techs

from app.models.technician import TechnicianProfile

@router.get("/{order_id}/quotes")
async def get_order_quotes(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_admin)
) -> Any:
    stmt = (
        select(OrderAssignment)
        .options(
            selectinload(OrderAssignment.technician).selectinload(TechnicianProfile.user)
        )
        .where(OrderAssignment.order_id == order_id)
        .where(OrderAssignment.status == AssignmentStatusEnum.pending)
    )
    result = await db.execute(stmt)
    assignments = result.scalars().all()
    
    return [
        {
            "id": a.id,
            "order_id": a.order_id,
            "technician_id": a.technician_id,
            "status": a.status,
            "quote_price": float(a.quote_price) if a.quote_price else None,
            "technician": {
                "id": a.technician.id,
                "credit_score": float(a.technician.credit_score) if a.technician.credit_score else 0,
                "user": {
                    "id": a.technician.user.id,
                    "real_name": a.technician.user.real_name,
                    "username": a.technician.user.username,
                } if a.technician.user else None
            } if a.technician else None
        }
        for a in assignments
    ]

@router.post("/{order_id}/quote")
async def submit_quote(
    order_id: int,
    quote_price: float,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user)
) -> Any:
    if current_user.role != RoleEnum.technician:
        raise HTTPException(status_code=403, detail="Only technicians can submit quotes")
        
    order = await db.execute(select(Order).where(Order.id == order_id))
    order = order.scalar_one_or_none()
    
    if not order or order.status != OrderStatusEnum.pending:
        raise HTTPException(status_code=400, detail="Order not available for bidding")
        
    # Get technician profile
    from app.models.technician import TechnicianProfile
    tech_prof = await db.execute(select(TechnicianProfile).where(TechnicianProfile.user_id == current_user.id))
    tech_prof = tech_prof.scalar_one_or_none()
    if not tech_prof:
        raise HTTPException(status_code=404, detail="Technician profile not found")
        
    # Check if existing assignment/quote
    existing = await db.execute(
        select(OrderAssignment)
        .where(OrderAssignment.order_id == order_id)
        .where(OrderAssignment.technician_id == tech_prof.id)
    )
    assignment = existing.scalar_one_or_none()
    
    if assignment:
        assignment.quote_price = quote_price
        assignment.status = AssignmentStatusEnum.pending
    else:
        assignment = OrderAssignment(
            order_id=order_id,
            technician_id=tech_prof.id,
            status=AssignmentStatusEnum.pending,
            quote_price=quote_price
        )
        db.add(assignment)
        
    await db.commit()
    return {"message": "Quote submitted successfully"}


@router.post("/{order_id}/assign")
async def assign_order(
    order_id: int,
    technician_id: int,
    version: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_admin)
) -> Any:
    # Concurrency control: Optimistic lock & row lock
    order = await db.execute(select(Order).where(Order.id == order_id).with_for_update())
    order = order.scalar_one_or_none()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status != OrderStatusEnum.pending:
        raise HTTPException(status_code=409, detail=f"Order status is {order.status}, cannot assign")
        
    if order.version != version:
        raise HTTPException(status_code=409, detail="Data conflict: the order was modified by another user. Please refresh.")
        
    # Check if the assignment/quote exists, if not create it
    existing = await db.execute(
        select(OrderAssignment)
        .where(OrderAssignment.order_id == order_id)
        .where(OrderAssignment.technician_id == technician_id)
    )
    assignment = existing.scalar_one_or_none()
    
    if not assignment:
        assignment = OrderAssignment(
            order_id=order_id,
            technician_id=technician_id,
            status=AssignmentStatusEnum.pending
        )
        db.add(assignment)
        
    if assignment.quote_price is not None:
        order.final_price = assignment.quote_price

    # Reject other quotes
    await db.execute(
        update(OrderAssignment)
        .where(OrderAssignment.order_id == order_id)
        .where(OrderAssignment.technician_id != technician_id)
        .values(status=AssignmentStatusEnum.rejected)
    )
    
    # Accept this quote
    assignment.status = AssignmentStatusEnum.accepted
    order.status = OrderStatusEnum.assigned
    order.assigned_by = current_user.id
    order.version += 1
    
    log = OrderLog(order_id=order_id, operator_id=current_user.id, action=LogActionEnum.assigned)
    db.add(log)
    
    await db.commit()
    return {"message": "Order assigned successfully", "new_version": order.version}

@router.put("/{order_id}/commission")
async def update_commission(
    order_id: int,
    final_price: float,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_admin)
) -> Any:
    order = await db.execute(select(Order).where(Order.id == order_id))
    order = order.scalar_one_or_none()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
        
    order.final_price = final_price
    await db.commit()
    return {"message": "Commission updated successfully", "final_price": order.final_price}

@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    version: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user)
) -> Any:
    order = await db.execute(select(Order).where(Order.id == order_id).with_for_update())
    order = order.scalar_one_or_none()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
        
    if order.status not in [OrderStatusEnum.draft, OrderStatusEnum.pending]:
        raise HTTPException(status_code=409, detail=f"Order has been processed (status: {order.status}), cannot cancel")
        
    if order.version != version:
        raise HTTPException(status_code=409, detail="Data conflict: the order was modified by another user. Please refresh.")
        
    order.status = OrderStatusEnum.cancelled
    order.version += 1
    
    log = OrderLog(order_id=order_id, operator_id=current_user.id, action=LogActionEnum.cancelled)
    db.add(log)
    
    await db.commit()
    return {"message": "Order cancelled successfully", "new_version": order.version}

from fastapi import UploadFile, File
import shutil
import os
import uuid

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: UserInDB = Depends(get_current_user)
) -> Any:
    upload_dir = "uploads"
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
        
    ext = file.filename.split('.')[-1] if '.' in file.filename else ''
    new_filename = f"{uuid.uuid4().hex}.{ext}"
    file_path = os.path.join(upload_dir, new_filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return {"url": f"/uploads/{new_filename}", "filename": file.filename}

from typing import Optional
from pydantic import BaseModel
class SettleRequest(BaseModel):
    proof_url: Optional[str] = None

@router.post("/{order_id}/settle")
async def settle_order(
    order_id: int,
    req: SettleRequest = None,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_admin)
) -> Any:
    order = await db.execute(select(Order).where(Order.id == order_id))
    order = order.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order.status = OrderStatusEnum.completed
    order.version += 1
    
    log = OrderLog(order_id=order_id, operator_id=current_user.id, action=LogActionEnum.approved, remark=req.proof_url if req and req.proof_url else "Admin settled and completed the order")
    db.add(log)
    
    await db.commit()
    return {"message": "Order settled and completed successfully"}

class SubmitReceiptReq(BaseModel):
    receipt_url: str

@router.post("/{order_id}/submit-receipt")
async def submit_receipt(
    order_id: int,
    req: SubmitReceiptReq,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_user)
) -> Any:
    order = await db.execute(select(Order).where(Order.id == order_id))
    order = order.scalar_one_or_none()
    log = OrderLog(order_id=order_id, operator_id=current_user.id, action=LogActionEnum.submitted, remark=req.receipt_url)
    db.add(log)
    await db.commit()
    return {"message": "Receipt submitted successfully"}

@router.post("/{order_id}/cancel-assignment")
async def cancel_assignment(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: UserInDB = Depends(get_current_admin)
) -> Any:
    order = await db.execute(select(Order).where(Order.id == order_id))
    order = order.scalar_one_or_none()
    order.status = OrderStatusEnum.pending
    order.assigned_by = None
    order.version += 1
    
    assignments = await db.execute(
        select(OrderAssignment)
        .where(OrderAssignment.order_id == order_id)
        .where(OrderAssignment.status == AssignmentStatusEnum.working)
    )
    for a in assignments.scalars().all():
        a.status = AssignmentStatusEnum.failed
        
    log = OrderLog(order_id=order_id, operator_id=current_user.id, action=LogActionEnum.cancelled, remark="Admin cancelled assignment")
    db.add(log)
    await db.commit()
    return {"message": "Assignment cancelled successfully"}

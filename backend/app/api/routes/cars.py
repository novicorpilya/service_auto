from typing import Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.car import Car
from app.schemas.car import PaginatedCars

router = APIRouter()

@router.get("/", response_model=PaginatedCars)
async def read_cars(
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    current_user: Any = Depends(get_current_user)
) -> Any:
    """
    Retrieve cars (requires JWT authentication)
    """
    # count total items
    count_stmt = select(func.count(Car.id))
    total_res = await db.execute(count_stmt)
    total = total_res.scalar_one()

    # get items with pagination
    skip = (page - 1) * size
    stmt = select(Car).order_by(Car.updated_at.desc()).offset(skip).limit(size)
    result = await db.execute(stmt)
    items = result.scalars().all()

    return {"total": total, "items": items, "page": page, "size": size}

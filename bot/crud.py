from sqlalchemy.future import select
from db import AsyncSessionLocal, Car

async def search_cars_in_db(make: str | None, color: str | None, price_max: float | None, year_min: int | None) -> list[Car]:
    """Search cars in the PostgreSQL database based on extracted criteria."""
    async with AsyncSessionLocal() as session:
        stmt = select(Car)
        if make:
            stmt = stmt.filter(Car.make.ilike(f"%{make}%"))
        if color:
            stmt = stmt.filter(Car.color.ilike(f"%{color}%"))
        if price_max:
            stmt = stmt.filter(Car.price <= price_max)
        if year_min:
            stmt = stmt.filter(Car.year >= year_min)
            
        stmt = stmt.order_by(Car.price.asc()).limit(10)
        result = await session.execute(stmt)
        return list(result.scalars().all())

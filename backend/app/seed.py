import asyncio
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.config import settings
from passlib.context import CryptContext
from sqlalchemy.future import select

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_admin():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).filter(User.username == settings.ADMIN_USERNAME))
        admin = result.scalars().first()
        
        if not admin:
            hashed_password = pwd_context.hash(settings.ADMIN_PASSWORD)
            new_admin = User(
                username=settings.ADMIN_USERNAME,
                hashed_password=hashed_password,
                is_active=True
            )
            session.add(new_admin)
            await session.commit()
            print("Admin user created successfully.")
        else:
            print("Admin user already exists.")

if __name__ == "__main__":
    asyncio.run(seed_admin())

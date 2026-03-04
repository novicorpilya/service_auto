from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from contextlib import asynccontextmanager
from app.worker import perform_scrape
from app.core.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up APScheduler...")
    scheduler.add_job(perform_scrape, "interval", hours=1, id="scrape_cars")
    scheduler.start()
    
    # Run a scrape immediately on startup for convenience
    scheduler.add_job(perform_scrape, "date", id="initial_scrape")
    
    yield
    # Shutdown
    logger.info("Shutting down APScheduler...")
    scheduler.shutdown()

app = FastAPI(title="Carsensor API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

from app.api.main import api_router
app.include_router(api_router, prefix="/api")

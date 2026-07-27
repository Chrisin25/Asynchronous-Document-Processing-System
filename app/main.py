import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import engine, Base

from app.api.upload import router as upload_router
from app.api.status import router as status_router
from app.api import test
from app.core.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

app = FastAPI(
    title="Async Document Intake Pipeline",
    lifespan=lifespan
)

app.include_router(upload_router)
app.include_router(status_router)
app.include_router(test.router)

@app.get("/")
async def root():
    return {
        "message": "Server Running"
    }
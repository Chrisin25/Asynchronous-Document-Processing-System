from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import engine, Base

from app.api.upload import router as upload_router
from app.api.status import router as status_router
from app.api import test
from app.core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield

print(settings.DATABASE_URL)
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
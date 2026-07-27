import logging

from fastapi import APIRouter
from fastapi import Depends
from fastapi import UploadFile
from fastapi import File
from fastapi import HTTPException

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.job import Job
from app.schemas.upload import UploadResponse
from app.services.storage_service import save_file
from app.services.redis_client import redis_client
from app.core.constants import DOCUMENT_STREAM

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Upload"])


ALLOWED_TYPES = [
    "application/pdf",
    "image/png",
    "image/jpeg",
]


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):

    if file.content_type not in ALLOWED_TYPES:
        logger.warning("Unsupported file type: %s", file.content_type)
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    filename, filepath = await save_file(file)
    logger.info("Saved upload file %s to %s", file.filename, filepath)

    job = Job(
        filename=filename,
        filepath=filepath,
        status="PENDING",
    )

    db.add(job)

    await db.commit()

    await db.refresh(job)

    await redis_client.xadd(
    DOCUMENT_STREAM,
    {
        "job_id": str(job.id),
        "filepath": job.filepath
    }
)

    return UploadResponse(
        job_id=job.id,
        status=job.status,
    )
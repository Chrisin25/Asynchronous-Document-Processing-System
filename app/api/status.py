import logging
from uuid import UUID

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db

from app.models.job import Job

from app.schemas.status import StatusResponse

logger = logging.getLogger(__name__)
router = APIRouter(tags=["Status"])


@router.get("/status/{job_id}", response_model=StatusResponse)
async def get_status(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    logger.info("Status requested for job_id=%s", job_id)

    result = await db.execute(select(Job))
    jobs = result.scalars().all()
    logger.debug("Total jobs in DB: %d", len(jobs))

    for job in jobs:
        logger.debug("Job row: id=%s type=%s", job.id, type(job.id))

    result = await db.execute(
        select(Job).where(Job.id == job_id)
    )

    job = result.scalar_one_or_none()
    logger.debug("Matched job: %s", job)

    if not job:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )

    return StatusResponse(
        job_id=job.id,
        filename=job.filename,
        status=job.status,
        extracted_text=job.extracted_text,
    )
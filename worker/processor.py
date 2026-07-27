import asyncio
import logging

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job
from app.services.ocr_services import extract_text

logger = logging.getLogger(__name__)

async def process_job(
    db: AsyncSession,
    job_id: str,
    filepath: str,
):
    logger.info("Processing job_id=%s filepath=%s", job_id, filepath)

    # Update status -> PROCESSING
    await db.execute(
        update(Job)
        .where(Job.id == job_id)
        .values(status="PROCESSING")
    )

    await db.commit()
    logger.info("Status updated to PROCESSING for job_id=%s", job_id)

    extracted_text = await extract_text(filepath)

    # Update status -> COMPLETED
    await db.execute(
        update(Job)
        .where(Job.id == job_id)
        .values(
            status="COMPLETED",
            extracted_text=extracted_text,
        )
    )

    await db.commit()
    logger.info("Status updated to COMPLETED for job_id=%s", job_id)
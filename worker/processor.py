import asyncio

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job


async def process_job(
    db: AsyncSession,
    job_id: str,
    filepath: str,
):
    print(f"Processing {job_id}")

    # Update status -> PROCESSING
    await db.execute(
        update(Job)
        .where(Job.id == job_id)
        .values(status="PROCESSING")
    )

    await db.commit()

    print("Status updated to PROCESSING")

    # Simulate OCR
    await asyncio.sleep(5)

    extracted_text = f"Dummy OCR text extracted from {filepath}"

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

    print("Status updated to COMPLETED")
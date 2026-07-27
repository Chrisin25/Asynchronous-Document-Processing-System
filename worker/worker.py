import asyncio

from redis.asyncio import Redis

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal

from app.core.constants import DOCUMENT_STREAM
from app.core.config import settings

from worker.processor import process_job


redis = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True,
)


async def start_worker():

    print("Worker started...")

    last_id = "0"

    while True:

        messages = await redis.xread(
            {DOCUMENT_STREAM: last_id},
            block=5000,
            count=1,
        )

        if not messages:
            continue

        stream_name, stream_messages = messages[0]

        for message_id, data in stream_messages:

            print(f"Received: {message_id}")

            job_id = data["job_id"]
            filepath = data["filepath"]

            async with AsyncSessionLocal() as db:

                await process_job(
                    db,
                    job_id,
                    filepath,
                )

            last_id = message_id


if __name__ == "__main__":
    asyncio.run(start_worker())
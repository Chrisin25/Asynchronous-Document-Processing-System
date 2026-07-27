import asyncio
import logging

from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal
from app.core.constants import DOCUMENT_STREAM
from app.core.config import settings

from worker.processor import process_job

logger = logging.getLogger(__name__)


redis = Redis(
    host=settings.REDIS_HOST,
    port=settings.REDIS_PORT,
    decode_responses=True,
)


async def start_worker():

    logger.info("Worker started")

    # Read only NEW messages after the worker starts
    last_id = "$"

    while True:
        try:
            messages = await redis.xread(
                {DOCUMENT_STREAM: last_id},
                block=5000,
                count=1,
            )

            if not messages:
                continue

            stream_name, stream_messages = messages[0]

            for message_id, data in stream_messages:
                try:
                    logger.info("Received: %s", message_id)

                    job_id = data["job_id"]
                    filepath = data["filepath"]

                    logger.info("Processing job_id=%s", job_id)

                    async with AsyncSessionLocal() as db:
                        await process_job(
                            db,
                            job_id,
                            filepath,
                        )

                except Exception as e:
                    logger.exception("Failed processing job_id=%s", job_id)

                finally:
                    last_id = message_id

        except Exception as e:
            logger.exception("Redis error while reading stream %s", DOCUMENT_STREAM)
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(start_worker())
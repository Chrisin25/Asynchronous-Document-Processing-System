from fastapi import APIRouter

from app.services.redis_client import redis_client

router = APIRouter(tags=["Redis Test"])


@router.get("/redis-test")
async def redis_test():

    await redis_client.set("hello", "world")

    value = await redis_client.get("hello")

    return {"value": value}
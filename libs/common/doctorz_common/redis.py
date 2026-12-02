from redis.asyncio import Redis
def make_redis(url: str) -> Redis:
    return Redis.from_url(url, decode_responses=True, socket_timeout=2)

async def redis_ok(r: Redis) -> bool:
    try:
        return bool(await r.ping())
    except Exception:
        return False
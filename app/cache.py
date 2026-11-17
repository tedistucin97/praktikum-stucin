"""Redis cache originalnih URL-ova i zrcalo brojača posjeta.

URL cache ima TTL od jednog sata. Brojač nema TTL: on prati vrijednost iz
PostgreSQL-a, koji je izvor istine za statistiku.
"""

import logging

import redis

from config import settings

logger = logging.getLogger(__name__)

_client: redis.Redis | None = None


def client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.Redis.from_url(
            settings.redis_url,
            socket_connect_timeout=settings.connect_timeout_seconds,
            socket_timeout=settings.connect_timeout_seconds,
            decode_responses=True,
        )
    return _client


def check_redis() -> bool:
    try:
        return client().ping() is True
    except Exception as exc:
        logger.warning("Redis nije dostupan (%s)", exc.__class__.__name__)
        return False


def url_key(short_code: str) -> str:
    return f"url:{short_code}"


def counter_key(short_code: str) -> str:
    return f"counter:{short_code}"


def get_cached_url(short_code: str) -> str | None:
    value = client().get(url_key(short_code))
    if value is None:
        return None
    return str(value)


def set_cached_url(short_code: str, original_url: str) -> None:
    client().set(url_key(short_code), original_url, ex=settings.cache_ttl_seconds)


def get_counter(short_code: str) -> int | None:
    value = client().get(counter_key(short_code))
    if value is None:
        return None
    return int(value)


def incr_counter(short_code: str) -> int:
    return int(client().incr(counter_key(short_code)))


def set_counter(short_code: str, visits: int) -> None:
    client().set(counter_key(short_code), visits)

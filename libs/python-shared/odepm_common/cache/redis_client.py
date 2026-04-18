"""Async Redis client wrapper."""
from __future__ import annotations

import json
import logging
from typing import Any, Optional

import redis.asyncio as aioredis

logger = logging.getLogger(__name__)


class RedisClient:
    """
    Thin async wrapper around redis.asyncio.
    Handles JSON serialisation, TTL, and connection lifecycle.
    """

    def __init__(self, url: str) -> None:
        self._url = url
        self._client: aioredis.Redis | None = None

    async def connect(self) -> None:
        self._client = aioredis.from_url(
            self._url,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
        )
        await self._client.ping()
        logger.info("Redis connected: %s", self._url)

    async def close(self) -> None:
        if self._client:
            await self._client.aclose()
            logger.info("Redis connection closed")

    @property
    def client(self) -> aioredis.Redis:
        if not self._client:
            raise RuntimeError("Redis not connected. Call connect() first.")
        return self._client

    # ── Convenience helpers ──────────────────────────────────────────────────

    async def get_json(self, key: str) -> Optional[Any]:
        """Get a JSON-deserialised value or None."""
        raw = await self.client.get(key)
        return json.loads(raw) if raw else None

    async def set_json(self, key: str, value: Any, ttl_seconds: int) -> None:
        """Set a JSON-serialised value with a TTL."""
        await self.client.setex(key, ttl_seconds, json.dumps(value))

    async def delete(self, key: str) -> None:
        await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        return bool(await self.client.exists(key))

    async def incr(self, key: str, ttl_seconds: int | None = None) -> int:
        """Atomic increment. Optionally set TTL on first call."""
        count = await self.client.incr(key)
        if count == 1 and ttl_seconds:
            await self.client.expire(key, ttl_seconds)
        return count

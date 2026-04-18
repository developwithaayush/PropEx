"""Async Kafka producer wrapper using aiokafka."""
from __future__ import annotations

import json
import logging
from typing import Any

from aiokafka import AIOKafkaProducer
from aiokafka.errors import KafkaConnectionError

logger = logging.getLogger(__name__)

_DEFAULT_TOPICS = [
    "cve.raw",
    "dependency.resolved",
    "impact.scored",
    "notifications.out",
    "notifications.dlq",
]


class KafkaProducerClient:
    """
    Async Kafka producer.
    Call `start()` before use and `stop()` on shutdown.
    Typically managed via FastAPI lifespan.
    """

    def __init__(self, bootstrap_servers: str) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._producer: AIOKafkaProducer | None = None

    async def start(self) -> None:
        self._producer = AIOKafkaProducer(
            bootstrap_servers=self._bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
            # Reliability settings
            acks="all",
            enable_idempotence=True,
            max_batch_size=32768,
            linger_ms=5,
        )
        await self._producer.start()
        logger.info("Kafka producer connected to %s", self._bootstrap_servers)

    async def stop(self) -> None:
        if self._producer:
            await self._producer.stop()
            logger.info("Kafka producer stopped")

    async def publish(
        self,
        topic: str,
        value: dict[str, Any],
        key: str | None = None,
    ) -> None:
        """
        Publish a JSON-serialisable dict to a Kafka topic.
        Auto-creates topic if it does not exist (broker must allow auto-creation).
        """
        if not self._producer:
            raise RuntimeError("Producer not started. Call start() first.")
        try:
            await self._producer.send_and_wait(topic, value=value, key=key)
            logger.debug("Published to %s key=%s", topic, key)
        except KafkaConnectionError as exc:
            logger.error("Failed to publish to %s: %s", topic, exc)
            raise

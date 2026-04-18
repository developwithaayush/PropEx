"""Async Kafka consumer base using aiokafka."""
from __future__ import annotations

import json
import logging
from collections.abc import AsyncGenerator, Callable, Coroutine
from typing import Any

from aiokafka import AIOKafkaConsumer, ConsumerRecord

logger = logging.getLogger(__name__)

MessageHandler = Callable[[dict[str, Any]], Coroutine[Any, Any, None]]


class KafkaConsumerClient:
    """
    Generic async Kafka consumer.
    Subclass or inject a `handler` coroutine to process messages.
    """

    def __init__(
        self,
        bootstrap_servers: str,
        topic: str,
        group_id: str,
        handler: MessageHandler,
        auto_offset_reset: str = "earliest",
    ) -> None:
        self._bootstrap_servers = bootstrap_servers
        self._topic = topic
        self._group_id = group_id
        self._handler = handler
        self._auto_offset_reset = auto_offset_reset
        self._consumer: AIOKafkaConsumer | None = None
        self._running = False

    async def start(self) -> None:
        self._consumer = AIOKafkaConsumer(
            self._topic,
            bootstrap_servers=self._bootstrap_servers,
            group_id=self._group_id,
            auto_offset_reset=self._auto_offset_reset,
            value_deserializer=lambda m: json.loads(m.decode("utf-8")),
            enable_auto_commit=False,  # Manual commit for exactly-once semantics
        )
        await self._consumer.start()
        self._running = True
        logger.info(
            "Consumer started: topic=%s group=%s", self._topic, self._group_id
        )

    async def run_forever(self) -> None:
        """Consume messages in a loop until stop() is called."""
        if not self._consumer:
            raise RuntimeError("Consumer not started.")
        try:
            async for msg in self._consumer:
                await self._process(msg)
        except Exception as exc:
            logger.error("Consumer error on topic %s: %s", self._topic, exc)
            raise
        finally:
            await self.stop()

    async def _process(self, msg: ConsumerRecord) -> None:
        try:
            await self._handler(msg.value)
            await self._consumer.commit()  # type: ignore[union-attr]
        except Exception as exc:
            logger.error(
                "Failed to handle message offset=%s: %s", msg.offset, exc
            )
            # Do NOT commit — message will be re-delivered on restart

    async def stop(self) -> None:
        self._running = False
        if self._consumer:
            await self._consumer.stop()
            logger.info("Consumer stopped: topic=%s", self._topic)

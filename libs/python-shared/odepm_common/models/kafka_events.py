"""Kafka event schemas — serialisable envelopes for all topics."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from odepm_common.models.cve import CveRecord, Ecosystem


class BaseEvent(BaseModel):
    """Every Kafka message carries this envelope."""

    event_id: str
    event_type: str
    schema_version: str = "1.0"
    produced_at: datetime = Field(default_factory=datetime.utcnow)
    source_service: str


# ─── Topic: cve.raw ──────────────────────────────────────────────────────────

class CveRawEvent(BaseEvent):
    """
    Published to `cve.raw` when a new/updated CVE is ingested.
    Consumed by: dependency-coordinator, resolvers.
    """

    event_type: str = "cve.raw"
    source_service: str = "cve-ingestion"
    payload: CveRecord


# ─── Topic: dependency.resolved ──────────────────────────────────────────────

class DependencyResolvedEvent(BaseEvent):
    """
    Published to `dependency.resolved` when a resolver finishes.
    Consumed by: impact-analyzer.
    """

    event_type: str = "dependency.resolved"
    payload: dict[str, Any]  # resolver-specific result


# ─── Topic: impact.scored ────────────────────────────────────────────────────

class ImpactScoredEvent(BaseEvent):
    """
    Published to `impact.scored` for Critical/High repos.
    Consumed by: patch-drafter.
    """

    event_type: str = "impact.scored"
    payload: dict[str, Any]


# ─── Topic: notifications.out ────────────────────────────────────────────────

class NotificationOutEvent(BaseEvent):
    """
    Published to `notifications.out` after LLM generates issue text.
    Consumed by: issue-creator.
    """

    event_type: str = "notifications.out"
    payload: dict[str, Any]

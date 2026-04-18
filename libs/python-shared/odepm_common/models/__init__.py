"""models package."""
from odepm_common.models.cve import (
    AffectedPackage,
    CveRecord,
    CveSource,
    CvssMetric,
    Ecosystem,
    ResolutionStatus,
    Severity,
)
from odepm_common.models.kafka_events import (
    BaseEvent,
    CveRawEvent,
    DependencyResolvedEvent,
    ImpactScoredEvent,
    NotificationOutEvent,
)

__all__ = [
    "AffectedPackage",
    "BaseEvent",
    "CveRawEvent",
    "CveRecord",
    "CveSource",
    "CvssMetric",
    "DependencyResolvedEvent",
    "Ecosystem",
    "ImpactScoredEvent",
    "NotificationOutEvent",
    "ResolutionStatus",
    "Severity",
]

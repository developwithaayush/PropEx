"""Core Pydantic domain models for ODEPM."""
from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class Ecosystem(str, Enum):
    NPM = "npm"
    PYPI = "pypi"
    MAVEN = "maven"


class Severity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class CveSource(str, Enum):
    NVD = "nvd"
    OSV = "osv"
    GHSA = "ghsa"
    MANUAL = "manual"


class ResolutionStatus(str, Enum):
    PENDING = "pending"
    RESOLVING = "resolving"
    RESOLVED = "resolved"
    FAILED = "failed"


class AffectedPackage(BaseModel):
    """A package version range affected by a CVE."""

    ecosystem: Ecosystem
    package_name: str
    versions_affected: list[str]  # e.g. [">=4.0.0", "<4.17.21"]
    fixed_version: Optional[str] = None
    purl: Optional[str] = None  # Package URL standard


class CvssMetric(BaseModel):
    """CVSS scoring data extracted from NVD response."""

    version: str  # 3.0 | 3.1 | 4.0
    vector_string: str
    base_score: float
    base_severity: str


class CveRecord(BaseModel):
    """
    Canonical CVE record — normalised from NVD/OSV/GHSA.
    This is the schema for the `cve.raw` Kafka topic.
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    cve_id: str  # e.g. CVE-2024-12345
    source: CveSource
    published_at: datetime
    last_modified_at: Optional[datetime] = None
    description: Optional[str] = None

    # CVSS
    cvss_score: Optional[float] = None
    cvss_version: Optional[str] = None
    cvss_vector: Optional[str] = None

    # Affected packages
    affected_packages: list[AffectedPackage] = Field(default_factory=list)

    # Raw source payload (stored in MinIO)
    raw_data: Optional[dict[str, Any]] = None

    # Processing metadata
    resolution_status: ResolutionStatus = ResolutionStatus.PENDING
    ingested_at: datetime = Field(default_factory=datetime.utcnow)

    @property
    def severity_tier(self) -> Optional[Severity]:
        """Compute severity tier from CVSS score."""
        if self.cvss_score is None:
            return None
        if self.cvss_score >= 9.0:
            return Severity.CRITICAL
        if self.cvss_score >= 7.0:
            return Severity.HIGH
        if self.cvss_score >= 4.0:
            return Severity.MEDIUM
        return Severity.LOW

    def has_ecosystem(self, ecosystem: Ecosystem) -> bool:
        """Check if this CVE affects a specific ecosystem."""
        return any(pkg.ecosystem == ecosystem for pkg in self.affected_packages)

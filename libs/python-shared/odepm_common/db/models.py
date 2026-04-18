"""SQLAlchemy ORM models — mirrors the PostgreSQL schema in 05-database-schema.md."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from odepm_common.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Cve(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "cves"
    __table_args__ = (
        CheckConstraint("source IN ('nvd','osv','ghsa','manual')", name="ck_cves_source"),
        CheckConstraint(
            "resolution_status IN ('pending','resolving','resolved','failed')",
            name="ck_cves_resolution_status",
        ),
    )

    cve_id: Mapped[str] = mapped_column(String(25), unique=True, nullable=False)
    source: Mapped[str] = mapped_column(String(10), nullable=False)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_modified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    cvss_score: Mapped[Optional[float]] = mapped_column(Numeric(3, 1))
    cvss_version: Mapped[Optional[str]] = mapped_column(String(5))
    cvss_vector: Mapped[Optional[str]] = mapped_column(Text)
    description: Mapped[Optional[str]] = mapped_column(Text)
    raw_data: Mapped[Optional[dict]] = mapped_column(JSONB)
    resolution_status: Mapped[str] = mapped_column(String(20), default="pending")
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Relationships
    affected_packages: Mapped[list["CveAffectedPackage"]] = relationship(
        back_populates="cve", cascade="all, delete-orphan"
    )


class CveAffectedPackage(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "cve_affected_packages"
    __table_args__ = (
        CheckConstraint("ecosystem IN ('npm','pypi','maven')", name="ck_cap_ecosystem"),
    )

    cve_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cves.id", ondelete="CASCADE"), nullable=False
    )
    ecosystem: Mapped[str] = mapped_column(String(10), nullable=False)
    package_name: Mapped[str] = mapped_column(String(300), nullable=False)
    versions_affected: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    fixed_version: Mapped[Optional[str]] = mapped_column(String(100))
    purl: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    cve: Mapped["Cve"] = relationship(back_populates="affected_packages")


class Package(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "packages"
    __table_args__ = (
        CheckConstraint("ecosystem IN ('npm','pypi','maven')", name="ck_pkgs_ecosystem"),
    )

    ecosystem: Mapped[str] = mapped_column(String(10), nullable=False)
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    latest_version: Mapped[Optional[str]] = mapped_column(String(100))
    weekly_downloads: Mapped[int] = mapped_column(BigInteger, default=0)
    total_dependents: Mapped[int] = mapped_column(Integer, default=0)
    homepage_url: Mapped[Optional[str]] = mapped_column(Text)
    repository_url: Mapped[Optional[str]] = mapped_column(Text)
    description: Mapped[Optional[str]] = mapped_column(Text)
    metadata_fetched_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class Repository(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "repositories"

    url: Mapped[str] = mapped_column(Text, unique=True, nullable=False)
    owner: Mapped[str] = mapped_column(String(200), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    default_branch: Mapped[str] = mapped_column(String(100), default="main")
    stars: Mapped[int] = mapped_column(Integer, default=0)
    forks: Mapped[int] = mapped_column(Integer, default=0)
    language: Mapped[Optional[str]] = mapped_column(String(50))
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)
    is_fork: Mapped[bool] = mapped_column(Boolean, default=False)
    weekly_downloads: Mapped[int] = mapped_column(BigInteger, default=0)
    metadata_fetched_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

"""Initial schema migration — creates all tables from docs/05-database-schema.md."""
from __future__ import annotations

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import ARRAY, INET, JSONB, TEXT, UUID

revision = "20260418_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable required extensions
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "pg_trgm"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "btree_gin"')

    # ── cves ─────────────────────────────────────────────────────────────────
    op.create_table(
        "cves",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("cve_id", sa.String(25), unique=True, nullable=False),
        sa.Column("source", sa.String(10), nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_modified_at", sa.DateTime(timezone=True)),
        sa.Column("cvss_score", sa.Numeric(3, 1)),
        sa.Column("cvss_version", sa.String(5)),
        sa.Column("cvss_vector", sa.Text),
        sa.Column("description", sa.Text),
        sa.Column("raw_data", JSONB),
        sa.Column("resolution_status", sa.String(20), server_default="pending"),
        sa.Column("resolved_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("source IN ('nvd','osv','ghsa','manual')", name="ck_cves_source"),
        sa.CheckConstraint("resolution_status IN ('pending','resolving','resolved','failed')", name="ck_cves_resolution_status"),
    )
    op.create_index("idx_cves_published_at", "cves", [sa.text("published_at DESC")])
    op.create_index("idx_cves_resolution_status", "cves", ["resolution_status"])

    # ── cve_affected_packages ────────────────────────────────────────────────
    op.create_table(
        "cve_affected_packages",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("cve_id", UUID(as_uuid=True), sa.ForeignKey("cves.id", ondelete="CASCADE"), nullable=False),
        sa.Column("ecosystem", sa.String(10), nullable=False),
        sa.Column("package_name", sa.String(300), nullable=False),
        sa.Column("versions_affected", ARRAY(TEXT), nullable=False),
        sa.Column("fixed_version", sa.String(100)),
        sa.Column("purl", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("ecosystem IN ('npm','pypi','maven')", name="ck_cap_ecosystem"),
        sa.UniqueConstraint("cve_id", "ecosystem", "package_name", name="uq_cap_cve_eco_pkg"),
    )
    op.create_index("idx_cap_cve_id", "cve_affected_packages", ["cve_id"])
    op.create_index("idx_cap_ecosystem_name", "cve_affected_packages", ["ecosystem", "package_name"])

    # ── packages ─────────────────────────────────────────────────────────────
    op.create_table(
        "packages",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("ecosystem", sa.String(10), nullable=False),
        sa.Column("name", sa.String(300), nullable=False),
        sa.Column("latest_version", sa.String(100)),
        sa.Column("weekly_downloads", sa.BigInteger, server_default="0"),
        sa.Column("total_dependents", sa.Integer, server_default="0"),
        sa.Column("homepage_url", sa.Text),
        sa.Column("repository_url", sa.Text),
        sa.Column("description", sa.Text),
        sa.Column("metadata_fetched_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("ecosystem IN ('npm','pypi','maven')", name="ck_pkgs_ecosystem"),
        sa.UniqueConstraint("ecosystem", "name", name="uq_pkg_eco_name"),
    )
    op.create_index("idx_packages_eco_name", "packages", ["ecosystem", "name"])
    op.create_index("idx_packages_downloads", "packages", [sa.text("weekly_downloads DESC")])

    # ── repositories ─────────────────────────────────────────────────────────
    op.create_table(
        "repositories",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("url", sa.Text, unique=True, nullable=False),
        sa.Column("owner", sa.String(200), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("default_branch", sa.String(100), server_default="main"),
        sa.Column("stars", sa.Integer, server_default="0"),
        sa.Column("forks", sa.Integer, server_default="0"),
        sa.Column("language", sa.String(50)),
        sa.Column("is_archived", sa.Boolean, server_default="false"),
        sa.Column("is_fork", sa.Boolean, server_default="false"),
        sa.Column("weekly_downloads", sa.BigInteger, server_default="0"),
        sa.Column("metadata_fetched_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("idx_repos_url", "repositories", ["url"])
    op.create_index("idx_repos_owner", "repositories", ["owner"])

    # ── issued_notifications ─────────────────────────────────────────────────
    op.create_table(
        "issued_notifications",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("cve_id", sa.String(25), nullable=False),
        sa.Column("repo_url", sa.Text, nullable=False),
        sa.Column("issue_url", sa.Text),
        sa.Column("issue_number", sa.Integer),
        sa.Column("github_repo", sa.Text),
        sa.Column("issue_title", sa.Text),
        sa.Column("issue_body", sa.Text),
        sa.Column("issue_labels", ARRAY(TEXT)),
        sa.Column("generation_method", sa.String(20)),
        sa.Column("llm_model", sa.String(50)),
        sa.Column("status", sa.String(20), server_default="created", nullable=False),
        sa.Column("retry_count", sa.Integer, server_default="0"),
        sa.Column("error_message", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("cve_id", "repo_url", name="uq_notif_cve_repo"),
    )

    # ── opt_out_registry ─────────────────────────────────────────────────────
    op.create_table(
        "opt_out_registry",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, server_default=sa.text("uuid_generate_v4()")),
        sa.Column("scope_type", sa.String(10), nullable=False),
        sa.Column("scope_value", sa.Text, nullable=False),
        sa.Column("github_user", sa.String(200)),
        sa.Column("opted_out_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("opted_in_at", sa.DateTime(timezone=True)),
        sa.Column("is_active", sa.Boolean, server_default="true", nullable=False),
        sa.Column("reason", sa.Text),
        sa.UniqueConstraint("scope_type", "scope_value", name="uq_opt_out_scope"),
    )


def downgrade() -> None:
    op.drop_table("opt_out_registry")
    op.drop_table("issued_notifications")
    op.drop_table("repositories")
    op.drop_table("packages")
    op.drop_table("cve_affected_packages")
    op.drop_table("cves")

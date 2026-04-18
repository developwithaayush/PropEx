#!/usr/bin/env python3
"""
Seed the local database with 4 real CVE records for development.
Run: python scripts/seed-db.py
"""
import asyncio
import sys
from pathlib import Path

# Allow running from repo root
sys.path.insert(0, str(Path(__file__).parent.parent / "libs/python-shared"))
sys.path.insert(0, str(Path(__file__).parent.parent / "services/cve-ingestion/src"))

from datetime import datetime, timezone

from odepm_common.db import create_engine, create_session_factory
from odepm_common.db.models import Cve, CveAffectedPackage

DATABASE_URL = "postgresql+asyncpg://propex:propex_password@localhost:5432/propex_db"

SEED_CVES = [
    {
        "cve_id": "CVE-2021-44228",
        "source": "nvd",
        "published_at": datetime(2021, 12, 10, 10, 15, tzinfo=timezone.utc),
        "cvss_score": 10.0,
        "cvss_version": "3.1",
        "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H",
        "description": "Apache Log4j2 2.0-beta9 through 2.15.0 JNDI lookup RCE (Log4Shell).",
        "resolution_status": "pending",
        "packages": [
            {
                "ecosystem": "maven",
                "package_name": "org.apache.logging.log4j:log4j-core",
                "versions_affected": [">=2.0.0", "<2.15.0"],
                "fixed_version": "2.15.0",
            }
        ],
    },
    {
        "cve_id": "CVE-2020-8203",
        "source": "ghsa",
        "published_at": datetime(2020, 7, 15, 0, 0, tzinfo=timezone.utc),
        "cvss_score": 7.4,
        "cvss_version": "3.1",
        "cvss_vector": "CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N",
        "description": "Prototype pollution attack through lodash. Allows attacker to modify "
                       "Object.prototype.",
        "resolution_status": "resolved",
        "packages": [
            {
                "ecosystem": "npm",
                "package_name": "lodash",
                "versions_affected": ["<4.17.19"],
                "fixed_version": "4.17.21",
            }
        ],
    },
    {
        "cve_id": "CVE-2024-45337",
        "source": "ghsa",
        "published_at": datetime(2024, 12, 11, 0, 0, tzinfo=timezone.utc),
        "cvss_score": 9.1,
        "cvss_version": "3.1",
        "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N",
        "description": "Misuse of ServerConfig.PublicKeyCallback allows authorization bypass "
                       "in golang.org/x/crypto.",
        "resolution_status": "pending",
        "packages": [
            {
                "ecosystem": "npm",
                "package_name": "ssh2",
                "versions_affected": ["<1.16.0"],
                "fixed_version": "1.16.0",
            }
        ],
    },
    {
        "cve_id": "CVE-2024-6387",
        "source": "nvd",
        "published_at": datetime(2024, 7, 1, 0, 0, tzinfo=timezone.utc),
        "cvss_score": 8.1,
        "cvss_version": "3.1",
        "cvss_vector": "CVSS:3.1/AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:H",
        "description": "regreSSHion: Race condition in OpenSSH's server allows unauthenticated "
                       "remote code execution.",
        "resolution_status": "pending",
        "packages": [
            {
                "ecosystem": "npm",
                "package_name": "ssh2",
                "versions_affected": ["<1.16.0"],
                "fixed_version": "1.16.0",
            },
            {
                "ecosystem": "pypi",
                "package_name": "paramiko",
                "versions_affected": ["<=3.4.0"],
                "fixed_version": "3.4.1",
            },
        ],
    },
]


async def seed() -> None:
    engine = create_engine(DATABASE_URL)
    session_factory = create_session_factory(engine)

    async with session_factory() as session:
        inserted = 0
        for data in SEED_CVES:
            from sqlalchemy import select
            result = await session.execute(
                select(Cve).where(Cve.cve_id == data["cve_id"])
            )
            if result.scalar_one_or_none():
                print(f"  SKIP  {data['cve_id']} (already exists)")
                continue

            pkgs = data.pop("packages")
            cve = Cve(**data)
            session.add(cve)
            await session.flush()

            for pkg in pkgs:
                session.add(CveAffectedPackage(cve_id=cve.id, **pkg))

            print(f"  INSERT {data['cve_id']}")
            inserted += 1

        await session.commit()
        print(f"\n✅ Seeded {inserted} CVE(s) into the database.")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())

# ODEPM — Phase Tasks
## Open-Source Dependency Exploit Propagation Mapper

> **Free-Stack Edition** — All tools used are free, open-source, or have generous free tiers.

---

## Free Stack Reference

| Category | Free Tool Used |
|---|---|
| **Containerization** | Docker + Docker Compose |
| **SQL Database** | PostgreSQL (Docker container) |
| **Cache / Queue** | Redis (Docker container) |
| **Graph Database** | Neo4j Community Edition (Docker) |
| **Message Broker** | Kafka (Bitnami, Docker) |
| **Object Storage** | MinIO (self-hosted S3-compatible, Docker) |
| **CI/CD** | GitHub Actions (free tier) |
| **Container Registry** | GitHub Container Registry (GHCR) — free |
| **Migrations** | Alembic (Python, free) |
| **LLM (AI)** | Google Gemini API (free tier — 1M tokens/month) |
| **Monitoring** | Prometheus + Grafana (Docker, free) |
| **Tracing** | Jaeger (Docker, free) |
| **Error Tracking** | GlitchTip (self-hosted, free) or Sentry free tier |
| **Analytics** | Umami (self-hosted, free) |
| **Uptime Alerts** | UptimeRobot (free tier — email/Slack alerts) |
| **Frontend Hosting** | Vercel free tier / Cloudflare Pages |
| **Backend Hosting** | Render free tier / Railway free tier / Fly.io free tier |
| **Secrets Management** | `.env` files + `python-dotenv` / GitHub Actions Secrets |
| **CDN** | Cloudflare (free tier) |

---

## PHASE 0: Foundation (Weeks 1–2)

### Platform / DevOps
- [x] Install Docker Desktop and verify Docker Compose works locally
- [x] Create `docker-compose.yml` with fundamental services:
  - [x] PostgreSQL 16 container (port 5432)
  - [x] Redis 7 container (port 6379)
  - [x] Neo4j Community 5.x container (ports 7474, 7687)
  - [x] Kafka (Bitnami) container (port 9092)
  - [ ] MinIO container (port 9000) for object storage
  - [x] Prometheus + Grafana containers (ports 9090, 3000)
  - [x] Jaeger all-in-one container (port 16686)
- [ ] Create `.env.example` with all required environment variables (no real secrets)
- [x] Set up GitHub Actions CI pipeline (lint → test → build → push to GHCR)
- [x] Configure basic Prometheus scrape targets for all services
- [ ] Import Grafana community dashboards (Redis, PostgreSQL, Node Exporter)
- [ ] Set up UptimeRobot (free) to monitor local-exposed or hosted endpoints

### Backend Team Lead
- [ ] Initialize monorepo structure (npm workspaces + python-shared)
- [ ] Scaffold `libs/python-shared`:
  - [ ] Pydantic models: `CveRecord`, `AffectedPackage`, Kafka event schemas
  - [ ] Kafka producer/consumer base classes
  - [ ] SQLAlchemy async session factory
  - [ ] Redis async client wrapper
  - [ ] Auth middleware (JWT + API key)
  - [ ] OpenTelemetry setup helper
- [ ] Scaffold `libs/scoring-engine` with formula stub
- [ ] Set up Alembic + write initial migration
- [ ] Write `Makefile` with all standard dev commands
- [ ] Write developer onboarding `scripts/setup-dev.sh`
- [ ] Write `scripts/seed-db.py` with 4 real CVE seeds

### Frontend Team
- [ ] Scaffold React app with Vite + TypeScript
- [ ] Install and configure: shadcn/ui, Tailwind CSS, Zustand, TanStack Query, React Router v6
- [ ] Configure MSW (Mock Service Worker) for local API mocking
- [ ] Set up Playwright for E2E tests
- [ ] Create design tokens (colors, typography, spacing) in `styles/theme.css`
- [ ] Build `TopNav`, `Sidebar`, `PageWrapper` layout components
- [ ] Build `LoadingSpinner`, `EmptyState`, `Pagination` common components

### All Teams
- [ ] Verify `make docker-up` starts all services without errors
- [ ] Verify all engineers can access Neo4j, PostgreSQL, Redis, Kafka locally
- [ ] Set up pre-commit hooks (black, flake8, mypy, eslint)

---

## PHASE 1: CVE Ingestion + npm Resolver (Weeks 3–4)

### CVE Ingestion Service (Backend)
- [ ] Implement NVD API client (`services/cve-ingestion/services/nvd_client.py`)
  - [ ] `GET /rest/json/cves/2.0` with `lastModStartDate` filter
  - [ ] Pagination handling (NVD returns 2,000 per page)
  - [ ] Retry with exponential backoff on 503/429
- [ ] Implement OSV webhook endpoint (`POST /webhooks/osv`)
- [ ] Implement GitHub Advisory GraphQL feed parser
- [ ] Implement CVE normalizer (NVD → `CveRecord`)
- [ ] Implement deduplication logic (upsert by `cve_id`)
- [ ] Implement Kafka producer (publish to `cve.raw` topic)
- [ ] Implement MinIO archival of raw API responses
- [ ] Set up APScheduler jobs (NVD: 15 min, GHSA: 30 min)
- [ ] Add health check + readiness endpoints
- [ ] Write unit tests — target 90% coverage
- [ ] Write integration tests (NVD poll → PostgreSQL → Kafka)
- [ ] Write `Dockerfile`

### npm Resolver Service (Backend)
- [ ] Implement Kafka consumer for `cve.raw` topic (npm filter)
- [ ] Implement npm Registry API client
- [ ] Implement libraries.io reverse dependency lookup (free tier)
- [ ] Implement BFS dependency tree traversal (max depth 10)
- [ ] Implement semver version range overlap checker
- [ ] Implement GitHub code search API client (free token)
- [ ] Implement Neo4j graph writer
- [ ] Implement Redis cache for package trees (24h TTL)
- [ ] Implement Kafka producer (publish to `dependency.resolved`)
- [ ] Write unit tests — 90% coverage
- [ ] Write integration tests
- [ ] Write `Dockerfile`

### Dependency Coordinator (Backend)
- [ ] Implement Kafka consumer for `cve.raw`
- [ ] Route packages to npm/PyPI/Maven resolver topics
- [ ] Track resolution status per CVE in PostgreSQL
- [ ] Write unit + integration tests

### Scoring Engine Library (ML/AI)
- [ ] Implement `depth_factor()`, `context_multiplier()`, `popularity_factor()` functions
- [ ] Implement `compute_score()` with full formula
- [ ] Implement `_score_to_tier()` classification
- [ ] Write 20+ unit tests
- [ ] Validate against 20 manual expert-scored CVE-repo pairs

### Monitoring
- [ ] Add Grafana alert rule: CVE ingestion lag > 20 min
- [ ] Add Grafana panel: Kafka `cve.raw` consumer lag

### Phase 1 Milestone Verification
- [ ] Manually trigger NVD poll; CVE appears in DB within 15 min
- [ ] `lodash@<4.17.21` resolves with > 1,000 affected repos in Neo4j
- [ ] `dependency.resolved` event appears in Kafka

---

## PHASE 2–6 (Truncated for readability, see roadmap for full details)
...

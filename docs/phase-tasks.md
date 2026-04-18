# ODEPM — Phase Tasks
## Open-Source Dependency Exploit Propagation Mapper

---

## PHASE 0: Foundation (Weeks 1–2)

### Platform Team
- [x] Provision AWS EKS cluster (staging, 3 nodes t3.medium)
- [x] Create all Kafka topics: `cve.raw`, `dependency.resolved`, `impact.scored`, `notifications.out`, and DLQs
- [x] Provision PostgreSQL RDS instance (staging)
- [x] Provision Redis ElastiCache (staging)
- [x] Provision Neo4j AuraDB instance (Credentials in Secrets Manager)
- [x] Create AWS S3 buckets with lifecycle policies
- [x] Configure AWS Secrets Manager with placeholder secrets
- [x] Set up GitHub Actions CI pipeline (lint → test → build → push ECR)
- [ ] Connect ArgoCD to staging namespace
- [x] Create working `docker-compose.yml` for all local services
- [x] Configure Prometheus + Grafana (basic dashboards)
- [x] Configure Jaeger for distributed tracing

### Backend Team Lead
- [ ] Initialize monorepo structure (Poetry workspaces + pnpm workspace)
- [ ] Scaffold `libs/python-shared`:
  - [ ] Pydantic models: `CveRecord`, `AffectedPackage`, Kafka event schemas
  - [ ] Kafka producer/consumer base classes
  - [ ] SQLAlchemy async session factory
  - [ ] Redis async client wrapper
  - [ ] Auth middleware (JWT + API key)
  - [ ] OpenTelemetry setup helper
- [ ] Scaffold `libs/scoring-engine` with formula stub
- [ ] Set up Alembic + write initial migration (all tables from `05-database-schema.md`)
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
- [ ] Write team coding standards doc in `docs/contributing.md`

---

## PHASE 1: CVE Ingestion + npm Resolver (Weeks 3–4)

### CVE Ingestion Service (Backend)
- [ ] Implement NVD API client (`services/cve_ingestion/services/nvd_client.py`)
  - [ ] `GET /rest/json/cves/2.0` with `lastModStartDate` filter
  - [ ] Pagination handling (NVD returns 2,000 per page)
  - [ ] Retry with exponential backoff on 503/429
- [ ] Implement OSV webhook endpoint (`POST /webhooks/osv`)
- [ ] Implement GitHub Advisory GraphQL feed parser
- [ ] Implement CVE normalizer (NVD → `CveRecord`)
- [ ] Implement deduplication logic (upsert by `cve_id`)
- [ ] Implement Kafka producer (publish to `cve.raw`)
- [ ] Implement S3 archival of raw responses
- [ ] Set up APScheduler jobs (NVD: 15 min, GHSA: 30 min)
- [ ] Add health check + readiness endpoints
- [ ] Write unit tests (normalizer, deduplication, version parser) — target 90% coverage
- [ ] Write integration tests (NVD poll → PostgreSQL → Kafka)
- [ ] Write Dockerfile + K8s deployment manifest

### npm Resolver Service (Backend)
- [ ] Implement Kafka consumer for `cve.raw` (npm filter)
- [ ] Implement npm Registry API client with token auth
- [ ] Implement libraries.io reverse dependency lookup
- [ ] Implement BFS dependency tree traversal (max depth 10)
- [ ] Implement semver version range overlap checker
- [ ] Implement GitHub code search API client (find repos with `package.json` containing package)
- [ ] Implement Neo4j graph writer (Package, Repository nodes + DEPENDS_ON, USES, AFFECTS edges)
- [ ] Implement Redis cache for package trees (24h TTL)
- [ ] Implement Kafka producer (publish to `dependency.resolved`)
- [ ] Write unit tests (semver checker, BFS traversal) — 90% coverage
- [ ] Write integration tests (npm registry → Neo4j write → Kafka publish)
- [ ] Write Dockerfile + K8s deployment manifest

### Dependency Coordinator (Backend)
- [ ] Implement Kafka consumer for `cve.raw`
- [ ] Route packages to npm/PyPI/Maven resolver topics
- [ ] Track resolution status per CVE in PostgreSQL
- [ ] Write unit + integration tests

### Scoring Engine Library (ML/AI)
- [ ] Implement `depth_factor()`, `context_multiplier()`, `popularity_factor()` functions
- [ ] Implement `compute_score()` with full formula
- [ ] Implement `_score_to_tier()` classification
- [ ] Write 20+ unit tests including property-based tests (Hypothesis)
- [ ] Validate against 20 manual expert-scored CVE-repo pairs (target r ≥ 0.85)

### Platform
- [ ] Add Grafana alert: CVE ingestion lag > 20 min → PagerDuty
- [ ] Add Grafana panel: Kafka `cve.raw` consumer lag

### Phase 1 Milestone Verification
- [ ] Manually trigger NVD poll; CVE appears in DB within 15 min
- [ ] `lodash@<4.17.21` resolves with > 1,000 affected repos in Neo4j
- [ ] `dependency.resolved` event appears in Kafka

---

## PHASE 2: PyPI + Maven Resolvers + Graph Enrichment (Weeks 5–6)

### PyPI Resolver Service (Backend)
- [ ] Implement Kafka consumer for `cve.raw` (PyPI filter)
- [ ] Implement PyPI JSON API client (`/pypi/{package}/json`)
- [ ] Implement libraries.io PyPI reverse dependency lookup
- [ ] Implement PEP 508 version specifier parser
- [ ] Implement `setup.py` / `pyproject.toml` / `requirements.txt` parser
- [ ] Handle `extras_require` and `tests_require` dependency types
- [ ] Implement Neo4j graph writer (reuse shared pattern)
- [ ] Implement Redis cache + rate limiting
- [ ] Implement Kafka publish to `dependency.resolved`
- [ ] Write unit tests (PEP 508 parser edge cases) — 90% coverage
- [ ] Write integration tests
- [ ] Write Dockerfile + K8s manifest

### Maven Resolver Service (Backend / Java)
- [ ] Implement Kafka consumer (Spring Kafka)
- [ ] Implement Maven Central Search API client
- [ ] Implement POM XML parser (dependencies + dependencyManagement + BOM imports)
- [ ] Implement Maven version range parser (e.g., `[1.0,2.0)`)
- [ ] Handle all dependency scopes: compile, runtime, test, provided, import
- [ ] Implement Neo4j graph writer (Bolt driver for Java)
- [ ] Implement Redis caching (Lettuce client)
- [ ] Implement Kafka publish to `dependency.resolved`
- [ ] Write JUnit 5 unit tests — 90% coverage
- [ ] Write integration tests with Testcontainers
- [ ] Write Dockerfile + K8s manifest

### Repository Discovery Enhancement (Backend)
- [ ] Support manifest file detection for `requirements.txt`, `setup.py`, `pom.xml`, `build.gradle`
- [ ] Implement version spec overlap verification for PyPI specs
- [ ] Implement version spec overlap verification for Maven ranges
- [ ] Enrich repository metadata from GitHub API (stars, language, archive status, fork)
- [ ] Update `repositories` table with enriched metadata
- [ ] Handle GitHub search API pagination (1,000 result limit per query, use date windowing)

### Platform
- [ ] Add Neo4j read replica (query load separation)
- [ ] Create Neo4j indexes: `pkg_lookup`, `repo_url`, `cve_id`
- [ ] Add Grafana panels: resolution time P95 per ecosystem

### Phase 2 Milestone Verification
- [ ] `requests@<2.32.0` (PyPI) resolves with > 500 affected repos
- [ ] Log4j Maven CVE resolves with > 200 affected Java repos
- [ ] All 3 resolvers complete in < 60 sec for < 1,000 direct dependents (P95)
- [ ] Neo4j path query returns correct chains for known repo-CVE pairs

---

## PHASE 3: Scoring Engine + Impact Analysis (Weeks 7–8)

### Impact Analyzer Service (Backend + ML/AI)
- [ ] Implement Kafka consumer for `dependency.resolved`
- [ ] Implement Neo4j path query: find dependency depth for each repo-CVE pair
- [ ] Implement context type extraction from dependency manifest (runtime vs. dev)
- [ ] Implement download count fetch from Redis (populated by resolvers)
- [ ] Integrate `libs/scoring-engine` `compute_score()` function
- [ ] Persist all 4 scoring factors + final score to `affected_repositories` table
- [ ] Cache scores in Redis (1h TTL)
- [ ] Publish Critical + High repos to `impact.scored` Kafka topic (immediate)
- [ ] Schedule batch job for Medium + Low repos (nightly, 2 AM UTC)
- [ ] Implement score recalculation trigger (on CVSS update Kafka event)
- [ ] Write unit tests for each pipeline step
- [ ] Write integration tests (full: Kafka event → DB record with score)
- [ ] Write Dockerfile + K8s manifest + Celery worker config

### API Gateway — Scoring Endpoints (Backend)
- [ ] `GET /api/v1/cves/{cve_id}/affected-repos` with pagination + sort by score
- [ ] `GET /api/v1/repos/{owner}/{name}/vulnerabilities`
- [ ] `PATCH /api/v1/repos/{owner}/{name}/vulnerabilities/{cve_id}` (maintainer status update)
- [ ] Wire up PostgreSQL queries with SQLAlchemy async
- [ ] Add Redis response caching (5 min TTL for CVE detail)
- [ ] Write integration tests for each endpoint

### Phase 3 Milestone Verification
- [ ] Score computed for all affected repos within 10 min of dependency resolution
- [ ] Formula validated: run 20 test cases from `08-scoring-engine-spec.md`, all pass
- [ ] All 4 scoring factors stored in `affected_repositories` table
- [ ] `impact.scored` events appear in Kafka for Critical/High repos
- [ ] API returns correctly sorted paginated results

---

## PHASE 4: LLM Patch Drafter + Issue Creator (Weeks 9–10)

### Patch Drafter Service (ML/AI)
- [ ] Implement Kafka consumer for `impact.scored` (Critical + High)
- [ ] Implement LangChain + GPT-4o-mini integration
- [ ] Write system prompt (security researcher persona, few-shot examples)
- [ ] Write per-ecosystem user prompt templates (npm/PyPI/Maven variants)
- [ ] Implement output validation (must contain: CVE ID, dep path, remediation, fix version)
- [ ] Implement cache by (CVE ID + dep path hash) — 7-day Redis TTL
- [ ] Implement fallback template system (all ecosystems + all tiers)
- [ ] Implement cost tracking (log LLM cost per call)
- [ ] Implement hard rate limit: 1,000 LLM calls/day
- [ ] Publish to `notifications.out` Kafka topic
- [ ] Write unit tests for prompt rendering + output validation
- [ ] Write integration tests (Kafka event → LLM call → Kafka publish)
- [ ] Write Dockerfile + K8s manifest

### Issue Creator Service (Backend)
- [ ] Implement Kafka consumer for `notifications.out`
- [ ] Implement opt-out registry check (Redis cache → PostgreSQL fallback)
- [ ] Implement duplicate check (`issued_notifications` table + GitHub issue search)
- [ ] Implement GitHub REST API client (create issue endpoint)
- [ ] Implement token pool with round-robin rotation (up to 10 tokens)
- [ ] Implement rate limit management (parse `X-RateLimit-*` headers, respect `Retry-After`)
- [ ] Implement retry logic: exponential backoff, max 3 retries
- [ ] Implement `issued_notifications` table writes (success + failure)
- [ ] Implement audit log entry per issue creation
- [ ] Implement DLQ handling (failed → `notifications.dlq`, retry after 1h)
- [ ] Write unit tests (duplicate check, rate limit logic)
- [ ] Write integration tests (Kafka event → GitHub issue created → DB record)
- [ ] Write Dockerfile + K8s manifest

### API Gateway — Opt-Out + Notification Endpoints (Backend)
- [ ] Implement GitHub OAuth 2.0 flow (authorization code)
- [ ] `POST /opt-out` — register opt-out (GitHub OAuth required)
- [ ] `DELETE /opt-out` — reverse opt-out
- [ ] `GET /opt-out` — list opt-outs for authenticated user
- [ ] `GET /api/v1/notifications` — paginated notification history
- [ ] `POST /api/v1/notifications/{id}/retry` — queue failed notification for retry
- [ ] Write integration tests for all opt-out + notification endpoints

### Phase 4 Milestone Verification
- [ ] End-to-end: manually trigger CVE → GitHub issue appears within 45 min
- [ ] LLM issue text includes: CVE ID, dep path, CVSS, fix version, remediation command
- [ ] Opted-out test repos receive no issues (test with 3 repos)
- [ ] No duplicate issues after 5 retry attempts to same repo-CVE pair
- [ ] Audit log records each creation with timestamp, repo, issue URL

---

## PHASE 5: Dashboard MVP + Public API (Weeks 11–12)

### Frontend — All Pages (Frontend Team)
- [ ] **Home / Landing Page**: hero, live stats counter, recent CVE feed
- [ ] **Dashboard**: stat cards (CVEs/24h, Critical findings, Issues sent), recent CVEs, SSE feed
- [ ] **CVE List**: paginated table, all filters (ecosystem, severity, date, text search), URL-reflected filters
- [ ] **CVE Detail**: summary, CVSS badge, affected packages, affected repos table (sortable), Export CSV/JSON button
- [ ] **Dependency Graph**: Cytoscape.js visualization (node size = popularity, edge color = dep type), pan/zoom, node click drill-down
- [ ] **Package Detail**: CVE history, dependents list, version timeline
- [ ] **Repo Detail**: CVE exposure history, notification history, maintainer status toggle
- [ ] **Notification History**: paginated list, filter by status/CVE/date, retry button
- [ ] **Opt-Out Page**: GitHub OAuth flow, repo list, toggle per-repo/per-org
- [ ] **API Key Management**: create, list (with prefix only), revoke
- [ ] **Docs Page**: embed OpenAPI UI (Swagger/Redoc)
- [ ] Implement dark mode (CSS custom property toggle)
- [ ] Implement responsive layout (desktop + tablet)
- [ ] Add SSE connection to dashboard for real-time CVE feed
- [ ] Add error boundaries to all pages
- [ ] Add Sentry SDK for error tracking
- [ ] Run Lighthouse: score ≥ 90 on dashboard and CVE list

### API Gateway — Remaining Endpoints (Backend)
- [ ] `GET /api/v1/cves` with all filters + full-text search
- [ ] `GET /api/v1/cves/{cve_id}` with counts by tier
- [ ] `POST /api/v1/cves` (manual CVE submission, auth required)
- [ ] `GET /api/v1/packages/{ecosystem}/{name}` + dependents + CVEs
- [ ] `GET /api/v1/repos/{owner}/{name}` + vulnerabilities
- [ ] `POST /api/v1/api-keys` — create key (show once)
- [ ] `GET /api/v1/api-keys` — list (prefix only)
- [ ] `DELETE /api/v1/api-keys/{id}` — revoke
- [ ] `POST /api/v1/exports` — async export job creation
- [ ] `GET /api/v1/exports/{id}` — status + pre-signed S3 URL
- [ ] SSE endpoint for real-time CVE feed
- [ ] Rate limiting: Redis counter per API key per hour
- [ ] OpenAPI spec auto-generated at `/api/docs`
- [ ] Run `make gen-api-client` to generate TypeScript API client for dashboard

### Phase 5 Milestone Verification
- [ ] Dashboard loads < 2 sec (P95) with 1,000 CVE records
- [ ] CVE detail with 10,000 affected repos paginates and sorts correctly
- [ ] Dependency graph renders < 3 sec for 500-node graph
- [ ] Rate limit: 1,001st API request returns 429
- [ ] CSV export for 10,000 rows completes < 30 sec
- [ ] WCAG 2.1 AA passes for login and CVE list pages

---

## PHASE 6: Beta Launch + Hardening (Weeks 13–14)

### Infrastructure (Platform Team)
- [ ] Provision production EKS cluster (6 nodes: t3.large + t3.xlarge)
- [ ] Configure Multi-AZ RDS with automated failover and PITR
- [ ] Set up CloudFront CDN for React SPA static assets
- [ ] Configure AWS WAF rules on API Gateway (rate limiting, bot detection, OWASP managed rules)
- [ ] Configure production Confluent Kafka (3 brokers, 7-day retention, replication factor 3)
- [ ] Set up External Secrets Operator (ESO) for all namespaces
- [ ] Configure PagerDuty: all critical alerts wired up
- [ ] Write runbooks for all 7 alert types
- [ ] Run disaster recovery drill (simulate RDS failover)
- [ ] Obtain SSL/TLS certificates for `odepm.io`, `api.odepm.io`, `staging.odepm.io`
- [ ] Set up status page (`status.odepm.io`)

### Backend Hardening (Backend Team)
- [ ] Run k6 load test: 1,000 concurrent API users → all P95 < 500 ms
- [ ] Run k6 throughput test: 500K Kafka events/day simulation
- [ ] Review PostgreSQL slow query log → add missing indexes
- [ ] Verify Redis cache hit rate > 85%
- [ ] OWASP ZAP scan on API Gateway → fix all HIGH findings
- [ ] Security penetration test checklist (from `12-testing-strategy.md` §6.5)
- [ ] Implement hard rate limit on LLM calls: 1,000/day with circuit breaker

### Frontend Hardening (Frontend Team)
- [ ] Lighthouse audit: performance, accessibility, SEO — all ≥ 90
- [ ] Add Open Graph meta tags for all pages
- [ ] Add `robots.txt` and `sitemap.xml`
- [ ] Verify Sentry integration captures all unhandled errors
- [ ] Add privacy-respecting analytics (Plausible or Fathom)

### ML/AI Hardening (ML/AI Team)
- [ ] Build LLM cost monitoring Grafana dashboard
- [ ] Alert: LLM spend > $80/day → Slack warning
- [ ] Verify fallback template covers all 3 ecosystems × 4 severity tiers = 12 templates
- [ ] A/B test LLM-generated vs. template issues with 5 beta maintainers

### Beta Launch
- [ ] Onboard 10 beta users (5 security analysts + 5 maintainers)
- [ ] Create in-app feedback form (Canny or Typeform embed)
- [ ] Configure `support@odepm.io` email with Zendesk/Linear routing
- [ ] Publish Privacy Policy + Terms of Service
- [ ] Create product launch blog post (dev.to / Medium)
- [ ] Submit to Hacker News "Show HN"

### Phase 6 Final Verification
- [ ] Zero Critical security findings from pen test
- [ ] System handles 500K Kafka events/day without queue buildup (queue depth < 1,000 at steady state)
- [ ] P95 API response < 500 ms under 1,000 concurrent users
- [ ] Dashboard Lighthouse performance ≥ 90
- [ ] 10 beta users onboarded and active
- [ ] All PagerDuty alerts wired and tested with a fire drill

---

## POST-MVP BACKLOG (Prioritized)

### Q1 After Launch
- [ ] Go modules resolver (ecosystem parity)
- [ ] Cargo (Rust) resolver
- [ ] Call-graph reachability for npm (CodeQL integration)
- [ ] EPSS score integration in scoring engine
- [ ] Private repository scanning (GitHub App OAuth)

### Q2 After Launch
- [ ] Automated PR generation (dependency bump)
- [ ] Webhook delivery for enterprise users
- [ ] SBOM export (CycloneDX 1.5 + SPDX 2.3)
- [ ] GitLab issue creator support
- [ ] Multi-language issue text (Spanish, Japanese)

### Q3 After Launch
- [ ] NuGet (C#/.NET) resolver
- [ ] Enterprise SSO / SAML 2.0
- [ ] Multi-region deployment (US + EU)
- [ ] Org-level aggregated risk report (PDF export)
- [ ] Slack / Teams notification channel integration

---

*Last updated: 2026-04-18*

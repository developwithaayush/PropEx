# ─── ODEPM Makefile ──────────────────────────────────────────────────────────
# Run `make help` to see all available commands.

.PHONY: help setup docker-up docker-down docker-logs migrate migrate-create \
        seed test test-cve lint type-check ci clean

PYTHON   := python
PIP      := pip
SERVICE  := services/cve-ingestion

# ── Help ─────────────────────────────────────────────────────────────────────
help:
	@echo ""
	@echo "ODEPM Development Commands"
	@echo "─────────────────────────────────────────"
	@echo "  make setup          Install all dependencies"
	@echo "  make docker-up      Start all Docker services (detached)"
	@echo "  make docker-down    Stop all Docker services"
	@echo "  make docker-logs    Tail logs from all services"
	@echo "  make migrate        Run pending Alembic migrations"
	@echo "  make migrate-create name=<n>  Create a new migration"
	@echo "  make seed           Seed the database with sample CVEs"
	@echo "  make test           Run all tests"
	@echo "  make test-cve       Run cve-ingestion tests only"
	@echo "  make lint           Run linters (black, flake8)"
	@echo "  make type-check     Run mypy"
	@echo "  make ci             Full CI pipeline (lint + type-check + test)"
	@echo "  make clean          Remove __pycache__ and .pyc files"
	@echo ""

# ── Setup ────────────────────────────────────────────────────────────────────
setup:
	@echo "Installing Python dependencies..."
	$(PIP) install poetry
	cd libs/python-shared && poetry install --no-interaction
	cd $(SERVICE) && poetry install --no-interaction
	@echo ""
	@echo "Copying .env.example files..."
	@if not exist ".env" copy .env.example .env
	@if not exist "$(SERVICE)\.env" copy $(SERVICE)\.env.example $(SERVICE)\.env
	@echo ""
	@echo "Starting Docker services..."
	docker compose up -d
	@echo ""
	@echo "Waiting for PostgreSQL to be ready..."
	@timeout /t 10
	@echo "Running initial migrations..."
	$(MAKE) migrate
	@echo ""
	@echo "✅ Setup complete! Run 'make docker-up' to start services."

# ── Docker ───────────────────────────────────────────────────────────────────
docker-up:
	docker compose up -d
	@echo "Services started. Access:"
	@echo "  Kafka UI:    http://localhost:8080"
	@echo "  Neo4j:       http://localhost:7474"
	@echo "  Grafana:     http://localhost:3000  (admin/admin)"
	@echo "  Prometheus:  http://localhost:9090"
	@echo "  MinIO:       http://localhost:9001  (propex_admin/propex_password)"
	@echo "  Jaeger UI:   http://localhost:16686"

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

# ── Database ─────────────────────────────────────────────────────────────────
migrate:
	alembic upgrade head

migrate-create:
	alembic revision --autogenerate -m "$(name)"

seed:
	$(PYTHON) scripts/seed-db.py

# ── Testing ──────────────────────────────────────────────────────────────────
test:
	cd $(SERVICE) && $(PYTHON) -m pytest tests/ -v --tb=short

test-cve:
	cd $(SERVICE) && $(PYTHON) -m pytest tests/unit/ -v

# ── Linting ──────────────────────────────────────────────────────────────────
lint:
	$(PYTHON) -m black --check libs/ services/
	$(PYTHON) -m flake8 libs/ services/ --max-line-length=100 --extend-ignore=E203

format:
	$(PYTHON) -m black libs/ services/

type-check:
	$(PYTHON) -m mypy libs/python-shared/odepm_common services/cve-ingestion/src \
		--ignore-missing-imports --no-strict-optional

# ── CI ───────────────────────────────────────────────────────────────────────
ci: lint type-check test
	@echo "✅ CI pipeline passed!"

# ── Cleanup ──────────────────────────────────────────────────────────────────
clean:
	find . -type d -name __pycache__ -exec rmdir /s /q {} + 2>NUL || true
	find . -name "*.pyc" -delete 2>NUL || true
	@echo "Cleaned up build artifacts"

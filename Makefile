# podcast-agent Makefile. Run `make` to see all targets.
# Recipes must be indented with tabs, not spaces.

# podman locally; the server uses docker (make up ENGINE=docker).
ENGINE ?= podman
# The compose file lives in deploy/; the repo root stays the project directory, so .env resolves.
COMPOSE ?= $(ENGINE) compose -f deploy/docker-compose.yml --project-directory .
# make up RESEARCH=4 MAILER=2 FAKE_APIS=true: copies per worker, and fake APIs for load tests.
# TTS stays 1 copy with the real Gnani API (20 WebSockets at once per account); more only with FAKE_APIS=true.
# RESEARCH_CONCURRENCY=16 / TTS_CONCURRENCY=16 / MAILER_CONCURRENCY=4: messages each copy handles at once.
RESEARCH ?= 1
TTS ?= 1
MAILER ?= 1
FAKE_APIS ?= false
RESEARCH_CONCURRENCY ?= 16
TTS_CONCURRENCY ?= 16
MAILER_CONCURRENCY ?= 4

.DEFAULT_GOAL := help
.PHONY: help up build db storage mq monitoring down migrate run-api run-scheduler run-research run-tts run-mailer run-frontend test eval eval-articles lint

help: ## Show this list
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-10s\033[0m %s\n", $$1, $$2}'

up: build ## Build and start everything; RESEARCH=N TTS=N MAILER=N FAKE_APIS=true|false, *_CONCURRENCY=N
	FAKE_APIS=$(FAKE_APIS) RESEARCH_CONCURRENCY=$(RESEARCH_CONCURRENCY) TTS_CONCURRENCY=$(TTS_CONCURRENCY) \
	MAILER_CONCURRENCY=$(MAILER_CONCURRENCY) $(COMPOSE) up -d \
		--scale research=$(RESEARCH) --scale tts=$(TTS) --scale mailer=$(MAILER)

build: ## Build the app and frontend images
	$(ENGINE) build -f deploy/app.Dockerfile -t localhost/podcast-agent-app .
	$(ENGINE) build -f deploy/frontend.Dockerfile -t localhost/podcast-agent-frontend .

db: ## Start Postgres (localhost:5433), wait until it accepts connections
	$(COMPOSE) up -d db
	@# Waits from the host: exec-based healthchecks fail under this rootless podman (crun oom_score_adj)
	uv run python -m podcast_agent.common.wait_for_db

storage: ## Start MinIO (S3 API localhost:9000, console localhost:9001)
	$(COMPOSE) up -d storage

mq: ## Start RabbitMQ (management UI on localhost:15672)
	$(COMPOSE) up -d mq

monitoring: ## Start Prometheus (localhost:9090) and Grafana (localhost:3001)
	$(COMPOSE) up -d prometheus grafana

down: ## Stop all services, or one: SERVICE=db (data is kept)
	$(COMPOSE) down $(SERVICE)

migrate: ## Apply DB migrations
	uv run alembic -c podcast_agent/api/alembic.ini upgrade head

run-api: ## Run the API with reload (localhost:8000, docs at /docs)
	uv run uvicorn podcast_agent.api.main:app --reload

run-scheduler: ## Run the scheduler (queues due work every 30 s)
	uv run python -m podcast_agent.scheduler

run-research: ## Run a research worker; FAKE_APIS=true for no API calls
	FAKE_APIS=$(FAKE_APIS) uv run python -m podcast_agent.research

run-tts: ## Run the TTS worker (one copy only); FAKE_APIS=true for no API calls
	FAKE_APIS=$(FAKE_APIS) uv run python -m podcast_agent.tts

run-mailer: ## Run a mailer; FAKE_APIS=true logs instead of sending
	FAKE_APIS=$(FAKE_APIS) uv run python -m podcast_agent.mailer

run-frontend: ## Run the Next.js dev server (localhost:3000, forwards /api to run-api)
	cd podcast_agent/frontend && npm run dev

test: db ## Run the tests (the API tests use a separate database on the local Postgres)
	uv run pytest

eval-articles: ## Save articles for `make eval` (real APIs, run once)
	uv run python -m evals.run articles

eval: ## Score the scripts the writer makes (real LLM calls, not part of the tests)
	uv run python -m evals.run

lint: ## Lint and format check
	uv run ruff check . && uv run ruff format --check .

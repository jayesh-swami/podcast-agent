import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response
from prometheus_client import CONTENT_TYPE_LATEST, REGISTRY, generate_latest
from sqlalchemy import text

from podcast_agent.api.errors import add_error_handling
from podcast_agent.api.metrics import EpisodeCollector
from podcast_agent.api.routes import auth, briefings, episodes
from podcast_agent.api.settings import settings
from podcast_agent.common.db.session import engine
from podcast_agent.common.storage import AudioStorage


@asynccontextmanager
async def lifespan(app: FastAPI):
    # One storage client for the app's lifetime; boto3 clients are thread-safe.
    app.state.storage = AudioStorage(settings)
    app.state.storage.ensure_bucket()
    yield


app = FastAPI(
    title="podcast-agent",
    summary="Daily research briefings delivered as podcasts.",
    lifespan=lifespan,
)
add_error_handling(app)
app.include_router(auth.router)
app.include_router(briefings.router)
app.include_router(episodes.router)

REGISTRY.register(EpisodeCollector())

# Prometheus scrapes /metrics every 5 s, which would bury the other requests in the log
logging.getLogger("uvicorn.access").addFilter(
    lambda record: '"GET /metrics HTTP/1.1" 200' not in record.getMessage()
)


@app.get("/health")
def health():
    """Liveness: the process is up."""
    return {"status": "ok"}


@app.get("/ready")
def ready():
    """Readiness: Postgres answers."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:
        raise HTTPException(status_code=503, detail="database unreachable") from exc
    return {"status": "ready"}


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    """Prometheus scrapes this. The frontend also forwards it as /api/metrics; it holds
    only counts and timings, no user data."""
    return Response(generate_latest(REGISTRY), media_type=CONTENT_TYPE_LATEST)

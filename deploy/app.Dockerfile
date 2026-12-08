# One image for every Python service: api, scheduler, research, tts, mailer.
# Compose picks the service with `command`. Build from the repo root.
FROM docker.io/library/python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13 /uv /bin/uv
# Use the image's Python instead of downloading one.
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Dependencies first, so code changes don't re-download them.
COPY pyproject.toml uv.lock .python-version README.md ./
RUN uv sync --locked --no-default-groups --group api --group research --no-install-project

COPY podcast_agent podcast_agent
RUN uv sync --locked --no-default-groups --group api --group research

# The API: bring the schema up to date, then serve. 0.0.0.0 is inside the container only.
CMD ["sh", "-c", "uv run --no-sync alembic -c podcast_agent/api/alembic.ini upgrade head && exec uv run --no-sync uvicorn podcast_agent.api.main:app --host 0.0.0.0 --port 8000"]

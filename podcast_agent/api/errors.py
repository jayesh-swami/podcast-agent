"""What happens when a request fails: the global error handlers, and a count of every
failed request for Prometheus (Grafana emails when it goes up, see deploy/grafana)."""

import logging

from fastapi import FastAPI, Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from prometheus_client import Counter

logger = logging.getLogger("api")

FAILED_REQUESTS = Counter(
    "podcast_failed_requests", "Requests answered with 400 or above", ["method", "path", "status"]
)


def add_error_handling(app: FastAPI) -> None:
    app.middleware("http")(count_failures)
    app.exception_handler(Exception)(on_crash)
    app.exception_handler(RequestValidationError)(on_rejected_input)


async def count_failures(request: Request, call_next) -> Response:
    """Runs around every request."""
    try:
        response = await call_next(request)
    except Exception:
        _count(request, 500)
        raise  # on to on_crash
    if response.status_code >= 400:
        _count(request, response.status_code)
    return response


def _count(request: Request, status: int) -> None:
    # The route, /briefings/{briefing_id}, not the URL: each label value is a new series
    route = request.scope.get("route")
    path = route.path if route else "unknown"
    # 401 is also how the frontend learns to show the sign-in page. Only a failed sign-in
    # is a failure, not every visitor who isn't signed in.
    if status == 401 and path != "/auth/login":
        return
    FAILED_REQUESTS.labels(request.method, path, status).inc()


async def on_crash(request: Request, exc: Exception) -> Response:
    """Any exception nothing else caught. uvicorn logs the traceback."""
    return JSONResponse(
        {"detail": "Something went wrong on our side. Please try again."}, status_code=500
    )


async def on_rejected_input(request: Request, exc: RequestValidationError) -> Response:
    """FastAPI's usual 422, plus a log line. Not the value: it may be a password."""
    for error in exc.errors():
        logger.warning(
            "422 %s %s: %r %r", request.method, request.url.path, error["loc"], error["msg"]
        )
    return await request_validation_exception_handler(request, exc)

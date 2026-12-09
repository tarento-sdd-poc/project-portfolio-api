"""App factory: error handlers, 10 s timeout, access-log filter, module routers."""
import asyncio
import importlib
import logging
import pkgutil
import re

from fastapi import APIRouter, FastAPI, Request

import portfolio.api as api_pkg
from portfolio.config import load_settings
from portfolio.errors import error_response, install_error_handlers

_SEARCH_QS = re.compile(r"(/api/v1/search)\?[^\s\"]*")


class DropSearchQueryFilter(logging.Filter):
    """Strip the query string of /api/v1/search so search text never reaches a log line."""

    def filter(self, record: logging.LogRecord) -> bool:
        def clean(v):
            return _SEARCH_QS.sub(r"\1", v) if isinstance(v, str) else v
        record.msg = clean(record.msg)
        if isinstance(record.args, tuple):
            record.args = tuple(clean(a) for a in record.args)
        return True


def _install_access_log_filter() -> None:
    logger = logging.getLogger("uvicorn.access")
    if not any(isinstance(f, DropSearchQueryFilter) for f in logger.filters):
        logger.addFilter(DropSearchQueryFilter())


def _module_routers() -> list[APIRouter]:
    routers = []
    for m in pkgutil.iter_modules(api_pkg.__path__):
        router = getattr(importlib.import_module(f"portfolio.api.{m.name}"), "router", None)
        if router is not None:
            routers.append(router)
    return routers


def create_app(extra_routers: list[APIRouter] | None = None) -> FastAPI:
    app = FastAPI(title="Project portfolio API")
    install_error_handlers(app)
    _install_access_log_filter()

    @app.middleware("http")
    async def timeout_guard(request: Request, call_next):
        limit = load_settings().request_timeout_s
        try:
            return await asyncio.wait_for(call_next(request), timeout=limit)
        except asyncio.TimeoutError:
            return error_response(504, "timeout", "request timed out", retryable=True)

    health = APIRouter(prefix="/api/v1")

    @health.get("/health")
    def health_probe():
        return {"status": "ok"}

    app.include_router(health)
    for router in _module_routers() + list(extra_routers or []):
        app.include_router(router)
    return app

"""TSK-W1-03: error body shape, 401s, 504 timeout, app factory, log filter."""
import asyncio
import logging

import pytest
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient

from portfolio.auth import mint_token
from portfolio.errors import ApiError
from portfolio.main import create_app

KEY = "k"


@pytest.fixture(autouse=True)
def env(monkeypatch):
    monkeypatch.setenv("AUTH_TOKEN_KEY", KEY)
    monkeypatch.setenv("REQUEST_TIMEOUT_S", "1")


def make_client(router=None):
    app = create_app(extra_routers=[router] if router else None)
    return TestClient(app, raise_server_exceptions=False)


def hdr(sub="alice", key=KEY, ttl_s=60):
    return {"Authorization": f"Bearer {mint_token(sub, key, ttl_s=ttl_s)}"}


def assert_shape(body):
    assert {"code", "message", "retryable"} <= set(body)
    assert set(body) <= {"code", "message", "retryable", "fields"}


def probe_router():
    from portfolio.auth import current_identity
    r = APIRouter(prefix="/api/v1")

    @r.get("/whoami")
    def whoami(who: str = Depends(current_identity)):
        return {"who": who}

    @r.get("/slow")
    async def slow(who: str = Depends(current_identity)):
        await asyncio.sleep(3)
        return {"data": [1]}

    @r.get("/boom")
    def boom(who: str = Depends(current_identity)):
        raise ApiError(409, "record_changed", "changed", retryable=False)

    @r.get("/unavailable")
    def unavailable(who: str = Depends(current_identity)):
        raise ApiError(503, "unavailable", "store down", retryable=True)

    return r


def test_health_needs_no_token():
    assert make_client().get("/api/v1/health").status_code == 200


@pytest.mark.parametrize("headers", [
    {}, {"Authorization": "Bearer junk"}, hdr(key="wrong"), hdr(ttl_s=-5),
    {"Authorization": "Basic abc"},
])
def test_unauthenticated_is_401(headers):
    r = make_client(probe_router()).get("/api/v1/whoami", headers=headers)
    assert r.status_code == 401
    body = r.json()
    assert body["code"] == "unauthenticated" and body["retryable"] is False
    assert_shape(body)


def test_valid_token_passes():
    r = make_client(probe_router()).get("/api/v1/whoami", headers=hdr())
    assert r.status_code == 200 and r.json() == {"who": "alice"}


def test_unknown_route_has_error_shape():
    r = make_client().get("/api/v1/nope", headers=hdr())
    assert r.status_code == 404
    assert_shape(r.json())


def test_api_error_shapes():
    c = make_client(probe_router())
    r = c.get("/api/v1/boom", headers=hdr())
    assert r.status_code == 409 and r.json()["code"] == "record_changed"
    assert_shape(r.json())
    r = c.get("/api/v1/unavailable", headers=hdr())
    assert r.status_code == 503 and r.json()["retryable"] is True


def test_timeout_is_504_without_data():
    r = make_client(probe_router()).get("/api/v1/slow", headers=hdr())
    assert r.status_code == 504
    body = r.json()
    assert body["code"] == "timeout" and body["retryable"] is True
    assert "data" not in body
    assert_shape(body)


def test_create_app_includes_every_api_module_router():
    import importlib
    import pkgutil
    from fastapi import FastAPI
    import portfolio.api as api
    ref = FastAPI()
    for m in pkgutil.iter_modules(api.__path__):
        mod = importlib.import_module(f"portfolio.api.{m.name}")
        if hasattr(mod, "router"):
            ref.include_router(mod.router)
    assert set(ref.openapi()["paths"]) <= set(create_app().openapi()["paths"])


def test_access_log_drops_search_query_string():
    create_app()
    logger = logging.getLogger("uvicorn.access")
    rec = logging.LogRecord(
        "uvicorn.access", logging.INFO, "", 0, '%s - "%s %s HTTP/%s" %d',
        ("127.0.0.1:1", "GET", "/api/v1/search?q=Acme%20Bank&domain=x", "1.1", 200), None)
    assert all(f.filter(rec) for f in logger.filters)
    assert "Acme" not in rec.getMessage()
    assert "/api/v1/search" in rec.getMessage()
    other = logging.LogRecord(
        "uvicorn.access", logging.INFO, "", 0, '%s - "%s %s HTTP/%s" %d',
        ("127.0.0.1:1", "GET", "/api/v1/projects/P?x=1", "1.1", 200), None)
    for f in logger.filters:
        f.filter(other)
    assert "x=1" in other.getMessage()


def test_create_app_twice_installs_filter_once():
    create_app(); create_app()
    n = len([f for f in logging.getLogger("uvicorn.access").filters
             if type(f).__name__ == "DropSearchQueryFilter"])
    assert n == 1

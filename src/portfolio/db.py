"""Engine and session helpers (SDC-03). PostgreSQL in production, SQLite in tests."""
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool

from portfolio.config import load_settings


class Base(DeclarativeBase):
    pass


def make_engine(url: str | None = None) -> Engine:
    url = url or load_settings().database_url
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    if url.startswith("sqlite") and url in ("sqlite://", "sqlite:///:memory:"):
        # one shared connection so an in-memory database survives across sessions
        return create_engine(url, poolclass=StaticPool, connect_args={"check_same_thread": False})
    return create_engine(url)


def make_session_factory(engine: Engine) -> sessionmaker:
    return sessionmaker(engine, expire_on_commit=False)

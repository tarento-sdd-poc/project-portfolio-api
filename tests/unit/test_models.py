"""TSK-W1-02: tables exist after alembic upgrade head; constraints hold on SQLite."""
import datetime as dt
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from portfolio.db import Base, make_engine
from portfolio import models

ROOT = Path(__file__).resolve().parents[2]
TABLES = {
    "project", "save_receipt", "directory_person", "directory_membership",
    "sync_state", "usage_event", "usage_write_failure", "reference_list",
    "reference_list_row",
}


@pytest.fixture
def engine():
    e = make_engine("sqlite://")
    Base.metadata.create_all(e)
    return e


def _project(**kw):
    base = dict(project_key="PRJ-1", industry="banking", domain="payments",
                tech_stack=["python"], period_start=dt.date(2026, 1, 1),
                status="active", anonymised_summary="s", is_complete=True, version=1,
                updated_at=dt.datetime(2026, 1, 1))
    base.update(kw)
    return models.Project(**base)


def test_alembic_upgrade_creates_all_tables(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'm.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    cfg = Config(str(ROOT / "alembic.ini"))
    cfg.set_main_option("script_location", str(ROOT / "migrations"))
    command.upgrade(cfg, "head")
    insp = inspect(create_engine(url))
    assert TABLES <= set(insp.get_table_names())
    cols = lambda t: {c["name"] for c in insp.get_columns(t)}
    assert "tier" in cols("usage_event")
    assert "created_at" in cols("save_receipt")
    assert "week" in cols("usage_write_failure")
    assert "version" in cols("project")


def test_metadata_has_all_tables():
    assert TABLES <= set(Base.metadata.tables)


def test_save_receipt_request_id_unique(engine):
    with Session(engine) as s:
        for _ in range(2):
            s.add(models.SaveReceipt(request_id="R", project_key="PRJ-1",
                                     resulting_version=1, created_at=dt.datetime(2026, 1, 1)))
        with pytest.raises(IntegrityError):
            s.commit()


def test_project_key_unique(engine):
    with Session(engine) as s:
        s.add_all([_project(), _project()])
        with pytest.raises(IntegrityError):
            s.commit()


def test_project_version_required_and_stored(engine):
    with Session(engine) as s:
        s.add(_project(version=3))
        s.commit()
        assert s.query(models.Project).one().version == 3
        assert s.query(models.Project).one().tech_stack == ["python"]
    with Session(engine) as s:
        s.add(_project(project_key="PRJ-2", version=None))
        with pytest.raises(IntegrityError):
            s.commit()


def test_usage_event_has_no_user_or_search_text():
    cols = set(models.UsageEvent.__table__.columns.keys())
    assert {"week", "role", "event_type", "tier", "filters", "project_key", "at"} <= cols
    assert not {"user_id", "identity", "q"} & cols

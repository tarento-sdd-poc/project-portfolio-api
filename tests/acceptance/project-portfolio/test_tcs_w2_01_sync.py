"""Acceptance for cases TCS-25, TCS-29, TCS-31, TCS-50 (the directory sync run boundary)."""
import datetime as dt
import json
import logging

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from portfolio import models
from portfolio.db import Base, make_engine
from portfolio.directory import FileDirectoryAdapter
from portfolio.sync import SyncFailed, run_sync

NOW = dt.datetime(2026, 12, 10, 12, 0)


@pytest.fixture
def engine():
    e = make_engine("sqlite://")
    Base.metadata.create_all(e)
    return e


def src(tmp_path, names, file="d.json"):
    p = tmp_path / file
    p.write_text(json.dumps({"people": [{"identity": n, "roles": ["pre_sales"], "projects": []} for n in names]}))
    return FileDirectoryAdapter(str(p))


def state(engine):
    with Session(engine) as s:
        return (sorted(p.identity for p in s.scalars(select(models.DirectoryPerson))),
                s.scalars(select(models.SyncState)).first())


def test_TCS_25_failed_sync_logs_stale_only_when_copy_is_old(engine, tmp_path, caplog):
    run_sync(engine, src(tmp_path, ["a"]), now=NOW)
    bad = FileDirectoryAdapter(str(tmp_path / "unreadable.json"))
    with caplog.at_level(logging.ERROR), pytest.raises(SyncFailed):
        run_sync(engine, bad, now=NOW + dt.timedelta(hours=25))
    assert any("sync.stale" in r.getMessage() for r in caplog.records)
    people, st = state(engine)
    assert people == ["a"] and st.last_success_at == NOW
    caplog.clear()
    with caplog.at_level(logging.ERROR), pytest.raises(SyncFailed):
        run_sync(engine, bad, now=NOW + dt.timedelta(hours=2))
    assert not any("sync.stale" in r.getMessage() for r in caplog.records)


def test_TCS_29_failure_keeps_copy_and_records_error_and_attempt(engine, tmp_path):
    run_sync(engine, src(tmp_path, ["a"]), now=NOW)
    (tmp_path / "bad.json").write_text("{not json")
    at = NOW + dt.timedelta(hours=1)
    with pytest.raises(SyncFailed):
        run_sync(engine, FileDirectoryAdapter(str(tmp_path / "bad.json")), now=at)
    people, st = state(engine)
    assert people == ["a"] and st.last_success_at == NOW
    assert st.last_error and st.last_attempt_at == at


def test_TCS_31_new_snapshot_adds_b_and_removes_a(engine, tmp_path):
    run_sync(engine, src(tmp_path, ["A"]), now=NOW)
    run_sync(engine, src(tmp_path, ["B"], "2.json"), now=NOW)
    assert state(engine)[0] == ["B"]


def test_TCS_50_never_synced_failure_logs_stale_and_records_no_success(engine, tmp_path, caplog):
    with caplog.at_level(logging.ERROR), pytest.raises(SyncFailed):
        run_sync(engine, FileDirectoryAdapter(str(tmp_path / "none.json")), now=NOW)
    assert any("sync.stale" in r.getMessage() for r in caplog.records)
    assert state(engine)[1].last_success_at is None

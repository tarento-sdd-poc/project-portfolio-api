"""TSK-W2-01: directory port, file adapter and the sync command."""
import datetime as dt
import json
import logging

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from portfolio import models
from portfolio.db import Base, make_engine
from portfolio.directory import DirectoryEntry, DirectorySourceError, FileDirectoryAdapter
from portfolio.sync import SyncFailed, main, run_sync

NOW = dt.datetime(2026, 12, 10, 12, 0)


@pytest.fixture
def engine():
    e = make_engine("sqlite://")
    Base.metadata.create_all(e)
    return e


def write(tmp_path, people, name="d.json"):
    p = tmp_path / name
    p.write_text(json.dumps({"people": people}))
    return str(p)


def person(identity, roles=(), projects=()):
    return {"identity": identity, "roles": list(roles), "projects": list(projects)}


def copy(engine):
    with Session(engine) as s:
        people = {p.identity: p.roles for p in s.scalars(select(models.DirectoryPerson))}
        members = {(m.identity, m.project_key) for m in s.scalars(select(models.DirectoryMembership))}
        st = s.scalars(select(models.SyncState)).first()
    return people, members, st


def test_adapter_reads_fixture(tmp_path):
    path = write(tmp_path, [person("a", ["pre_sales"], ["P1"])])
    assert FileDirectoryAdapter(path).fetch_snapshot() == [
        DirectoryEntry("a", {"pre_sales"}, {"P1"})]


def test_adapter_drops_unknown_roles(tmp_path):
    path = write(tmp_path, [person("a", ["pre_sales", "wizard"]), person("b", ["wizard"])])
    snap = {e.identity: e.roles for e in FileDirectoryAdapter(path).fetch_snapshot()}
    assert snap == {"a": {"pre_sales"}, "b": set()}


@pytest.mark.parametrize("content", ["not json", "[]", '{"people": "x"}', '{"people": [{"roles": []}]}'])
def test_adapter_malformed_raises(tmp_path, content):
    p = tmp_path / "bad.json"
    p.write_text(content)
    with pytest.raises(DirectorySourceError):
        FileDirectoryAdapter(str(p)).fetch_snapshot()


def test_adapter_missing_raises(tmp_path):
    with pytest.raises(DirectorySourceError):
        FileDirectoryAdapter(str(tmp_path / "nope.json")).fetch_snapshot()


def test_sync_replaces_copy_and_records_success(engine, tmp_path):
    path = write(tmp_path, [person("a", ["pre_sales"], ["P1", "P2"])])
    run_sync(engine, FileDirectoryAdapter(path), now=NOW)
    people, members, st = copy(engine)
    assert people == {"a": ["pre_sales"]} and members == {("a", "P1"), ("a", "P2")}
    assert st.last_success_at == NOW and st.last_error is None


def test_sync_deletes_person_missing_from_snapshot(engine, tmp_path):
    run_sync(engine, FileDirectoryAdapter(write(tmp_path, [person("a", [], ["P1"])])), now=NOW)
    run_sync(engine, FileDirectoryAdapter(write(tmp_path, [person("b")], "2.json")), now=NOW)
    people, members, _ = copy(engine)
    assert set(people) == {"b"} and members == set()


def test_failure_leaves_copy_and_last_success_and_records_error(engine, tmp_path):
    good = write(tmp_path, [person("a", ["pre_sales"])])
    run_sync(engine, FileDirectoryAdapter(good), now=NOW)
    later = NOW + dt.timedelta(hours=2)
    with pytest.raises(SyncFailed):
        run_sync(engine, FileDirectoryAdapter(str(tmp_path / "missing.json")), now=later)
    people, _, st = copy(engine)
    assert set(people) == {"a"}
    assert st.last_success_at == NOW
    assert st.last_attempt_at == later and st.last_error


def test_failure_when_stale_logs_sync_stale(engine, tmp_path, caplog):
    run_sync(engine, FileDirectoryAdapter(write(tmp_path, [person("a")])), now=NOW)
    with caplog.at_level(logging.ERROR), pytest.raises(SyncFailed):
        run_sync(engine, FileDirectoryAdapter(str(tmp_path / "x.json")),
                 now=NOW + dt.timedelta(hours=25))
    assert [r for r in caplog.records if r.levelno == logging.ERROR and "sync.stale" in r.getMessage()]


def test_failure_when_fresh_does_not_log_sync_stale(engine, tmp_path, caplog):
    run_sync(engine, FileDirectoryAdapter(write(tmp_path, [person("a")])), now=NOW)
    with caplog.at_level(logging.ERROR), pytest.raises(SyncFailed):
        run_sync(engine, FileDirectoryAdapter(str(tmp_path / "x.json")),
                 now=NOW + dt.timedelta(hours=2))
    assert not [r for r in caplog.records if "sync.stale" in r.getMessage()]


def test_failure_never_synced_logs_sync_stale_and_records_no_success(engine, tmp_path, caplog):
    with caplog.at_level(logging.ERROR), pytest.raises(SyncFailed):
        run_sync(engine, FileDirectoryAdapter(str(tmp_path / "x.json")), now=NOW)
    assert [r for r in caplog.records if "sync.stale" in r.getMessage()]
    assert copy(engine)[2].last_success_at is None


def test_main_exit_codes(tmp_path, monkeypatch):
    db = tmp_path / "s.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db}")
    Base.metadata.create_all(make_engine(f"sqlite:///{db}"))
    monkeypatch.setenv("DIRECTORY_PATH", write(tmp_path, [person("a")]))
    assert main([]) == 0
    monkeypatch.setenv("DIRECTORY_PATH", str(tmp_path / "gone.json"))
    assert main([]) != 0


def test_seeded_fixture_loads():
    snap = FileDirectoryAdapter("tests/fixtures/directory.json").fetch_snapshot()
    roles = {r for e in snap for r in e.roles}
    assert roles == {"pre_sales", "delivery_leadership", "product_owner", "app_admin"}

"""TSK-W2-03: usage recorder and retention purge."""
import datetime as dt
import logging

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from portfolio import models
from portfolio.db import Base, make_engine
from portfolio.purge import main as purge_main, purge
from portfolio.usage import UsageEvent, iso_week, record_event, viewer_role

NOW = dt.datetime(2026, 12, 10, 12, 0)  # ISO week 2026-W50
KNOWN = {"industry": {"banking", "healthcare"}, "domain": {"payments"}}


@pytest.fixture
def engine():
    e = make_engine("sqlite://")
    Base.metadata.create_all(e)
    return e


def ev(**kw):
    base = dict(role="pre_sales", event_type="search", tier="full", filters={}, project_key=None, at=NOW)
    base.update(kw)
    return UsageEvent(**base)


def rows(engine):
    with Session(engine) as s:
        return list(s.scalars(select(models.UsageEvent)))


def test_iso_week_monday_start():
    assert iso_week(dt.datetime(2026, 12, 7, 0, 0)) == "2026-W50"
    assert iso_week(dt.datetime(2026, 12, 6, 23, 59)) == "2026-W49"
    assert iso_week(dt.datetime(2027, 1, 1)) == "2026-W53"


def test_viewer_role_fixed_order():
    assert viewer_role({"product_owner", "delivery_leadership"}) == "delivery_leadership"
    assert viewer_role({"app_admin", "pre_sales"}) == "pre_sales"
    assert viewer_role(set()) == "none"
    assert viewer_role({"mystery"}) == "none"


def test_record_stores_fields_without_user_or_text(engine):
    with Session(engine) as s:
        record_event(s, ev(filters={"industry": "banking"}, event_type="open",
                           project_key="PRJ-1042"), KNOWN)
    (r,) = rows(engine)
    assert (r.role, r.event_type, r.tier, r.project_key) == ("pre_sales", "open", "full", "PRJ-1042")
    assert r.filters == {"industry": "banking"} and r.at == NOW and r.week == "2026-W50"
    assert not {"user_id", "identity", "q"} & set(models.UsageEvent.__table__.columns.keys())


def test_unknown_filter_value_stored_as_other(engine):
    with Session(engine) as s:
        record_event(s, ev(filters={"industry": "Acme Bank", "domain": "payments",
                                    "period_from": "2026-01-01", "period_to": "2026-06-30"}), KNOWN)
    (r,) = rows(engine)
    assert r.filters == {"industry": "other", "domain": "payments",
                         "period_from": "2026-01-01", "period_to": "2026-06-30"}
    assert "Acme" not in str(r.filters)


def test_filter_with_no_known_values_is_other(engine):
    with Session(engine) as s:
        record_event(s, ev(filters={"stack": "python"}), KNOWN)
    assert rows(engine)[0].filters == {"stack": "other"}


def test_anonymised_tier_stored(engine):
    with Session(engine) as s:
        record_event(s, ev(tier="anonymised", event_type="open", project_key="P"), KNOWN)
    assert rows(engine)[0].tier == "anonymised"


def test_failed_write_is_swallowed_counted_and_logged(engine, caplog):
    class Failing(Session):
        def add(self, obj, *a, **k):
            if isinstance(obj, models.UsageEvent):
                raise RuntimeError("disk full")
            return super().add(obj, *a, **k)

    with Failing(engine) as s, caplog.at_level(logging.ERROR):
        record_event(s, ev(), KNOWN)  # must not raise
        record_event(s, ev(), KNOWN)
    with Session(engine) as s:
        (f,) = list(s.scalars(select(models.UsageWriteFailure)))
        assert (f.week, f.count) == ("2026-W50", 2)
    assert rows(engine) == []
    assert any(r.levelno >= logging.ERROR for r in caplog.records)


def seed_old(engine, days_old_list):
    with Session(engine) as s:
        for i, d in enumerate(days_old_list):
            at = NOW - dt.timedelta(days=d)
            s.add(models.UsageEvent(week=iso_week(at), role="none", event_type="search",
                                    tier="anonymised", filters={}, at=at))
            s.add(models.SaveReceipt(request_id=f"R{d}", project_key="P",
                                     resulting_version=1, created_at=at))
        s.commit()


def test_purge_deletes_old_events_receipts_and_failures(engine):
    seed_old(engine, [401, 399])
    with Session(engine) as s:
        s.add_all([models.UsageWriteFailure(week=iso_week(NOW - dt.timedelta(days=401)), count=2),
                   models.UsageWriteFailure(week=iso_week(NOW - dt.timedelta(days=380)), count=1)])
        s.commit()
    purge(engine, now=NOW, retention_days=400)
    with Session(engine) as s:
        assert [e.at for e in s.scalars(select(models.UsageEvent))] == [NOW - dt.timedelta(days=399)]
        assert [r.request_id for r in s.scalars(select(models.SaveReceipt))] == ["R399"]
        assert [f.week for f in s.scalars(select(models.UsageWriteFailure))] == \
            [iso_week(NOW - dt.timedelta(days=380))]


def test_purge_main_uses_settings(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'p.db'}"
    monkeypatch.setenv("DATABASE_URL", url)
    monkeypatch.setenv("USAGE_RETENTION_DAYS", "10")
    e = make_engine(url)
    Base.metadata.create_all(e)
    with Session(e) as s:
        s.add(models.UsageEvent(week="2020-W01", role="none", event_type="search",
                                tier="anonymised", filters={}, at=dt.datetime(2020, 1, 1)))
        s.commit()
    assert purge_main([]) == 0
    assert rows(e) == []

"""Acceptance for TCS-38 (role order) and TCS-43 (retention purge)."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from portfolio import models
from portfolio.db import Base, make_engine
from portfolio.purge import purge
from portfolio.usage import iso_week, viewer_role

NOW = dt.datetime(2026, 12, 10, 12, 0)


def test_TCS_38_stored_role_is_first_in_fixed_order_else_none():
    assert viewer_role({"delivery_leadership", "product_owner"}) == "delivery_leadership"
    assert viewer_role(set()) == "none"


def test_TCS_43_purge_removes_401_day_rows_and_keeps_399_day_rows():
    e = make_engine("sqlite://")
    Base.metadata.create_all(e)
    old, recent = NOW - dt.timedelta(days=401), NOW - dt.timedelta(days=399)
    with Session(e) as s:
        for at, rid in ((old, "old"), (recent, "recent")):
            s.add(models.UsageEvent(week=iso_week(at), role="none", event_type="search",
                                    tier="anonymised", filters={}, at=at))
            s.add(models.SaveReceipt(request_id=rid, project_key="P", resulting_version=1, created_at=at))
        # a failure count holds only its week; use weeks clearly on each side of the cutoff
        s.add_all([models.UsageWriteFailure(week=iso_week(NOW - dt.timedelta(days=410)), count=1),
                   models.UsageWriteFailure(week=iso_week(NOW - dt.timedelta(days=380)), count=1)])
        s.commit()
    purge(e, now=NOW, retention_days=400)
    with Session(e) as s:
        assert [x.at for x in s.scalars(select(models.UsageEvent))] == [recent]
        assert [x.request_id for x in s.scalars(select(models.SaveReceipt))] == ["recent"]
        assert [x.week for x in s.scalars(select(models.UsageWriteFailure))] == \
            [iso_week(NOW - dt.timedelta(days=380))]

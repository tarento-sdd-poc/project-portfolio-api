"""Usage recorder (REQ-15, BEH-12, SDC-08/09): no user id, no search text, never fails a request."""
import datetime as dt
import logging
from dataclasses import dataclass, field
from typing import Mapping

from sqlalchemy import select
from sqlalchemy.orm import Session

from portfolio import models

log = logging.getLogger("portfolio.usage")

ROLE_ORDER = ("pre_sales", "delivery_leadership", "product_owner", "app_admin")
PERIOD_BOUNDS = frozenset({"period_from", "period_to"})


@dataclass
class UsageEvent:
    role: str
    event_type: str  # search | open
    tier: str  # full | anonymised
    at: dt.datetime
    filters: dict[str, str] = field(default_factory=dict)
    project_key: str | None = None


def iso_week(at: dt.datetime) -> str:
    """ISO week (Monday start); callers pass UTC."""
    year, week, _ = at.isocalendar()
    return f"{year}-W{week:02d}"


def viewer_role(roles: set[str] | frozenset[str]) -> str:
    """The first of the fixed role order the viewer holds, else `none`."""
    return next((r for r in ROLE_ORDER if r in roles), "none")


def _sanitise(filters: Mapping[str, str], known_values: Mapping[str, set[str]]) -> dict[str, str]:
    out = {}
    for name, value in filters.items():
        if name in PERIOD_BOUNDS or value in known_values.get(name, ()):
            out[name] = value
        else:
            out[name] = "other"
    return out


def record_event(session: Session, event: UsageEvent,
                 known_values: Mapping[str, set[str]]) -> None:
    """Store one event. A failed write is counted for its week and logged, never raised."""
    week = iso_week(event.at)
    try:
        row = models.UsageEvent(week=week, role=event.role, event_type=event.event_type,
                                tier=event.tier, filters=_sanitise(event.filters, known_values),
                                project_key=event.project_key, at=event.at)
        with session.begin_nested():
            session.add(row)
        session.commit()
    except Exception:
        log.exception("usage.write_failed week=%s", week)
        try:
            session.rollback()
            failure = session.scalars(
                select(models.UsageWriteFailure).where(models.UsageWriteFailure.week == week)).first()
            if failure is None:
                session.add(models.UsageWriteFailure(week=week, count=1))
            else:
                failure.count += 1
            session.commit()
        except Exception:
            log.exception("usage.failure_count_failed week=%s", week)
            session.rollback()

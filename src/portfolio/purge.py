"""`python -m portfolio.purge`: retention for usage events, failed-write counts and save receipts."""
import datetime as dt
import sys

from sqlalchemy import delete
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from portfolio import models
from portfolio.config import load_settings
from portfolio.db import make_engine
from portfolio.usage import iso_week


def purge(engine: Engine, now: dt.datetime | None = None, retention_days: int | None = None) -> None:
    now = now or dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    days = retention_days if retention_days is not None else load_settings().usage_retention_days
    cutoff = now - dt.timedelta(days=days)
    # a failure row only holds its ISO week, so it ages by that week's Monday: it is deleted
    # when its week started on or before the cutoff week (never kept past the retention limit)
    cutoff_week = iso_week(cutoff)
    with Session(engine) as s, s.begin():
        s.execute(delete(models.UsageEvent).where(models.UsageEvent.at < cutoff))
        s.execute(delete(models.SaveReceipt).where(models.SaveReceipt.created_at < cutoff))
        s.execute(delete(models.UsageWriteFailure).where(models.UsageWriteFailure.week <= cutoff_week))


def main(argv: list[str]) -> int:
    purge(make_engine())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

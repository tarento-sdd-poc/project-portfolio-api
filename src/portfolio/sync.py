"""`python -m portfolio.sync`: the only writer of the directory copy (CTR-01, BEH-08)."""
import datetime as dt
import logging
import sys

from sqlalchemy import delete, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from portfolio import models
from portfolio.config import load_settings
from portfolio.db import make_engine
from portfolio.directory import DirectoryPort, DirectorySourceError, FileDirectoryAdapter

log = logging.getLogger("portfolio.sync")


class SyncFailed(Exception):
    pass


def _utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def _state(session: Session) -> models.SyncState:
    st = session.scalars(select(models.SyncState)).first()
    if st is None:
        st = models.SyncState()
        session.add(st)
    return st


def run_sync(engine: Engine, port: DirectoryPort, now: dt.datetime | None = None,
             max_age_hours: int | None = None) -> None:
    """Replace the copy in one transaction, or leave it and last_success_at untouched."""
    now = now or _utcnow()
    limit = dt.timedelta(hours=max_age_hours or load_settings().sync_max_age_hours)
    try:
        snapshot = port.fetch_snapshot()
    except DirectorySourceError as e:
        with Session(engine) as s:
            st = _state(s)
            st.last_attempt_at, st.last_error = now, str(e)
            last = st.last_success_at
            s.commit()
        if last is None or now - last > limit:
            log.error("sync.stale directory copy is older than %s h or never synced: %s",
                      limit.total_seconds() / 3600, e)
        raise SyncFailed(str(e)) from e

    with Session(engine) as s, s.begin():
        s.execute(delete(models.DirectoryMembership))
        s.execute(delete(models.DirectoryPerson))
        for e in snapshot:
            s.add(models.DirectoryPerson(identity=e.identity, roles=sorted(e.roles)))
        s.flush()
        for e in snapshot:
            for key in sorted(e.project_keys):
                s.add(models.DirectoryMembership(identity=e.identity, project_key=key))
        st = _state(s)
        st.last_success_at = st.last_attempt_at = now
        st.last_error = None


def main(argv: list[str]) -> int:
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()
    try:
        run_sync(make_engine(), FileDirectoryAdapter(settings.directory_path))
    except SyncFailed as e:
        print(f"sync failed: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

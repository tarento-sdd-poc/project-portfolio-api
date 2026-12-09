"""Tables of the spec's data section (migration 0001_initial)."""
import datetime as dt

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from portfolio.db import Base


class Project(Base):
    __tablename__ = "project"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_key: Mapped[str] = mapped_column(String(64), unique=True)
    industry: Mapped[str | None] = mapped_column(String(128))
    domain: Mapped[str | None] = mapped_column(String(128))
    tech_stack: Mapped[list] = mapped_column(JSON, default=list)
    period_start: Mapped[dt.date | None] = mapped_column(Date)
    period_end: Mapped[dt.date | None] = mapped_column(Date)  # null = ongoing
    status: Mapped[str | None] = mapped_column(String(16))
    # hidden fields (ADR 0002)
    client_name: Mapped[str | None] = mapped_column(Text)
    full_summary: Mapped[str | None] = mapped_column(Text)
    anonymised_summary: Mapped[str | None] = mapped_column(Text)
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime)


class SaveReceipt(Base):
    __tablename__ = "save_receipt"
    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[str] = mapped_column(String(128), unique=True)
    project_key: Mapped[str] = mapped_column(String(64))
    resulting_version: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime)


class DirectoryPerson(Base):
    __tablename__ = "directory_person"
    identity: Mapped[str] = mapped_column(String(256), primary_key=True)
    roles: Mapped[list] = mapped_column(JSON, default=list)


class DirectoryMembership(Base):
    __tablename__ = "directory_membership"
    identity: Mapped[str] = mapped_column(
        ForeignKey("directory_person.identity", ondelete="CASCADE"), primary_key=True)
    project_key: Mapped[str] = mapped_column(String(64), primary_key=True)


class SyncState(Base):
    __tablename__ = "sync_state"
    id: Mapped[int] = mapped_column(primary_key=True)
    last_success_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    last_attempt_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    last_error: Mapped[str | None] = mapped_column(Text)


class UsageEvent(Base):
    """No user id and no search text (PDC-14)."""
    __tablename__ = "usage_event"
    id: Mapped[int] = mapped_column(primary_key=True)
    week: Mapped[str] = mapped_column(String(8))  # ISO, YYYY-Www
    role: Mapped[str] = mapped_column(String(32))
    event_type: Mapped[str] = mapped_column(String(16))  # search | open
    tier: Mapped[str] = mapped_column(String(16))  # full | anonymised
    filters: Mapped[dict] = mapped_column(JSON, default=dict)
    project_key: Mapped[str | None] = mapped_column(String(64))
    at: Mapped[dt.datetime] = mapped_column(DateTime)


class UsageWriteFailure(Base):
    __tablename__ = "usage_write_failure"
    week: Mapped[str] = mapped_column(String(8), primary_key=True)
    count: Mapped[int] = mapped_column(Integer, default=0)


class ReferenceList(Base):
    __tablename__ = "reference_list"
    id: Mapped[int] = mapped_column(primary_key=True)
    as_of: Mapped[dt.date] = mapped_column(Date)
    loaded_at: Mapped[dt.datetime] = mapped_column(DateTime)
    is_current: Mapped[bool] = mapped_column(Boolean, default=False)


class ReferenceListRow(Base):
    __tablename__ = "reference_list_row"
    id: Mapped[int] = mapped_column(primary_key=True)
    list_id: Mapped[int] = mapped_column(ForeignKey("reference_list.id", ondelete="CASCADE"))
    project_key: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(16))

"""CTR-01: company directory port and the POC file adapter (read-only)."""
import json
from dataclasses import dataclass, field
from typing import Protocol

KNOWN_ROLES = frozenset({"pre_sales", "delivery_leadership", "product_owner", "app_admin"})


class DirectorySourceError(Exception):
    """The directory source is unreadable or malformed."""


@dataclass(frozen=True)
class DirectoryEntry:
    identity: str
    roles: set[str] = field(default_factory=set)
    project_keys: set[str] = field(default_factory=set)


class DirectoryPort(Protocol):
    def fetch_snapshot(self) -> list[DirectoryEntry]: ...


class FileDirectoryAdapter:
    """Reads {"people": [{"identity", "roles": [], "projects": []}]}. Unknown roles are dropped."""

    def __init__(self, path: str):
        self._path = path

    def fetch_snapshot(self) -> list[DirectoryEntry]:
        try:
            with open(self._path, encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            raise DirectorySourceError(f"cannot read {self._path}: {e}") from e
        try:
            entries = []
            for p in data["people"]:
                identity = p["identity"]
                if not isinstance(identity, str) or not identity:
                    raise ValueError("identity must be a non-empty string")
                roles = {r for r in p.get("roles", []) if r in KNOWN_ROLES}
                keys = {str(k) for k in p.get("projects", [])}
                entries.append(DirectoryEntry(identity, roles, keys))
            return entries
        except (KeyError, TypeError, ValueError, AttributeError) as e:
            raise DirectorySourceError(f"malformed directory source: {e!r}") from e

"""Test doubles for the manifests of ResearchKit until its packages are released.

They cover the fields and rules that this package relies on. They do not verify the
digest of a split or the format of identifiers, origin and licence.
"""

from collections import Counter
from dataclasses import dataclass, fields
from typing import Any, Self


@dataclass(frozen=True)
class Partition:
    name: str
    groups: frozenset[str]

    def __post_init__(self) -> None:
        if not self.groups:
            raise ValueError(f"partition {self.name!r} has no groups")


@dataclass(frozen=True)
class Exclusion:
    group: str
    reason: str


@dataclass(frozen=True)
class SplitManifest:
    partitions: tuple[Partition, ...]
    exclusions: tuple[Exclusion, ...] = ()

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
        uses = Counter(group for groups in data["partitions"].values() for group in groups)
        uses.update(item["group"] for item in data["exclusions"])
        if any(count > 1 for count in uses.values()):
            raise ValueError("a group is assigned more than once")
        return cls(
            tuple(Partition(name, frozenset(groups)) for name, groups in data["partitions"].items()),
            tuple(Exclusion(**item) for item in data["exclusions"]),
        )


@dataclass(frozen=True)
class DatasetManifest:
    id: str
    revision: str
    sha256: str
    source_uri: str
    license_ref: str
    allowed_uses: frozenset[str]
    sensitivity: str
    group_key: str
    schema_rev: str

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
        if set(data) != {field.name for field in fields(cls)} or not all(data.values()):
            raise ValueError("a field is missing, unknown or empty")
        return cls(**{**data, "allowed_uses": frozenset(data["allowed_uses"])})

"""Test double for the split manifest of ResearchKit until its packages are released.

It covers the fields and the group rules that the lineage check relies on. It does
not verify the digest or the format of the identifiers.
"""

from collections import Counter
from dataclasses import dataclass
from typing import Any, Self


@dataclass(frozen=True)
class Partition:
    name: str
    groups: frozenset[str]

    def __post_init__(self) -> None:
        if not self.groups:
            raise ValueError(f"partition {self.name!r} has no groups")


@dataclass(frozen=True)
class SplitManifest:
    partitions: tuple[Partition, ...]

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
        uses = Counter(group for groups in data["partitions"].values() for group in groups)
        uses.update(item["group"] for item in data["exclusions"])
        if any(count > 1 for count in uses.values()):
            raise ValueError("a group is assigned more than once")
        return cls(tuple(Partition(name, frozenset(groups)) for name, groups in data["partitions"].items()))

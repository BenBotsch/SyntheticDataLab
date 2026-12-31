"""Partitions that are known to share no group."""

from collections import Counter
from collections.abc import Collection
from dataclasses import dataclass
from typing import Protocol, Self


class LeakageError(ValueError):
    """Information could cross the partitions, so the run must not start."""


class PartitionView(Protocol):
    """Fields of a partition of ResearchKit that this package reads."""

    @property
    def name(self) -> str:
        """Name of the partition."""

    @property
    def groups(self) -> Collection[object]:
        """Group identifiers, read through `str`."""


class SplitView(Protocol):
    """Fields of the `SplitManifest` of ResearchKit that this package reads."""

    @property
    def partitions(self) -> Collection[PartitionView]:
        """All partitions of the split."""


@dataclass(frozen=True, slots=True)
class Partitions:
    """Groups of the three partitions. An instance exists only without overlap.

    The manifest of ResearchKit rejects overlaps as well. The rule is repeated here,
    because a split may come from another implementation of the interface.
    """

    train: frozenset[str]
    development: frozenset[str]
    test: frozenset[str]

    def __post_init__(self) -> None:
        """Reject an empty partition and a group in two partitions."""
        named = {"train": self.train, "development": self.development, "test": self.test}
        for name, groups in named.items():
            if not groups:
                raise LeakageError(f"partition {name!r} has no groups")
        uses = Counter(group for groups in named.values() for group in groups)
        repeated = sorted(group for group, count in uses.items() if count > 1)
        if repeated:
            raise LeakageError(
                f"{len(repeated)} groups are assigned more than once, for example {repeated[0]!r}"
            )

    @classmethod
    def from_split(cls, split: SplitView) -> Self:
        """Read a split that has exactly the partitions train, development and test.

        Raises:
            LeakageError: If a partition is missing, unknown, repeated or empty, or if
                a group belongs to two partitions.
        """
        names = sorted(partition.name for partition in split.partitions)
        if names != ["development", "test", "train"]:
            raise LeakageError(f"a split needs exactly train, development and test, not {names}")
        groups = {
            partition.name: frozenset(str(group) for group in partition.groups)
            for partition in split.partitions
        }
        return cls(groups["train"], groups["development"], groups["test"])

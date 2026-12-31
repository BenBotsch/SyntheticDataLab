"""Split of whole days into blocks that follow each other in time."""

from collections.abc import Collection, Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from itertools import pairwise
from typing import Protocol, Self

from syntheticdatalab.domain.lineage.partitions import LeakageError, Partitions, SplitView


class ExclusionView(Protocol):
    """Field of an exclusion of ResearchKit that this package reads."""

    @property
    def group(self) -> object:
        """Group that was left out, read through `str`."""


class DaySplitView(SplitView, Protocol):
    """Fields of the `SplitManifest` of ResearchKit for a split with an embargo."""

    @property
    def exclusions(self) -> Collection[ExclusionView]:
        """Groups that belong to no partition."""


@dataclass(frozen=True, slots=True)
class DaySplit:
    """Partitions of days in the order train, development and test.

    An instance exists only if every day of a partition lies after all days of the
    partition before it.

    Attributes:
        partitions: Days in the form `2012-02-29`.
        excluded: Days that belong to no partition.
        embargo_days: Least number of whole days between two partitions.
    """

    partitions: Partitions
    excluded: frozenset[str]
    embargo_days: int

    def __post_init__(self) -> None:
        """Reject a wrong order, a short embargo and an excluded day in a partition."""
        if self.embargo_days < 0:
            raise ValueError("the embargo is negative")
        named = {
            "train": self.partitions.train,
            "development": self.partitions.development,
            "test": self.partitions.test,
        }
        for name, groups in named.items():
            if groups & self.excluded:
                raise LeakageError(f"partition {name!r} contains an excluded day")
        days = {name: [_day(group) for group in groups] for name, groups in named.items()}
        for earlier, later in pairwise(days):
            between = (min(days[later]) - max(days[earlier])).days - 1
            if between < 0:
                raise LeakageError(f"{later!r} does not lie completely after {earlier!r}")
            if between < self.embargo_days:
                raise LeakageError(
                    f"{between} days lie between {earlier!r} and {later!r}, "
                    f"but the embargo is {self.embargo_days} days"
                )

    @classmethod
    def from_manifest(cls, split: DaySplitView, embargo_days: int) -> Self:
        """Read a split manifest and check it against the declared embargo."""
        excluded = frozenset(str(exclusion.group) for exclusion in split.exclusions)
        return cls(Partitions.from_split(split), excluded, embargo_days)


def split_days(
    days: Iterable[date], development_start: date, test_start: date, embargo_days: int
) -> DaySplit:
    """Assign days to three blocks and leave out the days before each later block.

    Args:
        days: All days of the source.
        development_start: First day of the development partition.
        test_start: First day of the test partition.
        embargo_days: Number of days that are left out before each of the two starts.
    """
    embargo = timedelta(embargo_days)
    train: set[str] = set()
    development: set[str] = set()
    test: set[str] = set()
    excluded: set[str] = set()
    for day in days:
        if day >= test_start:
            block = test
        elif day >= test_start - embargo:
            block = excluded
        elif day >= development_start:
            block = development
        elif day >= development_start - embargo:
            block = excluded
        else:
            block = train
        block.add(day.isoformat())
    partitions = Partitions(frozenset(train), frozenset(development), frozenset(test))
    return DaySplit(partitions, frozenset(excluded), embargo_days)


def _day(group: str) -> date:
    try:
        day = date.fromisoformat(group)
    except ValueError:
        day = None
    if day is None or day.isoformat() != group:
        raise ValueError(f"group {group!r} is not a day in the form YYYY-MM-DD")
    return day

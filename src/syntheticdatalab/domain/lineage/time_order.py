"""Order, data availability and embargo for grouped time series."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from itertools import pairwise

from syntheticdatalab.domain.lineage.partitions import LeakageError, Partitions


@dataclass(frozen=True, slots=True)
class TimedCase:
    """Times of one forecast. All times are stored in UTC.

    Attributes:
        group: Group of the case.
        predicted_at: Moment of the forecast.
        inputs_known_at: Moment at which the last input was available.
        label_known_at: Moment at which the true value was available.
    """

    group: str
    predicted_at: datetime
    inputs_known_at: datetime
    label_known_at: datetime

    def __post_init__(self) -> None:
        """Convert the times and reject a forecast that uses later information."""
        for name in ("predicted_at", "inputs_known_at", "label_known_at"):
            value: datetime = getattr(self, name)
            if value.utcoffset() is None:
                raise ValueError(f"{name} has no time zone")
            # Python compares times of the same zone by wall clock, which is ambiguous
            # in the repeated hour at the end of summer time.
            object.__setattr__(self, name, value.astimezone(UTC))
        if self.inputs_known_at > self.predicted_at:
            raise LeakageError(f"group {self.group!r}: inputs were known only after the forecast")
        if self.label_known_at <= self.predicted_at:
            raise LeakageError(f"group {self.group!r}: the label was known at the forecast")


def check_time_order(
    cases: Iterable[TimedCase], partitions: Partitions, embargo: timedelta
) -> None:
    """Stop when a later partition could be influenced by an earlier one.

    Every label of a partition has to be known at least `embargo` before the first
    forecast of the next partition. The order is train, development and test.

    Raises:
        LeakageError: If the order or the embargo is violated, if a case belongs to no
            partition or if a group has no case.
        ValueError: If the embargo is negative.
    """
    if embargo < timedelta(0):
        raise ValueError("the embargo is negative")
    ordered = {
        "train": partitions.train,
        "development": partitions.development,
        "test": partitions.test,
    }
    partition_of = {group: name for name, groups in ordered.items() for group in groups}
    first: dict[str, datetime] = {}
    last: dict[str, datetime] = {}
    seen: set[str] = set()
    for case in cases:
        name = partition_of.get(case.group)
        if name is None:
            raise LeakageError(f"group {case.group!r} belongs to no partition")
        seen.add(case.group)
        first[name] = min(first.get(name, case.predicted_at), case.predicted_at)
        last[name] = max(last.get(name, case.label_known_at), case.label_known_at)
    missing = sorted(partition_of.keys() - seen)
    if missing:
        raise LeakageError(f"{len(missing)} groups without a case, for example {missing[0]!r}")
    for earlier, later in pairwise(ordered):
        gap = first[later] - last[earlier]
        if gap < embargo:
            raise LeakageError(
                f"{earlier!r} ends {gap} before {later!r}, but the embargo is {embargo}"
            )

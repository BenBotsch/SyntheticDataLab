"""Demand cases per partition with labels of the final test kept back."""

import math
from collections.abc import Mapping
from dataclasses import dataclass, field

from syntheticdatalab.domain.demand import DemandCase, DemandTable
from syntheticdatalab.domain.lineage import DaySplit, LeakageError


@dataclass(frozen=True, slots=True)
class DemandInput:
    """Test case without its label."""

    case_id: str
    group: str
    values: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class SealedTest:
    """Real test cases whose labels are handed out only for complete predictions.

    The seal prevents an accidental use. It is no protection against code that reads the
    private field or the public source table.
    """

    features: tuple[str, ...]
    inputs: tuple[DemandInput, ...]
    _labels: Mapping[str, int] = field(repr=False)

    def references(self, predictions: Mapping[str, float]) -> dict[str, int]:
        """Return the label of each case for the scorer.

        Args:
            predictions: Final prediction for each test case.

        Raises:
            ValueError: If a prediction is missing, belongs to no test case or is not finite.
        """
        if predictions.keys() != self._labels.keys():
            count = len(predictions.keys() ^ self._labels.keys())
            raise ValueError(f"{count} cases have no prediction or are unknown")
        if not all(math.isfinite(value) for value in predictions.values()):
            raise ValueError("a prediction is not finite")
        return dict(self._labels)


@dataclass(frozen=True, slots=True)
class DemandSplit:
    """Tables for the fit and the selection, and the sealed test."""

    train: DemandTable
    development: DemandTable
    test: SealedTest


def split_demand(table: DemandTable, split: DaySplit) -> DemandSplit:
    """Assign each case to the partition of its day and drop the excluded days.

    Raises:
        LeakageError: If a case belongs to no partition or if a day of the split has no
            case, because table and split then do not belong together.
    """
    named = {
        "train": split.partitions.train,
        "development": split.partitions.development,
        "test": split.partitions.test,
        "excluded": split.excluded,
    }
    partition_of = {group: name for name, groups in named.items() for group in groups}
    cases: dict[str, list[DemandCase]] = {name: [] for name in named}
    for case in table.cases:
        if case.group not in partition_of:
            raise LeakageError(f"group {case.group!r} belongs to no partition")
        cases[partition_of[case.group]].append(case)
    missing = sorted(partition_of.keys() - {case.group for case in table.cases})
    if missing:
        raise LeakageError(f"{len(missing)} groups without a case, for example {missing[0]!r}")
    return DemandSplit(
        DemandTable(table.features, tuple(cases["train"])),
        DemandTable(table.features, tuple(cases["development"])),
        SealedTest(
            table.features,
            tuple(DemandInput(case.case_id, case.group, case.values) for case in cases["test"]),
            {case.case_id: case.target for case in cases["test"]},
        ),
    )

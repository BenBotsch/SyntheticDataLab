"""Hourly demand without columns that reveal the target."""

from dataclasses import dataclass

TARGET = "cnt"
# `cnt` is the sum of `casual` and `registered`. `instant` numbers the rows by time.
FORBIDDEN_FEATURES = frozenset({TARGET, "casual", "registered", "instant"})


@dataclass(frozen=True, slots=True)
class DemandCase:
    """One hour of demand.

    Attributes:
        case_id: Day and hour, for example `2011-02-07-08`.
        group: Day of the case. All hours of a day stay in one partition.
        values: Values in the order of the features of the table.
        target: Number of rentals.
    """

    case_id: str
    group: str
    values: tuple[float, ...]
    target: int


@dataclass(frozen=True, slots=True)
class DemandTable:
    """Demand cases with named features. An instance never offers a target component."""

    features: tuple[str, ...]
    cases: tuple[DemandCase, ...]

    def __post_init__(self) -> None:
        """Reject forbidden features, repeated names or cases and incomplete values."""
        forbidden = sorted(FORBIDDEN_FEATURES.intersection(self.features))
        if forbidden:
            raise ValueError(f"not allowed as features: {', '.join(forbidden)}")
        if len(set(self.features)) != len(self.features):
            raise ValueError("a feature appears twice")
        if not self.cases:
            raise ValueError("the table has no cases")
        if any(len(case.values) != len(self.features) for case in self.cases):
            raise ValueError("the number of values differs from the number of features")
        if len({case.case_id for case in self.cases}) != len(self.cases):
            raise ValueError("a case appears more than once")

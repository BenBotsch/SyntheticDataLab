"""Scaling, categories and imputation, estimated on training days only."""

import math
from collections.abc import Collection, Mapping
from dataclasses import dataclass
from statistics import fmean, median, pstdev

from syntheticdatalab.domain.demand import DemandTable
from syntheticdatalab.domain.lineage import LeakageError, Partitions


@dataclass(frozen=True, slots=True)
class NumericStatistics:
    """Statistics of one numeric feature in the training data."""

    mean: float
    scale: float
    median: float


@dataclass(frozen=True, slots=True)
class Preprocessing:
    """Fitted transformation. It is created by `fit_preprocessing` only.

    Attributes:
        features: Features in the order of the input values.
        categories: Observed categories of each categorical feature.
        numeric: Statistics of each other feature.
    """

    features: tuple[str, ...]
    categories: Mapping[str, tuple[float, ...]]
    numeric: Mapping[str, NumericStatistics]

    @property
    def names(self) -> tuple[str, ...]:
        """Names of the transformed values, for example `hr=8` or `temp`."""
        names: list[str] = []
        for feature in self.features:
            if feature in self.categories:
                names += [f"{feature}={value:g}" for value in self.categories[feature]]
            else:
                names.append(feature)
        return tuple(names)

    def transform(self, values: tuple[float, ...]) -> tuple[float, ...]:
        """Transform the values of one case.

        A category that is missing or was not observed in training becomes zero in every
        column of its feature. A missing number becomes the median of the training data.
        """
        if len(values) != len(self.features):
            raise ValueError("the number of values differs from the number of features")
        result: list[float] = []
        for feature, value in zip(self.features, values, strict=True):
            if feature in self.categories:
                result += [float(value == category) for category in self.categories[feature]]
            else:
                statistics = self.numeric[feature]
                known = statistics.median if math.isnan(value) else value
                result.append((known - statistics.mean) / statistics.scale)
        return tuple(result)


def fit_preprocessing(
    table: DemandTable, categorical: Collection[str], partitions: Partitions
) -> Preprocessing:
    """Estimate categories, mean, standard deviation and median.

    Args:
        table: Training data or a permitted part of it.
        categorical: Features whose numbers are codes. All others are numeric.
        partitions: Checked partitions of the real data.

    Raises:
        LeakageError: If the table contains a day outside of the training partition.
        ValueError: If a categorical feature is unknown or a feature has no value.
    """
    outside = sorted({case.group for case in table.cases} - partitions.train)
    if outside:
        raise LeakageError(
            f"{len(outside)} groups outside the training partition, for example {outside[0]!r}"
        )
    unknown = sorted(set(categorical) - set(table.features))
    if unknown:
        raise ValueError(f"unknown categorical features: {', '.join(unknown)}")
    categories: dict[str, tuple[float, ...]] = {}
    numeric: dict[str, NumericStatistics] = {}
    for index, feature in enumerate(table.features):
        known = [case.values[index] for case in table.cases if not math.isnan(case.values[index])]
        if not known:
            raise ValueError(f"feature {feature!r} has no value in the training data")
        if feature in categorical:
            categories[feature] = tuple(sorted(set(known)))
        else:
            # A constant feature has no spread and becomes zero.
            numeric[feature] = NumericStatistics(fmean(known), pstdev(known) or 1.0, median(known))
    return Preprocessing(table.features, categories, numeric)

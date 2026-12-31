"""Search with an equal budget for every model and nested amounts of training days."""

import math
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, field
from random import Random
from typing import Protocol

from syntheticdatalab.domain.demand import DemandTable
from syntheticdatalab.domain.lineage import LeakageError, Partitions

type Rows = Sequence[tuple[float, ...]]
type Predict = Callable[[Rows], list[float]]


class Model(Protocol):
    """Model family with its own search space."""

    @property
    def name(self) -> str:
        """Name that also separates the random trials of the models."""

    def sample(self, random: Random) -> dict[str, float]:
        """Draw the parameters of one trial."""

    def fit(self, table: DemandTable, parameters: dict[str, float], seed: int) -> Predict:
        """Fit preprocessing and model on this table only and return the prediction."""


@dataclass(frozen=True, slots=True)
class Trial:
    """Drawn parameters and their mean absolute error on the development days."""

    parameters: Mapping[str, float]
    development_mae: float


@dataclass(frozen=True, slots=True)
class SearchResult:
    """All trials in the order of the draws, the best one and its fitted model."""

    trials: tuple[Trial, ...]
    best: Trial
    predict: Predict = field(repr=False)


def nested_days(
    train: Collection[str], amounts: Sequence[int], seed: int
) -> dict[int, frozenset[str]]:
    """Draw random training days for each amount. A smaller amount is part of each larger one.

    Raises:
        ValueError: If an amount is not between one and the number of training days.
    """
    if any(not 1 <= amount <= len(train) for amount in amounts):
        raise ValueError(f"the amounts have to be between 1 and {len(train)} days")
    order = sorted(train)
    Random(f"{seed}/days").shuffle(order)
    return {amount: frozenset(order[:amount]) for amount in amounts}


def search(  # noqa: PLR0913 - each argument is one fixed part of the comparison
    model: Model,
    train: DemandTable,
    development: DemandTable,
    partitions: Partitions,
    days: frozenset[str],
    *,
    trials: int,
    seed: int,
) -> SearchResult:
    """Fit a fixed number of random trials and keep the best one on the development days.

    The trials depend on seed and model only, so all amounts of data try the same parameters.
    The first of several equal trials wins. The model is not fitted again after the selection.

    Args:
        model: Model family.
        train: Cases of the training partition.
        development: Cases that decide between the trials.
        partitions: Checked partitions of the real data.
        days: Training days that this run is permitted to use.
        trials: Number of fits, equal for all models.
        seed: Seed of the draws and of the model.

    Raises:
        LeakageError: If a day is outside of the partition that it is used for.
        ValueError: If there is no trial or a prediction is not finite.
    """
    if trials < 1:
        raise ValueError("a search needs at least one trial")
    if not days or not days <= partitions.train:
        raise LeakageError("the permitted days have to be days of the training partition")
    if not {case.group for case in development.cases} <= partitions.development:
        raise LeakageError("the selection reads a day outside the development partition")
    permitted = DemandTable(
        train.features, tuple(case for case in train.cases if case.group in days)
    )
    rows = [case.values for case in development.cases]
    random = Random(f"{seed}/{model.name}")
    done: list[Trial] = []
    best: tuple[Trial, Predict] | None = None
    for _ in range(trials):
        parameters = model.sample(random)
        predict = _not_negative(model.fit(permitted, parameters, seed))
        errors = [
            abs(value - case.target)
            for value, case in zip(predict(rows), development.cases, strict=True)
        ]
        trial = Trial(parameters, math.fsum(errors) / len(errors))
        done.append(trial)
        if best is None or trial.development_mae < best[0].development_mae:
            best = trial, predict
    assert best is not None  # At least one trial ran.
    return SearchResult(tuple(done), *best)


def _not_negative(predict: Predict) -> Predict:
    """Replace negative numbers of rentals by zero, equally for all models."""

    def bounded(rows: Rows) -> list[float]:
        values = predict(rows)
        if not all(math.isfinite(value) for value in values):
            raise ValueError("a prediction is not finite")
        return [max(0.0, value) for value in values]

    return bounded

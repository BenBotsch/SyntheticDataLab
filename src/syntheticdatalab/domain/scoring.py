"""Mean absolute error with an interval that respects neighbouring days."""

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from random import Random

type DailyErrors = Sequence[tuple[float, int]]
"""Sum of the errors and number of cases of each day, ordered by day."""

_MIN_DRAWS = 100


def daily_errors(
    days: Mapping[str, str], predictions: Mapping[str, float], references: Mapping[str, int]
) -> list[tuple[float, int]]:
    """Return the sum of the absolute errors and the number of cases of each day.

    Args:
        days: Day of each case.
        predictions: Prediction for each case.
        references: Label of each case.
    """
    errors: defaultdict[str, list[float]] = defaultdict(list)
    for case_id, day in days.items():
        errors[day].append(abs(predictions[case_id] - references[case_id]))
    return [(math.fsum(errors[day]), len(errors[day])) for day in sorted(errors)]


def mean_error(errors: DailyErrors) -> float:
    """Return the mean over all cases, so that every case counts equally."""
    return math.fsum(total for total, _ in errors) / sum(count for _, count in errors)


def bootstrap_interval(
    errors: DailyErrors, *, block_days: int, draws: int, seed: int
) -> tuple[float, float]:
    """Return the 95 percent percentile interval over drawn blocks of neighbouring days.

    The last day is followed by the first one, so every day is drawn equally often. The
    procedure is the one of `bb_bench.statistics.bootstrap_interval` in ResearchKit.
    Differences between two models are passed as sums per day, which pairs the days.

    Raises:
        ValueError: If a block does not fit twice into the days or there are too few draws.
    """
    days = len(errors)
    if not 1 <= block_days <= days / 2:
        raise ValueError(f"a block of {block_days} days does not fit twice into {days} days")
    if draws < _MIN_DRAWS:
        raise ValueError(f"at least {_MIN_DRAWS} draws are needed")
    random = Random(seed)
    values = []
    for _ in range(draws):
        starts = random.choices(range(days), k=-(-days // block_days))
        drawn = [(start + step) % days for start in starts for step in range(block_days)]
        values.append(mean_error([errors[day] for day in drawn[:days]]))
    values.sort()
    tail = draws // 40
    return values[tail], values[-1 - tail]

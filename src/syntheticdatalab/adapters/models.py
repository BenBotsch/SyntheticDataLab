"""Ridge and CatBoost. This module needs the extra `baselines`."""

import math
from collections.abc import Collection
from random import Random

from catboost import CatBoostRegressor, Pool  # type: ignore[import-untyped]
from sklearn.linear_model import Ridge  # type: ignore[import-untyped]

from syntheticdatalab.domain.baseline import Predict, Rows
from syntheticdatalab.domain.demand import DemandTable
from syntheticdatalab.domain.lineage import Partitions
from syntheticdatalab.domain.preprocessing import fit_preprocessing

# The predictions of CatBoost depend on the number of threads, so it is fixed.
_THREADS = 2
# Splits on single categories. The default computes target statistics for each tree, which
# took about 40 times as long on small tables and depends on the order of the rows.
_ONE_HOT_MAX_SIZE = 255


class RidgeModel:
    """Linear model on the fitted preprocessing. The seed has no influence on a fit."""

    name = "ridge"

    def __init__(self, categorical: Collection[str], partitions: Partitions) -> None:
        self._categorical = categorical
        self._partitions = partitions

    def sample(self, random: Random) -> dict[str, float]:
        """Draw the strength of the penalty."""
        return {"alpha": 10 ** random.uniform(-3, 4)}

    def fit(self, table: DemandTable, parameters: dict[str, float], seed: int) -> Predict:
        """Fit scaling, categories and coefficients on this table."""
        del seed
        prepared = fit_preprocessing(table, self._categorical, self._partitions)
        model = Ridge(alpha=parameters["alpha"], solver="cholesky")
        model.fit(
            [prepared.transform(case.values) for case in table.cases],
            [case.target for case in table.cases],
        )

        def predict(rows: Rows) -> list[float]:
            return [float(value) for value in model.predict([prepared.transform(r) for r in rows])]

        return predict


class CatBoostModel:
    """Boosted trees that handle categories and missing numbers themselves."""

    name = "catboost"

    def __init__(self, categorical: Collection[str]) -> None:
        self._categorical = categorical

    def sample(self, random: Random) -> dict[str, float]:
        """Draw number and depth of the trees, learning rate and penalty."""
        return {
            "iterations": random.choice((200, 400, 800)),
            "depth": random.randint(4, 8),
            "learning_rate": 10 ** random.uniform(-2, -0.5),
            "l2_leaf_reg": 10 ** random.uniform(0, 1.5),
        }

    def fit(self, table: DemandTable, parameters: dict[str, float], seed: int) -> Predict:
        """Fit the trees on this table without early stopping."""
        positions = [
            index for index, name in enumerate(table.features) if name in self._categorical
        ]

        def pool(rows: Rows, targets: list[int] | None = None) -> Pool:
            return Pool([_with_labels(row, positions) for row in rows], targets, positions)

        model = CatBoostRegressor(
            iterations=int(parameters["iterations"]),
            depth=int(parameters["depth"]),
            learning_rate=parameters["learning_rate"],
            l2_leaf_reg=parameters["l2_leaf_reg"],
            loss_function="RMSE",
            one_hot_max_size=_ONE_HOT_MAX_SIZE,
            random_seed=seed,
            thread_count=_THREADS,
            allow_writing_files=False,
            verbose=False,
        )
        model.fit(pool([c.values for c in table.cases], [c.target for c in table.cases]))

        def predict(rows: Rows) -> list[float]:
            return [float(value) for value in model.predict(pool(rows), thread_count=_THREADS)]

        return predict


def _with_labels(row: tuple[float, ...], positions: list[int]) -> list[float | str]:
    """Write the codes of the categories as text, because CatBoost permits no floats there."""
    return [
        ("missing" if math.isnan(value) else f"{value:g}") if index in positions else value
        for index, value in enumerate(row)
    ]

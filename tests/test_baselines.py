"""Search budget, learning curve and intervals, run on constructed data without a download."""

import json
import random
import sys
import tempfile
import unittest
from collections import Counter
from collections.abc import Sequence
from datetime import date, timedelta
from importlib.util import find_spec
from pathlib import Path
from random import Random
from typing import Any
from unittest.mock import patch

import package_path  # noqa: F401
from researchkit_modules import has_module

from syntheticdatalab.domain.baseline import Predict, Trial, nested_days, search
from syntheticdatalab.domain.demand import DemandCase, DemandTable
from syntheticdatalab.domain.demand_split import DemandInput, DemandSplit, SealedTest
from syntheticdatalab.domain.lineage import LeakageError, Partitions
from syntheticdatalab.domain.scoring import bootstrap_interval, daily_errors, mean_error

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import run_baselines  # noqa: E402

PROTOCOL = ROOT / "protocols" / "tabular" / "v2"
HAS_MODELS = bool(find_spec("sklearn") and find_spec("catboost"))
FEATURES = ("hr", "temp")
CATEGORICAL = ("hr",)


def constructed(first: str, count: int) -> DemandTable:
    """Build days with six hours whose demand follows the hour and the temperature."""
    noise = Random(first)
    cases = []
    for index in range(count):
        day = (date.fromisoformat(first) + timedelta(index)).isoformat()
        for hour in range(6):
            temperature = noise.random()
            target = round(20 * hour + 50 * temperature + noise.random())
            cases.append(DemandCase(f"{day}-{hour:02}", day, (hour, temperature), target))
    return DemandTable(FEATURES, tuple(cases))


TRAIN = constructed("2012-01-01", 30)
DEVELOPMENT = constructed("2012-03-01", 8)
TEST = constructed("2012-05-01", 8)
PARTITIONS = Partitions(
    *(frozenset(case.group for case in table.cases) for table in (TRAIN, DEVELOPMENT, TEST))
)


class ConstantModel:
    """Model that predicts its only parameter and counts its fits."""

    name = "constant"

    def __init__(self) -> None:
        self.fits: list[DemandTable] = []

    def sample(self, random: Random) -> dict[str, float]:
        return {"value": random.uniform(-50, 200)}

    def fit(self, table: DemandTable, parameters: dict[str, float], seed: int) -> Predict:
        self.fits.append(table)
        return lambda rows: [parameters["value"]] * len(rows)


class SearchTest(unittest.TestCase):
    def run_search(self, model: Any, trials: int = 5, seed: int = 17, days: Any = PARTITIONS.train) -> Any:
        return search(model, TRAIN, DEVELOPMENT, PARTITIONS, days, trials=trials, seed=seed)

    def test_equal_budget(self) -> None:
        first, second = ConstantModel(), ConstantModel()
        second.name = "other"
        results = [self.run_search(model) for model in (first, second)]
        self.assertEqual([len(model.fits) for model in (first, second)], [5, 5])
        self.assertEqual([len(result.trials) for result in results], [5, 5])

    def test_the_best_development_error_is_selected(self) -> None:
        result = self.run_search(ConstantModel())
        self.assertEqual(result.best.development_mae, min(t.development_mae for t in result.trials))
        value = max(0.0, result.best.parameters["value"])
        expected = sum(abs(case.target - value) for case in DEVELOPMENT.cases) / len(DEVELOPMENT.cases)
        self.assertAlmostEqual(result.best.development_mae, expected)

    def test_negative_predictions_become_zero(self) -> None:
        model = ConstantModel()
        model.sample = lambda random: {"value": -5.0}  # type: ignore[method-assign]
        self.assertEqual(self.run_search(model).predict([(0, 0.5)]), [0.0])

    def test_seed_decides_the_trials(self) -> None:
        def parameters(seed: int, days: Any = PARTITIONS.train) -> list[Any]:
            return [trial.parameters for trial in self.run_search(ConstantModel(), 5, seed, days).trials]

        self.assertEqual(parameters(17), parameters(17))
        self.assertNotEqual(parameters(17), parameters(29))
        # The curve compares amounts of data, so the trials do not depend on the amount.
        self.assertEqual(parameters(17), parameters(17, frozenset(sorted(PARTITIONS.train)[:3])))

    def test_only_permitted_days_are_fitted(self) -> None:
        model = ConstantModel()
        days = frozenset(sorted(PARTITIONS.train)[:3])
        self.run_search(model, 1, 17, days)
        self.assertEqual({case.group for case in model.fits[0].cases}, days)
        for forbidden in (PARTITIONS.development, PARTITIONS.test, frozenset()):
            with self.assertRaises(LeakageError):
                self.run_search(ConstantModel(), 1, 17, forbidden)

    def test_selection_reads_development_only(self) -> None:
        with self.assertRaisesRegex(LeakageError, "development"):
            search(ConstantModel(), TRAIN, TEST, PARTITIONS, PARTITIONS.train, trials=1, seed=17)

    def test_no_trials(self) -> None:
        with self.assertRaisesRegex(ValueError, "trial"):
            self.run_search(ConstantModel(), 0)

    def test_prediction_that_is_not_finite(self) -> None:
        model = ConstantModel()
        model.sample = lambda random: {"value": float("nan")}  # type: ignore[method-assign]
        with self.assertRaisesRegex(ValueError, "finite"):
            self.run_search(model)


class NestedDaysTest(unittest.TestCase):
    def test_smaller_amounts_are_part_of_larger_ones(self) -> None:
        curve = nested_days(PARTITIONS.train, (3, 10, 30), 17)
        self.assertEqual([len(days) for days in curve.values()], [3, 10, 30])
        self.assertLess(curve[3], curve[10])
        self.assertEqual(curve[30], PARTITIONS.train)
        self.assertEqual(curve, nested_days(PARTITIONS.train, (3, 10, 30), 17))
        self.assertNotEqual(curve[3], nested_days(PARTITIONS.train, (3,), 29)[3])

    def test_amounts_outside_the_training_data(self) -> None:
        for amount in (0, 31):
            with self.subTest(amount), self.assertRaisesRegex(ValueError, "days"):
                nested_days(PARTITIONS.train, (amount,), 17)


class ScoringTest(unittest.TestCase):
    def test_every_case_counts_equally(self) -> None:
        errors = daily_errors(
            {"a": "2012-01-02", "b": "2012-01-01", "c": "2012-01-02"},
            {"a": 1.0, "b": 2.0, "c": 3.0},
            {"a": 2, "b": 2, "c": 8},
        )
        self.assertEqual(errors, [(0.0, 1), (6.0, 2)])
        self.assertAlmostEqual(mean_error(errors), 2.0)

    def test_interval_contains_the_mean_and_is_reproducible(self) -> None:
        noise = random.Random(1)
        errors = [(noise.uniform(0, 48), 24) for _ in range(40)]
        lower, upper = bootstrap_interval(errors, block_days=7, draws=500, seed=0)
        self.assertLess(lower, mean_error(errors))
        self.assertGreater(upper, mean_error(errors))
        self.assertEqual((lower, upper), bootstrap_interval(errors, block_days=7, draws=500, seed=0))

    def test_constant_errors_have_no_spread(self) -> None:
        self.assertEqual(bootstrap_interval([(24.0, 24)] * 20, block_days=7, draws=100, seed=0), (1.0, 1.0))

    def test_too_few_days_or_draws(self) -> None:
        for days, draws in ((13, 100), (20, 99)):
            with self.subTest(days), self.assertRaises(ValueError):
                bootstrap_interval([(1.0, 1)] * days, block_days=7, draws=draws, seed=0)


class EvaluationTest(unittest.TestCase):
    """Scoring of finished runs against constructed labels, without a model."""

    def setUp(self) -> None:
        self.study = run_baselines.read_study()
        days = [f"2012-10-{day:02}" for day in range(1, 21)]
        cases = tuple(DemandCase(f"{day}-{hour:02}", day, (hour,), 100) for day in days for hour in range(2))
        table = DemandTable(("hr",), cases)
        test = SealedTest(
            ("hr",),
            tuple(DemandInput(case.case_id, case.group, case.values) for case in cases),
            {case.case_id: case.target for case in cases},
        )
        self.data = DemandSplit(table, table, test)
        self.runs = {}
        for variant in self.study.variants:
            for seed in self.study.seeds:
                trials = (Trial({"x": 1.0}, 9.0), Trial({"x": 2.0}, 8.0))
                error = 30 if variant.model == "ridge" else 10
                self.runs[variant.id, seed] = run_baselines.Run(trials, trials[1], [100.0 + error] * 40)

    def test_seeds_and_differences_are_reported_separately(self) -> None:
        scores, comparisons = run_baselines.evaluate(self.study, self.data, self.runs)
        self.assertEqual(len({score["run_id"] for score in scores}), 30)
        self.assertEqual({(s["estimate"], s["n"]) for s in scores}, {(30.0, 40), (10.0, 40)})
        self.assertEqual(len(comparisons), 15)
        for item in comparisons:
            self.assertEqual((item["difference"], item["lower"], item["upper"]), (-20.0, -20.0, -20.0))
            self.assertEqual((item["groups"], item["cases"]), (20, 40))

    @unittest.skipUnless(HAS_MODELS and run_baselines.TABLE.exists(), "needs `baselines` and the source table")
    def test_results_are_written_once(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            results = Path(folder) / "reports" / "study"
            with patch.object(run_baselines, "RESULTS", results):
                measured = run_baselines.evaluate(self.study, self.data, self.runs)
                run_baselines.write_results(self.study, self.runs, measured, 1.0)
                with patch.object(sys, "argv", ["run", "--test"]), patch.object(sys, "stderr"):
                    self.assertEqual(run_baselines.main(), 1)
            lines = {path.name: len(path.read_text().splitlines()) for path in results.glob("*.jsonl")}
            self.assertEqual(lines, {"scores.jsonl": 30, "comparisons.jsonl": 15, "trials.jsonl": 60})


@unittest.skipUnless(HAS_MODELS, "the extra `baselines` is not installed")
class ModelTest(unittest.TestCase):
    def models(self) -> Sequence[Any]:
        from syntheticdatalab.adapters.models import CatBoostModel, RidgeModel

        return RidgeModel(CATEGORICAL, PARTITIONS), CatBoostModel(CATEGORICAL)

    def test_learning_curve_smoke(self) -> None:
        curve = nested_days(PARTITIONS.train, (2, 30), 17)
        for model in self.models():
            with self.subTest(model.name):
                results = [
                    search(model, TRAIN, DEVELOPMENT, PARTITIONS, days, trials=3, seed=17) for days in curve.values()
                ]
                few, many = (result.best.development_mae for result in results)
                self.assertLess(many, few)
                self.assertLess(many, 15)

    def test_repeated_fit_gives_the_same_predictions(self) -> None:
        rows = [case.values for case in DEVELOPMENT.cases]
        for model in self.models():
            with self.subTest(model.name):
                parameters = model.sample(Random(1))
                first, second = (model.fit(TRAIN, parameters, 17)(rows) for _ in range(2))
                self.assertEqual(first, second)

    def test_unknown_category_and_missing_value(self) -> None:
        for model in self.models():
            with self.subTest(model.name):
                predict = model.fit(TRAIN, model.sample(Random(1)), 17)
                self.assertEqual(len(predict([(23, 0.5), (float("nan"), float("nan"))])), 2)


class FrozenStudyTest(unittest.TestCase):
    def test_every_model_gets_the_same_budget(self) -> None:
        study = run_baselines.read_study()
        amounts = {
            model: [v.train_days for v in study.variants if v.model == model] for model in ("ridge", "catboost")
        }
        self.assertEqual(amounts["ridge"], amounts["catboost"])
        self.assertEqual(max(amounts["ridge"]), 540)
        protocol = json.loads((PROTOCOL / "protocol.yaml").read_text(encoding="utf-8"))
        self.assertEqual(protocol["version"], 2)
        self.assertEqual(protocol["budget"]["search_trials"]["value"], study.trials)
        self.assertEqual(protocol["budget"]["test_evaluations"]["value"], 1)

    @unittest.skipUnless(run_baselines.TABLE.exists(), "the source table was not downloaded")
    def test_frozen_partitions_are_loaded(self) -> None:
        data, split = run_baselines.load_data()
        parts = (len(data.train.cases), len(data.development.cases), len(data.test.inputs))
        self.assertEqual(parts, (12835, 2040, 2168))
        self.assertEqual(len(split.partitions.train), 540)

    @unittest.skipUnless(has_module("bb_contracts.studies"), "the installed ResearchKit has no `studies`")
    def test_files_are_valid(self) -> None:
        from bb_contracts import Protocol
        from bb_contracts.studies import StudyPlan

        for reader, name in ((Protocol, "protocol.yaml"), (StudyPlan, "study.json")):
            data = json.loads((PROTOCOL / name).read_text(encoding="utf-8"))
            self.assertEqual(reader.from_json(data).to_json(), data)


class PublishedResultTest(unittest.TestCase):
    """The report names the values of the result files, and each run has its full budget."""

    def lines(self, name: str) -> list[dict[str, Any]]:
        text = (run_baselines.RESULTS / name).read_text(encoding="utf-8")
        return [json.loads(line) for line in text.splitlines()]

    def test_report_matches_the_result_files(self) -> None:
        report = (ROOT / "reports" / "trtr-baseline.md").read_text(encoding="utf-8")
        for name, key in (("scores.jsonl", "estimate"), ("comparisons.jsonl", "difference")):
            for item in self.lines(name):
                text = f"{item[key]:.1f} ({item['lower']:.1f} to {item['upper']:.1f})"
                self.assertIn(text, report)

    def test_equal_budget_was_spent(self) -> None:
        study = run_baselines.read_study()
        runs = {study.run_id(variant, seed) for variant in study.variants for seed in study.seeds}
        self.assertEqual({score["run_id"] for score in self.lines("scores.jsonl")}, runs)
        trials = self.lines("trials.jsonl")
        self.assertEqual(Counter(trial["run_id"] for trial in trials), dict.fromkeys(runs, study.trials))
        self.assertEqual(sum(trial["selected"] for trial in trials), len(runs))

    @unittest.skipUnless(has_module("bb_contracts.results"), "the installed ResearchKit has no `results`")
    def test_scores_are_valid(self) -> None:
        from bb_contracts import Score

        for data in self.lines("scores.jsonl"):
            self.assertEqual(Score.from_json(data).to_json(), data)


if __name__ == "__main__":
    unittest.main()

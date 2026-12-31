"""Time split, sealed test and preprocessing, run without the source table."""

import json
import math
import sys
import unittest
from datetime import date, timedelta
from importlib.util import find_spec
from pathlib import Path
from typing import Any

import package_path  # noqa: F401
import researchkit_double
from researchkit_modules import has_module

from syntheticdatalab.adapters.bike_sharing import CATEGORICAL, read_bike_sharing
from syntheticdatalab.domain.demand import DemandCase, DemandTable
from syntheticdatalab.domain.demand_split import split_demand
from syntheticdatalab.domain.lineage import DaySplit, LeakageError, Partitions, split_days
from syntheticdatalab.domain.preprocessing import fit_preprocessing

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import freeze_split  # noqa: E402

PROTOCOL = ROOT / "protocols" / "tabular" / "v1"
REAL = ROOT / "data" / "raw" / "bike-sharing" / "hour.csv"


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def days(first: str, count: int) -> list[date]:
    return [date.fromisoformat(first) + timedelta(index) for index in range(count)]


def groups(*names: str) -> frozenset[str]:
    return frozenset(names)


class SplitDaysTest(unittest.TestCase):
    def test_blocks_and_embargo(self) -> None:
        split = split_days(days("2012-02-26", 9), date(2012, 3, 1), date(2012, 3, 4), 1)
        self.assertEqual(split.partitions.train, groups("2012-02-26", "2012-02-27", "2012-02-28"))
        self.assertEqual(split.partitions.development, groups("2012-03-01", "2012-03-02"))
        self.assertEqual(split.partitions.test, groups("2012-03-04", "2012-03-05"))
        self.assertEqual(split.excluded, groups("2012-02-29", "2012-03-03"))

    def test_no_date_overlap(self) -> None:
        cases = {
            "test before training": (groups("2012-01-09"), groups("2012-01-05"), groups("2012-01-01")),
            "one training day after the first test day": (
                groups("2012-01-01", "2012-01-10"), groups("2012-01-05"), groups("2012-01-09"),
            ),
            "development after the test": (groups("2012-01-01"), groups("2012-01-09"), groups("2012-01-05")),
        }  # fmt: skip
        for name, parts in cases.items():
            with self.subTest(name), self.assertRaises(LeakageError):
                DaySplit(Partitions(*parts), frozenset(), 0)

    def test_embargo_counts_whole_days_between_the_partitions(self) -> None:
        partitions = Partitions(groups("2012-01-01"), groups("2012-01-04"), groups("2012-01-07"))
        DaySplit(partitions, frozenset(), 2)
        with self.assertRaisesRegex(LeakageError, "embargo"):
            DaySplit(partitions, frozenset(), 3)
        with self.assertRaisesRegex(ValueError, "negative"):
            DaySplit(partitions, frozenset(), -1)

    def test_excluded_day_in_a_partition(self) -> None:
        partitions = Partitions(groups("2012-01-01"), groups("2012-01-04"), groups("2012-01-07"))
        with self.assertRaisesRegex(LeakageError, "excluded"):
            DaySplit(partitions, groups("2012-01-04"), 0)

    def test_group_that_is_no_day(self) -> None:
        for name in ("day-01", "20120101"):
            partitions = Partitions(groups(name), groups("2012-01-04"), groups("2012-01-07"))
            with self.subTest(name), self.assertRaisesRegex(ValueError, "not a day"):
                DaySplit(partitions, frozenset(), 0)

    def test_empty_partition(self) -> None:
        with self.assertRaisesRegex(LeakageError, "no groups"):
            split_days(days("2012-01-01", 5), date(2012, 1, 3), date(2012, 2, 1), 0)


def table(*rows: tuple[str, float, float, int]) -> DemandTable:
    """Build a table from day, hour, temperature and demand."""
    return DemandTable(
        ("hr", "temp"),
        tuple(DemandCase(f"{day}-{hour:02}", day, (hour, temp), target) for day, hour, temp, target in rows),
    )


SPLIT = DaySplit(
    Partitions(groups("2012-01-01", "2012-01-02"), groups("2012-01-04"), groups("2012-01-06")),
    groups("2012-01-03", "2012-01-05"),
    1,
)
TABLE = table(
    ("2012-01-01", 0, 0.1, 10),
    ("2012-01-01", 1, 0.2, 20),
    ("2012-01-02", 1, 0.6, 30),
    ("2012-01-03", 2, 0.9, 40),
    ("2012-01-04", 3, 0.8, 50),
    ("2012-01-05", 4, 0.9, 60),
    ("2012-01-06", 5, 1.0, 71),
    ("2012-01-06", 6, 0.0, 72),
)


class SealedTestTest(unittest.TestCase):
    def test_cases_follow_their_day(self) -> None:
        split = split_demand(TABLE, SPLIT)
        self.assertEqual([case.target for case in split.train.cases], [10, 20, 30])
        self.assertEqual([case.target for case in split.development.cases], [50])
        self.assertEqual([case.case_id for case in split.test.inputs], ["2012-01-06-05", "2012-01-06-06"])

    def test_inputs_and_text_do_not_show_the_labels(self) -> None:
        test = split_demand(TABLE, SPLIT).test
        self.assertFalse(hasattr(test.inputs[0], "target"))
        self.assertNotIn("71", repr(test))

    def test_labels_need_a_complete_set_of_predictions(self) -> None:
        test = split_demand(TABLE, SPLIT).test
        complete = {"2012-01-06-05": 1.0, "2012-01-06-06": 2.0}
        self.assertEqual(test.references(complete), {"2012-01-06-05": 71, "2012-01-06-06": 72})
        cases = {
            "none": {},
            "one missing": {"2012-01-06-05": 1.0},
            "unknown case": {**complete, "2012-01-04-03": 1.0},
            "not finite": {**complete, "2012-01-06-06": math.nan},
        }
        for name, predictions in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, "prediction"):
                test.references(predictions)

    def test_table_and_split_have_to_name_the_same_days(self) -> None:
        with self.assertRaisesRegex(LeakageError, "belongs to no partition"):
            split_demand(table(*[("2012-01-07", 0, 0.1, 1)]), SPLIT)
        with self.assertRaisesRegex(LeakageError, "without a case"):
            split_demand(DemandTable(TABLE.features, TABLE.cases[:-2]), SPLIT)


class PreprocessingTest(unittest.TestCase):
    def test_fit_on_train_only(self) -> None:
        partitions = SPLIT.partitions
        split = split_demand(TABLE, SPLIT)
        fitted = fit_preprocessing(split.train, ("hr",), partitions)
        self.assertEqual(fitted.categories, {"hr": (0, 1)})
        self.assertAlmostEqual(fitted.numeric["temp"].mean, 0.3)
        self.assertAlmostEqual(fitted.numeric["temp"].median, 0.2)
        self.assertEqual(fitted.names, ("hr=0", "hr=1", "temp"))
        for forbidden in (TABLE, split.development):
            with self.assertRaisesRegex(LeakageError, "training"):
                fit_preprocessing(forbidden, ("hr",), partitions)

    def test_later_values_use_the_training_statistics(self) -> None:
        split = split_demand(TABLE, SPLIT)
        fitted = fit_preprocessing(split.train, ("hr",), SPLIT.partitions)
        scale = math.sqrt((0.2**2 + 0.1**2 + 0.3**2) / 3)
        unknown_hour = fitted.transform(split.test.inputs[0].values)
        self.assertEqual(unknown_hour[:2], (0.0, 0.0))
        self.assertAlmostEqual(unknown_hour[2], 0.7 / scale)
        missing = fitted.transform((math.nan, math.nan))
        self.assertEqual(missing[:2], (0.0, 0.0))
        self.assertAlmostEqual(missing[2], -0.1 / scale)
        with self.assertRaisesRegex(ValueError, "values"):
            fitted.transform((1,))

    def test_missing_values_in_training(self) -> None:
        rows = table(("2012-01-01", 0, 0.2, 1), ("2012-01-01", 1, math.nan, 1), ("2012-01-01", 2, 0.4, 1))
        fitted = fit_preprocessing(rows, ("hr",), SPLIT.partitions)
        self.assertAlmostEqual(fitted.transform((0, math.nan))[3], 0.0)
        empty = table(("2012-01-01", 0, math.nan, 1))
        with self.assertRaisesRegex(ValueError, "temp"):
            fit_preprocessing(empty, ("hr",), SPLIT.partitions)

    def test_constant_feature(self) -> None:
        fitted = fit_preprocessing(table(("2012-01-01", 0, 0.5, 1)), ("hr",), SPLIT.partitions)
        self.assertEqual(fitted.transform((0, 0.5)), (1.0, 0.0))

    def test_unknown_categorical_feature(self) -> None:
        with self.assertRaisesRegex(ValueError, "season"):
            fit_preprocessing(table(("2012-01-01", 0, 0.5, 1)), ("season",), SPLIT.partitions)


class FrozenProtocolContract:
    """The frozen files hold with every implementation of the split manifest."""

    def read(self, data: dict[str, Any]) -> Any:
        raise NotImplementedError

    def test_frozen_split(self) -> None:
        split = DaySplit.from_manifest(self.read(load(PROTOCOL / "splits.json")), freeze_split.EMBARGO_DAYS)
        parts = split.partitions
        blocks = [(min(part), max(part), len(part)) for part in (parts.train, parts.development, parts.test)]
        self.assertEqual(
            blocks,
            [
                ("2011-01-01", "2012-06-23", 540),
                ("2012-07-01", "2012-09-23", 85),
                ("2012-10-01", "2012-12-31", 92),
            ],
        )
        self.assertEqual(len(split.excluded), 14)


class DoubleTest(FrozenProtocolContract, unittest.TestCase):
    def read(self, data: dict[str, Any]) -> Any:
        return researchkit_double.SplitManifest.from_json(data)


@unittest.skipUnless(find_spec("bb_contracts"), "bb-research-contracts is not installed")
class ResearchKitTest(FrozenProtocolContract, unittest.TestCase):
    def read(self, data: dict[str, Any]) -> Any:
        from bb_contracts import SplitManifest

        return SplitManifest.from_json(data)

    @unittest.skipUnless(has_module("bb_contracts.specs"), "the installed ResearchKit has no `specs`")
    def test_protocol_is_valid(self) -> None:
        from bb_contracts import Protocol

        data = load(PROTOCOL / "protocol.yaml")
        self.assertEqual(Protocol.from_json(data).to_json(), data)


class FrozenFilesTest(unittest.TestCase):
    def test_split_is_reproducible(self) -> None:
        self.assertEqual((PROTOCOL / "splits.json").read_text(encoding="utf-8"), freeze_split.content())

    def test_task_is_declared_as_retrospective(self) -> None:
        protocol = load(PROTOCOL / "protocol.yaml")
        self.assertTrue(protocol["task"].startswith("Retrospective estimate"))
        self.assertEqual([metric["name"] for metric in protocol["metric_specs"]], ["real_test_mae"])


@unittest.skipUnless(REAL.exists(), "the source table was not downloaded")
class SourceTest(unittest.TestCase):
    def test_source_table_fits_the_frozen_split(self) -> None:
        manifest = researchkit_double.DatasetManifest.from_json(
            load(ROOT / "data" / "manifests" / "bike-sharing.json")
        )
        source = read_bike_sharing(REAL, manifest, "training")
        frozen = researchkit_double.SplitManifest.from_json(load(PROTOCOL / "splits.json"))
        day_split = DaySplit.from_manifest(frozen, freeze_split.EMBARGO_DAYS)
        split = split_demand(source, day_split)
        excluded = sum(case.group in day_split.excluded for case in source.cases)
        parts = (len(split.train.cases), len(split.development.cases), len(split.test.inputs))
        self.assertEqual(sum(parts) + excluded, 17379)
        fitted = fit_preprocessing(split.train, CATEGORICAL, day_split.partitions)
        self.assertEqual(len(fitted.transform(split.test.inputs[0].values)), len(fitted.names))


if __name__ == "__main__":
    unittest.main()

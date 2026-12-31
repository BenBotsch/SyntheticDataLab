"""Leakage rules for partitions, synthetic samples and time series."""

import json
import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta, tzinfo
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import package_path  # noqa: F401

from syntheticdatalab.domain.lineage import (
    LeakageError,
    Lineage,
    ObservedFit,
    Partitions,
    TimedCase,
    check_lineage,
    check_time_order,
)

CASES = Path(__file__).resolve().parent.parent / "data/synthetic_examples/partition-leakage/cases.json"
PARTS = Partitions(frozenset({"u", "v"}), frozenset({"w"}), frozenset({"z"}))
GROUP_OF = {"u1": "u", "v1": "v", "w1": "w", "z1": "z", "x1": "x"}


def split(*partitions: tuple[str, set[str]]) -> Any:
    """Build a split that checks nothing itself."""
    return SimpleNamespace(partitions=[SimpleNamespace(name=n, groups=g) for n, g in partitions])


class SummerTimeEnds(tzinfo):
    """Zone in which the hour repeats. Windows has no time zone database for `zoneinfo`."""

    def utcoffset(self, dt: datetime | None) -> timedelta:
        return timedelta(hours=-5 if dt and dt.fold else -4)


class PartitionsTest(unittest.TestCase):
    def test_overlapping_groups(self) -> None:
        for train, development, test in (("a", "a", "c"), ("a", "b", "a"), ("a", "b", "b")):
            with self.subTest(parts=(train, development, test)):
                with self.assertRaisesRegex(LeakageError, "assigned more than once"):
                    Partitions(frozenset(train), frozenset(development), frozenset(test))

    def test_empty_partition(self) -> None:
        for name in ("train", "development", "test"):
            with self.subTest(name=name), self.assertRaisesRegex(LeakageError, f"'{name}' has no groups"):
                replace(PARTS, **{name: frozenset()})

    def test_missing_renamed_extra_or_repeated_partition(self) -> None:
        train, development, test = ("train", {"a"}), ("development", {"b"}), ("test", {"c"})
        cases = [
            (train, test),
            (train, ("dev", {"b"}), test),
            (train, development, test, ("extra", {"d"})),
            (train, ("train", {"d"}), development, test),
        ]
        for partitions in cases:
            with self.subTest(partitions=partitions), self.assertRaisesRegex(LeakageError, "exactly"):
                Partitions.from_split(split(*partitions))

    def test_from_split_does_not_trust_the_manifest(self) -> None:
        with self.assertRaisesRegex(LeakageError, "assigned more than once"):
            Partitions.from_split(split(("train", {"a"}), ("development", {"b"}), ("test", {"a"})))


class DirectTransformationTest(unittest.TestCase):
    def check(self, *parents: str) -> None:
        check_lineage([Lineage("s", parents, None, "r", "jitter")], PARTS, GROUP_OF)

    def test_parent(self) -> None:
        self.check("u1", "v1")
        for parent in ("w1", "z1", "x1"):
            with self.subTest(parent=parent):
                with self.assertRaisesRegex(LeakageError, "outside the training partition"):
                    self.check("u1", parent)

    def test_parent_without_known_group(self) -> None:
        with self.assertRaisesRegex(LeakageError, "unknown group"):
            self.check("u1", "u")

    def test_missing_parents(self) -> None:
        for parents in ((), None):
            with self.subTest(parents=parents), self.assertRaisesRegex(ValueError, "parent"):
                Lineage("s", parents, None, "r", "jitter")  # type: ignore[arg-type]

    def test_fitted_component_needs_a_recorded_fit(self) -> None:
        sample = Lineage("s", ("u1",), "m", "r", "patch")
        with self.assertRaisesRegex(LeakageError, "no recorded fit"):
            check_lineage([sample], PARTS, GROUP_OF)
        check_lineage([sample], PARTS, GROUP_OF, [ObservedFit("m", frozenset("u"), frozenset("u"))])

    def test_unnamed_records(self) -> None:
        for sample_id, recipe, name in (("", "r", "jitter"), ("s", "", "jitter"), ("s", "r", "")):
            with self.subTest(values=(sample_id, recipe, name)), self.assertRaises(ValueError):
                Lineage(sample_id, ("u1",), None, recipe, name)
        with self.assertRaisesRegex(ValueError, "training_manifest"):
            ObservedFit("", frozenset("u"), frozenset("u"))

    def test_text_is_not_a_parent_list(self) -> None:
        with self.assertRaisesRegex(ValueError, "parent_ids"):
            Lineage("s", "u1", None, "r", "jitter")  # type: ignore[arg-type]

    def test_one_bad_sample_among_many_is_found(self) -> None:
        good = Lineage("s", ("u1",), None, "r", "jitter")
        with self.assertRaisesRegex(LeakageError, "'bad'"):
            check_lineage([good, Lineage("bad", ("z1",), None, "r", "jitter"), good], PARTS, GROUP_OF)


class GenerativeMethodTest(unittest.TestCase):
    sample = Lineage("s", (), "m", "r", None)

    def check(self, observed: set[str], permitted: set[str]) -> None:
        fit = ObservedFit("m", frozenset(observed), frozenset(permitted))
        check_lineage([self.sample], PARTS, GROUP_OF, [fit])

    def test_observed_groups_within_the_permitted_groups(self) -> None:
        self.check({"u"}, {"u"})
        self.check({"u"}, {"u", "v"})

    def test_observed_group_that_is_not_permitted(self) -> None:
        with self.assertRaisesRegex(LeakageError, "not permitted"):
            self.check({"u", "v"}, {"u"})

    def test_permitted_group_outside_training(self) -> None:
        with self.assertRaisesRegex(LeakageError, "outside the training partition"):
            self.check({"u"}, {"u", "z"})

    def test_leaking_fit_is_found_without_samples(self) -> None:
        with self.assertRaises(LeakageError):
            check_lineage([], PARTS, {}, [ObservedFit("m", frozenset("z"), frozenset("z"))])

    def test_empty_fit(self) -> None:
        with self.assertRaisesRegex(ValueError, "observed no groups"):
            self.check(set(), {"u"})

    def test_unknown_or_ambiguous_manifest(self) -> None:
        with self.assertRaisesRegex(LeakageError, "no recorded fit"):
            check_lineage([self.sample], PARTS, GROUP_OF)
        fit = ObservedFit("m", frozenset("u"), frozenset("u"))
        with self.assertRaisesRegex(LeakageError, "two fits"):
            check_lineage([self.sample], PARTS, GROUP_OF, [fit, fit])

    def test_invented_parents_and_missing_manifest(self) -> None:
        with self.assertRaisesRegex(ValueError, "names parents"):
            Lineage("s", ("u1",), "m", "r", None)
        with self.assertRaisesRegex(ValueError, "training_manifest"):
            Lineage("s", (), None, "r", None)


class TimeOrderTest(unittest.TestCase):
    parts = Partitions(frozenset({"day-01", "day-02"}), frozenset({"day-04"}), frozenset({"day-06"}))
    embargo = timedelta(hours=47)

    def setUp(self) -> None:
        self.cases = [
            TimedCase(
                case["group"],
                *(datetime.fromisoformat(case[key]) for key in ("predicted_at", "inputs_known_at", "label_known_at")),
            )
            for case in json.loads(CASES.read_text(encoding="utf-8"))
        ]

    def test_embargo_boundary(self) -> None:
        check_time_order(self.cases, self.parts, self.embargo)
        with self.assertRaisesRegex(LeakageError, "'train'.*'development'"):
            check_time_order(self.cases, self.parts, self.embargo + timedelta(microseconds=1))

    def test_order_of_the_input_does_not_matter(self) -> None:
        check_time_order(reversed(self.cases), self.parts, self.embargo)

    def test_partitions_in_the_wrong_order(self) -> None:
        for swapped in (
            Partitions(self.parts.development, self.parts.train, self.parts.test),
            Partitions(self.parts.train, self.parts.test, self.parts.development),
        ):
            with self.subTest(parts=swapped), self.assertRaisesRegex(LeakageError, "embargo"):
                check_time_order(self.cases, swapped, timedelta(0))

    def test_label_that_is_known_too_late(self) -> None:
        self.cases[0] = replace(self.cases[0], label_known_at=self.cases[3].predicted_at)
        with self.assertRaisesRegex(LeakageError, "embargo"):
            check_time_order(self.cases, self.parts, timedelta(hours=1))

    def test_input_that_is_known_after_the_forecast(self) -> None:
        case = self.cases[0]
        replace(case, inputs_known_at=case.predicted_at)
        with self.assertRaisesRegex(LeakageError, "inputs"):
            replace(case, inputs_known_at=case.predicted_at + timedelta(seconds=1))

    def test_label_that_is_known_at_the_forecast(self) -> None:
        with self.assertRaisesRegex(LeakageError, "label"):
            replace(self.cases[0], label_known_at=self.cases[0].predicted_at)

    def test_groups_and_cases_have_to_match(self) -> None:
        with self.assertRaisesRegex(LeakageError, "no partition"):
            check_time_order([*self.cases, replace(self.cases[0], group="day-03")], self.parts, self.embargo)
        with self.assertRaisesRegex(LeakageError, "without a case"):
            check_time_order(self.cases[:-1], self.parts, self.embargo)

    def test_invalid_times_and_embargo(self) -> None:
        with self.assertRaisesRegex(ValueError, "time zone"):
            replace(self.cases[0], predicted_at=datetime(2024, 1, 1, 8))
        with self.assertRaisesRegex(ValueError, "negative"):
            check_time_order(self.cases, self.parts, timedelta(hours=-1))

    def test_repeated_hour_at_the_end_of_summer_time(self) -> None:
        zone = SummerTimeEnds()
        first = datetime(2024, 11, 3, 1, 30, tzinfo=zone)
        case = TimedCase("g", first, first, first.replace(fold=1))
        self.assertEqual(case.label_known_at - case.predicted_at, timedelta(hours=1))
        self.assertEqual(case.predicted_at.tzinfo, UTC)


if __name__ == "__main__":
    unittest.main()

"""Checks for the files in the examples folder."""

import json
import runpy
import sqlite3
import unittest
from pathlib import Path

from researchkit_modules import has_module

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class ExampleFilesTest(unittest.TestCase):
    def test_recipe_uses_training_groups_and_names_parents(self) -> None:
        recipe = json.loads((EXAMPLES / "steel-recipe.json").read_text(encoding="utf-8"))
        self.assertTrue(recipe["parent_split"].endswith("/train"))
        for item in recipe["sample_lineage"]:
            self.assertTrue(item["parents"])

    def test_query_groups_the_demand(self) -> None:
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute("CREATE TABLE demand (season INT, workingday INT, hr INT, cnt INT)")
        db.executemany("INSERT INTO demand VALUES (?,?,?,?)", [(1, 0, 8, 10), (1, 0, 8, 20), (1, 1, 8, 5)])
        rows = db.execute((EXAMPLES / "demand_by_hour.sql").read_text(encoding="utf-8")).fetchall()
        self.assertEqual(rows, [(1, 0, 8, 2, 15.0), (1, 1, 8, 1, 5.0)])

    def test_pilot_excludes_target_components(self) -> None:
        study = json.loads((EXAMPLES / "sy-pilot-001.json").read_text(encoding="utf-8"))
        self.assertLessEqual({"instant", "casual", "registered"}, set(study["fixed"]["excluded_features"].split(",")))
        self.assertEqual(study["fixed"]["target"], "cnt")

    def test_pilot_has_the_form_of_a_frozen_study(self) -> None:
        pilot = json.loads((EXAMPLES / "sy-pilot-001.json").read_text(encoding="utf-8"))
        frozen = json.loads((EXAMPLES.parent / "protocols/tabular/v2/study.json").read_text(encoding="utf-8"))
        self.assertEqual(pilot.keys(), frozen.keys())
        for value in pilot["fixed"].values():
            self.assertIsInstance(value, bool | int | float | str)

    @unittest.skipUnless(has_module("bb_contracts.studies"), "the installed ResearchKit has no `studies`")
    def test_pilot_is_a_valid_study_plan(self) -> None:
        from bb_contracts.studies import StudyPlan

        data = json.loads((EXAMPLES / "sy-pilot-001.json").read_text(encoding="utf-8"))
        self.assertEqual(StudyPlan.from_json(data).to_json(), data)

    def test_partition_control_blocks_leakage(self) -> None:
        check_split = runpy.run_path(str(EXAMPLES / "partition_control.py"))["check_split"]
        parts = {"train": {"u", "v"}, "dev": {"w"}, "test": {"z"}}
        check_split(parts, [{"u", "v"}])
        cases = [
            (parts, [{"u", "z"}], "invalid parents"),
            (parts, [set()], "invalid parents"),
            ({**parts, "dev": {"u"}}, [], "group leakage"),
            ({**parts, "test": set()}, [], "missing partition"),
        ]
        for partitions, parents, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                check_split(partitions, parents)

    def test_total_variation_distance(self) -> None:
        tv = runpy.run_path(str(EXAMPLES / "partition_control.py"))["tv"]
        self.assertEqual(tv("aaab", "aabb"), 0.25)
        self.assertEqual(tv(["a", None], ["a", "a"]), 0.5)
        with self.assertRaisesRegex(ValueError, "empty"):
            tv([], ["a"])


if __name__ == "__main__":
    unittest.main()

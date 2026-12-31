"""Checks for the example recipe and the analytical query."""

import json
import sqlite3
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()

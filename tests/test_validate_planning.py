"""Regression tests for the planning check."""

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_planning import check_links, check_planning  # noqa: E402


class PlanningCheckTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(ROOT / "docs" / "planning", self.root / "docs" / "planning")
        self.features = sorted((self.root / "docs" / "planning" / "features").glob("*.md"))

    def replace(self, path: Path, old: str, new: str) -> None:
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_repository_is_consistent(self) -> None:
        self.assertEqual(check_planning(ROOT) + check_links(ROOT), [])

    def test_missing_feature_file_is_reported(self) -> None:
        self.features[-1].unlink()
        self.assertTrue(
            any("backlog and feature files differ" in e for e in check_planning(self.root))
        )

    def test_status_drift_is_reported(self) -> None:
        self.replace(self.features[-1], "status: ", "status: cancelled\nprevious: ")
        self.assertTrue(any("backlog row differs" in e for e in check_planning(self.root)))

    def test_unknown_dependency_is_reported(self) -> None:
        self.replace(self.features[-1], "depends_on: [", "depends_on: [XX-01-01, ")
        self.assertTrue(any("unknown dependency XX-01-01" in e for e in check_planning(self.root)))

    def test_cycle_is_reported(self) -> None:
        first, second = self.features[0], self.features[1]
        second_id = second.name[:8]
        self.assertIn(first.name[:8], second.read_text(encoding="utf-8").split("---")[1])
        self.replace(first, "depends_on: [", f"depends_on: [{second_id}, ")
        self.assertTrue(any("dependency cycle" in e for e in check_planning(self.root)))

    def test_broken_link_is_reported(self) -> None:
        (self.root / "page.md").write_text("[gone](missing.md)\n", encoding="utf-8")
        self.assertIn("page.md: broken link missing.md", check_links(self.root))


if __name__ == "__main__":
    unittest.main()

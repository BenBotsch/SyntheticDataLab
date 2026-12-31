"""One contract for the split manifest, run with the test double and with ResearchKit."""

import copy
import hashlib
import json
import unittest
from importlib.util import find_spec
from pathlib import Path
from typing import Any

import package_path  # noqa: F401
import researchkit_double

from syntheticdatalab.domain.lineage import Lineage, Partitions, check_lineage

DATA = Path(__file__).resolve().parent.parent / "data"
FIXTURE = DATA / "synthetic_examples" / "partition-leakage"


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


class SplitContract:
    """Rules that every implementation of the split manifest has to fulfil."""

    def read(self, data: dict[str, Any]) -> Any:
        raise NotImplementedError

    def seal(self, data: dict[str, Any]) -> dict[str, Any]:
        """Renew the digest, so that a test reaches the rule behind it."""
        return data

    def changed(self, **partitions: list[str]) -> dict[str, Any]:
        data = copy.deepcopy(load(FIXTURE / "split_manifest.json"))
        data["partitions"].update(partitions)
        return self.seal(data)

    def test_groups_are_readable(self) -> None:
        partitions = Partitions.from_split(self.read(self.changed()))
        self.assertEqual(partitions.train, {"day-01", "day-02"})
        self.assertEqual(partitions.development, {"day-04"})
        self.assertEqual(partitions.test, {"day-06"})

    def test_overlapping_groups(self) -> None:
        with self.assertRaisesRegex(ValueError, "assigned more than once"):
            Partitions.from_split(self.read(self.changed(test=["day-01", "day-06"])))

    def test_empty_partition(self) -> None:
        with self.assertRaisesRegex(ValueError, "has no groups"):
            Partitions.from_split(self.read(self.changed(test=[])))

    def test_parent(self) -> None:
        partitions = Partitions.from_split(self.read(self.changed()))
        group_of = {case["id"]: case["group"] for case in load(FIXTURE / "cases.json")}
        check_lineage([Lineage("syn-1", ("row-01", "row-03"), None, "r", "jitter")], partitions, group_of)
        with self.assertRaisesRegex(ValueError, "outside the training partition"):
            check_lineage([Lineage("syn-1", ("row-01", "row-05"), None, "r", "jitter")], partitions, group_of)


class DoubleTest(SplitContract, unittest.TestCase):
    def read(self, data: dict[str, Any]) -> Any:
        return researchkit_double.SplitManifest.from_json(data)


@unittest.skipUnless(find_spec("bb_contracts"), "bb-research-contracts is not installed")
class ResearchKitTest(SplitContract, unittest.TestCase):
    def read(self, data: dict[str, Any]) -> Any:
        from bb_contracts import SplitManifest

        return SplitManifest.from_json(data)

    def seal(self, data: dict[str, Any]) -> dict[str, Any]:
        from bb_contracts import digest_of

        content = {key: value for key, value in data.items() if key not in {"id", "digest"}}
        return {**data, "digest": str(digest_of(content))}

    def test_stored_manifests_are_valid(self) -> None:
        from bb_contracts import DatasetManifest

        self.read(load(FIXTURE / "split_manifest.json"))
        DatasetManifest.from_json(load(DATA / "manifests" / "partition-leakage.json"))


class FixtureTest(unittest.TestCase):
    def test_manifests_name_the_digest_of_the_cases(self) -> None:
        digest = hashlib.sha256((FIXTURE / "cases.json").read_bytes()).hexdigest()
        self.assertEqual(load(DATA / "manifests" / "partition-leakage.json")["sha256"], digest)
        self.assertEqual(load(FIXTURE / "split_manifest.json")["dataset_digest"], digest)


if __name__ == "__main__":
    unittest.main()

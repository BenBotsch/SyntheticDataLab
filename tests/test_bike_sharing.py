"""Import of the Bike Sharing table, run with the test double and with ResearchKit."""

import hashlib
import json
import tempfile
import unittest
from dataclasses import replace
from importlib.util import find_spec
from pathlib import Path
from typing import Any

import package_path  # noqa: F401
import researchkit_double

from syntheticdatalab.adapters.bike_sharing import read_bike_sharing
from syntheticdatalab.domain.demand import DemandCase, DemandTable

DATA = Path(__file__).resolve().parent.parent / "data"
FIXTURE = DATA / "synthetic_examples" / "bike-sharing" / "hour.csv"
REAL = DATA / "raw" / "bike-sharing" / "hour.csv"
FEATURES = (
    "season", "yr", "mnth", "hr", "holiday", "weekday", "workingday", "weathersit",
    "temp", "atemp", "hum", "windspeed",
)  # fmt: skip


def manifest_json(name: str) -> dict[str, Any]:
    return json.loads((DATA / "manifests" / f"{name}.json").read_text(encoding="utf-8"))


class ImportContract:
    """Rules that hold with every implementation of the dataset manifest."""

    def manifest(self, data: dict[str, Any]) -> Any:
        raise NotImplementedError

    def test_target_components_removed(self) -> None:
        table = read_bike_sharing(FIXTURE, self.manifest(manifest_json("bike-sharing-fixture")), "testing")
        self.assertEqual(table.features, FEATURES)
        self.assertEqual(len(table.cases), 5)
        self.assertEqual(
            table.cases[1],
            DemandCase("2011-02-07-08", "2011-02-07", (1, 0, 2, 8, 0, 1, 1, 2, 0.3, 0.35, 0.6, 0.0), 200),
        )

    def test_manifest_required(self) -> None:
        data = manifest_json("bike-sharing-fixture")
        for field in data:
            incomplete = {key: value for key, value in data.items() if key != field}
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.manifest(incomplete)
        with self.assertRaisesRegex(ValueError, "manifest"):
            read_bike_sharing(FIXTURE, None, "testing")  # type: ignore[arg-type]

    def test_manifest_has_to_match(self) -> None:
        data = manifest_json("bike-sharing-fixture")
        cases = [
            ({"sha256": "0" * 64}, "testing", "digest"),
            ({"schema_rev": "bike-sharing-hour@2"}, "testing", "schema"),
            ({"group_key": "hr"}, "testing", "group"),
            ({}, "training", "not permitted"),
        ]
        for change, use, message in cases:
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                read_bike_sharing(FIXTURE, self.manifest({**data, **change}), use)

    def test_manifest_of_the_source_is_valid(self) -> None:
        manifest = self.manifest(manifest_json("bike-sharing"))
        self.assertEqual(str(manifest.license_ref), "CC-BY-4.0")
        self.assertNotIn("redistribution", manifest.allowed_uses)


class DoubleTest(ImportContract, unittest.TestCase):
    def manifest(self, data: dict[str, Any]) -> Any:
        return researchkit_double.DatasetManifest.from_json(data)


@unittest.skipUnless(find_spec("bb_contracts"), "bb-research-contracts is not installed")
class ResearchKitTest(ImportContract, unittest.TestCase):
    def manifest(self, data: dict[str, Any]) -> Any:
        from bb_contracts import DatasetManifest

        return DatasetManifest.from_json(data)


class ContentTest(unittest.TestCase):
    """A table with a correct digest can still violate the schema."""

    def read(self, text: str) -> DemandTable:
        manifest = researchkit_double.DatasetManifest.from_json(manifest_json("bike-sharing-fixture"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hour.csv"
            path.write_bytes(text.encode())
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            return read_bike_sharing(path, replace(manifest, sha256=digest), "testing")

    def test_invalid_content(self) -> None:
        text = FIXTURE.read_text(encoding="utf-8")
        header, first = text.splitlines()[:2]
        cases = {
            "renamed component": (text.replace("casual", "guests", 1), "columns"),
            "additional column": (text.replace("cnt\n", "cnt,extra\n", 1), "columns"),
            "wrong sum": (text.replace(",1,4,5\n", ",1,4,6\n"), "line 2: .*sum"),
            "value out of range": (text.replace("2011-02-07,1,", "2011-02-07,5,", 1), "line 2: season"),
            "not a number": (text.replace(",0.25,", ",nan,"), "line 2: temp"),
            "empty value": (text.replace(",0.25,", ",,"), "line 2: temp"),
            "invalid date": (text.replace("2012-02-29", "2011-02-29"), "line 6: dteday"),
            "short date": (text.replace("2011-02-07", "20110207", 1), "line 2: dteday"),
            "missing field": (text.replace(",1,4,5\n", ",1,4\n"), "line 2: .*fields"),
            "additional field": (text.replace(",1,4,5\n", ",1,4,5,6\n"), "line 2: .*fields"),
            "repeated hour": (f"{header}\n{first}\n{first}\n", "more than once"),
            "no cases": (f"{header}\n", "no cases"),
            "empty file": ("", "columns"),
        }
        for name, (content, message) in cases.items():
            with self.subTest(name), self.assertRaisesRegex(ValueError, message):
                self.read(content)

    def test_windows_line_endings(self) -> None:
        text = FIXTURE.read_text(encoding="utf-8")
        self.assertEqual(self.read(text.replace("\n", "\r\n")), self.read(text))


class DemandTableTest(unittest.TestCase):
    case = DemandCase("c", "g", (1, 2), 3)

    def test_target_component_among_the_features_fails(self) -> None:
        DemandTable(("temp", "hum"), (self.case,))
        for name in ("casual", "registered", "cnt", "instant"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                DemandTable(("temp", name), (self.case,))

    def test_values_have_to_match_the_features(self) -> None:
        with self.assertRaisesRegex(ValueError, "values"):
            DemandTable(("temp",), (self.case,))

    def test_repeated_feature(self) -> None:
        with self.assertRaisesRegex(ValueError, "twice"):
            DemandTable(("temp", "temp"), (self.case,))


@unittest.skipUnless(REAL.exists(), "the source table was not downloaded")
class SourceTest(unittest.TestCase):
    def test_source_table(self) -> None:
        manifest = researchkit_double.DatasetManifest.from_json(manifest_json("bike-sharing"))
        table = read_bike_sharing(REAL, manifest, "training")
        self.assertEqual(len(table.cases), 17379)
        self.assertEqual(len({case.group for case in table.cases}), 731)


if __name__ == "__main__":
    unittest.main()

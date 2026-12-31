"""Mini suite: one complete comparison on the constructed fixture with the released packages.

The suite reads the table, splits it by day, selects two simple models and compares them with
`bb-research-contracts` and `bb-research-bench`. The network is blocked while it runs. The
errors of the models have no meaning, because the fixture has five constructed cases.
"""

import copy
import json
import socket
import sys
import unittest
from datetime import date
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path
from random import Random
from typing import Any

import package_path  # noqa: F401

from syntheticdatalab.adapters.bike_sharing import CATEGORICAL, read_bike_sharing
from syntheticdatalab.domain.baseline import Predict, search
from syntheticdatalab.domain.demand import DemandTable
from syntheticdatalab.domain.demand_split import split_demand
from syntheticdatalab.domain.lineage import DaySplit, split_days
from syntheticdatalab.domain.preprocessing import fit_preprocessing
from syntheticdatalab.domain.scoring import bootstrap_interval, daily_errors, mean_error

DATA = Path(__file__).resolve().parents[2] / "data"
TABLE = DATA / "synthetic_examples" / "bike-sharing" / "hour.csv"
MANIFEST = DATA / "manifests" / "bike-sharing-fixture.json"
PACKAGES = {"bb-research-contracts": "bb_contracts", "bb-research-bench": "bb_bench"}
DRAWS = 200


def installed(name: str) -> bool:
    try:
        distribution(name)
    except PackageNotFoundError:
        return False
    return True


class NetworkBlock:
    """Refuse every use of a socket in this process while the block is active."""

    def __init__(self) -> None:
        self.active = False

    def __call__(self, event: str, args: tuple[object, ...]) -> None:
        if self.active and event.startswith("socket."):
            raise PermissionError(f"the mini suite runs offline, but called {event}")


NETWORK = NetworkBlock()
# An audit hook also sees modules that imported `socket` earlier. Python cannot remove it.
sys.addaudithook(NETWORK)


class MeanModel:
    """Predict the mean demand of the training cases."""

    name = "mean"

    def sample(self, random: Random) -> dict[str, float]:
        return {"factor": random.uniform(0.5, 1.5)}

    def fit(self, table: DemandTable, parameters: dict[str, float], seed: int) -> Predict:
        mean = sum(case.target for case in table.cases) / len(table.cases)
        return lambda rows: [parameters["factor"] * mean] * len(rows)


class TemperatureModel(MeanModel):
    """Predict a demand that is proportional to the temperature."""

    name = "temperature"

    def fit(self, table: DemandTable, parameters: dict[str, float], seed: int) -> Predict:
        column = table.features.index("temp")
        total = sum(case.values[column] for case in table.cases)
        slope = parameters["factor"] * sum(case.target for case in table.cases) / total
        return lambda rows: [slope * row[column] for row in rows]


@unittest.skipUnless(all(map(installed, PACKAGES)), "the released packages of ResearchKit are not installed")
class MiniSuiteTest(unittest.TestCase):
    def setUp(self) -> None:
        NETWORK.active = True
        self.addCleanup(setattr, NETWORK, "active", False)

    def split_manifest(self) -> dict[str, Any]:
        """Describe the split of the four days of the fixture as a record of ResearchKit."""
        from bb_contracts import digest_of

        days = [date(2011, 2, 7), date(2011, 2, 8), date(2011, 7, 4), date(2012, 2, 29)]
        parts = split_days(days, days[1], days[2], 0).partitions
        body = {
            "dataset_digest": json.loads(MANIFEST.read_text(encoding="utf-8"))["sha256"],
            "method": "time_block@1",
            "seed": 0,
            "partitions": {
                "train": sorted(parts.train),
                "development": sorted(parts.development),
                "test": sorted(parts.test),
            },
            "exclusions": [],
        }
        return {"id": "bike-sharing-fixture-time", **body, "digest": str(digest_of(body))}

    def test_network_is_blocked(self) -> None:
        with self.assertRaisesRegex(PermissionError, "offline"):
            socket.create_connection(("127.0.0.1", 9), timeout=1)

    def test_packages_come_from_the_index(self) -> None:
        for name, module in PACKAGES.items():
            with self.subTest(name):
                package = distribution(name)
                # Installers write this file for a folder, a repository or a single wheel.
                self.assertIsNone(package.read_text("direct_url.json"))
                expected = Path(str(package.locate_file(f"{module}/__init__.py"))).resolve()
                self.assertEqual(Path(__import__(module).__file__).resolve(), expected)

    def test_changed_split_is_refused(self) -> None:
        from bb_contracts import SplitManifest

        data = self.split_manifest()
        SplitManifest.from_json(data)
        changed = copy.deepcopy(data)
        changed["partitions"]["train"].append(changed["partitions"]["test"].pop())
        with self.assertRaisesRegex(ValueError, "digest"):
            SplitManifest.from_json(changed)

    def test_mini_suite_offline(self) -> None:
        from bb_bench import Score, Weighting, paired_difference
        from bb_contracts import DatasetManifest, SplitManifest

        manifest = DatasetManifest.from_json(json.loads(MANIFEST.read_text(encoding="utf-8")))
        frozen = SplitManifest.from_json(self.split_manifest())
        self.assertEqual(frozen.dataset_digest, manifest.sha256)
        day_split = DaySplit.from_manifest(frozen, 0)
        data = split_demand(read_bike_sharing(TABLE, manifest, "testing"), day_split)
        parts = day_split.partitions
        prepared = fit_preprocessing(data.train, CATEGORICAL, parts)
        self.assertEqual(len(prepared.transform(data.test.inputs[0].values)), len(prepared.names))

        days = {case.case_id: case.group for case in data.test.inputs}
        rows = [case.values for case in data.test.inputs]
        errors, scores = [], []
        for model in (MeanModel(), TemperatureModel()):
            result = search(model, data.train, data.development, parts, parts.train, trials=3, seed=17)
            predictions = dict(zip(days, result.predict(rows), strict=True))
            references = data.test.references(predictions)
            errors.append(daily_errors(days, predictions, references))
            scores.append([Score(c, days[c], abs(predictions[c] - references[c])) for c in days])

        measured = paired_difference(*scores, higher_is_better=False, weighting=Weighting.CASES, seed=0, draws=DRAWS)
        change = [(second - first, n) for (first, n), (second, _) in zip(*errors, strict=True)]
        self.assertNotEqual(measured.difference, 0)
        self.assertAlmostEqual(measured.difference, mean_error(change))
        self.assertEqual((measured.groups, measured.cases), (2, 2))

    def test_interval_agrees_with_the_released_package(self) -> None:
        """Blocks of one day are the resampling of whole groups. The fixture has too few days for this."""
        from bb_bench import Score, Weighting, paired_difference

        noise = Random(1)
        days = {f"{day}-{case}": f"2012-01-{day:02}" for day in range(1, 21) for case in range(1 + day % 3)}
        first, second = ({case: noise.uniform(0, 50) for case in days} for _ in range(2))
        measured = paired_difference(
            *([Score(case, days[case], values[case]) for case in days] for values in (first, second)),
            higher_is_better=False,
            weighting=Weighting.CASES,
            seed=3,
            draws=DRAWS,
        )
        pairs = zip(*(daily_errors(days, values, dict.fromkeys(days, 0)) for values in (first, second)), strict=True)
        change = [(after - before, n) for (before, n), (after, _) in pairs]
        low, high = bootstrap_interval(change, block_days=1, draws=DRAWS, seed=3)
        self.assertLess(low, high)
        self.assertAlmostEqual(measured.low, low)
        self.assertAlmostEqual(measured.high, high)
        self.assertNotAlmostEqual(low, bootstrap_interval(change, block_days=1, draws=DRAWS, seed=4)[0])


if __name__ == "__main__":
    unittest.main()

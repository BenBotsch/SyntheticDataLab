"""Measure Ridge and CatBoost on real data for growing amounts of training days.

The study in `protocols/tabular/v2/study.json` names variants and seeds, and the protocol
next to it names the search budget. Without an option the script searches on the development
days and prints their errors. With `--test` it also evaluates the sealed test and writes
`reports/trtr-baseline/`. It refuses to do so while the folder exists, because the test is
evaluated once.

It needs the extra `baselines` and the source table, see DATA_CARD.md.
"""

import argparse
import hashlib
import json
import platform
import sys
import time
from collections.abc import Iterable, Mapping
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from syntheticdatalab.adapters.bike_sharing import CATEGORICAL, read_bike_sharing  # noqa: E402
from syntheticdatalab.domain.baseline import Model, Trial, nested_days, search  # noqa: E402
from syntheticdatalab.domain.demand_split import DemandSplit, split_demand  # noqa: E402
from syntheticdatalab.domain.lineage import DaySplit  # noqa: E402
from syntheticdatalab.domain.scoring import (  # noqa: E402
    DailyErrors,
    bootstrap_interval,
    daily_errors,
    mean_error,
)

PROTOCOL = ROOT / "protocols" / "tabular" / "v2" / "protocol.yaml"
STUDY = ROOT / "protocols" / "tabular" / "v2" / "study.json"
SPLIT = ROOT / "protocols" / "tabular" / "v1" / "splits.json"
MANIFEST = ROOT / "data" / "manifests" / "bike-sharing.json"
TABLE = ROOT / "data" / "raw" / "bike-sharing" / "hour.csv"
RESULTS = ROOT / "reports" / "trtr-baseline"
EMBARGO_DAYS = 7
INTERVAL_METHOD = "circular_day_block_bootstrap@1"


@dataclass(frozen=True, slots=True)
class Variant:
    """One model with one amount of training days."""

    id: str
    model: str
    train_days: int


@dataclass(frozen=True, slots=True)
class Study:
    """Values of the frozen study plan and the search budget of its protocol."""

    id: str
    variants: tuple[Variant, ...]
    seeds: tuple[int, ...]
    trials: int
    metric: str
    bootstrap: Mapping[str, int]

    def run_id(self, variant: Variant, seed: int) -> str:
        """Return the identifier in the form that ResearchKit uses."""
        return f"{self.id}.{variant.id}.s{seed}.a1"


@dataclass(frozen=True, slots=True)
class Run:
    """Trials of one variant and seed, and the predictions of the best one for the test."""

    trials: tuple[Trial, ...]
    best: Trial
    predictions: list[float]


def read_study() -> Study:
    """Read the study plan and check that it belongs to the protocol."""
    plan = json.loads(STUDY.read_text(encoding="utf-8"))
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    if plan["protocol"] != f"{protocol['id']}@{protocol['version']}":
        raise ValueError("the study names another protocol")
    fixed = plan["fixed"]
    return Study(
        plan["study_id"],
        tuple(
            Variant(item["id"], item["model"].split("@")[0], item["train_days"])
            for item in plan["variants"]
        ),
        tuple(plan["seeds"]),
        protocol["budget"]["search_trials"]["value"],
        plan["primary"],
        {
            "block_days": fixed["bootstrap_block_days"],
            "draws": fixed["bootstrap_draws"],
            "seed": fixed["bootstrap_seed"],
        },
    )


def load_data() -> tuple[DemandSplit, DaySplit]:
    """Read the source table and assign its cases to the frozen partitions."""
    manifest = SimpleNamespace(**json.loads(MANIFEST.read_text(encoding="utf-8")))
    frozen = json.loads(SPLIT.read_text(encoding="utf-8"))
    frozen["partitions"] = [
        SimpleNamespace(name=name, groups=groups) for name, groups in frozen["partitions"].items()
    ]
    frozen["exclusions"] = [SimpleNamespace(**item) for item in frozen["exclusions"]]
    split = DaySplit.from_manifest(SimpleNamespace(**frozen), EMBARGO_DAYS)
    return split_demand(read_bike_sharing(TABLE, manifest, "training"), split), split


def run_seed(seed: int) -> dict[tuple[str, int], Run]:
    """Search every variant with one seed. No label of the test is read."""
    from syntheticdatalab.adapters.models import CatBoostModel, RidgeModel  # noqa: PLC0415 - optional extra

    study = read_study()
    data, split = load_data()
    parts = split.partitions
    models: dict[str, Model] = {
        "ridge": RidgeModel(CATEGORICAL, parts),
        "catboost": CatBoostModel(CATEGORICAL),
    }
    curve = nested_days(parts.train, sorted({v.train_days for v in study.variants}), seed)
    rows = [case.values for case in data.test.inputs]
    runs = {}
    for variant in study.variants:
        started = time.perf_counter()
        result = search(
            models[variant.model],
            data.train,
            data.development,
            parts,
            curve[variant.train_days],
            trials=study.trials,
            seed=seed,
        )
        seconds = time.perf_counter() - started
        runs[variant.id, seed] = Run(result.trials, result.best, result.predict(rows))
        print(
            f"{study.run_id(variant, seed)}: development MAE "
            f"{result.best.development_mae:.2f}, {seconds:.1f} s",
            flush=True,
        )
    return runs


def evaluate(
    study: Study, data: DemandSplit, runs: Mapping[tuple[str, int], Run]
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    """Score the selected models on the test and compare both models per amount and seed."""
    test = data.test
    days = {case.case_id: case.group for case in test.inputs}
    errors: dict[tuple[str, int], DailyErrors] = {}
    scores: list[dict[str, object]] = []
    for variant in study.variants:
        for seed in study.seeds:
            predictions = dict(zip(days, runs[variant.id, seed].predictions, strict=True))
            measured = daily_errors(days, predictions, test.references(predictions))
            errors[variant.id, seed] = measured
            lower, upper = bootstrap_interval(measured, **study.bootstrap)
            scores.append(
                {
                    "run_id": study.run_id(variant, seed),
                    "metric_ref": study.metric,
                    "stratum": None,
                    "status": "ok",
                    "n": len(days),
                    "estimate": mean_error(measured),
                    "lower": lower,
                    "upper": upper,
                    "method": INTERVAL_METHOD,
                    "reason_code": None,
                }
            )
    of_amount = {(variant.model, variant.train_days): variant for variant in study.variants}
    comparisons: list[dict[str, object]] = []
    for (model, amount), candidate in of_amount.items():
        if model != "catboost":
            continue
        baseline = of_amount["ridge", amount]
        for seed in study.seeds:
            pairs = zip(errors[baseline.id, seed], errors[candidate.id, seed], strict=True)
            change = [(second - first, count) for (first, count), (second, _) in pairs]
            lower, upper = bootstrap_interval(change, **study.bootstrap)
            comparisons.append(
                {
                    "baseline": study.run_id(baseline, seed),
                    "candidate": study.run_id(candidate, seed),
                    "metric_ref": study.metric,
                    "difference": mean_error(change),
                    "lower": lower,
                    "upper": upper,
                    "method": INTERVAL_METHOD,
                    "groups": len(change),
                    "cases": len(days),
                }
            )
    return scores, comparisons


def write_lines(name: str, records: Iterable[Mapping[str, object]]) -> None:
    """Write one JSON object per line."""
    text = "".join(json.dumps(record, allow_nan=False) + "\n" for record in records)
    (RESULTS / name).write_text(text, encoding="utf-8", newline="\n")


def main() -> int:
    """Run the study."""
    parser = argparse.ArgumentParser(description="Measure the real baselines.")
    parser.add_argument("--test", action="store_true", help="evaluate the sealed test once")
    options = parser.parse_args()
    if options.test and RESULTS.exists():
        print(f"{RESULTS.name} exists, so the test was already evaluated", file=sys.stderr)
        return 1
    study = read_study()
    started = time.perf_counter()
    # The seeds are independent. Three processes with two threads each fill six cores.
    with ProcessPoolExecutor(max_workers=3) as pool:
        runs = {key: run for part in pool.map(run_seed, study.seeds) for key, run in part.items()}
    seconds = time.perf_counter() - started
    print(f"search: {seconds:.0f} s")
    if not options.test:
        return 0
    write_results(study, runs, evaluate(study, load_data()[0], runs), seconds)
    print(f"wrote {RESULTS.relative_to(ROOT).as_posix()}")
    return 0


def write_results(
    study: Study,
    runs: Mapping[tuple[str, int], Run],
    measured: tuple[list[dict[str, object]], list[dict[str, object]]],
    seconds: float,
) -> None:
    """Store scores, comparisons, all trials and the environment."""
    scores, comparisons = measured
    RESULTS.mkdir(parents=True)
    write_lines("scores.jsonl", scores)
    write_lines("comparisons.jsonl", comparisons)
    write_lines(
        "trials.jsonl",
        (
            {
                "run_id": study.run_id(variant, seed),
                "trial": number,
                "parameters": trial.parameters,
                "development_mae": trial.development_mae,
                "selected": trial == runs[variant.id, seed].best,
            }
            for variant in study.variants
            for seed in study.seeds
            for number, trial in enumerate(runs[variant.id, seed].trials, start=1)
        ),
    )
    environment = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": {name: version(name) for name in ("catboost", "numpy", "scikit-learn")},
        "search_seconds": round(seconds),
        "sha256": {
            path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (PROTOCOL, STUDY, SPLIT, TABLE)
        },
    }
    (RESULTS / "environment.json").write_text(
        json.dumps(environment, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


if __name__ == "__main__":
    raise SystemExit(main())

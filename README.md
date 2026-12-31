<div align="center">

# SyntheticDataLab

**Utility, fidelity and disclosure-risk benchmarks for synthetic tabular data and industrial defect augmentation.**

[![CI](https://github.com/BenBotsch/SyntheticDataLab/actions/workflows/checks.yml/badge.svg?branch=develop)](https://github.com/BenBotsch/SyntheticDataLab/actions/workflows/checks.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776ab?logo=python&logoColor=white)
![Final test on real data only](https://img.shields.io/badge/final_test-real_data_only-4b5563)
![Export behind a release gate](https://img.shields.io/badge/export-release_gate-4b5563)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

[Results](#results) · [Limits](#limits) · [Documentation](docs/README.md) · [Portfolio](https://portfolio.bennybotsch.workers.dev/en/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.svg">
  <img alt="The planned study in five steps: a sealed real test set, a generator fitted on training groups only, checks of quality and privacy, training with the same budget for all variants and a comparison on real data only" src="docs/readme/banner.svg">
</picture>

</div>

SyntheticDataLab examines whether additional synthesis pays off when real training data is scarce.
Each synthetic variant competes with classical augmentation and simple resampling at the same
training budget. The final test always consists of real data.

> **Status.** This repository contains the plan, small examples, one analytical query, the import and
> the frozen time split of the Bike Sharing table, the leakage checks for partitions and synthetic
> samples and a first [report](reports/trtr-baseline.md) on two models trained on real data. There is
> no generator yet, so nothing has been measured on synthetic data.

## Contents

- [Overview](#overview)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Usage](#usage)
- [Results](#results)
- [Limits](#limits)
- [Project layout](#project-layout)
- [Development](#development)
- [License](#license)

## Overview

- **Real test data.** The final test always consists of sealed real data, and generated data never
  enters it.
- **Training groups only.** Generators and preprocessing are fitted on permitted training groups only.
- **No filter from the test.** A test metric never becomes a filter for generation.
- **Release is its own decision.** Generated data is never called anonymous, and no dataset is exported
  without the release gate.

| Part | Where |
|---|---|
| Import of the Bike Sharing table | `src/syntheticdatalab/adapters/bike_sharing.py` |
| Time split and leakage checks | `src/syntheticdatalab/domain/lineage/` |
| Baseline study with Ridge and CatBoost | `scripts/run_baselines.py`, [reports/trtr-baseline.md](reports/trtr-baseline.md) |
| Analytical query on the demand table | `examples/demand_by_hour.sql` |
| Recipe for steel images with lineage | `examples/steel-recipe.json` |
| Boundaries and quality axes | [docs/architecture/overview.md](docs/architecture/overview.md) |
| Studies and methods | [docs/research/experiments.md](docs/research/experiments.md) |

## How it works

### Planned first demo

A learning curve shows how much predictive quality on external data results from classical
augmentation, simple resampling or generative synthesis. It also shows cases in which additional data
does harm. The same interface is used for steel surfaces later.

```mermaid
flowchart TD
    A["Separate source data by group"] --> B["Training"]
    A --> C["Development"]
    A --> D["Sealed real test"]
    B --> E["Fit generator"]
    E --> F["Synthetic sample"]
    F --> G["Check quality and privacy"]
    B --> H["Reference training"]
    G --> I["Training with synthesis"]
    C --> J["Complete the selection"]
    H --> J
    I --> J
    J --> K["Measure both models"]
    D --> K
```

### Planned studies

| Study | Fixed | Varied |
|---|---|---|
| Train real, test real | Real test, model and training budget | Amount of real training data |
| Train synthetic, test real | Same real test and same target | Synthetic training data only |
| Replacement | Total number and optimisation steps | 0, 25, 50, 75 and 100 percent synthetic |
| Addition | Real initial amount | Additionally 0, 0.5, 1 and 2 times synthetic |
| Rare classes | Real class distribution in the test | Weighting, oversampling, SMOTE, conditional synthesis |
| Repeated synthesis | Unchanged real reference test | Number of generations and share of fresh data |

The first study is done for Ridge and CatBoost on the Bike Sharing table, see [Results](#results).
The other studies need a generator.

### Recipes

A recipe records where synthetic data comes from. The [example recipe](examples/steel-recipe.json)
names the training split, the generator with revision and seed, 120 real and 120 synthetic images in
an additive regime, the parents of each synthetic item and a release for internal evaluation only.
Its identifiers are invented and it contains no image.

## Installation

The tests need Python 3.12 and no further packages. The baseline study also needs
[uv](https://docs.astral.sh/uv/) and the source table.

```sh
git clone https://github.com/BenBotsch/SyntheticDataLab.git
cd SyntheticDataLab
```

## Usage

**Tests.** They check among other things the recipe, the query, the leakage checks, the time split and
the scoring of the baselines. Tests that need the source table or further packages are skipped without
them.

```sh
python -m unittest discover -s tests
```

**Mini suite.** It runs one complete comparison on five constructed cases with the released packages of
ResearchKit. It needs [uv](https://docs.astral.sh/uv/), but no key and no dataset. Only the
installation uses the network, and the suite itself blocks it. Its errors have no meaning, because the
cases are constructed.

```sh
uv run --locked --group researchkit python -m unittest discover -s tests -p "test_mini_suite.py" -v
```

**Query on a small table.** The rows are constructed, as in the test. Run the code from the repository
root.

```python
import sqlite3
from pathlib import Path

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE demand (season INT, workingday INT, hr INT, cnt INT)")
rows = [(1, 0, 8, 10), (1, 0, 8, 20), (1, 1, 8, 5)]
db.executemany("INSERT INTO demand VALUES (?, ?, ?, ?)", rows)
print(db.execute(Path("examples/demand_by_hour.sql").read_text()).fetchall())
```

```text
[(1, 0, 8, 2, 15.0), (1, 1, 8, 1, 5.0)]
```

Each result row holds season, working day flag, hour, number of rows and mean count. The same query is
meant to run on the development data and on a synthetic table of the same structure.

**Baseline study.** These commands install the models, fetch the Bike Sharing table into an ignored
folder and repeat the search on the development days. The
[report](reports/trtr-baseline.md) measured 97 and 155 seconds for two such searches on an Intel Core
i5-10600K.

```sh
uv sync --locked --extra baselines
curl -fL --create-dirs -o data/raw/bike-sharing/archive.zip "https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip"
python -m zipfile -e data/raw/bike-sharing/archive.zip data/raw/bike-sharing
uv run --no-sync python scripts/run_baselines.py
```

The option `--test` evaluates the sealed test. It refuses to run while `reports/trtr-baseline/`
exists, because the test is evaluated once.

## Results

Ridge and CatBoost trained on real data and tested on real data are the reference for later studies
with synthetic data. Both estimate the hourly rentals of past hours from calendar and weather
columns, so the values are no forecast. The test holds 2,168 hours from October to December 2012.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/results-dark.svg">
  <img alt="Test error against the number of real training days: the error of CatBoost falls from about 81 rentals with 27 days to about 51 with 540 days, and the error of Ridge stays near 90" src="docs/readme/results.svg">
</picture>

| Real training days | Ridge | CatBoost |
|---:|---:|---:|
| 27 | 82.8 to 93.4 | 78.3 to 87.1 |
| 54 | 84.7 to 98.7 | 64.6 to 72.1 |
| 135 | 86.8 to 90.7 | 59.0 to 59.6 |
| 270 | 87.4 to 89.9 | 51.6 to 59.7 |
| 540 | 90.6 | 49.0 to 53.7 |

The table gives the mean absolute error in rentals per hour, lowest and highest of three seeds, and
lower is better. CatBoost is better than Ridge in all 15 comparisons, although in one of them, 27 days
with seed 43, the interval of the difference contains zero. The test covers only one autumn and early
winter, and 11 of the 15 selected CatBoost models use the largest permitted number of trees. The
[report](reports/trtr-baseline.md) states every value with its 95 percent interval and all limits. The
script [figures.py](docs/readme/figures.py) draws the figure from the stored scores.

There is no generator yet, so nothing has been measured on synthetic data. A value is published only
with a reproducible command and a result file. The architecture defines four quality axes for the
synthetic data.

| Axis | Checks | Value |
|---|---|---|
| Validity | Schema, value ranges, referential integrity and domain rules | not measured |
| Distribution | KS distance, Wasserstein distance, category frequency, correlation, conditional quantiles, FID and KID for images | not measured |
| Utility | MAE on the real test, macro F1, PR-AUC, recall per class, learning curve and SQL queries | not measured |
| Disclosure risk | Exact copies, nearest neighbours against an independent control group, singling out, linkability and inference with authorised data | not measured |

## Limits

Generated data is not anonymous by default, and similarity tests are no formal privacy guarantee.
AI4I 2020 is itself synthetic, so it proves nothing about real industrial plants. The generation of a
dataset and its publication are two separate decisions.

The repository contains no real dataset. The sources in the [data card](DATA_CARD.md) stay blocked
until a manifest records origin, licence, permitted use and digest. The results use the
[Bike Sharing](https://doi.org/10.24432/C5W894) table of Fanaee-T from the UCI Machine Learning
Repository, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Project layout

```text
src/syntheticdatalab/  import, split, leakage checks, preprocessing, models and scoring
examples/              analytical query, partition check, steel recipe and pilot study plan
protocols/             frozen split and study plans
scripts/               split, baseline study and planning check
reports/               report and raw values of the baselines
data/                  manifests and constructed rows
tests/                 package, example and planning checks
docs/                  architecture, decisions, planning, research and this README's figures
```

## Development

```sh
python scripts/validate_planning.py
python -m unittest discover -s tests
```

The checks need Python 3.12 and no further packages, and CI runs them on Ubuntu. A second job builds
the wheel and runs the tests on Ubuntu and Windows. Work happens on `develop`, `main` receives
releases, and [CONTRIBUTING.md](CONTRIBUTING.md) describes the steps. The documentation covers the
[architecture](docs/architecture/overview.md), the [experiments](docs/research/experiments.md), the
[research register](docs/research/register.md), the [data card](DATA_CARD.md), the
[model card](MODEL_CARD.md), the [backlog](docs/planning/backlog.md) with 4 epics and 22 features and
the [decisions](docs/adr/README.md). Contracts, benchmark rules and the roadmap across all
repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit). Rules for contributors
and coding agents are in [AGENTS.md](AGENTS.md).

## License

The code is available under the [MIT license](LICENSE). Datasets, models and papers keep their own
terms.

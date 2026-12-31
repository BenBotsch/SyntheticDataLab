---
id: SY-01-02
title: "Time-based split with sealed real test"
epic: SY-01
status: done
priority: p0
owner: unassigned
depends_on: [SY-01-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-01-02 Time-based split with sealed real test

Epic [SY-01](../epics/SY-01-tabular-splits.md) Tabular splits and real baseline

## Goal

Keep connected periods together and the final test untouched.

## Scope

- Partitions train, development and sealed test
- Declaration whether the task is a forecast or a retrospective estimate
- Weather information only if it was known at the time of the forecast

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] All test dates lie after the training dates
- [x] Scaling, categories and imputation are fitted on training data only

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `no_date_overlap`
- `fit_on_train_only`

## Expected artifacts

- `protocols/tabular/v1/splits.json`
- `protocols/tabular/v1/protocol.yaml`

## Depends on

- [SY-01-01](SY-01-01-bike-sharing-import.md) Bike Sharing import with manifest

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because SY-01-01 is done.
- 2026-12-31: The maintainer declared the task as a retrospective estimate. The scope item on weather for forecasts therefore does not apply.
- 2026-12-31: Implemented `DaySplit` in `src/syntheticdatalab/domain/lineage/day_split.py`, `split_demand` with the sealed test in `src/syntheticdatalab/domain/demand_split.py` and `fit_preprocessing` in `src/syntheticdatalab/domain/preprocessing.py`. `scripts/freeze_split.py` writes [splits.json](../../../protocols/tabular/v1/splits.json) from the calendar and refuses to overwrite a different file. [protocol.yaml](../../../protocols/tabular/v1/protocol.yaml) is written as JSON, which YAML 1.2 includes, so it can be read without a further package.
- 2026-12-31: Test report. `python -m unittest discover -s tests` ran 83 tests on Windows with Python 3.12.7. 72 passed and 11 were skipped, because `bb-research-contracts` is not installed. With the source of ResearchKit at `03fd9ef` on `PYTHONPATH`, all 83 passed, including the validation of both protocol files. Both runs used the downloaded source table. CI has not run yet, and the test with the source table is skipped there.
- 2026-12-31: Counted cases are 12,835 for training, 2,040 for development, 2,168 for the test and 336 in the embargo. No model was trained and no metric was measured.
- 2026-12-31: Limitations. The seal prevents accidental use only, because the source table is public. The single evaluation of the test is not enforced by code. The test covers one autumn and early winter. The table has no missing values, so the imputation was tested with constructed cases only.
- 2026-12-31: Effects on ResearchKit. None. The split and the protocol use its existing formats.
- 2026-12-31: Definition of done. Baselines, results, model terms, memory limits, cancellation and migration do not apply, because nothing is trained, measured or released. The feature stays in review until the maintainer decides on the dates in [ADR-006](../../adr/ADR-006-bike-sharing-time-split.md).
- 2026-12-31: The maintainer accepted ADR-006 without changes, so the feature is done. CI has not run on it yet.
- 2026-12-31: CI passed on commit `6473ece` in [run 53046940190](https://github.com/BenBotsch/SyntheticDataLab/actions/runs/53046940190), with the wheel on Ubuntu and Windows. The tests with ResearchKit and the test with the source table were skipped there.

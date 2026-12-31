---
id: SY-01-03
title: "Real baseline and learning curve"
epic: SY-01
status: done
priority: p0
owner: unassigned
depends_on: [SY-01-02, RK-02-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-01-03 Real baseline and learning curve

Epic [SY-01](../epics/SY-01-tabular-splits.md) Tabular splits and real baseline

## Goal

Measure TRTR with a simple and a strong model.

## Scope

- Ridge and CatBoost with identical search budgets
- Learning curve over the amount of real training data
- MAE on the real test

## Not in scope

The limits of the epic apply.

## Acceptance

- [x] Both models use the same training steps or search budget
- [x] Seeds are reported separately

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `equal_budget`
- `learning_curve_smoke`

## Expected artifacts

- `reports/trtr-baseline.md`
- `reports/trtr-baseline/scores.jsonl`

## Depends on

- [SY-01-02](SY-01-02-time-split.md) Time-based split with sealed real test
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because SY-01-02 and RK-02-06 are done. The packages of ResearchKit are not released yet. The search budget needs version 2 of the [protocol](../../../protocols/tabular/v1/protocol.yaml).
- 2026-12-31: Implemented the search with nested training days in `src/syntheticdatalab/domain/baseline.py`, the error with its interval in `src/syntheticdatalab/domain/scoring.py`, both models in `src/syntheticdatalab/adapters/models.py` and the study in `scripts/run_baselines.py`. The models are the optional extra `baselines`. CI installs it from the lockfile with digests and the package from the wheel.
- 2026-12-31: The maintainer accepted [ADR-007](../../adr/ADR-007-real-baseline-study.md) and version 2 of the [protocol](../../../protocols/tabular/v2/protocol.yaml) after the search on the development days and before the test was evaluated. Commit `8532942` froze both.
- 2026-12-31: Measured on the test with 540 days: Ridge 90.6 with each seed, CatBoost 49.3, 49.0 and 53.7 rentals per hour with the seeds 17, 29 and 43. The [report](../../../reports/trtr-baseline.md) contains all runs, intervals, negative findings and limits.
- 2026-12-31: Test report. `python -m unittest discover -s tests` ran 108 tests on Windows with Python 3.12.7. Without the models and without `bb-research-contracts`, 17 were skipped. With the extra `baselines` and the source of ResearchKit at `03fd9ef`, all passed. The installation steps of CI were run locally with the built wheel. CI itself has not run yet, and the tests with the source table are skipped there.
- 2026-12-31: Negative finding. The default handling of categories in CatBoost made the tests take 320 seconds. Splits on single categories reduced them to about 7 seconds. The effect on the error was not measured.
- 2026-12-31: Effects on ResearchKit. None. The scores and the study plan use its existing formats, and the interval gave the same values as `bb_bench` in a manual comparison. The run records of ResearchKit were not written, because its runner is not released.
- 2026-12-31: Definition of done. Cancellation, a memory limit, migration and the CPU demo do not apply, because the study is a script without a service or stored state. The mini suite follows in [SY-01-04](SY-01-04-mini-suite.md).
- 2026-12-31: CI passed on commit `6473ece` in [run 53046940190](https://github.com/BenBotsch/SyntheticDataLab/actions/runs/53046940190). The job for the wheel installed CatBoost 1.2.10 and ran 110 tests on Ubuntu and on Windows, of which 18 were skipped on each. The tests with ResearchKit and with the source table are among the skipped ones. The study itself was not run in CI.

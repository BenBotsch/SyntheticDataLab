---
id: SY-02-08
title: "Low-data pilot with measured compute budget"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-03, SY-02-07]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-08 Low-data pilot with measured compute budget

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Measure spread and runtime on a small scale before the full studies start.

## Scope

- Study plan as in `examples/sy-pilot-001.json` with all symbolic references resolved
- At most three real amounts, four recipes, three generator seeds, two learner seeds and two downstream models, which are up to 144 trainings
- First pass on a CPU with a small amount and extrapolation of the runtime from the measured value
- Separate comparisons at equal steps and at equal total time including the training of the generator

## Not in scope

The limits of the epic apply. The pilot runs on development data and makes no final statement.

## Acceptance

- [ ] The planned runtime follows from a measured CPU pass
- [ ] Identical deterministic baselines are computed once per combination that actually varies
- [ ] The number of seeds for SY-02-04 is justified by the observed spread

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `pilot_plan_resolves`
- `deterministic_baseline_once`

## Expected artifacts

- `reports/low-data-pilot.md`

## Depends on

- [SY-02-03](SY-02-03-copula-and-ctgan.md) Gaussian copula and CTGAN
- [SY-02-07](SY-02-07-recipe-and-budget.md) Recipe and budget records checked before the fit

## Source

[Sections 2, 4 and 5](../../source/SyntheticDataLab.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
- 2026-12-31: Brought `examples/sy-pilot-001.json` into the form of the ResearchKit study plan. Seeds, variants, steps and excluded features are unchanged, and the references are still symbolic.

---
id: SY-02-04
title: "TSTR, replacement and addition studies"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-03, SY-02-08]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-04 TSTR, replacement and addition studies

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Separate the usefulness, the replaceability and the additional value of synthetic data.

## Scope

- TSTR on the same real test
- Replacement with 0, 25, 50, 75 and 100 percent synthetic data at a constant total
- Addition of 0, 0.5, 1 and 2 times the real amount
- Repetition of real data at equal steps as control
- Relative gain against resampling as defined in the [experiments](../../research/experiments.md#measures)

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The report also shows cases in which additional data harms
- [ ] Claims about saved data limit the access of the generator to real data as well
- [ ] Only the absolute difference is reported when the reference error is zero
- [ ] A gain for a single downstream model is stated as specific to that model
- [ ] The real test set has the same digest before and after each evaluation

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `constant_total`
- `equal_steps`
- `zero_reference_error`
- `real_test_unchanged`

## Expected artifacts

- `reports/tabular-synthesis.md`

## Depends on

- [SY-02-03](SY-02-03-copula-and-ctgan.md) Gaussian copula and CTGAN
- [SY-02-08](SY-02-08-low-data-pilot.md) Low-data pilot with measured compute budget

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the relative gain, the rules for its interpretation and the dependency on the pilot.
- 2026-12-31: Added the contract test for the real test set.

---
id: SY-02-03
title: "Gaussian copula and CTGAN"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-03 Gaussian copula and CTGAN

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Measure a classical and a neural generator.

## Scope

- Gaussian copula and CTGAN first, TVAE, TabDDPM and TabSyn as later candidates
- Validity and distribution metrics per generator
- Total variation distance over the union of all categories including a category for missing values
- Quantile deviations, Wasserstein or KS distance for continuous values
- Correlations and conditional errors by time and rare class, reported separately
- Adapter for SDMetrics Diagnostics behind a port for the formal quality checks

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Seeds of generator and downstream model are varied separately
- [ ] No test metric is used as a filter for generation

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `seed_separation`
- `no_test_metric_filter`
- `missing_category_counted`

## Expected artifacts

- `plugins/candidate/`
- `comparison.json`

## Depends on

- [SY-02-02](SY-02-02-weak-controls.md) Independent marginals and bootstrap

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the distribution measures.
- 2026-12-31: Added the SDMetrics adapter.

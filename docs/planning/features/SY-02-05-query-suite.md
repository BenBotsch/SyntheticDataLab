---
id: SY-02-05
title: "Analytical query comparison"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-05 Analytical query comparison

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Test whether grouped analyses give the same answer on synthetic data.

## Scope

- Query in `examples/demand_by_hour.sql`
- Weighted absolute difference of means, largest error and missing groups
- Weights from the reference distribution and shares instead of raw counts
- Adapter for DuckDB behind a port, which runs the query separately on both tables

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Missing groups are counted separately
- [ ] The final query suite runs only after everything is frozen

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `missing_groups_counted`
- `weights_from_reference`

## Expected artifacts

- `protocols/queries/v1/`

## Depends on

- [SY-02-03](SY-02-03-copula-and-ctgan.md) Gaussian copula and CTGAN

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Added the DuckDB adapter.

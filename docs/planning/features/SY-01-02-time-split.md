---
id: SY-01-02
title: "Time-based split with sealed real test"
epic: SY-01
status: ready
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

- [ ] All test dates lie after the training dates
- [ ] Scaling, categories and imputation are fitted on training data only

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

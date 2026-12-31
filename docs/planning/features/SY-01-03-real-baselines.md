---
id: SY-01-03
title: "Real baseline and learning curve"
epic: SY-01
status: in_progress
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

- [ ] Both models use the same training steps or search budget
- [ ] Seeds are reported separately

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `equal_budget`
- `learning_curve_smoke`

## Expected artifacts

- `reports/trtr-baseline.md`
- `scores.jsonl`

## Depends on

- [SY-01-02](SY-01-02-time-split.md) Time-based split with sealed real test
- [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) Command line for validate, run and compare

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because SY-01-02 and RK-02-06 are done. The packages of ResearchKit are not released yet. The search budget needs version 2 of the [protocol](../../../protocols/tabular/v1/protocol.yaml).

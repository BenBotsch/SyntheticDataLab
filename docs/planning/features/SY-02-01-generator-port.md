---
id: SY-02-01
title: "Generator port with constraint adapter"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-01-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-01 Generator port with constraint adapter

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Compare generators behind one interface.

## Scope

- Fit restricted to the permitted training groups
- Checks for categories, integers, allowed values and dependencies
- Count of invalid rows before and after repair
- Lineage of each sample

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A generator that requests another partition is stopped
- [ ] Repairs are counted and never hidden

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `fit_scope_enforced`
- `invalid_rows_counted`

## Expected artifacts

- `src/syntheticdatalab/ports/generator.py`

## Depends on

- [SY-01-04](SY-01-04-mini-suite.md) Offline mini suite as a ResearchKit consumer

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.

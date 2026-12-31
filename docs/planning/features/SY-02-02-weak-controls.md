---
id: SY-02-02
title: "Independent marginals and bootstrap"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-02 Independent marginals and bootstrap

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Provide controls that a generative model has to beat.

## Scope

- Independent marginal distributions as a weak control
- Bootstrap resampling with the same number of steps

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each later comparison includes both controls

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `controls_present`

## Expected artifacts

- `plugins/baseline/`

## Depends on

- [SY-02-01](SY-02-01-generator-port.md) Generator port with constraint adapter

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.

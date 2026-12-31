---
id: SY-02-01
title: "Generator port with constraint adapter"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-01-04, SY-01-05]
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
- Violation with rule ID, severity, sample reference, stage and disposition
- Reference to the training manifest instead of invented parents for purely generative methods

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A generator that requests another partition is stopped
- [ ] Repairs are counted and never hidden
- [ ] Each sample records the seed configuration, so an identical configuration is recognisable

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `fit_scope_enforced`
- `invalid_rows_counted`
- `seed_configuration_recorded`

## Expected artifacts

- `src/syntheticdatalab/ports/generator.py`

## Depends on

- [SY-01-04](SY-01-04-mini-suite.md) Offline mini suite as a ResearchKit consumer
- [SY-01-05](SY-01-05-partition-leakage.md) Block leakage across real and synthetic partitions

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the violation record, the lineage of generative methods and the dependency on SY-01-05.
- 2026-12-31: Added the contract test for the seed configuration.

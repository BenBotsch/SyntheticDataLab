---
id: SY-02-07
title: "Recipe and budget records checked before the fit"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-07 Recipe and budget records checked before the fit

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Make the cost and the data access of each generator comparable.

## Scope

- Recipe with generator, revision, seed, constraints and conditioning
- Budget with real rows seen, unique groups, optimizer steps and fit seconds
- UtilityTrial with downstream hash, split, generator seed, learner seed and metric
- `RecipeValidator.check` before each fit

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] A recipe that exceeds the training budget is rejected before the fit
- [ ] The data access of the generator counts towards the budget
- [ ] A recipe cannot use a test statistic as its target distribution

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `budget_checked_before_fit`
- `generator_access_counted`
- `test_statistic_rejected`

## Expected artifacts

- `src/syntheticdatalab/domain/recipe/`

## Depends on

- [SY-02-01](SY-02-01-generator-port.md) Generator port with constraint adapter

## Source

[Sections 2 and 3](../../source/SyntheticDataLab.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.

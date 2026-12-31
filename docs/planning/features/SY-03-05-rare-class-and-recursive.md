---
id: SY-03-05
title: "Rare classes and repeated synthesis"
epic: SY-03
status: planned
priority: p1
owner: unassigned
depends_on: [SY-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-03-05 Rare classes and repeated synthesis

Epic [SY-03](../epics/SY-03-steel-augmentation.md) Augmentation for steel surface images

## Goal

Study rare classes and the loss of patterns over generations.

## Scope

- Weighting, oversampling, SMOTE and conditional synthesis on the real class distribution
- Number of generations and share of fresh data

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The real reference test never changes
- [ ] The loss of rare patterns is measured per generation

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `reference_test_unchanged`

## Expected artifacts

- `reports/rare-classes.md`

## Depends on

- [SY-03-03](SY-03-03-patch-composition.md) Copy-paste, CutPaste and a defect library

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.

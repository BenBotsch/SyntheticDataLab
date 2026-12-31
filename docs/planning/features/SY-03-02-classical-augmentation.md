---
id: SY-03-02
title: "Classical augmentation and equal-cost resampling"
epic: SY-03
status: planned
priority: p1
owner: unassigned
depends_on: [SY-03-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-03-02 Classical augmentation and equal-cost resampling

Epic [SY-03](../epics/SY-03-steel-augmentation.md) Augmentation for steel surface images

## Goal

Set the reference that generated images have to beat.

## Scope

- Geometric and photometric transformations that are valid for the material
- HOG with SVM and ResNet18 as downstream models

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Resampling uses the same number of training steps
- [ ] Recall per class is reported
- [ ] A better average with a worse rare class leads to no general recommendation

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `equal_steps`
- `recall_per_class`

## Expected artifacts

- `reports/steel-baseline.md`

## Depends on

- [SY-03-01](SY-03-01-neu-det-adapter.md) NEU-DET adapter and grouped low-data splits

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the rule for rare classes.

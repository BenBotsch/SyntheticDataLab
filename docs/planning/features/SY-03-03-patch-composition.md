---
id: SY-03-03
title: "Copy-paste, CutPaste and a defect library"
epic: SY-03
status: planned
priority: p1
owner: unassigned
depends_on: [SY-03-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-03-03 Copy-paste, CutPaste and a defect library

Epic [SY-03](../epics/SY-03-steel-augmentation.md) Augmentation for steel surface images

## Goal

Compose defects with documented masks and parents.

## Scope

- Recipe as in `examples/steel-recipe.json`
- Control group with the same processing but without a defect
- Origin and quality of the masks if segmentation is measured

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each image names its parents and its mask
- [ ] The control group reveals artefacts such as hard mask edges
- [ ] Self-supervised learning with CutPaste is reported separately from supervised defect classification

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `lineage_complete`
- `no_defect_control`

## Expected artifacts

- `plugins/candidate/`
- `comparison.json`

## Depends on

- [SY-03-02](SY-03-02-classical-augmentation.md) Classical augmentation and equal-cost resampling

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the separation of the learning tasks and the mask quality.

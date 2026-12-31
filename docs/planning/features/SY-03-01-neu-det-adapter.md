---
id: SY-03-01
title: "NEU-DET adapter and grouped low-data splits"
epic: SY-03
status: planned
priority: p1
owner: unassigned
depends_on: [SY-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-03-01 NEU-DET adapter and grouped low-data splits

Epic [SY-03](../epics/SY-03-steel-augmentation.md) Augmentation for steel surface images

## Goal

Reuse the data adapter of SurfaceDefectInspection as far as rights and interface permit.

## Scope

- Grouping of source images, crops and derivatives before augmentation
- Splits with few training images per class
- Statement that batch IDs are missing

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Derivatives stay in the partition of their source
- [ ] The rights are documented before any image is used

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `derivatives_stay_grouped`
- `rights_gate`

## Expected artifacts

- `data/manifests/neu-det.json`
- `protocols/steel/v1/splits.json`

## Depends on

- [SY-02-04](SY-02-04-replacement-and-addition.md) TSTR, replacement and addition studies

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.

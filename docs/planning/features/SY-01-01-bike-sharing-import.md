---
id: SY-01-01
title: "Bike Sharing import with manifest"
epic: SY-01
status: ready
priority: p0
owner: unassigned
depends_on: [RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-01-01 Bike Sharing import with manifest

Epic [SY-01](../epics/SY-01-tabular-splits.md) Tabular splits and real baseline

## Goal

Load the UCI Bike Sharing data with documented origin and permitted use.

## Scope

- Manifest with source, licence, digest and schema revision
- Removal of the ID column and of `casual` and `registered`, because `cnt` is their sum
- Constructed mini fixture for CI
- Local test doubles for the ResearchKit contracts until the packages are released

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The import fails when a target component remains among the features
- [ ] CI needs no download
- [ ] The same contract test runs with the test double and with the released package as soon as it exists

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `target_components_removed`
- `manifest_required`

## Expected artifacts

- `data/manifests/bike-sharing.json`
- `data/synthetic_examples/`

## Depends on

- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because RK-01-06 is done. The first release of the ResearchKit packages, RK-07-02, is still in progress.
- 2026-12-31: Added the rule of the guide for test doubles until ResearchKit is released.

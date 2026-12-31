---
id: SY-04-03
title: "Approved dataset version for another lab"
epic: SY-04
status: planned
priority: p1
owner: unassigned
depends_on: [SY-04-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-04-03 Approved dataset version for another lab

Epic [SY-04](../epics/SY-04-release-gate.md) Release gate for synthetic datasets

## Goal

Deliver a versioned data product, for example to DigitalTwinRL.

## Scope

- Manifest and explicit import on the receiving side
- Restriction to the training partition of the receiver

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] No Python class crosses the repository boundary
- [ ] The receiver refuses the data in development and test partitions
- [ ] The receiver consumes the product through a signed manifest

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `training_partition_only`

## Expected artifacts

- `data/manifests/`

## Depends on

- [SY-04-02](SY-04-02-export-gate.md) Export gate with origin and limits of use

## Source

[Chapter 2](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/02-researchkit.md), [chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the signed manifest.

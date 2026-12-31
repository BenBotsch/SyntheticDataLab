---
id: SY-01-04
title: "Offline mini suite as a ResearchKit consumer"
epic: SY-01
status: planned
priority: p0
owner: unassigned
depends_on: [SY-01-03, RK-07-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-01-04 Offline mini suite as a ResearchKit consumer

Epic [SY-01](../epics/SY-01-tabular-splits.md) Tabular splits and real baseline

## Goal

Provide the second real user of the shared packages.

## Scope

- CPU suite on the constructed fixture
- Installation from published wheels

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The suite runs without a checkout of ResearchKit and without network access
- [ ] The contract tests of SY-01-01 and SY-01-05 run in CI with the released package and are not skipped

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `mini_suite_offline`

## Expected artifacts

- `tests/contracts/`

## Depends on

- [SY-01-03](SY-01-03-real-baselines.md) Real baseline and learning curve
- [RK-07-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-07-02-first-release.md) First release of contracts and bench

## Source

[Chapter 9](../../source/09-syntheticdatalab.md), [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Took over the contract tests with the released package from SY-01-01 and SY-01-05. Added the dependency on RK-07-02, because the packages have to be published first.

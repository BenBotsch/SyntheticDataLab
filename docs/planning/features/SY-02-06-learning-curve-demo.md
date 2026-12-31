---
id: SY-02-06
title: "Demo of the learning curve with synthesis"
epic: SY-02
status: planned
priority: p0
owner: unassigned
depends_on: [SY-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-06 Demo of the learning curve with synthesis

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Let visitors see when synthesis helps and when it harms.

## Scope

- Learning curve and distribution view
- Controls for the real amount and the synthetic share

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] The demo runs on a CPU from a fresh clone
- [ ] Each point shows seeds and interval
- [ ] Each point expands to distribution error, utility and reason of the release decision
- [ ] The controls for the real amount and the synthetic addition are separate

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `demo_smoke`

## Expected artifacts

- `apps/web/`
- `README.md`

## Depends on

- [SY-02-04](SY-02-04-replacement-and-addition.md) TSTR, replacement and addition studies

## Source

[Chapter 9](../../source/09-syntheticdatalab.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the details per point.

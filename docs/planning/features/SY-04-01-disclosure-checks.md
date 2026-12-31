---
id: SY-04-01
title: "Disclosure risk checks"
epic: SY-04
status: planned
priority: p1
owner: unassigned
depends_on: [SY-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-04-01 Disclosure risk checks

Epic [SY-04](../epics/SY-04-release-gate.md) Release gate for synthetic datasets

## Goal

Measure copies and linkability instead of assuming anonymity.

## Scope

- Exact copies and nearest neighbours against an independent control group
- Singling-out, linkability and inference with authorised data
- Anonymeter as candidate tool

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Each risk names its control group
- [ ] The report does not call the data anonymous

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `exact_copy_detected`
- `control_group_required`

## Expected artifacts

- `reports/disclosure-risk.md`

## Depends on

- [SY-02-04](SY-02-04-replacement-and-addition.md) TSTR, replacement and addition studies

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.

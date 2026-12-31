---
id: SY-02-09
title: "TVAE and diffusion generators for mixed tables"
epic: SY-02
status: idea
priority: p2
owner: unassigned
depends_on: [SY-02-04]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02-09 TVAE and diffusion generators for mixed tables

Epic [SY-02](../epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

## Goal

Test whether newer generators beat the copula and CTGAN under the same rules.

## Scope

- TVAE, TabDDPM, TabSyn and TabDiff as candidates, one at a time
- Synthcity as a reference for modular comparisons of generators

## Not in scope

The limits of the epic apply. A candidate is planned only after its licence and its memory requirement are known.

## Acceptance

- [ ] Each candidate uses the generator port and the budget of the earlier generators
- [ ] An out-of-memory failure is reported as a resource failure

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `candidate_contract`

## Expected artifacts

- `plugins/candidate/`

## Depends on

- [SY-02-04](SY-02-04-replacement-and-addition.md) TSTR, replacement and addition studies

## Source

[Sections 1 to 3](../../source/SyntheticDataLab.md) of the repository guide.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.

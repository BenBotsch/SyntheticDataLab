---
id: SY-04-02
title: "Export gate with origin and limits of use"
epic: SY-04
status: planned
priority: p1
owner: unassigned
depends_on: [SY-04-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-04-02 Export gate with origin and limits of use

Epic [SY-04](../epics/SY-04-release-gate.md) Release gate for synthetic datasets

## Goal

Export only permitted, documented and reviewed artifacts.

## Scope

- Check of licence, copies, generator revision and approval
- Fallback that publishes recipe, constructed fixtures and aggregated results
- ReleaseReview with data rights, privacy review, utility summary and approved artifacts

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] An unresolved licence blocks the export
- [ ] A copied record blocks the export
- [ ] Each file carries origin, generator revision and limits of use
- [ ] No approval is based on an averaged overall score
- [ ] Good model quality does not lift a block caused by unresolved rights

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `unresolved_license_blocks`
- `copy_blocks`
- `approval_bound_to_digest`
- `no_average_score_approval`

## Expected artifacts

- `src/syntheticdatalab/application/export.py`

## Depends on

- [SY-04-01](SY-04-01-disclosure-checks.md) Disclosure risk checks

## Source

[Chapter 9](../../source/09-syntheticdatalab.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.
- 2026-12-31: Extended from the [repository guide](../../source/SyntheticDataLab.md). Added the release review and its rules.

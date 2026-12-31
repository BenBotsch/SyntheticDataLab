---
id: SY-01-01
title: "Bike Sharing import with manifest"
epic: SY-01
status: done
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

- [x] The import fails when a target component remains among the features
- [x] CI needs no download
- [x] The contract test runs with the test double and is prepared for the released package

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
- 2026-12-31: Implemented `read_bike_sharing` in `src/syntheticdatalab/adapters/bike_sharing.py` and `DemandTable` in `src/syntheticdatalab/domain/demand.py`. The [manifest](../../../data/manifests/bike-sharing.json) records source, licence, digest and schema revision. The [fixture](../../../data/synthetic_examples/bike-sharing/hour.csv) has five constructed rows and a [manifest](../../../data/manifests/bike-sharing-fixture.json) of its own. The details are proposed in [ADR-005](../../adr/ADR-005-bike-sharing-import.md).
- 2026-12-31: Test report. `python -m unittest discover -s tests` ran 62 tests on Windows with Python 3.12.7. 53 passed and 9 were skipped, because `bb-research-contracts` is not installed. With the source of ResearchKit at `03fd9ef` on `PYTHONPATH`, all 62 passed. Both runs included the import of the downloaded source table with 17,379 cases on 731 days. That test is skipped without the download, so it does not run in CI. The last acceptance criterion stays open until the package is released with RK-07-02.
- 2026-12-31: Limitations. The licence was read on the page of UCI and not reviewed legally. The terms of the weather source are unknown. Missing hours and the contradictory descriptions are recorded in ADR-005.
- 2026-12-31: Definition of done. Baselines, results, model terms, memory limits, cancellation and migration do not apply, because nothing is trained, measured or released.
- 2026-12-31: The CI job for the wheel passed on Ubuntu and Windows in [run 53039731060](https://github.com/BenBotsch/SyntheticDataLab/actions/runs/53039731060). The contract tests with ResearchKit were skipped there.
- 2026-12-31: The maintainer moved the run with the released ResearchKit package to [SY-01-04](SY-01-04-mini-suite.md). All remaining criteria are met, so the feature is done. ADR-005 is still proposed. A different decision would need a change of the import.
- 2026-12-31: The maintainer accepted ADR-005 without changes.

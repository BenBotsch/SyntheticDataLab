---
id: SY-01-05
title: "Block leakage across real and synthetic partitions"
epic: SY-01
status: done
priority: p0
owner: unassigned
depends_on: [RK-01-06]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-01-05 Block leakage across real and synthetic partitions

Epic [SY-01](../epics/SY-01-tabular-splits.md) Tabular splits and real baseline

## Goal

Stop a run when a group or a parent of a synthetic item crosses the partitions.

## Scope

- Check that train, development and test exist, are not empty and share no group
- Check that all parents of a direct transformation belong to the training partition
- For purely generative methods, check of the groups in the observed fit dataset against the permitted groups
- For grouped time series, check of order, data availability and embargo window
- Reuse of the `SplitManifest` of ResearchKit, which already rejects a group in two partitions
- Local test doubles for the ResearchKit contracts until the packages are released

## Not in scope

The limits of the epic apply. The port that restricts the fit belongs to SY-02-01.

## Acceptance

- [x] A parent from the test partition blocks the run
- [x] Overlapping groups and an empty partition block the run
- [x] A missing parent list is an error for a direct transformation
- [x] The contract test runs with the test double and is prepared for the released package

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `test_parent`
- `overlapping_groups`
- `empty_partition`

## Expected artifacts

- `src/syntheticdatalab/domain/lineage/`
- Test report, fixture manifest and list of limitations

## Depends on

- [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) Schema export with valid, invalid and older examples

## Source

[Sections 2 and 7](../../source/SyntheticDataLab.md) of the repository guide, which proposes this feature as the first issue. [partition_control.py](../../../examples/partition_control.py) contains its reference example. The guide assigns the module `recipe` and the labels `type:feature`, `scope:syntheticdatalab` and `priority:high`. The labels are a proposal and were not created on GitHub.

## History

- 2026-12-31: Created from the repository guide. No implementation and no measurement yet.
- 2026-12-31: Set to ready, because RK-01-06 is done. The first release of the ResearchKit packages, RK-07-02, is still in progress.
- 2026-12-31: Added the rule of the guide for test doubles until ResearchKit is released. Added the labels that the guide proposes.
- 2026-12-31: Implemented `src/syntheticdatalab/domain/lineage/` with `Partitions`, `Lineage`, `ObservedFit`, `check_lineage`, `TimedCase` and `check_time_order`. A violation raises `LeakageError`. The details are proposed in [ADR-004](../../adr/ADR-004-lineage-and-time-rules.md). The fixture consists of [cases](../../../data/synthetic_examples/partition-leakage/cases.json), a [split manifest](../../../data/synthetic_examples/partition-leakage/split_manifest.json) and a [dataset manifest](../../../data/manifests/partition-leakage.json). All its values are constructed.
- 2026-12-31: Test report. `python -m unittest discover -s tests` ran 48 tests on Windows with Python 3.12.7. 43 passed and 5 were skipped, because `bb-research-contracts` is not installed. With the source of ResearchKit at `03fd9ef` on `PYTHONPATH`, all 48 passed. The last acceptance criterion stays open until the package is released with RK-07-02.
- 2026-12-31: Limitations. No runner exists yet, so the features that build a run have to call the checks. The checks trust the recorded origins and cannot see what a generator really read. Retrospective estimates are not covered by the time rules. A direct transformation is checked against the training partition and not against a low-data subset.
- 2026-12-31: Definition of done. Baselines, results, model terms, memory limits, cancellation and migration do not apply, because nothing is trained, measured or released. The CI job for the wheel on Windows and Linux was added and has not run on GitHub yet.
- 2026-12-31: The maintainer accepted ADR-004.
- 2026-12-31: The CI job for the wheel passed on Ubuntu and Windows in [run 53039731060](https://github.com/BenBotsch/SyntheticDataLab/actions/runs/53039731060). The contract tests with ResearchKit were skipped there.
- 2026-12-31: The maintainer moved the run with the released ResearchKit package to [SY-01-04](SY-01-04-mini-suite.md). All remaining criteria are met, so the feature is done.

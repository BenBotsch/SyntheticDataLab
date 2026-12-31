---
id: SY-01-04
title: "Offline mini suite as a ResearchKit consumer"
epic: SY-01
status: review
priority: p0
owner: unassigned
depends_on: [SY-01-03, RK-07-02]
created_at: 2026-12-31
updated_at: 2027-01-01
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

- [x] The suite runs without a checkout of ResearchKit and without network access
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
- 2027-01-01: ResearchKit 0.1.0 is on PyPI. `tests/contracts/test_mini_suite.py` reads the fixture, splits it by day, selects two simple models and compares them with the released packages. The dependency group `researchkit` pins both packages in the lockfile, and the job `package` of CI installs them and fails if one is missing.
- 2027-01-01: Acceptance of the offline run. An audit hook refuses every use of a socket while the suite runs, and a test confirms the refusal. Another test accepts only packages that were installed from an index. It failed as intended when the source of ResearchKit was placed on `PYTHONPATH`.
- 2027-01-01: Negative finding. Version 0.1.0 contains neither `Protocol` nor `Score` of the contracts nor `StudyPlan`. Four tests of SY-01-02, SY-01-03 and the pilot failed with it, because they had only been run against the source. They are now skipped if the installed version lacks the module, and they pass with the source of ResearchKit at `67e3178`. They run in CI once a later version is released and pinned.
- 2027-01-01: Negative finding. The two test days of the fixture are too few to compare intervals, because a wrong seed was not noticed. A separate test with 20 constructed days compares the bootstrap of this repository with `bb_bench`.
- 2027-01-01: Test report. The steps of the job `package` were run locally on Windows with Python 3.12.7, the built wheel and the models. Of 115 tests, 111 passed and 4 were skipped for the reason above. The downloaded source table was present, so CI skips more tests. CI has not run on it yet, and the second criterion stays open until then.
- 2027-01-01: Effects on ResearchKit. No change of its code is needed. A release with protocols, scores and study plans would remove the four skips.
- 2027-01-01: Definition of done. Data card, model card, memory limit, cancellation and migration do not apply, because no data, model or stored format changes. The errors of the mini suite are not published as a result.

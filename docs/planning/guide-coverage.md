# Coverage of the repository guide

This file shows where each section of the [repository guide](../source/SyntheticDataLab.md) is worked out. Content that concerns all labs is maintained once in [ResearchKit](https://github.com/BenBotsch/ResearchKit/tree/develop/docs) and only linked here.

## Sections

| Guide section | Place | Features |
|---|---|---|
| 1 Research question and first demo | [README](../../README.md) | SY-02-06 |
| 1 Two separate tasks (S1, S2) | [Experiments](../research/experiments.md), [data card](../../DATA_CARD.md), [steel-recipe.json](../../examples/steel-recipe.json) | SY-01-01, SY-01-02, SY-03-01 |
| 1 Study design | [Experiments](../research/experiments.md#study-design) | SY-01-03, SY-02-04, SY-03-05 |
| 1 Methods | [Experiments](../research/experiments.md#methods) | SY-02-02, SY-02-03, SY-02-09, SY-03-02 to SY-03-04 |
| 1 Four quality axes | [Architecture](../architecture/overview.md#four-separate-quality-axes) | SY-02-03, SY-02-05, SY-04-01 |
| 1 Analytical query | [Experiments](../research/experiments.md#analytical-queries), [demand_by_hour.sql](../../examples/demand_by_hour.sql) | SY-02-05 |
| 1 Release of data | [Architecture](../architecture/overview.md#release-of-data) | SY-04-02, SY-04-03 |
| 2 Experiment S3 | [Experiments](../research/experiments.md#s3-quality-with-scarce-data) | SY-02-04, SY-02-08 |
| 2 Records and invariants | [Architecture](../architecture/overview.md#records) | SY-01-05, SY-02-01, SY-02-07, SY-04-02 |
| 2 Relative gain and total variation | [Experiments](../research/experiments.md#measures) | SY-02-03, SY-02-04 |
| 2 Control for partitions and categories | [partition_control.py](../../examples/partition_control.py) | SY-01-05, SY-02-03 |
| 2 Compute budget | [Experiments](../research/experiments.md#compute-budget) | SY-02-08 |
| 2 Reading the results | [Experiments](../research/experiments.md#reading-the-results) | SY-02-04, SY-03-02, SY-04-02 |
| 3 Boundaries, layout, modules and UI | [Architecture](../architecture/overview.md) | SY-01-05, SY-02-01, SY-02-06, SY-02-07 |
| 3 ResearchKit packages and design patterns | [ResearchKit architecture](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/overview.md) | SY-01-04 |
| 4 Study plan | [sy-pilot-001.json](../../examples/sy-pilot-001.json) | SY-02-08 |
| 4 Data model, metric format, API, CLI, MCP, run states and database core | [ResearchKit data contracts](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md) | RK-01, RK-02, RK-05, RK-06 |
| 5 Fair comparison, suites, statistics and new methods | [ResearchKit benchmarking](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/benchmarking.md) | RK-02 |
| 5 Unit of comparison of this lab | [Experiments](../research/experiments.md#unit-of-comparison) | SY-01-02, SY-03-01 |
| 5 Updates and register fields | [Register process](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/research/register-process.md), [register](../research/register.md) | none |
| 6 Operating profiles, threat model, CI and recovery | [ResearchKit operations](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/operations-and-security.md) | RK-03, RK-05 |
| 7 Epics | [Backlog](backlog.md) | SY-01 to SY-04 |
| 7 Test doubles until ResearchKit is released | [Architecture](../architecture/overview.md#modules) | SY-01-01, SY-01-05 |
| 7 First issue | [SY-01-05](features/SY-01-05-partition-leakage.md) | SY-01-05 |
| 7 Instruction for coding agents | [AGENTS.md](../../AGENTS.md) | none |
| 7 Definition of done | [Definition of done](definition-of-done.md) | all |
| 7 Release report | [Report template](../research/report-template.md) | all |

## Differences between the guide and this repository

The repository keeps its current state in each case. The maintainer decides whether the guide replaces it.

| Topic | Guide | Repository |
|---|---|---|
| Meaning of SY-01-01 | Block leakage across real and synthetic partitions | Bike Sharing import. IDs never change, so the proposal of the guide became SY-01-05. |
| Protocol folder | `protocols/synthetic.demand/v1/` | `protocols/tabular/v1/` in SY-01-02 and `protocols/tabular/v2/` in SY-01-03 |
| Form of the study plan | `group_key`, `direction`, variants with `revision` and a list in `fixed` | `examples/sy-pilot-001.json` uses the study plan of ResearchKit with `resampling_unit`, versioned references and flat settings. The direction is part of the protocol. |
| Constructed data | `data/fixtures/` | `data/synthetic_examples/` in SY-01-01 |
| Generators | `src/syntheticdatalab/adapters/` | `plugins/baseline/` and `plugins/candidate/` in SY-02 and SY-03 |
| Export use case | `application/export_report.py` | `application/export.py` in SY-04-02, which exports datasets and not reports |
| Workflow files | `ci.yml`, `benchmark.yml`, `release.yml` | `checks.yml` |
| Python examples | Copied by hand into `demo.py` and run with Python 3.12 | `examples/partition_control.py`, checked by `tests/test_examples.py` |
| Module of the first issue | `recipe` | `domain/lineage/` in SY-01-05, because the module table assigns the parent check to `lineage` |
| Backlog folder | `docs/backlog/` | `docs/planning/` |
| State of ResearchKit | RK-01, RK-02 and RK-04 are planned | The backlog of ResearchKit is authoritative |

## Named in the guide without a feature here

These points have no feature in this repository, because the guide names no deliverable of their own or ResearchKit plans them.

- HTTP API, comparison view and MCP server are planned in RK-06.
- MLflow, tracing and the restore exercise are planned in RK-05.
- The workflows for benchmarks and releases follow RK-03-04.
- The stress test on a new machine needs data from another source, which does not exist yet.

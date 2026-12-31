# Architecture

SyntheticDataLab is a modular monolith. The domain knows source groups, recipes, lineage and quality axes. Generators and downstream models are adapters behind ports. Contracts, runner and statistics come from ResearchKit.

## Boundaries

- A generator is fitted on the permitted training groups of the current stage. Scaling, categories and imputation are estimated on training data only.
- The sample for the downstream baseline corresponds to the permitted real amount.
- A test metric never becomes a filter for generation.
- A constraint adapter checks categories, integers, allowed values and dependencies. Invalid rows are counted before and after repair.
- Each synthetic item names its parents or its training manifest, its recipe and the revision of its generator. [steel-recipe.json](../../examples/steel-recipe.json) shows the format.

## Dependencies

SurfaceDefectInspection provides image models and PredictiveMaintenanceMLOps provides an integration path. The domain is independent of user interface, databases, model vendors and network. The arrows show dependencies.

```mermaid
flowchart TD
    UI["React or CLI"] --> UC["Use cases"]
    UC --> DOM["Domain of SyntheticDataLab"]
    UC --> PORT["Domain ports"]
    IMP["Adapters and strategies"] --> PORT
    BOOT["Composition root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit contracts"]
    RUN["Benchmark runner"] --> UC
    RUN --> SC["Separate scorer with references"]
```

The runner hands immutable predictions to the scorer only after completion. The model process has no access to the hidden references.

## Modules

| Module | Interface | First contract test |
|---|---|---|
| `recipe` | `RecipeValidator.check` | The training budget is checked before the fit |
| `lineage` | `Lineage.validate` | A test group is blocked as a parent |
| `generator` | `Synthesizer.sample` | An identical seed configuration is documented |
| `utility` | `Evaluator.score` | The real test set stays unchanged |

The names are planning decisions. The guide proposes this layout, and a folder is created only by the feature that fills it. [Guide coverage](../planning/guide-coverage.md#differences-between-the-guide-and-this-repository) lists where the planned features use other paths.

```text
SyntheticDataLab/
  apps/{cli/,api/,web/}
  src/syntheticdatalab/
    domain/{recipe/,lineage/,generator/,utility/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{duckdb/,sdmetrics/,tabdiff/,steel_images/}
    bootstrap/
  protocols/synthetic.demand/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml, uv.lock, README.md, AGENTS.md
  MODEL_CARD.md, DATA_CARD.md, CITATION.cff, SECURITY.md, LICENSE
```

The repository uses the ResearchKit packages for contracts, bench and testkit first. Artifacts, uncertainty and integrations are optional. It has its own lockfile and installs published wheels instead of relative paths. A new strategy needs an approved entry point, an immutable ID, a version and a contract test. Shared interfaces are Python `Protocol` classes with typed inputs and results, and no import path comes from user text.

The contracts are checked against a local test double and against the released packages of ResearchKit, which the dependency group `researchkit` pins. Version 0.1.0 contains the manifests and the paired comparison. Protocols, scores and study plans are not released yet, so their tests are skipped with this version. A changed contract runs through a mini suite in each affected consumer before it is approved. The design patterns are described in [ResearchKit](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/overview.md).

## Records

| Record | Fields | Invariant |
|---|---|---|
| Budget | real_rows_seen, unique_groups, optimizer_steps, fit_seconds | The data access of the generator counts as well |
| Recipe | generator, revision, seed, constraints, conditioning | No test statistic is a target distribution |
| Lineage | sample_id, parent_ids, training_manifest, recipe_digest, transformation | Purely generative methods refer to the training manifest instead of invented parents |
| Violation | rule_id, severity, sample_ref, stage, disposition | Raw errors and repairs are counted separately |
| UtilityTrial | downstream_hash, split, generator_seed, learner_seed, metric | Several learner seeds per generator are possible |
| ReleaseReview | data_rights, privacy_review, utility_summary, approved_artifacts | No approval through an averaged overall score |

The lineage module in `src/syntheticdatalab/domain/lineage/` implements these checks. The parent check in [partition_control.py](../../examples/partition_control.py) applies to direct transformations. For diffusion models, the fit dataset that was actually observed is recorded and its groups are checked against the permitted list. `DaySplit` checks the order of whole days and their embargo. `domain/demand_split.py` keeps the labels of the final test back, and `domain/preprocessing.py` estimates scaling, categories and imputation on training days only. Grouped forecasts also need a check of order, data availability and embargo window. The shared records are in the [ResearchKit data contracts](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/data-contracts.md).

## User interface

The controls for the real amount and the synthetic addition are separate. Each point expands to distribution error, utility and the reason of the release decision.

## Four separate quality axes

| Axis | Checks | Typical fallacy |
|---|---|---|
| Validity | Schema, value ranges, referential integrity, domain rules | Valid rows automatically have realistic relations |
| Distribution | KS distance, Wasserstein, category frequency, correlation, conditional quantiles, FID and KID for images | Good marginal distributions preserve all relations |
| Utility | MAE on the real test, macro F1, PR-AUC, recall per class, learning curve and SQL queries | Similar data automatically improves the model |
| Disclosure risk | Exact copies, nearest neighbours against an independent control group, singling-out, linkability and inference with authorised data | Generated data is automatically anonymous |

[SDMetrics Diagnostics](https://docs.sdv.dev/sdmetrics/data-metrics/diagnostic) helps with formal quality, [TabQueryBench](https://arxiv.org/abs/2607.03926) adds analytical queries and [Anonymeter](https://github.com/statice/anonymeter) can examine empirical risks on suitable tables. A formal promise of differential privacy requires a traceable definition of neighbourhood, clipping, mechanism, privacy accountant and total budget over all training runs.

## Release of data

Only permitted, documented and reviewed artifacts are exported. If rights are unclear, only the recipe, constructed fixtures and aggregated results are published. Each file carries its origin, the generator revision and the limits of use. Another lab may use a synthetic data product only through its own explicit import and only in its training partition. The product is consumed through a signed manifest.

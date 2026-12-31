# Architecture

SyntheticDataLab is a modular monolith. The domain knows source groups, recipes, lineage and quality axes. Generators and downstream models are adapters behind ports. Contracts, runner and statistics come from ResearchKit.

## Boundaries

- A generator is fitted on the permitted training groups of the current stage. Scaling, categories and imputation are estimated on training data only.
- The sample for the downstream baseline corresponds to the permitted real amount.
- A test metric never becomes a filter for generation.
- A constraint adapter checks categories, integers, allowed values and dependencies. Invalid rows are counted before and after repair.
- Each synthetic item names its parents, its recipe and the revision of its generator. [steel-recipe.json](../../examples/steel-recipe.json) shows the format.

## Four separate quality axes

| Axis | Checks | Typical fallacy |
|---|---|---|
| Validity | Schema, value ranges, referential integrity, domain rules | Valid rows automatically have realistic relations |
| Distribution | KS distance, Wasserstein, category frequency, correlation, conditional quantiles, FID and KID for images | Good marginal distributions preserve all relations |
| Utility | MAE on the real test, macro F1, PR-AUC, recall per class, learning curve and SQL queries | Similar data automatically improves the model |
| Disclosure risk | Exact copies, nearest neighbours against an independent control group, singling-out, linkability and inference with authorised data | Generated data is automatically anonymous |

[SDMetrics Diagnostics](https://docs.sdv.dev/sdmetrics/data-metrics/diagnostic) helps with formal quality, [TabQueryBench](https://arxiv.org/abs/2607.03926) adds analytical queries and [Anonymeter](https://github.com/statice/anonymeter) can examine empirical risks on suitable tables. A formal promise of differential privacy requires a traceable definition of neighbourhood, clipping, mechanism, privacy accountant and total budget over all training runs.

## Release of data

Only permitted, documented and reviewed artifacts are exported. If rights are unclear, only the recipe, constructed fixtures and aggregated results are published. Each file carries its origin, the generator revision and the limits of use. Another lab may use a synthetic data product only through its own explicit import and only in its training partition.

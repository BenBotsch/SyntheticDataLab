# SyntheticDataLab

**Utility, fidelity and disclosure-risk benchmarks for synthetic tabular data and industrial defect augmentation.**

SyntheticDataLab examines whether additional synthesis pays off when real training data is scarce. Each synthetic variant competes with classical augmentation and simple resampling at the same training budget. The final test always consists of real data.

> **Status.** This repository contains the plan, small examples, one analytical query, the import and the frozen time split of the Bike Sharing table, the leakage checks for partitions and synthetic samples and a first [report](reports/trtr-baseline.md) on two models trained on real data. There is no generator yet, so nothing has been measured on synthetic data.

## First demo

A learning curve shows how much predictive quality on external data results from classical augmentation, simple resampling or generative synthesis. It also shows cases in which additional data does harm. The same interface is used for steel surfaces later.

```mermaid
flowchart TD
    A["Separate source data by group"] --> B["Training"]
    A --> C["Development"]
    A --> D["Sealed real test"]
    B --> E["Fit generator"]
    E --> F["Synthetic sample"]
    F --> G["Check quality and privacy"]
    B --> H["Reference training"]
    G --> I["Training with synthesis"]
    C --> J["Complete the selection"]
    H --> J
    I --> J
    J --> K["Measure both models"]
    D --> K
```

## Mini suite

The mini suite runs one complete comparison on five constructed cases with the released packages of ResearchKit. It needs [uv](https://docs.astral.sh/uv/) and a CPU, but no key and no dataset. Only the installation uses the network. The suite itself blocks it. Its errors have no meaning, because the cases are constructed.

```sh
uv run --locked --group researchkit python -m unittest discover -s tests -p "test_mini_suite.py" -v
```

## Limits

Generated data is not anonymous by default, and similarity tests are no formal privacy guarantee. AI4I 2020 is itself synthetic, so it proves nothing about real industrial plants. The generation of a dataset and its publication are two separate decisions.

## Documentation

- [Architecture](docs/architecture/overview.md)
- [Experiments](docs/research/experiments.md) and [research register](docs/research/register.md)
- [Data card](DATA_CARD.md) and [model card](MODEL_CARD.md)
- [Report on the real baselines](reports/trtr-baseline.md)
- [Backlog](docs/planning/backlog.md) with 4 epics and 22 features
- [Decisions](docs/adr/README.md)
- [All documents](docs/README.md)

Contracts, benchmark rules and the roadmap across all repositories live in [ResearchKit](https://github.com/BenBotsch/ResearchKit).

## Licence

The code is available under the [MIT licence](LICENSE). Datasets, models and papers keep their own terms.

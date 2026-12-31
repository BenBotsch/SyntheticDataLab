# Backlog

This file lists all features of SyntheticDataLab. The feature files contain scope, acceptance criteria and tests. [SY-01-01](features/SY-01-01-bike-sharing-import.md) and [SY-01-05](features/SY-01-05-partition-leakage.md) are done, and [SY-01-02](features/SY-01-02-time-split.md) waits for the review of its split in [ADR-006](../adr/ADR-006-bike-sharing-time-split.md). [SY-01-04](features/SY-01-04-mini-suite.md) runs their contract tests with the released packages of ResearchKit.

`ready` means that all dependencies are done. `idea` means that the feature needs a separate decision before it is planned. Rows are sorted by ID, and the column of dependencies gives the binding order. [Guide coverage](guide-coverage.md) links each section of the guide to its features. Dependencies between features are binding, and those between epics give orientation. The [roadmap](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/roadmap.md) shows the order across all repositories.

## [SY-01](epics/SY-01-tabular-splits.md) Tabular splits and real baseline

Establish a leak-free reference with real data before any synthesis.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [SY-01-01](features/SY-01-01-bike-sharing-import.md) | Bike Sharing import with manifest | done | p0 | RK-01-06 |
| [SY-01-02](features/SY-01-02-time-split.md) | Time-based split with sealed real test | review | p0 | SY-01-01 |
| [SY-01-03](features/SY-01-03-real-baselines.md) | Real baseline and learning curve | planned | p0 | SY-01-02, RK-02-06 |
| [SY-01-04](features/SY-01-04-mini-suite.md) | Offline mini suite as a ResearchKit consumer | planned | p0 | SY-01-03, RK-07-02 |
| [SY-01-05](features/SY-01-05-partition-leakage.md) | Block leakage across real and synthetic partitions | done | p0 | RK-01-06 |

## [SY-02](epics/SY-02-tabular-synthesis.md) Copula, CTGAN and downstream comparison

Answer whether additional synthesis pays off when real training data is scarce.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [SY-02-01](features/SY-02-01-generator-port.md) | Generator port with constraint adapter | planned | p0 | SY-01-04, SY-01-05 |
| [SY-02-02](features/SY-02-02-weak-controls.md) | Independent marginals and bootstrap | planned | p0 | SY-02-01 |
| [SY-02-03](features/SY-02-03-copula-and-ctgan.md) | Gaussian copula and CTGAN | planned | p0 | SY-02-02 |
| [SY-02-04](features/SY-02-04-replacement-and-addition.md) | TSTR, replacement and addition studies | planned | p0 | SY-02-03, SY-02-08 |
| [SY-02-05](features/SY-02-05-query-suite.md) | Analytical query comparison | planned | p0 | SY-02-03 |
| [SY-02-06](features/SY-02-06-learning-curve-demo.md) | Demo of the learning curve with synthesis | planned | p0 | SY-02-04 |
| [SY-02-07](features/SY-02-07-recipe-and-budget.md) | Recipe and budget records checked before the fit | planned | p0 | SY-02-01 |
| [SY-02-08](features/SY-02-08-low-data-pilot.md) | Low-data pilot with measured compute budget | planned | p0 | SY-02-03, SY-02-07 |
| [SY-02-09](features/SY-02-09-later-generators.md) | TVAE and diffusion generators for mixed tables | idea | p2 | SY-02-04 |

## [SY-03](epics/SY-03-steel-augmentation.md) Augmentation for steel surface images

Test synthetic defects where the existing test is not saturated, which means with few images per class.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [SY-03-01](features/SY-03-01-neu-det-adapter.md) | NEU-DET adapter and grouped low-data splits | planned | p1 | SY-02-04 |
| [SY-03-02](features/SY-03-02-classical-augmentation.md) | Classical augmentation and equal-cost resampling | planned | p1 | SY-03-01 |
| [SY-03-03](features/SY-03-03-patch-composition.md) | Copy-paste, CutPaste and a defect library | planned | p1 | SY-03-02 |
| [SY-03-04](features/SY-03-04-generative-images.md) | VAE, GAN and latent diffusion | planned | p1 | SY-03-03 |
| [SY-03-05](features/SY-03-05-rare-class-and-recursive.md) | Rare classes and repeated synthesis | planned | p1 | SY-03-03 |

## [SY-04](epics/SY-04-release-gate.md) Release gate for synthetic datasets

Treat the generation of a dataset and its publication as two decisions.

| Feature | Title | Status | Priority | Depends on |
|---|---|---|---|---|
| [SY-04-01](features/SY-04-01-disclosure-checks.md) | Disclosure risk checks | planned | p1 | SY-02-04 |
| [SY-04-02](features/SY-04-02-export-gate.md) | Export gate with origin and limits of use | planned | p1 | SY-04-01 |
| [SY-04-03](features/SY-04-03-dataset-product.md) | Approved dataset version for another lab | planned | p1 | SY-04-02 |

## Dependencies on other repositories

| Feature | Repository | Title |
|---|---|---|
| [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) | ResearchKit | Schema export with valid, invalid and older examples |
| [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) | ResearchKit | Command line for validate, run and compare |
| [RK-07-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-07-02-first-release.md) | ResearchKit | First release of contracts and bench |

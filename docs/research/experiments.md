# Experiments

## S1 Tables

[UCI Bike Sharing](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset) is the real, time-dependent source. The target is for example the number of hourly rentals. `cnt` is the sum of `casual` and `registered`, so both columns and the ID are removed from the inputs. Connected periods stay together and the split follows time. A forecast uses only weather information that was known in time. Otherwise the task is declared as a retrospective estimate. This applies here according to [ADR-006](../adr/ADR-006-bike-sharing-time-split.md), so no result on this table is a forecast.

[AI4I 2020](https://doi.org/10.24432/C5HS5C) from the existing maintenance project is already synthetic. It suits integration tests and controlled experiments on repeated synthesis. It is no evidence for "train synthetic, test real" on real plants. When Machine Failure is predicted, the single failure types are not used as features.

## S2 Images

NEU-DET is connected through the data adapter of SurfaceDefectInspection as far as rights and interface permit. Source data, crops and derived images are grouped before augmentation. Missing batch IDs are stated as a limitation. The experiments use few training images per class, because the existing test is almost saturated. Statements on transferability need independent new test data.

## S3 Quality with scarce data

The main question is whether generated training examples improve the prediction on untouched real data compared with resampling of equal cost. A permitted subset of the real training groups is drawn for each budget. It is either repeated unchanged or used to fit a generator, whose validated sample is then used alone or mixed with the originals. All three ways lead to the same downstream task and are compared on real groups.

```mermaid
flowchart TD
    A["Real training groups"] --> B["Permitted subset per budget"]
    B --> C["Repeat unchanged data"]
    B --> D["Train generator"]
    D --> E["Validate sample"]
    E --> F["Synthetic only"]
    E --> G["Mixed with originals"]
    C --> H["Same downstream task"]
    F --> H
    G --> H
    H --> I["Comparison on real groups"]
```

## Study design

| Study | Fixed | Varied | Interpretation |
|---|---|---|---|
| TRTR | Real test, model and training budget | Amount of real training data only | Reference curve |
| TSTR | Same real test, same target | Synthetic training data only | Utility of the synthesis |
| Replacement | Total number and optimisation steps | 0, 25, 50, 75 and 100 percent synthetic | Replaceability. A claim about saved data also limits the access of the generator to real data. |
| Addition | Real initial amount | Additionally 0, 0.5, 1 and 2 times synthetic | Additional utility. The control repeats real data with equal steps. |
| Rare classes | Real class distribution in the test | Weighting, oversampling, SMOTE, conditional synthesis | Actual utility for rare classes |
| Repeated synthesis | Unchanged real reference test | Number of generations and share of fresh data | Loss of rare patterns and possible model collapse |

## Methods

- **Tables.** Independent marginals are the weak control. Bootstrap, Gaussian copula, CTGAN, TVAE, TabDDPM and [TabSyn](https://arxiv.org/abs/2310.09656) follow. [TabDiff](https://arxiv.org/abs/2410.20626) is a further candidate for mixed categorical and numerical fields, and [Synthcity](https://arxiv.org/abs/2301.07573) is a reference for modular comparisons of generators.
- **Images.** Geometric and photometric augmentation with transformations that are valid for the material comes first. Copy-paste with masks, CutPaste, VAE, GAN and latent diffusion follow. [FLASH](https://arxiv.org/abs/2609.37314) motivates the reuse of a controlled defect library. A control group with the same processing but without a defect reveals artefacts such as hard mask edges. [CutPaste](https://arxiv.org/abs/2104.04015) uses artificial changes for self-supervised learning. This task is reported separately from supervised defect classification, because statements on different targets are not directly comparable.
- **Downstream models.** Each study uses a simple and a strong model, for example Ridge and CatBoost for tables and HOG with SVM and ResNet18 for images. Search budgets are identical and seeds independent. Segmentation also measures origin and quality of the masks.

## Analytical queries

[demand_by_hour.sql](../../examples/demand_by_hour.sql) runs separately on the development data and on a synthetic table of the same structure. Missing groups are counted separately. Shared groups are compared by the weighted absolute difference of the means and by the largest error, with weights from the reference distribution. Samples of different size are compared by shares and not by raw row counts. A final query suite runs against the holdout only after everything is frozen.

## Measures

For expected errors $L$ on the same real test set, the relative gain is

$$
G=\frac{L_{real}-L_{mix}}{L_{real}}.
$$

An MAE of 40 for resampling and 36 for the mixed model gives $G=0.10$. If the reference error is zero, only the absolute difference is reported. For scores that are maximised, the signs are set accordingly.

For categories with frequency distributions $P$ and $Q$, the total variation distance is

$$
TV(P,Q)=\tfrac12\sum_{c\in C}|P(c)-Q(c)|.
$$

$C$ is the union of all categories including a separate category for missing values. $P=(0.75, 0.25)$ and $Q=(0.5, 0.5)$ give a distance of 0.25. Continuous values also need quantile deviations and the Wasserstein or KS distance. Correlations and conditional errors by time and rare class are reported separately. All numbers in this section are worked examples and no project results. [partition_control.py](../../examples/partition_control.py) contains the distance as code.

## Unit of comparison

The split separates real source groups before any transformation. The evaluation uses real test groups and generator seeds. The stress tests are a rare class and a new machine. The rules for all labs are in [ResearchKit](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/architecture/benchmarking.md).

## Compute budget

A pilot with three real amounts, four recipes, three generator seeds, two learner seeds and two downstream models needs up to 144 trainings. Identical deterministic baselines are computed only once per combination that actually varies. A CPU pass with a small amount comes first, and the planned runtime is extrapolated from its measured value. A comparison at equal steps measures a different effect than a comparison at equal total time including the training of the generator.

[sy-pilot-001.json](../../examples/sy-pilot-001.json) is the configuration template of the pilot. All symbolic IDs are resolved to real versions, rights and hashes before it runs. Fixtures check the mechanics only, so meaningful measurements need their own frozen manifests for development and test.

## Reading the results

- If the utility rises only against a baseline that was trained too briefly, an advantage of the synthesis is not shown.
- If it rises for a single classifier only, the utility is stated as specific to that model.
- If the average improves while a rare class gets worse, there is no general recommendation.
- If the right to pass on the original data is unresolved, the export of the dataset stays blocked even when the model is good.

# Experiments

## S1 Tables

[UCI Bike Sharing](https://archive.ics.uci.edu/dataset/275/bike-sharing-dataset) is the real, time-dependent source. The target is for example the number of hourly rentals. `cnt` is the sum of `casual` and `registered`, so both columns and the ID are removed from the inputs. Connected periods stay together and the split follows time. A forecast uses only weather information that was known in time. Otherwise the task is declared as a retrospective estimate.

[AI4I 2020](https://doi.org/10.24432/C5HS5C) from the existing maintenance project is already synthetic. It suits integration tests and controlled experiments on repeated synthesis. It is no evidence for "train synthetic, test real" on real plants. When Machine Failure is predicted, the single failure types are not used as features.

## S2 Images

NEU-DET is connected through the data adapter of SurfaceDefectInspection as far as rights and interface permit. Source data, crops and derived images are grouped before augmentation. Missing batch IDs are stated as a limitation. The experiments use few training images per class, because the existing test is almost saturated. Statements on transferability need independent new test data.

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

- **Tables.** Independent marginals are the weak control. Bootstrap, Gaussian copula, CTGAN, TVAE, TabDDPM and [TabSyn](https://arxiv.org/abs/2310.09656) follow.
- **Images.** Geometric and photometric augmentation with transformations that are valid for the material comes first. Copy-paste with masks, CutPaste, VAE, GAN and latent diffusion follow. [FLASH](https://arxiv.org/abs/2609.37314) motivates the reuse of a controlled defect library. A control group with the same processing but without a defect reveals artefacts such as hard mask edges.
- **Downstream models.** Each study uses a simple and a strong model, for example Ridge and CatBoost for tables and HOG with SVM and ResNet18 for images. Search budgets are identical and seeds independent. Segmentation also measures origin and quality of the masks.

## Analytical queries

[demand_by_hour.sql](../../examples/demand_by_hour.sql) runs separately on the development data and on a synthetic table of the same structure. Missing groups are counted separately. Shared groups are compared by the weighted absolute difference of the means and by the largest error, with weights from the reference distribution. Samples of different size are compared by shares and not by raw row counts. A final query suite runs against the holdout only after everything is frozen.

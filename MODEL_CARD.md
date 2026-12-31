# Model card

The repository contains no trained model. `scripts/run_baselines.py` trains the two models below again from the source table and keeps only their scores.

| Point | Ridge | CatBoost |
|---|---|---|
| Role | Simple reference | Strong reference |
| Library | scikit-learn 1.10.0, BSD-3-Clause | CatBoost 1.2.10, Apache-2.0 |
| Inputs | Calendar and weather columns, scaled and with one column per category | The same columns, categories as splits on single values |
| Target | Hourly rentals `cnt` | Hourly rentals `cnt` |
| Loss | Squared error with an L2 penalty | Squared error |
| Selected with 540 days | `alpha` 0.001 to 0.003 | 400 or 800 trees with depth 7 |
| Test error with 540 days | 90.6 rentals per hour with each seed | 49.0 to 53.7 rentals per hour, depending on the seed |

## Data and evaluation

Both models are fitted on real training days only. The [report](reports/trtr-baseline.md) contains all seeds, intervals and limits, and the [data card](DATA_CARD.md) describes the source.

## Intended use

The models are the reference for studies on synthetic training data. They estimate past hours from observed weather, so they are no forecast. They are not suited to planning the operation of a bike sharing system.

## Known limits

- The test covers October to December 2012 in one city.
- A category that was not in the training days carries no information in Ridge.
- Negative predictions are replaced by zero.
- Time per prediction and memory were not measured.

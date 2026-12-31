# ADR-007 Study of the real baselines

Status: accepted

Date: 2026-12-31

## Context

The guide asks for a simple and a strong model with identical search budgets and for a learning curve over the amount of real training data. It names neither the budget nor the amounts. ADR-006 left the budget to version 2 of the protocol.

## Decision

- Ridge and CatBoost each get 20 random trials per amount and seed. The trial with the lowest mean absolute error on the development days is evaluated on the test. It is not fitted again on training and development together.
- The amounts are 27, 54, 135, 270 and 540 days, which are 5, 10, 25, 50 and 100 percent of the training days. The days are drawn at random, and a smaller amount is part of each larger one.
- The seeds are 17, 29 and 43. A seed decides the drawn days, the trials and the random numbers of CatBoost. Each seed is reported separately.
- Both models minimise the squared error of the untransformed counts. A negative prediction becomes zero.
- Ridge reads the preprocessing of ADR-006. CatBoost reads the same features and handles categories by splits on single categories.
- Every case counts equally. The 95 percent interval draws blocks of seven neighbouring days, 2,000 times. The difference between the models uses the same days for both.
- The test is evaluated in one pass after the protocol, the study and the code are committed. `scripts/run_baselines.py` refuses a second evaluation while the result folder exists.
- The models are the optional extra `baselines`, so the package itself keeps no dependency.

| Model | Parameter | Range of the trials |
|---|---|---|
| Ridge | `alpha` | 0.001 to 10,000, log-uniform |
| CatBoost | `iterations` | 200, 400 or 800 |
| CatBoost | `depth` | 4 to 8 |
| CatBoost | `learning_rate` | 0.01 to 0.316, log-uniform |
| CatBoost | `l2_leaf_reg` | 1 to 31.6, log-uniform |

## Alternatives

An equal computing time would give Ridge far more trials for its single parameter. A final fit on training and development would use more recent days, but it would break the stop rule of the protocol. A learning curve over the most recent days would mix the amount of data with the season. The target statistics of CatBoost for categories took about 40 times as long on a small table and depend on the order of the rows.

## Consequences

The study fits 600 models. The number of trials is equal, but the number of parameters is not, so CatBoost searches a larger space with the same number of trials. An equal number of training steps is not possible, because Ridge has a closed solution.

The selection uses summer days only, so it may fit the autumn of the test badly. All runs share one test period, and the three seeds do not measure how the result changes with another period. The interval treats the period as one sample of similar weeks, and 92 days are only about 13 blocks.

At 540 days all seeds use the same days. The runs of Ridge then differ only through the drawn values of `alpha`.

## Origin

The budget, the amounts, the seeds and the interval were chosen during SY-01-03. The seeds are the ones of `examples/sy-pilot-001.json`. The maintainer accepted them on 2026-12-31, after the search on the development days and before the test was evaluated.

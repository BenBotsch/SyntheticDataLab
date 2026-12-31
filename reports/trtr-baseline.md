# Real baseline and learning curve

This report measures Ridge and CatBoost, trained on real data and tested on real data, for the [UCI Bike Sharing](../DATA_CARD.md) table. It is the reference for later studies with synthetic data. The task is a retrospective estimate of the hourly rentals and not a forecast.

## Result

- With all 540 training days, CatBoost has a mean absolute error of 49.0 to 53.7 rentals per hour, depending on the seed. Ridge has 90.6 with each seed.
- CatBoost gains from more real data. Its error falls from 78.3 to 87.1 with 27 days to 49.0 to 53.7 with 540 days.
- Ridge gains almost nothing from more data. Its error is 82.8 to 93.4 with 27 days and 90.6 with 540 days.
- CatBoost is better than Ridge in every run. In one of the 15 comparisons, 27 days with seed 43, the interval of the difference contains zero.

## Setup

| Point | Value |
|---|---|
| Protocol | [`synthetic.demand@2`](../protocols/tabular/v2/protocol.yaml), [study plan](../protocols/tabular/v2/study.json), [ADR-007](../docs/adr/ADR-007-real-baseline-study.md) |
| Split | [`bike-sharing-time`](../protocols/tabular/v1/splits.json) with 540 training, 85 development and 92 test days |
| Test | 2,168 hours from 1 October to 31 December 2012, evaluated once after commit `8532942` |
| Budget | 20 random trials for each model, amount and seed, 600 fits in total |
| Selection | Lowest error on the development days, without a further fit |
| Interval | 95 percent, 2,000 draws of blocks of seven neighbouring days, every hour counts equally |

## Values of each seed

All errors are mean absolute errors in rentals per hour, and lower is better. The difference is CatBoost minus Ridge with the same amount and seed on the same days.

| Model | Training days | Seed | Development | Test and 95% interval | Difference to Ridge |
|---|---:|---:|---:|---|---|
| Ridge | 27 | 17 | 112.7 | 92.0 (82.7 to 101.6) | reference |
| Ridge | 27 | 29 | 119.5 | 93.4 (84.9 to 102.1) | reference |
| Ridge | 27 | 43 | 116.7 | 82.8 (72.9 to 92.3) | reference |
| Ridge | 54 | 17 | 115.1 | 98.7 (90.1 to 107.9) | reference |
| Ridge | 54 | 29 | 113.4 | 93.4 (86.0 to 101.0) | reference |
| Ridge | 54 | 43 | 116.2 | 84.7 (73.3 to 95.8) | reference |
| Ridge | 135 | 17 | 110.9 | 90.6 (82.3 to 99.5) | reference |
| Ridge | 135 | 29 | 110.1 | 90.7 (82.5 to 99.5) | reference |
| Ridge | 135 | 43 | 109.6 | 86.8 (76.6 to 97.4) | reference |
| Ridge | 270 | 17 | 109.9 | 89.9 (81.3 to 98.9) | reference |
| Ridge | 270 | 29 | 109.6 | 87.4 (78.4 to 96.9) | reference |
| Ridge | 270 | 43 | 109.0 | 88.8 (79.7 to 98.6) | reference |
| Ridge | 540 | 17 | 110.5 | 90.6 (81.9 to 99.7) | reference |
| Ridge | 540 | 29 | 110.5 | 90.6 (81.9 to 99.7) | reference |
| Ridge | 540 | 43 | 110.5 | 90.6 (81.9 to 99.7) | reference |
| CatBoost | 27 | 17 | 84.8 | 78.5 (71.3 to 86.2) | -13.5 (-17.9 to -8.4) |
| CatBoost | 27 | 29 | 97.0 | 87.1 (79.4 to 94.5) | -6.4 (-10.8 to -2.3) |
| CatBoost | 27 | 43 | 93.9 | 78.3 (69.7 to 86.8) | -4.5 (-9.6 to 0.7) |
| CatBoost | 54 | 17 | 75.6 | 72.1 (66.3 to 78.5) | -26.6 (-35.1 to -17.0) |
| CatBoost | 54 | 29 | 66.4 | 64.6 (58.7 to 70.8) | -28.8 (-32.1 to -25.5) |
| CatBoost | 54 | 43 | 78.8 | 72.0 (63.9 to 79.2) | -12.7 (-20.9 to -5.3) |
| CatBoost | 135 | 17 | 55.7 | 59.3 (54.2 to 64.6) | -31.3 (-37.1 to -24.8) |
| CatBoost | 135 | 29 | 60.1 | 59.6 (54.0 to 65.6) | -31.1 (-35.1 to -27.1) |
| CatBoost | 135 | 43 | 58.9 | 59.0 (53.5 to 65.0) | -27.8 (-34.4 to -20.8) |
| CatBoost | 270 | 17 | 47.4 | 51.6 (46.3 to 57.2) | -38.3 (-45.2 to -30.8) |
| CatBoost | 270 | 29 | 48.4 | 51.7 (46.6 to 56.8) | -35.7 (-42.0 to -29.4) |
| CatBoost | 270 | 43 | 50.9 | 59.7 (54.1 to 65.1) | -29.2 (-35.0 to -23.6) |
| CatBoost | 540 | 17 | 44.3 | 49.3 (43.8 to 55.0) | -41.3 (-46.8 to -35.5) |
| CatBoost | 540 | 29 | 46.4 | 49.0 (43.3 to 54.8) | -41.6 (-47.0 to -35.8) |
| CatBoost | 540 | 43 | 44.6 | 53.7 (48.7 to 58.7) | -36.9 (-43.0 to -30.7) |

Each run covers all 2,168 cases in 92 groups. No run failed and no prediction is missing, so the coverage is 100 percent. The time per prediction and the memory were not measured. The models run on the CPU and use no VRAM.

## Decision

CatBoost with 540 days is the reference for the utility of synthetic data on this table. Ridge stays in the studies as the simple model.

## Limits and negative findings

- The same number of trials is not the same thoroughness. Ridge searches one parameter and CatBoost four.
- 11 of the 15 selected CatBoost models use 800 trees, the largest permitted number. More trees could lower the error further, so the values are no lower bound.
- 13 of the 15 selected Ridge models use the smallest drawn `alpha`. With 540 days, the development error changes by less than 0.5 for all drawn values below 10, so a smaller penalty would hardly help.
- For CatBoost with 270 and 540 days, the test error is 2.6 to 9.1 above the development error. The selection used summer days and the test covers autumn, so the development error is too optimistic there.
- For Ridge the test error is below the development error in every run. The two periods differ in their level of demand, so their errors cannot be compared directly.
- With 540 days, all seeds use the same days. The three Ridge runs then repeat almost the same model and are no independent evidence.
- The test covers one autumn and early winter with about 13 blocks of a week. The intervals say nothing about other seasons or years.
- The 15 comparisons share one test period, and their intervals are not adjusted for the number of comparisons.
- The test period is used up for this study. A changed search space needs a new protocol version, and its result would no longer be independent of this report.

## Reproduction

The source table is described in the [data card](../DATA_CARD.md). The first command repeats the search and prints the development errors. The complete evaluation refuses to run while `reports/trtr-baseline/` exists, so a repetition needs a copy of the repository without this folder.

```sh
uv sync --locked --extra baselines
uv run --no-sync python scripts/run_baselines.py
uv run --no-sync python scripts/run_baselines.py --test
```

The search ran twice with identical development errors at two decimal places. It took 97 and 155 seconds on an Intel Core i5-10600K with three processes of two threads each. Other platforms were not compared.

| File | Content |
|---|---|
| [scores.jsonl](trtr-baseline/scores.jsonl) | Test error of each run in the format of ResearchKit |
| [comparisons.jsonl](trtr-baseline/comparisons.jsonl) | Paired differences between the models |
| [trials.jsonl](trtr-baseline/trials.jsonl) | Parameters and development error of all 600 trials |
| [environment.json](trtr-baseline/environment.json) | Versions, platform and digests of the inputs |

# ADR-006 Time split and task of the Bike Sharing table

Status: accepted

Date: 2026-12-31

## Context

The guide asks for a time-based split and for a choice between a forecast and a retrospective estimate. It names no dates and no embargo. The source contains observed weather and does not say when it was known.

## Decision

- The task is a retrospective estimate. All weather columns stay features, and no report may call a result a forecast.
- Training covers 1 January 2011 to 23 June 2012, development covers 1 July to 23 September 2012 and the test covers 1 October to 31 December 2012.
- The seven days before each later block are left out as an embargo.
- The dates follow calendar quarters and were set without looking at a target value or a model result.
- The labels of the test are handed out only for a complete set of finite predictions.
- `season`, `mnth`, `hr`, `weekday` and `weathersit` are categories. An unknown or missing category becomes zero in every column of its feature, and a missing number becomes the median of the training data.
- The protocol `synthetic.demand@1` measures the mean absolute error on the test and permits one evaluation of the test per run.

## Alternatives

A forecast without weather would allow statements about real predictions, but the models would lose five of twelve features. A random split of days would place neighbouring days with similar weather in training and test. A longer test would cover more seasons and shorten the training, which now has just under 18 months.

## Consequences

The blocks have 540, 85 and 92 days with 12,835, 2,040 and 2,168 cases. The embargo removes 14 days with 336 cases. The test covers one autumn and early winter, so it says nothing about spring and summer. Development covers summer only, so a selection may fit the test season badly. Demand may also have grown between the years.

The moments of `TimedCase` in ADR-004 describe forecasts and are not used here. The order of whole days and the embargo are checked instead.

The seal prevents accidental use only. The source table is public, so the labels can be read outside of this package. The number of evaluations is recorded in the protocol and not enforced by code until a runner exists.

The budget names no limit for training or search. SY-01-03 sets it, which needs version 2 of the protocol. A changed split needs a new version as well.

## Origin

The maintainer chose the retrospective estimate on 2026-12-31. The dates, the embargo, the categories and the budget were chosen during SY-01-02. The maintainer accepted them on 2026-12-31.

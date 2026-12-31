# ADR-005 Form of the Bike Sharing import

Status: accepted

Date: 2026-12-31

## Context

The guide names UCI Bike Sharing as the real source and asks for the removal of the ID and of `casual` and `registered`. It does not say which file is pinned, what a group is or which uses are permitted. The descriptions of the source also contradict each other.

## Decision

- The manifest pins `hour.csv` and not the archive around it. The table for whole days is not used.
- A group is one calendar day, so `group_key` is `dteday`. The date itself is not a feature.
- The permitted uses are `training`, `evaluation` and `synthesis`. The licence CC BY 4.0 would also allow redistribution, but a publication needs the release review of ADR-003.
- The columns have to match exactly, and `cnt` has to be the sum of `casual` and `registered` in every row.
- Values stay as they are in the source. Missing hours are not filled.

## Alternatives

A digest of the archive would change when UCI packs the same table again. Longer blocks such as weeks would separate neighbouring days better. SY-01-02 can combine days into blocks and set an embargo, while a manifest with weeks could not be refined later.

## Consequences

The table has 17,379 rows for 731 days. 76 days have fewer than 24 rows, and no row has a demand of zero. Hours without rentals are therefore probably missing, which raises the average demand slightly. The page of UCI states 17,389 rows, while the enclosed Readme states 17,379.

The page and the Readme name the seasons differently and describe different scales for `temp` and `atemp`. The import uses the coded values only, so a report must not translate them into names or degrees before this is resolved.

The weather values were taken from freemeteo.com by the authors. They describe the observed weather, and the source does not say when they were known. SY-01-02 has to declare the task accordingly.

## Origin

The removal of the columns comes from chapter 9 of the guide. The other details were chosen during SY-01-01. The maintainer accepted them on 2026-12-31.

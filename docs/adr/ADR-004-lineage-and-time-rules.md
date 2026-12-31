# ADR-004 Rules for lineage and time order

Status: accepted

Date: 2026-12-31

## Context

The guide asks for a check of parents, observed fit data, order, data availability and embargo window. It does not define how a parent is matched to a group, or from which moment the embargo counts. These details decide which runs are blocked.

## Decision

- A split has exactly the partitions `train`, `development` and `test`.
- A parent is a real case. Its group comes from the dataset, and a parent without a known group blocks the run.
- A sample is either a direct transformation with a name and at least one parent, or a purely generative sample with a training manifest and without parents.
- A fit records the groups that were observed and the groups that were permitted. The observed groups have to be permitted, and the permitted groups have to belong to training. Every fit is checked, also when no sample refers to it.
- A forecast has three moments: the forecast itself, the arrival of its last input and the arrival of its label. All inputs are known at the forecast at the latest, and the label is known only afterwards.
- The embargo is the time between the last label of a partition and the first forecast of the next one. A gap that equals the embargo is sufficient. The length of the embargo has no default.
- Times need a time zone and are compared in UTC.

## Alternatives

The reference example of the guide expects groups instead of cases as parents. A recipe names cases, so a case identifier could then be mistaken for a group. An embargo that counts from the last forecast would ignore labels that arrive late.

## Consequences

The rules check records and not the process that wrote them. A generator that conceals an observed group is not found here. The port of SY-02-01 has to restrict the access itself.

The time rules describe forecasts. A retrospective estimate may use inputs that arrive later, so SY-01-02 has to decide how such a task is declared and checked. The local times of a source need a time zone before they can be checked.

## Origin

The checks come from sections 2 and 7 of the [repository guide](../source/SyntheticDataLab.md). The details were chosen during SY-01-05. The maintainer accepted them on 2026-12-31.

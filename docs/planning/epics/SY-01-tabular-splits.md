---
id: SY-01
title: "Tabular splits and real baseline"
status: planned
priority: p0
depends_on: [RK-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-01 Tabular splits and real baseline

## Goal

Establish a leak-free reference with real data before any synthesis.

## Acceptance

No component of the target is used as a feature. The test set is separated by date.

## Not in scope

AI4I 2020 is itself synthetic and proves nothing about real industrial plants.

## Depends on

- [RK-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/epics/RK-02-offline-runner.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [SY-01-01](../features/SY-01-01-bike-sharing-import.md) | Bike Sharing import with manifest | [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |
| [SY-01-02](../features/SY-01-02-time-split.md) | Time-based split with sealed real test | [SY-01-01](../features/SY-01-01-bike-sharing-import.md) |
| [SY-01-03](../features/SY-01-03-real-baselines.md) | Real baseline and learning curve | [SY-01-02](../features/SY-01-02-time-split.md), [RK-02-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-06-cli.md) |
| [SY-01-04](../features/SY-01-04-mini-suite.md) | Offline mini suite as a ResearchKit consumer | [SY-01-03](../features/SY-01-03-real-baselines.md), [RK-07-02](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-07-02-first-release.md) |
| [SY-01-05](../features/SY-01-05-partition-leakage.md) | Block leakage across real and synthetic partitions | [RK-01-06](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-01-06-schema-export-and-compatibility.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

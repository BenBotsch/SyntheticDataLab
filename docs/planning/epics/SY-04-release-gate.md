---
id: SY-04
title: "Release gate for synthetic datasets"
status: planned
priority: p1
depends_on: [SY-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-04 Release gate for synthetic datasets

## Goal

Treat the generation of a dataset and its publication as two decisions.

## Acceptance

An unresolved licence or copied records block the export.

## Not in scope

A good similarity test is not a formal privacy guarantee.

## Depends on

- [SY-02](SY-02-tabular-synthesis.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [SY-04-01](../features/SY-04-01-disclosure-checks.md) | Disclosure risk checks | [SY-02-04](../features/SY-02-04-replacement-and-addition.md) |
| [SY-04-02](../features/SY-04-02-export-gate.md) | Export gate with origin and limits of use | [SY-04-01](../features/SY-04-01-disclosure-checks.md) |
| [SY-04-03](../features/SY-04-03-dataset-product.md) | Approved dataset version for another lab | [SY-04-02](../features/SY-04-02-export-gate.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

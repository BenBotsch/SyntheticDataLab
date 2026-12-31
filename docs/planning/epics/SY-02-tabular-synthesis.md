---
id: SY-02
title: "Copula, CTGAN and downstream comparison"
status: planned
priority: p0
depends_on: [SY-01]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-02 Copula, CTGAN and downstream comparison

## Goal

Answer whether additional synthesis pays off when real training data is scarce.

## Acceptance

The generator sees the permitted training data only. TRTR and TSTR are reported separately.

## Not in scope

No claim of anonymity or differential privacy.

## Depends on

- [SY-01](SY-01-tabular-splits.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [SY-02-01](../features/SY-02-01-generator-port.md) | Generator port with constraint adapter | [SY-01-04](../features/SY-01-04-mini-suite.md), [SY-01-05](../features/SY-01-05-partition-leakage.md) |
| [SY-02-02](../features/SY-02-02-weak-controls.md) | Independent marginals and bootstrap | [SY-02-01](../features/SY-02-01-generator-port.md) |
| [SY-02-03](../features/SY-02-03-copula-and-ctgan.md) | Gaussian copula and CTGAN | [SY-02-02](../features/SY-02-02-weak-controls.md) |
| [SY-02-04](../features/SY-02-04-replacement-and-addition.md) | TSTR, replacement and addition studies | [SY-02-03](../features/SY-02-03-copula-and-ctgan.md), [SY-02-08](../features/SY-02-08-low-data-pilot.md) |
| [SY-02-05](../features/SY-02-05-query-suite.md) | Analytical query comparison | [SY-02-03](../features/SY-02-03-copula-and-ctgan.md) |
| [SY-02-06](../features/SY-02-06-learning-curve-demo.md) | Demo of the learning curve with synthesis | [SY-02-04](../features/SY-02-04-replacement-and-addition.md) |
| [SY-02-07](../features/SY-02-07-recipe-and-budget.md) | Recipe and budget records checked before the fit | [SY-02-01](../features/SY-02-01-generator-port.md) |
| [SY-02-08](../features/SY-02-08-low-data-pilot.md) | Low-data pilot with measured compute budget | [SY-02-03](../features/SY-02-03-copula-and-ctgan.md), [SY-02-07](../features/SY-02-07-recipe-and-budget.md) |
| [SY-02-09](../features/SY-02-09-later-generators.md) | TVAE and diffusion generators for mixed tables | [SY-02-04](../features/SY-02-04-replacement-and-addition.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

---
id: SY-03
title: "Augmentation for steel surface images"
status: planned
priority: p1
depends_on: [SY-02]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-03 Augmentation for steel surface images

## Goal

Test synthetic defects where the existing test is not saturated, which means with few images per class.

## Acceptance

The gain per class is measured against resampling of equal cost.

## Not in scope

No claim of transfer without independent new test data.

## Depends on

- [SY-02](SY-02-tabular-synthesis.md)

## Features

| Feature | Title | Depends on |
|---|---|---|
| [SY-03-01](../features/SY-03-01-neu-det-adapter.md) | NEU-DET adapter and grouped low-data splits | [SY-02-04](../features/SY-02-04-replacement-and-addition.md) |
| [SY-03-02](../features/SY-03-02-classical-augmentation.md) | Classical augmentation and equal-cost resampling | [SY-03-01](../features/SY-03-01-neu-det-adapter.md) |
| [SY-03-03](../features/SY-03-03-patch-composition.md) | Copy-paste, CutPaste and a defect library | [SY-03-02](../features/SY-03-02-classical-augmentation.md) |
| [SY-03-04](../features/SY-03-04-generative-images.md) | VAE, GAN and latent diffusion | [SY-03-03](../features/SY-03-03-patch-composition.md) |
| [SY-03-05](../features/SY-03-05-rare-class-and-recursive.md) | Rare classes and repeated synthesis | [SY-03-03](../features/SY-03-03-patch-composition.md) |

## Source

The epic comes from [chapter 12](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/12-backlog.md) of the guide.

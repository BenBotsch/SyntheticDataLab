---
id: SY-03-04
title: "VAE, GAN and latent diffusion"
epic: SY-03
status: planned
priority: p1
owner: unassigned
depends_on: [SY-03-03]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# SY-03-04 VAE, GAN and latent diffusion

Epic [SY-03](../epics/SY-03-steel-augmentation.md) Augmentation for steel surface images

## Goal

Test whether generative models add value on limited hardware.

## Scope

- One model at a time on a single 8 GB GPU
- FID and KID next to the downstream result

## Not in scope

The limits of the epic apply.

## Acceptance

- [ ] Out-of-memory failures are reported as resource failures
- [ ] Similarity metrics are never reported without the downstream result

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `oom_reported`

## Expected artifacts

- `reports/steel-generative.md`

## Depends on

- [SY-03-03](SY-03-03-patch-composition.md) Copy-paste, CutPaste and a defect library

## Source

[Chapter 9](../../source/09-syntheticdatalab.md), [chapter 11](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/source/11-operations.md) of the guide.

## History

- 2026-12-31: Created from the guide. No implementation and no measurement yet.

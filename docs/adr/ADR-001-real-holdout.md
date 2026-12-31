# ADR-001 Real data in every final test

Status: accepted

Date: 2026-12-31

## Context

A model that is tested on generated data shows only that it fits the generator.

## Decision

The final test always consists of sealed real data. Generated data is allowed in the training partition only.

## Consequences

AI4I 2020 cannot serve as the final test for a claim about real plants, because it is synthetic itself.

## Origin

The decision was derived from the guide. The maintainer accepted it on 2026-12-31.

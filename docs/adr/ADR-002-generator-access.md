# ADR-002 The generator sees permitted training groups only

Status: accepted

Date: 2026-12-31

## Context

A generator that was fitted on all data carries information about the test into the training.

## Decision

Generator, scaling, categories and imputation are fitted on the permitted training groups of the current stage.

## Consequences

Each amount of real data needs its own fit of the generator, which costs compute time.

## Origin

The decision was derived from the guide. The maintainer accepted it on 2026-12-31.

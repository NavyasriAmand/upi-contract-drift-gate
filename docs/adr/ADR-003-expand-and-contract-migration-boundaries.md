# ADR-003: Expand-and-Contract Migration Boundaries

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Payment teams still need to evolve request and response payloads across weekly release trains without breaking older mobile builds.

## Decision
Approve additive optional request fields and additive response fields (`SAFE`) so teams can run expand-and-contract migrations with 0.0% traffic risk while retiring old fields only after deprecated client versions drop below adoption floors.

## Consequences
- The gate distinguishes safe additive evolution from breaking mutations deterministically with zero external dependencies.

# ADR-002: Traffic-Weighted Mobile Client Blast Radius

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Counting raw schema diffs does not tell a Technical Project Manager or Release Manager how much live payment volume is at risk if a backend release goes out before Android and iOS app updates reach full adoption.

## Decision
Map every breaking endpoint against active client cohorts (`android-v4.18`, `android-v4.19`, `ios-v3.11`, `ios-v3.12`, `partner-npci-v2`) weighted by live traffic share (%) to compute an exact `traffic_at_risk_pct` figure.

## Consequences
- Release go/no-go reviews move from abstract schema diffs to concrete traffic impact (e.g., 82.0% of active UPI traffic across 3 cohorts).

# ADR-001: Strict Response Enum Expansion and Idempotency Header Gating

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Mobile UPI apps (Android/iOS) frequently deserialize transaction status strings into strict enums. Adding a new status value (such as `DEFERRED_RETRY`) without client fallback support causes runtime deserialization crashes on older app versions. Similarly, dropping `Idempotency-Key` on payment mutations exposes users to duplicate debits during network retries.

## Decision
Classify both response enum expansion (under `strict_response_enum_expansion=True`) and dropped `Idempotency-Key` requirements on payment mutations as `BREAKING` findings that fail CI with exit code `2`.

## Consequences
- Teams must ship client fallback handling or versioned endpoints before introducing new status enums.
- Payment mutation safety invariants are enforced automatically before staging promotion.

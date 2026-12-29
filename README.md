<p align="center">
  <img src="docs/banner.svg" alt="UPI Contract Drift Gate Banner" width="100%" />
</p>

# upi-contract-drift-gate

Deterministic REST API contract drift gate and traffic-weighted mobile client blast-radius analyzer for UPI payment releases in zero-dependency Python.

[![CI](https://github.com/NavyasriAmand/upi-contract-drift-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/upi-contract-drift-gate/actions/workflows/ci.yml)
[![Python 3.11-3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-6FAEBA)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-BFD8DB)](LICENSE)

## Why This Exists

In multi-platform payment releases (Android, iOS, and backend UPI services), Postman HTTP 200 smoke suites routinely report **100.0%** pass rates against the latest schema while silently shipping breaking contract changes to older mobile app builds. Across **6 endpoints**, this gate catches **5 breaking** changes and **1 warning**, proving only **66.7%** of endpoints remain backward compatible and exposing **82.0%** of active UPI traffic across **3 cohorts**.

## Verified Receipts

All figures below are verified against `docs/metrics.json` on every CI run via `tools/check_numbers.py`:

| Metric | Verified Value | Source |
| :--- | :---: | :--- |
| Property-named test suite | **12 tests** | `tools/run_tests.py` |
| Executable line coverage | **100.00%** (133/133 statements) | `coverage.json` |
| UPI endpoints audited | **6 endpoints** | `exp1_smoke_vs_contract_gate.json` |
| Naive HTTP 200 smoke vs compatible endpoints | **100.0%** vs **66.7%** | `exp1_smoke_vs_contract_gate.json` |
| Unversioned candidate drift findings | **5 breaking**, **1 warning** | `exp1_smoke_vs_contract_gate.json` |
| Active UPI traffic exposed (unversioned) | **82.0%** across **3 cohorts** | `exp2_expand_contract_blast_radius.json` |
| Active UPI traffic exposed (expand-and-contract) | **0.0%** (2 additive changes) | `exp2_expand_contract_blast_radius.json` |
| 12-release train escape rate (12 release train) | **4 breaking** (33.3%) ungated vs **0 escapes** (0.0%) gated | `exp3_release_train_escape_rate.json` |

## Evidence Visuals

<p align="center">
  <img src="docs/evidence/upi_drift_overview.png" alt="UPI Contract Drift and Blast-Radius Evidence" width="100%" />
</p>

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="UPI Contract Drift Gate Architecture" width="100%" />
</p>

## Quick Start

```bash
# Run full offline verification (hygiene, AST lint, 12 tests + coverage, receipt check)
make verify

# Windows
verify.bat

# Run CLI against drifted candidate (exit code 2 on breaking drift, 0 with --allow-faults)
PYTHONPATH=src python3 -m upi_contract_drift_gate.cli --allow-faults

# Emit JSON blast-radius report and persist audit tables + views to SQLite
PYTHONPATH=src python3 -m upi_contract_drift_gate.cli --json --allow-faults --sqlite reports/upi.db
```

## Architecture Decision Records

- [ADR-001: Strict Response Enum Expansion and Idempotency Header Gating](docs/adr/ADR-001-strict-response-enum-and-idempotency-gating.md)
- [ADR-002: Traffic-Weighted Mobile Client Blast Radius](docs/adr/ADR-002-traffic-weighted-mobile-client-blast-radius.md)
- [ADR-003: Expand-and-Contract Migration Boundaries](docs/adr/ADR-003-expand-and-contract-migration-boundaries.md)

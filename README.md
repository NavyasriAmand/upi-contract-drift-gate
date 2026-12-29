<p align="center">
  <img src="docs/banner.svg" alt="UPI Contract Drift Gate Banner" width="100%" />
</p>

# upi-contract-drift-gate

Deterministic REST API contract drift gate and traffic-weighted mobile client blast-radius analyzer for UPI payment releases in zero-dependency Python.

[![CI](https://github.com/NavyasriAmand/upi-contract-drift-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/upi-contract-drift-gate/actions/workflows/ci.yml)
[![Python 3.11-3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-6FAEBA)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-BFD8DB)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/docs-GitHub%20Pages-E8F7FA)](https://navyasriamand.github.io/upi-contract-drift-gate/)

## The Structural Impossibility

In high-volume payment platforms spanning Android, iOS, and backend UPI services, Postman and Swagger smoke tests almost always pass with HTTP 200 because they test the latest backend against the latest test collection. Older mobile app builds still running in production cannot upgrade instantaneously: adding a required request field, changing `amount_paise` from integer to string, dropping `Idempotency-Key` on payment mutations, removing a response field, or expanding a strict response enum breaks live payment flows even when staging smoke suites are 100% green.

`upi-contract-drift-gate` compares baseline and candidate REST API contracts deterministically, classifies every drift item (`BREAKING`, `WARN`, `SAFE`), and weights breaking endpoints against active mobile and NPCI webhook traffic cohorts to quantify exact production blast radius before deployment.

## The Uncomfortable Numbers

Every figure below is machine-checked against `docs/metrics.json` on every CI run via `tools/check_numbers.py`:

| Metric | Verified Value | Source Receipt |
| :--- | :---: | :--- |
| Property-named test suite | **12 tests** (0 failures) | `tools/run_tests.py` |
| Executable line coverage | **100.00%** (133/133 statements) | `coverage.json` |
| Core UPI endpoints audited | **6 endpoints** | `exp1_smoke_vs_contract_gate.json` |
| Naive HTTP 200 smoke vs backward-compatible endpoints | **100.0%** vs **66.7%** | `exp1_smoke_vs_contract_gate.json` |
| Unversioned RC drift findings | **5 breaking**, **1 warning** | `exp1_smoke_vs_contract_gate.json` |
| Active UPI traffic exposed (unversioned RC) | **82.0%** across **3 cohorts** | `exp2_expand_contract_blast_radius.json` |
| Active UPI traffic exposed (expand-and-contract) | **0.0%** (2 additive changes) | `exp2_expand_contract_blast_radius.json` |
| 12-release train escape rate (12 release train) | **4 breaking** (33.3%) ungated vs **0 escapes** (0.0%) gated | `exp3_release_train_escape_rate.json` |

## Quickstart

```bash
# Run full offline verification (hygiene, AST lint, 12 tests + coverage, README receipts)
make verify

# Windows verification
verify.bat

# Evaluate drifted UPI candidate (exits 2 on breaking drift; add --allow-faults for exit 0)
PYTHONPATH=src python3 -m upi_contract_drift_gate.cli --allow-faults

# Emit JSON blast-radius report and persist audit tables + SQL views to SQLite
PYTHONPATH=src python3 -m upi_contract_drift_gate.cli --json --allow-faults --sqlite reports/upi.db

# Evaluate safe expand-and-contract candidate (exits 0 with zero breaking drift)
PYTHONPATH=src python3 -m upi_contract_drift_gate.cli --candidate safe --json
```

## Claim 1: 100.0% HTTP 200 Smoke Passes Hide 5 Breaking Contract Faults

Across the **6 endpoints** in the v2.4.0 UPI payment contract (`collect`, `intent/init`, `txn/status`, `mandate/execute`, `refund`, `callback/npci`), a naive HTTP 200 smoke suite reports **100.0%** pass rate. Structural contract gating shows only **66.7%** of endpoints remain backward compatible, catching **5 breaking** schema faults and **1 warning**:

| Drift Finding Code | Count |
| :--- | :---: |
| `FIELD_TYPE_CHANGED` | 1 |
| `IDEMPOTENCY_HEADER_DROPPED` | 1 |
| `REQUIRED_REQUEST_FIELD_ADDED` | 1 |
| `RESPONSE_ENUM_ADDED` | 1 |
| `RESPONSE_FIELD_REMOVED` | 1 |
| `TIMEOUT_BUDGET_BELOW_FLOOR` | 1 |

## Claim 2: Unversioned Schema Drift Exposes 82.0% of Live UPI Traffic

Mapping breaking endpoints against the 5 active client cohorts proves that shipping `v2.5.0-rc1` unversioned exposes **82.0%** of live UPI payment traffic across **3 cohorts** (Android v4.18, Android v4.19, and iOS v3.11). Switching to an additive expand-and-contract migration (`v2.5.0-safe`, adding optional `device_fingerprint` and additive `amount_display`) drops exposed traffic to **0.0%** across **2 additive** changes:

| Client Cohort | Platform | Traffic Share | Breaking Endpoints Hit | Status |
| :--- | :--- | :---: | :--- | :---: |
| `android-v4.18` | Android | 34.5% | POST /v2/upi/collect, POST /v2/upi/intent/init | **AT RISK** |
| `android-v4.19` | Android | 28.0% | POST /v2/upi/collect, POST /v2/upi/intent/init | **AT RISK** |
| `ios-v3.11` | iOS | 19.5% | POST /v2/upi/intent/init | **AT RISK** |
| `ios-v3.12` | iOS | 11.0% | None | **Safe** |
| `partner-npci-v2` | Backend Webhook | 7.0% | None | **Safe** |

## Claim 3: Contract Gating Cuts 12-Release Escape Rate from 33.3% to 0.0%

Evaluating a deterministic **12 release** train (`rel-2026-01` through `rel-2026-12`) shows that without an automated contract gate, **4 breaking** releases escape into production (**33.3%** escape rate), each exposing **82.0%** of active traffic. Enabling the CI drift gate blocks every breaking candidate before staging promotion (**0 escapes**, **0.0%** escape rate):

| Release | Breaking Count | Traffic at Risk | Gate Outcome |
| :--- | :---: | :---: | :--- |
| `rel-2026-01` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-02` | 5 | 82.0% | BLOCKED (exit 2) |
| `rel-2026-03` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-04` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-05` | 5 | 82.0% | BLOCKED (exit 2) |
| `rel-2026-06` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-07` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-08` | 5 | 82.0% | BLOCKED (exit 2) |
| `rel-2026-09` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-10` | 0 | 0.0% | PASS (exit 0) |
| `rel-2026-11` | 5 | 82.0% | BLOCKED (exit 2) |
| `rel-2026-12` | 0 | 0.0% | PASS (exit 0) |

## The Bug the Measurement Found

During contract policy design, relaxing `strict_response_enum_expansion` initially hid why older mobile builds still crashed on newly introduced NPCI retry states (`DEFERRED_RETRY`). Explicit testing of both strict (`5` breaking, `1` warning) and non-strict (`4` breaking, `2` warnings) policies confirmed that strict response enum enforcement must remain the default for mobile payment clients unless all active cohorts provably implement unknown-enum fallback deserialization.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="UPI Contract Drift Gate Architecture" width="100%" />
</p>

1. **Contract Snapshot Models (`models.py`, `fixtures.py`)**: Typed OpenAPI-style endpoint, request/response field, enum, idempotency, and timeout SLA definitions.
2. **Drift Classifier (`differ.py`)**: Deterministic field-by-field diffing distinguishing `BREAKING`, `WARN`, and `SAFE` additive changes.
3. **Blast-Radius Engine (`compatibility.py`)**: Intersects breaking endpoints with live Android, iOS, and partner webhook cohorts to compute exact traffic exposure.
4. **CI Gate & SQLite Ledger (`cli.py`, `storage.py`, `sql/`)**: Returns exit code `2` on breaking drift and persists normalized runs and SQL views (`v_breaking_by_endpoint`, `v_drift_code_totals`).

## Evidence & Interactive Explorer

<p align="center">
  <img src="docs/evidence/upi_drift_overview.png" alt="UPI Contract Drift and Blast-Radius Evidence" width="100%" />
</p>

Explore the live editorial dashboard at [GitHub Pages](https://navyasriamand.github.io/upi-contract-drift-gate/) (dual-published at `/` and `docs/`).

## What This Cannot Measure

- **Semantic business-logic regressions**: Returning a syntactically valid `COMPLETED` status when an NPCI settlement failed requires end-to-end ledger reconciliation, not schema diffing.
- **Runtime payload latency or bank switch downtime**: Timeout budget checks verify declared SLA configuration (`min_timeout_budget_ms`), not live p99 network latency.
- **Undocumented client quirks**: Clients that rely on JSON key ordering or undocumented header casing must be validated via contract replay tests.

## Layout, Exit Codes, and Reproduction

```text
upi-contract-drift-gate/
├── src/upi_contract_drift_gate/  # config, models, differ, compatibility, fixtures, storage, cli
├── tests/                        # 12 property-named unit & blast-radius tests
├── experiments/                  # 3 deterministic release-train experiments
├── sql/                          # schema.sql + views.sql for SQLite audit exports
├── tools/                        # hygiene, AST lint, coverage runner, receipt verifier, pages
├── docs/                         # ADRs, metrics.json, SVG diagrams, evidence PNG, Pages
├── Makefile / verify.bat         # cross-platform offline verification entrypoints
└── .github/workflows/ci.yml      # Python 3.11-3.13 CI matrix with coverage summary
```

| CLI Exit Code | Meaning |
| :---: | :--- |
| `0` | Candidate contract is backward compatible (zero `BREAKING` findings) or `--allow-faults` supplied. |
| `2` | One or more `BREAKING` contract changes detected against production baseline. |

## Tech Stack & Architecture Decisions

| Layer | Choice | Rationale |
| :--- | :--- | :--- |
| Runtime | Python 3.11-3.13 stdlib | Zero third-party dependencies; runs identically in Jenkins, GitHub Actions, and local laptops. |
| Persistence | SQLite + SQL views | Auditable release-by-release drift history for engineering and TPM reviews. |
| Verification | AST lint + `trace` coverage + `check_numbers.py` | Machine-enforces 100% receipt fidelity in CI. |

- [ADR-001: Strict Response Enum Expansion and Idempotency Header Gating](docs/adr/ADR-001-strict-response-enum-and-idempotency-gating.md)
- [ADR-002: Traffic-Weighted Mobile Client Blast Radius](docs/adr/ADR-002-traffic-weighted-mobile-client-blast-radius.md)
- [ADR-003: Expand-and-Contract Migration Boundaries](docs/adr/ADR-003-expand-and-contract-migration-boundaries.md)
- [CHANGELOG.md](CHANGELOG.md)

## The Pivot & Future Work

Natural extensions for production adoption: OpenAPI 3.1 YAML/JSON and Postman Collection v2.1 parsers feeding `ApiContract`, automated cohort weight sync from Grafana/Kibana mobile version telemetry, and GitHub PR annotations linking each breaking field directly to affected mobile app versions.

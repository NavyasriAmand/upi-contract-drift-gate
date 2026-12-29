"""Verify that every metric in docs/metrics.json appears verbatim in README.md."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    metrics = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    readme = (repo / "README.md").read_text(encoding="utf-8")

    expected: dict[str, list[str]] = {
        "tests_total": [f"{metrics['tests_total']} tests"],
        "coverage_line_pct": [f"{metrics['coverage_line_pct']:.2f}%"],
        "covered_statements": [f"{metrics['covered_statements']}/{metrics['total_statements']}"],
        "total_statements": [f"{metrics['covered_statements']}/{metrics['total_statements']}"],
        "endpoints_checked": [f"{metrics['endpoints_checked']} endpoints"],
        "naive_http_200_pass_pct": [f"{metrics['naive_http_200_pass_pct']}%"],
        "backward_compatible_endpoints_pct": [f"{metrics['backward_compatible_endpoints_pct']}%"],
        "breaking_changes_count": [f"{metrics['breaking_changes_count']} breaking"],
        "warning_changes_count": [f"{metrics['warning_changes_count']} warning"],
        "traffic_at_risk_pct": [f"{metrics['traffic_at_risk_pct']}%"],
        "impacted_cohorts_count": [f"{metrics['impacted_cohorts_count']} cohorts"],
        "expand_contract_traffic_at_risk_pct": [
            f"{metrics['expand_contract_traffic_at_risk_pct']}%"
        ],
        "expand_contract_safe_changes": [
            f"{metrics['expand_contract_safe_changes']} additive"
        ],
        "releases_evaluated": [f"{metrics['releases_evaluated']} release"],
        "ungated_breaking_escapes": [f"{metrics['ungated_breaking_escapes']} breaking"],
        "gated_breaking_escapes": [f"{metrics['gated_breaking_escapes']} escapes"],
        "ungated_escape_rate_pct": [f"{metrics['ungated_escape_rate_pct']}%"],
        "gated_escape_rate_pct": [f"{metrics['gated_escape_rate_pct']}%"],
    }

    errors: list[str] = []
    for key, pats in expected.items():
        if not any(pat in readme for pat in pats):
            errors.append(f"Metric '{key}'={metrics[key]} not matched in README.md ({pats})")

    required_docs = [
        "README.md",
        "CHANGELOG.md",
        "docs/adr/ADR-001-strict-response-enum-and-idempotency-gating.md",
        "docs/adr/ADR-002-traffic-weighted-mobile-client-blast-radius.md",
        "docs/adr/ADR-003-expand-and-contract-migration-boundaries.md",
    ]
    for doc in required_docs:
        if not (repo / doc).exists():
            errors.append(f"Missing required document: {doc}")

    if errors:
        print("README number verification FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(
        f"README receipts verified: all {len(expected)} metrics matched "
        f"and {len(required_docs)} documents exist."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

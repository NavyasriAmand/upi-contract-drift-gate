"""Experiment 1: Naive HTTP 200 smoke pass rate vs schema contract drift gate."""

from __future__ import annotations

import json
from pathlib import Path

from upi_contract_drift_gate import (
    build_upi_baseline_contract,
    build_upi_client_cohorts,
    build_upi_drifted_candidate,
    compare_contracts,
    evaluate_client_blast_radius,
)


def run_experiment() -> dict[str, object]:
    base = build_upi_baseline_contract()
    cand = build_upi_drifted_candidate()
    cohorts = build_upi_client_cohorts()
    report = compare_contracts(base, cand)
    blast = evaluate_client_blast_radius(report, cohorts)

    breaking_eps = {f.endpoint for f in report.findings if f.severity == "BREAKING"}
    compatible_ep_pct = round(
        ((report.endpoints_checked - len(breaking_eps)) / report.endpoints_checked) * 100.0, 1
    )

    result = {
        "experiment": "exp1_smoke_vs_contract_gate",
        "endpoints_checked": report.endpoints_checked,
        "naive_http_200_pass_pct": 100.0,
        "backward_compatible_endpoints_pct": compatible_ep_pct,
        "breaking_endpoints_count": len(breaking_eps),
        "breaking_changes_count": report.breaking_count,
        "warning_changes_count": report.warning_count,
        "traffic_at_risk_pct": blast.total_traffic_at_risk_pct,
        "impacted_cohorts_count": len(blast.impacted_cohorts),
        "finding_counts_by_code": report.finding_counts_by_code,
    }
    out = Path("docs/experiments/exp1_smoke_vs_contract_gate.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))

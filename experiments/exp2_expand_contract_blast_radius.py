"""Experiment 2: Mobile client blast radius before vs after expand-and-contract migration."""

from __future__ import annotations

import json
from pathlib import Path

from upi_contract_drift_gate import (
    build_expand_contract_candidate,
    build_upi_baseline_contract,
    build_upi_client_cohorts,
    build_upi_drifted_candidate,
    compare_contracts,
    evaluate_client_blast_radius,
)


def run_experiment() -> dict[str, object]:
    base = build_upi_baseline_contract()
    cohorts = build_upi_client_cohorts()

    rep_drifted = compare_contracts(base, build_upi_drifted_candidate())
    blast_drifted = evaluate_client_blast_radius(rep_drifted, cohorts)

    rep_safe = compare_contracts(base, build_expand_contract_candidate())
    blast_safe = evaluate_client_blast_radius(rep_safe, cohorts)

    result = {
        "experiment": "exp2_expand_contract_blast_radius",
        "unversioned_traffic_at_risk_pct": blast_drifted.total_traffic_at_risk_pct,
        "unversioned_impacted_cohorts": len(blast_drifted.impacted_cohorts),
        "expand_contract_traffic_at_risk_pct": blast_safe.total_traffic_at_risk_pct,
        "expand_contract_safe_changes": rep_safe.safe_change_count,
        "traffic_risk_reduction_pct": round(
            blast_drifted.total_traffic_at_risk_pct - blast_safe.total_traffic_at_risk_pct, 1
        ),
        "cohort_breakdown_unversioned": list(blast_drifted.cohort_breakdown),
    }
    out = Path("docs/experiments/exp2_expand_contract_blast_radius.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))

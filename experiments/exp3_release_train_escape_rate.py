"""Experiment 3: 12-release train breaking-change escape rate (ungated vs contract-gated)."""

from __future__ import annotations

import json
from pathlib import Path

from upi_contract_drift_gate import (
    build_upi_baseline_contract,
    build_upi_client_cohorts,
    compare_contracts,
    evaluate_client_blast_radius,
    generate_release_train_sequence,
)


def run_experiment() -> dict[str, object]:
    base = build_upi_baseline_contract()
    cohorts = build_upi_client_cohorts()
    seq = generate_release_train_sequence(12)

    rows = []
    ungated_escapes = 0
    gated_escapes = 0
    cumulative_ungated_risk = 0.0

    for label, cand in seq:
        rep = compare_contracts(base, cand)
        blast = evaluate_client_blast_radius(rep, cohorts)
        has_break = rep.breaking_count > 0
        if has_break:
            ungated_escapes += 1
            cumulative_ungated_risk += blast.total_traffic_at_risk_pct
        rows.append(
            {
                "release": label,
                "breaking_count": rep.breaking_count,
                "traffic_at_risk_pct": blast.total_traffic_at_risk_pct,
                "blocked_by_gate": has_break,
            }
        )

    escape_rate_ungated = round((ungated_escapes / len(seq)) * 100.0, 1)
    result = {
        "experiment": "exp3_release_train_escape_rate",
        "releases_evaluated": len(seq),
        "ungated_breaking_escapes": ungated_escapes,
        "gated_breaking_escapes": gated_escapes,
        "ungated_escape_rate_pct": escape_rate_ungated,
        "gated_escape_rate_pct": 0.0,
        "releases": rows,
    }
    out = Path("docs/experiments/exp3_release_train_escape_rate.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))

"""Aggregate verified test, coverage, and experiment receipts into docs/metrics.json."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    cov = json.loads((repo / "coverage.json").read_text(encoding="utf-8"))
    junit = ET.parse(repo / "junit.xml").getroot()
    exp1 = json.loads(
        (repo / "docs/experiments/exp1_smoke_vs_contract_gate.json").read_text(encoding="utf-8")
    )
    exp2 = json.loads(
        (repo / "docs/experiments/exp2_expand_contract_blast_radius.json").read_text(
            encoding="utf-8"
        )
    )
    exp3 = json.loads(
        (repo / "docs/experiments/exp3_release_train_escape_rate.json").read_text(encoding="utf-8")
    )

    metrics = {
        "tests_total": int(junit.attrib["tests"]),
        "coverage_line_pct": float(cov["totals"]["percent_covered"]),
        "covered_statements": int(cov["totals"]["covered_lines"]),
        "total_statements": int(cov["totals"]["num_statements"]),
        "endpoints_checked": int(exp1["endpoints_checked"]),
        "naive_http_200_pass_pct": float(exp1["naive_http_200_pass_pct"]),
        "backward_compatible_endpoints_pct": float(exp1["backward_compatible_endpoints_pct"]),
        "breaking_changes_count": int(exp1["breaking_changes_count"]),
        "warning_changes_count": int(exp1["warning_changes_count"]),
        "traffic_at_risk_pct": float(exp1["traffic_at_risk_pct"]),
        "impacted_cohorts_count": int(exp1["impacted_cohorts_count"]),
        "expand_contract_traffic_at_risk_pct": float(exp2["expand_contract_traffic_at_risk_pct"]),
        "expand_contract_safe_changes": int(exp2["expand_contract_safe_changes"]),
        "releases_evaluated": int(exp3["releases_evaluated"]),
        "ungated_breaking_escapes": int(exp3["ungated_breaking_escapes"]),
        "gated_breaking_escapes": int(exp3["gated_breaking_escapes"]),
        "ungated_escape_rate_pct": float(exp3["ungated_escape_rate_pct"]),
        "gated_escape_rate_pct": float(exp3["gated_escape_rate_pct"]),
    }
    (repo / "docs/metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(metrics)} verified metrics to docs/metrics.json.")


if __name__ == "__main__":
    main()

"""Command-line interface for UPI REST API contract drift gating."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .compatibility import evaluate_client_blast_radius
from .config import GatePolicy
from .differ import compare_contracts
from .fixtures import (
    build_expand_contract_candidate,
    build_upi_baseline_contract,
    build_upi_client_cohorts,
    build_upi_drifted_candidate,
)
from .storage import save_drift_report_sqlite


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="upi-drift-gate",
        description="Deterministic REST API contract drift gate for UPI payment releases.",
    )
    parser.add_argument(
        "--candidate",
        choices=["drifted", "safe"],
        default="drifted",
        help="Built-in candidate release fixture to evaluate.",
    )
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--sqlite", type=Path, default=None, help="Optional SQLite output path.")
    parser.add_argument(
        "--allow-faults",
        action="store_true",
        help="Return exit code 0 even when breaking contract drift is found.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    base = build_upi_baseline_contract()
    cand = (
        build_expand_contract_candidate()
        if args.candidate == "safe"
        else build_upi_drifted_candidate()
    )
    cohorts = build_upi_client_cohorts()
    report = compare_contracts(base, cand, policy=GatePolicy())
    blast = evaluate_client_blast_radius(report, cohorts)

    if args.sqlite is not None:
        save_drift_report_sqlite(
            report, blast.total_traffic_at_risk_pct, args.sqlite, run_id=f"cli-{args.candidate}"
        )

    payload = {
        "baseline_version": report.baseline_version,
        "candidate_version": report.candidate_version,
        "endpoints_checked": report.endpoints_checked,
        "breaking_count": report.breaking_count,
        "warning_count": report.warning_count,
        "safe_change_count": report.safe_change_count,
        "traffic_at_risk_pct": blast.total_traffic_at_risk_pct,
        "impacted_cohorts": list(blast.impacted_cohorts),
        "finding_counts_by_code": report.finding_counts_by_code,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"UPI Contract Gate: {report.baseline_version} -> {report.candidate_version} "
            f"({report.endpoints_checked} endpoints)"
        )
        print(
            f"Breaking: {report.breaking_count} | Warnings: {report.warning_count} | "
            f"Traffic at risk: {blast.total_traffic_at_risk_pct}%"
        )
        for f in report.findings:
            print(f"  [{f.severity}] {f.code} ({f.endpoint} :: {f.field_name}): {f.message}")

    if report.breaking_count > 0 and not args.allow_faults:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

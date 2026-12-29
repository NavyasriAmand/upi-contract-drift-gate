"""Tests for mobile client blast-radius model, SQLite storage, and CLI exit codes."""

from __future__ import annotations

import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from upi_contract_drift_gate import (
    build_expand_contract_candidate,
    build_upi_baseline_contract,
    build_upi_client_cohorts,
    build_upi_drifted_candidate,
    compare_contracts,
    evaluate_client_blast_radius,
    generate_release_train_sequence,
)
from upi_contract_drift_gate.cli import main as cli_main
from upi_contract_drift_gate.storage import save_drift_report_sqlite


class TestCompatibilityStorageAndCli(unittest.TestCase):
    def test_drifted_candidate_exposes_82_pct_of_active_upi_traffic(self) -> None:
        rep = compare_contracts(build_upi_baseline_contract(), build_upi_drifted_candidate())
        blast = evaluate_client_blast_radius(rep, build_upi_client_cohorts())
        self.assertEqual(blast.total_traffic_at_risk_pct, 82.0)
        self.assertEqual(len(blast.impacted_cohorts), 3)

    def test_safe_expand_candidate_exposes_zero_traffic(self) -> None:
        rep = compare_contracts(build_upi_baseline_contract(), build_expand_contract_candidate())
        blast = evaluate_client_blast_radius(rep, build_upi_client_cohorts())
        self.assertEqual(blast.total_traffic_at_risk_pct, 0.0)
        self.assertEqual(len(blast.impacted_cohorts), 0)

    def test_empty_cohorts_raises_value_error(self) -> None:
        rep = compare_contracts(build_upi_baseline_contract(), build_expand_contract_candidate())
        with self.assertRaises(ValueError):
            evaluate_client_blast_radius(rep, [])

    def test_sqlite_persistence_writes_runs_findings_and_views(self) -> None:
        rep = compare_contracts(build_upi_baseline_contract(), build_upi_drifted_candidate())
        blast = evaluate_client_blast_radius(rep, build_upi_client_cohorts())
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "upi.db"
            save_drift_report_sqlite(rep, blast.total_traffic_at_risk_pct, db, "run-1")
            with sqlite3.connect(db) as conn:
                row = conn.execute(
                    "SELECT breaking_count, traffic_at_risk_pct "
                    "FROM drift_runs WHERE run_id='run-1'"
                ).fetchone()
                v_rows = conn.execute(
                    "SELECT endpoint, breaking_changes FROM v_breaking_by_endpoint"
                ).fetchall()
                c_rows = conn.execute(
                    "SELECT code, occurrences FROM v_drift_code_totals"
                ).fetchall()
            self.assertEqual(row, (5, 82.0))
            self.assertEqual(len(v_rows), 2)
            self.assertGreater(len(c_rows), 0)

    def test_cli_returns_2_on_drifted_and_0_on_allow_faults_or_safe(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(["--candidate", "drifted"])
        self.assertEqual(code, 2)
        self.assertIn("Traffic at risk: 82.0%", buf.getvalue())

        buf_json = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "cli.db"
            with redirect_stdout(buf_json):
                code_allow = cli_main(
                    ["--candidate", "drifted", "--json", "--allow-faults", "--sqlite", str(db)]
                )
            self.assertEqual(code_allow, 0)
            data = json.loads(buf_json.getvalue())
            self.assertEqual(data["traffic_at_risk_pct"], 82.0)
            self.assertTrue(db.exists())

        buf_safe = io.StringIO()
        with redirect_stdout(buf_safe):
            code_safe = cli_main(["--candidate", "safe", "--json"])
        self.assertEqual(code_safe, 0)
        self.assertEqual(json.loads(buf_safe.getvalue())["breaking_count"], 0)

    def test_release_train_sequence_has_12_releases_with_4_drifted(self) -> None:
        base = build_upi_baseline_contract()
        seq = generate_release_train_sequence(12)
        self.assertEqual(len(seq), 12)
        drifted_count = sum(
            1 for _, cand in seq if compare_contracts(base, cand).breaking_count > 0
        )
        self.assertEqual(drifted_count, 4)


if __name__ == "__main__":
    unittest.main()

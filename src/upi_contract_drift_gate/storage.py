"""SQLite persistence for UPI contract drift gate runs."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .models import DriftReport


def save_drift_report_sqlite(
    report: DriftReport,
    traffic_at_risk_pct: float,
    db_path: Path,
    run_id: str,
) -> None:
    """Persist a DriftReport into SQLite using sql/schema.sql and sql/views.sql."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    repo_root = Path(__file__).resolve().parents[2]
    schema_sql = (repo_root / "sql" / "schema.sql").read_text(encoding="utf-8")
    views_sql = (repo_root / "sql" / "views.sql").read_text(encoding="utf-8")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.executescript(views_sql)
        conn.execute("DELETE FROM drift_findings WHERE run_id = ?", (run_id,))
        conn.execute("DELETE FROM drift_runs WHERE run_id = ?", (run_id,))
        conn.execute(
            """
            INSERT INTO drift_runs (
                run_id, release_label, endpoints_checked, breaking_count,
                warning_count, traffic_at_risk_pct, created_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                report.candidate_version,
                report.endpoints_checked,
                report.breaking_count,
                report.warning_count,
                traffic_at_risk_pct,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.executemany(
            """
            INSERT INTO drift_findings (
                run_id, code, severity, endpoint, field_name, message
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (run_id, f.code, f.severity, f.endpoint, f.field_name, f.message)
                for f in report.findings
            ],
        )
        conn.commit()

CREATE TABLE IF NOT EXISTS drift_runs (
    run_id TEXT PRIMARY KEY,
    release_label TEXT NOT NULL,
    endpoints_checked INTEGER NOT NULL,
    breaking_count INTEGER NOT NULL,
    warning_count INTEGER NOT NULL,
    traffic_at_risk_pct REAL NOT NULL,
    created_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS drift_findings (
    finding_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    code TEXT NOT NULL,
    severity TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    field_name TEXT NOT NULL,
    message TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES drift_runs(run_id)
);

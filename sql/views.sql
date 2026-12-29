CREATE VIEW IF NOT EXISTS v_breaking_by_endpoint AS
SELECT
    run_id,
    endpoint,
    COUNT(*) AS breaking_changes
FROM drift_findings
WHERE severity = 'BREAKING'
GROUP BY run_id, endpoint;

CREATE VIEW IF NOT EXISTS v_drift_code_totals AS
SELECT
    run_id,
    code,
    severity,
    COUNT(*) AS occurrences
FROM drift_findings
GROUP BY run_id, code, severity;

"""Property-named unit tests for UPI REST API contract drift detection."""

from __future__ import annotations

import unittest

from upi_contract_drift_gate import (
    ApiContract,
    EndpointSpec,
    FieldSpec,
    GatePolicy,
    build_expand_contract_candidate,
    build_upi_baseline_contract,
    build_upi_drifted_candidate,
    compare_contracts,
)


class TestContractDiffer(unittest.TestCase):
    def test_drifted_candidate_catches_all_breaking_changes_and_timeout_warn(self) -> None:
        base = build_upi_baseline_contract()
        cand = build_upi_drifted_candidate()
        report = compare_contracts(base, cand)
        self.assertEqual(report.endpoints_checked, 6)
        self.assertEqual(report.breaking_count, 5)
        self.assertEqual(report.warning_count, 1)
        self.assertIn("REQUIRED_REQUEST_FIELD_ADDED", report.finding_counts_by_code)
        self.assertIn("FIELD_TYPE_CHANGED", report.finding_counts_by_code)
        self.assertIn("IDEMPOTENCY_HEADER_DROPPED", report.finding_counts_by_code)
        self.assertIn("RESPONSE_FIELD_REMOVED", report.finding_counts_by_code)
        self.assertIn("RESPONSE_ENUM_ADDED", report.finding_counts_by_code)
        self.assertIn("TIMEOUT_BUDGET_BELOW_FLOOR", report.finding_counts_by_code)

    def test_expand_and_contract_candidate_has_zero_breaking_changes(self) -> None:
        base = build_upi_baseline_contract()
        cand = build_expand_contract_candidate()
        report = compare_contracts(base, cand)
        self.assertEqual(report.breaking_count, 0)
        self.assertEqual(report.warning_count, 0)
        self.assertEqual(report.safe_change_count, 2)

    def test_empty_baseline_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compare_contracts(ApiContract("v1", {}), ApiContract("v2", {}))

    def test_endpoint_removed_and_added_and_optional_tightened(self) -> None:
        ep1 = EndpointSpec(
            "POST /a",
            "POST",
            "/a",
            True,
            True,
            2000,
            request_fields={
                "x": FieldSpec("x", "string", False, ("A", "B")),
            },
            response_fields={
                "r": FieldSpec("r", "integer", True, ("OK", "ERR")),
            },
        )
        ep2 = EndpointSpec(
            "POST /a",
            "POST",
            "/a",
            True,
            True,
            2000,
            request_fields={
                "x": FieldSpec("x", "string", True, ("A",)),
            },
            response_fields={
                "r": FieldSpec("r", "string", True, ("OK",)),
            },
        )
        ep_rem = EndpointSpec("GET /old", "GET", "/old", False, False, 2000)
        ep_add = EndpointSpec("GET /new", "GET", "/new", False, False, 2000)
        base = ApiContract("v1", {"POST /a": ep1, "GET /old": ep_rem})
        cand = ApiContract("v2", {"POST /a": ep2, "GET /new": ep_add})
        rep = compare_contracts(base, cand)
        self.assertIn("ENDPOINT_REMOVED", rep.finding_counts_by_code)
        self.assertIn("ENDPOINT_ADDED", rep.finding_counts_by_code)
        self.assertIn("OPTIONAL_MADE_REQUIRED", rep.finding_counts_by_code)
        self.assertIn("ENUM_VALUE_REMOVED", rep.finding_counts_by_code)
        self.assertIn("FIELD_TYPE_CHANGED", rep.finding_counts_by_code)

    def test_non_strict_response_enum_policy_downgrades_enum_expansion_to_warn(self) -> None:
        base = build_upi_baseline_contract()
        cand = build_upi_drifted_candidate()
        relaxed = compare_contracts(base, cand, GatePolicy(strict_response_enum_expansion=False))
        self.assertEqual(relaxed.breaking_count, 4)
        self.assertEqual(relaxed.warning_count, 2)

    def test_gate_policy_rejects_invalid_bounds(self) -> None:
        with self.assertRaises(ValueError):
            GatePolicy(min_timeout_budget_ms=50)
        with self.assertRaises(ValueError):
            GatePolicy(max_allowed_traffic_at_risk_pct=-1.0)
        with self.assertRaises(ValueError):
            GatePolicy(max_allowed_traffic_at_risk_pct=101.0)


if __name__ == "__main__":
    unittest.main()

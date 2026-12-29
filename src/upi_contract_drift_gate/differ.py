"""Deterministic baseline-vs-candidate REST API contract differ."""

from __future__ import annotations

from collections import Counter

from .config import GatePolicy
from .models import ApiContract, DriftFinding, DriftReport, EndpointSpec


def _compare_request_fields(
    endpoint_key: str,
    base: EndpointSpec,
    cand: EndpointSpec,
    findings: list[DriftFinding],
) -> None:
    for fname, cfield in sorted(cand.request_fields.items()):
        if fname not in base.request_fields:
            if cfield.required:
                findings.append(
                    DriftFinding(
                        code="REQUIRED_REQUEST_FIELD_ADDED",
                        severity="BREAKING",
                        endpoint=endpoint_key,
                        field_name=fname,
                        message=(
                            f"New required request field '{fname}' breaks older mobile clients."
                        ),
                    )
                )
            else:
                findings.append(
                    DriftFinding(
                        code="OPTIONAL_REQUEST_FIELD_ADDED",
                        severity="SAFE",
                        endpoint=endpoint_key,
                        field_name=fname,
                        message=f"Added optional request field '{fname}'.",
                    )
                )
            continue

        bfield = base.request_fields[fname]
        if cfield.field_type != bfield.field_type:
            findings.append(
                DriftFinding(
                    code="FIELD_TYPE_CHANGED",
                    severity="BREAKING",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=(
                        f"Request field '{fname}' type changed from "
                        f"{bfield.field_type} to {cfield.field_type}."
                    ),
                )
            )
        if not bfield.required and cfield.required:
            findings.append(
                DriftFinding(
                    code="OPTIONAL_MADE_REQUIRED",
                    severity="BREAKING",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=f"Request field '{fname}' tightened from optional to required.",
                )
            )
        removed_enums = set(bfield.enum_values) - set(cfield.enum_values)
        if removed_enums:
            findings.append(
                DriftFinding(
                    code="ENUM_VALUE_REMOVED",
                    severity="BREAKING",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=(
                        f"Request enum values removed on '{fname}': "
                        f"{', '.join(sorted(removed_enums))}."
                    ),
                )
            )


def _compare_response_fields(
    endpoint_key: str,
    base: EndpointSpec,
    cand: EndpointSpec,
    policy: GatePolicy,
    findings: list[DriftFinding],
) -> None:
    for fname, bfield in sorted(base.response_fields.items()):
        if fname not in cand.response_fields:
            findings.append(
                DriftFinding(
                    code="RESPONSE_FIELD_REMOVED",
                    severity="BREAKING",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=f"Response field '{fname}' removed; mobile parsers may crash.",
                )
            )
            continue

        cfield = cand.response_fields[fname]
        if cfield.field_type != bfield.field_type:
            findings.append(
                DriftFinding(
                    code="FIELD_TYPE_CHANGED",
                    severity="BREAKING",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=(
                        f"Response field '{fname}' type changed from "
                        f"{bfield.field_type} to {cfield.field_type}."
                    ),
                )
            )
        removed_enums = set(bfield.enum_values) - set(cfield.enum_values)
        if removed_enums:
            findings.append(
                DriftFinding(
                    code="ENUM_VALUE_REMOVED",
                    severity="BREAKING",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=(
                        f"Response enum values removed on '{fname}': "
                        f"{', '.join(sorted(removed_enums))}."
                    ),
                )
            )
        added_enums = set(cfield.enum_values) - set(bfield.enum_values)
        if added_enums and bfield.enum_values:
            sev = "BREAKING" if policy.strict_response_enum_expansion else "WARN"
            findings.append(
                DriftFinding(
                    code="RESPONSE_ENUM_ADDED",
                    severity=sev,
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=(
                        f"Response enum expanded on '{fname}' with "
                        f"{', '.join(sorted(added_enums))}."
                    ),
                )
            )

    for fname in sorted(cand.response_fields):
        if fname not in base.response_fields:
            findings.append(
                DriftFinding(
                    code="RESPONSE_FIELD_ADDED",
                    severity="SAFE",
                    endpoint=endpoint_key,
                    field_name=fname,
                    message=f"Added additive response field '{fname}'.",
                )
            )


def compare_contracts(
    baseline: ApiContract,
    candidate: ApiContract,
    policy: GatePolicy | None = None,
) -> DriftReport:
    """Compare baseline and candidate API contracts and classify every drift item."""
    if not baseline.endpoints:
        raise ValueError("baseline contract must contain at least one endpoint")
    active_policy = policy or GatePolicy()
    findings: list[DriftFinding] = []

    for key, base_ep in sorted(baseline.endpoints.items()):
        if key not in candidate.endpoints:
            findings.append(
                DriftFinding(
                    code="ENDPOINT_REMOVED",
                    severity="BREAKING",
                    endpoint=key,
                    field_name="*",
                    message=f"Endpoint '{key}' was removed in candidate {candidate.version}.",
                )
            )
            continue

        cand_ep = candidate.endpoints[key]
        if (
            active_policy.require_idempotency_on_mutations
            and base_ep.is_mutation
            and base_ep.requires_idempotency_key
            and not cand_ep.requires_idempotency_key
        ):
            findings.append(
                DriftFinding(
                    code="IDEMPOTENCY_HEADER_DROPPED",
                    severity="BREAKING",
                    endpoint=key,
                    field_name="Idempotency-Key",
                    message=(
                        f"Mutation endpoint '{key}' dropped required Idempotency-Key header."
                    ),
                )
            )

        if cand_ep.timeout_budget_ms < active_policy.min_timeout_budget_ms:
            findings.append(
                DriftFinding(
                    code="TIMEOUT_BUDGET_BELOW_FLOOR",
                    severity="WARN",
                    endpoint=key,
                    field_name="timeout_budget_ms",
                    message=(
                        f"Endpoint '{key}' timeout {cand_ep.timeout_budget_ms}ms is below "
                        f"floor {active_policy.min_timeout_budget_ms}ms."
                    ),
                )
            )

        _compare_request_fields(key, base_ep, cand_ep, findings)
        _compare_response_fields(key, base_ep, cand_ep, active_policy, findings)

    for key in sorted(candidate.endpoints):
        if key not in baseline.endpoints:
            findings.append(
                DriftFinding(
                    code="ENDPOINT_ADDED",
                    severity="SAFE",
                    endpoint=key,
                    field_name="*",
                    message=f"Added new endpoint '{key}'.",
                )
            )

    breaking = sum(1 for f in findings if f.severity == "BREAKING")
    warnings = sum(1 for f in findings if f.severity == "WARN")
    safe = sum(1 for f in findings if f.severity == "SAFE")
    by_code = dict(sorted(Counter(f.code for f in findings).items()))

    return DriftReport(
        baseline_version=baseline.version,
        candidate_version=candidate.version,
        endpoints_checked=len(baseline.endpoints),
        breaking_count=breaking,
        warning_count=warnings,
        safe_change_count=safe,
        findings=tuple(findings),
        finding_counts_by_code=by_code,
    )

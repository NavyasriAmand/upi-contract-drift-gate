"""Typed OpenAPI-style contract and drift models for UPI endpoints."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class FieldSpec:
    """Single request or response JSON field specification."""

    name: str
    field_type: str
    required: bool = True
    enum_values: tuple[str, ...] = ()


@dataclass(frozen=True)
class EndpointSpec:
    """Single REST endpoint contract snapshot."""

    key: str
    method: str
    path: str
    is_mutation: bool
    requires_idempotency_key: bool
    timeout_budget_ms: int
    request_fields: dict[str, FieldSpec] = field(default_factory=dict)
    response_fields: dict[str, FieldSpec] = field(default_factory=dict)


@dataclass(frozen=True)
class ApiContract:
    """Versioned collection of REST endpoints."""

    version: str
    endpoints: dict[str, EndpointSpec]


@dataclass(frozen=True)
class DriftFinding:
    """Single contract drift finding between baseline and candidate."""

    code: str
    severity: str
    endpoint: str
    field_name: str
    message: str


@dataclass(frozen=True)
class DriftReport:
    """Summary of all contract changes between baseline and candidate."""

    baseline_version: str
    candidate_version: str
    endpoints_checked: int
    breaking_count: int
    warning_count: int
    safe_change_count: int
    findings: tuple[DriftFinding, ...]
    finding_counts_by_code: dict[str, int]

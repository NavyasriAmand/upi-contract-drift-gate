"""Gate policy settings for UPI API contract drift evaluation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class GatePolicy:
    """Governance thresholds for classifying API contract changes."""

    strict_response_enum_expansion: bool = True
    require_idempotency_on_mutations: bool = True
    min_timeout_budget_ms: int = 1500
    max_allowed_traffic_at_risk_pct: float = 0.0

    def __post_init__(self) -> None:
        if self.min_timeout_budget_ms < 100:
            raise ValueError("min_timeout_budget_ms must be >= 100")
        if not (0.0 <= self.max_allowed_traffic_at_risk_pct <= 100.0):
            raise ValueError("max_allowed_traffic_at_risk_pct must be in [0, 100]")

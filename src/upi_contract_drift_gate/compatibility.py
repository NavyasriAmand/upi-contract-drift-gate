"""Traffic-weighted mobile and partner client blast-radius calculator."""

from __future__ import annotations

from dataclasses import dataclass

from .models import DriftReport


@dataclass(frozen=True)
class ClientCohort:
    """Active production API consumer cohort with traffic share and endpoint dependencies."""

    cohort_id: str
    platform: str
    traffic_share_pct: float
    used_endpoints: tuple[str, ...]
    supports_strict_enums: bool = True


@dataclass(frozen=True)
class ClientRiskReport:
    """Aggregated traffic-weighted risk across all active client cohorts."""

    total_traffic_at_risk_pct: float
    impacted_cohorts: tuple[str, ...]
    cohort_breakdown: tuple[dict[str, object], ...]


def evaluate_client_blast_radius(
    drift_report: DriftReport,
    cohorts: list[ClientCohort],
) -> ClientRiskReport:
    """Compute the percentage of live UPI traffic exposed to breaking contract drift."""
    if not cohorts:
        raise ValueError("cohorts must not be empty")

    breaking_endpoints = {
        f.endpoint for f in drift_report.findings if f.severity == "BREAKING"
    }
    impacted: list[str] = []
    breakdown: list[dict[str, object]] = []
    total_risk = 0.0

    for cohort in cohorts:
        hit_eps = sorted(set(cohort.used_endpoints) & breaking_endpoints)
        is_at_risk = len(hit_eps) > 0
        if is_at_risk:
            impacted.append(cohort.cohort_id)
            total_risk += cohort.traffic_share_pct
        breakdown.append(
            {
                "cohort_id": cohort.cohort_id,
                "platform": cohort.platform,
                "traffic_share_pct": cohort.traffic_share_pct,
                "breaking_endpoints_hit": hit_eps,
                "at_risk": is_at_risk,
            }
        )

    return ClientRiskReport(
        total_traffic_at_risk_pct=round(min(total_risk, 100.0), 1),
        impacted_cohorts=tuple(impacted),
        cohort_breakdown=tuple(breakdown),
    )

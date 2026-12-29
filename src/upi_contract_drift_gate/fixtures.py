"""Deterministic UPI payment API contracts and mobile client traffic fixtures."""

from __future__ import annotations

from .compatibility import ClientCohort
from .models import ApiContract, EndpointSpec, FieldSpec


def build_upi_baseline_contract() -> ApiContract:
    """Return production v2.4 UPI payment REST contract across 6 core endpoints."""
    return ApiContract(
        version="v2.4.0",
        endpoints={
            "POST /v2/upi/collect": EndpointSpec(
                key="POST /v2/upi/collect",
                method="POST",
                path="/v2/upi/collect",
                is_mutation=True,
                requires_idempotency_key=True,
                timeout_budget_ms=3000,
                request_fields={
                    "payer_vpa": FieldSpec("payer_vpa", "string", True),
                    "amount_paise": FieldSpec("amount_paise", "integer", True),
                    "merchant_ref": FieldSpec("merchant_ref", "string", True),
                    "note": FieldSpec("note", "string", False),
                },
                response_fields={
                    "txn_id": FieldSpec("txn_id", "string", True),
                    "status": FieldSpec(
                        "status",
                        "string",
                        True,
                        ("INITIATED", "PENDING_NPCI", "COMPLETED", "FAILED"),
                    ),
                    "amount_paise": FieldSpec("amount_paise", "integer", True),
                },
            ),
            "POST /v2/upi/intent/init": EndpointSpec(
                key="POST /v2/upi/intent/init",
                method="POST",
                path="/v2/upi/intent/init",
                is_mutation=True,
                requires_idempotency_key=True,
                timeout_budget_ms=2500,
                request_fields={
                    "merchant_id": FieldSpec("merchant_id", "string", True),
                    "amount_paise": FieldSpec("amount_paise", "integer", True),
                    "currency": FieldSpec("currency", "string", True, ("INR",)),
                },
                response_fields={
                    "intent_uri": FieldSpec("intent_uri", "string", True),
                    "txn_id": FieldSpec("txn_id", "string", True),
                    "expires_epoch_s": FieldSpec("expires_epoch_s", "integer", True),
                },
            ),
            "GET /v2/upi/txn/{id}/status": EndpointSpec(
                key="GET /v2/upi/txn/{id}/status",
                method="GET",
                path="/v2/upi/txn/{id}/status",
                is_mutation=False,
                requires_idempotency_key=False,
                timeout_budget_ms=2000,
                request_fields={},
                response_fields={
                    "txn_id": FieldSpec("txn_id", "string", True),
                    "status": FieldSpec(
                        "status",
                        "string",
                        True,
                        ("INITIATED", "PENDING_NPCI", "COMPLETED", "FAILED"),
                    ),
                    "rrn": FieldSpec("rrn", "string", False),
                },
            ),
            "POST /v2/upi/mandate/execute": EndpointSpec(
                key="POST /v2/upi/mandate/execute",
                method="POST",
                path="/v2/upi/mandate/execute",
                is_mutation=True,
                requires_idempotency_key=True,
                timeout_budget_ms=4000,
                request_fields={
                    "mandate_id": FieldSpec("mandate_id", "string", True),
                    "amount_paise": FieldSpec("amount_paise", "integer", True),
                },
                response_fields={
                    "execution_id": FieldSpec("execution_id", "string", True),
                    "status": FieldSpec("status", "string", True, ("QUEUED", "SETTLED", "FAILED")),
                },
            ),
            "POST /v2/upi/refund": EndpointSpec(
                key="POST /v2/upi/refund",
                method="POST",
                path="/v2/upi/refund",
                is_mutation=True,
                requires_idempotency_key=True,
                timeout_budget_ms=3500,
                request_fields={
                    "original_txn_id": FieldSpec("original_txn_id", "string", True),
                    "refund_paise": FieldSpec("refund_paise", "integer", True),
                },
                response_fields={
                    "refund_id": FieldSpec("refund_id", "string", True),
                    "status": FieldSpec("status", "string", True, ("INITIATED", "REFUNDED")),
                },
            ),
            "POST /v2/upi/callback/npci": EndpointSpec(
                key="POST /v2/upi/callback/npci",
                method="POST",
                path="/v2/upi/callback/npci",
                is_mutation=True,
                requires_idempotency_key=True,
                timeout_budget_ms=2000,
                request_fields={
                    "rrn": FieldSpec("rrn", "string", True),
                    "npci_code": FieldSpec("npci_code", "string", True),
                },
                response_fields={
                    "ack": FieldSpec("ack", "boolean", True),
                },
            ),
        },
    )


def build_upi_drifted_candidate() -> ApiContract:
    """Return v2.5.0-rc1 candidate containing realistic unversioned breaking changes."""
    base = build_upi_baseline_contract()
    eps = dict(base.endpoints)

    # 1. Collect: adds required device_fingerprint, changes amount_paise int->string, drops idempotency
    eps["POST /v2/upi/collect"] = EndpointSpec(
        key="POST /v2/upi/collect",
        method="POST",
        path="/v2/upi/collect",
        is_mutation=True,
        requires_idempotency_key=False,
        timeout_budget_ms=3000,
        request_fields={
            "payer_vpa": FieldSpec("payer_vpa", "string", True),
            "amount_paise": FieldSpec("amount_paise", "string", True),
            "merchant_ref": FieldSpec("merchant_ref", "string", True),
            "note": FieldSpec("note", "string", False),
            "device_fingerprint": FieldSpec("device_fingerprint", "string", True),
        },
        response_fields={
            "txn_id": FieldSpec("txn_id", "string", True),
            "status": FieldSpec(
                "status",
                "string",
                True,
                ("INITIATED", "PENDING_NPCI", "COMPLETED", "FAILED", "DEFERRED_RETRY"),
            ),
            "amount_paise": FieldSpec("amount_paise", "integer", True),
        },
    )

    # 2. Intent init: removes expires_epoch_s from response
    eps["POST /v2/upi/intent/init"] = EndpointSpec(
        key="POST /v2/upi/intent/init",
        method="POST",
        path="/v2/upi/intent/init",
        is_mutation=True,
        requires_idempotency_key=True,
        timeout_budget_ms=2500,
        request_fields=base.endpoints["POST /v2/upi/intent/init"].request_fields,
        response_fields={
            "intent_uri": FieldSpec("intent_uri", "string", True),
            "txn_id": FieldSpec("txn_id", "string", True),
        },
    )

    # 3. Callback: tightens timeout below 1500ms floor
    eps["POST /v2/upi/callback/npci"] = EndpointSpec(
        key="POST /v2/upi/callback/npci",
        method="POST",
        path="/v2/upi/callback/npci",
        is_mutation=True,
        requires_idempotency_key=True,
        timeout_budget_ms=900,
        request_fields=base.endpoints["POST /v2/upi/callback/npci"].request_fields,
        response_fields=base.endpoints["POST /v2/upi/callback/npci"].response_fields,
    )

    return ApiContract(version="v2.5.0-rc1", endpoints=eps)


def build_expand_contract_candidate() -> ApiContract:
    """Return v2.5.0-safe using additive expand-and-contract migration (zero breaking drift)."""
    base = build_upi_baseline_contract()
    eps = dict(base.endpoints)
    collect = base.endpoints["POST /v2/upi/collect"]
    req = dict(collect.request_fields)
    req["device_fingerprint"] = FieldSpec("device_fingerprint", "string", False)
    resp = dict(collect.response_fields)
    resp["amount_display"] = FieldSpec("amount_display", "string", False)
    eps["POST /v2/upi/collect"] = EndpointSpec(
        key=collect.key,
        method=collect.method,
        path=collect.path,
        is_mutation=True,
        requires_idempotency_key=True,
        timeout_budget_ms=3000,
        request_fields=req,
        response_fields=resp,
    )
    return ApiContract(version="v2.5.0-safe", endpoints=eps)


def build_upi_client_cohorts() -> list[ClientCohort]:
    """Return 5 active production UPI client cohorts summing to 100.0% of live traffic."""
    return [
        ClientCohort(
            "android-v4.18",
            "Android",
            34.5,
            ("POST /v2/upi/collect", "POST /v2/upi/intent/init", "GET /v2/upi/txn/{id}/status"),
        ),
        ClientCohort(
            "android-v4.19",
            "Android",
            28.0,
            ("POST /v2/upi/collect", "POST /v2/upi/intent/init", "GET /v2/upi/txn/{id}/status"),
        ),
        ClientCohort(
            "ios-v3.11",
            "iOS",
            19.5,
            ("POST /v2/upi/intent/init", "GET /v2/upi/txn/{id}/status"),
        ),
        ClientCohort(
            "ios-v3.12",
            "iOS",
            11.0,
            ("POST /v2/upi/mandate/execute", "GET /v2/upi/txn/{id}/status"),
        ),
        ClientCohort(
            "partner-npci-v2",
            "Backend Webhook",
            7.0,
            ("POST /v2/upi/callback/npci", "POST /v2/upi/refund"),
        ),
    ]


def generate_release_train_sequence(num_releases: int = 12) -> list[tuple[str, ApiContract]]:
    """Generate a deterministic sequence of 12 release candidates (4 with breaking drift)."""
    drifted = build_upi_drifted_candidate()
    safe = build_expand_contract_candidate()
    seq: list[tuple[str, ApiContract]] = []
    for idx in range(1, num_releases + 1):
        label = f"rel-2026-{idx:02d}"
        cand = drifted if idx in {2, 5, 8, 11} else safe
        seq.append((label, cand))
    return seq

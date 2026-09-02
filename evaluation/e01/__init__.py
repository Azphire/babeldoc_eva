"""Deterministic evaluators used by experiment E01."""

from __future__ import annotations

import math
from typing import Any

ARM = "gpt4o_terms"
STATUSES = frozenset(
    {
        "SCORED",
        "N_A_UNSUPPORTED",
        "N_A_NO_CASE",
        "N_A_NO_CHAIN",
        "N_A_EXCLUDED_BY_PLAN",
        "NOT_EVALUABLE",
        "RUNTIME_FAILED",
    }
)
REQUIRED_RESULT_FIELDS = frozenset(
    {
        "metric_id",
        "arm",
        "document_id",
        "item_id",
        "status",
        "value",
        "reason",
        "evidence",
    }
)


def atomic_result(
    metric_id: str,
    document_id: str,
    item_id: str,
    status: str,
    value: float | int | None = None,
    reason: str | None = None,
    evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create one result in the deliberately small E01 wire format."""
    if status not in STATUSES:
        raise ValueError(f"unsupported result status: {status}")
    if status != "SCORED":
        value = None
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("result values must be finite")
    return {
        "metric_id": metric_id,
        "arm": ARM,
        "document_id": str(document_id),
        "item_id": str(item_id),
        "status": status,
        "value": value,
        "reason": reason,
        "evidence": evidence or {},
    }


__all__ = [
    "ARM",
    "REQUIRED_RESULT_FIELDS",
    "STATUSES",
    "atomic_result",
]

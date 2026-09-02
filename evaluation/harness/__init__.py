"""Reusable, manifest-driven evaluation harness.

The harness deliberately keeps the E01 wire contract small while allowing the
arm and run identifiers to come from a manifest.  Project-specific discovery
lives outside this package.
"""

from __future__ import annotations

import json
import math
from collections.abc import Iterable
from pathlib import Path
from typing import Any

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
    arm: str,
    document_id: str,
    item_id: str,
    status: str,
    value: float | int | None = None,
    reason: str | None = None,
    evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if status not in STATUSES:
        raise ValueError(f"unsupported result status: {status}")
    if status != "SCORED":
        value = None
    if isinstance(value, bool):
        value = int(value)
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("result values must be finite")
    return {
        "metric_id": str(metric_id),
        "arm": str(arm),
        "document_id": str(document_id),
        "item_id": str(item_id),
        "status": status,
        "value": value,
        "reason": reason,
        "evidence": evidence or {},
    }


def validate_results(
    records: Iterable[dict[str, Any]], arm: str | None = None
) -> list[str]:
    errors: list[str] = []
    for index, record in enumerate(records):
        missing = sorted(REQUIRED_RESULT_FIELDS - record.keys())
        if missing:
            errors.append(f"result[{index}] missing fields: {', '.join(missing)}")
            continue
        unexpected = sorted(record.keys() - REQUIRED_RESULT_FIELDS)
        if unexpected:
            errors.append(f"result[{index}] unexpected fields: {', '.join(unexpected)}")
        if arm is not None and record.get("arm") != arm:
            errors.append(f"result[{index}].arm must be {arm}")
        if record.get("status") not in STATUSES:
            errors.append(f"result[{index}].status is unsupported")
        value = record.get("value")
        if record.get("status") == "SCORED":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append(f"result[{index}].value must be numeric when SCORED")
            elif not math.isfinite(float(value)):
                errors.append(f"result[{index}].value must be finite")
        elif value is not None:
            errors.append(f"result[{index}].value must be null unless SCORED")
        if not isinstance(record.get("evidence"), dict):
            errors.append(f"result[{index}].evidence must be an object")
    return errors


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    for line_number, line in enumerate(
        path.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number} must contain an object")
        values.append(value)
    return values


def write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(
            json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n"
            for value in records
        ),
        encoding="utf-8",
    )


__all__ = [
    "REQUIRED_RESULT_FIELDS",
    "STATUSES",
    "atomic_result",
    "read_json",
    "read_jsonl",
    "validate_results",
    "write_json",
    "write_jsonl",
]

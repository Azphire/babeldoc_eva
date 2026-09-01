"""Exact, unrounded aggregation for E01 atomic result files."""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from typing import Any

from . import ARM
from . import REQUIRED_RESULT_FIELDS
from . import STATUSES

MICRO_METRICS = frozenset(
    {
        "seam.capture",
        "seam.output_completeness",
        "mid_unit_page_break_rate",
        "mid_unit_column_break_rate",
        "ltcr.cross_page",
        "ltcr.document",
        "glossary.loader_delivery",
        "glossary.prompt_delivery",
        "glossary.raw_strict_compliance",
        "glossary.final_pdf_strict_compliance",
    }
)


def result_records(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [value for value in payload if isinstance(value, dict)]
    if isinstance(payload, dict) and isinstance(payload.get("results"), list):
        return [value for value in payload["results"] if isinstance(value, dict)]
    raise ValueError("result file must be an array or an object with a results array")


def validate_results(payload: Any) -> list[str]:
    """Validate the deliberately small result contract without a new dependency."""
    errors: list[str] = []
    try:
        records = result_records(payload)
    except ValueError as error:
        return [str(error)]
    for index, record in enumerate(records):
        missing = sorted(REQUIRED_RESULT_FIELDS - record.keys())
        if missing:
            errors.append(f"result[{index}] missing fields: {', '.join(missing)}")
            continue
        unexpected = sorted(record.keys() - REQUIRED_RESULT_FIELDS)
        if unexpected:
            errors.append(f"result[{index}] unexpected fields: {', '.join(unexpected)}")
        for key in ("metric_id", "arm", "document_id", "item_id", "status"):
            if not isinstance(record[key], str) or not record[key]:
                errors.append(f"result[{index}].{key} must be a non-empty string")
        if record["arm"] != ARM:
            errors.append(f"result[{index}].arm must be {ARM}")
        if record["status"] not in STATUSES:
            errors.append(f"result[{index}].status is unsupported")
        value = record["value"]
        if record["status"] == "SCORED":
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append(f"result[{index}].value must be numeric when SCORED")
            elif not math.isfinite(float(value)):
                errors.append(f"result[{index}].value must be finite")
        elif value is not None:
            errors.append(f"result[{index}].value must be null unless SCORED")
        if record["reason"] is not None and not isinstance(record["reason"], str):
            errors.append(f"result[{index}].reason must be string or null")
        if not isinstance(record["evidence"], dict):
            errors.append(f"result[{index}].evidence must be an object")
    return errors


def load_result_files(paths: list[Path]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        errors = validate_results(payload)
        if errors:
            raise ValueError(f"{path}: {'; '.join(errors)}")
        results.extend(result_records(payload))
    return results


def _direction(record: dict[str, Any]) -> str:
    evidence = record.get("evidence", {})
    return str(evidence.get("direction", "unspecified"))


def _contribution(record: dict[str, Any]) -> tuple[float, float]:
    evidence = record["evidence"]
    numerator = evidence.get("numerator")
    denominator = evidence.get("denominator")
    if (
        isinstance(numerator, (int, float))
        and not isinstance(numerator, bool)
        and isinstance(denominator, (int, float))
        and not isinstance(denominator, bool)
        and float(denominator) > 0
    ):
        return float(numerator), float(denominator)
    return float(record["value"]), 1.0


def _counts(records: list[dict[str, Any]]) -> tuple[int, int, int, float | None]:
    eligible = sum(not str(record["status"]).startswith("N_A_") for record in records)
    scored = sum(record["status"] == "SCORED" for record in records)
    unknown = sum(
        record["status"] in {"NOT_EVALUABLE", "RUNTIME_FAILED"} for record in records
    )
    coverage = scored / eligible if eligible else None
    return eligible, scored, unknown, coverage


def _document_value(
    metric_id: str, records: list[dict[str, Any]]
) -> tuple[float | None, float | None, float | None]:
    scored = [record for record in records if record["status"] == "SCORED"]
    if not scored:
        return None, None, None
    if metric_id in MICRO_METRICS:
        contributions = [_contribution(record) for record in scored]
        numerator = sum(value[0] for value in contributions)
        denominator = sum(value[1] for value in contributions)
        return numerator / denominator, numerator, denominator
    value = sum(float(record["value"]) for record in scored) / len(scored)
    return value, sum(float(record["value"]) for record in scored), float(len(scored))


def aggregate_results(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate document macro metrics and atomic micro ratio metrics."""
    per_document: dict[tuple[str, str, str, str], list[dict[str, Any]]] = defaultdict(
        list
    )
    for record in records:
        key = (
            record["metric_id"],
            record["arm"],
            _direction(record),
            record["document_id"],
        )
        per_document[key].append(record)

    document_rows: list[dict[str, Any]] = []
    for (metric_id, arm, direction, document_id), values in sorted(
        per_document.items()
    ):
        eligible, scored, unknown, coverage = _counts(values)
        value, numerator, denominator = _document_value(metric_id, values)
        document_rows.append(
            {
                "level": "document",
                "key": document_id,
                "metric_id": metric_id,
                "arm": arm,
                "direction": direction,
                "document_id": document_id,
                "value": value,
                "numerator": numerator,
                "denominator": denominator,
                "eligible": eligible,
                "scored": scored,
                "unknown": unknown,
                "coverage": coverage,
            }
        )

    def grouped_rows(level: str) -> list[dict[str, Any]]:
        groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        raw_groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
        for row in document_rows:
            if level == "direction":
                group_key = row["direction"]
            elif level == "arm":
                group_key = row["arm"]
            else:
                group_key = "overall"
            key = (row["metric_id"], row["arm"], group_key)
            groups[key].append(row)
        for record in records:
            if level == "direction":
                group_key = _direction(record)
            elif level == "arm":
                group_key = record["arm"]
            else:
                group_key = "overall"
            raw_groups[(record["metric_id"], record["arm"], group_key)].append(record)

        output: list[dict[str, Any]] = []
        for (metric_id, arm, group_key), rows in sorted(groups.items()):
            raw = raw_groups[(metric_id, arm, group_key)]
            eligible, scored, unknown, coverage = _counts(raw)
            scored_documents = [row for row in rows if row["value"] is not None]
            if not scored_documents:
                value = numerator = denominator = None
            elif metric_id in MICRO_METRICS:
                numerator = sum(float(row["numerator"]) for row in scored_documents)
                denominator = sum(float(row["denominator"]) for row in scored_documents)
                value = numerator / denominator
            else:
                numerator = sum(float(row["value"]) for row in scored_documents)
                denominator = float(len(scored_documents))
                value = numerator / denominator
            output.append(
                {
                    "level": level,
                    "key": group_key,
                    "metric_id": metric_id,
                    "arm": arm,
                    "direction": group_key if level == "direction" else None,
                    "document_id": None,
                    "value": value,
                    "numerator": numerator,
                    "denominator": denominator,
                    "eligible": eligible,
                    "scored": scored,
                    "unknown": unknown,
                    "coverage": coverage,
                }
            )
        return output

    return (
        document_rows
        + grouped_rows("direction")
        + grouped_rows("arm")
        + grouped_rows("overall")
    )


def write_aggregate(rows: list[dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() == ".csv":
        fieldnames = (
            list(rows[0])
            if rows
            else [
                "level",
                "key",
                "metric_id",
                "arm",
                "direction",
                "document_id",
                "value",
                "numerator",
                "denominator",
                "eligible",
                "scored",
                "unknown",
                "coverage",
            ]
        )
        with output_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
    else:
        output_path.write_text(
            json.dumps(
                {"schema_version": 1, "arm": ARM, "rows": rows},
                ensure_ascii=False,
                indent=2,
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )


__all__ = [
    "aggregate_results",
    "load_result_files",
    "result_records",
    "validate_results",
    "write_aggregate",
]

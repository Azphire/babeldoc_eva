"""P08 single-arm final aggregation and verification for E01.

The final tables are derived only from the frozen P05--P07 result artifacts.  The
module intentionally keeps the three evaluator provenances separate and never
turns an unavailable result into a numeric zero.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from copy import deepcopy
from itertools import combinations
from pathlib import Path
from typing import Any, Iterable

from . import ARM, STATUSES
from .aggregate import validate_results
from .p07 import verify_capability, verify_pathology, verify_review_results


SOURCE_DETERMINISTIC = "DETERMINISTIC"
SOURCE_AUTOMATED = "AUTOMATED_GPT4O"
SOURCE_AGENT = "AGENT_PROXY"
SOURCE_TYPES = {SOURCE_DETERMINISTIC, SOURCE_AUTOMATED, SOURCE_AGENT}

FINAL_FILES = (
    "metric_ledger.jsonl",
    "metrics_by_document.csv",
    "metrics_by_direction.csv",
    "metrics_by_arm.csv",
    "coverage_and_failures.csv",
    "agent_agreement.json",
    "capability_matrix.csv",
    "pathology_summary.csv",
    "evaluation_report.md",
    "run_summary.json",
)

REQUIRED_DETERMINISTIC_METRICS = {
    "layout.overlap",
    "layout.alignment",
    "layout.fixed_image_iou",
    "layout.fixed_asset_position",
    "layout.primary_grid_preservation",
    "conservation.page_count",
    "conservation.page_dimensions",
    "conservation.fixed_asset_presence",
    "conservation.source_to_translation",
    "conservation.formula_placeholder",
    "conservation.reading_order",
    "text_layer.searchable",
    "text_layer.selectable",
    "defects.final_deterministic_census",
    "seam.capture",
    "seam.output_completeness",
    "seam.negative_false_join",
    "ltcr.cross_page",
    "ltcr.document",
    "glossary.loader_delivery",
    "glossary.prompt_delivery",
    "glossary.raw_strict_compliance",
    "glossary.final_pdf_strict_compliance",
    "mid_unit_page_break_rate",
    "mid_unit_column_break_rate",
}

# Page/document continuous measurements receive a document-equal macro above
# the document level.  Atomic proportions and all seam/term/pair/boundary
# metrics are recomputed by summing their unrounded contributions.
DOCUMENT_MACRO_METRICS = {
    "layout.overlap",
    "layout.alignment",
    "layout.fixed_image_iou",
    "defects.final_deterministic_census",
    "agent_proxy.visual_layout_quality",
}

CSV_FIELDS = (
    "source_type",
    "level",
    "key",
    "metric_id",
    "arm",
    "direction",
    "document_id",
    "status",
    "value",
    "numerator",
    "denominator",
    "eligible",
    "scored",
    "unknown",
    "coverage",
    "aggregation",
    "trace_selector",
)


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number} must be a JSON object")
            values.append(value)
    return values


def _write_json(path: Path, payload: Any) -> None:
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_csv(path: Path, rows: Iterable[dict[str, Any]], fields: Iterable[str]) -> None:
    fieldnames = list(fields)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _normalise_span(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = unicodedata.normalize("NFKC", value)
    return " ".join(value.casefold().split())


def _ledger_key(source_type: str, metric_id: str, document_id: str, item_id: str) -> str:
    raw = "\x1f".join((source_type, ARM, metric_id, document_id, item_id))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _ledger_record(
    *,
    source_type: str,
    metric_id: str,
    document_id: str,
    direction: str,
    item_id: str,
    status: str,
    value: float | int | None,
    numerator: float | int | None,
    denominator: float | int | None,
    reason: str | None,
    source_path: str,
    source_record_id: str,
    evidence: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "ledger_key": _ledger_key(source_type, metric_id, document_id, item_id),
        "source_type": source_type,
        "metric_id": metric_id,
        "arm": ARM,
        "document_id": document_id,
        "direction": direction,
        "item_id": item_id,
        "status": status,
        "value": value,
        "numerator": numerator,
        "denominator": denominator,
        "reason": reason,
        "source_path": source_path,
        "source_record_id": source_record_id,
        "evidence": evidence or {},
    }


def _deterministic_ledger(results_root: Path) -> list[dict[str, Any]]:
    path = results_root / "deterministic/item_results.jsonl"
    raw = _load_jsonl(path)
    errors = validate_results(raw)
    if errors:
        raise ValueError("invalid P05 deterministic input: " + "; ".join(errors))
    rows: list[dict[str, Any]] = []
    for record in raw:
        evidence = record["evidence"]
        numerator = evidence.get("numerator")
        denominator = evidence.get("denominator")
        if record["status"] == "SCORED" and not (
            isinstance(numerator, (int, float))
            and not isinstance(numerator, bool)
            and isinstance(denominator, (int, float))
            and not isinstance(denominator, bool)
            and denominator > 0
        ):
            numerator = record["value"]
            denominator = 1
        if record["status"] != "SCORED":
            numerator = denominator = None
        rows.append(
            _ledger_record(
                source_type=SOURCE_DETERMINISTIC,
                metric_id=str(record["metric_id"]),
                document_id=str(record["document_id"]),
                direction=str(evidence.get("direction", "unspecified")),
                item_id=str(record["item_id"]),
                status=str(record["status"]),
                value=record["value"],
                numerator=numerator,
                denominator=denominator,
                reason=record.get("reason"),
                source_path="evaluation/e01/results/deterministic/item_results.jsonl",
                source_record_id=str(record["item_id"]),
                evidence=evidence,
            )
        )
    return rows


AUTOMATED_FIELDS = {
    "adequacy": "automated_gpt4o.mqm.adequacy",
    "fluency": "automated_gpt4o.mqm.fluency",
    "coherence": "automated_gpt4o.mqm.coherence",
    "penalty": "automated_gpt4o.mqm.penalty",
    "omission": "automated_gpt4o.mqm.omission_rate",
    "duplication": "automated_gpt4o.mqm.duplication_rate",
    "boundary_break": "automated_gpt4o.mqm.boundary_break_rate",
}


def _automated_ledger(results_root: Path, blind_map: dict[str, Any]) -> list[dict[str, Any]]:
    path = results_root / "automated_mqm/item_results.jsonl"
    rows: list[dict[str, Any]] = []
    for record in _load_jsonl(path):
        packet_id = str(record["packet_id"])
        meta = blind_map.get(packet_id)
        if not isinstance(meta, dict):
            raise ValueError(f"P06 packet {packet_id} is absent from the blind map")
        scored = record.get("terminal_status") == "SCORED"
        status = "SCORED" if scored else "RUNTIME_FAILED"
        for field, metric_id in AUTOMATED_FIELDS.items():
            raw_value = record.get(field) if scored else None
            value = int(raw_value) if isinstance(raw_value, bool) else raw_value
            rows.append(
                _ledger_record(
                    source_type=SOURCE_AUTOMATED,
                    metric_id=metric_id,
                    document_id=str(meta["document_id"]),
                    direction=str(meta["direction"]),
                    item_id=f"{packet_id}:{field}",
                    status=status,
                    value=value,
                    numerator=value if scored else None,
                    denominator=1 if scored else None,
                    reason=None if scored else str(record.get("terminal_status")),
                    source_path="evaluation/e01/results/automated_mqm/item_results.jsonl",
                    source_record_id=packet_id,
                    evidence={
                        "packet_id": packet_id,
                        "response_path": record.get("response_path"),
                        "terminal_status": record.get("terminal_status"),
                    },
                )
            )
    return rows


def _agent_scalar(
    row: dict[str, Any], meta: dict[str, Any], metric_id: str, suffix: str, value: Any
) -> dict[str, Any]:
    answer = row.get("answer", {})
    scored = (
        row.get("status") == "SCORED"
        and answer.get("status") == "SCORED"
        and isinstance(value, (int, float, bool))
    )
    numeric = int(value) if isinstance(value, bool) else value
    packet_id = str(row["packet_id"])
    return _ledger_record(
        source_type=SOURCE_AGENT,
        metric_id=metric_id,
        document_id=str(meta["document_id"]),
        direction=str(meta["direction"]),
        item_id=f"{packet_id}:{suffix}",
        status="SCORED" if scored else "NOT_EVALUABLE",
        value=numeric if scored else None,
        numerator=numeric if scored else None,
        denominator=1 if scored else None,
        reason=None if scored else str(answer.get("status", row.get("status"))),
        source_path="evaluation/e01/results/agent_proxy/adjudicated_items.jsonl",
        source_record_id=packet_id,
        evidence={
            "packet_id": packet_id,
            "family": row.get("family"),
            "review_type": SOURCE_AGENT,
            "reviewer_roles": row.get("reviewer_roles"),
            "resolution": row.get("resolution"),
        },
    )


def _agent_task_ledger(results_root: Path, blind_map: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    path = results_root / "agent_proxy/adjudicated_items.jsonl"
    for record in _load_jsonl(path):
        packet_id = str(record["packet_id"])
        meta = blind_map.get(packet_id)
        if not isinstance(meta, dict):
            raise ValueError(f"P07 packet {packet_id} is absent from the blind map")
        answer = record.get("answer", {})
        family = record.get("family")
        if family == "positive_seam_mqm":
            scores = answer.get("scores", {})
            score_metrics = {
                "adequacy": "agent_proxy.seam_adequacy_score",
                "boundary_integrity": "agent_proxy.seam_boundary_integrity_score",
                "coherence": "agent_proxy.seam_coherence_score",
                "duplication": "agent_proxy.seam_duplication_score",
                "fluency": "agent_proxy.seam_fluency_score",
                "mqm": "agent_proxy.seam_mqm",
                "omission": "agent_proxy.seam_omission_score",
            }
            for key, metric_id in score_metrics.items():
                rows.append(_agent_scalar(record, meta, metric_id, key, scores.get(key)))
            categories = answer.get("categories", {})
            for key in ("omission", "duplication", "boundary_break"):
                rows.append(
                    _agent_scalar(
                        record,
                        meta,
                        f"agent_proxy.seam_{key}_rate",
                        f"category:{key}",
                        categories.get(key),
                    )
                )
        elif family == "page_visual":
            rows.append(
                _agent_scalar(
                    record,
                    meta,
                    "agent_proxy.visual_layout_quality",
                    "layout_quality",
                    answer.get("layout_quality"),
                )
            )
        else:
            rate_specs = {
                "boundary_alignment": (
                    "agent_proxy.boundary_capture_rate",
                    "CAPTURED",
                ),
                "term_alignment": ("agent_proxy.term_alignment_rate", "TARGET_SPAN"),
                "page_kind": ("agent_proxy.page_kind_preservation", "PRESERVED"),
                "drop_cap": ("agent_proxy.drop_cap_keep_compliance", "COMPLIANT"),
                "mid_unit_boundary": (
                    "agent_proxy.mid_unit_not_severed_rate",
                    "NOT_SEVERED",
                ),
            }
            if family in rate_specs:
                metric_id, positive = rate_specs[str(family)]
                decision = answer.get("decision")
                value = int(decision == positive) if decision is not None else None
                rows.append(_agent_scalar(record, meta, metric_id, "decision", value))
    return rows


def _agent_term_ledger(
    results_root: Path, directions: dict[str, str]
) -> list[dict[str, Any]]:
    payload = _load_json(results_root / "agent_proxy/metric_rows.json")
    occurrences = payload.get("term_occurrence_results", [])
    if not isinstance(occurrences, list):
        raise ValueError("P07 term_occurrence_results must be an array")
    rows: list[dict[str, Any]] = []
    final_by_term: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in occurrences:
        family = str(record["family"])
        metric_id = f"agent_proxy.glossary.{family}_compliance"
        value = record.get("value")
        scored = isinstance(value, (int, float)) and not isinstance(value, bool)
        document_id = str(record["document_id"])
        occurrence_id = str(record["occurrence_id"])
        rows.append(
            _ledger_record(
                source_type=SOURCE_AGENT,
                metric_id=metric_id,
                document_id=document_id,
                direction=directions[document_id],
                item_id=f"{family}:{occurrence_id}",
                status="SCORED" if scored else "NOT_EVALUABLE",
                value=value if scored else None,
                numerator=value if scored else None,
                denominator=1 if scored else None,
                reason=None if scored else "occurrence has no reliable proxy decision",
                source_path="evaluation/e01/results/agent_proxy/metric_rows.json",
                source_record_id=f"{family}:{occurrence_id}",
                evidence={
                    "occurrence_id": occurrence_id,
                    "term_id": record.get("term_id"),
                    "page": record.get("page"),
                    "provenance": record.get("provenance"),
                    "target_span": record.get("target_span"),
                    "review_type": SOURCE_AGENT,
                },
            )
        )
        if family == "final_variant":
            final_by_term[(document_id, str(record["term_id"]))].append(record)

    for (document_id, term_id), values in sorted(final_by_term.items()):
        for left, right in combinations(sorted(values, key=lambda value: str(value["occurrence_id"])), 2):
            left_span = left.get("target_span")
            right_span = right.get("target_span")
            scored = all(isinstance(value, str) and value.strip() for value in (left_span, right_span))
            equal = (
                int(_normalise_span(str(left_span)) == _normalise_span(str(right_span)))
                if scored
                else None
            )
            pair_id = f"{left['occurrence_id']}|{right['occurrence_id']}"
            pair_metrics = ["agent_proxy.ltcr.document"]
            if left.get("page") != right.get("page"):
                pair_metrics.append("agent_proxy.ltcr.cross_page")
            for metric_id in pair_metrics:
                rows.append(
                    _ledger_record(
                        source_type=SOURCE_AGENT,
                        metric_id=metric_id,
                        document_id=document_id,
                        direction=directions[document_id],
                        item_id=f"{metric_id}:{pair_id}",
                        status="SCORED" if scored else "NOT_EVALUABLE",
                        value=equal,
                        numerator=equal if scored else None,
                        denominator=1 if scored else None,
                        reason=None if scored else "one or both occurrence spans are unavailable",
                        source_path="evaluation/e01/results/agent_proxy/metric_rows.json",
                        source_record_id=pair_id,
                        evidence={
                            "term_id": term_id,
                            "left_occurrence_id": left["occurrence_id"],
                            "right_occurrence_id": right["occurrence_id"],
                            "cross_page": left.get("page") != right.get("page"),
                            "review_type": SOURCE_AGENT,
                        },
                    )
                )
    return rows


def _status_for(records: list[dict[str, Any]]) -> str:
    if any(record["status"] == "SCORED" for record in records):
        return "SCORED"
    eligible = [record for record in records if record["status"] != "N_A_NO_CASE"]
    if not eligible:
        return "N_A_NO_CASE"
    for status in ("RUNTIME_FAILED", "NOT_EVALUABLE", "N_A_UNSUPPORTED"):
        if any(record["status"] == status for record in eligible):
            return status
    return "NOT_EVALUABLE"


def _counts(records: list[dict[str, Any]]) -> tuple[int, int, int, float | None]:
    eligible = sum(record["status"] != "N_A_NO_CASE" for record in records)
    scored = sum(record["status"] == "SCORED" for record in records)
    unknown = sum(
        record["status"] in {"N_A_UNSUPPORTED", "NOT_EVALUABLE", "RUNTIME_FAILED"}
        for record in records
    )
    return eligible, scored, unknown, scored / eligible if eligible else None


def _selector(source_type: str, metric_id: str, **scope: str) -> str:
    value = {"source_type": source_type, "metric_id": metric_id, **scope}
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _atomic_aggregate(
    records: list[dict[str, Any]], aggregation: str
) -> tuple[float | None, float | None, float | None]:
    scored = [record for record in records if record["status"] == "SCORED"]
    if not scored:
        return None, None, None
    if aggregation == "micro":
        numerator = sum(float(record["numerator"]) for record in scored)
        denominator = sum(float(record["denominator"]) for record in scored)
    else:
        numerator = sum(float(record["value"]) for record in scored)
        denominator = float(len(scored))
    return numerator / denominator, numerator, denominator


def _row(
    *,
    source_type: str,
    metric_id: str,
    level: str,
    key: str,
    direction: str | None,
    document_id: str | None,
    records: list[dict[str, Any]],
    aggregation: str,
    document_values: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    eligible, scored, unknown, coverage = _counts(records)
    if aggregation == "document_macro" and level != "document":
        scored_documents = [value for value in document_values or [] if value["status"] == "SCORED"]
        if scored_documents:
            numerator = sum(float(value["value"]) for value in scored_documents)
            denominator = float(len(scored_documents))
            value = numerator / denominator
        else:
            value = numerator = denominator = None
    else:
        value, numerator, denominator = _atomic_aggregate(records, aggregation)
    status = _status_for(records)
    if status != "SCORED":
        value = numerator = denominator = None
    scope: dict[str, str] = {"level": level, "key": key}
    if direction is not None:
        scope["direction"] = direction
    if document_id is not None:
        scope["document_id"] = document_id
    return {
        "source_type": source_type,
        "level": level,
        "key": key,
        "metric_id": metric_id,
        "arm": ARM,
        "direction": direction,
        "document_id": document_id,
        "status": status,
        "value": value,
        "numerator": numerator,
        "denominator": denominator,
        "eligible": eligible,
        "scored": scored,
        "unknown": unknown,
        "coverage": coverage,
        "aggregation": aggregation,
        "trace_selector": _selector(source_type, metric_id, **scope),
    }


def _aggregate_ledger(
    ledger: list[dict[str, Any]], documents: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    document_ids = [str(value["document_id"]) for value in documents]
    directions = sorted({str(value["direction"]) for value in documents})
    document_direction = {str(value["document_id"]): str(value["direction"]) for value in documents}
    metric_keys = sorted({(row["source_type"], row["metric_id"]) for row in ledger})
    by_document: list[dict[str, Any]] = []
    by_direction: list[dict[str, Any]] = []
    by_arm: list[dict[str, Any]] = []
    for source_type, metric_id in metric_keys:
        metric_records = [
            row for row in ledger if row["source_type"] == source_type and row["metric_id"] == metric_id
        ]
        aggregation = "document_macro" if metric_id in DOCUMENT_MACRO_METRICS else "micro"
        metric_document_rows: list[dict[str, Any]] = []
        for document_id in document_ids:
            records = [row for row in metric_records if row["document_id"] == document_id]
            value = _row(
                source_type=source_type,
                metric_id=metric_id,
                level="document",
                key=document_id,
                direction=document_direction[document_id],
                document_id=document_id,
                records=records,
                aggregation=aggregation,
            )
            metric_document_rows.append(value)
            by_document.append(value)
        for direction in directions:
            records = [row for row in metric_records if row["direction"] == direction]
            document_values = [row for row in metric_document_rows if row["direction"] == direction]
            by_direction.append(
                _row(
                    source_type=source_type,
                    metric_id=metric_id,
                    level="direction",
                    key=direction,
                    direction=direction,
                    document_id=None,
                    records=records,
                    aggregation=aggregation,
                    document_values=document_values,
                )
            )
        for level, key in (("arm", ARM), ("overall", "overall")):
            by_arm.append(
                _row(
                    source_type=source_type,
                    metric_id=metric_id,
                    level=level,
                    key=key,
                    direction=None,
                    document_id=None,
                    records=metric_records,
                    aggregation=aggregation,
                    document_values=metric_document_rows,
                )
            )
    return by_document, by_direction, by_arm


def _capability_rows(results_root: Path) -> list[dict[str, Any]]:
    payload = _load_json(results_root / "capability/capability_matrix.json")
    rows: list[dict[str, Any]] = []
    for record in payload.get("capabilities", []):
        rows.append(
            {
                "item_type": "capability",
                "capability_id": record.get("capability_id"),
                "status": record.get("status"),
                "score": record.get("score"),
                "reason": record.get("reason"),
                "source_type": SOURCE_AGENT,
                "evidence_json": json.dumps(record.get("evidence", []), ensure_ascii=False, sort_keys=True),
            }
        )
    for record in payload.get("diagnostics", []):
        rows.append(
            {
                "item_type": "diagnostic",
                "capability_id": record.get("diagnostic_id"),
                "status": record.get("status"),
                "score": None,
                "reason": record.get("reason"),
                "source_type": SOURCE_AGENT,
                "evidence_json": json.dumps(record.get("evidence", []), ensure_ascii=False, sort_keys=True),
            }
        )
    return rows


def _pathology_rows(results_root: Path, blind_map: dict[str, Any]) -> list[dict[str, Any]]:
    payload = _load_json(results_root / "pathology/cases.json")
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for case in payload.get("cases", []):
        grouped[str(case["category"])].append(case)
    rows: list[dict[str, Any]] = []
    for category, cases in sorted(grouped.items()):
        metadata = [blind_map.get(str(case["item_id"]), {}) for case in cases]
        rows.append(
            {
                "category": category,
                "case_count": len(cases),
                "max_severity": max(float(case["severity"]) for case in cases),
                "item_ids": ";".join(str(case["item_id"]) for case in cases),
                "document_ids": ";".join(sorted({str(meta.get("document_id")) for meta in metadata if meta.get("document_id")})),
                "directions": ";".join(sorted({str(meta.get("direction")) for meta in metadata if meta.get("direction")})),
                "source_types": "P05_DETERMINISTIC;P07_AGENT_PROXY",
                "review_type": SOURCE_AGENT,
                "selection_rule": payload.get("selection_rule"),
            }
        )
    return rows


def _agreement_payload(results_root: Path) -> dict[str, Any]:
    source = _load_json(results_root / "agent_proxy/agreement.json")
    return {
        "schema_version": 1,
        "agent_source_type": SOURCE_AGENT,
        "automated_source_type": SOURCE_AUTOMATED,
        "agent_review_type": SOURCE_AGENT,
        "families": source.get("families", {}),
        "automated_mqm_post_lock_correlation": source.get("automated_mqm_post_lock_correlation", {}),
        "source_paths": {
            "agent_ratings": "evaluation/e01/results/agent_proxy/adjudicated_items.jsonl",
            "agent_agreement": "evaluation/e01/results/agent_proxy/agreement.json",
            "automated_items": "evaluation/e01/results/automated_mqm/item_results.jsonl",
        },
    }


def _coverage_rows(
    document_rows: list[dict[str, Any]],
    ledger: list[dict[str, Any]],
    run_manifest: dict[str, Any],
    capability_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    ledger_index: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for record in ledger:
        ledger_index[(record["source_type"], record["metric_id"], record["document_id"])].append(record)
    for row in document_rows:
        selector = json.loads(row["trace_selector"])
        records = ledger_index[(row["source_type"], row["metric_id"], row["document_id"])]
        reasons: Counter[str] = Counter(
            str(record.get("reason") or record["status"])
            for record in records
            if record["status"] != "SCORED"
        )
        if not records:
            reasons["no frozen case for this document"] = 1
        rows.append(
            {
                "row_type": "metric_document",
                "source_type": row["source_type"],
                "metric_id": row["metric_id"],
                "arm": row["arm"],
                "direction": row["direction"],
                "document_id": row["document_id"],
                "status": row["status"],
                "eligible": row["eligible"],
                "scored": row["scored"],
                "unknown": row["unknown"],
                "coverage": row["coverage"],
                "failure_reasons": ";".join(f"{key}={value}" for key, value in sorted(reasons.items())),
                "trace_selector": json.dumps(selector, sort_keys=True, separators=(",", ":")),
            }
        )
    for sample in run_manifest.get("samples", []):
        rows.append(
            {
                "row_type": "translation_document",
                "source_type": "BABELDOC_RUN",
                "metric_id": "translation.terminal_status",
                "arm": ARM,
                "direction": sample.get("direction"),
                "document_id": sample.get("sample_id"),
                "status": sample.get("terminal_status"),
                "eligible": 1,
                "scored": int(sample.get("terminal_status") == "SUCCESS"),
                "unknown": int(sample.get("terminal_status") != "SUCCESS"),
                "coverage": 1 if sample.get("terminal_status") == "SUCCESS" else 0,
                "failure_reasons": "" if sample.get("terminal_status") == "SUCCESS" else sample.get("terminal_status"),
                "trace_selector": json.dumps({"sample_id": sample.get("sample_id")}, sort_keys=True, separators=(",", ":")),
            }
        )
    for capability in capability_rows:
        rows.append(
            {
                "row_type": capability["item_type"],
                "source_type": capability["source_type"],
                "metric_id": capability["capability_id"],
                "arm": ARM,
                "direction": None,
                "document_id": None,
                "status": capability["status"],
                "eligible": 0,
                "scored": 0,
                "unknown": int(capability["status"] == "N_A_UNSUPPORTED"),
                "coverage": None,
                "failure_reasons": capability["reason"],
                "trace_selector": json.dumps({"capability_id": capability["capability_id"]}, sort_keys=True, separators=(",", ":")),
            }
        )
    return rows


def _fmt(value: Any) -> str:
    if value in (None, ""):
        return "N/A"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def _markdown_table(rows: list[dict[str, Any]], fields: list[tuple[str, str]]) -> str:
    header = "| " + " | ".join(label for _, label in fields) + " |"
    rule = "| " + " | ".join("---" for _ in fields) + " |"
    body = [
        "| " + " | ".join(_fmt(row.get(key)) for key, _ in fields) + " |"
        for row in rows
    ]
    return "\n".join([header, rule, *body])


def _report(
    documents: list[dict[str, Any]],
    document_rows: list[dict[str, Any]],
    arm_rows: list[dict[str, Any]],
    agreement: dict[str, Any],
    capability_rows: list[dict[str, Any]],
    pathology_rows: list[dict[str, Any]],
    ledger: list[dict[str, Any]],
    run_manifest: dict[str, Any],
) -> str:
    overall = [row for row in arm_rows if row["level"] == "overall"]
    deterministic = [row for row in overall if row["source_type"] == SOURCE_DETERMINISTIC]
    automated = [row for row in overall if row["source_type"] == SOURCE_AUTOMATED]
    agent = [row for row in overall if row["source_type"] == SOURCE_AGENT]
    directions = Counter(str(value["direction"]) for value in documents)
    run_status = Counter(str(value.get("terminal_status")) for value in run_manifest.get("samples", []))
    ledger_status = Counter(str(value["status"]) for value in ledger)
    unsupported = [row for row in capability_rows if row["status"] == "N_A_UNSUPPORTED"]
    agreement_block = agreement["automated_mqm_post_lock_correlation"]
    report = [
        "# E01 single-arm evaluation report",
        "",
        "## Dataset and directions",
        "",
        f"The evaluated arm is `{ARM}` only. The frozen source set contains {len(documents)} magazine PDFs and "
        f"{sum(int(value.get('pages', 0)) for value in documents)} pages: "
        + ", ".join(f"{key}={value} documents" for key, value in sorted(directions.items()))
        + ". Source hashes and per-document run metadata are recorded in `run_summary.json`.",
        "",
        "## Run completion",
        "",
        "BabelDOC translation terminal states: "
        + ", ".join(f"{key}={value}" for key, value in sorted(run_status.items()))
        + ". P05/P06/P07 values were aggregated without rescoring or changing any atomic result. "
        f"The final ledger contains {len(ledger)} atomic contributions; ledger terminal states are "
        + ", ".join(f"{key}={value}" for key, value in sorted(ledger_status.items()))
        + ".",
        "",
        "## Deterministic PDF and layout results",
        "",
        "Continuous page/document measurements use a document-equal macro above the document level. "
        "Atomic proportions are recomputed from unrounded numerator/denominator contributions. Missing or ambiguous evidence remains non-numeric.",
        "",
        _markdown_table(
            deterministic,
            [("metric_id", "Metric"), ("status", "Status"), ("value", "Overall value"), ("coverage", "Coverage"), ("aggregation", "Aggregation")],
        ),
        "",
        "Document values and their coverage are in `metrics_by_document.csv`; direction values are in `metrics_by_direction.csv`.",
        "",
        "## Seams and continuity",
        "",
        "Positive seam capture and output completeness, negative false joins, and page/column mid-unit boundary rates are reported as distinct metrics. "
        "They are not combined into a single score. Ambiguous tracking or mapping evidence remains `NOT_EVALUABLE` and reduces coverage.",
        "",
        "## LTCR",
        "",
        "P05 strict-literal LTCR and P07 Agent-proxy LTCR are separate sources. Agent-proxy pair values use only pairs with two reliable final spans; unavailable pairs remain `NOT_EVALUABLE` in the ledger and do not become zero.",
        "",
        "## Prescribed terminology compliance",
        "",
        "Loader delivery, request-prompt delivery, raw strict compliance, and final-PDF strict compliance retain separate evidence layers. "
        "P07 variant-compliance values are labelled `AGENT_PROXY` and do not inherit raw decisions into final-PDF decisions.",
        "",
        "## Automated GPT-4o MQM",
        "",
        "The 25 fixed positive-seam packets were scored by the `AUTOMATED_GPT4O` source. The 0–4 components, penalty, and categorical rates remain separate:",
        "",
        _markdown_table(
            automated,
            [("metric_id", "Metric"), ("status", "Status"), ("value", "Overall value"), ("coverage", "Coverage")],
        ),
        "",
        "## Agent proxy scoring and agreement",
        "",
        "The independent `AGENT_PROXY` results are a separate source from automated GPT-4o scoring. They are not represented as reviewer ratings from people.",
        "",
        _markdown_table(
            agent,
            [("metric_id", "Metric"), ("status", "Status"), ("value", "Overall value"), ("coverage", "Coverage")],
        ),
        "",
        f"Across the same {agreement_block.get('paired_packets')} seam packets, Agent-proxy MQM versus negative automated penalty Pearson correlation is "
        f"{_fmt(agreement_block.get('agent_mqm_vs_negative_automatic_penalty_pearson'))}. "
        "This is a descriptive agreement statistic, not evidence that the two sources are interchangeable.",
        "",
        "## Capability N/A",
        "",
        f"The capability probe records {len(unsupported)} mechanisms as `N_A_UNSUPPORTED`; their scores are blank and they are excluded from means and ranking. "
        "The supported adjacent cross-page/cross-column state is not treated as an article-level arbitrary-length mechanism. Full evidence is in `capability_matrix.csv`.",
        "",
        "## Pathology cases",
        "",
        _markdown_table(
            pathology_rows,
            [("category", "Category"), ("case_count", "Cases"), ("max_severity", "Maximum severity"), ("document_ids", "Documents")],
        ),
        "",
        "The cases describe visible evidence and plausible visible causes only; they do not claim access to unrecorded upstream internal state.",
        "",
        "## Single-arm conclusion boundary",
        "",
        f"This rev.11 run contains only `{ARM}` with model `gpt-4o`. No historical translation was read, inventoried, or compared for this aggregation. "
        "Accordingly, the report provides no paired delta, baseline ranking, cross-system comparison, or causal claim.",
        "",
        "## Data failures and coverage",
        "",
        "All 12 translation PDFs completed, but some metric items lack uniquely recoverable tracking, reading-order anchors, term spans, or layout mappings. "
        "Those limitations are reported through `NOT_EVALUABLE` and coverage in `coverage_and_failures.csv`, never as numeric zero. "
        "`N_A_NO_CASE` denotes an empty frozen denominator, while `N_A_UNSUPPORTED` denotes an absent upstream capability.",
        "",
    ]
    return "\n".join(report)


def _read_version(repo_root: Path) -> str:
    match = re.search(
        r'^version\s*=\s*"([^"]+)"',
        (repo_root / "pyproject.toml").read_text(encoding="utf-8"),
        flags=re.MULTILINE,
    )
    return match.group(1) if match else "unknown"


def _run_summary(
    repo_root: Path,
    documents: list[dict[str, Any]],
    ledger: list[dict[str, Any]],
    document_rows: list[dict[str, Any]],
    direction_rows: list[dict[str, Any]],
    arm_rows: list[dict[str, Any]],
    run_manifest: dict[str, Any],
    capability_rows: list[dict[str, Any]],
    pathology_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    samples = {str(value["sample_id"]): value for value in run_manifest.get("samples", [])}
    frozen_summary = _load_json(repo_root / "evaluation/e01/frozen/source/source_freeze_summary.json")
    frozen_glossaries = {
        str(value["document_id"]): value for value in frozen_summary.get("glossaries", [])
    }
    document_summary = []
    for document in documents:
        document_id = str(document["document_id"])
        sample = samples.get(document_id, {})
        glossary = frozen_glossaries.get(document_id)
        document_summary.append(
            {
                "document_id": document_id,
                "direction": document["direction"],
                "source_sha256": document["source_sha256"],
                "source_pages": document["pages"],
                "translation_terminal_status": sample.get("terminal_status", "NOT_EVALUABLE"),
                "output_pdf_sha256": sample.get("output_pdf_sha256"),
                "output_pages": sample.get("page_count"),
                "frozen_glossary_sha256": glossary.get("sha256") if glossary else None,
                "run_glossary_sha256": sample.get("glossary_sha256"),
                "tracking_sidecars": sample.get("tracking_sidecars", []),
            }
        )
    source_counts = Counter(str(row["source_type"]) for row in ledger)
    status_counts = Counter(str(row["status"]) for row in ledger)
    return {
        "schema_version": 1,
        "experiment": "E01",
        "stage": "P08",
        "scope": "SINGLE_ARM_DESCRIPTIVE",
        "arm": ARM,
        "translation_output_id": "output_gpt4o_terms_once_v1",
        "model": "gpt-4o",
        "babeldoc_version": _read_version(repo_root),
        "language_directions": Counter(str(value["direction"]) for value in documents),
        "documents": document_summary,
        "known_flags": ["--openai", "--openai-model gpt-4o", "--no-auto-extract-glossary", "--glossary-files (8 documents)"],
        "tracking_evidence": {
            "documents_with_recorded_sidecars": sum(bool(value["tracking_sidecars"]) for value in document_summary),
            "documents_total": len(document_summary),
            "limitation": "metric-level tracking ambiguity is retained as NOT_EVALUABLE",
        },
        "ledger": {
            "rows": len(ledger),
            "source_type_counts": dict(sorted(source_counts.items())),
            "status_counts": dict(sorted(status_counts.items())),
            "unique_keys": len({row["ledger_key"] for row in ledger}),
        },
        "aggregate_rows": {
            "document": len(document_rows),
            "direction": len(direction_rows),
            "arm_and_overall": len(arm_rows),
        },
        "automated_mqm": {
            "source_type": SOURCE_AUTOMATED,
            "fixed_items": 25,
        },
        "agent_proxy": {
            "source_type": SOURCE_AGENT,
            "fixed_tasks": 790,
        },
        "capability_status_counts": dict(sorted(Counter(str(row["status"]) for row in capability_rows).items())),
        "pathology_cases": sum(int(row["case_count"]) for row in pathology_rows),
        "guards": {
            "single_arm_only": True,
            "historical_translations_read": False,
            "historical_translations_inventoried": False,
            "paired_delta_generated": False,
            "baseline_ranking_generated": False,
            "cross_system_or_causal_claims": False,
            "leave_one_journal_executed": False,
            "atomic_results_modified": False,
            "n_a_treated_as_zero": False,
            "automated_and_agent_sources_separate": True,
        },
        "outputs": list(FINAL_FILES),
    }


def build_final_data(inputs_root: Path) -> dict[str, Any]:
    inputs_root = inputs_root.resolve()
    repo_root = inputs_root.parents[2]
    documents_payload = _load_json(repo_root / "evaluation/e01/frozen/source/documents.json")
    documents = list(documents_payload["documents"])
    directions = {str(value["document_id"]): str(value["direction"]) for value in documents}
    blind_map = _load_json(inputs_root / "packets/blind_map.json")["items"]
    run_manifest_path = repo_root / ".runtime/e01/translation/run_manifest.json"
    if not run_manifest_path.is_file():
        raise ValueError("P04 run manifest is required for final applicability metadata")
    run_manifest = _load_json(run_manifest_path)
    ledger = _deterministic_ledger(inputs_root)
    ledger.extend(_automated_ledger(inputs_root, blind_map))
    ledger.extend(_agent_task_ledger(inputs_root, blind_map))
    ledger.extend(_agent_term_ledger(inputs_root, directions))
    keys = [str(row["ledger_key"]) for row in ledger]
    if len(keys) != len(set(keys)):
        duplicates = sorted(key for key, count in Counter(keys).items() if count > 1)
        raise ValueError(f"duplicate ledger keys: {duplicates[:5]}")
    document_rows, direction_rows, arm_rows = _aggregate_ledger(ledger, documents)
    capability_rows = _capability_rows(inputs_root)
    pathology_rows = _pathology_rows(inputs_root, blind_map)
    agreement = _agreement_payload(inputs_root)
    coverage_rows = _coverage_rows(document_rows, ledger, run_manifest, capability_rows)
    summary = _run_summary(
        repo_root,
        documents,
        ledger,
        document_rows,
        direction_rows,
        arm_rows,
        run_manifest,
        capability_rows,
        pathology_rows,
    )
    report = _report(
        documents,
        document_rows,
        arm_rows,
        agreement,
        capability_rows,
        pathology_rows,
        ledger,
        run_manifest,
    )
    return {
        "repo_root": repo_root,
        "documents": documents,
        "ledger": ledger,
        "document_rows": document_rows,
        "direction_rows": direction_rows,
        "arm_rows": arm_rows,
        "coverage_rows": coverage_rows,
        "agreement": agreement,
        "capability_rows": capability_rows,
        "pathology_rows": pathology_rows,
        "summary": summary,
        "report": report,
    }


def write_final_aggregation(inputs_root: Path, output_root: Path) -> dict[str, Any]:
    data = build_final_data(inputs_root)
    output_root.mkdir(parents=True, exist_ok=True)
    (output_root / "metric_ledger.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in data["ledger"]),
        encoding="utf-8",
    )
    _write_csv(output_root / "metrics_by_document.csv", data["document_rows"], CSV_FIELDS)
    _write_csv(output_root / "metrics_by_direction.csv", data["direction_rows"], CSV_FIELDS)
    _write_csv(output_root / "metrics_by_arm.csv", data["arm_rows"], CSV_FIELDS)
    _write_csv(
        output_root / "coverage_and_failures.csv",
        data["coverage_rows"],
        (
            "row_type", "source_type", "metric_id", "arm", "direction", "document_id",
            "status", "eligible", "scored", "unknown", "coverage", "failure_reasons", "trace_selector",
        ),
    )
    _write_json(output_root / "agent_agreement.json", data["agreement"])
    _write_csv(
        output_root / "capability_matrix.csv",
        data["capability_rows"],
        ("item_type", "capability_id", "status", "score", "reason", "source_type", "evidence_json"),
    )
    _write_csv(
        output_root / "pathology_summary.csv",
        data["pathology_rows"],
        ("category", "case_count", "max_severity", "item_ids", "document_ids", "directions", "source_types", "review_type", "selection_rule"),
    )
    (output_root / "evaluation_report.md").write_text(data["report"], encoding="utf-8")
    _write_json(output_root / "run_summary.json", data["summary"])
    return data["summary"]


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _csv_form(value: Any) -> str:
    return "" if value is None else str(value)


def _verify_csv_rows(
    path: Path,
    expected_rows: list[dict[str, Any]],
    fields: Iterable[str],
) -> list[str]:
    errors: list[str] = []
    actual_rows = _read_csv(path)
    fieldnames = list(fields)
    if len(actual_rows) != len(expected_rows):
        return [
            f"{path.name} row count differs: actual={len(actual_rows)}, "
            f"expected={len(expected_rows)}"
        ]
    for index, (actual, expected) in enumerate(zip(actual_rows, expected_rows, strict=True), 2):
        expected_text = {key: _csv_form(expected.get(key)) for key in fieldnames}
        actual_text = {key: actual.get(key, "") for key in fieldnames}
        if actual_text != expected_text:
            errors.append(f"{path.name}:{index} is not reproducible from atomic inputs")
            if len(errors) >= 10:
                break
    return errors


def _verify_agent_raw_recalculation(results_root: Path) -> list[str]:
    """Prove that adjudicated P07 values can be rebuilt from locked A/B/C files."""
    errors: list[str] = []
    by_packet_role: dict[tuple[str, str], dict[str, Any]] = {}
    for path in sorted((results_root / "agent_proxy/raw").rglob("*.json")):
        payload = _load_json(path)
        role = payload.get("reviewer_role")
        items = payload.get("items")
        if role not in {"A", "B", "C"} or not isinstance(items, list):
            continue
        for answer in items:
            by_packet_role[(str(answer["packet_id"]), str(role))] = answer

    for row in _load_jsonl(results_root / "agent_proxy/adjudicated_items.jsonl"):
        packet_id = str(row["packet_id"])
        left = by_packet_role.get((packet_id, "A"))
        right = by_packet_role.get((packet_id, "B"))
        if left is None or right is None:
            errors.append(f"{packet_id} cannot be rebuilt without both A and B")
            continue
        resolution = row.get("resolution")
        if resolution == "adopt_A" or resolution == "mean_or_agreement":
            expected_answer = deepcopy(left)
        elif resolution == "adopt_B":
            expected_answer = deepcopy(right)
        elif resolution == "new_resolution":
            c_answer = by_packet_role.get((packet_id, "C"), {})
            expected_answer = deepcopy(c_answer.get("answer", {}))
        else:
            if row.get("status") != "REVIEW_FAILED":
                errors.append(f"{packet_id} has an unrebuildable resolution")
            continue

        numeric_mean: dict[str, float] = {}
        family = row.get("family")
        if family == "positive_seam_mqm":
            left_scores = left.get("scores", {})
            right_scores = right.get("scores", {})
            for key in sorted(set(left_scores) & set(right_scores)):
                numeric_mean[key] = (float(left_scores[key]) + float(right_scores[key])) / 2
            expected_answer["scores"] = numeric_mean
        elif family == "page_visual" and all(
            isinstance(value.get("layout_quality"), (int, float)) for value in (left, right)
        ):
            numeric_mean["layout_quality"] = (
                float(left["layout_quality"]) + float(right["layout_quality"])
            ) / 2
            expected_answer["layout_quality"] = numeric_mean["layout_quality"]
        if row.get("numeric_mean") != numeric_mean:
            errors.append(f"{packet_id} numeric mean is not the A/B mean")
        if row.get("answer") != expected_answer:
            errors.append(f"{packet_id} adjudicated answer does not follow its A/B/C resolution")
        if len(errors) >= 20:
            break
    return errors


def verify_final(output_root: Path) -> list[str]:
    errors: list[str] = []
    output_root = output_root.resolve()
    repo_root = output_root.parents[2]
    for name in FINAL_FILES:
        if not (output_root / name).is_file():
            errors.append(f"missing final output {name}")
    if errors:
        return errors
    inputs_root = repo_root / "evaluation/e01/results"
    try:
        expected = build_final_data(inputs_root)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        return [f"cannot rebuild final data: {error}"]

    actual_ledger = _load_jsonl(output_root / "metric_ledger.jsonl")
    if actual_ledger != expected["ledger"]:
        errors.append("metric_ledger.jsonl is not reproducible from P05--P07 inputs")
    keys = [row.get("ledger_key") for row in actual_ledger]
    if len(keys) != len(set(keys)):
        errors.append("metric ledger contains duplicate keys")
    for index, row in enumerate(actual_ledger):
        if row.get("source_type") not in SOURCE_TYPES:
            errors.append(f"ledger row {index} has unsupported source_type")
        if row.get("arm") != ARM:
            errors.append(f"ledger row {index} is outside the single arm")
        if row.get("status") not in STATUSES:
            errors.append(f"ledger row {index} has illegal status")
        if row.get("status") != "SCORED" and any(
            row.get(key) is not None for key in ("value", "numerator", "denominator")
        ):
            errors.append(f"ledger row {index} turns a non-score into a number")

    table_specs = (
        ("metrics_by_document.csv", expected["document_rows"]),
        ("metrics_by_direction.csv", expected["direction_rows"]),
        ("metrics_by_arm.csv", expected["arm_rows"]),
    )
    for name, expected_rows in table_specs:
        actual_rows = _read_csv(output_root / name)
        errors.extend(_verify_csv_rows(output_root / name, expected_rows, CSV_FIELDS))
        for index, row in enumerate(actual_rows):
            if row.get("status") != "SCORED" and row.get("value") not in (None, ""):
                errors.append(f"{name} row {index} gives a numeric value to {row.get('status')}")

    coverage_fields = (
        "row_type", "source_type", "metric_id", "arm", "direction", "document_id",
        "status", "eligible", "scored", "unknown", "coverage", "failure_reasons", "trace_selector",
    )
    errors.extend(
        _verify_csv_rows(
            output_root / "coverage_and_failures.csv",
            expected["coverage_rows"],
            coverage_fields,
        )
    )
    errors.extend(
        _verify_csv_rows(
            output_root / "capability_matrix.csv",
            expected["capability_rows"],
            ("item_type", "capability_id", "status", "score", "reason", "source_type", "evidence_json"),
        )
    )
    errors.extend(
        _verify_csv_rows(
            output_root / "pathology_summary.csv",
            expected["pathology_rows"],
            ("category", "case_count", "max_severity", "item_ids", "document_ids", "directions", "source_types", "review_type", "selection_rule"),
        )
    )

    deterministic_metrics = {
        row["metric_id"] for row in actual_ledger if row.get("source_type") == SOURCE_DETERMINISTIC
    }
    if deterministic_metrics != REQUIRED_DETERMINISTIC_METRICS:
        errors.append(
            "P02 deterministic metric universe mismatch: "
            f"missing={sorted(REQUIRED_DETERMINISTIC_METRICS - deterministic_metrics)}, "
            f"extra={sorted(deterministic_metrics - REQUIRED_DETERMINISTIC_METRICS)}"
        )
    documents = {str(value["document_id"]) for value in expected["documents"]}
    summary = _load_json(output_root / "run_summary.json")
    summary_documents = {str(value.get("document_id")) for value in summary.get("documents", [])}
    if documents != summary_documents or len(documents) != 12:
        errors.append("run summary does not account for all 12 source documents")
    if {str(value.get("translation_terminal_status")) for value in summary.get("documents", [])} != {"SUCCESS"}:
        errors.append("not every translation document has its true terminal status")

    automated_items = _load_jsonl(inputs_root / "automated_mqm/item_results.jsonl")
    if len(automated_items) != 25 or len({row.get("packet_id") for row in automated_items}) != 25:
        errors.append("P06 does not account for exactly 25 unique fixed items")
    agent_items = _load_jsonl(inputs_root / "agent_proxy/adjudicated_items.jsonl")
    tasks = _load_json(inputs_root / "agent_proxy/tasks.json").get("tasks", [])
    if len(tasks) != 790 or len(agent_items) != 790:
        errors.append("P07 fixed Agent task accounting is incomplete")

    errors.extend(verify_review_results(inputs_root / "agent_proxy"))
    errors.extend(_verify_agent_raw_recalculation(inputs_root))
    errors.extend(verify_capability(inputs_root / "capability/capability_matrix.json"))
    errors.extend(verify_pathology(inputs_root / "pathology"))
    if _load_json(output_root / "agent_agreement.json") != expected["agreement"]:
        errors.append("agent_agreement.json is not reproducible from locked Agent and automated inputs")
    if _load_json(output_root / "run_summary.json") != expected["summary"]:
        errors.append("run_summary.json is not reproducible")
    if (output_root / "evaluation_report.md").read_text(encoding="utf-8") != expected["report"]:
        errors.append("evaluation_report.md is not reproducible")

    report = (output_root / "evaluation_report.md").read_text(encoding="utf-8")
    for forbidden in ("human reviewer", "human rating", "人工评审", "人工评分"):
        if forbidden.casefold() in report.casefold():
            errors.append(f"report mislabels Agent proxy source: {forbidden}")
    guards = summary.get("guards", {})
    required_false = (
        "historical_translations_read", "historical_translations_inventoried",
        "paired_delta_generated", "baseline_ranking_generated",
        "cross_system_or_causal_claims", "leave_one_journal_executed",
        "atomic_results_modified", "n_a_treated_as_zero",
    )
    if any(guards.get(key) is not False for key in required_false):
        errors.append("single-arm/no-mutation guards are incomplete")
    if guards.get("automated_and_agent_sources_separate") is not True:
        errors.append("automated GPT-4o and Agent proxy sources are not separated")
    return errors


__all__ = ["FINAL_FILES", "build_final_data", "verify_final", "write_final_aggregation"]

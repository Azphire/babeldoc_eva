"""Human seam parsing and deterministic continuity metrics for E01."""

from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Any

from . import atomic_result
from .pdf_metrics import extract_pdf_text_pages


def normalize_layout_text(value: str, english: bool = False) -> str:
    normalized = " ".join(
        unicodedata.normalize("NFKC", value).replace("\u00ad", "").split()
    )
    return normalized.casefold() if english else normalized


def seam_output_completeness(
    required_members: list[str], present_members: list[str] | set[str]
) -> tuple[int, int, int]:
    """Return complete flag, present numerator, and fixed member denominator."""
    required = list(dict.fromkeys(str(value) for value in required_members))
    present = {str(value) for value in present_members}
    numerator = sum(value in present for value in required)
    denominator = len(required)
    return int(denominator > 0 and numerator == denominator), numerator, denominator


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _documents(payload: dict[str, Any]) -> list[dict[str, Any]]:
    documents = payload.get("documents", [])
    if isinstance(documents, dict):
        return [
            {"document_id": key, **value}
            for key, value in documents.items()
            if isinstance(value, dict)
        ]
    return [value for value in documents if isinstance(value, dict)]


def _document_id(document: dict[str, Any]) -> str:
    value = document.get("document_id", document.get("sample", document.get("id")))
    if value is None:
        raise ValueError("document is missing document_id/sample/id")
    return str(value)


def _resolve_path(value: str, base: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base / path).resolve()


def _members(value: dict[str, Any]) -> list[str]:
    direct = value.get("members", value.get("member_ids"))
    if isinstance(direct, list):
        return [
            str(item.get("id", item.get("member_id")))
            if isinstance(item, dict)
            else str(item)
            for item in direct
            if not isinstance(item, dict)
            or item.get("id", item.get("member_id")) is not None
        ]
    pairs = (
        ("left_member", "right_member"),
        ("before", "after"),
        ("tail", "head"),
        ("source_tail", "source_head"),
        ("left", "right"),
    )
    for left_key, right_key in pairs:
        if value.get(left_key) is not None and value.get(right_key) is not None:
            return [str(value[left_key]), str(value[right_key])]
    return []


def _positive(value: dict[str, Any]) -> bool | None:
    for key in ("positive", "continues", "link"):
        if isinstance(value.get(key), bool):
            return bool(value[key])
    return None


def _canonical_seam(
    document_id: str, value: dict[str, Any], kind: str, fallback_id: str
) -> dict[str, Any]:
    return {
        "document_id": document_id,
        "item_id": str(value.get("item_id", value.get("id", fallback_id))),
        "kind": str(value.get("kind", kind)),
        "positive": _positive(value),
        "members": _members(value),
        "target_members": [
            str(item)
            for item in value.get(
                "target_members", value.get("expected_targets", [])
            )
        ],
        "target_break": value.get("target_break"),
        "raw": value,
    }


def parse_seam_items(source_lock: dict[str, Any]) -> list[dict[str, Any]]:
    """Parse canonical seams plus human page/column label shapes."""
    seams: list[dict[str, Any]] = []

    def add_collection(document_id: str, values: Any, kind: str) -> None:
        if isinstance(values, dict):
            iterable = [
                ({"item_id": key, **item} if isinstance(item, dict) else None)
                for key, item in values.items()
            ]
        elif isinstance(values, list):
            iterable = values
        else:
            iterable = []
        for index, item in enumerate(iterable):
            if isinstance(item, dict):
                seams.append(
                    _canonical_seam(document_id, item, kind, f"{kind}:{index + 1}")
                )

    for document in _documents(source_lock):
        document_id = _document_id(document)
        add_collection(document_id, document.get("seams"), "seam")
        add_collection(
            document_id,
            document.get("page_boundaries", document.get("page_seams")),
            "page",
        )
        add_collection(
            document_id,
            document.get("column_boundaries", document.get("column_pairs")),
            "column",
        )

    for key, kind in (
        ("page_boundaries", "page"),
        ("page_seams", "page"),
        ("column_boundaries", "column"),
        ("column_pairs", "column"),
        ("seams", "seam"),
    ):
        top_level = source_lock.get(key)
        if isinstance(top_level, dict):
            for document_id, values in top_level.items():
                if isinstance(values, (dict, list)):
                    add_collection(str(document_id).removesuffix(".pdf"), values, kind)
        elif isinstance(top_level, list):
            grouped: dict[str, list[dict[str, Any]]] = {}
            for item in top_level:
                if not isinstance(item, dict):
                    continue
                document_id = item.get("document_id", item.get("sample"))
                if document_id is not None:
                    grouped.setdefault(str(document_id).removesuffix(".pdf"), []).append(
                        item
                    )
            for document_id, values in grouped.items():
                add_collection(document_id, values, kind)

    unique: dict[tuple[str, str, str], dict[str, Any]] = {}
    for seam in seams:
        unique[(seam["document_id"], seam["kind"], seam["item_id"])] = seam
    return list(unique.values())


def _load_optional(value: Any, base: Path) -> Any:
    if isinstance(value, str):
        return _read_json(_resolve_path(value, base))
    return value


def _member_unit_map(tracking: Any) -> dict[str, str]:
    if not isinstance(tracking, dict):
        return {}
    direct = tracking.get("member_to_unit")
    if isinstance(direct, dict):
        return {str(key): str(value) for key, value in direct.items()}
    units = tracking.get("translation_units", tracking.get("units", []))
    result: dict[str, str] = {}
    if isinstance(units, dict):
        units = [
            {"unit_id": key, **value}
            for key, value in units.items()
            if isinstance(value, dict)
        ]
    for index, unit in enumerate(units if isinstance(units, list) else []):
        if not isinstance(unit, dict):
            continue
        unit_id = str(unit.get("unit_id", unit.get("id", index)))
        for member in unit.get("member_ids", unit.get("members", [])):
            if isinstance(member, dict):
                member = member.get("member_id", member.get("id"))
            if member is not None:
                result[str(member)] = unit_id
    return result


def _present_member_ids(arm_document: dict[str, Any], tracking: Any) -> set[str]:
    values = arm_document.get("member_outputs", arm_document.get("outputs"))
    present: set[str] = set()
    if isinstance(values, dict):
        present.update(str(key) for key, value in values.items() if str(value).strip())
    if isinstance(tracking, dict):
        tracked_outputs = tracking.get("member_outputs")
        if isinstance(tracked_outputs, dict):
            present.update(
                str(key) for key, value in tracked_outputs.items() if str(value).strip()
            )
    return present


def _target_text(arm_document: dict[str, Any], base: Path) -> str:
    value = arm_document.get("target_text")
    if isinstance(value, str):
        return value
    pages = arm_document.get("target_pages")
    if isinstance(pages, list):
        return "\n".join(str(item) for item in pages)
    pdf = arm_document.get("target_pdf", arm_document.get("translated_pdf"))
    if isinstance(pdf, str):
        return "\n".join(extract_pdf_text_pages(_resolve_path(pdf, base)))
    return ""


def evaluate_continuity(
    source_lock_path: Path, arm_manifest_path: Path
) -> list[dict[str, Any]]:
    source_lock = _read_json(source_lock_path)
    arm_manifest = _read_json(arm_manifest_path)
    if arm_manifest.get("arm", "gpt4o_terms") != "gpt4o_terms":
        raise ValueError("arm manifest must declare arm=gpt4o_terms")
    arm_documents = {_document_id(item): item for item in _documents(arm_manifest)}
    directions: dict[str, str] = {}
    for document in _documents(source_lock):
        document_id = _document_id(document)
        direction = document.get("direction")
        if direction is None and document.get("source_lang") and document.get("target_lang"):
            direction = f"{document['source_lang']}->{document['target_lang']}"
        if direction is not None:
            directions[document_id] = str(direction)
    results: list[dict[str, Any]] = []
    for seam in parse_seam_items(source_lock):
        document_id = seam["document_id"]
        item_id = seam["item_id"]
        arm_document = arm_documents.get(document_id, {})
        tracking = _load_optional(
            arm_document.get("tracking"), arm_manifest_path.parent
        )
        if seam["positive"] is not True:
            status = "N_A_NO_CASE" if seam["positive"] is False else "NOT_EVALUABLE"
            reason = (
                "negative seam does not require joint translation"
                if seam["positive"] is False
                else "human seam label is indeterminate"
            )
            for metric in ("seam.capture", "seam.output_completeness"):
                results.append(
                    atomic_result(metric, document_id, item_id, status, reason=reason)
                )
        else:
            member_ids = seam["members"]
            unit_map = _member_unit_map(tracking)
            if tracking is None:
                results.append(
                    atomic_result(
                        "seam.capture",
                        document_id,
                        item_id,
                        "N_A_UNSUPPORTED",
                        reason="upstream tracking sidecar is absent",
                    )
                )
            elif len(member_ids) < 2 or any(
                member not in unit_map for member in member_ids
            ):
                results.append(
                    atomic_result(
                        "seam.capture",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="tracking does not uniquely map all seam members",
                        evidence={
                            "members": len(member_ids),
                            "mapped_members": sum(member in unit_map for member in member_ids),
                        },
                    )
                )
            else:
                capture = int(len({unit_map[member] for member in member_ids}) == 1)
                results.append(
                    atomic_result(
                        "seam.capture",
                        document_id,
                        item_id,
                        "SCORED",
                        capture,
                        evidence={"numerator": capture, "denominator": 1},
                    )
                )

            present = _present_member_ids(arm_document, tracking)
            required = member_ids
            if required and present:
                complete, numerator, denominator = seam_output_completeness(
                    required, present
                )
                results.append(
                    atomic_result(
                        "seam.output_completeness",
                        document_id,
                        item_id,
                        "SCORED",
                        complete,
                        evidence={
                            "present_members": numerator,
                            "required_members": denominator,
                            "numerator": numerator,
                            "denominator": denominator,
                        },
                    )
                )
            elif seam["target_members"]:
                target_text = normalize_layout_text(_target_text(arm_document, arm_manifest_path.parent))
                matches = [
                    normalize_layout_text(value) in target_text
                    for value in seam["target_members"]
                ]
                numerator = sum(matches)
                denominator = len(matches)
                complete = int(numerator == denominator)
                results.append(
                    atomic_result(
                        "seam.output_completeness",
                        document_id,
                        item_id,
                        "SCORED",
                        complete,
                        evidence={
                            "present_members": numerator,
                            "required_members": denominator,
                            "numerator": numerator,
                            "denominator": denominator,
                        },
                    )
                )
            else:
                results.append(
                    atomic_result(
                        "seam.output_completeness",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="no member-level target output is inspectable",
                    )
                )

        if seam["kind"] in {"page", "column"}:
            metric = (
                "mid_unit_page_break_rate"
                if seam["kind"] == "page"
                else "mid_unit_column_break_rate"
            )
            target_break = seam["target_break"]
            boundary_breaks = arm_document.get("boundary_breaks", {})
            if target_break is None and isinstance(boundary_breaks, dict):
                target_break = boundary_breaks.get(item_id)
            if not isinstance(target_break, bool):
                results.append(
                    atomic_result(
                        metric,
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="final boundary break cannot be uniquely determined",
                    )
                )
            else:
                broken_mid_unit = int(seam["positive"] is True and target_break)
                results.append(
                    atomic_result(
                        metric,
                        document_id,
                        item_id,
                        "SCORED",
                        broken_mid_unit,
                        evidence={
                            "numerator": broken_mid_unit,
                            "denominator": 1,
                            "human_continuation": seam["positive"],
                            "target_break": target_break,
                        },
                    )
                )
    for result in results:
        direction = directions.get(result["document_id"])
        if direction is not None:
            result["evidence"].setdefault("direction", direction)
    return results


__all__ = [
    "evaluate_continuity",
    "normalize_layout_text",
    "parse_seam_items",
    "seam_output_completeness",
]

"""P05 single-arm deterministic evaluation orchestration.

This module adapts the frozen P03 directory and the P04 run manifest to the
small evaluator functions built in P02.  It deliberately knows only the new
``gpt4o_terms`` arm; historical outputs are outside its input vocabulary.
"""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from . import ARM, atomic_result
from .aggregate import aggregate_results, validate_results
from .pdf_metrics import evaluate_pdf_manifests, extract_pdf_text_pages
from .terminology import ltcr_pair_counts, normalize_term_text

EXPECTED_DOCUMENTS = 12
EXPECTED_PAGE_SEAMS = 73
EXPECTED_POSITIVE_PAGE_SEAMS = 9
EXPECTED_NEGATIVE_PAGE_SEAMS = 64
EXPECTED_COLUMN_BOUNDARIES = 24
EXPECTED_CONTINUE_COLUMNS = 16
EXPECTED_TERMS = 107
EXPECTED_OCCURRENCES = 293

PDF_METRIC_PREFIXES = (
    "layout.",
    "conservation.",
    "text_layer.",
    "defects.",
    "pdf.",
)
CONTINUITY_METRIC_PREFIXES = ("seam.", "mid_unit_")
TERM_METRIC_PREFIXES = ("glossary.", "ltcr.")


def _read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _normalize(value: Any, *, english: bool = False) -> str:
    text = " ".join(
        unicodedata.normalize("NFKC", str(value)).replace("\u00ad", "").split()
    )
    return text.casefold() if english else text


def _strip_tags(value: str) -> str:
    return re.sub(r"<[^>]+>", "", value)


def _match_key(value: Any) -> str:
    """Remove layout-only spacing/punctuation for deterministic span alignment."""
    normalized = unicodedata.normalize("NFKC", str(value)).replace("\u00ad", "").casefold()
    return "".join(character for character in normalized if character.isalnum())


def _text_matches(left: Any, right: Any) -> bool:
    left_key = _match_key(left)
    right_key = _match_key(right)
    if min(len(left_key), len(right_key)) < 8:
        return bool(left_key and left_key == right_key)
    return left_key in right_key or right_key in left_key


def _repo_root(source_lock: Path) -> Path:
    current = source_lock.resolve()
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    raise ValueError("source lock is not inside the repository")


def _validate_arm(arms: list[str]) -> None:
    flattened = [item for value in arms for item in value.split(",") if item]
    if flattened != [ARM]:
        raise ValueError(f"P05 permits only --arms {ARM}")


def _path_from_repo(value: str, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _frozen(source_lock: Path, filename: str, field: str) -> list[dict[str, Any]]:
    payload = _read_json(source_lock / filename)
    values = payload.get(field, [])
    if not isinstance(values, list):
        raise ValueError(f"{filename}.{field} must be an array")
    return [value for value in values if isinstance(value, dict)]


def _documents(source_lock: Path) -> list[dict[str, Any]]:
    documents = _frozen(source_lock, "documents.json", "documents")
    if len(documents) != EXPECTED_DOCUMENTS:
        raise ValueError(
            f"source lock has {len(documents)} documents; expected {EXPECTED_DOCUMENTS}"
        )
    return documents


def _run_samples(root: Path) -> dict[str, dict[str, Any]]:
    path = root / ".runtime/e01/translation/run_manifest.json"
    payload = _read_json(path)
    if payload.get("arm") != "gpt4o_terms_once_v1":
        raise ValueError("P04 run manifest is not the approved once_v1 arm")
    samples = payload.get("samples", [])
    if not isinstance(samples, list):
        raise ValueError("P04 run manifest samples must be an array")
    result = {
        str(sample["sample_id"]): sample
        for sample in samples
        if isinstance(sample, dict) and sample.get("sample_id") is not None
    }
    if len(result) != EXPECTED_DOCUMENTS:
        raise ValueError(
            f"P04 run manifest has {len(result)} samples; expected {EXPECTED_DOCUMENTS}"
        )
    return result


def _tracking_path(sample: dict[str, Any], root: Path) -> Path | None:
    values = sample.get("tracking_sidecars")
    if not isinstance(values, list) or len(values) != 1:
        return None
    return _path_from_repo(str(values[0]), root)


def _target_path(sample: dict[str, Any], root: Path) -> Path | None:
    value = sample.get("output_pdf")
    return _path_from_repo(str(value), root) if value else None


def _load_tracking(sample: dict[str, Any], root: Path) -> dict[str, Any] | None:
    path = _tracking_path(sample, root)
    if path is None or not path.is_file():
        return None
    try:
        return _read_json(path)
    except (OSError, ValueError, json.JSONDecodeError):
        return None


def _page_tracking_records(tracking: dict[str, Any] | None) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not isinstance(tracking, dict):
        return records
    groups = tracking.get("page", [])
    if not isinstance(groups, list):
        return records
    for page, group in enumerate(groups, start=1):
        if not isinstance(group, dict) or not isinstance(group.get("paragraph"), list):
            continue
        for index, record in enumerate(group["paragraph"], start=1):
            if isinstance(record, dict):
                records.append({**record, "_page": page, "_index": index})
    return records


def _record_identity(record: dict[str, Any]) -> tuple[str, str, str]:
    return (
        str(record.get("multi_paragraph_id", "")),
        str(record.get("multi_paragraph_index", "")),
        _normalize(record.get("pdf_unicode", record.get("input", ""))),
    )


def _paragraph_maps(
    source_lock: Path, document_id: str, tracking: dict[str, Any] | None
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    assets = _frozen(source_lock, "assets.json", "page_assets")
    source_paragraphs = {
        str(paragraph["paragraph_id"]): paragraph
        for page in assets
        if page.get("document_id") == document_id
        for paragraph in page.get("paragraphs", [])
        if isinstance(paragraph, dict) and paragraph.get("paragraph_id") is not None
    }
    tracked_by_page: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for record in _page_tracking_records(tracking):
        tracked_by_page[int(record["_page"])].append(record)
    mapped: dict[str, dict[str, Any]] = {}
    for paragraph_id, paragraph in source_paragraphs.items():
        page = int(paragraph.get("page", 0))
        source_text = paragraph.get("text_nfkc", paragraph.get("text", ""))
        candidates = [
            record
            for record in tracked_by_page.get(page, [])
            if _text_matches(
                record.get("pdf_unicode", record.get("input", "")), source_text
            )
        ]
        if len(candidates) == 1:
            mapped[paragraph_id] = candidates[0]
    return source_paragraphs, mapped


def _direction(document: dict[str, Any]) -> str:
    return str(
        document.get("direction")
        or f"{document.get('source_lang', '')}->{document.get('target_lang', '')}"
    )


def _tracking_summary(
    source_lock: Path, document: dict[str, Any], tracking: dict[str, Any] | None
) -> dict[str, Any] | None:
    if tracking is None:
        return None
    document_id = str(document["document_id"])
    source_paragraphs, mapped = _paragraph_maps(source_lock, document_id, tracking)
    records: list[dict[str, Any]] = []
    for paragraph_id, paragraph in sorted(source_paragraphs.items()):
        record = mapped.get(paragraph_id)
        target_ids = [f"raw:{paragraph_id}"] if record and str(record.get("output", "")).strip() else []
        records.append(
            {
                "source_id": paragraph_id,
                "source_text": paragraph.get("text_nfkc", paragraph.get("text", "")),
                "target_ids": target_ids,
                "raw_output": record.get("output") if record else None,
                "source_page": paragraph.get("page"),
            }
        )
    return {"source_to_translation": records}


def _reading_order_cases(
    source_lock: Path, document_id: str, mapped: dict[str, dict[str, Any]]
) -> list[dict[str, Any]]:
    pages = _frozen(source_lock, "reading_order.json", "pages")
    cases: list[dict[str, Any]] = []
    for page in pages:
        if page.get("document_id") != document_id:
            continue
        page_number = int(page.get("page", 0))
        for index, edge in enumerate(page.get("edges", []), start=1):
            if not isinstance(edge, dict):
                continue
            before_id = str(edge.get("from", ""))
            after_id = str(edge.get("to", ""))
            before = mapped.get(before_id)
            after = mapped.get(after_id)
            cases.append(
                {
                    "item_id": f"reading:{document_id}:p{page_number}:{index:03d}",
                    "page": page_number,
                    "before": before_id,
                    "after": after_id,
                    "target_before": _strip_tags(str(before.get("output", ""))) if before else "",
                    "target_after": _strip_tags(str(after.get("output", ""))) if after else "",
                }
            )
    return cases


def _formula_cases(source_lock: Path, document_id: str) -> list[dict[str, Any]]:
    assets = _frozen(source_lock, "assets.json", "page_assets")
    cases: list[dict[str, Any]] = []
    for page in assets:
        if page.get("document_id") != document_id:
            continue
        for index, value in enumerate(page.get("formula_placeholder_candidates", []), start=1):
            if not isinstance(value, dict):
                continue
            token = value.get("text", value.get("token", value.get("source")))
            if token:
                cases.append(
                    {
                        **value,
                        "item_id": str(
                            value.get(
                                "item_id",
                                f"formula:{document_id}:p{page.get('page')}:{index:03d}",
                            )
                        ),
                        "page": int(page.get("page", 0)),
                        "token": str(token),
                    }
                )
    return cases


def _grid_cases(source_lock: Path, document_id: str) -> list[dict[str, Any]]:
    pages = _frozen(source_lock, "pages.json", "pages")
    cases: list[dict[str, Any]] = []
    for page in pages:
        if page.get("document_id") != document_id:
            continue
        candidate = page.get("base_grid_candidate")
        if isinstance(candidate, dict):
            cases.append(
                {
                    "item_id": f"page:{page.get('page')}",
                    "page": int(page.get("page", 0)),
                    "unique": False,
                    "count": int(candidate.get("column_count_candidate", 0)),
                    "boundaries": [],
                    "occupancy": None,
                }
            )
    return cases


def _build_pdf_manifests(
    source_lock: Path, root: Path
) -> tuple[dict[str, Any], dict[str, Any], dict[str, dict[str, Any]]]:
    samples = _run_samples(root)
    source_documents: list[dict[str, Any]] = []
    arm_documents: list[dict[str, Any]] = []
    evidence: dict[str, dict[str, Any]] = {}
    for document in _documents(source_lock):
        document_id = str(document["document_id"])
        sample = samples.get(document_id, {})
        tracking = _load_tracking(sample, root)
        source_paragraphs, mapped = _paragraph_maps(source_lock, document_id, tracking)
        source_path = _path_from_repo(str(document["source_pdf"]), root)
        target_path = _target_path(sample, root)
        source_documents.append(
            {
                **document,
                "source_pdf": str(source_path),
                "formula_placeholders": _formula_cases(source_lock, document_id),
                "reading_order": _reading_order_cases(source_lock, document_id, mapped),
                "primary_grids": _grid_cases(source_lock, document_id),
            }
        )
        arm_documents.append(
            {
                "document_id": document_id,
                "target_pdf": str(target_path) if target_path else None,
                "tracking": _tracking_summary(source_lock, document, tracking),
                "primary_grids": {},
            }
        )
        evidence[document_id] = {
            "source_path": source_path,
            "target_path": target_path,
            "source_paragraphs": source_paragraphs,
            "mapped": mapped,
        }
    return (
        {"schema_version": 1, "documents": source_documents},
        {"schema_version": 1, "arm": ARM, "documents": arm_documents},
        evidence,
    )


def _page_number(item_id: str) -> int | None:
    match = re.match(r"page:(\d+)", item_id)
    return int(match.group(1)) if match else None


def _page_rectangles(path: Path | None) -> list[list[float]]:
    if path is None or not path.is_file():
        return []
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    document = pymupdf.open(path)
    try:
        return [[float(v) for v in page.rect] for page in document]
    finally:
        document.close()


def _augment_pdf_evidence(
    records: list[dict[str, Any]],
    source_documents: list[dict[str, Any]],
    evidence: dict[str, dict[str, Any]],
) -> None:
    directions = {
        str(document["document_id"]): _direction(document)
        for document in source_documents
    }
    rectangles = {
        document_id: (
            _page_rectangles(value.get("source_path")),
            _page_rectangles(value.get("target_path")),
        )
        for document_id, value in evidence.items()
    }
    source_rows = {
        document_id: {
            paragraph_id: {
                "source_text": paragraph.get("text_nfkc", paragraph.get("text", "")),
                "raw_output": value.get("mapped", {}).get(paragraph_id, {}).get("output"),
                "source_page": paragraph.get("page"),
            }
            for paragraph_id, paragraph in value.get("source_paragraphs", {}).items()
        }
        for document_id, value in evidence.items()
    }
    case_details: dict[tuple[str, str], dict[str, Any]] = {}
    for document in source_documents:
        document_id = str(document["document_id"])
        for value in document.get("formula_placeholders", []):
            if isinstance(value, dict):
                case_details[(document_id, str(value.get("item_id")))] = {
                    "source_page": value.get("page"),
                    "target_page": value.get("target_page", value.get("page")),
                    "source_token": value.get("token"),
                }
        for value in document.get("reading_order", []):
            if isinstance(value, dict):
                case_details[(document_id, str(value.get("item_id")))] = {
                    "source_page": value.get("page"),
                    "target_page": value.get("target_page", value.get("page")),
                    "target_before": value.get("target_before"),
                    "target_after": value.get("target_after"),
                }
    for record in records:
        document_id = record["document_id"]
        item_id = record["item_id"]
        ev = record["evidence"]
        ev.setdefault("direction", directions.get(document_id, "unspecified"))
        page = _page_number(item_id)
        if page is not None:
            source_rects, target_rects = rectangles.get(document_id, ([], []))
            ev.setdefault("source_page", page if page <= len(source_rects) else None)
            ev.setdefault("target_page", page if page <= len(target_rects) else None)
            ev.setdefault(
                "source_page_bbox", source_rects[page - 1] if page <= len(source_rects) else None
            )
            ev.setdefault(
                "target_page_bbox", target_rects[page - 1] if page <= len(target_rects) else None
            )
        if record["metric_id"] == "conservation.source_to_translation":
            ev.update(source_rows.get(document_id, {}).get(item_id, {}))
        if (document_id, item_id) in case_details:
            for key, value in case_details[(document_id, item_id)].items():
                ev.setdefault(key, value)


def _result_path(output_dir: Path) -> Path:
    return output_dir / "item_results.jsonl"


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        return []
    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number} is not an object")
        records.append(value)
    return records


def _write_jsonl(path: Path, records: Iterable[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    ordered = sorted(
        records,
        key=lambda value: (
            value["metric_id"],
            value["document_id"],
            value["item_id"],
        ),
    )
    path.write_text(
        "".join(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n" for value in ordered),
        encoding="utf-8",
    )


def _domain_match(metric_id: str, domain: str) -> bool:
    prefixes = {
        "pdf": PDF_METRIC_PREFIXES,
        "continuity": CONTINUITY_METRIC_PREFIXES,
        "term": TERM_METRIC_PREFIXES,
    }[domain]
    return metric_id.startswith(prefixes)


def _write_summaries(output_dir: Path, records: list[dict[str, Any]]) -> None:
    rows = aggregate_results(records)
    _write_json(
        output_dir / "metric_rows.json",
        {"schema_version": 1, "arm": ARM, "rows": rows},
    )
    failures = [
        value
        for value in records
        if value["status"] in {"N_A_UNSUPPORTED", "NOT_EVALUABLE", "RUNTIME_FAILED"}
    ]
    _write_json(
        output_dir / "data_failures.json",
        {"schema_version": 1, "arm": ARM, "failures": failures},
    )
    status_counts = Counter(value["status"] for value in records)
    metric_counts: dict[str, Counter[str]] = defaultdict(Counter)
    document_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for value in records:
        metric_counts[value["metric_id"]][value["status"]] += 1
        document_counts[value["document_id"]][value["status"]] += 1
    _write_json(
        output_dir / "coverage_summary.json",
        {
            "schema_version": 1,
            "arm": ARM,
            "atomic_items": len(records),
            "status_counts": dict(sorted(status_counts.items())),
            "by_metric": {
                key: dict(sorted(value.items())) for key, value in sorted(metric_counts.items())
            },
            "by_document": {
                key: dict(sorted(value.items())) for key, value in sorted(document_counts.items())
            },
        },
    )


def _replace_domain(
    output_dir: Path, domain: str, new_records: list[dict[str, Any]]
) -> None:
    existing = [
        value
        for value in _load_jsonl(_result_path(output_dir))
        if not _domain_match(value.get("metric_id", ""), domain)
    ]
    combined = existing + new_records
    _write_jsonl(_result_path(output_dir), combined)
    _write_summaries(output_dir, combined)


def run_pdf_evaluation(source_lock: Path, arms: list[str], output_dir: Path) -> None:
    _validate_arm(arms)
    source_lock = source_lock.resolve()
    root = _repo_root(source_lock)
    source_manifest, arm_manifest, evidence = _build_pdf_manifests(source_lock, root)
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="e01-p05-") as temporary:
        temporary_path = Path(temporary)
        source_path = temporary_path / "source.json"
        arm_path = temporary_path / "arm.json"
        _write_json(source_path, source_manifest)
        _write_json(arm_path, arm_manifest)
        records = evaluate_pdf_manifests(source_path, arm_path)
    _augment_pdf_evidence(records, source_manifest["documents"], evidence)
    _replace_domain(output_dir, "pdf", records)


def _group_records(
    tracking: dict[str, Any] | None, key: str
) -> list[list[dict[str, Any]]]:
    groups: list[list[dict[str, Any]]] = []
    if not isinstance(tracking, dict) or not isinstance(tracking.get(key), list):
        return groups
    for group in tracking[key]:
        if isinstance(group, dict) and isinstance(group.get("paragraph"), list):
            groups.append([value for value in group["paragraph"] if isinstance(value, dict)])
    return groups


def _member_paragraph_id(member: dict[str, Any]) -> str | None:
    value = member.get("paragraph_id", member.get("element_ref"))
    return str(value) if value is not None else None


def _boundary_members(item: dict[str, Any]) -> list[dict[str, Any]]:
    values = item.get("members", item.get("source_members", []))
    return [value for value in values if isinstance(value, dict)] if isinstance(values, list) else []


def _boundary_id(item: dict[str, Any]) -> str:
    value = item.get("seam_id", item.get("boundary_id", item.get("item_id")))
    if value is None:
        raise ValueError("boundary is missing an ID")
    return str(value)


def _boundary_analysis(
    item: dict[str, Any],
    mapped: dict[str, dict[str, Any]],
    tracking: dict[str, Any] | None,
    tracking_key: str,
) -> dict[str, Any]:
    members = _boundary_members(item)
    member_rows: list[dict[str, Any]] = []
    member_group_sets: list[set[int]] = []
    mapping_unique = bool(members)
    groups = _group_records(tracking, tracking_key)
    page_records = _page_tracking_records(tracking)
    for member in members:
        paragraph_id = _member_paragraph_id(member)
        source_text = member.get("source_text", "")
        source_key = _match_key(source_text)
        direct_matches = [
            (group_index, record)
            for group_index, group in enumerate(groups, start=1)
            for record in group
            if _text_matches(
                source_text, record.get("pdf_unicode", record.get("input", ""))
            )
        ]
        if direct_matches:
            best_distance = min(
                abs(
                    len(_match_key(record.get("pdf_unicode", record.get("input", ""))))
                    - len(source_key)
                )
                for _, record in direct_matches
            )
            direct_matches = [
                (group_index, record)
                for group_index, record in direct_matches
                if abs(
                    len(_match_key(record.get("pdf_unicode", record.get("input", ""))))
                    - len(source_key)
                )
                == best_distance
            ]
        direct_outputs = {
            str(record.get("output", ""))
            for _, record in direct_matches
            if str(record.get("output", "")).strip()
        }
        fallback_matches = [
            record
            for record in page_records
            if int(record.get("_page", 0))
            == int(member.get("page", item.get("page", 0)))
            if _text_matches(
                source_text, record.get("pdf_unicode", record.get("input", ""))
            )
        ]
        if fallback_matches:
            best_distance = min(
                abs(
                    len(_match_key(record.get("pdf_unicode", record.get("input", ""))))
                    - len(source_key)
                )
                for record in fallback_matches
            )
            fallback_matches = [
                record
                for record in fallback_matches
                if abs(
                    len(_match_key(record.get("pdf_unicode", record.get("input", ""))))
                    - len(source_key)
                )
                == best_distance
            ]
        fallback_outputs = {
            str(record.get("output", ""))
            for record in fallback_matches
            if str(record.get("output", "")).strip()
        }
        record = mapped.get(paragraph_id or "")
        if record is not None:
            fallback_outputs.add(str(record.get("output", "")))
        all_outputs = direct_outputs or fallback_outputs
        output = next(iter(all_outputs)) if len(all_outputs) == 1 else None
        member_groups = {index for index, _ in direct_matches}
        member_group_sets.append(member_groups)
        if output is None:
            mapping_unique = False
            member_rows.append(
                {
                    "role": member.get("role"),
                    "source_page": member.get("page", item.get("page")),
                    "source_text": member.get("source_text"),
                    "raw_target": None,
                    "raw_target_candidates": sorted(all_outputs),
                    "mapped": False,
                }
            )
            continue
        member_rows.append(
            {
                "role": member.get("role"),
                "source_page": member.get("page", item.get("page")),
                "source_text": source_text or (record.get("pdf_unicode") if record else None),
                "raw_target": output,
                "raw_target_candidates": sorted(all_outputs),
                "mapped": True,
            }
        )
    capture = None
    matching_groups: list[int] = []
    if tracking is not None and mapping_unique and len(member_rows) >= 2:
        if member_group_sets:
            matching_groups = sorted(set.intersection(*member_group_sets))
        capture = int(bool(matching_groups))
    return {
        "mapping_unique": mapping_unique and len(member_rows) >= 2,
        "members": member_rows,
        "capture": capture,
        "matching_groups": matching_groups,
        "output_present": [bool(str(row.get("raw_target") or "").strip()) for row in member_rows],
    }


def _blind_id(family: str, document_id: str, item_id: str) -> str:
    digest = hashlib.sha256(
        f"E01-P05-blind-v1|{family}|{document_id}|{item_id}".encode("utf-8")
    ).hexdigest()[:16]
    prefix = {"mqm": "MQM", "boundary": "BND", "term": "TRM", "page": "PGE"}.get(
        family, "PKT"
    )
    return f"E01-{prefix}-{digest}"


def _packet_root(output_dir: Path) -> Path:
    return output_dir.parent / "packets"


def _load_blind_map(packet_root: Path) -> dict[str, Any]:
    path = packet_root / "blind_map.json"
    if path.is_file():
        return _read_json(path)
    return {"schema_version": 1, "arm": ARM, "items": {}}


def _update_blind_map(packet_root: Path, values: dict[str, dict[str, Any]]) -> None:
    payload = _load_blind_map(packet_root)
    items = payload.setdefault("items", {})
    if not isinstance(items, dict):
        raise ValueError("blind_map.items must be an object")
    items.update(values)
    _write_json(packet_root / "blind_map.json", payload)


def _write_packet(path: Path, payload: dict[str, Any]) -> None:
    _write_json(path, payload)


def _write_continuity_packets(
    output_dir: Path,
    documents: dict[str, dict[str, Any]],
    analyses: dict[tuple[str, str], dict[str, Any]],
    positive_items: list[tuple[str, dict[str, Any]]],
    proxy_items: list[tuple[str, dict[str, Any], str]],
    samples: dict[str, dict[str, Any]],
    root: Path,
) -> None:
    packet_root = _packet_root(output_dir)
    mqm_dir = packet_root / "mqm"
    mqm_dir.mkdir(parents=True, exist_ok=True)
    blind_values: dict[str, dict[str, Any]] = {}
    expected_ids: set[str] = set()
    for kind, item in positive_items:
        document_id = str(item["document_id"])
        item_id = _boundary_id(item)
        packet_id = _blind_id("mqm", document_id, item_id)
        expected_ids.add(packet_id)
        analysis = analyses[(document_id, item_id)]
        direction = _direction(documents[document_id])
        source_language, target_language = direction.split("->", maxsplit=1)
        packet = {
            "schema_version": 1,
            "packet_id": packet_id,
            "family": "positive_seam_mqm",
            "boundary_kind": kind,
            "source_language": source_language,
            "target_language": target_language,
            "source_members": [
                {"role": row.get("role"), "text": row.get("source_text")}
                for row in analysis["members"]
            ],
            "target_members": [
                {
                    "role": row.get("role"),
                    "text": row.get("raw_target"),
                    "candidates": row.get("raw_target_candidates", []),
                }
                for row in analysis["members"]
            ],
        }
        _write_packet(mqm_dir / f"{packet_id}.json", packet)
        sample = samples[document_id]
        blind_values[packet_id] = {
            "family": "positive_seam_mqm",
            "arm": ARM,
            "document_id": document_id,
            "direction": direction,
            "source_item_id": item_id,
            "boundary_kind": kind,
            "source_pdf": str(_path_from_repo(documents[document_id]["source_pdf"], root)),
            "target_pdf": str(_target_path(sample, root)),
        }
    for stale in mqm_dir.glob("*.json"):
        if stale.stem not in expected_ids:
            stale.unlink()

    boundary_dir = packet_root / "agent_proxy" / "boundary"
    boundary_dir.mkdir(parents=True, exist_ok=True)
    expected_boundary_ids: set[str] = set()
    for kind, item, reason in proxy_items:
        document_id = str(item["document_id"])
        item_id = _boundary_id(item)
        packet_id = _blind_id("boundary", document_id, item_id)
        expected_boundary_ids.add(packet_id)
        analysis = analyses[(document_id, item_id)]
        packet = {
            "schema_version": 1,
            "packet_id": packet_id,
            "family": "boundary_alignment",
            "boundary_kind": kind,
            "reason": reason,
            "source_members": [
                {"role": row.get("role"), "text": row.get("source_text")}
                for row in analysis["members"]
            ],
            "target_candidates": [
                {
                    "role": row.get("role"),
                    "text": row.get("raw_target"),
                    "candidates": row.get("raw_target_candidates", []),
                }
                for row in analysis["members"]
                if row.get("raw_target") is not None
                or row.get("raw_target_candidates")
            ],
        }
        _write_packet(boundary_dir / f"{packet_id}.json", packet)
        blind_values[packet_id] = {
            "family": "boundary_alignment",
            "arm": ARM,
            "document_id": document_id,
            "direction": _direction(documents[document_id]),
            "source_item_id": item_id,
            "boundary_kind": kind,
        }
    for stale in boundary_dir.glob("*.json"):
        if stale.stem not in expected_boundary_ids:
            stale.unlink()
    _update_blind_map(packet_root, blind_values)


def run_continuity_evaluation(
    source_lock: Path, arms: list[str], output_dir: Path
) -> None:
    _validate_arm(arms)
    source_lock = source_lock.resolve()
    root = _repo_root(source_lock)
    documents_list = _documents(source_lock)
    documents = {str(value["document_id"]): value for value in documents_list}
    samples = _run_samples(root)
    page_seams = _frozen(source_lock, "seams.json", "seams")
    columns = _frozen(source_lock, "column_boundaries.json", "column_boundaries")
    results: list[dict[str, Any]] = []
    analyses: dict[tuple[str, str], dict[str, Any]] = {}
    positive_items: list[tuple[str, dict[str, Any]]] = []
    proxy_items: list[tuple[str, dict[str, Any], str]] = []
    by_document: dict[str, tuple[dict[str, Any] | None, dict[str, dict[str, Any]]]] = {}
    for document_id, document in documents.items():
        tracking = _load_tracking(samples.get(document_id, {}), root)
        _, mapped = _paragraph_maps(source_lock, document_id, tracking)
        by_document[document_id] = (tracking, mapped)

    for kind, values, tracking_key in (
        ("page", page_seams, "cross_page"),
        ("column", columns, "cross_column"),
    ):
        for item in values:
            document_id = str(item["document_id"])
            item_id = _boundary_id(item)
            document = documents[document_id]
            direction = _direction(document)
            tracking, mapped = by_document[document_id]
            analysis = _boundary_analysis(item, mapped, tracking, tracking_key)
            analyses[(document_id, item_id)] = analysis
            positive = bool(item.get("positive", item.get("continues", False)))
            common = {
                "direction": direction,
                "boundary_kind": kind,
                "source_pages": sorted(
                    {
                        int(row["source_page"])
                        for row in analysis["members"]
                        if row.get("source_page") is not None
                    }
                ),
                "members": analysis["members"],
                "matching_tracking_groups": analysis["matching_groups"],
            }
            if positive:
                positive_items.append((kind, item))
                if tracking is None:
                    capture_result = atomic_result(
                        "seam.capture",
                        document_id,
                        item_id,
                        "N_A_UNSUPPORTED",
                        reason="upstream tracking sidecar is absent",
                        evidence=common,
                    )
                elif not analysis["mapping_unique"] or analysis["capture"] is None:
                    capture_result = atomic_result(
                        "seam.capture",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="tracking does not uniquely map all boundary members",
                        evidence=common,
                    )
                    proxy_items.append((kind, item, "non_unique_tracking_alignment"))
                else:
                    score = int(analysis["capture"])
                    capture_result = atomic_result(
                        "seam.capture",
                        document_id,
                        item_id,
                        "SCORED",
                        score,
                        evidence={**common, "numerator": score, "denominator": 1},
                    )
                results.append(capture_result)

                present = analysis["output_present"]
                if analysis["mapping_unique"] and len(present) >= 2:
                    numerator = sum(present)
                    denominator = len(present)
                    complete = int(numerator == denominator)
                    results.append(
                        atomic_result(
                            "seam.output_completeness",
                            document_id,
                            item_id,
                            "SCORED",
                            complete,
                            evidence={
                                **common,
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
                            reason="member-level raw outputs are not uniquely inspectable",
                            evidence=common,
                        )
                    )

                break_metric = (
                    "mid_unit_page_break_rate"
                    if kind == "page"
                    else "mid_unit_column_break_rate"
                )
                if analysis["capture"] is None:
                    results.append(
                        atomic_result(
                            break_metric,
                            document_id,
                            item_id,
                            "NOT_EVALUABLE",
                            reason="deterministic boundary transition is not uniquely mapped",
                            evidence=common,
                        )
                    )
                else:
                    broken = 1 - int(analysis["capture"])
                    results.append(
                        atomic_result(
                            break_metric,
                            document_id,
                            item_id,
                            "SCORED",
                            broken,
                            evidence={
                                **common,
                                "human_continuation": True,
                                "translation_unit_break": bool(broken),
                                "numerator": broken,
                                "denominator": 1,
                            },
                        )
                    )
            else:
                if tracking is None:
                    status, value, reason = (
                        "N_A_UNSUPPORTED",
                        None,
                        "upstream tracking sidecar is absent",
                    )
                elif not analysis["mapping_unique"] or analysis["capture"] is None:
                    status, value, reason = (
                        "NOT_EVALUABLE",
                        None,
                        "negative boundary members are not uniquely mapped",
                    )
                    proxy_items.append((kind, item, "non_unique_negative_alignment"))
                else:
                    status, value, reason = "SCORED", int(analysis["capture"]), None
                evidence_value = dict(common)
                if status == "SCORED":
                    evidence_value.update({"numerator": value, "denominator": 1})
                results.append(
                    atomic_result(
                        "seam.negative_false_join",
                        document_id,
                        item_id,
                        status,
                        value,
                        reason=reason,
                        evidence=evidence_value,
                    )
                )
                if kind == "column":
                    results.append(
                        atomic_result(
                            "mid_unit_column_break_rate",
                            document_id,
                            item_id,
                            "N_A_NO_CASE",
                            reason="human boundary is not a continuing semantic unit",
                            evidence=common,
                        )
                    )

    _replace_domain(output_dir, "continuity", results)
    _write_continuity_packets(
        output_dir,
        documents,
        analyses,
        positive_items,
        proxy_items,
        samples,
        root,
    )


def _term_rows(source_lock: Path) -> list[dict[str, Any]]:
    return _frozen(source_lock, "term_decisions.json", "decision_rows")


def _occurrence_rows(source_lock: Path) -> list[dict[str, Any]]:
    return _frozen(source_lock, "term_occurrences.json", "occurrences")


def _prompt_delivered(record: dict[str, Any] | None) -> bool | None:
    if record is None:
        return None
    trackers = record.get("llm_translate_trackers")
    if not isinstance(trackers, list):
        return None
    source_text = _normalize(record.get("input", record.get("pdf_unicode", "")))
    prompts = [
        _normalize(value.get("input", ""))
        for value in trackers
        if isinstance(value, dict)
    ]
    return bool(source_text and any(source_text in prompt for prompt in prompts))


def _literal_count(text: str, token: str, *, english: bool) -> int:
    haystack = normalize_term_text(_strip_tags(text), english=english)
    needle = normalize_term_text(token, english=english)
    return haystack.count(needle) if needle else 0


def _final_term_evidence(
    target_path: Path | None, target: str, *, english: bool
) -> tuple[int | None, list[dict[str, Any]]]:
    if target_path is None or not target_path.is_file():
        return None, []
    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf
    document = pymupdf.open(target_path)
    evidence: list[dict[str, Any]] = []
    count = 0
    try:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text")
            page_count = _literal_count(text, target, english=english)
            count += page_count
            boxes = [[float(v) for v in rect] for rect in page.search_for(target)]
            if page_count or boxes:
                evidence.append(
                    {
                        "target_page": page_number,
                        "literal_count": page_count,
                        "target_bboxes": boxes,
                    }
                )
    finally:
        document.close()
    return count, evidence


def _term_packet(
    packet_root: Path,
    family: str,
    document: dict[str, Any],
    occurrence: dict[str, Any],
    source_paragraphs: dict[str, dict[str, Any]],
    raw_candidates: list[str],
    final_evidence: list[dict[str, Any]],
    reason: str,
    blind_values: dict[str, dict[str, Any]],
) -> None:
    document_id = str(document["document_id"])
    occurrence_id = str(occurrence["occurrence_id"])
    packet_id = _blind_id("term", document_id, f"{family}:{occurrence_id}")
    paragraphs = [
        source_paragraphs[value]
        for value in occurrence.get("paragraph_ids", [])
        if value in source_paragraphs
    ]
    payload = {
        "schema_version": 1,
        "packet_id": packet_id,
        "family": family,
        "reason": reason,
        "source_language": document.get("source_lang"),
        "target_language": document.get("target_lang"),
        "source_term": occurrence.get("source_span", {}).get("text"),
        "source_context": [value.get("text_nfkc", value.get("text")) for value in paragraphs],
        "raw_candidates": raw_candidates,
        "final_candidates": final_evidence,
    }
    directory = packet_root / "agent_proxy" / family
    _write_packet(directory / f"{packet_id}.json", payload)
    blind_values[packet_id] = {
        "family": family,
        "arm": ARM,
        "document_id": document_id,
        "direction": _direction(document),
        "source_item_id": occurrence_id,
        "term_id": occurrence.get("term_id"),
        "prescribed_translation": occurrence.get("prescribed_translation"),
    }


def run_term_evaluation(source_lock: Path, arms: list[str], output_dir: Path) -> None:
    _validate_arm(arms)
    source_lock = source_lock.resolve()
    root = _repo_root(source_lock)
    documents = {str(value["document_id"]): value for value in _documents(source_lock)}
    samples = _run_samples(root)
    terms = _term_rows(source_lock)
    occurrences = _occurrence_rows(source_lock)
    terms_by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    occurrences_by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for value in terms:
        terms_by_document[str(value["document_id"])].append(value)
    for value in occurrences:
        occurrences_by_document[str(value["document_id"])].append(value)
    results: list[dict[str, Any]] = []
    packet_root = _packet_root(output_dir)
    blind_values: dict[str, dict[str, Any]] = {}
    for family in ("term_alignment", "raw_variant", "final_variant"):
        directory = packet_root / "agent_proxy" / family
        if directory.is_dir():
            for stale in directory.glob("*.json"):
                stale.unlink()

    for document_id, document in documents.items():
        document_terms = terms_by_document.get(document_id, [])
        direction = _direction(document)
        if not document_terms:
            for metric in (
                "glossary.loader_delivery",
                "glossary.prompt_delivery",
                "glossary.raw_strict_compliance",
                "glossary.final_pdf_strict_compliance",
                "ltcr.cross_page",
                "ltcr.document",
            ):
                results.append(
                    atomic_result(
                        metric,
                        document_id,
                        "document",
                        "N_A_NO_CASE",
                        reason="source lock declares no human glossary term",
                        evidence={"direction": direction},
                    )
                )
            continue
        sample = samples.get(document_id, {})
        tracking = _load_tracking(sample, root)
        source_paragraphs, mapped = _paragraph_maps(source_lock, document_id, tracking)
        target_path = _target_path(sample, root)
        successful = sample.get("terminal_status") == "SUCCESS"
        argv = sample.get("argv_redacted", [])
        loader_path_present = "--glossary-files" in argv if isinstance(argv, list) else False
        glossary_hash = sample.get("glossary_sha256")
        term_by_id = {str(value["term_id"]): value for value in document_terms}

        for term in document_terms:
            term_id = str(term["term_id"])
            if successful and loader_path_present and glossary_hash:
                results.append(
                    atomic_result(
                        "glossary.loader_delivery",
                        document_id,
                        term_id,
                        "SCORED",
                        1,
                        evidence={
                            "direction": direction,
                            "loader_input_sha256": glossary_hash,
                            "process_terminal_status": sample.get("terminal_status"),
                            "numerator": 1,
                            "denominator": 1,
                        },
                    )
                )
            else:
                results.append(
                    atomic_result(
                        "glossary.loader_delivery",
                        document_id,
                        term_id,
                        "NOT_EVALUABLE",
                        reason="loader acceptance evidence is incomplete",
                        evidence={
                            "direction": direction,
                            "loader_argument_present": loader_path_present,
                            "loader_input_sha256": glossary_hash,
                        },
                    )
                )

        document_occurrences = occurrences_by_document.get(document_id, [])
        raw_groups: dict[tuple[str, tuple[str, ...]], list[dict[str, Any]]] = defaultdict(list)
        for occurrence in document_occurrences:
            raw_groups[
                (
                    str(occurrence["term_id"]),
                    tuple(str(value) for value in occurrence.get("paragraph_ids", [])),
                )
            ].append(occurrence)
        raw_states: dict[str, tuple[str, int | None, list[str], str]] = {}
        for (term_id, paragraph_ids), grouped in raw_groups.items():
            records = [mapped[value] for value in paragraph_ids if value in mapped]
            unique_mapping = len(records) == len(paragraph_ids) and bool(records)
            outputs = [str(value.get("output", "")) for value in records]
            target = str(term_by_id[term_id]["target_nfkc"])
            english = str(document.get("target_lang", "")).lower().startswith("en")
            count = sum(_literal_count(value, target, english=english) for value in outputs)
            expected = len(grouped)
            if not unique_mapping:
                state, score, reason = "NOT_EVALUABLE", None, "raw occurrence alignment is not unique"
            elif count == expected:
                state, score, reason = "SCORED", 1, ""
            elif count == 0:
                state, score, reason = "SCORED", 0, ""
            else:
                state, score, reason = (
                    "NOT_EVALUABLE",
                    None,
                    "raw literal matches cannot be assigned to individual occurrences",
                )
            for occurrence in grouped:
                raw_states[str(occurrence["occurrence_id"])] = (state, score, outputs, reason)

        final_by_term: dict[str, tuple[int | None, list[dict[str, Any]]]] = {}
        for term_id, term in term_by_id.items():
            english = str(document.get("target_lang", "")).lower().startswith("en")
            final_by_term[term_id] = _final_term_evidence(
                target_path, str(term["target_nfkc"]), english=english
            )

        final_states: dict[str, tuple[str, int | None, list[dict[str, Any]], str]] = {}
        grouped_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for occurrence in document_occurrences:
            grouped_by_term[str(occurrence["term_id"])].append(occurrence)
        for term_id, grouped in grouped_by_term.items():
            count, final_evidence = final_by_term[term_id]
            expected = len(grouped)
            if count is None:
                state, score, reason = "NOT_EVALUABLE", None, "final PDF is unavailable"
            elif count == expected:
                state, score, reason = "SCORED", 1, ""
            elif count == 0:
                state, score, reason = "SCORED", 0, ""
            else:
                state, score, reason = (
                    "NOT_EVALUABLE",
                    None,
                    "final literal matches cannot be assigned to individual occurrences",
                )
            for occurrence in grouped:
                final_states[str(occurrence["occurrence_id"])] = (
                    state,
                    score,
                    final_evidence,
                    reason,
                )

        reliable_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for occurrence in document_occurrences:
            occurrence_id = str(occurrence["occurrence_id"])
            term_id = str(occurrence["term_id"])
            paragraph_ids = [str(value) for value in occurrence.get("paragraph_ids", [])]
            mapped_records = [mapped[value] for value in paragraph_ids if value in mapped]
            prompt_flags = [_prompt_delivered(value) for value in mapped_records]
            base_evidence = {
                "direction": direction,
                "term_id": term_id,
                "source_page": occurrence.get("page"),
                "source_span": occurrence.get("source_span"),
                "paragraph_ids": paragraph_ids,
            }
            if tracking is None:
                results.append(
                    atomic_result(
                        "glossary.prompt_delivery",
                        document_id,
                        occurrence_id,
                        "N_A_UNSUPPORTED",
                        reason="upstream tracking sidecar is absent",
                        evidence=base_evidence,
                    )
                )
            elif len(mapped_records) != len(paragraph_ids) or not mapped_records or any(
                value is None for value in prompt_flags
            ):
                results.append(
                    atomic_result(
                        "glossary.prompt_delivery",
                        document_id,
                        occurrence_id,
                        "NOT_EVALUABLE",
                        reason="prompt evidence cannot be uniquely mapped to the source occurrence",
                        evidence=base_evidence,
                    )
                )
            else:
                delivered = int(all(bool(value) for value in prompt_flags))
                results.append(
                    atomic_result(
                        "glossary.prompt_delivery",
                        document_id,
                        occurrence_id,
                        "SCORED",
                        delivered,
                        evidence={
                            **base_evidence,
                            "tracking_prompt_records": len(mapped_records),
                            "numerator": delivered,
                            "denominator": 1,
                        },
                    )
                )

            raw_state, raw_score, raw_outputs, raw_reason = raw_states[occurrence_id]
            raw_evidence = {
                **base_evidence,
                "raw_candidates": raw_outputs,
                "literal_target_sha256": hashlib.sha256(
                    str(term_by_id[term_id]["target_nfkc"]).encode("utf-8")
                ).hexdigest(),
            }
            if raw_state == "SCORED":
                raw_evidence.update({"numerator": raw_score, "denominator": 1})
            results.append(
                atomic_result(
                    "glossary.raw_strict_compliance",
                    document_id,
                    occurrence_id,
                    raw_state,
                    raw_score,
                    reason=raw_reason or None,
                    evidence=raw_evidence,
                )
            )

            final_state, final_score, final_evidence, final_reason = final_states[occurrence_id]
            final_atomic_evidence = {
                **base_evidence,
                "final_literal_evidence": final_evidence,
                "literal_target_sha256": raw_evidence["literal_target_sha256"],
            }
            if final_state == "SCORED":
                final_atomic_evidence.update({"numerator": final_score, "denominator": 1})
            results.append(
                atomic_result(
                    "glossary.final_pdf_strict_compliance",
                    document_id,
                    occurrence_id,
                    final_state,
                    final_score,
                    reason=final_reason or None,
                    evidence=final_atomic_evidence,
                )
            )

            if final_state == "SCORED" and final_score == 1:
                reliable_by_term[term_id].append(
                    {
                        "page": occurrence.get("page"),
                        "translation": term_by_id[term_id]["target_nfkc"],
                        "reliable": True,
                    }
                )
            if raw_state != "SCORED":
                _term_packet(
                    packet_root,
                    "term_alignment",
                    document,
                    occurrence,
                    source_paragraphs,
                    raw_outputs,
                    final_evidence,
                    raw_reason,
                    blind_values,
                )
            if raw_state != "SCORED" or raw_score == 0:
                _term_packet(
                    packet_root,
                    "raw_variant",
                    document,
                    occurrence,
                    source_paragraphs,
                    raw_outputs,
                    [],
                    raw_reason or "strict literal target is absent",
                    blind_values,
                )
            if final_state != "SCORED" or final_score == 0:
                _term_packet(
                    packet_root,
                    "final_variant",
                    document,
                    occurrence,
                    source_paragraphs,
                    [],
                    final_evidence,
                    final_reason or "strict literal target is absent",
                    blind_values,
                )

        for term in document_terms:
            term_id = str(term["term_id"])
            all_occurrences = grouped_by_term.get(term_id, [])
            reliable = reliable_by_term.get(term_id, [])
            english = str(document.get("target_lang", "")).lower().startswith("en")
            for metric, cross_page in (("ltcr.cross_page", True), ("ltcr.document", False)):
                source_pair_count = 0
                for left_index, left in enumerate(all_occurrences):
                    for right in all_occurrences[left_index + 1 :]:
                        if not cross_page or int(left.get("page", 0)) != int(right.get("page", 0)):
                            source_pair_count += 1
                numerator, denominator = ltcr_pair_counts(
                    reliable, cross_page=cross_page, english=english
                )
                evidence_value = {
                    "direction": direction,
                    "reliable_occurrences": len(reliable),
                    "frozen_occurrences": len(all_occurrences),
                    "frozen_pair_denominator": source_pair_count,
                }
                if source_pair_count == 0:
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            term_id,
                            "N_A_NO_CASE",
                            reason="source lock has no eligible occurrence pair",
                            evidence=evidence_value,
                        )
                    )
                elif denominator == 0:
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            term_id,
                            "NOT_EVALUABLE",
                            reason="no reliable final-PDF occurrence pair",
                            evidence=evidence_value,
                        )
                    )
                else:
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            term_id,
                            "SCORED",
                            numerator / denominator,
                            evidence={
                                **evidence_value,
                                "numerator": numerator,
                                "denominator": denominator,
                            },
                        )
                    )

    _replace_domain(output_dir, "term", results)
    _update_blind_map(packet_root, blind_values)


def _write_page_proxy_packets(source_lock: Path, output_dir: Path) -> None:
    root = _repo_root(source_lock)
    documents = {str(value["document_id"]): value for value in _documents(source_lock)}
    samples = _run_samples(root)
    pages = _frozen(source_lock, "pages.json", "pages")
    packet_root = _packet_root(output_dir)
    blind_values: dict[str, dict[str, Any]] = {}
    for family in ("page_visual", "page_kind", "drop_cap", "mid_unit_boundary"):
        directory = packet_root / "agent_proxy" / family
        if directory.is_dir():
            for stale in directory.glob("*.json"):
                stale.unlink()
    for page in pages:
        document_id = str(page["document_id"])
        page_number = int(page["page"])
        document = documents[document_id]
        item_id = str(page.get("page_id", f"page:{page_number}"))
        packet_id = _blind_id("page", document_id, f"visual:{item_id}")
        payload = {
            "schema_version": 1,
            "packet_id": packet_id,
            "family": "page_visual",
            "source_language": document.get("source_lang"),
            "target_language": document.get("target_lang"),
            "source_page_kind": page.get("human_page_kind"),
            "checks": [
                "visual_layout",
                "overlap",
                "overflow",
                "fragments",
                "abnormal_whitespace",
            ],
        }
        _write_packet(packet_root / "agent_proxy" / "page_visual" / f"{packet_id}.json", payload)
        blind_values[packet_id] = {
            "family": "page_visual",
            "arm": ARM,
            "document_id": document_id,
            "direction": _direction(document),
            "source_item_id": item_id,
            "page": page_number,
            "source_pdf": str(_path_from_repo(document["source_pdf"], root)),
            "target_pdf": str(_target_path(samples[document_id], root)),
        }
        if page.get("human_page_kind") is not None:
            kind_packet_id = _blind_id("page", document_id, f"kind:{item_id}")
            kind_payload = {
                "schema_version": 1,
                "packet_id": kind_packet_id,
                "family": "page_kind",
                "source_language": document.get("source_lang"),
                "target_language": document.get("target_lang"),
                "source_page_kind": page.get("human_page_kind"),
                "check": "visible_page_kind_preservation",
            }
            _write_packet(
                packet_root / "agent_proxy" / "page_kind" / f"{kind_packet_id}.json",
                kind_payload,
            )
            blind_values[kind_packet_id] = {
                "family": "page_kind",
                "arm": ARM,
                "document_id": document_id,
                "direction": _direction(document),
                "source_item_id": item_id,
                "page": page_number,
                "source_pdf": str(_path_from_repo(document["source_pdf"], root)),
                "target_pdf": str(_target_path(samples[document_id], root)),
            }
    for document_id, document in documents.items():
        for drop_cap_id, decision in sorted(document.get("human_drop_caps", {}).items()):
            packet_id = _blind_id("page", document_id, f"drop-cap:{drop_cap_id}")
            payload = {
                "schema_version": 1,
                "packet_id": packet_id,
                "family": "drop_cap",
                "source_language": document.get("source_lang"),
                "target_language": document.get("target_lang"),
                "source_decision": decision,
                "check": "visible_decision_compliance",
            }
            _write_packet(packet_root / "agent_proxy" / "drop_cap" / f"{packet_id}.json", payload)
            page_match = re.match(r"p(\d+)", str(drop_cap_id))
            blind_values[packet_id] = {
                "family": "drop_cap",
                "arm": ARM,
                "document_id": document_id,
                "direction": _direction(document),
                "source_item_id": drop_cap_id,
                "page": int(page_match.group(1)) if page_match else None,
                "source_pdf": str(_path_from_repo(document["source_pdf"], root)),
                "target_pdf": str(_target_path(samples[document_id], root)),
            }

    result_by_key = {
        (value["metric_id"], value["document_id"], value["item_id"]): value
        for value in _load_jsonl(_result_path(output_dir))
    }
    boundary_items: list[tuple[str, dict[str, Any]]] = [
        ("page", value)
        for value in _frozen(source_lock, "seams.json", "seams")
        if value.get("positive") is True
    ] + [
        ("column", value)
        for value in _frozen(source_lock, "column_boundaries.json", "column_boundaries")
    ]
    for kind, item in boundary_items:
        document_id = str(item["document_id"])
        document = documents[document_id]
        item_id = _boundary_id(item)
        metric = (
            "mid_unit_page_break_rate"
            if kind == "page"
            else "mid_unit_column_break_rate"
        )
        atomic = result_by_key.get((metric, document_id, item_id), {})
        evidence = atomic.get("evidence", {}) if isinstance(atomic, dict) else {}
        members = evidence.get("members", []) if isinstance(evidence, dict) else []
        packet_id = _blind_id("boundary", document_id, f"mid-unit:{item_id}")
        payload = {
            "schema_version": 1,
            "packet_id": packet_id,
            "family": "mid_unit_boundary",
            "boundary_kind": kind,
            "source_language": document.get("source_lang"),
            "target_language": document.get("target_lang"),
            "human_continuation": bool(item.get("positive", item.get("continues", False))),
            "source_members": [
                {"role": value.get("role"), "text": value.get("source_text")}
                for value in members
                if isinstance(value, dict)
            ],
            "target_members": [
                {
                    "role": value.get("role"),
                    "text": value.get("raw_target"),
                    "candidates": value.get("raw_target_candidates", []),
                }
                for value in members
                if isinstance(value, dict)
            ],
            "check": "visible_semantic_unit_break",
        }
        _write_packet(
            packet_root / "agent_proxy" / "mid_unit_boundary" / f"{packet_id}.json",
            payload,
        )
        blind_values[packet_id] = {
            "family": "mid_unit_boundary",
            "arm": ARM,
            "document_id": document_id,
            "direction": _direction(document),
            "source_item_id": item_id,
            "boundary_kind": kind,
            "source_pdf": str(_path_from_repo(document["source_pdf"], root)),
            "target_pdf": str(_target_path(samples[document_id], root)),
        }
    _update_blind_map(packet_root, blind_values)


def _metric_row_payload(output_dir: Path) -> dict[str, Any]:
    return _read_json(output_dir / "metric_rows.json")


def _prune_blind_map(packet_root: Path) -> None:
    payload = _load_blind_map(packet_root)
    live_ids = {
        path.stem
        for path in packet_root.rglob("*.json")
        if path.name != "blind_map.json"
    }
    items = payload.get("items", {})
    if isinstance(items, dict):
        payload["items"] = {
            key: value for key, value in items.items() if key in live_ids
        }
    _write_json(packet_root / "blind_map.json", payload)


def _forbidden_packet_tokens(source_lock: Path) -> list[str]:
    documents = _documents(source_lock)
    return [ARM, "gpt-4o", "gpt4o_terms_once_v1"] + [
        str(value["document_id"]) for value in documents
    ]


def verify_stage_results(output_dir: Path) -> list[str]:
    errors: list[str] = []
    output_dir = output_dir.resolve()
    source_lock = (_repo_root(output_dir) / "evaluation/e01/frozen/source").resolve()
    records = _load_jsonl(_result_path(output_dir))
    validation_errors = validate_results({"results": records})
    errors.extend(validation_errors)
    keys = [(value["metric_id"], value["document_id"], value["item_id"]) for value in records]
    duplicates = [key for key, count in Counter(keys).items() if count != 1]
    if duplicates:
        errors.append(f"atomic results have {len(duplicates)} duplicate keys")

    documents = _documents(source_lock)
    document_ids = {str(value["document_id"]) for value in documents}
    for family, prefixes in (
        ("pdf", PDF_METRIC_PREFIXES),
        ("continuity", CONTINUITY_METRIC_PREFIXES),
        ("term", TERM_METRIC_PREFIXES),
    ):
        present = {
            value["document_id"]
            for value in records
            if value["metric_id"].startswith(prefixes)
        }
        missing = sorted(document_ids - present)
        if missing:
            errors.append(f"{family} results omit documents: {', '.join(missing)}")

    no_term_documents = sum(not value.get("term_ids") for value in documents)
    expected_counts = {
        "glossary.loader_delivery": EXPECTED_TERMS + no_term_documents,
        "glossary.prompt_delivery": EXPECTED_OCCURRENCES + no_term_documents,
        "glossary.raw_strict_compliance": EXPECTED_OCCURRENCES + no_term_documents,
        "glossary.final_pdf_strict_compliance": EXPECTED_OCCURRENCES + no_term_documents,
        "seam.capture": EXPECTED_POSITIVE_PAGE_SEAMS + EXPECTED_CONTINUE_COLUMNS,
        "seam.output_completeness": EXPECTED_POSITIVE_PAGE_SEAMS + EXPECTED_CONTINUE_COLUMNS,
    }
    for metric, expected in expected_counts.items():
        actual = sum(value["metric_id"] == metric for value in records)
        if actual != expected:
            errors.append(f"{metric} has {actual} items; expected {expected}")
    negative_page_ids = {
        _boundary_id(value)
        for value in _frozen(source_lock, "seams.json", "seams")
        if value.get("positive") is False
    }
    negative_results = {
        value["item_id"]
        for value in records
        if value["metric_id"] == "seam.negative_false_join"
    }
    if not negative_page_ids.issubset(negative_results):
        errors.append("not all 64 negative page seams have diagnostic results")
    column_ids = {
        _boundary_id(value)
        for value in _frozen(source_lock, "column_boundaries.json", "column_boundaries")
    }
    column_break_ids = {
        value["item_id"]
        for value in records
        if value["metric_id"] == "mid_unit_column_break_rate"
    }
    if column_ids != column_break_ids:
        errors.append("not all 24 frozen column boundaries have a unique terminal state")

    rows_payload = _metric_row_payload(output_dir)
    recomputed = aggregate_results(records)
    if rows_payload.get("rows") != recomputed:
        errors.append("metric rows cannot be reproduced from atomic items")

    mqm_dir = _packet_root(output_dir) / "mqm"
    mqm_files = sorted(mqm_dir.glob("*.json")) if mqm_dir.is_dir() else []
    if len(mqm_files) != EXPECTED_POSITIVE_PAGE_SEAMS + EXPECTED_CONTINUE_COLUMNS:
        errors.append(f"MQM packet count is {len(mqm_files)}; expected 25")
    forbidden = [value.casefold() for value in _forbidden_packet_tokens(source_lock)]
    packet_ids: set[str] = set()
    for path in mqm_files:
        text = path.read_text(encoding="utf-8")
        payload = json.loads(text)
        packet_id = payload.get("packet_id")
        if not isinstance(packet_id, str) or not packet_id:
            errors.append(f"{path.name} has no packet_id")
        elif packet_id in packet_ids:
            errors.append(f"duplicate MQM packet_id: {packet_id}")
        else:
            packet_ids.add(packet_id)
        folded = text.casefold()
        leaked = [value for value in forbidden if value and value in folded]
        if leaked:
            errors.append(f"{path.name} leaks blinded identity fields")
    blind_map = _load_blind_map(_packet_root(output_dir))
    blind_items = blind_map.get("items", {})
    if not isinstance(blind_items, dict) or not packet_ids.issubset(blind_items):
        errors.append("blind map does not cover every MQM packet")

    _write_page_proxy_packets(source_lock, output_dir)
    _prune_blind_map(_packet_root(output_dir))
    _write_summaries(output_dir, records)
    return errors


__all__ = [
    "run_continuity_evaluation",
    "run_pdf_evaluation",
    "run_term_evaluation",
    "verify_stage_results",
]

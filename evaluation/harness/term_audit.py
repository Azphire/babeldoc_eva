"""Cross-page terminology alignment and human-decision audit preparation.

This module deliberately lives beside, rather than inside, the frozen E01 term
evaluator.  It freezes the current T5 human decisions, maps their source
occurrences to both T5 and the historical baseline, and runs resumable A/B/C
span-alignment review for the cases that cannot be resolved literally.
"""

from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import re
import shutil
import subprocess
from collections import Counter
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any

from evaluation.e01.mqm import _failure_kind
from evaluation.e01.pdf_metrics import extract_pdf_text_pages
from evaluation.e01.terminology import leftmost_longest_occurrences
from evaluation.e01.terminology import normalize_term_text
from evaluation.profiles.single_publication import is_single_publication_profile

from . import read_json
from . import read_jsonl
from . import write_json
from . import write_jsonl
from .baseline_seam_mqm import normalize_source
from .e01_bridge import decision_term_pairs
from .manifest import canonical_sha256
from .manifest import repo_root
from .manifest import sha256_file

TERM_AUDIT_SCHEMA_VERSION = 1
EXPECTED_DOCUMENT_COUNT = 12
ARMS = ("T5", "baseline")
ALIGNMENT_STATUSES = {"ALIGNED", "OMITTED", "NOT_SCORABLE"}
DIAGNOSES = {
    "STRICT_COMPLIANT",
    "SEMANTIC_VARIANT",
    "WRONG_TRANSLATION",
    "OMITTED",
    "NOT_SCORABLE",
    "NOT_APPLICABLE",
}
VALID_PAGE_KINDS = {
    "advertisement",
    "article_body",
    "article_opener",
    "back_cover",
    "contributors",
    "editorial",
    "front_cover",
    "infographic",
    "interview",
    "letters_page",
    "masthead",
    "photo_spread",
    "section_divider",
    "sidebar_heavy",
    "toc",
}
EXPECTED_OUTPUTS = (
    "source_term_universe.json",
    "source_occurrences.jsonl",
    "cross_page_pair_universe.jsonl",
    "occurrence_alignment_T5.jsonl",
    "occurrence_alignment_baseline.jsonl",
    "review_tasks.jsonl",
    "review_results.jsonl",
    "decision_audit_items.jsonl",
    "provenance.json",
    "ltcr_T5_vs_baseline.md",
    "ltcr_occurrences_detailed.csv",
    "ltcr_pairs_detailed.csv",
    "ltcr_by_term.csv",
    "ltcr_by_document.csv",
    "comparison_by_document.md",
    "comparison_by_document.csv",
    "comparison_by_direction.md",
    "comparison_by_direction.csv",
    "decision_audit_T5.md",
    "decision_audit_items.csv",
    "summary.md",
)
_SOURCE_REF = re.compile(r"^p(?P<page>\d+)#(?P<index>\d+)$")
_MARKDOWN_ROW = re.compile(r"^\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$")


def _resolve(value: str | Path, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _direction(value: Any) -> str:
    normalized = str(value or "").lower().replace("->", "-").replace("_to_", "-")
    if normalized == "en-zh":
        return "EN_TO_ZH"
    if normalized == "zh-en":
        return "ZH_TO_EN"
    return "UNSPECIFIED"


def _target_is_english(direction: str) -> bool:
    return _direction(direction) == "ZH_TO_EN"


def _source_is_english(direction: str) -> bool:
    return _direction(direction) == "EN_TO_ZH"


def normalize_observed(value: str | None, direction: str) -> str | None:
    if value is None:
        return None
    return normalize_term_text(value, english=_target_is_english(direction))


def _source_key(value: str, direction: str) -> str:
    normalized = normalize_source(value)
    if _source_is_english(direction):
        return normalized.casefold()
    return "".join(normalized.split())


def _source_contains(text: str, term: str, direction: str) -> bool:
    needle = _source_key(term, direction)
    return bool(needle and needle in _source_key(text, direction))


def _source_count(text: str, term: str, direction: str) -> int:
    needle = _source_key(term, direction)
    return _source_key(text, direction).count(needle) if needle else 0


def _decision_errors(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return ["decision payload must be an object"]
    errors: list[str] = []
    allowed = {"format_version", "sample", "terms", "page_kinds", "drop_caps"}
    unknown = sorted(set(value) - allowed)
    if unknown:
        errors.append(f"unknown sections: {', '.join(unknown)}")
    for section in ("page_kinds", "drop_caps"):
        if section in value and not isinstance(value[section], dict):
            errors.append(f"{section} must be an object")
    if "terms" in value and not isinstance(value["terms"], (dict, list)):
        errors.append("terms must be an object or array")
    try:
        term_pairs = decision_term_pairs(value)
    except ValueError as error:
        errors.append(str(error))
        term_pairs = []
    for source, target in term_pairs:
        if not source.strip():
            errors.append("terms contains an empty source")
        if not target.strip():
            errors.append(f"terms[{source!r}] has an empty target")
    for page, kind in (value.get("page_kinds") or {}).items():
        try:
            page_number = int(page)
        except (TypeError, ValueError):
            page_number = 0
        if page_number < 1:
            errors.append(f"page_kinds contains invalid page {page!r}")
        if kind not in VALID_PAGE_KINDS:
            errors.append(f"page_kinds[{page!r}] has invalid value {kind!r}")
    for source_ref, verdict in (value.get("drop_caps") or {}).items():
        if not isinstance(source_ref, str) or _SOURCE_REF.fullmatch(source_ref) is None:
            errors.append(f"drop_caps contains invalid source ref {source_ref!r}")
        decision = verdict.get("decision") if isinstance(verdict, dict) else verdict
        if decision not in {"keep", "flatten"}:
            errors.append(f"drop_caps[{source_ref!r}] has invalid value {verdict!r}")
    return errors


def decision_identity_status(current_sha256: str, applied_sha256: str | None) -> str:
    return "IDENTITY_PASS" if current_sha256 == applied_sha256 else "DECISION_DRIFT"


def _sidecar(document: dict[str, Any], name: str, root: Path) -> Any:
    value = document.get("sidecars", {}).get(name)
    if (
        not isinstance(value, dict)
        or not value.get("readable")
        or not value.get("path")
    ):
        return None
    path = _resolve(str(value["path"]), root)
    return read_jsonl(path) if path.suffix.lower() == ".jsonl" else read_json(path)


def _tracking_records(payload: Any) -> list[dict[str, Any]]:
    """Flatten translation tracking while retaining prompts and source refs."""
    if not isinstance(payload, dict):
        return []
    records: list[dict[str, Any]] = []
    page_records: list[dict[str, Any]] = []
    for physical_page, group in enumerate(payload.get("page", []), 1):
        if not isinstance(group, dict):
            continue
        for index, paragraph in enumerate(group.get("paragraph", []), 1):
            if not isinstance(paragraph, dict):
                continue
            source_ref = str(paragraph.get("source_ref") or "")
            ref_match = _SOURCE_REF.fullmatch(source_ref)
            record = {
                "group": "page",
                "group_page": physical_page,
                "index": index,
                "physical_page": int(ref_match.group("page"))
                if ref_match
                else physical_page,
                "source_ref": source_ref or f"p{physical_page}#{index}",
                "source_text": str(
                    paragraph.get("input", paragraph.get("pdf_unicode", ""))
                ),
                "output": str(paragraph.get("output", "")),
                "llm_translate_trackers": [
                    value
                    for value in paragraph.get("llm_translate_trackers", [])
                    if isinstance(value, dict)
                ],
            }
            page_records.append(record)
            records.append(record)
    for group_name in ("cross_page", "cross_column"):
        for group_page, group in enumerate(payload.get(group_name, []), 1):
            if not isinstance(group, dict):
                continue
            for index, paragraph in enumerate(group.get("paragraph", []), 1):
                if not isinstance(paragraph, dict):
                    continue
                source_text = str(
                    paragraph.get("input", paragraph.get("pdf_unicode", ""))
                )
                source_ref = str(paragraph.get("source_ref") or "")
                ref_match = _SOURCE_REF.fullmatch(source_ref)
                exact_pages = {
                    int(value["physical_page"])
                    for value in page_records
                    if normalize_source(value["source_text"])
                    == normalize_source(source_text)
                    and normalize_source(source_text)
                }
                related_pages = {
                    int(value["physical_page"])
                    for value in page_records
                    if normalize_source(source_text)
                    and (
                        normalize_source(source_text)
                        in normalize_source(value["source_text"])
                        or normalize_source(value["source_text"])
                        in normalize_source(source_text)
                    )
                }
                inferred = exact_pages or related_pages
                records.append(
                    {
                        "group": group_name,
                        "group_page": group_page,
                        "index": index,
                        "physical_page": int(ref_match.group("page"))
                        if ref_match
                        else next(iter(inferred))
                        if len(inferred) == 1
                        else None,
                        "source_ref": source_ref or None,
                        "source_text": source_text,
                        "output": str(paragraph.get("output", "")),
                        "llm_translate_trackers": [
                            value
                            for value in paragraph.get("llm_translate_trackers", [])
                            if isinstance(value, dict)
                        ],
                    }
                )
    unique: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for record in records:
        identity = (
            record.get("physical_page"),
            normalize_source(record.get("source_text")),
            normalize_source(record.get("output")),
        )
        if identity in seen:
            continue
        seen.add(identity)
        unique.append(record)
    return unique


def _record_pointer(record: dict[str, Any] | None) -> dict[str, Any] | None:
    if record is None:
        return None
    return {
        "group": record.get("group"),
        "group_page": record.get("group_page"),
        "index": record.get("index"),
        "physical_page": record.get("physical_page"),
        "source_ref": record.get("source_ref"),
    }


def _assign_records(
    occurrences: list[dict[str, Any]],
    terms: dict[str, dict[str, Any]],
    records: list[dict[str, Any]],
) -> dict[str, dict[str, Any] | None]:
    assignments: dict[str, dict[str, Any] | None] = {}
    grouped: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for occurrence in occurrences:
        grouped[(str(occurrence["term_id"]), int(occurrence["source_page"]))].append(
            occurrence
        )
    for (term_id, page), values in grouped.items():
        term = terms[term_id]
        candidates = [
            record
            for record in records
            if record.get("physical_page") == page
            and _source_contains(
                record.get("source_text", ""), term["source_term"], term["direction"]
            )
        ]
        if not candidates:
            global_candidates = [
                record
                for record in records
                if _source_contains(
                    record.get("source_text", ""),
                    term["source_term"],
                    term["direction"],
                )
            ]
            candidates = global_candidates if len(global_candidates) == 1 else []
        candidates.sort(
            key=lambda value: (
                int(value.get("physical_page") or 0),
                0 if value.get("group") == "page" else 1,
                int(value.get("index") or 0),
            )
        )
        slots: list[dict[str, Any]] = []
        for candidate in candidates:
            count = _source_count(
                str(candidate.get("source_text", "")),
                term["source_term"],
                term["direction"],
            )
            slots.extend([candidate] * max(1, count))
        ordered = sorted(values, key=lambda value: int(value["source_span_start"]))
        for index, occurrence in enumerate(ordered):
            assignments[occurrence["occurrence_id"]] = (
                slots[index] if index < len(slots) else None
            )
    return assignments


def _glossary_targets(
    record: dict[str, Any] | None, source_term: str, direction: str
) -> list[str]:
    if record is None:
        return []
    result: list[str] = []
    source_key = _source_key(source_term, direction)
    for tracker in record.get("llm_translate_trackers", []):
        prompt = str(tracker.get("input", ""))
        for line in prompt.splitlines():
            match = _MARKDOWN_ROW.match(line)
            if not match:
                continue
            source, target = match.groups()
            if source.lower() == "source term" or set(source) <= {"-", ":"}:
                continue
            if _source_key(source, direction) == source_key and target.strip():
                result.append(target.strip())
    return list(dict.fromkeys(result))


def _literal_spans(text: str, candidate: str, english: bool) -> list[str]:
    if not text or not candidate:
        return []
    flags = re.IGNORECASE if english else 0
    return [match.group(0) for match in re.finditer(re.escape(candidate), text, flags)]


def strict_literal_alignment(
    *,
    record: dict[str, Any] | None,
    target_page_text: str,
    candidates: list[str],
    direction: str,
) -> dict[str, Any] | None:
    """Resolve only one occurrence-scoped literal present once in raw and final."""
    if record is None:
        return None
    raw_output = str(record.get("output", ""))
    matches: list[tuple[str, str, str]] = []
    for candidate in dict.fromkeys(value for value in candidates if value):
        raw = _literal_spans(raw_output, candidate, _target_is_english(direction))
        final = _literal_spans(
            target_page_text, candidate, _target_is_english(direction)
        )
        if len(raw) == len(final) == 1:
            matches.append((candidate, raw[0], final[0]))
    normalized = {normalize_observed(value[2], direction): value for value in matches}
    if len(normalized) != 1:
        return None
    candidate, raw_span, final_span = next(iter(normalized.values()))
    return {
        "candidate": candidate,
        "raw_observed_target_span": raw_span,
        "observed_target_span": final_span,
    }


def _source_context(page_text: str, start: int, end: int, radius: int = 220) -> str:
    left = max(0, start - radius)
    right = min(len(page_text), end + radius)
    return page_text[left:right]


def _freeze_terms(
    manifest: dict[str, Any], root: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    files: list[dict[str, Any]] = []
    for document in manifest["documents"]:
        document_id = str(document["sample_id"])
        decision_path = _resolve(
            str(document.get("decisions_path", document.get("decisions"))), root
        )
        current_sha = sha256_file(decision_path)
        value = read_json(decision_path)
        errors = _decision_errors(value)
        applied_sha = document.get("hitl_applied_decisions_sha256")
        files.append(
            {
                "document_id": document_id,
                "decision_file": _relative(decision_path, root),
                "decision_file_sha256": current_sha,
                "manifest_decision_sha256": document.get("decisions_sha256"),
                "hitl_applied_decisions_sha256": applied_sha,
                "identity_status": decision_identity_status(current_sha, applied_sha),
                "schema_status": "VALID" if not errors else "INVALID_DECISION_FILE",
                "schema_errors": errors,
                "term_count": len(value.get("terms") or {}),
                "page_kind_count": len(value.get("page_kinds") or {}),
                "drop_cap_count": len(value.get("drop_caps") or {}),
            }
        )
        if errors:
            continue
        direction = str(document.get("direction", ""))
        for source, target in decision_term_pairs(value):
            normalized_source = normalize_term_text(
                source, english=_source_is_english(direction)
            )
            digest = hashlib.sha256(normalized_source.encode("utf-8")).hexdigest()[:12]
            rows.append(
                {
                    "document_id": document_id,
                    "direction": _direction(direction),
                    "term_id": f"term:{document_id}:{digest}",
                    "source_term": source,
                    "normalized_source_term": normalized_source,
                    "prescribed_target": target,
                    "decision_file": _relative(decision_path, root),
                    "decision_file_sha256": current_sha,
                    "source_pdf_sha256": document.get("source_sha256"),
                }
            )
    rows.sort(key=lambda value: (value["document_id"], value["term_id"]))
    return rows, {"files": files}


def _freeze_occurrences(
    manifest: dict[str, Any], terms: list[dict[str, Any]], root: Path
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, list[str]]]:
    terms_by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for term in terms:
        terms_by_document[term["document_id"]].append(term)
    occurrences: list[dict[str, Any]] = []
    page_text_by_document: dict[str, list[str]] = {}
    tracking_records_by_document: dict[str, list[dict[str, Any]]] = {}
    documents = {str(value["sample_id"]): value for value in manifest["documents"]}
    for document_id, document_terms in sorted(terms_by_document.items()):
        document = documents[document_id]
        direction = str(document.get("direction", ""))
        pages = extract_pdf_text_pages(_resolve(str(document["source_pdf"]), root))
        page_text_by_document[document_id] = pages
        tracking_records = _tracking_records(
            _sidecar(document, "translate_tracking", root)
        )
        tracking_records_by_document[document_id] = tracking_records
        e01_terms = [
            {
                "term_id": value["term_id"],
                "source": value["source_term"],
            }
            for value in document_terms
        ]
        counters: Counter[str] = Counter()
        raw_rows: list[dict[str, Any]] = []
        for page_number, page_text in enumerate(pages, 1):
            normalized_page_text = normalize_term_text(
                page_text, english=_source_is_english(direction)
            )
            for value in leftmost_longest_occurrences(
                page_text,
                e01_terms,
                page=page_number,
                english=_source_is_english(direction),
            ):
                term_id = str(value["term_id"])
                counters[term_id] += 1
                raw_rows.append(
                    {
                        "occurrence_id": f"{term_id}:occurrence:{counters[term_id]:04d}",
                        "document_id": document_id,
                        "direction": _direction(direction),
                        "term_id": term_id,
                        "source_page": page_number,
                        "source_span_start": int(value["start"]),
                        "source_span_end": int(value["end"]),
                        "source_text": normalized_page_text[
                            int(value["start"]) : int(value["end"])
                        ],
                        "source_context": _source_context(
                            normalized_page_text,
                            int(value["start"]),
                            int(value["end"]),
                        ),
                        "selection_rule": "LEFTMOST_LONGEST",
                    }
                )
        terms_by_id = {value["term_id"]: value for value in document_terms}
        assignments = _assign_records(raw_rows, terms_by_id, tracking_records)
        for row in raw_rows:
            record = assignments.get(row["occurrence_id"])
            candidates = [
                _record_pointer(value)
                for value in tracking_records
                if value.get("physical_page") == row["source_page"]
                and _source_contains(
                    value.get("source_text", ""),
                    terms_by_id[row["term_id"]]["source_term"],
                    str(document.get("direction", "")),
                )
            ]
            row["paragraph_source_ref_candidates"] = candidates
            row["assigned_t5_tracking"] = _record_pointer(record)
            occurrences.append(row)
    occurrences.sort(
        key=lambda value: (
            value["document_id"],
            value["source_page"],
            value["source_span_start"],
            value["term_id"],
        )
    )
    occurrence_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for occurrence in occurrences:
        occurrence_by_term[occurrence["term_id"]].append(occurrence)
    accounting: list[dict[str, Any]] = []
    for term in terms:
        values = occurrence_by_term.get(term["term_id"], [])
        pages = sorted({int(value["source_page"]) for value in values})
        if not values:
            status = "N_A_ZERO_SOURCE_OCCURRENCE"
        elif len(pages) < 2:
            status = "N_A_NO_CROSS_PAGE_PAIR"
        else:
            status = "CROSS_PAGE_ELIGIBLE"
        accounting.append(
            {
                "document_id": term["document_id"],
                "term_id": term["term_id"],
                "source_term": term["source_term"],
                "occurrences": len(values),
                "source_pages": pages,
                "status": status,
            }
        )
    return occurrences, accounting, page_text_by_document


def _freeze_pairs(occurrences: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for occurrence in occurrences:
        grouped[(occurrence["document_id"], occurrence["term_id"])].append(occurrence)
    rows: list[dict[str, Any]] = []
    for (document_id, term_id), values in sorted(grouped.items()):
        ordered = sorted(values, key=lambda value: value["occurrence_id"])
        for left_index, left in enumerate(ordered):
            for right in ordered[left_index + 1 :]:
                if int(left["source_page"]) == int(right["source_page"]):
                    continue
                left_id, right_id = sorted(
                    (str(left["occurrence_id"]), str(right["occurrence_id"]))
                )
                raw = f"{document_id}{term_id}{left_id}{right_id}"
                rows.append(
                    {
                        "pair_id": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
                        "document_id": document_id,
                        "direction": left["direction"],
                        "term_id": term_id,
                        "occurrence_id_i": left_id,
                        "occurrence_id_j": right_id,
                        "source_page_i": int(left["source_page"]),
                        "source_page_j": int(right["source_page"]),
                    }
                )
    return sorted(rows, key=lambda value: value["pair_id"])


def _baseline_documents(path: Path, root: Path) -> dict[str, dict[str, Any]]:
    payload = read_json(path)
    result: dict[str, dict[str, Any]] = {}
    for sample in payload.get("samples", payload.get("documents", [])):
        if not isinstance(sample, dict):
            continue
        document_id = str(sample.get("sample_id", sample.get("document_id", "")))
        sidecars = sample.get("tracking_sidecars") or []
        result[document_id] = {
            **sample,
            "document_id": document_id,
            "output_pdf_path": _resolve(str(sample.get("output_pdf", "")), root),
            "tracking_path": _resolve(str(sidecars[0]), root)
            if len(sidecars) == 1
            else None,
        }
    return result


def _manifest_hash_preflight(
    manifest: dict[str, Any], baseline: dict[str, dict[str, Any]], root: Path
) -> tuple[list[dict[str, Any]], list[str]]:
    rows: list[dict[str, Any]] = []
    errors: list[str] = []
    for document in manifest["documents"]:
        document_id = str(document["sample_id"])
        document_errors: list[str] = []
        for field, hash_field in (
            ("source_pdf", "source_sha256"),
            ("target_pdf", "target_sha256"),
            ("decisions_path", "decisions_sha256"),
        ):
            path = _resolve(
                str(document.get(field, document.get("decisions", ""))), root
            )
            expected = document.get(hash_field)
            if not path.is_file() or not expected or sha256_file(path) != expected:
                document_errors.append(f"{field} identity mismatch")
        for logical in ("translate_tracking", "hitl_apply", "page_classify"):
            sidecar = document.get("sidecars", {}).get(logical)
            if not isinstance(sidecar, dict) or not sidecar.get("readable"):
                document_errors.append(f"missing/unreadable sidecar {logical}")
                continue
            path = _resolve(str(sidecar.get("path")), root)
            if sha256_file(path) != sidecar.get("sha256"):
                document_errors.append(f"sidecar hash mismatch {logical}")
        baseline_document = baseline.get(document_id)
        if baseline_document is None:
            document_errors.append("missing baseline document")
        else:
            if baseline_document.get("source_sha256") != document.get("source_sha256"):
                document_errors.append("baseline/project source SHA-256 mismatch")
            target_path = baseline_document["output_pdf_path"]
            tracking_path = baseline_document.get("tracking_path")
            if not target_path.is_file():
                document_errors.append("missing baseline target PDF")
            elif baseline_document.get("output_pdf_sha256") and sha256_file(
                target_path
            ) != baseline_document.get("output_pdf_sha256"):
                document_errors.append("baseline target PDF hash mismatch")
            if not isinstance(tracking_path, Path) or not tracking_path.is_file():
                document_errors.append("baseline tracking sidecar count/path invalid")
        for arm_name, target_path in (
            ("project", _resolve(str(document["target_pdf"]), root)),
            (
                "baseline",
                baseline_document["output_pdf_path"] if baseline_document else None,
            ),
        ):
            if isinstance(target_path, Path) and target_path.is_file():
                pages = extract_pdf_text_pages(target_path)
                if not pages or not any(value.strip() for value in pages):
                    document_errors.append(
                        f"{arm_name} target PDF has no readable text layer"
                    )
        rows.append(
            {
                "document_id": document_id,
                "status": "PASS" if not document_errors else "FAIL",
                "errors": document_errors,
            }
        )
        errors.extend(f"{document_id}: {value}" for value in document_errors)
    return rows, errors


def _alignment_rows(
    *,
    arm: str,
    manifest: dict[str, Any],
    baseline: dict[str, dict[str, Any]],
    terms: list[dict[str, Any]],
    occurrences: list[dict[str, Any]],
    root: Path,
) -> tuple[list[dict[str, Any]], dict[tuple[str, str, int], Path]]:
    terms_by_id = {value["term_id"]: value for value in terms}
    documents = {str(value["sample_id"]): value for value in manifest["documents"]}
    occurrences_by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for occurrence in occurrences:
        occurrences_by_document[occurrence["document_id"]].append(occurrence)
    rows: list[dict[str, Any]] = []
    render_inputs: dict[tuple[str, str, int], Path] = {}
    for document_id, document_occurrences in sorted(occurrences_by_document.items()):
        document = documents[document_id]
        direction = str(document.get("direction", ""))
        if arm == "T5":
            target_path = _resolve(str(document["target_pdf"]), root)
            tracking = _sidecar(document, "translate_tracking", root)
        else:
            baseline_document = baseline[document_id]
            target_path = baseline_document["output_pdf_path"]
            tracking = read_json(baseline_document["tracking_path"])
        target_pages = extract_pdf_text_pages(target_path)
        target_sha256 = sha256_file(target_path)
        records = _tracking_records(tracking)
        assignments = _assign_records(document_occurrences, terms_by_id, records)
        for occurrence in document_occurrences:
            term = terms_by_id[occurrence["term_id"]]
            record = assignments.get(occurrence["occurrence_id"])
            target_page = int(occurrence["source_page"])
            target_text = (
                target_pages[target_page - 1]
                if 0 < target_page <= len(target_pages)
                else ""
            )
            candidates = _glossary_targets(record, term["source_term"], direction)
            if arm == "T5":
                candidates.insert(0, term["prescribed_target"])
            elif term["prescribed_target"] not in candidates:
                candidates.append(term["prescribed_target"])
            literal = strict_literal_alignment(
                record=record,
                target_page_text=target_text,
                candidates=candidates,
                direction=direction,
            )
            if literal is None:
                status = "PENDING_REVIEW"
                observed = None
                raw_observed = None
                method = "OCCURRENCE_PACKET_REVIEW"
                diagnosis = None
            else:
                status = "ALIGNED"
                observed = literal["observed_target_span"]
                raw_observed = literal["raw_observed_target_span"]
                method = "STRICT_LITERAL"
                if arm == "T5":
                    diagnosis = (
                        "STRICT_COMPLIANT"
                        if normalize_observed(observed, direction)
                        == normalize_observed(term["prescribed_target"], direction)
                        else "SEMANTIC_VARIANT"
                    )
                else:
                    diagnosis = "NOT_APPLICABLE"
            row = {
                "schema_version": TERM_AUDIT_SCHEMA_VERSION,
                "arm": arm,
                "document_id": document_id,
                "direction": _direction(direction),
                "term_id": occurrence["term_id"],
                "occurrence_id": occurrence["occurrence_id"],
                "source_page": occurrence["source_page"],
                "target_page": target_page,
                "status": status,
                "observed_target_span": observed,
                "normalized_observed_target": normalize_observed(observed, direction),
                "raw_observed_target_span": raw_observed,
                "alignment_method": method,
                "alignment_provenance": {
                    "tracking_record": _record_pointer(record),
                    "tracking_source_text": record.get("source_text")
                    if record
                    else None,
                    "tracking_output": record.get("output") if record else None,
                    "candidate_literals": list(dict.fromkeys(candidates)),
                    "target_pdf": _relative(target_path, root),
                    "target_pdf_sha256": target_sha256,
                    "target_page_text": target_text,
                    "reason": None
                    if record
                    else "no unique occurrence-scoped tracking record",
                },
                "decision_diagnosis": diagnosis,
                "rationale": "unique literal in the mapped raw paragraph and final page"
                if literal
                else "requires blinded occurrence-scoped span alignment",
            }
            rows.append(row)
            if status == "PENDING_REVIEW":
                render_inputs[(arm, document_id, target_page)] = target_path
    rows.sort(key=lambda value: value["occurrence_id"])
    return rows, render_inputs


def _render_pages(
    render_inputs: dict[tuple[str, str, int], Path],
    runtime_dir: Path,
    root: Path,
) -> dict[tuple[str, str, int], str]:
    import pymupdf

    result: dict[tuple[str, str, int], str] = {}
    runtime_dir.mkdir(parents=True, exist_ok=True)
    for (arm, document_id, page), pdf_path in sorted(render_inputs.items()):
        asset_id = hashlib.sha256(
            f"term-audit:{arm}:{document_id}:{page}:{sha256_file(pdf_path)}".encode()
        ).hexdigest()[:24]
        output = runtime_dir / f"TA-{asset_id}.png"
        if not output.is_file():
            document = pymupdf.open(pdf_path)
            try:
                pixmap = document[page - 1].get_pixmap(
                    matrix=pymupdf.Matrix(1.25, 1.25), alpha=False
                )
                pixmap.save(output)
            finally:
                document.close()
        result[(arm, document_id, page)] = _relative(output, root)
    return result


def _review_tasks(
    terms: list[dict[str, Any]],
    occurrences: list[dict[str, Any]],
    alignments: dict[str, list[dict[str, Any]]],
    renders: dict[tuple[str, str, int], str],
) -> list[dict[str, Any]]:
    terms_by_id = {value["term_id"]: value for value in terms}
    occurrences_by_id = {value["occurrence_id"]: value for value in occurrences}
    grouped: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for arm, rows in alignments.items():
        for row in rows:
            if row["status"] == "PENDING_REVIEW":
                grouped[(arm, row["document_id"], row["term_id"])].append(row)
    tasks: list[dict[str, Any]] = []
    for (arm, document_id, term_id), rows in sorted(grouped.items()):
        term = terms_by_id[term_id]
        anonymous_arm_id = (
            "ARM-"
            + hashlib.sha256(
                f"term-audit-arm:{arm}:{document_id}".encode()
            ).hexdigest()[:16]
        )
        packet_id = (
            "TA-ALN-"
            + hashlib.sha256(f"{arm}:{document_id}:{term_id}".encode()).hexdigest()[:20]
        )
        items = []
        images: list[str] = []
        for row in sorted(rows, key=lambda value: value["occurrence_id"]):
            occurrence = occurrences_by_id[row["occurrence_id"]]
            provenance = row["alignment_provenance"]
            items.append(
                {
                    "occurrence_id": row["occurrence_id"],
                    "source_page": occurrence["source_page"],
                    "source_context": occurrence["source_context"],
                    "target_page": row["target_page"],
                    "target_paragraph": provenance.get("tracking_output"),
                    "target_page_text": provenance.get("target_page_text"),
                    "mapping": provenance.get("tracking_record"),
                }
            )
            image = renders.get((arm, document_id, int(row["target_page"])))
            if image and image not in images:
                images.append(image)
        packet: dict[str, Any] = {
            "schema_version": TERM_AUDIT_SCHEMA_VERSION,
            "packet_id": packet_id,
            "anonymous_arm_id": anonymous_arm_id,
            "source_term": term["source_term"],
            "target_language": "en" if term["direction"] == "ZH_TO_EN" else "zh",
            "occurrences": items,
            "rendered_target_pages": images,
        }
        if arm == "T5":
            packet["prescribed_target_for_decision_diagnosis"] = term[
                "prescribed_target"
            ]
        tasks.append(
            {
                "schema_version": TERM_AUDIT_SCHEMA_VERSION,
                "packet_id": packet_id,
                "arm": arm,
                "document_id": document_id,
                "term_id": term_id,
                "packet": packet,
                "png_paths": images,
            }
        )
    return tasks


def _historical_drift(
    terms: list[dict[str, Any]], occurrences: list[dict[str, Any]], root: Path
) -> dict[str, Any]:
    historical_terms_path = root / "evaluation/e01/frozen/source/term_decisions.json"
    historical_occurrences_path = (
        root / "evaluation/e01/frozen/source/term_occurrences.json"
    )
    historical_terms = read_json(historical_terms_path).get("decision_rows", [])
    historical_occurrences = read_json(historical_occurrences_path).get(
        "occurrences", []
    )
    current_keys = {
        (value["document_id"], normalize_term_text(value["source_term"])): value
        for value in terms
    }
    historical_keys = {
        (
            str(value.get("document_id")),
            normalize_term_text(str(value.get("source", ""))),
        ): value
        for value in historical_terms
    }
    added = sorted(current_keys.keys() - historical_keys.keys())
    removed = sorted(historical_keys.keys() - current_keys.keys())
    changed = sorted(
        key
        for key in current_keys.keys() & historical_keys.keys()
        if normalize_term_text(current_keys[key]["prescribed_target"])
        != normalize_term_text(str(historical_keys[key].get("target", "")))
    )
    current_pair_count = len(_freeze_pairs(occurrences))
    historical_grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for value in historical_occurrences:
        historical_grouped[str(value.get("term_id"))].append(value)
    historical_pair_count = 0
    historical_cross_terms = 0
    for values in historical_grouped.values():
        pages = Counter(int(value.get("page", 0)) for value in values)
        pairs = sum(
            left_count * right_count
            for left_index, left_count in enumerate(pages.values())
            for right_count in list(pages.values())[left_index + 1 :]
        )
        historical_pair_count += pairs
        historical_cross_terms += pairs > 0
    current_cross_terms = len(
        {value["term_id"] for value in _freeze_pairs(occurrences)}
    )
    return {
        "historical": {
            "terms": len(historical_terms),
            "occurrences": len(historical_occurrences),
            "cross_page_terms": historical_cross_terms,
            "cross_page_pairs": historical_pair_count,
            "term_file_sha256": sha256_file(historical_terms_path),
            "occurrence_file_sha256": sha256_file(historical_occurrences_path),
        },
        "current": {
            "terms": len(terms),
            "occurrences": len(occurrences),
            "cross_page_terms": current_cross_terms,
            "cross_page_pairs": current_pair_count,
        },
        "added_terms": [
            {"document_id": key[0], "normalized_source_term": key[1]} for key in added
        ],
        "removed_terms": [
            {"document_id": key[0], "normalized_source_term": key[1]} for key in removed
        ],
        "changed_targets": [
            {
                "document_id": key[0],
                "source_term": current_keys[key]["source_term"],
                "historical_target": historical_keys[key].get("target"),
                "current_target": current_keys[key]["prescribed_target"],
            }
            for key in changed
        ],
    }


def _protected_artifacts(root: Path) -> dict[str, str]:
    git = shutil.which("git")
    if git is None:
        raise ValueError("git is required to snapshot protected evaluation artifacts")
    tracked = subprocess.run(  # noqa: S603 - executable and arguments are fixed
        [
            git,
            "ls-files",
            "evaluation/runs/project_T3",
            "evaluation/runs/project_T4",
            "evaluation/runs/project_T5",
            "evaluation/runs/project_NEA",
        ],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    ).stdout.splitlines()
    t5_prefixes = (
        "evaluation/runs/project_T5/common/",
        "evaluation/runs/project_T5/automated_judge/",
        "evaluation/runs/project_T5/agent_proxy/",
        "evaluation/runs/project_T5/baseline_reference/",
        "evaluation/runs/project_T5/baseline_refresh/",
        "evaluation/runs/project_T5/baseline_same_seams/",
        "evaluation/runs/project_T5/comparison/page_paired_items.csv",
        "evaluation/runs/project_T5/final/mqm_T5_",
        "evaluation/runs/project_T5/final/page_scores_",
        "evaluation/runs/project_T5/final/metric_ledger.jsonl",
    )
    paths = [
        root / relative
        for relative in tracked
        if relative.startswith(
            ("evaluation/runs/project_T3/", "evaluation/runs/project_T4/")
        )
        or any(relative.startswith(prefix) for prefix in t5_prefixes)
    ]
    return {
        _relative(path, root): sha256_file(path)
        for path in sorted({value.resolve() for value in paths if value.is_file()})
    }


def prepare(run_dir: Path, baseline_manifest: Path) -> dict[str, Any]:
    root = repo_root(run_dir)
    run_dir = run_dir.resolve()
    audit_dir = run_dir / "term_audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    manifest = read_json(run_dir / "input_manifest.json")
    expected_documents = (
        1 if is_single_publication_profile(manifest) else EXPECTED_DOCUMENT_COUNT
    )
    if len(manifest.get("documents", [])) != expected_documents:
        raise ValueError(
            f"term-audit manifest documents={len(manifest.get('documents', []))}, "
            f"expected={expected_documents}"
        )
    baseline_path = (
        baseline_manifest.resolve()
        if baseline_manifest.is_absolute()
        else (root / baseline_manifest).resolve()
    )
    baseline = _baseline_documents(baseline_path, root)
    preflight, errors = _manifest_hash_preflight(manifest, baseline, root)
    terms, decision_files = _freeze_terms(manifest, root)
    invalid = [
        value
        for value in decision_files["files"]
        if value["schema_status"] == "INVALID_DECISION_FILE"
    ]
    errors.extend(
        f"{value['document_id']}: INVALID_DECISION_FILE: {value['schema_errors']}"
        for value in invalid
    )
    if errors:
        write_json(
            audit_dir / "provenance.json",
            {
                "schema_version": TERM_AUDIT_SCHEMA_VERSION,
                "status": "PREFLIGHT_FAILED",
                "preflight": preflight,
                "errors": errors,
                "decision_files": decision_files["files"],
            },
        )
        raise ValueError("term audit preflight failed: " + "; ".join(errors))
    occurrences, accounting, _source_pages = _freeze_occurrences(manifest, terms, root)
    pairs = _freeze_pairs(occurrences)
    t5_rows, t5_renders = _alignment_rows(
        arm="T5",
        manifest=manifest,
        baseline=baseline,
        terms=terms,
        occurrences=occurrences,
        root=root,
    )
    baseline_rows, baseline_renders = _alignment_rows(
        arm="baseline",
        manifest=manifest,
        baseline=baseline,
        terms=terms,
        occurrences=occurrences,
        root=root,
    )
    runtime_render_dir = (
        root
        / ".runtime/evaluation"
        / str(manifest.get("run_id") or run_dir.name)
        / "term_audit_rendered"
    )
    renders = _render_pages(
        {**t5_renders, **baseline_renders}, runtime_render_dir, root
    )
    tasks = _review_tasks(
        terms,
        occurrences,
        {"T5": t5_rows, "baseline": baseline_rows},
        renders,
    )
    strict_results = [
        {
            "schema_version": TERM_AUDIT_SCHEMA_VERSION,
            "arm": row["arm"],
            "occurrence_id": row["occurrence_id"],
            "status": row["status"],
            "observed_target_span": row["observed_target_span"],
            "target_page": row["target_page"],
            "rationale": row["rationale"],
            "decision_diagnosis": row["decision_diagnosis"],
            "resolution": "STRICT_LITERAL",
            "reviewers": [],
        }
        for row in [*t5_rows, *baseline_rows]
        if row["status"] == "ALIGNED"
    ]
    term_universe = {
        "schema_version": TERM_AUDIT_SCHEMA_VERSION,
        "authority": "CURRENT_PROJECT_DECISIONS",
        "normalization": "NFKC_REMOVE_SOFT_HYPHEN_COLLAPSE_WHITESPACE_CASEFOLD_ENGLISH_SOURCE",
        "terms": terms,
        "accounting": accounting,
        "decision_files": decision_files["files"],
    }
    write_json(audit_dir / "source_term_universe.json", term_universe)
    write_jsonl(audit_dir / "source_occurrences.jsonl", occurrences)
    write_jsonl(audit_dir / "cross_page_pair_universe.jsonl", pairs)
    write_jsonl(audit_dir / "occurrence_alignment_T5.jsonl", t5_rows)
    write_jsonl(audit_dir / "occurrence_alignment_baseline.jsonl", baseline_rows)
    write_jsonl(audit_dir / "review_tasks.jsonl", tasks)
    write_jsonl(audit_dir / "review_results.jsonl", strict_results)
    provenance = {
        "schema_version": TERM_AUDIT_SCHEMA_VERSION,
        "status": "PREPARED",
        "run_id": manifest.get("run_id"),
        "baseline_manifest": _relative(baseline_path, root),
        "baseline_manifest_sha256": sha256_file(baseline_path),
        "preflight": preflight,
        "decision_files": decision_files["files"],
        "historical_drift": _historical_drift(terms, occurrences, root),
        "counts": {
            "documents": len(manifest["documents"]),
            "terms": len(terms),
            "occurrences": len(occurrences),
            "pairs": len(pairs),
            "strict_T5": sum(value["status"] == "ALIGNED" for value in t5_rows),
            "strict_baseline": sum(
                value["status"] == "ALIGNED" for value in baseline_rows
            ),
            "review_tasks": len(tasks),
        },
        "protected_artifact_hashes": _protected_artifacts(root),
    }
    write_json(audit_dir / "provenance.json", provenance)
    return {"status": "PREPARED", **provenance["counts"]}


ALIGNMENT_PROMPT = """You are an independent bilingual span-alignment reviewer.
For every supplied occurrence, identify only the exact target-language span that
translates the marked source term in that occurrence. Use the mapped target
paragraph, the corresponding final-PDF page text, and the rendered page. Do not
use occurrences elsewhere in the document as substitutes. Do not calculate
consistency or compare systems. Return ALIGNED with a verbatim final-page span,
OMITTED if that occurrence's meaning is absent, or NOT_SCORABLE if the evidence
cannot support an occurrence-level conclusion. When a prescribed target is
provided, also diagnose a non-exact aligned span as SEMANTIC_VARIANT when it is a
valid equivalent or WRONG_TRANSLATION when it is not. Exact prescribed spans are
STRICT_COMPLIANT. Omitted and unscorable cases use the matching diagnosis. When
no prescribed target is supplied, use NOT_APPLICABLE."""

ADJUDICATION_PROMPT = """You are Reviewer C. Resolve the supplied A/B disagreement
using only the occurrence packet and rendered evidence. Return a complete fresh
answer for every occurrence. Apply the same occurrence-scoped rules; do not score
cross-page consistency and do not infer a missing occurrence from text elsewhere."""

VALIDATION_CORRECTION_PROMPT = """Your previous answer failed deterministic
validation: {error}. Return a complete corrected answer for every occurrence.
The target_page value in each occurrence packet is a frozen evidence locator:
copy that exact integer for ALIGNED results, and re-evaluate the status if your
span came from any other page. Do not change valid judgments merely to avoid the
validation error."""


def _review_schema() -> dict[str, Any]:
    nullable_string = {"anyOf": [{"type": "string"}, {"type": "null"}]}
    nullable_integer = {"anyOf": [{"type": "integer"}, {"type": "null"}]}
    return {
        "type": "object",
        "properties": {
            "occurrences": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "occurrence_id": {"type": "string"},
                        "status": {
                            "type": "string",
                            "enum": sorted(ALIGNMENT_STATUSES),
                        },
                        "observed_target_span": nullable_string,
                        "target_page": nullable_integer,
                        "rationale": {"type": "string"},
                        "decision_diagnosis": {
                            "type": "string",
                            "enum": sorted(DIAGNOSES),
                        },
                    },
                    "required": [
                        "occurrence_id",
                        "status",
                        "observed_target_span",
                        "target_page",
                        "rationale",
                        "decision_diagnosis",
                    ],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["occurrences"],
        "additionalProperties": False,
    }


def _image_content(paths: list[str], root: Path) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for raw in paths:
        path = _resolve(raw, root)
        mime = mimetypes.guess_type(path.name)[0] or "image/png"
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        result.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:{mime};base64,{encoded}", "detail": "low"},
            }
        )
    return result


def _validate_review(
    answer: Any, task: dict[str, Any], *, prescribed: bool
) -> dict[str, Any]:
    if not isinstance(answer, dict) or not isinstance(answer.get("occurrences"), list):
        raise ValueError("review answer must contain occurrences array")
    expected = {
        str(value["occurrence_id"]): int(value["target_page"])
        for value in task["packet"]["occurrences"]
    }
    actual = {
        str(value.get("occurrence_id")): value
        for value in answer["occurrences"]
        if isinstance(value, dict)
    }
    if set(actual) != set(expected) or len(actual) != len(answer["occurrences"]):
        raise ValueError("review occurrence universe mismatch")
    rows: list[dict[str, Any]] = []
    for occurrence_id in sorted(expected):
        value = dict(actual[occurrence_id])
        if not prescribed:
            # Baseline has no decision contract. A reviewer may still emit a
            # semantic diagnosis while aligning the span; normalize that
            # decision-only field instead of discarding the valid alignment.
            value["decision_diagnosis"] = "NOT_APPLICABLE"
        status = value.get("status")
        span = value.get("observed_target_span")
        page = value.get("target_page")
        diagnosis = value.get("decision_diagnosis")
        if status not in ALIGNMENT_STATUSES:
            raise ValueError(f"invalid status for {occurrence_id}")
        if status == "ALIGNED":
            if not isinstance(span, str) or not span.strip():
                raise ValueError(f"ALIGNED {occurrence_id} requires a span")
            if page != expected[occurrence_id]:
                raise ValueError(f"ALIGNED {occurrence_id} has wrong target page")
        elif span is not None:
            raise ValueError(f"{status} {occurrence_id} must have null span")
        if (
            not isinstance(value.get("rationale"), str)
            or not value["rationale"].strip()
        ):
            raise ValueError(f"{occurrence_id} requires rationale")
        if diagnosis not in DIAGNOSES:
            raise ValueError(f"invalid diagnosis for {occurrence_id}")
        if status == "OMITTED" and prescribed and diagnosis != "OMITTED":
            raise ValueError("OMITTED status requires OMITTED diagnosis")
        if status == "NOT_SCORABLE" and prescribed and diagnosis != "NOT_SCORABLE":
            raise ValueError("NOT_SCORABLE status requires NOT_SCORABLE diagnosis")
        rows.append(dict(value))
    return {"occurrences": rows}


def _call_review(
    client: Any,
    model: str,
    reasoning_effort: str,
    task: dict[str, Any],
    root: Path,
    *,
    role: str,
    answer_a: dict[str, Any] | None = None,
    answer_b: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    prompt = ADJUDICATION_PROMPT if role == "C" else ALIGNMENT_PROMPT
    payload = deepcopy(task["packet"])
    if role == "C":
        payload["answer_A"] = answer_a
        payload["answer_B"] = answer_b
    content: list[dict[str, Any]] = [
        {
            "type": "text",
            "text": json.dumps(payload, ensure_ascii=False, sort_keys=True),
        },
        *_image_content([str(value) for value in task.get("png_paths", [])], root),
    ]

    def create_completion(
        max_completion_tokens: int,
        *,
        previous_answer: str | None = None,
        correction: str | None = None,
    ) -> Any:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": prompt},
            {"role": "user", "content": content},
        ]
        if previous_answer is not None and correction is not None:
            messages.extend(
                [
                    {"role": "assistant", "content": previous_answer},
                    {"role": "user", "content": correction},
                ]
            )
        return client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "term_occurrence_alignment",
                    "strict": True,
                    "schema": _review_schema(),
                },
            },
            reasoning_effort=reasoning_effort,
            max_completion_tokens=max_completion_tokens,
        )

    def completion_metadata(completion: Any, token_limit: int) -> dict[str, Any]:
        usage = getattr(completion, "usage", None)
        return {
            "request_id": str(
                getattr(completion, "_request_id", None)
                or getattr(completion, "id", None)
                or ""
            )
            or None,
            "usage": usage.model_dump(mode="json", exclude_none=True)
            if hasattr(usage, "model_dump")
            else None,
            "finish_reason": getattr(completion.choices[0], "finish_reason", None)
            if len(completion.choices) == 1
            else None,
            "max_completion_tokens": token_limit,
        }

    completion = create_completion(3000)
    attempts = [completion_metadata(completion, 3000)]
    if (
        len(completion.choices) == 1
        and not (completion.choices[0].message.content or "").strip()
        and completion.choices[0].finish_reason == "length"
    ):
        completion = create_completion(8000)
        attempts.append(completion_metadata(completion, 8000))
    if len(completion.choices) != 1 or not isinstance(
        completion.choices[0].message.content, str
    ):
        raise ValueError("review response must contain exactly one textual choice")
    if not completion.choices[0].message.content.strip():
        raise ValueError(
            "review response content is empty; "
            f"finish_reason={completion.choices[0].finish_reason}"
        )
    invalid_content = completion.choices[0].message.content
    try:
        answer = _validate_review(
            json.loads(invalid_content),
            task,
            prescribed=task["arm"] == "T5",
        )
    except ValueError as error:
        correction = VALIDATION_CORRECTION_PROMPT.format(error=str(error))
        completion = create_completion(
            8000,
            previous_answer=invalid_content,
            correction=correction,
        )
        retry_metadata = completion_metadata(completion, 8000)
        retry_metadata.update(
            {
                "retry_reason": "deterministic_validation_error",
                "validation_error": str(error)[:500],
                "invalid_response_sha256": hashlib.sha256(
                    invalid_content.encode("utf-8")
                ).hexdigest(),
                "correction_prompt_sha256": hashlib.sha256(
                    correction.encode("utf-8")
                ).hexdigest(),
            }
        )
        attempts.append(retry_metadata)
        retry_finish_reason = (
            completion.choices[0].finish_reason
            if len(completion.choices) == 1
            else None
        )
        if (
            len(completion.choices) != 1
            or not isinstance(completion.choices[0].message.content, str)
            or not completion.choices[0].message.content.strip()
        ):
            raise ValueError(
                "validation retry did not contain one textual choice; "
                f"finish_reason={retry_finish_reason}"
            ) from error
        answer = _validate_review(
            json.loads(completion.choices[0].message.content),
            task,
            prescribed=task["arm"] == "T5",
        )
    metadata = {
        "request_id": attempts[-1]["request_id"],
        "usage": attempts[-1]["usage"],
        "attempts": attempts,
        "fallback_used": len(attempts) > 1,
    }
    return answer, metadata


def _answers_agree(left: dict[str, Any], right: dict[str, Any], direction: str) -> bool:
    left_rows = {value["occurrence_id"]: value for value in left["occurrences"]}
    right_rows = {value["occurrence_id"]: value for value in right["occurrences"]}
    if set(left_rows) != set(right_rows):
        return False
    for occurrence_id in left_rows:
        a, b = left_rows[occurrence_id], right_rows[occurrence_id]
        if a["status"] != b["status"]:
            return False
        if normalize_observed(
            a.get("observed_target_span"), direction
        ) != normalize_observed(b.get("observed_target_span"), direction):
            return False
        if a.get("decision_diagnosis") != b.get("decision_diagnosis"):
            return False
    return True


def _review_result_rows(
    task: dict[str, Any],
    adopted: dict[str, Any],
    calls: dict[str, Any],
    resolution: str,
    direction: str,
) -> list[dict[str, Any]]:
    by_role = {
        role: {value["occurrence_id"]: value for value in call["answer"]["occurrences"]}
        for role, call in calls.items()
        if call.get("answer")
    }
    return [
        {
            "schema_version": TERM_AUDIT_SCHEMA_VERSION,
            "packet_id": task["packet_id"],
            "arm": task["arm"],
            "document_id": task["document_id"],
            "term_id": task["term_id"],
            "occurrence_id": value["occurrence_id"],
            "status": value["status"],
            "observed_target_span": value["observed_target_span"],
            "normalized_observed_target": normalize_observed(
                value["observed_target_span"], direction
            ),
            "target_page": value["target_page"],
            "rationale": value["rationale"],
            "decision_diagnosis": value["decision_diagnosis"],
            "resolution": resolution,
            "reviewers": sorted(calls),
            "reviewer_answers": {
                role: by_role[role].get(value["occurrence_id"])
                for role in sorted(by_role)
            },
            "reviewer_provenance": {
                role: {
                    "request_id": call.get("request_id"),
                    "usage": call.get("usage"),
                }
                for role, call in sorted(calls.items())
            },
        }
        for value in adopted["occurrences"]
    ]


def _update_alignments(audit_dir: Path, review_rows: list[dict[str, Any]]) -> None:
    review_by_key = {
        (value["arm"], value["occurrence_id"]): value for value in review_rows
    }
    for arm in ARMS:
        path = audit_dir / f"occurrence_alignment_{arm}.jsonl"
        rows = read_jsonl(path)
        for row in rows:
            review = review_by_key.get((arm, row["occurrence_id"]))
            if review is None or review.get("resolution") == "STRICT_LITERAL":
                continue
            row.update(
                {
                    "status": review["status"],
                    "observed_target_span": review["observed_target_span"],
                    "normalized_observed_target": review["normalized_observed_target"],
                    "target_page": review["target_page"],
                    "alignment_method": "A_B_C_REVIEW",
                    "decision_diagnosis": review["decision_diagnosis"],
                    "rationale": review["rationale"],
                }
            )
            row["alignment_provenance"]["review_packet_id"] = review.get("packet_id")
            row["alignment_provenance"]["review_resolution"] = review.get("resolution")
        write_jsonl(path, rows)


def review(
    run_dir: Path,
    model: str,
    reasoning_effort: str,
    *,
    rerun_incomplete: bool = False,
) -> dict[str, Any]:
    root = repo_root(run_dir)
    run_dir = run_dir.resolve()
    audit_dir = run_dir / "term_audit"
    manifest = read_json(run_dir / "input_manifest.json")
    tasks = read_jsonl(audit_dir / "review_tasks.jsonl")
    task_hashes = {value["packet_id"]: canonical_sha256(value) for value in tasks}
    runtime_dir = (
        root / ".runtime/evaluation" / str(manifest.get("run_id") or run_dir.name)
    )
    ledger_path = runtime_dir / "term_audit_review_ledger.json"
    prompt_metadata = {
        "model": model,
        "reasoning_effort": reasoning_effort,
        "max_completion_tokens": 3000,
        "alignment_prompt_sha256": hashlib.sha256(
            ALIGNMENT_PROMPT.encode("utf-8")
        ).hexdigest(),
        "adjudication_prompt_sha256": hashlib.sha256(
            ADJUDICATION_PROMPT.encode("utf-8")
        ).hexdigest(),
        "response_schema_sha256": canonical_sha256(_review_schema()),
        "task_hashes": task_hashes,
    }
    if ledger_path.is_file():
        ledger = read_json(ledger_path)
        for key, value in prompt_metadata.items():
            if ledger.get(key) != value:
                raise ValueError(f"existing term review ledger mismatch: {key}")
    else:
        ledger = {
            "schema_version": TERM_AUDIT_SCHEMA_VERSION,
            **prompt_metadata,
            "items": {
                value["packet_id"]: {"calls": {}, "terminal_status": None}
                for value in tasks
            },
        }
        write_json(ledger_path, ledger)
    api_key = os.environ.get("OPENAI_API_KEY")
    if tasks and not api_key:
        raise ValueError("OPENAI_API_KEY is required for pending term-audit reviews")
    client = None
    if tasks:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, max_retries=0)
    directions = {
        value["term_id"]: value["direction"]
        for value in read_json(audit_dir / "source_term_universe.json")["terms"]
    }
    task_by_id = {value["packet_id"]: value for value in tasks}
    final_rows: list[dict[str, Any]] = []
    failed = 0
    packet_ids = sorted(task_by_id)
    for packet_index, packet_id in enumerate(packet_ids, start=1):
        task = task_by_id[packet_id]
        item = ledger["items"][packet_id]
        if item.get("terminal_status") == "SCORED":
            final_rows.extend(item["result_rows"])
            print(
                f"TERM_AUDIT_REVIEW {packet_index}/{len(packet_ids)} "
                f"{packet_id} CACHED",
                flush=True,
            )
            continue
        if item.get("terminal_status") == "FAILED" and not rerun_incomplete:
            failed += 1
            print(
                f"TERM_AUDIT_REVIEW {packet_index}/{len(packet_ids)} "
                f"{packet_id} FAILED_CACHED",
                flush=True,
            )
            continue
        calls = item.setdefault("calls", {})
        for role in ("A", "B"):
            if calls.get(role, {}).get("status") == "SCORED":
                continue
            calls[role] = {"status": "STARTED"}
            write_json(ledger_path, ledger)
            try:
                answer, metadata = _call_review(
                    client,
                    model,
                    reasoning_effort,
                    task,
                    root,
                    role=role,
                )
            except Exception as error:
                failure_type, _shared_stop = _failure_kind(error)
                calls[role] = {
                    "status": "FAILED",
                    "failure_type": failure_type,
                    "error_class": type(error).__name__,
                    "error_message": str(error)[:500],
                    "request_id": str(getattr(error, "request_id", "")) or None,
                }
                item["terminal_status"] = "FAILED"
                write_json(ledger_path, ledger)
                break
            calls[role] = {"status": "SCORED", "answer": answer, **metadata}
            write_json(ledger_path, ledger)
        if any(calls.get(role, {}).get("status") != "SCORED" for role in ("A", "B")):
            failed += 1
            print(
                f"TERM_AUDIT_REVIEW {packet_index}/{len(packet_ids)} "
                f"{packet_id} FAILED",
                flush=True,
            )
            continue
        direction = directions[task["term_id"]]
        if _answers_agree(calls["A"]["answer"], calls["B"]["answer"], direction):
            adopted = calls["A"]["answer"]
            resolution = "A_B_NORMALIZED_AGREEMENT"
        else:
            if calls.get("C", {}).get("status") != "SCORED":
                calls["C"] = {"status": "STARTED"}
                write_json(ledger_path, ledger)
                try:
                    answer, metadata = _call_review(
                        client,
                        model,
                        reasoning_effort,
                        task,
                        root,
                        role="C",
                        answer_a=calls["A"]["answer"],
                        answer_b=calls["B"]["answer"],
                    )
                except Exception as error:
                    failure_type, _shared_stop = _failure_kind(error)
                    calls["C"] = {
                        "status": "FAILED",
                        "failure_type": failure_type,
                        "error_class": type(error).__name__,
                        "error_message": str(error)[:500],
                        "request_id": str(getattr(error, "request_id", "")) or None,
                    }
                    item["terminal_status"] = "FAILED"
                    write_json(ledger_path, ledger)
                    failed += 1
                    continue
                calls["C"] = {"status": "SCORED", "answer": answer, **metadata}
                write_json(ledger_path, ledger)
            adopted = calls["C"]["answer"]
            resolution = "C_ADJUDICATION"
        result_rows = _review_result_rows(task, adopted, calls, resolution, direction)
        item["result_rows"] = result_rows
        item["terminal_status"] = "SCORED"
        final_rows.extend(result_rows)
        write_json(ledger_path, ledger)
        print(
            f"TERM_AUDIT_REVIEW {packet_index}/{len(packet_ids)} "
            f"{packet_id} SCORED {resolution}",
            flush=True,
        )
    strict_rows = [
        value
        for value in read_jsonl(audit_dir / "review_results.jsonl")
        if value.get("resolution") == "STRICT_LITERAL"
    ]
    all_rows = sorted(
        [*strict_rows, *final_rows],
        key=lambda value: (value["arm"], value["occurrence_id"]),
    )
    write_jsonl(audit_dir / "review_results.jsonl", all_rows)
    _update_alignments(audit_dir, all_rows)
    provenance = read_json(audit_dir / "provenance.json")
    provenance["review"] = {
        **{
            key: value for key, value in prompt_metadata.items() if key != "task_hashes"
        },
        "task_count": len(tasks),
        "scored_tasks": sum(
            value.get("terminal_status") == "SCORED"
            for value in ledger["items"].values()
        ),
        "failed_tasks": failed,
        "A_calls": sum(
            "A" in value.get("calls", {}) for value in ledger["items"].values()
        ),
        "B_calls": sum(
            "B" in value.get("calls", {}) for value in ledger["items"].values()
        ),
        "C_calls": sum(
            "C" in value.get("calls", {}) for value in ledger["items"].values()
        ),
    }
    provenance["status"] = "REVIEWED" if not failed else "REVIEW_INCOMPLETE"
    write_json(audit_dir / "provenance.json", provenance)
    return {
        "status": "COMPLETE" if not failed else "COMPLETE_WITH_FAILURES",
        "tasks": len(tasks),
        "failed": failed,
        "results": len(all_rows),
        "A_calls": provenance["review"]["A_calls"],
        "B_calls": provenance["review"]["B_calls"],
        "C_calls": provenance["review"]["C_calls"],
    }


def build_pair_rows(
    pairs: list[dict[str, Any]],
    t5_rows: list[dict[str, Any]],
    baseline_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    indexes = {
        "T5": {value["occurrence_id"]: value for value in t5_rows},
        "baseline": {value["occurrence_id"]: value for value in baseline_rows},
    }
    result: list[dict[str, Any]] = []
    for pair in pairs:
        row = dict(pair)
        for arm in ARMS:
            left = indexes[arm][pair["occurrence_id_i"]]
            right = indexes[arm][pair["occurrence_id_j"]]
            scorable = left["status"] == right["status"] == "ALIGNED"
            consistent = (
                int(
                    left["normalized_observed_target"]
                    == right["normalized_observed_target"]
                )
                if scorable
                else None
            )
            row[f"{arm}_status_i"] = left["status"]
            row[f"{arm}_status_j"] = right["status"]
            row[f"{arm}_span_i"] = left.get("observed_target_span")
            row[f"{arm}_span_j"] = right.get("observed_target_span")
            row[f"{arm}_scorable"] = scorable
            row[f"{arm}_consistent"] = consistent
        paired = bool(row["T5_scorable"] and row["baseline_scorable"])
        row["paired_scorable"] = paired
        if paired:
            t5 = int(row["T5_consistent"])
            baseline = int(row["baseline_consistent"])
            row["paired_delta"] = t5 - baseline
            row["paired_outcome"] = (
                "WIN" if t5 > baseline else "LOSS" if t5 < baseline else "TIE"
            )
        else:
            row["paired_delta"] = None
            row["paired_outcome"] = "NOT_PAIRED"
        result.append(row)
    return result


def validate_outputs(run_dir: Path) -> list[str]:
    root = repo_root(run_dir)
    audit_dir = run_dir / "term_audit"
    errors: list[str] = []
    manifest = read_json(run_dir / "input_manifest.json")
    label = str(manifest.get("run_label") or "RUN")
    expected_outputs = (
        tuple(
            value
            for value in EXPECTED_OUTPUTS
            if value
            not in {
                "comparison_by_direction.csv",
                "comparison_by_direction.md",
                "comparison_by_document.csv",
                "comparison_by_document.md",
                "decision_audit_T5.md",
                "ltcr_T5_vs_baseline.md",
            }
        )
        + (
            f"decision_audit_{label}.md",
            f"ltcr_{label}_vs_baseline.md",
            "term_occurrences_detailed.csv",
        )
        if is_single_publication_profile(manifest)
        else EXPECTED_OUTPUTS
    )
    missing = [value for value in expected_outputs if not (audit_dir / value).is_file()]
    if missing:
        return [f"term audit missing outputs: {missing}"]
    universe = read_json(audit_dir / "source_term_universe.json")
    files = universe.get("decision_files", [])
    expected_documents = (
        1 if is_single_publication_profile(manifest) else EXPECTED_DOCUMENT_COUNT
    )
    if (
        len(files) != expected_documents
        or len({value.get("document_id") for value in files}) != expected_documents
    ):
        errors.append(
            f"decision audit must contain {expected_documents} unique decision files"
        )
    occurrences = read_jsonl(audit_dir / "source_occurrences.jsonl")
    occurrence_ids = [value.get("occurrence_id") for value in occurrences]
    if len(occurrence_ids) != len(set(occurrence_ids)):
        errors.append("source occurrence ids are not unique")
    pairs = read_jsonl(audit_dir / "cross_page_pair_universe.jsonl")
    pair_ids = [value.get("pair_id") for value in pairs]
    if len(pair_ids) != len(set(pair_ids)):
        errors.append("cross-page pair ids are not unique")
    alignments: dict[str, list[dict[str, Any]]] = {}
    for arm in ARMS:
        rows = read_jsonl(audit_dir / f"occurrence_alignment_{arm}.jsonl")
        alignments[arm] = rows
        ids = [value.get("occurrence_id") for value in rows]
        if set(ids) != set(occurrence_ids) or len(ids) != len(set(ids)):
            errors.append(f"{arm} alignment occurrence universe mismatch")
        pending = [
            value for value in rows if value.get("status") not in ALIGNMENT_STATUSES
        ]
        if pending:
            errors.append(f"{arm} has {len(pending)} non-terminal alignments")
        for value in rows:
            if value.get("status") == "ALIGNED" and (
                value.get("observed_target_span") is None
                or value.get("normalized_observed_target") is None
                or value.get("target_page") is None
                or not isinstance(value.get("alignment_provenance"), dict)
            ):
                errors.append(
                    f"{arm} aligned occurrence lacks evidence: {value.get('occurrence_id')}"
                )
                break
    pair_rows = build_pair_rows(pairs, alignments["T5"], alignments["baseline"])
    csv_rows = _read_csv(audit_dir / "ltcr_pairs_detailed.csv")
    if len(csv_rows) != len(pair_rows):
        errors.append("LTCR pair CSV row count does not match frozen universe")
    if not is_single_publication_profile(manifest):
        comparison_document = _read_csv(audit_dir / "comparison_by_document.csv")
        if {value.get("document_id") for value in comparison_document} != {
            value.get("sample_id") for value in manifest.get("documents", [])
        }:
            errors.append("per-document comparison does not cover every document")
        comparison_direction = _read_csv(audit_dir / "comparison_by_direction.csv")
        if {value.get("direction") for value in comparison_direction} != {
            "EN_TO_ZH",
            "ZH_TO_EN",
        }:
            errors.append("direction comparison must contain EN_TO_ZH and ZH_TO_EN")
    provenance = read_json(audit_dir / "provenance.json")
    changed = [
        path
        for path, expected in provenance.get("protected_artifact_hashes", {}).items()
        if not _resolve(path, root).is_file()
        or sha256_file(_resolve(path, root)) != expected
    ]
    if changed:
        errors.append(f"protected layout/MQM artifacts changed: {changed[:10]}")
    report_text = (run_dir / "final/evaluation_report.md").read_text(encoding="utf-8")
    targets = (
        (
            "../term_audit/summary.md",
            f"../term_audit/decision_audit_{manifest.get('run_label', 'RUN')}.md",
        )
        if is_single_publication_profile(manifest)
        else ("../term_audit/summary.md", "../term_audit/decision_audit_T5.md")
    )
    for target in targets:
        if target not in report_text:
            errors.append(f"final report is missing term-audit link {target}")
    return errors


def _read_csv(path: Path) -> list[dict[str, str]]:
    import csv

    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


__all__ = [
    "ALIGNMENT_STATUSES",
    "ARMS",
    "EXPECTED_OUTPUTS",
    "build_pair_rows",
    "decision_identity_status",
    "normalize_observed",
    "prepare",
    "review",
    "strict_literal_alignment",
    "validate_outputs",
]

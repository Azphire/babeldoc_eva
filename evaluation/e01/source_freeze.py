"""Build and verify the E01/P03 source-only evaluation freeze.

Only P01 audit artifacts, corpus-owner annotations, human decisions, and the
fixed source PDFs are inputs.  Translation outputs are deliberately absent
from every path assembled by this module.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

from .pdf_metrics import _image_records
from .pdf_metrics import _pymupdf
from .pdf_metrics import _text_blocks
from .terminology import leftmost_longest_occurrences
from .terminology import normalize_term_text


EXPECTED = {
    "documents": 12,
    "pages": 85,
    "page_boundaries": 73,
    "page_boundary_positive": 9,
    "page_boundary_negative": 64,
    "column_candidates": 24,
    "column_continue": 16,
    "column_no": 8,
    "term_rows": 107,
    "page_labels": 85,
    "human_page_kinds": 53,
    "human_drop_caps": 4,
    "glossaries": 8,
}

OUTPUT_FILENAMES = (
    "documents.json",
    "term_decisions.json",
    "term_occurrences.json",
    "seams.json",
    "column_boundaries.json",
    "pages.json",
    "assets.json",
    "reading_order.json",
    "reviewer_adjudications.json",
)


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_json_sha256(path: Path) -> str:
    canonical = json.dumps(
        _read_json(path), ensure_ascii=False, separators=(",", ":"), sort_keys=True
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def _canonical_text_sha256(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _relative(path: Path, repo_root: Path) -> str:
    return path.resolve().relative_to(repo_root.resolve()).as_posix()


def _rounded_box(value: Any) -> list[float]:
    return [round(float(part), 4) for part in value]


def _source_normalized(value: str) -> str:
    return normalize_term_text(value, english=False)


def _compact(value: str) -> str:
    return "".join(_source_normalized(value).casefold().split())


def _decision_payload(path: Path | None) -> dict[str, Any]:
    if path is None:
        return {}
    value = _read_json(path)
    return value if isinstance(value, dict) else {}


def _decision_terms(value: dict[str, Any]) -> list[tuple[str, str]]:
    terms = value.get("terms", {})
    if terms == []:
        return []
    if not isinstance(terms, dict):
        raise ValueError("human terms must be an object or an empty array")
    output: list[tuple[str, str]] = []
    for source, target in terms.items():
        if not isinstance(source, str) or not source.strip():
            raise ValueError("human term source must be a non-empty string")
        if not isinstance(target, str) or not target.strip():
            raise ValueError(f"human target for {source!r} must be a non-empty string")
        output.append((source, target))
    return output


def _decision_mapping(value: dict[str, Any], key: str) -> dict[str, str]:
    mapping = value.get(key, {})
    if mapping is None:
        return {}
    if not isinstance(mapping, dict):
        raise ValueError(f"{key} must be an object")
    return {str(name): str(result) for name, result in mapping.items()}


def _human_inputs(
    repo_root: Path,
    audit_manifest: dict[str, Any],
    annotation_inventory: dict[str, Any],
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, dict[str, Any]],
    list[dict[str, Any]],
]:
    inventory_rows = {
        row["sample"]: row
        for row in annotation_inventory["per_sample_human_decisions"]
    }
    documents: list[dict[str, Any]] = []
    term_rows: list[dict[str, Any]] = []
    decisions: dict[str, dict[str, Any]] = {}
    conflicts: list[dict[str, Any]] = []

    for audit_document in audit_manifest["documents"]:
        sample = str(audit_document["sample"])
        inventory = inventory_rows[sample]
        decision_relative = inventory.get("decision_file")
        decision_path = repo_root / decision_relative if decision_relative else None
        decision = _decision_payload(decision_path)
        decisions[sample] = decision
        page_kinds = _decision_mapping(decision, "page_kinds")
        drop_caps = _decision_mapping(decision, "drop_caps")
        terms = _decision_terms(decision)

        seen: dict[str, tuple[str, str]] = {}
        document_term_ids: list[str] = []
        for index, (source, target) in enumerate(terms, start=1):
            term_id = f"term:{sample}:{index:03d}"
            normalized = _source_normalized(source)
            normalized_key = normalized.casefold()
            previous = seen.get(normalized_key)
            if previous is not None and previous[1] != target:
                conflicts.append(
                    {
                        "sample": sample,
                        "normalized_source": normalized,
                        "first_source": previous[0],
                        "first_target": previous[1],
                        "conflicting_source": source,
                        "conflicting_target": target,
                    }
                )
            else:
                seen[normalized_key] = (source, target)
            term_rows.append(
                {
                    "term_id": term_id,
                    "document_id": sample,
                    "row_index": index,
                    "source": source,
                    "target": target,
                    "source_nfkc": normalized,
                    "target_nfkc": _source_normalized(target),
                    "decision_file": decision_relative,
                    "review_provenance": "HUMAN",
                }
            )
            document_term_ids.append(term_id)

        glossary_relative = (
            f"evaluation/e01/frozen/source/glossaries/{sample}.csv"
            if terms
            else None
        )
        documents.append(
            {
                "document_id": sample,
                "sample": sample,
                "source_pdf": audit_document["path"],
                "source_sha256": audit_document["actual_sha256"],
                "pages": audit_document["actual_pages"],
                "source_lang": audit_document["source_lang"],
                "target_lang": audit_document["target_lang"],
                "direction": audit_document["direction"],
                "decision_file": decision_relative,
                "term_ids": document_term_ids,
                "human_page_kinds": page_kinds,
                "human_drop_caps": drop_caps,
                "glossary_csv": glossary_relative,
                "run_manifest_included": True,
            }
        )
    return documents, term_rows, decisions, conflicts


def _grid_candidate(paragraphs: list[dict[str, Any]], width: float) -> dict[str, Any]:
    if not paragraphs or width <= 0:
        return {
            "method": "paragraph_x_anchor_clusters",
            "column_count_candidate": 0,
            "x_anchors": [],
        }
    values = sorted(float(item["bbox"][0]) / width for item in paragraphs)
    clusters: list[list[float]] = []
    for value in values:
        if not clusters or value - sum(clusters[-1]) / len(clusters[-1]) > 0.08:
            clusters.append([value])
        else:
            clusters[-1].append(value)
    anchors = [
        {"x_ratio": round(sum(group) / len(group), 4), "paragraphs": len(group)}
        for group in clusters
    ]
    return {
        "method": "paragraph_x_anchor_clusters",
        "column_count_candidate": min(len(anchors), 8),
        "x_anchors": anchors,
    }


def _formula_or_placeholder(text: str) -> list[str]:
    kinds: list[str] = []
    if re.search(r"[=∑∫√±×÷≈≠≤≥]|\b[A-Za-z]\s*[=<>]\s*[-+\dA-Za-z]", text):
        kinds.append("formula_candidate")
    if re.search(r"\{\{[^{}]+\}\}|<[^<>\n]+>|\[(?:placeholder|figure|image)[^\]]*\]", text, re.I):
        kinds.append("placeholder_candidate")
    return kinds


def _page_number_candidate(text: str) -> bool:
    return bool(re.fullmatch(r"(?:page\s*)?[ivxlcdm\d]{1,8}", text.strip(), re.I))


def _extract_sources(
    repo_root: Path,
    documents: list[dict[str, Any]],
    page_labels: dict[str, Any],
) -> tuple[
    list[dict[str, Any]],
    list[dict[str, Any]],
    list[dict[str, Any]],
    dict[str, dict[int, list[dict[str, Any]]]],
    list[dict[str, Any]],
]:
    pymupdf = _pymupdf()
    page_rows: list[dict[str, Any]] = []
    page_assets: list[dict[str, Any]] = []
    reading_pages: list[dict[str, Any]] = []
    paragraphs_by_document: dict[str, dict[int, list[dict[str, Any]]]] = {}
    failures: list[dict[str, Any]] = []

    for document in documents:
        sample = document["sample"]
        source_path = repo_root / document["source_pdf"]
        expected_pages = int(document["pages"])
        pdf = pymupdf.open(source_path)
        try:
            if len(pdf) != expected_pages:
                raise ValueError(
                    f"{sample}: PDF has {len(pdf)} pages, expected {expected_pages}"
                )
            document_paragraphs: dict[int, list[dict[str, Any]]] = {}
            for page_number in range(1, expected_pages + 1):
                page = pdf[page_number - 1]
                width = float(page.rect.width)
                height = float(page.rect.height)
                paragraph_rows: list[dict[str, Any]] = []
                image_rows: list[dict[str, Any]] = []
                header_footer: list[dict[str, Any]] = []
                page_numbers: list[dict[str, Any]] = []
                formula_placeholders: list[dict[str, Any]] = []
                extraction_error: str | None = None
                try:
                    for index, block in enumerate(_text_blocks(page), start=1):
                        text = _source_normalized(str(block["text"]))
                        if not text:
                            continue
                        paragraph_id = f"{sample}:p{page_number}:paragraph:{index:03d}"
                        bbox = _rounded_box(block["bbox"])
                        paragraph = {
                            "paragraph_id": paragraph_id,
                            "document_id": sample,
                            "page": page_number,
                            "extraction_index": index,
                            "bbox": bbox,
                            "text": text,
                            "text_nfkc": text,
                            "visible_characters": sum(not char.isspace() for char in text),
                        }
                        paragraph_rows.append(paragraph)
                        zone = None
                        if bbox[1] <= height * 0.12:
                            zone = "header_candidate"
                        elif bbox[3] >= height * 0.88:
                            zone = "footer_candidate"
                        if zone:
                            header_footer.append(
                                {
                                    "element_ref": paragraph_id,
                                    "kind": zone,
                                    "text": text,
                                    "bbox": bbox,
                                }
                            )
                            if _page_number_candidate(text):
                                page_numbers.append(
                                    {
                                        "element_ref": paragraph_id,
                                        "text": text,
                                        "bbox": bbox,
                                    }
                                )
                        kinds = _formula_or_placeholder(text)
                        if kinds:
                            formula_placeholders.append(
                                {
                                    "element_ref": paragraph_id,
                                    "kinds": kinds,
                                    "text": text,
                                    "bbox": bbox,
                                }
                            )
                    for index, image in enumerate(_image_records(page), start=1):
                        image_rows.append(
                            {
                                "asset_id": f"{sample}:p{page_number}:image:{index:03d}",
                                "document_id": sample,
                                "page": page_number,
                                "bbox": _rounded_box(image["bbox"]),
                                "pixel_digest": image["digest"],
                                "fixed_source_asset": True,
                            }
                        )
                except Exception as error:  # retained as an explicit denominator ledger
                    extraction_error = f"{type(error).__name__}: {error}"
                    failures.append(
                        {
                            "document_id": sample,
                            "page": page_number,
                            "source_pdf": document["source_pdf"],
                            "error": extraction_error,
                        }
                    )

                document_paragraphs[page_number] = paragraph_rows
                visible_characters = sum(
                    item["visible_characters"] for item in paragraph_rows
                )
                pure_image = visible_characters == 0 and bool(image_rows)
                page_id = f"{sample}:p{page_number}"
                labels = list(page_labels.get(f"{sample}.pdf", {}).get(str(page_number), []))
                page_kind = document["human_page_kinds"].get(str(page_number))
                drop_caps = [
                    {"element_ref": key, "decision": decision, "review_provenance": "HUMAN"}
                    for key, decision in document["human_drop_caps"].items()
                    if re.match(rf"p{page_number}(?:#|$)", key)
                ]
                page_rows.append(
                    {
                        "page_id": page_id,
                        "document_id": sample,
                        "page": page_number,
                        "page_labels": labels,
                        "human_page_kind": page_kind,
                        "page_kind_review_provenance": "HUMAN" if page_kind else None,
                        "drop_caps": drop_caps,
                        "width": round(width, 4),
                        "height": round(height, 4),
                        "rotation": int(page.rotation),
                        "media_box": _rounded_box(page.mediabox),
                        "crop_box": _rounded_box(page.cropbox),
                        "paragraph_count": len(paragraph_rows),
                        "visible_text_characters": visible_characters,
                        "fixed_image_count": len(image_rows),
                        "pure_image_page": pure_image,
                        "searchability_class": (
                            "PURE_IMAGE"
                            if pure_image
                            else "TEXT_PRESENT"
                            if visible_characters
                            else "NO_VISIBLE_CONTENT"
                        ),
                        "base_grid_candidate": _grid_candidate(paragraph_rows, width),
                        "source_extraction_error": extraction_error,
                    }
                )
                page_assets.append(
                    {
                        "page_id": page_id,
                        "document_id": sample,
                        "page": page_number,
                        "paragraphs": paragraph_rows,
                        "fixed_images": image_rows,
                        "header_footer_candidates": header_footer,
                        "page_number_candidates": page_numbers,
                        "formula_placeholder_candidates": formula_placeholders,
                    }
                )
                paragraph_ids = [item["paragraph_id"] for item in paragraph_rows]
                reading_pages.append(
                    {
                        "page_id": page_id,
                        "document_id": sample,
                        "page": page_number,
                        "ordered_elements": paragraph_ids,
                        "edges": [
                            {
                                "from": left,
                                "to": right,
                                "kind": "WITHIN_PAGE_EXTRACTED_ORDER",
                            }
                            for left, right in zip(paragraph_ids, paragraph_ids[1:])
                        ],
                        "method": "P02_PYMUPDF_TEXT_BLOCK_EXTRACTION_ORDER",
                    }
                )
            paragraphs_by_document[sample] = document_paragraphs
        finally:
            pdf.close()
    return page_rows, page_assets, reading_pages, paragraphs_by_document, failures


def _assembled_page(
    paragraphs: list[dict[str, Any]],
) -> tuple[str, list[tuple[int, int, str]]]:
    parts: list[str] = []
    spans: list[tuple[int, int, str]] = []
    cursor = 0
    for paragraph in paragraphs:
        if parts:
            parts.append(" ")
            cursor += 1
        text = paragraph["text_nfkc"]
        start = cursor
        parts.append(text)
        cursor += len(text)
        spans.append((start, cursor, paragraph["paragraph_id"]))
    return "".join(parts), spans


def _overlapping_paragraphs(
    start: int, end: int, spans: list[tuple[int, int, str]]
) -> list[str]:
    return [paragraph_id for left, right, paragraph_id in spans if start < right and end > left]


def _all_term_candidates(
    text: str, terms: list[dict[str, Any]], english: bool
) -> list[tuple[int, int, str, str]]:
    haystack = normalize_term_text(text, english=english)
    candidates: list[tuple[int, int, str, str]] = []
    for term in terms:
        source = normalize_term_text(term["source"], english=english)
        start = 0
        while source:
            position = haystack.find(source, start)
            if position < 0:
                break
            candidates.append(
                (position, position + len(source), term["term_id"], source)
            )
            start = position + 1
    return sorted(candidates, key=lambda item: (item[0], -(item[1] - item[0]), item[2]))


def _term_census(
    documents: list[dict[str, Any]],
    term_rows: list[dict[str, Any]],
    paragraphs_by_document: dict[str, dict[int, list[dict[str, Any]]]],
    failures: list[dict[str, Any]],
) -> dict[str, Any]:
    rows_by_document: dict[str, list[dict[str, Any]]] = {}
    for row in term_rows:
        rows_by_document.setdefault(row["document_id"], []).append(row)
    failed_documents = {item["document_id"] for item in failures}
    occurrences: list[dict[str, Any]] = []
    covered: list[dict[str, Any]] = []

    for document in documents:
        sample = document["sample"]
        terms = rows_by_document.get(sample, [])
        english = document["source_lang"].lower().startswith("en")
        counters: Counter[str] = Counter()
        for page_number, paragraphs in paragraphs_by_document[sample].items():
            page_text, paragraph_spans = _assembled_page(paragraphs)
            selected_raw = leftmost_longest_occurrences(
                page_text, terms, page=page_number, english=english
            )
            selected_keys = {
                (item["start"], item["end"], item["term_id"]): item
                for item in selected_raw
            }
            selected_ids: dict[tuple[int, int, str], str] = {}
            for selected in selected_raw:
                term_id = selected["term_id"]
                counters[term_id] += 1
                occurrence_id = f"{term_id}:occurrence:{counters[term_id]:04d}"
                key = (selected["start"], selected["end"], term_id)
                selected_ids[key] = occurrence_id
                paragraph_ids = _overlapping_paragraphs(
                    selected["start"], selected["end"], paragraph_spans
                )
                occurrences.append(
                    {
                        "occurrence_id": occurrence_id,
                        "term_id": term_id,
                        "document_id": sample,
                        "page": page_number,
                        "paragraph_id": paragraph_ids[0] if paragraph_ids else None,
                        "paragraph_ids": paragraph_ids,
                        "source_span": {
                            "coordinate_space": "NFKC_COLLAPSED_PAGE_TEXT",
                            "start": selected["start"],
                            "end": selected["end"],
                            "text": page_text[selected["start"] : selected["end"]],
                        },
                        "prescribed_translation": next(
                            row["target"] for row in terms if row["term_id"] == term_id
                        ),
                        "selection_rule": "LEFTMOST_LONGEST",
                    }
                )

            for start, end, term_id, source in _all_term_candidates(
                page_text, terms, english
            ):
                key = (start, end, term_id)
                if key in selected_keys:
                    continue
                covering = next(
                    (
                        candidate
                        for candidate in selected_raw
                        if start < candidate["end"] and end > candidate["start"]
                    ),
                    None,
                )
                covering_key = (
                    (covering["start"], covering["end"], covering["term_id"])
                    if covering
                    else None
                )
                covered.append(
                    {
                        "covered_match_id": f"covered:{sample}:p{page_number}:{len(covered) + 1:05d}",
                        "document_id": sample,
                        "page": page_number,
                        "term_id": term_id,
                        "source_nfkc": source,
                        "source_span": {
                            "coordinate_space": "NFKC_COLLAPSED_PAGE_TEXT",
                            "start": start,
                            "end": end,
                            "text": page_text[start:end],
                        },
                        "paragraph_ids": _overlapping_paragraphs(start, end, paragraph_spans),
                        "reason": (
                            "SAME_START_SHORTER_NESTED_TERM"
                            if covering and start == covering["start"]
                            else "OVERLAPS_EARLIER_LONGER_SELECTION"
                        ),
                        "covering_occurrence_id": (
                            selected_ids.get(covering_key) if covering_key else None
                        ),
                        "covering_term_id": covering["term_id"] if covering else None,
                    }
                )

    occurrence_counts = Counter(item["term_id"] for item in occurrences)
    covered_counts = Counter(item["term_id"] for item in covered)
    accounting: list[dict[str, Any]] = []
    for term in term_rows:
        selected_count = occurrence_counts[term["term_id"]]
        covered_count = covered_counts[term["term_id"]]
        if selected_count:
            status = "FOUND"
        elif covered_count:
            status = "COVERED_ONLY"
        elif term["document_id"] in failed_documents:
            status = "EXTRACTION_INCOMPLETE"
        else:
            status = "ZERO_OCCURRENCE"
        accounting.append(
            {
                "term_id": term["term_id"],
                "document_id": term["document_id"],
                "selected_occurrences": selected_count,
                "covered_matches": covered_count,
                "raw_matches": selected_count + covered_count,
                "status": status,
            }
        )
    return {
        "schema_version": 1,
        "stage": "E01/P03",
        "normalization": "NFKC_REMOVE_SOFT_HYPHEN_COLLAPSE_WHITESPACE_CASEFOLD_ENGLISH",
        "selection_rule": "LEFTMOST_LONGEST",
        "occurrences": occurrences,
        "covered_matches": covered,
        "term_accounting": accounting,
        "zero_occurrence_term_ids": [
            item["term_id"] for item in accounting if item["status"] == "ZERO_OCCURRENCE"
        ],
        "source_extraction_failures": failures,
    }


def _page_endpoint(
    paragraphs_by_document: dict[str, dict[int, list[dict[str, Any]]]],
    sample: str,
    page: int,
    tail: bool,
) -> dict[str, Any]:
    paragraphs = paragraphs_by_document.get(sample, {}).get(page, [])
    paragraph = paragraphs[-1] if tail and paragraphs else paragraphs[0] if paragraphs else None
    role = "left_tail" if tail else "right_head"
    return {
        "member_id": f"{sample}:p{page}:{role}",
        "role": role,
        "page": page,
        "paragraph_id": paragraph["paragraph_id"] if paragraph else None,
        "element_ref": paragraph["paragraph_id"] if paragraph else f"{sample}:p{page}",
        "source_text": paragraph["text"] if paragraph else "",
    }


def _annotated_seam_hints(note: str) -> tuple[str, str] | None:
    quoted = re.search(r"['\u2018\u2019\u201c\u201d]([^'\u2018\u2019\u201c\u201d]+)['\u2018\u2019\u201c\u201d]\s*(?:->|/)\s*['\u2018\u2019\u201c\u201d]([^'\u2018\u2019\u201c\u201d]+)['\u2018\u2019\u201c\u201d]", note)
    if quoted:
        return quoted.group(1).strip(), quoted.group(2).strip()
    body = note.split(":", maxsplit=1)[1] if ":" in note else note
    if " / " not in body:
        return None
    left, right = body.split(" / ", maxsplit=1)
    return left.strip(), right.strip()


def _best_annotated_fragment(
    paragraphs: list[dict[str, Any]], raw_hint: str, *, tail: bool
) -> tuple[str, str] | None:
    hint = raw_hint.strip(" '\"\u2018\u2019\u201c\u201d")
    compact_hint = _compact(hint)
    if not compact_hint:
        return None
    best: tuple[int, str, str, str] | None = None
    indexes = range(len(compact_hint)) if tail else range(len(compact_hint), 0, -1)
    for index in indexes:
        candidate = compact_hint[index:] if tail else compact_hint[:index]
        if len(candidate) < 2:
            continue
        for paragraph in paragraphs:
            paragraph_text = str(paragraph["text"])
            compact_paragraph = _compact(paragraph_text)
            position = compact_paragraph.find(candidate)
            if position >= 0:
                normalized = _source_normalized(paragraph_text)
                character_map: list[int] = []
                for character_index, character in enumerate(normalized):
                    if character.isspace():
                        continue
                    character_map.extend([character_index] * len(character.casefold()))
                if position + len(candidate) <= len(character_map):
                    source_fragment = normalized[
                        character_map[position] : character_map[position + len(candidate) - 1] + 1
                    ]
                else:
                    source_fragment = candidate
                value = (
                    len(candidate),
                    source_fragment,
                    paragraph["paragraph_id"],
                    candidate,
                )
                if best is None or value[0] > best[0]:
                    best = value
        if best and ((tail and index == 0) or (not tail and index == len(compact_hint))):
            break
    if best is None:
        return None
    return best[1], best[2]


def _seams(
    repo_root: Path,
    documents: list[dict[str, Any]],
    paragraphs_by_document: dict[str, dict[int, list[dict[str, Any]]]],
) -> list[dict[str, Any]]:
    chain_labels = _read_json(repo_root / "corpus/chain_labels.user.json")
    output: list[dict[str, Any]] = []
    for document in documents:
        sample = document["sample"]
        values = chain_labels.get(f"{sample}.pdf", {})
        for boundary, decision in values.items():
            left_text, right_text = boundary.split("->", maxsplit=1)
            left_page = int(left_text)
            right_page = int(right_text)
            positive = decision.get("link")
            if not isinstance(positive, bool):
                raise ValueError(f"missing human page-boundary label: {sample} {boundary}")
            members = [
                _page_endpoint(paragraphs_by_document, sample, left_page, True),
                _page_endpoint(paragraphs_by_document, sample, right_page, False),
            ]
            hint_origin = None
            if positive:
                hints = _annotated_seam_hints(str(decision.get("note", "")))
                if hints:
                    left_match = _best_annotated_fragment(
                        paragraphs_by_document[sample][left_page], hints[0], tail=True
                    )
                    right_match = _best_annotated_fragment(
                        paragraphs_by_document[sample][right_page], hints[1], tail=False
                    )
                    if left_match and right_match:
                        members[0].update(
                            {
                                "paragraph_id": left_match[1],
                                "element_ref": left_match[1],
                                "source_text": left_match[0],
                            }
                        )
                        members[1].update(
                            {
                                "paragraph_id": right_match[1],
                                "element_ref": right_match[1],
                                "source_text": right_match[0],
                            }
                        )
                        hint_origin = "HUMAN_ANNOTATION_NOTE_SOURCE_FRAGMENT"
            output.append(
                {
                    "seam_id": f"page-seam:{sample}:{boundary}",
                    "document_id": sample,
                    "kind": "PAGE",
                    "left_page": left_page,
                    "right_page": right_page,
                    "positive": positive,
                    "human_label": "CONTINUES" if positive else "DOES_NOT_CONTINUE",
                    "review_provenance": "HUMAN",
                    "annotation_note": decision.get("note"),
                    "member_hint_origin": hint_origin,
                    "members": members,
                    "source_text": {
                        "left_tail": members[0]["source_text"],
                        "right_head": members[1]["source_text"],
                    },
                    "positive_seam_mqm_denominator": positive,
                    "negative_upstream_merge_guard": not positive,
                }
            )
    return output


def _find_paragraph(
    paragraphs: list[dict[str, Any]], snippet: str
) -> str | None:
    needle = _compact(snippet)
    if not needle:
        return None
    for paragraph in paragraphs:
        haystack = _compact(paragraph["text"])
        if needle in haystack or haystack in needle:
            return paragraph["paragraph_id"]
    return None


def _column_boundaries(
    repo_root: Path,
    paragraphs_by_document: dict[str, dict[int, list[dict[str, Any]]]],
) -> list[dict[str, Any]]:
    payload = _read_json(repo_root / "reviews/column_pairs.adjudication.json")
    output: list[dict[str, Any]] = []
    seen: set[tuple[str, int, int, int, str]] = set()
    for index, pair in enumerate(payload.get("pairs", []), start=1):
        required = ("sample", "page", "tail_column", "head_column", "continues")
        if any(key not in pair for key in required) or not isinstance(pair["continues"], bool):
            raise ValueError(f"column candidate {index} has missing human fields")
        key = (
            str(pair["sample"]),
            int(pair["page"]),
            int(pair["tail_column"]),
            int(pair["head_column"]),
            str(pair.get("pairing", "column")),
        )
        if key in seen:
            raise ValueError(f"duplicate/conflicting column candidate: {key}")
        seen.add(key)
        sample, page, tail_column, head_column, pairing = key
        paragraphs = paragraphs_by_document.get(sample, {}).get(page, [])
        tail_text = str(pair.get("tail_last_line", ""))
        head_text = str(pair.get("head_first_line", ""))
        tail_ref = _find_paragraph(paragraphs, tail_text)
        head_ref = _find_paragraph(paragraphs, head_text)
        output.append(
            {
                "boundary_id": f"column-boundary:{sample}:p{page}:{tail_column}->{head_column}:{pairing}",
                "document_id": sample,
                "page": page,
                "tail_column": tail_column,
                "head_column": head_column,
                "pairing": pairing,
                "column_count": pair.get("column_count"),
                "continues": pair["continues"],
                "human_label": "CONTINUES" if pair["continues"] else "DOES_NOT_CONTINUE",
                "review_provenance": "HUMAN",
                "reason": pair.get("reason"),
                "source_members": [
                    {
                        "role": "tail",
                        "column": tail_column,
                        "source_text": tail_text,
                        "paragraph_id": tail_ref,
                        "element_ref": tail_ref,
                    },
                    {
                        "role": "head",
                        "column": head_column,
                        "source_text": head_text,
                        "paragraph_id": head_ref,
                        "element_ref": head_ref,
                    },
                ],
                "reading_flow_transition_determinable": True,
                "mid_unit_column_break_denominator": pair["continues"],
                "source_measurement_score_context_only": pair.get("measured_score"),
            }
        )
    return output


def _reading_order(
    reading_pages: list[dict[str, Any]],
    seams: list[dict[str, Any]],
    column_boundaries: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "stage": "E01/P03",
        "pages": reading_pages,
        "page_transitions": [
            {
                "seam_id": seam["seam_id"],
                "document_id": seam["document_id"],
                "from": seam["members"][0]["element_ref"],
                "to": seam["members"][1]["element_ref"],
                "semantic_continuation": seam["positive"],
                "review_provenance": "HUMAN",
            }
            for seam in seams
        ],
        "column_transitions": [
            {
                "boundary_id": boundary["boundary_id"],
                "document_id": boundary["document_id"],
                "page": boundary["page"],
                "from": boundary["source_members"][0]["element_ref"],
                "to": boundary["source_members"][1]["element_ref"],
                "semantic_continuation": boundary["continues"],
                "determinable": boundary["reading_flow_transition_determinable"],
                "review_provenance": "HUMAN",
            }
            for boundary in column_boundaries
        ],
    }


def _write_glossaries(
    out_dir: Path, documents: list[dict[str, Any]], term_rows: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    glossary_dir = out_dir / "glossaries"
    glossary_dir.mkdir(parents=True, exist_ok=True)
    terms_by_document: dict[str, list[dict[str, Any]]] = {}
    for term in term_rows:
        terms_by_document.setdefault(term["document_id"], []).append(term)
    expected_names = {
        f"{document['sample']}.csv"
        for document in documents
        if terms_by_document.get(document["sample"])
    }
    for stale in glossary_dir.glob("*.csv"):
        if stale.name not in expected_names:
            stale.unlink()
    records: list[dict[str, Any]] = []
    for document in documents:
        sample = document["sample"]
        terms = terms_by_document.get(sample, [])
        if not terms:
            continue
        path = glossary_dir / f"{sample}.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=("source", "target", "tgt_lng"),
                lineterminator="\n",
            )
            writer.writeheader()
            for term in terms:
                writer.writerow(
                    {
                        "source": term["source"],
                        "target": term["target"],
                        "tgt_lng": document["target_lang"],
                    }
                )
        records.append(
            {
                "document_id": sample,
                "path": path.name,
                "rows": len(terms),
                "term_ids": [term["term_id"] for term in terms],
                "sha256": _canonical_text_sha256(path),
                "hash_method": "UTF8_TEXT_LF_SHA256",
                "babeldoc_columns": ["source", "target", "tgt_lng"],
            }
        )
    return records


def _count_page_kinds(pages: list[dict[str, Any]]) -> int:
    return sum(item["human_page_kind"] is not None for item in pages)


def _count_drop_caps(pages: list[dict[str, Any]]) -> int:
    return sum(len(item["drop_caps"]) for item in pages)


def freeze_source(audit_dir: Path, out_dir: Path) -> dict[str, Any]:
    audit_dir = audit_dir.resolve()
    out_dir = out_dir.resolve()
    repo_root = audit_dir.parents[3]
    audit_manifest = _read_json(audit_dir / "input_manifest.json")
    annotation_inventory = _read_json(audit_dir / "annotation_inventory.json")

    if audit_manifest.get("scope") != "source PDFs only":
        raise ValueError("P01 input manifest is not source-only")
    if audit_manifest.get("totals", {}).get("fully_verified_documents") != 12:
        raise ValueError("P01 did not fully verify all 12 source PDFs")
    if not all(annotation_inventory.get("counts_match", {}).values()):
        raise ValueError("P01 annotation inventory counts do not match")

    documents, term_rows, decisions, conflicts = _human_inputs(
        repo_root, audit_manifest, annotation_inventory
    )
    if conflicts:
        raise ValueError(
            "human term conflicts require reviewer adjudication before freeze: "
            + json.dumps(conflicts, ensure_ascii=False, sort_keys=True)
        )
    page_labels = _read_json(repo_root / "corpus/page_labels.json")
    pages, page_assets, reading_pages, paragraphs, failures = _extract_sources(
        repo_root, documents, page_labels
    )
    term_occurrences = _term_census(documents, term_rows, paragraphs, failures)
    seams = _seams(repo_root, documents, paragraphs)
    columns = _column_boundaries(repo_root, paragraphs)
    reading_order = _reading_order(reading_pages, seams, columns)
    glossaries = _write_glossaries(out_dir, documents, term_rows)

    documents_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "scope": "SOURCE_ONLY",
        "documents": documents,
        "run_manifest": [
            {
                "document_id": item["document_id"],
                "source_pdf": item["source_pdf"],
                "source_lang": item["source_lang"],
                "target_lang": item["target_lang"],
                "glossary_csv": item["glossary_csv"],
            }
            for item in documents
        ],
    }
    term_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "decision_rows": term_rows,
        "glossaries": glossaries,
    }
    seams_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "positive_mqm_denominator": sum(item["positive"] for item in seams),
        "negative_merge_guards": sum(not item["positive"] for item in seams),
        "seams": seams,
    }
    columns_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "column_boundaries": columns,
    }
    pages_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "pages": pages,
    }
    assets_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "source_only": True,
        "page_assets": page_assets,
    }
    reviewer_payload = {
        "schema_version": 1,
        "stage": "E01/P03",
        "review_required": False,
        "reason": "All historical human labels have required fields and no candidate conflicts.",
        "agent_proxy_count": 0,
        "adjudications": [],
        "human_labels_re_reviewed": False,
        "checks": {
            "term_conflicts": len(conflicts),
            "page_boundary_missing_or_indeterminate": sum(
                not isinstance(item["positive"], bool) for item in seams
            ),
            "column_missing_or_indeterminate": sum(
                not isinstance(item["continues"], bool) for item in columns
            ),
        },
    }

    payloads = {
        "documents.json": documents_payload,
        "term_decisions.json": term_payload,
        "term_occurrences.json": term_occurrences,
        "seams.json": seams_payload,
        "column_boundaries.json": columns_payload,
        "pages.json": pages_payload,
        "assets.json": assets_payload,
        "reading_order.json": reading_order,
        "reviewer_adjudications.json": reviewer_payload,
    }
    for filename, payload in payloads.items():
        _write_json(out_dir / filename, payload)

    actual = {
        "documents": len(documents),
        "pages": len(pages),
        "page_boundaries": len(seams),
        "page_boundary_positive": sum(item["positive"] for item in seams),
        "page_boundary_negative": sum(not item["positive"] for item in seams),
        "column_candidates": len(columns),
        "column_continue": sum(item["continues"] for item in columns),
        "column_no": sum(not item["continues"] for item in columns),
        "term_rows": len(term_rows),
        "term_occurrences": len(term_occurrences["occurrences"]),
        "term_covered_matches": len(term_occurrences["covered_matches"]),
        "term_zero_occurrence": len(term_occurrences["zero_occurrence_term_ids"]),
        "term_rows_accounted": len(term_occurrences["term_accounting"]),
        "source_extraction_failures": len(failures),
        "page_labels": sum(len(item["page_labels"]) > 0 for item in pages),
        "human_page_kinds": _count_page_kinds(pages),
        "human_drop_caps": _count_drop_caps(pages),
        "pure_image_pages": sum(item["pure_image_page"] for item in pages),
        "fixed_images": sum(
            len(item["fixed_images"]) for item in page_assets
        ),
        "visible_paragraphs": sum(
            len(item["paragraphs"]) for item in page_assets
        ),
        "glossaries": len(glossaries),
        "agent_proxy_adjudications": 0,
    }
    summary = {
        "schema_version": 1,
        "stage": "E01/P03",
        "status": "FROZEN",
        "scope": "SOURCE_ONLY",
        "normalization": "NFKC",
        "expected_counts": EXPECTED,
        "actual_counts": actual,
        "counts_match": {
            key: actual[key] == value for key, value in EXPECTED.items()
        },
        "artifacts": [
            {
                "path": filename,
                "sha256": _canonical_json_sha256(out_dir / filename),
                "hash_method": "CANONICAL_JSON_SHA256",
            }
            for filename in OUTPUT_FILENAMES
        ],
        "glossaries": glossaries,
        "review": {
            "required": False,
            "agent_proxy_count": 0,
            "human_labels_re_reviewed": False,
        },
        "input_attestation": {
            "audit_dir": _relative(audit_dir, repo_root),
            "source_pdfs": [item["source_pdf"] for item in documents],
            "human_decision_files": sorted(
                item["decision_file"] for item in documents if item["decision_file"]
            ),
            "corpus_annotations": [
                "corpus/chain_labels.user.json",
                "corpus/page_labels.json",
                "reviews/column_pairs.adjudication.json",
            ],
            "new_translation_directory_read": False,
            "historical_translation_pdfs_read": False,
            "historical_translation_pdfs_inventoried": False,
            "excluded_paths": [
                "examples/ci/output_gpt4o_terms_once_v1/**",
                "examples/ci/output_baseline/**",
                "examples/output/baseline/**",
            ],
        },
    }
    _write_json(out_dir / "source_freeze_summary.json", summary)
    return summary


def _csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def verify_source_freeze(summary_path: Path) -> list[str]:
    summary_path = summary_path.resolve()
    out_dir = summary_path.parent
    summary = _read_json(summary_path)
    errors: list[str] = []
    if summary.get("stage") != "E01/P03" or summary.get("scope") != "SOURCE_ONLY":
        errors.append("summary must declare stage E01/P03 and SOURCE_ONLY scope")
    if summary.get("status") != "FROZEN":
        errors.append("summary status must be FROZEN")
    actual = summary.get("actual_counts", {})
    for key, expected in EXPECTED.items():
        if actual.get(key) != expected:
            errors.append(f"{key}: expected {expected}, got {actual.get(key)!r}")
    if actual.get("term_rows_accounted") != EXPECTED["term_rows"]:
        errors.append("all 107 term rows must have accounting records")
    guards = summary.get("input_attestation", {})
    for key in (
        "new_translation_directory_read",
        "historical_translation_pdfs_read",
        "historical_translation_pdfs_inventoried",
    ):
        if guards.get(key) is not False:
            errors.append(f"input attestation {key} must be false")

    for artifact in summary.get("artifacts", []):
        path = out_dir / artifact.get("path", "")
        if not path.is_file():
            errors.append(f"missing artifact: {path.name}")
        elif _canonical_json_sha256(path) != artifact.get("sha256"):
            errors.append(f"artifact hash mismatch: {path.name}")
    if {item.get("path") for item in summary.get("artifacts", [])} != set(OUTPUT_FILENAMES):
        errors.append("artifact index does not contain the exact P03 JSON outputs")

    try:
        documents = _read_json(out_dir / "documents.json")["documents"]
        terms = _read_json(out_dir / "term_decisions.json")
        occurrences = _read_json(out_dir / "term_occurrences.json")
        seams = _read_json(out_dir / "seams.json")["seams"]
        columns = _read_json(out_dir / "column_boundaries.json")["column_boundaries"]
        pages = _read_json(out_dir / "pages.json")["pages"]
        assets = _read_json(out_dir / "assets.json")["page_assets"]
        reading = _read_json(out_dir / "reading_order.json")
        reviewers = _read_json(out_dir / "reviewer_adjudications.json")
    except (OSError, KeyError, TypeError, json.JSONDecodeError) as error:
        errors.append(f"cannot load frozen artifacts: {type(error).__name__}: {error}")
        return errors

    if len(documents) != EXPECTED["documents"] or not all(
        item.get("run_manifest_included") is True for item in documents
    ):
        errors.append("all 12 documents must be included in the run manifest")
    decision_rows = terms.get("decision_rows", [])
    term_ids = {item.get("term_id") for item in decision_rows}
    if len(decision_rows) != EXPECTED["term_rows"] or len(term_ids) != EXPECTED["term_rows"]:
        errors.append("term decisions must contain 107 unique rows")
    accounting = occurrences.get("term_accounting", [])
    if {item.get("term_id") for item in accounting} != term_ids:
        errors.append("term occurrence accounting does not cover the exact term rows")
    for occurrence in occurrences.get("occurrences", []):
        span = occurrence.get("source_span", {})
        if (
            occurrence.get("term_id") not in term_ids
            or not occurrence.get("paragraph_ids")
            or not isinstance(span.get("start"), int)
            or not isinstance(span.get("end"), int)
            or span.get("end", 0) <= span.get("start", 0)
            or not occurrence.get("prescribed_translation")
        ):
            errors.append(f"invalid traceable occurrence: {occurrence.get('occurrence_id')}")
            break
    if len(seams) != EXPECTED["page_boundaries"]:
        errors.append("page seam count mismatch")
    for seam in seams:
        if seam.get("positive") and (
            len(seam.get("members", [])) != 2
            or any(not member.get("element_ref") for member in seam["members"])
            or any(not member.get("source_text") for member in seam["members"])
        ):
            errors.append(f"positive seam lacks source member traceability: {seam.get('seam_id')}")
            break
        if not seam.get("positive") and seam.get("positive_seam_mqm_denominator"):
            errors.append(f"negative seam entered the positive denominator: {seam.get('seam_id')}")
            break
    if len(columns) != EXPECTED["column_candidates"] or any(
        not isinstance(item.get("continues"), bool)
        or item.get("reading_flow_transition_determinable") is not True
        for item in columns
    ):
        errors.append("column boundary freeze is incomplete or indeterminate")
    if len(pages) != EXPECTED["pages"] or len(assets) != EXPECTED["pages"]:
        errors.append("pages/assets must each cover all 85 pages")
    if len(reading.get("pages", [])) != EXPECTED["pages"]:
        errors.append("reading order must cover all 85 pages")
    if (
        reviewers.get("review_required") is not False
        or reviewers.get("agent_proxy_count") != 0
        or reviewers.get("adjudications") != []
        or reviewers.get("human_labels_re_reviewed") is not False
    ):
        errors.append("unexpected agent re-review/adjudication")

    expected_glossary_names = {
        f"{item['document_id']}.csv" for item in terms.get("glossaries", [])
    }
    actual_glossary_names = {path.name for path in (out_dir / "glossaries").glob("*.csv")}
    if expected_glossary_names != actual_glossary_names or len(actual_glossary_names) != EXPECTED["glossaries"]:
        errors.append("glossary set must contain exactly the eight documents with terms")
    term_rows_by_document: dict[str, list[dict[str, Any]]] = {}
    for row in decision_rows:
        term_rows_by_document.setdefault(row["document_id"], []).append(row)
    for glossary in terms.get("glossaries", []):
        rows = _csv_rows(out_dir / "glossaries" / glossary["path"])
        expected_rows = term_rows_by_document.get(glossary["document_id"], [])
        expected_csv = [
            {"source": row["source"], "target": row["target"]}
            for row in expected_rows
        ]
        actual_csv = [
            {"source": row.get("source"), "target": row.get("target")}
            for row in rows
        ]
        if actual_csv != expected_csv:
            errors.append(f"glossary rows do not trace term decisions: {glossary['path']}")
    return errors


__all__ = ["freeze_source", "verify_source_freeze"]

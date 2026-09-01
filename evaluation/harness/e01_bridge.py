"""Adapters that call E01 formulas while changing only paths and arm metadata."""

from __future__ import annotations

import hashlib
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

from evaluation.e01.continuity import evaluate_continuity
from evaluation.e01.pdf_metrics import evaluate_pdf_pair
from evaluation.e01.pdf_metrics import extract_pdf_text_pages
from evaluation.e01.stage_p05 import _formula_cases
from evaluation.e01.stage_p05 import _grid_cases
from evaluation.e01.stage_p05 import _paragraph_maps
from evaluation.e01.stage_p05 import _reading_order_cases
from evaluation.e01.stage_p05 import _tracking_summary
from evaluation.e01.terminology import evaluate_terms
from evaluation.e01.terminology import leftmost_longest_occurrences
from evaluation.e01.terminology import normalize_term_text
from evaluation.profiles.single_publication import is_single_publication_profile

from . import atomic_result
from . import read_json
from . import write_json
from .manifest import canonical_sha256
from .manifest import repo_root
from .manifest import sha256_file


def _root_path(value: str, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _normal_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).replace("\u00ad", "").split())


def decision_term_pairs(decisions: dict[str, Any]) -> list[tuple[str, str]]:
    """Normalize the two decision-file term encodings present in T5 inputs."""
    raw = decisions.get("terms", {})
    if isinstance(raw, dict):
        return [(str(source), str(target)) for source, target in raw.items()]
    if isinstance(raw, list):
        pairs: list[tuple[str, str]] = []
        for index, value in enumerate(raw):
            if not isinstance(value, dict):
                raise ValueError(f"terms[{index}] must be an object")
            source = value.get("source", value.get("term"))
            target = value.get("target", value.get("translation"))
            if not isinstance(source, str) or not isinstance(target, str):
                raise ValueError(
                    f"terms[{index}] requires source/target (or term/translation) strings"
                )
            pairs.append((source, target))
        return pairs
    raise ValueError("decisions.terms must be an object or array")


def _page_signatures(path: Path) -> list[dict[str, Any]]:
    import pymupdf

    document = pymupdf.open(path)
    rows: list[dict[str, Any]] = []
    try:
        for page_index, page in enumerate(document, 1):
            text = _normal_text(page.get_text("text"))
            page_area = max(1.0, float(page.rect.width) * float(page.rect.height))
            major: list[dict[str, Any]] = []
            for image in page.get_image_info(hashes=True, xrefs=True):
                bbox = image.get("bbox")
                digest = image.get("digest")
                if not bbox or digest is None:
                    continue
                area = max(0.0, float(bbox[2]) - float(bbox[0])) * max(
                    0.0, float(bbox[3]) - float(bbox[1])
                )
                if area / page_area < 0.01:
                    continue
                digest_text = digest.hex() if isinstance(digest, bytes) else str(digest)
                major.append(
                    {
                        "digest": digest_text,
                        "bbox": [round(float(value), 3) for value in bbox],
                    }
                )
            major.sort(key=lambda value: (value["digest"], value["bbox"]))
            rows.append(
                {
                    "page": page_index,
                    "size": [
                        round(float(page.rect.width), 3),
                        round(float(page.rect.height), 3),
                    ],
                    "normalized_text_sha256": hashlib.sha256(
                        text.encode("utf-8")
                    ).hexdigest(),
                    "major_images_sha256": canonical_sha256(major),
                    "major_image_count": len(major),
                }
            )
    finally:
        document.close()
    return rows


def build_source_comparability(
    manifest: dict[str, Any], root: Path | None = None
) -> dict[str, Any]:
    root = (root or repo_root()).resolve()
    frozen = read_json(root / "evaluation/e01/frozen/source/documents.json")
    upstream = {
        str(value["document_id"]): value
        for value in frozen.get("documents", [])
        if isinstance(value, dict) and value.get("document_id")
    }
    documents: list[dict[str, Any]] = []
    for document in manifest["documents"]:
        sample_id = str(document["sample_id"])
        source_path = _root_path(str(document["source_pdf"]), root)
        base_value = upstream.get(sample_id, {}).get("source_pdf")
        baseline_path = _root_path(str(base_value), root) if base_value else None
        row: dict[str, Any] = {
            "sample_id": sample_id,
            "arm_source_pdf": document["source_pdf"],
            "arm_source_sha256": document["source_sha256"],
            "upstream_source_pdf": str(base_value) if base_value else None,
            "upstream_source_sha256": sha256_file(baseline_path)
            if baseline_path and baseline_path.is_file()
            else None,
            "status": "NOT_COMPARABLE_SOURCE_IDENTITY",
            "page_mapping": [],
        }
        if baseline_path is None or not baseline_path.is_file():
            row["reason"] = "upstream source PDF is missing"
            documents.append(row)
            continue
        if row["arm_source_sha256"] == row["upstream_source_sha256"]:
            signatures = _page_signatures(source_path)
            row.update(
                {
                    "status": "COMPARABLE_EXACT_SHA256",
                    "page_mapping": [
                        {"arm_page": item["page"], "upstream_page": item["page"]}
                        for item in signatures
                    ],
                    "arm_page_signatures": signatures,
                    "upstream_page_signatures": signatures,
                    "reason": "source SHA-256 is identical",
                }
            )
            documents.append(row)
            continue
        t3_pages = _page_signatures(source_path)
        upstream_pages = _page_signatures(baseline_path)
        mapping: list[dict[str, int]] = []
        unique = len(t3_pages) == len(upstream_pages)
        for page in t3_pages:
            matches = [
                candidate
                for candidate in upstream_pages
                if candidate["size"] == page["size"]
                and candidate["normalized_text_sha256"]
                == page["normalized_text_sha256"]
                and candidate["major_images_sha256"] == page["major_images_sha256"]
            ]
            if len(matches) != 1:
                unique = False
            else:
                mapping.append(
                    {
                        "arm_page": int(page["page"]),
                        "upstream_page": int(matches[0]["page"]),
                    }
                )
        if unique and len({value["upstream_page"] for value in mapping}) == len(
            t3_pages
        ):
            row.update(
                {
                    "status": "COMPARABLE_UNIQUE_PAGE_MAPPING",
                    "page_mapping": mapping,
                    "reason": "SHA differs, but page size, normalized text, and major-image signatures map bijectively",
                }
            )
        else:
            row["reason"] = (
                "source SHA differs and page signatures do not form a unique bijection"
            )
        row["arm_page_signatures"] = t3_pages
        row["upstream_page_signatures"] = upstream_pages
        documents.append(row)
    return {
        "schema_version": 1,
        "identity_gate": "exact SHA-256, else unique page-size/text/major-image mapping",
        "documents": documents,
    }


def _tracking_records(tracking: Any) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    if not isinstance(tracking, dict):
        return records
    for group_name in ("page", "cross_page", "cross_column"):
        for page_number, group in enumerate(tracking.get(group_name, []), 1):
            if not isinstance(group, dict):
                continue
            for record in group.get("paragraph", []):
                if isinstance(record, dict):
                    records.append(
                        {**record, "_group": group_name, "_page": page_number}
                    )
    return records


def _raw_pages(tracking: Any, page_count: int) -> list[str]:
    pages: list[list[str]] = [[] for _ in range(page_count)]
    for record in _tracking_records(tracking):
        page = int(
            str(record.get("source_ref", "p1#0")).split("#")[0].removeprefix("p") or 1
        )
        if 1 <= page <= page_count and str(record.get("output", "")).strip():
            pages[page - 1].append(str(record["output"]))
    return ["\n".join(values) for values in pages]


def _term_material(
    document: dict[str, Any], root: Path, source_lang: str, target_lang: str
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    decisions_path = document.get("decisions_path", document.get("decisions"))
    decisions = (
        read_json(_root_path(str(decisions_path), root)) if decisions_path else {}
    )
    terms = [
        {"term_id": f"term:{index:03d}", "source": source, "target": target}
        for index, (source, target) in enumerate(decision_term_pairs(decisions), 1)
    ]
    tracking_path = document.get("tracking")
    tracking = (
        read_json(_root_path(str(tracking_path), root)) if tracking_path else None
    )
    hitl_info = document.get("sidecars", {}).get("hitl_apply", {})
    hitl = (
        read_json(_root_path(str(hitl_info.get("path")), root))
        if hitl_info.get("readable")
        else {}
    )
    applied = hitl.get("applied") or {}
    applied_terms = applied.get("terms") or {}
    accepted_pairs = {
        (str(value.get("source")), str(value.get("target")))
        for value in applied_terms.get("entries", [])
        if isinstance(value, dict)
    }
    accepted_ids = [
        term["term_id"]
        for term in terms
        if (term["source"], term["target"]) in accepted_pairs
    ]
    source_pages = extract_pdf_text_pages(_root_path(str(document["source_pdf"]), root))
    occurrences: list[dict[str, Any]] = []
    counters: dict[str, int] = {}
    for page_number, text in enumerate(source_pages, 1):
        found = leftmost_longest_occurrences(
            text, terms, page=page_number, english=source_lang.startswith("en")
        )
        for value in found:
            counters[value["term_id"]] = counters.get(value["term_id"], 0) + 1
            value["occurrence_id"] = f"{value['term_id']}:{counters[value['term_id']]}"
            occurrences.append(value)
    records = _tracking_records(tracking)
    by_id = {term["term_id"]: term for term in terms}
    prompt_ids: list[str] = []
    observed: list[dict[str, Any]] = []
    for occurrence in occurrences:
        term = by_id[occurrence["term_id"]]
        source_norm = normalize_term_text(
            term["source"], english=source_lang.startswith("en")
        )
        target_norm = normalize_term_text(
            term["target"], english=target_lang.startswith("en")
        )
        candidates = [
            value
            for value in records
            if source_norm
            in normalize_term_text(
                value.get("input", value.get("pdf_unicode", "")),
                english=source_lang.startswith("en"),
            )
        ]
        prompt_delivered = any(
            source_norm
            in normalize_term_text(
                str(tracker.get("input", "")), english=source_lang.startswith("en")
            )
            and target_norm
            in normalize_term_text(
                str(tracker.get("input", "")), english=target_lang.startswith("en")
            )
            for value in candidates
            for tracker in value.get("llm_translate_trackers", [])
            if isinstance(tracker, dict)
        )
        if prompt_delivered:
            prompt_ids.append(str(occurrence["occurrence_id"]))
        outputs = [str(value.get("output", "")) for value in candidates]
        strict_outputs = [
            value
            for value in outputs
            if target_norm
            in normalize_term_text(value, english=target_lang.startswith("en"))
        ]
        if strict_outputs:
            observed.append(
                {
                    "term_id": occurrence["term_id"],
                    "page": occurrence["page"],
                    "translation": term["target"],
                    "reliable": True,
                }
            )
    arm_data = {
        "tracking": {
            "prompt_occurrence_ids": sorted(set(prompt_ids)),
            "observed_term_occurrences": observed,
        },
        "accepted_term_ids": accepted_ids,
        "raw_pages": _raw_pages(tracking, len(source_pages)),
    }
    return terms, arm_data


def _chain_material(
    document: dict[str, Any], root: Path
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    chain_info = document.get("sidecars", {}).get("chain_translation", {})
    payload = (
        read_json(_root_path(str(chain_info.get("path")), root))
        if chain_info.get("readable")
        else {}
    )
    seams: list[dict[str, Any]] = []
    member_to_unit: dict[str, str] = {}
    outputs: dict[str, str] = {}
    for index, chain in enumerate(payload.get("chains", []), 1):
        if not isinstance(chain, dict):
            continue
        refs = [str(value) for value in chain.get("ordered_source_refs", [])]
        if not refs:
            refs = [
                str(value.get("source_ref"))
                for value in chain.get("members", [])
                if isinstance(value, dict)
            ]
        chain_id = str(chain.get("canonical_chain_id", chain.get("chain_id", index)))
        fragments = [str(value) for value in chain.get("ordered_fragments", [])]
        for member_index, ref in enumerate(refs):
            member_to_unit[ref] = chain_id
            if member_index < len(fragments) and fragments[member_index].strip():
                outputs[ref] = fragments[member_index]
        kinds = chain.get("boundary_kinds", ["seam"])
        seams.append(
            {
                "item_id": chain_id,
                "kind": str(kinds[0] if kinds else "seam"),
                "positive": True,
                "members": refs,
            }
        )
    return seams, {"member_to_unit": member_to_unit, "member_outputs": outputs}


def _source_handling_coverage(
    document: dict[str, Any], root: Path, arm: str, direction: str
) -> list[dict[str, Any]]:
    """Adapt the project element/continuity-chain coverage sidecar to atomic rows."""
    document_id = str(document["sample_id"])
    sidecar = document.get("sidecars", {}).get("demo_coverage", {})
    path_value = sidecar.get("path") if isinstance(sidecar, dict) else sidecar
    coverage_source = "demo_coverage.report.json"
    if not path_value:
        return [
            atomic_result(
                "conservation.source_handling_coverage",
                arm,
                document_id,
                "coverage-sidecar:missing",
                "NOT_EVALUABLE",
                reason="demo coverage sidecar path is missing",
                evidence={
                    "source_ref": None,
                    "runtime_source_ref": None,
                    "translation_owner": None,
                    "final_status": None,
                    "coverage_source": coverage_source,
                    "direction": direction,
                },
            )
        ]
    path = _root_path(str(path_value), root)
    if not path.is_file():
        return [
            atomic_result(
                "conservation.source_handling_coverage",
                arm,
                document_id,
                "coverage-sidecar:unreadable",
                "NOT_EVALUABLE",
                reason=f"demo coverage sidecar is not readable: {path}",
                evidence={
                    "source_ref": None,
                    "runtime_source_ref": None,
                    "translation_owner": None,
                    "final_status": None,
                    "coverage_source": coverage_source,
                    "direction": direction,
                },
            )
        ]
    payload = read_json(path)
    items = payload.get("items") if isinstance(payload, dict) else None
    if not isinstance(items, list):
        return [
            atomic_result(
                "conservation.source_handling_coverage",
                arm,
                document_id,
                "coverage-sidecar:invalid-items",
                "NOT_EVALUABLE",
                reason="demo coverage sidecar items must be a list",
                evidence={
                    "source_ref": None,
                    "runtime_source_ref": None,
                    "translation_owner": None,
                    "final_status": None,
                    "coverage_source": coverage_source,
                    "direction": direction,
                },
            )
        ]

    source_refs = [
        str(item.get("source_ref", "")).strip() if isinstance(item, dict) else ""
        for item in items
    ]
    duplicate_refs = {
        source_ref
        for source_ref, count in Counter(source_refs).items()
        if source_ref and count > 1
    }
    valid_values = {
        "translated": 1,
        "joint_success": 1,
        "preserved": 1,
        "untranslated": 0,
    }
    rows: list[dict[str, Any]] = []
    for index, raw_item in enumerate(items, 1):
        item = raw_item if isinstance(raw_item, dict) else {}
        source_ref = source_refs[index - 1] or None
        final_status = item.get("final_status")
        evidence = {
            "source_ref": source_ref,
            "runtime_source_ref": item.get("runtime_source_ref"),
            "translation_owner": item.get("translation_owner"),
            "final_status": final_status,
            "coverage_source": coverage_source,
            "direction": direction,
        }
        item_id = source_ref or f"coverage-item:missing-source-ref:{index}"
        reason = None
        if source_ref is None:
            reason = "demo coverage item is missing source_ref"
        elif source_ref in duplicate_refs:
            item_id = f"{source_ref}:duplicate:{index}"
            reason = f"duplicate source_ref in demo coverage sidecar: {source_ref}"
        elif final_status not in valid_values:
            reason = f"unknown demo coverage final_status: {final_status!r}"
        if reason is not None:
            rows.append(
                atomic_result(
                    "conservation.source_handling_coverage",
                    arm,
                    document_id,
                    item_id,
                    "NOT_EVALUABLE",
                    reason=reason,
                    evidence=evidence,
                )
            )
        else:
            rows.append(
                atomic_result(
                    "conservation.source_handling_coverage",
                    arm,
                    document_id,
                    item_id,
                    "SCORED",
                    valid_values[str(final_status)],
                    evidence=evidence,
                )
            )
    return rows


def evaluate_common(
    manifest: dict[str, Any], comparability: dict[str, Any], runtime_dir: Path
) -> list[dict[str, Any]]:
    root = repo_root(runtime_dir)
    arm = str(manifest["arm_id"])
    comparable = {
        str(value["sample_id"]): str(value.get("status", "")).startswith("COMPARABLE")
        for value in comparability.get("documents", [])
    }
    frozen_dir = root / "evaluation/e01/frozen/source"
    frozen_docs = read_json(frozen_dir / "documents.json")
    frozen_by_id = {
        str(value["document_id"]): value
        for value in frozen_docs.get("documents", [])
        if isinstance(value, dict)
    }
    source_documents: list[dict[str, Any]] = []
    arm_documents: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []
    project_profile = manifest.get("profile") in {
        "project_t3",
        "project_t4",
        "project_t5",
    } or is_single_publication_profile(manifest)
    for document in manifest["documents"]:
        document_id = str(document["sample_id"])
        direction = str(document.get("direction", "en-zh"))
        source_lang, target_lang = direction.replace("->", "-").split("-", 1)
        tracking = None
        if document.get("tracking"):
            tracking = read_json(_root_path(str(document["tracking"]), root))
        source_document: dict[str, Any] = {
            "document_id": document_id,
            "direction": direction,
            "source_lang": source_lang,
            "target_lang": target_lang,
            "source_pdf": str(_root_path(str(document["source_pdf"]), root)),
        }
        arm_document: dict[str, Any] = {
            "document_id": document_id,
            "target_pdf": str(_root_path(str(document["target_pdf"]), root)),
            "tracking": tracking,
            "primary_grids": {},
        }
        if comparable.get(document_id) and document_id in frozen_by_id:
            source_document.update(frozen_by_id[document_id])
            source_document["source_pdf"] = str(
                _root_path(str(document["source_pdf"]), root)
            )
            source_paragraphs, mapped = _paragraph_maps(
                frozen_dir, document_id, tracking
            )
            source_document["formula_placeholders"] = _formula_cases(
                frozen_dir, document_id
            )
            source_document["reading_order"] = _reading_order_cases(
                frozen_dir, document_id, mapped
            )
            source_document["primary_grids"] = _grid_cases(frozen_dir, document_id)
            arm_document["tracking"] = _tracking_summary(
                frozen_dir, source_document, tracking
            )
        document_results = evaluate_pdf_pair(
            document_id,
            Path(source_document["source_pdf"]),
            Path(arm_document["target_pdf"]),
            source_document,
            arm_document,
            root,
        )
        filtered_document_results: list[dict[str, Any]] = []
        for row in document_results:
            row["arm"] = arm
            row["evidence"].setdefault("direction", direction)
            if (
                project_profile
                and row["metric_id"] == "conservation.source_to_translation"
            ):
                continue
            if row["metric_id"] in {"layout.overlap", "layout.alignment"}:
                row["evidence"]["implementation_status"] = "LEGACY_IMPLEMENTATION"
                row["evidence"]["included_in_formal_comparison"] = False
            if row["metric_id"] == "defects.final_deterministic_census":
                row["evidence"]["diagnostic_only"] = True
                row["evidence"]["included_in_formal_comparison"] = False
            filtered_document_results.append(row)
        results.extend(filtered_document_results)
        if project_profile:
            results.extend(_source_handling_coverage(document, root, arm, direction))

        terms, term_arm = _term_material(document, root, source_lang, target_lang)
        source_document["terms"] = terms
        arm_document.update(term_arm)
        arm_document["target_pdf"] = str(_root_path(str(document["target_pdf"]), root))
        seams, chain_arm = _chain_material(document, root)
        source_document["seams"] = seams
        arm_document.update(chain_arm)
        source_documents.append(source_document)
        arm_documents.append(arm_document)

    bridge_source = runtime_dir / "bridge_source_manifest.json"
    bridge_arm = runtime_dir / "bridge_arm_manifest.json"
    write_json(bridge_source, {"schema_version": 1, "documents": source_documents})
    write_json(
        bridge_arm,
        {"schema_version": 1, "arm": "gpt4o_terms", "documents": arm_documents},
    )
    for evaluator in (evaluate_terms, evaluate_continuity):
        evaluated = evaluator(bridge_source, bridge_arm)
        for row in evaluated:
            row["arm"] = arm
        results.extend(evaluated)
    return results


__all__ = ["build_source_comparability", "decision_term_pairs", "evaluate_common"]

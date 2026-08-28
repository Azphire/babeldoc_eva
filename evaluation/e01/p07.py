"""E01/P07 agent-proxy review preparation and result verification.

This module deliberately contains no reviewer orchestration or recovery state machine.
It prepares anonymous, immutable dispatch bundles and validates the small P07 result
contracts after the independent reviewers have locked their answers.
"""

from __future__ import annotations

import hashlib
import json
import re
import statistics
import unicodedata
from itertools import combinations
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


REVIEW_TYPE = "AGENT_PROXY"
EXPECTED_FAMILIES = (
    "positive_seam_mqm",
    "boundary_alignment",
    "term_alignment",
    "raw_variant",
    "final_variant",
    "page_visual",
    "page_kind",
    "drop_cap",
    "mid_unit_boundary",
)
CAPABILITY_IDS = (
    "article_ir_and_article_reordering",
    "cross_page_column_joint_translation_state",
    "page_vs_article_translation_comparison",
    "repair_before_after_closed_loop",
    "two_pass_hitl_keep_flatten_dropcap_trace",
    "runtime_critic_controller_action_log",
)
PATHOLOGY_CATEGORIES = (
    "untranslated_residue",
    "overlap_collision_overflow",
    "missing_duplicate_content",
    "broken_glyph_fragment_cluster",
    "seam_omission_boundary_break",
    "terminology_non_compliance",
    "reading_grid_discontinuity",
)
BATCH_SIZES = {
    "positive_seam_mqm": 25,
    "boundary_alignment": 55,
    "term_alignment": 41,
    "raw_variant": 91,
    "final_variant": 32,
    "page_visual": 43,
    "page_kind": 53,
    "drop_cap": 4,
    "mid_unit_boundary": 33,
}


RUBRICS: dict[str, dict[str, Any]] = {
    "positive_seam_mqm": {
        "instruction": (
            "Judge the joined meaning of the two source members against all visible "
            "target members. Score adequacy, fluency, coherence, omission, duplication, "
            "boundary integrity, and overall MQM quality from 0 (unusable) to 100 "
            "(excellent). Also make the three categorical defect decisions."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "scores": {
                "adequacy": "integer 0..100",
                "fluency": "integer 0..100",
                "coherence": "integer 0..100",
                "omission": "integer 0..100; 100 means no omission",
                "duplication": "integer 0..100; 100 means no duplication",
                "boundary_integrity": "integer 0..100",
                "mqm": "integer 0..100",
            },
            "categories": {
                "omission": "boolean",
                "duplication": "boolean",
                "boundary_break": "boolean",
            },
            "mqm_errors": "array of {category,severity,description}",
            "rationale": "short string",
        },
    },
    "boundary_alignment": {
        "instruction": (
            "Decide whether the source boundary content is captured once in the target "
            "candidates. Select CAPTURED, OMITTED, DUPLICATED, or NOT_SCORABLE and quote "
            "the best target span when present."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "CAPTURED|OMITTED|DUPLICATED|NOT_SCORABLE",
            "target_span": "string|null",
            "rationale": "short string",
        },
    },
    "term_alignment": {
        "instruction": (
            "Align this source occurrence to exactly one target span. Return TARGET_SPAN, "
            "OMITTED, or NOT_SCORABLE. A paraphrase or transliteration can be a target span."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "TARGET_SPAN|OMITTED|NOT_SCORABLE",
            "target_span": "string|null",
            "rationale": "short string",
        },
    },
    "raw_variant": {
        "instruction": (
            "Independently judge whether the raw target expresses the prescribed meaning, "
            "even when it is not a strict literal match. Return COMPLIANT, NON_COMPLIANT, "
            "OMITTED, or NOT_SCORABLE."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "COMPLIANT|NON_COMPLIANT|OMITTED|NOT_SCORABLE",
            "target_span": "string|null",
            "rationale": "short string",
        },
    },
    "final_variant": {
        "instruction": (
            "Judge the final PDF independently from the raw output. Use only the supplied "
            "anonymous rendered pages/text and decide COMPLIANT, NON_COMPLIANT, OMITTED, "
            "or NOT_SCORABLE for the prescribed meaning."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "COMPLIANT|NON_COMPLIANT|OMITTED|NOT_SCORABLE",
            "target_span": "string|null",
            "rationale": "short string",
        },
    },
    "page_visual": {
        "instruction": (
            "Inspect the anonymous source and final-page PNGs. Rate final layout quality "
            "1 (broken) to 5 (excellent) and mark only clearly visible defects."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "layout_quality": "integer 1..5|null",
            "defects": {
                "overlap": "boolean",
                "overflow": "boolean",
                "fragments": "boolean",
                "abnormal_whitespace": "boolean",
            },
            "rationale": "short string",
        },
    },
    "page_kind": {
        "instruction": (
            "Compare the anonymous source/final PNGs and decide whether the declared source "
            "page kind is visibly and reasonably preserved."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "PRESERVED|NOT_PRESERVED|NOT_SCORABLE",
            "rationale": "short string",
        },
    },
    "drop_cap": {
        "instruction": (
            "The frozen source decision is keep. Compare the anonymous source/final PNGs "
            "and decide whether the drop cap is visibly preserved in a reasonable form."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "COMPLIANT|NON_COMPLIANT|NOT_SCORABLE",
            "rationale": "short string",
        },
    },
    "mid_unit_boundary": {
        "instruction": (
            "Decide whether the final target visibly/linguistically breaks the continuing "
            "semantic unit at this page or column boundary."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "SEVERED|NOT_SEVERED|NOT_SCORABLE",
            "rationale": "short string",
        },
    },
}


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _dump_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _anonymous_asset_id(side: str, document_id: str, page: int) -> str:
    digest = hashlib.sha256(
        f"e01-p07-render:{side}:{document_id}:{page}".encode("utf-8")
    ).hexdigest()[:20]
    return f"E01-PNG-{digest}"


def _packet_sources(repo_root: Path) -> list[tuple[str, Path]]:
    packet_root = repo_root / "evaluation/e01/results/packets"
    values: list[tuple[str, Path]] = []
    for path in sorted((packet_root / "mqm").glob("*.json")):
        values.append(("positive_seam_mqm", path))
    for directory in sorted((packet_root / "agent_proxy").iterdir()):
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.json")):
            packet = _load_json(path)
            values.append((str(packet["family"]), path))
    return values


def expected_packet_ids(repo_root: Path) -> dict[str, list[str]]:
    output: dict[str, list[str]] = defaultdict(list)
    for family, path in _packet_sources(repo_root):
        output[family].append(path.stem)
    return {family: sorted(values) for family, values in output.items()}


def _render_page(pdf_path: Path, page_number: int, output_path: Path) -> str:
    import pymupdf

    if output_path.exists():
        return _sha256(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open(pdf_path)
    try:
        if page_number < 1 or page_number > document.page_count:
            raise ValueError(f"page {page_number} outside {pdf_path} page count")
        page = document[page_number - 1]
        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1.0, 1.0), alpha=False)
        pixmap.save(output_path)
    finally:
        document.close()
    return _sha256(output_path)


def _page_text(pdf_path: Path, page_number: int) -> str:
    import pymupdf

    document = pymupdf.open(pdf_path)
    try:
        if page_number < 1 or page_number > document.page_count:
            return ""
        return document[page_number - 1].get_text("text")
    finally:
        document.close()


def prepare_review_materials(repo_root: Path) -> dict[str, Any]:
    """Render anonymous pages and write one temporary dispatch file per family."""
    repo_root = repo_root.resolve()
    packet_root = repo_root / "evaluation/e01/results/packets"
    review_root = repo_root / "evaluation/e01/results/agent_proxy"
    dispatch_root = repo_root / "tmp/e01_p07_dispatch"
    rendered_root = review_root / "rendered"
    blind = _load_json(packet_root / "blind_map.json")["items"]
    occurrence_payload = _load_json(
        repo_root / "evaluation/e01/frozen/source/term_occurrences.json"
    )
    occurrences = {
        str(value["occurrence_id"]): value
        for value in occurrence_payload.get("occurrences", [])
    }
    document_paths: dict[str, tuple[Path, Path]] = {}
    for value in blind.values():
        if value.get("source_pdf") and value.get("target_pdf"):
            document_paths[str(value["document_id"])] = (
                Path(value["source_pdf"]),
                Path(value["target_pdf"]),
            )

    tasks: list[dict[str, Any]] = []
    dispatch_by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    asset_hashes: dict[str, str] = {}
    for family, packet_path in _packet_sources(repo_root):
        packet = _load_json(packet_path)
        packet_id = str(packet["packet_id"])
        private = blind[packet_id]
        supplement: dict[str, Any] = {}
        asset_paths: list[str] = []

        if family in {"term_alignment", "raw_variant", "final_variant"}:
            supplement["prescribed_translation"] = private.get(
                "prescribed_translation"
            )
            occurrence = occurrences.get(str(private.get("source_item_id")), {})
            source_page = occurrence.get("page")
            supplement["source_occurrence_page"] = source_page
            if family == "final_variant" and source_page is not None:
                document_id = str(private["document_id"])
                source_pdf, target_pdf = document_paths[document_id]
                pages = {int(source_page)}
                for candidate in packet.get("final_candidates", []):
                    if candidate.get("target_page") is not None:
                        pages.add(int(candidate["target_page"]))
                target_text: list[dict[str, Any]] = []
                for page_number in sorted(pages):
                    asset_id = _anonymous_asset_id("target", document_id, page_number)
                    path = rendered_root / f"{asset_id}.png"
                    asset_hashes[asset_id] = _render_page(target_pdf, page_number, path)
                    asset_paths.append(str(path.resolve()))
                    page_text = _page_text(target_pdf, page_number)
                    target_text.append(
                        {
                            "page": page_number,
                            "text": page_text[:1500],
                            "text_truncated": len(page_text) > 1500,
                        }
                    )
                supplement["final_page_text"] = target_text

        if family in {"page_visual", "page_kind", "drop_cap"}:
            page_number = private.get("page")
            if page_number is not None:
                for side, key in (("source", "source_pdf"), ("target", "target_pdf")):
                    asset_id = _anonymous_asset_id(
                        side, str(private["document_id"]), int(page_number)
                    )
                    path = rendered_root / f"{asset_id}.png"
                    asset_hashes[asset_id] = _render_page(
                        Path(private[key]), int(page_number), path
                    )
                    asset_paths.append(str(path.resolve()))
                supplement["asset_order"] = ["source", "final_target"]

        dispatch_item = {
            "packet": packet,
            "supplement": supplement,
            "png_paths": asset_paths,
        }
        dispatch_by_family[family].append(dispatch_item)
        tasks.append(
            {
                "packet_id": packet_id,
                "family": family,
                "packet_sha256": _sha256(packet_path),
                "png_count": len(asset_paths),
                "reviewers_required": ["A", "B"],
            }
        )

    for family, items in dispatch_by_family.items():
        _dump_json(
            dispatch_root / f"{family}.json",
            {
                "schema_version": 1,
                "review_type": REVIEW_TYPE,
                "family": family,
                "blindness": (
                    "No arm, model, document/file identity, blind map, peer answer, or "
                    "automated MQM score is supplied."
                ),
                "rubric": RUBRICS[family],
                "items": items,
            },
        )
        batch_size = BATCH_SIZES[family]
        for batch_index, offset in enumerate(range(0, len(items), batch_size), 1):
            _dump_json(
                dispatch_root / f"{family}.batch-{batch_index:02d}.json",
                {
                    "schema_version": 1,
                    "review_type": REVIEW_TYPE,
                    "family": family,
                    "batch": batch_index,
                    "blindness": (
                        "No arm, model, document/file identity, blind map, peer answer, or "
                        "automated MQM score is supplied."
                    ),
                    "rubric": RUBRICS[family],
                    "items": items[offset : offset + batch_size],
                },
            )

    payload = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "blindness": {
            "forbidden_reviewer_context": [
                "arm",
                "model",
                "document/file identity",
                "blind_map",
                "peer answers before lock",
                "automated MQM before all proxy ratings lock",
            ],
            "automated_mqm_accessed": False,
            "ratings_locked_at_utc": None,
            "automated_mqm_accessed_at_utc": None,
        },
        "family_counts": dict(sorted(Counter(x["family"] for x in tasks).items())),
        "tasks": sorted(tasks, key=lambda value: (value["family"], value["packet_id"])),
        "rendered_assets": [
            {"asset_id": key, "sha256": value}
            for key, value in sorted(asset_hashes.items())
        ],
    }
    _dump_json(review_root / "tasks.json", payload)
    return payload


def _review_category(family: str, answer: dict[str, Any]) -> Any:
    if answer.get("status") != "SCORED":
        return answer.get("status")
    if family == "positive_seam_mqm":
        return answer.get("categories")
    if family == "page_visual":
        return answer.get("defects")
    return answer.get("decision")


def _read_raw_reviews(review_root: Path) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    for path in sorted((review_root / "raw").rglob("*.json")):
        payload = _load_json(path)
        if isinstance(payload, dict) and isinstance(payload.get("items"), list):
            values.append(payload)
    return values


def prepare_adjudication(
    repo_root: Path, family: str, batch: int
) -> dict[str, Any]:
    """Build a C-only bundle containing only substantive A/B disagreements."""
    repo_root = repo_root.resolve()
    raw_dir = (
        repo_root
        / "evaluation/e01/results/agent_proxy/raw"
        / family
        / f"batch-{batch:02d}"
    )
    answers: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for role in ("A", "B"):
        payload = _load_json(raw_dir / f"reviewer_{role}.json")
        for answer in payload["items"]:
            answers[str(answer["packet_id"])][role] = answer
    packet_paths = {
        path.stem: path for value_family, path in _packet_sources(repo_root)
        if value_family == family
    }
    items: list[dict[str, Any]] = []
    for packet_id, by_role in sorted(answers.items()):
        if _review_category(family, by_role["A"]) == _review_category(
            family, by_role["B"]
        ):
            continue
        items.append(
            {
                "packet": _load_json(packet_paths[packet_id]),
                "answer_A": by_role["A"],
                "answer_B": by_role["B"],
            }
        )
    payload = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "family": family,
        "batch": batch,
        "rubric": {
            "instruction": (
                "Resolve each categorical disagreement from the anonymous packet and the "
                "two locked structured answers."
            ),
            "answer_schema": {
                "packet_id": "string",
                "resolution": "adopt_A|adopt_B|new_resolution|unresolved",
                "answer": "adopted or new complete structured answer",
                "rationale": "short string",
            },
        },
        "items": items,
    }
    _dump_json(
        repo_root
        / "tmp/e01_p07_dispatch"
        / f"{family}.adjudication-{batch:02d}.json",
        payload,
    )
    return payload


def verify_review_results(review_root: Path) -> list[str]:
    errors: list[str] = []
    review_root = review_root.resolve()
    repo_root = review_root.parents[3]
    required = {
        "tasks.json",
        "adjudicated_items.jsonl",
        "agreement.json",
        "metric_rows.json",
    }
    for name in required:
        if not (review_root / name).is_file():
            errors.append(f"missing {name}")
    if errors:
        return errors
    tasks = _load_json(review_root / "tasks.json")
    if tasks.get("review_type") != REVIEW_TYPE:
        errors.append("tasks.json review_type must be AGENT_PROXY")
    expected = expected_packet_ids(repo_root)
    expected_flat = {
        packet_id: family for family, values in expected.items() for packet_id in values
    }
    actual_tasks = tasks.get("tasks", [])
    actual_ids = [str(value.get("packet_id")) for value in actual_tasks]
    if len(actual_ids) != len(set(actual_ids)):
        errors.append("tasks.json has duplicate packet IDs")
    if set(actual_ids) != set(expected_flat):
        missing = sorted(set(expected_flat) - set(actual_ids))
        extra = sorted(set(actual_ids) - set(expected_flat))
        errors.append(f"task universe mismatch; missing={missing}, extra={extra}")
    blindness = tasks.get("blindness", {})
    if blindness.get("automated_mqm_accessed") is not True:
        errors.append("tasks.json must record post-lock automated MQM access")
    locked_at = blindness.get("ratings_locked_at_utc")
    accessed_at = blindness.get("automated_mqm_accessed_at_utc")
    if not locked_at or not accessed_at or str(accessed_at) <= str(locked_at):
        errors.append("automated MQM access must be timestamped after rating lock")

    by_packet_role: dict[tuple[str, str], dict[str, Any]] = {}
    for payload in _read_raw_reviews(review_root):
        if payload.get("review_type") != REVIEW_TYPE:
            errors.append("raw result review_type must be AGENT_PROXY")
        role = str(payload.get("reviewer_role"))
        if role not in {"A", "B", "C"}:
            errors.append(f"unsupported reviewer role {role}")
        if payload.get("locked") is not True:
            errors.append(f"reviewer {role} output is not locked")
        for answer in payload.get("items", []):
            packet_id = str(answer.get("packet_id"))
            key = (packet_id, role)
            if key in by_packet_role:
                errors.append(f"duplicate raw answer for {packet_id}/{role}")
            by_packet_role[key] = answer
    for packet_id in expected_flat:
        for role in ("A", "B"):
            if (packet_id, role) not in by_packet_role:
                errors.append(f"missing reviewer {role} answer for {packet_id}")

    adjudicated: dict[str, dict[str, Any]] = {}
    with (review_root / "adjudicated_items.jsonl").open(encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as error:
                errors.append(f"adjudicated line {line_number}: {error}")
                continue
            packet_id = str(value.get("packet_id"))
            if packet_id in adjudicated:
                errors.append(f"duplicate adjudicated item {packet_id}")
            adjudicated[packet_id] = value
            if value.get("review_type") != REVIEW_TYPE:
                errors.append(f"{packet_id} review_type must be AGENT_PROXY")
    if set(adjudicated) != set(expected_flat):
        errors.append("adjudicated item universe does not match tasks")
    for packet_id, family in expected_flat.items():
        left = by_packet_role.get((packet_id, "A"), {})
        right = by_packet_role.get((packet_id, "B"), {})
        disagreement = _review_category(family, left) != _review_category(family, right)
        row = adjudicated.get(packet_id, {})
        if bool(row.get("substantive_disagreement")) != disagreement:
            errors.append(f"{packet_id} disagreement flag is incorrect")
        if disagreement and row.get("status") != "REVIEW_FAILED":
            if (packet_id, "C") not in by_packet_role:
                errors.append(f"{packet_id} substantive disagreement lacks reviewer C")
            resolution = row.get("resolution")
            if resolution not in {"adopt_A", "adopt_B", "new_resolution", "unresolved"}:
                errors.append(f"{packet_id} has invalid C resolution")
    for name in ("agreement.json", "metric_rows.json"):
        if _load_json(review_root / name).get("review_type") != REVIEW_TYPE:
            errors.append(f"{name} review_type must be AGENT_PROXY")
    return errors


def _pearson(left: list[float], right: list[float]) -> float | None:
    if len(left) != len(right) or len(left) < 2:
        return None
    left_mean = statistics.fmean(left)
    right_mean = statistics.fmean(right)
    numerator = sum(
        (a - left_mean) * (b - right_mean) for a, b in zip(left, right, strict=True)
    )
    left_denominator = sum((value - left_mean) ** 2 for value in left)
    right_denominator = sum((value - right_mean) ** 2 for value in right)
    denominator = (left_denominator * right_denominator) ** 0.5
    return numerator / denominator if denominator else None


def aggregate_proxy_reviews(repo_root: Path) -> list[dict[str, Any]]:
    """Resolve locked A/B/C answers and write adjudication/agreement summaries."""
    repo_root = repo_root.resolve()
    review_root = repo_root / "evaluation/e01/results/agent_proxy"
    raw = _read_raw_reviews(review_root)
    by_packet_role: dict[tuple[str, str], dict[str, Any]] = {}
    for payload in raw:
        role = str(payload["reviewer_role"])
        for answer in payload["items"]:
            by_packet_role[(str(answer["packet_id"]), role)] = answer
    expected = expected_packet_ids(repo_root)
    rows: list[dict[str, Any]] = []
    agreement_families: dict[str, Any] = {}
    for family, packet_ids in expected.items():
        agree = 0
        disagreements = 0
        failed = 0
        numeric_left: dict[str, list[float]] = defaultdict(list)
        numeric_right: dict[str, list[float]] = defaultdict(list)
        for packet_id in packet_ids:
            left = by_packet_role[(packet_id, "A")]
            right = by_packet_role[(packet_id, "B")]
            substantive = _review_category(family, left) != _review_category(
                family, right
            )
            if substantive:
                disagreements += 1
            else:
                agree += 1
            resolution = "mean_or_agreement"
            resolved = dict(left)
            status = "SCORED"
            if substantive:
                c_answer = by_packet_role.get((packet_id, "C"))
                if c_answer is None:
                    status = "REVIEW_FAILED"
                    resolution = "unresolved"
                    resolved = {}
                    failed += 1
                else:
                    resolution = str(c_answer.get("resolution"))
                    if resolution == "adopt_A":
                        resolved = dict(left)
                    elif resolution == "adopt_B":
                        resolved = dict(right)
                    elif resolution == "new_resolution":
                        resolved = dict(c_answer.get("answer", {}))
                    else:
                        status = "REVIEW_FAILED"
                        resolved = {}
                        failed += 1

            numeric_mean: dict[str, float] = {}
            if family == "positive_seam_mqm":
                left_scores = left.get("scores", {})
                right_scores = right.get("scores", {})
                for key in sorted(set(left_scores) & set(right_scores)):
                    a = float(left_scores[key])
                    b = float(right_scores[key])
                    numeric_mean[key] = (a + b) / 2
                    numeric_left[key].append(a)
                    numeric_right[key].append(b)
                if resolved:
                    resolved["scores"] = numeric_mean
            elif family == "page_visual" and all(
                isinstance(value.get("layout_quality"), (int, float))
                for value in (left, right)
            ):
                a = float(left["layout_quality"])
                b = float(right["layout_quality"])
                numeric_mean["layout_quality"] = (a + b) / 2
                numeric_left["layout_quality"].append(a)
                numeric_right["layout_quality"].append(b)
                if resolved:
                    resolved["layout_quality"] = numeric_mean["layout_quality"]
            rows.append(
                {
                    "schema_version": 1,
                    "review_type": REVIEW_TYPE,
                    "packet_id": packet_id,
                    "family": family,
                    "status": status,
                    "reviewer_roles": ["A", "B"] + (["C"] if substantive else []),
                    "substantive_disagreement": substantive,
                    "resolution": resolution,
                    "answer": resolved,
                    "numeric_mean": numeric_mean,
                }
            )
        agreement_families[family] = {
            "items": len(packet_ids),
            "categorical_agreement": agree,
            "substantive_disagreements": disagreements,
            "review_failed": failed,
            "observed_agreement": agree / len(packet_ids) if packet_ids else None,
            "numeric_pearson": {
                key: _pearson(numeric_left[key], numeric_right[key])
                for key in sorted(numeric_left)
            },
        }
    adjudicated_path = review_root / "adjudicated_items.jsonl"
    adjudicated_path.write_text(
        "".join(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n" for value in rows),
        encoding="utf-8",
    )
    _dump_json(
        review_root / "agreement.json",
        {
            "schema_version": 1,
            "review_type": REVIEW_TYPE,
            "families": agreement_families,
        },
    )
    return rows


def attach_automated_mqm_correlation(
    repo_root: Path, adjudicated_rows: list[dict[str, Any]]
) -> dict[str, Any]:
    """Attach post-lock P06 correlations to the P07 agreement report."""
    repo_root = repo_root.resolve()
    review_root = repo_root / "evaluation/e01/results/agent_proxy"
    automatic = {
        str(value["packet_id"]): value
        for value in (
            json.loads(line)
            for line in (
                repo_root / "evaluation/e01/results/automated_mqm/item_results.jsonl"
            ).read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
        if value.get("terminal_status") == "SCORED"
    }
    seams = {
        str(row["packet_id"]): row.get("answer", {})
        for row in adjudicated_rows
        if row.get("family") == "positive_seam_mqm"
    }
    paired = sorted(set(seams) & set(automatic))

    def score_correlation(proxy_key: str, automatic_key: str) -> float | None:
        left = [float(seams[packet_id]["scores"][proxy_key]) for packet_id in paired]
        right = [float(automatic[packet_id][automatic_key]) for packet_id in paired]
        return _pearson(left, right)

    proxy_mqm = [float(seams[packet_id]["scores"]["mqm"]) for packet_id in paired]
    negative_penalty = [-float(automatic[packet_id]["penalty"]) for packet_id in paired]
    category_agreement = {}
    for category in ("omission", "duplication", "boundary_break"):
        category_agreement[category] = (
            sum(
                bool(seams[packet_id]["categories"][category])
                == bool(automatic[packet_id][category])
                for packet_id in paired
            )
            / len(paired)
            if paired
            else None
        )
    block = {
        "access_phase": "POST_LOCK_ONLY",
        "paired_packets": len(paired),
        "agent_mqm_vs_negative_automatic_penalty_pearson": _pearson(
            proxy_mqm, negative_penalty
        ),
        "component_pearson": {
            key: score_correlation(key, key)
            for key in ("adequacy", "fluency", "coherence")
        },
        "categorical_observed_agreement": category_agreement,
        "review_type": REVIEW_TYPE,
    }
    payload = _load_json(review_root / "agreement.json")
    payload["automated_mqm_post_lock_correlation"] = block
    _dump_json(review_root / "agreement.json", payload)
    return block


def _normalise_proxy_span(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = unicodedata.normalize("NFKC", value)
    return " ".join(value.casefold().split())


def build_proxy_metric_rows(
    repo_root: Path, adjudicated_rows: list[dict[str, Any]]
) -> dict[str, Any]:
    """Build P07-only review metrics and recomputed term consistency rows."""
    repo_root = repo_root.resolve()
    review_root = repo_root / "evaluation/e01/results/agent_proxy"
    blind_map = _load_json(
        repo_root / "evaluation/e01/results/packets/blind_map.json"
    )["items"]
    resolved = {str(row["packet_id"]): row for row in adjudicated_rows}
    by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in adjudicated_rows:
        by_family[str(row["family"])].append(row)

    metric_rows: list[dict[str, Any]] = []

    def add_rate(
        metric_id: str,
        family: str,
        positive: set[str],
        decision_key: str = "decision",
        invert: bool = False,
    ) -> None:
        scored: list[int] = []
        for row in by_family[family]:
            answer = row.get("answer", {})
            if answer.get("status") != "SCORED":
                continue
            decision = answer.get(decision_key)
            if decision is None:
                continue
            value = int(decision in positive)
            scored.append(1 - value if invert else value)
        metric_rows.append(
            {
                "metric_id": metric_id,
                "level": "corpus",
                "value": statistics.fmean(scored) if scored else None,
                "numerator": sum(scored),
                "denominator": len(scored),
                "coverage": len(scored) / len(by_family[family])
                if by_family[family]
                else None,
                "review_type": REVIEW_TYPE,
            }
        )

    seam_values = [
        float(row.get("answer", {}).get("scores", {}).get("mqm"))
        for row in by_family["positive_seam_mqm"]
        if isinstance(row.get("answer", {}).get("scores", {}).get("mqm"), (int, float))
    ]
    metric_rows.append(
        {
            "metric_id": "agent_proxy.seam_mqm",
            "level": "corpus",
            "value": statistics.fmean(seam_values) if seam_values else None,
            "numerator": sum(seam_values),
            "denominator": len(seam_values),
            "coverage": len(seam_values) / len(by_family["positive_seam_mqm"]),
            "review_type": REVIEW_TYPE,
        }
    )
    add_rate(
        "agent_proxy.boundary_capture_rate",
        "boundary_alignment",
        {"CAPTURED"},
    )
    add_rate(
        "agent_proxy.term_alignment_rate",
        "term_alignment",
        {"TARGET_SPAN"},
    )
    add_rate(
        "agent_proxy.page_kind_preservation",
        "page_kind",
        {"PRESERVED"},
    )
    add_rate(
        "agent_proxy.drop_cap_keep_compliance",
        "drop_cap",
        {"COMPLIANT"},
    )
    add_rate(
        "agent_proxy.mid_unit_not_severed_rate",
        "mid_unit_boundary",
        {"NOT_SEVERED"},
    )

    visual = [
        float(row.get("answer", {}).get("layout_quality"))
        for row in by_family["page_visual"]
        if isinstance(row.get("answer", {}).get("layout_quality"), (int, float))
    ]
    metric_rows.append(
        {
            "metric_id": "agent_proxy.visual_layout_quality",
            "level": "corpus",
            "value": statistics.fmean(visual) if visual else None,
            "numerator": sum(visual),
            "denominator": len(visual),
            "coverage": len(visual) / len(by_family["page_visual"]),
            "scale": "1..5",
            "review_type": REVIEW_TYPE,
        }
    )

    deterministic = [
        json.loads(line)
        for line in (
            repo_root / "evaluation/e01/results/deterministic/item_results.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    strict_by_metric_item = {
        (str(row["metric_id"]), str(row["item_id"])): row
        for row in deterministic
    }
    occurrences = _load_json(
        repo_root / "evaluation/e01/frozen/source/term_occurrences.json"
    )["occurrences"]
    packet_by_family_source = {
        (str(value["family"]), str(value["source_item_id"])): packet_id
        for packet_id, value in blind_map.items()
        if value.get("family") in {"raw_variant", "final_variant"}
    }
    occurrence_results: list[dict[str, Any]] = []

    for family, strict_metric in (
        ("raw_variant", "glossary.raw_strict_compliance"),
        ("final_variant", "glossary.final_pdf_strict_compliance"),
    ):
        scored_values: list[int] = []
        final_spans: list[dict[str, Any]] = []
        for occurrence in occurrences:
            occurrence_id = str(occurrence["occurrence_id"])
            strict = strict_by_metric_item.get((strict_metric, occurrence_id))
            if strict is None:
                continue
            value: int | None = None
            target_span: str | None = None
            provenance = "STRICT_LITERAL"
            if strict.get("status") == "SCORED" and strict.get("value") == 1:
                value = 1
                target_span = str(occurrence["prescribed_translation"])
            else:
                packet_id = packet_by_family_source.get((family, occurrence_id))
                proxy = resolved.get(packet_id or "", {}).get("answer", {})
                decision = proxy.get("decision")
                provenance = REVIEW_TYPE
                if proxy.get("status") == "SCORED" and decision in {
                    "COMPLIANT",
                    "NON_COMPLIANT",
                    "OMITTED",
                }:
                    value = int(decision == "COMPLIANT")
                    candidate = proxy.get("target_span")
                    if isinstance(candidate, str) and candidate.strip():
                        target_span = candidate
            if value is not None:
                scored_values.append(value)
            result = {
                "family": family,
                "occurrence_id": occurrence_id,
                "term_id": occurrence["term_id"],
                "document_id": occurrence["document_id"],
                "page": occurrence["page"],
                "value": value,
                "target_span": target_span,
                "provenance": provenance,
                "review_type": REVIEW_TYPE,
            }
            occurrence_results.append(result)
            if family == "final_variant" and target_span:
                final_spans.append(result)
        metric_rows.append(
            {
                "metric_id": f"agent_proxy.glossary.{family}_compliance",
                "level": "corpus",
                "value": statistics.fmean(scored_values) if scored_values else None,
                "numerator": sum(scored_values),
                "denominator": len(scored_values),
                "coverage": len(scored_values) / len(occurrences) if occurrences else None,
                "review_type": REVIEW_TYPE,
            }
        )
        if family != "final_variant":
            continue
        grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
        for result in final_spans:
            grouped[(str(result["document_id"]), str(result["term_id"]))].append(result)
        document_num = document_den = cross_num = cross_den = 0
        for values in grouped.values():
            for left, right in combinations(values, 2):
                equal = _normalise_proxy_span(str(left["target_span"])) == _normalise_proxy_span(
                    str(right["target_span"])
                )
                document_den += 1
                document_num += int(equal)
                if left["page"] != right["page"]:
                    cross_den += 1
                    cross_num += int(equal)
        for metric_id, numerator, denominator in (
            ("agent_proxy.ltcr.document", document_num, document_den),
            ("agent_proxy.ltcr.cross_page", cross_num, cross_den),
        ):
            metric_rows.append(
                {
                    "metric_id": metric_id,
                    "level": "corpus",
                    "value": numerator / denominator if denominator else None,
                    "numerator": numerator,
                    "denominator": denominator,
                    "coverage": None,
                    "review_type": REVIEW_TYPE,
                }
            )

    metric_rows.append(
        {
            "metric_id": "diagnostic.official_editorial_comparison",
            "level": "corpus",
            "status": "N_A_NO_REFERENCE",
            "value": None,
            "ranking_included": False,
            "reason": "no frozen official-editorial target reference was supplied",
            "review_type": REVIEW_TYPE,
        }
    )
    payload = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "rows": metric_rows,
        "term_occurrence_results": occurrence_results,
    }
    _dump_json(review_root / "metric_rows.json", payload)
    return payload


def build_pathology_outputs(
    repo_root: Path, adjudicated_rows: list[dict[str, Any]]
) -> dict[str, Any]:
    """Select the fixed P07 pathology categories by severity and anonymous ID."""
    repo_root = repo_root.resolve()
    blind_map = _load_json(
        repo_root / "evaluation/e01/results/packets/blind_map.json"
    )["items"]
    page_packet = {
        (str(value.get("document_id")), int(value.get("page"))): packet_id
        for packet_id, value in blind_map.items()
        if value.get("family") == "page_visual" and value.get("page") is not None
    }
    resolved = {str(row["packet_id"]): row for row in adjudicated_rows}
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)

    deterministic = [
        json.loads(line)
        for line in (
            repo_root / "evaluation/e01/results/deterministic/item_results.jsonl"
        ).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    census_specs = {
        "untranslated_residue": ("untranslated_residual",),
        "overlap_collision_overflow": (
            "text_image_overlap",
            "text_text_collision",
            "body_title_out_of_bounds",
        ),
        "missing_duplicate_content": ("visible_missing", "visible_duplicate"),
        "broken_glyph_fragment_cluster": ("bad_glyph", "fragment_cluster"),
        "reading_grid_discontinuity": (
            "reading_order_warning",
            "abnormal_whitespace",
        ),
    }
    for row in deterministic:
        if row.get("metric_id") != "defects.final_deterministic_census":
            continue
        counts = row.get("evidence", {}).get("counts", {})
        page = int(str(row["item_id"]).split(":")[-1])
        packet_id = page_packet[(str(row["document_id"]), page)]
        visible_review = resolved.get(packet_id, {}).get("answer", {})
        for category, keys in census_specs.items():
            selected = {key: int(counts.get(key, 0)) for key in keys}
            severity = float(sum(selected.values()))
            if severity <= 0:
                continue
            candidates[category].append(
                {
                    "category": category,
                    "item_id": packet_id,
                    "severity": severity,
                    "review_type": REVIEW_TYPE,
                    "evidence": [
                        {
                            "source": "P05_DETERMINISTIC",
                            "detector_counts": selected,
                        },
                        {
                            "source": "P07_AGENT_PROXY",
                            "visible_page_conclusion": visible_review,
                        },
                    ],
                    "analysis": (
                        "The anonymous rendered page contains the listed visible detector "
                        "signals; crowding, fragmented text, or extraction residue is a "
                        "plausible visible cause, depending on the recorded counts."
                    ),
                }
            )

    for row in adjudicated_rows:
        family = str(row.get("family"))
        answer = row.get("answer", {})
        packet_id = str(row["packet_id"])
        if family == "positive_seam_mqm":
            categories = answer.get("categories", {})
            mqm = answer.get("scores", {}).get("mqm")
            if categories.get("omission") or categories.get("boundary_break"):
                severity = 3.0 + float(bool(categories.get("omission"))) + float(
                    bool(categories.get("boundary_break"))
                )
                if isinstance(mqm, (int, float)):
                    severity += max(0.0, 100.0 - float(mqm)) / 100.0
                candidates["seam_omission_boundary_break"].append(
                    {
                        "category": "seam_omission_boundary_break",
                        "item_id": packet_id,
                        "severity": severity,
                        "review_type": REVIEW_TYPE,
                        "evidence": [
                            {
                                "source": "P07_AGENT_PROXY",
                                "categories": categories,
                                "mqm": mqm,
                                "mqm_errors": answer.get("mqm_errors", []),
                            }
                        ],
                        "analysis": (
                            "The joined anonymous source content is not carried across the "
                            "visible target boundary cleanly, producing an omission or a "
                            "broken continuation."
                        ),
                    }
                )
        if family in {"raw_variant", "final_variant"} and answer.get(
            "decision"
        ) in {"NON_COMPLIANT", "OMITTED"}:
            decision = str(answer["decision"])
            severity = 3.0 if decision == "OMITTED" else 2.0
            if family == "final_variant":
                severity += 0.25
            candidates["terminology_non_compliance"].append(
                {
                    "category": "terminology_non_compliance",
                    "item_id": packet_id,
                    "severity": severity,
                    "review_type": REVIEW_TYPE,
                    "evidence": [
                        {
                            "source": "P07_AGENT_PROXY",
                            "family": family,
                            "decision": decision,
                            "target_span": answer.get("target_span"),
                        }
                    ],
                    "analysis": (
                        "The visible target term is omitted or does not express the frozen "
                        "prescribed meaning for this anonymous occurrence."
                    ),
                }
            )

    selected: list[dict[str, Any]] = []
    for category in PATHOLOGY_CATEGORIES:
        values = sorted(
            candidates.get(category, []),
            key=lambda value: (-float(value["severity"]), str(value["item_id"])),
        )[:5]
        selected.extend(values)
    case_payload = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "selection_rule": "severity descending, then anonymous item ID; maximum five",
        "cases": selected,
    }
    summary = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "category_counts": {
            category: sum(1 for value in selected if value["category"] == category)
            for category in PATHOLOGY_CATEGORIES
        },
    }
    output_root = repo_root / "evaluation/e01/results/pathology"
    _dump_json(output_root / "cases.json", case_payload)
    _dump_json(output_root / "summary.json", summary)
    return {"cases": case_payload, "summary": summary}


def verify_capability(path: Path) -> list[str]:
    errors: list[str] = []
    payload = _load_json(path)
    if payload.get("review_type") != REVIEW_TYPE:
        errors.append("capability matrix review_type must be AGENT_PROXY")
    rows = payload.get("capabilities", [])
    by_id = {str(value.get("capability_id")): value for value in rows}
    if set(by_id) != set(CAPABILITY_IDS):
        errors.append("capability matrix does not contain the fixed mechanism set")
    for capability_id in CAPABILITY_IDS:
        row = by_id.get(capability_id, {})
        if row.get("status") not in {"SUPPORTED", "N_A_UNSUPPORTED"}:
            errors.append(f"{capability_id} has invalid status")
        evidence = row.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"{capability_id} lacks code/CLI evidence")
        elif not all(
            isinstance(value, dict)
            and value.get("kind") in {"CODE", "CLI"}
            and value.get("locator")
            and value.get("observation")
            for value in evidence
        ):
            errors.append(f"{capability_id} has malformed evidence")
    return errors


def build_capability_matrix(repo_root: Path) -> dict[str, Any]:
    """Run a source/CLI-surface capability probe without inventing inputs."""
    repo_root = repo_root.resolve()
    source_paths = sorted((repo_root / "babeldoc").rglob("*.py"))
    source_text = {
        path.relative_to(repo_root).as_posix(): path.read_text(
            encoding="utf-8", errors="replace"
        )
        for path in source_paths
    }

    def matches(pattern: str) -> list[str]:
        expression = re.compile(pattern, re.IGNORECASE)
        output: list[str] = []
        for relative, text in source_text.items():
            for line_number, line in enumerate(text.splitlines(), 1):
                if expression.search(line):
                    output.append(f"{relative}:{line_number}")
        return output

    cli_path = "babeldoc/main.py"
    cli_text = source_text[cli_path]
    rows: list[dict[str, Any]] = []

    def unsupported(
        capability_id: str, pattern: str, absent_options: list[str]
    ) -> None:
        found = matches(pattern)
        present_options = [value for value in absent_options if value in cli_text]
        rows.append(
            {
                "capability_id": capability_id,
                "status": "N_A_UNSUPPORTED",
                "score": None,
                "reason": "pure upstream exposes no corresponding input/state/handler",
                "evidence": [
                    {
                        "kind": "CODE",
                        "locator": "babeldoc/**/*.py",
                        "observation": (
                            f"capability-token probe returned {len(found)} matches: {found[:5]}"
                        ),
                    },
                    {
                        "kind": "CLI",
                        "locator": "babeldoc/main.py:create_parser",
                        "observation": (
                            "requested options present="
                            f"{present_options}; requested options absent="
                            f"{[value for value in absent_options if value not in cli_text]}"
                        ),
                    },
                ],
            }
        )

    unsupported(
        "article_ir_and_article_reordering",
        r"\bArticleIR\b|article[_ -]?(region|reorder|ordering)",
        ["--article-mode", "--article-order", "--article-ir"],
    )

    cross_symbols = {
        "tracker": matches(r"class DocumentTranslateTracker"),
        "state": matches(r"self\.cross_(page|column)"),
        "handlers": matches(r"def process_cross_(page|column)_paragraph"),
        "joint_batch": matches(r"BatchParagraph\(\[(last_curr_paragraph|p1)"),
    }
    cross_supported = all(cross_symbols.values())
    rows.append(
        {
            "capability_id": "cross_page_column_joint_translation_state",
            "status": "SUPPORTED" if cross_supported else "N_A_UNSUPPORTED",
            "score": None,
            "reason": (
                "explicit cross-page/cross-column tracker state and joint two-paragraph "
                "translation handlers are present; implementation is adjacent-pair based, "
                "not an article-level arbitrary-length chain"
                if cross_supported
                else "required explicit state/handler symbols are incomplete"
            ),
            "evidence": [
                {
                    "kind": "CODE",
                    "locator": "babeldoc/format/pdf/document_il/midend/il_translator.py",
                    "observation": f"tracker/state probe: {cross_symbols['tracker'] + cross_symbols['state']}",
                },
                {
                    "kind": "CODE",
                    "locator": "babeldoc/format/pdf/document_il/midend/il_translator_llm_only.py",
                    "observation": f"handler/joint-batch probe: {cross_symbols['handlers'] + cross_symbols['joint_batch']}",
                },
            ],
        }
    )

    unsupported(
        "page_vs_article_translation_comparison",
        r"page[_ -]?(vs|versus)[_ -]?article|article[_ -]?translation[_ -]?(comparison|baseline)",
        ["--compare-page-article", "--article-translation"],
    )
    unsupported(
        "repair_before_after_closed_loop",
        r"(before|after)[_ -]?repair|repair[_ -]?(loop|state|iteration)",
        ["--repair", "--auto-repair", "--repair-iterations"],
    )
    unsupported(
        "two_pass_hitl_keep_flatten_dropcap_trace",
        r"\bHITL\b|hitl[_ -]?(export|apply)|drop[_ -]?cap[_ -]?(keep|flatten)|two[_ -]?pass",
        ["--hitl-export", "--hitl-apply", "--drop-cap-policy"],
    )
    unsupported(
        "runtime_critic_controller_action_log",
        r"(critic|controller)[_ -]?(action|decision|log)|action[_ -]?log",
        ["--critic", "--controller", "--action-log"],
    )

    glossary_code = matches(r"--glossary-files|def _build_glossary_block")
    payload = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "probe_type": "STATIC_CODE_AND_CLI_SURFACE_CALL",
        "capabilities": rows,
        "diagnostics": [
            {
                "diagnostic_id": "upstream_glossary_loader_compliance",
                "status": "SUPPORTED_DIAGNOSTIC_ONLY",
                "reason": (
                    "glossary loading/prompting exists but is not evidence of a two-pass "
                    "HITL keep/flatten/drop-cap workflow"
                ),
                "evidence": glossary_code,
            }
        ],
    }
    _dump_json(
        repo_root / "evaluation/e01/results/capability/capability_matrix.json",
        payload,
    )
    return payload


def verify_pathology(path: Path) -> list[str]:
    errors: list[str] = []
    cases_path = path / "cases.json"
    summary_path = path / "summary.json"
    if not cases_path.is_file() or not summary_path.is_file():
        return ["pathology requires cases.json and summary.json"]
    payload = _load_json(cases_path)
    summary = _load_json(summary_path)
    if payload.get("review_type") != REVIEW_TYPE or summary.get("review_type") != REVIEW_TYPE:
        errors.append("pathology outputs must use AGENT_PROXY")
    cases = payload.get("cases", [])
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for value in cases:
        grouped[str(value.get("category"))].append(value)
        if not value.get("item_id") or not value.get("evidence"):
            errors.append("pathology case lacks item_id or evidence")
        if "internal_state" in json.dumps(value, ensure_ascii=False).lower():
            errors.append("pathology case makes an internal-state claim")
    if set(grouped) != set(PATHOLOGY_CATEGORIES):
        errors.append("pathology cases do not cover the fixed category set")
    for category, values in grouped.items():
        if len(values) > 5:
            errors.append(f"{category} contains more than five cases")
        ordering = [(-float(value["severity"]), str(value["item_id"])) for value in values]
        if ordering != sorted(ordering):
            errors.append(f"{category} violates severity/item-id ordering")
    counts = summary.get("category_counts", {})
    if counts != {key: len(grouped.get(key, [])) for key in PATHOLOGY_CATEGORIES}:
        errors.append("pathology summary counts do not match cases")
    return errors


__all__ = [
    "CAPABILITY_IDS",
    "EXPECTED_FAMILIES",
    "PATHOLOGY_CATEGORIES",
    "REVIEW_TYPE",
    "RUBRICS",
    "expected_packet_ids",
    "build_capability_matrix",
    "build_pathology_outputs",
    "build_proxy_metric_rows",
    "attach_automated_mqm_correlation",
    "prepare_review_materials",
    "prepare_adjudication",
    "verify_capability",
    "verify_pathology",
    "verify_review_results",
]

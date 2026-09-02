"""Reports and final accounting for the T5 cross-page term audit."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluation.e01.pdf_metrics import extract_pdf_text_pages
from evaluation.e01.terminology import normalize_term_text
from evaluation.profiles.single_publication import is_single_publication_profile

from . import read_json
from . import read_jsonl
from . import write_jsonl
from .manifest import repo_root
from .manifest import run_label
from .term_audit import ARMS
from .term_audit import _direction
from .term_audit import _resolve
from .term_audit import _sidecar
from .term_audit import _tracking_records
from .term_audit import build_pair_rows
from .term_audit import normalize_observed
from .term_audit import validate_outputs

_NA = "N_A_UNSUPPORTED_BASELINE"
_PUBLIC_METRICS = {
    "layout.reference_free_overlap": ("page", False),
    "layout.reference_free_alignment": ("page", False),
    "layout.fixed_image_iou": ("fixed_element", True),
    "text_layer.searchable": ("page", True),
    "text_layer.selectable": ("page", True),
    "agent_proxy.page_visual.layout_quality": ("page", True),
}
_MQM_METRICS = {
    "adequacy": True,
    "fluency": True,
    "coherence": True,
    "penalty": False,
    "omission": False,
    "duplication": False,
    "boundary_break": False,
}
_UNSUPPORTED_EXISTING = {
    "project.article_ir": "project_trace.article_ir.reference_integrity",
    "project.repair": "project_trace.repair.reference_integrity",
    "project.hitl": "project_trace.terms.decision_delivery",
}


def _write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _fmt(value: Any) -> str:
    if value is None or value == "":
        return "N/A"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def _score(numerator: int | float, denominator: int | float) -> float | None:
    return numerator / denominator if denominator else None


def _alignment_index(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {str(value["occurrence_id"]): value for value in rows}


def _ltcr_outputs(
    audit_dir: Path,
    manifest: dict[str, Any],
    terms: list[dict[str, Any]],
    occurrences: list[dict[str, Any]],
    pairs: list[dict[str, Any]],
    t5_rows: list[dict[str, Any]],
    baseline_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    terms_by_id = {value["term_id"]: value for value in terms}
    t5_by_occurrence = _alignment_index(t5_rows)
    baseline_by_occurrence = _alignment_index(baseline_rows)
    occurrence_rows: list[dict[str, Any]] = []
    for occurrence in occurrences:
        term = terms_by_id[occurrence["term_id"]]
        row: dict[str, Any] = {
            "document_id": occurrence["document_id"],
            "direction": occurrence["direction"],
            "term_id": occurrence["term_id"],
            "source_term": term["source_term"],
            "prescribed_target": term["prescribed_target"],
            "occurrence_id": occurrence["occurrence_id"],
            "source_page": occurrence["source_page"],
            "source_span_start": occurrence["source_span_start"],
            "source_span_end": occurrence["source_span_end"],
            "source_text": occurrence["source_text"],
        }
        for arm, index in (
            ("T5", t5_by_occurrence),
            ("baseline", baseline_by_occurrence),
        ):
            alignment = index[occurrence["occurrence_id"]]
            row.update(
                {
                    f"{arm}_status": alignment["status"],
                    f"{arm}_observed_target_span": alignment.get(
                        "observed_target_span"
                    ),
                    f"{arm}_normalized_target": alignment.get(
                        "normalized_observed_target"
                    ),
                    f"{arm}_target_page": alignment.get("target_page"),
                    f"{arm}_alignment_method": alignment.get("alignment_method"),
                    f"{arm}_provenance": json.dumps(
                        alignment.get("alignment_provenance", {}),
                        ensure_ascii=False,
                        sort_keys=True,
                    ),
                }
            )
        occurrence_rows.append(row)
    occurrence_fields = [
        "document_id",
        "direction",
        "term_id",
        "source_term",
        "prescribed_target",
        "occurrence_id",
        "source_page",
        "source_span_start",
        "source_span_end",
        "source_text",
        "T5_status",
        "T5_observed_target_span",
        "T5_normalized_target",
        "T5_target_page",
        "T5_alignment_method",
        "T5_provenance",
        "baseline_status",
        "baseline_observed_target_span",
        "baseline_normalized_target",
        "baseline_target_page",
        "baseline_alignment_method",
        "baseline_provenance",
    ]
    _write_csv(
        audit_dir / "ltcr_occurrences_detailed.csv",
        occurrence_rows,
        occurrence_fields,
    )
    pair_rows = build_pair_rows(pairs, t5_rows, baseline_rows)
    for row in pair_rows:
        prescribed = terms_by_id[row["term_id"]]["prescribed_target"]
        prescribed_norm = normalize_observed(prescribed, row["direction"])
        for arm in ARMS:
            both_prescribed = bool(
                row[f"{arm}_scorable"]
                and prescribed_norm
                and normalize_observed(row[f"{arm}_span_i"], row["direction"])
                == prescribed_norm
                and normalize_observed(row[f"{arm}_span_j"], row["direction"])
                == prescribed_norm
            )
            row[f"{arm}_both_prescribed"] = (
                int(both_prescribed) if row[f"{arm}_scorable"] else None
            )
    pair_fields = [
        "pair_id",
        "document_id",
        "direction",
        "term_id",
        "occurrence_id_i",
        "occurrence_id_j",
        "source_page_i",
        "source_page_j",
        "T5_status_i",
        "T5_status_j",
        "T5_span_i",
        "T5_span_j",
        "T5_scorable",
        "T5_consistent",
        "T5_both_prescribed",
        "baseline_status_i",
        "baseline_status_j",
        "baseline_span_i",
        "baseline_span_j",
        "baseline_scorable",
        "baseline_consistent",
        "baseline_both_prescribed",
        "paired_scorable",
        "paired_delta",
        "paired_outcome",
    ]
    _write_csv(audit_dir / "ltcr_pairs_detailed.csv", pair_rows, pair_fields)
    pairs_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
    occurrences_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in pair_rows:
        pairs_by_term[row["term_id"]].append(row)
    for row in occurrences:
        occurrences_by_term[row["term_id"]].append(row)
    term_rows: list[dict[str, Any]] = []
    for term in terms:
        term_pairs = pairs_by_term.get(term["term_id"], [])
        term_occurrences = occurrences_by_term.get(term["term_id"], [])
        row = {
            "document_id": term["document_id"],
            "direction": term["direction"],
            "term_id": term["term_id"],
            "source_term": term["source_term"],
            "prescribed_target": term["prescribed_target"],
            "source_occurrences": len(term_occurrences),
            "source_pages": ";".join(
                str(value)
                for value in sorted(
                    {int(item["source_page"]) for item in term_occurrences}
                )
            ),
            "frozen_pairs": len(term_pairs),
        }
        for arm in ARMS:
            scorable = [value for value in term_pairs if value[f"{arm}_scorable"]]
            numerator = sum(int(value[f"{arm}_consistent"]) for value in scorable)
            alignment = t5_by_occurrence if arm == "T5" else baseline_by_occurrence
            aligned_occurrences = [
                alignment[value["occurrence_id"]] for value in term_occurrences
            ]
            row.update(
                {
                    f"{arm}_numerator": numerator,
                    f"{arm}_scorable_pairs": len(scorable),
                    f"{arm}_LTCR": _score(numerator, len(scorable)),
                    f"{arm}_coverage": _score(len(scorable), len(term_pairs)),
                    f"{arm}_both_prescribed_pairs": sum(
                        int(value[f"{arm}_both_prescribed"]) for value in scorable
                    ),
                    f"{arm}_both_prescribed_rate": _score(
                        sum(
                            int(value[f"{arm}_both_prescribed"])
                            for value in scorable
                        ),
                        len(scorable),
                    ),
                    f"{arm}_omissions": sum(
                        value["status"] == "OMITTED" for value in aligned_occurrences
                    ),
                    f"{arm}_not_scorable": sum(
                        value["status"] == "NOT_SCORABLE"
                        for value in aligned_occurrences
                    ),
                }
            )
        paired = [value for value in term_pairs if value["paired_scorable"]]
        row.update(
            {
                "paired_pairs": len(paired),
                "T5_paired_numerator": sum(
                    int(value["T5_consistent"]) for value in paired
                ),
                "baseline_paired_numerator": sum(
                    int(value["baseline_consistent"]) for value in paired
                ),
                "T5_paired_LTCR": _score(
                    sum(int(value["T5_consistent"]) for value in paired), len(paired)
                ),
                "baseline_paired_LTCR": _score(
                    sum(int(value["baseline_consistent"]) for value in paired),
                    len(paired),
                ),
                "paired_delta": (
                    _score(
                        sum(int(value["T5_consistent"]) for value in paired),
                        len(paired),
                    )
                    - _score(
                        sum(int(value["baseline_consistent"]) for value in paired),
                        len(paired),
                    )
                    if paired
                    else None
                ),
                "win": sum(value["paired_outcome"] == "WIN" for value in paired),
                "tie": sum(value["paired_outcome"] == "TIE" for value in paired),
                "loss": sum(value["paired_outcome"] == "LOSS" for value in paired),
                "status": (
                    "N_A_ZERO_SOURCE_OCCURRENCE"
                    if not term_occurrences
                    else "N_A_NO_CROSS_PAGE_PAIR"
                    if not term_pairs
                    else "SCORED"
                ),
            }
        )
        term_rows.append(row)
    term_fields = [
        "document_id",
        "direction",
        "term_id",
        "source_term",
        "prescribed_target",
        "source_occurrences",
        "source_pages",
        "frozen_pairs",
        "T5_numerator",
        "T5_scorable_pairs",
        "T5_LTCR",
        "T5_coverage",
        "T5_both_prescribed_pairs",
        "T5_both_prescribed_rate",
        "T5_omissions",
        "T5_not_scorable",
        "baseline_numerator",
        "baseline_scorable_pairs",
        "baseline_LTCR",
        "baseline_coverage",
        "baseline_both_prescribed_pairs",
        "baseline_both_prescribed_rate",
        "baseline_omissions",
        "baseline_not_scorable",
        "paired_pairs",
        "T5_paired_numerator",
        "baseline_paired_numerator",
        "T5_paired_LTCR",
        "baseline_paired_LTCR",
        "paired_delta",
        "win",
        "tie",
        "loss",
        "status",
    ]
    _write_csv(audit_dir / "ltcr_by_term.csv", term_rows, term_fields)
    direction_by_document = {
        str(value["sample_id"]): _direction(value.get("direction"))
        for value in manifest["documents"]
    }
    documents = sorted(direction_by_document)
    document_rows: list[dict[str, Any]] = []
    for document_id in documents:
        selected_terms = [
            value for value in term_rows if value["document_id"] == document_id
        ]
        selected_pairs = [
            value for value in pair_rows if value["document_id"] == document_id
        ]
        direction = direction_by_document[document_id]
        row = _aggregate_ltcr_group(
            document_id, direction, selected_terms, selected_pairs
        )
        document_rows.append(row)
    document_fields = [
        "document_id",
        "direction",
        "terms",
        "cross_page_terms",
        "frozen_pairs",
        "T5_numerator",
        "T5_scorable_pairs",
        "T5_LTCR",
        "T5_coverage",
        "T5_both_prescribed_pairs",
        "T5_both_prescribed_rate",
        "baseline_numerator",
        "baseline_scorable_pairs",
        "baseline_LTCR",
        "baseline_coverage",
        "baseline_both_prescribed_pairs",
        "baseline_both_prescribed_rate",
        "paired_pairs",
        "T5_paired_numerator",
        "baseline_paired_numerator",
        "T5_paired_LTCR",
        "baseline_paired_LTCR",
        "paired_delta",
        "win",
        "tie",
        "loss",
        "term_macro_T5",
        "term_macro_baseline",
    ]
    _write_csv(audit_dir / "ltcr_by_document.csv", document_rows, document_fields)
    _write_ltcr_markdown(
        audit_dir, term_rows, occurrence_rows, document_rows, pair_rows
    )
    return pair_rows, term_rows, document_rows


def _aggregate_ltcr_group(
    key: str,
    direction: str,
    term_rows: list[dict[str, Any]],
    pair_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    paired = [value for value in pair_rows if value["paired_scorable"]]
    row: dict[str, Any] = {
        "document_id": key,
        "direction": direction,
        "terms": len(term_rows),
        "cross_page_terms": sum(int(value["frozen_pairs"]) > 0 for value in term_rows),
        "frozen_pairs": len(pair_rows),
    }
    for arm in ARMS:
        scorable = [value for value in pair_rows if value[f"{arm}_scorable"]]
        numerator = sum(int(value[f"{arm}_consistent"]) for value in scorable)
        row.update(
            {
                f"{arm}_numerator": numerator,
                f"{arm}_scorable_pairs": len(scorable),
                f"{arm}_LTCR": _score(numerator, len(scorable)),
                f"{arm}_coverage": _score(len(scorable), len(pair_rows)),
                f"{arm}_both_prescribed_pairs": sum(
                    int(value[f"{arm}_both_prescribed"]) for value in scorable
                ),
                f"{arm}_both_prescribed_rate": _score(
                    sum(
                        int(value[f"{arm}_both_prescribed"])
                        for value in scorable
                    ),
                    len(scorable),
                ),
            }
        )
    t5_paired = sum(int(value["T5_consistent"]) for value in paired)
    baseline_paired = sum(int(value["baseline_consistent"]) for value in paired)
    t5_macro_values = [
        float(value["T5_LTCR"])
        for value in term_rows
        if value.get("T5_LTCR") is not None
    ]
    baseline_macro_values = [
        float(value["baseline_LTCR"])
        for value in term_rows
        if value.get("baseline_LTCR") is not None
    ]
    row.update(
        {
            "paired_pairs": len(paired),
            "T5_paired_numerator": t5_paired,
            "baseline_paired_numerator": baseline_paired,
            "T5_paired_LTCR": _score(t5_paired, len(paired)),
            "baseline_paired_LTCR": _score(baseline_paired, len(paired)),
            "paired_delta": (
                _score(t5_paired, len(paired)) - _score(baseline_paired, len(paired))
                if paired
                else None
            ),
            "win": sum(value["paired_outcome"] == "WIN" for value in paired),
            "tie": sum(value["paired_outcome"] == "TIE" for value in paired),
            "loss": sum(value["paired_outcome"] == "LOSS" for value in paired),
            "term_macro_T5": _score(sum(t5_macro_values), len(t5_macro_values)),
            "term_macro_baseline": _score(
                sum(baseline_macro_values), len(baseline_macro_values)
            ),
        }
    )
    return row


def _write_ltcr_markdown(
    audit_dir: Path,
    term_rows: list[dict[str, Any]],
    occurrence_rows: list[dict[str, Any]],
    document_rows: list[dict[str, Any]],
    pair_rows: list[dict[str, Any]],
) -> None:
    lines = [
        "# T5 vs baseline cross-page LTCR",
        "",
        "LTCR below measures only equality of observed target spans across frozen cross-page source-occurrence pairs. The both-prescribed rates diagnose whether both occurrences also use the human-prescribed target; they never replace LTCR.",
        "",
        "## Document micro results",
        "",
        "| document | direction | frozen | T5 scorable | T5 LTCR | T5 both prescribed | baseline scorable | baseline LTCR | baseline both prescribed | paired | paired delta | W/T/L |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in document_rows:
        lines.append(
            f"| {row['document_id']} | {row['direction']} | {row['frozen_pairs']} | "
            f"{row['T5_scorable_pairs']} | {_fmt(row['T5_LTCR'])} | "
            f"{_fmt(row['T5_both_prescribed_rate'])} | "
            f"{row['baseline_scorable_pairs']} | {_fmt(row['baseline_LTCR'])} | "
            f"{_fmt(row['baseline_both_prescribed_rate'])} | "
            f"{row['paired_pairs']} | {_fmt(row['paired_delta'])} | "
            f"{row['win']}/{row['tie']}/{row['loss']} |"
        )
    corpus = _aggregate_ltcr_group("CORPUS", "ALL", term_rows, pair_rows)
    lines.extend(
        [
            "",
            "## Corpus",
            "",
            f"Frozen pairs: {corpus['frozen_pairs']}; T5 scorable {corpus['T5_scorable_pairs']} "
            f"(coverage {_fmt(corpus['T5_coverage'])}, LTCR {_fmt(corpus['T5_LTCR'])}); "
            f"baseline scorable {corpus['baseline_scorable_pairs']} "
            f"(coverage {_fmt(corpus['baseline_coverage'])}, LTCR {_fmt(corpus['baseline_LTCR'])}).",
            "",
            f"Paired intersection: {corpus['paired_pairs']} pairs; T5 LTCR "
            f"{_fmt(corpus['T5_paired_LTCR'])}; baseline LTCR "
            f"{_fmt(corpus['baseline_paired_LTCR'])}; delta "
            f"{_fmt(corpus['paired_delta'])}; W/T/L "
            f"{corpus['win']}/{corpus['tie']}/{corpus['loss']}.",
        ]
    )
    occurrences_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for value in occurrence_rows:
        occurrences_by_term[value["term_id"]].append(value)
    for document_id in sorted({value["document_id"] for value in term_rows}):
        lines.extend(["", f"## {document_id}"])
        for term in [
            value for value in term_rows if value["document_id"] == document_id
        ]:
            lines.extend(
                [
                    "",
                    f"### {term['source_term']} -> {term['prescribed_target']}",
                    "",
                    f"Source pages: {term['source_pages'] or 'none'}; status: {term['status']}; "
                    f"frozen pairs: {term['frozen_pairs']}; paired delta: {_fmt(term['paired_delta'])}.",
                    "",
                    "| occurrence | source page | T5 span/status/provenance | baseline span/status/provenance |",
                    "|---|---:|---|---|",
                ]
            )
            for occurrence in occurrences_by_term.get(term["term_id"], []):
                lines.append(
                    f"| {occurrence['occurrence_id']} | {occurrence['source_page']} | "
                    f"{_fmt(occurrence['T5_observed_target_span'])} / {occurrence['T5_status']} / "
                    f"{occurrence['T5_alignment_method']} | "
                    f"{_fmt(occurrence['baseline_observed_target_span'])} / "
                    f"{occurrence['baseline_status']} / {occurrence['baseline_alignment_method']} |"
                )
            lines.append("")
            lines.append(
                f"T5 {term['T5_numerator']}/{term['T5_scorable_pairs']} "
                f"(coverage {_fmt(term['T5_coverage'])}); baseline "
                f"{term['baseline_numerator']}/{term['baseline_scorable_pairs']} "
                f"(coverage {_fmt(term['baseline_coverage'])}); paired W/T/L "
                f"{term['win']}/{term['tie']}/{term['loss']}."
            )
    (audit_dir / "ltcr_T5_vs_baseline.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def _visible_index(run_dir: Path) -> dict[tuple[str, str, str], dict[str, Any]]:
    blind = read_json(run_dir / "agent_proxy/blind_map.json").get("items", {})
    adjudicated = {
        value["packet_id"]: value
        for value in read_jsonl(run_dir / "agent_proxy/adjudicated.jsonl")
    }
    result: dict[tuple[str, str, str], dict[str, Any]] = {}
    for packet_id, private in blind.items():
        if not isinstance(private, dict):
            continue
        family = str(private.get("family"))
        if family not in {"page_kind", "drop_cap"}:
            continue
        item = str(private.get("item_id"))
        result[(family, str(private.get("document_id")), item)] = adjudicated.get(
            packet_id,
            {
                "status": "REVIEW_FAILED",
                "answer": {},
                "resolution": "missing",
                "reviewer_roles": [],
            },
        )
    return result


def _find_tracking_record(
    records: list[dict[str, Any]], pointer: dict[str, Any] | None
) -> dict[str, Any] | None:
    if not isinstance(pointer, dict):
        return None
    matches = [
        value
        for value in records
        if value.get("group") == pointer.get("group")
        and value.get("group_page") == pointer.get("group_page")
        and value.get("index") == pointer.get("index")
    ]
    return matches[0] if len(matches) == 1 else None


def _decision_items(
    run_dir: Path,
    root: Path,
    manifest: dict[str, Any],
    universe: dict[str, Any],
    occurrences: list[dict[str, Any]],
    t5_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    terms_by_document: dict[str, list[dict[str, Any]]] = defaultdict(list)
    occurrences_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
    alignment_by_occurrence = _alignment_index(t5_rows)
    for term in universe["terms"]:
        terms_by_document[term["document_id"]].append(term)
    for occurrence in occurrences:
        occurrences_by_term[occurrence["term_id"]].append(occurrence)
    file_by_document = {
        value["document_id"]: value for value in universe["decision_files"]
    }
    visible = _visible_index(run_dir)
    items: list[dict[str, Any]] = []
    for document in manifest["documents"]:
        document_id = str(document["sample_id"])
        direction = _direction(document.get("direction"))
        decision_path = _resolve(
            str(document.get("decisions_path", document.get("decisions"))), root
        )
        decisions = read_json(decision_path)
        hitl = _sidecar(document, "hitl_apply", root) or {}
        tracking_records = _tracking_records(
            _sidecar(document, "translate_tracking", root)
        )
        target_pages = extract_pdf_text_pages(
            _resolve(str(document["target_pdf"]), root)
        )
        file_row = file_by_document[document_id]
        skipped = [
            value for value in hitl.get("skipped", []) if isinstance(value, dict)
        ]
        items.append(
            {
                "item_type": "DECISION_FILE",
                "document_id": document_id,
                "direction": direction,
                "item_id": f"decision-file:{document_id}",
                "status": file_row["identity_status"]
                if file_row["schema_status"] == "VALID"
                else "INVALID_DECISION_FILE",
                "expected": file_row["decision_file_sha256"],
                "actual": file_row["hitl_applied_decisions_sha256"],
                "numerator": int(
                    file_row["identity_status"] == "IDENTITY_PASS"
                    and file_row["schema_status"] == "VALID"
                ),
                "denominator": 1,
                "evidence": {
                    **file_row,
                    "hitl_decisions_file": hitl.get("decisions_file"),
                    "hitl_complete_read": not skipped,
                    "skipped": skipped,
                },
            }
        )
        applied = hitl.get("applied") or {}
        applied_terms = applied.get("terms") or {}
        applied_entries = {
            str(value.get("source")): str(value.get("target"))
            for value in applied_terms.get("entries", [])
            if isinstance(value, dict)
        }
        for term in terms_by_document.get(document_id, []):
            term_occurrences = occurrences_by_term.get(term["term_id"], [])
            loaded = (
                applied_entries.get(term["source_term"]) == term["prescribed_target"]
            )
            if not term_occurrences:
                items.append(
                    {
                        "item_type": "TERM_OCCURRENCE",
                        "document_id": document_id,
                        "direction": direction,
                        "item_id": f"{term['term_id']}:zero-occurrence",
                        "term_id": term["term_id"],
                        "source_term": term["source_term"],
                        "prescribed_target": term["prescribed_target"],
                        "status": "N_A_ZERO_SOURCE_OCCURRENCE",
                        "loaded_status": "LOADED" if loaded else "NOT_LOADED",
                        "prompt_status": "N_A_ZERO_SOURCE_OCCURRENCE",
                        "raw_status": "N_A_ZERO_SOURCE_OCCURRENCE",
                        "final_status": "N_A_ZERO_SOURCE_OCCURRENCE",
                        "decision_diagnosis": "NOT_SCORABLE",
                        "numerator": None,
                        "denominator": 0,
                        "evidence": {
                            "actual_applied_target": applied_entries.get(
                                term["source_term"]
                            )
                        },
                    }
                )
                continue
            for occurrence in term_occurrences:
                alignment = alignment_by_occurrence[occurrence["occurrence_id"]]
                pointer = alignment.get("alignment_provenance", {}).get(
                    "tracking_record"
                )
                record = _find_tracking_record(tracking_records, pointer)
                prompt_inputs = [
                    str(value.get("input", ""))
                    for value in (record or {}).get("llm_translate_trackers", [])
                ]
                source_norm = normalize_term_text(term["source_term"], english=True)
                target_norm = normalize_term_text(term["prescribed_target"])
                prompt_delivered = any(
                    source_norm in normalize_term_text(value, english=True)
                    and target_norm in normalize_term_text(value)
                    for value in prompt_inputs
                )
                raw_output = str((record or {}).get("output", ""))
                raw_compliant = bool(
                    target_norm and target_norm in normalize_term_text(raw_output)
                )
                observed = alignment.get("observed_target_span")
                final_compliant = bool(
                    alignment.get("status") == "ALIGNED"
                    and normalize_observed(observed, document.get("direction", ""))
                    == normalize_observed(
                        term["prescribed_target"], document.get("direction", "")
                    )
                )
                items.append(
                    {
                        "item_type": "TERM_OCCURRENCE",
                        "document_id": document_id,
                        "direction": direction,
                        "item_id": occurrence["occurrence_id"],
                        "term_id": term["term_id"],
                        "source_term": term["source_term"],
                        "prescribed_target": term["prescribed_target"],
                        "source_page": occurrence["source_page"],
                        "target_page": alignment.get("target_page"),
                        "status": "FINAL_COMPLIANT"
                        if final_compliant
                        else alignment.get("decision_diagnosis")
                        or alignment.get("status"),
                        "loaded_status": "LOADED" if loaded else "NOT_LOADED",
                        "prompt_status": "PROMPT_DELIVERED"
                        if prompt_delivered
                        else "PROMPT_NOT_DELIVERED",
                        "raw_status": "RAW_COMPLIANT"
                        if raw_compliant
                        else "RAW_NON_COMPLIANT",
                        "final_status": "FINAL_COMPLIANT"
                        if final_compliant
                        else "FINAL_NON_COMPLIANT",
                        "decision_diagnosis": alignment.get("decision_diagnosis"),
                        "observed_target_span": observed,
                        "raw_observed_target_span": (
                            term["prescribed_target"] if raw_compliant else None
                        ),
                        "numerator": int(final_compliant),
                        "denominator": 1,
                        "evidence": {
                            "actual_applied_target": applied_entries.get(
                                term["source_term"]
                            ),
                            "tracking_record": pointer,
                            "tracking_output": raw_output,
                            "prompt_inputs": prompt_inputs,
                            "alignment_method": alignment.get("alignment_method"),
                            "alignment_rationale": alignment.get("rationale"),
                            "global_final_count_diagnostic": sum(
                                normalize_term_text(page).count(target_norm)
                                for page in target_pages
                            ),
                        },
                    }
                )
        page_classify = _sidecar(document, "page_classify", root) or {}
        page_rows = {
            int(value.get("page_number", -1)) + 1: value
            for value in page_classify.get("pages", [])
            if isinstance(value, dict)
        }
        applied_pages = {
            int(value.get("page")): value
            for value in hitl.get("applied", {}).get("page_kinds", [])
            if isinstance(value, dict) and value.get("page") is not None
        }
        elements = _sidecar(document, "element_classification", root) or {}
        downstream_by_page: dict[int, set[str]] = defaultdict(set)
        for value in elements.get("elements", []):
            if not isinstance(value, dict):
                continue
            ref = str(value.get("source_ref", ""))
            if ref.startswith("p") and "#" in ref:
                page = int(ref.split("#", 1)[0][1:])
                kind = value.get("evidence", {}).get("page_kind")
                if kind:
                    downstream_by_page[page].add(str(kind))
        for page_raw, human_kind in (decisions.get("page_kinds") or {}).items():
            page = int(page_raw)
            observed = page_rows.get(page, {})
            applied = applied_pages.get(page, {})
            effective = observed.get("effective_kind", observed.get("final_kind"))
            page_source = observed.get("effective_source", observed.get("source"))
            confidence = observed.get("final_conf", observed.get("conf"))
            downstream = sorted(downstream_by_page.get(page, set()))
            loaded = applied.get("kind") == human_kind
            structural_fields = {
                "hitl_loaded": loaded,
                "effective_matches": effective == human_kind,
                "source_is_human": page_source == "human",
                "confidence_is_1": confidence == 1.0,
                "downstream_matches": bool(downstream)
                and set(downstream) == {human_kind},
            }
            if not downstream:
                status = "NOT_EVALUABLE"
            elif all(structural_fields.values()):
                status = "APPLIED"
            else:
                status = "NON_COMPLIANT"
            visible_row = visible.get(
                ("page_kind", document_id, f"page-kind:{page}"), {}
            )
            visible_answer = visible_row.get("answer", {})
            items.append(
                {
                    "item_type": "PAGE_KIND",
                    "document_id": document_id,
                    "direction": direction,
                    "item_id": f"page-kind:{page}",
                    "page": page,
                    "status": status,
                    "expected": human_kind,
                    "actual": effective,
                    "visible_status": visible_answer.get("decision", "NOT_EVALUABLE"),
                    "numerator": int(status == "APPLIED"),
                    "denominator": 1,
                    "evidence": {
                        "machine_kind": observed.get("kind"),
                        "effective_kind": effective,
                        "page_classify_source": page_source,
                        "page_classify_confidence": confidence,
                        "hitl_apply": applied,
                        "downstream_page_kinds": downstream,
                        "structural_fields": structural_fields,
                        "visible_review": visible_row,
                    },
                }
            )
        candidates = _sidecar(document, "drop_cap", root) or {}
        apply = _sidecar(document, "drop_cap_apply", root) or {}
        intent = _sidecar(document, "drop_cap_intent", root) or {}
        render = _sidecar(document, "drop_cap_render", root) or {}
        candidates_by_ref = {
            str(value.get("paragraph")): value
            for value in candidates.get("candidates", [])
            if isinstance(value, dict)
        }
        apply_by_ref = {
            str(value.get("paragraph")): value
            for value in apply.get("decisions", [])
            if isinstance(value, dict)
        }
        intent_by_ref = {
            str(value.get("source_ref")): value
            for value in intent.get("intents", [])
            if isinstance(value, dict)
        }
        render_by_ref = {
            str(value.get("source_ref")): value
            for value in render.get("paragraphs", [])
            if isinstance(value, dict)
        }
        for source_ref, verdict in (decisions.get("drop_caps") or {}).items():
            human_decision = (
                verdict.get("decision") if isinstance(verdict, dict) else verdict
            )
            candidate = candidates_by_ref.get(source_ref)
            applied = apply_by_ref.get(source_ref)
            intended = intent_by_ref.get(source_ref)
            rendered = render_by_ref.get(source_ref)
            if candidate is None or intended is None:
                status = "REJECTED_STALE_DECISION"
            elif (
                applied is not None
                and applied.get("decision") == human_decision
                and intended.get("decision") == human_decision
                and rendered is not None
                and rendered.get("decision") == human_decision
                and rendered.get("status") == "committed"
            ):
                status = "APPLIED"
            else:
                status = "NON_COMPLIANT"
            visible_row = visible.get(("drop_cap", document_id, source_ref), {})
            visible_answer = visible_row.get("answer", {})
            page = int(source_ref.split("#", 1)[0][1:])
            items.append(
                {
                    "item_type": "DROP_CAP",
                    "document_id": document_id,
                    "direction": direction,
                    "item_id": source_ref,
                    "page": page,
                    "status": status,
                    "expected": human_decision,
                    "actual": (rendered or {}).get("decision"),
                    "visible_status": visible_answer.get("decision", "NOT_EVALUABLE"),
                    "numerator": int(status == "APPLIED"),
                    "denominator": 1,
                    "evidence": {
                        "candidate_id": (intended or {}).get("candidate_id"),
                        "candidate_fingerprint": (intended or {}).get(
                            "candidate_fingerprint"
                        ),
                        "source_text_fingerprint": (intended or {}).get(
                            "source_text_fingerprint"
                        ),
                        "source_style_hash": (intended or {}).get("source_style_hash"),
                        "config_version": (intended or {}).get("config_version"),
                        "decision_version": (intended or {}).get("decision_version"),
                        "candidate": candidate,
                        "apply": applied,
                        "intent": intended,
                        "render": rendered,
                        "visible_review": visible_row,
                    },
                }
            )
    return sorted(
        items,
        key=lambda value: (value["document_id"], value["item_type"], value["item_id"]),
    )


def _decision_reports(audit_dir: Path, items: list[dict[str, Any]]) -> None:
    fields = [
        "item_type",
        "document_id",
        "direction",
        "item_id",
        "term_id",
        "source_term",
        "prescribed_target",
        "source_page",
        "target_page",
        "page",
        "status",
        "loaded_status",
        "prompt_status",
        "raw_status",
        "final_status",
        "decision_diagnosis",
        "observed_target_span",
        "raw_observed_target_span",
        "expected",
        "actual",
        "visible_status",
        "numerator",
        "denominator",
        "evidence",
    ]
    csv_rows = [
        {
            **value,
            "evidence": json.dumps(
                value.get("evidence", {}), ensure_ascii=False, sort_keys=True
            ),
        }
        for value in items
    ]
    _write_csv(audit_dir / "decision_audit_items.csv", csv_rows, fields)
    write_jsonl(audit_dir / "decision_audit_items.jsonl", items)
    lines = [
        "# T5 human decision audit",
        "",
        "Term, page-kind, and drop-cap results are reported separately; they are not combined into one score.",
    ]
    for document_id in sorted({value["document_id"] for value in items}):
        document_items = [
            value for value in items if value["document_id"] == document_id
        ]
        lines.extend(["", f"## {document_id}"])
        file_item = next(
            value for value in document_items if value["item_type"] == "DECISION_FILE"
        )
        lines.extend(
            [
                "",
                f"Decision file: **{file_item['status']}**; current SHA-256 "
                f"`{file_item['expected']}`; hitl_apply SHA-256 `{file_item['actual']}`.",
            ]
        )
        for item_type, title in (
            ("TERM_OCCURRENCE", "Terms"),
            ("PAGE_KIND", "Page kinds"),
            ("DROP_CAP", "Drop caps"),
        ):
            selected = [
                value for value in document_items if value["item_type"] == item_type
            ]
            lines.extend(["", f"### {title}", ""])
            if not selected:
                lines.append("N_A_NO_DECISION")
                continue
            if item_type == "TERM_OCCURRENCE":
                lines.extend(
                    [
                        "| item | source -> prescribed | page | loaded | prompt | raw | final | diagnosis | observed span |",
                        "|---|---|---:|---|---|---|---|---|---|",
                    ]
                )
                for value in selected:
                    lines.append(
                        f"| {value['item_id']} | {value.get('source_term')} -> "
                        f"{value.get('prescribed_target')} | {_fmt(value.get('source_page'))} | "
                        f"{value.get('loaded_status')} | {value.get('prompt_status')} | "
                        f"{value.get('raw_status')} | {value.get('final_status')} | "
                        f"{value.get('decision_diagnosis')} | "
                        f"{_fmt(value.get('observed_target_span'))} |"
                    )
            else:
                lines.extend(
                    [
                        "| item | expected | actual | structural status | visible status |",
                        "|---|---|---|---|---|",
                    ]
                )
                for value in selected:
                    lines.append(
                        f"| {value['item_id']} | {value.get('expected')} | "
                        f"{_fmt(value.get('actual'))} | {value['status']} | "
                        f"{value.get('visible_status', 'NOT_EVALUABLE')} |"
                    )
    lines.extend(["", "## Category summaries", ""])
    file_items = [value for value in items if value["item_type"] == "DECISION_FILE"]
    term_items = [
        value
        for value in items
        if value["item_type"] == "TERM_OCCURRENCE" and value.get("denominator") == 1
    ]
    page_items = [value for value in items if value["item_type"] == "PAGE_KIND"]
    drop_items = [value for value in items if value["item_type"] == "DROP_CAP"]
    summary_rows = [
        (
            "decision file identity",
            sum(value["numerator"] for value in file_items),
            len(file_items),
        ),
        (
            "term loaded",
            sum(value.get("loaded_status") == "LOADED" for value in term_items),
            len(term_items),
        ),
        (
            "term prompt delivered",
            sum(
                value.get("prompt_status") == "PROMPT_DELIVERED" for value in term_items
            ),
            len(term_items),
        ),
        (
            "term raw strict",
            sum(value.get("raw_status") == "RAW_COMPLIANT" for value in term_items),
            len(term_items),
        ),
        (
            "term final strict",
            sum(value.get("final_status") == "FINAL_COMPLIANT" for value in term_items),
            len(term_items),
        ),
        (
            "term semantic variant",
            sum(
                value.get("decision_diagnosis") == "SEMANTIC_VARIANT"
                for value in term_items
            ),
            len(term_items),
        ),
        (
            "page-kind structural",
            sum(value["status"] == "APPLIED" for value in page_items),
            len(page_items),
        ),
        (
            "page-kind visible",
            sum(value.get("visible_status") == "PRESERVED" for value in page_items),
            len(page_items),
        ),
        (
            "drop-cap structural",
            sum(value["status"] == "APPLIED" for value in drop_items),
            len(drop_items),
        ),
        (
            "drop-cap visible",
            sum(value.get("visible_status") == "COMPLIANT" for value in drop_items),
            len(drop_items),
        ),
    ]
    lines.extend(
        ["| category | numerator | denominator | rate |", "|---|---:|---:|---:|"]
    )
    for name, numerator, denominator in summary_rows:
        lines.append(
            f"| {name} | {numerator} | {denominator} | {_fmt(_score(numerator, denominator))} |"
        )
    (audit_dir / "decision_audit_T5.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def _scored_atomic(path: Path) -> dict[tuple[str, str, str], dict[str, Any]]:
    return {
        (
            str(value["document_id"]),
            str(value["metric_id"]),
            str(value["item_id"]),
        ): value
        for value in read_jsonl(path)
        if value.get("status") == "SCORED"
    }


def _atomic_comparison_items(
    run_dir: Path,
    manifest: dict[str, Any],
    pair_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    direction_by_document = {
        str(value["sample_id"]): _direction(value.get("direction"))
        for value in manifest["documents"]
    }
    t5 = _scored_atomic(run_dir / "final/metric_ledger.jsonl")
    baseline = _scored_atomic(run_dir / "baseline_reference/metric_ledger.jsonl")
    items: list[dict[str, Any]] = []
    for metric_id, (unit, higher) in _PUBLIC_METRICS.items():
        keys = sorted(key for key in set(t5) & set(baseline) if key[1] == metric_id)
        for document_id, _, item_id in keys:
            items.append(
                {
                    "document_id": document_id,
                    "direction": direction_by_document[document_id],
                    "metric_id": metric_id,
                    "unit": unit,
                    "item_id": item_id,
                    "T5_value": float(t5[(document_id, metric_id, item_id)]["value"]),
                    "baseline_value": float(
                        baseline[(document_id, metric_id, item_id)]["value"]
                    ),
                    "higher_is_better": higher,
                }
            )
    mapping = {
        (value["document_id"], value["chain_id"]): value
        for value in _read_csv(run_dir / "baseline_same_seams/paired_items.csv")
    }
    for (document_id, chain_id), value in sorted(mapping.items()):
        for name, higher in _MQM_METRICS.items():
            items.append(
                {
                    "document_id": document_id,
                    "direction": direction_by_document[document_id],
                    "metric_id": f"mqm.same_seam.{name}",
                    "unit": "paired_chain",
                    "item_id": chain_id,
                    "T5_value": float(value[f"t5_{name}"]),
                    "baseline_value": float(value[f"baseline_{name}"]),
                    "higher_is_better": higher,
                }
            )
    for value in pair_rows:
        if not value["paired_scorable"]:
            continue
        items.append(
            {
                "document_id": value["document_id"],
                "direction": value["direction"],
                "metric_id": "ltcr.cross_page",
                "unit": "paired_cross_page_occurrence_pair",
                "item_id": value["pair_id"],
                "T5_value": float(value["T5_consistent"]),
                "baseline_value": float(value["baseline_consistent"]),
                "higher_is_better": True,
            }
        )
    return items


def _unsupported_decision_rows(
    items: list[dict[str, Any]], manifest: dict[str, Any]
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    metric_specs = {
        "decision.term.loaded": ("source_occurrence", "loaded_status", "LOADED"),
        "decision.term.prompt": (
            "source_occurrence",
            "prompt_status",
            "PROMPT_DELIVERED",
        ),
        "decision.term.raw_strict": (
            "source_occurrence",
            "raw_status",
            "RAW_COMPLIANT",
        ),
        "decision.term.final_strict": (
            "source_occurrence",
            "final_status",
            "FINAL_COMPLIANT",
        ),
        "decision.page_kind.structural": (
            "human_decision_item",
            "status",
            "APPLIED",
        ),
        "decision.page_kind.visible": (
            "human_decision_item",
            "visible_status",
            "PRESERVED",
        ),
        "decision.drop_cap.structural": (
            "human_decision_item",
            "status",
            "APPLIED",
        ),
        "decision.drop_cap.visible": (
            "human_decision_item",
            "visible_status",
            "COMPLIANT",
        ),
    }
    for document in manifest["documents"]:
        document_id = str(document["sample_id"])
        direction = _direction(document.get("direction"))
        for metric_id, (unit, field, expected) in metric_specs.items():
            if metric_id.startswith("decision.term"):
                selected = [
                    value
                    for value in items
                    if value["document_id"] == document_id
                    and value["item_type"] == "TERM_OCCURRENCE"
                    and value.get("denominator") == 1
                ]
            elif metric_id.startswith("decision.page_kind"):
                selected = [
                    value
                    for value in items
                    if value["document_id"] == document_id
                    and value["item_type"] == "PAGE_KIND"
                ]
            else:
                selected = [
                    value
                    for value in items
                    if value["document_id"] == document_id
                    and value["item_type"] == "DROP_CAP"
                ]
            result.append(
                {
                    "document_id": document_id,
                    "direction": direction,
                    "metric_id": metric_id,
                    "unit": unit,
                    "status": _NA if selected else "N_A_NO_DECISION",
                    "T5_numerator": sum(
                        value.get(field) == expected for value in selected
                    ),
                    "T5_denominator": len(selected),
                    "T5_score": _score(
                        sum(value.get(field) == expected for value in selected),
                        len(selected),
                    ),
                    "baseline_numerator": None,
                    "baseline_denominator": None,
                    "baseline_score": None,
                    "paired_units": 0,
                    "delta": None,
                    "win": 0,
                    "tie": 0,
                    "loss": 0,
                    "coverage": None,
                }
            )
    return result


def _comparison_rows(
    run_dir: Path,
    manifest: dict[str, Any],
    pair_rows: list[dict[str, Any]],
    decision_items: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    atomic = _atomic_comparison_items(run_dir, manifest, pair_rows)
    exclude_vlm = bool(read_json(run_dir / "prepare_summary.json").get("exclude_vlm"))
    documents = [str(value["sample_id"]) for value in manifest["documents"]]
    direction_by_document = {
        str(value["sample_id"]): _direction(value.get("direction"))
        for value in manifest["documents"]
    }
    all_metrics = sorted(
        set(_PUBLIC_METRICS)
        | {f"mqm.same_seam.{value}" for value in _MQM_METRICS}
        | {"ltcr.cross_page"}
    )
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for value in atomic:
        grouped[(value["document_id"], value["metric_id"])].append(value)
    document_rows: list[dict[str, Any]] = []
    for document_id in documents:
        for metric_id in all_metrics:
            selected = grouped.get((document_id, metric_id), [])
            unit = (
                selected[0]["unit"]
                if selected
                else _PUBLIC_METRICS.get(metric_id, ("paired_chain", True))[0]
                if metric_id in _PUBLIC_METRICS
                else "paired_cross_page_occurrence_pair"
                if metric_id == "ltcr.cross_page"
                else "paired_chain"
            )
            higher = selected[0]["higher_is_better"] if selected else True
            t5_sum = sum(value["T5_value"] for value in selected)
            baseline_sum = sum(value["baseline_value"] for value in selected)
            denominator = len(selected)
            document_rows.append(
                {
                    "document_id": document_id,
                    "direction": direction_by_document[document_id],
                    "metric_id": metric_id,
                    "unit": unit,
                    "status": "SCORED"
                    if selected
                    else "N_A_EXCLUDED_BY_PLAN"
                    if exclude_vlm and metric_id.startswith("agent_proxy.")
                    else "N_A_NO_CHAIN"
                    if metric_id.startswith("mqm.")
                    else "N_A_NO_PAIRED_ITEM",
                    "T5_numerator": t5_sum if selected else None,
                    "T5_denominator": denominator,
                    "T5_score": _score(t5_sum, denominator),
                    "baseline_numerator": baseline_sum if selected else None,
                    "baseline_denominator": denominator,
                    "baseline_score": _score(baseline_sum, denominator),
                    "paired_units": denominator,
                    "delta": _score(t5_sum, denominator)
                    - _score(baseline_sum, denominator)
                    if selected
                    else None,
                    "win": sum(
                        (value["T5_value"] > value["baseline_value"])
                        if higher
                        else (value["T5_value"] < value["baseline_value"])
                        for value in selected
                    ),
                    "tie": sum(
                        value["T5_value"] == value["baseline_value"]
                        for value in selected
                    ),
                    "loss": sum(
                        (value["T5_value"] < value["baseline_value"])
                        if higher
                        else (value["T5_value"] > value["baseline_value"])
                        for value in selected
                    ),
                    "coverage": 1.0 if selected else 0.0,
                }
            )
    existing_t5 = _scored_atomic(run_dir / "final/metric_ledger.jsonl")
    for document_id in documents:
        for metric_id, source_metric in _UNSUPPORTED_EXISTING.items():
            selected = [
                value
                for (doc, metric, _item), value in existing_t5.items()
                if doc == document_id and metric == source_metric
            ]
            numerator = sum(float(value["value"]) for value in selected)
            document_rows.append(
                {
                    "document_id": document_id,
                    "direction": direction_by_document[document_id],
                    "metric_id": metric_id,
                    "unit": "project_specific_item",
                    "status": _NA,
                    "T5_numerator": numerator if selected else None,
                    "T5_denominator": len(selected),
                    "T5_score": _score(numerator, len(selected)),
                    "baseline_numerator": None,
                    "baseline_denominator": None,
                    "baseline_score": None,
                    "paired_units": 0,
                    "delta": None,
                    "win": 0,
                    "tie": 0,
                    "loss": 0,
                    "coverage": None,
                }
            )
    document_rows.extend(_unsupported_decision_rows(decision_items, manifest))
    direction_rows: list[dict[str, Any]] = []
    atomic_by_direction: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for value in atomic:
        atomic_by_direction[(value["direction"], value["metric_id"])].append(value)
    for direction in ("EN_TO_ZH", "ZH_TO_EN"):
        for metric_id in all_metrics:
            selected = atomic_by_direction.get((direction, metric_id), [])
            unit = (
                selected[0]["unit"]
                if selected
                else next(
                    (
                        row["unit"]
                        for row in document_rows
                        if row["metric_id"] == metric_id
                    ),
                    "item",
                )
            )
            higher = selected[0]["higher_is_better"] if selected else True
            t5_sum = sum(value["T5_value"] for value in selected)
            baseline_sum = sum(value["baseline_value"] for value in selected)
            denominator = len(selected)
            direction_rows.append(
                {
                    "direction": direction,
                    "metric_id": metric_id,
                    "unit": unit,
                    "status": "SCORED"
                    if selected
                    else "N_A_EXCLUDED_BY_PLAN"
                    if exclude_vlm and metric_id.startswith("agent_proxy.")
                    else "N_A_NO_PAIRED_ITEM",
                    "T5_numerator": t5_sum if selected else None,
                    "T5_denominator": denominator,
                    "T5_score": _score(t5_sum, denominator),
                    "baseline_numerator": baseline_sum if selected else None,
                    "baseline_denominator": denominator,
                    "baseline_score": _score(baseline_sum, denominator),
                    "paired_units": denominator,
                    "delta": _score(t5_sum, denominator)
                    - _score(baseline_sum, denominator)
                    if selected
                    else None,
                    "win": sum(
                        (value["T5_value"] > value["baseline_value"])
                        if higher
                        else (value["T5_value"] < value["baseline_value"])
                        for value in selected
                    ),
                    "tie": sum(
                        value["T5_value"] == value["baseline_value"]
                        for value in selected
                    ),
                    "loss": sum(
                        (value["T5_value"] < value["baseline_value"])
                        if higher
                        else (value["T5_value"] > value["baseline_value"])
                        for value in selected
                    ),
                    "coverage": 1.0 if selected else 0.0,
                }
            )
        unsupported_metrics = sorted(
            set(_UNSUPPORTED_EXISTING)
            | {
                value["metric_id"]
                for value in document_rows
                if str(value["metric_id"]).startswith("decision.")
            }
        )
        for metric_id in unsupported_metrics:
            selected_docs = [
                value
                for value in document_rows
                if value["direction"] == direction and value["metric_id"] == metric_id
            ]
            t5_numerator = sum(
                float(value["T5_numerator"] or 0) for value in selected_docs
            )
            t5_denominator = sum(
                int(value["T5_denominator"] or 0) for value in selected_docs
            )
            direction_rows.append(
                {
                    "direction": direction,
                    "metric_id": metric_id,
                    "unit": selected_docs[0]["unit"] if selected_docs else "item",
                    "status": _NA,
                    "T5_numerator": t5_numerator,
                    "T5_denominator": t5_denominator,
                    "T5_score": _score(t5_numerator, t5_denominator),
                    "baseline_numerator": None,
                    "baseline_denominator": None,
                    "baseline_score": None,
                    "paired_units": 0,
                    "delta": None,
                    "win": 0,
                    "tie": 0,
                    "loss": 0,
                    "coverage": None,
                }
            )
    return document_rows, direction_rows


def _comparison_reports(
    audit_dir: Path,
    document_rows: list[dict[str, Any]],
    direction_rows: list[dict[str, Any]],
) -> None:
    document_fields = [
        "document_id",
        "direction",
        "metric_id",
        "unit",
        "status",
        "T5_numerator",
        "T5_denominator",
        "T5_score",
        "baseline_numerator",
        "baseline_denominator",
        "baseline_score",
        "paired_units",
        "delta",
        "win",
        "tie",
        "loss",
        "coverage",
    ]
    direction_fields = [value for value in document_fields if value != "document_id"]
    _write_csv(audit_dir / "comparison_by_document.csv", document_rows, document_fields)
    _write_csv(
        audit_dir / "comparison_by_direction.csv",
        direction_rows,
        direction_fields,
    )
    lines = [
        "# T5 vs baseline by document",
        "",
        "Scores use paired atomic items. Unsupported project-only metrics retain a typed N/A and do not receive a synthetic delta.",
    ]
    for document_id in sorted({value["document_id"] for value in document_rows}):
        lines.extend(
            [
                "",
                f"## {document_id}",
                "",
                "| metric | unit | status | T5 n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |",
                "|---|---|---|---|---|---:|---:|---:|---:|",
            ]
        )
        for row in [
            value for value in document_rows if value["document_id"] == document_id
        ]:
            lines.append(
                f"| {row['metric_id']} | {row['unit']} | {row['status']} | "
                f"{_fmt(row['T5_numerator'])}/{_fmt(row['T5_denominator'])}/{_fmt(row['T5_score'])} | "
                f"{_fmt(row['baseline_numerator'])}/{_fmt(row['baseline_denominator'])}/{_fmt(row['baseline_score'])} | "
                f"{row['paired_units']} | {_fmt(row['delta'])} | "
                f"{row['win']}/{row['tie']}/{row['loss']} | {_fmt(row['coverage'])} |"
            )
    (audit_dir / "comparison_by_document.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    lines = [
        "# T5 vs baseline by translation direction",
        "",
        "Each score is recomputed directly from atomic page, fixed-element, paired-chain, or cross-page-pair units; document means are never averaged.",
    ]
    for direction in ("EN_TO_ZH", "ZH_TO_EN"):
        lines.extend(
            [
                "",
                f"## {direction}",
                "",
                "| metric | unit | status | T5 n/d/score | baseline n/d/score | paired denominator | delta | coverage |",
                "|---|---|---|---|---|---:|---:|---:|",
            ]
        )
        for row in [
            value for value in direction_rows if value["direction"] == direction
        ]:
            lines.append(
                f"| {row['metric_id']} | {row['unit']} | {row['status']} | "
                f"{_fmt(row['T5_numerator'])}/{_fmt(row['T5_denominator'])}/{_fmt(row['T5_score'])} | "
                f"{_fmt(row['baseline_numerator'])}/{_fmt(row['baseline_denominator'])}/{_fmt(row['baseline_score'])} | "
                f"{row['paired_units']} | {_fmt(row['delta'])} | {_fmt(row['coverage'])} |"
            )
    (audit_dir / "comparison_by_direction.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def _append_final_report(
    run_dir: Path,
    document_rows: list[dict[str, Any]],
    decision_items: list[dict[str, Any]],
) -> None:
    path = run_dir / "final/evaluation_report.md"
    text = path.read_text(encoding="utf-8")
    start = "<!-- term-audit:start -->"
    end = "<!-- term-audit:end -->"
    if start in text and end in text:
        text = text.split(start, 1)[0].rstrip() + "\n"
    corpus_rows = [
        value for value in document_rows if value["metric_id"] == "ltcr.cross_page"
    ]
    paired = sum(int(value["paired_units"]) for value in corpus_rows)
    t5_num = sum(float(value["T5_numerator"] or 0) for value in corpus_rows)
    base_num = sum(float(value["baseline_numerator"] or 0) for value in corpus_rows)
    files = [value for value in decision_items if value["item_type"] == "DECISION_FILE"]
    final_terms = [
        value
        for value in decision_items
        if value["item_type"] == "TERM_OCCURRENCE" and value.get("denominator") == 1
    ]
    block = [
        "",
        start,
        "## Cross-page terminology and decision audit",
        "",
        "- [Cross-page LTCR and paired comparison](../term_audit/summary.md)",
        "- [T5 human decision audit](../term_audit/decision_audit_T5.md)",
        "",
        "| paired LTCR pairs | T5 LTCR | baseline LTCR | delta | decision identity | final strict terms |",
        "|---:|---:|---:|---:|---:|---:|",
        f"| {paired} | {_fmt(_score(t5_num, paired))} | {_fmt(_score(base_num, paired))} | "
        f"{_fmt((_score(t5_num, paired) - _score(base_num, paired)) if paired else None)} | "
        f"{sum(value['numerator'] for value in files)}/{len(files)} | "
        f"{sum(value.get('final_status') == 'FINAL_COMPLIANT' for value in final_terms)}/{len(final_terms)} |",
        end,
    ]
    path.write_text(text.rstrip() + "\n" + "\n".join(block) + "\n", encoding="utf-8")


def _summary(
    audit_dir: Path,
    provenance: dict[str, Any],
    pair_rows: list[dict[str, Any]],
    decision_items: list[dict[str, Any]],
    *,
    project_label: str = "T5",
    direction_detail: str = "comparison_by_direction.md",
) -> None:
    paired = [value for value in pair_rows if value["paired_scorable"]]
    t5_num = sum(int(value["T5_consistent"]) for value in paired)
    baseline_num = sum(int(value["baseline_consistent"]) for value in paired)
    files = [value for value in decision_items if value["item_type"] == "DECISION_FILE"]
    terms = [
        value
        for value in decision_items
        if value["item_type"] == "TERM_OCCURRENCE" and value.get("denominator") == 1
    ]
    page_items = [
        value for value in decision_items if value["item_type"] == "PAGE_KIND"
    ]
    drop_items = [value for value in decision_items if value["item_type"] == "DROP_CAP"]
    ltcr_report = f"ltcr_{project_label}_vs_baseline.md"
    decision_report = f"decision_audit_{project_label}.md"
    lines = [
        f"# {project_label} term audit summary",
        "",
        f"Current freeze: {provenance['counts']['terms']} human terms, "
        f"{provenance['counts']['occurrences']} source occurrences, and "
        f"{provenance['counts']['pairs']} cross-page source pairs.",
        "",
        "## Paired LTCR",
        "",
        f"On the {len(paired)} pairs scorable in both arms, {project_label} LTCR is "
        f"{_fmt(_score(t5_num, len(paired)))}, baseline LTCR is "
        f"{_fmt(_score(baseline_num, len(paired)))}, and delta is "
        f"{_fmt((_score(t5_num, len(paired)) - _score(baseline_num, len(paired))) if paired else None)}. "
        f"Pair-level W/T/L is {sum(value['paired_outcome'] == 'WIN' for value in paired)}/"
        f"{sum(value['paired_outcome'] == 'TIE' for value in paired)}/"
        f"{sum(value['paired_outcome'] == 'LOSS' for value in paired)}.",
        "",
        "## Decision audit",
        "",
        "| category | result |",
        "|---|---:|",
        f"| decision file identity | {sum(value['numerator'] for value in files)}/{len(files)} |",
        f"| term final strict | {sum(value.get('final_status') == 'FINAL_COMPLIANT' for value in terms)}/{len(terms)} |",
        f"| term semantic variant | {sum(value.get('decision_diagnosis') == 'SEMANTIC_VARIANT' for value in terms)}/{len(terms)} |",
        f"| page-kind structural | {sum(value['status'] == 'APPLIED' for value in page_items)}/{len(page_items)} |",
        f"| page-kind visible | {sum(value.get('visible_status') == 'PRESERVED' for value in page_items)}/{len(page_items)} |",
        f"| drop-cap structural | {sum(value['status'] == 'APPLIED' for value in drop_items)}/{len(drop_items)} |",
        f"| drop-cap visible | {sum(value.get('visible_status') == 'COMPLIANT' for value in drop_items)}/{len(drop_items)} |",
        "",
        "## Direction accounting",
        "",
        "All direction rows are direct atomic-unit aggregates. See "
        f"[the paired comparison]({direction_detail}) for unit and "
        "paired-denominator details.",
        "",
        f"Detailed evidence: [LTCR]({ltcr_report}) and [decision audit]({decision_report}).",
    ]
    (audit_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def finalize(run_dir: Path) -> dict[str, Any]:
    root = repo_root(run_dir)
    run_dir = run_dir.resolve()
    audit_dir = run_dir / "term_audit"
    manifest = read_json(run_dir / "input_manifest.json")
    is_single = is_single_publication_profile(manifest)
    label = run_label(manifest)
    universe = read_json(audit_dir / "source_term_universe.json")
    occurrences = read_jsonl(audit_dir / "source_occurrences.jsonl")
    pairs = read_jsonl(audit_dir / "cross_page_pair_universe.jsonl")
    t5_rows = read_jsonl(audit_dir / "occurrence_alignment_T5.jsonl")
    baseline_rows = read_jsonl(audit_dir / "occurrence_alignment_baseline.jsonl")
    nonterminal = [
        value
        for value in [*t5_rows, *baseline_rows]
        if value.get("status") not in {"ALIGNED", "OMITTED", "NOT_SCORABLE"}
    ]
    if nonterminal:
        raise ValueError(f"term audit has {len(nonterminal)} non-terminal alignments")
    pair_rows, _term_rows, _document_ltcr = _ltcr_outputs(
        audit_dir,
        manifest,
        universe["terms"],
        occurrences,
        pairs,
        t5_rows,
        baseline_rows,
    )
    decision_items = _decision_items(
        run_dir, root, manifest, universe, occurrences, t5_rows
    )
    _decision_reports(audit_dir, decision_items)
    if is_single:
        legacy_decision = audit_dir / "decision_audit_T5.md"
        decision_text = legacy_decision.read_text(encoding="utf-8")
        (audit_dir / f"decision_audit_{label}.md").write_text(
            decision_text.replace("T5 human", f"{label} project human"),
            encoding="utf-8",
        )
        legacy_decision.unlink()
        legacy_ltcr = audit_dir / "ltcr_T5_vs_baseline.md"
        (audit_dir / f"ltcr_{label}_vs_baseline.md").write_text(
            legacy_ltcr.read_text(encoding="utf-8").replace("T5", label),
            encoding="utf-8",
        )
        legacy_ltcr.unlink()
        occurrence_text = (audit_dir / "ltcr_occurrences_detailed.csv").read_text(
            encoding="utf-8"
        )
        (audit_dir / "term_occurrences_detailed.csv").write_text(
            occurrence_text,
            encoding="utf-8",
        )
        provenance = read_json(audit_dir / "provenance.json")
        provenance["status"] = "FINALIZED"
        provenance["final_counts"] = {
            "pair_rows": len(pair_rows),
            "paired_scorable": sum(value["paired_scorable"] for value in pair_rows),
            "decision_items": len(decision_items),
            "comparison_document_rows": 0,
            "comparison_direction_rows": 0,
            "comparison_deferred_to": "evaluation.harness.single_publication_report",
        }
        from . import write_json

        write_json(audit_dir / "provenance.json", provenance)
        _summary(
            audit_dir,
            provenance,
            pair_rows,
            decision_items,
            project_label=label,
            direction_detail=f"../../comparison/{label}_project_vs_baseline.md",
        )
        return {"status": "PASS", **provenance["final_counts"]}
    document_rows, direction_rows = _comparison_rows(
        run_dir, manifest, pair_rows, decision_items
    )
    _comparison_reports(audit_dir, document_rows, direction_rows)
    provenance = read_json(audit_dir / "provenance.json")
    provenance["status"] = "FINALIZED"
    provenance["final_counts"] = {
        "pair_rows": len(pair_rows),
        "paired_scorable": sum(value["paired_scorable"] for value in pair_rows),
        "decision_items": len(decision_items),
        "comparison_document_rows": len(document_rows),
        "comparison_direction_rows": len(direction_rows),
    }
    from . import write_json

    write_json(audit_dir / "provenance.json", provenance)
    _append_final_report(run_dir, document_rows, decision_items)
    _summary(audit_dir, provenance, pair_rows, decision_items)
    errors = validate_outputs(run_dir)
    if errors:
        raise ValueError("term audit validation failed: " + "; ".join(errors))
    return {"status": "PASS", **provenance["final_counts"]}


__all__ = ["finalize"]

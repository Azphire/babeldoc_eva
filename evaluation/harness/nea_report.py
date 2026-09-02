"""Manifest-driven single-publication project/baseline reports."""

from __future__ import annotations

import csv
import json
from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluation.e01.aggregate import aggregate_results
from evaluation.e01.terminology import normalize_term_text

from . import atomic_result
from . import read_json
from . import read_jsonl
from . import write_jsonl
from .manifest import repo_root
from .manifest import run_label
from .mqm_input import build_judge_input
from .t5_report import write_page_details
from .term_audit import _tracking_records
from .term_audit import normalize_observed

PUBLIC_METRICS: dict[str, tuple[str, bool]] = {
    "layout.reference_free_overlap": ("page", False),
    "layout.reference_free_alignment": ("page", False),
    "layout.fixed_image_iou": ("matched_fixed_element", True),
    "conservation.fixed_asset_presence": ("matched_fixed_element", True),
    "layout.fixed_asset_position": ("matched_fixed_element", True),
    "agent_proxy.page_visual.layout_quality": ("page", True),
    "text_layer.searchable": ("page", True),
    "text_layer.selectable": ("page", True),
}
MQM_METRICS: dict[str, bool] = {
    "adequacy": True,
    "fluency": True,
    "coherence": True,
    "penalty": False,
    "omission": False,
    "duplication": False,
    "boundary_break": False,
}


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_csv(
    path: Path, rows: list[dict[str, Any]], fields: list[str] | None = None
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    names = fields or (list(rows[0]) if rows else ["status"])
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=names, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _copy_text(source: Path, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return float(int(value))
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(value)
        except ValueError:
            return None
    return None


def _fmt(value: Any) -> str:
    number = _number(value)
    if number is not None:
        return f"{number:.6f}".rstrip("0").rstrip(".")
    if value in (None, ""):
        return "N/A"
    return str(value).replace("|", "\\|").replace("\n", " ")


def _score(numerator: float, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _outcome(project: float | None, baseline: float | None, higher: bool) -> str:
    if project is None or baseline is None:
        return "N_A"
    if abs(project - baseline) <= 1e-12:
        return "TIE"
    return "WIN" if ((project > baseline) == higher) else "LOSS"


def _record(
    records: list[dict[str, Any]], pointer: dict[str, Any] | None
) -> dict[str, Any] | None:
    if not isinstance(pointer, dict):
        return None
    selected = [
        value
        for value in records
        if value.get("group") == pointer.get("group")
        and value.get("group_page") == pointer.get("group_page")
        and value.get("index") == pointer.get("index")
    ]
    return selected[0] if len(selected) == 1 else None


def _prompt_delivered(record: dict[str, Any] | None, source: str, target: str) -> bool:
    source_normalized = normalize_term_text(source, english=True)
    target_normalized = normalize_term_text(target)
    return any(
        source_normalized
        in normalize_term_text(str(value.get("input", "")), english=True)
        and target_normalized in normalize_term_text(str(value.get("input", "")))
        for value in (record or {}).get("llm_translate_trackers", [])
    )


def _term_rows(
    run_dir: Path, baseline_runtime: dict[str, Any]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    audit_dir = run_dir / "term_audit"
    universe = read_json(audit_dir / "source_term_universe.json")
    terms = {value["term_id"]: value for value in universe["terms"]}
    occurrences = read_jsonl(audit_dir / "source_occurrences.jsonl")
    project = {
        value["occurrence_id"]: value
        for value in read_jsonl(audit_dir / "occurrence_alignment_T5.jsonl")
    }
    baseline = {
        value["occurrence_id"]: value
        for value in read_jsonl(audit_dir / "occurrence_alignment_baseline.jsonl")
    }
    decision_items = {
        value["item_id"]: value
        for value in _read_csv(audit_dir / "decision_audit_items.csv")
        if value.get("item_type") == "TERM_OCCURRENCE"
    }
    manifest = read_json(run_dir / "input_manifest.json")
    project_tracking_path = Path(
        manifest["documents"][0]["sidecars"]["translate_tracking"]["path"]
    )
    root = repo_root(run_dir)
    if not project_tracking_path.is_absolute():
        project_tracking_path = root / project_tracking_path
    project_records = _tracking_records(read_json(project_tracking_path))
    baseline_sample = baseline_runtime["samples"][0]
    baseline_tracking_path = Path(baseline_sample["tracking_sidecars"][0])
    if not baseline_tracking_path.is_absolute():
        baseline_tracking_path = root / baseline_tracking_path
    baseline_records = _tracking_records(read_json(baseline_tracking_path))
    rows: list[dict[str, Any]] = []
    project_rows: list[dict[str, Any]] = []
    baseline_rows: list[dict[str, Any]] = []
    for occurrence in occurrences:
        occurrence_id = str(occurrence["occurrence_id"])
        term = terms[occurrence["term_id"]]
        project_alignment = project[occurrence_id]
        baseline_alignment = baseline[occurrence_id]
        project_record = _record(
            project_records,
            project_alignment.get("alignment_provenance", {}).get("tracking_record"),
        )
        baseline_record = _record(
            baseline_records,
            baseline_alignment.get("alignment_provenance", {}).get("tracking_record"),
        )
        prescribed = str(term["prescribed_target"])
        direction = str(occurrence["direction"])
        prescribed_norm = normalize_observed(prescribed, direction)
        decision = decision_items.get(occurrence_id, {})
        values: dict[str, dict[str, Any]] = {}
        for arm, alignment, record, loaded in (
            (
                "project",
                project_alignment,
                project_record,
                decision.get("loaded_status") == "LOADED",
            ),
            ("baseline", baseline_alignment, baseline_record, True),
        ):
            raw = str((record or {}).get("output", ""))
            observed = alignment.get("observed_target_span")
            values[arm] = {
                "loader_delivery": int(loaded),
                "prompt_delivery": int(
                    _prompt_delivered(record, term["source_term"], prescribed)
                ),
                "raw_strict_compliance": int(
                    bool(prescribed_norm)
                    and prescribed_norm in normalize_term_text(raw)
                ),
                "final_strict_compliance": int(
                    alignment.get("status") == "ALIGNED"
                    and normalize_observed(observed, direction) == prescribed_norm
                ),
                "status": alignment.get("status"),
                "observed_target_span": observed,
                "raw_output": raw,
                "diagnosis": alignment.get("decision_diagnosis"),
                "alignment_method": alignment.get("alignment_method"),
            }
        row = {
            "document_id": occurrence["document_id"],
            "direction": occurrence["direction"],
            "term_id": occurrence["term_id"],
            "source_term": term["source_term"],
            "prescribed_target": prescribed,
            "occurrence_id": occurrence_id,
            "source_page": occurrence["source_page"],
            "source_context": occurrence["source_context"],
            **{
                f"{arm}_{field}": value
                for arm, arm_values in values.items()
                for field, value in arm_values.items()
            },
        }
        rows.append(row)
        project_rows.append(
            {
                key: value
                for key, value in row.items()
                if not key.startswith("baseline_")
            }
        )
        baseline_rows.append(
            {
                key.replace("baseline_", "", 1)
                if key.startswith("baseline_")
                else key: value
                for key, value in row.items()
                if not key.startswith("project_")
            }
        )
    return rows, project_rows, baseline_rows


def _baseline_diagnostics(
    term_rows: list[dict[str, Any]], baseline_ledger: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    metric_fields = {
        "diag.upstream_user_glossary_loader_delivery": "baseline_loader_delivery",
        "diag.upstream_user_glossary_prompt_delivery": "baseline_prompt_delivery",
        "diag.upstream_user_glossary_raw_strict_compliance": "baseline_raw_strict_compliance",
        "diag.upstream_user_glossary_final_pdf_strict_compliance": "baseline_final_strict_compliance",
    }
    existing = {
        (value.get("metric_id"), value.get("item_id")) for value in baseline_ledger
    }
    additions: list[dict[str, Any]] = []
    for row in term_rows:
        for metric_id, field in metric_fields.items():
            if (metric_id, row["occurrence_id"]) in existing:
                continue
            additions.append(
                atomic_result(
                    metric_id,
                    "baseline_reference",
                    row["document_id"],
                    row["occurrence_id"],
                    "SCORED",
                    row[field],
                    evidence={
                        "unit": "source_occurrence",
                        "source_term": row["source_term"],
                        "prescribed_target": row["prescribed_target"],
                    },
                )
            )
    return additions


def _page_pairs(
    project_rows: list[dict[str, Any]], baseline_rows: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    baseline = {
        (str(value["document_id"]), int(value["page"])): value
        for value in baseline_rows
    }
    definitions = (
        ("overlap", "reference_free_overlap", False),
        ("alignment", "reference_free_alignment", False),
        ("fixed_iou", "fixed_mean_iou", True),
        ("page_visual", "layout_quality", True),
        ("searchable", "text_searchable", True),
        ("selectable", "text_selectable", True),
    )
    rows: list[dict[str, Any]] = []
    for current in project_rows:
        key = (str(current["document_id"]), int(current["page"]))
        other = baseline[key]
        row: dict[str, Any] = {
            "document_id": key[0],
            "page": key[1],
            "project_visible_defects": json.dumps(
                {
                    name: current[name]
                    for name in (
                        "abnormal_whitespace",
                        "fragments",
                        "overflow",
                        "visible_overlap",
                    )
                },
                ensure_ascii=False,
                sort_keys=True,
            ),
            "baseline_visible_defects": json.dumps(
                {
                    name: other[name]
                    for name in (
                        "abnormal_whitespace",
                        "fragments",
                        "overflow",
                        "visible_overlap",
                    )
                },
                ensure_ascii=False,
                sort_keys=True,
            ),
        }
        for label, field, higher in definitions:
            project_value = _number(current[field])
            baseline_value = _number(other[field])
            row[f"project_{label}"] = project_value
            row[f"baseline_{label}"] = baseline_value
            row[f"delta_project_minus_baseline_{label}"] = (
                project_value - baseline_value
                if project_value is not None and baseline_value is not None
                else None
            )
            row[f"project_outcome_{label}"] = _outcome(
                project_value, baseline_value, higher
            )
        rows.append(row)
    return rows


def _mqm_pairs(run_dir: Path) -> list[dict[str, Any]]:
    source = _read_csv(run_dir / "baseline_same_seams/paired_items.csv")
    arm_key = str(
        read_json(run_dir / "baseline_same_seams/summary.json").get(
            "arm_key", "project"
        )
    )
    rows: list[dict[str, Any]] = []
    for value in source:
        row: dict[str, Any] = {
            "document_id": value["document_id"],
            "chain_id": value["chain_id"],
            "boundary_kind": value["boundary_kind"],
            "member_count": value["member_count"],
            "baseline_packet_id": value["baseline_packet_id"],
            "project_packet_id": value.get(f"{arm_key}_packet_id"),
        }
        for metric in MQM_METRICS:
            row[f"baseline_{metric}"] = value[f"baseline_{metric}"]
            row[f"project_{metric}"] = value[f"{arm_key}_{metric}"]
            row[f"delta_{metric}"] = value[f"delta_{metric}"]
        rows.append(row)
    return rows


def _ltcr_pairs(run_dir: Path) -> list[dict[str, Any]]:
    rows = _read_csv(run_dir / "term_audit/ltcr_pairs_detailed.csv")
    return [
        {key.replace("T5_", "project_"): value for key, value in row.items()}
        for row in rows
    ]


def _paired_atomic(
    project_ledger: list[dict[str, Any]], baseline_ledger: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    project = {
        (value["document_id"], value["metric_id"], value["item_id"]): value
        for value in project_ledger
        if value.get("status") == "SCORED" and value.get("value") is not None
    }
    baseline = {
        (value["document_id"], value["metric_id"], value["item_id"]): value
        for value in baseline_ledger
        if value.get("status") == "SCORED" and value.get("value") is not None
    }
    rows: list[dict[str, Any]] = []
    for metric_id, (unit, higher) in PUBLIC_METRICS.items():
        for key in sorted(set(project) & set(baseline)):
            if key[1] != metric_id:
                continue
            rows.append(
                {
                    "metric_id": metric_id,
                    "unit": unit,
                    "item_id": key[2],
                    "project_value": float(project[key]["value"]),
                    "baseline_value": float(baseline[key]["value"]),
                    "higher_is_better": higher,
                }
            )
    return rows


def _metric_summary(
    project_ledger: list[dict[str, Any]],
    baseline_ledger: list[dict[str, Any]],
    mqm_rows: list[dict[str, Any]],
    term_rows: list[dict[str, Any]],
    ltcr_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    atomic = _paired_atomic(project_ledger, baseline_ledger)
    for row in mqm_rows:
        for metric, higher in MQM_METRICS.items():
            atomic.append(
                {
                    "metric_id": f"mqm.same_seam.{metric}",
                    "unit": "project_defined_chain",
                    "item_id": row["chain_id"],
                    "project_value": float(row[f"project_{metric}"]),
                    "baseline_value": float(row[f"baseline_{metric}"]),
                    "higher_is_better": higher,
                }
            )
    for row in term_rows:
        for name in (
            "loader_delivery",
            "prompt_delivery",
            "raw_strict_compliance",
            "final_strict_compliance",
        ):
            atomic.append(
                {
                    "metric_id": f"term.{name}",
                    "unit": "source_occurrence",
                    "item_id": row["occurrence_id"],
                    "project_value": float(row[f"project_{name}"]),
                    "baseline_value": float(row[f"baseline_{name}"]),
                    "higher_is_better": True,
                }
            )
    for row in ltcr_rows:
        if str(row.get("paired_scorable", "")).lower() != "true":
            continue
        atomic.append(
            {
                "metric_id": "ltcr.cross_page",
                "unit": "cross_page_occurrence_pair",
                "item_id": row["pair_id"],
                "project_value": float(row["project_consistent"]),
                "baseline_value": float(row["baseline_consistent"]),
                "higher_is_better": True,
            }
        )
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in atomic:
        grouped[row["metric_id"]].append(row)
    rows: list[dict[str, Any]] = []
    for metric_id, values in sorted(grouped.items()):
        project_numerator = sum(value["project_value"] for value in values)
        baseline_numerator = sum(value["baseline_value"] for value in values)
        denominator = len(values)
        higher = values[0]["higher_is_better"]
        outcomes = Counter(
            _outcome(value["project_value"], value["baseline_value"], higher)
            for value in values
        )
        rows.append(
            {
                "metric_id": metric_id,
                "unit": values[0]["unit"],
                "status": "SCORED",
                "project_numerator": project_numerator,
                "project_denominator": denominator,
                "project_score": _score(project_numerator, denominator),
                "baseline_numerator": baseline_numerator,
                "baseline_denominator": denominator,
                "baseline_score": _score(baseline_numerator, denominator),
                "paired_items": denominator,
                "coverage": 1.0,
                "delta_project_minus_baseline": _score(
                    project_numerator - baseline_numerator, denominator
                ),
                "win": outcomes["WIN"],
                "tie": outcomes["TIE"],
                "loss": outcomes["LOSS"],
            }
        )
    project_only = sorted(
        {
            value["metric_id"]
            for value in project_ledger
            if str(value["metric_id"]).startswith("project_trace.")
        }
    )
    for metric_id in project_only:
        scored = [
            value
            for value in project_ledger
            if value["metric_id"] == metric_id
            and value.get("status") == "SCORED"
            and value.get("value") is not None
        ]
        rows.append(
            {
                "metric_id": metric_id,
                "unit": "project_specific_item",
                "status": "N_A_UNSUPPORTED",
                "project_numerator": sum(float(value["value"]) for value in scored),
                "project_denominator": len(scored),
                "project_score": _score(
                    sum(float(value["value"]) for value in scored), len(scored)
                ),
                "baseline_numerator": None,
                "baseline_denominator": None,
                "baseline_score": None,
                "paired_items": 0,
                "coverage": None,
                "delta_project_minus_baseline": None,
                "win": 0,
                "tie": 0,
                "loss": 0,
            }
        )
    return rows


def _failures(
    project_ledger: list[dict[str, Any]],
    baseline_ledger: list[dict[str, Any]],
    run_dir: Path,
    term_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for arm, ledger in (("project", project_ledger), ("baseline", baseline_ledger)):
        for value in ledger:
            if value.get("status") == "SCORED":
                continue
            rows.append(
                {
                    "arm": arm,
                    "family": "metric",
                    "item_id": value.get("item_id"),
                    "metric_id": value.get("metric_id"),
                    "status": value.get("status"),
                    "reason": value.get("reason"),
                }
            )
    for value in read_jsonl(run_dir / "baseline_same_seams/mapping.jsonl"):
        if value.get("status") != "MAPPED":
            rows.append(
                {
                    "arm": "baseline",
                    "family": "mqm_mapping",
                    "item_id": f"{value.get('chain_id')}:{value.get('role')}",
                    "metric_id": "mqm.same_seam",
                    "status": value.get("status"),
                    "reason": value.get("reason"),
                }
            )
    for value in term_rows:
        for arm in ("project", "baseline"):
            if value[f"{arm}_status"] != "ALIGNED":
                rows.append(
                    {
                        "arm": arm,
                        "family": "term_alignment",
                        "item_id": value["occurrence_id"],
                        "metric_id": "term.final_strict_compliance",
                        "status": value[f"{arm}_status"],
                        "reason": value[f"{arm}_diagnosis"],
                    }
                )
    return rows


def _errors_text(value: dict[str, Any]) -> str:
    errors = value.get("errors") or []
    return (
        "; ".join(
            f"{item.get('type')}/{item.get('severity')}: {item.get('evidence')}"
            for item in errors
        )
        or "none"
    )


def _mqm_sections(run_dir: Path) -> list[str]:
    arm_packets = {
        value["packet_id"]: value
        for value in (
            read_json(path)
            for path in sorted((run_dir / "automated_judge/packets").glob("*.json"))
        )
    }
    baseline_packets = {
        value["packet_id"]: value
        for value in (
            read_json(path)
            for path in sorted((run_dir / "baseline_same_seams/packets").glob("*.json"))
        )
    }
    project_results = {
        value["packet_id"]: value
        for value in read_jsonl(run_dir / "automated_judge/item_results.jsonl")
    }
    baseline_results = {
        value["packet_id"]: value
        for value in read_jsonl(run_dir / "baseline_same_seams/item_results.jsonl")
    }
    summary = read_json(run_dir / "baseline_same_seams/summary.json")
    arm_key = str(summary.get("arm_key", "project"))
    sections: list[str] = []
    for binding in summary["chain_bindings"]:
        project_id = binding[f"{arm_key}_packet_id"]
        project_packet = arm_packets[project_id]
        project_result = project_results[project_id]
        source = build_judge_input(project_packet)["source_text"]
        project_target = build_judge_input(project_packet)["translation_text"]
        baseline_id = binding.get("baseline_packet_id")
        if baseline_id:
            baseline_packet = baseline_packets[baseline_id]
            baseline_result = baseline_results[baseline_id]
            baseline_target = build_judge_input(baseline_packet)["translation_text"]
        else:
            baseline_result = {
                "terminal_status": "UNMAPPED",
                **dict.fromkeys(MQM_METRICS),
                "errors": [],
            }
            baseline_target = "N_A_UNMAPPED"
        score_lines = " / ".join(
            f"{name}: project={project_result.get(name)}, baseline={baseline_result.get(name)}"
            for name in MQM_METRICS
        )
        sections.extend(
            [
                f"### {binding['chain_id']} / {binding['boundary_kind']}",
                "",
                f"Source refs: {' → '.join(binding['ordered_source_refs'])}",
                "",
                "完整原文：",
                "",
                "> " + source.replace("\n", "\n> "),
                "",
                "project 完整拼接译文：",
                "",
                "> " + project_target.replace("\n", "\n> "),
                "",
                "baseline 完整拼接译文：",
                "",
                "> " + baseline_target.replace("\n", "\n> "),
                "",
                f"Scores — {score_lines}.",
                "",
                f"Project errors: {_errors_text(project_result)}",
                "",
                f"Baseline errors: {_errors_text(baseline_result)}",
                "",
            ]
        )
    return sections


def _report(
    run_dir: Path,
    baseline_runtime: dict[str, Any],
    page_rows: list[dict[str, Any]],
    term_rows: list[dict[str, Any]],
    ltcr_rows: list[dict[str, Any]],
    metric_rows: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> str:
    manifest = read_json(run_dir / "input_manifest.json")
    label = run_label(manifest)
    document = manifest["documents"][0]
    baseline = baseline_runtime["samples"][0]
    provenance = read_json(run_dir / "automated_judge/provenance.json")
    lines = [
        f"# {label} project output vs unchanged BabelDOC GPT-4o baseline",
        "",
        f"This report covers one {document['target_pages']}-page {document.get('direction_label', manifest.get('direction'))} publication only. Its paired differences are observations for this publication and are not a corpus-level or general product claim.",
        "",
        "## Run identity and frozen inputs",
        "",
        "| item | project | baseline |",
        "|---|---|---|",
        f"| code | HEAD `{manifest.get('repository_head_at_prepare')}`; babeldoc tree `{manifest.get('babeldoc_tree_at_prepare')}` | unchanged `babeldoc.main:cli`; GPT-4o; one process |",
        f"| source | `{document['source_sha256']}` / {document['source_pages']} pages | `{baseline['source_sha256']}` / {baseline['page_count']} pages |",
        f"| target | `{document['target_sha256']}` / {document['target_pages']} pages | `{baseline['output_pdf_sha256']}` / {baseline['page_count']} pages |",
        f"| glossary | decisions `{document['decisions_sha256']}` / {document['decision_counts']['terms']} terms | CSV `{baseline['glossary_sha256']}` / {baseline['glossary_entries']} terms |",
        f"| MQM | `{provenance.get('model')}`; prompt `{provenance.get('prompt_sha256')}` | same model, prompt, reasoning, and schema |",
        "",
        f"The baseline argv contains `--no-auto-extract-glossary` and the frozen `{label}_terms.csv`; the API key is absent from argv and manifests.",
        "",
        "## Per-page layout and visible quality",
        "",
        "| page | project overlap/alignment/visual | baseline overlap/alignment/visual | deltas (P−B) | project defects | baseline defects |",
        "|---:|---|---|---|---|---|",
    ]
    for row in page_rows:
        lines.append(
            f"| {row['page']} | {_fmt(row['project_overlap'])} / {_fmt(row['project_alignment'])} / {_fmt(row['project_page_visual'])} | "
            f"{_fmt(row['baseline_overlap'])} / {_fmt(row['baseline_alignment'])} / {_fmt(row['baseline_page_visual'])} | "
            f"{_fmt(row['delta_project_minus_baseline_overlap'])} / {_fmt(row['delta_project_minus_baseline_alignment'])} / {_fmt(row['delta_project_minus_baseline_page_visual'])} | "
            f"{_fmt(row['project_visible_defects'])} | {_fmt(row['baseline_visible_defects'])} |"
        )
    lines.extend(
        [
            "",
            "Detailed page evidence: [project pages](../project/final/page_scores_detailed.md), [baseline pages](../baseline/final/page_scores_detailed.md), and [paired CSV](page_paired_items.csv). Deterministic defect census remains diagnostic-only.",
            "",
            "## Same-seam MQM v2",
            "",
        ]
    )
    lines.extend(_mqm_sections(run_dir))
    lines.extend(
        [
            f"Detailed MQM files: [project](../project/final/mqm_{label}_detailed.md), [baseline](../baseline/final/mqm_{label}_baseline_detailed.md), and [paired items](mqm_paired_items.csv).",
            "",
            "## Human terminology occurrences",
            "",
            "| occurrence | source page | source → prescribed | project observed / strict | baseline observed / strict | loader P/B | prompt P/B | raw P/B |",
            "|---|---:|---|---|---|---|---|---|",
        ]
    )
    for row in term_rows:
        lines.append(
            f"| {row['occurrence_id']} | {row['source_page']} | {row['source_term']} → {row['prescribed_target']} | "
            f"{_fmt(row['project_observed_target_span'])} / {row['project_final_strict_compliance']} | "
            f"{_fmt(row['baseline_observed_target_span'])} / {row['baseline_final_strict_compliance']} | "
            f"{row['project_loader_delivery']}/{row['baseline_loader_delivery']} | "
            f"{row['project_prompt_delivery']}/{row['baseline_prompt_delivery']} | "
            f"{row['project_raw_strict_compliance']}/{row['baseline_raw_strict_compliance']} |"
        )
    lines.extend(
        [
            "",
            "Occurrence evidence: [paired](term_paired_occurrences.csv), [project](../project/term_audit/term_occurrences_detailed.csv), [baseline](../baseline/term_audit/term_occurrences_detailed.csv).",
            "",
            "## Cross-page LTCR",
            "",
            "| pair | pages | project spans / consistent | baseline spans / consistent | paired status / delta |",
            "|---|---|---|---|---|",
        ]
    )
    for row in ltcr_rows:
        lines.append(
            f"| {row['pair_id']} | {row['source_page_i']}↔{row['source_page_j']} | "
            f"{_fmt(row['project_span_i'])} ↔ {_fmt(row['project_span_j'])} / {row['project_consistent']} | "
            f"{_fmt(row['baseline_span_i'])} ↔ {_fmt(row['baseline_span_j'])} / {row['baseline_consistent']} | "
            f"{row['paired_scorable']} / {_fmt(row['paired_delta'])} |"
        )
    decision_items = _read_csv(run_dir / "term_audit/decision_audit_items.csv")
    decision_counts = Counter(
        (value["item_type"], value["status"]) for value in decision_items
    )
    lines.extend(
        [
            "",
            "## Project decisions, trace, and baseline capability boundary",
            "",
            f"The project audit covers {document['decision_counts']['terms']} term decisions, {document['decision_counts']['page_kinds']} page-kind decisions, and {document['decision_counts']['drop_caps']} drop-cap decision. Item/status counts are `{dict(sorted(decision_counts.items()))}`.",
            "",
            "ArticleIR/owner flow, classification, chain conservation, typography, drop-cap, repair, and HITL handlers ran for the project. The baseline has no same-contract sidecars for these operands; each handler therefore records `N_A_UNSUPPORTED`, never a synthetic zero.",
            "",
            f"Decision detail: [decision_audit_{label}.md](../project/term_audit/decision_audit_{label}.md). Project trace families remain under `../project/project_trace/`.",
            "",
            "## Atomic paired metric summary",
            "",
            "| metric | unit | status | project n/d/score | baseline n/d/score | paired | delta | W/T/L | coverage |",
            "|---|---|---|---|---|---:|---:|---:|---:|",
        ]
    )
    for row in metric_rows:
        lines.append(
            f"| {row['metric_id']} | {row['unit']} | {row['status']} | "
            f"{_fmt(row['project_numerator'])}/{_fmt(row['project_denominator'])}/{_fmt(row['project_score'])} | "
            f"{_fmt(row['baseline_numerator'])}/{_fmt(row['baseline_denominator'])}/{_fmt(row['baseline_score'])} | "
            f"{row['paired_items']} | {_fmt(row['delta_project_minus_baseline'])} | "
            f"{row['win']}/{row['tie']}/{row['loss']} | {_fmt(row['coverage'])} |"
        )
    lines.extend(
        [
            "",
            "All scores above are recomputed directly from their page, fixed-element, project-chain, source-occurrence, or cross-page-pair units. No document mean is averaged a second time.",
            "",
            "## Pathologies, failures, and typed N/A",
            "",
        ]
    )
    if failures:
        for row in failures:
            lines.append(
                f"- `{row['arm']}` / `{row['family']}` / `{row['item_id']}` / `{row['status']}`: {_fmt(row.get('reason'))}"
            )
    else:
        lines.append("- No failed or unscorable items.")
    lines.extend(
        [
            "",
            "The complete machine-readable list, including project-only baseline N/A rows, is [failures_and_na.csv](failures_and_na.csv). Pathological pages and terms can be located from the per-page defect columns, MQM error blocks, non-strict occurrence rows, and LTCR pair rows above.",
            "",
        ]
    )
    return "\n".join(lines)


def _arm_report(
    *,
    arm: str,
    pages: int,
    ledger: list[dict[str, Any]],
    links: list[str],
    label: str = "NEA",
    direction: str = "EN_TO_ZH",
) -> str:
    aggregates = [
        value for value in aggregate_results(ledger) if value.get("level") == "overall"
    ]
    lines = [
        f"# {label} {arm} complete evaluation",
        "",
        f"One {direction} publication, {pages} target pages. Every metric handler is represented by SCORED or a typed N/A status.",
        "",
        "| metric | value | eligible | scored | coverage |",
        "|---|---:|---:|---:|---:|",
    ]
    for value in sorted(aggregates, key=lambda row: str(row["metric_id"])):
        lines.append(
            f"| {value['metric_id']} | {_fmt(value.get('value'))} | {value.get('eligible')} | {value.get('scored')} | {_fmt(value.get('coverage'))} |"
        )
    lines.extend(
        ["", "## Detailed evidence", "", *[f"- {value}" for value in links], ""]
    )
    return "\n".join(lines)


def write_nea_reports(
    run_dir: Path, project_ledger: list[dict[str, Any]]
) -> dict[str, Any]:
    run_dir = run_dir.resolve()
    run_root = run_dir.parent
    baseline_internal = run_dir / "baseline_reference"
    baseline_out = run_root / "baseline"
    baseline_final = baseline_out / "final"
    comparison_dir = run_root / "comparison"
    baseline_identity = read_json(baseline_internal / "baseline_identity.json")
    baseline_manifest_path = Path(str(baseline_identity["baseline_manifest"]))
    if not baseline_manifest_path.is_absolute():
        baseline_manifest_path = repo_root(run_dir) / baseline_manifest_path
    baseline_runtime = read_json(baseline_manifest_path)
    manifest = read_json(run_dir / "input_manifest.json")
    label = run_label(manifest)
    direction = str(
        manifest["documents"][0].get("direction_label")
        or manifest.get("direction")
        or "UNSPECIFIED"
    )

    baseline_common = read_jsonl(baseline_internal / "common/item_results.jsonl")
    baseline_proxy = read_json(baseline_internal / "agent_proxy/metric_rows.json").get(
        "atomic_results", []
    )
    baseline_ledger = baseline_common + baseline_proxy
    term_rows, project_term_rows, baseline_term_rows = _term_rows(
        run_dir, baseline_runtime
    )
    baseline_ledger.extend(_baseline_diagnostics(term_rows, baseline_ledger))
    write_jsonl(baseline_internal / "metric_ledger.jsonl", baseline_ledger)
    write_jsonl(baseline_final / "metric_ledger.jsonl", baseline_ledger)

    project_pages = write_page_details(
        run_dir, run_dir / "final", f"{label} project per-page detail"
    )
    baseline_pages = write_page_details(
        baseline_internal, baseline_final, f"{label} baseline per-page detail"
    )
    page_rows = _page_pairs(project_pages, baseline_pages)
    _write_csv(comparison_dir / "page_paired_items.csv", page_rows)

    write_jsonl(
        run_dir / f"final/mqm_{label}_items.jsonl",
        read_jsonl(run_dir / "automated_judge/item_results.jsonl"),
    )
    _copy_text(
        run_dir / "baseline_same_seams/mqm_baseline_detailed.md",
        baseline_final / f"mqm_{label}_baseline_detailed.md",
    )
    write_jsonl(
        baseline_final / f"mqm_{label}_baseline_items.jsonl",
        read_jsonl(run_dir / "baseline_same_seams/item_results.jsonl"),
    )
    mqm_rows = _mqm_pairs(run_dir)
    _write_csv(comparison_dir / "mqm_paired_items.csv", mqm_rows)

    _write_csv(comparison_dir / "term_paired_occurrences.csv", term_rows)
    _write_csv(run_dir / "term_audit/term_occurrences_detailed.csv", project_term_rows)
    _write_csv(
        baseline_out / "term_audit/term_occurrences_detailed.csv",
        baseline_term_rows,
    )
    ltcr_rows = _ltcr_pairs(run_dir)
    _write_csv(comparison_dir / "ltcr_paired_pairs.csv", ltcr_rows)
    _copy_text(
        run_dir / "term_audit/decision_audit_items.csv",
        comparison_dir / "decision_audit_items.csv",
    )

    metric_rows = _metric_summary(
        project_ledger, baseline_ledger, mqm_rows, term_rows, ltcr_rows
    )
    _write_csv(comparison_dir / "metrics_paired_summary.csv", metric_rows)
    failures = _failures(project_ledger, baseline_ledger, run_dir, term_rows)
    _write_csv(
        comparison_dir / "failures_and_na.csv",
        failures,
        ["arm", "family", "item_id", "metric_id", "status", "reason"],
    )

    project_report = _arm_report(
        arm="project",
        pages=int(manifest["documents"][0]["target_pages"]),
        ledger=project_ledger,
        links=[
            "[page detail](page_scores_detailed.md)",
            f"[MQM detail](mqm_{label}_detailed.md)",
            "[term audit summary](../term_audit/summary.md)",
            "[term occurrences](../term_audit/term_occurrences_detailed.csv)",
            f"[decision audit](../term_audit/decision_audit_{label}.md)",
            f"[complete comparison](../../comparison/{label}_project_vs_baseline.md)",
        ],
        label=label,
        direction=direction,
    )
    (run_dir / "final/evaluation_report.md").write_text(
        project_report, encoding="utf-8"
    )
    baseline_report = _arm_report(
        arm="unchanged BabelDOC GPT-4o baseline",
        pages=int(baseline_runtime["samples"][0]["page_count"]),
        ledger=baseline_ledger,
        links=[
            "[page detail](page_scores_detailed.md)",
            f"[MQM detail](mqm_{label}_baseline_detailed.md)",
            "[term occurrences](../term_audit/term_occurrences_detailed.csv)",
            f"[complete comparison](../../comparison/{label}_project_vs_baseline.md)",
        ],
        label=label,
        direction=direction,
    )
    (baseline_final / "evaluation_report.md").write_text(
        baseline_report, encoding="utf-8"
    )
    comparison_report = _report(
        run_dir,
        baseline_runtime,
        page_rows,
        term_rows,
        ltcr_rows,
        metric_rows,
        failures,
    )
    (comparison_dir / f"{label}_project_vs_baseline.md").write_text(
        comparison_report, encoding="utf-8"
    )
    return {
        "project_page_rows": len(project_pages),
        "baseline_page_rows": len(baseline_pages),
        "mqm_paired_rows": len(mqm_rows),
        "term_occurrences": len(term_rows),
        "ltcr_pairs": len(ltcr_rows),
        "paired_metrics": len(metric_rows),
        "failures_and_na": len(failures),
        "comparison_report": (comparison_dir / f"{label}_project_vs_baseline.md")
        .relative_to(repo_root(run_dir))
        .as_posix(),
    }


write_single_publication_reports = write_nea_reports


__all__ = [
    "PUBLIC_METRICS",
    "write_nea_reports",
    "write_single_publication_reports",
]

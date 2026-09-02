"""Detailed page, document, and paired reporting for project T5."""

from __future__ import annotations

import csv
from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluation.e01.aggregate import aggregate_results

from . import read_json
from . import read_jsonl
from . import write_jsonl

PAGE_METRICS = (
    "layout.reference_free_overlap",
    "layout.reference_free_alignment",
    "agent_proxy.page_visual.layout_quality",
)


def _fmt(value: Any) -> str:
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else ["document_id", "page"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _atomic_index(
    rows: list[dict[str, Any]],
) -> dict[tuple[str, str, str], list[dict[str, Any]]]:
    result: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        result[
            (str(row["document_id"]), str(row["metric_id"]), str(row["item_id"]))
        ].append(row)
    return result


def _metric(
    index: dict[tuple[str, str, str], list[dict[str, Any]]],
    document_id: str,
    metric_id: str,
    item_id: str,
) -> Any:
    rows = index.get((document_id, metric_id, item_id), [])
    scored = [value for value in rows if value.get("status") == "SCORED"]
    if scored:
        return scored[0].get("value")
    if rows:
        return rows[0].get("status")
    return "N_A_UNSUPPORTED"


def _review_index(arm_dir: Path) -> dict[tuple[str, int], dict[str, Any]]:
    blind = read_json(arm_dir / "agent_proxy/blind_map.json")["items"]
    adjudicated = {
        str(value["packet_id"]): value
        for value in read_jsonl(arm_dir / "agent_proxy/adjudicated.jsonl")
        if value.get("family") == "page_visual"
    }
    raw: dict[str, dict[str, dict[str, Any]]] = {}
    for role in ("A", "B", "C"):
        path = arm_dir / f"agent_proxy/raw/reviewer_{role}.json"
        raw[role] = (
            {
                str(value["packet_id"]): value
                for value in read_json(path).get("items", [])
            }
            if path.is_file()
            else {}
        )
    result: dict[tuple[str, int], dict[str, Any]] = {}
    for packet_id, row in adjudicated.items():
        private = blind[packet_id]
        document_id = str(private["document_id"])
        page = int(private["page"])
        answer = row.get("answer", {})
        role_rows = {role: values.get(packet_id) for role, values in raw.items()}
        rationales = []
        for role, value in role_rows.items():
            if value is None:
                continue
            rationale = value.get("rationale")
            if rationale is None and isinstance(value.get("answer"), dict):
                rationale = value["answer"].get("rationale")
            if rationale:
                rationales.append(f"{role}: {rationale}")
        result[(document_id, page)] = {
            "layout_quality": answer.get("layout_quality"),
            "page_visual_status": answer.get("status"),
            "defects": answer.get("defects", {}),
            "review_packet_id": packet_id,
            "reviewers": "+".join(row.get("reviewer_roles", [])),
            "review_resolution": row.get("resolution"),
            "review_rationale": " | ".join(rationales),
        }
    metric_rows_path = arm_dir / "agent_proxy/metric_rows.json"
    if metric_rows_path.is_file():
        for value in read_json(metric_rows_path).get("atomic_results", []):
            if (
                value.get("metric_id")
                != "agent_proxy.page_visual.layout_quality"
                or value.get("status") != "N_A_EXCLUDED_BY_PLAN"
            ):
                continue
            item_id = str(value.get("item_id", ""))
            if not item_id.startswith("page:"):
                continue
            result[(str(value["document_id"]), int(item_id.split(":", 1)[1]))] = {
                "layout_quality": None,
                "page_visual_status": "EXCLUDED_BY_PLAN",
                "defects": {},
                "review_packet_id": None,
                "reviewers": None,
                "review_resolution": "excluded_by_plan",
                "review_rationale": value.get("reason"),
            }
    return result


def _fixed_page(
    rows: list[dict[str, Any]], document_id: str, page: int
) -> dict[str, Any]:
    prefix = f"page:{page}:"
    selected = [
        value
        for value in rows
        if value.get("document_id") == document_id
        and str(value.get("item_id", "")).startswith(prefix)
    ]
    presence = [
        value
        for value in selected
        if value.get("metric_id") == "conservation.fixed_asset_presence"
        and value.get("status") == "SCORED"
    ]
    iou = [
        float(value["value"])
        for value in selected
        if value.get("metric_id") == "layout.fixed_image_iou"
        and value.get("status") == "SCORED"
        and value.get("value") is not None
    ]
    position = [
        float(value["value"])
        for value in selected
        if value.get("metric_id") == "layout.fixed_asset_position"
        and value.get("status") == "SCORED"
        and value.get("value") is not None
    ]
    if not presence and not iou and not position:
        return {
            "fixed_image_count": "N_A_NO_FIXED_ELEMENT",
            "fixed_matched_count": "N_A_NO_FIXED_ELEMENT",
            "fixed_mean_iou": "N_A_NO_FIXED_ELEMENT",
            "fixed_asset_presence": "N_A_NO_FIXED_ELEMENT",
            "fixed_position_pass": "N_A_NO_FIXED_ELEMENT",
        }
    count = len(presence)
    matched = sum(int(bool(value.get("value"))) for value in presence)
    return {
        "fixed_image_count": count,
        "fixed_matched_count": matched,
        "fixed_mean_iou": sum(iou) / len(iou)
        if iou
        else "N_A_NO_MATCHED_FIXED_ELEMENT",
        "fixed_asset_presence": matched / count if count else "N_A_NO_FIXED_ELEMENT",
        "fixed_position_pass": sum(position) / len(position)
        if position
        else "N_A_NO_MATCHED_FIXED_ELEMENT",
    }


def build_page_rows(arm_dir: Path) -> list[dict[str, Any]]:
    manifest = read_json(arm_dir / "input_manifest.json")
    atomic = read_jsonl(arm_dir / "common/item_results.jsonl")
    index = _atomic_index(atomic)
    reviews = _review_index(arm_dir)
    rows: list[dict[str, Any]] = []
    for document in sorted(
        manifest["documents"], key=lambda value: str(value["sample_id"])
    ):
        document_id = str(document["sample_id"])
        for page in range(1, int(document["target_pages"]) + 1):
            item_id = f"page:{page}"
            review = reviews.get((document_id, page), {})
            if not review:
                raise ValueError(
                    f"missing final page_visual review for {document_id} page {page}"
                )
            layout_quality = review.get("layout_quality")
            if layout_quality is None:
                layout_quality = (
                    f"N_A_{review.get('page_visual_status') or 'NOT_SCORABLE'}"
                )
            defects = review.get("defects", {})
            row = {
                "document_id": document_id,
                "page": page,
                "reference_free_overlap": _metric(
                    index, document_id, "layout.reference_free_overlap", item_id
                ),
                "reference_free_alignment": _metric(
                    index, document_id, "layout.reference_free_alignment", item_id
                ),
                "layout_quality": layout_quality,
                "abnormal_whitespace": defects.get("abnormal_whitespace"),
                "fragments": defects.get("fragments"),
                "overflow": defects.get("overflow"),
                "visible_overlap": defects.get("overlap"),
                "text_searchable": _metric(
                    index, document_id, "text_layer.searchable", item_id
                ),
                "text_selectable": _metric(
                    index, document_id, "text_layer.selectable", item_id
                ),
                "source_page_width": document["source_page_sizes"][page - 1][0],
                "source_page_height": document["source_page_sizes"][page - 1][1],
                "target_page_width": document["target_page_sizes"][page - 1][0],
                "target_page_height": document["target_page_sizes"][page - 1][1],
                **_fixed_page(atomic, document_id, page),
                "deterministic_defect_census": _metric(
                    index, document_id, "defects.final_deterministic_census", item_id
                ),
                "deterministic_defect_census_scope": "diagnostic_only",
                "review_packet_id": review.get("review_packet_id"),
                "reviewers": review.get("reviewers"),
                "review_resolution": review.get("review_resolution"),
                "review_rationale": review.get("review_rationale"),
            }
            rows.append(row)
    return rows


def _page_markdown(rows: list[dict[str, Any]], title: str) -> str:
    lines = [f"# {title}", ""]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["document_id"])].append(row)
    for document_id, values in sorted(grouped.items()):
        lines.extend(
            [
                f"## {document_id}",
                "",
                "| page | overlap | alignment | visual | whitespace | fragments | overflow | visible overlap | searchable | selectable | source w | source h | target w | target h | fixed count | matched | mean IoU | asset presence | position pass | census (diagnostic) | reviewers | resolution | rationale |",
                "|---:|---:|---:|---:|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
            ]
        )
        for row in values:
            rationale = (
                str(row["review_rationale"] or "")
                .replace("|", "\\|")
                .replace("\n", " ")
            )
            lines.append(
                f"| {row['page']} | {_fmt(row['reference_free_overlap'])} | {_fmt(row['reference_free_alignment'])} | "
                f"{_fmt(row['layout_quality'])} | {row['abnormal_whitespace']} | {row['fragments']} | "
                f"{row['overflow']} | {row['visible_overlap']} | {_fmt(row['text_searchable'])} | "
                f"{_fmt(row['text_selectable'])} | {_fmt(row['source_page_width'])} | "
                f"{_fmt(row['source_page_height'])} | {_fmt(row['target_page_width'])} | "
                f"{_fmt(row['target_page_height'])} | {_fmt(row['fixed_image_count'])} | "
                f"{_fmt(row['fixed_matched_count'])} | {_fmt(row['fixed_mean_iou'])} | "
                f"{_fmt(row['fixed_asset_presence'])} | {_fmt(row['fixed_position_pass'])} | "
                f"{_fmt(row['deterministic_defect_census'])} | {row['reviewers']} | "
                f"{row['review_resolution']} | {rationale} |"
            )
        lines.append("")
        lines.append("Deterministic defect census is diagnostic-only.")
        lines.append("")
    return "\n".join(lines)


def write_page_details(
    arm_dir: Path, output_dir: Path, title: str
) -> list[dict[str, Any]]:
    rows = build_page_rows(arm_dir)
    _write_csv(output_dir / "page_scores_detailed.csv", rows)
    (output_dir / "page_scores_detailed.md").write_text(
        _page_markdown(rows, title), encoding="utf-8"
    )
    return rows


def _number(value: Any) -> float | None:
    return (
        float(value)
        if isinstance(value, (int, float)) and not isinstance(value, bool)
        else None
    )


def write_page_comparison(
    run_dir: Path,
    t5_rows: list[dict[str, Any]],
    baseline_rows: list[dict[str, Any]],
) -> dict[str, Any]:
    baseline = {
        (str(value["document_id"]), int(value["page"])): value
        for value in baseline_rows
    }
    rows: list[dict[str, Any]] = []
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    definitions = (
        ("overlap", "reference_free_overlap", False),
        ("alignment", "reference_free_alignment", False),
        ("fixed_iou", "fixed_mean_iou", True),
        ("page_visual", "layout_quality", True),
    )
    for current in t5_rows:
        key = (str(current["document_id"]), int(current["page"]))
        other = baseline[key]
        row: dict[str, Any] = {"document_id": key[0], "page": key[1]}
        for label, field, higher_is_better in definitions:
            t5_value = _number(current[field])
            baseline_value = _number(other[field])
            delta = (
                t5_value - baseline_value
                if t5_value is not None and baseline_value is not None
                else None
            )
            if delta is None:
                outcome = "N_A"
            elif abs(delta) <= 1e-12:
                outcome = "TIE"
            elif (delta > 0) == higher_is_better:
                outcome = "WIN"
            else:
                outcome = "LOSS"
            row[f"baseline_{label}"] = baseline_value
            row[f"t5_{label}"] = t5_value
            row[f"delta_t5_minus_baseline_{label}"] = delta
            row[f"t5_outcome_{label}"] = outcome
            counts[(key[0], label)][outcome] += 1
            counts[("ALL", label)][outcome] += 1
        rows.append(row)
    comparison_dir = run_dir / "comparison"
    _write_csv(comparison_dir / "page_paired_items.csv", rows)
    summary_lines = [
        "# T5 vs baseline 配对汇总",
        "",
        "仅比较相同文档、相同页面和同定义指标；Overlap/Alignment 越低越好，fixed IoU/page_visual 越高越好。",
        "",
        "| document | metric | win | tie | loss | N/A |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for (document_id, label), value in sorted(counts.items()):
        summary_lines.append(
            f"| {document_id} | {label} | {value['WIN']} | {value['TIE']} | {value['LOSS']} | {value['N_A']} |"
        )
    summary_lines.extend(
        [
            "",
            "同接缝 MQM 的逐条与汇总差值见 `../baseline_same_seams/mqm_paired_comparison.md`。",
            "project-only ArticleIR、decision、classification、typography、drop-cap 与 repair 指标不制造 baseline 差值。",
        ]
    )
    (comparison_dir / "T5_vs_baseline_summary.md").write_text(
        "\n".join(summary_lines) + "\n", encoding="utf-8"
    )
    return {
        "paired_pages": len(rows),
        "counts": {
            f"{document_id}:{metric}": dict(sorted(value.items()))
            for (document_id, metric), value in sorted(counts.items())
        },
    }


def _metric_summary(ledger: list[dict[str, Any]]) -> list[dict[str, Any]]:
    wanted = {
        "layout.reference_free_overlap",
        "layout.reference_free_alignment",
        "layout.fixed_image_iou",
        "agent_proxy.page_visual.layout_quality",
        "text_layer.searchable",
        "text_layer.selectable",
    }
    rows: list[dict[str, Any]] = []
    for metric_id in sorted(wanted):
        scored = [
            value
            for value in ledger
            if value.get("metric_id") == metric_id
            and value.get("status") == "SCORED"
            and value.get("value") is not None
        ]
        by_document: dict[str, list[float]] = defaultdict(list)
        for value in scored:
            by_document[str(value["document_id"])].append(float(value["value"]))
        micro = (
            sum(float(value["value"]) for value in scored) / len(scored)
            if scored
            else None
        )
        document_means = [sum(values) / len(values) for values in by_document.values()]
        macro = sum(document_means) / len(document_means) if document_means else None
        rows.append(
            {
                "metric_id": metric_id,
                "micro": micro,
                "micro_denominator": len(scored),
                "macro": macro,
                "macro_document_denominator": len(document_means),
            }
        )
    return rows


def _report(
    run_dir: Path,
    manifest: dict[str, Any],
    ledger: list[dict[str, Any]],
    *,
    baseline: bool,
) -> str:
    aggregates = aggregate_results(ledger)
    means = {
        (str(value.get("document_id")), str(value["metric_id"])): value
        for value in aggregates
        if value.get("level") == "document"
    }
    chain_docs = (
        {
            str(value["document_id"]): value
            for value in read_json(run_dir / "project_trace/chain_metrics.json").get(
                "documents", []
            )
        }
        if not baseline
        else {}
    )
    lines = [
        "# baseline 十二份语料公共测评报告"
        if baseline
        else "# project_T5 十二份语料完整测评报告",
        "",
        "| document | pages | chains | members | overlap (n) | alignment (n) | fixed IoU (n) | page visual (n) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for document in sorted(
        manifest["documents"], key=lambda value: str(value["sample_id"])
    ):
        document_id = str(document["sample_id"])
        chain = chain_docs.get(document_id, {})
        values = []
        for metric_id in (
            "layout.reference_free_overlap",
            "layout.reference_free_alignment",
            "layout.fixed_image_iou",
            "agent_proxy.page_visual.layout_quality",
        ):
            row = means.get((document_id, metric_id), {})
            values.append(f"{_fmt(row.get('value'))} ({row.get('scored', 0)})")
        lines.append(
            f"| {document_id} | {document['target_pages']} | "
            f"{chain.get('chains', 'N_A_UNSUPPORTED')} | {chain.get('members', 'N_A_UNSUPPORTED')} | "
            + " | ".join(values)
            + " |"
        )
    lines.extend(
        [
            "",
            "## All metrics by document",
            "",
            "| document | metric | mean/value | eligible | scored | coverage |",
            "|---|---|---:|---:|---:|---:|",
        ]
    )
    for value in sorted(
        (row for row in aggregates if row.get("level") == "document"),
        key=lambda row: (str(row.get("document_id")), str(row.get("metric_id"))),
    ):
        lines.append(
            f"| {value.get('document_id')} | {value.get('metric_id')} | {_fmt(value.get('value'))} | "
            f"{value.get('eligible')} | {value.get('scored')} | {_fmt(value.get('coverage'))} |"
        )
    lines.extend(
        [
            "",
            "## Micro / macro",
            "",
            "| metric | micro | item n | macro | document n |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for value in _metric_summary(ledger):
        lines.append(
            f"| {value['metric_id']} | {_fmt(value['micro'])} | {value['micro_denominator']} | "
            f"{_fmt(value['macro'])} | {value['macro_document_denominator']} |"
        )
    lines.extend(
        [
            "",
            "完整逐文档与全局聚合也分别冻结在 `metrics_by_document.csv` 和 `metrics_overall.csv`。"
            if not baseline
            else "完整 baseline 原子与聚合冻结在 `metric_ledger.jsonl` 和 `common/metric_rows.json`。",
        ]
    )
    statuses = Counter(str(value.get("status")) for value in ledger)
    typed_na = {
        key: value for key, value in sorted(statuses.items()) if key.startswith("N_A_")
    }
    other_failures = {
        key: value
        for key, value in sorted(statuses.items())
        if key not in {"SCORED", *typed_na}
    }
    lines.extend(
        [
            "",
            "## Coverage / typed N/A",
            "",
            f"Ledger status counts: `{dict(sorted(statuses.items()))}`.",
            f"Typed N/A counts: `{typed_na or {}}`.",
            f"Other non-scored counts: `{other_failures or {}}`.",
            (
                "Atomic reasons: `metric_ledger.jsonl`."
                if baseline
                else "Per-document/metric coverage: `coverage_and_failures.csv`; atomic reasons: `metric_ledger.jsonl`."
            ),
            "",
        ]
    )
    if baseline:
        lines.extend(
            [
                "ArticleIR、project decisions、project-side classification/typography/drop-cap 和 repair 在 baseline 无同口径 operand，均记为 `N_A_UNSUPPORTED`，不进入 paired delta。",
                "",
                "逐页明细：`page_scores_detailed.md` / `page_scores_detailed.csv`。",
            ]
        )
    else:
        zero = [
            value["sample_id"]
            for value in manifest["documents"]
            if int(
                value.get("trace_expectations", {}).get("chain", {}).get("chains", 0)
            )
            == 0
        ]
        lines.extend(
            [
                f"零接缝文档：{', '.join(zero)}；其 MQM 状态为 `N_A_NO_CHAIN`，不计作 0 分。",
                "",
                "## API / mapping failures",
                "",
            ]
        )
        automated = read_jsonl(run_dir / "automated_judge/item_results.jsonl")
        failed_automated = [
            f"{value.get('packet_id')}={value.get('terminal_status')}"
            for value in automated
            if value.get("terminal_status") != "SCORED"
        ]
        baseline_summary = read_json(run_dir / "baseline_same_seams/summary.json")
        mapping_failures = baseline_summary.get("mapping", {}).get("failure_items", [])
        lines.extend(
            [
                "T5 MQM failures: "
                + (", ".join(failed_automated) if failed_automated else "none"),
                "",
                "Baseline mapping failures: "
                + (
                    "; ".join(
                        f"{value.get('chain_id')}:{value.get('role')}={value.get('reason')}"
                        for value in mapping_failures
                    )
                    if mapping_failures
                    else "none"
                ),
                "",
                f"Baseline seam account: `{baseline_summary.get('scoring_account', {})}`.",
                "",
                "## Detailed reports",
                "",
                "- 逐页明细：`page_scores_detailed.md` / `page_scores_detailed.csv`",
                "- T5 逐接缝：`mqm_T5_detailed.md` / `mqm_T5_items.jsonl`",
                "- 页面配对：`../comparison/T5_vs_baseline_summary.md` / `../comparison/page_paired_items.csv`",
                "- 同接缝配对：`../baseline_same_seams/mqm_paired_comparison.md`",
            ]
        )
    return "\n".join(lines) + "\n"


def write_t5_reports(run_dir: Path, t5_ledger: list[dict[str, Any]]) -> dict[str, Any]:
    manifest = read_json(run_dir / "input_manifest.json")
    baseline_dir = run_dir / "baseline_reference"
    baseline_manifest = read_json(baseline_dir / "input_manifest.json")
    baseline_common = read_jsonl(baseline_dir / "common/item_results.jsonl")
    baseline_proxy = read_json(baseline_dir / "agent_proxy/metric_rows.json").get(
        "atomic_results", []
    )
    baseline_ledger = baseline_common + baseline_proxy
    write_jsonl(baseline_dir / "metric_ledger.jsonl", baseline_ledger)
    t5_pages = write_page_details(run_dir, run_dir / "final", "project_T5 逐页明细")
    baseline_pages = write_page_details(baseline_dir, baseline_dir, "baseline 逐页明细")
    page_comparison = write_page_comparison(run_dir, t5_pages, baseline_pages)
    (run_dir / "final/evaluation_report.md").write_text(
        _report(run_dir, manifest, t5_ledger, baseline=False), encoding="utf-8"
    )
    (baseline_dir / "evaluation_report.md").write_text(
        _report(baseline_dir, baseline_manifest, baseline_ledger, baseline=True),
        encoding="utf-8",
    )
    write_jsonl(
        run_dir / "final/mqm_T5_items.jsonl",
        read_jsonl(run_dir / "automated_judge/item_results.jsonl"),
    )
    write_jsonl(
        run_dir / "baseline_same_seams/mqm_baseline_items.jsonl",
        read_jsonl(run_dir / "baseline_same_seams/item_results.jsonl"),
    )
    return {
        "t5_page_rows": len(t5_pages),
        "baseline_page_rows": len(baseline_pages),
        "page_comparison": page_comparison,
    }


__all__ = [
    "build_page_rows",
    "write_page_comparison",
    "write_page_details",
    "write_t5_reports",
]

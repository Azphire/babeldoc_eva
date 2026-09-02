"""Final ledger, aggregation, paired comparison, and report generation."""

from __future__ import annotations

import csv
from collections import Counter
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from evaluation.e01.aggregate import aggregate_results
from evaluation.profiles.single_publication import is_single_publication_profile
from evaluation.profiles.single_publication import supports_baseline_comparison

from . import atomic_result
from . import read_json
from . import read_jsonl
from . import write_json
from . import write_jsonl
from .baseline_seam_mqm import PAIRED_METRICS
from .baseline_seam_mqm import aggregate as aggregate_baseline_same_seams
from .manifest import repo_root
from .manifest import run_label
from .mqm_report import write_mqm_reports
from .nea_report import write_single_publication_reports
from .t5_report import write_t5_reports

FORMAL_COMPARISON_EXCLUDED_METRICS = frozenset(
    {
        "conservation.source_to_translation",
        "conservation.source_handling_coverage",
        "defects.final_deterministic_census",
        "layout.overlap",
        "layout.alignment",
    }
)

# These E01 metrics retain the same item universe and formula in both arms.
# An explicit allowlist prevents a newly coincident metric name from silently
# entering the formal paired table.
DESCRIPTIVE_E01_COMPARISON_METRICS = (
    "conservation.fixed_asset_presence",
    "conservation.page_count",
    "conservation.page_dimensions",
    "glossary.final_pdf_strict_compliance",
    "glossary.loader_delivery",
    "glossary.prompt_delivery",
    "glossary.raw_strict_compliance",
    "layout.fixed_asset_position",
    "layout.fixed_image_iou",
    "ltcr.cross_page",
    "ltcr.document",
    "seam.output_completeness",
    "text_layer.searchable",
    "text_layer.selectable",
)

AUTOMATED_MQM_REPORT_METRICS = (
    ("automated_mqm.adequacy", "adequacy (0–4)"),
    ("automated_mqm.fluency", "fluency (0–4)"),
    ("automated_mqm.coherence", "coherence (0–4)"),
    ("automated_mqm.penalty", "penalty"),
    ("automated_mqm.omission_rate", "omission rate"),
    ("automated_mqm.duplication_rate", "duplication rate"),
    ("automated_mqm.boundary_break_rate", "boundary-break rate"),
)


def _write_csv(
    path: Path, rows: list[dict[str, Any]], fields: Iterable[str] | None = None
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(fields or (list(rows[0]) if rows else ["metric_id", "value"]))
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _automated_atomic(run_dir: Path, arm: str) -> list[dict[str, Any]]:
    path = run_dir / "automated_judge/item_results.jsonl"
    if not path.is_file():
        return []
    blind = read_json(run_dir / "agent_proxy/blind_map.json")["items"]
    rows: list[dict[str, Any]] = []
    for item in read_jsonl(path):
        packet_id = str(item["packet_id"])
        private = blind[packet_id]
        document_id = str(private["document_id"])
        item_id = str(private["item_id"])
        evidence = {
            "source_type": "AUTOMATED_MQM",
            "packet_id": packet_id,
            "terminal_status": item["terminal_status"],
        }
        if item["terminal_status"] != "SCORED":
            rows.append(
                atomic_result(
                    "automated_mqm.runtime",
                    arm,
                    document_id,
                    item_id,
                    "RUNTIME_FAILED",
                    reason=str(item.get("failure_type", item["terminal_status"])),
                    evidence=evidence,
                )
            )
            continue
        for key in ("adequacy", "fluency", "coherence", "penalty"):
            rows.append(
                atomic_result(
                    f"automated_mqm.{key}",
                    arm,
                    document_id,
                    item_id,
                    "SCORED",
                    item[key],
                    evidence=evidence,
                )
            )
        for key in ("omission", "duplication", "boundary_break"):
            value = int(bool(item[key]))
            rows.append(
                atomic_result(
                    f"automated_mqm.{key}_rate",
                    arm,
                    document_id,
                    item_id,
                    "SCORED",
                    value,
                    evidence={**evidence, "numerator": value, "denominator": 1},
                )
            )
    manifest = read_json(run_dir / "input_manifest.json")
    for document in manifest.get("documents", []):
        chain = document.get("trace_expectations", {}).get("chain", {})
        if int(chain.get("chains", 0)) != 0:
            continue
        rows.append(
            atomic_result(
                "automated_mqm.runtime",
                arm,
                str(document["sample_id"]),
                "document",
                "N_A_NO_CHAIN",
                reason="document has no joint_success chain",
                evidence={"chains": 0, "members": 0},
            )
        )
    return rows


def _document_means(records: list[dict[str, Any]]) -> dict[tuple[str, str], float]:
    return {
        (str(row["document_id"]), str(row["metric_id"])): float(row["value"])
        for row in aggregate_results(records)
        if row["level"] == "document"
        and row.get("document_id") is not None
        and row.get("value") is not None
    }


def build_comparison(
    run_dir: Path, common: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    root = repo_root(run_dir)
    manifest = read_json(run_dir / "input_manifest.json")
    arm_key = str(manifest["arm_id"])
    delta_key = f"delta_{run_label(manifest)}_minus_baseline"
    value_key = f"{arm_key}_value"
    comparability = {
        str(value["sample_id"]): value
        for value in read_json(run_dir / "source_comparability.json")["documents"]
    }
    baseline_layout = read_jsonl(
        run_dir / "baseline_refresh/layout_reference_free_items.jsonl"
    )
    arm_means = _document_means(common)
    baseline_means = _document_means(baseline_layout)
    rows: list[dict[str, Any]] = []
    for document_id, gate in comparability.items():
        comparable = str(gate.get("status", "")).startswith("COMPARABLE")
        for metric_id in (
            "layout.reference_free_overlap",
            "layout.reference_free_alignment",
        ):
            baseline_value = baseline_means.get((document_id, metric_id))
            arm_value = arm_means.get((document_id, metric_id))
            rows.append(
                {
                    "document_id": document_id,
                    "metric_id": metric_id,
                    "comparison_type": "STRICT_TARGET_ONLY_REFERENCE_FREE",
                    "source_identity_status": gate.get("status"),
                    "status": "PAIRED"
                    if comparable
                    and baseline_value is not None
                    and arm_value is not None
                    else "NOT_COMPARABLE_SOURCE_IDENTITY",
                    "baseline_value": baseline_value,
                    value_key: arm_value,
                    delta_key: arm_value - baseline_value
                    if comparable
                    and baseline_value is not None
                    and arm_value is not None
                    else None,
                    "lower_is_better": True,
                }
            )
    legacy_path = root / "evaluation/e01/results/deterministic/item_results.jsonl"
    if legacy_path.is_file():
        legacy = read_jsonl(legacy_path)
        legacy_means = _document_means(legacy)
        for document_id, gate in comparability.items():
            if not str(gate.get("status", "")).startswith("COMPARABLE"):
                continue
            metric_ids = [
                metric_id
                for metric_id in DESCRIPTIVE_E01_COMPARISON_METRICS
                if metric_id not in FORMAL_COMPARISON_EXCLUDED_METRICS
                and (document_id, metric_id) in legacy_means
                and (document_id, metric_id) in arm_means
            ]
            for metric_id in metric_ids:
                baseline_value = legacy_means[(document_id, metric_id)]
                arm_value = arm_means[(document_id, metric_id)]
                rows.append(
                    {
                        "document_id": document_id,
                        "metric_id": metric_id,
                        "comparison_type": "DESCRIPTIVE_REUSED_E01_METRIC",
                        "source_identity_status": gate.get("status"),
                        "status": "PAIRED",
                        "baseline_value": baseline_value,
                        value_key: arm_value,
                        delta_key: arm_value - baseline_value,
                        "lower_is_better": metric_id.startswith("defects."),
                    }
                )
    comparison_dir = run_dir / "comparison"
    write_json(comparison_dir / "paired_rows.json", {"schema_version": 1, "rows": rows})
    _write_csv(
        comparison_dir / "paired_descriptive.csv",
        rows,
        (
            "document_id",
            "metric_id",
            "comparison_type",
            "source_identity_status",
            "status",
            "baseline_value",
            value_key,
            delta_key,
            "lower_is_better",
        ),
    )
    return rows


def _fmt(value: Any) -> str:
    if value is None:
        return "N/A"
    if isinstance(value, float):
        return f"{value:.6f}"
    return str(value)


def _metric_table(aggregates: list[dict[str, Any]], metric_ids: list[str]) -> str:
    rows = [
        value
        for value in aggregates
        if value["level"] == "document" and value["metric_id"] in metric_ids
    ]
    lines = ["| 文档 | 指标 | 值 | coverage |", "|---|---|---:|---:|"]
    for row in sorted(
        rows, key=lambda value: (value["document_id"], value["metric_id"])
    ):
        lines.append(
            f"| {row['document_id']} | {row['metric_id']} | {_fmt(row['value'])} | {_fmt(row['coverage'])} |"
        )
    return "\n".join(lines)


def _trace_docs(run_dir: Path, name: str) -> list[dict[str, Any]]:
    return read_json(run_dir / "project_trace" / name).get("documents", [])


def _source_handling_table(run_dir: Path) -> str:
    rows = [
        value
        for value in read_jsonl(run_dir / "common/item_results.jsonl")
        if value["metric_id"] == "conservation.source_handling_coverage"
    ]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["document_id"])].append(row)
    lines = [
        "| 文档 | ordinary | joint | preserve | 未处理 | 已处理/总数 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for document_id, values in sorted(grouped.items()):
        statuses = Counter(
            str(value.get("evidence", {}).get("final_status")) for value in values
        )
        handled = sum(
            int(value["value"])
            for value in values
            if value["status"] == "SCORED" and value["value"] is not None
        )
        total = len(values)
        fraction = handled / total if total else None
        lines.append(
            f"| {document_id} | {statuses.get('translated', 0)} | "
            f"{statuses.get('joint_success', 0)} | {statuses.get('preserved', 0)} | "
            f"{statuses.get('untranslated', 0)} | {handled}/{total} ({_fmt(fraction)}) |"
        )
    return "\n".join(lines)


def _automated_mqm_table(aggregates: list[dict[str, Any]]) -> str:
    metric_ids = {metric_id for metric_id, _ in AUTOMATED_MQM_REPORT_METRICS}
    rows = [
        value
        for value in aggregates
        if value["level"] == "document" and value["metric_id"] in metric_ids
    ]
    index = {
        (str(value["document_id"]), str(value["metric_id"])): value for value in rows
    }
    document_ids = sorted({str(value["document_id"]) for value in rows})
    lines = [
        "| 文档 | "
        + " | ".join(label for _, label in AUTOMATED_MQM_REPORT_METRICS)
        + " | coverage |",
        "|---|" + "---:|" * (len(AUTOMATED_MQM_REPORT_METRICS) + 1),
    ]
    for document_id in document_ids:
        metric_rows = [
            index.get((document_id, metric_id))
            for metric_id, _ in AUTOMATED_MQM_REPORT_METRICS
        ]
        coverages = [
            float(value["coverage"])
            for value in metric_rows
            if value is not None and value.get("coverage") is not None
        ]
        lines.append(
            f"| {document_id} | "
            + " | ".join(
                _fmt(value.get("value") if value is not None else None)
                for value in metric_rows
            )
            + f" | {_fmt(min(coverages) if coverages else None)} |"
        )
    return "\n".join(lines)


def _baseline_same_seam_tables(run_dir: Path) -> tuple[str, str, str, str]:
    summary_path = run_dir / "baseline_same_seams/summary.json"
    if not summary_path.is_file():
        missing = "baseline same-seam MQM 尚未生成。"
        return missing, missing, missing, missing
    summary = read_json(summary_path)
    arm_key = str(summary.get("arm_key", "t3"))
    arm_label = arm_key.upper()
    groups = summary.get("paired", {}).get("groups", [])
    coverage = summary.get("paired", {}).get("coverage", [])
    if not groups:
        incomplete = f"baseline same-seam MQM 状态={summary.get('status')}，尚无完整 paired 结果。"
        return incomplete, incomplete, incomplete, incomplete

    standalone_lines = [
        "| 文档 | chains | adequacy | fluency | coherence | penalty | omission rate | duplication rate | boundary-break rate | scoring coverage |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for group in groups:
        metrics = group["metrics"]
        standalone_lines.append(
            f"| {group['document_id']} | {group['chains']} | "
            + " | ".join(
                _fmt(metrics[name]["baseline_mean"]) for name, _ in PAIRED_METRICS
            )
            + " | 1.000000 |"
        )

    paired_lines = [
        f"| 文档 | 指标 | baseline | {arm_label} | Δ = {arm_label}-baseline | 越高/越低越好 | 本项较优 |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for group in groups:
        for metric, higher_is_better in PAIRED_METRICS:
            value = group["metrics"][metric]
            paired_lines.append(
                f"| {group['document_id']} | {metric} | {_fmt(value['baseline_mean'])} | "
                f"{_fmt(value[f'{arm_key}_mean'])} | {_fmt(value[f'delta_{arm_key}_minus_baseline'])} | "
                f"{'越高' if higher_is_better else '越低'} | {value['winner']} |"
            )

    coverage_lines = [
        "| 文档 | member mapping | baseline scoring | paired coverage |",
        "|---|---:|---:|---:|",
    ]
    for row in coverage:
        coverage_lines.append(
            f"| {row['document_id']} | {row['mapped_members']}/{row['total_members']} | "
            f"{row['scored_chains']}/{row['total_chains']} | "
            f"{row['scored_chains']}/{row['total_chains']} |"
        )

    overall = next(value for value in groups if value["document_id"] == "ALL")
    counts = overall.get("directional_metric_counts", {})
    verdict_labels = {
        f"{arm_label}_BETTER": f"{arm_label} 整体更好",
        "BASELINE_BETTER": "baseline 整体更好",
        "TIED": "两臂持平",
        "MIXED": "两臂结果混合，不能判定单一胜者",
    }
    conclusion = (
        f"同一 {overall.get('chains')} 条 source seam 的七项宏均值按各自方向判定：{arm_label} 较优 "
        f"{counts.get(arm_label, 0)} 项，baseline 较优 {counts.get('BASELINE', 0)} 项，"
        f"持平 {counts.get('TIE', 0)} 项；结论为**{verdict_labels.get(overall.get('verdict'), overall.get('verdict'))}**。"
    )
    return (
        "\n".join(standalone_lines),
        "\n".join(paired_lines),
        "\n".join(coverage_lines),
        conclusion,
    )


def _all_document_metrics(aggregates: list[dict[str, Any]]) -> str:
    rows = [value for value in aggregates if value["level"] == "document"]
    lines = [
        "| 文档 | 指标 | 状态 | 值 | coverage |",
        "|---|---|---|---:|---:|",
    ]
    for row in sorted(
        rows, key=lambda value: (value["document_id"], value["metric_id"])
    ):
        lines.append(
            f"| {row['document_id']} | {row['metric_id']} | {row.get('status')} | "
            f"{_fmt(row.get('value'))} | {_fmt(row.get('coverage'))} |"
        )
    return "\n".join(lines)


def _report_t4(
    run_dir: Path,
    manifest: dict[str, Any],
    aggregates: list[dict[str, Any]],
    comparison: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> str:
    provenance = read_json(run_dir / "automated_judge/provenance.json")
    baseline_provenance = read_json(run_dir / "baseline_same_seams/provenance.json")
    same_provenance = provenance == baseline_provenance
    baseline_summary = read_json(run_dir / "baseline_same_seams/summary.json")
    agreement = read_json(run_dir / "agent_proxy/agreement.json")
    chains = _trace_docs(run_dir, "chain_metrics.json")
    chain_count = sum(int(value.get("chains", 0)) for value in chains)
    member_count = sum(int(value.get("members", 0)) for value in chains)
    identities = "\n".join(
        f"| {value['sample_id']} | {value['direction']} | {value['source_pages']} | "
        f"`{value['source_sha256']}` | `{value['target_sha256']}` | `{value['decisions_sha256']}` |"
        for value in manifest["documents"]
    )
    excluded = (
        "\n".join(
            f"- {value['sample_id']}: {value['status']}（{value['reason']}）"
            for value in manifest.get("excluded_documents", [])
        )
        or "- none"
    )
    chain_lines = "\n".join(
        f"- {value['document_id']}: chains={value.get('chains')}，members={value.get('members')}，"
        f"completeness={_fmt(value.get('rates', {}).get('completeness'))}，"
        f"single-request={_fmt(value.get('rates', {}).get('single_request'))}。"
        for value in chains
    )
    paired_rows = [value for value in comparison if value.get("status") == "PAIRED"]
    paired_lines = [
        "| 文档 | 指标 | baseline | T4 | Δ=T4-baseline |",
        "|---|---|---:|---:|---:|",
    ]
    for row in paired_rows:
        paired_lines.append(
            f"| {row['document_id']} | {row['metric_id']} | {_fmt(row['baseline_value'])} | "
            f"{_fmt(row['project_T4_value'])} | {_fmt(row['delta_T4_minus_baseline'])} |"
        )
    baseline_table, paired_table, mapping_table, conclusion = (
        _baseline_same_seam_tables(run_dir)
    )
    trace_lines = []
    for title, name in (
        ("ArticleIR", "article_ir_metrics.json"),
        ("元素分类", "classification_metrics.json"),
        ("连续链", "chain_metrics.json"),
        ("术语", "decision_compliance.json"),
        ("排版", "typography_metrics.json"),
        ("Drop-cap", "drop_cap_metrics.json"),
        ("Repair", "repair_metrics.json"),
    ):
        docs = _trace_docs(run_dir, name)
        trace_lines.append(
            f"- {title}: "
            + "; ".join(
                f"{value.get('document_id')}={value.get('status')}" for value in docs
            )
        )
    terminal = Counter(
        str(value["terminal_status"])
        for value in read_jsonl(run_dir / "automated_judge/item_results.jsonl")
    )
    baseline_terminal = Counter(
        str(value["terminal_status"])
        for value in read_jsonl(run_dir / "baseline_same_seams/item_results.jsonl")
    )
    failure_counts = Counter(str(value.get("status")) for value in failures)
    return f"""# project_T4 三份有链语料完整测评报告

## 1. 范围、身份与可复现配置

本次按用户批准的范围评价 3 份具有实际 `joint_success` 连续链的完成译文；未重新翻译。输入目录共发现 {manifest.get("discovered_documents")} 份文档，以下两份无链语料显式排除：

{excluded}

| sample | direction | pages | source SHA-256 | target SHA-256 | decisions SHA-256 |
|---|---|---:|---|---|---|
{identities}

- prompt v2 SHA-256：`{provenance["prompt_sha256"]}`
- selected model：`{provenance["model"]}`
- model parameters：`{provenance["parameters"]}`
- T4/baseline provenance 完全相同：{same_provenance}
- chains (C)：{chain_count}
- members (M)：{member_count}
- T4 scoring coverage：{terminal.get("SCORED", 0)}/{chain_count}
- baseline mapping coverage：{baseline_summary["mapping"]["mapped_members"]}/{member_count}
- baseline scoring coverage：{baseline_terminal.get("SCORED", 0)}/{chain_count}

## 2. 连续链与 source handling

{chain_lines}

{_source_handling_table(run_dir)}

## 3. T4 MQM v2

{_automated_mqm_table(aggregates)}

完整逐接缝原文、代码预拼译文、七项结果与 errors 见 `mqm_T4_detailed.md`。

## 4. 历史 baseline 同接缝 MQM v2

{baseline_table}

完整逐接缝明细见 `../baseline_same_seams/mqm_baseline_detailed.md`。

## 5. baseline vs T4 配对比较

{paired_table}

{conclusion}

{mapping_table}

逐 chain 原文、两臂译文与 delta 见 `../baseline_same_seams/mqm_paired_comparison.md`。

## 6. reference-free 与历史 E01 描述性比较

{chr(10).join(paired_lines)}

## 7. 全套 evaluator 文档级结果

{_all_document_metrics(aggregates)}

## 8. ArticleIR、分类、页面类型、TOC/标题/缩进、drop-cap 与 repair trace

{chr(10).join(trace_lines)}

## 9. Agent proxy

该部分为 `AGENT_PROXY`。tasks={agreement.get("task_count")}，review_failed={agreement.get("review_failed")}；A/B 独立结果及仅分歧项 C 的聚合见 `agent_proxy/agreement.json` 与 `agent_proxy/adjudicated.jsonl`。

## 10. coverage、typed N/A 与限制

最终 ledger 非 SCORED 状态计数：{dict(sorted(failure_counts.items()))}。能力或证据缺失保留 typed N/A，未以 0 填充。两份无 chain 文档不进入本次接缝分母；结论仅适用于三份有链语料和这 {chain_count} 条固定 source seam。

## 11. 实际命令

```text
python -B -m evaluation.harness.cli prepare --profile project_t4 --input examples/ci/output_T4 --run-id project_T4 --out evaluation/runs/project_T4
python -B -m evaluation.harness.cli automated-mqm --run evaluation/runs/project_T4 --prompt-version v2 --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json
python -B -m evaluation.harness.cli baseline-seam-mqm-prepare --run evaluation/runs/project_T4 --baseline-manifest .runtime/e01/translation/run_manifest.json
python -B -m evaluation.harness.cli baseline-seam-mqm-run --run evaluation/runs/project_T4 --prompt-version v2 --model-selection evaluation/runs/mqm_v2_calibration/model_selection.json
python -B -m evaluation.harness.cli finalize --run evaluation/runs/project_T4
python -B -m evaluation.harness.cli verify --run evaluation/runs/project_T4
```
"""


def _report(
    run_dir: Path,
    manifest: dict[str, Any],
    aggregates: list[dict[str, Any]],
    comparison: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> str:
    root = repo_root(run_dir)
    run_ref = run_dir.resolve().relative_to(root).as_posix()
    if manifest.get("profile") == "project_t3":
        prepare_command = (
            f"python -B -m evaluation.harness.cli prepare --profile project_t3 "
            f"--input {manifest['protected_input_root']} --run-id {manifest['run_id']} "
            f"--out {run_ref}"
        )
    else:
        prepare_command = (
            f"python -B -m evaluation.harness.cli prepare --manifest <manifest.json> "
            f"--out {run_ref}"
        )
    baseline_manifest = read_json(run_dir / "baseline_layout_manifest.json")
    comparability = read_json(run_dir / "source_comparability.json")["documents"]
    automated = (
        read_jsonl(run_dir / "automated_judge/item_results.jsonl")
        if (run_dir / "automated_judge/item_results.jsonl").is_file()
        else []
    )
    automatic_counts = Counter(str(value["terminal_status"]) for value in automated)
    agreement = read_json(run_dir / "agent_proxy/agreement.json")
    articles = _trace_docs(run_dir, "article_ir_metrics.json")
    classifications = _trace_docs(run_dir, "classification_metrics.json")
    chains = _trace_docs(run_dir, "chain_metrics.json")
    decisions = _trace_docs(run_dir, "decision_compliance.json")
    typography = _trace_docs(run_dir, "typography_metrics.json")
    dropcaps = _trace_docs(run_dir, "drop_cap_metrics.json")
    repairs = _trace_docs(run_dir, "repair_metrics.json")
    identity_rows = "\n".join(
        f"| {value['sample_id']} | {value['source_pages']} | `{value['source_sha256']}` | `{value['target_sha256']}` | {value.get('artifact_identity_status')} |"
        for value in manifest["documents"]
    )
    comparable_rows = "\n".join(
        f"- {value['sample_id']}: {value['status']}（{value.get('reason')}）"
        for value in comparability
    )
    trace_lines = []
    for group, docs in (
        ("ArticleIR", articles),
        ("分类", classifications),
        ("连续链", chains),
        ("术语决定", decisions),
        ("排版", typography),
        ("Drop-cap", dropcaps),
        ("Repair", repairs),
    ):
        trace_lines.append(
            f"- {group}: "
            + "; ".join(
                f"{value.get('document_id')}={value.get('status')}" for value in docs
            )
        )
    repair_lines = "\n".join(
        f"- {value['document_id']}: before={value.get('before', {}).get('total')}，after={value.get('after', {}).get('total')}，accepted={value.get('actions', {}).get('accepted')}，termination={value.get('termination_reason')}；{value.get('conclusion')}。"
        for value in repairs
    )
    chain_lines = "\n".join(
        f"- {value['document_id']}: chains={value.get('chains')}，members={value.get('members')}，completeness={_fmt(value.get('rates', {}).get('completeness'))}，single-request={_fmt(value.get('rates', {}).get('single_request'))}。"
        for value in chains
    )
    decision_lines = "\n".join(
        f"- {value['document_id']}: decisions={value.get('term_decisions')}，eligible={value.get('eligible_occurrence_decisions')}，delivery={_fmt(value.get('rates', {}).get('decision_delivery'))}，raw strict={_fmt(value.get('rates', {}).get('raw_strict'))}，final strict={_fmt(value.get('rates', {}).get('final_strict'))}，SHA={value.get('decision_match_status')}。"
        for value in decisions
    )
    paired = [value for value in comparison if value["status"] == "PAIRED"]
    arm_label = run_label(manifest)
    arm_value_key = f"{manifest['arm_id']}_value"
    delta_key = f"delta_{arm_label}_minus_baseline"
    paired_lines = [
        f"| 文档 | 指标 | baseline | {arm_label} | Δ |",
        "|---|---|---:|---:|---:|",
    ]
    for row in paired:
        paired_lines.append(
            f"| {row['document_id']} | {row['metric_id']} | {_fmt(row['baseline_value'])} | "
            f"{_fmt(row[arm_value_key])} | {_fmt(row[delta_key])} |"
        )
    failure_counts = Counter(str(value.get("status")) for value in failures)
    role = agreement.get("element_role", {})
    source_handling_table = _source_handling_table(run_dir)
    automated_mqm_table = _automated_mqm_table(aggregates)
    (
        baseline_same_seam_table,
        baseline_t3_paired_table,
        baseline_same_seam_coverage,
        baseline_same_seam_conclusion,
    ) = _baseline_same_seam_tables(run_dir)
    paired_table = "\n".join(paired_lines)
    trace_table = "\n".join(trace_lines)
    run_status_line = "; ".join(
        f"{value['sample_id']} status={value.get('run_status', {}).get('status')}, translation_performed={value.get('run_status', {}).get('translation_performed')}"
        for value in manifest["documents"]
    )
    return f"""# {manifest["run_id"]} 翻译结果测评报告

## 1. 运行与输入身份

本次 standalone 主评价覆盖 2 个文档、{sum(int(value["target_pages"]) for value in manifest["documents"])} 个目标页；没有重新翻译。仅每个 sample 根目录的 `*.no_watermark.zh.mono.pdf` 被认作最终译文，临时 subset PDF 未进入结果。

| sample | 页数 | source SHA-256 | target SHA-256 | 本地身份 |
|---|---:|---|---|---|
{identity_rows}

minimal-run 数据状态：{run_status_line}。

## 2. 与 E01 的复用关系

PDF 守恒、文本层、固定资产、缺陷、术语 occurrence/strict/LTCR、seam capture/completeness 和不提前舍入的聚合均直接调用 `evaluation/e01` 实现；自动 MQM 原样读取 E01 prompt、response schema、模型 `gpt-4o`、temperature=0、max_tokens=1200。Agent 代理复用 E01 A/B/C 类别合并规则和既有 rubric，T3 独有 family 仅增加相同结构的专项 rubric。所有代理结果均标记 `AGENT_PROXY`，不称为真人评价。

## 3. 严格 reference-free 版面、legacy 差异与 PDF 守恒

正式新指标为 `layout.reference_free_overlap` 与 `layout.reference_free_alignment`。Overlap 对每个元素累加其相对自身面积的所有有向侵占，再只除以 N；旧 `directed_overlap_mean` 除以 N(N-1)。Alignment 对每个元素分别找六个同类轴的最近成本，再取六者最小值后除以 N；旧实现把六轴全部平均。公式没有改变；文本元素改由 PyMuPDF words 重建视觉行和 canonical 文本块，并与按既有规则去重的可见图像 occurrence 一同计分。旧 `layout.overlap/layout.alignment` 标为 `LEGACY_IMPLEMENTATION`，不进入正式比较。

{_metric_table(aggregates, ["layout.reference_free_overlap", "layout.reference_free_alignment", "conservation.source_handling_coverage", "conservation.page_count", "conservation.page_dimensions", "text_layer.searchable", "text_layer.selectable", "layout.fixed_image_iou", "layout.fixed_asset_position"])}

`conservation.source_handling_coverage` 使用 T3 coverage sidecar 的元素/连续链 universe，不与 E01 段落级 `source_to_translation` 做 paired delta。四类计数如下：

{source_handling_table}

reference-free 指标只评价目标页面自身的设计几何；source→target IoU/position 只评价不应移动的像素一致资产；reflowed text 不做 source 几何 IoU。上游严格补算覆盖 {baseline_manifest.get("ready_documents")} 个成功文档，缺失 PDF={baseline_manifest.get("missing_documents")}。

### 3.1 PDF 对象级诊断信号

{_metric_table(aggregates, ["defects.final_deterministic_census"])}

`defects.final_deterministic_census` 是 PDF 对象级诊断器，会累计文本对象交叠、抽取顺序变化和文字覆盖图片。它只用于定位可疑页面，`diagnostic_only=true`，不进入正式 paired comparison 或可见缺陷排名；最终可见缺陷以已有 `agent_proxy.page_visual.*` 结果为准。

## 4. Source 可比性与描述性 paired comparison

{comparable_rows}

{paired_table}

paired delta 仅在 source identity 门禁通过后生成，且表中只呈现 item universe 与计算含义在两臂一致的显式允许指标；standalone T3 主结论不依赖 paired comparison。

## 5. 接缝、连续链与翻译质量

{chain_lines}

所有实际应用链都生成一份自动 MQM packet 和一份 A/B 代理 packet；自动结果终态：{dict(sorted(automatic_counts.items()))}。seam capture、member completeness、single-request、ordinary exclusion 和 refill conservation 分开记账，不能用“联合调用成功”替代最终语义质量判断。

T3 standalone 自动 MQM 仍只评价当前 16 个实际连续链。baseline same-seam 评价从历史 tracking 中映射相同 source members，复用完全相同的 E01 prompt、schema、模型与 penalty 算法，因此下方 paired delta 只改变 target members。adequacy/fluency/coherence 的 Δ>0 表示 T3 更好；penalty 与三类错误率的 Δ<0 表示 T3 更好。0–4 分、penalty/发生率与下方 Agent proxy 的 0–100 分分表展示，不合成总分。

{automated_mqm_table}

### 5.1 baseline 在 T3 16 条新接缝上的 standalone MQM

{baseline_same_seam_table}

### 5.2 baseline vs T3 same-seam paired MQM

{baseline_t3_paired_table}

{baseline_same_seam_conclusion}

### 5.3 same-seam mapping / scoring coverage

{baseline_same_seam_coverage}

{_metric_table(aggregates, ["agent_proxy.seam.adequacy", "agent_proxy.seam.fluency", "agent_proxy.seam.coherence", "agent_proxy.seam.omission", "agent_proxy.seam.duplication", "agent_proxy.seam.boundary_integrity", "agent_proxy.seam.mqm", "agent_proxy.seam.omission_rate", "agent_proxy.seam.duplication_rate", "agent_proxy.seam.boundary_break_rate"])}

## 6. LTCR 与人工术语逐层遵从

{decision_lines}

逐项 ledger 区分 decision 存在、source occurrence、HITL 接受/跳过、glossary freeze、prompt 送达、raw strict/variant 与 final strict/variant。source 不存在的决定保留为 `ABSENT_FROM_SOURCE`，但不进入 occurrence compliance 分母。若 decision SHA 漂移，实际遵从以 `hitl_apply.report.applied` 为准。

## 7. T3 trace：ArticleIR、分类、TOC/缩进与 drop-cap

{trace_table}

元素 role 代理评审覆盖={_fmt(role.get("coverage"))}，macro-F1={_fmt(role.get("macro_f1"))}；per-role precision/recall/F1 见 `agent_proxy/agreement.json`。人工 page-kind 决定与无人工决定时的机器诊断分开处理。keep drop-cap 均按 human→candidate→apply→intent→render→final-visible 六层记录，最终可见层来自 A/B/C 代理。

{_metric_table(aggregates, ["agent_proxy.element_role.accuracy", "agent_proxy.page_visual.layout_quality", "agent_proxy.page_visual.abnormal_whitespace_rate", "agent_proxy.page_visual.fragments_rate", "agent_proxy.page_visual.overflow_rate", "agent_proxy.page_visual.overlap_rate", "agent_proxy.page_kind.compliance", "agent_proxy.drop_cap.compliance", "agent_proxy.typography_visual.compliance"])}

## 8. Detector / Repair 闭环

{repair_lines}

{_metric_table(aggregates, ["agent_proxy.repair_residual.visible_rate"])}

没有 accepted action 时，accepted-action effectiveness 合法记为 `N_A_NO_CASE`，不把正常终止写成修复成功；before/after 镜像且无 accepted action 时结论明确为“本轮没有产生修复改善”。

## 9. 自动评分、Agent 代理与一致性

自动 MQM packets={len(automated)}，终态={dict(sorted(automatic_counts.items()))}。Agent tasks={agreement.get("task_count")}，family agreement 见 `agent_proxy/agreement.json`，substantive disagreement 全部交 Reviewer C。代理与自动分数互不提前暴露。

## 10. N/A、数据失败、coverage 与限制

最终 ledger 失败/N/A 状态计数={dict(sorted(failure_counts.items()))}；明细见 `coverage_and_failures.csv`。主要限制：严格版面指标不评价翻译语义；Agent 结果是代理而非真人；缺少唯一证据时保持 typed N/A，不用 0 填充；自动模型不可用时保留失败原子项而不删除任务。

## 11. 实际命令

```text
{prepare_command}
python -B -m evaluation.harness.cli automated-mqm --run {run_ref} --model gpt-4o --rerun-incomplete
python -B -m evaluation.harness.cli baseline-seam-mqm-prepare --run {run_ref} --baseline-manifest .runtime/e01/translation/run_manifest.json
python -B -m evaluation.harness.cli baseline-seam-mqm-run --run {run_ref} --model gpt-4o --rerun-incomplete
# 按 agent_proxy/tasks.json 完成 A/B；仅分歧项交 C
python -B -m evaluation.harness.cli finalize --run {run_ref}
python -B -m evaluation.harness.cli verify --run {run_ref}
```
"""


def finalize(run_dir: Path) -> dict[str, Any]:
    manifest = read_json(run_dir / "input_manifest.json")
    root = repo_root(run_dir)
    run_ref = run_dir.resolve().relative_to(root).as_posix()
    arm = str(manifest["arm_id"])
    common = read_jsonl(run_dir / "common/item_results.jsonl")
    automated = _automated_atomic(run_dir, arm)
    proxy_payload = read_json(run_dir / "agent_proxy/metric_rows.json")
    proxy = proxy_payload.get("atomic_results", [])
    ledger = common + automated + proxy
    write_jsonl(run_dir / "final/metric_ledger.jsonl", ledger)
    aggregates = aggregate_results(ledger)
    document_rows = [value for value in aggregates if value["level"] == "document"]
    overall_rows = [value for value in aggregates if value["level"] == "overall"]
    _write_csv(run_dir / "final/metrics_by_document.csv", document_rows)
    _write_csv(run_dir / "final/metrics_overall.csv", overall_rows)
    coverage_rows: list[dict[str, Any]] = []
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in ledger:
        grouped[(str(row["document_id"]), str(row["metric_id"]))].append(row)
    for (document_id, metric_id), values in sorted(grouped.items()):
        counts = Counter(str(value["status"]) for value in values)
        eligible = sum(not str(value["status"]).startswith("N_A_") for value in values)
        scored = counts.get("SCORED", 0)
        coverage_rows.append(
            {
                "document_id": document_id,
                "metric_id": metric_id,
                "items": len(values),
                "eligible": eligible,
                "scored": scored,
                "coverage": scored / eligible if eligible else None,
                "SCORED": counts.get("SCORED", 0),
                "N_A_UNSUPPORTED": counts.get("N_A_UNSUPPORTED", 0),
                "N_A_NO_CASE": counts.get("N_A_NO_CASE", 0),
                "N_A_NO_CHAIN": counts.get("N_A_NO_CHAIN", 0),
                "N_A_EXCLUDED_BY_PLAN": counts.get("N_A_EXCLUDED_BY_PLAN", 0),
                "NOT_EVALUABLE": counts.get("NOT_EVALUABLE", 0),
                "RUNTIME_FAILED": counts.get("RUNTIME_FAILED", 0),
            }
        )
    _write_csv(run_dir / "final/coverage_and_failures.csv", coverage_rows)
    comparison = (
        []
        if supports_baseline_comparison(manifest)
        else build_comparison(run_dir, common)
    )
    baseline_same_seam = None
    if (run_dir / "baseline_same_seams/item_results.jsonl").is_file():
        baseline_same_seam = aggregate_baseline_same_seams(run_dir)
    mqm_reports = (
        write_mqm_reports(run_dir)
        if manifest.get("profile") in {"project_t4", "project_t5"}
        or is_single_publication_profile(manifest)
        else None
    )
    failures = [row for row in ledger if row["status"] != "SCORED"]
    t5_reports = None
    single_publication_reports = None
    if manifest.get("profile") == "project_t5":
        t5_reports = write_t5_reports(run_dir, ledger)
    elif is_single_publication_profile(manifest):
        single_publication_reports = write_single_publication_reports(run_dir, ledger)
    else:
        report = (
            _report_t4(run_dir, manifest, aggregates, comparison, failures)
            if manifest.get("profile") == "project_t4"
            else _report(run_dir, manifest, aggregates, comparison, failures)
        )
        (run_dir / "final/evaluation_report.md").write_text(report, encoding="utf-8")
    auto_rows = (
        read_jsonl(run_dir / "automated_judge/item_results.jsonl")
        if (run_dir / "automated_judge/item_results.jsonl").is_file()
        else []
    )
    agreement = read_json(run_dir / "agent_proxy/agreement.json")
    data_failures = [
        {
            "sample_id": value["sample_id"],
            "kind": "RUN_STATUS",
            "detail": value.get("run_status"),
        }
        for value in manifest["documents"]
        if value.get("run_status", {}).get("status") != "complete"
        or value.get("run_status", {}).get("translation_performed") is not True
    ]
    data_failures.extend(
        {
            "kind": "AUTOMATED_MQM",
            "packet_id": value["packet_id"],
            "detail": value.get("failure_type", value["terminal_status"]),
        }
        for value in auto_rows
        if value["terminal_status"] != "SCORED"
    )
    baseline_manifest_ref = ".runtime/e01/translation/run_manifest.json"
    if is_single_publication_profile(manifest):
        baseline_manifest_ref = (
            Path(run_ref).parent / "baseline_translation/run_manifest.json"
        ).as_posix()
    summary = {
        "schema_version": 1,
        "run_id": manifest["run_id"],
        "arm_id": arm,
        "documents": len(manifest["documents"]),
        "pages": sum(int(value["target_pages"]) for value in manifest["documents"]),
        "input_identities": [
            {
                "sample_id": value["sample_id"],
                "source_sha256": value["source_sha256"],
                "target_sha256": value["target_sha256"],
            }
            for value in manifest["documents"]
        ],
        "ledger_rows": len(ledger),
        "automated_packets": len(auto_rows),
        "automated_terminal_status_counts": dict(
            sorted(Counter(value["terminal_status"] for value in auto_rows).items())
        ),
        "automated_started_calls": sum(
            value.get("request_id") is not None
            or value.get("terminal_status")
            in {"SCORED", "INVALID_RESPONSE", "REQUEST_FAILED", "SUBMISSION_AMBIGUOUS"}
            for value in auto_rows
        ),
        "baseline_same_seam": baseline_same_seam,
        "mqm_reports": mqm_reports,
        "t5_reports": t5_reports,
        "single_publication_reports": single_publication_reports,
        "reviewer_tasks": agreement.get("task_count"),
        "reviewer_disagreements": sum(
            value.get("substantive_disagreements", 0)
            for value in agreement.get("families", {}).values()
        ),
        "review_failed": agreement.get("review_failed"),
        "data_failures": data_failures,
        "non_scored_rows": len(failures),
        "ledger_status_counts": dict(
            sorted(Counter(str(value["status"]) for value in ledger).items())
        ),
        "rendered_assets": f"{run_ref}/agent_proxy/rendered",
        "raw_api_logs": f"{run_ref}/automated_judge/raw",
        "baseline_same_seam_raw_api_logs": f"{run_ref}/baseline_same_seams/raw",
        "report": f"{run_ref}/final/evaluation_report.md",
        "commands": [
            (
                f"python -B -m evaluation.harness.cli prepare --profile {manifest['profile']} "
                f"--input {manifest['protected_input_root']} --run-id {manifest['run_id']} --out {run_ref}"
                if manifest.get("profile") in {"project_t3", "project_t4", "project_t5"}
                or is_single_publication_profile(manifest)
                else f"python -B -m evaluation.harness.cli prepare --manifest <manifest.json> --out {run_ref}"
            ),
            (
                f"python -B -m evaluation.harness.cli automated-mqm --run {run_ref} --prompt-version v2 "
                f"--model-selection evaluation/runs/mqm_v2_calibration/model_selection.json"
                if manifest.get("profile") in {"project_t4", "project_t5"}
                or is_single_publication_profile(manifest)
                else f"python -B -m evaluation.harness.cli automated-mqm --run {run_ref} --model gpt-4o --rerun-incomplete"
            ),
            f"python -B -m evaluation.harness.cli baseline-seam-mqm-prepare --run {run_ref} --baseline-manifest {baseline_manifest_ref}",
            (
                f"python -B -m evaluation.harness.cli baseline-seam-mqm-run --run {run_ref} --prompt-version v2 "
                f"--model-selection evaluation/runs/mqm_v2_calibration/model_selection.json"
                if manifest.get("profile") in {"project_t4", "project_t5"}
                or is_single_publication_profile(manifest)
                else f"python -B -m evaluation.harness.cli baseline-seam-mqm-run --run {run_ref} --model gpt-4o --rerun-incomplete"
            ),
            f"python -B -m evaluation.harness.cli finalize --run {run_ref}",
            f"python -B -m evaluation.harness.cli verify --run {run_ref}",
        ],
    }
    write_json(run_dir / "final/run_summary.json", summary)
    return summary


__all__ = ["build_comparison", "finalize"]

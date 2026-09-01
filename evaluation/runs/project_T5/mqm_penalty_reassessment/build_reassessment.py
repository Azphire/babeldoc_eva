from __future__ import annotations

import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent
RUN_ROOT = HERE.parent
EN_ZH_DOCUMENTS = {"AramcoWorld-en-v2", "Courier-en", "FD-en-v2"}
DEFAULT_ZERO_RATIONALE = (
    "译文实质准确且不误导；原评分所述残余问题仅属表达偏好、自然程度、格式，"
    "或是不改变事实含义的可恢复接缝问题。"
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_detailed(path: Path) -> dict[tuple[str, str], dict[str, str]]:
    text = path.read_text(encoding="utf-8")
    section_re = re.compile(
        r"^### (?P<document>[^/\n]+?) / (?P<chain>chain-[^ /\n]+) / (?P<boundary>[^\n]+)\n"
        r"(?P<body>.*?)(?=^### |\Z)",
        re.MULTILINE | re.DOTALL,
    )
    result: dict[tuple[str, str], dict[str, str]] = {}
    for match in section_re.finditer(text):
        body = match.group("body")

        def quoted(label: str, next_label: str) -> str:
            found = re.search(
                rf"{re.escape(label)}：\n\n(?P<quote>(?:>.*\n?)+)\n{re.escape(next_label)}：",
                body,
            )
            if not found:
                raise ValueError(f"Cannot parse {label} in {match.group('document')} / {match.group('chain')}")
            lines = found.group("quote").rstrip().splitlines()
            return "\n".join(line[2:] if line.startswith("> ") else line[1:] for line in lines)

        key = (match.group("document"), match.group("chain"))
        result[key] = {
            "boundary_kind": match.group("boundary").strip(),
            "source_text": quoted("原文", "拼接译文"),
            "translation": quoted("拼接译文", "打分"),
        }
    return result


def direction(document_id: str) -> str:
    return "en-zh" if document_id in EN_ZH_DOCUMENTS else "zh-en"


def summarize(rows: list[dict], arm: str) -> dict:
    penalties = [row[f"{arm}_new_penalty"] for row in rows]
    original = [row[f"{arm}_original_penalty"] for row in rows if row[f"{arm}_original_penalty"] is not None]
    return {
        "n": len(penalties),
        "penalty_sum": sum(penalties),
        "penalty_mean": mean(penalties) if penalties else None,
        "zero_count": sum(value == 0 for value in penalties),
        "zero_rate": sum(value == 0 for value in penalties) / len(penalties) if penalties else None,
        "minor_count": sum(value == 1 for value in penalties),
        "major_count": sum(value == 5 for value in penalties),
        "critical_count": sum(value >= 10 for value in penalties),
        "original_valid_n": len(original),
        "original_penalty_sum": sum(original),
        "original_penalty_mean": mean(original) if original else None,
    }


def paired_summary(rows: list[dict]) -> dict:
    advantage = [row["baseline_new_penalty"] - row["T5_new_penalty"] for row in rows]
    return {
        "pair_count": len(rows),
        "t5_lower_penalty_count": sum(value > 0 for value in advantage),
        "tie_count": sum(value == 0 for value in advantage),
        "baseline_lower_penalty_count": sum(value < 0 for value in advantage),
        "t5_advantage_sum": sum(advantage),
        "t5_advantage_mean": mean(advantage) if advantage else None,
    }


def fmt(value: float | int | None, digits: int = 3) -> str:
    if value is None:
        return "—"
    if isinstance(value, int):
        return str(value)
    return f"{value:.{digits}f}"


def md_escape(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", "<br>")


def main() -> None:
    decision_path = HERE / "decisions.json"
    decision_doc = json.loads(decision_path.read_text(encoding="utf-8"))
    decisions = {
        (item["document_id"], item["chain_id"]): item for item in decision_doc["items"]
    }
    if len(decisions) != len(decision_doc["items"]):
        raise ValueError("Duplicate decision key")

    mapping_path = RUN_ROOT / "baseline_same_seams" / "mapping.jsonl"
    mapping_rows = read_jsonl(mapping_path)
    mappings: dict[tuple[str, str], dict] = {}
    member_counts: dict[tuple[str, str], int] = defaultdict(int)
    for row in mapping_rows:
        key = (row["document_id"], row["chain_id"])
        mappings.setdefault(key, row)
        member_counts[key] += 1
    if set(mappings) != set(decisions):
        missing = sorted(set(mappings) - set(decisions))
        extra = sorted(set(decisions) - set(mappings))
        raise ValueError(f"Decision coverage mismatch; missing={missing}, extra={extra}")

    t5_result_path = RUN_ROOT / "final" / "mqm_T5_items.jsonl"
    baseline_result_path = RUN_ROOT / "baseline_same_seams" / "mqm_baseline_items.jsonl"
    t5_results = {row["packet_id"]: row for row in read_jsonl(t5_result_path)}
    baseline_results = {row["packet_id"]: row for row in read_jsonl(baseline_result_path)}
    t5_detail_path = RUN_ROOT / "final" / "mqm_T5_detailed.md"
    baseline_detail_path = RUN_ROOT / "baseline_same_seams" / "mqm_baseline_detailed.md"
    details = {
        "T5": parse_detailed(t5_detail_path),
        "baseline": parse_detailed(baseline_detail_path),
    }
    original = {"T5": t5_results, "baseline": baseline_results}

    item_rows: list[dict] = []
    paired_rows: list[dict] = []
    for key in sorted(mappings):
        document_id, chain_id = key
        mapping = mappings[key]
        decision = decisions[key]
        pair = {
            "document_id": document_id,
            "direction": direction(document_id),
            "chain_id": chain_id,
            "boundary_kind": mapping["boundary_kind"],
            "member_count": member_counts[key],
        }
        for arm, packet_field in (("T5", "t5_packet_id"), ("baseline", "baseline_packet_id")):
            packet_id = mapping[packet_field]
            old = original[arm][packet_id]
            new = decision[arm]
            penalty = new["penalty"]
            if penalty not in {0, 1, 5, 10}:
                raise ValueError(f"Unsupported penalty {penalty}: {key} / {arm}")
            rationale = new.get("rationale", DEFAULT_ZERO_RATIONALE)
            if penalty and "rationale" not in new:
                raise ValueError(f"Nonzero decision lacks rationale: {key} / {arm}")
            detail = details[arm][key]
            severity = "none" if penalty == 0 else "minor" if penalty == 1 else "major" if penalty == 5 else "critical"
            item_rows.append(
                {
                    "schema_version": 1,
                    "rubric_id": decision_doc["rubric_id"],
                    "reviewer": decision_doc["reviewer"],
                    "review_date": decision_doc["review_date"],
                    "arm": arm,
                    "document_id": document_id,
                    "direction": direction(document_id),
                    "chain_id": chain_id,
                    "boundary_kind": mapping["boundary_kind"],
                    "member_count": member_counts[key],
                    "packet_id": packet_id,
                    "original_terminal_status": old["terminal_status"],
                    "original_penalty": old.get("penalty"),
                    "reassessed_status": "SCORED",
                    "reassessed_penalty": penalty,
                    "reassessed_severity": severity,
                    "rationale": rationale,
                    "source_text": detail["source_text"],
                    "translation": detail["translation"],
                }
            )
            pair[f"{arm}_packet_id"] = packet_id
            pair[f"{arm}_original_status"] = old["terminal_status"]
            pair[f"{arm}_original_penalty"] = old.get("penalty")
            pair[f"{arm}_new_penalty"] = penalty
            pair[f"{arm}_rationale"] = rationale
        pair["new_t5_advantage"] = pair["baseline_new_penalty"] - pair["T5_new_penalty"]
        paired_rows.append(pair)

    item_rows.sort(key=lambda row: (row["document_id"], row["chain_id"], 0 if row["arm"] == "T5" else 1))
    (HERE / "item_scores.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in item_rows),
        encoding="utf-8",
    )

    pair_fields = [
        "document_id", "direction", "chain_id", "boundary_kind", "member_count",
        "T5_packet_id", "baseline_packet_id",
        "T5_original_status", "baseline_original_status",
        "T5_original_penalty", "baseline_original_penalty",
        "T5_new_penalty", "baseline_new_penalty", "new_t5_advantage",
        "T5_rationale", "baseline_rationale",
    ]
    with (HERE / "paired_items.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=pair_fields)
        writer.writeheader()
        writer.writerows(paired_rows)

    grouped: dict[str, dict[str, list[dict]]] = {
        "overall": {"all": paired_rows},
        "direction": defaultdict(list),
        "document": defaultdict(list),
    }
    for row in paired_rows:
        grouped["direction"][row["direction"]].append(row)
        grouped["document"][row["document_id"]].append(row)

    statistics = {
        "rubric_id": decision_doc["rubric_id"],
        "review_date": decision_doc["review_date"],
        "groups": {},
    }
    flat_stats: list[dict] = []
    for group_type, groups in grouped.items():
        statistics["groups"][group_type] = {}
        for group_name, rows in sorted(groups.items()):
            block = {
                "T5": summarize(rows, "T5"),
                "baseline": summarize(rows, "baseline"),
                "paired": paired_summary(rows),
            }
            statistics["groups"][group_type][group_name] = block
            for arm in ("T5", "baseline"):
                flat_stats.append({"group_type": group_type, "group": group_name, "arm": arm, **block[arm]})
    (HERE / "statistics.json").write_text(
        json.dumps(statistics, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    stat_fields = [
        "group_type", "group", "arm", "n", "penalty_sum", "penalty_mean",
        "zero_count", "zero_rate", "minor_count", "major_count", "critical_count",
        "original_valid_n", "original_penalty_sum", "original_penalty_mean",
    ]
    with (HERE / "statistics.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=stat_fields)
        writer.writeheader()
        writer.writerows(flat_stats)

    overall = statistics["groups"]["overall"]["all"]
    report = [
        "# T5 与 baseline MQM penalty 宽松口径人工复评",
        "",
        "## 结论",
        "",
        (
            f"按 46 个同接缝有效计分单元直接汇总，T5 与 baseline 的新 penalty 总和均为 "
            f"**{overall['T5']['penalty_sum']}**，平均均为 **{overall['T5']['penalty_mean']:.3f}**。"
            "总量持平，但错误分布并不相同：T5 在英译中方向更好，baseline 在中译英方向更好。"
        ),
        "",
        "本次只处罚会造成事实、对象、关系或技术含义误解的问题；自然程度、措辞偏好、轻微生硬、标点和不改变含义的格式/断句问题全部归零。完整口径见 `rubric.md`。",
        "",
        "## 总体统计",
        "",
        "| 版本 | 单元数 | penalty 总和 | 平均 penalty | 0 分单元 | minor | major | critical |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm in ("T5", "baseline"):
        s = overall[arm]
        report.append(
            f"| {arm} | {s['n']} | {s['penalty_sum']} | {s['penalty_mean']:.3f} | "
            f"{s['zero_count']} ({s['zero_rate']:.1%}) | {s['minor_count']} | {s['major_count']} | {s['critical_count']} |"
        )
    paired = overall["paired"]
    report.extend(
        [
            "",
            f"逐接缝比较：T5 penalty 更低 **{paired['t5_lower_penalty_count']}** 项，baseline 更低 "
            f"**{paired['baseline_lower_penalty_count']}** 项，持平 **{paired['tie_count']}** 项。",
            "T5 的非零单元更少（8 对 12），但包含 2 个 major；baseline 只有 1 个 major，"
            "其余非零项均为 minor，因此两版 penalty 总量最终相同。",
            "",
            "## 与原评分相比",
            "",
            "| 版本 | 原有效单元 | 原 penalty 总和 | 原平均 | 新有效单元 | 新 penalty 总和 | 新平均 |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for arm in ("T5", "baseline"):
        s = overall[arm]
        report.append(
            f"| {arm} | {s['original_valid_n']} | {s['original_penalty_sum']} | "
            f"{s['original_penalty_mean']:.3f} | {s['n']} | {s['penalty_sum']} | {s['penalty_mean']:.3f} |"
        )
    t5_reduction = overall["T5"]["original_penalty_sum"] - overall["T5"]["penalty_sum"]
    baseline_reduction = overall["baseline"]["original_penalty_sum"] - overall["baseline"]["penalty_sum"]
    report.extend(
        [
            "",
            f"按 penalty 总和计，T5 减少 **{t5_reduction}**（"
            f"{t5_reduction / overall['T5']['original_penalty_sum']:.1%}），baseline 减少 "
            f"**{baseline_reduction}**（{baseline_reduction / overall['baseline']['original_penalty_sum']:.1%}）。",
            "",
            "说明：T5 原结果有 1 项 `INVALID_RESPONSE`，所以原平均按 45 个有效单元计算；本次已人工补评该项，新统计为 46/46。",
            "",
            "## 按翻译方向",
            "",
            "| 方向 | 接缝数 | T5 总和 | T5 平均 | baseline 总和 | baseline 平均 | baseline−T5 平均 |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for group_name, block in sorted(statistics["groups"]["direction"].items()):
        report.append(
            f"| {group_name} | {block['paired']['pair_count']} | {block['T5']['penalty_sum']} | "
            f"{block['T5']['penalty_mean']:.3f} | {block['baseline']['penalty_sum']} | "
            f"{block['baseline']['penalty_mean']:.3f} | {block['paired']['t5_advantage_mean']:+.3f} |"
        )
    report.extend(
        [
            "",
            "`baseline−T5` 为正表示 T5 penalty 更低。方向差异很明显：英译中接缝上 T5 为 0，"
            "而中译英接缝的实质问题主要集中在 T5 的技术属性错接和跨文章错误拼接。",
            "",
            "## 按语料",
            "",
            "| 语料 | 方向 | 接缝数 | T5 总和 | T5 平均 | baseline 总和 | baseline 平均 | baseline−T5 |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for group_name, block in sorted(statistics["groups"]["document"].items()):
        rows = grouped["document"][group_name]
        report.append(
            f"| {group_name} | {rows[0]['direction']} | {block['paired']['pair_count']} | "
            f"{block['T5']['penalty_sum']} | {block['T5']['penalty_mean']:.3f} | "
            f"{block['baseline']['penalty_sum']} | {block['baseline']['penalty_mean']:.3f} | "
            f"{block['paired']['t5_advantage_mean']:+.3f} |"
        )

    report.extend(
        [
            "",
            "## 保留 penalty 的逐项依据",
            "",
            "| 语料 | chain | 版本 | penalty | 等级 | 理由 |",
            "|---|---|---|---:|---|---|",
        ]
    )
    for row in item_rows:
        if row["reassessed_penalty"] == 0:
            continue
        report.append(
            f"| {row['document_id']} | `{row['chain_id']}` | {row['arm']} | "
            f"{row['reassessed_penalty']} | {row['reassessed_severity']} | {md_escape(row['rationale'])} |"
        )
    report.extend(
        [
            "",
            "## 产物说明",
            "",
            "- `item_scores.jsonl`：92 条逐版本人工复评记录，包含完整源文、译文、原 penalty、新 penalty 与理由。",
            "- `paired_items.csv`：46 条同接缝配对数据，可直接筛选或复算。",
            "- `statistics.csv` / `statistics.json`：总体、方向、语料三级统计。",
            "- `item_scores_detailed.md`：全部 46 组接缝的新旧 penalty 和逐版本判断。",
            "- `decisions.json`：人工裁决源数据；`build_reassessment.py` 可从原始明细重新生成全部统计。",
            "- `provenance.json`：输入文件与 SHA-256，确保本报告与原测评产物可追溯。",
            "",
        ]
    )
    (HERE / "report.md").write_text("\n".join(report), encoding="utf-8")

    detailed = [
        "# T5 与 baseline MQM penalty 人工复评逐项明细",
        "",
        "计分口径见 `rubric.md`。表内 `B−T5` 为正表示 T5 penalty 更低。",
        "",
        "| 语料 | 方向 | chain | T5 原→新 | baseline 原→新 | B−T5 | T5 判断 | baseline 判断 |",
        "|---|---|---|---:|---:|---:|---|---|",
    ]
    for row in paired_rows:
        t5_old = "INVALID" if row["T5_original_penalty"] is None else str(row["T5_original_penalty"])
        base_old = "INVALID" if row["baseline_original_penalty"] is None else str(row["baseline_original_penalty"])
        detailed.append(
            f"| {row['document_id']} | {row['direction']} | `{row['chain_id']}` | "
            f"{t5_old}→{row['T5_new_penalty']} | {base_old}→{row['baseline_new_penalty']} | "
            f"{row['new_t5_advantage']:+d} | {md_escape(row['T5_rationale'])} | "
            f"{md_escape(row['baseline_rationale'])} |"
        )
    detailed.append("")
    (HERE / "item_scores_detailed.md").write_text("\n".join(detailed), encoding="utf-8")

    provenance_paths = [
        decision_path,
        HERE / "rubric.md",
        HERE / "build_reassessment.py",
        mapping_path,
        t5_result_path,
        baseline_result_path,
        t5_detail_path,
        baseline_detail_path,
    ]
    provenance = {
        "schema_version": 1,
        "rubric_id": decision_doc["rubric_id"],
        "reviewer": decision_doc["reviewer"],
        "review_date": decision_doc["review_date"],
        "pair_count": len(paired_rows),
        "item_count": len(item_rows),
        "inputs": [
            {"path": path.relative_to(RUN_ROOT.parent.parent.parent).as_posix(), "sha256": sha256(path)}
            for path in provenance_paths
        ],
    }
    (HERE / "provenance.json").write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()

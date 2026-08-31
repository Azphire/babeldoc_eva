"""Long-form joined-text MQM reports for an arm and its same-seam baseline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from . import read_json
from . import read_jsonl
from .manifest import repo_root
from .mqm_input import build_judge_input

METRICS = (
    "adequacy",
    "fluency",
    "coherence",
    "penalty",
    "omission",
    "duplication",
    "boundary_break",
)


def _packets(path: Path) -> dict[str, dict[str, Any]]:
    return {
        str(payload["packet_id"]): payload
        for payload in (read_json(value) for value in sorted(path.glob("*.json")))
    }


def _results(path: Path) -> dict[str, dict[str, Any]]:
    return {str(value["packet_id"]): value for value in read_jsonl(path)}


def _quote(text: Any) -> str:
    value = str(text or "")
    return "\n".join(f"> {line}" if line else ">" for line in value.splitlines() or [""])


def _error_lines(result: dict[str, Any]) -> str:
    errors = result.get("errors") or []
    if not errors:
        return "none"
    return "\n".join(
        f"- {value.get('type')} / {value.get('severity')}: {value.get('evidence')}"
        for value in errors
    )


def _metadata(
    provenance: dict[str, Any], chains: int, members: int, mapping: str
) -> str:
    return "\n".join(
        (
            f"- prompt v2 SHA-256: `{provenance.get('prompt_sha256')}`",
            f"- selected model: `{provenance.get('model')}`",
            f"- model parameters: `{provenance.get('parameters')}`",
            f"- chains (C): {chains}",
            f"- members (M): {members}",
            f"- scoring coverage: {chains}/{chains}",
            f"- baseline mapping coverage: {mapping}",
        )
    )


def _section(
    sample_id: str,
    chain_id: str,
    boundary_kind: str,
    source_refs: list[str],
    judge: dict[str, str],
    result: dict[str, Any],
) -> str:
    return f"""### {sample_id} / {chain_id} / {boundary_kind}

Source refs: {' → '.join(source_refs)}

原文：

{_quote(judge['source_text'])}

拼接译文：

{_quote(judge['translation_text'])}

打分：adequacy={result.get('adequacy')} / fluency={result.get('fluency')} / coherence={result.get('coherence')} / penalty={result.get('penalty')}

Flags：omission={str(bool(result.get('omission'))).lower()} / duplication={str(bool(result.get('duplication'))).lower()} / boundary_break={str(bool(result.get('boundary_break'))).lower()}

错误：

{_error_lines(result)}
"""


def _score_table(baseline: dict[str, Any], arm: dict[str, Any], arm_label: str) -> str:
    lines = [
        f"| metric | baseline | {arm_label} | delta={arm_label}-baseline |",
        "|---|---:|---:|---:|",
    ]
    for metric in METRICS:
        baseline_value = int(bool(baseline[metric])) if metric in METRICS[-3:] else baseline[metric]
        arm_value = int(bool(arm[metric])) if metric in METRICS[-3:] else arm[metric]
        lines.append(
            f"| {metric} | {baseline_value} | {arm_value} | {arm_value - baseline_value} |"
        )
    return "\n".join(lines)


def write_mqm_reports(run_dir: Path) -> dict[str, Any]:
    manifest = read_json(run_dir / "input_manifest.json")
    arm_key = "t4" if manifest.get("profile") == "project_t4" else "t3"
    arm_label = arm_key.upper()
    blind = read_json(run_dir / "agent_proxy/blind_map.json")["items"]
    arm_packets = _packets(run_dir / "automated_judge/packets")
    baseline_packets = _packets(run_dir / "baseline_same_seams/packets")
    arm_results = _results(run_dir / "automated_judge/item_results.jsonl")
    baseline_results = _results(run_dir / "baseline_same_seams/item_results.jsonl")
    summary = read_json(run_dir / "baseline_same_seams/summary.json")
    provenance = read_json(run_dir / "automated_judge/provenance.json")
    baseline_provenance = read_json(run_dir / "baseline_same_seams/provenance.json")
    if provenance != baseline_provenance:
        raise ValueError("T4 and baseline MQM provenance must be identical")
    chains = int(summary["universe"]["chains"])
    members = int(summary["universe"]["members"])
    mapped = int(summary["mapping"]["mapped_members"])
    mapping_text = f"{mapped}/{members}"
    metadata = _metadata(provenance, chains, members, mapping_text)

    chain_docs = read_json(run_dir / "project_trace/chain_metrics.json")["documents"]
    chain_index = {
        str(value["chain_id"]): {
            "document_id": document["document_id"],
            "source_refs": [str(item) for item in value.get("source_refs", [])],
        }
        for document in chain_docs
        for value in document.get("items", [])
        if value.get("outcome") == "joint_success"
    }
    arm_sections: list[str] = []
    arm_by_chain: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {}
    for packet_id, packet in arm_packets.items():
        private = blind[packet_id]
        chain_id = str(private["item_id"])
        identity = chain_index[chain_id]
        result = arm_results[packet_id]
        arm_by_chain[chain_id] = (packet, result)
        arm_sections.append(
            _section(
                str(identity["document_id"]),
                chain_id,
                str(packet["boundary_kind"]),
                identity["source_refs"],
                build_judge_input(packet),
                result,
            )
        )
    arm_sections.sort()
    arm_report = f"# {arm_label} MQM v2 逐接缝明细\n\n{metadata}\n\n" + "\n".join(arm_sections)
    arm_path = run_dir / "final" / f"mqm_{arm_label}_detailed.md"
    arm_path.parent.mkdir(parents=True, exist_ok=True)
    arm_path.write_text(arm_report, encoding="utf-8")

    bindings = summary["chain_bindings"]
    baseline_sections: list[str] = []
    paired_sections: list[str] = []
    seen: set[str] = set()
    for binding in bindings:
        chain_id = str(binding["chain_id"])
        if chain_id in seen:
            raise ValueError(f"duplicate chain binding: {chain_id}")
        seen.add(chain_id)
        identity = chain_index[chain_id]
        baseline_packet = baseline_packets[str(binding["baseline_packet_id"])]
        baseline_result = baseline_results[str(binding["baseline_packet_id"])]
        arm_packet, arm_result = arm_by_chain[chain_id]
        baseline_judge = build_judge_input(baseline_packet)
        arm_judge = build_judge_input(arm_packet)
        if baseline_judge["source_text"] != arm_judge["source_text"]:
            raise ValueError(f"source_text differs between arms for {chain_id}")
        baseline_sections.append(
            _section(
                str(identity["document_id"]),
                chain_id,
                str(binding["boundary_kind"]),
                identity["source_refs"],
                baseline_judge,
                baseline_result,
            )
        )
        paired_sections.append(
            f"""### {identity['document_id']} / {chain_id} / {binding['boundary_kind']}

Source refs: {' → '.join(identity['source_refs'])}

原文：

{_quote(arm_judge['source_text'])}

baseline 拼接译文：

{_quote(baseline_judge['translation_text'])}

{arm_label} 拼接译文：

{_quote(arm_judge['translation_text'])}

{_score_table(baseline_result, arm_result, arm_label)}
"""
        )
    if len(seen) != chains:
        raise ValueError(f"paired report chains={len(seen)}, expected={chains}")
    baseline_path = run_dir / "baseline_same_seams/mqm_baseline_detailed.md"
    baseline_path.write_text(
        f"# baseline MQM v2 逐接缝明细\n\n{metadata}\n\n"
        + "\n".join(baseline_sections),
        encoding="utf-8",
    )

    groups = summary["paired"]["groups"]
    macro_lines = [
        f"| document | chains | metric | baseline | {arm_label} | delta | winner |",
        "|---|---:|---|---:|---:|---:|---|",
    ]
    for group in groups:
        for metric, values in group["metrics"].items():
            macro_lines.append(
                f"| {group['document_id']} | {group['chains']} | {metric} | "
                f"{values['baseline_mean']:.6f} | {values[f'{arm_key}_mean']:.6f} | "
                f"{values[f'delta_{arm_key}_minus_baseline']:.6f} | {values['winner']} |"
            )
    paired_path = run_dir / "baseline_same_seams/mqm_paired_comparison.md"
    paired_path.write_text(
        f"# baseline vs {arm_label} MQM v2 同接缝配对比较\n\n{metadata}\n\n"
        + "\n".join(macro_lines)
        + "\n\n"
        + "\n".join(paired_sections),
        encoding="utf-8",
    )
    root = repo_root(run_dir)
    return {
        "chains": chains,
        "members": members,
        "arm_report": arm_path.resolve().relative_to(root).as_posix(),
        "baseline_report": baseline_path.resolve().relative_to(root).as_posix(),
        "paired_report": paired_path.resolve().relative_to(root).as_posix(),
    }


__all__ = ["METRICS", "write_mqm_reports"]

"""Long-form joined-text MQM reports for an arm and its same-seam baseline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from . import read_json
from . import read_jsonl
from .manifest import repo_root
from .manifest import run_label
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
    return "\n".join(
        f"> {line}" if line else ">" for line in value.splitlines() or [""]
    )


def _error_lines(result: dict[str, Any]) -> str:
    errors = result.get("errors") or []
    if not errors:
        return "none"
    return "\n".join(
        f"- {value.get('type')} / {value.get('severity')}: {value.get('evidence')}"
        for value in errors
    )


def _metadata(
    provenance: dict[str, Any],
    chains: int,
    members: int,
    mapping: str,
    scoring: str,
) -> str:
    return "\n".join(
        (
            f"- prompt v2 SHA-256: `{provenance.get('prompt_sha256')}`",
            f"- selected model: `{provenance.get('model')}`",
            f"- model parameters: `{provenance.get('parameters')}`",
            f"- chains (C): {chains}",
            f"- members (M): {members}",
            f"- scoring coverage: {scoring}",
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
    provenance: dict[str, Any] | None = None,
    change_status: str | None = None,
) -> str:
    provenance = provenance or {}
    failure = ""
    if result.get("terminal_status") != "SCORED":
        failure = f"\nFailure type: `{result.get('failure_type') or 'UNKNOWN'}`\n"
    return f"""### {sample_id} / {chain_id} / {boundary_kind}

Source refs: {" → ".join(source_refs)}

Item status: `{result.get("terminal_status")}`{f" / change: `{change_status}`" if change_status else ""}
{failure}

Prompt SHA-256: `{provenance.get("prompt_sha256")}` / model: `{provenance.get("model")}`

原文：

{_quote(judge["source_text"])}

拼接译文：

{_quote(judge["translation_text"])}

打分：adequacy={result.get("adequacy")} / fluency={result.get("fluency")} / coherence={result.get("coherence")} / penalty={result.get("penalty")}

Flags：omission={str(bool(result.get("omission"))).lower()} / duplication={str(bool(result.get("duplication"))).lower()} / boundary_break={str(bool(result.get("boundary_break"))).lower()}

错误：

{_error_lines(result)}
"""


def _score_table(baseline: dict[str, Any], arm: dict[str, Any], arm_label: str) -> str:
    lines = [
        f"| metric | baseline | {arm_label} | delta={arm_label}-baseline |",
        "|---|---:|---:|---:|",
    ]
    for metric in METRICS:
        baseline_value = (
            int(bool(baseline[metric])) if metric in METRICS[-3:] else baseline[metric]
        )
        arm_value = int(bool(arm[metric])) if metric in METRICS[-3:] else arm[metric]
        lines.append(
            f"| {metric} | {baseline_value} | {arm_value} | {arm_value - baseline_value} |"
        )
    return "\n".join(lines)


def write_mqm_reports(run_dir: Path) -> dict[str, Any]:
    manifest = read_json(run_dir / "input_manifest.json")
    arm_key = run_label(manifest).lower()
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
        raise ValueError(f"{arm_label} and baseline MQM provenance must be identical")
    chains = int(summary["universe"]["chains"])
    members = int(summary["universe"]["members"])
    mapped = int(summary["mapping"]["mapped_members"])
    mapping_text = f"{mapped}/{members}"
    arm_scored = sum(
        value.get("terminal_status") == "SCORED" for value in arm_results.values()
    )
    account = summary.get("scoring_account", {})
    baseline_scored = int(account.get("new_or_changed_scored", 0)) + int(
        account.get("reused_identical", 0)
    )
    arm_metadata = _metadata(
        provenance, chains, members, mapping_text, f"{arm_scored}/{chains}"
    )
    baseline_metadata = _metadata(
        provenance,
        chains,
        members,
        mapping_text,
        f"{baseline_scored}/{chains}",
    )

    chain_counts = {
        str(value["sample_id"]): int(
            value.get("trace_expectations", {}).get("chain", {}).get("chains", 0)
        )
        for value in manifest.get("documents", [])
    }
    coverage_lines = [
        "| document | chains | MQM status |",
        "|---|---:|---|",
        *(
            f"| {document_id} | {count} | {'N_A_NO_CHAIN' if count == 0 else 'ELIGIBLE'} |"
            for document_id, count in sorted(chain_counts.items())
        ),
    ]
    coverage_table = "\n".join(coverage_lines)

    chain_docs = read_json(run_dir / "project_trace/chain_metrics.json")["documents"]
    chain_index = {
        (str(document["document_id"]), str(value["chain_id"])): [
            str(item) for item in value.get("source_refs", [])
        ]
        for document in chain_docs
        for value in document.get("items", [])
        if value.get("outcome") == "joint_success"
    }
    binding_by_arm_packet = {
        str(value[f"{arm_key}_packet_id"]): value for value in summary["chain_bindings"]
    }
    arm_sections: list[str] = []
    arm_by_chain: dict[tuple[str, str], tuple[dict[str, Any], dict[str, Any]]] = {}
    for packet_id, packet in arm_packets.items():
        private = blind[packet_id]
        chain_id = str(private["item_id"])
        binding = binding_by_arm_packet[packet_id]
        document_id = str(binding["document_id"])
        if chain_id != str(binding["chain_id"]):
            raise ValueError(f"blind-map chain differs from binding for {packet_id}")
        source_refs = chain_index[(document_id, chain_id)]
        result = arm_results[packet_id]
        arm_by_chain[(document_id, chain_id)] = (packet, result)
        arm_sections.append(
            _section(
                document_id,
                chain_id,
                str(packet["boundary_kind"]),
                source_refs,
                build_judge_input(packet),
                result,
                provenance,
            )
        )
    arm_sections.sort()
    arm_report = (
        f"# {arm_label} MQM v2 逐接缝明细\n\n{arm_metadata}\n\n"
        f"## Coverage\n\n{coverage_table}\n\n" + "\n".join(arm_sections)
    )
    arm_path = run_dir / "final" / f"mqm_{arm_label}_detailed.md"
    arm_path.parent.mkdir(parents=True, exist_ok=True)
    arm_path.write_text(arm_report, encoding="utf-8")

    bindings = summary["chain_bindings"]
    baseline_sections: list[str] = []
    paired_sections: list[str] = []
    seen: set[tuple[str, str]] = set()
    for binding in bindings:
        chain_id = str(binding["chain_id"])
        document_id = str(binding["document_id"])
        identity = (document_id, chain_id)
        if identity in seen:
            raise ValueError(f"duplicate chain binding: {document_id}/{chain_id}")
        seen.add(identity)
        source_refs = chain_index[identity]
        arm_packet, arm_result = arm_by_chain[identity]
        baseline_id = binding.get("baseline_packet_id")
        if not baseline_id:
            baseline_result = next(
                value
                for value in baseline_results.values()
                if value.get("chain_id") == chain_id
                and value.get("document_id") == document_id
            )
            arm_judge = build_judge_input(arm_packet)
            baseline_sections.append(
                f"""### {document_id} / {chain_id} / {binding["boundary_kind"]}

Source refs: {" → ".join(source_refs)}

Item status: `UNMAPPED` / change: `{binding.get("change_status")}`

原文：

{_quote(arm_judge["source_text"])}

拼接译文：

> N_A_UNMAPPED

打分：N/A（baseline member mapping failed before API submission）
"""
            )
            continue
        baseline_packet = baseline_packets[str(baseline_id)]
        baseline_result = baseline_results[str(baseline_id)]
        baseline_judge = build_judge_input(baseline_packet)
        arm_judge = build_judge_input(arm_packet)
        if baseline_judge["source_text"] != arm_judge["source_text"]:
            raise ValueError(f"source_text differs between arms for {chain_id}")
        baseline_sections.append(
            _section(
                document_id,
                chain_id,
                str(binding["boundary_kind"]),
                source_refs,
                baseline_judge,
                baseline_result,
                provenance,
                str(binding.get("change_status")),
            )
        )
        if (
            baseline_result.get("terminal_status") == "SCORED"
            and arm_result.get("terminal_status") == "SCORED"
        ):
            comparison = _score_table(baseline_result, arm_result, arm_label)
        else:
            comparison = (
                "Paired status: `N_A_UNPAIRED` "
                f"(baseline=`{baseline_result.get('terminal_status')}`, "
                f"{arm_label}=`{arm_result.get('terminal_status')}`)."
            )
        paired_sections.append(
            f"""### {document_id} / {chain_id} / {binding["boundary_kind"]}

Source refs: {" → ".join(source_refs)}

原文：

{_quote(arm_judge["source_text"])}

baseline 拼接译文：

{_quote(baseline_judge["translation_text"])}

{arm_label} 拼接译文：

{_quote(arm_judge["translation_text"])}

{comparison}
"""
        )
    if len(seen) != chains:
        raise ValueError(f"paired report chains={len(seen)}, expected={chains}")
    baseline_path = run_dir / "baseline_same_seams/mqm_baseline_detailed.md"
    baseline_path.write_text(
        f"# baseline MQM v2 逐接缝明细\n\n{baseline_metadata}\n\n"
        f"## Coverage\n\n{coverage_table}\n\n" + "\n".join(baseline_sections),
        encoding="utf-8",
    )

    paired_rows = int(summary["paired"].get("rows", 0))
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
        f"# baseline vs {arm_label} MQM v2 同接缝配对比较\n\n{baseline_metadata}\n\n"
        f"- paired scoring coverage: {paired_rows}/{chains}\n\n"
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

"""Prepare-stage deterministic orchestration."""

from __future__ import annotations

from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluation.e01.aggregate import aggregate_results
from evaluation.profiles.single_publication import is_single_publication_profile

from . import write_json
from . import write_jsonl
from .e01_bridge import build_source_comparability
from .e01_bridge import evaluate_common
from .layout import discover_e01_baselines
from .layout import evaluate_target_pdf
from .layout import write_layout_outputs
from .manifest import protected_snapshot
from .manifest import repo_root
from .packets import build_packets
from .trace import evaluate_all

PROTECTED_ROOTS = (
    "babeldoc",
    "evaluation/e01/results",
    "evaluation/e01/final",
    "evaluation/e01/frozen",
    "evaluation/runs/project_T3",
    "evaluation/runs/project_T4",
    "evaluation/runs/project_T5",
    "evaluation/runs/project_NEA",
    ".runtime/e01",
)


def _root_path(value: str, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _protected_roots_for_run(run_dir: Path, root: Path) -> tuple[str, ...]:
    resolved_run = run_dir.resolve()
    return tuple(
        value
        for value in PROTECTED_ROOTS
        if not resolved_run.is_relative_to(_root_path(value, root))
    )


def _coverage(records: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        groups[str(record["metric_id"])].append(record)
    rows: list[dict[str, Any]] = []
    for metric_id, values in sorted(groups.items()):
        status_counts = Counter(str(value["status"]) for value in values)
        eligible = sum(not str(value["status"]).startswith("N_A_") for value in values)
        scored = status_counts.get("SCORED", 0)
        rows.append(
            {
                "metric_id": metric_id,
                "items": len(values),
                "eligible": eligible,
                "scored": scored,
                "coverage": scored / eligible if eligible else None,
                "status_counts": dict(sorted(status_counts.items())),
            }
        )
    return {"schema_version": 1, "metrics": rows}


def prepare(
    manifest: dict[str, Any], run_dir: Path, *, exclude_vlm: bool = False
) -> dict[str, Any]:
    root = repo_root(run_dir)
    arm = str(manifest["arm_id"])
    runtime_dir = root / ".runtime/evaluation" / str(manifest["run_id"])
    runtime_dir.mkdir(parents=True, exist_ok=True)
    if manifest.get("profile") in {
        "project_t3",
        "project_t4",
        "project_t5",
    } or is_single_publication_profile(manifest):
        protected_roots = (
            str(manifest["protected_input_root"]),
            *_protected_roots_for_run(run_dir, root),
        )
        write_json(
            run_dir / "input_protection_before.json",
            protected_snapshot(root, protected_roots),
        )

    if manifest.get("profile") in {
        "project_t3",
        "project_t4",
        "project_t5",
    } or is_single_publication_profile(manifest):
        comparability = build_source_comparability(manifest, root)
        baseline_manifest = discover_e01_baselines(root)
    else:
        comparability = {
            "schema_version": 1,
            "identity_gate": "not requested for a generic manifest",
            "documents": [
                {
                    "sample_id": value["sample_id"],
                    "status": "NOT_COMPARABLE_SOURCE_IDENTITY",
                    "reason": "generic manifests have no implicit E01 baseline",
                }
                for value in manifest["documents"]
            ],
        }
        baseline_manifest = {
            "schema_version": 1,
            "source": None,
            "documents": [],
            "ready_documents": 0,
            "missing_documents": 0,
        }
    write_json(run_dir / "source_comparability.json", comparability)
    write_json(run_dir / "baseline_layout_manifest.json", baseline_manifest)
    baseline_results: list[dict[str, Any]] = []
    if baseline_manifest["documents"]:
        baseline_results, _ = write_layout_outputs(
            baseline_manifest, run_dir / "baseline_refresh", "e01_baseline_refresh"
        )
    else:
        baseline_dir = run_dir / "baseline_refresh"
        baseline_dir.mkdir(parents=True, exist_ok=True)
        write_jsonl(baseline_dir / "layout_reference_free_items.jsonl", [])
        for name in ("metrics_by_document.csv", "metrics_overall.csv"):
            (baseline_dir / name).write_text("metric_id,value\n", encoding="utf-8")

    strict_results: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []
    for document in manifest["documents"]:
        rows, boxes = evaluate_target_pdf(
            _root_path(str(document["target_pdf"]), root),
            str(document["sample_id"]),
            arm,
            str(document.get("direction", "unspecified")),
        )
        strict_results.extend(rows)
        inventory.extend(boxes)
    common_results = evaluate_common(manifest, comparability, runtime_dir)
    trace_outputs, trace_results = evaluate_all(manifest, run_dir / "project_trace")
    all_common = common_results + strict_results + trace_results
    common_dir = run_dir / "common"
    write_jsonl(common_dir / "item_results.jsonl", all_common)
    write_json(
        common_dir / "metric_rows.json",
        {"schema_version": 1, "rows": aggregate_results(all_common)},
    )
    write_json(common_dir / "coverage.json", _coverage(all_common))
    write_jsonl(common_dir / "layout_box_inventory.jsonl", inventory)
    packet_summary = build_packets(
        manifest, trace_outputs, run_dir, exclude_vlm=exclude_vlm
    )
    summary = {
        "schema_version": 1,
        "run_id": manifest["run_id"],
        "arm": arm,
        "documents": len(manifest["documents"]),
        "target_pages": sum(
            int(value["target_pages"]) for value in manifest["documents"]
        ),
        "common_atomic_results": len(all_common),
        "strict_layout_pages": len(inventory),
        "baseline_documents": baseline_manifest["ready_documents"],
        "baseline_layout_atomic_results": len(baseline_results),
        **packet_summary,
        "exclude_vlm": exclude_vlm,
    }
    write_json(run_dir / "prepare_summary.json", summary)
    return summary


__all__ = ["PROTECTED_ROOTS", "prepare"]

"""Prepare a frozen baseline arm for common deterministic evaluation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from evaluation.e01.aggregate import aggregate_results
from evaluation.profiles.single_publication import is_single_publication_profile
from evaluation.profiles.single_publication import supports_baseline_comparison

from . import atomic_result
from . import read_json
from . import write_json
from . import write_jsonl
from .deterministic import PROTECTED_ROOTS
from .deterministic import _coverage
from .e01_bridge import evaluate_common
from .layout import evaluate_target_pdf
from .manifest import enrich_manifest
from .manifest import protected_snapshot
from .manifest import repo_root
from .manifest import sha256_file
from .packets import build_packets

PROJECT_ONLY_METRICS = (
    "project_trace.article_ir.coverage",
    "project_trace.chain.completeness",
    "project_trace.classification.element_coverage",
    "project_trace.drop_cap.compliance",
    "project_trace.repair.issue_reduction",
    "project_trace.terms.decision_delivery",
    "project_trace.typography.compliance",
)


def _resolve(path: str | Path, root: Path) -> Path:
    value = Path(path)
    return value.resolve() if value.is_absolute() else (root / value).resolve()


def _empty_trace() -> dict[str, list[dict[str, Any]]]:
    return {
        name: []
        for name in (
            "article_ir_metrics.json",
            "classification_metrics.json",
            "chain_metrics.json",
            "decision_compliance.json",
            "typography_metrics.json",
            "drop_cap_metrics.json",
            "repair_metrics.json",
        )
    }


def prepare(run_dir: Path, baseline_manifest_path: Path) -> dict[str, Any]:
    run_dir = run_dir.resolve()
    root = repo_root(run_dir)
    manifest = read_json(run_dir / "input_manifest.json")
    if not supports_baseline_comparison(manifest):
        raise ValueError(
            "baseline-reference-prepare is only defined for baseline-comparison profiles"
        )
    is_single = is_single_publication_profile(manifest)
    baseline_manifest_path = _resolve(baseline_manifest_path, root)
    baseline_runtime = read_json(baseline_manifest_path)
    current = {str(value["sample_id"]): value for value in manifest["documents"]}
    samples = {
        str(value.get("sample_id")): value
        for value in baseline_runtime.get("samples", [])
        if value.get("sample_id") in current
    }
    if set(samples) != set(current):
        raise ValueError(
            f"baseline document set={sorted(samples)}, expected={sorted(current)}"
        )

    documents: list[dict[str, Any]] = []
    identities: list[dict[str, Any]] = []
    for document_id in sorted(current):
        source = current[document_id]
        sample = samples[document_id]
        if sample.get("terminal_status") != "SUCCESS":
            raise ValueError(
                f"baseline manifest {document_id} terminal_status={sample.get('terminal_status')}"
            )
        frozen_source_hash = str(sample.get("source_sha256", ""))
        if source.get("source_sha256") != frozen_source_hash:
            raise ValueError(
                f"{document_id}: source SHA mismatch before baseline evaluation; "
                f"T5={source.get('source_sha256')}; baseline={frozen_source_hash}"
            )
        target_language = str(source["direction"]).split("-", 1)[1]
        target = (
            _resolve(str(sample.get("output_pdf", "")), root)
            if is_single
            else root
            / "examples/ci/output_baseline/pdf"
            / document_id
            / f"{document_id}.no_watermark.{target_language}.mono.pdf"
        )
        if not target.is_file():
            raise ValueError(f"{document_id}: missing baseline PDF {target}")
        actual_target_sha = sha256_file(target)
        if is_single and actual_target_sha != sample.get("output_pdf_sha256"):
            raise ValueError(
                f"{document_id}: baseline target differs from its run manifest"
            )
        documents.append(
            {
                "sample_id": document_id,
                "arm_id": "baseline_reference",
                "direction": source["direction"],
                "source_pdf": source["source_pdf"],
                "target_pdf": target.relative_to(root).as_posix(),
            }
        )
        identities.append(
            {
                "document_id": document_id,
                "source_sha256": frozen_source_hash,
                "baseline_target_pdf": target.relative_to(root).as_posix(),
                "baseline_target_sha256": actual_target_sha,
                "authoritative_manifest_output_pdf": sample.get("output_pdf"),
                "authoritative_manifest_output_pdf_sha256": sample.get(
                    "output_pdf_sha256"
                ),
            }
        )

    payload = enrich_manifest(
        {
            "schema_version": 1,
            "run_id": f"{manifest['run_id']}_baseline_reference",
            "arm_id": "baseline_reference",
            "profile": "baseline_reference",
            "parent_run_id": manifest["run_id"],
            "documents": documents,
        },
        root,
        root=root,
    )
    output_dir = run_dir / "baseline_reference"
    output_dir.mkdir(parents=True, exist_ok=True)
    write_json(output_dir / "input_manifest.json", payload)
    write_json(
        output_dir / "baseline_identity.json",
        {
            "schema_version": 1,
            "baseline_manifest": baseline_manifest_path.relative_to(root).as_posix(),
            "documents": identities,
            "source_gate": "EXACT_SHA256",
            "target_policy": (
                "authoritative single-run manifest output_pdf"
                if is_single
                else "examples/ci/output_baseline/pdf/<document>/<document>.no_watermark.<lang>.mono.pdf"
            ),
        },
    )
    write_json(
        output_dir / "input_protection_before.json",
        protected_snapshot(
            root,
            (
                str(manifest["protected_input_root"]),
                (
                    str(Path(identities[0]["baseline_target_pdf"]).parent)
                    if is_single
                    else "examples/ci/output_baseline"
                ),
                *PROTECTED_ROOTS,
            ),
        ),
    )
    comparability = {
        "schema_version": 1,
        "identity_gate": "exact SHA-256",
        "documents": [
            {
                "sample_id": value["sample_id"],
                "status": "COMPARABLE_EXACT_SHA256",
                "reason": "project and authoritative baseline manifest source SHA-256 are identical",
                "page_mapping": [
                    {"arm_page": page, "upstream_page": page}
                    for page in range(1, int(value["source_pages"]) + 1)
                ],
            }
            for value in payload["documents"]
        ],
    }
    write_json(output_dir / "source_comparability.json", comparability)
    if is_single:
        # The initial project prepare has no historical E01 record for NEA. Once
        # the one-shot baseline manifest is frozen, this becomes the authoritative
        # exact-source page map used by both public metrics and seam mapping.
        write_json(run_dir / "source_comparability.json", comparability)

    runtime_dir = (
        root / ".runtime/evaluation" / str(manifest["run_id"]) / "baseline_reference"
    )
    runtime_dir.mkdir(parents=True, exist_ok=True)
    common = evaluate_common(payload, comparability, runtime_dir)
    strict: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []
    for document in payload["documents"]:
        rows, boxes = evaluate_target_pdf(
            _resolve(str(document["target_pdf"]), root),
            str(document["sample_id"]),
            "baseline_reference",
            str(document["direction"]),
        )
        strict.extend(rows)
        inventory.extend(boxes)
        for metric_id in PROJECT_ONLY_METRICS:
            common.append(
                atomic_result(
                    metric_id,
                    "baseline_reference",
                    str(document["sample_id"]),
                    "document",
                    "N_A_UNSUPPORTED",
                    reason="baseline has no same-contract project sidecar operand",
                    evidence={"project_only": True},
                )
            )
    all_common = common + strict
    common_dir = output_dir / "common"
    write_jsonl(common_dir / "item_results.jsonl", all_common)
    write_json(
        common_dir / "metric_rows.json",
        {"schema_version": 1, "rows": aggregate_results(all_common)},
    )
    write_json(common_dir / "coverage.json", _coverage(all_common))
    write_jsonl(common_dir / "layout_box_inventory.jsonl", inventory)
    packet_summary = build_packets(payload, _empty_trace(), output_dir)
    summary = {
        "schema_version": 1,
        "status": "PREPARED",
        "run_id": payload["run_id"],
        "arm": "baseline_reference",
        "documents": len(payload["documents"]),
        "target_pages": sum(
            int(value["target_pages"]) for value in payload["documents"]
        ),
        "common_atomic_results": len(all_common),
        "strict_layout_pages": len(inventory),
        **packet_summary,
    }
    write_json(output_dir / "prepare_summary.json", summary)
    return summary


__all__ = ["PROJECT_ONLY_METRICS", "prepare"]

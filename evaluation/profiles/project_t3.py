"""Private directory discovery and sidecar mapping for project T3."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from evaluation.harness import read_json
from evaluation.harness.manifest import enrich_manifest

EXPECTED_IDENTITIES = {
    "Courier-en": {
        "source_sha256": "8e3a1769f8a9adb8444db5c361228989161076800f3b2aff3367cf66ea1fb2d2",
        "target_sha256": "76aee53c80fad544e1e8cc7566105ede237a45cf5a73dd361003ae4854608704",
        "pages": 8,
        "chain_expectation": {"chains": 13, "members": 27},
    },
    "FD-en-v2": {
        "source_sha256": "97db3198c5094b5c4fce768094a8d31e95b896689909c91e672847580ce373c1",
        "target_sha256": "52e4813b2af339115bf83b3b1d5fcd05a8ab26c39ae033197f556809137b6ae7",
        "pages": 9,
        "chain_expectation": {"chains": 3, "members": 6},
    },
}

SIDECARS = {
    "article_ir": "article_ir.json",
    "article_map": "article_map.json",
    "article_context": "article_context.report.json",
    "article_flow": "article_flow.report.json",
    "chain": "chain_report.json",
    "chain_translation": "chain_translation.report.json",
    "demo_coverage": "demo_coverage.report.json",
    "drop_cap": "drop_cap.report.json",
    "drop_cap_apply": "drop_cap_apply.report.json",
    "drop_cap_intent": "drop_cap_intent.report.json",
    "drop_cap_render": "drop_cap_render.report.json",
    "element_classification": "element_classification.report.json",
    "hitl_apply": "hitl_apply.report.json",
    "indent_policy": "indent_policy.report.json",
    "issues_after": "issues.after.json",
    "issues_before": "issues.before.json",
    "layout": "layout_report.json",
    "minimal_run": "minimal_run.report.json",
    "page_classify": "page_classify.report.json",
    "repair_decisions": "repair_decisions.jsonl",
    "review": "{sample}.review.json",
    "termination": "termination.json",
    "title_typeset": "title_typeset.report.json",
    "translate_tracking": "translate_tracking.json",
}


def _path(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def discover(input_dir: Path, repo_root: Path, run_id: str = "project_T3") -> dict[str, Any]:
    input_dir = input_dir.resolve()
    expected_root = (repo_root / "examples/ci/output_T3").resolve()
    if input_dir != expected_root:
        raise ValueError(f"project_t3 profile requires {expected_root}")
    documents: list[dict[str, Any]] = []
    for sample_id in ("Courier-en", "FD-en-v2"):
        sample_root = input_dir / sample_id
        work_dir = sample_root / "work" / sample_id
        source_pdf = work_dir / "input.pdf"
        targets = sorted(sample_root.glob("*.no_watermark.zh.mono.pdf"))
        if len(targets) != 1:
            raise ValueError(
                f"{sample_id}: expected exactly one final no-watermark mono PDF; found {len(targets)}"
            )
        decisions = input_dir / f"{sample_id}.decisions.json"
        decision_payload = read_json(decisions)
        if not isinstance(decision_payload, dict):
            raise ValueError(f"{decisions} must contain an object")
        hitl_path = work_dir / "hitl_apply.report.json"
        hitl = read_json(hitl_path) if hitl_path.is_file() else {}
        minimal_path = work_dir / "minimal_run.report.json"
        minimal = read_json(minimal_path) if minimal_path.is_file() else {}
        sidecars = {
            logical: _path(work_dir / pattern.format(sample=sample_id), repo_root)
            for logical, pattern in SIDECARS.items()
        }
        documents.append(
            {
                "sample_id": sample_id,
                "arm_id": "project_T3",
                "direction": "en-zh",
                "source_pdf": _path(source_pdf, repo_root),
                "target_pdf": _path(targets[0], repo_root),
                "decisions": _path(decisions, repo_root),
                "tracking": _path(work_dir / "translate_tracking.json", repo_root),
                "work_dir": _path(work_dir, repo_root),
                "sidecars": sidecars,
                "decision_counts": {
                    "terms": len(decision_payload.get("terms", {})),
                    "page_kinds": len(decision_payload.get("page_kinds", {})),
                    "drop_caps": len(decision_payload.get("drop_caps", {})),
                },
                "hitl_applied_decisions_sha256": hitl.get("decisions_sha256"),
                "run_status": {
                    "status": minimal.get("status"),
                    "completed": minimal.get("completed"),
                    "translation_performed": minimal.get("translation_performed"),
                },
                "trace_expectations": {
                    "chain": EXPECTED_IDENTITIES[sample_id]["chain_expectation"],
                },
            }
        )
    payload = {
        "schema_version": 1,
        "run_id": run_id,
        "arm_id": "project_T3",
        "profile": "project_t3",
        "protected_input_root": _path(input_dir, repo_root),
        "documents": documents,
    }
    enriched = enrich_manifest(payload, repo_root, root=repo_root)
    for document in enriched["documents"]:
        expected = EXPECTED_IDENTITIES[document["sample_id"]]
        drift = (
            document["source_sha256"] != expected["source_sha256"]
            or document["target_sha256"] != expected["target_sha256"]
            or document["source_pages"] != expected["pages"]
            or document["target_pages"] != expected["pages"]
        )
        document["artifact_identity_status"] = (
            "LOCAL_ARTIFACT_DRIFT" if drift else "MATCHES_EXPECTED_IDENTITY"
        )
        document["decision_match_status"] = (
            "MATCH"
            if document.get("decisions_sha256")
            == document.get("hitl_applied_decisions_sha256")
            else "DECISION_DRIFT"
        )
    return enriched


__all__ = ["EXPECTED_IDENTITIES", "SIDECARS", "discover"]

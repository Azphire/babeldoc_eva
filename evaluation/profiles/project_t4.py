"""Local T4 discovery with runtime-frozen artifact identities."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from evaluation.harness import read_json
from evaluation.harness.manifest import enrich_manifest
from evaluation.profiles.project_t3 import SIDECARS

EXPECTED_INPUT_DOCUMENTS = 5
_SOURCE_SUFFIX = re.compile(r"-(?P<language>[A-Za-z]{2,3})(?:-v\d+)?$")
_TARGET_NAME = re.compile(r"\.no_watermark\.(?P<language>[A-Za-z]{2,3})\.mono\.pdf$")


def _path(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def _direction(sample_id: str, target: Path, minimal: dict[str, Any]) -> str:
    source_match = _SOURCE_SUFFIX.search(sample_id)
    target_match = _TARGET_NAME.search(target.name)
    minimal_target = Path(
        str((minimal.get("output") or {}).get("no_watermark_mono") or "")
    ).name
    if source_match is None or target_match is None:
        raise ValueError(
            f"{sample_id}: source/target direction is not uniquely encoded by sample/final PDF"
        )
    if minimal_target != target.name:
        raise ValueError(
            f"{sample_id}: minimal_run final PDF {minimal_target!r} does not match {target.name!r}"
        )
    source = source_match.group("language").lower()
    target_language = target_match.group("language").lower()
    if source == target_language:
        raise ValueError(f"{sample_id}: source and target language are both {source}")
    return f"{source}-{target_language}"


def discover(
    input_dir: Path, repo_root: Path, run_id: str = "project_T4"
) -> dict[str, Any]:
    input_dir = input_dir.resolve()
    expected_root = (repo_root / "examples/ci/output_T4").resolve()
    if input_dir != expected_root:
        raise ValueError(f"project_t4 profile requires {expected_root}")
    sample_roots = sorted(value for value in input_dir.iterdir() if value.is_dir())
    if len(sample_roots) != EXPECTED_INPUT_DOCUMENTS:
        raise ValueError(
            f"project_t4 input must contain exactly {EXPECTED_INPUT_DOCUMENTS} sample directories; "
            f"found {len(sample_roots)}"
        )

    documents: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for sample_root in sample_roots:
        sample_id = sample_root.name
        work_dir = sample_root / "work" / sample_id
        source_pdf = work_dir / "input.pdf"
        targets = sorted(sample_root.glob("*.no_watermark.*.mono.pdf"))
        if len(targets) != 1:
            raise ValueError(
                f"{sample_id}: expected exactly one final no-watermark mono PDF; found {len(targets)}"
            )
        decisions = input_dir / f"{sample_id}.decisions.json"
        required = {
            "source PDF": source_pdf,
            "decisions": decisions,
            "translate tracking": work_dir / "translate_tracking.json",
            "chain translation": work_dir / "chain_translation.report.json",
            "minimal run": work_dir / "minimal_run.report.json",
        }
        missing = [name for name, path in required.items() if not path.is_file()]
        if missing:
            raise ValueError(f"{sample_id}: missing required inputs: {', '.join(missing)}")
        decision_payload = read_json(decisions)
        minimal = read_json(required["minimal run"])
        chain_translation = read_json(required["chain translation"])
        if not isinstance(decision_payload, dict):
            raise ValueError(f"{decisions} must contain an object")
        if not isinstance(minimal, dict) or not isinstance(chain_translation, dict):
            raise ValueError(f"{sample_id}: minimal/chain reports must contain objects")
        if (
            minimal.get("status") != "complete"
            or minimal.get("completed") is not True
            or minimal.get("translation_performed") is not True
        ):
            raise ValueError(f"{sample_id}: minimal_run is not a completed translation")
        direction = _direction(sample_id, targets[0], minimal)
        target_language = direction.split("-", 1)[1]
        if str(chain_translation.get("language", "")).lower() != target_language:
            raise ValueError(
                f"{sample_id}: chain language does not match final PDF target language"
            )
        successful = [
            value
            for value in chain_translation.get("chains", [])
            if isinstance(value, dict)
            and value.get("outcome", value.get("result_state")) == "joint_success"
        ]
        members = sum(len(value.get("ordered_source_refs", [])) for value in successful)
        if not successful:
            excluded.append(
                {
                    "sample_id": sample_id,
                    "status": "NO_CHAIN",
                    "reason": "chain_translation.report.json contains no joint_success chain",
                    "direction": direction,
                }
            )
            continue
        hitl_path = work_dir / "hitl_apply.report.json"
        hitl = read_json(hitl_path) if hitl_path.is_file() else {}
        sidecars = {
            logical: _path(work_dir / pattern.format(sample=sample_id), repo_root)
            for logical, pattern in SIDECARS.items()
        }
        documents.append(
            {
                "sample_id": sample_id,
                "arm_id": run_id,
                "direction": direction,
                "source_pdf": _path(source_pdf, repo_root),
                "target_pdf": _path(targets[0], repo_root),
                "decisions": _path(decisions, repo_root),
                "tracking": _path(required["translate tracking"], repo_root),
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
                "joint_success_only": True,
                "trace_expectations": {
                    "chain": {"chains": len(successful), "members": members}
                },
            }
        )

    if not documents:
        raise ValueError("project_t4 input has no document with a joint_success chain")
    payload = {
        "schema_version": 1,
        "run_id": run_id,
        "arm_id": run_id,
        "profile": "project_t4",
        "protected_input_root": _path(input_dir, repo_root),
        "discovered_documents": len(sample_roots),
        "excluded_documents": excluded,
        "documents": documents,
    }
    enriched = enrich_manifest(payload, repo_root, root=repo_root)
    for document in enriched["documents"]:
        document["artifact_identity_status"] = "FROZEN_AT_PREPARE"
        document["decision_match_status"] = (
            "MATCH"
            if document.get("decisions_sha256")
            == document.get("hitl_applied_decisions_sha256")
            else "DECISION_DRIFT"
        )
    return enriched


__all__ = ["EXPECTED_INPUT_DOCUMENTS", "discover"]

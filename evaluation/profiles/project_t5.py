"""Discover the complete twelve-document T5 evaluation corpus."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from evaluation.harness import read_json
from evaluation.harness.manifest import enrich_manifest
from evaluation.harness.manifest import pdf_identity
from evaluation.harness.manifest import sha256_file
from evaluation.profiles.project_t3 import SIDECARS

EXPECTED_DOCUMENTS = frozenset(
    {
        "ABB-zh",
        "AramcoWorld-en-v2",
        "CERNCourier-en",
        "Courier-en",
        "Courier-zh",
        "FD-en-v2",
        "HuaweiTech-zh",
        "ITU-zh",
        "Vogue-en",
        "WIPO-zh",
        "bull-zh",
        "fd-zh",
    }
)
EXPECTED_INPUT_DOCUMENTS = len(EXPECTED_DOCUMENTS)
_SOURCE_SUFFIX = re.compile(r"-(?P<language>[A-Za-z]{2,3})(?:-v\d+)?$")
_TARGET_NAME = re.compile(r"\.no_watermark\.(?P<language>[A-Za-z]{2,3})\.mono\.pdf$")


def _path(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def _work_dir(sample_root: Path, sample_id: str) -> Path:
    candidates = (sample_root / "work" / sample_id, sample_root / "work")
    selected = [
        value for value in candidates if (value / "minimal_run.report.json").is_file()
    ]
    if len(selected) != 1:
        raise ValueError(
            f"{sample_id}: expected one direct work directory; found "
            f"{[str(value) for value in selected]}"
        )
    return selected[0]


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


def _input_file(path: Path, root: Path) -> dict[str, Any]:
    row: dict[str, Any] = {
        "path": _path(path, root),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
    }
    if path.suffix.lower() == ".pdf":
        identity = pdf_identity(path)
        row["pages"] = identity["pages"]
        row["page_sizes"] = identity["page_sizes"]
    return row


def discover(
    input_dir: Path, repo_root: Path, run_id: str = "project_T5"
) -> dict[str, Any]:
    input_dir = input_dir.resolve()
    expected_root = (repo_root / "examples/ci/output_T5").resolve()
    if input_dir != expected_root:
        raise ValueError(f"project_t5 profile requires {expected_root}")
    sample_roots = sorted(value for value in input_dir.iterdir() if value.is_dir())
    actual = {value.name for value in sample_roots}
    if actual != EXPECTED_DOCUMENTS:
        missing = sorted(EXPECTED_DOCUMENTS - actual)
        extra = sorted(actual - EXPECTED_DOCUMENTS)
        raise ValueError(
            "project_t5 input document set differs from the frozen twelve-document universe; "
            f"actual={sorted(actual)}; missing={missing}; extra={extra}"
        )

    documents: list[dict[str, Any]] = []
    raw_inputs: dict[str, list[Path]] = {}
    for sample_root in sample_roots:
        sample_id = sample_root.name
        work_dir = _work_dir(sample_root, sample_id)
        canonical_source = repo_root / "examples/ci" / f"{sample_id}.pdf"
        work_source = work_dir / "input.pdf"
        targets = sorted(sample_root.glob("*.no_watermark.*.mono.pdf"))
        if len(targets) != 1:
            raise ValueError(
                f"{sample_id}: expected exactly one final no-watermark mono PDF; found {len(targets)}"
            )
        decisions = input_dir / f"{sample_id}.decisions.json"
        required = {
            "canonical source PDF": canonical_source,
            "derived work source PDF": work_source,
            "decisions": decisions,
            "translate tracking": work_dir / "translate_tracking.json",
            "chain report": work_dir / "chain_report.json",
            "chain translation": work_dir / "chain_translation.report.json",
            "minimal run": work_dir / "minimal_run.report.json",
        }
        missing = [name for name, path in required.items() if not path.is_file()]
        if missing:
            raise ValueError(
                f"{sample_id}: missing required inputs: {', '.join(missing)}"
            )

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
        hitl_path = work_dir / "hitl_apply.report.json"
        hitl = read_json(hitl_path) if hitl_path.is_file() else {}
        sidecar_paths = {
            logical: work_dir / pattern.format(sample=sample_id)
            for logical, pattern in SIDECARS.items()
        }
        sidecars = {
            logical: _path(path, repo_root) for logical, path in sidecar_paths.items()
        }
        sidecars["derived_work_source_pdf"] = _path(work_source, repo_root)
        optional_missing = [
            {
                "logical_name": logical,
                "path": _path(path, repo_root),
                "status": "N_A_UNSUPPORTED",
                "reason": "OPTIONAL_SIDECAR_MISSING",
            }
            for logical, path in sorted(sidecar_paths.items())
            if not path.is_file()
        ]
        documents.append(
            {
                "sample_id": sample_id,
                "arm_id": run_id,
                "direction": direction,
                # The canonical source is byte-identical to the source frozen by the
                # authoritative baseline manifest. The generated work/input.pdf is
                # separately inventoried and never substituted silently.
                "source_pdf": _path(canonical_source, repo_root),
                "derived_work_source_pdf": _path(work_source, repo_root),
                "target_pdf": _path(targets[0], repo_root),
                "decisions": _path(decisions, repo_root),
                "tracking": _path(required["translate tracking"], repo_root),
                "work_dir": _path(work_dir, repo_root),
                "sidecars": sidecars,
                "optional_sidecars": optional_missing,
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
                "mqm_status": "N_A_NO_CHAIN" if not successful else "ELIGIBLE",
            }
        )
        raw_inputs[sample_id] = sorted(
            {
                canonical_source,
                work_source,
                targets[0],
                decisions,
                *required.values(),
                *sidecar_paths.values(),
            }
        )

    payload = {
        "schema_version": 1,
        "run_id": run_id,
        "arm_id": run_id,
        "profile": "project_t5",
        "protected_input_root": _path(input_dir, repo_root),
        "expected_documents": sorted(EXPECTED_DOCUMENTS),
        "discovered_documents": len(sample_roots),
        "excluded_documents": [],
        "documents": documents,
    }
    enriched = enrich_manifest(payload, repo_root, root=repo_root)
    for document in enriched["documents"]:
        sample_id = str(document["sample_id"])
        document["artifact_identity_status"] = "FROZEN_AT_PREPARE"
        document["decision_match_status"] = (
            "MATCH"
            if document.get("decisions_sha256")
            == document.get("hitl_applied_decisions_sha256")
            else "DECISION_DRIFT"
        )
        document["input_files"] = [
            _input_file(path, repo_root)
            for path in raw_inputs[sample_id]
            if path.is_file()
        ]
    return enriched


__all__ = ["EXPECTED_DOCUMENTS", "EXPECTED_INPUT_DOCUMENTS", "discover"]

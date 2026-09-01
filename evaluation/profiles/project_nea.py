"""Discover and freeze the single-document NEA evaluation project output."""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path
from typing import Any

from evaluation.harness import read_json
from evaluation.harness.e01_bridge import decision_term_pairs
from evaluation.harness.manifest import enrich_manifest
from evaluation.harness.manifest import inspect_sidecar
from evaluation.harness.manifest import pdf_identity
from evaluation.harness.manifest import sha256_file
from evaluation.profiles.project_t3 import SIDECARS

EXPECTED_DOCUMENTS = frozenset({"NEA_Arts-whole-en"})
EXPECTED_INPUT_DOCUMENTS = 1
EXPECTED_SOURCE = "examples/ci/NEA_Arts-whole-en.pdf"
EXPECTED_INPUT_ROOT = "examples/ci/output_NEA"
_TARGET_NAME = re.compile(r"\.no_watermark\.(?P<language>[A-Za-z]{2,3})\.mono\.pdf$")


def _path(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def _git_value(root: Path, *arguments: str) -> str | None:
    try:
        return subprocess.run(  # noqa: S603 - fixed git executable and internal args
            ["git", *arguments],  # noqa: S607 - repository audit command
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _pdf_content_identity(path: Path) -> dict[str, Any]:
    """Hash page geometry, normalized text, and a complete 72-dpi render."""
    import pymupdf

    document = pymupdf.open(path)
    pages: list[dict[str, Any]] = []
    try:
        for number, page in enumerate(document, 1):
            text = " ".join(page.get_text("text").split())
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False)
            pages.append(
                {
                    "page": number,
                    "width": float(page.rect.width),
                    "height": float(page.rect.height),
                    "rotation": int(page.rotation),
                    "normalized_text_sha256": hashlib.sha256(
                        text.encode("utf-8")
                    ).hexdigest(),
                    "render_samples_sha256": hashlib.sha256(
                        pixmap.samples
                    ).hexdigest(),
                }
            )
    finally:
        document.close()
    return {"pages": len(pages), "page_identities": pages}


def _input_file(path: Path, root: Path) -> dict[str, Any]:
    row: dict[str, Any] = {
        "path": _path(path, root),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "format": path.suffix.lower().lstrip(".") or "binary",
        "readable": True,
    }
    if path.suffix.lower() == ".pdf":
        identity = pdf_identity(path)
        row.update(
            {
                "pages": identity["pages"],
                "page_sizes": identity["page_sizes"],
                "rotations": identity["rotations"],
            }
        )
    else:
        inspected = inspect_sidecar(path, root)
        row.update(
            {
                "format": inspected["format"],
                "readable": inspected["readable"],
                "outer_type": inspected.get("outer_type"),
                "rows": inspected.get("rows"),
                "error": inspected.get("error"),
            }
        )
    return row


def _discover(
    input_dir: Path,
    repo_root: Path,
    run_id: str,
    *,
    enforce_repository_layout: bool,
) -> dict[str, Any]:
    input_dir = input_dir.resolve()
    if enforce_repository_layout:
        expected_root = (repo_root / EXPECTED_INPUT_ROOT).resolve()
        if input_dir != expected_root:
            raise ValueError(f"project_nea profile requires {expected_root}")

    sample_id = "NEA_Arts-whole-en"
    sample_root = input_dir / sample_id
    if not sample_root.is_dir():
        raise ValueError(f"project_nea requires sample directory {sample_root}")
    extra_directories = sorted(
        value.name for value in input_dir.iterdir() if value.is_dir() and value != sample_root
    )
    if extra_directories:
        raise ValueError(
            "project_nea input must contain exactly one sample directory; "
            f"extra={extra_directories}"
        )
    work_dir = sample_root / "work" / sample_id
    canonical_source = (
        repo_root / EXPECTED_SOURCE
        if enforce_repository_layout
        else repo_root / "examples/ci" / f"{sample_id}.pdf"
    )
    work_source = work_dir / "input.pdf"
    decisions = input_dir / f"{sample_id}.decisions.json"
    targets = sorted(sample_root.glob("*.no_watermark.*.mono.pdf"))
    if len(targets) != 1:
        raise ValueError(
            f"{sample_id}: expected exactly one final no-watermark mono PDF; found {len(targets)}"
        )
    required = {
        "canonical source PDF": canonical_source,
        "derived work source PDF": work_source,
        "project target PDF": targets[0],
        "decisions": decisions,
        "translate tracking": work_dir / "translate_tracking.json",
        "chain report": work_dir / "chain_report.json",
        "chain translation": work_dir / "chain_translation.report.json",
        "minimal run": work_dir / "minimal_run.report.json",
    }
    missing = [name for name, path in required.items() if not path.is_file()]
    if missing:
        raise ValueError(f"{sample_id}: missing required inputs: {', '.join(missing)}")

    decision_payload = read_json(decisions)
    if not isinstance(decision_payload, dict):
        raise ValueError(f"{decisions} must contain an object")
    term_pairs = decision_term_pairs(decision_payload)
    if not term_pairs:
        raise ValueError("MISSING_NEA_TERM_DECISIONS")
    if any(not source.strip() or not target.strip() for source, target in term_pairs):
        raise ValueError("MISSING_NEA_TERM_DECISIONS: empty source or target term")

    minimal = read_json(required["minimal run"])
    chain_translation = read_json(required["chain translation"])
    if not isinstance(minimal, dict) or not isinstance(chain_translation, dict):
        raise ValueError(f"{sample_id}: minimal/chain reports must contain objects")
    if (
        minimal.get("status") != "complete"
        or minimal.get("completed") is not True
        or minimal.get("translation_performed") is not True
    ):
        raise ValueError(f"{sample_id}: minimal_run is not a completed translation")
    target_match = _TARGET_NAME.search(targets[0].name)
    if target_match is None or target_match.group("language").lower() != "zh":
        raise ValueError(f"{sample_id}: target PDF does not encode the required zh target")
    minimal_target = Path(
        str((minimal.get("output") or {}).get("no_watermark_mono") or "")
    ).name
    if minimal_target != targets[0].name:
        raise ValueError(
            f"{sample_id}: minimal_run final PDF {minimal_target!r} does not match {targets[0].name!r}"
        )
    if str(chain_translation.get("language", "")).lower() != "zh":
        raise ValueError(f"{sample_id}: chain language is not zh")
    successful = [
        value
        for value in chain_translation.get("chains", [])
        if isinstance(value, dict)
        and value.get("outcome", value.get("result_state")) == "joint_success"
    ]
    members = sum(len(value.get("ordered_source_refs", [])) for value in successful)

    canonical_content = _pdf_content_identity(canonical_source)
    work_content = _pdf_content_identity(work_source)
    if canonical_content != work_content:
        raise ValueError(
            f"{sample_id}: canonical source differs from the project work/input.pdf "
            "under the page geometry + normalized text + render identity gate"
        )

    sidecar_paths = {
        logical: work_dir / pattern.format(sample=sample_id)
        for logical, pattern in SIDECARS.items()
    }
    sidecars = {logical: _path(path, repo_root) for logical, path in sidecar_paths.items()}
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
    hitl_path = work_dir / "hitl_apply.report.json"
    hitl = read_json(hitl_path) if hitl_path.is_file() else {}
    document = {
        "sample_id": sample_id,
        "arm_id": run_id,
        "direction": "en-zh",
        "source_pdf": _path(canonical_source, repo_root),
        "derived_work_source_pdf": _path(work_source, repo_root),
        "target_pdf": _path(targets[0], repo_root),
        "decisions": _path(decisions, repo_root),
        "tracking": _path(required["translate tracking"], repo_root),
        "work_dir": _path(work_dir, repo_root),
        "sidecars": sidecars,
        "optional_sidecars": optional_missing,
        "decision_counts": {
            "terms": len(term_pairs),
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
        "trace_expectations": {"chain": {"chains": len(successful), "members": members}},
        "mqm_status": "N_A_NO_CHAIN" if not successful else "ELIGIBLE",
        "source_sidecar_identity": {
            "status": "MATCH",
            "gate": "PAGE_GEOMETRY_NORMALIZED_TEXT_AND_72DPI_RENDER",
            "canonical_source_sha256": sha256_file(canonical_source),
            "derived_work_source_sha256": sha256_file(work_source),
            "byte_identical": sha256_file(canonical_source) == sha256_file(work_source),
            "content_identity": canonical_content,
        },
    }
    payload = {
        "schema_version": 1,
        "run_id": run_id,
        "arm_id": run_id,
        "profile": "project_nea",
        "protected_input_root": _path(input_dir, repo_root),
        "expected_documents": sorted(EXPECTED_DOCUMENTS),
        "discovered_documents": 1,
        "excluded_documents": [],
        "repository_head_at_prepare": _git_value(repo_root, "rev-parse", "HEAD"),
        "babeldoc_tree_at_prepare": _git_value(repo_root, "rev-parse", "HEAD:babeldoc"),
        "documents": [document],
    }
    enriched = enrich_manifest(payload, repo_root, root=repo_root)
    frozen = enriched["documents"][0]
    frozen["artifact_identity_status"] = "FROZEN_AT_PREPARE"
    frozen["decision_match_status"] = (
        "MATCH"
        if frozen.get("decisions_sha256") == frozen.get("hitl_applied_decisions_sha256")
        else "DECISION_DRIFT"
    )
    frozen_paths = sorted(
        {
            canonical_source,
            targets[0],
            decisions,
            *(value for value in work_dir.rglob("*") if value.is_file()),
        }
    )
    frozen["input_files"] = [_input_file(path, repo_root) for path in frozen_paths]
    return enriched


def discover(
    input_dir: Path, repo_root: Path, run_id: str = "project_NEA"
) -> dict[str, Any]:
    return _discover(
        input_dir,
        repo_root,
        run_id,
        enforce_repository_layout=True,
    )


__all__ = [
    "EXPECTED_DOCUMENTS",
    "EXPECTED_INPUT_DOCUMENTS",
    "discover",
]

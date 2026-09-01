"""Shared discovery contract for one-publication project evaluation profiles."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evaluation.harness import read_json
from evaluation.harness.manifest import enrich_manifest
from evaluation.harness.manifest import inspect_sidecar
from evaluation.harness.manifest import pdf_identity
from evaluation.harness.manifest import protected_snapshot
from evaluation.harness.manifest import sha256_file
from evaluation.profiles.project_t3 import SIDECARS

SINGLE_PUBLICATION_PROFILES = frozenset({"project_nea", "project_nuclear"})
BASELINE_COMPARISON_PROFILES = frozenset({"project_t5", *SINGLE_PUBLICATION_PROFILES})
_TARGET_NAME = re.compile(
    r"^(?P<sample>.+)\.no_watermark\.(?P<language>[A-Za-z]{2,3})\.mono\.pdf$"
)


@dataclass(frozen=True)
class SinglePublicationConfig:
    profile: str
    default_run_id: str
    run_label: str
    input_root: str
    source_lang: str
    target_lang: str
    missing_terms_code: str
    expected_sample_id: str | None = None

    @property
    def direction(self) -> str:
        return f"{self.source_lang}-{self.target_lang}"

    @property
    def direction_label(self) -> str:
        return f"{self.source_lang.upper()}_TO_{self.target_lang.upper()}"


def is_single_publication_profile(value: str | dict[str, Any]) -> bool:
    profile = value.get("profile") if isinstance(value, dict) else value
    return str(profile) in SINGLE_PUBLICATION_PROFILES


def supports_baseline_comparison(value: str | dict[str, Any]) -> bool:
    profile = value.get("profile") if isinstance(value, dict) else value
    return str(profile) in BASELINE_COMPARISON_PROFILES


def _path(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _git_value(root: Path, *arguments: str) -> str | None:
    try:
        return subprocess.run(  # noqa: S603 - fixed git audit command
            ["git", *arguments],  # noqa: S607 - repository executable
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def pdf_content_identity(path: Path) -> dict[str, Any]:
    """Hash geometry, normalized page text, and every 72-dpi rendered page."""
    import pymupdf

    document = pymupdf.open(path)
    pages: list[dict[str, Any]] = []
    try:
        for number, page in enumerate(document, 1):
            normalized = " ".join(page.get_text("text").split())
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1, 1), alpha=False)
            pages.append(
                {
                    "page": number,
                    "width": float(page.rect.width),
                    "height": float(page.rect.height),
                    "rotation": int(page.rotation),
                    "normalized_text_sha256": hashlib.sha256(
                        normalized.encode("utf-8")
                    ).hexdigest(),
                    "render_samples_sha256": hashlib.sha256(pixmap.samples).hexdigest(),
                }
            )
    finally:
        document.close()
    return {"pages": len(pages), "page_identities": pages}


def _input_file(
    path: Path,
    root: Path,
    *,
    logical_name: str,
    required: bool,
) -> dict[str, Any]:
    row: dict[str, Any] = {
        "logical_name": logical_name,
        "relative_path": _path(path, root),
        "path": _path(path, root),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "format": path.suffix.lower().lstrip(".") or "binary",
        "readable": True,
        "required_or_optional": "required" if required else "optional",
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


def _discover_layout(
    input_dir: Path, config: SinglePublicationConfig
) -> tuple[str, Path, Path, Path, Path]:
    minimals = sorted(input_dir.rglob("minimal_run.report.json"))
    if len(minimals) != 1:
        raise ValueError(
            f"{config.profile}: expected exactly one minimal_run.report.json; "
            f"found {len(minimals)}: {[str(value) for value in minimals]}"
        )
    work_dir = minimals[0].parent
    targets = sorted(input_dir.rglob("*.no_watermark.*.mono.pdf"))
    if len(targets) != 1:
        raise ValueError(
            f"{config.profile}: expected exactly one final no-watermark mono PDF; "
            f"found {len(targets)}"
        )
    target_match = _TARGET_NAME.fullmatch(targets[0].name)
    if target_match is None:
        raise ValueError(f"invalid final target filename: {targets[0].name}")
    sample_id = target_match.group("sample")
    if config.expected_sample_id is not None and sample_id != config.expected_sample_id:
        raise ValueError(
            f"{config.profile}: discovered sample {sample_id!r}, "
            f"expected {config.expected_sample_id!r}"
        )
    decisions = input_dir / f"{sample_id}.decisions.json"
    work_source = work_dir / "input.pdf"
    return sample_id, work_dir, work_source, decisions, targets[0]


def _canonical_source(
    sample_id: str, work_source: Path, repo_root: Path
) -> tuple[Path, dict[str, Any]]:
    preferred = repo_root / "examples/ci" / f"{sample_id}.pdf"
    work_identity = pdf_content_identity(work_source)
    if preferred.is_file():
        candidates = [preferred]
    else:
        candidates = sorted((repo_root / "examples/ci").glob("*.pdf"))
    candidate_rows: list[dict[str, Any]] = []
    matched: list[Path] = []
    for candidate in candidates:
        try:
            identity = pdf_content_identity(candidate)
            status = "MATCH" if identity == work_identity else "MISMATCH"
        except Exception as error:  # pragma: no cover - corrupt candidate evidence
            identity = None
            status = f"UNREADABLE:{type(error).__name__}"
        candidate_rows.append(
            {
                "path": _path(candidate, repo_root),
                "status": status,
                "identity": identity,
            }
        )
        if status == "MATCH":
            matched.append(candidate)
    if len(matched) != 1:
        raise ValueError(
            f"{sample_id}: canonical source identity matches={len(matched)}; "
            f"candidates={candidate_rows}"
        )
    return matched[0], {
        "status": "MATCH",
        "gate": "PAGE_GEOMETRY_NORMALIZED_TEXT_AND_72DPI_RENDER",
        "preferred_source_present": preferred.is_file(),
        "candidates": candidate_rows,
        "content_identity": work_identity,
    }


def discover_single_publication(
    input_dir: Path,
    repo_root: Path,
    run_id: str,
    config: SinglePublicationConfig,
    *,
    enforce_repository_layout: bool = True,
) -> dict[str, Any]:
    from evaluation.harness.e01_bridge import decision_term_pairs

    input_dir = input_dir.resolve()
    if enforce_repository_layout:
        expected_root = (repo_root / config.input_root).resolve()
        if input_dir != expected_root:
            raise ValueError(f"{config.profile} profile requires {expected_root}")
    sample_id, work_dir, work_source, decisions, target = _discover_layout(
        input_dir, config
    )
    required = {
        "canonical source PDF": None,
        "derived work source PDF": work_source,
        "project target PDF": target,
        "decisions": decisions,
        "translate tracking": work_dir / "translate_tracking.json",
        "chain report": work_dir / "chain_report.json",
        "chain translation": work_dir / "chain_translation.report.json",
        "minimal run": work_dir / "minimal_run.report.json",
    }
    preliminary_missing = [
        name
        for name, path in required.items()
        if path is not None and not path.is_file()
    ]
    if preliminary_missing:
        raise ValueError(
            f"{sample_id}: missing required inputs: {', '.join(preliminary_missing)}"
        )
    canonical_source, source_gate = _canonical_source(sample_id, work_source, repo_root)
    required["canonical source PDF"] = canonical_source

    decision_payload = read_json(decisions)
    if not isinstance(decision_payload, dict):
        raise ValueError(f"{decisions} must contain an object")
    if decision_payload.get("sample") not in (None, sample_id):
        raise ValueError(f"{decisions}: decision sample does not match {sample_id}")
    term_pairs = decision_term_pairs(decision_payload)
    if not term_pairs or any(
        not source.strip() or not target_text.strip()
        for source, target_text in term_pairs
    ):
        raise ValueError(config.missing_terms_code)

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
    target_match = _TARGET_NAME.fullmatch(target.name)
    if (
        target_match is None
        or target_match.group("language").lower() != config.target_lang
    ):
        raise ValueError(
            f"{sample_id}: target PDF does not encode required {config.target_lang} target"
        )
    minimal_target = Path(
        str((minimal.get("output") or {}).get("no_watermark_mono") or "")
    ).name
    if minimal_target != target.name:
        raise ValueError(
            f"{sample_id}: minimal_run final PDF {minimal_target!r} "
            f"does not match {target.name!r}"
        )
    if str(chain_translation.get("language", "")).lower() != config.target_lang:
        raise ValueError(f"{sample_id}: chain language is not {config.target_lang}")
    successful = [
        value
        for value in chain_translation.get("chains", [])
        if isinstance(value, dict)
        and value.get("outcome", value.get("result_state")) == "joint_success"
    ]
    members = sum(len(value.get("ordered_source_refs", [])) for value in successful)

    source_gate.update(
        {
            "canonical_source_sha256": sha256_file(canonical_source),
            "derived_work_source_sha256": sha256_file(work_source),
            "byte_identical": sha256_file(canonical_source) == sha256_file(work_source),
        }
    )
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
            "reason_code": "OPTIONAL_SIDECAR_MISSING",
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
        "direction": config.direction,
        "direction_label": config.direction_label,
        "source_lang": config.source_lang,
        "target_lang": config.target_lang,
        "source_pdf": _path(canonical_source, repo_root),
        "derived_work_source_pdf": _path(work_source, repo_root),
        "target_pdf": _path(target, repo_root),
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
        "trace_expectations": {
            "chain": {"chains": len(successful), "members": members}
        },
        "mqm_status": "N_A_NO_CHAIN" if not successful else "ELIGIBLE",
        "source_sidecar_identity": source_gate,
    }
    payload = {
        "schema_version": 1,
        "run_id": run_id,
        "arm_id": run_id,
        "profile": config.profile,
        "run_label": config.run_label,
        "direction": config.direction_label,
        "source_lang": config.source_lang,
        "target_lang": config.target_lang,
        "protected_input_root": _path(input_dir, repo_root),
        "expected_documents": [sample_id],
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
    known_roles = {
        canonical_source.resolve(): ("canonical source PDF", True),
        work_source.resolve(): ("derived work source PDF", True),
        target.resolve(): ("project target PDF", True),
        decisions.resolve(): ("decisions", True),
        **{
            path.resolve(): (
                logical,
                logical
                in {"translate_tracking", "chain", "chain_translation", "minimal_run"},
            )
            for logical, path in sidecar_paths.items()
            if path.is_file()
        },
    }
    frozen_paths = sorted(
        {
            canonical_source.resolve(),
            target.resolve(),
            decisions.resolve(),
            *(value.resolve() for value in work_dir.rglob("*") if value.is_file()),
        }
    )
    input_files: list[dict[str, Any]] = []
    for path in frozen_paths:
        role = known_roles.get(path)
        if role is None:
            role = (f"sidecar:{path.relative_to(work_dir).as_posix()}", False)
        input_files.append(
            _input_file(
                path,
                repo_root,
                logical_name=role[0],
                required=role[1],
            )
        )
    frozen["input_files"] = input_files
    return enriched


def _write_json_atomic(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    temporary.replace(path)


def write_m0_records(manifest: dict[str, Any], run_root: Path, root: Path) -> None:
    """Write the two M0-only discovery/protection records atomically."""
    if not is_single_publication_profile(manifest):
        return
    document = manifest["documents"][0]
    _write_json_atomic(
        run_root / "input_discovery.json",
        {
            "schema_version": 1,
            "profile": manifest["profile"],
            "run_id": manifest["run_id"],
            "run_label": manifest["run_label"],
            "direction": manifest["direction"],
            "sample_id": document["sample_id"],
            "source_identity": document["source_sidecar_identity"],
            "files": document["input_files"],
        },
    )
    candidate_roots = (
        str(manifest["protected_input_root"]),
        str(document["source_pdf"]),
        "babeldoc",
        "evaluation/runs/project_NEA",
        "evaluation/runs/project_T3",
        "evaluation/runs/project_T4",
        "evaluation/runs/project_T5",
    )
    resolved_run = run_root.resolve()
    protected_roots = tuple(
        value
        for value in candidate_roots
        if not resolved_run.is_relative_to((root / value).resolve())
    )
    _write_json_atomic(
        run_root / "protected_inputs.json",
        {
            "schema_version": 1,
            "repository_head": manifest.get("repository_head_at_prepare"),
            "babeldoc_tree": manifest.get("babeldoc_tree_at_prepare"),
            "snapshot": protected_snapshot(root, protected_roots),
        },
    )


__all__ = [
    "BASELINE_COMPARISON_PROFILES",
    "SINGLE_PUBLICATION_PROFILES",
    "SinglePublicationConfig",
    "discover_single_publication",
    "is_single_publication_profile",
    "pdf_content_identity",
    "supports_baseline_comparison",
    "write_m0_records",
]

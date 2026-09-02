"""Blind, file-only VLM trial-reading preparation and aggregation harness.

This module never starts a model or contacts a service.  It freezes PDF
identities, creates anonymous visual/text evidence, validates hand-off JSON,
and deterministically maps and aggregates completed blind reviews.
"""

from __future__ import annotations

import argparse
import copy
import csv
import datetime as dt
import hashlib
import json
import math
import re
import secrets
import statistics
import sys
from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

import pymupdf
from evaluation.harness.manifest import canonical_sha256
from evaluation.harness.manifest import repo_root
from evaluation.harness.manifest import sha256_file

ROOT = repo_root(Path(__file__))
DEFAULT_RUN_ROOT = ROOT / "evaluation/runs/trial_reading"
DEFAULT_RUNTIME_BASE = ROOT / ".runtime/evaluation/trial_reading"
RUN_ROOT = DEFAULT_RUN_ROOT
ANON_ROOT = RUN_ROOT / "anonymous"
RUNTIME_BASE = DEFAULT_RUNTIME_BASE
RUN_NAME: str | None = None
PROMPT_ROOT = ROOT / "evaluation/prompts"
SCHEMA_ROOT = ROOT / "evaluation/schemas"
SCHEMA_VERSION = 1
MODEL = "gpt-5.6-sol"
REASONING = "high"
BACKEND = "codex_subagent"
DIMENSIONS = (
    "legibility_comfort",
    "navigation_reading_order",
    "local_language_readability",
    "editorial_integration",
    "overall_readability",
)
PAGE_LABELS = {
    "reading_content",
    "intentional_blank_or_nonreading",
    "unclear",
}
BOUNDARY_LABELS = {
    "same_article",
    "new_article_or_section",
    "non_reading_or_blank",
    "unclear",
}
EXPECTED_T5 = {
    "ABB-zh",
    "AramcoWorld-en-v2",
    "bull-zh",
    "CERNCourier-en",
    "Courier-en",
    "Courier-zh",
    "FD-en-v2",
    "fd-zh",
    "HuaweiTech-zh",
    "ITU-zh",
    "Vogue-en",
    "WIPO-zh",
}
BASE_GROUPS: dict[str, dict[str, Any]] = {
    "T5": {
        "project_manifest": "evaluation/runs/project_T5/input_manifest.json",
        "baseline_manifest": (
            "evaluation/runs/project_T5/baseline_reference/input_manifest.json"
        ),
        "documents": EXPECTED_T5,
        "pages": 85,
        "boundaries": 73,
        "result_root": "evaluation/runs/project_T5/trial_reading",
        "comparison": "evaluation/runs/project_T5/comparison/vlm_trial_reading.md",
    },
    "NEA": {
        "project_manifest": ("evaluation/runs/project_NEA/project/input_manifest.json"),
        "baseline_manifest": (
            "evaluation/runs/project_NEA/project/baseline_reference/input_manifest.json"
        ),
        "documents": {"NEA_Arts-whole-en"},
        "pages": 24,
        "boundaries": 23,
        "result_root": "evaluation/runs/project_NEA/trial_reading",
        "comparison": "evaluation/runs/project_NEA/comparison/vlm_trial_reading.md",
    },
    "nuclear": {
        "project_manifest": (
            "evaluation/runs/project_nuclear/project/input_manifest.json"
        ),
        "baseline_manifest": (
            "evaluation/runs/project_nuclear/project/baseline_reference/input_manifest.json"
        ),
        "documents": {"nuclear-fuel-cycle-bulletin-zh"},
        "pages": 36,
        "boundaries": 35,
        "result_root": "evaluation/runs/project_nuclear/trial_reading",
        "comparison": (
            "evaluation/runs/project_nuclear/comparison/vlm_trial_reading.md"
        ),
    },
}
GROUPS: dict[str, dict[str, Any]] = copy.deepcopy(BASE_GROUPS)
BATCHES: dict[str, list[str]] = {
    "B01": ["ABB-zh", "Courier-en"],
    "B02": ["AramcoWorld-en-v2", "Courier-zh"],
    "B03": ["bull-zh", "ITU-zh"],
    "B04": ["CERNCourier-en", "FD-en-v2", "Vogue-en"],
    "B05": ["fd-zh", "HuaweiTech-zh", "WIPO-zh"],
    "B06": ["NEA_Arts-whole-en"],
    "B07": ["nuclear-fuel-cycle-bulletin-zh"],
}
GROUP_BATCHES = {"T5": list(BATCHES)[:5], "NEA": ["B06"], "nuclear": ["B07"]}
NUCLEAR_TARGET_HASHES = {
    "project": "79c408a19f01c358a5de95037698698c0336977a2c115adef6ede34f765d6c67",
    "baseline": "c8f58730da16676b56c99610e03805bd519030808c9f4194fc8ef68ce2a30814",
}
FORBIDDEN_ANON_NAMES = ("project", "baseline", "t5", "nea", "nuclear", "babeldoc")
REFRESH_BASELINE_MODEL = "gpt-4o-mini"
OLD_RUN_ROOT = ROOT / "evaluation/runs/trial_reading"


def configure_run(run_name: str | None) -> None:
    """Select an isolated run namespace while preserving every legacy default."""
    global RUN_NAME, RUN_ROOT, ANON_ROOT, RUNTIME_BASE, GROUPS
    if run_name is not None and not re.fullmatch(r"[A-Za-z0-9_-]+", run_name):
        raise VTRValidationError("run name must contain only letters, digits, _ or -")
    RUN_NAME = run_name
    if run_name is None:
        RUN_ROOT = DEFAULT_RUN_ROOT
        RUNTIME_BASE = DEFAULT_RUNTIME_BASE
        GROUPS = copy.deepcopy(BASE_GROUPS)
    else:
        RUN_ROOT = ROOT / "evaluation/runs" / f"trial_reading_{run_name}"
        RUNTIME_BASE = ROOT / ".runtime/evaluation" / f"trial_reading_{run_name}"
        GROUPS = copy.deepcopy(BASE_GROUPS)
        for group, spec in GROUPS.items():
            spec["baseline_manifest"] = str(
                (RUN_ROOT / "input_manifests" / f"{group}_baseline.json")
                .relative_to(ROOT)
                .as_posix()
            )
        if run_name == "v2":
            GROUPS["T5"].update(
                result_root="evaluation/runs/project_T5/trial_reading_gpt4omini",
                comparison="evaluation/runs/project_T5/comparison/vlm_trial_reading_gpt4omini.md",
            )
            GROUPS["NEA"].update(
                result_root="evaluation/runs/project_NEA/trial_reading_gpt4omini",
                comparison="evaluation/runs/project_NEA/comparison/vlm_trial_reading_gpt4omini.md",
            )
            GROUPS["nuclear"].update(
                result_root="evaluation/runs/project_nuclear/trial_reading_gpt4omini",
                comparison="evaluation/runs/project_nuclear/comparison/vlm_trial_reading_gpt4omini.md",
            )
    ANON_ROOT = RUN_ROOT / "anonymous"


class VTRValidationError(RuntimeError):
    """A fail-closed trial-reading validation error."""


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise VTRValidationError(f"cannot read JSON {path}: {error}") from error


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    temporary.replace(path)


def _write_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def _abs(value: str | Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (ROOT / path).resolve()


def _rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def _prompt(name: str) -> tuple[str, str]:
    path = PROMPT_ROOT / name
    if not path.is_file():
        raise VTRValidationError(f"missing prompt: {path}")
    return str(path.resolve()), sha256_file(path)


def _pdf_identity(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise VTRValidationError(f"missing PDF: {path}")
    try:
        document = pymupdf.open(path)
        if not document.is_pdf or document.needs_pass:
            raise VTRValidationError(f"unusable PDF: {path}")
        pages = len(document)
        sizes = [[float(page.rect.width), float(page.rect.height)] for page in document]
        document.close()
    except VTRValidationError:
        raise
    except Exception as error:
        raise VTRValidationError(f"cannot open PDF {path}: {error}") from error
    return {
        "path": _rel(path),
        "sha256": sha256_file(path),
        "bytes": path.stat().st_size,
        "pages": pages,
        "page_sizes": sizes,
    }


def _manifest_documents(path: Path) -> dict[str, dict[str, Any]]:
    manifest = _read_json(path)
    documents = manifest.get("documents") if isinstance(manifest, dict) else None
    if not isinstance(documents, list):
        raise VTRValidationError(f"{path}: documents must be an array")
    by_id = {}
    for row in documents:
        if not isinstance(row, dict) or not isinstance(row.get("sample_id"), str):
            raise VTRValidationError(f"{path}: invalid document row")
        if row["sample_id"] in by_id:
            raise VTRValidationError(f"{path}: duplicate {row['sample_id']}")
        by_id[row["sample_id"]] = row
    return by_id


def _path_under(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _inventory_pdf(path: Path, baseline_root: Path) -> dict[str, Any]:
    row: dict[str, Any] = {
        "relative_path": path.resolve().relative_to(baseline_root.resolve()).as_posix(),
        "repository_path": _rel(path),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "is_pdf": path.suffix.lower() == ".pdf",
        "openable": False,
        "renderable": False,
        "pages": None,
        "page_sizes": [],
        "render_pixel_sha256": [],
        "error": None,
    }
    if not row["is_pdf"]:
        return row
    document = None
    try:
        document = pymupdf.open(path)
        if not document.is_pdf or document.needs_pass:
            raise VTRValidationError("not an unencrypted PDF")
        row["openable"] = True
        row["pages"] = len(document)
        for page in document:
            width, height = float(page.rect.width), float(page.rect.height)
            if not all(math.isfinite(value) and value > 0 for value in (width, height)):
                raise VTRValidationError("page size is non-finite or non-positive")
            row["page_sizes"].append([width, height])
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False)
            row["render_pixel_sha256"].append(
                hashlib.sha256(pixmap.samples).hexdigest()
            )
        row["renderable"] = True
    except Exception as error:
        row["error"] = str(error)
    finally:
        if document is not None:
            document.close()
    return row


def _baseline_inventory(baseline_root: Path) -> dict[str, Any]:
    baseline_root = baseline_root.resolve()
    if not baseline_root.is_dir() or not _path_under(baseline_root, ROOT):
        raise VTRValidationError(
            f"baseline root must be an existing repository directory: {baseline_root}"
        )
    files = sorted(path for path in baseline_root.rglob("*") if path.is_file())
    if not files:
        raise VTRValidationError(f"baseline root is empty: {baseline_root}")
    rows = [_inventory_pdf(path, baseline_root) for path in files]
    inventory = {
        "schema_version": 1,
        "baseline_root": _rel(baseline_root),
        "declared_translation_model": REFRESH_BASELINE_MODEL,
        "model_identity_basis": "run input-source declaration; PDF content was not used to infer the model",
        "directory_names": sorted(
            path.name for path in baseline_root.iterdir() if path.is_dir()
        ),
        "file_count": len(rows),
        "files": rows,
    }
    _write_json(RUN_ROOT / "baseline_inventory.json", inventory)
    bad = [
        row["relative_path"] for row in rows if row["is_pdf"] and not row["renderable"]
    ]
    if bad:
        raise VTRValidationError(f"unopenable/unrenderable baseline PDFs: {bad}")
    return inventory


def _inventory_group_directory(
    baseline_root: Path, inventory: dict[str, Any], group: str
) -> tuple[Path, str]:
    wanted = group.lower()
    matches = [
        path
        for path in baseline_root.iterdir()
        if path.is_dir() and path.name.lower() == wanted
    ]
    if len(matches) != 1:
        raise VTRValidationError(
            f"{group}: expected exactly one case-insensitive baseline directory, found {[p.name for p in matches]}"
        )
    actual = matches[0]
    if actual.name not in inventory["directory_names"]:
        raise VTRValidationError(f"{group}: actual directory absent from inventory")
    return actual, actual.name


def _select_baseline_pdf(
    group: str,
    group_dir: Path,
    sample_id: str,
    direction: str,
) -> tuple[Path, str]:
    language = "en" if direction == "zh-en" else "zh"
    exact_names = [
        f"{sample_id}.no_watermark.{language}.mono.pdf",
        f"{sample_id}.{language}.mono.pdf",
    ]
    files = [path for path in group_dir.rglob("*.pdf") if path.is_file()]
    for index, name in enumerate(exact_names):
        matches = [path for path in files if path.name == name]
        if matches:
            if len(matches) != 1:
                raise VTRValidationError(
                    f"{group}/{sample_id}: multiple exact legal candidates for {name}"
                )
            method = (
                "canonical_sample_target_suffix_preferred_no_watermark"
                if index == 0
                else "canonical_sample_target_suffix_exact_mono"
            )
            return matches[0].resolve(), method
    raise VTRValidationError(
        f"{group}/{sample_id}: no exact final mono PDF for target suffix {language}"
    )


def _old_frozen_documents() -> dict[str, dict[str, Any]]:
    old_path = OLD_RUN_ROOT / "frozen_inputs.json"
    old = _read_json(old_path)
    return _all_documents(old)


def _write_refresh_manifests(
    baseline_root: Path, inventory: dict[str, Any]
) -> tuple[dict[str, Any], list[str]]:
    inventory_by_repo_path = {row["repository_path"]: row for row in inventory["files"]}
    old_documents = _old_frozen_documents()
    deltas: list[dict[str, Any]] = []
    unchanged: list[str] = []
    manifest_hashes: dict[str, str] = {}
    for group, spec in GROUPS.items():
        group_dir, actual_directory_name = _inventory_group_directory(
            baseline_root, inventory, group
        )
        project_manifest = _abs(spec["project_manifest"])
        project_rows = _manifest_documents(project_manifest)
        if set(project_rows) != set(spec["documents"]):
            raise VTRValidationError(f"{group}: project manifest frozen set mismatch")
        documents = []
        for sample_id in sorted(spec["documents"]):
            project = project_rows[sample_id]
            old = old_documents[sample_id]
            direction = project.get("direction")
            if direction != old["direction"] or direction not in {"zh-en", "en-zh"}:
                raise VTRValidationError(f"{group}/{sample_id}: direction changed")
            source = _pdf_identity(_abs(project["source_pdf"]))
            project_target = _pdf_identity(_abs(project["target_pdf"]))
            for label, current, prior in (
                ("source", source, old["source"]),
                ("project", project_target, old["project"]),
            ):
                if (
                    current["path"] != prior["path"]
                    or current["sha256"] != prior["sha256"]
                    or current["pages"] != prior["pages"]
                ):
                    raise VTRValidationError(
                        f"{group}/{sample_id}: protected {label} identity changed since T6-01"
                    )
            target_path, discovery_method = _select_baseline_pdf(
                group, group_dir, sample_id, direction
            )
            if not _path_under(target_path, baseline_root):
                raise VTRValidationError(
                    f"{group}/{sample_id}: selected target escapes baseline root"
                )
            target = inventory_by_repo_path.get(_rel(target_path))
            if target is None or not target["openable"] or not target["renderable"]:
                raise VTRValidationError(
                    f"{group}/{sample_id}: selected target lacks a valid inventory record"
                )
            if target["pages"] not in {source["pages"], project_target["pages"]}:
                raise VTRValidationError(
                    f"{group}/{sample_id}: source/project/new baseline page counts differ"
                )
            if target["sha256"] == old["baseline"]["sha256"]:
                unchanged.append(sample_id)
            row = {
                "sample_id": sample_id,
                "direction": direction,
                "source_pdf": source["path"],
                "target_pdf": target["repository_path"],
                "source_sha256": source["sha256"],
                "target_sha256": target["sha256"],
                "source_pages": source["pages"],
                "target_pages": target["pages"],
                "source_bytes": source["bytes"],
                "target_bytes": target["bytes"],
                "source_page_sizes": source["page_sizes"],
                "target_page_sizes": target["page_sizes"],
                "baseline_translation_model": REFRESH_BASELINE_MODEL,
                "input_discovery_method": discovery_method,
            }
            documents.append(row)
            deltas.append(
                {
                    "group": group,
                    "sample_id": sample_id,
                    "old_baseline": {
                        key: old["baseline"][key]
                        for key in ("path", "sha256", "bytes", "pages")
                    },
                    "new_baseline": {
                        "path": target["repository_path"],
                        "sha256": target["sha256"],
                        "bytes": target["bytes"],
                        "pages": target["pages"],
                    },
                    "unchanged_hash": target["sha256"] == old["baseline"]["sha256"],
                }
            )
        page_count = sum(row["target_pages"] for row in documents)
        if page_count != spec["pages"]:
            raise VTRValidationError(
                f"{group}: expected {spec['pages']} new baseline pages, found {page_count}"
            )
        manifest = {
            "schema_version": 1,
            "run_name": RUN_NAME,
            "group": group,
            "arm_id": "baseline",
            "baseline_translation_model": REFRESH_BASELINE_MODEL,
            "baseline_root": _rel(baseline_root),
            "actual_group_directory": actual_directory_name,
            "project_manifest": _rel(project_manifest),
            "document_count": len(documents),
            "page_count": page_count,
            "documents": documents,
        }
        path = RUN_ROOT / "input_manifests" / f"{group}_baseline.json"
        _write_json(path, manifest)
        manifest_hashes[group] = sha256_file(path)
    delta = {
        "schema_version": 1,
        "run_name": RUN_NAME,
        "old_run": _rel(OLD_RUN_ROOT),
        "new_baseline_root": _rel(baseline_root),
        "documents": sorted(deltas, key=lambda row: (row["group"], row["sample_id"])),
        "unchanged_hash_samples": sorted(unchanged),
    }
    _write_json(RUN_ROOT / "input_delta.json", delta)
    return {"manifest_hashes": manifest_hashes, "input_delta": delta}, unchanged


def refresh_prepare(group: str, baseline_root: str) -> None:
    if RUN_NAME is None:
        raise VTRValidationError("refresh-prepare requires an explicit --run-name")
    if RUN_ROOT == OLD_RUN_ROOT:
        raise VTRValidationError("refresh run may not target the T6-01 run root")
    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    legacy_ignores = (OLD_RUN_ROOT / ".gitignore").read_text(encoding="utf-8")
    refresh_exceptions = """!baseline_inventory.json
!input_delta.json
!input_manifests/
!input_manifests/*.json
!boundary_import_audit.json
!prep_audit.json
!controller_ledger.jsonl
!refresh_prep_independent_audit.json
"""
    _write_text(RUN_ROOT / ".gitignore", legacy_ignores + refresh_exceptions)
    root = _abs(baseline_root)
    inventory = _baseline_inventory(root)
    manifest_status, unchanged = _write_refresh_manifests(root, inventory)
    if unchanged:
        raise VTRValidationError(
            "new baseline target hash equals old baseline for samples requiring confirmation: "
            + ", ".join(unchanged)
        )
    prepare(group)
    print(
        json.dumps(
            {
                "status": "REFRESH_PREPARED",
                "group": group,
                "run_name": RUN_NAME,
                "baseline_root": _rel(root),
                **manifest_status,
            },
            indent=2,
        )
    )


def discover_inputs() -> dict[str, Any]:
    """Read and independently verify all six preferred manifests and PDFs."""
    frozen: dict[str, Any] = {"schema_version": SCHEMA_VERSION, "groups": {}}
    for group, spec in GROUPS.items():
        project_manifest = _abs(spec["project_manifest"])
        baseline_manifest = _abs(spec["baseline_manifest"])
        if not project_manifest.is_file() or not baseline_manifest.is_file():
            raise VTRValidationError(
                f"{group}: preferred project/baseline manifests are missing"
            )
        project_rows = _manifest_documents(project_manifest)
        baseline_rows = _manifest_documents(baseline_manifest)
        baseline_manifest_value = _read_json(baseline_manifest)
        refresh_baseline_root = None
        if RUN_NAME is not None:
            if (
                baseline_manifest_value.get("run_name") != RUN_NAME
                or baseline_manifest_value.get("group") != group
                or baseline_manifest_value.get("baseline_translation_model")
                != REFRESH_BASELINE_MODEL
            ):
                raise VTRValidationError(
                    f"{group}: refresh baseline manifest identity is invalid"
                )
            refresh_baseline_root = _abs(baseline_manifest_value["baseline_root"])
        expected = set(spec["documents"])
        if set(project_rows) != expected or set(baseline_rows) != expected:
            raise VTRValidationError(
                f"{group}: document set mismatch; project={sorted(project_rows)}, "
                f"baseline={sorted(baseline_rows)}, expected={sorted(expected)}"
            )
        documents: list[dict[str, Any]] = []
        total_pages = 0
        directions: Counter[str] = Counter()
        for document_id in sorted(expected):
            project = project_rows[document_id]
            baseline = baseline_rows[document_id]
            direction = project.get("direction")
            if (
                direction not in {"zh-en", "en-zh"}
                or baseline.get("direction") != direction
            ):
                raise VTRValidationError(f"{group}/{document_id}: ambiguous direction")
            source = _pdf_identity(_abs(project["source_pdf"]))
            baseline_source = _pdf_identity(_abs(baseline["source_pdf"]))
            project_target = _pdf_identity(_abs(project["target_pdf"]))
            baseline_target = _pdf_identity(_abs(baseline["target_pdf"]))
            if refresh_baseline_root is not None and not _path_under(
                _abs(baseline["target_pdf"]), refresh_baseline_root
            ):
                raise VTRValidationError(
                    f"{group}/{document_id}: baseline target escapes declared refresh root"
                )
            manifest_counts = {
                int(project.get("source_pages", -1)),
                int(project.get("target_pages", -2)),
                int(baseline.get("source_pages", -3)),
                int(baseline.get("target_pages", -4)),
            }
            actual_counts = {
                source["pages"],
                baseline_source["pages"],
                project_target["pages"],
                baseline_target["pages"],
            }
            if len(manifest_counts) != 1 or len(actual_counts) != 1:
                raise VTRValidationError(
                    f"{group}/{document_id}: project/baseline page counts differ"
                )
            if source["sha256"] != baseline_source["sha256"]:
                raise VTRValidationError(
                    f"{group}/{document_id}: source identity differs between arms"
                )
            for row, identity, label in (
                (project, source, "source"),
                (project, project_target, "project target"),
                (baseline, baseline_target, "baseline target"),
            ):
                key = "source_sha256" if label == "source" else "target_sha256"
                if row.get(key) != identity["sha256"]:
                    raise VTRValidationError(
                        f"{group}/{document_id}: {label} hash differs from manifest"
                    )
            pages = source["pages"]
            total_pages += pages
            directions[direction] += pages
            target_language = "English" if direction == "zh-en" else "Chinese"
            documents.append(
                {
                    "document_id": document_id,
                    "direction": direction,
                    "target_language": target_language,
                    "pages": pages,
                    "source": source,
                    "project": project_target,
                    "baseline": baseline_target,
                    "machine_hint_sidecars": {
                        name: value.get("path") if isinstance(value, dict) else value
                        for name, value in project.get("sidecars", {}).items()
                        if name in {"article_ir", "chain", "page_classify"}
                    },
                }
            )
            if RUN_NAME is not None:
                documents[-1].update(
                    baseline_translation_model=baseline.get(
                        "baseline_translation_model"
                    ),
                    baseline_input_discovery_method=baseline.get(
                        "input_discovery_method"
                    ),
                )
        if total_pages != spec["pages"]:
            raise VTRValidationError(
                f"{group}: expected {spec['pages']} pages, found {total_pages}"
            )
        if sum(row["pages"] - 1 for row in documents) != spec["boundaries"]:
            raise VTRValidationError(f"{group}: adjacent boundary count mismatch")
        if group == "T5" and directions != Counter({"zh-en": 52, "en-zh": 33}):
            raise VTRValidationError(f"T5: direction counts mismatch: {directions}")
        if group == "nuclear" and RUN_NAME is None:
            row = documents[0]
            for arm in ("project", "baseline"):
                if row[arm]["sha256"] != NUCLEAR_TARGET_HASHES[arm]:
                    raise VTRValidationError(
                        f"nuclear: {arm} hash disagrees with comparison report"
                    )
        frozen["groups"][group] = {
            "project_manifest": {
                "path": _rel(project_manifest),
                "sha256": sha256_file(project_manifest),
            },
            "baseline_manifest": {
                "path": _rel(baseline_manifest),
                "sha256": sha256_file(baseline_manifest),
            },
            "document_count": len(documents),
            "page_count": total_pages,
            "boundary_count": sum(row["pages"] - 1 for row in documents),
            "direction_page_counts": dict(sorted(directions.items())),
            "documents": documents,
        }
    frozen["totals"] = {
        "documents": 14,
        "pages": 145,
        "boundaries": 131,
        "candidate_pdfs": 28,
    }
    if RUN_NAME is not None:
        models = {
            row.get("baseline_translation_model")
            for group_row in frozen["groups"].values()
            for row in group_row["documents"]
        }
        if models != {REFRESH_BASELINE_MODEL}:
            raise VTRValidationError(
                f"refresh manifests must declare only {REFRESH_BASELINE_MODEL}: {models}"
            )
        frozen["run_name"] = RUN_NAME
    frozen["prompts"] = {
        name: {"path": path, "sha256": digest}
        for name in ("vtr_boundary_v1.md", "vtr_reader_v1.md", "vtr_adjudicator_v1.md")
        for path, digest in [_prompt(name)]
    }
    frozen["schemas"] = {
        path.name: {"path": str(path.resolve()), "sha256": sha256_file(path)}
        for path in sorted(SCHEMA_ROOT.glob("vtr_*_v1.schema.json"))
    }
    hash_payload = copy.deepcopy(frozen)
    frozen["run_hash"] = canonical_sha256(hash_payload)[:24]
    return frozen


def _all_documents(frozen: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        row["document_id"]: {**row, "group": group}
        for group, group_row in frozen["groups"].items()
        for row in group_row["documents"]
    }


def _runtime_mapping(frozen: dict[str, Any]) -> tuple[dict[str, Any], Path]:
    path = RUNTIME_BASE / frozen["run_hash"] / "candidate_mapping.json"
    documents = _all_documents(frozen)
    if path.is_file():
        mapping = _read_json(path)
    else:
        mapping = {"schema_version": 1, "run_hash": frozen["run_hash"], "documents": {}}
        for document_id, row in sorted(documents.items()):
            arms = ["project", "baseline"]
            if secrets.randbelow(2):
                arms.reverse()
            mapping["documents"][document_id] = {
                "group": row["group"],
                "document_token": f"doc_{secrets.token_hex(6)}",
                "source_token": f"source_{secrets.token_hex(4)}",
                "candidate_tokens": {
                    "project": f"candidate_{secrets.token_hex(4)}",
                    "baseline": f"candidate_{secrets.token_hex(4)}",
                },
                "r1_arm_order": arms,
            }
        _write_json(path, mapping)
    if mapping.get("run_hash") != frozen["run_hash"]:
        raise VTRValidationError("candidate mapping run hash mismatch")
    if set(mapping.get("documents", {})) != set(documents):
        raise VTRValidationError("candidate mapping document set is incomplete")
    tokens: list[str] = []
    for document_id, row in mapping["documents"].items():
        if row.get("group") != documents[document_id]["group"]:
            raise VTRValidationError("candidate mapping group mismatch")
        tokens.extend([row["document_token"], row["source_token"]])
        tokens.extend(row["candidate_tokens"].values())
        if set(row["r1_arm_order"]) != {"project", "baseline"}:
            raise VTRValidationError("candidate mapping R1 order is invalid")
    if len(tokens) != len(set(tokens)):
        raise VTRValidationError("anonymous tokens are not globally unique")
    return mapping, path


def _normalize_text(value: str) -> str:
    return " ".join(value.split())


def _render_pdf(pdf_path: Path, output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    try:
        document = pymupdf.open(pdf_path)
        rows = []
        for number, page in enumerate(document, 1):
            image_path = output_dir / f"page_{number:03d}.png"
            if not image_path.is_file():
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False)
                pixmap.save(image_path)
            else:
                pixmap = pymupdf.Pixmap(image_path)
            blocks = []
            for block in page.get_text("blocks", sort=True):
                text = str(block[4])
                normalized = _normalize_text(text)
                blocks.append(
                    {
                        "bbox": [float(value) for value in block[:4]],
                        "text": text,
                        "normalized_text_sha256": hashlib.sha256(
                            normalized.encode("utf-8")
                        ).hexdigest(),
                    }
                )
            text_path = output_dir / f"page_{number:03d}.text.json"
            normalized_page_text = _normalize_text(
                "\n".join(block["text"] for block in blocks)
            )
            _write_json(
                text_path,
                {
                    "page": number,
                    "blocks": blocks,
                    "normalized_text_sha256": hashlib.sha256(
                        normalized_page_text.encode("utf-8")
                    ).hexdigest(),
                },
            )
            if not image_path.is_file() or image_path.stat().st_size == 0:
                raise VTRValidationError(f"render failed: {image_path}")
            rows.append(
                {
                    "page": number,
                    "image_path": str(image_path.resolve()),
                    "image_sha256": sha256_file(image_path),
                    "text_layer_path": str(text_path.resolve()),
                    "text_layer_sha256": sha256_file(text_path),
                    "pixel_width": pixmap.width,
                    "pixel_height": pixmap.height,
                    "render_matrix": [3, 3],
                    "approximate_dpi": 216,
                }
            )
        document.close()
    except VTRValidationError:
        raise
    except Exception as error:
        raise VTRValidationError(
            f"render/extraction failed for {pdf_path}: {error}"
        ) from error
    return rows


def _safe_hint_json(value: str | None) -> Any:
    if not value:
        return None
    path = _abs(value)
    return _read_json(path) if path.is_file() else None


def _machine_hints(
    document: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sidecars = document["machine_hint_sidecars"]
    article = _safe_hint_json(sidecars.get("article_ir")) or {}
    chain = _safe_hint_json(sidecars.get("chain")) or {}
    classify = _safe_hint_json(sidecars.get("page_classify")) or {}
    by_page = article.get("by_page", {}) if isinstance(article, dict) else {}
    page_kinds: dict[int, dict[str, Any]] = {}
    for row in classify.get("pages", []) if isinstance(classify, dict) else []:
        if isinstance(row, dict) and isinstance(row.get("page_number"), int):
            page_kinds[row["page_number"]] = {
                "effective_kind": row.get("effective_kind"),
                "final_kind": row.get("final_kind"),
                "ambiguous": row.get("ambiguous"),
            }
    chain_pages = (
        [
            row
            for row in chain.get("boundaries", [])
            if isinstance(row, dict) and row.get("kind") == "page"
        ]
        if isinstance(chain, dict)
        else []
    )
    page_hints = []
    for page in range(1, document["pages"] + 1):
        page_hints.append(
            {
                "machine_hint": True,
                "page_kind_candidates": {
                    "zero_based": page_kinds.get(page - 1),
                    "one_based": page_kinds.get(page),
                },
                "article_membership_candidates": {
                    "zero_based": by_page.get(str(page - 1)),
                    "one_based": by_page.get(str(page)),
                },
                "article_ir_issue_count": len(article.get("issues", []))
                if isinstance(article, dict)
                else None,
            }
        )
    boundary_hints = []
    for later in range(2, document["pages"] + 1):
        names = {f"{later - 2}->{later - 1}", f"{later - 1}->{later}"}
        rows = []
        for row in chain_pages:
            if row.get("boundary") in names:
                rows.append(
                    {
                        "boundary": row.get("boundary"),
                        "linked": row.get("linked"),
                        "eligible": row.get("eligible"),
                        "pair": row.get("pair"),
                        "reason": row.get("reason"),
                        "score": row.get("score"),
                        "tail_label": row.get("tail_label"),
                        "head_label": row.get("head_label"),
                        "tail_text": str(row.get("tail_text") or "")[:240],
                        "head_text": str(row.get("head_text") or "")[:240],
                    }
                )
        boundary_hints.append(
            {"machine_hint": True, "chain_page_boundary_candidates": rows}
        )
    return page_hints, boundary_hints


def _task_hash(task: dict[str, Any]) -> str:
    value = {key: item for key, item in task.items() if key != "task_sha256"}
    return canonical_sha256(value)


def _finish_task(task: dict[str, Any], path: Path) -> dict[str, Any]:
    task["task_sha256"] = _task_hash(task)
    validate_task(task)
    _write_json(path, task)
    return task


def validate_task(task: Any) -> None:
    required = {
        "schema_version",
        "task_type",
        "task_id",
        "batch_id",
        "reviewer_role",
        "review_task_name",
        "prompt_path",
        "prompt_sha256",
        "result_schema_path",
        "output_path",
        "documents",
        "candidate_image_hashes",
        "task_sha256",
    }
    if not isinstance(task, dict) or set(task) != required:
        raise VTRValidationError("task envelope keys do not match v1 schema")
    if task["schema_version"] != 1 or task["task_type"] not in {
        "source_boundary",
        "reader",
        "adjudication",
    }:
        raise VTRValidationError("task envelope type/version is invalid")
    if not isinstance(task["documents"], list) or not task["documents"]:
        raise VTRValidationError("task documents must be non-empty")
    if task["task_sha256"] != _task_hash(task):
        raise VTRValidationError("task hash is invalid")


def _render_group(
    group: str, frozen: dict[str, Any], mapping: dict[str, Any]
) -> dict[str, dict[str, list[dict[str, Any]]]]:
    rendered: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for document in frozen["groups"][group]["documents"]:
        document_id = document["document_id"]
        anonymous = mapping["documents"][document_id]
        document_dir = ANON_ROOT / anonymous["document_token"]
        rendered[document_id] = {
            "source": _render_pdf(
                _abs(document["source"]["path"]),
                document_dir / anonymous["source_token"],
            )
        }
        for arm in ("project", "baseline"):
            token = anonymous["candidate_tokens"][arm]
            rendered[document_id][token] = _render_pdf(
                _abs(document[arm]["path"]), document_dir / token
            )
    return rendered


def _load_rendered(
    document: dict[str, Any], anonymous: dict[str, Any]
) -> dict[str, list[dict[str, Any]]]:
    output: dict[str, list[dict[str, Any]]] = {}
    document_dir = ANON_ROOT / anonymous["document_token"]
    tokens = [anonymous["source_token"], *anonymous["candidate_tokens"].values()]
    for token in tokens:
        rows = []
        for page in range(1, document["pages"] + 1):
            image = document_dir / token / f"page_{page:03d}.png"
            text = document_dir / token / f"page_{page:03d}.text.json"
            if not image.is_file() or not text.is_file():
                raise VTRValidationError(
                    f"anonymous render incomplete: {document_dir / token}"
                )
            rows.append(
                {
                    "page": page,
                    "image_path": str(image.resolve()),
                    "image_sha256": sha256_file(image),
                    "text_layer_path": str(text.resolve()),
                    "text_layer_sha256": sha256_file(text),
                }
            )
        output["source" if token == anonymous["source_token"] else token] = rows
    return output


def _boundary_task(
    batch_id: str,
    frozen: dict[str, Any],
    rendered: dict[str, dict[str, list[dict[str, Any]]]],
) -> dict[str, Any]:
    documents = _all_documents(frozen)
    prompt_path, prompt_hash = _prompt("vtr_boundary_v1.md")
    role = f"boundary_{batch_id.lower()}"
    task_documents = []
    for document_id in BATCHES[batch_id]:
        document = documents[document_id]
        page_hints, boundary_hints = _machine_hints(document)
        source_rows = rendered[document_id]["source"]
        task_documents.append(
            {
                "document_id": document_id,
                "page_count": document["pages"],
                "source_pdf": str(_abs(document["source"]["path"])),
                "pages": [
                    {**row, "machine_hint": page_hints[index]}
                    for index, row in enumerate(source_rows)
                ],
                "boundaries": [
                    {
                        "from_page": later - 1,
                        "to_page": later,
                        "machine_hint": boundary_hints[later - 2],
                    }
                    for later in range(2, document["pages"] + 1)
                ],
            }
        )
    path = RUN_ROOT / "source_boundary_tasks" / f"{batch_id}.json"
    task = {
        "schema_version": 1,
        "task_type": "source_boundary",
        "task_id": batch_id,
        "batch_id": batch_id,
        "reviewer_role": role,
        "review_task_name": role,
        "prompt_path": prompt_path,
        "prompt_sha256": prompt_hash,
        "result_schema_path": str(
            (SCHEMA_ROOT / "vtr_source_boundary_result_v1.schema.json").resolve()
        ),
        "output_path": str(
            (RUN_ROOT / "raw/source_boundary" / f"{batch_id}.json").resolve()
        ),
        "documents": task_documents,
        "candidate_image_hashes": {},
        "task_sha256": "",
    }
    return _finish_task(task, path)


def prepare(group: str) -> None:
    frozen = discover_inputs()
    mapping, mapping_path = _runtime_mapping(frozen)
    RUN_ROOT.mkdir(parents=True, exist_ok=True)
    (RUN_ROOT / "raw/source_boundary").mkdir(parents=True, exist_ok=True)
    _write_json(RUN_ROOT / "frozen_inputs.json", frozen)
    _write_text(ANON_ROOT / ".gitignore", "*\n!.gitignore\n")
    rendered_group = _render_group(group, frozen, mapping)
    documents = _all_documents(frozen)
    for batch_id in GROUP_BATCHES[group]:
        batch_rendered = {
            document_id: rendered_group[document_id]
            for document_id in BATCHES[batch_id]
        }
        _boundary_task(batch_id, frozen, batch_rendered)
    pages = frozen["groups"][group]["page_count"]
    print(
        json.dumps(
            {
                "status": "PREPARED",
                "group": group,
                "run_hash": frozen["run_hash"],
                "documents": len(frozen["groups"][group]["documents"]),
                "pages": pages,
                "candidate_page_renders": pages * 2,
                "source_page_renders": pages,
                "boundaries": frozen["groups"][group]["boundary_count"],
                "mapping_path": str(mapping_path.resolve()),
                "boundary_tasks": GROUP_BATCHES[group],
                "document_tokens": [
                    mapping["documents"][row["document_id"]]["document_token"]
                    for row in frozen["groups"][group]["documents"]
                ],
            },
            indent=2,
        )
    )


def _provenance_expected(
    task: dict[str, Any], *, adjudication: bool = False
) -> dict[str, Any]:
    return {
        "review_backend": BACKEND,
        "model": MODEL,
        "reasoning_effort": REASONING,
        "prompt_path": task["prompt_path"],
        "prompt_sha256": task["prompt_sha256"],
        "task_sha256": task["task_sha256"],
        "candidate_image_hashes": task["candidate_image_hashes"],
        "reviewer_role": task["reviewer_role"],
        "review_task_name": task["review_task_name"],
        "source_boundary_label": (
            "source_only_annotation"
            if task["task_type"] == "source_boundary"
            else "per_item"
        ),
        "review_status": "COMPLETE",
        "adjudication_status": "ADJUDICATED" if adjudication else "NOT_APPLICABLE",
    }


def _check_exact_keys(value: Any, keys: set[str], location: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise VTRValidationError(f"{location} must be an object")
    if set(value) != keys:
        raise VTRValidationError(
            f"{location} keys differ: missing={sorted(keys - set(value))}, "
            f"extra={sorted(set(value) - keys)}"
        )
    return value


def _check_evidence(value: Any, location: str) -> None:
    if (
        not isinstance(value, list)
        or not value
        or any(not isinstance(item, str) or not item.strip() for item in value)
    ):
        raise VTRValidationError(f"{location} must be a non-empty string array")


def validate_boundary_result(task: dict[str, Any], result: Any) -> dict[str, Any]:
    result = _check_exact_keys(
        result,
        {
            "schema_version",
            "task_id",
            "reviewer_role",
            "review_task_name",
            "review_status",
            "documents",
            "provenance",
        },
        "boundary result",
    )
    expected_scalar = {
        "schema_version": 1,
        "task_id": task["task_id"],
        "reviewer_role": task["reviewer_role"],
        "review_task_name": task["review_task_name"],
        "review_status": "COMPLETE",
    }
    for key, expected in expected_scalar.items():
        if result.get(key) != expected:
            raise VTRValidationError(f"boundary result {key} must be {expected!r}")
    if result.get("provenance") != _provenance_expected(task):
        raise VTRValidationError(
            "boundary result provenance does not exactly match task"
        )
    documents = result.get("documents")
    if not isinstance(documents, list):
        raise VTRValidationError("boundary result documents must be an array")
    result_by_id = {
        row.get("document_id"): row for row in documents if isinstance(row, dict)
    }
    task_by_id = {row["document_id"]: row for row in task["documents"]}
    if set(result_by_id) != set(task_by_id) or len(result_by_id) != len(documents):
        raise VTRValidationError("boundary result document set differs from task")
    for document_id, expected in task_by_id.items():
        row = _check_exact_keys(
            result_by_id[document_id],
            {"document_id", "pages", "boundaries"},
            f"boundary result {document_id}",
        )
        pages = row["pages"]
        if not isinstance(pages, list) or len(pages) != expected["page_count"]:
            raise VTRValidationError(f"{document_id}: boundary page count mismatch")
        seen_pages = set()
        for page in pages:
            page = _check_exact_keys(page, {"page", "label", "evidence"}, "page label")
            if page["page"] in seen_pages or page["page"] not in range(
                1, expected["page_count"] + 1
            ):
                raise VTRValidationError(f"{document_id}: invalid/duplicate page label")
            seen_pages.add(page["page"])
            if page["label"] not in PAGE_LABELS:
                raise VTRValidationError(f"{document_id}: invalid page label")
            _check_evidence(page["evidence"], f"{document_id}/page/{page['page']}")
        boundaries = row["boundaries"]
        if (
            not isinstance(boundaries, list)
            or len(boundaries) != expected["page_count"] - 1
        ):
            raise VTRValidationError(f"{document_id}: boundary count mismatch")
        seen_boundaries = set()
        for boundary in boundaries:
            boundary = _check_exact_keys(
                boundary,
                {"from_page", "to_page", "label", "evidence"},
                "boundary label",
            )
            pair = (boundary["from_page"], boundary["to_page"])
            if pair in seen_boundaries or pair not in {
                (value, value + 1) for value in range(1, expected["page_count"])
            }:
                raise VTRValidationError(f"{document_id}: invalid/duplicate boundary")
            seen_boundaries.add(pair)
            if boundary["label"] not in BOUNDARY_LABELS:
                raise VTRValidationError(f"{document_id}: invalid boundary label")
            _check_evidence(boundary["evidence"], f"{document_id}/boundary/{pair}")
    return result


def _png_pixel_sha256(path: Path) -> str:
    try:
        pixmap = pymupdf.Pixmap(path)
        return hashlib.sha256(pixmap.samples).hexdigest()
    except Exception as error:
        raise VTRValidationError(
            f"cannot hash rendered pixels {path}: {error}"
        ) from error


def _validated_boundary_run(
    run_root: Path,
) -> tuple[dict[str, Any], dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    frozen = _read_json(run_root / "frozen_inputs.json")
    tasks: dict[str, dict[str, Any]] = {}
    results: dict[str, dict[str, Any]] = {}
    pages = boundaries = 0
    document_ids: set[str] = set()
    for batch_id in BATCHES:
        task_path = run_root / "source_boundary_tasks" / f"{batch_id}.json"
        task = _read_json(task_path)
        validate_task(task)
        result_path = Path(task["output_path"])
        result = validate_boundary_result(task, _read_json(result_path))
        tasks[batch_id] = task
        results[batch_id] = result
        pages += sum(len(row["pages"]) for row in result["documents"])
        boundaries += sum(len(row["boundaries"]) for row in result["documents"])
        document_ids.update(row["document_id"] for row in result["documents"])
    if (pages, boundaries, len(document_ids)) != (145, 131, 14):
        raise VTRValidationError(
            f"source run totals must be 145/131/14, found {pages}/{boundaries}/{len(document_ids)}"
        )
    return frozen, tasks, results


def import_boundaries(group: str, from_run: str) -> None:
    if RUN_NAME is None:
        raise VTRValidationError("import-boundaries requires an explicit --run-name")
    source_root = _abs(from_run)
    if source_root.resolve() == RUN_ROOT.resolve():
        raise VTRValidationError("boundary source run must differ from destination")
    old_frozen, old_tasks, old_results = _validated_boundary_run(source_root)
    new_frozen = discover_inputs()
    old_documents = _all_documents(old_frozen)
    new_documents = _all_documents(new_frozen)
    for name in ("vtr_boundary_v1.md",):
        if (
            old_frozen["prompts"][name]["sha256"]
            != new_frozen["prompts"][name]["sha256"]
        ):
            raise VTRValidationError(f"boundary prompt hash changed: {name}")
    for name in (
        "vtr_task_v1.schema.json",
        "vtr_source_boundary_result_v1.schema.json",
    ):
        if (
            old_frozen["schemas"][name]["sha256"]
            != new_frozen["schemas"][name]["sha256"]
        ):
            raise VTRValidationError(f"boundary schema hash changed: {name}")
    existing_audit_path = RUN_ROOT / "boundary_import_audit.json"
    audit = (
        _read_json(existing_audit_path)
        if existing_audit_path.is_file()
        else {
            "schema_version": 1,
            "run_name": RUN_NAME,
            "from_run": _rel(source_root),
            "old_run_hash": old_frozen["run_hash"],
            "new_run_hash": new_frozen["run_hash"],
            "old_totals_validated": {
                "page_labels": 145,
                "adjacent_boundary_labels": 131,
            },
            "prompt_sha256": new_frozen["prompts"]["vtr_boundary_v1.md"]["sha256"],
            "schema_sha256": {
                name: new_frozen["schemas"][name]["sha256"]
                for name in (
                    "vtr_task_v1.schema.json",
                    "vtr_source_boundary_result_v1.schema.json",
                )
            },
            "groups": {},
        }
    )
    if (
        audit.get("from_run") != _rel(source_root)
        or audit.get("new_run_hash") != new_frozen["run_hash"]
    ):
        raise VTRValidationError(
            "existing boundary import audit belongs to another run"
        )
    batch_audits = []
    group_page_count = group_boundary_count = 0
    for batch_id in GROUP_BATCHES[group]:
        old_task = old_tasks[batch_id]
        old_result = old_results[batch_id]
        new_task_path = RUN_ROOT / "source_boundary_tasks" / f"{batch_id}.json"
        new_task = _read_json(new_task_path)
        validate_task(new_task)
        if old_task["prompt_sha256"] != new_task["prompt_sha256"]:
            raise VTRValidationError(f"{batch_id}: boundary task prompt hash differs")
        old_task_docs = {row["document_id"]: row for row in old_task["documents"]}
        new_task_docs = {row["document_id"]: row for row in new_task["documents"]}
        old_result_docs = {row["document_id"]: row for row in old_result["documents"]}
        expected_ids = BATCHES[batch_id]
        if set(old_task_docs) != set(expected_ids) or set(new_task_docs) != set(
            expected_ids
        ):
            raise VTRValidationError(f"{batch_id}: old/new batch document sets differ")
        imported_documents = []
        document_audits = []
        for document_id in expected_ids:
            old_document = old_documents[document_id]
            new_document = new_documents[document_id]
            identity_match = all(
                (
                    old_document[key] == new_document[key]
                    if key == "direction"
                    else old_document["source"][key] == new_document["source"][key]
                )
                for key in ("direction", "sha256", "pages")
            )
            if not identity_match:
                raise VTRValidationError(
                    f"{batch_id}/{document_id}: source identity/direction changed"
                )
            old_pages = {
                row["page"]: row for row in old_task_docs[document_id]["pages"]
            }
            new_pages = {
                row["page"]: row for row in new_task_docs[document_id]["pages"]
            }
            if set(old_pages) != set(new_pages):
                raise VTRValidationError(
                    f"{batch_id}/{document_id}: source rendered page sets differ"
                )
            pixel_rows = []
            for page in sorted(old_pages):
                old_pixel = _png_pixel_sha256(Path(old_pages[page]["image_path"]))
                new_pixel = _png_pixel_sha256(Path(new_pages[page]["image_path"]))
                matched = old_pixel == new_pixel
                pixel_rows.append(
                    {
                        "page": page,
                        "old_pixel_sha256": old_pixel,
                        "new_pixel_sha256": new_pixel,
                        "match": matched,
                    }
                )
                if not matched:
                    raise VTRValidationError(
                        f"{batch_id}/{document_id}/page {page}: 3x source pixels differ"
                    )
            source_result = old_result_docs[document_id]
            imported = {
                "document_id": document_id,
                "pages": copy.deepcopy(source_result["pages"]),
                "boundaries": copy.deepcopy(source_result["boundaries"]),
            }
            imported_documents.append(imported)
            group_page_count += len(imported["pages"])
            group_boundary_count += len(imported["boundaries"])
            document_audits.append(
                {
                    "document_id": document_id,
                    "direction_match": True,
                    "source_sha256_match": True,
                    "source_page_count_match": True,
                    "render_matrix": [3, 3],
                    "page_pixel_hashes": pixel_rows,
                    "labels_copied_without_rewrite": True,
                    "page_labels": len(imported["pages"]),
                    "adjacent_boundary_labels": len(imported["boundaries"]),
                }
            )
        new_result = {
            "schema_version": 1,
            "task_id": new_task["task_id"],
            "reviewer_role": new_task["reviewer_role"],
            "review_task_name": new_task["review_task_name"],
            "review_status": "COMPLETE",
            "documents": imported_documents,
            "provenance": _provenance_expected(new_task),
        }
        validate_boundary_result(new_task, new_result)
        new_result_path = Path(new_task["output_path"])
        _write_json(new_result_path, new_result)
        batch_audits.append(
            {
                "batch_id": batch_id,
                "old_task_path": _rel(
                    source_root / "source_boundary_tasks" / f"{batch_id}.json"
                ),
                "old_task_sha256": old_task["task_sha256"],
                "new_task_path": _rel(new_task_path),
                "new_task_sha256": new_task["task_sha256"],
                "new_result_path": _rel(new_result_path),
                "new_result_sha256": sha256_file(new_result_path),
                "documents": document_audits,
                "validation_status": "IMPORTED_VALID",
            }
        )
    expected = new_frozen["groups"][group]
    if (group_page_count, group_boundary_count) != (
        expected["page_count"],
        expected["boundary_count"],
    ):
        raise VTRValidationError(f"{group}: imported label totals are incomplete")
    audit["groups"][group] = {
        "status": "IMPORTED_VALID",
        "page_labels": group_page_count,
        "adjacent_boundary_labels": group_boundary_count,
        "batches": batch_audits,
    }
    audit["status"] = "COMPLETE" if set(audit["groups"]) == set(GROUPS) else "PARTIAL"
    _write_json(existing_audit_path, audit)
    validate_boundaries(group)
    print(
        json.dumps(
            {
                "status": "BOUNDARIES_IMPORTED",
                "group": group,
                "page_labels": group_page_count,
                "boundary_labels": group_boundary_count,
                "audit_path": str(existing_audit_path.resolve()),
            },
            indent=2,
        )
    )


def _boundary_indexes(
    group: str,
) -> tuple[
    dict[tuple[str, int], dict[str, Any]], dict[tuple[str, int], dict[str, Any]]
]:
    pages: dict[tuple[str, int], dict[str, Any]] = {}
    boundaries: dict[tuple[str, int], dict[str, Any]] = {}
    for batch_id in GROUP_BATCHES[group]:
        task_path = RUN_ROOT / "source_boundary_tasks" / f"{batch_id}.json"
        if not task_path.is_file():
            raise VTRValidationError(f"missing boundary task: {task_path}")
        task = _read_json(task_path)
        validate_task(task)
        result_path = Path(task["output_path"])
        if not result_path.is_file():
            raise VTRValidationError(f"missing source-boundary result: {result_path}")
        result = validate_boundary_result(task, _read_json(result_path))
        for document in result["documents"]:
            document_id = document["document_id"]
            for row in document["pages"]:
                pages[(document_id, row["page"])] = row
            for row in document["boundaries"]:
                boundaries[(document_id, row["to_page"])] = row
    frozen = discover_inputs()
    expected_documents = frozen["groups"][group]["documents"]
    if len(pages) != frozen["groups"][group]["page_count"]:
        raise VTRValidationError(f"{group}: total source page labels incomplete")
    if len(boundaries) != frozen["groups"][group]["boundary_count"]:
        raise VTRValidationError(f"{group}: total source boundary labels incomplete")
    for document in expected_documents:
        for page in range(1, document["pages"] + 1):
            if (document["document_id"], page) not in pages:
                raise VTRValidationError(f"{group}: missing source page label")
    return pages, boundaries


def validate_boundaries(group: str) -> None:
    pages, boundaries = _boundary_indexes(group)
    counts = Counter(row["label"] for row in boundaries.values())
    print(
        json.dumps(
            {
                "status": "VALID",
                "group": group,
                "page_labels": len(pages),
                "boundary_labels": len(boundaries),
                "boundary_label_counts": dict(counts),
            },
            indent=2,
        )
    )


def _publication_candidate(
    rows: list[dict[str, Any]], candidate_token: str
) -> dict[str, Any]:
    return {
        "candidate_token": candidate_token,
        "publication_pages": rows,
    }


def _review_task(
    batch_id: str,
    round_number: int,
    frozen: dict[str, Any],
    mapping: dict[str, Any],
    page_labels: dict[tuple[str, int], dict[str, Any]],
    boundary_labels: dict[tuple[str, int], dict[str, Any]],
) -> dict[str, Any]:
    documents = _all_documents(frozen)
    prompt_path, prompt_hash = _prompt("vtr_reader_v1.md")
    role = f"reader_{batch_id.lower()}_r{round_number}"
    task_documents = []
    image_hashes: dict[str, str] = {}
    for document_id in BATCHES[batch_id]:
        document = documents[document_id]
        anonymous = mapping["documents"][document_id]
        rendered = _load_rendered(document, anonymous)
        arms = list(anonymous["r1_arm_order"])
        if round_number == 2:
            arms.reverse()
        labels_to_tokens = {
            label: anonymous["candidate_tokens"][arm]
            for label, arm in zip(("A", "B"), arms, strict=True)
        }
        candidates = {}
        for label, token in labels_to_tokens.items():
            rows = rendered[token]
            candidates[label] = _publication_candidate(rows, token)
            image_hashes.update(
                {row["image_path"]: row["image_sha256"] for row in rows}
            )
        scoring_items = []
        for page in range(1, document["pages"] + 1):
            inbound = boundary_labels.get((document_id, page))
            scoring_items.append(
                {
                    "page": page,
                    "source_page_label": page_labels[(document_id, page)]["label"],
                    "inbound_boundary": {
                        "from_page": page - 1 if page > 1 else None,
                        "source_boundary_label": inbound["label"]
                        if inbound
                        else "document_start",
                    },
                    "context_window_pages": [
                        value
                        for value in (page - 1, page, page + 1)
                        if 1 <= value <= document["pages"]
                    ],
                }
            )
        task_documents.append(
            {
                "document_token": anonymous["document_token"],
                "target_language": document["target_language"],
                "page_count": document["pages"],
                "reset_context_before_document": True,
                "candidate_labels": labels_to_tokens,
                "candidates": candidates,
                "scoring_items": scoring_items,
            }
        )
    path = RUN_ROOT / "review_tasks" / batch_id / f"R{round_number}.json"
    task = {
        "schema_version": 1,
        "task_type": "reader",
        "task_id": f"{batch_id}-R{round_number}",
        "batch_id": batch_id,
        "reviewer_role": role,
        "review_task_name": role,
        "prompt_path": prompt_path,
        "prompt_sha256": prompt_hash,
        "result_schema_path": str(
            (SCHEMA_ROOT / "vtr_reader_result_v1.schema.json").resolve()
        ),
        "output_path": str(
            (RUN_ROOT / f"raw/reviewer_r{round_number}" / f"{batch_id}.json").resolve()
        ),
        "documents": task_documents,
        "candidate_image_hashes": dict(sorted(image_hashes.items())),
        "task_sha256": "",
    }
    return _finish_task(task, path)


def prepare_reviews(group: str) -> None:
    frozen = discover_inputs()
    mapping, _ = _runtime_mapping(frozen)
    page_labels, boundary_labels = _boundary_indexes(group)
    (RUN_ROOT / "raw/reviewer_r1").mkdir(parents=True, exist_ok=True)
    (RUN_ROOT / "raw/reviewer_r2").mkdir(parents=True, exist_ok=True)
    tasks = []
    for batch_id in GROUP_BATCHES[group]:
        for round_number in (1, 2):
            tasks.append(
                _review_task(
                    batch_id,
                    round_number,
                    frozen,
                    mapping,
                    page_labels,
                    boundary_labels,
                )
            )
    print(
        json.dumps(
            {
                "status": "REVIEW_TASKS_PREPARED",
                "group": group,
                "tasks": [task["task_id"] for task in tasks],
                "page_level_assignments": frozen["groups"][group]["page_count"] * 2,
            },
            indent=2,
        )
    )


def _score_or_null(value: Any, *, nullable: bool, location: str) -> None:
    if value is None and nullable:
        return
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
        raise VTRValidationError(f"{location} must be an integer 1..5")


def validate_reader_result(
    task: dict[str, Any], result: Any, *, adjudication: bool = False
) -> dict[str, Any]:
    result = _check_exact_keys(
        result,
        {
            "schema_version",
            "task_id",
            "reviewer_role",
            "review_task_name",
            "review_status",
            "documents",
            "provenance",
        },
        "reader result",
    )
    for key, expected in {
        "schema_version": 1,
        "task_id": task["task_id"],
        "reviewer_role": task["reviewer_role"],
        "review_task_name": task["review_task_name"],
        "review_status": "COMPLETE",
    }.items():
        if result.get(key) != expected:
            raise VTRValidationError(f"reader result {key} must be {expected!r}")
    if result.get("provenance") != _provenance_expected(
        task, adjudication=adjudication
    ):
        raise VTRValidationError("reader result provenance does not exactly match task")
    documents = result.get("documents")
    if not isinstance(documents, list):
        raise VTRValidationError("reader documents must be an array")
    by_token = {
        row.get("document_token"): row for row in documents if isinstance(row, dict)
    }
    task_by_token = {row["document_token"]: row for row in task["documents"]}
    if set(by_token) != set(task_by_token) or len(by_token) != len(documents):
        raise VTRValidationError("reader result document set differs from task")
    for token, expected_document in task_by_token.items():
        document = _check_exact_keys(
            by_token[token],
            {"document_token", "target_language", "context_reset_confirmed", "pages"},
            f"reader document {token}",
        )
        if document["target_language"] != expected_document["target_language"]:
            raise VTRValidationError(f"{token}: target language mismatch")
        if document["context_reset_confirmed"] is not True:
            raise VTRValidationError(f"{token}: context reset was not confirmed")
        expected_items = {
            row["page"]: row for row in expected_document["scoring_items"]
        }
        pages = document["pages"]
        page_by_number = (
            {row.get("page"): row for row in pages if isinstance(row, dict)}
            if isinstance(pages, list)
            else {}
        )
        if set(page_by_number) != set(expected_items) or len(page_by_number) != len(
            pages
        ):
            raise VTRValidationError(f"{token}: page result set differs from task")
        for page_number, expected_item in expected_items.items():
            page = _check_exact_keys(
                page_by_number[page_number],
                {
                    "page",
                    "source_page_label",
                    "input_validity",
                    "not_scorable_reason",
                    "candidate_scores",
                    "overall_preference",
                    "preference_reason",
                    "inbound_boundary",
                },
                f"{token}/page/{page_number}",
            )
            if page["source_page_label"] != expected_item["source_page_label"]:
                raise VTRValidationError(
                    f"{token}/page/{page_number}: source label changed"
                )
            if page["input_validity"] not in {"VALID", "NOT_SCORABLE"}:
                raise VTRValidationError(f"{token}/page/{page_number}: bad validity")
            valid = page["input_validity"] == "VALID"
            if valid and page["not_scorable_reason"] is not None:
                raise VTRValidationError(
                    f"{token}/page/{page_number}: valid page has N/S reason"
                )
            if not valid and (
                not isinstance(page["not_scorable_reason"], str)
                or not page["not_scorable_reason"].strip()
            ):
                raise VTRValidationError(
                    f"{token}/page/{page_number}: missing N/S reason"
                )
            scores = _check_exact_keys(
                page["candidate_scores"], {"A", "B"}, "candidate scores"
            )
            for label in ("A", "B"):
                candidate = _check_exact_keys(
                    scores[label],
                    {*DIMENSIONS, "observable_evidence", "defects"},
                    f"{token}/page/{page_number}/{label}",
                )
                for dimension in DIMENSIONS:
                    _score_or_null(
                        candidate[dimension],
                        nullable=not valid,
                        location=f"{token}/page/{page_number}/{label}/{dimension}",
                    )
                    if valid and candidate[dimension] is None:
                        raise VTRValidationError("valid page score cannot be null")
                    if not valid and candidate[dimension] is not None:
                        raise VTRValidationError("NOT_SCORABLE page score must be null")
                _check_evidence(candidate["observable_evidence"], "candidate evidence")
                defects = candidate["defects"]
                if (
                    not isinstance(defects, list)
                    or any(
                        not isinstance(item, str) or not item.strip()
                        for item in defects
                    )
                    or len(defects) != len(set(defects))
                ):
                    raise VTRValidationError("defects must be a unique string array")
            if page["overall_preference"] not in (
                {"A", "B", "tie"} if valid else {None}
            ):
                raise VTRValidationError(
                    f"{token}/page/{page_number}: invalid preference"
                )
            if (
                not isinstance(page["preference_reason"], str)
                or not page["preference_reason"].strip()
            ):
                raise VTRValidationError("preference reason must be non-empty")
            inbound = _check_exact_keys(
                page["inbound_boundary"],
                {
                    "from_page",
                    "source_boundary_label",
                    "status",
                    "candidate_scores",
                    "winner",
                    "observable_evidence",
                },
                "inbound boundary",
            )
            expected_inbound = expected_item["inbound_boundary"]
            if (
                inbound["from_page"] != expected_inbound["from_page"]
                or inbound["source_boundary_label"]
                != expected_inbound["source_boundary_label"]
            ):
                raise VTRValidationError(
                    f"{token}/page/{page_number}: inbound label changed"
                )
            _check_evidence(inbound["observable_evidence"], "inbound evidence")
            inbound_scores = _check_exact_keys(
                inbound["candidate_scores"], {"A", "B"}, "inbound scores"
            )
            should_score = (
                expected_inbound["source_boundary_label"] == "same_article" and valid
            )
            if should_score:
                if inbound["status"] != "SCORED" or inbound["winner"] not in {
                    "A",
                    "B",
                    "tie",
                }:
                    raise VTRValidationError(
                        "same_article inbound boundary must be scored"
                    )
                for label in ("A", "B"):
                    _score_or_null(
                        inbound_scores[label], nullable=False, location="inbound score"
                    )
            else:
                allowed_status = (
                    "NOT_SCORABLE"
                    if not valid
                    and expected_inbound["source_boundary_label"] == "same_article"
                    else "N_A"
                )
                if (
                    inbound["status"] != allowed_status
                    or inbound["winner"] is not None
                    or any(inbound_scores[label] is not None for label in ("A", "B"))
                ):
                    raise VTRValidationError(
                        "non-scored inbound boundary must be null/N_A"
                    )
    return result


def _load_reader_pair(
    batch_id: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    values = []
    for round_number in (1, 2):
        task_path = RUN_ROOT / "review_tasks" / batch_id / f"R{round_number}.json"
        if not task_path.is_file():
            raise VTRValidationError(f"missing reader task: {task_path}")
        task = _read_json(task_path)
        validate_task(task)
        result_path = Path(task["output_path"])
        if not result_path.is_file():
            raise VTRValidationError(f"missing reader result: {result_path}")
        result = validate_reader_result(task, _read_json(result_path))
        values.extend([task, result])
    return values[0], values[1], values[2], values[3]


def _page_by_number(result_document: dict[str, Any]) -> dict[int, dict[str, Any]]:
    return {row["page"]: row for row in result_document["pages"]}


def _document_by_token(result: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {row["document_token"]: row for row in result["documents"]}


def _token_for_label(task_document: dict[str, Any], label: str | None) -> str | None:
    if label in {"A", "B"}:
        return task_document["candidate_labels"][label]
    return label


def _label_for_token(task_document: dict[str, Any], token: str) -> str:
    return next(
        label
        for label, value in task_document["candidate_labels"].items()
        if value == token
    )


def _normalized_candidate(
    page: dict[str, Any], task_document: dict[str, Any], token: str
) -> dict[str, Any]:
    return page["candidate_scores"][_label_for_token(task_document, token)]


def _detect_disputes(
    task1: dict[str, Any],
    result1: dict[str, Any],
    task2: dict[str, Any],
    result2: dict[str, Any],
) -> dict[str, list[dict[str, Any]]]:
    disputes: dict[str, list[dict[str, Any]]] = defaultdict(list)
    docs1 = {row["document_token"]: row for row in task1["documents"]}
    docs2 = {row["document_token"]: row for row in task2["documents"]}
    results1 = _document_by_token(result1)
    results2 = _document_by_token(result2)
    for token, doc1 in docs1.items():
        doc2 = docs2[token]
        pages1 = _page_by_number(results1[token])
        pages2 = _page_by_number(results2[token])
        candidate_tokens = set(doc1["candidate_labels"].values())
        for page_number in sorted(pages1):
            page1, page2 = pages1[page_number], pages2[page_number]
            fields: list[str] = []
            verdict1 = _token_for_label(doc1, page1["overall_preference"])
            verdict2 = _token_for_label(doc2, page2["overall_preference"])
            if verdict1 != verdict2:
                fields.append("overall_preference")
            if page1["input_validity"] != page2["input_validity"]:
                fields.append("input_validity")
            for candidate_token in sorted(candidate_tokens):
                score1 = _normalized_candidate(page1, doc1, candidate_token)
                score2 = _normalized_candidate(page2, doc2, candidate_token)
                for dimension in DIMENSIONS:
                    if (
                        score1[dimension] is not None
                        and score2[dimension] is not None
                        and abs(score1[dimension] - score2[dimension]) > 1
                    ):
                        fields.append(f"score:{candidate_token}:{dimension}")
                if set(score1["defects"]) != set(score2["defects"]):
                    fields.append(f"key_defects:{candidate_token}")
            inbound1, inbound2 = page1["inbound_boundary"], page2["inbound_boundary"]
            if inbound1["source_boundary_label"] == "same_article":
                win1 = _token_for_label(doc1, inbound1["winner"])
                win2 = _token_for_label(doc2, inbound2["winner"])
                if win1 != win2:
                    fields.append("continuity_winner")
                for candidate_token in sorted(candidate_tokens):
                    label1 = _label_for_token(doc1, candidate_token)
                    label2 = _label_for_token(doc2, candidate_token)
                    value1 = inbound1["candidate_scores"][label1]
                    value2 = inbound2["candidate_scores"][label2]
                    if (
                        value1 is not None
                        and value2 is not None
                        and abs(value1 - value2) > 1
                    ):
                        fields.append(f"continuity_score:{candidate_token}")
            if fields:
                disputes[token].append(
                    {
                        "page": page_number,
                        "required_fields": sorted(set(fields)),
                        "reviewer_r1": page1,
                        "reviewer_r2": page2,
                    }
                )
    return disputes


def _adjudication_task(
    batch_id: str,
    task1: dict[str, Any],
    _result1: dict[str, Any],
    task2: dict[str, Any],
    result2: dict[str, Any],
    disputes: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    del task2, result2
    prompt_path, prompt_hash = _prompt("vtr_adjudicator_v1.md")
    role = f"adjudicator_{batch_id.lower()}"
    image_hashes: dict[str, str] = {}
    documents = []
    for original in task1["documents"]:
        token = original["document_token"]
        if token not in disputes:
            continue
        selected_pages = {row["page"] for row in disputes[token]}
        scoring_items = [
            {
                **row,
                "dispute": next(
                    value for value in disputes[token] if value["page"] == row["page"]
                ),
            }
            for row in original["scoring_items"]
            if row["page"] in selected_pages
        ]
        for candidate in original["candidates"].values():
            image_hashes.update(
                {
                    row["image_path"]: row["image_sha256"]
                    for row in candidate["publication_pages"]
                }
            )
        documents.append({**original, "scoring_items": scoring_items})
    task = {
        "schema_version": 1,
        "task_type": "adjudication",
        "task_id": f"{batch_id}-A",
        "batch_id": batch_id,
        "reviewer_role": role,
        "review_task_name": role,
        "prompt_path": prompt_path,
        "prompt_sha256": prompt_hash,
        "result_schema_path": str(
            (SCHEMA_ROOT / "vtr_adjudicator_result_v1.schema.json").resolve()
        ),
        "output_path": str(
            (RUN_ROOT / "raw/adjudicator" / f"{batch_id}.json").resolve()
        ),
        "documents": documents,
        "candidate_image_hashes": dict(sorted(image_hashes.items())),
        "task_sha256": "",
    }
    path = RUN_ROOT / "adjudication_tasks" / f"{batch_id}.json"
    return _finish_task(task, path)


def prepare_adjudication(group: str) -> None:
    (RUN_ROOT / "raw/adjudicator").mkdir(parents=True, exist_ok=True)
    created = []
    none = []
    for batch_id in GROUP_BATCHES[group]:
        task1, result1, task2, result2 = _load_reader_pair(batch_id)
        disputes = _detect_disputes(task1, result1, task2, result2)
        if disputes:
            task = _adjudication_task(
                batch_id, task1, result1, task2, result2, disputes
            )
            created.append(
                {
                    "task_id": task["task_id"],
                    "disputed_pages": sum(len(value) for value in disputes.values()),
                }
            )
        else:
            none.append(batch_id)
    print(
        json.dumps(
            {
                "status": "ADJUDICATION_TASKS_PREPARED",
                "group": group,
                "created": created,
                "no_material_disagreement": none,
            },
            indent=2,
        )
    )


def _result_page(
    result: dict[str, Any], document_token: str, page: int
) -> dict[str, Any]:
    document = _document_by_token(result)[document_token]
    return _page_by_number(document)[page]


def _arm_for_token(mapping_document: dict[str, Any], token: str | None) -> str | None:
    if token in {None, "tie"}:
        return token
    for arm, value in mapping_document["candidate_tokens"].items():
        if value == token:
            return arm
    raise VTRValidationError(f"candidate token absent from runtime mapping: {token}")


def _mapped_verdict(
    page: dict[str, Any],
    task_document: dict[str, Any],
    mapping_document: dict[str, Any],
    *,
    boundary: bool = False,
) -> str | None:
    label = (
        page["inbound_boundary"]["winner"] if boundary else page["overall_preference"]
    )
    token = _token_for_label(task_document, label)
    return _arm_for_token(mapping_document, token)


def _majority_verdict(values: list[str | None]) -> tuple[str, str | None]:
    votes = [value for value in values if value is not None]
    if not votes:
        return "tie", "NO_VALID_VERDICT"
    counts = Counter(votes)
    winner, count = counts.most_common(1)[0]
    if count >= 2 or len(votes) == 1:
        return winner, None
    if set(votes) == {"project", "baseline", "tie"}:
        return "tie", "UNRESOLVED_THREE_WAY"
    return "tie", "UNRESOLVED_VERDICT"


def _mean_or_median(values: list[int], adjudicated: bool) -> float | None:
    if not values:
        return None
    return float(statistics.median(values) if adjudicated else statistics.mean(values))


def _jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    _write_text(
        path,
        "".join(
            json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows
        ),
    )


def _write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def _task_doc(task: dict[str, Any], document_token: str) -> dict[str, Any]:
    return next(
        row for row in task["documents"] if row["document_token"] == document_token
    )


def _adjudicator_for_batch(
    batch_id: str,
    disputes: dict[str, list[dict[str, Any]]],
) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    if not disputes:
        return None, None
    task_path = RUN_ROOT / "adjudication_tasks" / f"{batch_id}.json"
    if not task_path.is_file():
        raise VTRValidationError(f"missing adjudication task for disputes: {task_path}")
    task = _read_json(task_path)
    validate_task(task)
    result_path = Path(task["output_path"])
    if not result_path.is_file():
        raise VTRValidationError(f"missing adjudicator result: {result_path}")
    result = validate_reader_result(task, _read_json(result_path), adjudication=True)
    return task, result


def _final_rows(
    group: str,
) -> tuple[
    list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]
]:
    frozen = discover_inputs()
    mapping, _ = _runtime_mapping(frozen)
    documents = _all_documents(frozen)
    wanted = {row["document_id"] for row in frozen["groups"][group]["documents"]}
    document_for_token = {
        row["document_token"]: (document_id, row)
        for document_id, row in mapping["documents"].items()
        if document_id in wanted
    }
    page_rows: list[dict[str, Any]] = []
    boundary_rows: list[dict[str, Any]] = []
    source_rows: list[dict[str, Any]] = []
    order_unstable = 0
    adjudicated_pages = 0
    compared_pages = 0
    for batch_id in GROUP_BATCHES[group]:
        task1, result1, task2, result2 = _load_reader_pair(batch_id)
        disputes = _detect_disputes(task1, result1, task2, result2)
        adj_task, adj_result = _adjudicator_for_batch(batch_id, disputes)
        for task_document1 in task1["documents"]:
            document_token = task_document1["document_token"]
            if document_token not in document_for_token:
                continue
            document_id, mapping_document = document_for_token[document_token]
            document = documents[document_id]
            task_document2 = _task_doc(task2, document_token)
            dispute_by_page = {
                row["page"]: row for row in disputes.get(document_token, [])
            }
            if adj_task:
                adj_task_document = (
                    _task_doc(adj_task, document_token)
                    if document_token
                    in {row["document_token"] for row in adj_task["documents"]}
                    else None
                )
            else:
                adj_task_document = None
            for page_number in range(1, document["pages"] + 1):
                page1 = _result_page(result1, document_token, page_number)
                page2 = _result_page(result2, document_token, page_number)
                dispute = dispute_by_page.get(page_number)
                adjudicated = dispute is not None
                page3 = (
                    _result_page(adj_result, document_token, page_number)
                    if adjudicated and adj_result
                    else None
                )
                if adjudicated:
                    adjudicated_pages += 1
                verdict1 = _mapped_verdict(page1, task_document1, mapping_document)
                verdict2 = _mapped_verdict(page2, task_document2, mapping_document)
                if verdict1 is not None and verdict2 is not None:
                    compared_pages += 1
                    order_unstable += int(verdict1 != verdict2)
                verdicts = [verdict1, verdict2]
                if adjudicated and page3 is not None and adj_task_document is not None:
                    verdicts.append(
                        _mapped_verdict(page3, adj_task_document, mapping_document)
                    )
                final_verdict, unresolved = _majority_verdict(verdicts)
                valid_pages = [
                    page
                    for page in (page1, page2, page3)
                    if page is not None and page["input_validity"] == "VALID"
                ]
                final_valid = len(valid_pages) >= (2 if page3 is not None else 1)
                final_scores: dict[str, dict[str, float | None]] = {
                    "project": {},
                    "baseline": {},
                }
                evidence: dict[str, Any] = {"reviewer_r1": {}, "reviewer_r2": {}}
                if page3 is not None:
                    evidence["adjudicator"] = {}
                for arm in ("project", "baseline"):
                    candidate_token = mapping_document["candidate_tokens"][arm]
                    candidates = [
                        _normalized_candidate(page1, task_document1, candidate_token),
                        _normalized_candidate(page2, task_document2, candidate_token),
                    ]
                    if page3 is not None and adj_task_document is not None:
                        candidates.append(
                            _normalized_candidate(
                                page3, adj_task_document, candidate_token
                            )
                        )
                    for dimension in DIMENSIONS:
                        values = [
                            candidate[dimension]
                            for candidate in candidates
                            if candidate[dimension] is not None
                        ]
                        final_scores[arm][dimension] = (
                            _mean_or_median(values, adjudicated)
                            if final_valid
                            else None
                        )
                    evidence["reviewer_r1"][arm] = candidates[0]["observable_evidence"]
                    evidence["reviewer_r2"][arm] = candidates[1]["observable_evidence"]
                    if len(candidates) == 3:
                        evidence["adjudicator"][arm] = candidates[2][
                            "observable_evidence"
                        ]
                image_hashes = {}
                for label, candidate in task_document1["candidates"].items():
                    del label
                    for row in candidate["publication_pages"]:
                        if row["page"] == page_number:
                            image_hashes[row["image_path"]] = row["image_sha256"]
                row = {
                    "group": group,
                    "document_id": document_id,
                    "document_token": document_token,
                    "direction": document["direction"],
                    "target_language": document["target_language"],
                    "page": page_number,
                    "source_boundary_label": page1["source_page_label"],
                    "review_status": "SCORED" if final_valid else "NOT_SCORABLE",
                    "adjudication_status": "ADJUDICATED"
                    if adjudicated
                    else "NOT_REQUIRED",
                    "dispute_fields": dispute["required_fields"] if dispute else [],
                    "unresolved_status": unresolved,
                    "final_scores": final_scores,
                    "winner": final_verdict if final_valid else None,
                    "reviewer_verdicts": {"r1": verdict1, "r2": verdict2},
                    "evidence": evidence,
                    "provenance": {
                        "review_backend": BACKEND,
                        "model": MODEL,
                        "reasoning_effort": REASONING,
                        "prompt_path": task1["prompt_path"],
                        "prompt_sha256": task1["prompt_sha256"],
                        "task_sha256": {
                            "r1": task1["task_sha256"],
                            "r2": task2["task_sha256"],
                            "adjudicator": adj_task["task_sha256"]
                            if adjudicated and adj_task
                            else None,
                        },
                        "candidate_image_hashes": image_hashes,
                        "reviewer_role": [
                            task1["reviewer_role"],
                            task2["reviewer_role"],
                        ],
                        "review_task_name": [
                            task1["review_task_name"],
                            task2["review_task_name"],
                        ],
                        "source_boundary_label": page1["source_page_label"],
                        "review_status": "COMPLETE",
                        "adjudication_status": "ADJUDICATED"
                        if adjudicated
                        else "NOT_REQUIRED",
                    },
                }
                page_rows.append(row)

                inbound1, inbound2 = (
                    page1["inbound_boundary"],
                    page2["inbound_boundary"],
                )
                if page_number > 1:
                    source_label = inbound1["source_boundary_label"]
                    boundary_adjudicated = adjudicated and any(
                        field.startswith("continuity_")
                        for field in dispute["required_fields"]
                    )
                    continuity_scores: dict[str, float | None] = {
                        "project": None,
                        "baseline": None,
                    }
                    boundary_verdicts: list[str | None] = []
                    if source_label == "same_article" and final_valid:
                        boundary_verdicts = [
                            _mapped_verdict(
                                page1, task_document1, mapping_document, boundary=True
                            ),
                            _mapped_verdict(
                                page2, task_document2, mapping_document, boundary=True
                            ),
                        ]
                        if (
                            boundary_adjudicated
                            and page3 is not None
                            and adj_task_document is not None
                        ):
                            boundary_verdicts.append(
                                _mapped_verdict(
                                    page3,
                                    adj_task_document,
                                    mapping_document,
                                    boundary=True,
                                )
                            )
                        for arm in ("project", "baseline"):
                            candidate_token = mapping_document["candidate_tokens"][arm]
                            values = []
                            for page, task_document in (
                                (page1, task_document1),
                                (page2, task_document2),
                                (page3, adj_task_document),
                            ):
                                if page is None or task_document is None:
                                    continue
                                label = _label_for_token(task_document, candidate_token)
                                value = page["inbound_boundary"]["candidate_scores"][
                                    label
                                ]
                                if value is not None:
                                    values.append(value)
                            continuity_scores[arm] = _mean_or_median(
                                values, boundary_adjudicated
                            )
                        boundary_winner, boundary_unresolved = _majority_verdict(
                            boundary_verdicts
                        )
                        boundary_status = "SCORED"
                    else:
                        boundary_winner, boundary_unresolved, boundary_status = (
                            None,
                            None,
                            "N_A",
                        )
                    boundary_rows.append(
                        {
                            "group": group,
                            "document_id": document_id,
                            "document_token": document_token,
                            "direction": document["direction"],
                            "from_page": page_number - 1,
                            "to_page": page_number,
                            "source_boundary_label": source_label,
                            "review_status": boundary_status,
                            "adjudication_status": "ADJUDICATED"
                            if boundary_adjudicated
                            else "NOT_REQUIRED",
                            "unresolved_status": boundary_unresolved,
                            "final_scores": continuity_scores,
                            "winner": boundary_winner,
                            "reviewer_verdicts": {
                                "r1": boundary_verdicts[0]
                                if boundary_verdicts
                                else None,
                                "r2": boundary_verdicts[1]
                                if len(boundary_verdicts) > 1
                                else None,
                            },
                            "evidence": {
                                "r1": inbound1["observable_evidence"],
                                "r2": inbound2["observable_evidence"],
                                "adjudicator": page3["inbound_boundary"][
                                    "observable_evidence"
                                ]
                                if boundary_adjudicated and page3
                                else None,
                            },
                            "provenance": row["provenance"],
                        }
                    )
        boundary_task = _read_json(
            RUN_ROOT / "source_boundary_tasks" / f"{batch_id}.json"
        )
        boundary_result = validate_boundary_result(
            boundary_task, _read_json(Path(boundary_task["output_path"]))
        )
        for document in boundary_result["documents"]:
            if document["document_id"] in wanted:
                source_rows.extend(
                    [
                        {"document_id": document["document_id"], "kind": "page", **item}
                        for item in document["pages"]
                    ]
                )
                source_rows.extend(
                    [
                        {
                            "document_id": document["document_id"],
                            "kind": "boundary",
                            **item,
                        }
                        for item in document["boundaries"]
                    ]
                )
    stats = {
        "order_swap_unstable_count": order_unstable,
        "order_swap_comparable_pages": compared_pages,
        "order_swap_instability_rate": order_unstable / compared_pages
        if compared_pages
        else None,
        "adjudicated_pages": adjudicated_pages,
        "adjudication_rate": adjudicated_pages / len(page_rows) if page_rows else None,
    }
    return page_rows, boundary_rows, source_rows, stats


def _average(values: list[float | None]) -> float | None:
    present = [float(value) for value in values if value is not None]
    return statistics.mean(present) if present else None


def _fmt(value: float | None) -> str:
    return "N/A" if value is None else f"{value:.6f}"


def _aggregate_slice(
    pages: list[dict[str, Any]], boundaries: list[dict[str, Any]]
) -> dict[str, Any]:
    scored_pages = [row for row in pages if row["review_status"] == "SCORED"]
    scored_boundaries = [row for row in boundaries if row["review_status"] == "SCORED"]
    dimensions = {}
    for dimension in DIMENSIONS:
        project = _average(
            [row["final_scores"]["project"][dimension] for row in scored_pages]
        )
        baseline = _average(
            [row["final_scores"]["baseline"][dimension] for row in scored_pages]
        )
        dimensions[dimension] = {
            "project_mean": project,
            "baseline_mean": baseline,
            "delta": project - baseline
            if project is not None and baseline is not None
            else None,
        }
    project_flow = _average(
        [row["final_scores"]["project"] for row in scored_boundaries]
    )
    baseline_flow = _average(
        [row["final_scores"]["baseline"] for row in scored_boundaries]
    )
    page_wins = Counter(row["winner"] for row in scored_pages)
    flow_wins = Counter(row["winner"] for row in scored_boundaries)
    na_reasons = Counter(
        row["source_boundary_label"]
        for row in boundaries
        if row["review_status"] != "SCORED"
    )
    return {
        "pages_total": len(pages),
        "pages_scored": len(scored_pages),
        "pages_not_scorable": len(pages) - len(scored_pages),
        "dimensions": dimensions,
        "vtr_page": dimensions["overall_readability"],
        "page_win_counts": {
            key: page_wins.get(key, 0) for key in ("project", "tie", "baseline")
        },
        "boundaries_total": len(boundaries),
        "boundaries_scored": len(scored_boundaries),
        "boundaries_na": len(boundaries) - len(scored_boundaries),
        "boundary_na_reasons": dict(sorted(na_reasons.items())),
        "vtr_flow": {
            "project_mean": project_flow,
            "baseline_mean": baseline_flow,
            "delta": project_flow - baseline_flow
            if project_flow is not None and baseline_flow is not None
            else None,
        },
        "flow_win_counts": {
            key: flow_wins.get(key, 0) for key in ("project", "tie", "baseline")
        },
    }


def _summary_markdown(
    group: str,
    overall: dict[str, Any],
    by_document: dict[str, dict[str, Any]],
    by_direction: dict[str, dict[str, Any]],
    page_rows: list[dict[str, Any]],
    boundary_rows: list[dict[str, Any]],
    stats: dict[str, Any],
) -> str:
    lines = [
        f"# {group} GPT-5.6 Sol multimodal trial-reading comparison",
        "",
        "This blind comparison measures the first-read experience of an ordinary target-language magazine reader. It uses a GPT-5.6 Sol multimodal judge with two independent order-swapped reviews. Candidate identity was fixed within each publication and reversed between R1 and R2.",
        "",
        "Source-only boundary annotators inspected source page images and non-authoritative ArticleIR/chain/page-kind machine hints. They labeled reading pages and adjacent boundaries before translated candidates were reviewed. Normal page endings and natural continuation were protected from page-level penalties; continuity was scored only on the later page of a `same_article` boundary.",
        "",
        "## Corpus and primary scores",
        "",
        f"- Input: {overall['pages_total']} pages; {overall['pages_scored']} scorable; {overall['pages_not_scorable']} not scorable.",
        f"- VTR-Page project/baseline/delta: {_fmt(overall['vtr_page']['project_mean'])} / {_fmt(overall['vtr_page']['baseline_mean'])} / {_fmt(overall['vtr_page']['delta'])}.",
        f"- Page win/tie/loss: {overall['page_win_counts']['project']} / {overall['page_win_counts']['tie']} / {overall['page_win_counts']['baseline']}.",
        f"- VTR-Flow project/baseline/delta: {_fmt(overall['vtr_flow']['project_mean'])} / {_fmt(overall['vtr_flow']['baseline_mean'])} / {_fmt(overall['vtr_flow']['delta'])}.",
        f"- Flow win/tie/loss: {overall['flow_win_counts']['project']} / {overall['flow_win_counts']['tie']} / {overall['flow_win_counts']['baseline']}; valid boundaries {overall['boundaries_scored']}; N/A {overall['boundaries_na']} ({json.dumps(overall['boundary_na_reasons'], ensure_ascii=False, sort_keys=True)}).",
        f"- Order-swap instability: {stats['order_swap_unstable_count']}/{stats['order_swap_comparable_pages']} ({_fmt(stats['order_swap_instability_rate'])}).",
        f"- Adjudication: {stats['adjudicated_pages']}/{overall['pages_total']} pages ({_fmt(stats['adjudication_rate'])}).",
        "",
        "## Page dimensions",
        "",
        "| dimension | project | baseline | delta |",
        "|---|---:|---:|---:|",
    ]
    for dimension in DIMENSIONS:
        row = overall["dimensions"][dimension]
        lines.append(
            f"| {dimension} | {_fmt(row['project_mean'])} | {_fmt(row['baseline_mean'])} | {_fmt(row['delta'])} |"
        )
    lines.extend(
        [
            "",
            "## Results by publication",
            "",
            "| document | direction | pages | VTR-Page P/B/delta | VTR-Flow P/B/delta | page W/T/L |",
            "|---|---|---:|---|---|---|",
        ]
    )
    directions_by_doc = {row["document_id"]: row["direction"] for row in page_rows}
    for document_id, row in sorted(by_document.items()):
        lines.append(
            f"| {document_id} | {directions_by_doc[document_id]} | {row['pages_total']} | "
            f"{_fmt(row['vtr_page']['project_mean'])} / {_fmt(row['vtr_page']['baseline_mean'])} / {_fmt(row['vtr_page']['delta'])} | "
            f"{_fmt(row['vtr_flow']['project_mean'])} / {_fmt(row['vtr_flow']['baseline_mean'])} / {_fmt(row['vtr_flow']['delta'])} | "
            f"{row['page_win_counts']['project']} / {row['page_win_counts']['tie']} / {row['page_win_counts']['baseline']} |"
        )
    if group == "T5":
        lines.extend(
            [
                "",
                "## T5 atomic micro-averages by direction",
                "",
                "The direction rows average atomic pages and valid atomic `same_article` boundaries directly; publication means are not averaged.",
                "",
                "| direction | pages | VTR-Page P/B/delta | valid flow | VTR-Flow P/B/delta |",
                "|---|---:|---|---:|---|",
            ]
        )
        for direction, row in sorted(by_direction.items()):
            lines.append(
                f"| {direction} | {row['pages_total']} | {_fmt(row['vtr_page']['project_mean'])} / {_fmt(row['vtr_page']['baseline_mean'])} / {_fmt(row['vtr_page']['delta'])} | {row['boundaries_scored']} | {_fmt(row['vtr_flow']['project_mean'])} / {_fmt(row['vtr_flow']['baseline_mean'])} / {_fmt(row['vtr_flow']['delta'])} |"
            )
    unclear_pages = sum(row["source_boundary_label"] == "unclear" for row in page_rows)
    unclear_boundaries = sum(
        row["source_boundary_label"] == "unclear" for row in boundary_rows
    )
    lines.extend(
        [
            "",
            "## N/A, uncertainty, and observable evidence",
            "",
            f"Source-only labels retained {unclear_pages} unclear pages and {unclear_boundaries} unclear adjacent boundaries. These continuity boundaries remain N/A and are never forced to a verdict.",
            "",
        ]
    )
    examples = [row for row in page_rows if row["review_status"] == "SCORED"][:3]
    for row in examples:
        evidence = row["evidence"]["reviewer_r1"]
        lines.append(
            f"- `{row['document_id']}` page {row['page']}: {json.dumps(evidence, ensure_ascii=False, sort_keys=True)}"
        )
    lines.extend(
        [
            "",
            "## Limitations",
            "",
            "GPT-5.6 Sol is a black-box multimodal judge, and recognition of small Chinese type can still affect judgments. This result measures target-reader trial-reading experience. MQM, terminology evaluation, and deterministic layout metrics continue to perform their distinct measurement roles and were not shown to readers. NEA and nuclear each contain one publication and therefore support only descriptive single-publication comparisons; neither is combined with T5 or with the other single-publication group.",
            "",
        ]
    )
    return "\n".join(lines)


def _flat_page_csv(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        flat = {
            key: row[key]
            for key in (
                "group",
                "document_id",
                "direction",
                "page",
                "source_boundary_label",
                "review_status",
                "adjudication_status",
                "winner",
                "unresolved_status",
            )
        }
        for dimension in DIMENSIONS:
            project = row["final_scores"]["project"][dimension]
            baseline = row["final_scores"]["baseline"][dimension]
            flat[f"project_{dimension}"] = project
            flat[f"baseline_{dimension}"] = baseline
            flat[f"delta_{dimension}"] = (
                project - baseline
                if project is not None and baseline is not None
                else None
            )
        flat["evidence_json"] = json.dumps(
            row["evidence"], ensure_ascii=False, sort_keys=True
        )
        output.append(flat)
    return output


def _flat_boundary_csv(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    output = []
    for row in rows:
        project, baseline = (
            row["final_scores"]["project"],
            row["final_scores"]["baseline"],
        )
        output.append(
            {
                "group": row["group"],
                "document_id": row["document_id"],
                "direction": row["direction"],
                "from_page": row["from_page"],
                "to_page": row["to_page"],
                "source_boundary_label": row["source_boundary_label"],
                "review_status": row["review_status"],
                "adjudication_status": row["adjudication_status"],
                "project_inbound_continuity_score": project,
                "baseline_inbound_continuity_score": baseline,
                "delta": project - baseline
                if project is not None and baseline is not None
                else None,
                "winner": row["winner"],
                "unresolved_status": row["unresolved_status"],
                "evidence_json": json.dumps(
                    row["evidence"], ensure_ascii=False, sort_keys=True
                ),
            }
        )
    return output


def _aggregate_csv_rows(
    values: dict[str, dict[str, Any]], key_name: str
) -> list[dict[str, Any]]:
    rows = []
    for key, aggregate in sorted(values.items()):
        row: dict[str, Any] = {
            key_name: key,
            "pages_total": aggregate["pages_total"],
            "pages_scored": aggregate["pages_scored"],
            "project_page_wins": aggregate["page_win_counts"]["project"],
            "ties": aggregate["page_win_counts"]["tie"],
            "baseline_page_wins": aggregate["page_win_counts"]["baseline"],
            "valid_boundaries": aggregate["boundaries_scored"],
            "na_boundaries": aggregate["boundaries_na"],
        }
        for dimension in DIMENSIONS:
            data = aggregate["dimensions"][dimension]
            for arm_key, output_key in (
                ("project_mean", "project"),
                ("baseline_mean", "baseline"),
                ("delta", "delta"),
            ):
                row[f"{output_key}_{dimension}"] = data[arm_key]
        row.update(
            {
                "project_vtr_flow": aggregate["vtr_flow"]["project_mean"],
                "baseline_vtr_flow": aggregate["vtr_flow"]["baseline_mean"],
                "delta_vtr_flow": aggregate["vtr_flow"]["delta"],
            }
        )
        rows.append(row)
    return rows


def _write_overview() -> None:
    lines = [
        "# GPT-5.6 Sol multimodal trial-reading overview",
        "",
        "The three evaluation groups are reported side by side. No combined score is calculated.",
        "",
        "| group | pages | VTR-Page project | baseline | delta | VTR-Flow project | baseline | delta |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    found = 0
    for group, spec in GROUPS.items():
        provenance_path = _abs(spec["result_root"]) / "provenance.json"
        if not provenance_path.is_file():
            continue
        aggregate = _read_json(provenance_path)["aggregate"]
        lines.append(
            f"| {group} | {aggregate['pages_total']} | {_fmt(aggregate['vtr_page']['project_mean'])} | {_fmt(aggregate['vtr_page']['baseline_mean'])} | {_fmt(aggregate['vtr_page']['delta'])} | {_fmt(aggregate['vtr_flow']['project_mean'])} | {_fmt(aggregate['vtr_flow']['baseline_mean'])} | {_fmt(aggregate['vtr_flow']['delta'])} |"
        )
        found += 1
    lines.extend(
        [
            "",
            "T5 is a 12-publication corpus. NEA and nuclear are independent single-publication descriptive comparisons and are not pooled with T5 or each other.",
            "",
        ]
    )
    if found:
        overview_name = (
            "vlm_trial_reading_gpt4omini_overview.md"
            if RUN_NAME == "v2"
            else "vlm_trial_reading_overview.md"
        )
        _write_text(ROOT / "evaluation/runs" / overview_name, "\n".join(lines))


def finalize(group: str) -> None:
    frozen = discover_inputs()
    page_rows, boundary_rows, source_rows, stats = _final_rows(group)
    expected = frozen["groups"][group]
    if (
        len(page_rows) != expected["page_count"]
        or len(boundary_rows) != expected["boundary_count"]
    ):
        raise VTRValidationError(f"{group}: atomic result count mismatch")
    overall = _aggregate_slice(page_rows, boundary_rows)
    by_document = {
        document["document_id"]: _aggregate_slice(
            [row for row in page_rows if row["document_id"] == document["document_id"]],
            [
                row
                for row in boundary_rows
                if row["document_id"] == document["document_id"]
            ],
        )
        for document in expected["documents"]
    }
    directions = sorted({row["direction"] for row in page_rows})
    by_direction = {
        direction: _aggregate_slice(
            [row for row in page_rows if row["direction"] == direction],
            [row for row in boundary_rows if row["direction"] == direction],
        )
        for direction in directions
    }
    result_root = _abs(GROUPS[group]["result_root"])
    _jsonl(result_root / "source_boundaries.jsonl", source_rows)
    _jsonl(result_root / "page_results.jsonl", page_rows)
    _jsonl(result_root / "boundary_results.jsonl", boundary_rows)
    page_csv = _flat_page_csv(page_rows)
    boundary_csv = _flat_boundary_csv(boundary_rows)
    _write_csv(result_root / "paired_page_scores.csv", page_csv, list(page_csv[0]))
    _write_csv(
        result_root / "paired_boundary_scores.csv", boundary_csv, list(boundary_csv[0])
    )
    document_csv = _aggregate_csv_rows(by_document, "document_id")
    direction_csv = _aggregate_csv_rows(by_direction, "direction")
    _write_csv(
        result_root / "results_by_document.csv", document_csv, list(document_csv[0])
    )
    _write_csv(
        result_root / "results_by_direction.csv", direction_csv, list(direction_csv[0])
    )
    provenance = {
        "schema_version": 1,
        "group": group,
        "run_hash": frozen["run_hash"],
        "review_backend": BACKEND,
        "model": MODEL,
        "reasoning_effort": REASONING,
        "protocol": "two independent order-swapped reviews",
        "frozen_inputs_sha256": sha256_file(RUN_ROOT / "frozen_inputs.json"),
        "prompt_paths_and_hashes": frozen["prompts"],
        "task_hashes": {
            path.relative_to(RUN_ROOT).as_posix(): _read_json(path)["task_sha256"]
            for path in sorted((RUN_ROOT / "source_boundary_tasks").glob("*.json"))
            + sorted((RUN_ROOT / "review_tasks").glob("**/*.json"))
            + sorted((RUN_ROOT / "adjudication_tasks").glob("*.json"))
            if _read_json(path).get("batch_id") in GROUP_BATCHES[group]
        },
        "aggregate": overall,
        "stability": stats,
    }
    _write_json(result_root / "provenance.json", provenance)
    summary = _summary_markdown(
        group, overall, by_document, by_direction, page_rows, boundary_rows, stats
    )
    _write_text(result_root / "summary.md", summary)
    _write_text(_abs(GROUPS[group]["comparison"]), summary)
    _write_overview()
    print(
        json.dumps(
            {
                "status": "FINALIZED",
                "group": group,
                "pages": len(page_rows),
                "boundaries": len(boundary_rows),
                "vtr_page": overall["vtr_page"],
                "vtr_flow": overall["vtr_flow"],
                "result_root": str(result_root),
            },
            indent=2,
        )
    )


def _preparation_audit(*, allow_review_outputs: bool = False) -> dict[str, Any]:
    frozen = discover_inputs()
    frozen_path = RUN_ROOT / "frozen_inputs.json"
    if not frozen_path.is_file() or _read_json(frozen_path) != frozen:
        raise VTRValidationError(
            "frozen_inputs.json is missing or differs from live identities"
        )
    mapping, mapping_path = _runtime_mapping(frozen)
    documents = _all_documents(frozen)
    expected_document_tokens = {
        row["document_token"] for row in mapping["documents"].values()
    }
    physical_document_tokens = {
        path.name for path in ANON_ROOT.iterdir() if path.is_dir()
    }
    if physical_document_tokens != expected_document_tokens:
        raise VTRValidationError(
            "anonymous document directories differ from the final runtime mapping"
        )
    source_pages = 0
    candidate_pages = 0
    text_layers = 0
    image_hashes: dict[str, str] = {}
    for document_id, document in documents.items():
        anonymous = mapping["documents"][document_id]
        for value in (
            anonymous["document_token"],
            anonymous["source_token"],
            *anonymous["candidate_tokens"].values(),
        ):
            lowered = value.lower()
            if any(forbidden in lowered for forbidden in FORBIDDEN_ANON_NAMES):
                raise VTRValidationError(
                    f"forbidden identity string in anonymous token: {value}"
                )
        rendered = _load_rendered(document, anonymous)
        source_pages += len(rendered["source"])
        text_layers += len(rendered["source"])
        for token in anonymous["candidate_tokens"].values():
            candidate_pages += len(rendered[token])
            text_layers += len(rendered[token])
        for rows in rendered.values():
            for row in rows:
                image_hashes[row["image_path"]] = row["image_sha256"]
    task_pages = 0
    task_boundaries = 0
    boundary_task_hashes = {}
    boundary_result_hashes = {}
    for batch_id, expected_documents in BATCHES.items():
        task_path = RUN_ROOT / "source_boundary_tasks" / f"{batch_id}.json"
        if not task_path.is_file():
            raise VTRValidationError(f"missing source boundary task {batch_id}")
        task = _read_json(task_path)
        validate_task(task)
        if [row["document_id"] for row in task["documents"]] != expected_documents:
            raise VTRValidationError(f"{batch_id}: task publication order mismatch")
        task_pages += sum(len(row["pages"]) for row in task["documents"])
        task_boundaries += sum(len(row["boundaries"]) for row in task["documents"])
        for document in task["documents"]:
            for page in document["pages"]:
                image_path = Path(page["image_path"])
                text_path = Path(page["text_layer_path"])
                if (
                    not _path_under(image_path, ANON_ROOT)
                    or not _path_under(text_path, ANON_ROOT)
                    or sha256_file(image_path) != page["image_sha256"]
                    or sha256_file(text_path) != page["text_layer_sha256"]
                ):
                    raise VTRValidationError(
                        f"{batch_id}: source evidence identity mismatch"
                    )
        boundary_task_hashes[batch_id] = task["task_sha256"]
        result_path = Path(task["output_path"])
        result = validate_boundary_result(task, _read_json(result_path))
        boundary_result_hashes[batch_id] = sha256_file(result_path)
        if sum(len(row["pages"]) for row in result["documents"]) != sum(
            len(row["pages"]) for row in task["documents"]
        ):
            raise VTRValidationError(f"{batch_id}: imported page labels incomplete")
    if (source_pages, candidate_pages, text_layers, task_pages, task_boundaries) != (
        145,
        290,
        435,
        145,
        131,
    ):
        raise VTRValidationError(
            "preparation counts differ from 145 source / 290 candidate / 435 text / 145 task pages / 131 boundaries"
        )
    physical_pngs = list(ANON_ROOT.glob("**/*.png"))
    physical_text_layers = list(ANON_ROOT.glob("**/*.text.json"))
    if len(physical_pngs) != 435 or len(physical_text_layers) != 435:
        raise VTRValidationError(
            "anonymous tree must physically contain exactly 435 PNG and 435 text JSON files"
        )
    for path in (*physical_pngs, *physical_text_layers):
        if path.is_symlink():
            raise VTRValidationError(f"anonymous evidence may not be a symlink: {path}")
        relative_parts = path.relative_to(ANON_ROOT).parts[:-1]
        if any(
            forbidden in part.lower()
            for part in relative_parts
            for forbidden in FORBIDDEN_ANON_NAMES
        ):
            raise VTRValidationError(
                f"forbidden identity string in anonymous evidence path: {path}"
            )
    common_audit = {
        "status": "PREPARATION_VALID",
        "run_hash": frozen["run_hash"],
        "frozen_inputs_sha256": sha256_file(frozen_path),
        "candidate_mapping_path": str(mapping_path.resolve()),
        "candidate_mapping_sha256": sha256_file(mapping_path),
        "source_page_renders": source_pages,
        "candidate_page_renders": candidate_pages,
        "text_layers": text_layers,
        "source_boundary_task_pages": task_pages,
        "source_adjacent_boundaries": task_boundaries,
        "anonymous_image_count": len(image_hashes),
        "physical_anonymous_png_count": len(physical_pngs),
        "physical_anonymous_text_count": len(physical_text_layers),
        "anonymous_image_set_sha256": canonical_sha256(image_hashes),
        "boundary_task_hashes": boundary_task_hashes,
    }
    if RUN_NAME is None:
        return common_audit
    review_task_hashes: dict[str, str] = {}
    review_task_image_hashes: dict[str, str] = {}
    review_assignments = 0
    for batch_id in BATCHES:
        round_tasks = []
        for round_number in (1, 2):
            task_path = RUN_ROOT / "review_tasks" / batch_id / f"R{round_number}.json"
            task = _read_json(task_path)
            validate_task(task)
            if task["task_type"] != "reader":
                raise VTRValidationError(
                    f"{batch_id}/R{round_number}: not a reader task"
                )
            round_tasks.append(task)
            review_task_hashes[f"{batch_id}-R{round_number}"] = task["task_sha256"]
            review_assignments += sum(
                len(row["scoring_items"]) for row in task["documents"]
            )
            for path_string, expected_hash in task["candidate_image_hashes"].items():
                path = Path(path_string)
                if not _path_under(path, ANON_ROOT):
                    raise VTRValidationError(
                        f"{batch_id}/R{round_number}: candidate image escapes anonymous root"
                    )
                if sha256_file(path) != expected_hash:
                    raise VTRValidationError(
                        f"{batch_id}/R{round_number}: candidate image hash mismatch"
                    )
                prior = review_task_image_hashes.setdefault(path_string, expected_hash)
                if prior != expected_hash:
                    raise VTRValidationError(
                        "inconsistent candidate image hash in tasks"
                    )
            for document in task["documents"]:
                forbidden_values = json.dumps(document, ensure_ascii=False).lower()
                for forbidden in (
                    "project",
                    "baseline",
                    REFRESH_BASELINE_MODEL,
                    "output_baseline",
                ):
                    if forbidden in forbidden_values:
                        raise VTRValidationError(
                            f"{batch_id}/R{round_number}: reader metadata leaks {forbidden}"
                        )
                for candidate in document["candidates"].values():
                    for page in candidate["publication_pages"]:
                        text_path = Path(page["text_layer_path"])
                        if (
                            not _path_under(text_path, ANON_ROOT)
                            or sha256_file(text_path) != page["text_layer_sha256"]
                        ):
                            raise VTRValidationError(
                                f"{batch_id}/R{round_number}: text-layer identity mismatch"
                            )
        docs1 = {row["document_token"]: row for row in round_tasks[0]["documents"]}
        docs2 = {row["document_token"]: row for row in round_tasks[1]["documents"]}
        if set(docs1) != set(docs2):
            raise VTRValidationError(f"{batch_id}: R1/R2 document sets differ")
        for token in docs1:
            labels1, labels2 = (
                docs1[token]["candidate_labels"],
                docs2[token]["candidate_labels"],
            )
            if labels1["A"] != labels2["B"] or labels1["B"] != labels2["A"]:
                raise VTRValidationError(
                    f"{batch_id}/{token}: R2 is not a complete reversal"
                )
    if review_assignments != 290:
        raise VTRValidationError(
            f"reader tasks must contain 290 page assignments, found {review_assignments}"
        )
    if len(review_task_image_hashes) != 290:
        raise VTRValidationError(
            f"reader tasks must reference 290 distinct candidate images, found {len(review_task_image_hashes)}"
        )
    boundary_import_path = RUN_ROOT / "boundary_import_audit.json"
    boundary_import = _read_json(boundary_import_path)
    if boundary_import.get("status") != "COMPLETE" or set(
        boundary_import.get("groups", {})
    ) != set(GROUPS):
        raise VTRValidationError("boundary import audit is absent or incomplete")
    inventory_path = RUN_ROOT / "baseline_inventory.json"
    delta_path = RUN_ROOT / "input_delta.json"
    inventory = _read_json(inventory_path)
    delta = _read_json(delta_path)
    if delta.get("unchanged_hash_samples"):
        raise VTRValidationError(
            "input delta contains unchanged old/new baseline hashes"
        )
    if inventory.get("file_count") != len(inventory.get("files", [])):
        raise VTRValidationError("baseline inventory file count mismatch")
    if any(
        row.get("is_pdf") and (not row.get("openable") or not row.get("renderable"))
        for row in inventory["files"]
    ):
        raise VTRValidationError("baseline inventory includes an invalid PDF")
    inventory_by_path = {row["repository_path"]: row for row in inventory["files"]}
    delta_by_document = {
        (row["group"], row["sample_id"]): row for row in delta["documents"]
    }
    for group, group_row in frozen["groups"].items():
        for document in group_row["documents"]:
            identity = document["baseline"]
            expected = {
                "path": identity["path"],
                "sha256": identity["sha256"],
                "bytes": identity["bytes"],
                "pages": identity["pages"],
            }
            inventory_row = inventory_by_path.get(identity["path"])
            if inventory_row is None or any(
                inventory_row[key] != expected[key]
                for key in ("sha256", "bytes", "pages")
            ):
                raise VTRValidationError(
                    f"{group}/{document['document_id']}: frozen baseline differs from inventory"
                )
            delta_row = delta_by_document.get((group, document["document_id"]))
            if delta_row is None or delta_row["new_baseline"] != expected:
                raise VTRValidationError(
                    f"{group}/{document['document_id']}: frozen baseline differs from input delta"
                )
    stale_outputs = [
        path
        for directory in (
            RUN_ROOT / "raw/reviewer_r1",
            RUN_ROOT / "raw/reviewer_r2",
            RUN_ROOT / "raw/adjudicator",
            RUN_ROOT / "adjudication_tasks",
        )
        if directory.exists()
        for path in directory.glob("*.json")
    ]
    if stale_outputs and not allow_review_outputs:
        raise VTRValidationError(
            f"new run contains reader/adjudication artifacts before review: {stale_outputs}"
        )
    old_checkpoint = _read_json(OLD_RUN_ROOT / "resume_checkpoint.json")
    old_mapping = _read_json(
        _abs(old_checkpoint["retained_local_evidence"]["candidate_mapping"])
    )
    old_tokens = {
        value
        for row in old_mapping["documents"].values()
        for value in (
            row["document_token"],
            row["source_token"],
            *row["candidate_tokens"].values(),
        )
    }
    new_tokens = {
        value
        for row in mapping["documents"].values()
        for value in (
            row["document_token"],
            row["source_token"],
            *row["candidate_tokens"].values(),
        )
    }
    if old_tokens & new_tokens:
        raise VTRValidationError("v2 anonymous tokens overlap the T6-01 mapping")
    return {
        **common_audit,
        "boundary_result_hashes": boundary_result_hashes,
        "review_task_hashes": review_task_hashes,
        "review_page_assignments": review_assignments,
        "review_distinct_candidate_images": len(review_task_image_hashes),
        "r2_complete_reversal": True,
        "anonymous_tokens_disjoint_from_t6_01": True,
        "old_reader_artifacts_reused": False,
        "baseline_inventory_file_count": inventory["file_count"],
        "baseline_inventory_pdf_count": sum(
            bool(row["is_pdf"]) for row in inventory["files"]
        ),
        "selected_new_baseline_documents": len(delta["documents"]),
        "selected_new_baseline_pages": {
            group: frozen["groups"][group]["page_count"] for group in GROUPS
        },
        "unchanged_hash_samples": delta["unchanged_hash_samples"],
        "baseline_inventory_sha256": sha256_file(inventory_path),
        "input_delta_sha256": sha256_file(delta_path),
        "boundary_import_audit_sha256": sha256_file(boundary_import_path),
        "baseline_manifest_sha256": {
            group: sha256_file(_abs(spec["baseline_manifest"]))
            for group, spec in GROUPS.items()
        },
        "prompt_sha256": {
            name: row["sha256"] for name, row in frozen["prompts"].items()
        },
        "schema_sha256": {
            name: row["sha256"] for name, row in frozen["schemas"].items()
        },
        "t6_01_frozen_inputs_sha256": sha256_file(OLD_RUN_ROOT / "frozen_inputs.json"),
        "t6_01_resume_checkpoint_sha256": sha256_file(
            OLD_RUN_ROOT / "resume_checkpoint.json"
        ),
    }


def _write_preparation_records(audit: dict[str, Any]) -> None:
    prepared_at = dt.datetime.now(dt.timezone.utc).isoformat()
    prep_path = RUN_ROOT / "prep_audit.json"
    _write_json(prep_path, audit)
    ledger_rows = []
    for batch_id in BATCHES:
        task_path = RUN_ROOT / "source_boundary_tasks" / f"{batch_id}.json"
        task = _read_json(task_path)
        result_path = Path(task["output_path"])
        ledger_rows.append(
            {
                "time": prepared_at,
                "stage": "boundary_import",
                "agent_role": "vtr_refresh_prep",
                "task_path": _rel(task_path),
                "task_hash": task["task_sha256"],
                "result_path": _rel(result_path),
                "result_hash": sha256_file(result_path),
                "validation_status": "IMPORTED_VALID",
                "retry_count": 0,
            }
        )
        for round_number in (1, 2):
            review_path = RUN_ROOT / "review_tasks" / batch_id / f"R{round_number}.json"
            review_task = _read_json(review_path)
            ledger_rows.append(
                {
                    "time": prepared_at,
                    "stage": "reader_task_preparation",
                    "agent_role": "vtr_refresh_prep",
                    "task_path": _rel(review_path),
                    "task_hash": review_task["task_sha256"],
                    "result_path": _rel(Path(review_task["output_path"])),
                    "result_hash": None,
                    "validation_status": "PREPARED_VALID",
                    "retry_count": 0,
                }
            )
    ledger_path = RUN_ROOT / "controller_ledger.jsonl"
    _jsonl(ledger_path, ledger_rows)
    checkpoint = {
        "schema_version": 1,
        "status": "PREPARED_PENDING_INDEPENDENT_AUDIT",
        "prepared_at": prepared_at,
        "run_name": RUN_NAME,
        "run_hash": audit["run_hash"],
        "completed_stage": "refresh_inputs_boundary_import_and_reader_tasks_validated",
        "completed": {
            "baseline_documents": 14,
            "pages": 145,
            "source_boundaries": 131,
            "boundary_import_batches": 7,
            "reader_tasks_prepared": 14,
            "reader_page_assignments": 290,
        },
        "pending": {
            "independent_preparation_audit": True,
            "reader_tasks": [
                f"{batch_id}-R{round_number}"
                for batch_id in BATCHES
                for round_number in (1, 2)
            ],
            "adjudication": "not_prepared",
            "finalization": "not_started",
        },
        "reuse_policy": {
            "source_boundary_labels": "mechanically imported after source/pixel/prompt/schema identity validation",
            "old_reader_tasks_and_results": "invalidated and not reused",
            "candidate_mapping": "new isolated runtime mapping only",
        },
        "paths": {
            "run_root": _rel(RUN_ROOT),
            "anonymous_root": _rel(ANON_ROOT),
            "candidate_mapping": _rel(Path(audit["candidate_mapping_path"])),
            "prep_audit": _rel(prep_path),
            "controller_ledger": _rel(ledger_path),
        },
        "hashes": {
            "prep_audit_sha256": sha256_file(prep_path),
            "controller_ledger_sha256": sha256_file(ledger_path),
            "frozen_inputs_sha256": audit["frozen_inputs_sha256"],
            "candidate_mapping_sha256": audit["candidate_mapping_sha256"],
            "baseline_inventory_sha256": audit["baseline_inventory_sha256"],
            "input_delta_sha256": audit["input_delta_sha256"],
            "boundary_import_audit_sha256": audit["boundary_import_audit_sha256"],
            "anonymous_image_set_sha256": audit["anonymous_image_set_sha256"],
            "baseline_manifest_sha256": audit["baseline_manifest_sha256"],
            "t6_01_frozen_inputs_sha256": audit["t6_01_frozen_inputs_sha256"],
            "t6_01_resume_checkpoint_sha256": audit["t6_01_resume_checkpoint_sha256"],
        },
        "validation": {
            "preparation_only": "PREPARATION_VALID",
            "r2_complete_reversal": True,
            "anonymous_tokens_disjoint_from_t6_01": True,
            "old_reader_artifacts_reused": False,
        },
    }
    _write_json(RUN_ROOT / "resume_checkpoint.json", checkpoint)


def smoke(group: str) -> None:
    frozen = discover_inputs()
    mapping, _ = _runtime_mapping(frozen)
    document = frozen["groups"][group]["documents"][0]
    anonymous = mapping["documents"][document["document_id"]]
    rendered = _load_rendered(document, anonymous)
    arms = anonymous["r1_arm_order"]
    labels_to_tokens = {
        label: anonymous["candidate_tokens"][arm]
        for label, arm in zip(("A", "B"), arms, strict=True)
    }
    image_hashes = {
        rendered[token][0]["image_path"]: rendered[token][0]["image_sha256"]
        for token in labels_to_tokens.values()
    }
    prompt_path, prompt_hash = _prompt("vtr_reader_v1.md")
    task = {
        "schema_version": 1,
        "task_type": "reader",
        "task_id": "SMOKE-R1",
        "batch_id": "B00",
        "reviewer_role": "reader_b00_r1",
        "review_task_name": "reader_b00_r1",
        "prompt_path": prompt_path,
        "prompt_sha256": prompt_hash,
        "result_schema_path": str(
            (SCHEMA_ROOT / "vtr_reader_result_v1.schema.json").resolve()
        ),
        "output_path": str((RUN_ROOT / "smoke/anonymous_result.json").resolve()),
        "documents": [
            {
                "document_token": anonymous["document_token"],
                "target_language": document["target_language"],
                "page_count": 1,
                "reset_context_before_document": True,
                "candidate_labels": labels_to_tokens,
                "candidates": {
                    label: _publication_candidate([rendered[token][0]], token)
                    for label, token in labels_to_tokens.items()
                },
                "scoring_items": [
                    {
                        "page": 1,
                        "source_page_label": "unclear",
                        "inbound_boundary": {
                            "from_page": None,
                            "source_boundary_label": "document_start",
                        },
                        "context_window_pages": [1],
                    }
                ],
            }
        ],
        "candidate_image_hashes": image_hashes,
        "task_sha256": "",
    }
    task["task_sha256"] = _task_hash(task)
    validate_task(task)
    smoke_path = RUN_ROOT / "smoke/anonymous_task.json"
    _write_json(smoke_path, task)
    print(
        json.dumps(
            {
                "status": "SMOKE_VALID",
                "group": group,
                "task_path": str(smoke_path.resolve()),
                "task_sha256": task["task_sha256"],
                "task_schema_path": str(
                    (SCHEMA_ROOT / "vtr_task_v1.schema.json").resolve()
                ),
                "candidate_images": len(image_hashes),
            },
            indent=2,
        )
    )


def verify(*, preparation_only: bool) -> None:
    audit = _preparation_audit(allow_review_outputs=not preparation_only)
    if preparation_only:
        if RUN_NAME is not None:
            _write_preparation_records(audit)
        print(json.dumps(audit, indent=2))
        return
    missing: list[str] = []
    for group in GROUPS:
        try:
            _boundary_indexes(group)
        except VTRValidationError as error:
            missing.append(str(error))
            continue
        for batch_id in GROUP_BATCHES[group]:
            try:
                task1, result1, task2, result2 = _load_reader_pair(batch_id)
                disputes = _detect_disputes(task1, result1, task2, result2)
                _adjudicator_for_batch(batch_id, disputes)
            except VTRValidationError as error:
                missing.append(str(error))
        result_root = _abs(GROUPS[group]["result_root"])
        for name in (
            "provenance.json",
            "source_boundaries.jsonl",
            "page_results.jsonl",
            "boundary_results.jsonl",
            "paired_page_scores.csv",
            "paired_boundary_scores.csv",
            "results_by_document.csv",
            "results_by_direction.csv",
            "summary.md",
        ):
            if not (result_root / name).is_file():
                missing.append(f"missing finalized output: {result_root / name}")
        comparison = _abs(GROUPS[group]["comparison"])
        if not comparison.is_file():
            missing.append(f"missing comparison report: {comparison}")
    overview_name = (
        "vlm_trial_reading_gpt4omini_overview.md"
        if RUN_NAME == "v2"
        else "vlm_trial_reading_overview.md"
    )
    if not (ROOT / "evaluation/runs" / overview_name).is_file():
        missing.append("missing overview report")
    if missing:
        raise VTRValidationError(
            "completion gate not met:\n- " + "\n- ".join(dict.fromkeys(missing))
        )
    audit["status"] = "COMPLETE"
    print(json.dumps(audit, indent=2))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Prepare, validate, and aggregate blind VLM trial-reading files"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in (
        "prepare",
        "validate-boundaries",
        "prepare-reviews",
        "prepare-adjudication",
        "finalize",
        "smoke",
    ):
        child = subparsers.add_parser(command)
        child.add_argument("--group", choices=tuple(GROUPS), required=True)
        child.add_argument("--run-name")
    refresh_parser = subparsers.add_parser("refresh-prepare")
    refresh_parser.add_argument("--group", choices=tuple(GROUPS), required=True)
    refresh_parser.add_argument("--run-name", required=True)
    refresh_parser.add_argument("--baseline-root", required=True)
    import_parser = subparsers.add_parser("import-boundaries")
    import_parser.add_argument("--group", choices=tuple(GROUPS), required=True)
    import_parser.add_argument("--run-name", required=True)
    import_parser.add_argument("--from-run", required=True)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("--all", action="store_true", required=True)
    verify_parser.add_argument("--preparation-only", action="store_true")
    verify_parser.add_argument("--run-name")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        configure_run(args.run_name)
        if args.command == "refresh-prepare":
            refresh_prepare(args.group, args.baseline_root)
        elif args.command == "import-boundaries":
            import_boundaries(args.group, args.from_run)
        elif args.command == "prepare":
            prepare(args.group)
        elif args.command == "validate-boundaries":
            validate_boundaries(args.group)
        elif args.command == "prepare-reviews":
            prepare_reviews(args.group)
        elif args.command == "prepare-adjudication":
            prepare_adjudication(args.group)
        elif args.command == "finalize":
            finalize(args.group)
        elif args.command == "smoke":
            smoke(args.group)
        elif args.command == "verify":
            verify(preparation_only=args.preparation_only)
        else:  # pragma: no cover
            raise AssertionError(args.command)
    except VTRValidationError as error:
        print(
            json.dumps({"status": "BLOCKED", "error": str(error)}, indent=2),
            file=sys.stderr,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

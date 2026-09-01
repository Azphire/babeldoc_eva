"""Minimal reusable manifest contract and read-only artifact inventory."""

from __future__ import annotations

import csv
import hashlib
import json
import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from . import read_json

SCHEMA_VERSION = 1
REQUIRED_DOCUMENT_FIELDS = ("sample_id", "source_pdf", "target_pdf")
_RUN_LABEL = re.compile(r"(?:^|[_-])(T\d+)$", re.IGNORECASE)
_NEA_LABEL = re.compile(r"(?:^|[_-])(NEA)$", re.IGNORECASE)


def repo_root(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    raise ValueError("current path is not inside a Git checkout")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: Any) -> str:
    raw = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def run_label(manifest: dict[str, Any]) -> str:
    """Return a short readable packet/report label derived from the manifest."""
    explicit = str(manifest.get("run_label") or "").strip()
    if explicit:
        readable = re.sub(r"[^A-Za-z0-9]+", "-", explicit).strip("-").upper()
        return readable[:16] or "RUN"
    run_id = str(manifest.get("run_id") or manifest.get("arm_id") or "RUN")
    match = _RUN_LABEL.search(run_id)
    if match:
        return match.group(1).upper()
    nea_match = _NEA_LABEL.search(run_id)
    if nea_match:
        return nea_match.group(1).upper()
    readable = re.sub(r"[^A-Za-z0-9]+", "-", run_id).strip("-").upper()
    return readable[:16] or "RUN"


def _resolve(value: str | Path, base: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (base / path).resolve()


def _display(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def pdf_identity(path: Path) -> dict[str, Any]:
    import pymupdf

    document = pymupdf.open(path)
    try:
        sizes = [[float(page.rect.width), float(page.rect.height)] for page in document]
        rotations = [int(page.rotation) for page in document]
        return {
            "sha256": sha256_file(path),
            "pages": len(document),
            "page_sizes": sizes,
            "rotations": rotations,
        }
    finally:
        document.close()


def inspect_sidecar(path: Path, root: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    result: dict[str, Any] = {
        "path": _display(path, root),
        "sha256": sha256_file(path),
        "format": suffix.lstrip("."),
        "readable": False,
        "outer_type": None,
    }
    try:
        if suffix == ".json":
            value = read_json(path)
            result["outer_type"] = (
                "object"
                if isinstance(value, dict)
                else "array"
                if isinstance(value, list)
                else type(value).__name__
            )
        elif suffix == ".jsonl":
            rows = [
                json.loads(line)
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            result["outer_type"] = "jsonl"
            result["rows"] = len(rows)
        elif suffix == ".csv":
            with path.open(encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.reader(handle))
            result["outer_type"] = "csv"
            result["rows"] = max(0, len(rows) - 1)
        else:
            path.read_bytes()
            result["outer_type"] = "bytes"
        result["readable"] = True
    except (
        OSError,
        UnicodeError,
        ValueError,
        json.JSONDecodeError,
        csv.Error,
    ) as error:
        result["error"] = f"{type(error).__name__}: {error}"
    return result


def validate_manifest(payload: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(payload, dict):
        return ["manifest must be a JSON object"]
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version must be 1")
    for key in ("run_id", "arm_id"):
        if not isinstance(payload.get(key), str) or not payload[key]:
            errors.append(f"{key} must be a non-empty string")
    documents = payload.get("documents")
    if not isinstance(documents, list) or not documents:
        return errors + ["documents must be a non-empty array"]
    seen: set[str] = set()
    for index, document in enumerate(documents):
        if not isinstance(document, dict):
            errors.append(f"documents[{index}] must be an object")
            continue
        for key in REQUIRED_DOCUMENT_FIELDS:
            if not isinstance(document.get(key), str) or not document[key]:
                errors.append(f"documents[{index}].{key} must be a non-empty string")
        sample_id = str(document.get("sample_id", ""))
        if sample_id in seen:
            errors.append(f"duplicate sample_id: {sample_id}")
        seen.add(sample_id)
        if "sidecars" in document and not isinstance(document["sidecars"], dict):
            errors.append(f"documents[{index}].sidecars must be an object")
    return errors


def enrich_manifest(
    payload: dict[str, Any], manifest_base: Path, root: Path | None = None
) -> dict[str, Any]:
    errors = validate_manifest(payload)
    if errors:
        raise ValueError("; ".join(errors))
    root = (root or repo_root(manifest_base)).resolve()
    enriched: list[dict[str, Any]] = []
    for source in payload["documents"]:
        document = dict(source)
        source_path = _resolve(str(source["source_pdf"]), manifest_base)
        target_path = _resolve(str(source["target_pdf"]), manifest_base)
        if not source_path.is_file() or not target_path.is_file():
            missing = [
                str(path) for path in (source_path, target_path) if not path.is_file()
            ]
            raise ValueError(f"{source['sample_id']}: missing PDF(s): {missing}")
        source_id = pdf_identity(source_path)
        target_id = pdf_identity(target_path)
        document.update(
            {
                "arm_id": str(source.get("arm_id", payload["arm_id"])),
                "source_pdf": _display(source_path, root),
                "source_sha256": source_id["sha256"],
                "source_pages": source_id["pages"],
                "source_page_sizes": source_id["page_sizes"],
                "source_rotations": source_id["rotations"],
                "target_pdf": _display(target_path, root),
                "target_sha256": target_id["sha256"],
                "target_pages": target_id["pages"],
                "target_page_sizes": target_id["page_sizes"],
                "target_rotations": target_id["rotations"],
            }
        )
        for optional in ("decisions", "tracking"):
            if not source.get(optional):
                continue
            path = _resolve(str(source[optional]), manifest_base)
            document[f"{optional}_path" if optional == "decisions" else optional] = (
                _display(path, root)
            )
            if optional == "decisions":
                document["decisions_sha256"] = (
                    sha256_file(path) if path.is_file() else None
                )
        sidecars: dict[str, Any] = {}
        for logical, raw in sorted(source.get("sidecars", {}).items()):
            value = raw.get("path") if isinstance(raw, dict) else raw
            if not isinstance(value, str):
                sidecars[str(logical)] = {
                    "path": None,
                    "readable": False,
                    "error": "sidecar path is not a string",
                }
                continue
            path = _resolve(value, manifest_base)
            sidecars[str(logical)] = (
                inspect_sidecar(path, root)
                if path.is_file()
                else {
                    "path": _display(path, root),
                    "readable": False,
                    "outer_type": None,
                    "error": "MISSING",
                }
            )
        document["sidecars"] = sidecars
        enriched.append(document)
    return {
        **payload,
        "schema_version": SCHEMA_VERSION,
        "documents": enriched,
    }


def load_and_enrich(path: Path, root: Path | None = None) -> dict[str, Any]:
    payload = read_json(path)
    if not isinstance(payload, dict):
        raise ValueError("manifest must contain an object")
    return enrich_manifest(payload, path.resolve().parent, root=root)


def protected_snapshot(root: Path, roots: Iterable[str]) -> dict[str, Any]:
    groups: dict[str, Any] = {}
    for relative in roots:
        base = (root / relative).resolve()
        entries: list[dict[str, Any]] = []
        if base.is_file():
            entries.append(
                {
                    "path": _display(base, root),
                    "size": base.stat().st_size,
                    "sha256": sha256_file(base),
                }
            )
        elif base.is_dir():
            for path in sorted(value for value in base.rglob("*") if value.is_file()):
                entries.append(
                    {
                        "path": _display(path, root),
                        "size": path.stat().st_size,
                        "sha256": sha256_file(path),
                    }
                )
        groups[relative] = {
            "exists": base.exists(),
            "files": len(entries),
            "bytes": sum(int(item["size"]) for item in entries),
            "inventory_sha256": canonical_sha256(entries),
        }
    return {"schema_version": 1, "roots": groups}


__all__ = [
    "SCHEMA_VERSION",
    "canonical_sha256",
    "enrich_manifest",
    "inspect_sidecar",
    "load_and_enrich",
    "pdf_identity",
    "protected_snapshot",
    "repo_root",
    "run_label",
    "sha256_file",
    "validate_manifest",
]

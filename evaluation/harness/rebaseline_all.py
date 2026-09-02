"""Rebaseline all T5, NEA, and NUCLEAR documents with GPT-4o-mini."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import shutil
import sys
from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluation.harness import read_json
from evaluation.harness import read_jsonl
from evaluation.harness import write_json
from evaluation.harness.manifest import protected_snapshot
from evaluation.harness.manifest import repo_root
from evaluation.harness.manifest import sha256_file

MODEL = "gpt-4o-mini"
JUDGE_MODEL = "gpt-5.6-luna"
REASONING_EFFORT = "medium"
T5_SOURCE_MANIFEST = Path("evaluation/e01/frozen/source/documents.json")
BATCH_ORDER = ("T5", "NEA", "NUCLEAR")
PROFILE_BY_BATCH = {
    "T5": "project_t5",
    "NEA": "project_nea",
    "NUCLEAR": "project_nuclear",
}
RUN_ID_BY_BATCH = {
    "T5": "project_T5",
    "NEA": "project_NEA",
    "NUCLEAR": "project_nuclear",
}
PUBLIC_METRICS: dict[str, tuple[str, bool]] = {
    "conservation.page_count": ("document", True),
    "conservation.page_dimensions": ("page", True),
    "text_layer.searchable": ("page", True),
    "text_layer.selectable": ("page", True),
    "layout.reference_free_overlap": ("target_page", False),
    "layout.reference_free_alignment": ("target_page", False),
    "layout.fixed_image_iou": ("fixed_element", True),
    "conservation.fixed_asset_presence": ("fixed_element", True),
    "layout.fixed_asset_position": ("fixed_element", True),
    "defects.final_deterministic_census": ("target_page_diagnostic", False),
}
MQM_METRICS: dict[str, bool] = {
    "adequacy": True,
    "fluency": True,
    "coherence": True,
    "penalty": False,
    "omission": False,
    "duplication": False,
    "boundary_break": False,
}
PROTECTED_PATHS = (
    "babeldoc",
    "examples/ci/output_T5",
    "examples/ci/output_NEA",
    "examples/ci/output_nuclear",
    "examples/ci/output_baseline",
    "examples/ci/output_gpt4o_terms_once_v1",
    "examples/ci/output_NEA_baseline",
    "examples/ci/output_nuclear_baseline",
)


class RebaselineError(RuntimeError):
    """The batch contract cannot be satisfied."""


def _resolve(value: str | Path, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _direction(value: Any) -> str:
    normalized = str(value or "").upper().replace("->", "_TO_").replace("-", "_TO_")
    if normalized in {"EN_TO_ZH", "ZH_TO_EN"}:
        return normalized
    return "UNSPECIFIED"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else ["status"]
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _translation_dirs(run_root: Path, baseline_out: Path, batch: str) -> tuple[Path, Path]:
    return run_root / "translations" / batch, baseline_out / batch


def _manifest_rows(run_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for batch in BATCH_ORDER:
        path = run_root / "translations" / batch / "run_manifest.json"
        payload = read_json(path)
        samples = payload.get("samples", [])
        for sample in samples:
            rows.append(
                {
                    "document_id": sample.get("sample_id"),
                    "batch": batch,
                    "direction": _direction(sample.get("direction")),
                    "source_sha256": sample.get("source_sha256"),
                    "glossary_sha256": sample.get("glossary_sha256"),
                    "model": sample.get("model"),
                    "argv_redacted": sample.get("argv_redacted"),
                    "started": sample.get("started"),
                    "process_start_count": sample.get("process_start_count"),
                    "exit_code": sample.get("exit_code"),
                    "terminal_status": sample.get("terminal_status"),
                    "target_pdf": sample.get("output_pdf"),
                    "target_pdf_sha256": sample.get("output_pdf_sha256"),
                    "target_pages": sample.get("page_count"),
                    "working_sidecars": sample.get(
                        "working_sidecars", sample.get("tracking_sidecars", [])
                    ),
                    "translation_manifest": path.as_posix(),
                }
            )
    return rows


def _project_model_provenance(project_manifest: Path) -> dict[str, str]:
    payload = read_json(project_manifest)
    result: dict[str, str] = {}

    def candidates(value: Any) -> list[str]:
        found: list[str] = []
        if isinstance(value, dict):
            for key, child in value.items():
                normalized = str(key).lower().replace("-", "_")
                if normalized in {
                    "model",
                    "model_name",
                    "openai_model",
                    "translation_model",
                } and isinstance(child, str) and child.strip():
                    found.append(child.strip())
                elif isinstance(child, (dict, list)):
                    found.extend(candidates(child))
        elif isinstance(value, list):
            for child in value:
                if isinstance(child, (dict, list)):
                    found.extend(candidates(child))
        return found

    root = repo_root(project_manifest)
    for document in payload.get("documents", []):
        document_id = str(document["sample_id"])
        models: list[str] = []
        for sidecar in (document.get("sidecars") or {}).values():
            path_value = sidecar.get("path") if isinstance(sidecar, dict) else sidecar
            if not path_value:
                continue
            path = _resolve(str(path_value), root)
            if not path.is_file() or path.suffix.lower() != ".json":
                continue
            try:
                models.extend(candidates(read_json(path)))
            except (OSError, ValueError, json.JSONDecodeError):
                continue
        explicit = next((value for value in models if value.startswith("gpt-")), None)
        result[document_id] = explicit or "gpt-4o-mini (user-provided provenance)"
    return result


def _sync_batch_manifest(run_root: Path) -> dict[str, Any]:
    path = run_root / "batch_manifest.json"
    prior = read_json(path) if path.is_file() else {}
    rows = _manifest_rows(run_root)
    payload = {
        **prior,
        "schema_version": 1,
        "experiment": "rebaseline_gpt4omini_v1",
        "model": MODEL,
        "documents": rows,
        "document_count": len(rows),
        "status_counts": dict(
            sorted(Counter(str(value.get("terminal_status")) for value in rows).items())
        ),
    }
    write_json(path, payload)
    return payload


def _require_model(value: str) -> None:
    if value != MODEL:
        raise RebaselineError(f"translation model must be explicitly {MODEL}")


def _preflight(args: argparse.Namespace) -> int:
    root = repo_root()
    _require_model(args.model)
    run_root = _resolve(args.run_root, root)
    baseline_out = _resolve(args.baseline_out, root)
    projects = {
        "T5": _resolve(args.project_t5, root),
        "NEA": _resolve(args.project_nea, root),
        "NUCLEAR": _resolve(args.project_nuclear, root),
    }
    for batch, path in projects.items():
        if not path.is_dir():
            raise RebaselineError(f"{batch} project input is missing: {path}")
    if importlib.util.find_spec("babeldoc.main") is None:
        raise RebaselineError("babeldoc.main:cli cannot be loaded")

    prior_manifest = run_root / "batch_manifest.json"
    if baseline_out.exists() and not prior_manifest.is_file():
        raise RebaselineError(
            f"baseline output root exists without this batch manifest: {baseline_out}"
        )
    run_root.mkdir(parents=True, exist_ok=True)
    protected_path = run_root / "protected_inputs_before.json"
    protected = protected_snapshot(root, PROTECTED_PATHS)
    if protected_path.is_file() and read_json(protected_path) != protected:
        raise RebaselineError("protected project/old-baseline inputs changed since preflight")
    write_json(protected_path, protected)

    from evaluation.e01.run_translation import main as run_t5
    from evaluation.harness.run_single_baseline import main as run_single

    t5_run, t5_out = _translation_dirs(run_root, baseline_out, "T5")
    code = run_t5(
        [
            "preflight",
            "--model",
            MODEL,
            "--manifest",
            str(root / T5_SOURCE_MANIFEST),
            "--out-root",
            str(t5_out),
            "--run-dir",
            str(t5_run),
        ]
    )
    if code:
        raise RebaselineError("T5 translation preflight failed")
    for batch in ("NEA", "NUCLEAR"):
        run_dir, out_dir = _translation_dirs(run_root, baseline_out, batch)
        code = run_single(
            [
                "preflight",
                "--profile",
                PROFILE_BY_BATCH[batch],
                "--model",
                MODEL,
                "--project-input",
                str(projects[batch]),
                "--out",
                str(out_dir),
                "--run-dir",
                str(run_dir),
            ]
        )
        if code:
            raise RebaselineError(f"{batch} translation preflight failed")

    batch_manifest = _sync_batch_manifest(run_root)
    if len(batch_manifest["documents"]) != 14:
        raise RebaselineError(
            f"batch manifest has {len(batch_manifest['documents'])} documents, expected 14"
        )
    batch_manifest.update(
        {
            "status": "PREFLIGHT_PASSED",
            "project_inputs": {
                key: _relative(value, root) for key, value in projects.items()
            },
            "baseline_out": _relative(baseline_out, root),
            "run_root": _relative(run_root, root),
            "protected_snapshot": _relative(protected_path, root),
        }
    )
    write_json(run_root / "batch_manifest.json", batch_manifest)
    print("rebaseline preflight PASS: 14 documents, model=gpt-4o-mini")
    return 0


def _shared_stop(manifest: dict[str, Any]) -> str | None:
    if manifest.get("external_stop"):
        return str(manifest["external_stop"].get("reason"))
    return next(
        (
            str(value["external_failure_reason"])
            for value in manifest.get("samples", [])
            if value.get("external_failure_reason")
        ),
        None,
    )


def _translate(args: argparse.Namespace) -> int:
    root = repo_root()
    run_root = _resolve(args.run_root, root)
    batch_manifest = read_json(run_root / "batch_manifest.json")
    _require_model(str(batch_manifest.get("model")))
    baseline_out = _resolve(batch_manifest["baseline_out"], root)
    from evaluation.e01.run_translation import main as run_t5
    from evaluation.harness.run_single_baseline import main as run_single

    t5_run, t5_out = _translation_dirs(run_root, baseline_out, "T5")
    run_t5(
        [
            "run",
            "--model",
            MODEL,
            "--manifest",
            str(root / T5_SOURCE_MANIFEST),
            "--out-root",
            str(t5_out),
            "--run-dir",
            str(t5_run),
        ]
    )
    shared = _shared_stop(read_json(t5_run / "run_manifest.json"))
    if shared is None:
        for batch in ("NEA", "NUCLEAR"):
            run_dir, _out_dir = _translation_dirs(run_root, baseline_out, batch)
            run_single(["run", "--run-dir", str(run_dir), "--model", MODEL])
            shared = _shared_stop(read_json(run_dir / "run_manifest.json"))
            if shared is not None:
                break
    payload = _sync_batch_manifest(run_root)
    payload["status"] = "BLOCKED_SHARED_EXTERNAL" if shared else "TRANSLATION_FINISHED"
    payload["shared_external_stop"] = shared
    write_json(run_root / "batch_manifest.json", payload)
    failures = [
        value
        for value in payload["documents"]
        if value.get("terminal_status") != "SUCCESS"
    ]
    print(
        f"rebaseline translate finished: success={14 - len(failures)}, "
        f"non_success={len(failures)}, shared_stop={shared}"
    )
    return 1 if failures else 0


def _discover(batch: str, project_input: Path, root: Path) -> dict[str, Any]:
    run_id = RUN_ID_BY_BATCH[batch]
    if batch == "T5":
        from evaluation.profiles.project_t5 import discover

        return discover(project_input, root, run_id)
    if batch == "NEA":
        from evaluation.profiles.project_nea import discover

        return discover(project_input, root, run_id)
    from evaluation.profiles.project_nuclear import discover

    return discover(project_input, root, run_id)


def _prepared_contract_matches(
    project_dir: Path,
    manifest: dict[str, Any],
    translation_manifest: Path,
    root: Path,
) -> bool:
    required = (
        project_dir / "prepare_summary.json",
        project_dir / "common/item_results.jsonl",
        project_dir / "agent_proxy/metric_rows.json",
        project_dir / "baseline_reference/prepare_summary.json",
        project_dir / "baseline_reference/common/item_results.jsonl",
        project_dir / "baseline_reference/agent_proxy/metric_rows.json",
        project_dir / "baseline_reference/baseline_identity.json",
    )
    if not all(path.is_file() for path in required):
        return False
    current_manifest_path = project_dir / "input_manifest.json"
    if not current_manifest_path.is_file() or read_json(current_manifest_path) != manifest:
        return False
    project_summary = read_json(project_dir / "prepare_summary.json")
    baseline_summary = read_json(
        project_dir / "baseline_reference/prepare_summary.json"
    )
    if project_summary.get("exclude_vlm") is not True:
        return False
    if baseline_summary.get("exclude_vlm") is not True:
        return False
    identity = read_json(project_dir / "baseline_reference/baseline_identity.json")
    expected_manifest = _relative(translation_manifest, root)
    if identity.get("baseline_manifest") != expected_manifest:
        return False
    runtime = read_json(translation_manifest)
    expected = {
        str(value.get("sample_id")): str(value.get("output_pdf_sha256"))
        for value in runtime.get("samples", [])
    }
    actual = {
        str(value.get("document_id")): str(value.get("baseline_target_sha256"))
        for value in identity.get("documents", [])
    }
    return bool(expected) and actual == expected


def _evaluate_batch(
    batch: str,
    run_root: Path,
    root: Path,
    model_selection: Path,
    term_model: str,
    reasoning_effort: str,
) -> dict[str, Any]:
    from evaluation.harness.baseline_reference import prepare as prepare_baseline
    from evaluation.harness.baseline_seam_mqm import prepare as prepare_baseline_mqm
    from evaluation.harness.baseline_seam_mqm import run as run_baseline_mqm
    from evaluation.harness.deterministic import prepare as prepare_project
    from evaluation.harness.final import finalize as finalize_run
    from evaluation.harness.mqm import run as run_project_mqm
    from evaluation.harness.run_single_baseline import _load_api_key
    from evaluation.harness.term_audit import prepare as prepare_terms
    from evaluation.harness.term_audit import review as review_terms
    from evaluation.harness.term_audit_report import finalize as finalize_terms
    from evaluation.profiles.single_publication import write_m0_records

    batch_manifest = read_json(run_root / "batch_manifest.json")
    project_input = _resolve(batch_manifest["project_inputs"][batch], root)
    translation_manifest = run_root / "translations" / batch / "run_manifest.json"
    project_dir = run_root / batch / "project"
    project_dir.mkdir(parents=True, exist_ok=True)
    manifest = _discover(batch, project_input, root)
    reuse_prepared = _prepared_contract_matches(
        project_dir, manifest, translation_manifest, root
    )
    write_m0_records(manifest, project_dir.parent, root)
    write_json(project_dir / "input_manifest.json", manifest)
    if reuse_prepared:
        prepare_summary = {
            **read_json(project_dir / "prepare_summary.json"),
            "resume_status": "REUSED_EXACT_CONTRACT",
        }
        baseline_summary = {
            **read_json(project_dir / "baseline_reference/prepare_summary.json"),
            "resume_status": "REUSED_EXACT_CONTRACT",
        }
    else:
        prepare_summary = prepare_project(manifest, project_dir, exclude_vlm=True)
        baseline_summary = prepare_baseline(
            project_dir, translation_manifest, exclude_vlm=True
        )
    _load_api_key(root)
    project_mqm = run_project_mqm(
        project_dir,
        None,
        model_selection_path=model_selection,
        rerun_incomplete=True,
        prompt_version="v2",
    )
    baseline_prepare = prepare_baseline_mqm(
        project_dir,
        translation_manifest,
        reuse_root=root / "evaluation/runs",
    )
    baseline_mqm = run_baseline_mqm(
        project_dir,
        None,
        model_selection_path=model_selection,
        rerun_incomplete=True,
        prompt_version="v2",
    )
    preliminary_final = None
    if batch == "T5":
        preliminary_final = finalize_run(project_dir)
    term_prepare = prepare_terms(
        project_dir, translation_manifest, exclude_vlm=True
    )
    term_review = review_terms(
        project_dir,
        term_model,
        reasoning_effort,
        rerun_incomplete=True,
    )
    term_final = finalize_terms(project_dir)
    final = preliminary_final if preliminary_final is not None else finalize_run(project_dir)
    provenance = _project_model_provenance(project_dir / "input_manifest.json")
    return {
        "status": "PASS",
        "batch": batch,
        "project_dir": _relative(project_dir, root),
        "prepare": prepare_summary,
        "baseline_prepare": baseline_summary,
        "project_mqm": project_mqm,
        "baseline_mqm_prepare": baseline_prepare,
        "baseline_mqm": baseline_mqm,
        "term_prepare": term_prepare,
        "term_review": term_review,
        "term_final": term_final,
        "final": final,
        "project_model_provenance": provenance,
    }


def _evaluate(args: argparse.Namespace) -> int:
    if not args.exclude_vlm:
        raise RebaselineError("this batch requires --exclude-vlm")
    root = repo_root()
    run_root = _resolve(args.run_root, root)
    model_selection = _resolve(args.mqm_model_selection, root)
    selection = read_json(model_selection)
    if selection.get("selected_model") != JUDGE_MODEL:
        raise RebaselineError(f"MQM selection must resolve to {JUDGE_MODEL}")
    if args.term_review_model != JUDGE_MODEL or args.reasoning_effort != REASONING_EFFORT:
        raise RebaselineError(
            f"term review must use {JUDGE_MODEL} with {REASONING_EFFORT} reasoning"
        )
    batch_manifest = read_json(run_root / "batch_manifest.json")
    non_success = [
        value
        for value in batch_manifest.get("documents", [])
        if value.get("terminal_status") != "SUCCESS"
    ]
    if non_success:
        raise RebaselineError(
            f"cannot evaluate before all 14 translations succeed: {len(non_success)} non-success"
        )
    results: dict[str, Any] = {}
    failures = 0
    for batch in BATCH_ORDER:
        print(f"{batch}: evaluation started")
        try:
            results[batch] = _evaluate_batch(
                batch,
                run_root,
                root,
                model_selection,
                args.term_review_model,
                args.reasoning_effort,
            )
            print(f"{batch}: evaluation PASS")
        except Exception as error:  # keep independent batches moving
            failures += 1
            results[batch] = {
                "status": "FAILED",
                "error": f"{type(error).__name__}: {error}",
            }
            print(f"{batch}: evaluation FAILED: {error}", file=sys.stderr)
    payload = {
        "schema_version": 1,
        "status": "PASS" if not failures else "FAILED",
        "exclude_vlm": True,
        "mqm_model_selection": _relative(model_selection, root),
        "mqm_model": JUDGE_MODEL,
        "term_review_model": args.term_review_model,
        "reasoning_effort": args.reasoning_effort,
        "batches": results,
    }
    write_json(run_root / "evaluation_summary.json", payload)
    batch_manifest["evaluation"] = payload
    batch_manifest["project_model_provenance"] = {
        document: model
        for value in results.values()
        for document, model in value.get("project_model_provenance", {}).items()
    }
    write_json(run_root / "batch_manifest.json", batch_manifest)
    return 1 if failures else 0


def _ledger(arm_dir: Path, *, project: bool) -> list[dict[str, Any]]:
    primary = arm_dir / ("final/metric_ledger.jsonl" if project else "metric_ledger.jsonl")
    if primary.is_file():
        return read_jsonl(primary)
    common = arm_dir / "common/item_results.jsonl"
    rows = read_jsonl(common) if common.is_file() else []
    proxy = arm_dir / "agent_proxy/metric_rows.json"
    if proxy.is_file():
        rows.extend(read_json(proxy).get("atomic_results", []))
    return rows


def _paired_item(
    document_id: str,
    direction: str,
    metric_id: str,
    unit: str,
    item_id: str,
    project_value: float,
    baseline_value: float,
    higher: bool,
) -> dict[str, Any]:
    return {
        "document_id": document_id,
        "direction": direction,
        "metric_id": metric_id,
        "unit": unit,
        "item_id": item_id,
        "project_value": project_value,
        "baseline_value": baseline_value,
        "higher_is_better": higher,
    }


def _term_paired(project_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    from evaluation.harness.term_audit import normalize_observed

    audit = project_dir / "term_audit"
    manifest = read_json(project_dir / "input_manifest.json")
    direction_by_document = {
        str(value["sample_id"]): _direction(value.get("direction"))
        for value in manifest["documents"]
    }
    universe = read_json(audit / "source_term_universe.json")
    terms = {str(value["term_id"]): value for value in universe["terms"]}
    occurrences = read_jsonl(audit / "source_occurrences.jsonl")
    alignments = {
        arm: {
            str(value["occurrence_id"]): value
            for value in read_jsonl(audit / f"occurrence_alignment_{arm}.jsonl")
        }
        for arm in ("T5", "baseline")
    }
    paired: list[dict[str, Any]] = []
    details: list[dict[str, Any]] = []
    for occurrence in occurrences:
        occurrence_id = str(occurrence["occurrence_id"])
        document_id = str(occurrence["document_id"])
        direction = direction_by_document[document_id]
        prescribed = str(terms[str(occurrence["term_id"])]["prescribed_target"])
        prescribed_norm = normalize_observed(prescribed, direction)
        values: dict[str, dict[str, Any]] = {}
        for arm in ("T5", "baseline"):
            alignment = alignments[arm][occurrence_id]
            observed = alignment.get("observed_target_span")
            status = str(alignment.get("status"))
            diagnosis = str(alignment.get("decision_diagnosis"))
            values[arm] = {
                "status": status,
                "observed": observed,
                "strict": int(
                    status == "ALIGNED"
                    and normalize_observed(observed, direction) == prescribed_norm
                ),
                "semantic": int(
                    status == "ALIGNED"
                    and diagnosis in {"STRICT_COMPLIANT", "SEMANTIC_VARIANT"}
                ),
                "diagnosis": diagnosis,
            }
        details.append(
            {
                "document_id": document_id,
                "direction": direction,
                "term_id": occurrence["term_id"],
                "occurrence_id": occurrence_id,
                "source_page": occurrence["source_page"],
                "source_term": terms[str(occurrence["term_id"])]["source_term"],
                "prescribed_target": prescribed,
                "project_status": values["T5"]["status"],
                "project_observed": values["T5"]["observed"],
                "project_strict": values["T5"]["strict"],
                "project_semantic": values["T5"]["semantic"],
                "project_diagnosis": values["T5"]["diagnosis"],
                "baseline_status": values["baseline"]["status"],
                "baseline_observed": values["baseline"]["observed"],
                "baseline_strict": values["baseline"]["strict"],
                "baseline_semantic": values["baseline"]["semantic"],
                "baseline_diagnosis": values["baseline"]["diagnosis"],
            }
        )
        if values["T5"]["status"] == values["baseline"]["status"] == "ALIGNED":
            for name in ("strict", "semantic"):
                paired.append(
                    _paired_item(
                        document_id,
                        direction,
                        f"term.{name}_compliance",
                        "source_occurrence",
                        occurrence_id,
                        float(values["T5"][name]),
                        float(values["baseline"][name]),
                        True,
                    )
                )
    return paired, details


def _collect_paired(run_root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    paired: list[dict[str, Any]] = []
    term_details: list[dict[str, Any]] = []
    for batch in BATCH_ORDER:
        project_dir = run_root / batch / "project"
        manifest = read_json(project_dir / "input_manifest.json")
        directions = {
            str(value["sample_id"]): _direction(value.get("direction"))
            for value in manifest["documents"]
        }
        project_rows = _ledger(project_dir, project=True)
        baseline_dir = project_dir / "baseline_reference"
        baseline_rows = _ledger(baseline_dir, project=False)
        indexes: dict[str, dict[tuple[str, str, str], dict[str, Any]]] = {}
        for arm, rows in (("project", project_rows), ("baseline", baseline_rows)):
            indexes[arm] = {
                (
                    str(value["document_id"]),
                    str(value["metric_id"]),
                    str(value["item_id"]),
                ): value
                for value in rows
                if value.get("status") == "SCORED" and value.get("value") is not None
            }
        for key in sorted(set(indexes["project"]) & set(indexes["baseline"])):
            document_id, metric_id, item_id = key
            if metric_id not in PUBLIC_METRICS:
                continue
            unit, higher = PUBLIC_METRICS[metric_id]
            paired.append(
                _paired_item(
                    document_id,
                    directions[document_id],
                    metric_id,
                    unit,
                    item_id,
                    float(indexes["project"][key]["value"]),
                    float(indexes["baseline"][key]["value"]),
                    higher,
                )
            )
        mqm_path = project_dir / "baseline_same_seams/paired_items.csv"
        if mqm_path.is_file():
            for row in _read_csv(mqm_path):
                document_id = str(row["document_id"])
                project_prefix = next(
                    prefix
                    for prefix in ("t5", "nea", "nuclear", "project")
                    if f"{prefix}_adequacy" in row
                )
                for name, higher in MQM_METRICS.items():
                    paired.append(
                        _paired_item(
                            document_id,
                            directions[document_id],
                            f"mqm.same_seam.{name}",
                            "project_chain",
                            str(row["chain_id"]),
                            float(row[f"{project_prefix}_{name}"]),
                            float(row[f"baseline_{name}"]),
                            higher,
                        )
                    )
        term_rows, details = _term_paired(project_dir)
        paired.extend(term_rows)
        term_details.extend(details)
        ltcr_path = project_dir / "term_audit/ltcr_pairs_detailed.csv"
        if ltcr_path.is_file():
            for row in _read_csv(ltcr_path):
                if str(row.get("paired_scorable", "")).lower() != "true":
                    continue
                paired.append(
                    _paired_item(
                        str(row["document_id"]),
                        _direction(row["direction"]),
                        "ltcr.cross_page",
                        "cross_page_occurrence_pair",
                        str(row["pair_id"]),
                        float(row["T5_consistent"]),
                        float(row["baseline_consistent"]),
                        True,
                    )
                )
    return paired, term_details


def _aggregate_paired(
    rows: list[dict[str, Any]], group_keys: tuple[str, ...]
) -> list[dict[str, Any]]:
    grouped: dict[tuple[str, ...], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[tuple(str(row[key]) for key in group_keys) + (str(row["metric_id"]),)].append(row)
    result: list[dict[str, Any]] = []
    for key, values in sorted(grouped.items()):
        project_sum = sum(float(value["project_value"]) for value in values)
        baseline_sum = sum(float(value["baseline_value"]) for value in values)
        denominator = len(values)
        higher = bool(values[0]["higher_is_better"])
        wins = sum(
            (value["project_value"] > value["baseline_value"])
            if higher
            else (value["project_value"] < value["baseline_value"])
            for value in values
        )
        ties = sum(value["project_value"] == value["baseline_value"] for value in values)
        row: dict[str, Any] = {
            **{name: key[index] for index, name in enumerate(group_keys)},
            "metric_id": key[-1],
            "unit": values[0]["unit"],
            "status": "SCORED",
            "project_numerator": project_sum,
            "project_denominator": denominator,
            "project_score": project_sum / denominator,
            "baseline_numerator": baseline_sum,
            "baseline_denominator": denominator,
            "baseline_score": baseline_sum / denominator,
            "paired_units": denominator,
            "delta_project_minus_baseline": (project_sum - baseline_sum) / denominator,
            "win": wins,
            "tie": ties,
            "loss": denominator - wins - ties,
            "coverage": 1.0,
        }
        result.append(row)
    return result


def _failure_rows(run_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for batch in BATCH_ORDER:
        project_dir = run_root / batch / "project"
        for arm, arm_dir, project in (
            ("project", project_dir, True),
            ("baseline", project_dir / "baseline_reference", False),
        ):
            for value in _ledger(arm_dir, project=project):
                if value.get("status") == "SCORED":
                    continue
                rows.append(
                    {
                        "batch": batch,
                        "arm": arm,
                        "document_id": value.get("document_id"),
                        "metric_id": value.get("metric_id"),
                        "item_id": value.get("item_id"),
                        "status": value.get("status"),
                        "reason": value.get("reason"),
                    }
                )
    return rows


def _copy_report_artifacts(run_root: Path, batch: str) -> None:
    project_dir = run_root / batch / "project"
    baseline_dir = run_root / batch / "baseline"
    comparison_dir = run_root / batch / "comparison"
    baseline_dir.mkdir(parents=True, exist_ok=True)
    comparison_dir.mkdir(parents=True, exist_ok=True)
    for source in (project_dir / "baseline_reference").rglob("*"):
        if not source.is_file() or source.suffix.lower() not in {".md", ".csv", ".jsonl", ".json"}:
            continue
        relative = source.relative_to(project_dir / "baseline_reference")
        if "packets" in relative.parts or "raw" in relative.parts:
            continue
        target = baseline_dir / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    for folder in (project_dir / "comparison", project_dir / "baseline_same_seams", project_dir / "term_audit"):
        if not folder.is_dir():
            continue
        prefix = folder.name
        for source in folder.rglob("*"):
            if not source.is_file() or source.suffix.lower() not in {".md", ".csv", ".jsonl", ".json"}:
                continue
            target = comparison_dir / prefix / source.relative_to(folder)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
    final_report = project_dir / "final/evaluation_report.md"
    if final_report.is_file():
        shutil.copy2(final_report, project_dir / "evaluation_report.md")


def _old_baseline_rows(root: Path) -> list[dict[str, Any]]:
    locations = {
        "T5": root / "evaluation/runs/project_T5/baseline_reference",
        "NEA": root / "evaluation/runs/project_NEA/project/baseline_reference",
        "NUCLEAR": root / "evaluation/runs/project_nuclear/project/baseline_reference",
    }
    rows: list[dict[str, Any]] = []
    for batch, location in locations.items():
        for value in _ledger(location, project=False):
            if value.get("status") == "SCORED" and value.get("value") is not None:
                rows.append({"batch": batch, **value})
    return rows


def _old_new_delta(root: Path, run_root: Path) -> list[dict[str, Any]]:
    old = _old_baseline_rows(root)
    new: list[dict[str, Any]] = []
    for batch in BATCH_ORDER:
        for value in _ledger(
            run_root / batch / "project/baseline_reference", project=False
        ):
            if value.get("status") == "SCORED" and value.get("value") is not None:
                new.append({"batch": batch, **value})
    old_group: dict[str, list[float]] = defaultdict(list)
    new_group: dict[str, list[float]] = defaultdict(list)
    for value in old:
        if value["metric_id"] in PUBLIC_METRICS:
            old_group[str(value["metric_id"])].append(float(value["value"]))
    for value in new:
        if value["metric_id"] in PUBLIC_METRICS:
            new_group[str(value["metric_id"])].append(float(value["value"]))
    rows: list[dict[str, Any]] = []
    for metric_id in sorted(set(old_group) | set(new_group)):
        left, right = old_group.get(metric_id, []), new_group.get(metric_id, [])
        old_score = sum(left) / len(left) if left else None
        new_score = sum(right) / len(right) if right else None
        rows.append(
            {
                "metric_id": metric_id,
                "old_gpt4o_units": len(left),
                "old_gpt4o_score": old_score,
                "new_gpt4omini_units": len(right),
                "new_gpt4omini_score": new_score,
                "new_minus_old": new_score - old_score
                if new_score is not None and old_score is not None
                else None,
            }
        )
    return rows


def _report(args: argparse.Namespace) -> int:
    if not args.exclude_vlm:
        raise RebaselineError("this report requires --exclude-vlm")
    root = repo_root()
    run_root = _resolve(args.run_root, root)
    evaluation = read_json(run_root / "evaluation_summary.json")
    if evaluation.get("status") != "PASS":
        raise RebaselineError("evaluation_summary is not PASS")
    for batch in BATCH_ORDER:
        _copy_report_artifacts(run_root, batch)
    paired, term_details = _collect_paired(run_root)
    comparison = run_root / "comparison"
    document_rows = _aggregate_paired(paired, ("document_id", "direction"))
    direction_rows = _aggregate_paired(paired, ("direction",))
    overall_rows = _aggregate_paired(paired, ())
    failures = _failure_rows(run_root)
    old_new = _old_new_delta(root, run_root)
    _write_csv(comparison / "metrics_by_document.csv", document_rows)
    _write_csv(comparison / "metrics_by_direction.csv", direction_rows)
    _write_csv(comparison / "metrics_overall.csv", overall_rows)
    _write_csv(comparison / "failures_and_na.csv", failures)
    _write_csv(comparison / "term_occurrences_all.csv", term_details)
    _write_csv(comparison / "old_gpt4o_vs_new_gpt4omini.csv", old_new)

    lines = [
        "# ALL project vs GPT-4o-mini baseline",
        "",
        "This report covers all 14 documents. Translation model is controlled at GPT-4o-mini on the baseline arm; MQM and terminology semantic alignment use GPT-5.6-luna with medium reasoning on both arms.",
        "",
        "VLM and image-dependent proxy handlers are excluded by plan and recorded as `N_A_EXCLUDED_BY_PLAN`; they do not enter deltas, wins, losses, or overall scores.",
        "",
        "The project arm still differs structurally through ArticleIR, cross-page joint translation, repair, and HITL. This run removes only the translation-model mismatch.",
        "",
        "## Overall micro-aggregated paired metrics",
        "",
        "| metric | unit | project | baseline | paired | delta | W/T/L |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in overall_rows:
        lines.append(
            f"| {row['metric_id']} | {row['unit']} | {row['project_score']:.6f} | "
            f"{row['baseline_score']:.6f} | {row['paired_units']} | "
            f"{row['delta_project_minus_baseline']:.6f} | "
            f"{row['win']}/{row['tie']}/{row['loss']} |"
        )
    lines.extend(
        [
            "",
            "## Direction summaries",
            "",
            "Direction values are direct atomic-unit micro aggregates, never means of document means. See [metrics_by_direction.csv](metrics_by_direction.csv).",
            "",
            "## Per-document and evidence",
            "",
            "See [metrics_by_document.csv](metrics_by_document.csv), [term occurrence evidence](term_occurrences_all.csv), and each batch comparison directory:",
            "",
            "- [T5](../T5/comparison/)",
            "- [NEA](../NEA/comparison/)",
            "- [NUCLEAR](../NUCLEAR/comparison/)",
            "",
            "## Old GPT-4o baseline sensitivity",
            "",
            "The public-metric old/new baseline difference is in [old_gpt4o_vs_new_gpt4omini.csv](old_gpt4o_vs_new_gpt4omini.csv). Unit counts are shown because historical runs do not always expose an identical atomic intersection.",
            "",
            "## Failures and typed N/A",
            "",
            f"There are {len(failures)} non-scored ledger rows, including planned VLM exclusions and unsupported baseline-only capabilities. See [failures_and_na.csv](failures_and_na.csv).",
        ]
    )
    report_path = comparison / "ALL_project_vs_gpt4omini_baseline.md"
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(
        comparison / "report_summary.json",
        {
            "schema_version": 1,
            "status": "PASS",
            "documents": len({value["document_id"] for value in paired}),
            "paired_atomic_items": len(paired),
            "document_rows": len(document_rows),
            "direction_rows": len(direction_rows),
            "overall_rows": len(overall_rows),
            "failures_and_na": len(failures),
            "exclude_vlm": True,
        },
    )
    print(f"report PASS: {report_path}")
    return 0


def _verify_ltcr(project_dir: Path) -> list[str]:
    errors: list[str] = []
    pair_path = project_dir / "term_audit/ltcr_pairs_detailed.csv"
    document_path = project_dir / "term_audit/ltcr_by_document.csv"
    if not pair_path.is_file() or not document_path.is_file():
        return [f"{project_dir}: missing LTCR detail"]
    pairs = _read_csv(pair_path)
    documents = _read_csv(document_path)
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in pairs:
        grouped[str(row["document_id"])].append(row)
    for row in documents:
        selected = grouped[str(row["document_id"])]
        for csv_arm, pair_arm in (("T5", "T5"), ("baseline", "baseline")):
            scorable = [
                value
                for value in selected
                if str(value[f"{pair_arm}_scorable"]).lower() == "true"
            ]
            numerator = sum(int(value[f"{pair_arm}_consistent"]) for value in scorable)
            if int(row[f"{csv_arm}_numerator"]) != numerator or int(
                row[f"{csv_arm}_scorable_pairs"]
            ) != len(scorable):
                errors.append(f"{row['document_id']}: LTCR numerator/denominator mismatch")
    return errors


def _verify(args: argparse.Namespace) -> int:
    if not args.exclude_vlm:
        raise RebaselineError("verification requires --exclude-vlm")
    root = repo_root()
    run_root = _resolve(args.run_root, root)
    manifest = read_json(run_root / "batch_manifest.json")
    rows = manifest.get("documents", [])
    errors: list[str] = []
    if len(rows) != 14 or len({value.get("document_id") for value in rows}) != 14:
        errors.append("batch manifest must contain exactly 14 unique documents")
    for row in rows:
        document_id = row.get("document_id")
        if row.get("model") != MODEL:
            errors.append(f"{document_id}: model is not {MODEL}")
        if row.get("process_start_count") != 1 or row.get("terminal_status") != "SUCCESS":
            errors.append(f"{document_id}: translation was not one successful process")
        path_value = row.get("target_pdf")
        target = _resolve(str(path_value or ""), root)
        if not target.is_file() or sha256_file(target) != row.get("target_pdf_sha256"):
            errors.append(f"{document_id}: target PDF identity changed")
    before_path = run_root / "protected_inputs_before.json"
    before = read_json(before_path)
    after = protected_snapshot(root, PROTECTED_PATHS)
    write_json(run_root / "protected_inputs_after.json", after)
    if before != after:
        errors.append("project inputs, old baselines, or babeldoc/** changed")

    forbidden = [
        path
        for path in run_root.rglob("*")
        if path.is_file()
        and (
            path.suffix.lower() == ".png"
            or "agent_proxy" in path.parts
            and "packets" in path.parts
            and path.suffix.lower() == ".json"
            or "agent_proxy" in path.parts
            and "raw" in path.parts
        )
    ]
    if forbidden:
        errors.append(f"run root contains forbidden VLM artifacts: {len(forbidden)}")
    for batch in BATCH_ORDER:
        project_dir = run_root / batch / "project"
        for arm_dir, project in (
            (project_dir, True),
            (project_dir / "baseline_reference", False),
        ):
            ledger = _ledger(arm_dir, project=project)
            if not ledger:
                errors.append(f"{arm_dir}: empty metric ledger")
            for value in ledger:
                metric_id = str(value.get("metric_id"))
                if metric_id.startswith("agent_proxy.") and value.get("status") not in {
                    "N_A_EXCLUDED_BY_PLAN",
                    "N_A_UNSUPPORTED",
                }:
                    errors.append(f"{arm_dir}: visual/proxy metric was not excluded")
                    break
        mqm = project_dir / "baseline_same_seams/paired_items.csv"
        if not mqm.is_file():
            errors.append(f"{batch}: missing paired MQM detail")
        term_dir = project_dir / "term_audit"
        occurrences = read_jsonl(term_dir / "source_occurrences.jsonl")
        project_align = read_jsonl(term_dir / "occurrence_alignment_T5.jsonl")
        baseline_align = read_jsonl(term_dir / "occurrence_alignment_baseline.jsonl")
        if not (len(occurrences) == len(project_align) == len(baseline_align)):
            errors.append(f"{batch}: term occurrence ledger does not close")
        errors.extend(_verify_ltcr(project_dir))
        if batch == "NUCLEAR" and any(
            _direction(value.get("direction")) != "ZH_TO_EN" for value in occurrences
        ):
            errors.append("NUCLEAR occurrence normalization is not ZH_TO_EN")
        baseline_report = run_root / batch / (
            "baseline/evaluation_report.md"
            if batch == "T5"
            else "baseline/final/evaluation_report.md"
        )
        for required in (
            project_dir / "evaluation_report.md",
            baseline_report,
            run_root / batch / "comparison",
        ):
            if not required.exists():
                errors.append(f"missing report artifact: {required}")
    for relative in (
        "comparison/ALL_project_vs_gpt4omini_baseline.md",
        "comparison/metrics_by_document.csv",
        "comparison/metrics_by_direction.csv",
        "comparison/metrics_overall.csv",
        "comparison/failures_and_na.csv",
    ):
        if not (run_root / relative).is_file():
            errors.append(f"missing combined report: {relative}")
    verification = {
        "schema_version": 1,
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "documents": len(rows),
        "model": MODEL,
        "exclude_vlm": True,
    }
    write_json(run_root / "verification.json", verification)
    if errors:
        for error in errors:
            print(f"VERIFY ERROR: {error}", file=sys.stderr)
        return 1
    print("rebaseline verify PASS: 14 translations and all non-VLM reports verified")
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    preflight = subparsers.add_parser("preflight")
    preflight.add_argument("--model", required=True)
    preflight.add_argument("--project-t5", required=True)
    preflight.add_argument("--project-nea", required=True)
    preflight.add_argument("--project-nuclear", required=True)
    preflight.add_argument("--baseline-out", required=True)
    preflight.add_argument("--run-root", required=True)
    preflight.set_defaults(handler=_preflight)
    translate = subparsers.add_parser("translate")
    translate.add_argument("--run-root", required=True)
    translate.set_defaults(handler=_translate)
    evaluate = subparsers.add_parser("evaluate")
    evaluate.add_argument("--run-root", required=True)
    evaluate.add_argument("--exclude-vlm", action="store_true")
    evaluate.add_argument("--mqm-model-selection", required=True)
    evaluate.add_argument("--term-review-model", required=True)
    evaluate.add_argument(
        "--reasoning-effort", choices=("low", "medium", "high", "xhigh"), required=True
    )
    evaluate.set_defaults(handler=_evaluate)
    report = subparsers.add_parser("report")
    report.add_argument("--run-root", required=True)
    report.add_argument("--exclude-vlm", action="store_true")
    report.set_defaults(handler=_report)
    verify = subparsers.add_parser("verify")
    verify.add_argument("--run-root", required=True)
    verify.add_argument("--exclude-vlm", action="store_true")
    verify.set_defaults(handler=_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        return args.handler(args)
    except (OSError, ValueError, RebaselineError) as error:
        print(f"rebaseline {args.command} failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["MODEL", "_aggregate_paired", "main"]

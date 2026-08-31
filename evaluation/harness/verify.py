"""Manifest-derived final accounting and protection verifier."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
from typing import Any

from evaluation.e01.aggregate import aggregate_results

from . import read_json
from . import read_jsonl
from . import validate_results
from . import write_json
from .baseline_seam_mqm import validate_outputs as validate_baseline_same_seams
from .manifest import enrich_manifest
from .manifest import protected_snapshot
from .manifest import repo_root
from .manifest import validate_manifest
from .review import validate_reviewer_payload

REQUIRED_RUN_FILES = (
    "input_manifest.json",
    "source_comparability.json",
    "baseline_layout_manifest.json",
    "baseline_refresh/layout_reference_free_items.jsonl",
    "baseline_refresh/metrics_by_document.csv",
    "baseline_refresh/metrics_overall.csv",
    "common/item_results.jsonl",
    "common/metric_rows.json",
    "common/coverage.json",
    "common/layout_box_inventory.jsonl",
    "project_trace/article_ir_metrics.json",
    "project_trace/classification_metrics.json",
    "project_trace/chain_metrics.json",
    "project_trace/decision_compliance.json",
    "project_trace/typography_metrics.json",
    "project_trace/drop_cap_metrics.json",
    "project_trace/repair_metrics.json",
    "automated_judge/item_results.jsonl",
    "baseline_same_seams/mapping.jsonl",
    "baseline_same_seams/item_results.jsonl",
    "baseline_same_seams/paired_items.csv",
    "baseline_same_seams/summary.json",
    "baseline_same_seams/raw/.gitignore",
    "agent_proxy/tasks.json",
    "agent_proxy/adjudicated.jsonl",
    "agent_proxy/agreement.json",
    "comparison/paired_rows.json",
    "comparison/paired_descriptive.csv",
    "final/metric_ledger.jsonl",
    "final/metrics_by_document.csv",
    "final/metrics_overall.csv",
    "final/coverage_and_failures.csv",
    "final/evaluation_report.md",
    "final/run_summary.json",
)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _float_equal(left: Any, right: Any, tolerance: float = 1e-12) -> bool:
    if left in (None, "") and right in (None, ""):
        return True
    try:
        return abs(float(left) - float(right)) <= tolerance
    except (TypeError, ValueError):
        return left == right


def verify(run_dir: Path) -> list[str]:
    errors: list[str] = []
    root = repo_root(run_dir)
    for relative in REQUIRED_RUN_FILES:
        if not (run_dir / relative).is_file():
            errors.append(f"missing required output: {relative}")
    if errors:
        return errors
    manifest = read_json(run_dir / "input_manifest.json")
    errors.extend(validate_manifest(manifest))
    arm = str(manifest.get("arm_id"))
    documents = manifest.get("documents", [])
    if manifest.get("profile") == "project_t3":
        if len(documents) != 2:
            errors.append("project_t3 manifest must contain exactly two documents")
        if sum(int(value.get("target_pages", 0)) for value in documents) != 17:
            errors.append("project_t3 target page total must be 17")
        if sum(int(value.get("decision_counts", {}).get("terms", 0)) for value in documents) != 19:
            errors.append("term decision accounting must total 19")
        if sum(int(value.get("decision_counts", {}).get("page_kinds", 0)) for value in documents) != 1:
            errors.append("page-kind decision accounting must total 1")
        if sum(int(value.get("decision_counts", {}).get("drop_caps", 0)) for value in documents) != 4:
            errors.append("drop-cap decision accounting must total 4")
    if manifest.get("profile") == "project_t4":
        if manifest.get("discovered_documents") != 5:
            errors.append("project_t4 must inventory exactly five local sample directories")
        if len(documents) != 3:
            errors.append("project_t4 evaluated manifest must contain three documents")
        excluded = manifest.get("excluded_documents", [])
        if len(excluded) != 2 or any(value.get("status") != "NO_CHAIN" for value in excluded):
            errors.append("project_t4 must record exactly two NO_CHAIN exclusions")
        for relative in (
            "automated_judge/provenance.json",
            "baseline_same_seams/provenance.json",
            "final/mqm_T4_detailed.md",
            "baseline_same_seams/mqm_baseline_detailed.md",
            "baseline_same_seams/mqm_paired_comparison.md",
        ):
            if not (run_dir / relative).is_file():
                errors.append(f"missing project_t4 output: {relative}")

    common = read_jsonl(run_dir / "common/item_results.jsonl")
    errors.extend(validate_results(common, arm))
    ledger = read_jsonl(run_dir / "final/metric_ledger.jsonl")
    errors.extend(validate_results(ledger, arm))
    keys = [
        (value["metric_id"], value["arm"], value["document_id"], value["item_id"])
        for value in ledger
    ]
    if len(keys) != len(set(keys)):
        duplicates = [key for key, count in Counter(keys).items() if count > 1]
        errors.append(f"final ledger contains duplicate atomic keys: {duplicates[:10]}")

    strict = [
        value
        for value in common
        if value["metric_id"] in {"layout.reference_free_overlap", "layout.reference_free_alignment"}
    ]
    expected_strict = sum(int(value.get("target_pages", 0)) for value in documents) * 2
    if len(strict) != expected_strict:
        errors.append(f"strict T3 layout rows={len(strict)}, expected={expected_strict}")
    inventory = read_jsonl(run_dir / "common/layout_box_inventory.jsonl")
    if len(inventory) != sum(int(value.get("target_pages", 0)) for value in documents):
        errors.append("layout box inventory does not contain one row per T3 target page")

    baseline_manifest = read_json(run_dir / "baseline_layout_manifest.json")
    baseline_rows = read_jsonl(run_dir / "baseline_refresh/layout_reference_free_items.jsonl")
    if manifest.get("profile") == "project_t3":
        missing = [value for value in baseline_manifest.get("documents", []) if value.get("status") != "READY"]
        if missing:
            errors.append("missing baseline PDF(s): " + ", ".join(str(value.get("expected_paths")) for value in missing))
        expected_baseline = sum(int(value.get("target_pages", 0)) for value in baseline_manifest.get("documents", []) if value.get("status") == "READY") * 2
        if len(baseline_rows) != expected_baseline:
            errors.append(f"baseline strict layout rows={len(baseline_rows)}, expected={expected_baseline}")

    trace_names = (
        "article_ir_metrics.json", "classification_metrics.json", "chain_metrics.json",
        "decision_compliance.json", "typography_metrics.json", "drop_cap_metrics.json", "repair_metrics.json",
    )
    for name in trace_names:
        payload = read_json(run_dir / "project_trace" / name)
        if len(payload.get("documents", [])) != len(documents):
            errors.append(f"{name} does not account for every document")

    chain_docs = read_json(run_dir / "project_trace/chain_metrics.json")["documents"]
    applied_chains = sum(int(value.get("chains", 0)) for value in chain_docs)
    if manifest.get("profile") == "project_t4" and any(
        int(value.get("chains", 0)) < 1 for value in chain_docs
    ):
        errors.append("every evaluated project_t4 document must have at least one chain")
    tasks = read_json(run_dir / "agent_proxy/tasks.json")
    task_rows = tasks.get("tasks", [])
    positive_ids = {str(value["packet_id"]) for value in task_rows if value.get("family") == "positive_seam_mqm"}
    if len(positive_ids) != applied_chains:
        errors.append(f"positive seam proxy packets={len(positive_ids)}, applied chains={applied_chains}")
    automated = read_jsonl(run_dir / "automated_judge/item_results.jsonl")
    auto_ids = {str(value["packet_id"]) for value in automated}
    if auto_ids != positive_ids:
        errors.append("automated MQM item universe does not match applied chains")
    legal_auto = {"SCORED", "INVALID_RESPONSE", "REQUEST_FAILED", "NOT_STARTED_EXTERNAL_STOP", "SUBMISSION_AMBIGUOUS"}
    if any(value.get("terminal_status") not in legal_auto for value in automated):
        errors.append("automated MQM contains an illegal terminal status")
    if manifest.get("profile") == "project_t4":
        if len(automated) != applied_chains or any(
            value.get("terminal_status") != "SCORED" for value in automated
        ):
            errors.append(
                f"project_t4 automated MQM must contain {applied_chains}/{applied_chains} SCORED rows"
            )
        arm_provenance = read_json(run_dir / "automated_judge/provenance.json")
        baseline_provenance = read_json(run_dir / "baseline_same_seams/provenance.json")
        if arm_provenance != baseline_provenance:
            errors.append("project_t4 and baseline MQM provenance differ")
        if arm_provenance.get("prompt_version") != "v2":
            errors.append("project_t4 MQM must use prompt v2")
        selection = arm_provenance.get("model_selection") or {}
        if not selection.get("sha256") or selection.get("selected_model") != arm_provenance.get("model"):
            errors.append("project_t4 MQM provenance does not match frozen model selection")
    errors.extend(validate_baseline_same_seams(run_dir))

    for role in ("A", "B"):
        path = run_dir / f"agent_proxy/raw/reviewer_{role}.json"
        if not path.is_file():
            errors.append(f"missing Reviewer {role} output")
        else:
            errors.extend(validate_reviewer_payload(run_dir, read_json(path), role))
    adjudicated = read_jsonl(run_dir / "agent_proxy/adjudicated.jsonl")
    if len(adjudicated) != len(task_rows):
        errors.append("adjudicated item universe does not match reviewer tasks")
    disagreement_ids = {str(value["packet_id"]) for value in adjudicated if value.get("substantive_disagreement")}
    c_path = run_dir / "agent_proxy/raw/reviewer_C.json"
    c_ids: set[str] = set()
    if c_path.is_file():
        c_payload = read_json(c_path)
        errors.extend(validate_reviewer_payload(run_dir, c_payload, "C"))
        c_ids = {str(value["packet_id"]) for value in c_payload.get("items", [])}
    if c_ids != disagreement_ids:
        errors.append(f"Reviewer C universe mismatch; expected={len(disagreement_ids)}, actual={len(c_ids)}")

    recomputed = [value for value in aggregate_results(ledger) if value["level"] == "overall"]
    actual_overall = _read_csv(run_dir / "final/metrics_overall.csv")
    actual_index = {(value["metric_id"], value["arm"], value["key"]): value for value in actual_overall}
    for row in recomputed:
        key = (row["metric_id"], row["arm"], row["key"])
        actual = actual_index.get(key)
        if actual is None or not _float_equal(actual.get("value"), row.get("value")):
            errors.append(f"overall aggregate mismatch: {key}")

    smoke_document_id = str(documents[0].get("sample_id")) if documents else None
    e01_smoke = [
        value
        for value in common
        if value["document_id"] == smoke_document_id
        and value["item_id"] == "page:1"
        and value["metric_id"] == "text_layer.searchable"
    ]
    if len(e01_smoke) != 1:
        errors.append("E01 bridge smoke did not produce Courier page 1 text_layer.searchable")
    generic_smoke = {
        "schema_version": 1,
        "run_id": "generic_smoke",
        "arm_id": "generic_arm",
        "documents": [
            {
                "sample_id": f"generic-{index}",
                "direction": value.get("direction", "en-zh"),
                "source_pdf": value["source_pdf"],
                "target_pdf": value["target_pdf"],
                "sidecars": {},
            }
            for index, value in enumerate(documents, 1)
        ],
    }
    smoke_errors = validate_manifest(generic_smoke)
    try:
        generic_enriched = enrich_manifest(generic_smoke, root, root=root)
    except Exception as error:
        smoke_errors.append(f"{type(error).__name__}: {error}")
        generic_enriched = None
    if smoke_errors:
        errors.append("generic two-PDF manifest smoke failed: " + "; ".join(smoke_errors))

    protection: dict[str, Any] | None = None
    if manifest.get("profile") in {"project_t3", "project_t4"}:
        before = read_json(run_dir / "input_protection_before.json")
        protected_roots = tuple(str(value) for value in before.get("roots", {}))
        after = protected_snapshot(root, protected_roots)
        write_json(run_dir / "input_protection_after.json", after)
        changed = [
            name
            for name in protected_roots
            if before.get("roots", {}).get(name) != after.get("roots", {}).get(name)
        ]
        protection = {"changed_roots": changed, "passed": not changed}
        if changed:
            errors.append(f"protected inputs/evidence changed: {changed}")

    if manifest.get("profile") == "project_t4":
        forbidden: list[str] = []
        for path in (
            run_dir / "comparison/paired_rows.json",
            run_dir / "comparison/paired_descriptive.csv",
            run_dir / "final/evaluation_report.md",
            run_dir / "final/run_summary.json",
        ):
            if path.is_file() and "project_T3_value" in path.read_text(encoding="utf-8"):
                forbidden.append(path.relative_to(run_dir).as_posix())
        if forbidden:
            errors.append(f"project_t4 outputs contain project_T3_value: {forbidden}")
        baseline_summary = read_json(run_dir / "baseline_same_seams/summary.json")
        expected_members = sum(int(value.get("members", 0)) for value in chain_docs)
        if baseline_summary.get("mapping", {}).get("mapped_members") != expected_members:
            errors.append("project_t4 baseline mapping coverage is incomplete")
        for relative in (
            "final/mqm_T4_detailed.md",
            "baseline_same_seams/mqm_baseline_detailed.md",
            "baseline_same_seams/mqm_paired_comparison.md",
        ):
            text = (run_dir / relative).read_text(encoding="utf-8")
            if text.count("\n### ") != applied_chains:
                errors.append(
                    f"{relative} seam sections={text.count(chr(10) + '### ')}, expected={applied_chains}"
                )
        detail = (run_dir / "final/mqm_T4_detailed.md").read_text(encoding="utf-8")
        baseline_detail = (run_dir / "baseline_same_seams/mqm_baseline_detailed.md").read_text(encoding="utf-8")
        for name, text in (("T4", detail), ("baseline", baseline_detail)):
            for marker in ("原文：", "拼接译文：", "adequacy=", "penalty=", "Flags：", "errors"):
                if marker not in text and not (marker == "errors" and "错误：" in text):
                    errors.append(f"{name} MQM detail is missing {marker}")

    smokes = {
        "schema_version": 1,
        "generic_manifest_without_profile": {
            "status": "PASS" if generic_enriched is not None and not smoke_errors else "FAIL",
            "documents": len(generic_enriched["documents"]) if generic_enriched else 0,
            "private_sidecars_required": False,
        },
        "existing_evaluator_first_document_page1": {
            "status": "PASS" if len(e01_smoke) == 1 else "FAIL",
            "document_id": smoke_document_id,
            "metric_id": "text_layer.searchable",
        },
        "trace_parsers": {
            "status": "PASS" if all(len(read_json(run_dir / "project_trace" / name).get("documents", [])) == len(documents) for name in trace_names) else "FAIL",
            "families": len(trace_names),
        },
        "final_accounting": {
            "status": "PASS" if len(keys) == len(set(keys)) else "FAIL",
            "ledger_rows": len(ledger),
        },
        "input_protection": protection,
    }
    write_json(run_dir / "verification_smokes.json", smokes)
    result = {
        "schema_version": 1,
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "documents": len(documents),
        "pages": sum(int(value.get("target_pages", 0)) for value in documents),
        "ledger_rows": len(ledger),
        "reviewer_tasks": len(task_rows),
        "automated_packets": len(automated),
    }
    write_json(run_dir / "verification.json", result)
    summary_path = run_dir / "final/run_summary.json"
    summary = read_json(summary_path)
    summary["verification"] = result
    summary["input_protection"] = protection
    write_json(summary_path, summary)
    return errors


__all__ = ["REQUIRED_RUN_FILES", "verify"]

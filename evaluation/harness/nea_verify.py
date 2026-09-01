"""Acceptance verifier for the complete one-publication NEA comparison."""

from __future__ import annotations

import csv
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

from . import read_json
from . import read_jsonl
from . import validate_results
from . import write_json
from .baseline_seam_mqm import validate_outputs as validate_baseline_same_seams
from .manifest import protected_snapshot
from .manifest import repo_root
from .manifest import sha256_file
from .review import validate_reviewer_payload
from .run_single_baseline import verify_manifest as verify_baseline_manifest
from .term_audit import validate_outputs as validate_term_audit

EXPECTED_DOCUMENT = "NEA_Arts-whole-en"
EXPECTED_PAGES = 24
EXPECTED_CHAINS = 17
EXPECTED_MEMBERS = 34
EXPECTED_DECISIONS = {"terms": 37, "page_kinds": 24, "drop_caps": 1}
EXACT_OUTPUTS = (
    "project/final/evaluation_report.md",
    "project/final/page_scores_detailed.md",
    "project/final/page_scores_detailed.csv",
    "project/final/mqm_NEA_detailed.md",
    "project/final/mqm_NEA_items.jsonl",
    "project/term_audit/term_occurrences_detailed.csv",
    "project/term_audit/decision_audit_NEA.md",
    "baseline_translation/run_manifest.json",
    "baseline/final/evaluation_report.md",
    "baseline/final/page_scores_detailed.md",
    "baseline/final/page_scores_detailed.csv",
    "baseline/final/mqm_NEA_baseline_detailed.md",
    "baseline/final/mqm_NEA_baseline_items.jsonl",
    "baseline/term_audit/term_occurrences_detailed.csv",
    "comparison/NEA_project_vs_baseline.md",
    "comparison/page_paired_items.csv",
    "comparison/mqm_paired_items.csv",
    "comparison/term_paired_occurrences.csv",
    "comparison/ltcr_paired_pairs.csv",
    "comparison/metrics_paired_summary.csv",
    "comparison/failures_and_na.csv",
)
INTERNAL_OUTPUTS = (
    "input_manifest.json",
    "input_protection_before.json",
    "common/item_results.jsonl",
    "common/layout_box_inventory.jsonl",
    "project_trace/article_ir_metrics.json",
    "project_trace/classification_metrics.json",
    "project_trace/chain_metrics.json",
    "project_trace/decision_compliance.json",
    "project_trace/typography_metrics.json",
    "project_trace/drop_cap_metrics.json",
    "project_trace/repair_metrics.json",
    "automated_judge/item_results.jsonl",
    "automated_judge/provenance.json",
    "baseline_reference/input_manifest.json",
    "baseline_reference/common/item_results.jsonl",
    "baseline_reference/agent_proxy/adjudicated.jsonl",
    "baseline_same_seams/mapping.jsonl",
    "baseline_same_seams/item_results.jsonl",
    "baseline_same_seams/provenance.json",
    "baseline_same_seams/summary.json",
    "agent_proxy/adjudicated.jsonl",
    "final/metric_ledger.jsonl",
    "final/run_summary.json",
)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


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


def _review_errors(arm_dir: Path, prefix: str = "") -> list[str]:
    errors: list[str] = []
    tasks = read_json(arm_dir / "agent_proxy/tasks.json").get("tasks", [])
    for role in ("A", "B"):
        path = arm_dir / f"agent_proxy/raw/reviewer_{role}.json"
        if not path.is_file():
            errors.append(f"{prefix}missing Reviewer {role} output")
        else:
            errors.extend(
                f"{prefix}{value}"
                for value in validate_reviewer_payload(
                    arm_dir, read_json(path), role
                )
            )
    adjudicated = read_jsonl(arm_dir / "agent_proxy/adjudicated.jsonl")
    if len(adjudicated) != len(tasks):
        errors.append(f"{prefix}adjudicated item universe differs from tasks")
    expected_c = {
        str(value["packet_id"])
        for value in adjudicated
        if value.get("substantive_disagreement")
    }
    c_path = arm_dir / "agent_proxy/raw/reviewer_C.json"
    actual_c: set[str] = set()
    if c_path.is_file():
        payload = read_json(c_path)
        errors.extend(
            f"{prefix}{value}"
            for value in validate_reviewer_payload(arm_dir, payload, "C")
        )
        actual_c = {str(value["packet_id"]) for value in payload.get("items", [])}
    if actual_c != expected_c:
        errors.append(
            f"{prefix}Reviewer C universe expected={len(expected_c)}, actual={len(actual_c)}"
        )
    return errors


def _hash_inventory_errors(manifest: dict[str, Any], root: Path) -> list[str]:
    errors: list[str] = []
    for document in manifest.get("documents", []):
        for value in document.get("input_files", []):
            path = root / str(value["path"])
            if not path.is_file() or sha256_file(path) != value.get("sha256"):
                errors.append(f"protected NEA input changed: {value.get('path')}")
    return errors


def _secret_errors(run_root: Path) -> list[str]:
    secret = re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")
    errors: list[str] = []
    ignored_parts = {"raw", "rendered", "working", "logs", "packets"}
    for path in run_root.rglob("*"):
        if not path.is_file() or ignored_parts & set(path.parts):
            continue
        if path.suffix.lower() not in {".json", ".jsonl", ".csv", ".md", ".txt"}:
            continue
        if secret.search(path.read_text(encoding="utf-8", errors="ignore")):
            errors.append(f"possible API key in {path.relative_to(run_root).as_posix()}")
    return errors


def verify(run_dir: Path) -> list[str]:
    run_dir = run_dir.resolve()
    root = repo_root(run_dir)
    run_root = run_dir.parent
    errors: list[str] = []
    for relative in INTERNAL_OUTPUTS:
        if not (run_dir / relative).is_file():
            errors.append(f"missing internal output: {relative}")
    for relative in EXACT_OUTPUTS:
        if not (run_root / relative).is_file():
            errors.append(f"missing required NEA output: {relative}")
    if errors:
        return errors

    manifest = read_json(run_dir / "input_manifest.json")
    documents = manifest.get("documents", [])
    if manifest.get("profile") != "project_nea" or len(documents) != 1:
        errors.append("project_nea manifest must contain exactly one document")
        document = {}
    else:
        document = documents[0]
    if document.get("sample_id") != EXPECTED_DOCUMENT:
        errors.append("project_nea sample ID differs from NEA_Arts-whole-en")
    if int(document.get("target_pages", 0)) != EXPECTED_PAGES:
        errors.append("project target page count must be 24")
    if document.get("decision_counts") != EXPECTED_DECISIONS:
        errors.append(
            f"decision counts={document.get('decision_counts')}, expected={EXPECTED_DECISIONS}"
        )
    if document.get("source_sidecar_identity", {}).get("status") != "MATCH":
        errors.append("canonical/project-sidecar source identity did not pass")
    errors.extend(_hash_inventory_errors(manifest, root))
    if manifest.get("babeldoc_tree_at_prepare") != _git_value(
        root, "rev-parse", "HEAD:babeldoc"
    ):
        errors.append("babeldoc product tree changed since NEA prepare")

    chain_documents = read_json(run_dir / "project_trace/chain_metrics.json").get(
        "documents", []
    )
    chains = sum(int(value.get("chains", 0)) for value in chain_documents)
    members = sum(int(value.get("members", 0)) for value in chain_documents)
    if (chains, members) != (EXPECTED_CHAINS, EXPECTED_MEMBERS):
        errors.append(
            f"project chain/member universe={chains}/{members}, expected={EXPECTED_CHAINS}/{EXPECTED_MEMBERS}"
        )

    project_common = read_jsonl(run_dir / "common/item_results.jsonl")
    project_ledger = read_jsonl(run_dir / "final/metric_ledger.jsonl")
    baseline_common = read_jsonl(
        run_dir / "baseline_reference/common/item_results.jsonl"
    )
    baseline_ledger = read_jsonl(run_root / "baseline/final/metric_ledger.jsonl")
    errors.extend(validate_results(project_common, str(manifest.get("arm_id"))))
    errors.extend(validate_results(project_ledger, str(manifest.get("arm_id"))))
    errors.extend(
        f"baseline: {value}"
        for value in validate_results(baseline_common, "baseline_reference")
    )
    errors.extend(
        f"baseline ledger: {value}"
        for value in validate_results(baseline_ledger, "baseline_reference")
    )
    baseline_project_only = [
        value
        for value in baseline_ledger
        if str(value.get("metric_id", "")).startswith("project_trace.")
    ]
    if not baseline_project_only or any(
        value.get("status") != "N_A_UNSUPPORTED" for value in baseline_project_only
    ):
        errors.append("baseline project-only handlers must be typed N_A_UNSUPPORTED")

    errors.extend(_review_errors(run_dir))
    errors.extend(_review_errors(run_dir / "baseline_reference", "baseline: "))
    baseline_tasks = read_json(
        run_dir / "baseline_reference/agent_proxy/tasks.json"
    ).get("tasks", [])
    if len(baseline_tasks) != EXPECTED_PAGES or any(
        value.get("family") != "page_visual" for value in baseline_tasks
    ):
        errors.append("baseline must have exactly 24 page_visual tasks")

    for arm, path in (
        ("project", run_dir / "final/page_scores_detailed.csv"),
        ("baseline", run_root / "baseline/final/page_scores_detailed.csv"),
        ("paired", run_root / "comparison/page_paired_items.csv"),
    ):
        rows = _read_csv(path)
        keys = {(value.get("document_id"), value.get("page")) for value in rows}
        if len(rows) != EXPECTED_PAGES or len(keys) != EXPECTED_PAGES:
            errors.append(
                f"{arm} page rows/unique keys={len(rows)}/{len(keys)}, expected=24/24"
            )
    for path in (
        run_dir / "final/page_scores_detailed.csv",
        run_root / "baseline/final/page_scores_detailed.csv",
    ):
        for row in _read_csv(path):
            for field in (
                "reference_free_overlap",
                "reference_free_alignment",
                "layout_quality",
                "reviewers",
                "review_rationale",
            ):
                if row.get(field) in (None, ""):
                    errors.append(
                        f"page detail missing {field}: {path} page {row.get('page')}"
                    )
                    break

    project_mqm = read_jsonl(run_dir / "final/mqm_NEA_items.jsonl")
    baseline_mqm = read_jsonl(
        run_root / "baseline/final/mqm_NEA_baseline_items.jsonl"
    )
    if len(project_mqm) != EXPECTED_CHAINS or any(
        value.get("terminal_status") != "SCORED" for value in project_mqm
    ):
        errors.append("project MQM must contain 17 SCORED rows")
    if len(baseline_mqm) != EXPECTED_CHAINS or any(
        value.get("terminal_status") not in {"SCORED", "UNMAPPED"}
        for value in baseline_mqm
    ):
        errors.append("baseline MQM must contain 17 SCORED/UNMAPPED rows")
    mapping = read_jsonl(run_dir / "baseline_same_seams/mapping.jsonl")
    if len(mapping) != EXPECTED_MEMBERS:
        errors.append("baseline seam mapping must retain all 34 members")
    errors.extend(validate_baseline_same_seams(run_dir))
    project_provenance = read_json(run_dir / "automated_judge/provenance.json")
    baseline_provenance = read_json(run_dir / "baseline_same_seams/provenance.json")
    if project_provenance != baseline_provenance:
        errors.append("project and baseline MQM provenance differs")
    if (
        project_provenance.get("prompt_version") != "v2"
        or project_provenance.get("model") != "gpt-5.6-luna"
        or project_provenance.get("parameters", {}).get("reasoning_effort") != "medium"
    ):
        errors.append("MQM must use v2 / gpt-5.6-luna / medium reasoning")

    errors.extend(validate_term_audit(run_dir))
    legacy_reports = (
        run_dir / "term_audit/decision_audit_T5.md",
        run_dir / "term_audit/ltcr_T5_vs_baseline.md",
    )
    for path in legacy_reports:
        if path.exists():
            errors.append(f"NEA term audit retains legacy T5 report: {path.name}")
    for path in (
        run_dir / "term_audit/summary.md",
        run_dir / "term_audit/decision_audit_NEA.md",
        run_dir / "term_audit/ltcr_NEA_vs_baseline.md",
    ):
        if not path.is_file():
            errors.append(f"missing NEA term-audit report: {path.name}")
        elif "T5" in path.read_text(encoding="utf-8"):
            errors.append(f"NEA term-audit report contains legacy T5 label: {path.name}")
    source_occurrences = read_jsonl(run_dir / "term_audit/source_occurrences.jsonl")
    for name, path in (
        ("project", run_dir / "term_audit/term_occurrences_detailed.csv"),
        ("baseline", run_root / "baseline/term_audit/term_occurrences_detailed.csv"),
        ("paired", run_root / "comparison/term_paired_occurrences.csv"),
    ):
        if len(_read_csv(path)) != len(source_occurrences):
            errors.append(f"{name} term occurrence rows differ from frozen universe")
    frozen_pairs = read_jsonl(run_dir / "term_audit/cross_page_pair_universe.jsonl")
    if len(_read_csv(run_root / "comparison/ltcr_paired_pairs.csv")) != len(
        frozen_pairs
    ):
        errors.append("LTCR paired CSV differs from frozen pair universe")
    decision_items = _read_csv(run_dir / "term_audit/decision_audit_items.csv")
    decision_types = Counter(value.get("item_type") for value in decision_items)
    if decision_types["DECISION_FILE"] != 1:
        errors.append("NEA decision audit must contain one decision-file item")
    if decision_types["PAGE_KIND"] != 24 or decision_types["DROP_CAP"] != 1:
        errors.append("NEA page-kind/drop-cap item universe is incomplete")

    metric_rows = _read_csv(run_root / "comparison/metrics_paired_summary.csv")
    metric_ids = {value["metric_id"] for value in metric_rows}
    required_metrics = {
        "layout.reference_free_overlap",
        "layout.reference_free_alignment",
        "agent_proxy.page_visual.layout_quality",
        "text_layer.searchable",
        "text_layer.selectable",
        "mqm.same_seam.adequacy",
        "mqm.same_seam.penalty",
        "term.loader_delivery",
        "term.prompt_delivery",
        "term.raw_strict_compliance",
        "term.final_strict_compliance",
    }
    if not required_metrics <= metric_ids:
        errors.append(
            f"paired metric summary is missing {sorted(required_metrics - metric_ids)}"
        )
    for row in metric_rows:
        if row.get("status") == "SCORED" and (
            row.get("project_denominator") != row.get("baseline_denominator")
            or row.get("project_denominator") != row.get("paired_items")
        ):
            errors.append(f"paired denominator mismatch: {row.get('metric_id')}")

    report = (run_root / "comparison/NEA_project_vs_baseline.md").read_text(
        encoding="utf-8"
    )
    for marker in (
        "Run identity and frozen inputs",
        "Per-page layout and visible quality",
        "Same-seam MQM v2",
        "Human terminology occurrences",
        "Cross-page LTCR",
        "Project decisions, trace, and baseline capability boundary",
        "Atomic paired metric summary",
        "Pathologies, failures, and typed N/A",
        "not a corpus-level or general product claim",
    ):
        if marker not in report:
            errors.append(f"standalone NEA report is missing section/guard: {marker}")
    if report.count("\n### chain-") != EXPECTED_CHAINS:
        errors.append("standalone NEA report must contain all 17 MQM chain sections")

    errors.extend(
        f"baseline translation: {value}"
        for value in verify_baseline_manifest(run_root / "baseline_translation")
    )
    before = read_json(run_dir / "input_protection_before.json")
    protected_roots = tuple(str(value) for value in before.get("roots", {}))
    after = protected_snapshot(root, protected_roots)
    write_json(run_dir / "input_protection_after.json", after)
    changed = [
        value
        for value in protected_roots
        if before.get("roots", {}).get(value) != after.get("roots", {}).get(value)
    ]
    if changed:
        errors.append(f"protected project/product/history roots changed: {changed}")
    errors.extend(_secret_errors(run_root))

    try:
        from .test_nea_smoke import run_smoke

        run_smoke()
        smoke_status = "PASS"
    except Exception as error:
        smoke_status = "FAIL"
        errors.append(f"NEA offline smoke failed: {type(error).__name__}: {error}")
    verification = {
        "schema_version": 1,
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "documents": len(documents),
        "pages": int(document.get("target_pages", 0)),
        "chains": chains,
        "members": members,
        "term_occurrences": len(source_occurrences),
        "ltcr_pairs": len(frozen_pairs),
        "offline_smoke": smoke_status,
        "product_tree": _git_value(root, "rev-parse", "HEAD:babeldoc"),
        "protected_changed_roots": changed,
    }
    write_json(run_dir / "verification.json", verification)
    write_json(
        run_dir / "verification_smokes.json",
        {
            "schema_version": 1,
            "nea_one_page_manifest": {"status": smoke_status},
            "baseline_manifest": {
                "status": "PASS"
                if not any("baseline translation:" in value for value in errors)
                else "FAIL"
            },
            "input_protection": {
                "status": "PASS" if not changed else "FAIL",
                "changed_roots": changed,
            },
        },
    )
    summary_path = run_dir / "final/run_summary.json"
    summary = read_json(summary_path)
    summary["verification"] = verification
    summary["input_protection"] = {
        "passed": not changed,
        "changed_roots": changed,
    }
    write_json(summary_path, summary)
    return errors


__all__ = ["EXACT_OUTPUTS", "verify"]

"""Read-only evaluators for optional project trace sidecars."""

from __future__ import annotations

from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

from evaluation.e01.pdf_metrics import extract_pdf_text_pages
from evaluation.e01.terminology import leftmost_longest_occurrences
from evaluation.e01.terminology import normalize_term_text

from . import atomic_result
from . import read_json
from . import read_jsonl
from . import write_json
from .e01_bridge import decision_term_pairs
from .manifest import repo_root


def _root_path(value: str, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _sidecar(document: dict[str, Any], logical: str, root: Path) -> Any:
    info = document.get("sidecars", {}).get(logical)
    if not isinstance(info, dict) or not info.get("readable"):
        return None
    path = _root_path(str(info["path"]), root)
    return read_jsonl(path) if path.suffix.lower() == ".jsonl" else read_json(path)


def _tracking_records(tracking: Any) -> list[dict[str, Any]]:
    values: list[dict[str, Any]] = []
    if not isinstance(tracking, dict):
        return values
    for group_name in ("page", "cross_page", "cross_column"):
        for group in tracking.get(group_name, []):
            if not isinstance(group, dict):
                continue
            for record in group.get("paragraph", []):
                if isinstance(record, dict):
                    values.append({**record, "_tracking_group": group_name})
    return values


def _missing_summary(document_id: str, names: list[str]) -> dict[str, Any]:
    return {
        "document_id": document_id,
        "status": "N_A_UNSUPPORTED",
        "missing_sidecars": names,
    }


def evaluate_article(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    names = (
        "article_ir",
        "article_map",
        "article_context",
        "demo_coverage",
        "article_flow",
        "minimal_run",
    )
    values = {name: _sidecar(document, name, root) for name in names}
    missing = [name for name, value in values.items() if value is None]
    if missing:
        row = _missing_summary(document_id, missing)
        return row, [
            atomic_result(
                "project_trace.article_ir.reference_integrity",
                arm,
                document_id,
                "document",
                "N_A_UNSUPPORTED",
                reason=f"missing sidecars: {', '.join(missing)}",
            )
        ]
    article_ir = values["article_ir"]
    article_map = values["article_map"]
    context = values["article_context"]
    coverage = values["demo_coverage"]
    flow = values["article_flow"]
    articles = [
        value for value in article_ir.get("articles", []) if isinstance(value, dict)
    ]
    article_ids = {str(value.get("article_id")) for value in articles}
    article_elements = {
        str(item) for article in articles for item in article.get("elements", [])
    }
    items = [value for value in coverage.get("items", []) if isinstance(value, dict)]
    owner_counts = Counter(
        str(value.get("translation_owner", "none")) for value in items
    )
    refs = [str(value.get("source_ref")) for value in items if value.get("source_ref")]
    duplicate_refs = len(refs) - len(set(refs))
    map_paragraphs = {
        str(item)
        for article in article_map.get("articles", [])
        if isinstance(article, dict)
        for item in article.get("paragraphs", [])
    }
    context_refs_valid = all(
        str(value.get("article_id")) in article_ids
        for value in context.get("articles", [])
        if isinstance(value, dict) and value.get("requested")
    )
    references_valid = (
        map_paragraphs <= set(refs)
        and article_elements <= set(refs)
        and context_refs_valid
        and duplicate_refs == 0
        and sum(owner_counts.values())
        == int(coverage.get("totals", {}).get("sources", len(items)))
    )
    flow_totals = flow.get("totals", {})
    segments = int(flow_totals.get("segments_considered", 0))
    placements = int(flow_totals.get("placements", 0))
    flow_status = "N_A_NO_CASE" if segments == 0 and placements == 0 else "SCORED"
    summary = {
        "document_id": document_id,
        "status": "SCORED",
        "article_count": len(articles),
        "region_count": sum(len(value.get("slots", [])) for value in articles),
        "owner_distribution": dict(sorted(owner_counts.items())),
        "source_total": len(items),
        "owner_total": sum(owner_counts.values()),
        "unowned_count": owner_counts.get("none", 0),
        "duplicate_ownership_count": duplicate_refs,
        "reference_integrity": references_valid,
        "article_issues": article_ir.get("issues", []),
        "flow": {
            "status": flow_status,
            "reason": flow.get("reason"),
            "segments_considered": segments,
            "segments_applied": int(flow_totals.get("segments_applied", 0)),
            "placements": placements,
            "pages_rolled_back": int(flow_totals.get("pages_rolled_back", 0)),
            "target_conservation_holds": values["minimal_run"]
            .get("flow", {})
            .get("target_conservation_holds"),
        },
    }
    atomic = [
        atomic_result(
            "project_trace.article_ir.reference_integrity",
            arm,
            document_id,
            "document",
            "SCORED",
            int(references_valid),
            evidence={"numerator": int(references_valid), "denominator": 1},
        ),
        atomic_result(
            "project_trace.article_ir.owner_coverage",
            arm,
            document_id,
            "document",
            "SCORED" if items else "NOT_EVALUABLE",
            (len(items) - owner_counts.get("none", 0)) / len(items) if items else None,
            evidence={
                "numerator": len(items) - owner_counts.get("none", 0),
                "denominator": len(items),
            },
        ),
        atomic_result(
            "project_trace.article_flow.placement_success",
            arm,
            document_id,
            "document",
            flow_status,
            int(flow_totals.get("segments_applied", 0)) / segments
            if segments
            else None,
            reason="no article-flow segment or placement was present"
            if flow_status == "N_A_NO_CASE"
            else None,
            evidence={
                "numerator": int(flow_totals.get("segments_applied", 0)),
                "denominator": segments,
            },
        ),
    ]
    return summary, atomic


def evaluate_classification(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    page = _sidecar(document, "page_classify", root)
    elements = _sidecar(document, "element_classification", root)
    decisions = (
        read_json(
            _root_path(
                str(document.get("decisions_path", document.get("decisions"))), root
            )
        )
        if document.get("decisions_path", document.get("decisions"))
        else {}
    )
    if page is None or elements is None:
        missing = [
            name
            for name, value in (
                ("page_classify", page),
                ("element_classification", elements),
            )
            if value is None
        ]
        row = _missing_summary(document_id, missing)
        return row, [
            atomic_result(
                "project_trace.classification.element_coverage",
                arm,
                document_id,
                "document",
                "N_A_UNSUPPORTED",
                reason=f"missing sidecars: {', '.join(missing)}",
            )
        ]
    page_rows = [value for value in page.get("pages", []) if isinstance(value, dict)]
    page_distribution = Counter(
        str(
            value.get(
                "effective_kind", value.get("final_kind", value.get("kind", "unknown"))
            )
        )
        for value in page_rows
    )
    page_by_number = {str(value.get("page_number")): value for value in page_rows}
    decision_rows: list[dict[str, Any]] = []
    for page_number, expected in decisions.get("page_kinds", {}).items():
        observed = page_by_number.get(str(page_number), {})
        actual = observed.get("effective_kind", observed.get("final_kind"))
        decision_rows.append(
            {
                "page": int(page_number),
                "human_kind": expected,
                "machine_kind": observed.get("kind"),
                "effective_kind": actual,
                "agreement": actual == expected,
                "source": observed.get("source"),
                "confidence": observed.get("final_conf", observed.get("conf")),
            }
        )
    element_rows = [
        value for value in elements.get("elements", []) if isinstance(value, dict)
    ]
    actual_labels = [value for value in element_rows if value.get("final_role")]
    roles = Counter(str(value.get("final_role")) for value in actual_labels)
    referenced: set[str] = set()
    chain = _sidecar(document, "chain_translation", root) or {}
    for value in chain.get("chains", []):
        referenced.update(str(item) for item in value.get("ordered_source_refs", []))
    titles = _sidecar(document, "title_typeset", root) or {}
    for value in titles.get("titles", []):
        referenced.add(str(value.get("source_ref")))
        referenced.update(str(item) for item in value.get("member_refs", []))
    dropcap = _sidecar(document, "drop_cap", root) or {}
    referenced.update(
        str(value.get("paragraph")) for value in dropcap.get("candidates", [])
    )
    issues = _sidecar(document, "issues_after", root) or {}
    for issue in issues.get("issues", []):
        for key in ("source_refs", "paragraph_refs", "fragment_refs"):
            referenced.update(str(item) for item in issue.get(key, []))
    selected = {value for value in referenced if value and value != "None"}
    by_role: dict[str, list[str]] = defaultdict(list)
    by_ref = {str(value.get("source_ref")): value for value in element_rows}
    for value in actual_labels:
        by_role[str(value["final_role"])].append(str(value.get("source_ref")))
    for _role, refs in by_role.items():
        selected.update(sorted(set(refs))[:10])
    review_set = [
        {
            "source_ref": ref,
            "page": int(ref.split("#")[0].removeprefix("p"))
            if ref.startswith("p")
            else None,
            "predicted_role": by_ref.get(ref, {}).get("final_role"),
            "bbox": by_ref.get(ref, {}).get("bbox"),
            "source_label": by_ref.get(ref, {}).get("source_label"),
            "operation_label": by_ref.get(ref, {}).get("operation_label"),
            "evidence": by_ref.get(ref, {}).get("evidence", {}),
        }
        for ref in sorted(selected)
        if ref in by_ref and by_ref[ref].get("final_role")
    ]
    classified = len(actual_labels)
    total = len(element_rows)
    summary = {
        "document_id": document_id,
        "status": "SCORED",
        "page_classification": {
            "pages": len(page_rows),
            "distribution": dict(sorted(page_distribution.items())),
            "vlm_enabled": page.get("vlm_enabled"),
            "human_decisions": decision_rows,
            "decision_agreement": sum(value["agreement"] for value in decision_rows)
            / len(decision_rows)
            if decision_rows
            else None,
        },
        "element_classification": {
            "reported_counts": elements.get("counts", {}),
            "actual_elements": total,
            "actual_labelled": classified,
            "actual_role_distribution": dict(sorted(roles.items())),
            "coverage": classified / total if total else None,
            "referenced_elements": len(referenced),
            "referenced_with_labels": sum(
                ref in by_ref and bool(by_ref[ref].get("final_role"))
                for ref in referenced
            ),
        },
        "review_set": review_set,
    }
    atomic = [
        atomic_result(
            "project_trace.classification.element_coverage",
            arm,
            document_id,
            "document",
            "SCORED" if total else "NOT_EVALUABLE",
            classified / total if total else None,
            evidence={"numerator": classified, "denominator": total},
        ),
        atomic_result(
            "project_trace.classification.page_kind_decision_agreement",
            arm,
            document_id,
            "document",
            "SCORED" if decision_rows else "N_A_NO_CASE",
            sum(value["agreement"] for value in decision_rows) / len(decision_rows)
            if decision_rows
            else None,
            reason="document has no human page-kind decision"
            if not decision_rows
            else None,
            evidence={
                "numerator": sum(value["agreement"] for value in decision_rows),
                "denominator": len(decision_rows),
            },
        ),
    ]
    return summary, atomic


def evaluate_chains(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    report = _sidecar(document, "chain", root)
    translation = _sidecar(document, "chain_translation", root)
    tracking = _sidecar(document, "translate_tracking", root)
    coverage = _sidecar(document, "demo_coverage", root)
    minimal = _sidecar(document, "minimal_run", root)
    if report is None or translation is None:
        missing = [
            name
            for name, value in (("chain", report), ("chain_translation", translation))
            if value is None
        ]
        row = _missing_summary(document_id, missing)
        return row, [
            atomic_result(
                "project_trace.chain.completeness",
                arm,
                document_id,
                "document",
                "N_A_UNSUPPORTED",
                reason=f"missing sidecars: {', '.join(missing)}",
            )
        ]
    tracking_by_ref = {
        str(value.get("source_ref")): value for value in _tracking_records(tracking)
    }
    owner_by_ref = {
        str(value.get("source_ref")): str(value.get("translation_owner"))
        for value in (coverage or {}).get("items", [])
        if isinstance(value, dict)
    }
    chain_rows: list[dict[str, Any]] = []
    atomic: list[dict[str, Any]] = []
    for index, chain in enumerate(translation.get("chains", []), 1):
        if (
            document.get("joint_success_only")
            and chain.get("outcome", chain.get("result_state")) != "joint_success"
        ):
            continue
        refs = [str(value) for value in chain.get("ordered_source_refs", [])]
        fragments = [str(value) for value in chain.get("ordered_fragments", [])]
        allocation = chain.get("allocation", {}).get("fragments", [])
        member_count = len(refs)
        refill_count = sum(
            isinstance(value, dict)
            and value.get("status") == "allocated"
            and int(value.get("chars", 0)) >= 0
            for value in allocation
        )
        completeness = int(
            member_count > 0
            and len(fragments) == member_count
            and refill_count == member_count
        )
        single_request = int(
            chain.get("joint_call_count") == 1
            and chain.get("translator_call_count") == 1
        )
        ordinary_exclusion = (
            int(all(owner_by_ref.get(ref) == "joint" for ref in refs))
            if refs and owner_by_ref
            else None
        )
        chain_id = str(chain.get("canonical_chain_id", chain.get("chain_id", index)))
        source_members = [
            {
                "role": f"member_{member_index + 1}",
                "source_ref": ref,
                "text": tracking_by_ref.get(ref, {}).get(
                    "input", tracking_by_ref.get(ref, {}).get("pdf_unicode")
                ),
            }
            for member_index, ref in enumerate(refs)
        ]
        target_members = [
            {"role": f"member_{member_index + 1}", "text": fragment, "candidates": []}
            for member_index, fragment in enumerate(fragments)
        ]
        row = {
            "chain_id": chain_id,
            "boundary_kinds": chain.get("boundary_kinds", []),
            "members": member_count,
            "claimed_members": member_count,
            "refill_accounted_members": refill_count,
            "source_refs": refs,
            "joint_call_count": chain.get("joint_call_count"),
            "translator_call_count": chain.get("translator_call_count"),
            "outcome": chain.get("outcome"),
            "completeness": completeness,
            "single_request": single_request,
            "ordinary_exclusion": ordinary_exclusion,
            "target_conservation": chain.get("allocation", {}).get("verified"),
            "source_members": source_members,
            "target_members": target_members,
        }
        chain_rows.append(row)
        for metric_id, value in (
            ("project_trace.chain.completeness", completeness),
            ("project_trace.chain.single_request", single_request),
            (
                "project_trace.chain.refill_coverage",
                refill_count / member_count if member_count else None,
            ),
        ):
            atomic.append(
                atomic_result(
                    metric_id,
                    arm,
                    document_id,
                    chain_id,
                    "SCORED" if value is not None else "NOT_EVALUABLE",
                    value,
                    evidence={
                        "numerator": refill_count
                        if metric_id.endswith("refill_coverage")
                        else value,
                        "denominator": member_count
                        if metric_id.endswith("refill_coverage")
                        else 1,
                    },
                )
            )
        atomic.append(
            atomic_result(
                "project_trace.chain.ordinary_exclusion",
                arm,
                document_id,
                chain_id,
                "SCORED" if ordinary_exclusion is not None else "NOT_EVALUABLE",
                ordinary_exclusion,
                reason="demo coverage owner map is unavailable"
                if ordinary_exclusion is None
                else None,
                evidence={"numerator": ordinary_exclusion, "denominator": 1}
                if ordinary_exclusion is not None
                else {},
            )
        )
    summary = {
        "document_id": document_id,
        "status": "SCORED" if chain_rows else "N_A_NO_CASE",
        "sanity_expected": document.get("trace_expectations", {}).get("chain"),
        "candidate_boundaries": len(report.get("boundaries", [])),
        "edges": len(report.get("edges", [])),
        "dropped_edges": len(report.get("dropped_edges", [])),
        "chains": len(chain_rows),
        "members": sum(value["members"] for value in chain_rows),
        "minimal_run": (minimal or {}).get("chain", {}),
        "items": chain_rows,
        "rates": {
            "completeness": sum(value["completeness"] for value in chain_rows)
            / len(chain_rows)
            if chain_rows
            else None,
            "single_request": sum(value["single_request"] for value in chain_rows)
            / len(chain_rows)
            if chain_rows
            else None,
            "ordinary_exclusion": sum(
                value["ordinary_exclusion"]
                for value in chain_rows
                if value["ordinary_exclusion"] is not None
            )
            / sum(value["ordinary_exclusion"] is not None for value in chain_rows)
            if any(value["ordinary_exclusion"] is not None for value in chain_rows)
            else None,
        },
    }
    return summary, atomic


def _term_count(text: str, term: str, english: bool = False) -> int:
    normalized_term = normalize_term_text(term, english=english)
    return (
        normalize_term_text(text, english=english).count(normalized_term)
        if normalized_term
        else 0
    )


def evaluate_decisions(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    decision_value = document.get("decisions_path", document.get("decisions"))
    if not decision_value:
        row = _missing_summary(document_id, ["decisions"])
        return row, [
            atomic_result(
                "project_trace.terms.decision_delivery",
                arm,
                document_id,
                "document",
                "N_A_UNSUPPORTED",
                reason="manifest has no decisions input",
            )
        ]
    decisions = read_json(_root_path(str(decision_value), root))
    hitl = _sidecar(document, "hitl_apply", root) or {}
    tracking = _sidecar(document, "translate_tracking", root) or {}
    source_pages = extract_pdf_text_pages(_root_path(str(document["source_pdf"]), root))
    target_pages = extract_pdf_text_pages(_root_path(str(document["target_pdf"]), root))
    records = _tracking_records(tracking)
    applied = hitl.get("applied") or {}
    applied_terms = applied.get("terms") or {}
    applied_entries = {
        str(value.get("source")): str(value.get("target"))
        for value in applied_terms.get("entries", [])
        if isinstance(value, dict)
    }
    skipped = {
        str(value.get("key")): str(value.get("reason"))
        for value in hitl.get("skipped", [])
        if isinstance(value, dict) and value.get("section") == "terms"
    }
    freeze = hitl.get("glossary_freeze", {})
    rows: list[dict[str, Any]] = []
    atomic: list[dict[str, Any]] = []
    terms = [
        {"term_id": f"term:{index:03d}", "source": source, "target": target}
        for index, (source, target) in enumerate(decision_term_pairs(decisions), 1)
    ]
    occurrences_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for page_number, text in enumerate(source_pages, 1):
        for occurrence in leftmost_longest_occurrences(
            text, terms, page=page_number, english=True
        ):
            occurrences_by_term[str(occurrence["term_id"])].append(occurrence)
    for term in terms:
        source = term["source"]
        current_target = term["target"]
        applied_target = applied_entries.get(source)
        actual_target = applied_target if applied_target is not None else current_target
        occurrences = occurrences_by_term.get(term["term_id"], [])
        candidates = [
            value
            for value in records
            if normalize_term_text(source, english=True)
            in normalize_term_text(
                value.get("input", value.get("pdf_unicode", "")), english=True
            )
        ]
        prompt_hits = sum(
            any(
                normalize_term_text(source, english=True)
                in normalize_term_text(str(tracker.get("input", "")), english=True)
                and normalize_term_text(actual_target)
                in normalize_term_text(str(tracker.get("input", "")))
                for tracker in value.get("llm_translate_trackers", [])
                if isinstance(tracker, dict)
            )
            for value in candidates
        )
        raw_candidates = [
            str(value.get("output", ""))
            for value in candidates
            if str(value.get("output", "")).strip()
        ]
        raw_count = sum(_term_count(value, actual_target) for value in raw_candidates)
        final_count = sum(_term_count(value, actual_target) for value in target_pages)
        denominator = len(occurrences)
        raw_strict = int(raw_count >= denominator) if denominator else None
        final_strict = int(final_count >= denominator) if denominator else None
        accepted = (
            applied_target == current_target if applied_target is not None else False
        )
        row = {
            "term_id": term["term_id"],
            "source": source,
            "current_expected_target": current_target,
            "actual_applied_target": applied_target,
            "authority": "hitl_apply.applied"
            if document.get("decision_match_status") == "DECISION_DRIFT"
            else "root_decisions",
            "decision_present": True,
            "source_occurrences": denominator,
            "source_pages": sorted(
                {int(value.get("page", 1)) for value in occurrences}
            ),
            "source_status": "PRESENT" if denominator else "ABSENT_FROM_SOURCE",
            "hitl_status": "ACCEPTED"
            if accepted
            else "SKIPPED"
            if source in skipped
            else "NOT_APPLIED",
            "hitl_skip_reason": skipped.get(source),
            "glossary_freeze_contains": accepted
            and "hitl_decisions" in freeze.get("names", []),
            "prompt_delivery_hits": prompt_hits,
            "raw_strict": raw_strict,
            "raw_match_count": raw_count,
            "raw_candidates": raw_candidates,
            "final_strict": final_strict,
            "final_match_count": final_count,
            "variant_review_required": bool(
                denominator and (raw_strict == 0 or final_strict == 0)
            ),
        }
        rows.append(row)
        status = "SCORED" if denominator else "N_A_NO_CASE"
        for metric_id, value in (
            ("project_trace.terms.decision_delivery", int(accepted)),
            (
                "project_trace.terms.occurrence_prompt_delivery",
                prompt_hits / denominator if denominator else None,
            ),
            ("project_trace.terms.raw_strict", raw_strict),
            ("project_trace.terms.final_strict", final_strict),
        ):
            row_status = (
                "SCORED"
                if metric_id.endswith("decision_delivery")
                and not metric_id.endswith("occurrence_prompt_delivery")
                else status
            )
            atomic.append(
                atomic_result(
                    metric_id,
                    arm,
                    document_id,
                    term["term_id"],
                    row_status,
                    value,
                    reason="decision source term is absent from the source"
                    if row_status == "N_A_NO_CASE"
                    else None,
                    evidence={
                        "numerator": value
                        if metric_id.endswith("decision_delivery")
                        and not metric_id.endswith("occurrence_prompt_delivery")
                        else prompt_hits
                        if metric_id.endswith("occurrence_prompt_delivery")
                        else value,
                        "denominator": 1
                        if metric_id.endswith("decision_delivery")
                        and not metric_id.endswith("occurrence_prompt_delivery")
                        else denominator,
                    },
                )
            )
    eligible = [value for value in rows if value["source_occurrences"] > 0]
    summary = {
        "document_id": document_id,
        "status": "SCORED",
        "decision_sha256": document.get("decisions_sha256"),
        "hitl_decisions_sha256": document.get("hitl_applied_decisions_sha256"),
        "decision_match_status": document.get("decision_match_status"),
        "term_decisions": len(rows),
        "eligible_occurrence_decisions": len(eligible),
        "rows": rows,
        "rates": {
            "decision_delivery": sum(
                value["hitl_status"] == "ACCEPTED" for value in rows
            )
            / len(rows)
            if rows
            else None,
            "raw_strict": sum(value["raw_strict"] == 1 for value in eligible)
            / len(eligible)
            if eligible
            else None,
            "final_strict": sum(value["final_strict"] == 1 for value in eligible)
            / len(eligible)
            if eligible
            else None,
        },
    }
    return summary, atomic


def evaluate_typography(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    decision_value = document.get("decisions_path", document.get("decisions"))
    decisions = (
        read_json(_root_path(str(decision_value), root)) if decision_value else {}
    )
    page = _sidecar(document, "page_classify", root) or {}
    title = _sidecar(document, "title_typeset", root) or {}
    indent = _sidecar(document, "indent_policy", root) or {}
    layout = _sidecar(document, "layout", root) or {}
    pages = {
        str(value.get("page_number")): value
        for value in page.get("pages", [])
        if isinstance(value, dict)
    }
    page_decisions = [
        {
            "page": int(page_number),
            "human_kind": kind,
            "machine_kind": pages.get(str(page_number), {}).get("kind"),
            "effective_kind": pages.get(str(page_number), {}).get("effective_kind"),
            "adopted": pages.get(str(page_number), {}).get("effective_kind") == kind,
        }
        for page_number, kind in decisions.get("page_kinds", {}).items()
    ]
    layout_by_ref = {
        str(value.get("source_ref")): value
        for value in layout.get("elements", [])
        if isinstance(value, dict)
    }
    titles: list[dict[str, Any]] = []
    for value in title.get("titles", []):
        ref = str(value.get("source_ref"))
        geometry = layout_by_ref.get(ref, {})
        holder = geometry.get("final_holder_box")
        text = geometry.get("final_text_box")
        zero_indent = None
        if (
            isinstance(holder, list)
            and isinstance(text, list)
            and len(holder) == len(text) == 4
        ):
            zero_indent = abs(float(text[0]) - float(holder[0])) <= 2.0
        titles.append(
            {
                "source_ref": ref,
                "page": value.get("physical_page"),
                "status": value.get("status"),
                "lines": value.get("lines"),
                "maximum_lines": value.get("maximum_lines"),
                "zero_first_line_indent_geometry": zero_indent,
            }
        )
    body_labels = set(indent.get("body_labels", []))
    body = [
        value
        for value in indent.get("paragraphs", [])
        if isinstance(value, dict) and value.get("layout_label") in body_labels
    ]
    decided = [value for value in body if value.get("decided")]
    applied = [value for value in decided if value.get("after")]
    toc_elements = [
        {
            "source_ref": ref,
            "role": value.get("role"),
            "status": value.get("status"),
            "final_holder_box": value.get("final_holder_box"),
            "final_text_box": value.get("final_text_box"),
        }
        for ref, value in layout_by_ref.items()
        if ref.startswith("p1#")
        and any(row["human_kind"] == "toc" for row in page_decisions)
    ]
    summary = {
        "document_id": document_id,
        "status": "SCORED",
        "page_kind_decisions": page_decisions,
        "titles": titles,
        "title_success": title.get("totals", {}).get("success", 0),
        "title_failure": title.get("totals", {}).get("failure", 0),
        "body_elements": len(body),
        "body_decided": len(decided),
        "body_indent_applied": len(applied),
        "body_indent_application_rate": len(applied) / len(decided)
        if decided
        else None,
        "toc_elements": toc_elements,
    }
    atomic = [
        atomic_result(
            "project_trace.typography.body_indent_application",
            arm,
            document_id,
            "document",
            "SCORED" if decided else "N_A_NO_CASE",
            len(applied) / len(decided) if decided else None,
            reason="no BODY element was eligible for an indent decision"
            if not decided
            else None,
            evidence={"numerator": len(applied), "denominator": len(decided)},
        ),
        atomic_result(
            "project_trace.typography.title_typeset_success",
            arm,
            document_id,
            "document",
            "SCORED" if titles else "N_A_NO_CASE",
            sum(value["status"] == "success" for value in titles) / len(titles)
            if titles
            else None,
            reason="no title/heading typeset case" if not titles else None,
            evidence={
                "numerator": sum(value["status"] == "success" for value in titles),
                "denominator": len(titles),
            },
        ),
    ]
    return summary, atomic


def evaluate_drop_caps(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    decision_value = document.get("decisions_path", document.get("decisions"))
    decisions = (
        read_json(_root_path(str(decision_value), root)) if decision_value else {}
    )
    candidates = _sidecar(document, "drop_cap", root) or {}
    apply = _sidecar(document, "drop_cap_apply", root) or {}
    intent = _sidecar(document, "drop_cap_intent", root) or {}
    render = _sidecar(document, "drop_cap_render", root) or {}
    candidates_by_ref = {
        str(value.get("paragraph")): value
        for value in candidates.get("candidates", [])
        if isinstance(value, dict)
    }
    apply_by_ref = {
        str(value.get("paragraph")): value
        for value in apply.get("decisions", [])
        if isinstance(value, dict)
    }
    intent_by_ref = {
        str(value.get("source_ref")): value
        for value in intent.get("intents", [])
        if isinstance(value, dict)
    }
    render_by_ref = {
        str(value.get("source_ref")): value
        for value in render.get("paragraphs", [])
        if isinstance(value, dict)
    }
    rows: list[dict[str, Any]] = []
    atomic: list[dict[str, Any]] = []
    for ref, decision in decisions.get("drop_caps", {}).items():
        rendered = render_by_ref.get(ref, {})
        structural = int(
            ref in candidates_by_ref
            and apply_by_ref.get(ref, {}).get("decision") == decision
            and intent_by_ref.get(ref, {}).get("decision") == decision
            and rendered.get("status") == "committed"
        )
        page_number = int(ref.split("#")[0].removeprefix("p"))
        rows.append(
            {
                "source_ref": ref,
                "page": page_number,
                "human_decision": decision,
                "source_candidate": ref in candidates_by_ref,
                "apply_status": apply_by_ref.get(ref),
                "intent_status": intent_by_ref.get(ref),
                "render_status": rendered,
                "structural_compliance": structural,
                "visible_compliance": None,
                "visible_status": "PENDING_AGENT_PROXY",
            }
        )
        atomic.append(
            atomic_result(
                "project_trace.drop_cap.structural_compliance",
                arm,
                document_id,
                ref,
                "SCORED",
                structural,
                evidence={"numerator": structural, "denominator": 1},
            )
        )
    return {
        "document_id": document_id,
        "status": "SCORED" if rows else "N_A_NO_CASE",
        "items": rows,
        "totals": {
            "decisions": len(rows),
            "structurally_compliant": sum(
                value["structural_compliance"] for value in rows
            ),
            "render_report": render.get("totals", {}),
        },
    }, atomic


def evaluate_repair(
    document: dict[str, Any], root: Path, arm: str
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    document_id = str(document["sample_id"])
    before = _sidecar(document, "issues_before", root)
    after = _sidecar(document, "issues_after", root)
    decisions = _sidecar(document, "repair_decisions", root)
    termination = _sidecar(document, "termination", root)
    minimal = _sidecar(document, "minimal_run", root)
    if before is None or after is None or termination is None:
        missing = [
            name
            for name, value in (
                ("issues_before", before),
                ("issues_after", after),
                ("termination", termination),
            )
            if value is None
        ]
        row = _missing_summary(document_id, missing)
        return row, [
            atomic_result(
                "project_trace.repair.issue_reduction",
                arm,
                document_id,
                "document",
                "N_A_UNSUPPORTED",
                reason=f"missing sidecars: {', '.join(missing)}",
            )
        ]
    before_count = int(
        before.get("counts", {}).get("issues", len(before.get("issues", [])))
    )
    after_count = int(
        after.get("counts", {}).get("issues", len(after.get("issues", [])))
    )
    accepted = len(termination.get("accepted_actions", []))
    issue_ids = {
        str(value.get("id"))
        for value in before.get("issues", [])
        if isinstance(value, dict)
    }
    decision_refs = {
        str(issue_id)
        for value in termination.get("decisions", [])
        if isinstance(value, dict)
        for issue_id in value.get("issue_ids", [])
    }
    reference_integrity = decision_refs <= issue_ids
    residual = [
        value
        for value in termination.get("residual_issues", [])
        if isinstance(value, dict)
    ]
    high = [
        value for value in residual if str(value.get("severity", "")).lower() == "high"
    ]
    low = sorted(
        [
            value
            for value in residual
            if str(value.get("severity", "")).lower() != "high"
        ],
        key=lambda value: str(value.get("id")),
    )[:5]
    review_set = high + low
    reduction = (before_count - after_count) / before_count if before_count else None
    summary = {
        "document_id": document_id,
        "status": "SCORED",
        "before": {
            "total": before_count,
            "by_kind": before.get("counts", {}).get("by_kind", {}),
        },
        "after": {
            "total": after_count,
            "by_kind": after.get("counts", {}).get("by_kind", {}),
        },
        "actions": {
            "proposed": len(decisions or []),
            "accepted": accepted,
            "refused": len(termination.get("refusals", [])),
            "rolled_back": bool(termination.get("rolled_back")),
            "translator_requests": int(termination.get("translator_requests", 0)),
            "affected_elements": int(termination.get("affected_elements", 0)),
        },
        "issue_reduction": reduction,
        "accepted_action_effectiveness": None if accepted == 0 else reduction,
        "accepted_action_effectiveness_status": "N_A_NO_APPLIED_ACTION"
        if accepted == 0
        else "SCORED",
        "termination_reason": termination.get("termination"),
        "residual_high": len(high),
        "residual_low": len(residual) - len(high),
        "decision_reference_integrity": reference_integrity,
        "review_set": review_set,
        "minimal_run": (minimal or {}).get("repair", {}),
        "conclusion": "本轮没有产生修复改善"
        if accepted == 0 and before_count == after_count
        else "repair actions changed detector output",
    }
    atomic = [
        atomic_result(
            "project_trace.repair.issue_reduction",
            arm,
            document_id,
            "document",
            "SCORED" if reduction is not None else "NOT_EVALUABLE",
            reduction,
            evidence={"before": before_count, "after": after_count},
        ),
        atomic_result(
            "project_trace.repair.accepted_action_effectiveness",
            arm,
            document_id,
            "document",
            "N_A_NO_CASE" if accepted == 0 else "SCORED",
            reduction if accepted else None,
            reason="no repair action was accepted" if accepted == 0 else None,
            evidence={"accepted_actions": accepted},
        ),
        atomic_result(
            "project_trace.repair.reference_integrity",
            arm,
            document_id,
            "document",
            "SCORED",
            int(reference_integrity),
            evidence={"numerator": int(reference_integrity), "denominator": 1},
        ),
    ]
    return summary, atomic


def evaluate_all(
    manifest: dict[str, Any], output_dir: Path
) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    root = repo_root(output_dir)
    arm = str(manifest["arm_id"])
    evaluators = {
        "article_ir_metrics.json": evaluate_article,
        "classification_metrics.json": evaluate_classification,
        "chain_metrics.json": evaluate_chains,
        "decision_compliance.json": evaluate_decisions,
        "typography_metrics.json": evaluate_typography,
        "drop_cap_metrics.json": evaluate_drop_caps,
        "repair_metrics.json": evaluate_repair,
    }
    outputs: dict[str, list[dict[str, Any]]] = {name: [] for name in evaluators}
    atomic: list[dict[str, Any]] = []
    for document in manifest["documents"]:
        for name, evaluator in evaluators.items():
            summary, rows = evaluator(document, root, arm)
            outputs[name].append(summary)
            atomic.extend(rows)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in outputs.items():
        write_json(
            output_dir / name,
            {"schema_version": 1, "arm": arm, "documents": rows},
        )
    return outputs, atomic


__all__ = ["evaluate_all"]

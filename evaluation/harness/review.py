"""Validation, A/B/C adjudication, and metrics for dynamic proxy reviews."""

from __future__ import annotations

from collections import Counter
from collections import defaultdict
from pathlib import Path
from typing import Any

from . import atomic_result
from . import read_json
from . import write_json
from . import write_jsonl

REVIEW_TYPE = "AGENT_PROXY"


def _category(family: str, answer: dict[str, Any]) -> Any:
    if answer.get("status") != "SCORED":
        return answer.get("status")
    if family == "positive_seam_mqm":
        return answer.get("categories")
    if family == "page_visual":
        return answer.get("defects")
    return answer.get("decision")


def _answer_errors(
    family: str, answer: dict[str, Any], packet: dict[str, Any] | None = None
) -> list[str]:
    errors: list[str] = []
    if answer.get("status") not in {"SCORED", "NOT_SCORABLE"}:
        return ["status must be SCORED or NOT_SCORABLE"]
    rationale = answer.get("rationale")
    if not isinstance(rationale, str) or not rationale.strip():
        errors.append("review answer requires a non-empty rationale")
    if answer["status"] == "NOT_SCORABLE":
        return errors
    if family == "positive_seam_mqm":
        scores = answer.get("scores")
        categories = answer.get("categories")
        required_scores = {
            "adequacy",
            "fluency",
            "coherence",
            "omission",
            "duplication",
            "boundary_integrity",
            "mqm",
        }
        if not isinstance(scores, dict) or set(scores) != required_scores:
            errors.append("positive_seam_mqm scores are incomplete")
        elif any(
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not 0 <= value <= 100
            for value in scores.values()
        ):
            errors.append("positive_seam_mqm scores must be numeric 0..100")
        if not isinstance(categories, dict) or set(categories) != {
            "omission",
            "duplication",
            "boundary_break",
        }:
            errors.append("positive_seam_mqm categories are incomplete")
        elif any(not isinstance(value, bool) for value in categories.values()):
            errors.append("positive_seam_mqm categories must be boolean")
    elif family == "page_visual":
        quality = answer.get("layout_quality")
        if (
            not isinstance(quality, int)
            or isinstance(quality, bool)
            or not 1 <= quality <= 5
        ):
            errors.append("page_visual layout_quality must be an integer 1..5")
        defects = answer.get("defects")
        defect_keys = {"abnormal_whitespace", "fragments", "overflow", "overlap"}
        if not isinstance(defects, dict) or set(defects) != defect_keys:
            errors.append("page_visual defects are incomplete")
        elif any(not isinstance(value, bool) for value in defects.values()):
            errors.append("page_visual defects must be boolean")
    else:
        decision = answer.get("decision")
        allowed = {
            "raw_variant": {"COMPLIANT", "NON_COMPLIANT", "OMITTED"},
            "final_variant": {"COMPLIANT", "NON_COMPLIANT", "OMITTED"},
            "page_kind": {"PRESERVED", "NOT_PRESERVED"},
            "drop_cap": {"COMPLIANT", "NON_COMPLIANT"},
            "typography_visual": {"COMPLIANT", "NON_COMPLIANT"},
            "repair_residual": {"VISIBLE", "NOT_VISIBLE"},
        }.get(family)
        if family == "element_role":
            allowed = {str(value) for value in (packet or {}).get("allowed_roles", [])}
        if not isinstance(decision, str):
            errors.append(f"{family} requires a categorical decision")
        elif allowed is not None and decision not in allowed:
            errors.append(f"{family} decision is outside the allowed categories")
    return errors


def validate_reviewer_payload(
    run_dir: Path, payload: dict[str, Any], role: str
) -> list[str]:
    errors: list[str] = []
    tasks = read_json(run_dir / "agent_proxy/tasks.json")
    family_by_id = {
        str(value["packet_id"]): str(value["family"]) for value in tasks["tasks"]
    }
    dispatch = read_json(run_dir / "agent_proxy/dispatch.json")
    packet_by_id = {
        str(value["packet_id"]): value.get("packet", {})
        for value in dispatch.get("items", [])
    }
    if payload.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if payload.get("review_type") != REVIEW_TYPE:
        errors.append("review_type must be AGENT_PROXY")
    if payload.get("reviewer_role") != role:
        errors.append(f"reviewer_role must be {role}")
    if payload.get("locked") is not True:
        errors.append("review output must be locked")
    rows = payload.get("items")
    if not isinstance(rows, list):
        return errors + ["items must be an array"]
    if any(not isinstance(value, dict) for value in rows):
        errors.append("every review item must be an object")
    ids = [str(value.get("packet_id")) for value in rows if isinstance(value, dict)]
    if role in {"A", "B"} and set(ids) != set(family_by_id):
        errors.append("review item universe does not match tasks")
    if len(ids) != len(set(ids)):
        errors.append("duplicate reviewer packet ID")
    for row in rows:
        if not isinstance(row, dict):
            continue
        packet_id = str(row.get("packet_id"))
        if packet_id not in family_by_id:
            errors.append(f"unexpected packet ID: {packet_id}")
            continue
        if role in {"A", "B"}:
            for error in _answer_errors(
                family_by_id[packet_id], row, packet_by_id.get(packet_id)
            ):
                errors.append(f"{packet_id}: {error}")
        elif row.get("resolution") not in {
            "adopt_A",
            "adopt_B",
            "new_resolution",
            "unresolved",
        }:
            errors.append(f"{packet_id}: invalid C resolution")
        elif not isinstance(row.get("rationale"), str) or not row["rationale"].strip():
            errors.append(f"{packet_id}: C resolution requires a non-empty rationale")
        elif row.get("resolution") == "new_resolution":
            answer = row.get("answer")
            if not isinstance(answer, dict):
                errors.append(f"{packet_id}: new_resolution requires a complete answer")
            else:
                for error in _answer_errors(
                    family_by_id[packet_id], answer, packet_by_id.get(packet_id)
                ):
                    errors.append(f"{packet_id}: {error}")
    return errors


def write_reviewer_payload(run_dir: Path, payload: dict[str, Any], role: str) -> None:
    errors = validate_reviewer_payload(run_dir, payload, role)
    if errors:
        raise ValueError("; ".join(errors))
    write_json(run_dir / f"agent_proxy/raw/reviewer_{role}.json", payload)


def build_disagreement_bundle(run_dir: Path) -> dict[str, Any]:
    dispatch = read_json(run_dir / "agent_proxy/dispatch.json")
    by_id = {str(value["packet_id"]): value for value in dispatch["items"]}
    left = {
        str(value["packet_id"]): value
        for value in read_json(run_dir / "agent_proxy/raw/reviewer_A.json")["items"]
    }
    right = {
        str(value["packet_id"]): value
        for value in read_json(run_dir / "agent_proxy/raw/reviewer_B.json")["items"]
    }
    items: list[dict[str, Any]] = []
    for packet_id, task in sorted(by_id.items()):
        family = str(task["family"])
        if _category(family, left[packet_id]) == _category(family, right[packet_id]):
            continue
        items.append(
            {
                "packet_id": packet_id,
                "family": family,
                "packet": task["packet"],
                "png_paths": task.get("png_paths", []),
                "answer_A": left[packet_id],
                "answer_B": right[packet_id],
            }
        )
    payload = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "instruction": "Resolve only the listed substantive A/B disagreements from the original anonymous packet and locked answers.",
        "rubrics": {
            family: dispatch.get("rubrics", {}).get(family)
            for family in sorted({value["family"] for value in items})
        },
        "answer_schema": {
            "packet_id": "string",
            "resolution": "adopt_A|adopt_B|new_resolution|unresolved",
            "answer": "complete answer when new_resolution",
            "rationale": "short string",
        },
        "items": items,
    }
    write_json(run_dir / "agent_proxy/disagreements.json", payload)
    return payload


def _proxy_atomic(
    rows: list[dict[str, Any]], blind: dict[str, Any], arm: str
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    atomic: list[dict[str, Any]] = []
    role_pairs: list[tuple[str, str]] = []
    for row in rows:
        packet_id = str(row["packet_id"])
        private = blind[packet_id]
        document_id = str(private["document_id"])
        item_id = str(private["item_id"])
        family = str(row["family"])
        answer = row.get("answer", {})
        if row["status"] != "SCORED" or answer.get("status") != "SCORED":
            result_status = (
                "RUNTIME_FAILED" if row["status"] != "SCORED" else "NOT_EVALUABLE"
            )
            if family == "positive_seam_mqm":
                metric_ids = [
                    *(
                        f"agent_proxy.seam.{key}"
                        for key in (
                            "adequacy",
                            "fluency",
                            "coherence",
                            "omission",
                            "duplication",
                            "boundary_integrity",
                            "mqm",
                        )
                    ),
                    *(
                        f"agent_proxy.seam.{key}_rate"
                        for key in (
                            "omission",
                            "duplication",
                            "boundary_break",
                        )
                    ),
                ]
            elif family == "page_visual":
                metric_ids = [
                    "agent_proxy.page_visual.layout_quality",
                    *(
                        f"agent_proxy.page_visual.{key}_rate"
                        for key in (
                            "abnormal_whitespace",
                            "fragments",
                            "overflow",
                            "overlap",
                        )
                    ),
                ]
            elif family == "element_role":
                metric_ids = ["agent_proxy.element_role.accuracy"]
            elif family == "repair_residual":
                metric_ids = ["agent_proxy.repair_residual.visible_rate"]
            else:
                metric_ids = [f"agent_proxy.{family}.compliance"]
            for metric_id in metric_ids:
                atomic.append(
                    atomic_result(
                        metric_id,
                        arm,
                        document_id,
                        item_id,
                        result_status,
                        reason=(
                            "proxy review was unresolved"
                            if result_status == "RUNTIME_FAILED"
                            else "both-category resolution was not scorable from the supplied evidence"
                        ),
                        evidence={"review_type": REVIEW_TYPE, "packet_id": packet_id},
                    )
                )
            continue
        evidence = {
            "review_type": REVIEW_TYPE,
            "packet_id": packet_id,
            "resolution": row.get("resolution"),
        }
        if family == "positive_seam_mqm":
            for key, value in answer.get("scores", {}).items():
                atomic.append(
                    atomic_result(
                        f"agent_proxy.seam.{key}",
                        arm,
                        document_id,
                        item_id,
                        "SCORED",
                        value,
                        evidence=evidence,
                    )
                )
            for key, value in answer.get("categories", {}).items():
                atomic.append(
                    atomic_result(
                        f"agent_proxy.seam.{key}_rate",
                        arm,
                        document_id,
                        item_id,
                        "SCORED",
                        int(bool(value)),
                        evidence={
                            **evidence,
                            "numerator": int(bool(value)),
                            "denominator": 1,
                        },
                    )
                )
        elif family == "page_visual":
            atomic.append(
                atomic_result(
                    "agent_proxy.page_visual.layout_quality",
                    arm,
                    document_id,
                    item_id,
                    "SCORED",
                    answer["layout_quality"],
                    evidence=evidence,
                )
            )
            for key, value in answer.get("defects", {}).items():
                atomic.append(
                    atomic_result(
                        f"agent_proxy.page_visual.{key}_rate",
                        arm,
                        document_id,
                        item_id,
                        "SCORED",
                        int(bool(value)),
                        evidence={
                            **evidence,
                            "numerator": int(bool(value)),
                            "denominator": 1,
                        },
                    )
                )
        else:
            decision = str(answer.get("decision"))
            positive = {
                "raw_variant": "COMPLIANT",
                "final_variant": "COMPLIANT",
                "page_kind": "PRESERVED",
                "drop_cap": "COMPLIANT",
                "typography_visual": "COMPLIANT",
                "repair_residual": "VISIBLE",
            }.get(family)
            if family == "element_role":
                predicted = str(private.get("predicted_role"))
                role_pairs.append((predicted, decision))
                value = int(predicted == decision)
                metric_id = "agent_proxy.element_role.accuracy"
            else:
                value = int(decision == positive) if positive is not None else 0
                metric_id = (
                    "agent_proxy.repair_residual.visible_rate"
                    if family == "repair_residual"
                    else f"agent_proxy.{family}.compliance"
                )
            atomic.append(
                atomic_result(
                    metric_id,
                    arm,
                    document_id,
                    item_id,
                    "SCORED",
                    value,
                    evidence={
                        **evidence,
                        "decision": decision,
                        "numerator": value,
                        "denominator": 1,
                    },
                )
            )
    labels = sorted({value for pair in role_pairs for value in pair})
    per_role: dict[str, Any] = {}
    f1_values: list[float] = []
    for label in labels:
        tp = sum(left == label and right == label for left, right in role_pairs)
        fp = sum(left == label and right != label for left, right in role_pairs)
        fn = sum(left != label and right == label for left, right in role_pairs)
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        f1 = (
            2 * precision * recall / (precision + recall)
            if precision is not None and recall is not None and precision + recall
            else 0.0
            if precision is not None and recall is not None
            else None
        )
        if f1 is not None:
            f1_values.append(f1)
        per_role[label] = {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }
    role_metrics = {
        "items": len(role_pairs),
        "macro_f1": sum(f1_values) / len(f1_values) if f1_values else None,
        "per_role": per_role,
        "coverage": len(role_pairs)
        / len([row for row in rows if row["family"] == "element_role"])
        if any(row["family"] == "element_role" for row in rows)
        else None,
    }
    return atomic, role_metrics


def aggregate(run_dir: Path, arm: str) -> dict[str, Any]:
    tasks = read_json(run_dir / "agent_proxy/tasks.json")
    family_by_id = {
        str(value["packet_id"]): str(value["family"]) for value in tasks["tasks"]
    }
    left_payload = read_json(run_dir / "agent_proxy/raw/reviewer_A.json")
    right_payload = read_json(run_dir / "agent_proxy/raw/reviewer_B.json")
    left = {str(value["packet_id"]): value for value in left_payload["items"]}
    right = {str(value["packet_id"]): value for value in right_payload["items"]}
    c_path = run_dir / "agent_proxy/raw/reviewer_C.json"
    c_rows = read_json(c_path)["items"] if c_path.is_file() else []
    c_by_id = {str(value["packet_id"]): value for value in c_rows}
    rows: list[dict[str, Any]] = []
    family_stats: dict[str, Counter[str]] = defaultdict(Counter)
    for packet_id, family in sorted(
        family_by_id.items(), key=lambda value: (value[1], value[0])
    ):
        a = left[packet_id]
        b = right[packet_id]
        substantive = _category(family, a) != _category(family, b)
        resolved = dict(a)
        resolution = "mean_or_agreement"
        status = "SCORED"
        if substantive:
            family_stats[family]["disagreement"] += 1
            c = c_by_id.get(packet_id)
            if c is None or c.get("resolution") == "unresolved":
                resolved = {}
                resolution = "unresolved"
                status = "REVIEW_FAILED"
            elif c["resolution"] == "adopt_A":
                resolved = dict(a)
                resolution = "adopt_A"
            elif c["resolution"] == "adopt_B":
                resolved = dict(b)
                resolution = "adopt_B"
            elif c["resolution"] == "new_resolution":
                resolved = dict(c.get("answer", {}))
                resolution = "new_resolution"
        else:
            family_stats[family]["agreement"] += 1
        numeric_mean: dict[str, float] = {}
        if (
            family == "positive_seam_mqm"
            and isinstance(a.get("scores"), dict)
            and isinstance(b.get("scores"), dict)
        ):
            numeric_mean = {
                key: (float(a["scores"][key]) + float(b["scores"][key])) / 2
                for key in sorted(set(a["scores"]) & set(b["scores"]))
            }
            if resolved:
                resolved["scores"] = numeric_mean
        elif family == "page_visual" and all(
            isinstance(value.get("layout_quality"), (int, float)) for value in (a, b)
        ):
            numeric_mean["layout_quality"] = (
                float(a["layout_quality"]) + float(b["layout_quality"])
            ) / 2
            if resolved:
                resolved["layout_quality"] = numeric_mean["layout_quality"]
        rows.append(
            {
                "schema_version": 1,
                "review_type": REVIEW_TYPE,
                "packet_id": packet_id,
                "family": family,
                "status": status,
                "reviewer_roles": ["A", "B"] + (["C"] if substantive else []),
                "substantive_disagreement": substantive,
                "resolution": resolution,
                "answer": resolved,
                "numeric_mean": numeric_mean,
            }
        )
    write_jsonl(run_dir / "agent_proxy/adjudicated.jsonl", rows)
    blind = read_json(run_dir / "agent_proxy/blind_map.json")["items"]
    atomic, role_metrics = _proxy_atomic(rows, blind, arm)
    agreement = {
        "schema_version": 1,
        "review_type": REVIEW_TYPE,
        "task_count": len(rows),
        "families": {
            family: {
                "items": counts["agreement"] + counts["disagreement"],
                "categorical_agreement": counts["agreement"],
                "substantive_disagreements": counts["disagreement"],
                "observed_agreement": counts["agreement"]
                / (counts["agreement"] + counts["disagreement"])
                if counts["agreement"] + counts["disagreement"]
                else None,
            }
            for family, counts in sorted(family_stats.items())
        },
        "element_role": role_metrics,
        "review_failed": sum(value["status"] == "REVIEW_FAILED" for value in rows),
    }
    write_json(run_dir / "agent_proxy/agreement.json", agreement)
    write_json(
        run_dir / "agent_proxy/metric_rows.json",
        {
            "schema_version": 1,
            "review_type": REVIEW_TYPE,
            "atomic_results": atomic,
            "element_role": role_metrics,
        },
    )
    return {"adjudicated": len(rows), "agreement": agreement, "atomic_results": atomic}


__all__ = [
    "REVIEW_TYPE",
    "aggregate",
    "build_disagreement_bundle",
    "validate_reviewer_payload",
    "write_reviewer_payload",
]

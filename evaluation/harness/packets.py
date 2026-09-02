"""Dynamic anonymous packet construction for automated and agent review."""

from __future__ import annotations

import hashlib
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any

from evaluation.e01.p07 import RUBRICS as E01_RUBRICS

from . import atomic_result
from . import write_json
from . import write_jsonl
from .manifest import repo_root
from .manifest import run_label
from .manifest import sha256_file

CUSTOM_RUBRICS: dict[str, dict[str, Any]] = {
    "element_role": {
        "instruction": (
            "Inspect the highlighted element in the anonymous source page. Decide its "
            "semantic layout role using the supplied allowed_roles, judging "
            "title/body/byline/caption/display context from visible evidence."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "one allowed role or NOT_SCORABLE",
            "rationale": "short string",
        },
    },
    "typography_visual": {
        "instruction": (
            "Inspect the anonymous source/final pages and the stated case. Decide whether "
            "the final title, TOC, or body typography is visibly compliant: readable, "
            "appropriately wrapped, and without inappropriate first-line indent."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "COMPLIANT|NON_COMPLIANT|NOT_SCORABLE",
            "rationale": "short string",
        },
    },
    "repair_residual": {
        "instruction": (
            "Inspect the anonymous final page and detector evidence. Decide whether the "
            "reported residual issue is visibly real. Do not infer internal state."
        ),
        "answer_schema": {
            "status": "SCORED|NOT_SCORABLE",
            "decision": "VISIBLE|NOT_VISIBLE|NOT_SCORABLE",
            "rationale": "short string",
        },
    },
}


def rubrics() -> dict[str, dict[str, Any]]:
    result = {name: deepcopy(value) for name, value in E01_RUBRICS.items()}
    result.update(deepcopy(CUSTOM_RUBRICS))
    result["drop_cap"]["instruction"] = (
        "The source decision is keep. Inspect the anonymous source/final pages. Decide "
        "whether the Chinese target has a reasonable two-line embedded initial, with no "
        "overlap or displacement and no duplicated initial character."
    )
    return result


def _root_path(value: str, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _packet_id(
    family: str,
    document_id: str,
    item_id: str,
    *,
    run_id: str,
    prefix: str,
) -> str:
    digest = hashlib.sha256(
        f"{run_id}:{family}:{document_id}:{item_id}".encode()
    ).hexdigest()[:20]
    prefixes = {
        "positive_seam_mqm": "MQM",
        "page_visual": "PGE",
        "raw_variant": "TRM",
        "final_variant": "TRM",
        "page_kind": "PGK",
        "drop_cap": "DCP",
        "element_role": "ROL",
        "typography_visual": "TYP",
        "repair_residual": "RPR",
    }
    return f"{prefix}-{prefixes.get(family, 'REV')}-{digest}"


def _asset_id(
    side: str,
    document_id: str,
    page: int,
    *,
    run_id: str,
    prefix: str,
) -> str:
    digest = hashlib.sha256(
        f"{run_id}:render:{side}:{document_id}:{page}".encode()
    ).hexdigest()[:20]
    return f"{prefix}-PNG-{digest}"


def _highlight_asset_id(
    document_id: str,
    page: int,
    item_id: str,
    bbox: list[float],
    *,
    run_id: str,
    prefix: str,
) -> str:
    digest = hashlib.sha256(
        f"{run_id}:render:source-highlight:{document_id}:{page}:{item_id}:{bbox}".encode()
    ).hexdigest()[:20]
    return f"{prefix}-PNG-{digest}"


def _render(path: Path, page_number: int, output: Path) -> str:
    import pymupdf

    if not output.exists():
        output.parent.mkdir(parents=True, exist_ok=True)
        document = pymupdf.open(path)
        try:
            page = document[page_number - 1]
            pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25), alpha=False)
            pixmap.save(output)
        finally:
            document.close()
    return sha256_file(output)


def build_packets(
    manifest: dict[str, Any],
    trace_outputs: dict[str, list[dict[str, Any]]],
    run_dir: Path,
    *,
    exclude_vlm: bool = False,
) -> dict[str, Any]:
    root = repo_root(run_dir)
    run_id = str(manifest["run_id"])
    readable_prefix = run_label(manifest)
    automatic_root = run_dir / "automated_judge/packets"
    proxy_root = run_dir / "agent_proxy/packets"
    rendered_root = run_dir / "agent_proxy/rendered"
    for directory in (automatic_root, proxy_root):
        directory.mkdir(parents=True, exist_ok=True)
    documents = {str(value["sample_id"]): value for value in manifest["documents"]}
    languages = {
        document_id: tuple(
            str(value.get("direction", "en-zh")).replace("->", "-").split("-", 1)
        )
        for document_id, value in documents.items()
    }
    source_target = {
        document_id: (
            _root_path(str(value["source_pdf"]), root),
            _root_path(str(value["target_pdf"]), root),
        )
        for document_id, value in documents.items()
    }
    rendered: dict[tuple[str, str, int], str] = {}
    asset_hashes: dict[str, str] = {}

    def assets(document_id: str, page: int, both: bool = True) -> list[str]:
        sides = ("source", "target") if both else ("target",)
        values: list[str] = []
        for side in sides:
            key = (side, document_id, page)
            if key not in rendered:
                asset_id = _asset_id(
                    side,
                    document_id,
                    page,
                    run_id=run_id,
                    prefix=readable_prefix,
                )
                output = rendered_root / f"{asset_id}.png"
                path = source_target[document_id][0 if side == "source" else 1]
                asset_hashes[asset_id] = _render(path, page, output)
                rendered[key] = str(output.resolve())
            values.append(
                Path(rendered[key]).resolve().relative_to(root.resolve()).as_posix()
            )
        return values

    def highlighted_source(
        document_id: str, page_number: int, item_id: str, bbox: list[float]
    ) -> list[str]:
        import pymupdf

        asset_id = _highlight_asset_id(
            document_id,
            page_number,
            item_id,
            bbox,
            run_id=run_id,
            prefix=readable_prefix,
        )
        output = rendered_root / f"{asset_id}.png"
        if not output.exists():
            output.parent.mkdir(parents=True, exist_ok=True)
            document = pymupdf.open(source_target[document_id][0])
            try:
                page = document[page_number - 1]
                page.draw_rect(
                    pymupdf.Rect(bbox),
                    color=(1.0, 0.0, 0.0),
                    width=2.0,
                    overlay=True,
                )
                pixmap = page.get_pixmap(matrix=pymupdf.Matrix(1.25, 1.25), alpha=False)
                pixmap.save(output)
            finally:
                document.close()
        asset_hashes[asset_id] = sha256_file(output)
        return [output.resolve().relative_to(root.resolve()).as_posix()]

    tasks: list[dict[str, Any]] = []
    blind: dict[str, dict[str, Any]] = {}

    def add(
        family: str,
        document_id: str,
        item_id: str,
        packet: dict[str, Any],
        png_paths: list[str] | None = None,
        automated: bool = False,
        proxy_review: bool = True,
    ) -> str:
        packet_id = _packet_id(
            family,
            document_id,
            item_id,
            run_id=run_id,
            prefix=readable_prefix,
        )
        payload = {
            "schema_version": 1,
            "packet_id": packet_id,
            "family": family,
            **packet,
        }
        if proxy_review:
            family_dir = proxy_root / family
            family_dir.mkdir(parents=True, exist_ok=True)
            write_json(family_dir / f"{packet_id}.json", payload)
        if automated:
            write_json(automatic_root / f"{packet_id}.json", payload)
        if proxy_review:
            paths = png_paths or []
            tasks.append(
                {
                    "packet_id": packet_id,
                    "family": family,
                    "packet": payload,
                    "png_paths": paths,
                    "reviewers_required": ["A", "B"],
                }
            )
        blind[packet_id] = {
            "document_id": document_id,
            "item_id": item_id,
            "family": family,
            "page": next((int(Path(value).stem.split("-")[-1]) for value in []), None),
        }
        return packet_id

    chain_documents = {
        str(value["document_id"]): value
        for value in trace_outputs["chain_metrics.json"]
    }
    for document_id, payload in chain_documents.items():
        for chain in payload.get("items", []):
            source_members = [
                {"role": value["role"], "text": value.get("text")}
                for value in chain.get("source_members", [])
            ]
            target_members = [
                {"role": value["role"], "text": value.get("text"), "candidates": []}
                for value in chain.get("target_members", [])
            ]
            add(
                "positive_seam_mqm",
                document_id,
                str(chain["chain_id"]),
                {
                    "source_language": languages[document_id][0],
                    "target_language": languages[document_id][1],
                    "boundary_kind": (chain.get("boundary_kinds") or ["seam"])[0],
                    "source_members": source_members,
                    "target_members": target_members,
                },
                automated=True,
                proxy_review=not exclude_vlm,
            )

    if exclude_vlm:
        excluded: list[dict[str, Any]] = []

        def exclude(
            metric_id: str, document_id: str, item_id: str, family: str
        ) -> None:
            excluded.append(
                atomic_result(
                    metric_id,
                    str(manifest["arm_id"]),
                    document_id,
                    item_id,
                    "N_A_EXCLUDED_BY_PLAN",
                    reason="visual review excluded by rebaseline plan",
                    evidence={"family": family, "exclude_vlm": True},
                )
            )

        page_metrics = (
            "agent_proxy.page_visual.layout_quality",
            "agent_proxy.page_visual.abnormal_whitespace_rate",
            "agent_proxy.page_visual.fragments_rate",
            "agent_proxy.page_visual.overflow_rate",
            "agent_proxy.page_visual.overlap_rate",
        )
        for document_id, document in documents.items():
            for page_number in range(1, int(document["target_pages"]) + 1):
                for metric_id in page_metrics:
                    exclude(metric_id, document_id, f"page:{page_number}", "page_visual")

        for value in trace_outputs["classification_metrics.json"]:
            document_id = str(value["document_id"])
            for item in value.get("review_set", []):
                exclude(
                    "agent_proxy.element_role.accuracy",
                    document_id,
                    str(item["source_ref"]),
                    "element_role",
                )
        for value in trace_outputs["typography_metrics.json"]:
            document_id = str(value["document_id"])
            for decision in value.get("page_kind_decisions", []):
                page_number = int(decision["page"])
                exclude(
                    "agent_proxy.page_kind.compliance",
                    document_id,
                    f"page-kind:{page_number}",
                    "page_kind",
                )
            visual_cases = [
                (str(item["source_ref"]), int(item["page"]))
                for item in value.get("titles", [])
                if item.get("page")
            ]
            if value.get("toc_elements"):
                visual_cases.append(("toc-page", 1))
            for item_id, _page_number in sorted(set(visual_cases)):
                exclude(
                    "agent_proxy.typography_visual.compliance",
                    document_id,
                    item_id,
                    "typography_visual",
                )
        for value in trace_outputs["drop_cap_metrics.json"]:
            document_id = str(value["document_id"])
            for item in value.get("items", []):
                exclude(
                    "agent_proxy.drop_cap.compliance",
                    document_id,
                    str(item["source_ref"]),
                    "drop_cap",
                )
        for value in trace_outputs["repair_metrics.json"]:
            document_id = str(value["document_id"])
            for issue in value.get("review_set", []):
                exclude(
                    "agent_proxy.repair_residual.visible_rate",
                    document_id,
                    str(issue.get("id")),
                    "repair_residual",
                )
        for value in trace_outputs["decision_compliance.json"]:
            document_id = str(value["document_id"])
            for row in value.get("rows", []):
                if row.get("variant_review_required"):
                    exclude(
                        "agent_proxy.final_variant.compliance",
                        document_id,
                        str(row["term_id"]),
                        "final_variant",
                    )

        proxy_dir = run_dir / "agent_proxy"
        write_json(
            proxy_dir / "dispatch.json",
            {
                "schema_version": 1,
                "review_type": "AGENT_PROXY",
                "excluded_by_plan": True,
                "items": [],
            },
        )
        write_json(
            proxy_dir / "tasks.json",
            {
                "schema_version": 1,
                "review_type": "AGENT_PROXY",
                "excluded_by_plan": True,
                "family_counts": {},
                "task_count": 0,
                "tasks": [],
            },
        )
        write_json(
            proxy_dir / "blind_map.json", {"schema_version": 1, "items": blind}
        )
        write_jsonl(proxy_dir / "adjudicated.jsonl", [])
        write_json(
            proxy_dir / "agreement.json",
            {
                "schema_version": 1,
                "review_type": "AGENT_PROXY",
                "excluded_by_plan": True,
                "task_count": 0,
                "families": {},
                "element_role": {
                    "items": 0,
                    "macro_f1": None,
                    "per_role": {},
                    "coverage": None,
                },
                "review_failed": 0,
            },
        )
        write_json(
            proxy_dir / "metric_rows.json",
            {
                "schema_version": 1,
                "review_type": "AGENT_PROXY",
                "excluded_by_plan": True,
                "atomic_results": excluded,
                "element_role": {
                    "items": 0,
                    "macro_f1": None,
                    "per_role": {},
                    "coverage": None,
                },
            },
        )
        write_json(
            proxy_dir / "rendered_assets.json",
            {"schema_version": 1, "excluded_by_plan": True, "assets": []},
        )
        return {
            "task_count": 0,
            "family_counts": {},
            "automated_packets": len(list(automatic_root.glob("*.json"))),
            "excluded_vlm_rows": len(excluded),
        }

    for document_id, document in documents.items():
        for page_number in range(1, int(document["target_pages"]) + 1):
            add(
                "page_visual",
                document_id,
                f"page:{page_number}",
                {
                    "source_language": languages[document_id][0],
                    "target_language": languages[document_id][1],
                    "checks": [
                        "visual_layout",
                        "overlap",
                        "overflow",
                        "fragments",
                        "abnormal_whitespace",
                    ],
                },
                assets(document_id, page_number),
            )
            blind[next(task["packet_id"] for task in reversed(tasks))]["page"] = (
                page_number
            )

    classifications = {
        str(value["document_id"]): value
        for value in trace_outputs["classification_metrics.json"]
    }
    allowed_roles = sorted(
        {
            str(item.get("predicted_role"))
            for value in classifications.values()
            for item in value.get("review_set", [])
            if item.get("predicted_role")
        }
    )
    for document_id, value in classifications.items():
        for item in value.get("review_set", []):
            page_number = item.get("page")
            if not page_number:
                continue
            item_id = str(item["source_ref"])
            bbox = [float(coordinate) for coordinate in item.get("bbox", [])]
            packet_id = add(
                "element_role",
                document_id,
                item_id,
                {
                    "source_language": languages[document_id][0],
                    "allowed_roles": allowed_roles,
                    "bbox": bbox,
                },
                highlighted_source(document_id, int(page_number), item_id, bbox),
            )
            blind[packet_id].update(
                {"page": int(page_number), "predicted_role": item.get("predicted_role")}
            )

    decisions = {
        str(value["document_id"]): value
        for value in trace_outputs["decision_compliance.json"]
    }
    for document_id, value in decisions.items():
        for row in value.get("rows", []):
            if not row.get("variant_review_required"):
                continue
            for family, candidates in (
                ("raw_variant", row.get("raw_candidates", [])),
                ("final_variant", []),
            ):
                page_number = next(iter(row.get("source_pages", [])), None)
                packet_id = add(
                    family,
                    document_id,
                    str(row["term_id"]),
                    {
                        "source_language": languages[document_id][0],
                        "target_language": languages[document_id][1],
                        "source_term": row["source"],
                        "prescribed_translation": row["actual_applied_target"]
                        or row["current_expected_target"],
                        "target_candidates": candidates,
                        "strict_match_absent": True,
                    },
                    (
                        assets(document_id, int(page_number), both=False)
                        if family == "final_variant" and page_number
                        else []
                    ),
                )
                blind[packet_id].update(
                    {"term_id": row["term_id"], "page": page_number}
                )

    typography = {
        str(value["document_id"]): value
        for value in trace_outputs["typography_metrics.json"]
    }
    for document_id, value in typography.items():
        for decision in value.get("page_kind_decisions", []):
            page_number = int(decision["page"])
            packet_id = add(
                "page_kind",
                document_id,
                f"page-kind:{page_number}",
                {
                    "source_language": languages[document_id][0],
                    "target_language": languages[document_id][1],
                    "source_page_kind": decision["human_kind"],
                },
                assets(document_id, page_number),
            )
            blind[packet_id]["page"] = page_number
        visual_cases: list[tuple[str, int, str]] = []
        visual_cases.extend(
            (str(item["source_ref"]), int(item["page"]), "title")
            for item in value.get("titles", [])
            if item.get("page")
        )
        if value.get("toc_elements"):
            visual_cases.append(("toc-page", 1, "toc"))
        for item_id, page_number, kind in sorted(set(visual_cases)):
            packet_id = add(
                "typography_visual",
                document_id,
                item_id,
                {
                    "source_language": languages[document_id][0],
                    "target_language": languages[document_id][1],
                    "case_kind": kind,
                    "checks": [
                        "readability",
                        "line_wrapping",
                        "first_line_indent",
                        "entry_integrity",
                    ],
                },
                assets(document_id, page_number),
            )
            blind[packet_id].update({"page": page_number, "case_kind": kind})

    drop_caps = {
        str(value["document_id"]): value
        for value in trace_outputs["drop_cap_metrics.json"]
    }
    for document_id, value in drop_caps.items():
        for item in value.get("items", []):
            page_number = int(item["page"])
            packet_id = add(
                "drop_cap",
                document_id,
                str(item["source_ref"]),
                {
                    "source_decision": "keep",
                    "source_language": languages[document_id][0],
                    "target_language": languages[document_id][1],
                    "checks": [
                        "two_line_embedded_initial",
                        "no_overlap",
                        "no_displacement",
                        "no_duplicate_initial",
                    ],
                },
                assets(document_id, page_number),
            )
            blind[packet_id].update(
                {"page": page_number, "source_ref": item["source_ref"]}
            )

    repairs = {
        str(value["document_id"]): value
        for value in trace_outputs["repair_metrics.json"]
    }
    for document_id, value in repairs.items():
        for issue in value.get("review_set", []):
            page_number = int(issue.get("page", 1))
            packet_id = add(
                "repair_residual",
                document_id,
                str(issue.get("id")),
                {
                    "target_language": languages[document_id][1],
                    "issue_kind": issue.get("kind"),
                    "severity": issue.get("severity"),
                    "detector_evidence": {
                        key: issue.get(key)
                        for key in ("paragraph_refs", "source_refs")
                        if issue.get(key)
                    },
                },
                assets(document_id, page_number, both=False),
            )
            blind[packet_id].update({"page": page_number, "issue_id": issue.get("id")})

    tasks.sort(key=lambda value: (value["family"], value["packet_id"]))
    dispatch = {
        "schema_version": 1,
        "review_type": "AGENT_PROXY",
        "blindness": (
            "Packets omit arm/model/document/file identity, automated scores, and peer answers."
        ),
        "rubrics": rubrics(),
        "items": tasks,
    }
    write_json(run_dir / "agent_proxy/dispatch.json", dispatch)
    write_json(
        run_dir / "agent_proxy/tasks.json",
        {
            "schema_version": 1,
            "review_type": "AGENT_PROXY",
            "family_counts": dict(
                sorted(Counter(value["family"] for value in tasks).items())
            ),
            "task_count": len(tasks),
            "tasks": [
                {
                    "packet_id": value["packet_id"],
                    "family": value["family"],
                    "reviewers_required": ["A", "B"],
                    "png_count": len(value["png_paths"]),
                }
                for value in tasks
            ],
        },
    )
    write_json(
        run_dir / "agent_proxy/blind_map.json",
        {"schema_version": 1, "items": blind},
    )
    write_json(
        run_dir / "agent_proxy/rendered_assets.json",
        {
            "schema_version": 1,
            "assets": [
                {"asset_id": key, "sha256": value}
                for key, value in sorted(asset_hashes.items())
            ],
        },
    )
    return {
        "task_count": len(tasks),
        "family_counts": dict(
            sorted(Counter(value["family"] for value in tasks).items())
        ),
        "automated_packets": len(list(automatic_root.glob("*.json"))),
    }


__all__ = ["CUSTOM_RUBRICS", "build_packets", "rubrics"]

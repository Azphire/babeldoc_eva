"""Strict target-only reference-free geometry metrics.

These metric IDs intentionally do not replace E01's legacy implementations.
Text and visible image occurrences share the same element universe.
"""

from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path
from typing import Any, Sequence

from evaluation.e01.pdf_metrics import intersection_area
from evaluation.e01.pdf_metrics import rect_area

from . import atomic_result
from . import read_json
from . import write_json
from . import write_jsonl
from .manifest import canonical_sha256
from .manifest import pdf_identity
from .manifest import repo_root


def reference_free_overlap(boxes: Sequence[Sequence[float]]) -> float | None:
    eligible = [tuple(float(value) for value in box) for box in boxes if rect_area(box) > 0]
    if not eligible:
        return None
    total = 0.0
    for index, source in enumerate(eligible):
        source_area = rect_area(source)
        total += sum(
            intersection_area(source, target) / source_area
            for other_index, target in enumerate(eligible)
            if other_index != index
        )
    return total / len(eligible)


def reference_free_alignment(
    boxes: Sequence[Sequence[float]], page_width: float, page_height: float
) -> float | None:
    eligible = [tuple(float(value) for value in box) for box in boxes if rect_area(box) > 0]
    if len(eligible) < 2:
        return None
    if page_width <= 0 or page_height <= 0:
        raise ValueError("page dimensions must be positive")
    axes = [
        (
            box[0] / page_width,
            ((box[0] + box[2]) / 2.0) / page_width,
            box[2] / page_width,
            box[1] / page_height,
            ((box[1] + box[3]) / 2.0) / page_height,
            box[3] / page_height,
        )
        for box in eligible
    ]
    element_costs: list[float] = []
    for box_index, box_axes in enumerate(axes):
        nearest_axis_costs: list[float] = []
        for axis_index, coordinate in enumerate(box_axes):
            distance = min(
                abs(coordinate - peer[axis_index])
                for peer_index, peer in enumerate(axes)
                if peer_index != box_index
            )
            distance = min(max(distance, 0.0), 1.0 - 1e-15)
            nearest_axis_costs.append(-math.log1p(-distance))
        element_costs.append(min(nearest_axis_costs))
    return sum(element_costs) / len(eligible)


def extract_element_boxes(page: Any) -> list[dict[str, Any]]:
    elements: list[dict[str, Any]] = []
    for block in page.get_text("blocks"):
        if len(block) < 7 or block[6] != 0:
            continue
        bbox = tuple(float(value) for value in block[:4])
        text = str(block[4])
        if text.strip() and rect_area(bbox) > 0:
            elements.append(
                {
                    "kind": "text",
                    "bbox": list(bbox),
                }
            )
    seen_images: set[tuple[str, tuple[float, ...]]] = set()
    for image in page.get_image_info(hashes=True, xrefs=True):
        raw_bbox = image.get("bbox")
        digest = image.get("digest")
        if not raw_bbox or digest is None or rect_area(raw_bbox) <= 0:
            continue
        digest_text = digest.hex() if isinstance(digest, bytes) else str(digest)
        bbox = tuple(float(value) for value in raw_bbox)
        rounded = tuple(round(value, 4) for value in bbox)
        key = (digest_text, rounded)
        if key in seen_images:
            continue
        seen_images.add(key)
        elements.append(
            {
                "kind": "image",
                "bbox": list(bbox),
                "digest": digest_text,
                "xref": image.get("xref"),
            }
        )
    return elements


def evaluate_target_pdf(
    path: Path, document_id: str, arm: str, direction: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    import pymupdf

    results: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []
    document = pymupdf.open(path)
    try:
        for page_index, page in enumerate(document, 1):
            elements = extract_element_boxes(page)
            boxes = [value["bbox"] for value in elements]
            overlap = reference_free_overlap(boxes)
            alignment = reference_free_alignment(
                boxes, float(page.rect.width), float(page.rect.height)
            )
            text_count = sum(value["kind"] == "text" for value in elements)
            image_count = sum(value["kind"] == "image" for value in elements)
            item_id = f"page:{page_index}"
            common_evidence = {
                "direction": direction,
                "text_box_count": text_count,
                "image_box_count": image_count,
                "eligible_boxes": len(elements),
                "box_inventory_sha256": canonical_sha256(elements),
                "page_width": float(page.rect.width),
                "page_height": float(page.rect.height),
                "lower_is_better": True,
                "aggregation": "page_macro",
            }
            if overlap is None:
                results.append(
                    atomic_result(
                        "layout.reference_free_overlap",
                        arm,
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="target page has no eligible text or visible image box",
                        evidence=common_evidence,
                    )
                )
            else:
                results.append(
                    atomic_result(
                        "layout.reference_free_overlap",
                        arm,
                        document_id,
                        item_id,
                        "SCORED",
                        overlap,
                        evidence=common_evidence,
                    )
                )
            if alignment is None:
                results.append(
                    atomic_result(
                        "layout.reference_free_alignment",
                        arm,
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="alignment requires at least two eligible boxes",
                        evidence=common_evidence,
                    )
                )
            else:
                results.append(
                    atomic_result(
                        "layout.reference_free_alignment",
                        arm,
                        document_id,
                        item_id,
                        "SCORED",
                        alignment,
                        evidence=common_evidence,
                    )
                )
            inventory.append(
                {
                    "schema_version": 1,
                    "document_id": document_id,
                    "page": page_index,
                    **common_evidence,
                    "elements": elements,
                    "overlap": overlap,
                    "alignment": alignment,
                }
            )
    finally:
        document.close()
    return results, inventory


def _root_path(value: str, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _root_display(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def discover_e01_baselines(root: Path | None = None) -> dict[str, Any]:
    root = (root or repo_root()).resolve()
    runtime = read_json(root / ".runtime/e01/translation/run_manifest.json")
    frozen = read_json(root / "evaluation/e01/frozen/source/documents.json")
    source_by_id = {
        str(value["document_id"]): value
        for value in frozen.get("documents", [])
        if isinstance(value, dict) and value.get("document_id")
    }
    documents: list[dict[str, Any]] = []
    for sample in runtime.get("samples", []):
        if not isinstance(sample, dict) or sample.get("terminal_status") != "SUCCESS":
            continue
        document_id = str(sample["sample_id"])
        candidates: list[tuple[str, Path]] = []
        if sample.get("output_pdf"):
            candidates.append(("runtime_manifest", _root_path(str(sample["output_pdf"]), root)))
        direction = str(sample.get("direction", ""))
        target_lang = direction.split("->")[-1] if "->" in direction else "zh"
        candidates.append(
            (
                "output_baseline_fallback",
                root
                / "examples/ci/output_baseline/pdf"
                / document_id
                / f"{document_id}.no_watermark.{target_lang}.mono.pdf",
            )
        )
        selected = next(((kind, path) for kind, path in candidates if path.is_file()), None)
        source_value = source_by_id.get(document_id, {}).get("source_pdf")
        source_path = _root_path(str(source_value), root) if source_value else None
        row: dict[str, Any] = {
            "document_id": document_id,
            "direction": direction,
            "source_pdf": (
                source_path.relative_to(root).as_posix()
                if source_path and source_path.is_file()
                else str(source_path) if source_path else None
            ),
            "target_pdf": None,
            "discovery": None,
            "status": "MISSING_BASELINE_PDF",
            "expected_paths": [_root_display(path, root) for _, path in candidates],
        }
        if selected is not None:
            kind, target_path = selected
            target_id = pdf_identity(target_path)
            row.update(
                {
                    "target_pdf": target_path.relative_to(root).as_posix(),
                    "target_sha256": target_id["sha256"],
                    "target_pages": target_id["pages"],
                    "target_page_sizes": target_id["page_sizes"],
                    "discovery": kind,
                    "status": "READY",
                }
            )
            if source_path and source_path.is_file():
                source_id = pdf_identity(source_path)
                row.update(
                    {
                        "source_sha256": source_id["sha256"],
                        "source_pages": source_id["pages"],
                    }
                )
        documents.append(row)
    return {
        "schema_version": 1,
        "source": ".runtime/e01/translation/run_manifest.json",
        "documents": documents,
        "ready_documents": sum(value["status"] == "READY" for value in documents),
        "missing_documents": sum(value["status"] != "READY" for value in documents),
    }


def write_layout_outputs(
    manifest: dict[str, Any], output_dir: Path, arm: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    root = repo_root(output_dir)
    results: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []
    for document in manifest.get("documents", []):
        if document.get("status", "READY") != "READY":
            continue
        target = _root_path(str(document["target_pdf"]), root)
        rows, boxes = evaluate_target_pdf(
            target,
            str(document.get("document_id", document.get("sample_id"))),
            arm,
            str(document.get("direction", "unspecified")),
        )
        results.extend(rows)
        inventory.extend(boxes)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(output_dir / "layout_reference_free_items.jsonl", results)
    by_document: list[dict[str, Any]] = []
    for document_id in sorted({row["document_id"] for row in results}):
        for metric_id in (
            "layout.reference_free_overlap",
            "layout.reference_free_alignment",
        ):
            values = [
                row
                for row in results
                if row["document_id"] == document_id and row["metric_id"] == metric_id
            ]
            scored = [float(row["value"]) for row in values if row["status"] == "SCORED"]
            by_document.append(
                {
                    "document_id": document_id,
                    "metric_id": metric_id,
                    "value": sum(scored) / len(scored) if scored else None,
                    "pages": len(values),
                    "scored_pages": len(scored),
                    "coverage": len(scored) / len(values) if values else None,
                    "aggregation": "page_macro",
                }
            )
    overall: list[dict[str, Any]] = []
    for metric_id in (
        "layout.reference_free_overlap",
        "layout.reference_free_alignment",
    ):
        values = [row for row in by_document if row["metric_id"] == metric_id and row["value"] is not None]
        all_pages = [row for row in results if row["metric_id"] == metric_id]
        scored_pages = [row for row in all_pages if row["status"] == "SCORED"]
        overall.append(
            {
                "metric_id": metric_id,
                "value": sum(float(row["value"]) for row in values) / len(values) if values else None,
                "documents": len({row["document_id"] for row in all_pages}),
                "scored_documents": len(values),
                "pages": len(all_pages),
                "scored_pages": len(scored_pages),
                "coverage": len(scored_pages) / len(all_pages) if all_pages else None,
                "aggregation": "page_macro_then_document_macro",
            }
        )

    def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
        fields = list(rows[0]) if rows else ["metric_id", "value"]
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    write_csv(output_dir / "metrics_by_document.csv", by_document)
    write_csv(output_dir / "metrics_overall.csv", overall)
    return results, inventory


__all__ = [
    "discover_e01_baselines",
    "evaluate_target_pdf",
    "extract_element_boxes",
    "reference_free_alignment",
    "reference_free_overlap",
    "write_layout_outputs",
]

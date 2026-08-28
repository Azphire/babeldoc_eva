"""Minimal PDF and layout metrics for E01.

PyMuPDF is imported only when a PDF command runs.  This keeps the geometry
functions and result verifier usable in environments that only inspect the CLI.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from . import atomic_result

Rect = tuple[float, float, float, float]


def _rect(value: Sequence[float]) -> Rect:
    if len(value) != 4:
        raise ValueError("a rectangle must contain four coordinates")
    x0, y0, x1, y1 = (float(item) for item in value)
    return (x0, y0, x1, y1)


def rect_area(rect: Sequence[float]) -> float:
    x0, y0, x1, y1 = _rect(rect)
    return max(0.0, x1 - x0) * max(0.0, y1 - y0)


def intersection_area(left: Sequence[float], right: Sequence[float]) -> float:
    lx0, ly0, lx1, ly1 = _rect(left)
    rx0, ry0, rx1, ry1 = _rect(right)
    return max(0.0, min(lx1, rx1) - max(lx0, rx0)) * max(
        0.0, min(ly1, ry1) - max(ly0, ry0)
    )


def directed_overlap_mean(boxes: Sequence[Sequence[float]]) -> float | None:
    """Mean intersection/source-area over every ordered pair of boxes."""
    eligible = [_rect(box) for box in boxes if rect_area(box) > 0]
    if not eligible:
        return None
    if len(eligible) == 1:
        return 0.0
    ratios: list[float] = []
    for index, source in enumerate(eligible):
        source_area = rect_area(source)
        for other_index, target in enumerate(eligible):
            if index != other_index:
                ratios.append(intersection_area(source, target) / source_area)
    return sum(ratios) / len(ratios)


def alignment_mean(
    boxes: Sequence[Sequence[float]], page_width: float, page_height: float
) -> float | None:
    """Six-axis nearest-peer alignment cost, normalized to the page."""
    eligible = [_rect(box) for box in boxes if rect_area(box) > 0]
    if len(eligible) < 2:
        return None
    if page_width <= 0 or page_height <= 0:
        raise ValueError("page dimensions must be positive")

    axes = [
        (
            box[0] / page_width,
            ((box[0] + box[2]) / 2) / page_width,
            box[2] / page_width,
            box[1] / page_height,
            ((box[1] + box[3]) / 2) / page_height,
            box[3] / page_height,
        )
        for box in eligible
    ]
    costs: list[float] = []
    for box_index, box_axes in enumerate(axes):
        for axis_index, coordinate in enumerate(box_axes):
            distance = min(
                abs(coordinate - peer[axis_index])
                for peer_index, peer in enumerate(axes)
                if peer_index != box_index
            )
            distance = min(max(distance, 0.0), 1.0 - 1e-15)
            costs.append(-math.log1p(-distance))
    return sum(costs) / len(costs)


def rectangle_iou(left: Sequence[float], right: Sequence[float]) -> float:
    intersection = intersection_area(left, right)
    union = rect_area(left) + rect_area(right) - intersection
    return intersection / union if union > 0 else 0.0


def fixed_asset_position(
    source_box: Sequence[float],
    target_box: Sequence[float],
    source_size: Sequence[float],
    target_size: Sequence[float],
    threshold: float = 0.005,
) -> tuple[int, dict[str, float]]:
    """Compare normalized edges and centers for a matched fixed asset."""
    source = _rect(source_box)
    target = _rect(target_box)
    sw, sh = (float(item) for item in source_size)
    tw, th = (float(item) for item in target_size)
    if min(sw, sh, tw, th) <= 0:
        raise ValueError("page dimensions must be positive")
    source_values = (
        source[0] / sw,
        source[1] / sh,
        source[2] / sw,
        source[3] / sh,
        ((source[0] + source[2]) / 2) / sw,
        ((source[1] + source[3]) / 2) / sh,
    )
    target_values = (
        target[0] / tw,
        target[1] / th,
        target[2] / tw,
        target[3] / th,
        ((target[0] + target[2]) / 2) / tw,
        ((target[1] + target[3]) / 2) / th,
    )
    names = ("left", "top", "right", "bottom", "center_x", "center_y")
    drift = {
        name: abs(source_value - target_value)
        for name, source_value, target_value in zip(
            names, source_values, target_values, strict=True
        )
    }
    return int(all(value <= threshold for value in drift.values())), drift


def primary_grid_preservation(
    source_grid: dict[str, Any], target_grid: dict[str, Any], tolerance: float = 0.005
) -> tuple[int, dict[str, Any]] | None:
    """Compare a uniquely adjudicated primary grid description."""
    if not source_grid.get("unique", True) or not target_grid.get("unique", True):
        return None
    source_boundaries = [float(value) for value in source_grid.get("boundaries", [])]
    target_boundaries = [float(value) for value in target_grid.get("boundaries", [])]
    source_topology = source_grid.get("occupancy")
    target_topology = target_grid.get("occupancy")
    source_count = int(source_grid.get("count", len(source_boundaries) + 1))
    target_count = int(target_grid.get("count", len(target_boundaries) + 1))
    boundary_drift = (
        [
            abs(source_value - target_value)
            for source_value, target_value in zip(
                source_boundaries, target_boundaries, strict=True
            )
        ]
        if len(source_boundaries) == len(target_boundaries)
        else []
    )
    preserved = (
        source_count == target_count
        and len(source_boundaries) == len(target_boundaries)
        and all(value <= tolerance for value in boundary_drift)
        and source_topology == target_topology
    )
    return int(preserved), {
        "source_count": source_count,
        "target_count": target_count,
        "boundary_drift": boundary_drift,
        "topology_equal": source_topology == target_topology,
        "tolerance": tolerance,
    }


def _pymupdf() -> Any:
    try:
        import pymupdf

        return pymupdf
    except ImportError:
        try:
            import fitz

            return fitz
        except ImportError as error:
            raise RuntimeError("PyMuPDF is required for pdf-eval") from error


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _resolve_path(value: str | Path, base: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base / path).resolve()


def _documents(payload: dict[str, Any]) -> list[dict[str, Any]]:
    documents = payload.get("documents", [])
    if isinstance(documents, dict):
        return [
            {"document_id": key, **value}
            for key, value in documents.items()
            if isinstance(value, dict)
        ]
    return [value for value in documents if isinstance(value, dict)]


def _document_id(document: dict[str, Any]) -> str:
    value = document.get("document_id", document.get("sample", document.get("id")))
    if value is None:
        raise ValueError("manifest document is missing document_id/sample/id")
    return str(value)


def _pdf_path(document: dict[str, Any], source: bool) -> str | None:
    keys = (
        ("source_pdf", "pdf", "path")
        if source
        else ("target_pdf", "translated_pdf", "pdf", "path")
    )
    return next(
        (str(document[key]) for key in keys if document.get(key) is not None), None
    )


def _page_size(page: Any) -> tuple[float, float]:
    rect = page.rect
    return float(rect.width), float(rect.height)


def _text_blocks(page: Any) -> list[dict[str, Any]]:
    blocks: list[dict[str, Any]] = []
    for block in page.get_text("blocks"):
        if len(block) < 7 or block[6] != 0:
            continue
        text = str(block[4])
        box = _rect(block[:4])
        if text.strip() and rect_area(box) > 0:
            blocks.append({"bbox": box, "text": text})
    return blocks


def _raw_characters(page: Any) -> tuple[str, int, int]:
    raw = page.get_text("rawdict")
    text_parts: list[str] = []
    visible = 0
    valid_boxes = 0
    for block in raw.get("blocks", []):
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                chars = span.get("chars", [])
                if chars:
                    for char in chars:
                        value = str(char.get("c", ""))
                        text_parts.append(value)
                        if value and not value.isspace():
                            visible += 1
                            bbox = char.get("bbox", ())
                            if len(bbox) == 4 and rect_area(bbox) > 0:
                                valid_boxes += 1
                else:
                    value = str(span.get("text", ""))
                    text_parts.append(value)
    return "".join(text_parts), visible, valid_boxes


def _damaged_character(value: str) -> bool:
    return value == "\ufffd" or (
        not value.isspace() and unicodedata.category(value) in {"Cc", "Cs", "Cn"}
    )


def _image_records(page: Any) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for image in page.get_image_info(hashes=True, xrefs=True):
        bbox = image.get("bbox")
        digest = image.get("digest")
        if not bbox or digest is None:
            continue
        digest_text = digest.hex() if isinstance(digest, bytes) else str(digest)
        records.append({"bbox": _rect(bbox), "digest": digest_text})
    return records


def match_identical_images(
    source_images: Sequence[dict[str, Any]], target_images: Sequence[dict[str, Any]]
) -> list[tuple[int, int | None, float]]:
    """Greedy one-to-one matching by pixel digest, highest IoU first."""
    candidates: list[tuple[float, int, int]] = []
    for source_index, source in enumerate(source_images):
        for target_index, target in enumerate(target_images):
            if source.get("digest") == target.get("digest"):
                candidates.append(
                    (
                        rectangle_iou(source["bbox"], target["bbox"]),
                        source_index,
                        target_index,
                    )
                )
    candidates.sort(key=lambda value: (-value[0], value[1], value[2]))
    matched_source: set[int] = set()
    matched_target: set[int] = set()
    matches: dict[int, tuple[int, float]] = {}
    for iou, source_index, target_index in candidates:
        if source_index in matched_source or target_index in matched_target:
            continue
        matched_source.add(source_index)
        matched_target.add(target_index)
        matches[source_index] = (target_index, iou)
    return [
        (
            source_index,
            matches[source_index][0] if source_index in matches else None,
            matches[source_index][1] if source_index in matches else 0.0,
        )
        for source_index in range(len(source_images))
    ]


def _rect_values(value: Any) -> list[float]:
    return [float(item) for item in value]


def _same_page_geometry(source_page: Any, target_page: Any) -> tuple[int, dict[str, Any]]:
    source_media = _rect_values(source_page.mediabox)
    target_media = _rect_values(target_page.mediabox)
    source_crop = _rect_values(source_page.cropbox)
    target_crop = _rect_values(target_page.cropbox)
    media_error = [
        abs(left - right)
        for left, right in zip(source_media, target_media, strict=True)
    ]
    crop_error = [
        abs(left - right)
        for left, right in zip(source_crop, target_crop, strict=True)
    ]
    source_rotation = int(source_page.rotation)
    target_rotation = int(target_page.rotation)
    score = int(
        all(value <= 0.01 for value in media_error + crop_error)
        and source_rotation == target_rotation
    )
    return score, {
        "media_box_error_pt": media_error,
        "crop_box_error_pt": crop_error,
        "source_rotation": source_rotation,
        "target_rotation": target_rotation,
        "tolerance_pt": 0.01,
        "numerator": score,
        "denominator": 1,
    }


def _normalized_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", value).replace("\u00ad", "").split())


def _count_literal(text: str, token: str) -> int:
    normalized_text = _normalized_text(text)
    normalized_token = _normalized_text(token)
    if not normalized_token:
        return 0
    return normalized_text.count(normalized_token)


def _language_residue_count(blocks: Sequence[dict[str, Any]], source_lang: str) -> int:
    residue = 0
    for block in blocks:
        text = _normalized_text(block["text"])
        visible = [character for character in text if not character.isspace()]
        if len(visible) < 4:
            continue
        if source_lang.lower().startswith("zh"):
            source_chars = sum("\u3400" <= character <= "\u9fff" for character in visible)
        elif source_lang.lower().startswith("en"):
            source_chars = sum(character.isascii() and character.isalpha() for character in visible)
        else:
            continue
        if source_chars / len(visible) >= 0.7:
            residue += 1
    return residue


def deterministic_defect_census(
    source_page: Any, target_page: Any, source_lang: str
) -> dict[str, int]:
    """Return the required deterministic final-PDF defect categories."""
    source_blocks = _text_blocks(source_page)
    target_blocks = _text_blocks(target_page)
    target_text, visible, _ = _raw_characters(target_page)
    images = _image_records(target_page)
    page_width, page_height = _page_size(target_page)

    text_image_overlap = sum(
        intersection_area(block["bbox"], image["bbox"]) > 0
        for block in target_blocks
        for image in images
    )
    text_text_collision = sum(
        intersection_area(left["bbox"], right["bbox"]) > 0
        for left_index, left in enumerate(target_blocks)
        for right in target_blocks[left_index + 1 :]
    )
    out_of_bounds = sum(
        box[0] < -0.01
        or box[1] < -0.01
        or box[2] > page_width + 0.01
        or box[3] > page_height + 0.01
        for box in (block["bbox"] for block in target_blocks)
    )
    tiny_fragments = sum(
        len(_normalized_text(block["text"])) <= 2 for block in target_blocks
    )
    fragments = int(tiny_fragments >= 5)
    abnormal_whitespace = len(re.findall(r"(?:[ \t]{4,}|\n{4,})", target_text))
    bad_glyph = sum(_damaged_character(character) for character in target_text)
    duplicate = 0
    seen: list[dict[str, Any]] = []
    for block in target_blocks:
        normalized = _normalized_text(block["text"])
        if normalized and any(
            normalized == _normalized_text(previous["text"])
            and rectangle_iou(block["bbox"], previous["bbox"]) >= 0.8
            for previous in seen
        ):
            duplicate += 1
        seen.append(block)
    visible_missing = int(bool(source_blocks) and visible == 0)
    reading_warning = sum(
        current["bbox"][1] + 1 < previous["bbox"][1]
        for previous, current in zip(target_blocks, target_blocks[1:], strict=False)
    )
    return {
        "untranslated_residual": _language_residue_count(target_blocks, source_lang),
        "text_image_overlap": text_image_overlap,
        "text_text_collision": text_text_collision,
        "body_title_out_of_bounds": out_of_bounds,
        "fragment_cluster": fragments,
        "abnormal_whitespace": abnormal_whitespace,
        "bad_glyph": bad_glyph,
        "visible_duplicate": duplicate,
        "visible_missing": visible_missing,
        "reading_order_warning": reading_warning,
    }


def _page_texts(document: Any) -> list[str]:
    return [page.get_text("text") for page in document]


def _tracking_payload(arm_document: dict[str, Any], base: Path) -> Any:
    tracking = arm_document.get("tracking")
    if isinstance(tracking, str):
        return _read_json(_resolve_path(tracking, base))
    return tracking


def _translation_tracking_results(
    document_id: str, tracking: Any
) -> list[dict[str, Any]]:
    metric = "conservation.source_to_translation"
    if tracking is None:
        return [
            atomic_result(
                metric,
                document_id,
                "tracking",
                "N_A_UNSUPPORTED",
                reason="upstream tracking sidecar is absent",
                evidence={"coverage": 0.0},
            )
        ]
    records: list[Any]
    if isinstance(tracking, list):
        records = tracking
    elif isinstance(tracking, dict):
        records = next(
            (
                value
                for key in ("source_to_translation", "paragraphs", "records")
                if isinstance((value := tracking.get(key)), list)
            ),
            [],
        )
    else:
        records = []
    results: list[dict[str, Any]] = []
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            continue
        source_id = str(record.get("source_id", record.get("id", index)))
        target_ids = record.get("target_ids")
        if isinstance(target_ids, list):
            target_count = len(target_ids)
        else:
            target_count = record.get("target_count")
            if target_count is None:
                target_count = int(bool(record.get("target_id", record.get("translation"))))
        target_count = int(target_count)
        score = int(target_count == 1)
        results.append(
            atomic_result(
                metric,
                document_id,
                source_id,
                "SCORED",
                score,
                evidence={
                    "target_implementations": target_count,
                    "numerator": score,
                    "denominator": 1,
                },
            )
        )
    if results:
        return results
    return [
        atomic_result(
            metric,
            document_id,
            "tracking",
            "NOT_EVALUABLE",
            reason="tracking contains no source-to-translation records",
            evidence={"coverage": 0.0},
        )
    ]


def _case_results(
    document_id: str,
    source_document: dict[str, Any],
    arm_document: dict[str, Any],
    target_texts: Sequence[str],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    fixed_assets = source_document.get("fixed_assets", [])
    for index, asset in enumerate(fixed_assets or []):
        if isinstance(asset, str):
            asset = {"text": asset}
        if not isinstance(asset, dict) or asset.get("kind") == "image":
            continue
        token = str(
            asset.get(
                "target", asset.get("text", asset.get("token", asset.get("source", "")))
            )
        )
        page_number = asset.get("target_page", asset.get("page"))
        text = (
            target_texts[int(page_number) - 1]
            if page_number and 0 < int(page_number) <= len(target_texts)
            else "\n".join(target_texts)
        )
        count = _count_literal(text, token)
        expected_count = int(asset.get("expected_count", 1))
        score = int(bool(token) and count >= expected_count)
        results.append(
            atomic_result(
                "conservation.fixed_asset_presence",
                document_id,
                str(asset.get("item_id", asset.get("id", f"fixed:{index + 1}"))),
                "SCORED",
                score,
                evidence={
                    "asset_kind": asset.get("kind", "header_footer_or_text"),
                    "target_count": count,
                    "expected_count": expected_count,
                    "numerator": score,
                    "denominator": 1,
                },
            )
        )
    placeholders = source_document.get(
        "formula_placeholders", source_document.get("placeholders", [])
    )
    if isinstance(placeholders, dict):
        placeholders = [
            {"item_id": key, "token": value} if isinstance(value, str) else {"item_id": key, **value}
            for key, value in placeholders.items()
        ]
    for index, case in enumerate(placeholders or []):
        if isinstance(case, str):
            case = {"token": case}
        token = str(case.get("target", case.get("token", case.get("source", ""))))
        page_number = case.get("target_page", case.get("page"))
        text = (
            target_texts[int(page_number) - 1]
            if page_number and 0 < int(page_number) <= len(target_texts)
            else "\n".join(target_texts)
        )
        count = _count_literal(text, token)
        score = int(bool(token) and count == 1)
        results.append(
            atomic_result(
                "conservation.formula_placeholder",
                document_id,
                str(case.get("item_id", case.get("id", index))),
                "SCORED",
                score,
                evidence={
                    "token_sha256": hashlib.sha256(token.encode("utf-8")).hexdigest(),
                    "target_count": count,
                    "numerator": score,
                    "denominator": 1,
                },
            )
        )
    if not placeholders:
        results.append(
            atomic_result(
                "conservation.formula_placeholder",
                document_id,
                "document",
                "N_A_NO_CASE",
                reason="source lock declares no formula or placeholder case",
            )
        )

    edges = source_document.get("reading_order", [])
    for index, edge in enumerate(edges or []):
        before = str(edge.get("target_before", edge.get("before", "")))
        after = str(edge.get("target_after", edge.get("after", "")))
        page_number = edge.get("target_page", edge.get("page"))
        text = (
            target_texts[int(page_number) - 1]
            if page_number and 0 < int(page_number) <= len(target_texts)
            else "\n".join(target_texts)
        )
        normalized = _normalized_text(text)
        before_token = _normalized_text(before)
        after_token = _normalized_text(after)
        before_positions = [match.start() for match in re.finditer(re.escape(before_token), normalized)] if before_token else []
        after_positions = [match.start() for match in re.finditer(re.escape(after_token), normalized)] if after_token else []
        if len(before_positions) != 1 or len(after_positions) != 1:
            results.append(
                atomic_result(
                    "conservation.reading_order",
                    document_id,
                    str(edge.get("item_id", edge.get("id", index))),
                    "NOT_EVALUABLE",
                    reason="target anchors are not uniquely identifiable",
                    evidence={
                        "before_matches": len(before_positions),
                        "after_matches": len(after_positions),
                    },
                )
            )
        else:
            score = int(before_positions[0] < after_positions[0])
            results.append(
                atomic_result(
                    "conservation.reading_order",
                    document_id,
                    str(edge.get("item_id", edge.get("id", index))),
                    "SCORED",
                    score,
                    evidence={"numerator": score, "denominator": 1},
                )
            )
    if not edges:
        results.append(
            atomic_result(
                "conservation.reading_order",
                document_id,
                "document",
                "N_A_NO_CASE",
                reason="source lock declares no determinable reading-order edge",
            )
        )

    grids = source_document.get("primary_grids", [])
    target_grids = arm_document.get("primary_grids", {})
    if isinstance(target_grids, list):
        target_grids = {
            str(value.get("item_id", value.get("page", index))): value
            for index, value in enumerate(target_grids)
            if isinstance(value, dict)
        }
    for index, source_grid in enumerate(grids or []):
        item_id = str(source_grid.get("item_id", source_grid.get("page", index)))
        target_grid = target_grids.get(item_id) if isinstance(target_grids, dict) else None
        if not isinstance(target_grid, dict):
            results.append(
                atomic_result(
                    "layout.primary_grid_preservation",
                    document_id,
                    item_id,
                    "NOT_EVALUABLE",
                    reason="target primary grid is absent or not uniquely adjudicated",
                )
            )
            continue
        compared = primary_grid_preservation(source_grid, target_grid)
        if compared is None:
            results.append(
                atomic_result(
                    "layout.primary_grid_preservation",
                    document_id,
                    item_id,
                    "NOT_EVALUABLE",
                    reason="primary grid cannot be uniquely determined",
                )
            )
        else:
            score, evidence = compared
            evidence.update({"numerator": score, "denominator": 1})
            results.append(
                atomic_result(
                    "layout.primary_grid_preservation",
                    document_id,
                    item_id,
                    "SCORED",
                    score,
                    evidence=evidence,
                )
            )
    if not grids:
        results.append(
            atomic_result(
                "layout.primary_grid_preservation",
                document_id,
                "document",
                "N_A_NO_CASE",
                reason="source lock declares no unique primary-grid case",
            )
        )
    return results


def evaluate_pdf_pair(
    document_id: str,
    source_path: Path,
    target_path: Path,
    source_document: dict[str, Any],
    arm_document: dict[str, Any],
    arm_base: Path,
) -> list[dict[str, Any]]:
    pymupdf = _pymupdf()
    results: list[dict[str, Any]] = []
    source_pdf = pymupdf.open(source_path)
    target_pdf = pymupdf.open(target_path)
    try:
        source_pages = len(source_pdf)
        target_pages = len(target_pdf)
        page_count_score = int(source_pages == target_pages)
        results.append(
            atomic_result(
                "conservation.page_count",
                document_id,
                "document",
                "SCORED",
                page_count_score,
                evidence={
                    "source_pages": source_pages,
                    "target_pages": target_pages,
                    "numerator": page_count_score,
                    "denominator": 1,
                },
            )
        )
        for page_index in range(target_pages):
            item_id = f"page:{page_index + 1}"
            target_page = target_pdf[page_index]
            target_blocks = _text_blocks(target_page)
            boxes = [block["bbox"] for block in target_blocks]
            width, height = _page_size(target_page)
            overlap = directed_overlap_mean(boxes)
            if overlap is None:
                results.append(
                    atomic_result(
                        "layout.overlap",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="target page has no eligible text box",
                        evidence={"eligible_boxes": 0},
                    )
                )
            else:
                results.append(
                    atomic_result(
                        "layout.overlap",
                        document_id,
                        item_id,
                        "SCORED",
                        overlap,
                        evidence={"eligible_boxes": len(boxes)},
                    )
                )
            alignment = alignment_mean(boxes, width, height)
            if alignment is None:
                results.append(
                    atomic_result(
                        "layout.alignment",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="alignment requires at least two eligible boxes",
                        evidence={"eligible_boxes": len(boxes)},
                    )
                )
            else:
                results.append(
                    atomic_result(
                        "layout.alignment",
                        document_id,
                        item_id,
                        "SCORED",
                        alignment,
                        evidence={"eligible_boxes": len(boxes)},
                    )
                )

            raw_text, visible, valid_boxes = _raw_characters(target_page)
            damaged = sum(_damaged_character(character) for character in raw_text)
            damaged_ratio = damaged / visible if visible else None
            searchable = int(visible > 0 and damaged_ratio is not None and damaged_ratio <= 0.01)
            results.append(
                atomic_result(
                    "text_layer.searchable",
                    document_id,
                    item_id,
                    "SCORED",
                    searchable,
                    evidence={
                        "visible_unicode_characters": visible,
                        "damaged_characters": damaged,
                        "damaged_ratio": damaged_ratio,
                        "numerator": searchable,
                        "denominator": 1,
                    },
                )
            )
            selectable_ratio = valid_boxes / visible if visible else None
            if selectable_ratio is None:
                results.append(
                    atomic_result(
                        "text_layer.selectable",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="target page has no visible character denominator",
                        evidence={"visible_unicode_characters": 0},
                    )
                )
            else:
                selectable = int(selectable_ratio >= 0.95)
                results.append(
                    atomic_result(
                        "text_layer.selectable",
                        document_id,
                        item_id,
                        "SCORED",
                        selectable,
                        evidence={
                            "valid_character_boxes": valid_boxes,
                            "visible_unicode_characters": visible,
                            "selectable_ratio": selectable_ratio,
                            "numerator": selectable,
                            "denominator": 1,
                        },
                    )
                )

            if page_index >= source_pages:
                for metric in (
                    "conservation.page_dimensions",
                    "defects.final_deterministic_census",
                ):
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            item_id,
                            "NOT_EVALUABLE",
                            reason="source page counterpart is absent",
                        )
                    )
                continue
            source_page = source_pdf[page_index]
            dimension_score, dimension_evidence = _same_page_geometry(
                source_page, target_page
            )
            results.append(
                atomic_result(
                    "conservation.page_dimensions",
                    document_id,
                    item_id,
                    "SCORED",
                    dimension_score,
                    evidence=dimension_evidence,
                )
            )
            census = deterministic_defect_census(
                source_page,
                target_page,
                str(source_document.get("source_lang", "")),
            )
            results.append(
                atomic_result(
                    "defects.final_deterministic_census",
                    document_id,
                    item_id,
                    "SCORED",
                    sum(census.values()),
                    evidence={"counts": census},
                )
            )

            source_images = _image_records(source_page)
            target_images = _image_records(target_page)
            matches = match_identical_images(source_images, target_images)
            if not source_images:
                for metric in (
                    "layout.fixed_image_iou",
                    "layout.fixed_asset_position",
                    "conservation.fixed_asset_presence",
                ):
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            f"{item_id}:images",
                            "N_A_NO_CASE",
                            reason="source page has no fixed image",
                        )
                    )
            for source_index, target_index, iou in matches:
                image_item = f"{item_id}:image:{source_index + 1}"
                present = int(target_index is not None)
                results.append(
                    atomic_result(
                        "conservation.fixed_asset_presence",
                        document_id,
                        image_item,
                        "SCORED",
                        present,
                        evidence={"numerator": present, "denominator": 1},
                    )
                )
                results.append(
                    atomic_result(
                        "layout.fixed_image_iou",
                        document_id,
                        image_item,
                        "SCORED",
                        iou,
                        evidence={"pixel_identity_match": bool(present)},
                    )
                )
                if target_index is None:
                    results.append(
                        atomic_result(
                            "layout.fixed_asset_position",
                            document_id,
                            image_item,
                            "SCORED",
                            0,
                            reason="pixel-identical target asset is absent",
                            evidence={"numerator": 0, "denominator": 1},
                        )
                    )
                else:
                    position_score, drift = fixed_asset_position(
                        source_images[source_index]["bbox"],
                        target_images[target_index]["bbox"],
                        _page_size(source_page),
                        _page_size(target_page),
                    )
                    results.append(
                        atomic_result(
                            "layout.fixed_asset_position",
                            document_id,
                            image_item,
                            "SCORED",
                            position_score,
                            evidence={
                                "normalized_drift": drift,
                                "threshold": 0.005,
                                "numerator": position_score,
                                "denominator": 1,
                            },
                        )
                    )

        for page_index in range(target_pages, source_pages):
            item_id = f"page:{page_index + 1}"
            source_page = source_pdf[page_index]
            results.append(
                atomic_result(
                    "conservation.page_dimensions",
                    document_id,
                    item_id,
                    "SCORED",
                    0,
                    reason="target page counterpart is absent",
                    evidence={"numerator": 0, "denominator": 1},
                )
            )
            results.append(
                atomic_result(
                    "defects.final_deterministic_census",
                    document_id,
                    item_id,
                    "NOT_EVALUABLE",
                    reason="target page counterpart is absent",
                )
            )
            source_images = _image_records(source_page)
            if not source_images:
                for metric in (
                    "layout.fixed_image_iou",
                    "layout.fixed_asset_position",
                    "conservation.fixed_asset_presence",
                ):
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            f"{item_id}:images",
                            "N_A_NO_CASE",
                            reason="source page has no fixed image",
                        )
                    )
            for source_index in range(len(source_images)):
                image_item = f"{item_id}:image:{source_index + 1}"
                for metric in (
                    "layout.fixed_image_iou",
                    "layout.fixed_asset_position",
                    "conservation.fixed_asset_presence",
                ):
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            image_item,
                            "SCORED",
                            0,
                            reason="target page counterpart is absent",
                            evidence={"numerator": 0, "denominator": 1},
                        )
                    )

        tracking = _tracking_payload(arm_document, arm_base)
        results.extend(_translation_tracking_results(document_id, tracking))
        results.extend(
            _case_results(
                document_id,
                source_document,
                arm_document,
                _page_texts(target_pdf),
            )
        )
    finally:
        target_pdf.close()
        source_pdf.close()
    return results


def evaluate_pdf_manifests(
    source_manifest_path: Path, arm_manifest_path: Path
) -> list[dict[str, Any]]:
    source_payload = _read_json(source_manifest_path)
    arm_payload = _read_json(arm_manifest_path)
    if arm_payload.get("arm", "gpt4o_terms") != "gpt4o_terms":
        raise ValueError("arm manifest must declare arm=gpt4o_terms")
    source_documents = _documents(source_payload)
    arm_documents = {_document_id(item): item for item in _documents(arm_payload)}
    results: list[dict[str, Any]] = []
    for source_document in source_documents:
        document_id = _document_id(source_document)
        arm_document = arm_documents.get(document_id)
        if arm_document is None:
            results.append(
                atomic_result(
                    "conservation.page_count",
                    document_id,
                    "document",
                    "RUNTIME_FAILED",
                    reason="arm manifest has no matching document",
                )
            )
            continue
        source_value = _pdf_path(source_document, source=True)
        target_value = _pdf_path(arm_document, source=False)
        if source_value is None or target_value is None:
            results.append(
                atomic_result(
                    "conservation.page_count",
                    document_id,
                    "document",
                    "RUNTIME_FAILED",
                    reason="source_pdf or target_pdf is absent from manifests",
                )
            )
            continue
        try:
            document_results = evaluate_pdf_pair(
                document_id,
                _resolve_path(source_value, source_manifest_path.parent),
                _resolve_path(target_value, arm_manifest_path.parent),
                source_document,
                arm_document,
                arm_manifest_path.parent,
            )
            direction = source_document.get("direction")
            if (
                direction is None
                and source_document.get("source_lang")
                and source_document.get("target_lang")
            ):
                direction = f"{source_document['source_lang']}->{source_document['target_lang']}"
            for result in document_results:
                if direction is not None:
                    result["evidence"].setdefault("direction", str(direction))
            results.extend(document_results)
        except Exception as error:
            results.append(
                atomic_result(
                    "pdf.runtime",
                    document_id,
                    "document",
                    "RUNTIME_FAILED",
                    reason=f"{type(error).__name__}: {error}",
                )
            )
    return results


def extract_pdf_text_pages(path: Path) -> list[str]:
    pymupdf = _pymupdf()
    document = pymupdf.open(path)
    try:
        return _page_texts(document)
    finally:
        document.close()


__all__ = [
    "alignment_mean",
    "directed_overlap_mean",
    "evaluate_pdf_manifests",
    "extract_pdf_text_pages",
    "fixed_asset_position",
    "intersection_area",
    "match_identical_images",
    "primary_grid_preservation",
    "rect_area",
    "rectangle_iou",
]

"""Build small per-document review packets from evaluator results."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

from . import ARM
from .aggregate import load_result_files


def build_review_packets(result_paths: list[Path], output_dir: Path) -> dict[str, Any]:
    records = load_result_files(result_paths)
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for record in records:
        grouped[record["document_id"]].append(record)
    output_dir.mkdir(parents=True, exist_ok=True)
    packets: list[dict[str, Any]] = []
    for document_id, values in sorted(grouped.items()):
        filename = f"{document_id}.review-packet.json"
        payload = {
            "schema_version": 1,
            "arm": ARM,
            "document_id": document_id,
            "items": values,
        }
        (output_dir / filename).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        packets.append(
            {"document_id": document_id, "path": filename, "items": len(values)}
        )
    index = {"schema_version": 1, "arm": ARM, "packets": packets}
    (output_dir / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return index


__all__ = ["build_review_packets"]

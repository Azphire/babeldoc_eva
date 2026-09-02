"""Offline smoke for the GPT-4o-mini rebaseline controller."""

from __future__ import annotations

import tempfile
from pathlib import Path

from . import read_json
from . import write_json
from .packets import build_packets
from .rebaseline_all import MODEL
from .rebaseline_all import _aggregate_paired
from .rebaseline_all import _sync_batch_manifest
from .term_audit import normalize_observed


def _translation_manifest(sample_ids: list[str], direction: str) -> dict:
    return {
        "schema_version": 1,
        "model": MODEL,
        "samples": [
            {
                "sample_id": sample_id,
                "direction": direction,
                "source_sha256": f"source-{sample_id}",
                "glossary_sha256": None,
                "model": MODEL,
                "argv_redacted": ["--openai-model", MODEL],
                "started": False,
                "process_start_count": 0,
                "exit_code": None,
                "terminal_status": None,
                "output_pdf": None,
                "output_pdf_sha256": None,
                "page_count": None,
                "working_sidecars": [],
            }
            for sample_id in sample_ids
        ],
    }


def test_rebaseline_offline_smoke() -> None:
    smoke_parent = Path.cwd() / "tmp"
    smoke_parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=smoke_parent) as temporary:
        root = Path(temporary)
        manifests = {
            "T5": _translation_manifest([f"t5-{index}" for index in range(12)], "en->zh"),
            "NEA": _translation_manifest(["nea"], "EN_TO_ZH"),
            "NUCLEAR": _translation_manifest(["nuclear"], "ZH_TO_EN"),
        }
        for batch, payload in manifests.items():
            write_json(root / "translations" / batch / "run_manifest.json", payload)
        batch = _sync_batch_manifest(root)
        assert len(batch["documents"]) == 14
        assert {value["model"] for value in batch["documents"]} == {MODEL}

        packet_root = root / "packets"
        manifest = {
            "schema_version": 1,
            "run_id": "smoke",
            "arm_id": "smoke",
            "documents": [
                {
                    "sample_id": "nuclear",
                    "direction": "zh-en",
                    "source_pdf": "missing-source.pdf",
                    "target_pdf": "missing-target.pdf",
                    "target_pages": 2,
                }
            ],
        }
        trace = {
            "chain_metrics.json": [{"document_id": "nuclear", "items": []}],
            "classification_metrics.json": [
                {
                    "document_id": "nuclear",
                    "review_set": [{"source_ref": "ref-1"}],
                }
            ],
            "decision_compliance.json": [{"document_id": "nuclear", "rows": []}],
            "typography_metrics.json": [
                {
                    "document_id": "nuclear",
                    "page_kind_decisions": [],
                    "titles": [],
                    "toc_elements": [],
                }
            ],
            "drop_cap_metrics.json": [{"document_id": "nuclear", "items": []}],
            "repair_metrics.json": [{"document_id": "nuclear", "review_set": []}],
        }
        summary = build_packets(manifest, trace, packet_root, exclude_vlm=True)
        assert summary["task_count"] == 0
        assert not list(packet_root.rglob("*.png"))
        assert not list((packet_root / "agent_proxy/packets").rglob("*.json"))
        metric_rows = read_json(packet_root / "agent_proxy/metric_rows.json")
        assert metric_rows["atomic_results"]
        assert {
            value["status"] for value in metric_rows["atomic_results"]
        } == {"N_A_EXCLUDED_BY_PLAN"}

        assert normalize_observed("核燃料循环", "ZH_TO_EN") == "核燃料循环"
        paired = [
            {
                "document_id": document,
                "direction": "ZH_TO_EN",
                "metric_id": "metric",
                "unit": "item",
                "item_id": str(index),
                "project_value": project,
                "baseline_value": baseline,
                "higher_is_better": True,
            }
            for index, (document, project, baseline) in enumerate(
                (("a", 1.0, 0.0), ("a", 1.0, 0.0), ("b", 0.0, 1.0))
            )
        ]
        direction_rows = _aggregate_paired(paired, ("direction",))
        assert len(direction_rows) == 1
        assert direction_rows[0]["project_score"] == 2 / 3
        assert direction_rows[0]["baseline_score"] == 1 / 3


def main() -> int:
    test_rebaseline_offline_smoke()
    print("rebaseline offline smoke PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

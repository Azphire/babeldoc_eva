"""One small offline smoke for T5 zero-chain, reuse, and detailed-report rules."""

from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

from evaluation.e01.aggregate import aggregate_results

from . import atomic_result
from . import write_json
from . import write_jsonl
from .baseline_seam_mqm import _runtime_expectations
from .baseline_seam_mqm import chain_fingerprint
from .baseline_seam_mqm import select_reuse_candidate
from .mqm_input import build_judge_input
from .mqm_report import _section
from .t5_report import build_page_rows


def _page_detail_smoke() -> None:
    with TemporaryDirectory() as raw_root:
        root = Path(raw_root)
        documents = []
        atomic = []
        blind: dict[str, dict[str, object]] = {}
        adjudicated = []
        reviewers = []
        for index, document_id in enumerate(("with-chain", "zero-chain"), 1):
            documents.append(
                {
                    "sample_id": document_id,
                    "target_pages": 1,
                    "source_page_sizes": [[100.0, 200.0]],
                    "target_page_sizes": [[100.0, 200.0]],
                }
            )
            for metric_id, value in (
                ("layout.reference_free_overlap", 0.01 * index),
                ("layout.reference_free_alignment", 0.02 * index),
                ("text_layer.searchable", 1),
                ("text_layer.selectable", 1),
                ("defects.final_deterministic_census", 0),
            ):
                atomic.append(
                    atomic_result(
                        metric_id,
                        "project_T5",
                        document_id,
                        "page:1",
                        "SCORED",
                        value,
                    )
                )
            packet_id = f"PAGE-{index}"
            blind[packet_id] = {"document_id": document_id, "page": 1}
            answer = {
                "status": "SCORED",
                "layout_quality": 4,
                "defects": {
                    "abnormal_whitespace": False,
                    "fragments": False,
                    "overflow": False,
                    "overlap": False,
                },
                "rationale": "visible page is intact",
            }
            adjudicated.append(
                {
                    "packet_id": packet_id,
                    "family": "page_visual",
                    "status": "SCORED",
                    "reviewer_roles": ["A", "B"],
                    "resolution": "mean_or_agreement",
                    "answer": answer,
                }
            )
            reviewers.append({"packet_id": packet_id, **answer})
        write_json(root / "input_manifest.json", {"documents": documents})
        write_jsonl(root / "common/item_results.jsonl", atomic)
        write_json(root / "agent_proxy/blind_map.json", {"items": blind})
        write_jsonl(root / "agent_proxy/adjudicated.jsonl", adjudicated)
        for role in ("A", "B"):
            write_json(
                root / f"agent_proxy/raw/reviewer_{role}.json",
                {"items": reviewers},
            )
        rows = build_page_rows(root)
        assert [(row["document_id"], row["page"]) for row in rows] == [
            ("with-chain", 1),
            ("zero-chain", 1),
        ]


def run_smoke() -> None:
    _page_detail_smoke()
    no_chain = atomic_result(
        "automated_mqm.runtime",
        "project_T5",
        "zero-chain",
        "document",
        "N_A_NO_CHAIN",
        reason="document has no joint_success chain",
    )
    assert no_chain["status"] == "N_A_NO_CHAIN" and no_chain["value"] is None
    no_chain_aggregate = aggregate_results([no_chain])
    assert all(value["eligible"] == 0 for value in no_chain_aggregate)
    manifest = {
        "documents": [
            {
                "sample_id": "with-chain",
                "trace_expectations": {"chain": {"chains": 1, "members": 2}},
            },
            {
                "sample_id": "zero-chain",
                "trace_expectations": {"chain": {"chains": 0, "members": 0}},
            },
        ]
    }
    chain = {
        "chain_id": "c1",
        "outcome": "joint_success",
        "boundary_kinds": ["column"],
        "source_refs": ["p1#1", "p1#2"],
        "source_members": [
            {"role": "member_1", "source_ref": "p1#1", "text": "alpha"},
            {"role": "member_2", "source_ref": "p1#2", "text": "beta"},
        ],
        "target_members": [
            {"role": "member_1", "text": "甲", "candidates": []},
            {"role": "member_2", "text": "乙", "candidates": []},
        ],
    }
    expectations, chains = _runtime_expectations(
        manifest,
        {
            "documents": [
                {"document_id": "with-chain", "items": [chain]},
                {"document_id": "zero-chain", "items": []},
            ]
        },
    )
    assert set(expectations) == {"with-chain", "zero-chain"}
    assert expectations["zero-chain"] == {"chains": 0, "members": 0}
    assert len(chains) == 1  # Only the non-zero-chain document creates an MQM packet.

    packet = {
        "schema_version": 1,
        "packet_id": "T5-MQM-smoke",
        "family": "positive_seam_mqm",
        "boundary_kind": "column",
        "source_language": "en",
        "target_language": "zh",
        "source_members": chain["source_members"],
        "target_members": chain["target_members"],
    }
    judge = build_judge_input(packet)
    fingerprint = chain_fingerprint(
        "with-chain", "column", chain["source_refs"], judge["source_text"]
    )
    reordered = chain_fingerprint(
        "with-chain",
        "column",
        list(reversed(chain["source_refs"])),
        "beta alpha",
    )
    assert fingerprint != reordered
    reusable = {
        "joined_target_hash": "same-target",
        "provenance_match": True,
        "schema_valid": True,
    }
    assert select_reuse_candidate([reusable], "same-target") is reusable
    assert select_reuse_candidate([reusable], "changed-target") is None
    historical_chains = {("with-chain", "c1", fingerprint)}
    changed_status = (
        "CHANGED"
        if any(
            document_id == "with-chain"
            and chain_id == "c1"
            and historical_fingerprint != reordered
            for document_id, chain_id, historical_fingerprint in historical_chains
        )
        else "NEW"
    )
    assert changed_status == "CHANGED"

    result = {
        "terminal_status": "SCORED",
        "adequacy": 4,
        "fluency": 4,
        "coherence": 4,
        "penalty": 0,
        "omission": False,
        "duplication": False,
        "boundary_break": False,
        "errors": [],
    }
    detail = _section(
        "with-chain",
        "c1",
        "column",
        chain["source_refs"],
        judge,
        result,
        {"prompt_sha256": "prompt", "model": "model"},
    )
    for marker in (
        judge["source_text"],
        judge["translation_text"],
        "adequacy=4",
        "fluency=4",
        "coherence=4",
        "penalty=0",
    ):
        assert marker in detail


if __name__ == "__main__":
    run_smoke()
    print("T5_SMOKE_PASS")

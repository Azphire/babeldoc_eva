from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from evaluation.harness.baseline_seam_mqm import _flatten_tracking
from evaluation.harness.baseline_seam_mqm import _make_baseline_packet
from evaluation.harness.baseline_seam_mqm import _match_member
from evaluation.harness.baseline_seam_mqm import _paired_rows
from evaluation.harness.baseline_seam_mqm import _runtime_expectations
from evaluation.harness.baseline_seam_mqm import _summarize_paired
from evaluation.harness.mqm_input import build_judge_input
from evaluation.harness.mqm_report import _section
from evaluation.harness.packets import build_packets
from evaluation.profiles.project_t4 import discover as discover_project_t4


class BaselineSeamMqmSmokeTests(unittest.TestCase):
    def test_mapping_packets_ambiguity_and_paired_means(self) -> None:
        tracking = {
            "page": [
                {
                    "paragraph": [
                        {"input": "A two-member", "output": "甲"},
                        {"input": "chain", "output": "乙"},
                    ]
                },
                {
                    "paragraph": [
                        {"input": "A three-member", "output": "丙"},
                        {"input": "middle", "output": "丁"},
                        {"input": "chain", "output": "戊"},
                    ]
                },
            ],
            "cross_page": [],
            "cross_column": [],
        }
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "tracking.json"
            path.write_text(json.dumps(tracking, ensure_ascii=False), encoding="utf-8")
            records = _flatten_tracking(json.loads(path.read_text(encoding="utf-8")))

        two_member = (("p1#1", "A two-member", "甲"), ("p1#2", "chain", "乙"))
        three_member = (
            ("p2#1", "A three-member", "丙"),
            ("p2#2", "middle", "丁"),
            ("p2#3", "chain", "戊"),
        )
        for source_ref, source, expected_target in (*two_member, *three_member):
            page = int(source_ref.split("#", 1)[0][1:])
            record, method, reason = _match_member(
                records,
                baseline_page=page,
                baseline_source_ref=source_ref,
                source_text=source,
            )
            self.assertIsNone(reason)
            self.assertEqual(method, "source_ref_exact")
            self.assertEqual(record["output"], expected_target)

        ambiguous = records + [
            {
                "group": "cross_column",
                "page": 9,
                "physical_page": 1,
                "index": 1,
                "source_ref": None,
                "source_text": "Ambiguous",
                "output": "一",
                "normalized_source": "Ambiguous",
            },
            {
                "group": "cross_column",
                "page": 10,
                "physical_page": 1,
                "index": 1,
                "source_ref": None,
                "source_text": "Ambiguous",
                "output": "二",
                "normalized_source": "Ambiguous",
            },
        ]
        record, method, reason = _match_member(
            ambiguous,
            baseline_page=1,
            baseline_source_ref="p1#99",
            source_text="Ambiguous",
        )
        self.assertIsNone(record)
        self.assertIsNone(method)
        self.assertIn("ambiguous", reason)

        t3_packet = {
            "schema_version": 1,
            "packet_id": "T3-MQM-fixture",
            "family": "positive_seam_mqm",
            "boundary_kind": "column",
            "source_language": "en",
            "target_language": "zh",
            "source_members": [
                {"role": "member_1", "text": "A three-member"},
                {"role": "member_2", "text": "middle"},
                {"role": "member_3", "text": "chain"},
            ],
            "target_members": [
                {"role": "member_1", "text": "T3-1", "candidates": []},
                {"role": "member_2", "text": "T3-2", "candidates": []},
                {"role": "member_3", "text": "T3-3", "candidates": []},
            ],
        }
        baseline_packet = _make_baseline_packet(
            t3_packet,
            {"member_1": "丙", "member_2": "丁", "member_3": "戊"},
        )
        self.assertTrue(baseline_packet["packet_id"].startswith("BASE-T3-MQM-"))
        self.assertEqual(baseline_packet["source_members"], t3_packet["source_members"])
        self.assertEqual(baseline_packet["boundary_kind"], t3_packet["boundary_kind"])
        self.assertEqual(
            [value["text"] for value in baseline_packet["target_members"]],
            ["丙", "丁", "戊"],
        )

        bindings = [
            {
                "document_id": "doc",
                "chain_id": "chain-2",
                "boundary_kind": "page",
                "member_count": 2,
                "baseline_packet_id": "base-2",
                "t3_packet_id": "t3-2",
            },
            {
                "document_id": "doc",
                "chain_id": "chain-3",
                "boundary_kind": "column",
                "member_count": 3,
                "baseline_packet_id": "base-3",
                "t3_packet_id": "t3-3",
            },
        ]

        def score(value: int, penalty: int, error: bool) -> dict[str, object]:
            return {
                "adequacy": value,
                "fluency": value,
                "coherence": value,
                "penalty": penalty,
                "omission": error,
                "duplication": error,
                "boundary_break": error,
            }

        baseline_results = {"base-2": score(2, 5, True), "base-3": score(3, 4, True)}
        t3_results = {"t3-2": score(3, 3, False), "t3-3": score(4, 2, False)}
        paired = _paired_rows(bindings, baseline_results, t3_results)
        self.assertEqual(paired[0]["delta_adequacy"], 1)
        self.assertEqual(paired[0]["delta_penalty"], -2)
        self.assertEqual(paired[0]["delta_omission"], -1)
        overall = next(
            value
            for value in _summarize_paired(paired)
            if value["document_id"] == "ALL"
        )
        self.assertEqual(overall["metrics"]["adequacy"]["baseline_mean"], 2.5)
        self.assertEqual(overall["metrics"]["adequacy"]["t3_mean"], 3.5)
        self.assertEqual(overall["verdict"], "T3_BETTER")

    def test_project_t4_discovery_languages_dynamic_universe_and_report(self) -> None:
        import pymupdf

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / ".git").mkdir()
            input_dir = root / "examples/ci/output_T4"
            specifications = (
                ("alpha-en", "zh", 1),
                ("beta-en", "zh", 1),
                ("gamma-zh", "en", 1),
                ("skip-one-en", "zh", 0),
                ("skip-two-en", "zh", 0),
            )
            for sample_id, target_language, chain_count in specifications:
                sample_root = input_dir / sample_id
                work = sample_root / "work" / sample_id
                work.mkdir(parents=True)
                for path in (
                    work / "input.pdf",
                    sample_root
                    / f"{sample_id}.no_watermark.{target_language}.mono.pdf",
                ):
                    document = pymupdf.open()
                    page = document.new_page()
                    page.insert_text((72, 72), f"fixture {sample_id}")
                    document.save(path)
                    document.close()
                (input_dir / f"{sample_id}.decisions.json").write_text(
                    json.dumps({"terms": {}, "page_kinds": {}, "drop_caps": {}}),
                    encoding="utf-8",
                )
                (work / "translate_tracking.json").write_text(
                    json.dumps({"page": [], "cross_page": [], "cross_column": []}),
                    encoding="utf-8",
                )
                chains = [
                    {
                        "chain_id": f"chain-{sample_id}",
                        "canonical_chain_id": f"chain-{sample_id}",
                        "outcome": "joint_success",
                        "ordered_source_refs": ["p1#1", "p1#2"],
                        "ordered_fragments": ["甲", "乙"]
                        if target_language == "zh"
                        else ["one", "two"],
                    }
                    for _ in range(chain_count)
                ]
                (work / "chain_translation.report.json").write_text(
                    json.dumps({"language": target_language, "chains": chains}),
                    encoding="utf-8",
                )
                final_name = f"{sample_id}.no_watermark.{target_language}.mono.pdf"
                (work / "minimal_run.report.json").write_text(
                    json.dumps(
                        {
                            "status": "complete",
                            "completed": True,
                            "translation_performed": True,
                            "output": {"no_watermark_mono": str(sample_root / final_name)},
                        }
                    ),
                    encoding="utf-8",
                )

            manifest = discover_project_t4(input_dir, root, "project_T4")
            self.assertEqual(manifest["discovered_documents"], 5)
            self.assertEqual(len(manifest["documents"]), 3)
            self.assertEqual(len(manifest["excluded_documents"]), 2)
            self.assertTrue(
                all(value.get("source_sha256") for value in manifest["documents"])
            )
            self.assertTrue(
                all(value.get("decisions_sha256") for value in manifest["documents"])
            )

            chain_documents = []
            for document in manifest["documents"]:
                source_language, target_language = document["direction"].split("-", 1)
                item = {
                    "chain_id": f"chain-{document['sample_id']}",
                    "boundary_kinds": ["page"],
                    "outcome": "joint_success",
                    "source_members": [
                        {"role": "member_1", "source_ref": "p1#1", "text": "left"},
                        {"role": "member_2", "source_ref": "p1#2", "text": "right"},
                    ],
                    "target_members": [
                        {"role": "member_1", "text": "甲" if target_language == "zh" else "one", "candidates": []},
                        {"role": "member_2", "text": "乙" if target_language == "zh" else "two", "candidates": []},
                    ],
                }
                chain_documents.append(
                    {"document_id": document["sample_id"], "items": [item]}
                )
            chain_payload = {"documents": chain_documents}
            expectations, chains = _runtime_expectations(manifest, chain_payload)
            self.assertEqual(len(expectations), 3)
            self.assertEqual(len(chains), 3)
            self.assertEqual(sum(value["members"] for value in expectations.values()), 6)

            empty_documents = [
                {"document_id": value["sample_id"]} for value in manifest["documents"]
            ]
            trace_outputs = {
                "chain_metrics.json": chain_documents,
                "classification_metrics.json": [
                    {**value, "review_set": []} for value in empty_documents
                ],
                "decision_compliance.json": [
                    {**value, "rows": []} for value in empty_documents
                ],
                "typography_metrics.json": [
                    {**value, "page_kind_decisions": [], "titles": [], "toc_elements": []}
                    for value in empty_documents
                ],
                "drop_cap_metrics.json": [
                    {**value, "items": []} for value in empty_documents
                ],
                "repair_metrics.json": [
                    {**value, "review_set": []} for value in empty_documents
                ],
            }
            run_dir = root / "evaluation/runs/project_T4"
            run_dir.mkdir(parents=True)
            summary = build_packets(manifest, trace_outputs, run_dir)
            self.assertEqual(summary["automated_packets"], 3)
            packets = [
                json.loads(value.read_text(encoding="utf-8"))
                for value in (run_dir / "automated_judge/packets").glob("*.json")
            ]
            self.assertEqual(
                {(value["source_language"], value["target_language"]) for value in packets},
                {("en", "zh"), ("zh", "en")},
            )
            self.assertTrue(all(value["packet_id"].startswith("T4-MQM-") for value in packets))

            arm_packet = next(value for value in packets if value["target_language"] == "en")
            baseline_packet = _make_baseline_packet(
                arm_packet, {"member_1": "first", "member_2": "second"}, "project_T4"
            )
            self.assertTrue(baseline_packet["packet_id"].startswith("BASE-T4-MQM-"))
            self.assertEqual(
                build_judge_input(arm_packet)["source_text"],
                build_judge_input(baseline_packet)["source_text"],
            )
            result = {
                "adequacy": 4,
                "fluency": 4,
                "coherence": 4,
                "penalty": 0,
                "omission": False,
                "duplication": False,
                "boundary_break": False,
                "errors": [],
            }
            rendered = _section(
                "gamma-zh",
                "chain-gamma-zh",
                "page",
                ["p1#1", "p1#2"],
                build_judge_input(arm_packet),
                result,
            )
            for marker in (
                "原文：",
                "拼接译文：",
                "adequacy=4",
                "penalty=0",
                "omission=false",
                "duplication=false",
                "boundary_break=false",
                "错误：",
                "none",
            ):
                self.assertIn(marker, rendered)


if __name__ == "__main__":
    unittest.main()

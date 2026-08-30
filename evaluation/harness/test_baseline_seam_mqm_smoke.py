from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from evaluation.harness.baseline_seam_mqm import _flatten_tracking
from evaluation.harness.baseline_seam_mqm import _make_baseline_packet
from evaluation.harness.baseline_seam_mqm import _match_member
from evaluation.harness.baseline_seam_mqm import _paired_rows
from evaluation.harness.baseline_seam_mqm import _summarize_paired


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


if __name__ == "__main__":
    unittest.main()

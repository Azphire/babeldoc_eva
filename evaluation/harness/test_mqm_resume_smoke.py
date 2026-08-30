from __future__ import annotations

import unittest
from copy import deepcopy

from evaluation.harness.cli import _parser
from evaluation.harness.mqm import _reset_incomplete_items


class MqmResumeSmokeTests(unittest.TestCase):
    def test_rerun_incomplete_preserves_scored_and_resets_failure(self) -> None:
        scored = {
            "packet_id": "scored",
            "packet_sha256": "a" * 64,
            "started": True,
            "request_id": "request-scored",
            "response_path": "automated_judge/raw/scored.json",
            "usage": {"total_tokens": 42},
            "terminal_status": "SCORED",
        }
        failed = {
            "packet_id": "failed",
            "packet_sha256": "b" * 64,
            "started": True,
            "request_id": "request-failed",
            "response_path": "automated_judge/raw/failed.json",
            "usage": {"total_tokens": 1},
            "terminal_status": "SUBMISSION_AMBIGUOUS",
            "failure_type": "NETWORK_OR_TIMEOUT",
        }
        ledger = {"response_lock": {"locked": True}, "items": [scored, failed]}
        scored_before = deepcopy(scored)

        args = _parser().parse_args(
            [
                "automated-mqm",
                "--run",
                "temporary-run",
                "--model",
                "gpt-4o",
                "--rerun-incomplete",
            ]
        )
        reset_count = _reset_incomplete_items(ledger)

        self.assertTrue(args.rerun_incomplete)
        self.assertEqual(reset_count, 1)
        self.assertEqual(ledger["items"][0], scored_before)
        self.assertEqual(
            ledger["items"][1],
            {
                "packet_id": "failed",
                "packet_sha256": "b" * 64,
                "started": False,
                "request_id": None,
                "response_path": None,
                "usage": None,
                "terminal_status": None,
            },
        )


if __name__ == "__main__":
    unittest.main()

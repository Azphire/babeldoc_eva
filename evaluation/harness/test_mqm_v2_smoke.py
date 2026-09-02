from __future__ import annotations

import json
import unittest

from evaluation.e01.mqm import validate_score
from evaluation.harness.cli import _parser
from evaluation.harness.mqm import create_completion
from evaluation.harness.mqm import model_parameters
from evaluation.harness.mqm import validate_score_v2
from evaluation.harness.mqm_input import build_judge_input
from evaluation.harness.mqm_input import join_members


def _score(**overrides: object) -> dict[str, object]:
    value: dict[str, object] = {
        "adequacy": 4,
        "fluency": 4,
        "coherence": 4,
        "omission": False,
        "duplication": False,
        "boundary_break": False,
        "errors": [],
    }
    value.update(overrides)
    return value


class _Completions:
    def __init__(self) -> None:
        self.kwargs: dict[str, object] | None = None

    def create(self, **kwargs: object) -> object:
        self.kwargs = kwargs
        return object()


class _Client:
    def __init__(self) -> None:
        self.chat = type("Chat", (), {})()
        self.chat.completions = _Completions()


class MqmV2SmokeTests(unittest.TestCase):
    def test_join_members_language_boundaries_and_order(self) -> None:
        self.assertEqual(
            join_members([{"text": " 你好 "}, {"text": " 世界 "}], "zh"),
            "你好世界",
        )
        self.assertEqual(
            join_members([{"text": "版本A"}, {"text": "B2"}], "zh-CN"),
            "版本A B2",
        )
        self.assertEqual(
            join_members([{"text": "Hello"}, {"text": ", world"}], "en"),
            "Hello, world",
        )
        self.assertEqual(
            join_members(
                [{"text": "first"}, {"text": "second"}, {"text": "third"}],
                "en",
            ),
            "first second third",
        )
        self.assertEqual(
            join_members([{"text": "kept"}, {"text": None}, {"text": "order"}], "en"),
            "kept order",
        )

    def test_judge_input_is_joined_and_anonymous(self) -> None:
        packet = {
            "packet_id": "secret-chain",
            "arm": "baseline",
            "sample": "sample.pdf",
            "chain_id": "chain-1",
            "source_language": "en",
            "target_language": "zh",
            "boundary_kind": "page",
            "source_members": [
                {"role": "member_1", "text": "Source"},
                {"role": "member_2", "text": "text."},
            ],
            "target_members": [
                {"role": "member_1", "text": "译"},
                {"role": "member_2", "text": "文。"},
            ],
        }
        judge_input = build_judge_input(packet)
        self.assertEqual(
            judge_input,
            {
                "source_language": "en",
                "target_language": "zh",
                "boundary_kind": "page",
                "source_text": "Source text.",
                "translation_text": "译文。",
            },
        )
        self.assertFalse(
            set(judge_input)
            & {"source_members", "target_members", "arm", "sample", "chain", "chain_id"}
        )

    def test_v2_response_consistency_rules_without_changing_v1(self) -> None:
        low_without_error = _score(adequacy=3)
        self.assertEqual(validate_score(low_without_error), low_without_error)
        with self.assertRaises(ValueError):
            validate_score_v2(low_without_error)
        with self.assertRaises(ValueError):
            validate_score_v2(_score(duplication=True))
        with self.assertRaises(ValueError):
            validate_score_v2(
                _score(
                    boundary_break=True,
                    errors=[
                        {
                            "type": "accuracy",
                            "severity": "major",
                            "evidence": "wrong join",
                        }
                    ],
                )
            )
        with self.assertRaises(ValueError):
            validate_score_v2(
                _score(
                    omission=True,
                    errors=[
                        {
                            "type": "accuracy",
                            "severity": "major",
                            "evidence": "the translated fact is wrong",
                        }
                    ],
                )
            )
        seam_omission = _score(
            adequacy=2,
            coherence=2,
            omission=True,
            boundary_break=True,
            errors=[
                {
                    "type": "accuracy/seam-attachment",
                    "severity": "major",
                    "evidence": "The broken attachment omits a source clause.",
                }
            ],
        )
        self.assertEqual(validate_score_v2(seam_omission), seam_omission)
        role_attachment = _score(
            adequacy=2,
            coherence=2,
            boundary_break=True,
            errors=[
                {
                    "type": "accuracy/role-attachment",
                    "severity": "major",
                    "evidence": "The subject is attached to the wrong action.",
                }
            ],
        )
        self.assertEqual(validate_score_v2(role_attachment), role_attachment)
        valid = _score(
            adequacy=2,
            coherence=3,
            omission=True,
            errors=[
                {
                    "type": "accuracy/omission",
                    "severity": "major",
                    "evidence": "a source clause is missing",
                }
            ],
        )
        self.assertEqual(validate_score_v2(valid), valid)

    def test_model_configuration_and_wire_message(self) -> None:
        self.assertEqual(
            model_parameters("gpt-4o"),
            {"temperature": 0, "max_tokens": 1200, "max_retries": 0},
        )
        self.assertEqual(
            model_parameters("gpt-5.6-luna"),
            {
                "reasoning_effort": "medium",
                "max_completion_tokens": 1200,
                "max_retries": 0,
            },
        )
        judge_input = {
            "source_language": "en",
            "target_language": "zh",
            "boundary_kind": "page",
            "source_text": "Source text.",
            "translation_text": "译文。",
        }
        client = _Client()
        create_completion(
            client, "gpt-5.6-luna", "prompt", {"type": "object"}, judge_input
        )
        kwargs = client.chat.completions.kwargs
        self.assertIsNotNone(kwargs)
        assert kwargs is not None
        self.assertNotIn("temperature", kwargs)
        self.assertEqual(kwargs["reasoning_effort"], "medium")
        self.assertEqual(kwargs["max_completion_tokens"], 1200)
        user_payload = json.loads(kwargs["messages"][1]["content"])
        self.assertEqual(user_payload, judge_input)

    def test_calibration_cli_requires_v2(self) -> None:
        args = _parser().parse_args(
            [
                "mqm-calibrate",
                "--prompt-version",
                "v2",
                "--models",
                "gpt-4o",
                "gpt-5.6-luna",
                "--out",
                "evaluation/runs/mqm_v2_calibration",
            ]
        )
        self.assertEqual(args.prompt_version, "v2")
        self.assertEqual(args.models, ["gpt-4o", "gpt-5.6-luna"])


if __name__ == "__main__":
    unittest.main()

"""Small paid calibration run for the joined-text MQM v2 rubric."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from evaluation.e01.mqm import _failure_kind
from evaluation.e01.mqm import calculate_penalty

from . import read_json
from . import write_json
from . import write_jsonl
from .manifest import canonical_sha256
from .manifest import repo_root
from .manifest import sha256_file
from .mqm import _request_id
from .mqm import _usage
from .mqm import create_completion
from .mqm import model_parameters
from .mqm import validate_score_v2
from .mqm_input import build_judge_input

EXPECTED_KINDS = (
    "good",
    "minor",
    "omission",
    "courier_broken",
    "courier_corrected",
)


def _api_key(root: Path) -> str | None:
    value = os.environ.get("OPENAI_API_KEY")
    if value:
        return value
    env_path = root / ".env"
    if not env_path.is_file():
        return None
    for raw_line in env_path.read_text(encoding="utf-8-sig").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        name, separator, raw_value = line.partition("=")
        if separator and name.strip() == "OPENAI_API_KEY":
            return raw_value.strip().strip("\"'") or None
    return None


def _load_cases(path: Path) -> list[dict[str, Any]]:
    payload = read_json(path)
    cases = payload.get("cases") if isinstance(payload, dict) else None
    if payload.get("schema_version") != 1 or not isinstance(cases, list):
        raise ValueError("calibration cases must be a schema_version=1 object")
    if (
        tuple(case.get("kind") for case in cases if isinstance(case, dict))
        != EXPECTED_KINDS
    ):
        raise ValueError("calibration cases must contain the five fixed cases in order")
    case_ids = [case.get("case_id") for case in cases]
    if any(not isinstance(value, str) or not value for value in case_ids):
        raise ValueError("every calibration case requires a non-empty case_id")
    if len(set(case_ids)) != len(case_ids):
        raise ValueError("calibration case IDs must be unique")
    if any(not isinstance(case.get("packet"), dict) for case in cases):
        raise ValueError("every calibration case requires a packet object")
    return cases


def _completion_text(completion: Any) -> str:
    choices = getattr(completion, "choices", None)
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError("response must contain exactly one choice")
    content = getattr(getattr(choices[0], "message", None), "content", None)
    if not isinstance(content, str) or not content.strip():
        raise ValueError("response choice has no JSON content")
    return content


def _score_from_raw(path: Path) -> dict[str, Any]:
    raw = read_json(path)
    response = raw.get("response") if isinstance(raw, dict) else None
    choices = response.get("choices") if isinstance(response, dict) else None
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError(f"raw response must contain exactly one choice: {path}")
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise ValueError(f"raw response choice has no textual content: {path}")
    score = validate_score_v2(json.loads(content))
    return {**score, "penalty": calculate_penalty(score)}


def _new_ledger(
    root: Path,
    output_dir: Path,
    models: list[str],
    cases: list[dict[str, Any]],
    prompt_path: Path,
    schema_path: Path,
    cases_path: Path,
) -> dict[str, Any]:
    case_hashes = {
        str(case["case_id"]): canonical_sha256(case["packet"]) for case in cases
    }
    return {
        "schema_version": 1,
        "prompt_version": "v2",
        "prompt_path": prompt_path.relative_to(root).as_posix(),
        "prompt_sha256": sha256_file(prompt_path),
        "response_schema_path": schema_path.relative_to(root).as_posix(),
        "response_schema_sha256": sha256_file(schema_path),
        "calibration_cases_path": cases_path.relative_to(root).as_posix(),
        "calibration_cases_sha256": sha256_file(cases_path),
        "output_directory": output_dir.relative_to(root).as_posix(),
        "models": [
            {
                "model": model,
                "parameters": model_parameters(model),
                "items": [
                    {
                        "case_id": case["case_id"],
                        "case_sha256": case_hashes[str(case["case_id"])],
                        "started": False,
                        "request_id": None,
                        "response_path": None,
                        "usage": None,
                        "terminal_status": None,
                    }
                    for case in cases
                ],
            }
            for model in models
        ],
        "selection": {"locked": False, "selected_model": None},
    }


def _validate_ledger(
    ledger: dict[str, Any],
    root: Path,
    output_dir: Path,
    models: list[str],
    cases: list[dict[str, Any]],
    prompt_path: Path,
    schema_path: Path,
    cases_path: Path,
) -> None:
    expected = _new_ledger(
        root, output_dir, models, cases, prompt_path, schema_path, cases_path
    )
    for name in (
        "prompt_version",
        "prompt_path",
        "prompt_sha256",
        "response_schema_path",
        "response_schema_sha256",
        "calibration_cases_path",
        "calibration_cases_sha256",
        "output_directory",
    ):
        if ledger.get(name) != expected[name]:
            raise ValueError(f"existing calibration ledger differs at {name}")
    existing_models = ledger.get("models")
    if not isinstance(existing_models, list) or len(existing_models) != len(models):
        raise ValueError("existing calibration ledger uses a different model list")
    for actual, wanted in zip(existing_models, expected["models"], strict=True):
        if (
            actual.get("model") != wanted["model"]
            or actual.get("parameters") != wanted["parameters"]
        ):
            raise ValueError(
                "existing calibration ledger uses different model parameters"
            )
        actual_items = actual.get("items")
        if not isinstance(actual_items, list):
            raise ValueError("existing calibration ledger has invalid items")
        actual_cases = {
            item.get("case_id"): item.get("case_sha256")
            for item in actual_items
            if isinstance(item, dict)
        }
        wanted_cases = {
            item["case_id"]: item["case_sha256"] for item in wanted["items"]
        }
        if actual_cases != wanted_cases:
            raise ValueError("existing calibration ledger uses different cases")
        for item in actual_items:
            if item.get("started") is True and item.get("terminal_status") is None:
                raise ValueError(
                    f"{actual['model']}/{item.get('case_id')} started without a terminal status; refusing to resend"
                )


def _case_failures(
    kind: str,
    score: dict[str, Any],
    broken: dict[str, Any] | None,
) -> list[str]:
    failures: list[str] = []
    if kind == "good":
        for name in ("adequacy", "fluency", "coherence"):
            if score[name] < 3:
                failures.append(f"{name} must be >=3")
        if score["boundary_break"]:
            failures.append("boundary_break must be false")
        if score["penalty"] > 1:
            failures.append("penalty must be <=1")
    elif kind == "minor":
        if score["fluency"] != 3:
            failures.append("fluency must equal 3")
        if score["penalty"] != 1:
            failures.append("penalty must equal 1")
        if any(error["severity"] in {"major", "critical"} for error in score["errors"]):
            failures.append("must not contain a major or critical error")
    elif kind == "omission":
        if not score["omission"]:
            failures.append("omission must be true")
        if score["adequacy"] > 2:
            failures.append("adequacy must be <=2")
        if score["penalty"] < 5:
            failures.append("penalty must be >=5")
    elif kind == "courier_broken":
        if not score["boundary_break"]:
            failures.append("boundary_break must be true")
        if score["adequacy"] > 2:
            failures.append("adequacy must be <=2")
        if score["coherence"] > 2:
            failures.append("coherence must be <=2")
        if not any(
            error["severity"] in {"major", "critical"} for error in score["errors"]
        ):
            failures.append("must contain a major or critical error")
        if score["penalty"] < 5:
            failures.append("penalty must be >=5")
    elif kind == "courier_corrected":
        for name in ("adequacy", "fluency", "coherence"):
            if score[name] < 3:
                failures.append(f"{name} must be >=3")
        if score["boundary_break"]:
            failures.append("boundary_break must be false")
        if broken is None:
            failures.append("broken Courier score is unavailable")
        else:
            for name in ("adequacy", "fluency", "coherence"):
                if score[name] <= broken[name]:
                    failures.append(f"{name} must be better than broken Courier")
            if score["penalty"] >= broken["penalty"]:
                failures.append("penalty must be lower than broken Courier")
    else:
        failures.append(f"unknown case kind: {kind}")
    return failures


def _evaluate_model(
    model_entry: dict[str, Any],
    cases: list[dict[str, Any]],
    scores: dict[str, dict[str, Any]],
) -> tuple[bool, dict[str, list[str]]]:
    item_states = {
        str(item["case_id"]): str(item.get("terminal_status"))
        for item in model_entry["items"]
    }
    failures: dict[str, list[str]] = {}
    broken = scores.get("courier_broken_holdout")
    for case in cases:
        case_id = str(case["case_id"])
        if item_states.get(case_id) != "SCORED" or case_id not in scores:
            failures[case_id] = [f"terminal status is {item_states.get(case_id)}"]
            continue
        case_failures = _case_failures(str(case["kind"]), scores[case_id], broken)
        if case_failures:
            failures[case_id] = case_failures
    return not failures, failures


def _write_outputs(
    output_dir: Path,
    ledger: dict[str, Any],
    rows: list[dict[str, Any]],
    outcomes: list[dict[str, Any]],
    selected_model: str | None,
) -> None:
    write_jsonl(output_dir / "item_results.jsonl", rows)
    selection = {
        "schema_version": 1,
        "status": "PASS" if selected_model else "FAIL",
        "selected_model": selected_model,
        "prompt_version": "v2",
        "prompt_path": ledger["prompt_path"],
        "prompt_sha256": ledger["prompt_sha256"],
        "response_schema_path": ledger["response_schema_path"],
        "response_schema_sha256": ledger["response_schema_sha256"],
        "calibration_cases_path": ledger["calibration_cases_path"],
        "calibration_cases_sha256": ledger["calibration_cases_sha256"],
        "models": outcomes,
    }
    write_json(output_dir / "model_selection.json", selection)

    lines = [
        "# MQM v2 calibration report",
        "",
        f"- Status: **{selection['status']}**",
        f"- Selected model: `{selected_model or 'none'}`",
        f"- Prompt: `{ledger['prompt_path']}` (`{ledger['prompt_sha256']}`)",
        f"- Response schema: `{ledger['response_schema_path']}` (`{ledger['response_schema_sha256']}`)",
        f"- Cases: `{ledger['calibration_cases_path']}` (`{ledger['calibration_cases_sha256']}`)",
        "",
        "## Models",
        "",
        "| Model | Status | Parameters |",
        "|---|---|---|",
    ]
    for outcome in outcomes:
        parameters = json.dumps(
            outcome["parameters"], ensure_ascii=False, sort_keys=True
        )
        lines.append(f"| `{outcome['model']}` | {outcome['status']} | `{parameters}` |")
    lines.extend(
        [
            "",
            "## Cases",
            "",
            "| Model | Case | Terminal status | Expectation | A/F/C | Penalty | Flags |",
            "|---|---|---|---|---:|---:|---|",
        ]
    )
    for row in rows:
        if row["terminal_status"] == "SCORED":
            scores = f"{row['adequacy']}/{row['fluency']}/{row['coherence']}"
            penalty = str(row["penalty"])
            flags = (
                "/".join(
                    name
                    for name in ("omission", "duplication", "boundary_break")
                    if row[name]
                )
                or "none"
            )
        else:
            scores = penalty = flags = "-"
        expectation = "PASS" if row.get("expectation_passed") else "FAIL"
        lines.append(
            f"| `{row['model']}` | `{row['case_id']}` | {row['terminal_status']} | {expectation} | {scores} | {penalty} | {flags} |"
        )
    if not selected_model:
        lines.extend(["", "No model passed every fixed calibration condition."])
    (output_dir / "calibration_report.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def run(output_dir: Path, prompt_version: str, models: list[str]) -> dict[str, Any]:
    """Run models sequentially and select the first that passes all five cases."""
    if prompt_version != "v2":
        raise ValueError("mqm-calibrate requires --prompt-version v2")
    if not models or models[0] != "gpt-4o" or len(models) != len(set(models)):
        raise ValueError("calibration models must be unique and start with gpt-4o")
    if any(model not in {"gpt-4o", "gpt-5.6-luna"} for model in models):
        raise ValueError("calibration supports only gpt-4o and gpt-5.6-luna")
    root = repo_root()
    output_dir = output_dir.resolve()
    try:
        output_dir.relative_to(root)
    except ValueError as error:
        raise ValueError("calibration output must be inside the repository") from error
    prompt_path = root / "evaluation/e01/mqm/v2/prompt.txt"
    schema_path = root / "evaluation/e01/mqm/response_schema.json"
    cases_path = root / "evaluation/e01/mqm/v2/calibration_cases.json"
    cases = _load_cases(cases_path)
    prompt = prompt_path.read_text(encoding="utf-8")
    schema = read_json(schema_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = output_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    ignore_path = raw_dir / ".gitignore"
    if not ignore_path.exists():
        ignore_path.write_text("*\n!.gitignore\n", encoding="utf-8")
    runtime_dir = root / ".runtime/evaluation" / output_dir.name
    ledger_path = runtime_dir / "calibration_run.json"
    if ledger_path.exists():
        ledger = read_json(ledger_path)
        _validate_ledger(
            ledger,
            root,
            output_dir,
            models,
            cases,
            prompt_path,
            schema_path,
            cases_path,
        )
    else:
        ledger = _new_ledger(
            root,
            output_dir,
            models,
            cases,
            prompt_path,
            schema_path,
            cases_path,
        )
        write_json(ledger_path, ledger)

    api_key = _api_key(root)
    client = None
    if api_key:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, max_retries=0)

    all_rows: list[dict[str, Any]] = []
    outcomes: list[dict[str, Any]] = []
    selected_model: str | None = None
    case_by_id = {str(case["case_id"]): case for case in cases}
    for model_entry in ledger["models"]:
        model = str(model_entry["model"])
        if selected_model:
            outcomes.append(
                {
                    "model": model,
                    "parameters": model_entry["parameters"],
                    "status": "NOT_RUN_PRIOR_MODEL_SELECTED",
                    "expectation_failures": {},
                }
            )
            continue
        scores: dict[str, dict[str, Any]] = {}
        for item in model_entry["items"]:
            if item.get("terminal_status") != "SCORED":
                continue
            response_path = item.get("response_path")
            if not response_path:
                raise ValueError(
                    f"SCORED item has no response path: {model}/{item['case_id']}"
                )
            scores[str(item["case_id"])] = _score_from_raw(root / str(response_path))

        stop_reason = None if client is not None else "MISSING_API_KEY"
        for item in model_entry["items"]:
            if item.get("terminal_status") is not None:
                continue
            if stop_reason:
                item["terminal_status"] = "NOT_STARTED_EXTERNAL_STOP"
                item["failure_type"] = stop_reason
                write_json(ledger_path, ledger)
                continue
            case_id = str(item["case_id"])
            judge_input = build_judge_input(case_by_id[case_id]["packet"])
            item["started"] = True
            write_json(ledger_path, ledger)
            try:
                completion = create_completion(
                    client, model, prompt, schema, judge_input
                )
            except Exception as error:
                failure_type, shared_stop = _failure_kind(error)
                item["failure_type"] = failure_type
                item["terminal_status"] = (
                    "SUBMISSION_AMBIGUOUS"
                    if failure_type == "NETWORK_OR_TIMEOUT"
                    else "REQUEST_FAILED"
                )
                request_id = getattr(error, "request_id", None)
                item["request_id"] = str(request_id) if request_id else None
                if shared_stop:
                    stop_reason = failure_type
                write_json(ledger_path, ledger)
                continue
            item["request_id"] = _request_id(completion)
            item["usage"] = _usage(completion)
            raw_path = raw_dir / f"{model}--{case_id}.json"
            write_json(
                raw_path,
                {
                    "request_id": item["request_id"],
                    "response": completion.model_dump(mode="json", exclude_none=True),
                },
            )
            item["response_path"] = raw_path.relative_to(root).as_posix()
            try:
                score = validate_score_v2(json.loads(_completion_text(completion)))
            except (ValueError, TypeError, json.JSONDecodeError):
                item["terminal_status"] = "INVALID_RESPONSE"
                item["failure_type"] = "INVALID_RESPONSE"
            else:
                item["terminal_status"] = "SCORED"
                scores[case_id] = {**score, "penalty": calculate_penalty(score)}
            write_json(ledger_path, ledger)

        passed, failures = _evaluate_model(model_entry, cases, scores)
        status = "SELECTED" if passed else "REJECTED"
        if passed:
            selected_model = model
        outcomes.append(
            {
                "model": model,
                "parameters": model_entry["parameters"],
                "status": status,
                "expectation_failures": failures,
            }
        )
        for item in model_entry["items"]:
            case_id = str(item["case_id"])
            row: dict[str, Any] = {
                "schema_version": 1,
                "model": model,
                "case_id": case_id,
                "case_sha256": item["case_sha256"],
                "terminal_status": item["terminal_status"],
                "request_id": item.get("request_id"),
                "response_path": item.get("response_path"),
                "usage": item.get("usage"),
                "expectation_passed": case_id not in failures,
                "expectation_failures": failures.get(case_id, []),
            }
            if item.get("failure_type"):
                row["failure_type"] = item["failure_type"]
            if case_id in scores:
                row.update(scores[case_id])
            all_rows.append(row)

    ledger["selection"] = {
        "locked": True,
        "status": "PASS" if selected_model else "FAIL",
        "selected_model": selected_model,
        "models": outcomes,
    }
    write_json(ledger_path, ledger)
    _write_outputs(output_dir, ledger, all_rows, outcomes, selected_model)
    return {
        "status": "PASS" if selected_model else "FAIL",
        "selected_model": selected_model,
        "models_run": sum(
            value["status"] != "NOT_RUN_PRIOR_MODEL_SELECTED" for value in outcomes
        ),
        "calls_started": sum(
            bool(item.get("started"))
            for model_entry in ledger["models"]
            for item in model_entry["items"]
        ),
    }


__all__ = ["run"]

"""Dynamic single-call automated MQM with versioned prompts and model configs."""

from __future__ import annotations

import json
import os
from collections import Counter
from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any

from evaluation.e01.mqm import _failure_kind
from evaluation.e01.mqm import calculate_penalty
from evaluation.e01.mqm import validate_score

from . import read_json
from . import write_json
from . import write_jsonl
from .manifest import repo_root
from .manifest import sha256_file
from .mqm_input import build_judge_input

MODEL_PARAMETERS = {
    "gpt-4o": {"temperature": 0, "max_tokens": 1200, "max_retries": 0},
    "gpt-5.6-luna": {
        "reasoning_effort": "medium",
        "max_completion_tokens": 1200,
        "max_retries": 0,
    },
}

TERMINAL_STATUSES = {
    "SCORED",
    "INVALID_RESPONSE",
    "REQUEST_FAILED",
    "NOT_STARTED_EXTERNAL_STOP",
    "SUBMISSION_AMBIGUOUS",
}
RERUN_INCOMPLETE_STATUSES = {
    "SUBMISSION_AMBIGUOUS",
    "NOT_STARTED_EXTERNAL_STOP",
    "REQUEST_FAILED",
    "INVALID_RESPONSE",
}


def _usage(completion: Any) -> dict[str, Any] | None:
    value = getattr(completion, "usage", None)
    return (
        value.model_dump(mode="json", exclude_none=True)
        if hasattr(value, "model_dump")
        else None
    )


def _request_id(value: Any) -> str | None:
    result = getattr(value, "_request_id", None) or getattr(value, "id", None)
    return str(result) if result else None


def _reset_incomplete_items(ledger: dict[str, Any]) -> int:
    """Reset only explicitly rerunnable terminal items, preserving SCORED rows."""
    reset_count = 0
    for item in ledger.get("items", []):
        if item.get("terminal_status") not in RERUN_INCOMPLETE_STATUSES:
            continue
        item["started"] = False
        item["terminal_status"] = None
        item["request_id"] = None
        item["response_path"] = None
        item["usage"] = None
        item.pop("failure_type", None)
        reset_count += 1
    return reset_count


def model_parameters(model: str) -> dict[str, Any]:
    """Return the frozen API configuration for a supported judge model."""
    if model not in MODEL_PARAMETERS:
        raise ValueError(f"unsupported MQM model: {model}")
    return deepcopy(MODEL_PARAMETERS[model])


def resolve_selected_model(
    model: str | None,
    model_selection_path: Path | None,
    root: Path,
) -> tuple[str, dict[str, Any] | None]:
    """Resolve and validate the one frozen SELECTED calibration entry."""
    if model_selection_path is None:
        if not model:
            raise ValueError("either model or model_selection_path is required")
        return model, None
    path = (
        model_selection_path.resolve()
        if model_selection_path.is_absolute()
        else (root / model_selection_path).resolve()
    )
    payload = read_json(path)
    selected = [
        value
        for value in payload.get("models", [])
        if isinstance(value, dict) and value.get("status") == "SELECTED"
    ]
    if payload.get("status") != "PASS" or len(selected) != 1:
        raise ValueError(
            f"{path}: expected PASS with exactly one SELECTED model; found {len(selected)}"
        )
    selected_model = str(selected[0].get("model", ""))
    if payload.get("selected_model") != selected_model:
        raise ValueError(f"{path}: selected_model does not match SELECTED entry")
    if model is not None and model != selected_model:
        raise ValueError("command-line model conflicts with frozen model selection")
    expected_parameters = model_parameters(selected_model)
    if selected[0].get("parameters") != expected_parameters:
        raise ValueError(
            f"{path}: selected model parameters are not frozen harness parameters"
        )
    provenance = {
        "path": path.relative_to(root).as_posix(),
        "sha256": sha256_file(path),
        "selected_model": selected_model,
    }
    return selected_model, provenance


def completion_parameters(model: str) -> dict[str, Any]:
    """Return request parameters; client-only retry configuration is omitted."""
    parameters = model_parameters(model)
    parameters.pop("max_retries")
    return parameters


def validate_score_v2(value: Any) -> dict[str, Any]:
    """Validate the v1 schema plus MQM v2 response consistency rules."""
    score = validate_score(value)
    errors = score["errors"]
    flags = (score["omission"], score["duplication"], score["boundary_break"])
    perfect = all(score[name] == 4 for name in ("adequacy", "fluency", "coherence"))
    if not errors and not perfect:
        raise ValueError("a score below 4 requires at least one error")
    if not errors and any(flags):
        raise ValueError("a true flag requires at least one error")
    error_types = [str(error["type"]).lower() for error in errors]
    if score["boundary_break"] and not any(
        "seam" in value or "boundary" in value or "attachment" in value
        for value in error_types
    ):
        raise ValueError(
            "boundary_break requires a seam, boundary, or attachment error type"
        )
    omission_markers = ("omission", "omit", "missing", "absent", "untranslated")
    omission_signalled = any("omission" in value for value in error_types) or any(
        any(marker in str(error["evidence"]).lower() for marker in omission_markers)
        for error in errors
    )
    if score["omission"] and not omission_signalled:
        raise ValueError("omission requires an omission signal in error type or evidence")
    return score


def create_completion(
    client: Any,
    model: str,
    prompt: str,
    schema: dict[str, Any],
    judge_input: dict[str, Any],
) -> Any:
    """Make one strict Structured Outputs Chat Completions request."""
    return client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": prompt},
            {
                "role": "user",
                "content": json.dumps(judge_input, ensure_ascii=False, sort_keys=True),
            },
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "seam_mqm_evaluation",
                "strict": True,
                "schema": schema,
            },
        },
        **completion_parameters(model),
    )


def _score_from_raw(
    path: Path, validator: Callable[[Any], dict[str, Any]]
) -> dict[str, Any]:
    raw = read_json(path)
    response = raw.get("response") if isinstance(raw, dict) else None
    choices = response.get("choices") if isinstance(response, dict) else None
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError(f"raw response must contain exactly one choice: {path}")
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise ValueError(f"raw response choice must contain textual content: {path}")
    return validator(json.loads(content))


def _run_packet_set(
    run_dir: Path,
    model: str | None,
    *,
    packet_dir: Path,
    output_dir: Path,
    ledger_path: Path,
    rerun_incomplete: bool = False,
    prompt_version: str = "v1",
    model_selection_path: Path | None = None,
) -> dict[str, Any]:
    """Run one MQM contract over an explicitly selected packet set."""
    root = repo_root(run_dir)
    manifest_path = run_dir / "input_manifest.json"
    runtime_run_id = (
        str(read_json(manifest_path).get("run_id"))
        if manifest_path.is_file()
        else run_dir.name
    )
    model, selection_provenance = resolve_selected_model(
        model, model_selection_path, root
    )
    parameters = model_parameters(model)
    if prompt_version == "v1":
        prompt_path = root / "evaluation/e01/mqm/prompt.txt"
        validator = validate_score
    elif prompt_version == "v2":
        prompt_path = root / "evaluation/e01/mqm/v2/prompt.txt"
        validator = validate_score_v2
    else:
        raise ValueError(f"unsupported MQM prompt version: {prompt_version}")
    packet_files = sorted(packet_dir.glob("*.json"))
    if not packet_files:
        raise ValueError(f"automated MQM packet directory is empty: {packet_dir}")
    schema_path = root / "evaluation/e01/mqm/response_schema.json"
    prompt = prompt_path.read_text(encoding="utf-8")
    schema = read_json(schema_path)
    packet_hashes = {path.stem: sha256_file(path) for path in packet_files}
    api_key = os.environ.get("OPENAI_API_KEY")
    if ledger_path.exists():
        ledger = read_json(ledger_path)
        actual = {
            str(value["packet_id"]): str(value["packet_sha256"])
            for value in ledger.get("items", [])
        }
        expected_metadata = {
            "model": model,
            "prompt_path": prompt_path.relative_to(root).as_posix(),
            "prompt_sha256": sha256_file(prompt_path),
            "response_schema_path": schema_path.relative_to(root).as_posix(),
            "response_schema_sha256": sha256_file(schema_path),
            "parameters": parameters,
            "model_selection": selection_provenance,
        }
        if actual != packet_hashes or any(
            ledger.get(name) != value for name, value in expected_metadata.items()
        ):
            raise ValueError(
                "existing automated MQM ledger does not match packet set, prompt, schema, model, or parameters"
            )
        locked = ledger.get("response_lock", {}).get("locked") is True
        if rerun_incomplete:
            previous_counts = dict(
                ledger.get("response_lock", {}).get("terminal_status_counts", {})
            )
            revalidated_count = 0
            for item in ledger.get("items", []):
                if item.get("terminal_status") not in RERUN_INCOMPLETE_STATUSES:
                    continue
                response_path = item.get("response_path")
                candidates: list[Path] = []
                if response_path:
                    candidates.append(root / str(response_path))
                if output_dir.name == "pending_scoring":
                    formal_raw = output_dir.parent / "raw"
                    candidates.append(formal_raw / f"{item['packet_id']}.json")
                    candidates.extend(
                        sorted(
                            formal_raw.glob(
                                f"{item['packet_id']}.previous-*.json"
                            ),
                            key=lambda path: path.stat().st_mtime_ns,
                            reverse=True,
                        )
                    )
                adopted_raw = None
                for raw_path in dict.fromkeys(candidates):
                    try:
                        _score_from_raw(raw_path, validator)
                    except (OSError, TypeError, ValueError, json.JSONDecodeError):
                        continue
                    adopted_raw = raw_path
                    break
                if adopted_raw is None:
                    continue
                item["terminal_status"] = "SCORED"
                item["response_path"] = adopted_raw.relative_to(root).as_posix()
                item.pop("failure_type", None)
                revalidated_count += 1
            reset_count = _reset_incomplete_items(ledger)
            if reset_count or revalidated_count:
                ledger["response_lock"] = {
                    "locked": False,
                    "reopened_from": "RERUN_INCOMPLETE",
                    "previous_terminal_status_counts": previous_counts,
                    "reset_items": reset_count,
                    "revalidated_items": revalidated_count,
                }
                write_json(ledger_path, ledger)
            elif locked:
                if (output_dir / "item_results.jsonl").is_file():
                    return {
                        "status": "ALREADY_LOCKED",
                        "terminal_status_counts": ledger["response_lock"][
                            "terminal_status_counts"
                        ],
                        "started_calls": sum(
                            bool(value.get("started")) for value in ledger["items"]
                        ),
                    }
        elif locked:
            missing_key_stop = bool(api_key) and all(
                not value.get("started")
                and value.get("terminal_status") == "NOT_STARTED_EXTERNAL_STOP"
                and value.get("failure_type") == "MISSING_API_KEY"
                for value in ledger["items"]
            )
            if not missing_key_stop:
                if (output_dir / "item_results.jsonl").is_file():
                    return {
                        "status": "ALREADY_LOCKED",
                        "terminal_status_counts": ledger["response_lock"][
                            "terminal_status_counts"
                        ],
                        "started_calls": sum(
                            bool(value.get("started")) for value in ledger["items"]
                        ),
                    }
            else:
                for value in ledger["items"]:
                    value["terminal_status"] = None
                    value.pop("failure_type", None)
                ledger["response_lock"] = {
                    "locked": False,
                    "reopened_from": "MISSING_API_KEY_ZERO_CALL_STOP",
                }
                write_json(ledger_path, ledger)
    else:
        ledger = {
            "schema_version": 1,
            "run_id": runtime_run_id,
            "model": model,
            "prompt_path": prompt_path.relative_to(root).as_posix(),
            "prompt_sha256": sha256_file(prompt_path),
            "response_schema_path": schema_path.relative_to(root).as_posix(),
            "response_schema_sha256": sha256_file(schema_path),
            "parameters": parameters,
            "model_selection": selection_provenance,
            "response_lock": {"locked": False},
            "items": [
                {
                    "packet_id": path.stem,
                    "packet_sha256": packet_hashes[path.stem],
                    "started": False,
                    "request_id": None,
                    "response_path": None,
                    "usage": None,
                    "terminal_status": None,
                }
                for path in packet_files
            ],
        }
        write_json(ledger_path, ledger)
    write_json(
        output_dir / "provenance.json",
        {
            "schema_version": 1,
            "model": model,
            "parameters": parameters,
            "prompt_version": prompt_version,
            "prompt_path": prompt_path.relative_to(root).as_posix(),
            "prompt_sha256": sha256_file(prompt_path),
            "response_schema_path": schema_path.relative_to(root).as_posix(),
            "response_schema_sha256": sha256_file(schema_path),
            "model_selection": selection_provenance,
        },
    )
    client = None
    if api_key:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, max_retries=parameters["max_retries"])
    scores: dict[str, dict[str, Any]] = {}
    for item in ledger["items"]:
        if item.get("terminal_status") != "SCORED":
            continue
        response_path = item.get("response_path")
        if not response_path:
            raise ValueError(
                f"SCORED item has no raw response path: {item['packet_id']}"
            )
        raw_path = root / str(response_path)
        if not raw_path.is_file() and output_dir.name == "pending_scoring":
            moved_path = output_dir.parent / "raw" / raw_path.name
            if moved_path.is_file():
                raw_path = moved_path
        scores[item["packet_id"]] = _score_from_raw(raw_path, validator)
    stop_reason = None if client is not None else "MISSING_API_KEY"
    paths = {path.stem: path for path in packet_files}
    for item in ledger["items"]:
        if item.get("terminal_status") is not None:
            continue
        if stop_reason is not None:
            item["terminal_status"] = "NOT_STARTED_EXTERNAL_STOP"
            item["failure_type"] = stop_reason
            write_json(ledger_path, ledger)
            continue
        packet = read_json(paths[item["packet_id"]])
        item["started"] = True
        write_json(ledger_path, ledger)
        try:
            judge_input = (
                build_judge_input(packet) if prompt_version == "v2" else packet
            )
            completion = create_completion(client, model, prompt, schema, judge_input)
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
            if shared_stop and failure_type != "NETWORK_OR_TIMEOUT":
                stop_reason = failure_type
            write_json(ledger_path, ledger)
            continue
        item["request_id"] = _request_id(completion)
        item["usage"] = _usage(completion)
        raw_path = output_dir / "raw" / f"{item['packet_id']}.json"
        raw = {
            "request_id": item["request_id"],
            "response": completion.model_dump(mode="json", exclude_none=True),
        }
        write_json(raw_path, raw)
        item["response_path"] = raw_path.relative_to(root).as_posix()
        try:
            choices = completion.choices
            if len(choices) != 1 or not isinstance(choices[0].message.content, str):
                raise ValueError("response must contain exactly one textual choice")
            score = validator(json.loads(choices[0].message.content))
        except (ValueError, TypeError, json.JSONDecodeError):
            item["terminal_status"] = "INVALID_RESPONSE"
            item["failure_type"] = "INVALID_RESPONSE"
        else:
            item["terminal_status"] = "SCORED"
            scores[item["packet_id"]] = score
        write_json(ledger_path, ledger)
    counts = dict(
        sorted(Counter(value["terminal_status"] for value in ledger["items"]).items())
    )
    ledger["response_lock"] = {
        "locked": True,
        "item_count": len(ledger["items"]),
        "terminal_status_counts": counts,
    }
    write_json(ledger_path, ledger)
    rows: list[dict[str, Any]] = []
    for item in ledger["items"]:
        row = {
            "schema_version": 1,
            "packet_id": item["packet_id"],
            "packet_sha256": item["packet_sha256"],
            "terminal_status": item["terminal_status"],
            "request_id": item.get("request_id"),
            "response_path": item.get("response_path"),
            "usage": item.get("usage"),
        }
        if item.get("failure_type"):
            row["failure_type"] = item["failure_type"]
        score = scores.get(item["packet_id"])
        if score:
            row.update(score)
            row["penalty"] = calculate_penalty(score)
        rows.append(row)
    write_jsonl(output_dir / "item_results.jsonl", rows)
    return {
        "status": "COMPLETE"
        if counts.get("SCORED", 0) == len(rows)
        else "COMPLETE_WITH_FAILURES",
        "packets": len(rows),
        "started_calls": sum(bool(value.get("started")) for value in ledger["items"]),
        "terminal_status_counts": counts,
    }


def run(
    run_dir: Path,
    model: str | None,
    *,
    rerun_incomplete: bool = False,
    prompt_version: str = "v1",
    model_selection_path: Path | None = None,
) -> dict[str, Any]:
    root = repo_root(run_dir)
    manifest = read_json(run_dir / "input_manifest.json")
    runtime_run_id = str(manifest.get("run_id") or run_dir.name)
    return _run_packet_set(
        run_dir,
        model,
        packet_dir=run_dir / "automated_judge/packets",
        output_dir=run_dir / "automated_judge",
        ledger_path=root
        / ".runtime/evaluation"
        / runtime_run_id
        / "automated_mqm_run.json",
        rerun_incomplete=rerun_incomplete,
        prompt_version=prompt_version,
        model_selection_path=model_selection_path,
    )


__all__ = [
    "MODEL_PARAMETERS",
    "RERUN_INCOMPLETE_STATUSES",
    "TERMINAL_STATUSES",
    "completion_parameters",
    "create_completion",
    "model_parameters",
    "resolve_selected_model",
    "run",
    "validate_score_v2",
]

"""Dynamic single-call automated MQM using the frozen E01 prompt and schema."""

from __future__ import annotations

import json
import os
from collections import Counter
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
    return value.model_dump(mode="json", exclude_none=True) if hasattr(value, "model_dump") else None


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


def _score_from_raw(path: Path) -> dict[str, Any]:
    raw = read_json(path)
    response = raw.get("response") if isinstance(raw, dict) else None
    choices = response.get("choices") if isinstance(response, dict) else None
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError(f"raw response must contain exactly one choice: {path}")
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise ValueError(f"raw response choice must contain textual content: {path}")
    return validate_score(json.loads(content))


def _run_packet_set(
    run_dir: Path,
    model: str,
    *,
    packet_dir: Path,
    output_dir: Path,
    ledger_path: Path,
    rerun_incomplete: bool = False,
) -> dict[str, Any]:
    """Run the frozen MQM contract over an explicitly selected packet set."""
    if model != "gpt-4o":
        raise ValueError("automated MQM reuses the frozen E01 model gpt-4o")
    root = repo_root(run_dir)
    packet_files = sorted(packet_dir.glob("*.json"))
    if not packet_files:
        raise ValueError(f"automated MQM packet directory is empty: {packet_dir}")
    prompt_path = root / "evaluation/e01/mqm/prompt.txt"
    schema_path = root / "evaluation/e01/mqm/response_schema.json"
    prompt = prompt_path.read_text(encoding="utf-8")
    schema = read_json(schema_path)
    packet_hashes = {path.stem: sha256_file(path) for path in packet_files}
    api_key = os.environ.get("OPENAI_API_KEY")
    if ledger_path.exists():
        ledger = read_json(ledger_path)
        actual = {str(value["packet_id"]): str(value["packet_sha256"]) for value in ledger.get("items", [])}
        if actual != packet_hashes or ledger.get("model") != model:
            raise ValueError("existing automated MQM ledger does not match packet set/model")
        locked = ledger.get("response_lock", {}).get("locked") is True
        if rerun_incomplete:
            previous_counts = dict(
                ledger.get("response_lock", {}).get("terminal_status_counts", {})
            )
            reset_count = _reset_incomplete_items(ledger)
            if reset_count:
                ledger["response_lock"] = {
                    "locked": False,
                    "reopened_from": "RERUN_INCOMPLETE",
                    "previous_terminal_status_counts": previous_counts,
                    "reset_items": reset_count,
                }
                write_json(ledger_path, ledger)
            elif locked:
                return {
                    "status": "ALREADY_LOCKED",
                    "terminal_status_counts": ledger["response_lock"]["terminal_status_counts"],
                    "started_calls": sum(bool(value.get("started")) for value in ledger["items"]),
                }
        elif locked:
            missing_key_stop = bool(api_key) and all(
                not value.get("started")
                and value.get("terminal_status") == "NOT_STARTED_EXTERNAL_STOP"
                and value.get("failure_type") == "MISSING_API_KEY"
                for value in ledger["items"]
            )
            if not missing_key_stop:
                return {
                    "status": "ALREADY_LOCKED",
                    "terminal_status_counts": ledger["response_lock"]["terminal_status_counts"],
                    "started_calls": sum(bool(value.get("started")) for value in ledger["items"]),
                }
            for value in ledger["items"]:
                value["terminal_status"] = None
                value.pop("failure_type", None)
            ledger["response_lock"] = {"locked": False, "reopened_from": "MISSING_API_KEY_ZERO_CALL_STOP"}
            write_json(ledger_path, ledger)
    else:
        ledger = {
            "schema_version": 1,
            "run_id": run_dir.name,
            "model": model,
            "prompt_path": "evaluation/e01/mqm/prompt.txt",
            "prompt_sha256": sha256_file(prompt_path),
            "response_schema_path": "evaluation/e01/mqm/response_schema.json",
            "response_schema_sha256": sha256_file(schema_path),
            "parameters": {"temperature": 0, "max_tokens": 1200, "max_retries": 0},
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
    client = None
    if api_key:
        from openai import OpenAI

        client = OpenAI(api_key=api_key, max_retries=0)
    scores: dict[str, dict[str, Any]] = {}
    for item in ledger["items"]:
        if item.get("terminal_status") != "SCORED":
            continue
        response_path = item.get("response_path")
        if not response_path:
            raise ValueError(f"SCORED item has no raw response path: {item['packet_id']}")
        scores[item["packet_id"]] = _score_from_raw(root / str(response_path))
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
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": json.dumps(packet, ensure_ascii=False, sort_keys=True)},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "seam_mqm_evaluation",
                        "strict": True,
                        "schema": schema,
                    },
                },
                temperature=0,
                max_tokens=1200,
            )
        except Exception as error:
            failure_type, shared_stop = _failure_kind(error)
            item["failure_type"] = failure_type
            item["terminal_status"] = "SUBMISSION_AMBIGUOUS" if failure_type == "NETWORK_OR_TIMEOUT" else "REQUEST_FAILED"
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
            score = validate_score(json.loads(choices[0].message.content))
        except (ValueError, TypeError, json.JSONDecodeError):
            item["terminal_status"] = "INVALID_RESPONSE"
            item["failure_type"] = "INVALID_RESPONSE"
        else:
            item["terminal_status"] = "SCORED"
            scores[item["packet_id"]] = score
        write_json(ledger_path, ledger)
    counts = dict(sorted(Counter(value["terminal_status"] for value in ledger["items"]).items()))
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
        "status": "COMPLETE" if counts.get("SCORED", 0) == len(rows) else "COMPLETE_WITH_FAILURES",
        "packets": len(rows),
        "started_calls": sum(bool(value.get("started")) for value in ledger["items"]),
        "terminal_status_counts": counts,
    }


def run(
    run_dir: Path, model: str, *, rerun_incomplete: bool = False
) -> dict[str, Any]:
    root = repo_root(run_dir)
    return _run_packet_set(
        run_dir,
        model,
        packet_dir=run_dir / "automated_judge/packets",
        output_dir=run_dir / "automated_judge",
        ledger_path=root / ".runtime/evaluation" / run_dir.name / "automated_mqm_run.json",
        rerun_incomplete=rerun_incomplete,
    )


__all__ = [
    "RERUN_INCOMPLETE_STATUSES",
    "TERMINAL_STATUSES",
    "run",
]

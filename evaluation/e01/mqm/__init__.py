"""Single-call automated MQM evaluation for the frozen E01 seam packets."""

from __future__ import annotations

import hashlib
import json
import os
from collections import Counter
from pathlib import Path
from typing import Any

EXPECTED_PACKETS = 25
TERMINAL_STATUSES = {
    "SCORED",
    "INVALID_RESPONSE",
    "REQUEST_FAILED",
    "NOT_STARTED_EXTERNAL_STOP",
    "SUBMISSION_AMBIGUOUS",
}
SEVERITY_WEIGHTS = {"minor": 1, "major": 5, "critical": 10}


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def _repo_root(path: Path) -> Path:
    current = path.resolve()
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    raise ValueError("path is not inside the repository")


def _validate_error(value: Any, index: int) -> dict[str, str]:
    if not isinstance(value, dict):
        raise ValueError(f"errors[{index}] must be an object")
    if set(value) != {"type", "severity", "evidence"}:
        raise ValueError(f"errors[{index}] has unexpected fields")
    error_type = value["type"]
    severity = value["severity"]
    evidence = value["evidence"]
    if not isinstance(error_type, str) or not error_type.strip():
        raise ValueError(f"errors[{index}].type must be a non-empty string")
    if severity not in SEVERITY_WEIGHTS:
        raise ValueError(f"errors[{index}].severity is invalid")
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError(f"errors[{index}].evidence must be a non-empty string")
    return {
        "type": error_type.strip(),
        "severity": severity,
        "evidence": evidence.strip(),
    }


def validate_score(value: Any) -> dict[str, Any]:
    """Validate a structured response without repairing or coercing it."""
    if not isinstance(value, dict):
        raise ValueError("response must be a JSON object")
    expected = {
        "adequacy",
        "fluency",
        "coherence",
        "omission",
        "duplication",
        "boundary_break",
        "errors",
    }
    if set(value) != expected:
        raise ValueError("response has missing or unexpected fields")
    result: dict[str, Any] = {}
    for name in ("adequacy", "fluency", "coherence"):
        score = value[name]
        if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 4:
            raise ValueError(f"{name} must be an integer from 0 through 4")
        result[name] = score
    for name in ("omission", "duplication", "boundary_break"):
        flag = value[name]
        if not isinstance(flag, bool):
            raise ValueError(f"{name} must be a boolean")
        result[name] = flag
    errors = value["errors"]
    if not isinstance(errors, list):
        raise ValueError("errors must be an array")
    result["errors"] = [_validate_error(error, index) for index, error in enumerate(errors)]
    return result


def calculate_penalty(score: dict[str, Any]) -> int:
    return sum(SEVERITY_WEIGHTS[error["severity"]] for error in score["errors"])


def smoke_test() -> dict[str, Any]:
    fixture = {
        "adequacy": 3,
        "fluency": 4,
        "coherence": 2,
        "omission": True,
        "duplication": False,
        "boundary_break": True,
        "errors": [
            {"type": "accuracy/omission", "severity": "major", "evidence": "missing clause"},
            {"type": "seam/boundary", "severity": "minor", "evidence": "abrupt join"},
            {"type": "accuracy", "severity": "critical", "evidence": "meaning reversed"},
        ],
    }
    parsed = validate_score(fixture)
    penalty = calculate_penalty(parsed)
    if parsed != fixture or penalty != 16:
        raise AssertionError("schema parsing or penalty calculation failed")
    return {"status": "PASS", "penalty": penalty}


def _packet_files(packet_dir: Path) -> list[Path]:
    files = sorted(packet_dir.glob("*.json"))
    if len(files) != EXPECTED_PACKETS:
        raise ValueError(f"found {len(files)} packets; expected {EXPECTED_PACKETS}")
    packet_ids: list[str] = []
    for path in files:
        packet = _read_json(path)
        packet_id = packet.get("packet_id")
        if packet_id != path.stem:
            raise ValueError(f"packet ID does not match filename: {path.name}")
        if packet.get("family") != "positive_seam_mqm":
            raise ValueError(f"unexpected packet family: {path.name}")
        packet_ids.append(str(packet_id))
    if len(set(packet_ids)) != EXPECTED_PACKETS:
        raise ValueError("packet IDs are not unique")
    return files


def _new_ledger(
    packet_files: list[Path],
    packet_dir: Path,
    output_dir: Path,
    model: str,
    prompt_path: Path,
    schema_path: Path,
    root: Path,
) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "model": model,
        "packet_directory": _relative(packet_dir, root),
        "prompt_sha256": _sha256(prompt_path),
        "response_schema_sha256": _sha256(schema_path),
        "response_lock": {"locked": False},
        "items": [
            {
                "packet_id": path.stem,
                "packet_sha256": _sha256(path),
                "started": False,
                "request_id": None,
                "response_path": None,
                "usage": None,
                "terminal_status": None,
            }
            for path in packet_files
        ],
        "item_results_path": _relative(output_dir / "item_results.jsonl", root),
    }


def _validate_ledger(
    ledger: dict[str, Any],
    packet_files: list[Path],
    model: str,
    prompt_path: Path,
    schema_path: Path,
) -> None:
    if ledger.get("model") != model:
        raise ValueError("existing run ledger uses a different model")
    if ledger.get("prompt_sha256") != _sha256(prompt_path):
        raise ValueError("existing run ledger uses a different prompt")
    if ledger.get("response_schema_sha256") != _sha256(schema_path):
        raise ValueError("existing run ledger uses a different response schema")
    items = ledger.get("items")
    if not isinstance(items, list) or len(items) != EXPECTED_PACKETS:
        raise ValueError("existing run ledger does not contain 25 items")
    expected = {path.stem: _sha256(path) for path in packet_files}
    actual = {
        item.get("packet_id"): item.get("packet_sha256")
        for item in items
        if isinstance(item, dict)
    }
    if actual != expected:
        raise ValueError("packet set or hashes differ from the existing run ledger")
    for item in items:
        terminal = item.get("terminal_status")
        if terminal is not None and terminal not in TERMINAL_STATUSES:
            raise ValueError("existing run ledger has an invalid terminal status")
        if item.get("started") is True and terminal is None:
            raise ValueError(
                f"{item.get('packet_id')} was already started without a terminal status; refusing to resend"
            )


def _usage_payload(completion: Any) -> dict[str, Any] | None:
    usage = getattr(completion, "usage", None)
    if usage is None:
        return None
    if hasattr(usage, "model_dump"):
        return usage.model_dump(mode="json", exclude_none=True)
    return None


def _request_id(completion: Any) -> str | None:
    value = getattr(completion, "_request_id", None)
    if value:
        return str(value)
    value = getattr(completion, "id", None)
    return str(value) if value else None


def _raw_payload(completion: Any, request_id: str | None) -> dict[str, Any]:
    if not hasattr(completion, "model_dump"):
        raise ValueError("API response cannot be serialized")
    return {
        "request_id": request_id,
        "response": completion.model_dump(mode="json", exclude_none=True),
    }


def _completion_text(completion: Any) -> str:
    choices = getattr(completion, "choices", None)
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError("response must contain exactly one choice")
    content = getattr(getattr(choices[0], "message", None), "content", None)
    if not isinstance(content, str) or not content.strip():
        raise ValueError("response choice has no JSON content")
    return content


def _failure_kind(exception: Exception) -> tuple[str, bool]:
    """Return a sanitized failure kind and whether remaining calls must stop."""
    import openai

    if isinstance(exception, openai.AuthenticationError):
        return "AUTHENTICATION", True
    if isinstance(exception, openai.RateLimitError):
        return "QUOTA_OR_RATE_LIMIT", True
    if isinstance(exception, openai.PermissionDeniedError):
        return "MODEL_OR_ACCOUNT_PERMISSION", True
    if isinstance(exception, openai.NotFoundError):
        return "MODEL_UNAVAILABLE", True
    if isinstance(exception, (openai.APIConnectionError, openai.APITimeoutError)):
        return "NETWORK_OR_TIMEOUT", True
    if isinstance(exception, openai.BadRequestError):
        return "BAD_REQUEST", False
    if isinstance(exception, openai.APIStatusError):
        return f"HTTP_{exception.status_code}", False
    return "CLIENT_RUNTIME", False


def _item_result(item: dict[str, Any], score: dict[str, Any] | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "schema_version": 1,
        "packet_id": item["packet_id"],
        "packet_sha256": item["packet_sha256"],
        "terminal_status": item["terminal_status"],
        "request_id": item.get("request_id"),
        "response_path": item.get("response_path"),
        "usage": item.get("usage"),
    }
    if item.get("failure_type"):
        result["failure_type"] = item["failure_type"]
    if score is not None:
        result.update(
            {
                "adequacy": score["adequacy"],
                "fluency": score["fluency"],
                "coherence": score["coherence"],
                "omission": score["omission"],
                "duplication": score["duplication"],
                "boundary_break": score["boundary_break"],
                "errors": score["errors"],
                "penalty": calculate_penalty(score),
            }
        )
    return result


def _write_item_results(path: Path, results: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n" for value in results)
    path.write_text(text, encoding="utf-8")


def run_evaluation(packet_dir: Path, model: str) -> dict[str, Any]:
    """Send each as-yet-unstarted frozen packet exactly once."""
    if model != "gpt-4o":
        raise ValueError("P06 requires --model gpt-4o")
    root = _repo_root(packet_dir)
    module_dir = root / "evaluation/e01/mqm"
    output_dir = root / "evaluation/e01/results/automated_mqm"
    runtime_dir = root / ".runtime/e01/mqm"
    prompt_path = module_dir / "prompt.txt"
    schema_path = module_dir / "response_schema.json"
    ledger_path = runtime_dir / "run.json"
    packet_files = _packet_files(packet_dir)
    prompt = prompt_path.read_text(encoding="utf-8")
    response_schema = _read_json(schema_path)
    if ledger_path.exists():
        ledger = _read_json(ledger_path)
        _validate_ledger(ledger, packet_files, model, prompt_path, schema_path)
    else:
        ledger = _new_ledger(
            packet_files,
            packet_dir,
            output_dir,
            model,
            prompt_path,
            schema_path,
            root,
        )
        _write_json(ledger_path, ledger)

    if ledger.get("response_lock", {}).get("locked") is True:
        return {"status": "ALREADY_LOCKED", "terminal_status_counts": dict(Counter(item["terminal_status"] for item in ledger["items"]))}

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set")

    from openai import OpenAI

    client = OpenAI(api_key=api_key, max_retries=0)
    paths = {path.stem: path for path in packet_files}
    scores: dict[str, dict[str, Any]] = {}
    stop_reason: str | None = None
    for item in ledger["items"]:
        if item["terminal_status"] == "SCORED":
            response_path = root / str(item["response_path"])
            raw = _read_json(response_path)
            scores[item["packet_id"]] = validate_score(
                json.loads(_completion_text_from_raw(raw))
            )
        if item["terminal_status"] is not None:
            continue
        if stop_reason is not None:
            item["terminal_status"] = "NOT_STARTED_EXTERNAL_STOP"
            item["failure_type"] = stop_reason
            _write_json(ledger_path, ledger)
            continue

        packet_path = paths[item["packet_id"]]
        packet = _read_json(packet_path)
        item["started"] = True
        _write_json(ledger_path, ledger)
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": prompt},
                    {
                        "role": "user",
                        "content": json.dumps(packet, ensure_ascii=False, sort_keys=True),
                    },
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "seam_mqm_evaluation",
                        "strict": True,
                        "schema": response_schema,
                    },
                },
                temperature=0,
                max_tokens=1200,
            )
        except Exception as exception:
            failure_type, shared_stop = _failure_kind(exception)
            item["failure_type"] = failure_type
            if failure_type == "NETWORK_OR_TIMEOUT":
                item["terminal_status"] = "SUBMISSION_AMBIGUOUS"
            else:
                item["terminal_status"] = "REQUEST_FAILED"
            request_id = getattr(exception, "request_id", None)
            item["request_id"] = str(request_id) if request_id else None
            _write_json(ledger_path, ledger)
            if shared_stop:
                stop_reason = failure_type
            continue

        request_id = _request_id(completion)
        item["request_id"] = request_id
        item["usage"] = _usage_payload(completion)
        raw_path = output_dir / "raw" / f"{item['packet_id']}.json"
        _write_json(raw_path, _raw_payload(completion, request_id))
        item["response_path"] = _relative(raw_path, root)
        try:
            parsed = json.loads(_completion_text(completion))
            score = validate_score(parsed)
        except (ValueError, TypeError, json.JSONDecodeError):
            item["terminal_status"] = "INVALID_RESPONSE"
            item["failure_type"] = "INVALID_RESPONSE"
        else:
            item["terminal_status"] = "SCORED"
            scores[item["packet_id"]] = score
        _write_json(ledger_path, ledger)

    for item in ledger["items"]:
        if item["terminal_status"] not in TERMINAL_STATUSES:
            raise ValueError(f"{item['packet_id']} does not have a legal terminal status")
    ledger["response_lock"] = {
        "locked": True,
        "item_count": len(ledger["items"]),
        "terminal_status_counts": dict(
            sorted(Counter(item["terminal_status"] for item in ledger["items"]).items())
        ),
    }
    _write_json(ledger_path, ledger)
    results = [_item_result(item, scores.get(item["packet_id"])) for item in ledger["items"]]
    _write_item_results(output_dir / "item_results.jsonl", results)
    return {
        "status": "BLOCKED" if stop_reason else "COMPLETE",
        "terminal_status_counts": ledger["response_lock"]["terminal_status_counts"],
    }


def _completion_text_from_raw(raw: dict[str, Any]) -> str:
    response = raw.get("response")
    if not isinstance(response, dict):
        raise ValueError("raw response has no response object")
    choices = response.get("choices")
    if not isinstance(choices, list) or len(choices) != 1:
        raise ValueError("raw response must contain exactly one choice")
    message = choices[0].get("message") if isinstance(choices[0], dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content.strip():
        raise ValueError("raw response choice has no JSON content")
    return content


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path}:{line_number} must be a JSON object")
        results.append(value)
    return results


def _scope_row(
    arm: str,
    scope: str,
    value: str,
    items: list[dict[str, Any]],
) -> dict[str, Any]:
    scored = [item for item in items if item["terminal_status"] == "SCORED"]
    total = len(items)
    scored_count = len(scored)

    def mean(field: str) -> float | None:
        if not scored:
            return None
        return sum(item[field] for item in scored) / scored_count

    return {
        "arm": arm,
        "scope": scope,
        "value": value,
        "total_packets": total,
        "scored_packets": scored_count,
        "coverage": scored_count / total if total else None,
        "adequacy_mean": mean("adequacy"),
        "fluency_mean": mean("fluency"),
        "coherence_mean": mean("coherence"),
        "mqm_penalty_mean": mean("penalty"),
        "omission_rate": mean("omission"),
        "duplication_rate": mean("duplication"),
        "boundary_break_rate": mean("boundary_break"),
    }


def aggregate_results(blind_map_path: Path) -> dict[str, Any]:
    root = _repo_root(blind_map_path)
    ledger_path = root / ".runtime/e01/mqm/run.json"
    ledger = _read_json(ledger_path)
    if ledger.get("response_lock", {}).get("locked") is not True:
        raise ValueError("responses are not locked; refusing to unblind")
    ledger_items = ledger.get("items")
    if not isinstance(ledger_items, list) or len(ledger_items) != EXPECTED_PACKETS:
        raise ValueError("run ledger does not contain 25 items")
    if any(item.get("terminal_status") not in TERMINAL_STATUSES for item in ledger_items):
        raise ValueError("run ledger contains an illegal or missing terminal status")

    output_dir = root / "evaluation/e01/results/automated_mqm"
    items = _load_jsonl(output_dir / "item_results.jsonl")
    if len(items) != EXPECTED_PACKETS:
        raise ValueError(f"item results contain {len(items)} rows; expected 25")
    item_ids = [item.get("packet_id") for item in items]
    if len(set(item_ids)) != EXPECTED_PACKETS:
        raise ValueError("item results do not contain 25 unique packet IDs")
    ledger_states = {item["packet_id"]: item["terminal_status"] for item in ledger_items}
    if {item["packet_id"]: item["terminal_status"] for item in items} != ledger_states:
        raise ValueError("item result terminal states differ from the run ledger")

    blind_map = _read_json(blind_map_path)
    arm = blind_map.get("arm")
    if arm != "gpt4o_terms":
        raise ValueError("blind map is not the frozen single arm")
    blind_items = blind_map.get("items")
    if not isinstance(blind_items, dict):
        raise ValueError("blind map items must be an object")
    joined: list[dict[str, Any]] = []
    for item in items:
        identity = blind_items.get(item["packet_id"])
        if not isinstance(identity, dict):
            raise ValueError(f"blind map omits {item['packet_id']}")
        if identity.get("arm") != arm:
            raise ValueError(f"blind map arm differs for {item['packet_id']}")
        joined.append(
            {
                **item,
                "document_id": str(identity.get("document_id")),
                "direction": str(identity.get("direction")),
                "boundary_kind": str(identity.get("boundary_kind")),
            }
        )

    rows = [_scope_row(str(arm), "overall", "overall", joined)]
    for scope in ("document", "direction"):
        field = "document_id" if scope == "document" else "direction"
        for value in sorted({item[field] for item in joined}):
            rows.append(
                _scope_row(
                    str(arm),
                    scope,
                    value,
                    [item for item in joined if item[field] == value],
                )
            )
    metric_payload = {"schema_version": 1, "rows": rows}
    _write_json(output_dir / "metric_rows.json", metric_payload)

    status_counts = dict(sorted(Counter(item["terminal_status"] for item in joined).items()))
    coverage_payload = {
        "schema_version": 1,
        "arm": arm,
        "fixed_positive_seam_packets": EXPECTED_PACKETS,
        "observed_packets": len(joined),
        "terminal_status_counts": status_counts,
        "all_items_terminal": sum(status_counts.values()) == EXPECTED_PACKETS,
        "scored_packets": status_counts.get("SCORED", 0),
        "coverage": status_counts.get("SCORED", 0) / EXPECTED_PACKETS,
        "scopes": [
            {
                "scope": row["scope"],
                "value": row["value"],
                "total_packets": row["total_packets"],
                "scored_packets": row["scored_packets"],
                "coverage": row["coverage"],
            }
            for row in rows
        ],
    }
    _write_json(output_dir / "coverage_summary.json", coverage_payload)
    return {
        "status": "PASS",
        "rows": len(rows),
        "terminal_status_counts": status_counts,
    }


__all__ = [
    "aggregate_results",
    "calculate_penalty",
    "run_evaluation",
    "smoke_test",
    "validate_score",
]

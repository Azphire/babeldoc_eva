"""Resumable independent A/B/C execution for existing agent-proxy packets."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import mimetypes
import os
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any

from . import read_json
from . import write_json
from .manifest import canonical_sha256
from .manifest import repo_root
from .review import _answer_errors
from .review import build_disagreement_bundle
from .review import write_reviewer_payload
from .run_single_baseline import _load_api_key

DEFAULT_BATCH_SIZE = 6


def _resolve(value: str | Path, root: Path) -> Path:
    path = Path(value)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def _answer_schema(family: str, packet_ids: list[str]) -> dict[str, Any]:
    common = {
        "packet_id": {"type": "string", "enum": packet_ids},
        "status": {"type": "string", "enum": ["SCORED", "NOT_SCORABLE"]},
        "rationale": {"type": "string"},
    }
    if family == "positive_seam_mqm":
        properties = {
            **common,
            "scores": {
                "type": "object",
                "properties": {
                    name: {"type": "number", "minimum": 0, "maximum": 100}
                    for name in (
                        "adequacy",
                        "fluency",
                        "coherence",
                        "omission",
                        "duplication",
                        "boundary_integrity",
                        "mqm",
                    )
                },
                "required": [
                    "adequacy",
                    "fluency",
                    "coherence",
                    "omission",
                    "duplication",
                    "boundary_integrity",
                    "mqm",
                ],
                "additionalProperties": False,
            },
            "categories": {
                "type": "object",
                "properties": {
                    name: {"type": "boolean"}
                    for name in ("omission", "duplication", "boundary_break")
                },
                "required": ["omission", "duplication", "boundary_break"],
                "additionalProperties": False,
            },
            "mqm_errors": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "category": {"type": "string"},
                        "severity": {"type": "string"},
                        "description": {"type": "string"},
                    },
                    "required": ["category", "severity", "description"],
                    "additionalProperties": False,
                },
            },
        }
        required = [*common, "scores", "categories", "mqm_errors"]
    elif family == "page_visual":
        properties = {
            **common,
            "layout_quality": {
                "anyOf": [
                    {"type": "integer", "minimum": 1, "maximum": 5},
                    {"type": "null"},
                ]
            },
            "defects": {
                "type": "object",
                "properties": {
                    name: {"type": "boolean"}
                    for name in (
                        "abnormal_whitespace",
                        "fragments",
                        "overflow",
                        "overlap",
                    )
                },
                "required": [
                    "abnormal_whitespace",
                    "fragments",
                    "overflow",
                    "overlap",
                ],
                "additionalProperties": False,
            },
        }
        required = [*common, "layout_quality", "defects"]
    else:
        properties = {**common, "decision": {"type": "string"}}
        required = [*common, "decision"]
    return {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }


def _batch_schema(family: str, packet_ids: list[str]) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "items": _answer_schema(family, packet_ids),
                "minItems": len(packet_ids),
                "maxItems": len(packet_ids),
            }
        },
        "required": ["items"],
        "additionalProperties": False,
    }


def _image(path: Path) -> dict[str, Any]:
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return {
        "type": "image_url",
        "image_url": {"url": f"data:{mime};base64,{encoded}", "detail": "low"},
    }


def _content(tasks: list[dict[str, Any]], root: Path) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for task in tasks:
        result.append(
            {
                "type": "text",
                "text": json.dumps(
                    {
                        "packet_id": task["packet_id"],
                        "packet": task["packet"],
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                ),
            }
        )
        for raw in task.get("png_paths", []):
            result.append(_image(_resolve(str(raw), root)))
    return result


def _validate_batch(
    answer: Any, tasks: list[dict[str, Any]], family: str
) -> list[dict[str, Any]]:
    if not isinstance(answer, dict) or not isinstance(answer.get("items"), list):
        raise ValueError("review batch must contain an items array")
    expected = {str(value["packet_id"]): value for value in tasks}
    rows = {
        str(value.get("packet_id")): value
        for value in answer["items"]
        if isinstance(value, dict)
    }
    if set(rows) != set(expected) or len(rows) != len(answer["items"]):
        raise ValueError("review batch item universe mismatch")
    result: list[dict[str, Any]] = []
    for packet_id in sorted(rows):
        row = dict(rows[packet_id])
        errors = _answer_errors(family, row, expected[packet_id].get("packet", {}))
        if errors:
            raise ValueError(f"{packet_id}: {'; '.join(errors)}")
        result.append(row)
    return result


def _call(
    client: Any,
    model: str,
    effort: str,
    role: str,
    family: str,
    rubric: dict[str, Any],
    tasks: list[dict[str, Any]],
    root: Path,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    packet_ids = [str(task["packet_id"]) for task in tasks]
    system = (
        f"You are independent anonymous Reviewer {role}. Apply only the supplied rubric. "
        "Judge each packet independently from its packet and immediately following images. "
        "Do not infer hidden project state or compare packets. Return every packet exactly once.\n\n"
        + json.dumps(rubric, ensure_ascii=False, sort_keys=True)
    )
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": _content(tasks, root)},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": f"agent_proxy_{family}",
                "strict": True,
                "schema": _batch_schema(family, packet_ids),
            },
        },
        reasoning_effort=effort,
        max_completion_tokens=8000,
    )
    if len(completion.choices) != 1 or not isinstance(
        completion.choices[0].message.content, str
    ):
        raise ValueError("review batch response lacks one textual choice")
    rows = _validate_batch(
        json.loads(completion.choices[0].message.content), tasks, family
    )
    usage = getattr(completion, "usage", None)
    return rows, {
        "request_id": str(
            getattr(completion, "_request_id", None)
            or getattr(completion, "id", None)
            or ""
        )
        or None,
        "usage": usage.model_dump(mode="json", exclude_none=True)
        if hasattr(usage, "model_dump")
        else None,
    }


def _groups(
    tasks: list[dict[str, Any]], batch_size: int
) -> list[tuple[str, list[dict[str, Any]]]]:
    by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for task in tasks:
        by_family[str(task["family"])].append(task)
    result: list[tuple[str, list[dict[str, Any]]]] = []
    for family, values in sorted(by_family.items()):
        ordered = sorted(values, key=lambda value: str(value["packet_id"]))
        for index in range(0, len(ordered), batch_size):
            result.append((family, ordered[index : index + batch_size]))
    return result


def _ledger_path(arm_dir: Path, root: Path) -> Path:
    relative = arm_dir.resolve().relative_to(root).as_posix()
    digest = hashlib.sha256(relative.encode("utf-8")).hexdigest()[:16]
    return root / ".runtime/evaluation" / f"agent_review_{digest}.json"


def run(
    arm_dir: Path,
    model: str,
    effort: str,
    *,
    batch_size: int = DEFAULT_BATCH_SIZE,
    rerun_incomplete: bool = False,
) -> dict[str, Any]:
    arm_dir = arm_dir.resolve()
    root = repo_root(arm_dir)
    _load_api_key(root)
    dispatch = read_json(arm_dir / "agent_proxy/dispatch.json")
    tasks = dispatch.get("items", [])
    if not isinstance(tasks, list):
        raise ValueError("agent proxy dispatch items must be an array")
    groups = _groups(tasks, batch_size)
    metadata = {
        "schema_version": 1,
        "model": model,
        "reasoning_effort": effort,
        "batch_size": batch_size,
        "dispatch_sha256": canonical_sha256(dispatch),
        "groups": [
            {
                "group_id": f"{family}:{index:04d}",
                "family": family,
                "packet_ids": [value["packet_id"] for value in batch],
            }
            for index, (family, batch) in enumerate(groups, 1)
        ],
    }
    ledger_path = _ledger_path(arm_dir, root)
    if ledger_path.is_file():
        ledger = read_json(ledger_path)
        for key, value in metadata.items():
            if ledger.get(key) != value:
                raise ValueError(f"agent review ledger mismatch: {key}")
    else:
        ledger = {
            **metadata,
            "calls": {
                role: {
                    value["group_id"]: {"status": "PENDING"}
                    for value in metadata["groups"]
                }
                for role in ("A", "B")
            },
        }
        write_json(ledger_path, ledger)
    from openai import OpenAI

    client = OpenAI(api_key=os.environ["OPENAI_API_KEY"], max_retries=0)
    answers_by_role: dict[str, list[dict[str, Any]]] = {"A": [], "B": []}
    for role in ("A", "B"):
        for index, (family, batch) in enumerate(groups, 1):
            group_id = metadata["groups"][index - 1]["group_id"]
            state = ledger["calls"][role][group_id]
            if state.get("status") == "SCORED":
                answers_by_role[role].extend(state["answers"])
                print(
                    f"AGENT_REVIEW {role} {index}/{len(groups)} {group_id} CACHED",
                    flush=True,
                )
                continue
            if state.get("status") == "FAILED" and not rerun_incomplete:
                raise ValueError(
                    f"cached failed agent review batch {role}/{group_id}; use --rerun-incomplete"
                )
            state.clear()
            state["status"] = "STARTED"
            write_json(ledger_path, ledger)
            try:
                answers, call_metadata = _call(
                    client,
                    model,
                    effort,
                    role,
                    family,
                    dispatch["rubrics"][family],
                    batch,
                    root,
                )
            except Exception as error:
                state.update(
                    {
                        "status": "FAILED",
                        "error_class": type(error).__name__,
                        "error_message": str(error)[:1000],
                    }
                )
                write_json(ledger_path, ledger)
                raise
            state.update(
                {"status": "SCORED", "answers": answers, **call_metadata}
            )
            write_json(ledger_path, ledger)
            answers_by_role[role].extend(answers)
            print(
                f"AGENT_REVIEW {role} {index}/{len(groups)} {group_id} SCORED",
                flush=True,
            )
        payload = {
            "schema_version": 1,
            "review_type": "AGENT_PROXY",
            "reviewer_role": role,
            "locked": True,
            "model": model,
            "reasoning_effort": effort,
            "items": sorted(
                answers_by_role[role], key=lambda value: str(value["packet_id"])
            ),
        }
        write_reviewer_payload(arm_dir, payload, role)
    disagreement = build_disagreement_bundle(arm_dir)
    c_tasks = disagreement.get("items", [])
    c_answers: list[dict[str, Any]] = []
    c_ledger = ledger.setdefault("C", {})
    # Reviewer C is kept item-local. It may adopt A/B or emit a fresh validated
    # answer, and receives only actual substantive disagreements.
    for index, task in enumerate(c_tasks, 1):
        family = str(task["family"])
        c_task = deepcopy(task)
        packet_id = str(task["packet_id"])
        state = c_ledger.setdefault(packet_id, {"status": "PENDING"})
        if state.get("status") == "SCORED":
            c_answers.append(state["answer"])
            print(
                f"AGENT_REVIEW C {index}/{len(c_tasks)} {packet_id} CACHED",
                flush=True,
            )
            continue
        if state.get("status") in {"FAILED", "STARTED"} and not rerun_incomplete:
            raise ValueError(
                f"cached incomplete Reviewer C item {packet_id}; use --rerun-incomplete"
            )
        system = (
            "You are Reviewer C. Resolve this one substantive A/B disagreement using "
            "only the anonymous packet, images, rubric, and locked answers. Return either "
            "adopt_A or adopt_B when one answer is better."
        )
        c_schema = {
            "type": "object",
            "properties": {
                "packet_id": {"type": "string"},
                "resolution": {"type": "string", "enum": ["adopt_A", "adopt_B"]},
                "rationale": {"type": "string"},
            },
            "required": ["packet_id", "resolution", "rationale"],
            "additionalProperties": False,
        }
        content = [
            {
                "type": "text",
                "text": json.dumps(
                    {
                        "rubric": dispatch["rubrics"][family],
                        "packet_id": packet_id,
                        "packet": c_task["packet"],
                        "answer_A": c_task["answer_A"],
                        "answer_B": c_task["answer_B"],
                    },
                    ensure_ascii=False,
                    sort_keys=True,
                ),
            },
            *[_image(_resolve(str(value), root)) for value in task.get("png_paths", [])],
        ]
        state.clear()
        state["status"] = "STARTED"
        write_json(ledger_path, ledger)
        try:
            completion = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": content},
                ],
                response_format={
                    "type": "json_schema",
                    "json_schema": {
                        "name": "agent_proxy_adjudication",
                        "strict": True,
                        "schema": c_schema,
                    },
                },
                reasoning_effort=effort,
                max_completion_tokens=2000,
            )
            answer = json.loads(completion.choices[0].message.content)
        except Exception as error:
            state.update(
                {
                    "status": "FAILED",
                    "error_class": type(error).__name__,
                    "error_message": str(error)[:1000],
                }
            )
            write_json(ledger_path, ledger)
            raise
        if answer.get("packet_id") != packet_id:
            raise ValueError(f"Reviewer C packet mismatch: {packet_id}")
        state.update({"status": "SCORED", "answer": answer})
        write_json(ledger_path, ledger)
        c_answers.append(answer)
        print(
            f"AGENT_REVIEW C {index}/{len(c_tasks)} {packet_id} SCORED",
            flush=True,
        )
    c_payload = {
        "schema_version": 1,
        "review_type": "AGENT_PROXY",
        "reviewer_role": "C",
        "locked": True,
        "model": model,
        "reasoning_effort": effort,
        "items": sorted(c_answers, key=lambda value: str(value["packet_id"])),
    }
    write_reviewer_payload(arm_dir, c_payload, "C")
    return {
        "status": "COMPLETE",
        "tasks": len(tasks),
        "batches_per_reviewer": len(groups),
        "A_answers": len(answers_by_role["A"]),
        "B_answers": len(answers_by_role["B"]),
        "C_answers": len(c_answers),
    }


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument(
        "--reasoning-effort",
        choices=("low", "medium", "high", "xhigh"),
        default="medium",
    )
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--rerun-incomplete", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    root = repo_root()
    arm_dir = _resolve(args.run, root)
    result = run(
        arm_dir,
        args.model,
        args.reasoning_effort,
        batch_size=args.batch_size,
        rerun_incomplete=args.rerun_incomplete,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["run"]

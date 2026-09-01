"""Build neutral temporary A/B/C review bundles and map answers back."""

from __future__ import annotations

import argparse
import hashlib
import shutil
from copy import deepcopy
from pathlib import Path
from typing import Any

from . import read_json
from . import write_json
from .manifest import repo_root
from .review import write_reviewer_payload


def _anonymous_id(kind: str, value: str) -> str:
    digest = hashlib.sha256(f"t5-blind-review-v1:{kind}:{value}".encode()).hexdigest()
    return f"{kind.upper()}-{digest[:24]}"


def _copy_assets(paths: list[str], root: Path, output_dir: Path) -> list[str]:
    copied: list[str] = []
    image_dir = output_dir / "images"
    image_dir.mkdir(parents=True, exist_ok=True)
    for raw in paths:
        source = (
            (root / raw).resolve()
            if not Path(raw).is_absolute()
            else Path(raw).resolve()
        )
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        target = image_dir / f"IMG-{digest[:24]}{source.suffix.lower()}"
        if not target.exists():
            shutil.copy2(source, target)
        copied.append(target.relative_to(root).as_posix())
    return copied


def create_ab_bundle(
    arm_dirs: list[Path], output_dir: Path, private_map_path: Path
) -> dict[str, Any]:
    root = repo_root()
    output_dir = output_dir.resolve()
    if output_dir.exists():
        raise ValueError(f"blind bundle output already exists: {output_dir}")
    output_dir.mkdir(parents=True)
    items: list[dict[str, Any]] = []
    private: dict[str, dict[str, str]] = {}
    rubrics: dict[str, Any] = {}
    for arm_dir in arm_dirs:
        arm_dir = arm_dir.resolve()
        dispatch = read_json(arm_dir / "agent_proxy/dispatch.json")
        rubrics.update(dispatch.get("rubrics", {}))
        for item in dispatch.get("items", []):
            original_id = str(item["packet_id"])
            source_key = f"{arm_dir.as_posix()}:{original_id}"
            anonymous_id = _anonymous_id("review", source_key)
            packet = deepcopy(item["packet"])
            packet["packet_id"] = anonymous_id
            neutral = {
                "packet_id": anonymous_id,
                "family": item["family"],
                "packet": packet,
                "png_paths": _copy_assets(
                    [str(value) for value in item.get("png_paths", [])],
                    root,
                    output_dir,
                ),
            }
            items.append(neutral)
            private[anonymous_id] = {
                "arm_dir": arm_dir.relative_to(root).as_posix(),
                "packet_id": original_id,
            }
    items.sort(key=lambda value: (str(value["family"]), str(value["packet_id"])))
    write_json(
        output_dir / "dispatch.json",
        {
            "schema_version": 1,
            "review_type": "AGENT_PROXY",
            "blindness": "Neutral IDs and copied neutral image names omit arm, run, document, and file identity.",
            "instruction": "Review every item independently. Do not inspect files outside this bundle and do not seek arm/document identity.",
            "output_schema": {
                "schema_version": 1,
                "review_type": "AGENT_PROXY",
                "reviewer_role": "A or B",
                "locked": True,
                "items": "array of flat {packet_id, status, rationale, ...family-specific answer fields}; do not wrap answers",
            },
            "rubrics": rubrics,
            "items": items,
        },
    )
    write_json(
        private_map_path,
        {"schema_version": 1, "kind": "AB", "items": private},
    )
    return {"items": len(items), "images": len(list((output_dir / "images").glob("*")))}


def create_c_bundle(
    arm_dirs: list[Path], output_dir: Path, private_map_path: Path
) -> dict[str, Any]:
    root = repo_root()
    output_dir = output_dir.resolve()
    if output_dir.exists():
        raise ValueError(f"blind bundle output already exists: {output_dir}")
    output_dir.mkdir(parents=True)
    items: list[dict[str, Any]] = []
    private: dict[str, dict[str, str]] = {}
    rubrics: dict[str, Any] = {}
    for arm_dir in arm_dirs:
        arm_dir = arm_dir.resolve()
        bundle = read_json(arm_dir / "agent_proxy/disagreements.json")
        rubrics.update(bundle.get("rubrics", {}))
        dispatch = read_json(arm_dir / "agent_proxy/dispatch.json")
        original_task = {
            str(value["packet_id"]): value for value in dispatch.get("items", [])
        }
        for item in bundle.get("items", []):
            original_id = str(item["packet_id"])
            source_key = f"{arm_dir.as_posix()}:{original_id}"
            anonymous_id = _anonymous_id("adjudication", source_key)
            neutral = deepcopy(item)
            neutral["packet_id"] = anonymous_id
            neutral["packet"]["packet_id"] = anonymous_id
            for answer_key in ("answer_A", "answer_B"):
                answer = neutral.get(answer_key)
                if isinstance(answer, dict):
                    answer["packet_id"] = anonymous_id
            neutral["png_paths"] = _copy_assets(
                [
                    str(value)
                    for value in original_task[original_id].get("png_paths", [])
                ],
                root,
                output_dir,
            )
            items.append(neutral)
            private[anonymous_id] = {
                "arm_dir": arm_dir.relative_to(root).as_posix(),
                "packet_id": original_id,
            }
    items.sort(key=lambda value: (str(value["family"]), str(value["packet_id"])))
    write_json(
        output_dir / "dispatch.json",
        {
            "schema_version": 1,
            "review_type": "AGENT_PROXY",
            "instruction": "Resolve only the supplied substantive A/B disagreements. Do not inspect files outside this bundle or seek arm/document identity.",
            "output_schema": {
                "schema_version": 1,
                "review_type": "AGENT_PROXY",
                "reviewer_role": "C",
                "locked": True,
                "items": "array of flat {packet_id, resolution, rationale, answer?}",
            },
            "rubrics": rubrics,
            "items": items,
        },
    )
    write_json(
        private_map_path,
        {"schema_version": 1, "kind": "C", "items": private},
    )
    return {"items": len(items), "images": len(list((output_dir / "images").glob("*")))}


def unblind(
    reviewer_payload_path: Path, private_map_path: Path, role: str
) -> dict[str, Any]:
    root = repo_root()
    payload = read_json(reviewer_payload_path)
    private = read_json(private_map_path)["items"]
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in payload.get("items", []):
        anonymous_id = str(row.get("packet_id"))
        identity = private.get(anonymous_id)
        if identity is None:
            raise ValueError(f"unexpected anonymous packet id: {anonymous_id}")
        mapped = deepcopy(row)
        mapped["packet_id"] = identity["packet_id"]
        grouped.setdefault(str(identity["arm_dir"]), []).append(mapped)
    expected = set(private)
    actual = {str(value.get("packet_id")) for value in payload.get("items", [])}
    if actual != expected:
        raise ValueError(
            f"anonymous reviewer universe mismatch: expected={len(expected)}, actual={len(actual)}"
        )
    counts: dict[str, int] = {}
    for arm_ref, rows in grouped.items():
        arm_dir = (root / arm_ref).resolve()
        mapped_payload = {
            "schema_version": 1,
            "review_type": "AGENT_PROXY",
            "reviewer_role": role,
            "locked": True,
            "items": rows,
        }
        write_reviewer_payload(arm_dir, mapped_payload, role)
        counts[arm_ref] = len(rows)
    return {"role": role, "arms": counts, "items": sum(counts.values())}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("create-ab", "create-c"):
        command = commands.add_parser(name)
        command.add_argument("--arm", type=Path, action="append", required=True)
        command.add_argument("--out", type=Path, required=True)
        command.add_argument("--private-map", type=Path, required=True)
    unblind_command = commands.add_parser("unblind")
    unblind_command.add_argument("--review", type=Path, required=True)
    unblind_command.add_argument("--private-map", type=Path, required=True)
    unblind_command.add_argument("--role", choices=("A", "B", "C"), required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "create-ab":
        result = create_ab_bundle(args.arm, args.out, args.private_map)
    elif args.command == "create-c":
        result = create_c_bundle(args.arm, args.out, args.private_map)
    else:
        result = unblind(args.review, args.private_map, args.role)
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["create_ab_bundle", "create_c_bundle", "unblind"]

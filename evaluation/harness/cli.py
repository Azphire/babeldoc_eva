"""Command line entry point for reusable evaluation runs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from evaluation.profiles.project_nea import discover as discover_project_nea
from evaluation.profiles.project_nuclear import discover as discover_project_nuclear
from evaluation.profiles.project_t3 import discover as discover_project_t3
from evaluation.profiles.project_t4 import discover as discover_project_t4
from evaluation.profiles.project_t5 import discover as discover_project_t5
from evaluation.profiles.single_publication import supports_baseline_comparison
from evaluation.profiles.single_publication import write_m0_records

from . import read_json
from . import write_json
from .baseline_reference import prepare as prepare_baseline_reference
from .baseline_seam_mqm import prepare as prepare_baseline_seam_mqm
from .baseline_seam_mqm import run as run_baseline_seam_mqm
from .deterministic import prepare as prepare_run
from .final import finalize as finalize_run
from .manifest import load_and_enrich
from .manifest import repo_root
from .mqm import run as run_mqm
from .mqm_calibration import run as run_mqm_calibration
from .review import aggregate as aggregate_reviews
from .run_single_baseline import _load_api_key
from .term_audit import prepare as prepare_term_audit
from .term_audit import review as review_term_audit
from .term_audit_report import finalize as finalize_term_audit
from .verify import verify as verify_run


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Manifest-driven translation evaluation harness"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare = subparsers.add_parser(
        "prepare", help="inventory inputs and run deterministic evaluation"
    )
    source = prepare.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--profile",
        choices=(
            "project_t3",
            "project_t4",
            "project_t5",
            "project_nea",
            "project_nuclear",
        ),
    )
    source.add_argument("--manifest", type=Path)
    prepare.add_argument("--input", type=Path)
    prepare.add_argument("--run-id")
    prepare.add_argument("--out", type=Path, required=True)
    prepare.add_argument("--exclude-vlm", action="store_true")

    automated = subparsers.add_parser(
        "automated-mqm", help="run frozen E01 automated MQM over dynamic packets"
    )
    automated.add_argument("--run", type=Path, required=True)
    automated_model = automated.add_mutually_exclusive_group(required=True)
    automated_model.add_argument("--model")
    automated_model.add_argument("--model-selection", type=Path)
    automated.add_argument("--prompt-version", choices=("v1", "v2"), default="v1")
    automated.add_argument("--rerun-incomplete", action="store_true")

    calibrate = subparsers.add_parser(
        "mqm-calibrate", help="calibrate the joined-text MQM v2 rubric"
    )
    calibrate.add_argument("--prompt-version", choices=("v2",), required=True)
    calibrate.add_argument("--models", nargs="+", required=True)
    calibrate.add_argument("--out", type=Path, required=True)

    baseline_prepare = subparsers.add_parser(
        "baseline-seam-mqm-prepare",
        help="map historical baseline targets onto the current arm seam universe",
    )
    baseline_prepare.add_argument("--run", type=Path, required=True)
    baseline_prepare.add_argument("--baseline-manifest", type=Path, required=True)
    baseline_prepare.add_argument("--reuse-root", type=Path)

    baseline_reference = subparsers.add_parser(
        "baseline-reference-prepare",
        help="prepare the T5 historical baseline common-evaluation arm",
    )
    baseline_reference.add_argument("--run", type=Path, required=True)
    baseline_reference.add_argument("--baseline-manifest", type=Path, required=True)
    baseline_reference.add_argument("--exclude-vlm", action="store_true")

    baseline_run = subparsers.add_parser(
        "baseline-seam-mqm-run",
        help="run frozen E01 MQM over baseline targets on the current seam universe",
    )
    baseline_run.add_argument("--run", type=Path, required=True)
    baseline_model = baseline_run.add_mutually_exclusive_group(required=True)
    baseline_model.add_argument("--model")
    baseline_model.add_argument("--model-selection", type=Path)
    baseline_run.add_argument("--prompt-version", choices=("v1", "v2"), default="v1")
    baseline_run.add_argument("--rerun-incomplete", action="store_true")

    finalize = subparsers.add_parser(
        "finalize", help="merge proxy reviews and build final outputs"
    )
    finalize.add_argument("--run", type=Path, required=True)

    term_prepare = subparsers.add_parser(
        "term-audit-prepare",
        help="freeze current human terms and prepare paired occurrence alignment",
    )
    term_prepare.add_argument("--run", type=Path, required=True)
    term_prepare.add_argument("--baseline-manifest", type=Path, required=True)
    term_prepare.add_argument("--exclude-vlm", action="store_true")

    term_review = subparsers.add_parser(
        "term-audit-review",
        help="run resumable independent A/B/C occurrence span alignment",
    )
    term_review.add_argument("--run", type=Path, required=True)
    term_review.add_argument("--model", required=True)
    term_review.add_argument(
        "--reasoning-effort",
        choices=("low", "medium", "high", "xhigh"),
        default="medium",
    )
    term_review.add_argument("--rerun-incomplete", action="store_true")

    term_finalize = subparsers.add_parser(
        "term-audit-finalize",
        help="compute paired LTCR, decision audit, and comparison reports",
    )
    term_finalize.add_argument("--run", type=Path, required=True)

    verify = subparsers.add_parser("verify", help="verify manifest-derived accounting")
    verify.add_argument("--run", type=Path, required=True)
    return parser


def _prepare(args: argparse.Namespace) -> dict[str, Any]:
    root = repo_root()
    out = args.out.resolve() if args.out.is_absolute() else (root / args.out).resolve()
    if args.profile == "project_t3":
        if args.input is None:
            raise ValueError("--profile project_t3 requires --input")
        input_dir = (
            args.input.resolve()
            if args.input.is_absolute()
            else (root / args.input).resolve()
        )
        manifest = discover_project_t3(input_dir, root, args.run_id or "project_T3")
    elif args.profile == "project_t4":
        if args.input is None:
            raise ValueError("--profile project_t4 requires --input")
        input_dir = (
            args.input.resolve()
            if args.input.is_absolute()
            else (root / args.input).resolve()
        )
        manifest = discover_project_t4(input_dir, root, args.run_id or "project_T4")
    elif args.profile == "project_t5":
        if args.input is None:
            raise ValueError("--profile project_t5 requires --input")
        input_dir = (
            args.input.resolve()
            if args.input.is_absolute()
            else (root / args.input).resolve()
        )
        manifest = discover_project_t5(input_dir, root, args.run_id or "project_T5")
    elif args.profile == "project_nea":
        if args.input is None:
            raise ValueError("--profile project_nea requires --input")
        input_dir = (
            args.input.resolve()
            if args.input.is_absolute()
            else (root / args.input).resolve()
        )
        manifest = discover_project_nea(input_dir, root, args.run_id or "project_NEA")
    elif args.profile == "project_nuclear":
        if args.input is None:
            raise ValueError("--profile project_nuclear requires --input")
        input_dir = (
            args.input.resolve()
            if args.input.is_absolute()
            else (root / args.input).resolve()
        )
        manifest = discover_project_nuclear(
            input_dir, root, args.run_id or "project_nuclear"
        )
    else:
        if args.input is not None or args.run_id is not None:
            raise ValueError(
                "--manifest takes run_id and paths from the manifest; omit --input/--run-id"
            )
        manifest_path = (
            args.manifest.resolve()
            if args.manifest.is_absolute()
            else (root / args.manifest).resolve()
        )
        manifest = load_and_enrich(manifest_path, root=root)
    out.mkdir(parents=True, exist_ok=True)
    write_m0_records(manifest, out.parent, root)
    write_json(out / "input_manifest.json", manifest)
    return prepare_run(manifest, out, exclude_vlm=args.exclude_vlm)


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command in {
        "automated-mqm",
        "baseline-seam-mqm-run",
        "term-audit-review",
    }:
        _load_api_key(repo_root())
    if args.command == "prepare":
        result = _prepare(args)
    elif args.command == "automated-mqm":
        result = run_mqm(
            args.run.resolve(),
            args.model,
            model_selection_path=args.model_selection,
            rerun_incomplete=args.rerun_incomplete,
            prompt_version=args.prompt_version,
        )
    elif args.command == "mqm-calibrate":
        root = repo_root()
        output = (
            args.out.resolve()
            if args.out.is_absolute()
            else (root / args.out).resolve()
        )
        result = run_mqm_calibration(output, args.prompt_version, args.models)
    elif args.command == "baseline-seam-mqm-prepare":
        result = prepare_baseline_seam_mqm(
            args.run.resolve(),
            args.baseline_manifest,
            reuse_root=args.reuse_root,
        )
    elif args.command == "baseline-reference-prepare":
        result = prepare_baseline_reference(
            args.run.resolve(),
            args.baseline_manifest,
            exclude_vlm=args.exclude_vlm,
        )
    elif args.command == "baseline-seam-mqm-run":
        result = run_baseline_seam_mqm(
            args.run.resolve(),
            args.model,
            model_selection_path=args.model_selection,
            rerun_incomplete=args.rerun_incomplete,
            prompt_version=args.prompt_version,
        )
    elif args.command == "finalize":
        run_dir = args.run.resolve()
        manifest = read_json(run_dir / "input_manifest.json")
        proxy = aggregate_reviews(run_dir, str(manifest["arm_id"]))
        baseline_proxy = None
        if supports_baseline_comparison(manifest):
            baseline_proxy = aggregate_reviews(
                run_dir / "baseline_reference", "baseline_reference"
            )
        result = {
            "proxy": {"adjudicated": proxy["adjudicated"]},
            "baseline_proxy": (
                {"adjudicated": baseline_proxy["adjudicated"]}
                if baseline_proxy is not None
                else None
            ),
            "final": finalize_run(run_dir),
        }
    elif args.command == "term-audit-prepare":
        result = prepare_term_audit(
            args.run.resolve(),
            args.baseline_manifest,
            exclude_vlm=args.exclude_vlm,
        )
    elif args.command == "term-audit-review":
        result = review_term_audit(
            args.run.resolve(),
            args.model,
            args.reasoning_effort,
            rerun_incomplete=args.rerun_incomplete,
        )
    elif args.command == "term-audit-finalize":
        run_dir = args.run.resolve()
        manifest = read_json(run_dir / "input_manifest.json")
        if not (run_dir / "agent_proxy/adjudicated.jsonl").is_file():
            aggregate_reviews(run_dir, str(manifest["arm_id"]))
        result = finalize_term_audit(run_dir)
    elif args.command == "verify":
        errors = verify_run(args.run.resolve())
        result = {"status": "PASS" if not errors else "FAIL", "errors": errors}
    else:
        raise AssertionError(args.command)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return (
        0
        if result.get(
            "status",
            result.get("final", {}).get("verification", {}).get("status", "PASS"),
        )
        != "FAIL"
        else 1
    )


if __name__ == "__main__":
    raise SystemExit(main())

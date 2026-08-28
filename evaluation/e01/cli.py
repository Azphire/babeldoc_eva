"""Command line entry point for the minimal E01 evaluators."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from . import ARM
from .aggregate import aggregate_results
from .aggregate import load_result_files
from .aggregate import validate_results
from .aggregate import write_aggregate
from .continuity import evaluate_continuity
from .packets import build_review_packets
from .pdf_metrics import evaluate_pdf_manifests
from .source_freeze import freeze_source
from .source_freeze import verify_source_freeze
from .terminology import evaluate_terms


def _add_stage_p05_inputs(parser: argparse.ArgumentParser) -> None:
    """Accept the frozen-directory P05 contract while retaining P02 inputs."""
    parser.add_argument("--source-lock", type=Path)
    parser.add_argument("--arms", nargs="+")


def _write_results(path: Path, results: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(
            {"schema_version": 1, "arm": ARM, "results": results},
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m evaluation.e01.cli",
        description="Deterministic PDF, continuity, and terminology evaluation for E01.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    pdf = commands.add_parser("pdf-eval", help="evaluate PDF and layout metrics")
    pdf.add_argument("--source-manifest", type=Path)
    pdf.add_argument("--arm-manifest", type=Path)
    _add_stage_p05_inputs(pdf)
    pdf.add_argument("--out", required=True, type=Path)

    continuity = commands.add_parser(
        "continuity-eval", help="evaluate human page/column seam cases"
    )
    continuity.add_argument("--source-lock", required=True, type=Path)
    continuity.add_argument("--arm-manifest", type=Path)
    continuity.add_argument("--arms", nargs="+")
    continuity.add_argument("--out", required=True, type=Path)

    term = commands.add_parser(
        "term-eval", help="evaluate glossary delivery, compliance, and LTCR"
    )
    term.add_argument("--source-lock", required=True, type=Path)
    term.add_argument("--arm-manifest", type=Path)
    term.add_argument("--arms", nargs="+")
    term.add_argument("--out", required=True, type=Path)

    packets = commands.add_parser(
        "build-review-packets", help="group result items into review packets"
    )
    packets.add_argument("--results", required=True, nargs="+", type=Path)
    packets.add_argument("--out-dir", required=True, type=Path)

    aggregate = commands.add_parser(
        "aggregate", help="aggregate atomic results without intermediate rounding"
    )
    aggregate.add_argument("--inputs", required=True, nargs="+", type=Path)
    aggregate.add_argument("--out", required=True, type=Path)

    verify = commands.add_parser(
        "verify-results", help="verify the minimal atomic result contract"
    )
    verify.add_argument("--input", required=True, type=Path)

    freeze = commands.add_parser(
        "freeze-source", help="freeze the source-only E01 denominator artifacts"
    )
    freeze.add_argument("--audit-dir", required=True, type=Path)
    freeze.add_argument("--out-dir", required=True, type=Path)

    verify_freeze = commands.add_parser(
        "verify-source-freeze", help="verify the complete E01/P03 source freeze"
    )
    verify_freeze.add_argument("--input", required=True, type=Path)

    verify_review = commands.add_parser(
        "verify-review-results", help="verify E01/P07 agent-proxy review results"
    )
    verify_review.add_argument("--input", required=True, type=Path)

    verify_capability = commands.add_parser(
        "verify-capability", help="verify E01/P07 capability-probe results"
    )
    verify_capability.add_argument("--input", required=True, type=Path)

    verify_pathology = commands.add_parser(
        "verify-pathology", help="verify E01/P07 pathology selections"
    )
    verify_pathology.add_argument("--input", required=True, type=Path)
    verify_final = commands.add_parser(
        "verify-final", help="verify E01/P08 final single-arm aggregation"
    )
    verify_final.add_argument("--input", required=True, type=Path)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command == "pdf-eval":
        if args.source_lock is not None or args.arms is not None:
            if args.source_lock is None or args.arms is None:
                raise SystemExit("pdf-eval requires both --source-lock and --arms")
            from .stage_p05 import run_pdf_evaluation

            run_pdf_evaluation(args.source_lock, args.arms, args.out)
            return 0
        if args.source_manifest is None or args.arm_manifest is None:
            raise SystemExit(
                "pdf-eval requires --source-lock/--arms or "
                "--source-manifest/--arm-manifest"
            )
        _write_results(
            args.out,
            evaluate_pdf_manifests(args.source_manifest, args.arm_manifest),
        )
        return 0
    if args.command == "continuity-eval":
        if args.arms is not None:
            from .stage_p05 import run_continuity_evaluation

            run_continuity_evaluation(args.source_lock, args.arms, args.out)
            return 0
        if args.arm_manifest is None:
            raise SystemExit(
                "continuity-eval requires --arms or --arm-manifest"
            )
        _write_results(
            args.out,
            evaluate_continuity(args.source_lock, args.arm_manifest),
        )
        return 0
    if args.command == "term-eval":
        if args.arms is not None:
            from .stage_p05 import run_term_evaluation

            run_term_evaluation(args.source_lock, args.arms, args.out)
            return 0
        if args.arm_manifest is None:
            raise SystemExit("term-eval requires --arms or --arm-manifest")
        _write_results(
            args.out,
            evaluate_terms(args.source_lock, args.arm_manifest),
        )
        return 0
    if args.command == "build-review-packets":
        index = build_review_packets(args.results, args.out_dir)
        print(json.dumps(index, ensure_ascii=False, sort_keys=True))
        return 0
    if args.command == "aggregate":
        if len(args.inputs) == 1 and args.inputs[0].is_dir():
            from .final_aggregation import write_final_aggregation

            summary = write_final_aggregation(args.inputs[0], args.out)
            print(json.dumps(summary["aggregate_rows"], ensure_ascii=False, sort_keys=True))
            return 0
        write_aggregate(aggregate_results(load_result_files(args.inputs)), args.out)
        return 0
    if args.command == "verify-results":
        if args.input.is_dir():
            from .stage_p05 import verify_stage_results

            errors = verify_stage_results(args.input)
            if errors:
                print("INVALID")
                for error in errors:
                    print(f"- {error}")
                return 1
            print("VALID")
            return 0
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        errors = validate_results(payload)
        if errors:
            print("INVALID")
            for error in errors:
                print(f"- {error}")
            return 1
        print("VALID")
        return 0
    if args.command == "freeze-source":
        summary = freeze_source(args.audit_dir, args.out_dir)
        print(json.dumps(summary["actual_counts"], ensure_ascii=False, sort_keys=True))
        return 0
    if args.command == "verify-source-freeze":
        errors = verify_source_freeze(args.input)
        if errors:
            print("INVALID")
            for error in errors:
                print(f"- {error}")
            return 1
        print("VALID")
        return 0
    if args.command in {
        "verify-review-results",
        "verify-capability",
        "verify-pathology",
    }:
        from .p07 import verify_capability
        from .p07 import verify_pathology
        from .p07 import verify_review_results

        if args.command == "verify-review-results":
            errors = verify_review_results(args.input)
        elif args.command == "verify-capability":
            errors = verify_capability(args.input)
        else:
            errors = verify_pathology(args.input)
        if errors:
            print("INVALID")
            for error in errors:
                print(f"- {error}")
            return 1
        print("VALID")
        return 0
    if args.command == "verify-final":
        from .final_aggregation import verify_final

        errors = verify_final(args.input)
        if errors:
            print("INVALID")
            for error in errors:
                print(f"- {error}")
            return 1
        print("VALID")
        return 0
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

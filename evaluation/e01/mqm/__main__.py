from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import aggregate_results, run_evaluation, smoke_test


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="E01 P06 automated seam MQM")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("smoke-test", help="validate the fixed response parser")
    run = subparsers.add_parser("run", help="score the frozen anonymous packets once")
    run.add_argument("--packets", type=Path, required=True)
    run.add_argument("--model", required=True)
    aggregate = subparsers.add_parser("aggregate", help="unblind locked item results")
    aggregate.add_argument("--blind-map", type=Path, required=True)
    return parser


def main() -> int:
    arguments = _parser().parse_args()
    if arguments.command == "smoke-test":
        result = smoke_test()
    elif arguments.command == "run":
        result = run_evaluation(arguments.packets, arguments.model)
    else:
        result = aggregate_results(arguments.blind_map)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

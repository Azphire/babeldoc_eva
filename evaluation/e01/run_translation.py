"""Run the E01/P04 BabelDOC baseline exactly once per sample."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

EXPECTED_ORDER = [
    "Courier-en",
    "Vogue-en",
    "CERNCourier-en",
    "AramcoWorld-en-v2",
    "FD-en-v2",
    "Courier-zh",
    "HuaweiTech-zh",
    "ABB-zh",
    "bull-zh",
    "fd-zh",
    "ITU-zh",
    "WIPO-zh",
]
ALLOWED_MODEL = "gpt-4o-mini"
TERMINAL_STATUSES = {
    "SUCCESS",
    "PROCESS_FAILED",
    "OUTPUT_MISSING",
    "OUTPUT_INVALID",
    "START_AMBIGUOUS",
    "NOT_STARTED_EXTERNAL_STOP",
}


class PreflightError(RuntimeError):
    """A minimal P04 preflight check failed."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    temporary.replace(path)


def _load_api_key(repo_root: Path) -> None:
    """Load only OPENAI_API_KEY from .env without displaying its value."""
    existing = os.environ.get("OPENAI_API_KEY")
    if existing and existing.strip():
        return

    env_path = repo_root / ".env"
    if not env_path.is_file():
        raise PreflightError("OPENAI_API_KEY is absent and .env does not exist")
    for raw_line in env_path.read_text(encoding="utf-8-sig").splitlines():
        match = re.match(r"^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*)\s*$", raw_line)
        if not match:
            continue
        value = match.group(1).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if not value:
            raise PreflightError("OPENAI_API_KEY is empty")
        os.environ["OPENAI_API_KEY"] = value
        return
    raise PreflightError("OPENAI_API_KEY is absent or empty")


def _logical_upstream_args(
    document: dict[str, Any], out_root: Path, working_root: Path, model: str
) -> list[str]:
    sample = document["sample"]
    args = [
        "--files",
        document["source_pdf"],
        "--lang-in",
        document["source_lang"],
        "--lang-out",
        document["target_lang"],
        "--output",
        str(out_root / sample),
        "--working-dir",
        str(working_root / sample),
        "--openai",
        "--openai-model",
        model,
        "--no-auto-extract-glossary",
    ]
    if document["glossary_csv"] is not None:
        args.extend(["--glossary-files", document["glossary_csv"]])
    return args


def _process_argv(
    document: dict[str, Any], out_root: Path, working_root: Path, model: str
) -> list[str]:
    # The bridge passes the API key from the child environment to the unchanged
    # upstream parser in memory. The secret is therefore never an OS argv item.
    return [
        sys.executable,
        "-B",
        "-m",
        "evaluation.e01.run_translation",
        "_upstream",
        *_logical_upstream_args(document, out_root, working_root, model),
    ]


def _documents(manifest_path: Path) -> list[dict[str, Any]]:
    payload = _read_json(manifest_path)
    documents = payload.get("documents")
    if not isinstance(documents, list):
        raise PreflightError("Source manifest has no documents list")
    selected = [row for row in documents if row.get("run_manifest_included") is True]
    order = [row.get("sample") for row in selected]
    if order != EXPECTED_ORDER:
        raise PreflightError(f"Unexpected sample order: {order!r}")
    return selected


def _validate_output_scope(out_root: Path, prior: dict[str, Any] | None) -> None:
    if not out_root.exists():
        return
    if not out_root.is_dir():
        raise PreflightError(f"Output root is not a directory: {out_root}")
    if prior is None:
        raise PreflightError("Output root exists without this stage run manifest")
    recorded = {row["sample_id"] for row in prior.get("samples", [])}
    unexpected = sorted(entry.name for entry in out_root.iterdir() if entry.name not in recorded)
    if unexpected:
        raise PreflightError(f"Output root contains unrecorded entries: {unexpected!r}")


def _preflight(args: argparse.Namespace) -> int:
    repo_root = Path.cwd().resolve()
    _load_api_key(repo_root)
    if args.model != ALLOWED_MODEL:
        raise PreflightError(f"P04 model must be {ALLOWED_MODEL}")
    manifest_path = Path(args.manifest)
    out_root = Path(args.out_root)
    run_dir = Path(args.run_dir)
    run_manifest_path = run_dir / "run_manifest.json"
    working_root = run_dir / "working"
    documents = _documents(manifest_path)

    prior = _read_json(run_manifest_path) if run_manifest_path.is_file() else None
    _validate_output_scope(out_root, prior)

    from babeldoc.glossary import Glossary

    rows: list[dict[str, Any]] = []
    prior_by_sample = {
        row["sample_id"]: row for row in (prior or {}).get("samples", [])
    }
    for document in documents:
        sample = document["sample"]
        source = Path(document["source_pdf"])
        if not source.is_file():
            raise PreflightError(f"Source is missing: {source}")
        source_sha = _sha256(source)
        if source_sha != document["source_sha256"]:
            raise PreflightError(f"Source hash mismatch: {sample}")

        glossary_value = document["glossary_csv"]
        glossary_sha = None
        if glossary_value is not None:
            glossary = Path(glossary_value)
            if not glossary.is_file():
                raise PreflightError(f"Glossary is missing: {glossary}")
            glossary_sha = _sha256(glossary)
            loaded = Glossary.from_csv(glossary, document["target_lang"])
            if not loaded.entries:
                raise PreflightError(f"Glossary has no applicable entries: {sample}")

        argv = _process_argv(document, out_root, working_root, args.model)
        previous = prior_by_sample.get(sample)
        if previous is not None:
            immutable = {
                "source_sha256": source_sha,
                "glossary_sha256": glossary_sha,
                "direction": document["direction"],
                "model": args.model,
                "argv_redacted": argv,
            }
            for key, expected in immutable.items():
                if previous.get(key) != expected:
                    raise PreflightError(f"Existing run record changed for {sample}: {key}")
            rows.append(previous)
            continue

        rows.append(
            {
                "sample_id": sample,
                "source_sha256": source_sha,
                "glossary_sha256": glossary_sha,
                "direction": document["direction"],
                "model": args.model,
                "argv_redacted": argv,
                "started": False,
                "process_start_count": 0,
                "exit_code": None,
                "terminal_status": None,
                "output_pdf": None,
                "output_pdf_sha256": None,
                "page_count": None,
                "working_sidecars": [],
                "tracking_sidecars": [],
                "log_paths": [],
            }
        )

    if len(rows) != 12:
        raise PreflightError(f"Expected 12 run rows, found {len(rows)}")
    run_manifest = {
        "schema_version": 1,
        "experiment": "E01",
        "stage": "P04",
        "arm": "gpt4omini_terms_once_v1",
        "model": args.model,
        "source_manifest": str(manifest_path),
        "out_root": str(out_root),
        "run_dir": str(run_dir),
        "preflight_passed": True,
        "external_stop": (prior or {}).get("external_stop"),
        "samples": rows,
    }
    _write_json(run_manifest_path, run_manifest)
    print("P04 preflight PASS: 12 samples, 0 secrets displayed")
    return 0


def _pdf_evidence(sample: str, out_root: Path) -> tuple[str | None, str | None, int | None, str | None]:
    sample_root = out_root / sample
    pdfs = sorted(sample_root.rglob("*.pdf")) if sample_root.is_dir() else []
    mono = [path for path in pdfs if ".mono.pdf" in path.name]
    candidates = mono or pdfs
    if not candidates:
        return None, None, None, "OUTPUT_MISSING"
    output = candidates[0]
    try:
        import pymupdf

        with pymupdf.open(output) as pdf:
            page_count = len(pdf)
            if page_count < 1:
                raise ValueError("PDF has no pages")
    except Exception:
        return str(output), _sha256(output), None, "OUTPUT_INVALID"
    return str(output), _sha256(output), page_count, None


def _sidecars(sample: str, working_root: Path) -> list[str]:
    root = working_root / sample
    if not root.is_dir():
        return []
    return sorted(str(path) for path in root.rglob("*") if path.is_file())


def _external_block_reason(stdout_path: Path, stderr_path: Path) -> str | None:
    text = "\n".join(
        path.read_text(encoding="utf-8", errors="replace")
        for path in (stdout_path, stderr_path)
        if path.is_file()
    ).lower()
    groups = [
        (
            "AUTHENTICATION",
            [
                "authenticationerror",
                "authentication error",
                "incorrect api key",
                "invalid api key",
                "unauthorized",
                "status code: 401",
                "error code: 401",
            ],
        ),
        (
            "QUOTA",
            [
                "insufficient_quota",
                "exceeded your current quota",
                "billing hard limit",
                "credit balance",
                "quota exceeded",
            ],
        ),
        (
            "MODEL_UNAVAILABLE",
            [
                "model_not_found",
                "does not exist or you do not have access",
                "does not have access to model",
                "unsupported model",
                "model is not available",
            ],
        ),
        (
            "SHARED_NETWORK",
            [
                "apiconnectionerror",
                "connection error",
                "getaddrinfo failed",
                "name or service not known",
                "temporary failure in name resolution",
                "connection refused",
                "proxyerror",
                "connecttimeout",
                "readtimeout",
                "timed out",
            ],
        ),
    ]
    for reason, patterns in groups:
        if any(pattern in text for pattern in patterns):
            return reason
    return None


def _finalize_unstarted_after_external_stop(
    manifest: dict[str, Any], reason: str, triggering_sample: str
) -> None:
    manifest["external_stop"] = {
        "reason": reason,
        "triggering_sample": triggering_sample,
    }
    for row in manifest["samples"]:
        if not row["started"]:
            row["terminal_status"] = "NOT_STARTED_EXTERNAL_STOP"


def _run(args: argparse.Namespace) -> int:
    if args.model != ALLOWED_MODEL:
        raise PreflightError(f"P04 model must be {ALLOWED_MODEL}")
    repo_root = Path.cwd().resolve()
    _load_api_key(repo_root)
    run_dir = Path(args.run_dir)
    run_manifest_path = run_dir / "run_manifest.json"
    if not run_manifest_path.is_file():
        raise PreflightError("Run manifest is missing; execute preflight first")
    manifest = _read_json(run_manifest_path)
    if not manifest.get("preflight_passed"):
        raise PreflightError("Run manifest has no successful preflight")
    if manifest.get("model") != args.model or Path(manifest.get("out_root", "")) != Path(
        args.out_root
    ):
        raise PreflightError("Run arguments do not match preflight")
    documents = {row["sample"]: row for row in _documents(Path(args.manifest))}
    out_root = Path(args.out_root)
    working_root = run_dir / "working"
    log_root = run_dir / "logs"
    log_root.mkdir(parents=True, exist_ok=True)

    if manifest.get("external_stop") is not None:
        print("P04 run remains BLOCKED by the recorded shared external stop")
        return 0

    for row in manifest["samples"]:
        sample = row["sample_id"]
        if row["started"]:
            if row["terminal_status"] is None:
                row["terminal_status"] = "START_AMBIGUOUS"
                _write_json(run_manifest_path, manifest)
            print(f"{sample}: skipped (already started)")
            continue
        if row["terminal_status"] == "NOT_STARTED_EXTERNAL_STOP":
            continue

        document = documents[sample]
        expected_argv = _process_argv(document, out_root, working_root, args.model)
        if row["argv_redacted"] != expected_argv:
            raise PreflightError(f"Exact argv changed after preflight: {sample}")
        stdout_path = log_root / f"{sample}.stdout.log"
        stderr_path = log_root / f"{sample}.stderr.log"
        row["started"] = True
        row["log_paths"] = [str(stdout_path), str(stderr_path)]
        _write_json(run_manifest_path, manifest)

        child_env = os.environ.copy()
        child_env["PYTHONUTF8"] = "1"
        child_env["PYTHONIOENCODING"] = "utf-8"
        try:
            with stdout_path.open("w", encoding="utf-8", newline="\n") as stdout_handle:
                with stderr_path.open("w", encoding="utf-8", newline="\n") as stderr_handle:
                    process = subprocess.Popen(  # noqa: S603 - frozen audited argv
                        expected_argv,
                        cwd=repo_root,
                        env=child_env,
                        stdin=subprocess.DEVNULL,
                        stdout=stdout_handle,
                        stderr=stderr_handle,
                    )
                    row["process_start_count"] = 1
                    _write_json(run_manifest_path, manifest)
                    exit_code = process.wait()
        except OSError:
            row["exit_code"] = None
            row["terminal_status"] = "PROCESS_FAILED"
            row["working_sidecars"] = _sidecars(sample, working_root)
            row["tracking_sidecars"] = [
                value
                for value in row["working_sidecars"]
                if Path(value).name == "translate_tracking.json"
            ]
            _write_json(run_manifest_path, manifest)
            print(f"{sample}: PROCESS_FAILED (process creation error)")
            continue

        row["exit_code"] = exit_code
        output, output_sha, page_count, output_error = _pdf_evidence(sample, out_root)
        row["output_pdf"] = output
        row["output_pdf_sha256"] = output_sha
        row["page_count"] = page_count
        row["working_sidecars"] = _sidecars(sample, working_root)
        row["tracking_sidecars"] = [
            value
            for value in row["working_sidecars"]
            if Path(value).name == "translate_tracking.json"
        ]
        if exit_code != 0:
            row["terminal_status"] = "PROCESS_FAILED"
        elif output_error is not None:
            row["terminal_status"] = output_error
        else:
            row["terminal_status"] = "SUCCESS"
        _write_json(run_manifest_path, manifest)
        print(f"{sample}: {row['terminal_status']} (exit={exit_code})")

        if row["terminal_status"] != "SUCCESS":
            block_reason = _external_block_reason(stdout_path, stderr_path)
            if block_reason is not None:
                _finalize_unstarted_after_external_stop(manifest, block_reason, sample)
                _write_json(run_manifest_path, manifest)
                print(f"P04 external stop: {block_reason}")
                break
    return 0


def _verify(args: argparse.Namespace) -> int:
    run_manifest_path = Path(args.run_manifest).resolve()
    manifest = _read_json(run_manifest_path)
    rows = manifest.get("samples")
    errors: list[str] = []
    if not isinstance(rows, list) or len(rows) != 12:
        errors.append("run manifest must contain exactly 12 samples")
        rows = rows if isinstance(rows, list) else []
    if [row.get("sample_id") for row in rows] != EXPECTED_ORDER:
        errors.append("sample order does not match P04")
    out_root = Path(manifest.get("out_root", ""))
    working_root = run_manifest_path.parent / "working"

    for row in rows:
        sample = row.get("sample_id", "<unknown>")
        status = row.get("terminal_status")
        if status not in TERMINAL_STATUSES:
            errors.append(f"{sample}: missing or invalid terminal_status")
        count = row.get("process_start_count")
        if count not in {0, 1}:
            errors.append(f"{sample}: process_start_count is not 0 or 1")
        if row.get("started") is not (count == 1):
            # A pre-Popen OSError or a crash-window ambiguity can validly retain
            # started=True with no confirmed process creation.
            if not (
                row.get("started") is True
                and count == 0
                and status in {"PROCESS_FAILED", "START_AMBIGUOUS"}
            ):
                errors.append(f"{sample}: started/process_start_count mismatch")
        if status == "SUCCESS":
            output = row.get("output_pdf")
            if not output or not Path(output).is_file():
                errors.append(f"{sample}: successful output PDF is missing")
                continue
            fresh_output, fresh_sha, fresh_pages, output_error = _pdf_evidence(sample, out_root)
            if output_error is not None:
                errors.append(f"{sample}: successful PDF no longer validates")
            if fresh_output != output or fresh_sha != row.get("output_pdf_sha256"):
                errors.append(f"{sample}: output PDF evidence changed")
            if fresh_pages != row.get("page_count"):
                errors.append(f"{sample}: page count evidence changed")
        expected_sidecars = _sidecars(sample, working_root)
        if row.get("working_sidecars") != expected_sidecars:
            errors.append(f"{sample}: working sidecar evidence changed")
        expected_tracking = [
            value
            for value in expected_sidecars
            if Path(value).name == "translate_tracking.json"
        ]
        if row.get("tracking_sidecars") != expected_tracking:
            errors.append(f"{sample}: tracking sidecar evidence changed")

    external_stop = manifest.get("external_stop")
    if external_stop is None and any(
        row.get("terminal_status") == "NOT_STARTED_EXTERNAL_STOP" for row in rows
    ):
        errors.append("external-stop rows exist without an external_stop record")
    if external_stop is not None:
        for row in rows:
            if not row.get("started") and row.get("terminal_status") != "NOT_STARTED_EXTERNAL_STOP":
                errors.append(f"{row.get('sample_id')}: external-stop terminal missing")

    status = "BLOCKED" if external_stop is not None else "READY"
    counts = Counter(row.get("terminal_status") for row in rows)
    result = {
        "schema_version": 1,
        "experiment": "E01",
        "stage": "P04",
        "status": status,
        "baseline_commit": "bbc250ec806f00bd1a5298bbf5c6f5205ebee8b4",
        "arm": "gpt4omini_terms_once_v1",
        "model": manifest.get("model"),
        "implementation": "evaluation/e01/run_translation.py",
        "outputs": [
            manifest.get("out_root"),
            str(run_manifest_path),
            str(run_manifest_path.parent / "result.json"),
        ],
        "verification": [
            {
                "command": f"python -B -m evaluation.e01.run_translation verify --run-manifest {run_manifest_path}",
                "exit_code": 0 if not errors else 1,
                "result": "PASS" if not errors else "FAIL",
            }
        ],
        "summary": {
            "samples": len(rows),
            "process_starts": sum(row.get("process_start_count", 0) for row in rows),
            "terminal_status_counts": dict(sorted(counts.items(), key=lambda item: str(item[0]))),
            "external_stop": external_stop,
        },
        "guards": {
            "one_process_start_per_sample": all(
                row.get("process_start_count") in {0, 1} for row in rows
            ),
            "historical_translation_outputs_read": False,
            "product_code_modified": False,
            "auto_term_extraction_disabled": True,
            "next_stage_started": False,
        },
    }
    _write_json(run_manifest_path.parent / "result.json", result)
    if errors:
        for error in errors:
            print(f"VERIFY ERROR: {error}", file=sys.stderr)
        return 1
    print(f"P04 verify PASS: status={status}, process_starts={result['summary']['process_starts']}")
    return 0


def _upstream(upstream_args: list[str]) -> int:
    key = os.environ.get("OPENAI_API_KEY")
    if not key or not key.strip():
        print("OPENAI_API_KEY is absent or empty", file=sys.stderr)
        return 2
    # Keep the secret out of the process command line and all controller output.
    sys.argv = ["babeldoc", *upstream_args, "--openai-api-key", key]
    from babeldoc.main import cli

    cli()
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    preflight = subparsers.add_parser("preflight")
    preflight.add_argument("--model", required=True)
    preflight.add_argument("--manifest", required=True)
    preflight.add_argument("--out-root", required=True)
    preflight.add_argument("--run-dir", required=True)
    preflight.set_defaults(handler=_preflight)

    run = subparsers.add_parser("run")
    run.add_argument("--model", required=True)
    run.add_argument("--manifest", required=True)
    run.add_argument("--out-root", required=True)
    run.add_argument("--run-dir", required=True)
    run.set_defaults(handler=_run)

    verify = subparsers.add_parser("verify")
    verify.add_argument("--run-manifest", required=True)
    verify.set_defaults(handler=_verify)
    return parser


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] == "_upstream":
        return _upstream(raw[1:])
    args = _parser().parse_args(raw)
    try:
        return args.handler(args)
    except (OSError, ValueError, PreflightError) as error:
        print(f"P04 {args.command} failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Run the single NEA GPT-4o BabelDOC baseline exactly once."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
from datetime import UTC
from datetime import datetime
from pathlib import Path
from typing import Any

from evaluation.harness.e01_bridge import decision_term_pairs
from evaluation.harness.manifest import protected_snapshot
from evaluation.harness.manifest import repo_root
from evaluation.harness.manifest import sha256_file

SAMPLE_ID = "NEA_Arts-whole-en"
MODEL = "gpt-4o"
SOURCE_LANGUAGE = "en"
TARGET_LANGUAGE = "zh"
TERMINAL_STATUSES = {
    "SUCCESS",
    "PROCESS_FAILED",
    "OUTPUT_MISSING",
    "OUTPUT_INVALID",
    "START_AMBIGUOUS",
}


class PreflightError(RuntimeError):
    """The immutable single-baseline preflight did not pass."""


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def _write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
    temporary.replace(path)


def _resolve(path: str | Path, root: Path) -> Path:
    value = Path(path)
    return value.resolve() if value.is_absolute() else (root / value).resolve()


def _relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path.resolve())


def _git_value(root: Path, *arguments: str) -> str | None:
    try:
        return subprocess.run(  # noqa: S603 - fixed git executable and internal args
            ["git", *arguments],  # noqa: S607 - repository audit command
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def _load_api_key(root: Path) -> None:
    existing = os.environ.get("OPENAI_API_KEY")
    if existing and existing.strip():
        return
    env_path = root / ".env"
    if not env_path.is_file():
        raise PreflightError("OPENAI_API_KEY is absent and .env does not exist")
    for raw_line in env_path.read_text(encoding="utf-8-sig").splitlines():
        match = re.match(r"^\s*(?:export\s+)?OPENAI_API_KEY\s*=\s*(.*)\s*$", raw_line)
        if match is None:
            continue
        value = match.group(1).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        if not value:
            raise PreflightError("OPENAI_API_KEY is empty")
        os.environ["OPENAI_API_KEY"] = value
        return
    raise PreflightError("OPENAI_API_KEY is absent or empty")


def _terms(decision_path: Path) -> list[tuple[str, str]]:
    decisions = _read_json(decision_path)
    pairs = decision_term_pairs(decisions)
    if not pairs or any(not source.strip() or not target.strip() for source, target in pairs):
        raise PreflightError("MISSING_NEA_TERM_DECISIONS")
    return pairs


def _write_glossary(path: Path, pairs: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["source", "target", "tgt_lng"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(
            {"source": source, "target": target, "tgt_lng": TARGET_LANGUAGE}
            for source, target in pairs
        )


def _logical_args(
    source: Path, out_dir: Path, working_dir: Path, glossary: Path, model: str
) -> list[str]:
    return [
        "--files",
        str(source),
        "--lang-in",
        SOURCE_LANGUAGE,
        "--lang-out",
        TARGET_LANGUAGE,
        "--output",
        str(out_dir),
        "--working-dir",
        str(working_dir),
        "--openai",
        "--openai-model",
        model,
        "--no-auto-extract-glossary",
        "--glossary-files",
        str(glossary),
    ]


def _process_argv(
    source: Path, out_dir: Path, working_dir: Path, glossary: Path, model: str
) -> list[str]:
    return [
        sys.executable,
        "-B",
        "-m",
        "evaluation.harness.run_single_baseline",
        "_upstream",
        *_logical_args(source, out_dir, working_dir, glossary, model),
    ]


def _inventory(root: Path, project_input: Path, source: Path) -> dict[str, Any]:
    return protected_snapshot(
        root,
        (
            _relative(project_input, root),
            _relative(source, root),
            "babeldoc",
            "evaluation/runs/project_T3",
            "evaluation/runs/project_T4",
            "evaluation/runs/project_T5",
        ),
    )


def _output_evidence(out_dir: Path) -> dict[str, Any]:
    import pymupdf

    pdfs = sorted(out_dir.rglob("*.pdf")) if out_dir.is_dir() else []
    mono = [value for value in pdfs if ".mono.pdf" in value.name]
    candidates = mono or pdfs
    if not candidates:
        return {"error": "OUTPUT_MISSING"}
    output = candidates[0]
    try:
        document = pymupdf.open(output)
        try:
            pages = len(document)
            text_pages = [page.get_text("text") for page in document]
        finally:
            document.close()
    except Exception as error:
        return {
            "error": "OUTPUT_INVALID",
            "output_pdf": str(output),
            "output_pdf_sha256": sha256_file(output),
            "detail": f"{type(error).__name__}: {error}",
        }
    if pages < 1 or not any(value.strip() for value in text_pages):
        return {
            "error": "OUTPUT_INVALID",
            "output_pdf": str(output),
            "output_pdf_sha256": sha256_file(output),
            "page_count": pages,
            "readable_text_pages": sum(bool(value.strip()) for value in text_pages),
            "detail": "PDF has no pages or no readable text layer",
        }
    return {
        "error": None,
        "output_pdf": str(output.resolve()),
        "output_pdf_sha256": sha256_file(output),
        "page_count": pages,
        "readable_text_pages": sum(bool(value.strip()) for value in text_pages),
    }


def _working_sidecars(working_dir: Path) -> list[str]:
    return sorted(str(value.resolve()) for value in working_dir.rglob("*") if value.is_file())


def _external_reason(stdout_path: Path, stderr_path: Path) -> str | None:
    text = "\n".join(
        value.read_text(encoding="utf-8", errors="replace")
        for value in (stdout_path, stderr_path)
        if value.is_file()
    ).lower()
    patterns = {
        "AUTHENTICATION": ("authenticationerror", "incorrect api key", "status code: 401"),
        "QUOTA": ("insufficient_quota", "quota exceeded", "billing hard limit"),
        "MODEL_UNAVAILABLE": ("model_not_found", "model is not available", "unsupported model"),
        "NETWORK": ("apiconnectionerror", "getaddrinfo failed", "connection refused", "timed out"),
    }
    return next(
        (reason for reason, values in patterns.items() if any(value in text for value in values)),
        None,
    )


def _sandbox_launcher_failure(sample: dict[str, Any], root: Path) -> bool:
    """Recognize the pre-CLI home-cache denial produced by workspace sandboxing."""
    if (
        sample.get("terminal_status") != "PROCESS_FAILED"
        or sample.get("exit_code") != 1
        or sample.get("output_pdf") is not None
        or sample.get("tracking_sidecars")
    ):
        return False
    stderr_path = _resolve(str(sample.get("stderr_path", "")), root)
    if not stderr_path.is_file():
        return False
    text = stderr_path.read_text(encoding="utf-8", errors="replace")
    return (
        "sqlite3.OperationalError: unable to open database file" in text
        and "from babeldoc.main import cli" in text
        and "babeldoc.translator.cache" in text
    )


def _preflight(args: argparse.Namespace) -> int:
    root = repo_root()
    _load_api_key(root)
    if args.sample_id != SAMPLE_ID:
        raise PreflightError(f"sample-id must be {SAMPLE_ID}")
    source = _resolve(args.source, root)
    project_input = _resolve(args.project_input, root)
    out_dir = _resolve(args.out, root)
    run_dir = _resolve(args.run_dir, root)
    manifest_path = run_dir / "run_manifest.json"
    decisions = project_input / f"{SAMPLE_ID}.decisions.json"
    project_target = (
        project_input / SAMPLE_ID / f"{SAMPLE_ID}.no_watermark.zh.mono.pdf"
    )
    required = (source, decisions, project_target)
    missing = [str(value) for value in required if not value.is_file()]
    if missing:
        raise PreflightError(f"missing NEA preflight inputs: {missing}")
    pairs = _terms(decisions)
    run_dir.mkdir(parents=True, exist_ok=True)
    glossary = run_dir / "NEA_terms.csv"
    _write_glossary(glossary, pairs)
    from babeldoc.glossary import Glossary

    loaded = Glossary.from_csv(glossary, TARGET_LANGUAGE)
    loaded_pairs = [(value.source, value.target) for value in loaded.entries]
    if loaded_pairs != pairs:
        raise PreflightError("Glossary.from_csv did not preserve the NEA decision terms")
    working_dir = run_dir / "working"
    argv = _process_argv(source, out_dir, working_dir, glossary, MODEL)
    prior = _read_json(manifest_path) if manifest_path.is_file() else None
    immutable = {
        "sample_id": SAMPLE_ID,
        "source_pdf": _relative(source, root),
        "source_sha256": sha256_file(source),
        "project_input": _relative(project_input, root),
        "project_target_pdf": _relative(project_target, root),
        "project_target_sha256": sha256_file(project_target),
        "decisions_path": _relative(decisions, root),
        "decisions_sha256": sha256_file(decisions),
        "glossary_path": _relative(glossary, root),
        "glossary_sha256": sha256_file(glossary),
        "glossary_entries": len(pairs),
        "glossary_loader": "babeldoc.glossary.Glossary.from_csv",
        "source_language": SOURCE_LANGUAGE,
        "target_language": TARGET_LANGUAGE,
        "model": MODEL,
        "auto_term_extraction": False,
        "out_dir": _relative(out_dir, root),
        "working_dir": _relative(working_dir, root),
        "argv_redacted": argv,
    }
    if prior is not None:
        sample = (prior.get("samples") or [{}])[0]
        for key, expected in immutable.items():
            if sample.get(key) != expected:
                raise PreflightError(f"existing run manifest changed for {key}")
        if out_dir.exists() and sample.get("terminal_status") != "SUCCESS":
            raise PreflightError(
                "fixed baseline output exists for a non-successful batch; manually remove the failed batch before retrying"
            )
        print("NEA baseline preflight PASS (existing immutable batch)")
        return 0
    if out_dir.exists():
        raise PreflightError(f"fixed baseline output already exists without this manifest: {out_dir}")
    (run_dir / "logs").mkdir(parents=True, exist_ok=True)
    (run_dir / "logs/.gitignore").write_text("*\n!.gitignore\n", encoding="utf-8")
    (run_dir / ".gitignore").write_text("working/\n", encoding="utf-8")
    sample = {
        **immutable,
        "started": False,
        "started_at": None,
        "finished_at": None,
        "process_start_count": 0,
        "exit_code": None,
        "terminal_status": None,
        "output_pdf": None,
        "output_pdf_sha256": None,
        "page_count": None,
        "readable_text_pages": None,
        "working_sidecars": [],
        "tracking_sidecars": [],
        "stdout_path": _relative(run_dir / "logs/baseline.stdout.log", root),
        "stderr_path": _relative(run_dir / "logs/baseline.stderr.log", root),
        "external_failure_reason": None,
    }
    manifest = {
        "schema_version": 1,
        "experiment": "project_NEA_baseline",
        "stage": "baseline_translation",
        "preflight_passed": True,
        "repository_head_at_preflight": _git_value(root, "rev-parse", "HEAD"),
        "babeldoc_tree_at_preflight": _git_value(root, "rev-parse", "HEAD:babeldoc"),
        "protected_inputs_before": _inventory(root, project_input, source),
        "samples": [sample],
    }
    _write_json(manifest_path, manifest)
    print(f"NEA baseline preflight PASS: 1 sample, {len(pairs)} terms, 0 secrets displayed")
    return 0


def _run(args: argparse.Namespace) -> int:
    root = repo_root()
    _load_api_key(root)
    run_dir = _resolve(args.run_dir, root)
    manifest_path = run_dir / "run_manifest.json"
    if args.model != MODEL:
        raise PreflightError(f"baseline model must be {MODEL}")
    if not manifest_path.is_file():
        raise PreflightError("run manifest is missing; execute preflight first")
    manifest = _read_json(manifest_path)
    if not manifest.get("preflight_passed") or len(manifest.get("samples", [])) != 1:
        raise PreflightError("run manifest has no successful one-sample preflight")
    sample = manifest["samples"][0]
    if sample.get("started"):
        if _sandbox_launcher_failure(sample, root):
            stdout_path = _resolve(sample["stdout_path"], root)
            stderr_path = _resolve(sample["stderr_path"], root)
            archived_stdout = stdout_path.with_name("baseline.sandbox_launcher.stdout.log")
            archived_stderr = stderr_path.with_name("baseline.sandbox_launcher.stderr.log")
            if stdout_path.is_file():
                stdout_path.replace(archived_stdout)
            if stderr_path.is_file():
                stderr_path.replace(archived_stderr)
            sample.setdefault("non_translation_launcher_failures", []).append(
                {
                    "kind": "SANDBOX_HOME_CACHE_DENIED_BEFORE_BABELDOC_CLI",
                    "started_at": sample.get("started_at"),
                    "finished_at": sample.get("finished_at"),
                    "exit_code": sample.get("exit_code"),
                    "stdout_path": _relative(archived_stdout, root),
                    "stderr_path": _relative(archived_stderr, root),
                    "api_request_started": False,
                    "translation_started": False,
                }
            )
            sample.update(
                {
                    "started": False,
                    "started_at": None,
                    "finished_at": None,
                    "process_start_count": 0,
                    "exit_code": None,
                    "terminal_status": None,
                    "external_failure_reason": None,
                }
            )
            _write_json(manifest_path, manifest)
        elif sample.get("terminal_status") is None:
            sample["terminal_status"] = "START_AMBIGUOUS"
            _write_json(manifest_path, manifest)
        else:
            print(f"{SAMPLE_ID}: skipped (the one permitted process was already started)")
            return 0
    source = _resolve(sample["source_pdf"], root)
    out_dir = _resolve(sample["out_dir"], root)
    working_dir = _resolve(sample["working_dir"], root)
    glossary = _resolve(sample["glossary_path"], root)
    expected_argv = _process_argv(source, out_dir, working_dir, glossary, MODEL)
    if sample.get("argv_redacted") != expected_argv:
        raise PreflightError("exact baseline argv changed after preflight")
    if out_dir.exists():
        raise PreflightError("fixed output appeared after preflight; refusing to overwrite")
    stdout_path = _resolve(sample["stdout_path"], root)
    stderr_path = _resolve(sample["stderr_path"], root)
    sample["started"] = True
    sample["started_at"] = _now()
    _write_json(manifest_path, manifest)
    child_env = os.environ.copy()
    child_env["PYTHONUTF8"] = "1"
    child_env["PYTHONIOENCODING"] = "utf-8"
    try:
        with stdout_path.open("w", encoding="utf-8", newline="\n") as stdout_handle:
            with stderr_path.open("w", encoding="utf-8", newline="\n") as stderr_handle:
                process = subprocess.Popen(  # noqa: S603 - frozen audited argv
                    expected_argv,
                    cwd=root,
                    env=child_env,
                    stdin=subprocess.DEVNULL,
                    stdout=stdout_handle,
                    stderr=stderr_handle,
                )
                sample["process_start_count"] = 1
                _write_json(manifest_path, manifest)
                exit_code = process.wait()
    except OSError as error:
        sample.update(
            {
                "exit_code": None,
                "terminal_status": "PROCESS_FAILED",
                "finished_at": _now(),
                "process_error": f"{type(error).__name__}: {error}",
            }
        )
        _write_json(manifest_path, manifest)
        return 0
    evidence = _output_evidence(out_dir)
    sample.update(
        {
            "exit_code": exit_code,
            "finished_at": _now(),
            "output_pdf": _relative(Path(evidence["output_pdf"]), root)
            if evidence.get("output_pdf")
            else None,
            "output_pdf_sha256": evidence.get("output_pdf_sha256"),
            "page_count": evidence.get("page_count"),
            "readable_text_pages": evidence.get("readable_text_pages"),
            "working_sidecars": [
                _relative(Path(value), root) for value in _working_sidecars(working_dir)
            ],
        }
    )
    sample["tracking_sidecars"] = [
        value
        for value in sample["working_sidecars"]
        if Path(value).name == "translate_tracking.json"
    ]
    sample["terminal_status"] = (
        "PROCESS_FAILED"
        if exit_code != 0
        else evidence.get("error")
        if evidence.get("error")
        else "SUCCESS"
    )
    if sample["terminal_status"] != "SUCCESS":
        sample["external_failure_reason"] = _external_reason(stdout_path, stderr_path)
    _write_json(manifest_path, manifest)
    print(f"{SAMPLE_ID}: {sample['terminal_status']} (exit={exit_code})")
    return 0


def verify_manifest(run_dir: Path) -> list[str]:
    root = repo_root(run_dir)
    run_dir = run_dir.resolve()
    manifest_path = run_dir / "run_manifest.json"
    if not manifest_path.is_file():
        return ["missing baseline run_manifest.json"]
    manifest = _read_json(manifest_path)
    rows = manifest.get("samples")
    errors: list[str] = []
    if not isinstance(rows, list) or len(rows) != 1:
        return ["baseline run manifest must contain exactly one sample"]
    row = rows[0]
    if row.get("sample_id") != SAMPLE_ID:
        errors.append("baseline sample_id mismatch")
    if row.get("model") != MODEL:
        errors.append("baseline model mismatch")
    if row.get("auto_term_extraction") is not False:
        errors.append("baseline auto term extraction is not disabled")
    if row.get("process_start_count") != 1 or row.get("started") is not True:
        errors.append("baseline must have exactly one confirmed process start")
    if row.get("terminal_status") != "SUCCESS":
        errors.append(f"baseline terminal_status={row.get('terminal_status')}")
    if row.get("terminal_status") not in TERMINAL_STATUSES:
        errors.append("baseline terminal status is illegal")
    glossary = _resolve(str(row.get("glossary_path", "")), root)
    decisions = _resolve(str(row.get("decisions_path", "")), root)
    source = _resolve(str(row.get("source_pdf", "")), root)
    project_target = _resolve(str(row.get("project_target_pdf", "")), root)
    for path, field in (
        (glossary, "glossary_sha256"),
        (decisions, "decisions_sha256"),
        (source, "source_sha256"),
        (project_target, "project_target_sha256"),
    ):
        if not path.is_file() or sha256_file(path) != row.get(field):
            errors.append(f"baseline immutable identity changed: {field}")
    output = _resolve(str(row.get("output_pdf", "")), root)
    out_dir = _resolve(str(row.get("out_dir", "")), root)
    evidence = _output_evidence(out_dir)
    if (
        not output.is_file()
        or evidence.get("error") is not None
        or _relative(Path(str(evidence.get("output_pdf", ""))), root)
        != row.get("output_pdf")
        or evidence.get("output_pdf_sha256") != row.get("output_pdf_sha256")
        or evidence.get("page_count") != row.get("page_count")
    ):
        errors.append("baseline output PDF evidence changed or is invalid")
    tracking = row.get("tracking_sidecars") or []
    if len(tracking) != 1 or not _resolve(tracking[0], root).is_file():
        errors.append("baseline must record one readable translate_tracking.json")
    if manifest.get("babeldoc_tree_at_preflight") != _git_value(
        root, "rev-parse", "HEAD:babeldoc"
    ):
        errors.append("babeldoc product tree changed after baseline preflight")
    before = manifest.get("protected_inputs_before")
    after = _inventory(root, _resolve(row["project_input"], root), source)
    manifest["protected_inputs_after"] = after
    manifest["verification"] = {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "verified_at": _now(),
    }
    if before != after:
        errors.append("protected source/project/historical inputs changed")
        manifest["verification"]["status"] = "FAIL"
        manifest["verification"]["errors"] = errors
    _write_json(manifest_path, manifest)
    return errors


def _verify(args: argparse.Namespace) -> int:
    root = repo_root()
    run_dir = _resolve(args.run_dir, root)
    errors = verify_manifest(run_dir)
    if errors:
        for error in errors:
            print(f"VERIFY ERROR: {error}", file=sys.stderr)
        return 1
    print("NEA baseline verify PASS: one GPT-4o process, readable target PDF")
    return 0


def _upstream(arguments: list[str]) -> int:
    key = os.environ.get("OPENAI_API_KEY")
    if not key or not key.strip():
        print("OPENAI_API_KEY is absent or empty", file=sys.stderr)
        return 2
    sys.argv = ["babeldoc", *arguments, "--openai-api-key", key]
    from babeldoc.main import cli

    cli()
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    preflight = subparsers.add_parser("preflight")
    preflight.add_argument("--sample-id", required=True)
    preflight.add_argument("--source", required=True)
    preflight.add_argument("--project-input", required=True)
    preflight.add_argument("--out", required=True)
    preflight.add_argument("--run-dir", required=True)
    preflight.set_defaults(handler=_preflight)
    run = subparsers.add_parser("run")
    run.add_argument("--run-dir", required=True)
    run.add_argument("--model", required=True)
    run.set_defaults(handler=_run)
    verify = subparsers.add_parser("verify")
    verify.add_argument("--run-dir", required=True)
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
        print(f"NEA baseline {args.command} failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


__all__ = ["MODEL", "SAMPLE_ID", "verify_manifest"]

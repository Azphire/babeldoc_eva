"""Discover and freeze the nuclear ZH-to-EN project output."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .single_publication import SinglePublicationConfig
from .single_publication import discover_single_publication

EXPECTED_INPUT_DOCUMENTS = 1
CONFIG = SinglePublicationConfig(
    profile="project_nuclear",
    default_run_id="project_nuclear",
    run_label="NUCLEAR",
    input_root="examples/ci/output_nuclear",
    source_lang="zh",
    target_lang="en",
    missing_terms_code="MISSING_NUCLEAR_TERM_DECISIONS",
)


def _discover(
    input_dir: Path,
    repo_root: Path,
    run_id: str,
    *,
    enforce_repository_layout: bool,
) -> dict[str, Any]:
    return discover_single_publication(
        input_dir,
        repo_root,
        run_id,
        CONFIG,
        enforce_repository_layout=enforce_repository_layout,
    )


def discover(
    input_dir: Path, repo_root: Path, run_id: str = CONFIG.default_run_id
) -> dict[str, Any]:
    return _discover(
        input_dir,
        repo_root,
        run_id,
        enforce_repository_layout=True,
    )


__all__ = ["CONFIG", "EXPECTED_INPUT_DOCUMENTS", "discover"]

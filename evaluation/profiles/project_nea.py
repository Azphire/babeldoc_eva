"""Discover and freeze the single-document NEA evaluation project output."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .single_publication import SinglePublicationConfig
from .single_publication import discover_single_publication

EXPECTED_DOCUMENTS = frozenset({"NEA_Arts-whole-en"})
EXPECTED_INPUT_DOCUMENTS = 1
CONFIG = SinglePublicationConfig(
    profile="project_nea",
    default_run_id="project_NEA",
    run_label="NEA",
    input_root="examples/ci/output_NEA",
    source_lang="en",
    target_lang="zh",
    missing_terms_code="MISSING_NEA_TERM_DECISIONS",
    expected_sample_id="NEA_Arts-whole-en",
)


def _discover(
    input_dir: Path,
    repo_root: Path,
    run_id: str,
    *,
    enforce_repository_layout: bool,
) -> dict[str, Any]:
    """Backward-compatible fixture hook used by the existing NEA smoke."""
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


__all__ = [
    "CONFIG",
    "EXPECTED_DOCUMENTS",
    "EXPECTED_INPUT_DOCUMENTS",
    "discover",
]

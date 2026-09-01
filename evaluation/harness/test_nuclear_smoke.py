"""Single offline smoke for both manifest-driven publication profiles."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from . import atomic_result
from .baseline_reference import PROJECT_ONLY_METRICS
from .deterministic import _protected_roots_for_run
from .nea_report import _arm_report
from .nea_verify import exact_outputs
from .run_single_baseline import _inventory
from .term_audit import _baseline_documents
from .term_audit import build_pair_rows
from .term_audit import normalize_observed
from .term_audit import strict_literal_alignment


def _write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def _pdf(path: Path, text: str) -> None:
    import pymupdf

    path.parent.mkdir(parents=True, exist_ok=True)
    document = pymupdf.open()
    page = document.new_page(width=300, height=400)
    page.insert_text((30, 50), text)
    document.save(path)
    document.close()


def run_smoke() -> None:
    # The existing profile remains usable after extracting the shared helper.
    from .test_nea_smoke import run_smoke as run_nea_smoke

    run_nea_smoke()

    from evaluation.profiles.project_nuclear import _discover

    with tempfile.TemporaryDirectory(prefix="nuclear-smoke-") as raw:
        root = Path(raw)
        nea_roots = _protected_roots_for_run(
            root / "evaluation/runs/project_NEA/project", root
        )
        nuclear_roots = _protected_roots_for_run(
            root / "evaluation/runs/project_nuclear/project", root
        )
        assert "evaluation/runs/project_NEA" not in nea_roots
        assert "evaluation/runs/project_NEA" in nuclear_roots
        sample_id = "nuclear-fixture-zh"
        input_dir = root / "examples/ci/output_nuclear"
        work = input_dir / "work"
        source = root / "examples/ci" / f"{sample_id}.pdf"
        work_source = work / "input.pdf"
        target = input_dir / f"{sample_id}.no_watermark.en.mono.pdf"
        _pdf(source, "nuclear source fixture")
        work_source.parent.mkdir(parents=True, exist_ok=True)
        work_source.write_bytes(source.read_bytes())
        _pdf(target, "Nuclear Fuel Cycle")
        nea_inventory = _inventory(
            root,
            input_dir,
            source,
            root / "evaluation/runs/project_NEA/baseline_translation",
        )
        nuclear_inventory = _inventory(
            root,
            input_dir,
            source,
            root / "evaluation/runs/project_nuclear/baseline_translation",
        )
        assert "evaluation/runs/project_NEA" not in nea_inventory["roots"]
        assert "evaluation/runs/project_NEA" in nuclear_inventory["roots"]
        _write_json(
            input_dir / f"{sample_id}.decisions.json",
            {
                "format_version": 3,
                "sample": sample_id,
                "terms": {"核燃料循环": "nuclear fuel cycle"},
                "page_kinds": {"1": "article_body"},
                "drop_caps": {},
            },
        )
        tracking = {
            "page": [
                {
                    "paragraph": [
                        {
                            "input": "核 燃料循环",
                            "output": "Nuclear Fuel Cycle",
                            "llm_translate_trackers": [],
                        }
                    ]
                }
            ],
            "cross_page": [],
            "cross_column": [],
        }
        _write_json(work / "translate_tracking.json", tracking)
        _write_json(work / "chain_report.json", {"boundaries": []})
        _write_json(
            work / "chain_translation.report.json",
            {"language": "en", "chains": []},
        )
        _write_json(
            work / "minimal_run.report.json",
            {
                "status": "complete",
                "completed": True,
                "translation_performed": True,
                "output": {"no_watermark_mono": str(target)},
            },
        )
        manifest = _discover(
            input_dir,
            root,
            "project_nuclear",
            enforce_repository_layout=False,
        )
        assert manifest["profile"] == "project_nuclear"
        assert manifest["run_label"] == "NUCLEAR"
        assert manifest["direction"] == "ZH_TO_EN"
        document = manifest["documents"][0]
        assert document["direction"] == "zh-en"
        assert document["source_lang"] == "zh"
        assert document["target_lang"] == "en"

        baseline_manifest = root / "baseline_manifest.json"
        _write_json(
            baseline_manifest,
            {
                "samples": [
                    {
                        "sample_id": sample_id,
                        "source_sha256": document["source_sha256"],
                        "output_pdf": str(target),
                        "output_pdf_sha256": document["target_sha256"],
                        "tracking_sidecars": [str(work / "translate_tracking.json")],
                        "terminal_status": "SUCCESS",
                    }
                ]
            },
        )
        assert set(_baseline_documents(baseline_manifest, root)) == {sample_id}

        strict = strict_literal_alignment(
            record={"output": "Nuclear Fuel Cycle"},
            target_page_text="NUCLEAR FUEL CYCLE",
            candidates=["nuclear fuel cycle"],
            direction="ZH_TO_EN",
        )
        assert strict is not None
        assert normalize_observed(strict["observed_target_span"], "ZH_TO_EN") == (
            "nuclear fuel cycle"
        )
        occurrence_rows = [
            {
                "occurrence_id": occurrence_id,
                "status": "ALIGNED",
                "observed_target_span": span,
                "normalized_observed_target": normalize_observed(span, "ZH_TO_EN"),
            }
            for occurrence_id, span in (
                ("occ-1", "Nuclear Fuel Cycle"),
                ("occ-2", "nuclear fuel cycle"),
            )
        ]
        pair = {
            "pair_id": "pair-1",
            "occurrence_id_i": "occ-1",
            "occurrence_id_j": "occ-2",
            "source_page_i": 1,
            "source_page_j": 2,
        }
        paired = build_pair_rows([pair], occurrence_rows, occurrence_rows)
        assert paired[0]["T5_consistent"] == 1
        assert paired[0]["baseline_consistent"] == 1

        unsupported = [
            atomic_result(
                metric,
                "baseline_reference",
                sample_id,
                "document",
                "N_A_UNSUPPORTED",
                reason="no project sidecar operand",
            )
            for metric in PROJECT_ONLY_METRICS
        ]
        assert all(value["status"] == "N_A_UNSUPPORTED" for value in unsupported)

        report = _arm_report(
            arm="project",
            pages=1,
            ledger=[],
            links=["[decision audit](decision_audit_NUCLEAR.md)"],
            label="NUCLEAR",
            direction="ZH_TO_EN",
        )
        assert "# NUCLEAR project" in report and "ZH_TO_EN" in report
        required = exact_outputs("NUCLEAR")
        assert "comparison/NUCLEAR_project_vs_baseline.md" in required
        assert "project/final/mqm_NUCLEAR_detailed.md" in required


if __name__ == "__main__":
    run_smoke()
    print("NUCLEAR_SMOKE_PASS")

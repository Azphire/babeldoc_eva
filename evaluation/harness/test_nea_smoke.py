"""Single offline smoke for the one-document NEA evaluation wiring."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from . import atomic_result
from .baseline_reference import PROJECT_ONLY_METRICS
from .baseline_seam_mqm import _flatten_tracking
from .nea_report import _arm_report
from .nea_report import _metric_summary
from .term_audit import _baseline_documents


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
    from evaluation.profiles.project_nea import _discover

    with tempfile.TemporaryDirectory(prefix="nea-smoke-") as raw:
        root = Path(raw)
        sample_id = "NEA_Arts-whole-en"
        input_dir = root / "examples/ci/output_NEA"
        sample_root = input_dir / sample_id
        work = sample_root / "work" / sample_id
        source = root / "examples/ci" / f"{sample_id}.pdf"
        work_source = work / "input.pdf"
        target = sample_root / f"{sample_id}.no_watermark.zh.mono.pdf"
        _pdf(source, "National Endowment for the Arts")
        work_source.parent.mkdir(parents=True, exist_ok=True)
        work_source.write_bytes(source.read_bytes())
        _pdf(target, "美国国家艺术基金会")
        _write_json(
            input_dir / f"{sample_id}.decisions.json",
            {
                "format_version": 3,
                "sample": sample_id,
                "terms": {"National Endowment for the Arts": "美国国家艺术基金会"},
                "page_kinds": {"1": "article_body"},
                "drop_caps": {},
            },
        )
        tracking = {
            "page": [
                {
                    "paragraph": [
                        {
                            "input": "National Endowment for the Arts",
                            "output": "美国国家艺术基金会",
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
            {"language": "zh", "chains": []},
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
            "project_NEA_smoke",
            enforce_repository_layout=False,
        )
        assert manifest["profile"] == "project_nea"
        assert len(manifest["documents"]) == 1
        assert manifest["discovered_documents"] == 1
        assert manifest["documents"][0]["decision_counts"]["terms"] == 1

        baseline_manifest = root / "baseline_manifest.json"
        _write_json(
            baseline_manifest,
            {
                "samples": [
                    {
                        "sample_id": sample_id,
                        "source_sha256": manifest["documents"][0]["source_sha256"],
                        "output_pdf": str(target),
                        "output_pdf_sha256": manifest["documents"][0]["target_sha256"],
                        "tracking_sidecars": [str(work / "translate_tracking.json")],
                        "terminal_status": "SUCCESS",
                    }
                ]
            },
        )
        baseline = _baseline_documents(baseline_manifest, root)
        assert set(baseline) == {sample_id}
        flattened = _flatten_tracking(tracking)
        assert len(flattened) == 1 and flattened[0]["output"] == "美国国家艺术基金会"

        project_atomic = [
            atomic_result(
                "text_layer.searchable",
                "project_NEA_smoke",
                sample_id,
                "page:1",
                "SCORED",
                1,
            )
        ]
        baseline_atomic = [
            atomic_result(
                "text_layer.searchable",
                "baseline_reference",
                sample_id,
                "page:1",
                "SCORED",
                1,
            )
        ]
        summary = _metric_summary(
            project_atomic, baseline_atomic, [], [], []
        )
        searchable = next(
            value for value in summary if value["metric_id"] == "text_layer.searchable"
        )
        assert searchable["paired_items"] == 1 and searchable["tie"] == 1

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
            ledger=project_atomic,
            links=[
                "[page detail](page_scores_detailed.md)",
                "[MQM detail](mqm_NEA_detailed.md)",
                "[term occurrences](../term_audit/term_occurrences_detailed.csv)",
                "[decision audit](../term_audit/decision_audit_NEA.md)",
            ],
        )
        for marker in (
            "page_scores_detailed.md",
            "mqm_NEA_detailed.md",
            "term_occurrences_detailed.csv",
            "decision_audit_NEA.md",
        ):
            assert marker in report


if __name__ == "__main__":
    run_smoke()
    print("NEA_SMOKE_PASS")

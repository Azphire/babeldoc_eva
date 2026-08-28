"""E01/P01 input and upstream-capability audit.

This module intentionally audits only source PDFs, human/corpus annotations, and
read-only BabelDOC interfaces. Historical translation PDFs are outside P01.
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any


SAMPLES: tuple[dict[str, Any], ...] = (
    {
        "sample": "Courier-en",
        "source_lang": "en",
        "target_lang": "zh",
        "pages": 8,
        "sha256": "9fcb6b5e7d5a51972d766b98518554c64ef39080371ec98b4d04570402ea275a",
        "human_terms": 14,
    },
    {
        "sample": "Vogue-en",
        "source_lang": "en",
        "target_lang": "zh",
        "pages": 3,
        "sha256": "d1bfee53834180de22e3c890a08a7f7fc7cc708024189a7df265248a4f9024d9",
        "human_terms": 0,
    },
    {
        "sample": "CERNCourier-en",
        "source_lang": "en",
        "target_lang": "zh",
        "pages": 4,
        "sha256": "c099e0094adf0782bd45746860c95cef6934e919f4cc7c527f48bd01a4eb0929",
        "human_terms": 0,
    },
    {
        "sample": "AramcoWorld-en-v2",
        "source_lang": "en",
        "target_lang": "zh",
        "pages": 9,
        "sha256": "174cf0480ded6fb10bbbaa6368dc6b578bfd54835e2d2ff886073a23ae873663",
        "human_terms": 0,
    },
    {
        "sample": "FD-en-v2",
        "source_lang": "en",
        "target_lang": "zh",
        "pages": 9,
        "sha256": "15e00ca85f0ee3ad9e3ae7a71af8808b57da6bb57f63708943b2a6b9dad4d622",
        "human_terms": 5,
    },
    {
        "sample": "Courier-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 8,
        "sha256": "2975c623b0bc604a4deb15f36229de512d295f69e171462f083b3c7d494bbaf1",
        "human_terms": 0,
    },
    {
        "sample": "HuaweiTech-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 6,
        "sha256": "2b94ce0595b233eefe12b3baa2dbcee83ae18843ace427bcd6e70cdbe6876633",
        "human_terms": 9,
    },
    {
        "sample": "ABB-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 9,
        "sha256": "e8249e884bea2f35239f708247367105aac029e1b758d1905eda6d5f90802f97",
        "human_terms": 1,
    },
    {
        "sample": "bull-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 9,
        "sha256": "c558d56210f59d35ef6ab52a7ae8e995ba7e7c82c2e400ecbf64033fe7970ce5",
        "human_terms": 11,
    },
    {
        "sample": "fd-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 6,
        "sha256": "d35732f1e72066e454be895feb5df1342d762a8a9ca84438914312c30dba473d",
        "human_terms": 46,
    },
    {
        "sample": "ITU-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 8,
        "sha256": "7439fda916c675e26b57b11fdcf66b4aa8f15324bf48f8cc980afa66a75c25f3",
        "human_terms": 11,
    },
    {
        "sample": "WIPO-zh",
        "source_lang": "zh",
        "target_lang": "en",
        "pages": 6,
        "sha256": "7f3d8f31f17aab47464690c7d1c4aaaa3970525ed006ffaeec579214e3562800",
        "human_terms": 10,
    },
)

EXPECTED_ANNOTATIONS = {
    "page_boundaries": 73,
    "page_boundary_positive": 9,
    "page_boundary_negative": 64,
    "column_candidates": 24,
    "column_continue": 16,
    "column_no": 8,
    "human_terms": 107,
    "human_page_kinds": 53,
    "human_drop_caps": 4,
}

AUDIT_RELATIVE_DIR = Path("evaluation/e01/frozen/audit")
def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _pdf_pages(path: Path) -> int:
    # The fixed corpus stores every page as an explicit page-tree object.  This
    # token is distinct from /Pages because of the word boundary.  Keeping P01
    # dependency-free makes the prescribed plain ``python -B`` command usable.
    page_objects = re.findall(rb"/Type\s*/Page\b", path.read_bytes())
    if not page_objects:
        raise ValueError("PDF contains no explicit /Type /Page objects")
    return len(page_objects)


def _properties(mapping: Any) -> dict[str, Any]:
    return mapping if isinstance(mapping, dict) else {}


def _sample_map(entries: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {
        str(entry.get("file")): entry
        for entry in entries
        if isinstance(entry, dict) and isinstance(entry.get("file"), str)
    }


def build_input_manifest(repo_root: Path) -> dict[str, Any]:
    corpus_manifest_path = repo_root / "corpus/manifest.json"
    registry_path = repo_root / "corpus/registry.user.json"
    corpus_manifest = _read_json(corpus_manifest_path)
    registry = _read_json(registry_path)
    declared = _sample_map(list(corpus_manifest.get("samples", [])))
    registered = _sample_map(list(registry.get("entries", [])))

    documents: list[dict[str, Any]] = []
    for expected in SAMPLES:
        filename = f"{expected['sample']}.pdf"
        relative_path = Path("examples/ci") / filename
        source_path = repo_root / relative_path
        ordinary_file = source_path.is_file()
        actual_sha256 = _sha256(source_path) if ordinary_file else None
        page_error = None
        actual_pages = None
        if ordinary_file:
            try:
                actual_pages = _pdf_pages(source_path)
            except Exception as exc:  # pragma: no cover - retained in audit output
                page_error = f"{type(exc).__name__}: {exc}"

        manifest_entry = declared.get(filename, {})
        registry_entry = registered.get(filename, {})
        direction = f"{expected['source_lang']}->{expected['target_lang']}"
        documents.append(
            {
                "sample": expected["sample"],
                "path": relative_path.as_posix(),
                "ordinary_file": ordinary_file,
                "bytes": source_path.stat().st_size if ordinary_file else None,
                "direction": direction,
                "source_lang": expected["source_lang"],
                "target_lang": expected["target_lang"],
                "expected_pages": expected["pages"],
                "actual_pages": actual_pages,
                "pages_match": actual_pages == expected["pages"],
                "page_read_error": page_error,
                "expected_sha256": expected["sha256"],
                "actual_sha256": actual_sha256,
                "sha256_match": actual_sha256 == expected["sha256"],
                "expected_human_terms": expected["human_terms"],
                "corpus_manifest_match": {
                    "present": bool(manifest_entry),
                    "pages": manifest_entry.get("pages") == expected["pages"],
                    "sha256": manifest_entry.get("sha256") == expected["sha256"],
                    "source_lang": manifest_entry.get("source_lang")
                    == expected["source_lang"],
                    "target_lang": manifest_entry.get("target_lang")
                    == expected["target_lang"],
                },
                "registry_match": {
                    "present": bool(registry_entry),
                    "source_lang": registry_entry.get("source_lang")
                    == expected["source_lang"],
                    "target_lang": registry_entry.get("target_lang")
                    == expected["target_lang"],
                },
            }
        )

    return {
        "schema_version": 1,
        "stage": "E01/P01",
        "scope": "source PDFs only",
        "historical_translation_pdfs": {
            "included": False,
            "read": False,
            "scored": False,
            "compared": False,
            "explicitly_excluded_pattern": "examples/ci/output_baseline/pdf/**",
        },
        "documents": documents,
        "totals": {
            "expected_documents": 12,
            "ordinary_files": sum(item["ordinary_file"] for item in documents),
            "fully_verified_documents": sum(
                item["ordinary_file"]
                and item["pages_match"]
                and item["sha256_match"]
                for item in documents
            ),
            "expected_pages": 85,
            "actual_pages": sum(
                item["actual_pages"] or 0 for item in documents
            ),
            "directions": {
                "en->zh": sum(item["direction"] == "en->zh" for item in documents),
                "zh->en": sum(item["direction"] == "zh->en" for item in documents),
            },
            "expected_documents_with_human_terms": 8,
            "expected_human_terms": 107,
        },
        "declared_inputs": {
            "corpus_manifest": "corpus/manifest.json",
            "registry": "corpus/registry.user.json",
            "corpus_manifest_samples": len(declared),
            "registry_entries": len(registered),
        },
    }


def build_annotation_inventory(repo_root: Path) -> dict[str, Any]:
    reviews_dir = repo_root / "reviews"
    chain_path = repo_root / "corpus/chain_labels.user.json"
    columns_path = repo_root / "reviews/column_pairs.adjudication.json"
    page_labels_path = repo_root / "corpus/page_labels.json"

    decisions_paths = sorted(reviews_dir.glob("*.decisions.json"))
    draft_paths = sorted(reviews_dir.glob("*.review.json"))
    html_paths = sorted(reviews_dir.glob("*.review.html"))
    decisions_by_sample = {
        path.name.removesuffix(".decisions.json"): _read_json(path)
        for path in decisions_paths
    }

    per_sample: list[dict[str, Any]] = []
    for expected in SAMPLES:
        sample = expected["sample"]
        decision = _properties(decisions_by_sample.get(sample, {}))
        terms = _properties(decision.get("terms"))
        page_kinds = _properties(decision.get("page_kinds"))
        drop_caps = _properties(decision.get("drop_caps"))
        per_sample.append(
            {
                "sample": sample,
                "decision_file": (
                    f"reviews/{sample}.decisions.json"
                    if sample in decisions_by_sample
                    else None
                ),
                "terms": len(terms),
                "expected_terms": expected["human_terms"],
                "terms_match": len(terms) == expected["human_terms"],
                "page_kinds": len(page_kinds),
                "drop_caps": len(drop_caps),
            }
        )

    chain_labels = _read_json(chain_path)
    boundary_by_sample: list[dict[str, Any]] = []
    boundary_positive = 0
    boundary_negative = 0
    for expected in SAMPLES:
        filename = f"{expected['sample']}.pdf"
        labels = _properties(chain_labels.get(filename))
        positive = sum(
            value.get("link") is True
            for value in labels.values()
            if isinstance(value, dict)
        )
        negative = sum(
            value.get("link") is False
            for value in labels.values()
            if isinstance(value, dict)
        )
        boundary_positive += positive
        boundary_negative += negative
        boundary_by_sample.append(
            {
                "sample": expected["sample"],
                "positive": positive,
                "negative": negative,
                "total": positive + negative,
            }
        )

    column_data = _read_json(columns_path)
    column_pairs = list(column_data.get("pairs", []))
    column_continue = sum(
        pair.get("continues") is True
        for pair in column_pairs
        if isinstance(pair, dict)
    )
    column_no = sum(
        pair.get("continues") is False
        for pair in column_pairs
        if isinstance(pair, dict)
    )
    page_labels = _read_json(page_labels_path)
    labeled_pages = sum(
        len(_properties(document_labels)) for document_labels in page_labels.values()
    )

    actual_counts = {
        "page_boundaries": boundary_positive + boundary_negative,
        "page_boundary_positive": boundary_positive,
        "page_boundary_negative": boundary_negative,
        "column_candidates": len(column_pairs),
        "column_continue": column_continue,
        "column_no": column_no,
        "human_terms": sum(item["terms"] for item in per_sample),
        "human_page_kinds": sum(item["page_kinds"] for item in per_sample),
        "human_drop_caps": sum(item["drop_caps"] for item in per_sample),
    }

    return {
        "schema_version": 1,
        "stage": "E01/P01",
        "artifact_classes": {
            "human_decisions": {
                "pattern": "reviews/*.decisions.json",
                "role": "human-authored decisions used as ground truth",
                "count": len(decisions_paths),
                "files": [
                    path.relative_to(repo_root).as_posix() for path in decisions_paths
                ],
            },
            "machine_drafts": {
                "pattern": "reviews/*.review.json",
                "role": "machine-generated drafts; not human ground truth",
                "count": len(draft_paths),
                "files": [path.relative_to(repo_root).as_posix() for path in draft_paths],
            },
            "html_displays": {
                "pattern": "reviews/*.review.html",
                "role": "HTML displays; not annotation input",
                "count": len(html_paths),
                "files": [path.relative_to(repo_root).as_posix() for path in html_paths],
            },
        },
        "sources": {
            "page_boundaries": "corpus/chain_labels.user.json",
            "column_candidates": "reviews/column_pairs.adjudication.json",
            "page_labels": "corpus/page_labels.json",
            "corpus_manifest": "corpus/manifest.json",
            "registry": "corpus/registry.user.json",
        },
        "per_sample_human_decisions": per_sample,
        "page_boundaries_by_sample": boundary_by_sample,
        "page_label_inventory": {
            "documents": len(page_labels),
            "labeled_pages": labeled_pages,
            "note": "These corpus page labels are inventoried separately from human page-kind decisions.",
        },
        "column_declared_counts": column_data.get("counts"),
        "expected_counts": EXPECTED_ANNOTATIONS,
        "actual_counts": actual_counts,
        "counts_match": {
            key: actual_counts[key] == expected
            for key, expected in EXPECTED_ANNOTATIONS.items()
        },
    }


def _literal(node: ast.AST | None) -> Any:
    if node is None:
        return None
    try:
        return ast.literal_eval(node)
    except (ValueError, TypeError):
        return ast.unparse(node)


def _probe_cli_source(main_path: Path) -> dict[str, Any]:
    tree = ast.parse(main_path.read_text(encoding="utf-8"), filename=str(main_path))
    actions: dict[str, dict[str, Any]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not isinstance(node.func, ast.Attribute) or node.func.attr != "add_argument":
            continue
        option_strings = [
            value
            for value in (_literal(argument) for argument in node.args)
            if isinstance(value, str)
        ]
        if not option_strings:
            continue
        keywords = {keyword.arg: keyword.value for keyword in node.keywords if keyword.arg}
        explicit_dest = _literal(keywords.get("dest"))
        long_options = [value for value in option_strings if value.startswith("--")]
        inferred = (long_options[0] if long_options else option_strings[0]).lstrip("-")
        dest = explicit_dest if isinstance(explicit_dest, str) else inferred.replace("-", "_")
        actions[dest] = {
            "status": "EXPOSED",
            "dest": dest,
            "option_strings": option_strings,
            "action": _literal(keywords.get("action")) or "store",
            "required": bool(_literal(keywords.get("required"))),
            "default": _literal(keywords.get("default")),
        }

    required = {
        "input": "files",
        "target_language": "lang_out",
        "model": "openai_model",
        "glossary": "glossary_files",
        "output_directory": "output",
        "tracking_working_directory": "working_dir",
        "tracking_debug_trigger": "debug",
    }
    return {
        role: actions.get(dest, {"status": "NOT_EXPOSED", "dest": dest})
        for role, dest in required.items()
    }


def _glossary_method_contract(glossary_path: Path) -> dict[str, Any]:
    source = glossary_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(glossary_path))
    glossary_class = next(
        (
            node
            for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == "Glossary"
        ),
        None,
    )
    method = None
    if glossary_class is not None:
        method = next(
            (
                node
                for node in glossary_class.body
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name == "from_csv"
            ),
            None,
        )
    argument_names = [argument.arg for argument in method.args.args] if method else []
    decorators = [ast.unparse(item) for item in method.decorator_list] if method else []
    return {
        "class_found": glossary_class is not None,
        "method_found": method is not None,
        "classmethod": "classmethod" in decorators,
        "arguments": argument_names,
        "required_columns_declared": all(
            token in source for token in ('"source"', '"target"')
        ),
        "target_language_column_declared": '"tgt_lng"' in source,
    }


def _csv_roundtrip(terms: dict[str, Any], target_lang: str) -> bool:
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=["source", "target", "tgt_lng"])
    writer.writeheader()
    for source, target in terms.items():
        writer.writerow(
            {"source": source, "target": target, "tgt_lng": target_lang}
        )
    buffer.seek(0)
    rows = list(csv.DictReader(buffer))
    reconstructed = {row["source"]: row["target"] for row in rows}
    return reconstructed == terms and all(
        row.get("tgt_lng") == target_lang for row in rows
    )


def _probe_glossary(
    repo_root: Path, annotation_inventory: dict[str, Any]
) -> dict[str, Any]:
    sample_targets = {item["sample"]: item["target_lang"] for item in SAMPLES}
    results: list[dict[str, Any]] = []
    contract = _glossary_method_contract(repo_root / "babeldoc/glossary.py")
    for sample_record in annotation_inventory["per_sample_human_decisions"]:
        sample = sample_record["sample"]
        if sample_record["terms"] == 0:
            continue
        decision_path = repo_root / f"reviews/{sample}.decisions.json"
        terms = _properties(_read_json(decision_path).get("terms"))
        compatible = all(
            isinstance(source, str) and isinstance(target, str)
            for source, target in terms.items()
        ) and _csv_roundtrip(terms, sample_targets[sample])
        results.append(
            {
                "sample": sample,
                "input_terms": len(terms),
                "lossless_csv_compatible": compatible,
            }
        )
    method_compatible = (
        contract["method_found"]
        and contract["classmethod"]
        and contract["arguments"] == ["cls", "file_path", "target_lang_out"]
        and contract["required_columns_declared"]
        and contract["target_language_column_declared"]
    )
    usable = (
        method_compatible
        and bool(results)
        and all(item["lossless_csv_compatible"] for item in results)
    )
    return {
        "status": "INPUT_CONTRACT_COMPATIBLE" if usable else "INCOMPATIBLE",
        "class_method": "babeldoc.glossary.Glossary.from_csv",
        "source_contract": contract,
        "human_terms_loadable": usable,
        "probe_mode": "read-only method-contract inspection plus lossless CSV roundtrip",
        "runtime_matcher_backend_imported": False,
        "input_contract": "CSV columns source,target,tgt_lng",
        "human_decision_format": "JSON source-to-target mappings",
        "adaptation": "lossless CSV serialization only; Glossary implementation is reused unchanged",
        "term_bearing_documents_probed": len(results),
        "per_sample": results,
    }


def build_upstream_capabilities(
    repo_root: Path, annotation_inventory: dict[str, Any]
) -> dict[str, Any]:
    cli_parameters = _probe_cli_source(repo_root / "babeldoc/main.py")
    cli_status = (
        "AVAILABLE"
        if all(item["status"] == "EXPOSED" for item in cli_parameters.values())
        else "INCOMPLETE"
    )

    translator_source = (
        repo_root / "babeldoc/format/pdf/document_il/midend/il_translator.py"
    ).read_text(encoding="utf-8")
    term_source = (
        repo_root
        / "babeldoc/format/pdf/document_il/midend/automatic_term_extractor.py"
    ).read_text(encoding="utf-8")
    pyproject_source = (repo_root / "pyproject.toml").read_text(encoding="utf-8")
    eval_tool_path = repo_root / "tools/eval_report.py"

    return {
        "schema_version": 1,
        "stage": "E01/P01",
        "network_or_api_calls": "NONE",
        "babeldoc_cli": {
            "status": cli_status,
            "entry_point": "babeldoc.main:cli",
            "entry_point_declared": 'babeldoc = "babeldoc.main:cli"'
            in pyproject_source,
            "probe_mode": "read-only AST inspection of create_parser declarations; CLI execution was not invoked",
            "parameters": cli_parameters,
            "error": None,
        },
        "glossary_from_csv": _probe_glossary(repo_root, annotation_inventory),
        "tracking": {
            "status": "CODE_SUPPORTED_BUT_NO_P01_SIDECAR_INPUT",
            "cli_control": "--working-dir preserves per-input working artifacts; --debug also triggers tracking writes",
            "dedicated_tracking_switch": "NOT_EXPOSED",
            "declared_sidecars": {
                "translate_tracking.json": "translate_tracking.json" in translator_source,
                "term_extractor_tracking.json": "term_extractor_tracking.json"
                in term_source,
                "term_extractor_freq.json": "term_extractor_freq.json" in term_source,
            },
            "P01_sidecars_read": False,
            "P01_internal_metrics_supported": False,
            "policy": "READ_ONLY_IF_PRESENT_IN_A_FUTURE_EVALUATED_RUN",
        },
        "pdf_evaluation_tool": {
            "path": "tools/eval_report.py",
            "ordinary_file": eval_tool_path.is_file(),
            "directly_reusable": eval_tool_path.is_file(),
            "status": "AVAILABLE" if eval_tool_path.is_file() else "ABSENT",
            "decision": "record only; do not fork",
        },
    }


def build_tool_decisions(capabilities: dict[str, Any]) -> dict[str, Any]:
    glossary_usable = capabilities["glossary_from_csv"]["human_terms_loadable"]
    return {
        "schema_version": 1,
        "stage": "E01/P01",
        "decisions": [
            {
                "object": "BabelDOC CLI",
                "decision": "REUSE_UNCHANGED",
                "constraints": ["no fork", "no monkeypatch"],
            },
            {
                "object": "Glossary.from_csv()",
                "decision": "REUSE_UNCHANGED" if glossary_usable else "NOT_AVAILABLE",
                "constraints": ["do not copy implementation"],
            },
            {
                "object": "upstream tracking sidecar",
                "decision": "READ_ONLY_IF_PRESENT",
                "fallback": "mark related internal metrics unsupported when absent",
            },
            {
                "object": "tools/eval_report.py",
                "decision": "RECORD_CAPABILITY_ONLY",
                "constraints": ["do not fork"],
            },
            {
                "object": "PDF/continuity/terminology evaluators",
                "decision": "BUILD_MINIMAL_LATER",
                "location": "evaluation/e01",
                "constraints": ["do not modify BabelDOC"],
            },
            {
                "object": "ArticleIR/Repair/two-pass HITL",
                "decision": "DO_NOT_PORT",
                "later_work": "capability probes only",
            },
        ],
        "P01_scoring": "NONE",
        "historical_translation_pdf_use": "NONE",
    }


def _contains_unknown(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().upper() == "UNKNOWN"
    if isinstance(value, dict):
        return any(_contains_unknown(item) for item in value.values())
    if isinstance(value, list):
        return any(_contains_unknown(item) for item in value)
    return False


def verify_outputs(
    input_manifest: dict[str, Any],
    annotation_inventory: dict[str, Any],
    capabilities: dict[str, Any],
) -> list[str]:
    errors: list[str] = []
    totals = input_manifest["totals"]
    if totals["fully_verified_documents"] != 12:
        errors.append("not all 12 source PDFs passed ordinary-file/SHA/page checks")
    if totals["actual_pages"] != 85:
        errors.append(f"source page total is {totals['actual_pages']}, expected 85")
    if totals["directions"] != {"en->zh": 5, "zh->en": 7}:
        errors.append(f"direction totals differ: {totals['directions']}")
    for document in input_manifest["documents"]:
        if not all(document["corpus_manifest_match"].values()):
            errors.append(f"corpus manifest differs for {document['sample']}")
        if not all(document["registry_match"].values()):
            errors.append(f"registry differs for {document['sample']}")
    failed_counts = [
        key
        for key, matched in annotation_inventory["counts_match"].items()
        if not matched
    ]
    if failed_counts:
        errors.append(f"annotation counts differ: {', '.join(failed_counts)}")
    if not all(
        item["terms_match"]
        for item in annotation_inventory["per_sample_human_decisions"]
    ):
        errors.append("per-sample human term counts differ")
    if capabilities["babeldoc_cli"]["status"] != "AVAILABLE":
        errors.append(
            f"BabelDOC CLI probe status: {capabilities['babeldoc_cli']['status']}"
        )
    if not capabilities["glossary_from_csv"]["human_terms_loadable"]:
        errors.append(
            "Glossary.from_csv probe status: "
            f"{capabilities['glossary_from_csv']['status']}"
        )
    if _contains_unknown(capabilities):
        errors.append("capability output contains UNKNOWN")
    if input_manifest["historical_translation_pdfs"]["read"]:
        errors.append("historical translation PDFs entered P01 scope")
    return errors


def run(repo_root: Path) -> tuple[dict[str, Any], list[str]]:
    input_manifest = build_input_manifest(repo_root)
    annotation_inventory = build_annotation_inventory(repo_root)
    capabilities = build_upstream_capabilities(repo_root, annotation_inventory)
    tool_decisions = build_tool_decisions(capabilities)
    outputs = {
        "input_manifest.json": input_manifest,
        "annotation_inventory.json": annotation_inventory,
        "upstream_capabilities.json": capabilities,
        "tool_decisions.json": tool_decisions,
    }
    audit_dir = repo_root / AUDIT_RELATIVE_DIR
    for filename, value in outputs.items():
        _write_json(audit_dir / filename, value)
    return outputs, verify_outputs(
        input_manifest, annotation_inventory, capabilities
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify", action="store_true")
    mode.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    outputs, errors = run(args.repo_root)
    if args.verify:
        if errors:
            print("P01 VERIFY FAILED")
            for error in errors:
                print(f"- {error}")
            return 1
        print("P01 VERIFY PASS: 12 source PDFs / 85 pages; annotations and capabilities verified")
        return 0

    input_totals = outputs["input_manifest.json"]["totals"]
    annotation_counts = outputs["annotation_inventory.json"]["actual_counts"]
    capabilities = outputs["upstream_capabilities.json"]
    summary = {
        "status": "PASS" if not errors else "FAIL",
        "documents": input_totals["fully_verified_documents"],
        "pages": input_totals["actual_pages"],
        "directions": input_totals["directions"],
        "annotations": annotation_counts,
        "cli": capabilities["babeldoc_cli"]["status"],
        "glossary": capabilities["glossary_from_csv"]["status"],
        "historical_translation_pdfs_read": False,
        "errors": errors,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

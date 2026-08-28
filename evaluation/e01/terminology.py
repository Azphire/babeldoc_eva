"""Deterministic term occurrence, delivery, compliance, and LTCR metrics."""

from __future__ import annotations

import itertools
import json
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any

from . import atomic_result
from .pdf_metrics import extract_pdf_text_pages


def normalize_term_text(value: str, english: bool = False) -> str:
    """NFKC, remove soft hyphen, join layout whitespace, optionally casefold."""
    normalized = " ".join(
        unicodedata.normalize("NFKC", str(value)).replace("\u00ad", "").split()
    )
    return normalized.casefold() if english else normalized


def leftmost_longest_occurrences(
    text: str,
    terms: list[dict[str, Any]],
    *,
    page: int = 1,
    english: bool = False,
) -> list[dict[str, Any]]:
    """Find fixed source occurrences without allowing target output to alter them."""
    haystack = normalize_term_text(text, english=english)
    candidates: list[tuple[int, int, str, str]] = []
    for index, term in enumerate(terms):
        source = normalize_term_text(str(term.get("source", "")), english=english)
        if not source:
            continue
        start = 0
        while True:
            position = haystack.find(source, start)
            if position < 0:
                break
            term_id = str(term.get("term_id", term.get("id", index)))
            candidates.append((position, position + len(source), term_id, source))
            start = position + 1
    candidates.sort(key=lambda item: (item[0], -(item[1] - item[0]), item[2]))
    selected: list[dict[str, Any]] = []
    cursor = 0
    for start, end, term_id, source in candidates:
        if start < cursor:
            continue
        selected.append(
            {
                "term_id": term_id,
                "page": int(page),
                "start": start,
                "end": end,
                "source": source,
            }
        )
        cursor = end
    return selected


def ltcr_pair_counts(
    occurrences: list[dict[str, Any]], *, cross_page: bool, english: bool = False
) -> tuple[int, int]:
    """Count equal translations among reliable occurrence pairs."""
    reliable = [
        occurrence
        for occurrence in occurrences
        if occurrence.get("reliable", True)
        and occurrence.get("translation", occurrence.get("observed_translation"))
        is not None
    ]
    numerator = 0
    denominator = 0
    for left, right in itertools.combinations(reliable, 2):
        if cross_page and int(left.get("page", 0)) == int(right.get("page", 0)):
            continue
        left_value = normalize_term_text(
            str(left.get("translation", left.get("observed_translation"))),
            english=english,
        )
        right_value = normalize_term_text(
            str(right.get("translation", right.get("observed_translation"))),
            english=english,
        )
        denominator += 1
        numerator += left_value == right_value
    return numerator, denominator


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _resolve_path(value: str, base: Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else (base / path).resolve()


def _documents(payload: dict[str, Any]) -> list[dict[str, Any]]:
    documents = payload.get("documents", [])
    if isinstance(documents, dict):
        return [
            {"document_id": key, **value}
            for key, value in documents.items()
            if isinstance(value, dict)
        ]
    return [value for value in documents if isinstance(value, dict)]


def _document_id(document: dict[str, Any]) -> str:
    value = document.get("document_id", document.get("sample", document.get("id")))
    if value is None:
        raise ValueError("document is missing document_id/sample/id")
    return str(value)


def _terms(document: dict[str, Any], source_lock: dict[str, Any]) -> list[dict[str, Any]]:
    values = document.get("terms")
    if values is None:
        global_terms = source_lock.get("terms", source_lock.get("glossary", []))
        if isinstance(global_terms, list):
            values = [
                value
                for value in global_terms
                if not isinstance(value, dict)
                or value.get("document_id", value.get("sample", _document_id(document)))
                == _document_id(document)
            ]
        elif isinstance(global_terms, dict):
            values = global_terms.get(_document_id(document), global_terms)
    canonical: list[dict[str, Any]] = []
    if isinstance(values, dict):
        for index, (source, target) in enumerate(values.items()):
            if isinstance(target, dict):
                canonical.append(
                    {
                        "term_id": str(target.get("term_id", target.get("id", index))),
                        "source": str(target.get("source", source)),
                        "target": str(target.get("target", target.get("translation", ""))),
                    }
                )
            else:
                canonical.append(
                    {"term_id": str(index), "source": str(source), "target": str(target)}
                )
    elif isinstance(values, list):
        for index, value in enumerate(values):
            if not isinstance(value, dict):
                continue
            source = value.get("source", value.get("source_term"))
            target = value.get(
                "target", value.get("translation", value.get("required_translation"))
            )
            if source is None or target is None:
                continue
            canonical.append(
                {
                    **value,
                    "term_id": str(value.get("term_id", value.get("id", index))),
                    "source": str(source),
                    "target": str(target),
                }
            )
    return canonical


def _pages(document: dict[str, Any], base: Path, source: bool) -> list[str]:
    prefix = "source" if source else "target"
    values = document.get(f"{prefix}_pages")
    if isinstance(values, list):
        return [str(value) for value in values]
    value = document.get(f"{prefix}_text")
    if isinstance(value, str):
        return [value]
    pdf_keys = (
        ("source_pdf", "pdf", "path")
        if source
        else ("target_pdf", "translated_pdf", "pdf", "path")
    )
    pdf = next((document.get(key) for key in pdf_keys if document.get(key)), None)
    if isinstance(pdf, str):
        return extract_pdf_text_pages(_resolve_path(pdf, base))
    return []


def _source_occurrences(
    document: dict[str, Any], terms: list[dict[str, Any]], base: Path
) -> list[dict[str, Any]]:
    explicit = document.get("source_occurrences")
    if isinstance(explicit, list):
        result: list[dict[str, Any]] = []
        for index, value in enumerate(explicit):
            if not isinstance(value, dict) or value.get("term_id") is None:
                continue
            result.append(
                {
                    **value,
                    "term_id": str(value["term_id"]),
                    "page": int(value.get("page", 1)),
                    "occurrence_id": str(
                        value.get("occurrence_id", value.get("id", index))
                    ),
                }
            )
        return result
    english = str(document.get("source_lang", "")).lower().startswith("en")
    result = []
    for page_number, text in enumerate(_pages(document, base, source=True), start=1):
        result.extend(
            leftmost_longest_occurrences(
                text, terms, page=page_number, english=english
            )
        )
    counters: dict[str, int] = defaultdict(int)
    for occurrence in result:
        term_id = occurrence["term_id"]
        counters[term_id] += 1
        occurrence["occurrence_id"] = f"{term_id}:{counters[term_id]}"
    return result


def _load_optional(value: Any, base: Path) -> Any:
    if isinstance(value, str):
        return _read_json(_resolve_path(value, base))
    return value


def _accepted_term_ids(arm_document: dict[str, Any]) -> set[str] | None:
    loader = arm_document.get("glossary_loader")
    if isinstance(loader, dict):
        values = loader.get("accepted_term_ids", loader.get("accepted_terms"))
        if isinstance(values, list):
            return {
                str(value.get("term_id", value.get("id")))
                if isinstance(value, dict)
                else str(value)
                for value in values
            }
        if loader.get("accepted_all") is True:
            return {"*"}
    values = arm_document.get("accepted_term_ids")
    if isinstance(values, list):
        return {str(value) for value in values}
    return None


def _prompt_occurrence_ids(tracking: Any) -> set[str] | None:
    if not isinstance(tracking, dict):
        return None
    values = tracking.get("prompt_occurrence_ids")
    if isinstance(values, list):
        return {str(value) for value in values}
    records = tracking.get("term_occurrences", tracking.get("prompt_terms"))
    if isinstance(records, list):
        result = {
            str(value.get("occurrence_id", value.get("id")))
            for value in records
            if isinstance(value, dict)
            and value.get("occurrence_id", value.get("id")) is not None
            and value.get("delivered_to_prompt", value.get("in_prompt", True)) is True
        }
        return result
    return None


def _mapped_outputs(arm_document: dict[str, Any], raw: bool) -> dict[str, str]:
    keys = (
        ("raw_occurrence_outputs", "raw_translations")
        if raw
        else ("final_occurrence_outputs", "final_translations")
    )
    value = next((arm_document.get(key) for key in keys if arm_document.get(key)), None)
    if isinstance(value, dict):
        return {str(key): str(output) for key, output in value.items()}
    return {}


def _raw_pages(arm_document: dict[str, Any]) -> list[str]:
    values = arm_document.get("raw_pages")
    if isinstance(values, list):
        return [str(value) for value in values]
    value = arm_document.get("raw_text", arm_document.get("raw_translation"))
    return [str(value)] if isinstance(value, str) else []


def _literal_occurrence_scores(
    occurrences: list[dict[str, Any]],
    terms_by_id: dict[str, dict[str, Any]],
    pages: list[str],
    mapped: dict[str, str],
    english: bool,
) -> dict[str, bool] | None:
    if not pages and not mapped:
        return None
    scores: dict[str, bool] = {}
    grouped: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
    for occurrence in occurrences:
        grouped[(occurrence["term_id"], int(occurrence.get("page", 1)))].append(
            occurrence
        )
    for (term_id, page), values in grouped.items():
        target = normalize_term_text(terms_by_id[term_id]["target"], english=english)
        unmapped: list[dict[str, Any]] = []
        for occurrence in values:
            occurrence_id = occurrence["occurrence_id"]
            if occurrence_id in mapped:
                output = normalize_term_text(mapped[occurrence_id], english=english)
                scores[occurrence_id] = bool(target and target in output)
            else:
                unmapped.append(occurrence)
        if not unmapped:
            continue
        text = normalize_term_text(
            pages[page - 1] if 0 < page <= len(pages) else "\n".join(pages),
            english=english,
        )
        available = text.count(target) if target else 0
        for index, occurrence in enumerate(unmapped):
            scores[occurrence["occurrence_id"]] = index < available
    return scores


def _observed_occurrences(arm_document: dict[str, Any], tracking: Any) -> list[dict[str, Any]]:
    values = arm_document.get("term_occurrences")
    if not isinstance(values, list) and isinstance(tracking, dict):
        values = tracking.get("observed_term_occurrences")
    return [value for value in values if isinstance(value, dict)] if isinstance(values, list) else []


def evaluate_terms(source_lock_path: Path, arm_manifest_path: Path) -> list[dict[str, Any]]:
    source_lock = _read_json(source_lock_path)
    arm_manifest = _read_json(arm_manifest_path)
    if arm_manifest.get("arm", "gpt4o_terms") != "gpt4o_terms":
        raise ValueError("arm manifest must declare arm=gpt4o_terms")
    arm_documents = {_document_id(item): item for item in _documents(arm_manifest)}
    results: list[dict[str, Any]] = []
    for source_document in _documents(source_lock):
        document_id = _document_id(source_document)
        direction = source_document.get("direction")
        if (
            direction is None
            and source_document.get("source_lang")
            and source_document.get("target_lang")
        ):
            direction = f"{source_document['source_lang']}->{source_document['target_lang']}"
        document_start = len(results)
        terms = _terms(source_document, source_lock)
        if not terms:
            for metric in (
                "glossary.loader_delivery",
                "glossary.prompt_delivery",
                "glossary.raw_strict_compliance",
                "glossary.final_pdf_strict_compliance",
                "ltcr.cross_page",
                "ltcr.document",
            ):
                results.append(
                    atomic_result(
                        metric,
                        document_id,
                        "document",
                        "N_A_NO_CASE",
                        reason="source lock declares no human glossary term",
                    )
                )
            for result in results[document_start:]:
                if direction is not None:
                    result["evidence"].setdefault("direction", str(direction))
            continue
        arm_document = arm_documents.get(document_id, {})
        tracking = _load_optional(
            arm_document.get("tracking"), arm_manifest_path.parent
        )
        accepted = _accepted_term_ids(arm_document)
        occurrences = _source_occurrences(
            source_document, terms, source_lock_path.parent
        )
        terms_by_id = {term["term_id"]: term for term in terms}
        target_english = str(source_document.get("target_lang", "")).lower().startswith(
            "en"
        )

        for term in terms:
            term_id = term["term_id"]
            if accepted is None:
                results.append(
                    atomic_result(
                        "glossary.loader_delivery",
                        document_id,
                        term_id,
                        "NOT_EVALUABLE",
                        reason="arm manifest has no loader acceptance evidence",
                    )
                )
            else:
                score = int("*" in accepted or term_id in accepted)
                results.append(
                    atomic_result(
                        "glossary.loader_delivery",
                        document_id,
                        term_id,
                        "SCORED",
                        score,
                        evidence={"numerator": score, "denominator": 1},
                    )
                )

        prompt_ids = _prompt_occurrence_ids(tracking)
        raw_scores = _literal_occurrence_scores(
            occurrences,
            terms_by_id,
            _raw_pages(arm_document),
            _mapped_outputs(arm_document, raw=True),
            target_english,
        )
        final_scores = _literal_occurrence_scores(
            occurrences,
            terms_by_id,
            _pages(arm_document, arm_manifest_path.parent, source=False),
            _mapped_outputs(arm_document, raw=False),
            target_english,
        )
        for occurrence in occurrences:
            occurrence_id = occurrence["occurrence_id"]
            item_id = f"term:{occurrence['term_id']}:occurrence:{occurrence_id}"
            if tracking is None:
                results.append(
                    atomic_result(
                        "glossary.prompt_delivery",
                        document_id,
                        item_id,
                        "N_A_UNSUPPORTED",
                        reason="upstream tracking sidecar is absent",
                    )
                )
            elif prompt_ids is None:
                results.append(
                    atomic_result(
                        "glossary.prompt_delivery",
                        document_id,
                        item_id,
                        "NOT_EVALUABLE",
                        reason="tracking cannot map prompt delivery to source occurrence",
                    )
                )
            else:
                score = int(occurrence_id in prompt_ids)
                results.append(
                    atomic_result(
                        "glossary.prompt_delivery",
                        document_id,
                        item_id,
                        "SCORED",
                        score,
                        evidence={"numerator": score, "denominator": 1},
                    )
                )
            for metric, scores, reason in (
                (
                    "glossary.raw_strict_compliance",
                    raw_scores,
                    "raw occurrence output is absent",
                ),
                (
                    "glossary.final_pdf_strict_compliance",
                    final_scores,
                    "final PDF occurrence output is absent",
                ),
            ):
                if scores is None:
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            item_id,
                            "NOT_EVALUABLE",
                            reason=reason,
                        )
                    )
                else:
                    score = int(scores.get(occurrence_id, False))
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            item_id,
                            "SCORED",
                            score,
                            evidence={
                                "term_id": occurrence["term_id"],
                                "source_page": occurrence.get("page"),
                                "numerator": score,
                                "denominator": 1,
                            },
                        )
                    )

        observed = _observed_occurrences(arm_document, tracking)
        observed_by_term: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for value in observed:
            term_id = value.get("term_id")
            if term_id is not None:
                observed_by_term[str(term_id)].append(value)
        for term in terms:
            term_id = term["term_id"]
            values = observed_by_term.get(term_id, [])
            for metric, cross_page in (
                ("ltcr.cross_page", True),
                ("ltcr.document", False),
            ):
                numerator, denominator = ltcr_pair_counts(
                    values, cross_page=cross_page, english=target_english
                )
                if denominator == 0:
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            term_id,
                            "N_A_NO_CASE" if values else "NOT_EVALUABLE",
                            reason=(
                                "no eligible reliable occurrence pair"
                                if values
                                else "no reliable occurrence translation mapping"
                            ),
                            evidence={"reliable_occurrences": len(values)},
                        )
                    )
                else:
                    results.append(
                        atomic_result(
                            metric,
                            document_id,
                            term_id,
                            "SCORED",
                            numerator / denominator,
                            evidence={
                                "numerator": numerator,
                                "denominator": denominator,
                            },
                        )
                    )
        for result in results[document_start:]:
            if direction is not None:
                result["evidence"].setdefault("direction", str(direction))
    return results


__all__ = [
    "evaluate_terms",
    "leftmost_longest_occurrences",
    "ltcr_pair_counts",
    "normalize_term_text",
]

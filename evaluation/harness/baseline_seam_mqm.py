"""Map historical baseline translations onto a manifest-frozen seam universe."""

from __future__ import annotations

import csv
import hashlib
import os
import re
import unicodedata
from collections import Counter
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any

from evaluation.profiles.single_publication import supports_baseline_comparison

from . import read_json
from . import read_jsonl
from . import write_json
from . import write_jsonl
from .manifest import canonical_sha256
from .manifest import repo_root
from .manifest import run_label
from .manifest import sha256_file
from .mqm import _run_packet_set
from .mqm import validate_score_v2
from .mqm_input import build_judge_input

EXPECTED_DOCUMENTS = {
    "Courier-en": {"chains": 13, "members": 27},
    "FD-en-v2": {"chains": 3, "members": 6},
}
EXPECTED_CHAINS = 16
EXPECTED_MEMBERS = 33
COMPARABLE_STATUSES = {
    "COMPARABLE_EXACT_SHA256",
    "COMPARABLE_UNIQUE_PAGE_MAPPING",
}
PAIRED_METRICS = (
    ("adequacy", True),
    ("fluency", True),
    ("coherence", True),
    ("penalty", False),
    ("omission", False),
    ("duplication", False),
    ("boundary_break", False),
)
_STYLE_TAG = re.compile(r"</?style\b[^>]*>", re.IGNORECASE)
_STYLE_DROP_CAP = re.compile(
    r"<style\b[^>]*>(?P<initial>\w)\s*</style>\s*(?=\w)", re.IGNORECASE
)
_LINE_BREAK_HYPHEN = re.compile(r"(?<=\w)-[ \t]*\r?\n[ \t]*(?=\w)")
_WHITESPACE = re.compile(r"\s+")
_SOURCE_REF = re.compile(r"^p(?P<page>\d+)#(?P<index>\d+)$")


def _runtime_run_id(run_dir: Path) -> str:
    manifest_path = run_dir / "input_manifest.json"
    if manifest_path.is_file():
        return str(read_json(manifest_path).get("run_id") or run_dir.name)
    return run_dir.name


def normalize_source(value: Any) -> str:
    """Apply only the frozen matching normalization from the execution plan."""
    text = unicodedata.normalize("NFKC", str(value or ""))
    text = text.replace("\u00ad", "")
    text = _LINE_BREAK_HYPHEN.sub("", text)
    text = _STYLE_DROP_CAP.sub(r"\g<initial>", text)
    text = _STYLE_TAG.sub("", text)
    return _WHITESPACE.sub(" ", text).strip()


def _relation(left: str, right: str) -> str | None:
    if not left or not right:
        return None
    if left == right:
        return "exact"
    if left in right or right in left:
        return "bidirectional_containment"
    return None


def _resolve(path: str | Path, root: Path) -> Path:
    value = Path(path)
    return value.resolve() if value.is_absolute() else (root / value).resolve()


def _flatten_tracking(payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Flatten tracking groups and retain stable, auditable record pointers."""
    raw_records: list[dict[str, Any]] = []
    page_records: list[dict[str, Any]] = []
    for page_number, group_payload in enumerate(payload.get("page", []), 1):
        for index, paragraph in enumerate(group_payload.get("paragraph", []), 1):
            record = {
                "group": "page",
                "page": page_number,
                "physical_page": page_number,
                "index": index,
                "source_ref": f"p{page_number}#{index}",
                "source_text": str(paragraph.get("input", "")),
                "output": str(paragraph.get("output", "")),
                "normalized_source": normalize_source(paragraph.get("input", "")),
                "multi_paragraph_id": paragraph.get("multi_paragraph_id"),
                "multi_paragraph_index": paragraph.get("multi_paragraph_index"),
            }
            page_records.append(record)
            raw_records.append(record)

    for group in ("cross_page", "cross_column"):
        for group_page, group_payload in enumerate(payload.get(group, []), 1):
            for index, paragraph in enumerate(group_payload.get("paragraph", []), 1):
                normalized = normalize_source(paragraph.get("input", ""))
                exact_pages = {
                    int(value["physical_page"])
                    for value in page_records
                    if value["normalized_source"] == normalized and normalized
                }
                related_pages = {
                    int(value["physical_page"])
                    for value in page_records
                    if _relation(value["normalized_source"], normalized)
                }
                inferred_pages = exact_pages or related_pages
                raw_records.append(
                    {
                        "group": group,
                        "page": group_page,
                        "physical_page": next(iter(inferred_pages))
                        if len(inferred_pages) == 1
                        else None,
                        "index": index,
                        "source_ref": None,
                        "source_text": str(paragraph.get("input", "")),
                        "output": str(paragraph.get("output", "")),
                        "normalized_source": normalized,
                        "multi_paragraph_id": paragraph.get("multi_paragraph_id"),
                        "multi_paragraph_index": paragraph.get("multi_paragraph_index"),
                    }
                )

    records: list[dict[str, Any]] = []
    seen: set[tuple[Any, ...]] = set()
    for record in raw_records:
        if record["physical_page"] is None:
            identity = (
                record["group"],
                record["page"],
                record["index"],
                record["normalized_source"],
                normalize_source(record["output"]),
            )
        else:
            identity = (
                record["physical_page"],
                record["normalized_source"],
                normalize_source(record["output"]),
            )
        if identity in seen:
            continue
        seen.add(identity)
        records.append(record)
    return records


def _record_pointer(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "group": record["group"],
        "page": record["page"],
        "index": record["index"],
        "physical_page": record["physical_page"],
        "source_ref": record["source_ref"],
        "source_text": record["source_text"],
    }


def _match_member(
    records: list[dict[str, Any]],
    *,
    baseline_page: int,
    baseline_source_ref: str,
    source_text: str,
    override: dict[str, Any] | None = None,
) -> tuple[dict[str, Any] | None, str | None, str | None]:
    normalized = normalize_source(source_text)
    page_records = [
        value for value in records if value.get("physical_page") == baseline_page
    ]

    if override is not None:
        allowed = {"group", "page", "index"}
        if set(override) != allowed:
            return None, None, "override must contain only group, page, and index"
        selected = [
            value
            for value in records
            if value["group"] == override["group"]
            and value["page"] == override["page"]
            and value["index"] == override["index"]
        ]
        if len(selected) != 1:
            return None, None, f"override pointer resolved {len(selected)} records"
        record = selected[0]
        if record.get("physical_page") != baseline_page:
            return None, None, "override record is not on the mapped baseline page"
        if _relation(normalized, record["normalized_source"]) is None:
            return (
                None,
                None,
                "override source is neither equal nor bidirectionally contained",
            )
        if not str(record.get("output", "")).strip():
            return None, None, "override record has empty output"
        return record, "override", None

    source_ref_matches = [
        value
        for value in page_records
        if value.get("source_ref") == baseline_source_ref
        and _relation(normalized, value["normalized_source"])
    ]
    if len(source_ref_matches) == 1:
        record = source_ref_matches[0]
        if not str(record.get("output", "")).strip():
            return None, None, "source_ref match has empty output"
        relation = _relation(normalized, record["normalized_source"])
        return record, f"source_ref_{relation}", None
    if len(source_ref_matches) > 1:
        return (
            None,
            None,
            f"source_ref match is ambiguous ({len(source_ref_matches)} records)",
        )

    exact = [
        value
        for value in page_records
        if value["normalized_source"] == normalized and normalized
    ]
    if len(exact) == 1:
        if not str(exact[0].get("output", "")).strip():
            return None, None, "unique exact source match has empty output"
        return exact[0], "source_text_exact", None
    if len(exact) > 1:
        return None, None, f"exact source match is ambiguous ({len(exact)} records)"

    # Cross-page/cross-column tracking records do not carry a physical page.
    # When page-local tracking cannot represent the seam fragment, the arm
    # source_ref plus the verified comparability page map supplies the page
    # identity; source matching must still be globally unique.
    global_exact = [
        value
        for value in records
        if value["normalized_source"] == normalized and normalized
    ]
    if len(global_exact) == 1:
        if not str(global_exact[0].get("output", "")).strip():
            return None, None, "unique global exact source match has empty output"
        return global_exact[0], "source_text_exact_unique_tracking", None
    if len(global_exact) > 1:
        return (
            None,
            None,
            f"global exact source match is ambiguous ({len(global_exact)} records)",
        )
    contained = [
        value
        for value in page_records
        if _relation(normalized, value["normalized_source"])
        == "bidirectional_containment"
    ]
    if len(contained) == 1:
        if not str(contained[0].get("output", "")).strip():
            return None, None, "unique containment match has empty output"
        return contained[0], "source_text_bidirectional_containment", None
    if len(contained) > 1:
        return None, None, f"containment match is ambiguous ({len(contained)} records)"
    global_contained = [
        value
        for value in records
        if _relation(normalized, value["normalized_source"])
        == "bidirectional_containment"
    ]
    if len(global_contained) == 1:
        if not str(global_contained[0].get("output", "")).strip():
            return None, None, "unique global containment match has empty output"
        return (
            global_contained[0],
            "source_text_bidirectional_containment_unique_tracking",
            None,
        )
    if len(global_contained) > 1:
        return (
            None,
            None,
            f"global containment match is ambiguous ({len(global_contained)} records)",
        )
    return None, None, "no source match on mapped baseline page"


def _packet_index(packet_dir: Path) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    packets: dict[str, dict[str, Any]] = {}
    hashes: dict[str, str] = {}
    for path in sorted(packet_dir.glob("*.json")):
        packet = read_json(path)
        packet_id = str(packet.get("packet_id"))
        if path.stem != packet_id:
            raise ValueError(f"packet filename/id mismatch: {path}")
        if packet_id in packets:
            raise ValueError(f"duplicate packet id: {packet_id}")
        packets[packet_id] = packet
        hashes[packet_id] = sha256_file(path)
    return packets, hashes


def _match_chain_packet(
    chain: dict[str, Any], packets: dict[str, dict[str, Any]]
) -> tuple[str, dict[str, Any]]:
    boundary_kind = str((chain.get("boundary_kinds") or ["seam"])[0])
    source_members = [
        {"role": value["role"], "text": value.get("text")}
        for value in chain.get("source_members", [])
    ]
    matches = [
        (packet_id, packet)
        for packet_id, packet in packets.items()
        if packet.get("boundary_kind") == boundary_kind
        and packet.get("source_members") == source_members
    ]
    if len(matches) != 1:
        raise ValueError(
            f"chain {chain.get('chain_id')} matched {len(matches)} arm packets by source/order/boundary"
        )
    return matches[0]


def _load_overrides(path: Path) -> dict[str, dict[str, Any]]:
    if not path.is_file():
        return {}
    payload = read_json(path)
    if payload.get("schema_version") != 1 or not isinstance(
        payload.get("overrides"), dict
    ):
        raise ValueError(f"invalid baseline seam override file: {path}")
    return {str(key): value for key, value in payload["overrides"].items()}


def _write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def _make_baseline_packet(
    arm_packet: dict[str, Any], targets: dict[str, str], run_id: str = "project_T3"
) -> dict[str, Any]:
    core = {
        key: deepcopy(arm_packet[key])
        for key in (
            "family",
            "boundary_kind",
            "source_language",
            "target_language",
            "source_members",
            "target_members",
        )
    }
    for member in core["target_members"]:
        role = str(member["role"])
        if role not in targets:
            raise ValueError(f"missing baseline target for role {role}")
        member["text"] = targets[role]
    digest_payload = {"schema_version": 1, **core}
    readable = run_label({"run_id": run_id})
    packet_id = f"BASE-{readable}-MQM-{canonical_sha256(digest_payload)[:20]}"
    return {"schema_version": 1, "packet_id": packet_id, **core}


def chain_fingerprint(
    document_id: str,
    boundary_kind: str,
    ordered_source_refs: list[str],
    full_source: str,
) -> str:
    """Fingerprint the frozen source seam universe, independent of either target."""
    raw = (
        document_id
        + boundary_kind
        + "".join(ordered_source_refs)
        + normalize_source(full_source)
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _joined_target_hash(packet: dict[str, Any]) -> str:
    joined = build_judge_input(packet)["translation_text"]
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def _provenance_identity(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        key: payload.get(key)
        for key in (
            "model",
            "parameters",
            "prompt_version",
            "prompt_sha256",
            "response_schema_sha256",
        )
    }


def _valid_scored_result(result: dict[str, Any]) -> bool:
    if result.get("terminal_status") != "SCORED":
        return False
    try:
        validate_score_v2(
            {
                key: result[key]
                for key in (
                    "adequacy",
                    "fluency",
                    "coherence",
                    "omission",
                    "duplication",
                    "boundary_break",
                    "errors",
                )
            }
        )
    except (KeyError, TypeError, ValueError):
        return False
    return True


def select_reuse_candidate(
    candidates: list[dict[str, Any]], joined_target_hash: str
) -> dict[str, Any] | None:
    reusable = [
        value
        for value in candidates
        if value.get("joined_target_hash") == joined_target_hash
        and value.get("provenance_match") is True
        and value.get("schema_valid") is True
    ]
    return reusable[-1] if reusable else None


def _chain_index(path: Path) -> dict[tuple[str, str], list[str]]:
    payload = read_json(path)
    return {
        (str(document["document_id"]), str(chain["chain_id"])): [
            str(value) for value in chain.get("source_refs", [])
        ]
        for document in payload.get("documents", [])
        for chain in document.get("items", [])
        if chain.get("outcome") == "joint_success"
    }


def _reuse_candidates(
    reuse_root: Path,
    current_output: Path,
    current_provenance: dict[str, Any],
) -> tuple[dict[str, list[dict[str, Any]]], set[tuple[str, str, str]]]:
    """Index reusable historical results without reading or copying raw responses."""
    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    historical_chains: set[tuple[str, str, str]] = set()
    if not reuse_root.is_dir():
        return candidates, historical_chains
    for output_dir in sorted(reuse_root.glob("*/baseline_same_seams")):
        if output_dir.resolve() == current_output.resolve():
            continue
        run_dir = output_dir.parent
        required = (
            output_dir / "summary.json",
            output_dir / "item_results.jsonl",
            output_dir / "provenance.json",
            run_dir / "project_trace/chain_metrics.json",
        )
        if not all(value.is_file() for value in required):
            continue
        try:
            summary = read_json(required[0])
            results = {
                str(value.get("packet_id")): value for value in read_jsonl(required[1])
            }
            provenance = read_json(required[2])
            refs_by_chain = _chain_index(required[3])
            packets, _ = _packet_index(output_dir / "packets")
        except (OSError, TypeError, ValueError):
            continue
        provenance_match = _provenance_identity(provenance) == _provenance_identity(
            current_provenance
        )
        for binding in summary.get("chain_bindings", []):
            document_id = str(binding.get("document_id"))
            chain_id = str(binding.get("chain_id"))
            boundary_kind = str(binding.get("boundary_kind"))
            packet_id = str(binding.get("baseline_packet_id"))
            packet = packets.get(packet_id)
            result = results.get(packet_id)
            refs = refs_by_chain.get((document_id, chain_id))
            if packet is None or result is None or refs is None:
                continue
            judge = build_judge_input(packet)
            fingerprint = chain_fingerprint(
                document_id, boundary_kind, refs, judge["source_text"]
            )
            historical_chains.add((document_id, chain_id, fingerprint))
            candidates[fingerprint].append(
                {
                    "run": run_dir.name,
                    "path": output_dir.relative_to(reuse_root).as_posix(),
                    "packet_id": packet_id,
                    "joined_target_hash": _joined_target_hash(packet),
                    "provenance_match": provenance_match,
                    "schema_valid": _valid_scored_result(result),
                    "result": result,
                    "result_sha256": canonical_sha256(result),
                }
            )
    for values in candidates.values():
        values.sort(key=lambda value: (str(value["run"]), str(value["packet_id"])))
    return candidates, historical_chains


def _reconcile_pending_ledger(
    root: Path,
    run_dir: Path,
    pending_packets: list[dict[str, Any]],
    provenance: dict[str, Any],
) -> int:
    """Preserve exact scored calls when a corrected prepare changes packet membership."""
    ledger_path = (
        root
        / ".runtime/evaluation"
        / _runtime_run_id(run_dir)
        / "baseline_same_seams_mqm_run.json"
    )
    if not ledger_path.is_file():
        return 0
    ledger = read_json(ledger_path)
    packet_dir = run_dir / "baseline_same_seams/pending_packets"
    packet_hashes = {
        str(packet["packet_id"]): sha256_file(
            packet_dir / f"{packet['packet_id']}.json"
        )
        for packet in pending_packets
    }
    old_items = {str(value["packet_id"]): value for value in ledger.get("items", [])}
    old_hashes = {
        packet_id: str(value.get("packet_sha256"))
        for packet_id, value in old_items.items()
    }
    if old_hashes == packet_hashes:
        return sum(
            value.get("terminal_status") == "SCORED" for value in old_items.values()
        )
    for field in (
        "model",
        "parameters",
        "prompt_path",
        "prompt_sha256",
        "response_schema_path",
        "response_schema_sha256",
        "model_selection",
    ):
        if ledger.get(field) != provenance.get(field):
            raise ValueError(
                f"cannot reconcile baseline resume ledger after packet correction: {field} changed"
            )
    reconciled: list[dict[str, Any]] = []
    preserved = 0
    for packet_id, packet_sha256 in sorted(packet_hashes.items()):
        old = old_items.get(packet_id)
        if old is not None and old.get("packet_sha256") == packet_sha256:
            reconciled.append(old)
            preserved += old.get("terminal_status") == "SCORED"
            continue
        reconciled.append(
            {
                "packet_id": packet_id,
                "packet_sha256": packet_sha256,
                "started": False,
                "request_id": None,
                "response_path": None,
                "usage": None,
                "terminal_status": None,
            }
        )
    ledger["items"] = reconciled
    ledger["response_lock"] = {
        "locked": False,
        "reopened_from": "CORRECTED_PACKET_SET",
        "preserved_scored": preserved,
        "new_or_changed_packets": len(reconciled) - preserved,
    }
    write_json(ledger_path, ledger)
    return preserved


def _runtime_expectations(
    manifest: dict[str, Any], chain_payload: dict[str, Any]
) -> tuple[dict[str, dict[str, int]], list[tuple[str, dict[str, Any]]]]:
    """Derive the document/chain/member universe only from the current run."""
    document_ids = {str(value["sample_id"]) for value in manifest["documents"]}
    chain_documents = {
        str(value["document_id"]): value for value in chain_payload.get("documents", [])
    }
    if set(chain_documents) != document_ids:
        raise ValueError(
            f"chain documents={sorted(chain_documents)}, expected={sorted(document_ids)}"
        )
    expectations: dict[str, dict[str, int]] = {}
    chains: list[tuple[str, dict[str, Any]]] = []
    for document_id in sorted(document_ids):
        payload = chain_documents[document_id]
        items = [
            value
            for value in payload.get("items", [])
            if value.get("outcome") == "joint_success"
        ]
        member_count = sum(len(value.get("source_members", [])) for value in items)
        expected = next(
            value.get("trace_expectations", {}).get("chain", {})
            for value in manifest["documents"]
            if value["sample_id"] == document_id
        )
        if expected and (
            len(items) != int(expected.get("chains", -1))
            or member_count != int(expected.get("members", -1))
        ):
            raise ValueError(
                f"{document_id} chains/members={len(items)}/{member_count}, "
                f"expected={expected.get('chains')}/{expected.get('members')}"
            )
        expectations[document_id] = {
            "chains": len(items),
            "members": member_count,
        }
        chains.extend((document_id, value) for value in items)
    return expectations, chains


def prepare(
    run_dir: Path,
    baseline_manifest_path: Path,
    *,
    overrides_path: Path | None = None,
    require_api_key: bool = False,
    reuse_root: Path | None = None,
) -> dict[str, Any]:
    run_dir = run_dir.resolve()
    root = repo_root(run_dir)
    baseline_manifest_path = _resolve(baseline_manifest_path, root)
    if require_api_key and not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY is not set")
    if not baseline_manifest_path.is_file():
        raise ValueError(f"missing baseline manifest: {baseline_manifest_path}")
    manifest = read_json(run_dir / "input_manifest.json")
    document_ids = {str(value["sample_id"]) for value in manifest["documents"]}
    if not document_ids:
        raise ValueError("current run manifest has no documents")
    arm_key = run_label(manifest).lower()
    run_id = str(manifest["run_id"])
    baseline_manifest = read_json(baseline_manifest_path)
    samples = {
        str(value.get("sample_id")): value
        for value in baseline_manifest.get("samples", [])
        if value.get("sample_id") in document_ids
    }
    if set(samples) != document_ids:
        raise ValueError(
            f"baseline manifest documents={sorted(samples)}, expected={sorted(document_ids)}"
        )

    tracking_records: dict[str, list[dict[str, Any]]] = {}
    baseline_identities: dict[str, dict[str, Any]] = {}
    for document_id, sample in samples.items():
        if sample.get("terminal_status") != "SUCCESS":
            raise ValueError(
                f"baseline manifest {document_id} terminal_status={sample.get('terminal_status')}"
            )
        sidecars = sample.get("tracking_sidecars") or []
        if len(sidecars) != 1:
            raise ValueError(
                f"baseline manifest {document_id} tracking_sidecars={len(sidecars)}, expected=1"
            )
        sidecar_path = _resolve(str(sidecars[0]), root)
        try:
            tracking_payload = read_json(sidecar_path)
        except (OSError, ValueError) as error:
            raise ValueError(
                f"unreadable tracking sidecar {sidecar_path}: {error}"
            ) from error
        output_pdf = _resolve(str(sample.get("output_pdf", "")), root)
        if not output_pdf.is_file():
            raise ValueError(f"missing baseline PDF: {output_pdf}")
        actual_pdf_sha = sha256_file(output_pdf)
        expected_pdf_sha = str(sample.get("output_pdf_sha256", ""))
        if actual_pdf_sha != expected_pdf_sha:
            raise ValueError(
                f"baseline PDF SHA mismatch: {output_pdf}; actual={actual_pdf_sha}; expected={expected_pdf_sha}"
            )
        tracking_records[document_id] = _flatten_tracking(tracking_payload)
        baseline_identities[document_id] = {
            "output_pdf": output_pdf.relative_to(root).as_posix(),
            "output_pdf_sha256": actual_pdf_sha,
            "tracking_sidecar": sidecar_path.relative_to(root).as_posix(),
            "tracking_sidecar_sha256": sha256_file(sidecar_path),
        }

    comparability_path = run_dir / "source_comparability.json"
    comparability_payload = read_json(comparability_path)
    comparability = {
        str(value["sample_id"]): value
        for value in comparability_payload.get("documents", [])
    }
    if set(comparability) != document_ids:
        raise ValueError(
            f"source comparability documents={sorted(comparability)}, expected={sorted(document_ids)}"
        )
    page_maps: dict[str, dict[int, int]] = {}
    for document_id, value in comparability.items():
        status = str(value.get("status"))
        if status not in COMPARABLE_STATUSES:
            raise ValueError(
                f"{comparability_path}: {document_id} status={status}, expected a comparable status"
            )
        page_map = {
            int(row.get("arm_page", row.get("t3_page"))): int(row["upstream_page"])
            for row in value.get("page_mapping", [])
        }
        if not page_map:
            page_count = int(samples[document_id].get("page_count", 0))
            page_map = {page: page for page in range(1, page_count + 1)}
        page_maps[document_id] = page_map

    chain_path = run_dir / "project_trace/chain_metrics.json"
    chain_payload = read_json(chain_path)
    expectations, chains = _runtime_expectations(manifest, chain_payload)
    expected_chains = len(chains)
    expected_members = sum(value["members"] for value in expectations.values())

    arm_packet_dir = run_dir / "automated_judge/packets"
    arm_packets, arm_packet_hashes = _packet_index(arm_packet_dir)
    if len(arm_packets) != expected_chains:
        raise ValueError(f"arm packets={len(arm_packets)}, expected={expected_chains}")
    arm_result_path = run_dir / "automated_judge/item_results.jsonl"
    arm_results = read_jsonl(arm_result_path)
    if len(arm_results) != expected_chains:
        raise ValueError(
            f"arm MQM results={len(arm_results)}, expected={expected_chains}"
        )
    result_ids = {str(value["packet_id"]) for value in arm_results}
    t5_preflight_only = supports_baseline_comparison(manifest)
    if result_ids != set(arm_packets) or (
        not t5_preflight_only
        and any(value.get("terminal_status") != "SCORED" for value in arm_results)
    ):
        raise ValueError(
            f"arm MQM result universe must exactly match {expected_chains} packets and be SCORED"
        )

    override_file = overrides_path or (
        root / f"evaluation/config/{run_id}_baseline_seam_overrides.json"
    )
    overrides = _load_overrides(_resolve(override_file, root))
    output_dir = run_dir / "baseline_same_seams"
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "raw").mkdir(parents=True, exist_ok=True)
    (output_dir / "raw/.gitignore").write_text("*\n!.gitignore\n", encoding="utf-8")

    mappings: list[dict[str, Any]] = []
    chain_bindings: list[dict[str, Any]] = []
    used_arm_packets: set[str] = set()
    for document_id, chain in chains:
        chain_id = str(chain["chain_id"])
        arm_packet_id, arm_packet = _match_chain_packet(chain, arm_packets)
        if arm_packet_id in used_arm_packets:
            raise ValueError(f"arm packet matched more than one chain: {arm_packet_id}")
        used_arm_packets.add(arm_packet_id)
        boundary_kind = str(arm_packet["boundary_kind"])
        roles: list[str] = []
        for member in chain.get("source_members", []):
            role = str(member["role"])
            roles.append(role)
            source_ref = str(member.get("source_ref", ""))
            match = _SOURCE_REF.fullmatch(source_ref)
            if match is None:
                raise ValueError(f"invalid arm source_ref {source_ref!r} in {chain_id}")
            arm_page = int(match.group("page"))
            source_index = int(match.group("index"))
            if arm_page not in page_maps[document_id]:
                raise ValueError(
                    f"{comparability_path}: {document_id} has no mapping for arm page {arm_page}"
                )
            baseline_page = page_maps[document_id][arm_page]
            baseline_source_ref = f"p{baseline_page}#{source_index}"
            override_key = f"{chain_id}:{role}"
            record, method, reason = _match_member(
                tracking_records[document_id],
                baseline_page=baseline_page,
                baseline_source_ref=baseline_source_ref,
                source_text=str(member.get("text", "")),
                override=overrides.get(override_key),
            )
            mappings.append(
                {
                    "schema_version": 1,
                    "chain_id": chain_id,
                    f"{arm_key}_packet_id": arm_packet_id,
                    "baseline_packet_id": None,
                    "document_id": document_id,
                    "boundary_kind": boundary_kind,
                    "role": role,
                    f"{arm_key}_source_ref": source_ref,
                    f"{arm_key}_source_text": str(member.get("text", "")),
                    f"{arm_key}_page": arm_page,
                    "baseline_page": baseline_page,
                    "baseline_record": _record_pointer(record) if record else None,
                    "match_method": method,
                    "baseline_target": str(record["output"]) if record else None,
                    "status": "MAPPED" if record else "FAILED",
                    "reason": reason,
                }
            )
        chain_bindings.append(
            {
                "chain_id": chain_id,
                "document_id": document_id,
                "boundary_kind": boundary_kind,
                "member_count": len(roles),
                "roles": roles,
                "ordered_source_refs": [
                    str(value.get("source_ref", ""))
                    for value in chain.get("source_members", [])
                ],
                f"{arm_key}_packet_id": arm_packet_id,
                f"{arm_key}_packet_sha256": arm_packet_hashes[arm_packet_id],
            }
        )

    write_jsonl(output_dir / "mapping.jsonl", mappings)
    failures = [value for value in mappings if value["status"] != "MAPPED"]
    preflight_summary = {
        "schema_version": 1,
        "status": "PREPARE_FAILED" if failures else "PREPARED",
        "universe": {
            "chains": len(chain_bindings),
            "members": len(mappings),
            "documents": {
                document_id: expectations[document_id]
                for document_id in sorted(expectations)
            },
        },
        "arm_key": arm_key,
        "run_id": run_id,
        "mapping": {
            "mapped_members": len(mappings) - len(failures),
            "failed_members": len(failures),
            "failure_items": [
                {
                    "chain_id": value["chain_id"],
                    "role": value["role"],
                    "reason": value["reason"],
                }
                for value in failures
            ],
        },
        "baseline_manifest": baseline_manifest_path.relative_to(root).as_posix(),
        "baseline_identities": baseline_identities,
        "source_comparability_sha256": sha256_file(comparability_path),
        "chain_metrics_sha256": sha256_file(chain_path),
        "arm_item_results_sha256": sha256_file(arm_result_path),
        "chain_bindings": chain_bindings,
    }
    write_json(output_dir / "summary.json", preflight_summary)
    if failures and not supports_baseline_comparison(manifest):
        details = "; ".join(
            f"{value['chain_id']}:{value['role']}={value['reason']}"
            for value in failures
        )
        raise ValueError(
            f"baseline seam mapping incomplete: {len(mappings) - len(failures)}/{len(mappings)}; {details}"
        )
    if len(mappings) != expected_members:
        raise ValueError(f"mapped members={len(mappings)}, expected={expected_members}")

    by_chain: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in mappings:
        by_chain[(str(row["document_id"]), str(row["chain_id"]))].append(row)
    baseline_packets: list[dict[str, Any]] = []
    for binding in chain_bindings:
        chain_id = str(binding["chain_id"])
        chain_mapping = by_chain[(str(binding["document_id"]), chain_id)]
        if any(value["status"] != "MAPPED" for value in chain_mapping):
            binding["mapping_status"] = "UNMAPPED"
            binding["baseline_packet_id"] = None
            continue
        targets = {
            str(value["role"]): str(value["baseline_target"]) for value in chain_mapping
        }
        packet = _make_baseline_packet(
            arm_packets[binding[f"{arm_key}_packet_id"]], targets, run_id
        )
        binding["mapping_status"] = "MAPPED"
        binding["baseline_packet_id"] = packet["packet_id"]
        for row in chain_mapping:
            row["baseline_packet_id"] = packet["packet_id"]
        baseline_packets.append(packet)

    packet_dir = output_dir / "packets"
    pending_dir = output_dir / "pending_packets"
    packet_dir.mkdir(parents=True, exist_ok=True)
    pending_dir.mkdir(parents=True, exist_ok=True)
    expected_names = {f"{value['packet_id']}.json" for value in baseline_packets}
    stale_names = {path.name for path in packet_dir.glob("*.json")} - expected_names
    for name in stale_names:
        (packet_dir / name).unlink()
    for packet in baseline_packets:
        packet_path = packet_dir / f"{packet['packet_id']}.json"
        write_json(packet_path, packet)

    current_provenance_path = run_dir / "automated_judge/provenance.json"
    current_provenance = read_json(current_provenance_path)
    reuse_root = _resolve(reuse_root or (root / "evaluation/runs"), root)
    reuse_by_fingerprint, historical_chains = _reuse_candidates(
        reuse_root, output_dir, current_provenance
    )
    packets_by_id = {str(value["packet_id"]): value for value in baseline_packets}
    reused_results: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []
    pending_packets: list[dict[str, Any]] = []
    current_history_keys: set[tuple[str, str, str]] = set()
    for binding in chain_bindings:
        arm_packet = arm_packets[str(binding[f"{arm_key}_packet_id"])]
        arm_judge = build_judge_input(arm_packet)
        fingerprint = chain_fingerprint(
            str(binding["document_id"]),
            str(binding["boundary_kind"]),
            [str(value) for value in binding["ordered_source_refs"]],
            arm_judge["source_text"],
        )
        binding["chain_fingerprint"] = fingerprint
        current_history_keys.add(
            (str(binding["document_id"]), str(binding["chain_id"]), fingerprint)
        )
        inventory_row: dict[str, Any] = {
            "document_id": binding["document_id"],
            "chain_id": binding["chain_id"],
            "boundary_kind": binding["boundary_kind"],
            "chain_fingerprint": fingerprint,
            "mapping_status": binding["mapping_status"],
            "change_status": "NEW",
            "reason": "no reusable historical chain fingerprint",
            "baseline_joined_target_hash": None,
            "reused_from": None,
            "historical_item_id": None,
            "historical_result_sha256": None,
        }
        if binding["mapping_status"] == "UNMAPPED":
            inventory_row["reason"] = "one or more baseline members are unmapped"
            binding["change_status"] = inventory_row["change_status"]
            inventory.append(inventory_row)
            continue
        baseline_id = str(binding["baseline_packet_id"])
        packet = packets_by_id[baseline_id]
        packet_path = packet_dir / f"{baseline_id}.json"
        binding["baseline_packet_sha256"] = sha256_file(packet_path)
        target_hash = _joined_target_hash(packet)
        binding["baseline_joined_target_hash"] = target_hash
        inventory_row["baseline_joined_target_hash"] = target_hash
        candidates = reuse_by_fingerprint.get(fingerprint, [])
        selected = select_reuse_candidate(candidates, target_hash)
        if selected is not None:
            historical = selected["result"]
            reused = {
                **historical,
                "packet_id": baseline_id,
                "packet_sha256": binding["baseline_packet_sha256"],
                "request_id": None,
                "response_path": None,
                "usage": None,
                "reused_from": selected["path"],
                "historical_item_id": selected["packet_id"],
                "historical_result_sha256": selected["result_sha256"],
                "change_status": "REUSED_IDENTICAL",
            }
            reused_results.append(reused)
            binding["change_status"] = "REUSED_IDENTICAL"
            binding["reused_from"] = selected["path"]
            inventory_row.update(
                {
                    "change_status": "REUSED_IDENTICAL",
                    "reason": "fingerprint, joined target, prompt, model, parameters, terminal status, and schema are identical",
                    "reused_from": selected["path"],
                    "historical_item_id": selected["packet_id"],
                    "historical_result_sha256": selected["result_sha256"],
                }
            )
        else:
            reasons: list[str] = []
            if candidates:
                inventory_row["change_status"] = "CHANGED"
                if not any(
                    value["joined_target_hash"] == target_hash for value in candidates
                ):
                    reasons.append("baseline joined target hash changed")
                if not any(value["provenance_match"] for value in candidates):
                    reasons.append("prompt/model/parameter provenance changed")
                if not any(value["schema_valid"] for value in candidates):
                    reasons.append(
                        "historical result is not a schema-valid SCORED terminal"
                    )
            elif any(
                historical_document == str(binding["document_id"])
                and historical_chain == str(binding["chain_id"])
                and historical_fingerprint != fingerprint
                for historical_document, historical_chain, historical_fingerprint in historical_chains
            ):
                inventory_row["change_status"] = "CHANGED"
                reasons.append("chain member/order/source fingerprint changed")
            binding["change_status"] = inventory_row["change_status"]
            inventory_row["reason"] = "; ".join(reasons) or inventory_row["reason"]
            pending_packets.append(packet)
            write_json(pending_dir / f"{baseline_id}.json", packet)
        inventory.append(inventory_row)

    expected_pending = {f"{value['packet_id']}.json" for value in pending_packets}
    stale_pending = {
        value.name for value in pending_dir.glob("*.json")
    } - expected_pending
    for name in stale_pending:
        (pending_dir / name).unlink()
    resumable_scored = _reconcile_pending_ledger(
        root, run_dir, pending_packets, current_provenance
    )
    for document_id, chain_id, fingerprint in sorted(
        historical_chains - current_history_keys
    ):
        inventory.append(
            {
                "document_id": document_id,
                "chain_id": chain_id,
                "boundary_kind": None,
                "chain_fingerprint": fingerprint,
                "mapping_status": "REMOVED_FROM_T5_UNIVERSE",
                "change_status": "REMOVED_FROM_T5_UNIVERSE",
                "reason": "historical chain is absent from the current arm universe",
                "baseline_joined_target_hash": None,
                "reused_from": None,
                "historical_item_id": None,
                "historical_result_sha256": None,
            }
        )
    _write_csv(
        output_dir / "chain_change_inventory.csv",
        inventory,
        [
            "document_id",
            "chain_id",
            "boundary_kind",
            "chain_fingerprint",
            "mapping_status",
            "change_status",
            "reason",
            "baseline_joined_target_hash",
            "reused_from",
            "historical_item_id",
            "historical_result_sha256",
        ],
    )
    write_jsonl(output_dir / "reused_results.jsonl", reused_results)
    write_jsonl(output_dir / "mapping.jsonl", mappings)
    preflight_summary["chain_bindings"] = chain_bindings
    preflight_summary["packets"] = {
        "generated": len(baseline_packets),
        "expected": expected_chains,
        "pending_scoring": len(pending_packets),
        "reused_identical": len(reused_results),
        "resumable_scored": resumable_scored,
        "unmapped": sum(
            value["mapping_status"] == "UNMAPPED" for value in chain_bindings
        ),
    }
    preflight_summary["reuse_root"] = reuse_root.relative_to(root).as_posix()
    preflight_summary["arm_provenance_sha256"] = sha256_file(current_provenance_path)
    preflight_summary["status"] = "PREPARED"
    write_json(output_dir / "summary.json", preflight_summary)
    return {
        "status": "PREPARED",
        "packets": len(baseline_packets),
        "pending_scoring": len(pending_packets),
        "reused_identical": len(reused_results),
        "resumable_scored": resumable_scored,
        "unmapped_chains": sum(
            value["mapping_status"] == "UNMAPPED" for value in chain_bindings
        ),
        "mapped_members": len(mappings),
        "documents": {
            document_id: expectations[document_id]
            for document_id in sorted(expectations)
        },
    }


def _paired_rows(
    bindings: list[dict[str, Any]],
    baseline_results: dict[str, dict[str, Any]],
    arm_results: dict[str, dict[str, Any]],
    arm_key: str = "t3",
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for binding in bindings:
        baseline = baseline_results[str(binding["baseline_packet_id"])]
        arm = arm_results[str(binding[f"{arm_key}_packet_id"])]
        row: dict[str, Any] = {
            "document_id": binding["document_id"],
            "chain_id": binding["chain_id"],
            "boundary_kind": binding["boundary_kind"],
            "member_count": binding["member_count"],
            "baseline_packet_id": binding["baseline_packet_id"],
            f"{arm_key}_packet_id": binding[f"{arm_key}_packet_id"],
        }
        for metric, _ in PAIRED_METRICS:
            baseline_value: float | int
            arm_value: float | int
            if metric in {"omission", "duplication", "boundary_break"}:
                baseline_value = int(bool(baseline[metric]))
                arm_value = int(bool(arm[metric]))
            else:
                baseline_value = baseline[metric]
                arm_value = arm[metric]
            row[f"baseline_{metric}"] = baseline_value
            row[f"{arm_key}_{metric}"] = arm_value
            row[f"delta_{metric}"] = arm_value - baseline_value
        rows.append(row)
    return rows


def _summarize_paired(
    rows: list[dict[str, Any]], arm_key: str = "t3"
) -> list[dict[str, Any]]:
    arm_label = arm_key.upper()
    groups: list[tuple[str, list[dict[str, Any]]]] = [
        (document_id, [row for row in rows if row["document_id"] == document_id])
        for document_id in sorted({str(row["document_id"]) for row in rows})
    ]
    groups.append(("ALL", rows))
    summaries: list[dict[str, Any]] = []
    for document_id, values in groups:
        metrics: dict[str, Any] = {}
        winners = Counter()
        for metric, higher_is_better in PAIRED_METRICS:
            baseline_mean = sum(
                float(row[f"baseline_{metric}"]) for row in values
            ) / len(values)
            arm_mean = sum(float(row[f"{arm_key}_{metric}"]) for row in values) / len(
                values
            )
            delta = arm_mean - baseline_mean
            if abs(delta) <= 1e-12:
                winner = "TIE"
            elif (delta > 0) == higher_is_better:
                winner = arm_label
            else:
                winner = "BASELINE"
            winners[winner] += 1
            metrics[metric] = {
                "baseline_mean": baseline_mean,
                f"{arm_key}_mean": arm_mean,
                f"delta_{arm_key}_minus_baseline": delta,
                "higher_is_better": higher_is_better,
                "winner": winner,
            }
        if winners[arm_label] > winners["BASELINE"]:
            verdict = f"{arm_label}_BETTER"
        elif winners["BASELINE"] > winners[arm_label]:
            verdict = "BASELINE_BETTER"
        elif winners[arm_label] == winners["BASELINE"] == 0:
            verdict = "TIED"
        else:
            verdict = "MIXED"
        summaries.append(
            {
                "document_id": document_id,
                "chains": len(values),
                "metrics": metrics,
                "directional_metric_counts": dict(sorted(winners.items())),
                "verdict": verdict,
            }
        )
    return summaries


def aggregate(run_dir: Path) -> dict[str, Any]:
    run_dir = run_dir.resolve()
    output_dir = run_dir / "baseline_same_seams"
    manifest = read_json(run_dir / "input_manifest.json")
    is_t5 = supports_baseline_comparison(manifest)
    summary = read_json(output_dir / "summary.json")
    bindings = summary.get("chain_bindings", [])
    arm_key = str(summary.get("arm_key", "t3"))
    expected_documents = summary.get("universe", {}).get("documents", {})
    expected_chains = int(summary.get("universe", {}).get("chains", 0))
    baseline_rows = read_jsonl(output_dir / "item_results.jsonl")
    arm_rows = read_jsonl(run_dir / "automated_judge/item_results.jsonl")
    if len(bindings) != expected_chains:
        raise ValueError(
            f"baseline chain bindings={len(bindings)}, expected={expected_chains}"
        )
    if len(arm_rows) != expected_chains or (
        not is_t5
        and any(value.get("terminal_status") != "SCORED" for value in arm_rows)
    ):
        raise ValueError(
            f"{arm_key.upper()} MQM must contain the complete {expected_chains}-row terminal universe before aggregation"
        )
    baseline_results = {str(value["packet_id"]): value for value in baseline_rows}
    arm_results = {str(value["packet_id"]): value for value in arm_rows}
    expected_baseline = {
        str(value["baseline_packet_id"])
        for value in bindings
        if value.get("baseline_packet_id")
    }
    expected_arm = {str(value[f"{arm_key}_packet_id"]) for value in bindings}
    actual_baseline = {
        packet_id
        for packet_id, value in baseline_results.items()
        if value.get("terminal_status") == "SCORED"
    }
    actual_arm = {
        packet_id
        for packet_id, value in arm_results.items()
        if value.get("terminal_status") == "SCORED"
    }
    if not actual_baseline <= expected_baseline or set(arm_results) != expected_arm:
        raise ValueError("baseline/arm result universe does not match chain bindings")
    paired_bindings = [
        value
        for value in bindings
        if value.get("mapping_status") == "MAPPED"
        and str(value.get("baseline_packet_id")) in actual_baseline
        and str(value.get(f"{arm_key}_packet_id")) in actual_arm
    ]
    paired = _paired_rows(paired_bindings, baseline_results, arm_results, arm_key)
    if len({(row["document_id"], row["chain_id"]) for row in paired}) != len(paired):
        raise ValueError("paired comparison contains duplicate document/chain rows")
    fields = [
        "document_id",
        "chain_id",
        "boundary_kind",
        "member_count",
        "baseline_packet_id",
        f"{arm_key}_packet_id",
    ]
    for metric, _ in PAIRED_METRICS:
        fields.extend((f"baseline_{metric}", f"{arm_key}_{metric}", f"delta_{metric}"))
    _write_csv(output_dir / "paired_items.csv", paired, fields)
    grouped = _summarize_paired(paired, arm_key) if paired else []
    mapping = read_jsonl(output_dir / "mapping.jsonl")
    coverage = []
    for document_id in (*sorted(expected_documents), "ALL"):
        document_mapping = (
            mapping
            if document_id == "ALL"
            else [value for value in mapping if value["document_id"] == document_id]
        )
        document_paired = (
            paired
            if document_id == "ALL"
            else [value for value in paired if value["document_id"] == document_id]
        )
        coverage.append(
            {
                "document_id": document_id,
                "mapped_members": sum(
                    value["status"] == "MAPPED" for value in document_mapping
                ),
                "total_members": len(document_mapping),
                "scored_chains": len(document_paired),
                "total_chains": (
                    expected_chains
                    if document_id == "ALL"
                    else int(expected_documents[document_id]["chains"])
                ),
            }
        )
    terminal = Counter(str(value.get("terminal_status")) for value in baseline_rows)
    account = summary.get("scoring_account", {})
    accounted = (
        int(account.get("new_or_changed_scored", 0))
        + int(account.get("reused_identical", 0))
        + int(account.get("unmapped", 0))
    )
    summary.update(
        {
            "status": "COMPLETE"
            if accounted == expected_chains
            else "COMPLETE_WITH_FAILURES",
            "scoring": {
                "baseline_terminal_status_counts": dict(sorted(terminal.items())),
                f"{arm_key}_terminal_status_counts": dict(
                    sorted(
                        Counter(
                            str(value["terminal_status"]) for value in arm_rows
                        ).items()
                    )
                ),
            },
            "paired": {
                "rows": len(paired),
                "groups": grouped,
                "coverage": coverage,
            },
        }
    )
    write_json(output_dir / "summary.json", summary)
    return {
        "status": summary["status"],
        "paired_rows": len(paired),
        "overall": next(
            (value for value in grouped if value["document_id"] == "ALL"),
            None,
        ),
    }


def run(
    run_dir: Path,
    model: str | None,
    *,
    rerun_incomplete: bool = False,
    prompt_version: str = "v1",
    model_selection_path: Path | None = None,
) -> dict[str, Any]:
    run_dir = run_dir.resolve()
    root = repo_root(run_dir)
    output_dir = run_dir / "baseline_same_seams"
    summary = read_json(output_dir / "summary.json")
    bindings = summary.get("chain_bindings", [])
    pending_count = int(summary.get("packets", {}).get("pending_scoring", 0))
    current_provenance = read_json(run_dir / "automated_judge/provenance.json")
    pending_rows: list[dict[str, Any]] = []
    if pending_count:
        scoring_dir = output_dir / "pending_scoring"
        result = _run_packet_set(
            run_dir,
            model,
            packet_dir=output_dir / "pending_packets",
            output_dir=scoring_dir,
            ledger_path=root
            / ".runtime/evaluation"
            / _runtime_run_id(run_dir)
            / "baseline_same_seams_mqm_run.json",
            rerun_incomplete=rerun_incomplete,
            prompt_version=prompt_version,
            model_selection_path=model_selection_path,
        )
        pending_raw = scoring_dir / "raw"
        formal_raw = output_dir / "raw"
        for source in sorted(pending_raw.glob("*.json")):
            destination = formal_raw / source.name
            if destination.exists():
                if destination.read_bytes() != source.read_bytes():
                    previous_hash = sha256_file(destination)[:12]
                    archived = destination.with_name(
                        f"{destination.stem}.previous-{previous_hash}{destination.suffix}"
                    )
                    if (
                        archived.exists()
                        and archived.read_bytes() != destination.read_bytes()
                    ):
                        raise ValueError(
                            f"baseline raw response archive collision: {archived.name}"
                        )
                    if not archived.exists():
                        destination.replace(archived)
                    source.replace(destination)
                else:
                    source.unlink()
            else:
                source.replace(destination)
        pending_provenance = read_json(scoring_dir / "provenance.json")
        if _provenance_identity(pending_provenance) != _provenance_identity(
            current_provenance
        ):
            raise ValueError("project and baseline MQM provenance must be identical")
        pending_rows = read_jsonl(scoring_dir / "item_results.jsonl")
    else:
        result = {
            "status": "COMPLETE",
            "packets": 0,
            "started_calls": 0,
            "terminal_status_counts": {},
        }
    write_json(output_dir / "provenance.json", current_provenance)

    by_baseline_packet = {
        str(value.get("baseline_packet_id")): value
        for value in bindings
        if value.get("baseline_packet_id")
    }
    combined: list[dict[str, Any]] = []
    for row in [
        *read_jsonl(output_dir / "reused_results.jsonl"),
        *pending_rows,
    ]:
        binding = by_baseline_packet.get(str(row.get("packet_id")))
        if binding is None:
            raise ValueError(f"unbound baseline result packet: {row.get('packet_id')}")
        combined.append(
            {
                **row,
                "document_id": binding["document_id"],
                "chain_id": binding["chain_id"],
                "change_status": binding["change_status"],
            }
        )
    for binding in bindings:
        if binding.get("mapping_status") != "UNMAPPED":
            continue
        synthetic_id = (
            f"UNMAPPED-{run_label({'run_id': summary.get('run_id')})}-"
            f"{str(binding['chain_fingerprint'])[:20]}"
        )
        combined.append(
            {
                "schema_version": 1,
                "packet_id": synthetic_id,
                "packet_sha256": None,
                "terminal_status": "UNMAPPED",
                "document_id": binding["document_id"],
                "chain_id": binding["chain_id"],
                "change_status": binding["change_status"],
                "failure_type": "BASELINE_MEMBER_MAPPING_FAILED",
            }
        )
    combined.sort(key=lambda value: (str(value["document_id"]), str(value["chain_id"])))
    write_jsonl(output_dir / "item_results.jsonl", combined)
    terminal = Counter(str(value["terminal_status"]) for value in combined)
    summary["scoring_account"] = {
        "t5_chains": len(bindings),
        "arm_chains": len(bindings),
        "new_or_changed_scored": sum(
            value.get("change_status") in {"NEW", "CHANGED"}
            and value.get("terminal_status") == "SCORED"
            for value in combined
        ),
        "reused_identical": sum(
            value.get("change_status") == "REUSED_IDENTICAL"
            and value.get("terminal_status") == "SCORED"
            for value in combined
        ),
        "unmapped": terminal.get("UNMAPPED", 0),
        "terminal_status_counts": dict(sorted(terminal.items())),
    }
    write_json(output_dir / "summary.json", summary)
    paired = aggregate(run_dir)
    return {
        **result,
        "combined_packets": len(combined),
        "combined_terminal_status_counts": dict(sorted(terminal.items())),
        "paired": paired,
    }


def validate_outputs(run_dir: Path) -> list[str]:
    errors: list[str] = []
    output_dir = run_dir / "baseline_same_seams"
    manifest = read_json(run_dir / "input_manifest.json")
    is_t5 = supports_baseline_comparison(manifest)
    required = (
        "mapping.jsonl",
        "item_results.jsonl",
        "paired_items.csv",
        "summary.json",
        "raw/.gitignore",
    )
    for relative in required:
        if not (output_dir / relative).is_file():
            errors.append(f"missing baseline same-seam output: {relative}")
    if errors:
        return errors
    summary = read_json(output_dir / "summary.json")
    arm_key = str(summary.get("arm_key", "t3"))
    expected_documents = summary.get("universe", {}).get("documents", {})
    expected_chains = int(summary.get("universe", {}).get("chains", 0))
    expected_members = int(summary.get("universe", {}).get("members", 0))
    mapping = read_jsonl(output_dir / "mapping.jsonl")
    baseline_results = read_jsonl(output_dir / "item_results.jsonl")
    packets, packet_hashes = _packet_index(output_dir / "packets")
    if summary.get("status") != "COMPLETE":
        errors.append(f"baseline same-seam summary status={summary.get('status')}")
    if len(mapping) != expected_members or (
        not is_t5 and any(value.get("status") != "MAPPED" for value in mapping)
    ):
        errors.append(
            f"baseline same-seam mapping must account for {expected_members} members"
        )
    document_members = Counter(str(value.get("document_id")) for value in mapping)
    for document_id, expected in expected_documents.items():
        if document_members[document_id] != expected["members"]:
            errors.append(
                f"baseline mapping {document_id} members={document_members[document_id]}, expected={expected['members']}"
            )
    mapped_bindings = [
        value
        for value in summary.get("chain_bindings", [])
        if value.get("mapping_status", "MAPPED") == "MAPPED"
    ]
    expected_packets = len(mapped_bindings) if is_t5 else expected_chains
    if len(packets) != expected_packets:
        errors.append(
            f"baseline packet count={len(packets)}, expected={expected_packets}"
        )
    legal = {"SCORED", "UNMAPPED"} if is_t5 else {"SCORED"}
    if len(baseline_results) != expected_chains or any(
        value.get("terminal_status") not in legal for value in baseline_results
    ):
        errors.append(
            f"baseline item results must contain {expected_chains} legal terminal rows"
        )
    scored_result_ids = {
        str(value["packet_id"])
        for value in baseline_results
        if value.get("terminal_status") == "SCORED"
    }
    if scored_result_ids != set(packets):
        errors.append("baseline item result universe does not match packet universe")

    bindings = summary.get("chain_bindings", [])
    if len(bindings) != expected_chains:
        errors.append(
            f"baseline chain bindings={len(bindings)}, expected={expected_chains}"
        )
    arm_packets, current_arm_hashes = _packet_index(run_dir / "automated_judge/packets")
    for binding in bindings:
        arm_id = str(binding.get(f"{arm_key}_packet_id"))
        if current_arm_hashes.get(arm_id) != binding.get(f"{arm_key}_packet_sha256"):
            errors.append(f"arm packet hash changed: {arm_id}")
            continue
        if binding.get("mapping_status", "MAPPED") == "UNMAPPED":
            if binding.get("baseline_packet_id") is not None:
                errors.append(
                    f"unmapped binding unexpectedly has packet: {binding.get('chain_id')}"
                )
            continue
        baseline_id = str(binding.get("baseline_packet_id"))
        baseline = packets.get(baseline_id)
        arm = arm_packets.get(arm_id)
        if baseline is None or arm is None:
            errors.append(f"missing bound packet for chain {binding.get('chain_id')}")
            continue
        for key in (
            "family",
            "boundary_kind",
            "source_language",
            "target_language",
            "source_members",
        ):
            if baseline.get(key) != arm.get(key):
                errors.append(
                    f"baseline/arm packet mismatch for {binding.get('chain_id')}: {key}"
                )
        if [value.get("role") for value in baseline.get("target_members", [])] != [
            value.get("role") for value in arm.get("target_members", [])
        ]:
            errors.append(
                f"baseline/arm target role mismatch for {binding.get('chain_id')}"
            )
        if packet_hashes.get(baseline_id) != binding.get("baseline_packet_sha256"):
            errors.append(f"baseline packet hash changed: {baseline_id}")
    arm_result_path = run_dir / "automated_judge/item_results.jsonl"
    if sha256_file(arm_result_path) != summary.get("arm_item_results_sha256"):
        errors.append("arm item_results.jsonl hash changed after baseline prepare")

    with (output_dir / "paired_items.csv").open(encoding="utf-8", newline="") as handle:
        paired = list(csv.DictReader(handle))
    arm_result_rows = {
        str(value["packet_id"]): value
        for value in read_jsonl(run_dir / "automated_judge/item_results.jsonl")
    }
    expected_paired = sum(
        binding.get("mapping_status") == "MAPPED"
        and str(binding.get("baseline_packet_id")) in scored_result_ids
        and arm_result_rows.get(str(binding.get(f"{arm_key}_packet_id")), {}).get(
            "terminal_status"
        )
        == "SCORED"
        for binding in bindings
    )
    if (
        len(paired) != expected_paired
        or len({(value.get("document_id"), value.get("chain_id")) for value in paired})
        != expected_paired
    ):
        errors.append(
            f"paired_items.csv must contain {expected_paired} distinct document/chain rows"
        )
    overall = [
        value
        for value in summary.get("paired", {}).get("groups", [])
        if value.get("document_id") == "ALL"
    ]
    if len(overall) != 1 or overall[0].get("chains") != expected_paired:
        errors.append(
            f"baseline paired summary must contain the {expected_paired}-chain ALL group"
        )
    if is_t5:
        account = summary.get("scoring_account", {})
        accounted = sum(
            int(account.get(value, 0))
            for value in (
                "new_or_changed_scored",
                "reused_identical",
                "unmapped",
            )
        )
        if accounted != expected_chains:
            errors.append(
                f"baseline scoring account={accounted}, expected={expected_chains}"
            )
    return errors


__all__ = [
    "EXPECTED_CHAINS",
    "EXPECTED_DOCUMENTS",
    "EXPECTED_MEMBERS",
    "PAIRED_METRICS",
    "aggregate",
    "normalize_source",
    "prepare",
    "run",
    "select_reuse_candidate",
    "validate_outputs",
]

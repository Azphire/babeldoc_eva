"""One offline smoke for T5-02 occurrence pairing and decision identity."""

from __future__ import annotations

from .term_audit import _freeze_pairs
from .term_audit import build_pair_rows
from .term_audit import decision_identity_status
from .term_audit import strict_literal_alignment


def _alignment(occurrence_id: str, span: str | None, status: str = "ALIGNED"):
    return {
        "occurrence_id": occurrence_id,
        "status": status,
        "observed_target_span": span,
        "normalized_observed_target": span.casefold() if span is not None else None,
    }


def run_smoke() -> None:
    occurrences = [
        {
            "occurrence_id": "term:doc:x:occurrence:0001",
            "document_id": "doc",
            "direction": "EN_TO_ZH",
            "term_id": "term:doc:x",
            "source_page": 1,
        },
        {
            "occurrence_id": "term:doc:x:occurrence:0002",
            "document_id": "doc",
            "direction": "EN_TO_ZH",
            "term_id": "term:doc:x",
            "source_page": 2,
        },
    ]
    pairs = _freeze_pairs(occurrences)
    assert len(pairs) == 1
    pair_rows = build_pair_rows(
        pairs,
        [
            _alignment(occurrences[0]["occurrence_id"], "甲"),
            _alignment(occurrences[1]["occurrence_id"], "甲"),
        ],
        [
            _alignment(occurrences[0]["occurrence_id"], "乙"),
            _alignment(occurrences[1]["occurrence_id"], "丙"),
        ],
    )
    assert pair_rows[0]["T5_consistent"] == 1
    assert pair_rows[0]["baseline_consistent"] == 0
    assert pair_rows[0]["paired_delta"] == 1
    assert pair_rows[0]["paired_outcome"] == "WIN"

    # A term confined to one source page has no cross-page pair.
    assert _freeze_pairs([occurrences[0]]) == []

    omitted = build_pair_rows(
        pairs,
        [
            _alignment(occurrences[0]["occurrence_id"], "甲"),
            _alignment(occurrences[1]["occurrence_id"], None, "OMITTED"),
        ],
        [
            _alignment(occurrences[0]["occurrence_id"], "乙"),
            _alignment(occurrences[1]["occurrence_id"], "乙"),
        ],
    )[0]
    assert omitted["T5_scorable"] is False
    assert omitted["paired_scorable"] is False

    assert decision_identity_status("new", "old") == "DECISION_DRIFT"
    assert decision_identity_status("same", "same") == "IDENTITY_PASS"

    # A prescribed target elsewhere on the page cannot substitute for the
    # mapped occurrence when its own raw paragraph does not contain the term.
    false_global = strict_literal_alignment(
        record={"output": "这里没有该译法"},
        target_page_text="别处出现规定译法",
        candidates=["规定译法"],
        direction="en-zh",
    )
    assert false_global is None


if __name__ == "__main__":
    run_smoke()
    print("TERM_AUDIT_SMOKE_PASS")

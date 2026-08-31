"""Deterministic joined-text inputs for MQM v2 judges."""

from __future__ import annotations

import unicodedata
from collections.abc import Iterable
from collections.abc import Mapping
from typing import Any

_CJK_LANGUAGES = {"cmn", "ja", "jpn", "ko", "kor", "zh", "zho"}
_APOSTROPHES = {"'", "\u02bc", "\u2019", "\uff07"}


def _language_base(language: str) -> str:
    return str(language or "").strip().lower().replace("_", "-").split("-", 1)[0]


def _member_texts(members: Iterable[Any] | None) -> list[str]:
    texts: list[str] = []
    for index, member in enumerate(members or []):
        value = member.get("text") if isinstance(member, Mapping) else member
        if value is None:
            continue
        if not isinstance(value, str):
            raise ValueError(f"members[{index}].text must be a string or null")
        stripped = value.strip()
        if stripped:
            texts.append(stripped)
    return texts


def _is_ascii_alphanumeric(value: str) -> bool:
    return value.isascii() and value.isalnum()


def _needs_space(left: str, right: str, language: str) -> bool:
    if _language_base(language) in _CJK_LANGUAGES:
        return _is_ascii_alphanumeric(left[-1]) and _is_ascii_alphanumeric(right[0])
    if unicodedata.category(right[0]).startswith("P"):
        return False
    if unicodedata.category(left[-1]) == "Pd" or left[-1] in _APOSTROPHES:
        return False
    return True


def join_members(members: Iterable[Any] | None, language: str) -> str:
    """Join member text in input order without repairing missing content."""
    texts = _member_texts(members)
    if not texts:
        return ""
    joined = texts[0]
    for text in texts[1:]:
        joined += (" " if _needs_space(joined, text, language) else "") + text
    return joined


def build_judge_input(packet: Mapping[str, Any]) -> dict[str, str]:
    """Build the only anonymous object MQM v2 is allowed to send to a model."""
    source_language = str(packet.get("source_language") or "")
    target_language = str(packet.get("target_language") or "")
    boundary_kind = str(packet.get("boundary_kind") or "")
    return {
        "source_language": source_language,
        "target_language": target_language,
        "boundary_kind": boundary_kind,
        "source_text": join_members(packet.get("source_members"), source_language),
        "translation_text": join_members(packet.get("target_members"), target_language),
    }


__all__ = ["build_judge_input", "join_members"]

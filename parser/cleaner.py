"""Lightweight regex-based text normalization (no LLM)."""

from __future__ import annotations

import re
import unicodedata

_BULLET_CHARS = r"•●▪◦‣⁃\-–—\*"
_WHITESPACE_RE = re.compile(r"[ \t]+")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
_BULLET_LINE_RE = re.compile(rf"^[\s{_BULLET_CHARS}]+\s*", re.MULTILINE)
_CONTROL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_text(text: str) -> str:
    if not text:
        return ""

    normalized = unicodedata.normalize("NFKC", text)
    normalized = _CONTROL_CHARS_RE.sub("", normalized)
    normalized = normalized.replace("\r\n", "\n").replace("\r", "\n")
    normalized = _BULLET_LINE_RE.sub("• ", normalized)
    normalized = _WHITESPACE_RE.sub(" ", normalized)
    normalized = _MULTI_NEWLINE_RE.sub("\n\n", normalized)

    lines = [line.strip() for line in normalized.split("\n")]
    return "\n".join(line for line in lines if line)

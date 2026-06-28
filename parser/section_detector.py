"""Rule-based resume section detection (no LLM)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

SectionName = Literal["header", "experience", "skills", "education", "projects", "other"]

SECTION_PATTERNS: dict[SectionName, re.Pattern[str]] = {
    "experience": re.compile(
        r"^(?:work\s+)?experience|employment(?:\s+history)?|professional\s+experience|"
        r"career\s+history|work\s+history|relevant\s+experience$",
        re.IGNORECASE,
    ),
    "skills": re.compile(
        r"^(?:technical\s+)?skills|core\s+competencies|technologies|tools|expertise|"
        r"technical\s+proficiencies|key\s+skills$",
        re.IGNORECASE,
    ),
    "education": re.compile(
        r"^education|academic\s+background|qualifications|degrees$",
        re.IGNORECASE,
    ),
    "projects": re.compile(
        r"^projects?(?:\s+&\s+portfolio)?|personal\s+projects|selected\s+projects|"
        r"portfolio|academic\s+projects$",
        re.IGNORECASE,
    ),
}

_HEADER_NOISE_RE = re.compile(
    r"^(?:resume|curriculum\s+vitae|cv|profile|summary|objective|about\s+me|"
    r"contact(?:\s+information)?|references)$",
    re.IGNORECASE,
)
_BULLET_CHARS = r"•●▪◦‣⁃\-–—\*"
_HEADING_STRIP_RE = re.compile(rf"^[\s{_BULLET_CHARS}]+\s*")


def _normalize_heading(line: str) -> str:
    return _HEADING_STRIP_RE.sub("", line).strip()


@dataclass
class SectionMap:
    header: str = ""
    experience: str = ""
    skills: str = ""
    education: str = ""
    projects: str = ""
    other: list[str] = field(default_factory=list)


def _classify_heading(line: str) -> SectionName | None:
    stripped = _normalize_heading(line)
    if not stripped or len(stripped) > 80:
        return None

    if _HEADER_NOISE_RE.match(stripped):
        return "header"

    for section, pattern in SECTION_PATTERNS.items():
        if pattern.match(stripped):
            return section

    if stripped.isupper() and 1 <= len(stripped.split()) <= 5:
        lower = stripped.lower()
        for section, pattern in SECTION_PATTERNS.items():
            if pattern.match(lower):
                return section

    return None


def detect_sections(text: str) -> SectionMap:
    lines = text.split("\n")
    if not lines:
        return SectionMap()

    result = SectionMap()
    current: SectionName = "header"
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer, current
        content = "\n".join(buffer).strip()
        if not content:
            buffer = []
            return
        if current == "other":
            result.other.append(content)
        else:
            existing = getattr(result, current)
            merged = f"{existing}\n\n{content}".strip() if existing else content
            setattr(result, current, merged)
        buffer = []

    for line in lines:
        section = _classify_heading(line)
        if section is not None:
            flush()
            current = section
            continue
        buffer.append(line)

    flush()

    if not any([result.experience, result.skills, result.education, result.projects]):
        result.header = text.strip()

    return result

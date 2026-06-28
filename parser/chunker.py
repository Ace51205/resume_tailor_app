"""Section-aware chunking for minimal LLM token usage (no LLM)."""

from __future__ import annotations

from dataclasses import dataclass

from parser.section_detector import SectionMap

MAX_SECTION_CHARS = 6000
MAX_TOTAL_CHARS = 14000


@dataclass(frozen=True)
class ResumeChunk:
    section: str
    text: str


def _truncate(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[: limit - 3].rstrip() + "..."


def chunk_sections(section_map: SectionMap) -> list[ResumeChunk]:
    sections = [
        ("header", section_map.header),
        ("experience", section_map.experience),
        ("skills", section_map.skills),
        ("education", section_map.education),
        ("projects", section_map.projects),
    ]

    chunks: list[ResumeChunk] = []
    total = 0

    for name, content in sections:
        if not content.strip():
            continue
        remaining = MAX_TOTAL_CHARS - total
        if remaining <= 0:
            break
        trimmed = _truncate(content.strip(), min(MAX_SECTION_CHARS, remaining))
        chunks.append(ResumeChunk(section=name, text=trimmed))
        total += len(trimmed)

    return chunks


def chunks_to_prompt_text(chunks: list[ResumeChunk]) -> str:
    order = {"header": 0, "experience": 1, "skills": 2, "education": 3, "projects": 4}
    sorted_chunks = sorted(chunks, key=lambda c: order.get(c.section, 99))
    return "\n\n".join(f"=== {c.section.upper()} ===\n{c.text}" for c in sorted_chunks)

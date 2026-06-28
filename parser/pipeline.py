"""Resume parsing pipeline orchestrator."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from parser.cache import DEFAULT_CACHE_DIR, get_cached, set_cached, text_hash
from parser.chunker import chunk_sections, chunks_to_prompt_text
from parser.cleaner import clean_text
from parser.extract import extract_text
from parser.llm_extractor import LLMConfig, extract_structured
from parser.schema import ResumeSchema
from parser.section_detector import detect_sections


@dataclass
class PipelineResult:
    resume: dict[str, Any]
    cached: bool
    digest: str
    elapsed_ms: float
    stages_ms: dict[str, float] = field(default_factory=dict)


@dataclass
class PipelineConfig:
    llm: LLMConfig = field(default_factory=LLMConfig)
    cache_dir: Path = field(default_factory=lambda: DEFAULT_CACHE_DIR)
    use_cache: bool = True
    skip_llm: bool = False


async def parse_resume(
    file_path: str | Path,
    config: PipelineConfig | None = None,
) -> PipelineResult:
    """Run the full 7-step resume parsing pipeline."""
    cfg = config or PipelineConfig()
    stages: dict[str, float] = {}
    t0 = time.perf_counter()

    # 1. Fast text extraction (no LLM)
    t = time.perf_counter()
    raw_text = extract_text(file_path)
    stages["extract"] = (time.perf_counter() - t) * 1000

    digest = text_hash(raw_text)

    # 7. Cache lookup keyed on raw extracted text hash
    if cfg.use_cache:
        cached = get_cached(cfg.cache_dir, digest)
        if cached is not None:
            return PipelineResult(
                resume=cached,
                cached=True,
                digest=digest,
                elapsed_ms=(time.perf_counter() - t0) * 1000,
                stages_ms=stages,
            )

    # 2. Lightweight cleanup (no LLM)
    t = time.perf_counter()
    cleaned = clean_text(raw_text)
    stages["clean"] = (time.perf_counter() - t) * 1000

    # 3. Rule-based section detection (no LLM)
    t = time.perf_counter()
    sections = detect_sections(cleaned)
    stages["sections"] = (time.perf_counter() - t) * 1000

    # 4. Smart chunking by sections (no LLM)
    t = time.perf_counter()
    chunks = chunk_sections(sections)
    prompt_text = chunks_to_prompt_text(chunks)
    stages["chunk"] = (time.perf_counter() - t) * 1000

    # 5–6. Single LLM call + Pydantic validation
    if cfg.skip_llm:
        resume_model = ResumeSchema()
    else:
        t = time.perf_counter()
        resume_model = await extract_structured(prompt_text, config=cfg.llm)
        stages["llm"] = (time.perf_counter() - t) * 1000

    output = resume_model.to_output_dict()

    if cfg.use_cache:
        set_cached(cfg.cache_dir, digest, output)

    return PipelineResult(
        resume=output,
        cached=False,
        digest=digest,
        elapsed_ms=(time.perf_counter() - t0) * 1000,
        stages_ms=stages,
    )

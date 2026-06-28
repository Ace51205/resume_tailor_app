"""Single-pass LLM structured extraction — the ONLY module that calls an LLM."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

import httpx

from parser.schema import ResumeSchema

SYSTEM_PROMPT = """You are a resume parser. Extract structured data from resume text.
Return ONLY valid JSON with this exact shape:
{
  "name": "string",
  "experience": [
    {"company": "", "title": "", "start_date": "", "end_date": "", "bullets": []}
  ],
  "skills": ["skill1"],
  "education": ["degree, school, dates"],
  "projects": ["project name: description"]
}
Rules:
- Use empty strings/arrays when data is missing.
- Preserve bullet points as separate strings in experience.bullets.
- Dates as written in the resume (e.g. "Jan 2020", "Present").
- Do not invent information.
- Output JSON only, no markdown."""

_JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


@dataclass
class LLMConfig:
    base_url: str = "http://localhost:11434/v1"
    api_key: str = "ollama"
    model: str = "llama3.2"
    timeout: float = 120.0
    temperature: float = 0.0


def _parse_json_response(content: str) -> dict[str, Any]:
    stripped = content.strip()
    if not stripped:
        raise ValueError("Empty LLM response")

    try:
        return json.loads(stripped)
    except json.JSONDecodeError:
        pass

    match = _JSON_BLOCK_RE.search(stripped)
    if match:
        return json.loads(match.group(1))

    start = stripped.find("{")
    end = stripped.rfind("}")
    if start != -1 and end > start:
        return json.loads(stripped[start : end + 1])

    raise ValueError(f"Could not parse JSON from LLM response: {stripped[:200]}")


async def extract_structured(
    section_text: str,
    config: LLMConfig | None = None,
    client: httpx.AsyncClient | None = None,
) -> ResumeSchema:
    """Perform exactly one LLM call to extract structured resume data."""
    if not section_text.strip():
        return ResumeSchema()

    cfg = config or LLMConfig()
    owns_client = client is None
    http = client or httpx.AsyncClient(timeout=cfg.timeout)

    payload = {
        "model": cfg.model,
        "temperature": cfg.temperature,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": section_text},
        ],
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {cfg.api_key}",
    }

    try:
        response = await http.post(
            f"{cfg.base_url.rstrip('/')}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        body = response.json()
        content = body["choices"][0]["message"]["content"]
        raw = _parse_json_response(content)
        return ResumeSchema.model_validate(raw)
    finally:
        if owns_client:
            await http.aclose()

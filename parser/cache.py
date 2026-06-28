"""Hash-based cache for parsed resumes."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

DEFAULT_CACHE_DIR = Path.home() / ".app_resume" / "cache"


def text_hash(text: str) -> str:
    """SHA-256 digest of raw extracted text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def get_cached(cache_dir: Path, digest: str) -> dict[str, Any] | None:
    path = cache_dir / f"{digest}.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def set_cached(cache_dir: Path, digest: str, payload: dict[str, Any]) -> None:
    cache_dir.mkdir(parents=True, exist_ok=True)
    path = cache_dir / f"{digest}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def clear_cache(cache_dir: Path) -> int:
    if not cache_dir.exists():
        return 0
    files = list(cache_dir.glob("*.json"))
    for file in files:
        file.unlink(missing_ok=True)
    return len(files)

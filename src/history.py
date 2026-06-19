"""历史去重：记录已推送过的公司，避免每天重复写入。"""
from __future__ import annotations

import json
import os
from pathlib import Path

_SEEN_FILE = Path(__file__).resolve().parent.parent / "data" / "seen.json"


def _load() -> set[str]:
    if not _SEEN_FILE.exists():
        return set()
    try:
        return set(json.loads(_SEEN_FILE.read_text(encoding="utf-8")))
    except (ValueError, OSError):
        return set()


def filter_new(companies: list[str]) -> set[str]:
    """返回其中尚未推送过的公司集合。"""
    seen = _load()
    return {c for c in companies if c and c not in seen}


def mark_seen(companies: list[str]) -> None:
    seen = _load()
    seen.update(c for c in companies if c)
    os.makedirs(_SEEN_FILE.parent, exist_ok=True)
    _SEEN_FILE.write_text(
        json.dumps(sorted(seen), ensure_ascii=False, indent=2), encoding="utf-8"
    )

"""Pronunciation list: written word -> how the voice should say it.

Applied only to the text that is sent to the voice; subtitles keep the original spelling.
Matching rule: a word written with any capital letter (ITIL, NovelVista) matches exactly that
spelling; an all-lowercase word (kubernetes) matches any capitalisation. Whole words only.
Stored in my_pronunciations.json in the project folder, so it travels with the folder.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "my_pronunciations.json"
COLUMNS = ["Written as", "Say it as"]


def load() -> list[dict]:
    try:
        data = json.loads(FILE.read_text(encoding="utf-8"))
        return [d for d in data if isinstance(d, dict) and d.get("word") and d.get("say")]
    except (OSError, ValueError, TypeError):
        return []


def rows() -> list[list[str]]:
    return [[d["word"], d["say"]] for d in load()]


def save_rows(table) -> int:
    """Save the edited table (list of rows or a DataFrame). Returns how many entries were kept."""
    if hasattr(table, "values"):
        table = table.values.tolist()
    seen, items = set(), []
    for row in table or []:
        if not row or len(row) < 2:
            continue
        word, say = str(row[0] or "").strip(), str(row[1] or "").strip()
        if not word or not say or word.lower() == "nan" or say.lower() == "nan":
            continue
        if word in seen:
            continue
        seen.add(word)
        items.append({"word": word, "say": say})
    FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(items)


def _pattern(word: str) -> re.Pattern:
    flags = 0 if any(c.isupper() for c in word) else re.IGNORECASE
    return re.compile(r"(?<!\w)" + re.escape(word) + r"(?!\w)", flags)


def apply(text: str, items: list[dict] | None = None) -> str:
    items = load() if items is None else items
    # longer entries first, so "Power BI" wins over "BI"
    for d in sorted(items, key=lambda d: len(d["word"]), reverse=True):
        text = _pattern(d["word"]).sub(d["say"], text)
    return text

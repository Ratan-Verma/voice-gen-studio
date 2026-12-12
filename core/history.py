"""Past voiceovers: an index (history.json) plus any older MP3s found in the outputs folder."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from core import audio
from core.pipeline import OUTPUT_DIR, ROOT
from core.projects import project_of, srt_for
from core.text import format_duration

INDEX = ROOT / "history.json"
COLUMNS = ["Created", "Name", "Length", "Voice", "Tone / style"]
_SIDE_FILES = (".srt", ".txt", ".zip", ".json")  # .txt/.zip/.json come from older versions


def _read() -> list[dict]:
    try:
        data = json.loads(INDEX.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def _write(items: list[dict]) -> None:
    INDEX.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def add(entry: dict) -> None:
    items = [e for e in _read() if e.get("mp3") != entry["mp3"]]
    items.append(entry)
    _write(items)


def _legacy(mp3: Path) -> dict:
    meta = {}
    j = mp3.with_suffix(".json")
    if j.exists():
        try:
            meta = json.loads(j.read_text(encoding="utf-8"))
        except ValueError:
            meta = {}
    if "seconds" not in meta:
        try:
            meta["seconds"] = audio.duration(mp3)
        except Exception:
            meta["seconds"] = 0
    meta.setdefault("created", datetime.fromtimestamp(mp3.stat().st_mtime).isoformat(timespec="seconds"))
    meta["name"] = mp3.stem
    meta["mp3"] = str(mp3)
    return meta


def entries() -> list[dict]:
    items = [e for e in _read() if Path(e.get("mp3", "")).exists()]
    known = {str(Path(e["mp3"]).resolve()).lower() for e in items}
    if OUTPUT_DIR.exists():
        for mp3 in OUTPUT_DIR.glob("*.mp3"):
            if str(mp3.resolve()).lower() not in known:
                items.append(_legacy(mp3))
    items.sort(key=lambda m: m.get("created", ""), reverse=True)
    return items


def rows(items: list[dict]) -> list[list]:
    out = []
    for m in items:
        created = m.get("created", "").replace("T", "  ")[:17]
        voice = m.get("profile") or m.get("voice_name") or "–"
        tone = " / ".join(x for x in (m.get("tone"), m.get("delivery")) if x)
        name = m.get("name", "")
        project = m.get("project") or project_of(Path(m.get("mp3", "")))
        if project:
            name = f"{project} / {name}"
        out.append([created, name, format_duration(m.get("seconds", 0)), voice, tone or "–"])
    return out


def files_for(m: dict) -> list[str]:
    mp3 = Path(m["mp3"])
    return [str(p) for p in (mp3, srt_for(mp3)) if p.exists()]


def delete_files(mp3_path: str) -> None:
    """Delete an MP3, its subtitle file (and leftovers from older versions), and its history entry."""
    mp3 = Path(mp3_path)
    mp3.unlink(missing_ok=True)
    srt_for(mp3).unlink(missing_ok=True)
    for ext in _SIDE_FILES:
        mp3.with_suffix(ext).unlink(missing_ok=True)
    target = str(mp3.resolve()).lower()
    _write([e for e in _read() if str(Path(e.get("mp3", "")).resolve()).lower() != target])

"""Project folders for batch voiceovers.

outputs/                      <- default folder: "Script 01.mp3" + "Script 01.srt" side by side
outputs/<Project>/audio/      <- "Script 01.mp3", "Script 02.mp3", ...
outputs/<Project>/srt/        <- "Script 01.srt", "Script 02.srt", ...

Numbers continue after the highest one already in the folder, so nothing is ever overwritten.
"""
from __future__ import annotations

import re
from pathlib import Path

from core.pipeline import OUTPUT_DIR

MAX_BATCH = 20
PREFIX = "Script"
_NUM_RE = re.compile(rf"^{PREFIX} (\d+)$", re.IGNORECASE)


def clean_name(name: str) -> str:
    """Folder-safe project name: letters, numbers, spaces, - and _ (max 50 chars)."""
    name = re.sub(r"[^\w\- ]+", "", name or "", flags=re.UNICODE)
    return re.sub(r"\s+", " ", name).strip()[:50]


def list_projects() -> list[str]:
    if not OUTPUT_DIR.exists():
        return []
    return sorted((d.name for d in OUTPUT_DIR.iterdir()
                   if d.is_dir() and (d / "audio").is_dir()), key=str.lower)


def folders(project: str | None) -> tuple[Path, Path]:
    """(audio folder, srt folder) for a project, or the default outputs folder."""
    name = clean_name(project or "")
    if not name:
        return OUTPUT_DIR, OUTPUT_DIR
    root = OUTPUT_DIR / name
    return root / "audio", root / "srt"


def next_number(audio_dir: Path) -> int:
    highest = 0
    if audio_dir.exists():
        for f in audio_dir.glob(f"{PREFIX} *.mp3"):
            m = _NUM_RE.match(f.stem)
            if m:
                highest = max(highest, int(m.group(1)))
    return highest + 1


def file_name(number: int) -> str:
    return f"{PREFIX} {number:02d}"


def srt_for(mp3: Path) -> Path:
    """Where an MP3's subtitles live: the sibling srt/ folder inside a project, else next to it."""
    if mp3.parent.name.lower() == "audio":
        return mp3.parent.parent / "srt" / (mp3.stem + ".srt")
    return mp3.with_suffix(".srt")


def project_of(mp3: Path) -> str:
    return mp3.parent.parent.name if mp3.parent.name.lower() == "audio" else ""

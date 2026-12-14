"""Background music library: tracks live in the 'music' folder and can be mixed under any voiceover."""
from __future__ import annotations

import re
import shutil
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUSIC_DIR = ROOT / "music"
NONE = "No music"
EXTENSIONS = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")
DEFAULT_VOLUME = 15          # % of the track's own loudness
VOLUME_RANGE = (5, 60)


@dataclass(frozen=True)
class Music:
    path: Path
    volume: int = DEFAULT_VOLUME
    duck: bool = True

    @property
    def name(self) -> str:
        return self.path.stem


def tracks() -> list[str]:
    """Track file names in the music folder, A to Z."""
    if not MUSIC_DIR.exists():
        return []
    return sorted((p.name for p in MUSIC_DIR.iterdir() if p.suffix.lower() in EXTENSIONS),
                  key=str.lower)


def choices() -> list[str]:
    return [NONE, *tracks()]


def add(upload: str | Path) -> str:
    """Copy an uploaded audio file into the music folder; returns its file name."""
    src = Path(upload)
    if src.suffix.lower() not in EXTENSIONS:
        raise ValueError(f"Use an audio file: {', '.join(EXTENSIONS)}")
    MUSIC_DIR.mkdir(exist_ok=True)
    stem = re.sub(r"[^\w\- ]+", "", src.stem).strip() or "track"
    dest = MUSIC_DIR / f"{stem}{src.suffix.lower()}"
    n = 2
    while dest.exists():
        dest = MUSIC_DIR / f"{stem} ({n}){src.suffix.lower()}"
        n += 1
    shutil.copyfile(src, dest)
    return dest.name


def pick(track: str | None, volume: int | float | None, duck: bool | None) -> Music | None:
    """Turn the UI choices into a Music setting, or None when no track is chosen."""
    if not track or track == NONE:
        return None
    path = MUSIC_DIR / Path(track).name
    if not path.exists():
        raise ValueError(f"The music track '{track}' is no longer in the music folder.")
    lo, hi = VOLUME_RANGE
    vol = int(max(lo, min(hi, volume if volume is not None else DEFAULT_VOLUME)))
    return Music(path, vol, bool(duck) if duck is not None else True)

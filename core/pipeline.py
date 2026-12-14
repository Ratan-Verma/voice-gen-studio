"""Script -> MP3 voiceover + SRT subtitles."""
from __future__ import annotations

import os
import re
import shutil
import tempfile
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Callable

from core import audio, pronounce
from core.text import _chunk, build_segments
from core.voices import VoiceSettings

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "outputs"
# previews are scratch files: kept outside the project so they never clutter "outputs"
PREVIEW_DIR = Path(os.getenv("VOICEGEN_MODELS", Path.home() / ".voice-gen" / "models")).parent / "previews"
SUBTITLE_CHARS = 84          # max characters per subtitle line
PREVIEW_CHARS = 260

Progress = Callable[[float, str], None]


@dataclass
class Result:
    mp3: Path
    srt: Path | None
    seconds: float


def _safe_name(name: str) -> str:
    name = re.sub(r"[^\w\- ]+", "", name or "").strip().replace(" ", "_")
    return name[:60] or "voiceover"


def _ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _cues(text: str, start: float, length: float) -> list[tuple[float, float, str]]:
    """Split one spoken chunk into subtitle-sized cues, timed by character share."""
    pieces = _chunk(text, SUBTITLE_CHARS) or [text]
    total = sum(len(p) for p in pieces)
    cues, t = [], start
    for p in pieces:
        d = length * len(p) / total
        cues.append((t, t + d, p))
        t += d
    return cues


def _write_srt(cues, path: Path) -> None:
    blocks = [f"{i}\n{_ts(a)} --> {_ts(b)}\n{txt}\n" for i, (a, b, txt) in enumerate(cues, 1)]
    path.write_text("\n".join(blocks), encoding="utf-8")


def generate(script: str, settings: VoiceSettings, engine, name: str = "",
             preview: bool = False, progress: Progress | None = None,
             audio_dir: Path | None = None, srt_dir: Path | None = None,
             exact_name: str | None = None, music=None) -> Result:
    """audio_dir/srt_dir: where to save (default: outputs). exact_name: file name without a timestamp.
    music: optional core.music.Music, mixed softly under the voice."""
    progress = progress or (lambda f, m: None)
    segments = build_segments(script)
    if preview:
        kept, n = [], 0
        for seg in segments:
            if not seg.is_pause:
                if n and n + len(seg.text) > PREVIEW_CHARS:
                    break
                n += len(seg.text)
            kept.append(seg)
        segments = kept
    speech = [s for s in segments if not s.is_pause]
    if not speech:
        raise ValueError("The script has no speakable text.")

    OUTPUT_DIR.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="vg_", dir=OUTPUT_DIR))
    try:
        # 1) synthesize speech chunks in parallel, grouped by speed ([slow] / [emphasis] parts)
        words = pronounce.load()
        paths, groups = [], {}
        for i, seg in enumerate(segments):
            if not seg.is_pause:
                path = str(work / f"{i:04d}.mp3")
                paths.append(path)
                g = groups.setdefault(seg.rate, ([], []))
                g[0].append(pronounce.apply(seg.text, words))   # subtitles keep seg.text
                g[1].append(path)
        total, done = len(paths), 0
        progress(0.02, f"Generating voice: 0/{total} parts")
        for rate, (texts, outs) in groups.items():
            s = settings if not rate else replace(settings, speed=max(-50, min(100, settings.speed + rate)))
            base_done = done
            engine.synthesize_many(
                texts, outs, s,
                lambda d, b=base_done: progress(0.02 + 0.83 * (b + d) / total,
                                                f"Generating voice: {b + d}/{total} parts"))
            done += len(texts)

        # 2) silences + timing
        progress(0.87, "Adding pauses and timing subtitles")
        parts, cues, t, k = [], [], 0.0, 0
        silence_cache: dict[float, Path] = {}
        for i, seg in enumerate(segments):
            if seg.is_pause:
                key = round(seg.pause, 2)
                if key not in silence_cache:
                    sp = work / f"silence_{len(silence_cache)}.mp3"
                    audio.make_silence(sp, key)
                    silence_cache[key] = sp
                p = silence_cache[key]
            else:
                p = Path(paths[k])
                k += 1
            length = audio.duration(p)
            if not seg.is_pause:
                cues += _cues(seg.text, t, length)
            parts.append(p)
            t += length

        # 3) stitch
        progress(0.93, "Stitching final MP3")
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        if preview:
            PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
            for old in sorted(PREVIEW_DIR.glob("preview_*.mp3"))[:-8]:  # keep only the last few
                old.unlink(missing_ok=True)
            base = PREVIEW_DIR / f"preview_{stamp}"
        else:
            folder = audio_dir or OUTPUT_DIR
            folder.mkdir(parents=True, exist_ok=True)
            base = folder / (exact_name or f"{_safe_name(name)}_{stamp}")
        mp3 = base.with_suffix(".mp3")
        if music is None:
            audio.concat(parts, mp3)
        else:
            voice_only = work / "voice_only.mp3"
            audio.concat(parts, voice_only)
            progress(0.96, f"Adding background music: {music.name}")
            audio.add_music(voice_only, music.path, mp3, music.volume, music.duck)

        srt = None
        seconds = audio.duration(mp3)
        if not preview:
            sdir = srt_dir or base.parent
            sdir.mkdir(parents=True, exist_ok=True)
            srt = sdir / (base.name + ".srt")
            _write_srt(cues, srt)
        progress(1.0, "Done")
        return Result(mp3, srt, seconds)
    finally:
        shutil.rmtree(work, ignore_errors=True)

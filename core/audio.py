"""MP3 helpers: silence, measuring length, stitching (bundled ffmpeg, no install needed)."""
from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg
from mutagen.mp3 import MP3

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SAMPLE_RATE = 24000
BITRATE = "128k"
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _run(args: list[str]) -> None:
    proc = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", *args],
                          capture_output=True, text=True, creationflags=_NO_WINDOW)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {proc.stderr.strip()[-500:]}")


def make_silence(path: Path, seconds: float) -> None:
    _run(["-f", "lavfi", "-i", f"anullsrc=r={SAMPLE_RATE}:cl=mono",
          "-t", f"{seconds:.3f}", "-c:a", "libmp3lame", "-b:a", BITRATE, str(path)])


def duration(path: Path) -> float:
    return float(MP3(str(path)).info.length)


def concat(parts: list[Path], out: Path) -> None:
    """Join mp3 parts into one clean mp3 (re-encoded so it plays everywhere)."""
    list_file = out.with_suffix(".concat.txt")
    lines = []
    for p in parts:
        safe = str(p.resolve()).replace("\\", "/").replace("'", "'\\''")
        lines.append(f"file '{safe}'")
    list_file.write_text("\n".join(lines), encoding="utf-8")
    try:
        _run(["-f", "concat", "-safe", "0", "-i", str(list_file),
              "-ar", str(SAMPLE_RATE), "-ac", "1",
              "-c:a", "libmp3lame", "-b:a", BITRATE, str(out)])
    finally:
        list_file.unlink(missing_ok=True)


def encode_pcm(samples, sample_rate: int, out: Path, filters: str = "") -> None:
    """Encode float32 mono samples to mp3, optionally through an ffmpeg audio filter."""
    import numpy as np
    data = np.asarray(samples, dtype="<f4").tobytes()
    args = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "f32le", "-ar", str(sample_rate), "-ac", "1", "-i", "pipe:0"]
    if filters:
        args += ["-af", filters]
    args += ["-ar", str(SAMPLE_RATE), "-c:a", "libmp3lame", "-b:a", BITRATE, str(out)]
    proc = subprocess.run(args, input=data, capture_output=True, creationflags=_NO_WINDOW)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {proc.stderr.decode(errors='ignore')[-500:]}")

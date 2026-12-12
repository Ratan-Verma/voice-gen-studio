"""Kokoro: free, offline neural voices (runs on CPU, no internet after first download)."""
from __future__ import annotations

import os
import threading
import urllib.request
from pathlib import Path
from typing import Callable

from core import audio
from core.voices import KOKORO, VoiceSettings

NAME = KOKORO
MODEL_DIR = Path(os.getenv("VOICEGEN_MODELS", Path.home() / ".voice-gen" / "models"))
BASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILES = {"kokoro-v1.0.onnx": 300_000_000, "voices-v1.0.bin": 25_000_000}  # min expected sizes

_model = None
_lock = threading.Lock()

try:
    from kokoro_onnx import Kokoro
except Exception:
    Kokoro = None


def _model_ready() -> bool:
    return all((MODEL_DIR / f).exists() and (MODEL_DIR / f).stat().st_size >= n
               for f, n in FILES.items())


def available() -> tuple[bool, str]:
    if Kokoro is None:
        return False, "kokoro-onnx not installed — run setup.bat."
    if not _model_ready():
        return True, "Ready — the model (~350 MB) downloads automatically on first use."
    return True, "Ready (offline)."


def download_model(progress: Callable[[str], None] | None = None) -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    for f, min_size in FILES.items():
        dest = MODEL_DIR / f
        if dest.exists() and dest.stat().st_size >= min_size:
            continue
        if progress:
            progress(f"Downloading Kokoro model: {f} (one-time)…")
        tmp = dest.with_suffix(dest.suffix + ".part")
        urllib.request.urlretrieve(BASE_URL + f, tmp)
        tmp.replace(dest)


def _get_model():
    global _model
    with _lock:
        if _model is None:
            if Kokoro is None:
                raise RuntimeError("kokoro-onnx not installed — run setup.bat.")
            download_model()
            _model = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
        return _model


def _filters(s: VoiceSettings) -> str:
    """Pitch shift (keeps speed) + volume, done with ffmpeg."""
    parts = []
    if s.pitch:
        base_f0 = 200.0 if s.voice.gender == "Female" else 120.0
        f = max(0.75, min(1.3, 1 + s.pitch / base_f0))
        parts.append(f"asetrate={audio.SAMPLE_RATE}*{f:.4f},aresample={audio.SAMPLE_RATE},atempo={1 / f:.4f}")
    vol = s.volume()
    if vol:
        parts.append(f"volume={max(0.2, 1 + vol / 100):.2f}")
    return ",".join(parts)


def synthesize_many(texts: list[str], paths: list[str], s: VoiceSettings,
                    progress: Callable[[int], None] | None = None) -> None:
    model = _get_model()
    speed = max(0.5, min(2.0, 1 + s.speed / 100))
    filters = _filters(s)
    for i, (text, path) in enumerate(zip(texts, paths), 1):
        with _lock:  # one generation at a time — keeps RAM use low
            samples, sr = model.create(text, voice=s.voice.id, speed=speed, lang=s.voice.lang)
        audio.encode_pcm(samples, sr, Path(path), filters)
        if progress:
            progress(i)


def describe(s: VoiceSettings) -> str:
    return (f"Kokoro · speed {s.speed:+d}% · pitch {s.pitch:+d}Hz · volume {s.volume():+d}% "
            f"(tone '{s.tone}' / '{s.delivery}' shape speed, pitch and volume).")

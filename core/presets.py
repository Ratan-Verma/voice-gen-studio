"""Automatic speed/pitch: recommended values + your own saved favourites."""
from __future__ import annotations

import json
from pathlib import Path

from core.voices import DELIVERY_PROSODY, INTENSITY_FACTOR, TONE_PROSODY, Voice

PRESET_FILE = Path(__file__).resolve().parent.parent / "my_presets.json"

SPEED_RANGE = (-50, 50)
PITCH_RANGE = (-20, 20)

# Starting point per accent + gender, before tone/style: (speed %, pitch Hz).
# Hindi female sounds most natural slightly faster with a lower pitch.
BASE = {
    ("Hindi", "Female"): (10, -4),
    ("Hindi", "Male"): (6, -2),
    ("English (India)", "Female"): (6, -3),
    ("English (India)", "Male"): (4, -1),
}


def _key(v: Voice, tone: str, delivery: str, intensity: str) -> str:
    return f"{v.engine}|{v.id}|{tone}|{delivery}|{intensity}"


def _load() -> dict:
    try:
        return json.loads(PRESET_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _clamp(x: float, lo_hi: tuple[int, int]) -> int:
    return int(round(max(lo_hi[0], min(lo_hi[1], x))))


def recommended(v: Voice, tone: str, delivery: str, intensity: str) -> tuple[int, int]:
    f = INTENSITY_FACTOR.get(intensity, 1.0)
    bs, bp = BASE.get((v.accent, v.gender), (0, 0))
    ts, tp, _ = TONE_PROSODY.get(tone, (0, 0, 0))
    ds, dp, _ = DELIVERY_PROSODY.get(delivery, (0, 0, 0))
    return (_clamp(bs + ts * f + ds, SPEED_RANGE), _clamp(bp + tp * f + dp, PITCH_RANGE))


def resolve(v: Voice, tone: str, delivery: str, intensity: str) -> tuple[int, int, bool]:
    """(speed, pitch, is_saved): your saved values if any, else recommended."""
    saved = _load().get(_key(v, tone, delivery, intensity))
    if saved:
        return int(saved["speed"]), int(saved["pitch"]), True
    s, p = recommended(v, tone, delivery, intensity)
    return s, p, False


def save(v: Voice, tone: str, delivery: str, intensity: str, speed: int, pitch: int) -> None:
    data = _load()
    data[_key(v, tone, delivery, intensity)] = {"speed": int(speed), "pitch": int(pitch)}
    PRESET_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def forget(v: Voice, tone: str, delivery: str, intensity: str) -> None:
    data = _load()
    if data.pop(_key(v, tone, delivery, intensity), None) is not None:
        PRESET_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

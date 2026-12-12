"""My Voices: named voice profiles (engine + voice + tone + style + speed + pitch).

Stored in my_voices.json in the project folder, so they travel with the folder.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from core import presets
from core.voices import VoiceSettings, find_voice

FILE = Path(__file__).resolve().parent.parent / "my_voices.json"

# Starter voices created the first time the app runs (users can edit or delete them).
# name -> engine key, voice id, tone, delivery, intensity
STARTERS = [
    ("YouTube Narrator", "kokoro", "am_michael", "Neutral", "Narration", "Medium"),
    ("Training Host", "kokoro", "af_heart", "Friendly", "Conversational", "Medium"),
    ("Reels Hook", "kokoro", "af_bella", "Excited", "Advertisement", "Strong"),
    ("Hindi Storyteller", "edge", "hi-IN-SwaraNeural", "Calm", "Storytelling", "Medium"),
    ("News Anchor (India)", "edge", "en-IN-PrabhatNeural", "Serious", "Newscast", "Medium"),
    ("Indian English Host", "edge", "en-IN-NeerjaNeural", "Friendly", "Conversational", "Medium"),
    ("Ad Voice", "edge", "en-US-JennyNeural", "Cheerful", "Advertisement", "Strong"),
    ("Calm Explainer", "kokoro", "bm_fable", "Calm", "Narration", "Soft"),
]


def _engine_name(key: str) -> str:
    from core.voices import EDGE, KOKORO
    return KOKORO if key == "kokoro" else EDGE


def _seed() -> dict:
    voices = []
    for name, eng, vid, tone, delivery, intensity in STARTERS:
        engine = _engine_name(eng)
        v = find_voice(engine, vid)
        if not v:
            continue
        s, p, _ = presets.resolve(v, tone, delivery, intensity)
        voices.append(make(name, engine, v.id, tone, delivery, intensity, s, p, starter=True))
    return {"default": "Training Host", "voices": voices}


def make(name, engine, voice_id, tone, delivery, intensity, speed, pitch, starter=False) -> dict:
    return {"name": name.strip(), "engine": engine, "voice_id": voice_id, "tone": tone,
            "delivery": delivery, "intensity": intensity, "speed": int(speed), "pitch": int(pitch),
            "starter": starter, "updated": datetime.now().isoformat(timespec="seconds")}


def load() -> dict:
    try:
        data = json.loads(FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("voices"), list):
            return data
    except (OSError, ValueError):
        pass
    data = _seed()
    _write(data)
    return data


def _write(data: dict) -> None:
    FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def names() -> list[str]:
    return [p["name"] for p in load()["voices"]]


def get(name: str) -> dict | None:
    key = (name or "").strip().lower()
    for p in load()["voices"]:
        if p["name"].lower() == key:
            return p
    return None


def default_name() -> str | None:
    data = load()
    d = data.get("default")
    if d and any(p["name"] == d for p in data["voices"]):
        return d
    return data["voices"][0]["name"] if data["voices"] else None


def upsert(profile: dict, make_default: bool = False) -> bool:
    """Save a profile. Returns True if it replaced an existing one with the same name."""
    data = load()
    replaced = False
    for i, p in enumerate(data["voices"]):
        if p["name"].lower() == profile["name"].lower():
            data["voices"][i] = profile
            replaced = True
            break
    if not replaced:
        data["voices"].append(profile)
    if make_default:
        data["default"] = profile["name"]
    _write(data)
    return replaced


def delete(name: str) -> None:
    data = load()
    data["voices"] = [p for p in data["voices"] if p["name"].lower() != name.lower()]
    if data.get("default", "").lower() == name.lower():
        data["default"] = data["voices"][0]["name"] if data["voices"] else None
    _write(data)


def set_default(name: str) -> None:
    data = load()
    data["default"] = name
    _write(data)


def voice_of(profile: dict):
    return find_voice(profile["engine"], profile["voice_id"])


def to_settings(profile: dict) -> VoiceSettings:
    v = voice_of(profile)
    if v is None:
        raise ValueError(f"The voice in '{profile['name']}' is no longer available.")
    return VoiceSettings(voice=v, tone=profile["tone"], delivery=profile["delivery"],
                         intensity=profile["intensity"], speed=int(profile["speed"]),
                         pitch=int(profile["pitch"]))


def restore_starters() -> int:
    """Add back any starter voices that were deleted. Returns how many were added."""
    data = load()
    have = {p["name"].lower() for p in data["voices"]}
    added = 0
    for p in _seed()["voices"]:
        if p["name"].lower() not in have:
            data["voices"].append(p)
            added += 1
    _write(data)
    return added

"""Optional settings block at the top of a script (written by an LLM using SCRIPT_GUIDE.md).

Either name one of your saved voices:   [voicegen] profile: Training Host [/voicegen]
or give the full settings:

[voicegen]
engine: Kokoro
accent: English (US)
gender: Female
voice: Heart
tone: Cheerful
delivery: Narration
intensity: Medium
speed: auto
pitch: auto
title: my_video
[/voicegen]
"""
from __future__ import annotations

import re

from core.voices import (DELIVERIES, EDGE, GENDERS, INTENSITIES, KOKORO, TONES,
                         accents_for)

BLOCK_RE = re.compile(r"\[\s*voicegen\s*\](.*?)\[\s*/\s*voicegen\s*\]", re.IGNORECASE | re.DOTALL)
# also tolerate a block wrapped in ``` fences by the LLM
FENCE_RE = re.compile(r"```[a-z]*\s*(\[\s*voicegen\s*\].*?\[\s*/\s*voicegen\s*\])\s*```",
                      re.IGNORECASE | re.DOTALL)


def has_block(script: str) -> bool:
    return bool(BLOCK_RE.search(script or ""))


def strip_block(script: str) -> str:
    script = FENCE_RE.sub("", script or "")
    return BLOCK_RE.sub("", script).strip()


def _pick(value: str, options: list[str]) -> str | None:
    v = value.strip().lower()
    for o in options:
        if o.lower() == v:
            return o
    for o in options:
        if v and (v in o.lower() or o.lower() in v):
            return o
    return None


def parse(script: str) -> dict:
    """Return the recognised settings (only valid values are kept)."""
    m = BLOCK_RE.search(script or "")
    if not m:
        return {}
    raw = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            raw[k.strip().lower()] = v.strip().strip("\"'")
    out: dict = {}
    eng = raw.get("engine", "").lower()
    if "kokoro" in eng:
        out["engine"] = KOKORO
    elif "edge" in eng:
        out["engine"] = EDGE
    engine = out.get("engine", EDGE)
    if "accent" in raw:
        a = _pick(raw["accent"], accents_for(engine))
        if a:
            out["accent"] = a
    for key, opts in (("gender", GENDERS), ("tone", TONES),
                      ("delivery", DELIVERIES), ("intensity", INTENSITIES)):
        if key in raw:
            val = _pick(raw[key], opts)
            if val:
                out[key] = val
    if raw.get("voice"):
        out["voice"] = raw["voice"]
    for key in ("speed", "pitch"):
        val = raw.get(key, "auto").replace("%", "").replace("hz", "").replace("Hz", "").strip()
        try:
            out[key] = int(float(val))
        except ValueError:
            pass  # "auto" -> recommended values
    if raw.get("profile"):
        out["profile"] = raw["profile"]  # name of one of the user's saved voices
    if raw.get("title"):
        out["title"] = raw["title"]
    return out

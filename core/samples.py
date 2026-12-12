"""Short 'hear this voice' clips, generated once per voice + settings and cached."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

from core.voices import Voice, VoiceSettings

SAMPLE_DIR = Path(os.getenv("VOICEGEN_MODELS", Path.home() / ".voice-gen" / "models")).parent / "samples"


def default_text(v: Voice) -> str:
    if v.accent == "Hindi":
        return f"नमस्ते, मैं {v.name} हूँ। यह मेरी आवाज़ का एक छोटा सा नमूना है।"
    return f"Hi, I'm {v.name}. This is a short sample of how I sound in your voiceovers."


def sample_path(engine_mod, settings: VoiceSettings, text: str = "") -> Path:
    v = settings.voice
    text = (text or "").strip()[:300] or default_text(v)
    key = "|".join(map(str, (v.engine, v.id, settings.speed, settings.pitch, settings.volume(), text)))
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    path = SAMPLE_DIR / f"{v.id}_{digest}.mp3"
    if not path.exists() or path.stat().st_size < 1000:
        tmp = path.with_name(path.stem + ".part.mp3")
        engine_mod.synthesize_many([text], [str(tmp)], settings)
        tmp.replace(path)
    return path

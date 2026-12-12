"""Voice catalogue (Edge + Kokoro), tones, delivery styles and voice settings."""
from __future__ import annotations

from dataclasses import dataclass

EDGE = "Edge (online, free)"
KOKORO = "Kokoro (offline, free)"
ENGINE_NAMES = [EDGE, KOKORO]

GENDERS = ["Male", "Female"]

TONES = ["Neutral", "Cheerful", "Friendly", "Excited", "Calm", "Serious",
         "Sad", "Hopeful", "Angry", "Whispering"]
DELIVERIES = ["Narration", "Conversational", "Newscast", "Advertisement", "Storytelling"]
INTENSITIES = ["Soft", "Medium", "Strong"]
INTENSITY_FACTOR = {"Soft": 0.5, "Medium": 1.0, "Strong": 1.6}

# How each tone/delivery shapes the voice: (speed %, pitch Hz, volume %)
TONE_PROSODY = {
    "Neutral":    (0, 0, 0),
    "Cheerful":   (6, 6, 5),
    "Friendly":   (2, 3, 0),
    "Excited":    (12, 8, 10),
    "Calm":       (-10, -3, -5),
    "Serious":    (-6, -5, 0),
    "Sad":        (-15, -7, -10),
    "Hopeful":    (2, 4, 0),
    "Angry":      (8, -2, 15),
    "Whispering": (-8, -4, -30),
}
DELIVERY_PROSODY = {
    "Narration":      (-3, 0, 0),
    "Conversational": (3, 1, 0),
    "Newscast":       (4, -1, 5),
    "Advertisement":  (8, 3, 8),
    "Storytelling":   (-8, 0, 0),
}


@dataclass(frozen=True)
class Voice:
    engine: str
    id: str
    name: str
    gender: str
    accent: str
    lang: str = ""          # Kokoro language code
    note: str = ""

    @property
    def label(self) -> str:
        extra = f" · {self.note}" if self.note else ""
        return f"{self.name} ({self.gender}, {self.accent}){extra}"

    @property
    def card(self) -> str:
        """Short label for the voice cards (accent + gender are already chosen)."""
        icon = "👩" if self.gender == "Female" else "👨"
        extra = f" · {self.note}" if self.note else ""
        return f"{icon} {self.name}{extra}"


def _e(id, name, gender, accent):
    return Voice(EDGE, id, name, gender, accent)


def _k(id, name, gender, accent, lang, note=""):
    return Voice(KOKORO, id, name, gender, accent, lang, note)


VOICES: list[Voice] = [
    # ---------------- Edge ----------------
    _e("en-US-AndrewNeural", "Andrew", "Male", "English (US)"),
    _e("en-US-BrianNeural", "Brian", "Male", "English (US)"),
    _e("en-US-GuyNeural", "Guy", "Male", "English (US)"),
    _e("en-US-ChristopherNeural", "Christopher", "Male", "English (US)"),
    _e("en-US-EricNeural", "Eric", "Male", "English (US)"),
    _e("en-US-AvaNeural", "Ava", "Female", "English (US)"),
    _e("en-US-EmmaNeural", "Emma", "Female", "English (US)"),
    _e("en-US-JennyNeural", "Jenny", "Female", "English (US)"),
    _e("en-US-AriaNeural", "Aria", "Female", "English (US)"),
    _e("en-US-MichelleNeural", "Michelle", "Female", "English (US)"),
    _e("en-GB-RyanNeural", "Ryan", "Male", "English (UK)"),
    _e("en-GB-ThomasNeural", "Thomas", "Male", "English (UK)"),
    _e("en-GB-SoniaNeural", "Sonia", "Female", "English (UK)"),
    _e("en-GB-LibbyNeural", "Libby", "Female", "English (UK)"),
    _e("en-IN-PrabhatNeural", "Prabhat", "Male", "English (India)"),
    _e("en-IN-NeerjaNeural", "Neerja", "Female", "English (India)"),
    _e("hi-IN-MadhurNeural", "Madhur", "Male", "Hindi"),
    _e("hi-IN-SwaraNeural", "Swara", "Female", "Hindi"),
    # ---------------- Kokoro ----------------
    _k("af_heart", "Heart", "Female", "English (US)", "en-us", "best overall"),
    _k("af_bella", "Bella", "Female", "English (US)", "en-us", "energetic"),
    _k("af_nicole", "Nicole", "Female", "English (US)", "en-us", "soft / ASMR"),
    _k("af_aoede", "Aoede", "Female", "English (US)", "en-us"),
    _k("af_kore", "Kore", "Female", "English (US)", "en-us"),
    _k("af_sarah", "Sarah", "Female", "English (US)", "en-us"),
    _k("af_nova", "Nova", "Female", "English (US)", "en-us"),
    _k("af_sky", "Sky", "Female", "English (US)", "en-us"),
    _k("am_michael", "Michael", "Male", "English (US)", "en-us", "deep narrator"),
    _k("am_fenrir", "Fenrir", "Male", "English (US)", "en-us"),
    _k("am_puck", "Puck", "Male", "English (US)", "en-us", "lively"),
    _k("am_adam", "Adam", "Male", "English (US)", "en-us"),
    _k("am_echo", "Echo", "Male", "English (US)", "en-us"),
    _k("am_eric", "Eric", "Male", "English (US)", "en-us"),
    _k("am_liam", "Liam", "Male", "English (US)", "en-us"),
    _k("am_onyx", "Onyx", "Male", "English (US)", "en-us"),
    _k("bf_emma", "Emma", "Female", "English (UK)", "en-gb"),
    _k("bf_isabella", "Isabella", "Female", "English (UK)", "en-gb"),
    _k("bf_alice", "Alice", "Female", "English (UK)", "en-gb"),
    _k("bf_lily", "Lily", "Female", "English (UK)", "en-gb"),
    _k("bm_george", "George", "Male", "English (UK)", "en-gb", "deep"),
    _k("bm_fable", "Fable", "Male", "English (UK)", "en-gb", "storyteller"),
    _k("bm_lewis", "Lewis", "Male", "English (UK)", "en-gb"),
    _k("bm_daniel", "Daniel", "Male", "English (UK)", "en-gb"),
    _k("hf_alpha", "Alpha", "Female", "Hindi", "hi"),
    _k("hf_beta", "Beta", "Female", "Hindi", "hi"),
    _k("hm_omega", "Omega", "Male", "Hindi", "hi"),
    _k("hm_psi", "Psi", "Male", "Hindi", "hi"),
]


def accents_for(engine: str) -> list[str]:
    seen = []
    for v in VOICES:
        if v.engine == engine and v.accent not in seen:
            seen.append(v.accent)
    return seen


def voices_for(engine: str, accent: str, gender: str) -> list[Voice]:
    return [v for v in VOICES if v.engine == engine and v.accent == accent and v.gender == gender]


def voice_by_label(engine: str, label: str) -> Voice:
    for v in VOICES:
        if v.engine == engine and (v.label == label or v.card == label):
            return v
    raise ValueError(f"Unknown voice: {label}")


def find_voice(engine: str, name_or_id: str, accent: str = "", gender: str = "") -> Voice | None:
    """Loose lookup used by quick presets and the settings block (by name or id)."""
    key = (name_or_id or "").strip().lower()
    for v in VOICES:
        if v.engine != engine or (accent and v.accent != accent) or (gender and v.gender != gender):
            continue
        if key in (v.name.lower(), v.id.lower(), v.card.lower(), v.label.lower()):
            return v
    return None


@dataclass
class VoiceSettings:
    voice: Voice
    tone: str = "Neutral"
    delivery: str = "Narration"
    intensity: str = "Medium"
    speed: int = 0      # final speed, percent (what the slider shows)
    pitch: int = 0      # final pitch shift, Hz (what the slider shows)

    def volume(self) -> int:
        """Volume isn't a slider — it follows the tone (e.g. whispering is quieter)."""
        f = INTENSITY_FACTOR.get(self.intensity, 1.0)
        v = TONE_PROSODY.get(self.tone, (0, 0, 0))[2] * f
        v += DELIVERY_PROSODY.get(self.delivery, (0, 0, 0))[2]
        return int(round(max(-60, min(40, v))))

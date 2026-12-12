"""Script parsing: pause tags, sentence splitting, chunking, duration estimates."""
from __future__ import annotations

import re
from dataclasses import dataclass

WORDS_PER_MINUTE = 160         # typical voiceover pace at speed 0%
MAX_CHUNK_CHARS = 220           # one synthesis request = 1-3 short sentences
PARAGRAPH_PAUSE = 0.6           # seconds of silence added at blank lines

BREATH_PAUSE = 0.35            # [breath]
EMPHASIS_PAUSE = 0.2           # short beat before [emphasis]
SLOW_RATE = -15                # [slow]...[/slow]: speed change in percent
EMPHASIS_RATE = -12            # [emphasis]...[/emphasis]: a bit slower, after a short beat

PAUSE_RE = re.compile(r"\[\s*pause\s+(\d+(?:\.\d+)?)\s*(ms|s)?\s*\]", re.IGNORECASE)
# every tag the app understands (pause, breath, slow, emphasis)
TAG_RE = re.compile(r"\[\s*(?:pause\s+(\d+(?:\.\d+)?)\s*(ms|s)?|(breath)|(/?)\s*(slow|emphasis|emph))\s*\]",
                    re.IGNORECASE)
SENTENCE_RE = re.compile(r"(?<=[.!?।])[\"'”’)\]]*\s+")
HAS_SPEAKABLE = re.compile(r"\w", re.UNICODE)


@dataclass
class Segment:
    """Either a piece of text to speak or a silence."""
    text: str = ""
    pause: float = 0.0
    rate: int = 0          # extra speed in percent for this part ([slow], [emphasis])

    @property
    def is_pause(self) -> bool:
        return not self.text


def clean_transcript(script: str) -> str:
    """Script without pause tags, tidy whitespace — used for the .txt transcript."""
    text = TAG_RE.sub("", script)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    out, blank = [], False
    for ln in lines:
        if ln:
            out.append(ln)
            blank = False
        elif not blank and out:
            out.append("")
            blank = True
    return "\n".join(out).strip() + "\n"


def strip_tags(script: str) -> str:
    """Script text without any of the app's tags (what the subtitles show)."""
    return TAG_RE.sub(" ", script)


def word_count(script: str) -> int:
    return len(strip_tags(script).split())


def total_pause_seconds(script: str) -> float:
    total = 0.0
    for m in TAG_RE.finditer(script):
        if m.group(1):
            total += _pause_value(m)
        elif m.group(3):
            total += BREATH_PAUSE
        elif m.group(5) and not m.group(4) and m.group(5).lower().startswith("emph"):
            total += EMPHASIS_PAUSE
    paragraphs = [p for p in re.split(r"\n\s*\n", script) if p.strip()]
    total += max(0, len(paragraphs) - 1) * PARAGRAPH_PAUSE
    return total


def estimate_seconds(script: str, speed_pct: int = 0) -> float:
    words = word_count(script)
    wpm = WORDS_PER_MINUTE * (1 + speed_pct / 100)
    return words / max(wpm, 1) * 60 + total_pause_seconds(script)


def _pause_value(m: re.Match) -> float:
    value = float(m.group(1))
    unit = (m.group(2) or "s").lower()
    return value / 1000 if unit == "ms" else value


def _split_sentences(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    return [s.strip() for s in SENTENCE_RE.split(text) if s.strip()]


def _split_long(sentence: str, limit: int) -> list[str]:
    """Break a very long sentence at commas/semicolons, then at spaces."""
    if len(sentence) <= limit:
        return [sentence]
    parts, cur = [], ""
    for piece in re.split(r"(?<=[,;:—–])\s+", sentence):
        if len(piece) > limit:
            words, piece_parts, buf = piece.split(" "), [], ""
            for w in words:
                if buf and len(buf) + 1 + len(w) > limit:
                    piece_parts.append(buf)
                    buf = w
                else:
                    buf = f"{buf} {w}".strip()
            if buf:
                piece_parts.append(buf)
        else:
            piece_parts = [piece]
        for p in piece_parts:
            if cur and len(cur) + 1 + len(p) > limit:
                parts.append(cur)
                cur = p
            else:
                cur = f"{cur} {p}".strip()
    if cur:
        parts.append(cur)
    return parts


def _chunk(text: str, limit: int) -> list[str]:
    chunks, cur = [], ""
    for sent in _split_sentences(text):
        for piece in _split_long(sent, limit):
            if cur and len(cur) + 1 + len(piece) > limit:
                chunks.append(cur)
                cur = piece
            else:
                cur = f"{cur} {piece}".strip()
    if cur:
        chunks.append(cur)
    return [c for c in chunks if HAS_SPEAKABLE.search(c)]


def build_segments(script: str, limit: int = MAX_CHUNK_CHARS) -> list[Segment]:
    """Turn a script into an ordered list of speech chunks and pauses.

    Tags: [pause 2s] / [pause 500ms], [breath], [slow]...[/slow], [emphasis]...[/emphasis].
    A blank line adds a short pause between paragraphs.
    """
    segments: list[Segment] = []
    paragraphs = [p for p in re.split(r"\n\s*\n", script.strip()) if p.strip()]
    slow = emph = False
    for pi, para in enumerate(paragraphs):
        if pi > 0:
            segments.append(Segment(pause=PARAGRAPH_PAUSE))
        pos = 0
        for m in TAG_RE.finditer(para):
            rate = (SLOW_RATE if slow else 0) + (EMPHASIS_RATE if emph else 0)
            segments += [Segment(text=c, rate=rate) for c in _chunk(para[pos:m.start()], limit)]
            if m.group(1):
                segments.append(Segment(pause=_pause_value(m)))
            elif m.group(3):
                segments.append(Segment(pause=BREATH_PAUSE))
            else:
                closing, name = bool(m.group(4)), m.group(5).lower()
                if name == "slow":
                    slow = not closing
                else:
                    emph = not closing
                    if not closing:
                        segments.append(Segment(pause=EMPHASIS_PAUSE))
            pos = m.end()
        rate = (SLOW_RATE if slow else 0) + (EMPHASIS_RATE if emph else 0)
        segments += [Segment(text=c, rate=rate) for c in _chunk(para[pos:], limit)]

    # merge adjacent pauses
    merged: list[Segment] = []
    for seg in segments:
        if seg.is_pause and merged and merged[-1].is_pause:
            merged[-1].pause += seg.pause
        else:
            merged.append(seg)
    while merged and merged[0].is_pause:
        merged.pop(0)
    while merged and merged[-1].is_pause:
        merged.pop()
    return merged


def format_duration(seconds: float) -> str:
    seconds = int(round(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"

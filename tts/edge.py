"""Free Microsoft Edge neural voices (no API key, needs internet)."""
from __future__ import annotations

import asyncio
from typing import Callable

import edge_tts

from core.voices import EDGE, VoiceSettings

NAME = EDGE
CONCURRENCY = 4
RETRIES = 3


def available() -> tuple[bool, str]:
    return True, "Ready (needs internet)."


def _fmt(n: int, unit: str) -> str:
    return f"{'+' if n >= 0 else ''}{n}{unit}"


async def _one(text: str, path: str, s: VoiceSettings, sem: asyncio.Semaphore) -> None:
    rate, pitch, volume = s.speed, s.pitch, s.volume()
    async with sem:
        last = None
        for attempt in range(RETRIES):
            try:
                com = edge_tts.Communicate(
                    text, s.voice.id,
                    rate=_fmt(rate, "%"), pitch=_fmt(pitch, "Hz"), volume=_fmt(volume, "%"),
                )
                await com.save(path)
                return
            except Exception as e:  # network hiccups, throttling
                last = e
                await asyncio.sleep(1.5 * (attempt + 1))
        raise RuntimeError(f"Edge TTS failed for: {text[:60]!r}… ({last})")


def synthesize_many(texts: list[str], paths: list[str], s: VoiceSettings,
                    progress: Callable[[int], None] | None = None) -> None:
    async def run():
        sem = asyncio.Semaphore(CONCURRENCY)
        done = 0

        async def wrapped(t, p):
            nonlocal done
            await _one(t, p, s, sem)
            done += 1
            if progress:
                progress(done)

        await asyncio.gather(*(wrapped(t, p) for t, p in zip(texts, paths)))

    asyncio.run(run())


def describe(s: VoiceSettings) -> str:
    return (f"Edge · speed {s.speed:+d}% · pitch {s.pitch:+d}Hz · volume {s.volume():+d}% "
            f"(tone '{s.tone}' / '{s.delivery}' shape speed, pitch and volume).")

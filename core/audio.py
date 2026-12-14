"""MP3 helpers: silence, measuring length, stitching (bundled ffmpeg, no install needed)."""
from __future__ import annotations

import re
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


MUSIC_RATE = 44100
MUSIC_BITRATE = "192k"
MUSIC_TAIL = 1.5            # seconds the music keeps playing after the last word


LOOP_BLEND = 1.0            # seconds of crossfade where a short track repeats
_FMT = f"aresample={MUSIC_RATE},aformat=sample_fmts=fltp:channel_layouts=stereo"


def media_duration(path: Path) -> float:
    """Length of any audio file ffmpeg can read (mp3, wav, m4a, ogg, flac…)."""
    proc = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True,
                          creationflags=_NO_WINDOW)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", proc.stderr)
    if not m:
        raise RuntimeError(f"Could not read the music file '{path.name}'.")
    h, mnt, sec = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(sec)


def _loop_unit(music: Path, track_len: float, out: Path) -> float:
    """Make a version of the track whose end flows into its start, so repeats have no jump.

    The last LOOP_BLEND seconds are crossfaded with the first LOOP_BLEND seconds; playing the
    result back to back is seamless. Returns its length.
    """
    x = min(LOOP_BLEND, track_len / 4)
    graph = (f"[0:a]{_FMT},asplit=3[a][b][c];"
             f"[a]atrim={track_len - x:.3f}:{track_len:.3f},asetpts=PTS-STARTPTS,afade=t=out:d={x:.3f}[tail];"
             f"[b]atrim=0:{x:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={x:.3f}[head];"
             "[tail][head]amix=inputs=2:normalize=0[blend];"
             f"[c]atrim={x:.3f}:{track_len - x:.3f},asetpts=PTS-STARTPTS[mid];"
             "[blend][mid]concat=n=2:v=0:a=1[out]")
    _run(["-i", str(music), "-filter_complex", graph, "-map", "[out]", "-c:a", "pcm_s16le", str(out)])
    return track_len - x


def add_music(voice: Path, music: Path, out: Path, volume_pct: int = 15, duck: bool = True) -> None:
    """Mix background music under a finished voiceover.

    Track shorter than the voiceover: it repeats as often as needed, each repeat blended into
    the next so there is no audible jump. Track longer: it is cut to the voiceover's length.
    Either way it fades in at the start and out at the end, and (duck=True) dips automatically
    while the voice is speaking. The voice keeps its timing, so subtitles stay in sync.
    """
    length = duration(voice) + MUSIC_TAIL
    gain = max(0.0, min(1.0, volume_pct / 100))
    fade_in = min(1.5, length / 4)
    fade_out = min(3.0, length / 3)
    fmt = _FMT
    track_len = media_duration(music)
    if track_len < length and track_len >= 4 * 0.2:
        unit = out.with_name(out.stem + ".loop.wav")
        _loop_unit(music, track_len, unit)
        try:
            return _mix(voice, unit, out, length, gain, fade_in, fade_out, fmt, duck)
        finally:
            unit.unlink(missing_ok=True)
    return _mix(voice, music, out, length, gain, fade_in, fade_out, fmt, duck)


def _mix(voice, music, out, length, gain, fade_in, fade_out, fmt, duck) -> None:
    music_chain = (f"[1:a]{fmt},atrim=0:{length:.3f},asetpts=N/SR/TB,volume={gain:.3f},"
                   f"afade=t=in:st=0:d={fade_in:.2f},afade=t=out:st={length - fade_out:.3f}:d={fade_out:.2f}[m]")
    voice_chain = f"[0:a]{fmt},apad=whole_dur={length:.3f}"
    if duck:
        graph = (f"{music_chain};{voice_chain},asplit=2[v][key];"
                 "[m][key]sidechaincompress=threshold=0.02:ratio=8:attack=20:release=450[md];"
                 "[v][md]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.97[out]")
    else:
        graph = (f"{music_chain};{voice_chain}[v];"
                 "[v][m]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.97[out]")
    _run(["-i", str(voice), "-stream_loop", "-1", "-i", str(music), "-filter_complex", graph,
          "-map", "[out]", "-t", f"{length:.3f}", "-ar", str(MUSIC_RATE),
          "-c:a", "libmp3lame", "-b:a", MUSIC_BITRATE, str(out)])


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

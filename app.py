"""Voice Gen Studio: paste a script, pick one of your voices, get an MP3 voiceover + SRT subtitles.

Run:  python app.py          (this PC only)
      python app.py --lan    (other PCs on the same Wi-Fi can open it)
"""
from __future__ import annotations

import argparse
import os
import re
from datetime import datetime
import socket
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

import gradio as gr  # noqa: E402

from core import history, presets, profiles, projects, pronounce, samples, scriptmeta  # noqa: E402
from core import music as bgm  # noqa: E402
from core.pipeline import OUTPUT_DIR, PREVIEW_DIR, generate  # noqa: E402
from core.text import estimate_seconds, format_duration, word_count  # noqa: E402
from core.voices import (DELIVERIES, EDGE, ENGINE_NAMES, GENDERS, INTENSITIES,  # noqa: E402
                         KOKORO, TONES, accents_for, find_voice, voices_for)
from tts import ENGINES  # noqa: E402
from ui.content import SAMPLES  # noqa: E402
from ui.logo import favicon_file, logo_svg  # noqa: E402
from ui.style import CSS, INSERT_PAUSE_JS, ON_LOAD_JS, THEME, TOGGLE_THEME_JS  # noqa: E402

MIN_SEC, MAX_SEC = 60, 600  # target: 1–10 minutes
GUIDE_FILE = ROOT / "SCRIPT_GUIDE.md"
SAMPLE_PROMPT = "Load a sample script…"
LAN_MODE = {"on": False, "port": 7860}
FROM_SCRIPT = "From script"

EMPTY_RESULT = ("<div class='result-head'><span class='tally idle'></span><h2>Nothing generated yet</h2></div>"
                "<p class='result-meta'>Press <b>Generate</b> or <span class='kbd'><kbd>Ctrl</kbd> + <kbd>Enter</kbd>"
                "</span>. The voiceover plays here, with the MP3 and SRT ready to download.</p>")


# ================================================================ small helpers
def lan_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def head(num, title, sub=""):
    n = f"<span class='n' aria-hidden='true'>{num}</span>" if num else ""
    sub = f"<span class='help'>{sub}</span>" if sub else ""
    return gr.HTML(f"<div class='head'>{n}<h2>{title}</h2>{sub}</div>")


def topbar_html():
    lamps = []
    for name, mod in ENGINES.items():
        ok, _ = mod.available()
        short = name.split(" (")[0]
        kind = "online" if name == EDGE else "offline"
        lamps.append(f"<span class='status'><span class='lamp{'' if ok else ' off'}'></span>{short} "
                     f"<small>{kind if ok else 'not ready'}</small></span>")
    return f"""
<div class='bar'>
  <div class='brand'>{logo_svg(48)}
    <div><h1>Voice Gen Studio</h1>
    <p>Turn a script into a natural voiceover with subtitles. Free, and it runs on your PC.</p></div>
  </div>
  <div class='status-row' aria-label='Engine status'>{''.join(lamps)}</div>
</div>"""


SEGMENTS = 20


def stats_html(script, profile_name=None):
    has_block = scriptmeta.has_block(script or "")
    body = scriptmeta.strip_block(script or "")
    words = word_count(body)
    scale = ("<div class='meter-scale'><span>0:00</span><span>2:30</span><span>5:00</span>"
             "<span>7:30</span><span>10:00</span></div>")
    if not words:
        leds = "<i></i>" * SEGMENTS
        return (f"<div class='meter-top'><span class='big'>0:00</span>"
                f"<span class='state idle'>Paste or type a script</span></div>"
                f"<div class='meter' aria-hidden='true'>{leds}</div>{scale}")
    p = profiles.get(profile_name) if profile_name else None
    sec = estimate_seconds(body, int(p["speed"]) if p else 0)
    lit = max(1, min(SEGMENTS, round(sec / MAX_SEC * SEGMENTS)))
    if sec > MAX_SEC:
        cls, msg = "over", f"Over 10 minutes: cut about {int((sec - MAX_SEC) / 60 * 160) + 1} words"
    elif sec > MAX_SEC * 0.85:
        cls, msg = "warn", "Close to the 10 minute limit"
    elif sec < MIN_SEC:
        cls, msg = "ok", "Short clip, under a minute"
    else:
        cls, msg = "ok", "Good length"
    leds = []
    for i in range(SEGMENTS):
        zone = "over" if sec > MAX_SEC else ("warn" if i >= 17 else "")
        leds.append(f"<i class='on {zone}'></i>" if i < lit else "<i></i>")
    hint = ("<div class='hint'>This script starts with its own <code>[voicegen]</code> settings. "
            "Click <b>Use script's voice</b> to apply them.</div>" if has_block else "")
    return (f"<div class='meter-top'><span class='big'>≈ {format_duration(sec)}<small>{words} words</small></span>"
            f"<span class='state {cls}'>{msg}</span></div>"
            f"<div class='meter' role='img' aria-label='Estimated length {format_duration(sec)} of 10 minutes'>"
            f"{''.join(leds)}</div>{scale}{hint}")


def profile_html(name):
    p = profiles.get(name) if name else None
    if not p:
        return "<p class='note'>No voice selected. Create one in <b>Voice Lab</b>.</p>"
    v = profiles.voice_of(p)
    if v is None:
        return "<div class='alert'>This voice's speaker is no longer available. Edit it in <b>Voice Lab</b>.</div>"
    tag = "<span class='tag'>Default</span>" if profiles.default_name() == p["name"] else ""
    cells = [("Tone", p["tone"]), ("Style", p["delivery"]), ("Intensity", p["intensity"]),
             ("Speed", f"{int(p['speed']):+d}%"), ("Pitch", f"{int(p['pitch']):+d} Hz")]
    strip = "".join(f"<div><dt>{k}</dt><dd>{val}</dd></div>" for k, val in cells)
    return (f"<div class='voice-id'><div><strong>{v.name}</strong>{tag}</div>"
            f"<span>{v.gender} voice, {v.accent}, {v.engine.split(' (')[0]}</span></div>"
            f"<dl class='strip'>{strip}</dl>")


def result_html(res, profile_name, s, preview, music=None):
    v = s.voice
    title = "Preview ready" if preview else "Voiceover ready"
    where = ("Previews are temporary and stay out of your outputs folder." if preview
             else "Saved to the outputs folder as MP3 + SRT.")
    return (f"<div class='result-head'><span class='tally{' preview' if preview else ''}'></span>"
            f"<h2>{title}</h2></div>"
            f"<p class='result-meta'><b>{format_duration(res.seconds)}</b> long, voiced by <b>{profile_name}</b> "
            f"({v.name}, {s.tone.lower()}, {s.delivery.lower()})"
            f"{f', with <b>{music.name}</b> as background music' if music else ''}. {where}</p>")


def profile_choices():
    return profiles.names()


# ================================================================ voice lab helpers
def _cards(engine, accent, gender):
    return [(f"{v.name} ({v.note})" if v.note else v.name, v.card) for v in voices_for(engine, accent, gender)]


def _voice(engine, accent, gender, card):
    for v in voices_for(engine, accent, gender):
        if v.card == card:
            return v
    return None


def _engine_hint(engine):
    if engine == KOKORO:
        return ("<p class='note'><b>Offline.</b> Runs on your processor. On a slow laptop it takes about "
                "as long as the audio itself.</p>")
    return "<p class='note'><b>Online.</b> Very fast: 10 minutes of audio in about a minute.</p>"


def _note(v, tone, delivery, intensity, source=""):
    rs, rp = presets.recommended(v, tone, delivery, intensity)
    first = f"Loaded {source}." if source else "Speed and pitch are set automatically for this voice and tone."
    return (f"<p class='note'>{first} Recommended: speed <b>{rs:+d}%</b>, pitch <b>{rp:+d} Hz</b>. "
            f"Move the sliders to fine-tune.</p>")


def lab_state(engine, accent, gender, voice_key, tone, delivery, intensity,
              speed=None, pitch=None, source=""):
    """All Voice Lab controls, in LAB_OUT order."""
    engine = engine if engine in ENGINES else EDGE
    v = None
    if voice_key:
        v = find_voice(engine, voice_key, accent, gender) or find_voice(engine, voice_key)
    if v:
        accent, gender = v.accent, v.gender
    accents = accents_for(engine)
    accent = accent if accent in accents else accents[0]
    gender = gender if gender in GENDERS else "Female"
    vs = voices_for(engine, accent, gender) or voices_for(engine, accent, "Male")
    if v is None or v not in vs:
        v = vs[0]
        gender = v.gender
    tone = tone if tone in TONES else "Neutral"
    delivery = delivery if delivery in DELIVERIES else "Narration"
    intensity = intensity if intensity in INTENSITIES else "Medium"
    s, p, _ = presets.resolve(v, tone, delivery, intensity)
    s = s if speed is None else int(speed)
    p = p if pitch is None else int(pitch)
    return [engine, gr.update(choices=accents, value=accent), gender,
            gr.update(choices=_cards(engine, accent, gender), value=v.card),
            tone, delivery, intensity, s, p, _note(v, tone, delivery, intensity, source), _engine_hint(engine)]


def lab_from_profile(name):
    p = profiles.get(name)
    if not p:
        raise gr.Error("Pick a voice first.")
    return lab_state(p["engine"], "", "", p["voice_id"], p["tone"], p["delivery"], p["intensity"],
                     p["speed"], p["pitch"], source=f"from <b>{p['name']}</b>")


# ================================================================ studio events
def on_profile(name, script):
    return profile_html(name), stats_html(script, name)


def on_hear_profile(name, progress=gr.Progress()):
    p = profiles.get(name)
    if not p:
        raise gr.Error("Pick a voice first.")
    eng = ENGINES[p["engine"]]
    try:
        if hasattr(eng, "download_model"):
            eng.download_model(lambda m: progress(0.1, desc=m))
        progress(0.5, desc=f"Preparing a sample of {p['name']}…")
        return gr.update(value=str(samples.sample_path(eng, profiles.to_settings(p))), visible=True)
    except Exception as e:
        raise gr.Error(f"Could not make the sample: {e}")


def on_use_script_voice(script, file_name):
    cfg = scriptmeta.parse(script or "")
    if not cfg:
        raise gr.Error("No [voicegen] settings block found at the top of the script.")
    title = cfg.get("title") or file_name
    if cfg.get("profile"):
        p = profiles.get(cfg["profile"])
        if not p:
            raise gr.Error(f"The script asks for the voice '{cfg['profile']}', but you have no voice "
                           f"with that name. Create it in Voice Lab.")
        gr.Info(f"Using your voice: {p['name']}")
        name = p["name"]
    else:
        state = lab_state(cfg.get("engine", EDGE), cfg.get("accent", ""), cfg.get("gender", ""),
                          cfg.get("voice"), cfg.get("tone"), cfg.get("delivery"), cfg.get("intensity"),
                          cfg.get("speed"), cfg.get("pitch"))
        engine, gender = state[0], state[2]
        accent, card = state[1]["value"], state[3]["value"]
        v = _voice(engine, accent, gender, card)
        profiles.upsert(profiles.make(FROM_SCRIPT, engine, v.id, state[4], state[5], state[6],
                                      state[7], state[8]))
        gr.Info("Voice settings from the script are applied (saved as 'From script').")
        name = FROM_SCRIPT
    return (gr.update(choices=profile_choices(), value=name), profile_html(name), title,
            gr.update(choices=profile_choices()))


def read_text_file(file) -> str:
    data = Path(file).read_bytes()
    for enc in ("utf-8-sig", "utf-16", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def on_upload(file):
    return read_text_file(file) if file else gr.update()


def _music(track, volume, duck):
    try:
        return bgm.pick(track, volume, duck)
    except ValueError as e:
        raise gr.Error(str(e))


def run(script, profile_name, file_name, preview, track=None, volume=None, duck=None, progress=gr.Progress()):
    cfg = scriptmeta.parse(script or "")
    music = _music(track, volume, duck)
    body = scriptmeta.strip_block(script or "")
    if not body.strip():
        raise gr.Error("The script is empty.")
    p = profiles.get(profile_name)
    if not p:
        raise gr.Error("Pick a voice, or create one in Voice Lab.")
    try:
        s = profiles.to_settings(p)
    except ValueError as e:
        raise gr.Error(str(e))
    if not preview and estimate_seconds(body, s.speed) > MAX_SEC * 1.15:
        raise gr.Error("Script is well over 10 minutes. Please shorten it.")
    eng = ENGINES[p["engine"]]
    ok, msg = eng.available()
    if not ok:
        raise gr.Error(f"{p['engine']}: {msg}")
    try:
        if hasattr(eng, "download_model"):
            eng.download_model(lambda m: progress(0.01, desc=m))
        res = generate(body, s, eng, name=file_name or cfg.get("title", ""), preview=preview,
                       progress=lambda f, m: progress(f, desc=m), music=music)
    except gr.Error:
        raise
    except Exception as e:
        raise gr.Error(f"Generation failed: {e}")
    if not preview:
        history.add({"name": res.mp3.stem, "mp3": str(res.mp3), "seconds": round(res.seconds, 2),
                     "created": datetime.now().isoformat(timespec="seconds"),
                     "profile": p["name"], "engine": p["engine"], "voice_name": s.voice.name,
                     "tone": s.tone, "delivery": s.delivery, "speed": s.speed, "pitch": s.pitch,
                     "music": music.name if music else "", "script": body})
        gr.Info(f"Voiceover ready: {format_duration(res.seconds)} long.")
    files = [str(x) for x in (res.mp3, res.srt) if x]
    current = {"mp3": str(res.mp3), "preview": preview}
    label = "Delete this preview" if preview else "Delete this voiceover"
    return (str(res.mp3), files, result_html(res, p["name"], s, preview, music), current,
            gr.update(visible=True, value=label), gr.update(visible=False))


def run_preview(script, profile_name, file_name, track, volume, duck, progress=gr.Progress()):
    return run(script, profile_name, file_name, True, track, volume, duck, progress)


def run_full(script, profile_name, file_name, track, volume, duck, progress=gr.Progress()):
    return run(script, profile_name, file_name, False, track, volume, duck, progress)


# ================================================================ background music
def on_music_track(track):
    return gr.update(visible=bool(track) and track != bgm.NONE)


def on_music_add(file):
    """Copy an uploaded track into the music folder and select it (the other tab's list updates too)."""
    if not file:
        return gr.update(), gr.update(), gr.update()
    try:
        name = bgm.add(file)
    except ValueError as e:
        raise gr.Error(str(e))
    gr.Info(f"Added '{name}' to your music.")
    return (gr.update(choices=bgm.choices(), value=name), gr.update(choices=bgm.choices()),
            gr.update(visible=True))


def music_lists():
    return gr.update(choices=bgm.choices()), gr.update(choices=bgm.choices())


def music_sheet():
    """The 'Background music' panel, used on the Studio and Batch tabs."""
    with gr.Column(elem_classes="sheet"):
        head(None, "Background music", "Optional. Plays softly under the voice.")
        with gr.Row(equal_height=True, elem_classes="music-row"):
            track = gr.Dropdown(bgm.choices(), value=bgm.NONE, show_label=False, label="Music track",
                                container=False, scale=3, min_width=0)
            add = gr.UploadButton("Add music", file_types=list(bgm.EXTENSIONS), file_count="single",
                                  elem_classes="ic ic-music", scale=2, min_width=0)
        with gr.Column(visible=False, elem_classes="music-opts") as opts:
            volume = gr.Slider(*bgm.VOLUME_RANGE, value=bgm.DEFAULT_VOLUME, step=1, label="Music volume (%)")
            duck = gr.Checkbox(value=True, label="Lower the music while the voice speaks")
    return track, add, volume, duck, opts


def on_delete_current(current):
    if not current:
        raise gr.Error("Nothing to delete.")
    history.delete_files(current["mp3"])
    gr.Info("Preview deleted." if current.get("preview") else "Voiceover deleted (MP3 + SRT).")
    return None, None, EMPTY_RESULT, None, gr.update(visible=False), gr.update(visible=False)


# ================================================================ batch events
SPLIT_RE = re.compile(r"^\s*-{3,}\s*$", re.MULTILINE)
SAVE_DEFAULT, SAVE_PROJECT = "Outputs folder", "Project folder"
QUEUE_COLS = ["No.", "From", "Words", "About", "Voice"]
RESULT_COLS = ["No.", "File", "Length", "Status"]
BATCH_EMPTY = ("<div class='result-head'><span class='tally idle'></span><h2>No batch run yet</h2></div>"
               "<p class='result-meta'>Add scripts, pick a voice and where to save, then press "
               "<b>Generate all</b>. Each script becomes its own MP3 and SRT.</p>")


def _natural_key(name: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", name)]


def batch_collect(files, pasted) -> list[dict]:
    items = []
    for f in sorted(files or [], key=lambda f: _natural_key(Path(f).name)):
        text = read_text_file(f)
        if scriptmeta.strip_block(text).strip():
            items.append({"source": Path(f).name, "script": text})
    parts = [p for p in SPLIT_RE.split(pasted or "") if scriptmeta.strip_block(p).strip()]
    for i, part in enumerate(parts, 1):
        items.append({"source": f"Pasted script {i}", "script": part.strip()})
    return items


def _voice_for(item, batch_voice):
    """A script may name one of your saved voices in its [voicegen] block (profile: ...)."""
    wanted = scriptmeta.parse(item["script"]).get("profile")
    p = profiles.get(wanted) if wanted else None
    return p or profiles.get(batch_voice), bool(p)


def batch_preview(files, pasted, batch_voice):
    items = batch_collect(files, pasted)
    rows, total = [], 0.0
    for i, it in enumerate(items, 1):
        body = scriptmeta.strip_block(it["script"])
        p, own = _voice_for(it, batch_voice)
        sec = estimate_seconds(body, int(p["speed"]) if p else 0)
        total += sec
        rows.append([i, it["source"], word_count(body), format_duration(sec),
                     (p["name"] + (" (from script)" if own else "")) if p else "pick a voice"])
    n = len(items)
    if n > projects.MAX_BATCH:
        status = (f"<div class='alert'><b>{n} scripts added; the limit is {projects.MAX_BATCH}.</b> "
                  f"Remove {n - projects.MAX_BATCH} before generating.</div>")
    else:
        status = (f"<div class='figures'><div><strong>{n} of {projects.MAX_BATCH}</strong><span>scripts</span></div>"
                  f"<div><strong>≈ {format_duration(total)}</strong><span>of audio in total</span></div></div>")
    return rows, status


def dest_html(mode, project):
    if mode == SAVE_PROJECT:
        name = projects.clean_name(project or "")
        if not name:
            return ("<p class='note'>Pick a project or type a new name. A new name creates "
                    "<code>outputs\\<i>name</i>\\audio</code> and <code>\\srt</code> for you.</p>")
        audio_dir, _ = projects.folders(name)
        n = projects.next_number(audio_dir)
        new = "" if audio_dir.exists() else " This is a new project; its folders are created when you generate."
        return (f"<p class='note'>Audio goes to <code>outputs\\{name}\\audio</code> and subtitles to "
                f"<code>outputs\\{name}\\srt</code>. Numbering starts at <b>{projects.file_name(n)}</b>.{new}</p>")
    n = projects.next_number(OUTPUT_DIR)
    return (f"<p class='note'>MP3 and SRT files go straight into <code>outputs</code>. Numbering starts at "
            f"<b>{projects.file_name(n)}</b>.</p>")


def on_save_mode(mode, project):
    return gr.update(visible=mode == SAVE_PROJECT), dest_html(mode, project)


def on_batch_tab(batch_voice, mode, project):
    choices = profile_choices()
    value = batch_voice if batch_voice in choices else profiles.default_name()
    return (gr.update(choices=choices, value=value), profile_html(value),
            gr.update(choices=projects.list_projects()), dest_html(mode, project))


def batch_run(files, pasted, batch_voice, mode, project, track=None, volume=None, duck=None,
              progress=gr.Progress()):
    items = batch_collect(files, pasted)
    music = _music(track, volume, duck)
    if not items:
        raise gr.Error("Add at least one script: upload .txt files or paste scripts.")
    if len(items) > projects.MAX_BATCH:
        raise gr.Error(f"{len(items)} scripts added; the limit is {projects.MAX_BATCH}. "
                       f"Remove {len(items) - projects.MAX_BATCH} and try again.")
    if not profiles.get(batch_voice) and not all(_voice_for(it, batch_voice)[0] for it in items):
        raise gr.Error("Pick a voice for the batch, or create one in Voice Lab.")
    name = ""
    if mode == SAVE_PROJECT:
        name = projects.clean_name(project or "")
        if not name:
            raise gr.Error("Type a project name, or choose 'Outputs folder'.")
    audio_dir, srt_dir = projects.folders(name or None)
    first = projects.next_number(audio_dir)
    n = len(items)
    results, out_files, ok_count, total_sec = [], [], 0, 0.0
    for i, it in enumerate(items):
        fname = projects.file_name(first + i)
        body = scriptmeta.strip_block(it["script"])
        p, _ = _voice_for(it, batch_voice)
        try:
            s = profiles.to_settings(p)
            if estimate_seconds(body, s.speed) > MAX_SEC * 1.15:
                raise ValueError("over 10 minutes, shorten it")
            eng = ENGINES[p["engine"]]
            ready, msg = eng.available()
            if not ready:
                raise ValueError(msg)
            if hasattr(eng, "download_model"):
                eng.download_model(lambda m: progress(i / n, desc=m))
            res = generate(body, s, eng, audio_dir=audio_dir, srt_dir=srt_dir, exact_name=fname, music=music,
                           progress=lambda f, m, i=i: progress((i + f) / n, desc=f"{fname} ({i + 1} of {n}): {m}"))
        except Exception as e:
            results.append([i + 1, fname, "–", f"Failed: {e}"])
            continue
        ok_count += 1
        total_sec += res.seconds
        out_files += [str(x) for x in (res.mp3, res.srt) if x]
        results.append([i + 1, fname, format_duration(res.seconds), f"Done ({it['source']})"])
        history.add({"name": res.mp3.stem, "mp3": str(res.mp3), "seconds": round(res.seconds, 2),
                     "created": datetime.now().isoformat(timespec="seconds"), "project": name,
                     "profile": p["name"], "engine": p["engine"], "voice_name": s.voice.name,
                     "tone": s.tone, "delivery": s.delivery, "speed": s.speed, "pitch": s.pitch,
                     "music": music.name if music else "", "script": body})
    where = f"outputs\\{name}" if name else "outputs"
    failed = n - ok_count
    tally = "" if not failed else " preview"
    title = f"{ok_count} of {n} voiceovers ready" if ok_count else "Nothing was generated"
    extra = f" {failed} failed; see the list below." if failed else ""
    summary = (f"<div class='result-head'><span class='tally{tally}'></span><h2>{title}</h2></div>"
               f"<p class='result-meta'><b>{format_duration(total_sec)}</b> of audio saved in "
               f"<code>{where}</code>"
               f"{f', with <b>{music.name}</b> as background music' if music else ''}.{extra}</p>")
    gr.Info(f"Batch finished: {ok_count} of {n} ready.")
    folder = str(audio_dir.parent if name else OUTPUT_DIR)
    return (gr.update(value=results, visible=True), summary, gr.update(value=out_files or None, visible=True),
            folder, gr.update(choices=projects.list_projects()), dest_html(mode, project))


def open_folder(path):
    target = Path(path or OUTPUT_DIR)
    target.mkdir(parents=True, exist_ok=True)
    try:
        os.startfile(str(target))  # Windows only
    except Exception:
        raise gr.Error(f"Open this folder manually: {target}")


# ================================================================ pronunciation events
def on_pron_save(table):
    n = pronounce.save_rows(table)
    gr.Info(f"Saved {n} pronunciation(s). They apply to every new voiceover.")
    return pronounce.rows() or [["", ""]]


def on_pron_test(text, voice_name, progress=gr.Progress()):
    p = profiles.get(voice_name) or profiles.get(profiles.default_name() or "")
    if not p:
        raise gr.Error("Pick a voice in the Studio first (or create one in Voice Lab).")
    if not (text or "").strip():
        raise gr.Error("Type a sentence that uses the word.")
    eng = ENGINES[p["engine"]]
    try:
        if hasattr(eng, "download_model"):
            eng.download_model(lambda m: progress(0.1, desc=m))
        progress(0.5, desc="Making a test clip…")
        spoken = pronounce.apply(text.strip())
        return gr.update(value=str(samples.sample_path(eng, profiles.to_settings(p), spoken)), visible=True)
    except Exception as e:
        raise gr.Error(f"Could not make the test clip: {e}")


# ================================================================ voice lab events
def on_lab_engine(engine, accent, gender, tone, delivery, intensity):
    return lab_state(engine, accent, gender, None, tone, delivery, intensity)


def on_lab_style(engine, accent, gender, card, tone, delivery, intensity):
    v = _voice(engine, accent, gender, card)
    if v is None:
        return gr.update(), gr.update(), gr.update()
    s, p, _ = presets.resolve(v, tone, delivery, intensity)
    return s, p, _note(v, tone, delivery, intensity)


def on_lab_recommended(engine, accent, gender, card, tone, delivery, intensity):
    v = _voice(engine, accent, gender, card)
    if v is None:
        raise gr.Error("Pick a speaker first.")
    s, p = presets.recommended(v, tone, delivery, intensity)
    return s, p


def _lab_settings(engine, accent, gender, card, tone, delivery, intensity, speed, pitch):
    from core.voices import VoiceSettings
    v = _voice(engine, accent, gender, card)
    if v is None:
        raise gr.Error("Pick a speaker first.")
    return VoiceSettings(voice=v, tone=tone, delivery=delivery, intensity=intensity,
                         speed=int(speed), pitch=int(pitch))


def on_lab_test(engine, accent, gender, card, tone, delivery, intensity, speed, pitch, text,
                progress=gr.Progress()):
    s = _lab_settings(engine, accent, gender, card, tone, delivery, intensity, speed, pitch)
    eng = ENGINES[engine]
    try:
        if hasattr(eng, "download_model"):
            eng.download_model(lambda m: progress(0.1, desc=m))
        progress(0.5, desc="Making a test clip…")
        return gr.update(value=str(samples.sample_path(eng, s, text)), visible=True)
    except Exception as e:
        raise gr.Error(f"Could not make the test clip: {e}")


def on_lab_save(engine, accent, gender, card, tone, delivery, intensity, speed, pitch, name, make_default):
    name = (name or "").strip()
    if not name:
        raise gr.Error("Give your voice a name, for example 'Narration – Female'.")
    if len(name) > 40:
        raise gr.Error("Please keep the name under 40 characters.")
    s = _lab_settings(engine, accent, gender, card, tone, delivery, intensity, speed, pitch)
    replaced = profiles.upsert(profiles.make(name, engine, s.voice.id, tone, delivery, intensity,
                                             speed, pitch), make_default=bool(make_default))
    gr.Info(f"{'Updated' if replaced else 'Saved'} voice '{name}'. It's now in the Studio's voice list.")
    choices = profile_choices()
    return (gr.update(choices=choices, value=name), profile_html(name),
            gr.update(choices=choices, value=name), profile_html(name))


def on_lab_pick(name):
    return profile_html(name), gr.update(visible=False)


def on_lab_load(name):
    state = lab_from_profile(name)
    return [*state, name]


def on_lab_default(name):
    if not profiles.get(name):
        raise gr.Error("Pick a voice first.")
    profiles.set_default(name)
    gr.Info(f"'{name}' is now your default voice. The Studio opens with it.")
    return profile_html(name)


def on_lab_delete(name, studio_value):
    if not profiles.get(name):
        raise gr.Error("Pick a voice first.")
    profiles.delete(name)
    gr.Info(f"Deleted voice '{name}'.")
    choices = profile_choices()
    studio_value = studio_value if studio_value in choices else profiles.default_name()
    first = choices[0] if choices else None
    return (gr.update(choices=choices, value=first), profile_html(first), gr.update(visible=False),
            gr.update(choices=choices, value=studio_value), profile_html(studio_value))


def edit_in_lab(name):
    state = lab_from_profile(name)
    return [*state, name, gr.update(value=name), profile_html(name), gr.Tabs(selected="lab")]


# ================================================================ history events
def hist_refresh():
    items = history.entries()
    total = sum(m.get("seconds", 0) for m in items)
    summary = (f"<div class='figures'><div><strong>{len(items)}</strong><span>voiceovers</span></div>"
               f"<div><strong>{format_duration(total)}</strong><span>of audio in total</span></div></div>")
    return items, history.rows(items), summary, None, gr.update(visible=False)


def hist_select(items, evt: gr.SelectData):
    idx = evt.index[0] if isinstance(evt.index, (list, tuple)) else evt.index
    if idx is None or idx >= len(items):
        return None, None, None, "", gr.update(visible=False)
    m = items[idx]
    script = (m.get("script") or "").strip()
    preview = script[:600] + ("…" if len(script) > 600 else "")
    details = (f"**{m.get('name', '')}**, {format_duration(m.get('seconds', 0))} long  \n"
               f"Voice: {m.get('profile') or m.get('voice_name') or 'unknown'}. "
               f"Tone: {m.get('tone', 'unknown')}. Style: {m.get('delivery', 'unknown')}.")
    if m.get("music"):
        details += f" Music: {m['music']}."
    if preview:
        details += f"\n\n> {preview.replace(chr(10), chr(10) + '> ')}"
    return idx, m["mp3"], history.files_for(m), details, gr.update(visible=False)


def hist_reuse(items, idx):
    if idx is None:
        raise gr.Error("Select a voiceover in the list first.")
    m = items[idx]
    if not m.get("script"):
        raise gr.Error("This older file has no saved script to reuse.")
    name = m.get("profile") if profiles.get(m.get("profile") or "") else None
    gr.Info("Script loaded into the Studio." + ("" if name else " Its voice no longer exists, so pick one."))
    return (m["script"], gr.update(value=name) if name else gr.update(),
            profile_html(name) if name else gr.update(), gr.Tabs(selected="studio"))


def hist_delete(items, idx):
    if idx is None:
        raise gr.Error("Select a voiceover in the list first.")
    name = items[idx].get("name", "")
    history.delete_files(items[idx]["mp3"])
    gr.Info(f"Deleted {name}")
    return hist_refresh()


# ================================================================ settings events
def data_summary():
    return (f"<div class='figures'><div><strong>{len(profiles.names())}</strong><span>saved voices</span></div>"
            f"<div><strong>{len(presets._load())}</strong><span>speed and pitch tunings</span></div></div>")


def on_restore_starters():
    n = profiles.restore_starters()
    gr.Info(f"Restored {n} starter voice(s)." if n else "All starter voices are already there.")
    choices = profile_choices()
    return data_summary(), gr.update(choices=choices), gr.update(choices=choices)


def engine_status_md():
    lines = []
    for name, mod in ENGINES.items():
        ok, msg = mod.available()
        lines.append(f"- **{name}**, {'ready' if ok else 'not ready'}: {msg}")
    return "\n".join(lines)


def download_kokoro(progress=gr.Progress()):
    try:
        ENGINES[KOKORO].download_model(lambda m: progress(0.3, desc=m))
    except Exception as e:
        raise gr.Error(f"Download failed: {e}")
    gr.Info("Kokoro model is ready.")
    return engine_status_md()


def open_outputs():
    OUTPUT_DIR.mkdir(exist_ok=True)
    try:
        os.startfile(str(OUTPUT_DIR))  # Windows only
    except Exception:
        raise gr.Error(f"Open this folder manually: {OUTPUT_DIR}")


def sharing_md():
    port = LAN_MODE["port"]
    if LAN_MODE["on"]:
        return (f"**Network sharing is on.** Other devices on the same Wi-Fi can open:\n\n"
                f"### `http://{lan_ip()}:{port}`\n\nSet `APP_PASSWORD` in `.env` to require a login.")
    return ("**Network sharing is off**, so only this PC can open it.\n\nTo use Voice Gen from another PC, phone or "
            "tablet on the same Wi-Fi, close this window and start **`run_lan.bat`** instead. Then open "
            f"`http://{lan_ip()}:{port}` on the other device.")


def on_load():
    name = profiles.default_name()
    choices = profile_choices()
    return (gr.update(choices=choices, value=name), profile_html(name),
            gr.update(choices=choices, value=name), profile_html(name), data_summary(),
            *lab_from_profile(name)) if name else (gr.update(), gr.update(), gr.update(), gr.update(),
                                                   data_summary(), *lab_state(EDGE, "English (US)", "Female",
                                                                              None, "Neutral", "Narration", "Medium"))


# ================================================================ layout
def build_ui():
    guide = GUIDE_FILE.read_text(encoding="utf-8") if GUIDE_FILE.exists() else "SCRIPT_GUIDE.md not found."
    first_sample = next(iter(SAMPLES.values()))
    start_voice = profiles.default_name()

    with gr.Blocks(title="Voice Gen Studio", theme=THEME, css=CSS, js=ON_LOAD_JS) as demo:
        current = gr.State(None)
        with gr.Row(elem_id="topbar"):
            gr.HTML(topbar_html())
            theme_btn = gr.Button("Light / dark", elem_id="theme-btn", elem_classes="ic ic-theme",
                                  scale=0, min_width=150)

        with gr.Tabs() as tabs:
            # ======================================================== STUDIO
            with gr.Tab("Studio", id="studio"):
                with gr.Row(equal_height=False, elem_classes="desk-row"):
                    with gr.Column(scale=3, min_width=380, elem_classes="sheet"):
                        head(1, "Script", "Paste, type, upload or load a sample.")
                        with gr.Row(elem_classes="toolbar"):
                            sample_dd = gr.Dropdown([SAMPLE_PROMPT, *SAMPLES], value=SAMPLE_PROMPT,
                                                    label="Sample scripts", show_label=False, container=False,
                                                    elem_id="sample-dd", min_width=200)
                            upload_btn = gr.UploadButton("Upload .txt", file_types=[".txt", ".md"],
                                                         elem_classes="ic ic-upload", scale=0, min_width=0)
                            pause_btn = gr.Button("Insert pause", elem_classes="ic ic-pause", scale=0, min_width=0)
                            clear_btn = gr.Button("Clear", elem_classes="ic ic-clear", scale=0, min_width=0)
                        script = gr.Textbox(value=first_sample, lines=13, max_lines=40, show_label=False,
                                            label="Script", placeholder="Type or paste your script here",
                                            elem_id="script", show_copy_button=True)
                        stats = gr.HTML(stats_html(first_sample, start_voice))
                        gr.HTML("<p class='note'><code>[pause 2s]</code> or <code>[breath]</code> adds a pause, "
                                "<code>[slow]…[/slow]</code> and <code>[emphasis]…[/emphasis]</code> slow a "
                                "phrase down. About 160 words make one minute. Need a script? See the "
                                "<b>Script guide</b> tab.</p>")

                    with gr.Column(scale=2, min_width=340, elem_classes="desk-col"):
                        with gr.Column(elem_classes="sheet"):
                            head(2, "Voice", "Pick one of your saved voices.")
                            studio_voice = gr.Dropdown(profile_choices(), value=start_voice, show_label=False,
                                                       label="Voice", container=False, elem_id="studio-voice")
                            studio_card = gr.HTML(profile_html(start_voice))
                            with gr.Row(elem_classes="btns"):
                                hear_btn = gr.Button("Hear it", elem_classes="ic ic-speaker")
                                edit_btn = gr.Button("Edit", elem_classes="ic ic-edit")
                                new_btn = gr.Button("New voice", elem_classes="ic ic-plus")
                            script_voice_btn = gr.Button("Use script's voice", elem_classes="ic ic-wand")
                            hear_audio = gr.Audio(label="Voice sample", autoplay=True, visible=False,
                                                  interactive=False, type="filepath", elem_classes="well")

                        studio_track, studio_add, studio_vol, studio_duck, studio_mopts = music_sheet()
                        with gr.Column(elem_classes="sheet"):
                            head(3, "Generate", "Preview a short clip first, or make the full voiceover.")
                            file_name = gr.Textbox(label="File name (optional)", placeholder="my_voiceover",
                                                   lines=1, max_lines=1)
                            with gr.Row(elem_classes="btns two"):
                                preview_btn = gr.Button("Preview 15 s", elem_classes="action ic ic-play", scale=1)
                                gen_btn = gr.Button("Generate", variant="primary", elem_id="gen-btn",
                                                    elem_classes="action ic ic-wave", scale=2)
                            gr.HTML("<p class='kbd'><kbd>Ctrl</kbd> + <kbd>Enter</kbd> generates from anywhere "
                                    "on the page.</p>")

                with gr.Column(elem_classes="sheet full"):
                    with gr.Row(equal_height=False):
                        with gr.Column(scale=3, min_width=320):
                            result = gr.HTML(EMPTY_RESULT)
                            player = gr.Audio(label="Listen", type="filepath", interactive=False,
                                              show_download_button=True, elem_classes="well",
                                              waveform_options=gr.WaveformOptions(
                                                  waveform_color="#9CC7AA", waveform_progress_color="#1F6B45"))
                        with gr.Column(scale=2, min_width=300):
                            files = gr.File(label="Downloads: MP3 + SRT", file_count="multiple", elem_classes="well")
                            with gr.Row(elem_classes="btns"):
                                del_cur_btn = gr.Button("Delete this voiceover", variant="stop",
                                                        elem_classes="ic ic-trash", visible=False)
                                open_btn = gr.Button("Open outputs folder", elem_classes="ic ic-folder")
                            with gr.Row(visible=False, elem_classes="confirm") as del_cur_confirm:
                                gr.HTML("<p>Delete it for good? This removes the MP3 and SRT.</p>")
                                del_cur_yes = gr.Button("Yes, delete", variant="stop")
                                del_cur_no = gr.Button("Keep it")

            # ======================================================== BATCH
            with gr.Tab("Batch", id="batch") as batch_tab:
                batch_folder = gr.State(str(OUTPUT_DIR))
                gr.HTML("<div class='lead'><b>Voice up to 20 scripts in one go.</b> Upload text files, paste scripts "
                        "separated by a line with only <code>---</code>, or both. They are numbered in order "
                        "(Script 01, Script 02 and so on), and each gets its own MP3 and SRT.</div>")
                with gr.Row(equal_height=False, elem_classes="desk-row"):
                    with gr.Column(scale=3, min_width=380, elem_classes="sheet"):
                        head(1, "Scripts", "Files are taken in name order, pasted scripts after them.")
                        batch_files = gr.File(label=f"Text files (.txt), up to {projects.MAX_BATCH}",
                                              file_count="multiple", file_types=[".txt", ".md"], type="filepath",
                                              elem_classes="well")
                        batch_text = gr.Textbox(label="Or paste scripts", lines=8, max_lines=20,
                                                placeholder="First script…\n---\nSecond script…\n---\nThird script…")
                        batch_status = gr.HTML(batch_preview(None, "", start_voice)[1])
                        batch_queue = gr.Dataframe(headers=QUEUE_COLS, interactive=False, wrap=True,
                                                   show_label=False, label="Queue")
                    with gr.Column(scale=2, min_width=340, elem_classes="desk-col"):
                        with gr.Column(elem_classes="sheet"):
                            head(2, "Voice", "Used for every script, unless a script names its own voice.")
                            batch_voice = gr.Dropdown(profile_choices(), value=start_voice, show_label=False,
                                                      label="Batch voice", container=False)
                            batch_voice_card = gr.HTML(profile_html(start_voice))
                        batch_track, batch_add, batch_vol, batch_duck, batch_mopts = music_sheet()
                        with gr.Column(elem_classes="sheet"):
                            head(3, "Save to", "The outputs folder, or a project folder inside it.")
                            save_mode = gr.Radio([SAVE_DEFAULT, SAVE_PROJECT], value=SAVE_DEFAULT, show_label=False,
                                                 label="Save to", elem_classes="switch")
                            batch_project = gr.Dropdown(projects.list_projects(), value=None, allow_custom_value=True,
                                                        label="Project (pick one or type a new name)", visible=False)
                            batch_dest = gr.HTML(dest_html(SAVE_DEFAULT, None))
                            batch_btn = gr.Button("Generate all", variant="primary", elem_classes="action ic ic-wave")
                with gr.Column(elem_classes="sheet full"):
                    batch_summary = gr.HTML(BATCH_EMPTY)
                    with gr.Row(equal_height=False):
                        with gr.Column(scale=3, min_width=320):
                            batch_results = gr.Dataframe(headers=RESULT_COLS, interactive=False, wrap=True,
                                                         show_label=False, label="Results", visible=False)
                        with gr.Column(scale=2, min_width=300):
                            batch_out = gr.File(label="Downloads", file_count="multiple", elem_classes="well",
                                                visible=False)
                            batch_open = gr.Button("Open the folder", elem_classes="ic ic-folder")

            # ======================================================== VOICE LAB
            with gr.Tab("Voice Lab", id="lab"):
                gr.HTML("<div class='lead'><b>Build a voice once, then pick it by name in the Studio.</b> "
                        "Choose a speaker, tone and style, adjust speed and pitch, test it, and save it, "
                        "for example as <i>Narration – Female</i>.</div>")
                with gr.Row(equal_height=False, elem_classes="desk-row"):
                    with gr.Column(scale=3, min_width=380, elem_classes="desk-col"):
                        with gr.Column(elem_classes="sheet"):
                            head(1, "Speaker", "Engine, language and the person speaking.")
                            engine = gr.Radio(ENGINE_NAMES, value=EDGE, show_label=False, label="Engine",
                                              elem_classes="switch")
                            engine_hint = gr.HTML(_engine_hint(EDGE))
                            with gr.Row():
                                accent = gr.Dropdown(accents_for(EDGE), value="English (US)",
                                                     label="Language / accent", scale=3)
                                gender = gr.Radio([("Female", "Female"), ("Male", "Male")], value="Female",
                                                  label="Voice type", elem_classes="chips", scale=2)
                            cards0 = _cards(EDGE, "English (US)", "Female")
                            voice = gr.Radio(cards0, value=cards0[0][1], label="Speaker", elem_classes="picklist")
                        with gr.Column(elem_classes="sheet"):
                            head(2, "Tone and style", "Speed and pitch follow what you pick here.")
                            tone = gr.Radio(list(TONES), value="Neutral", label="Tone (emotion)", elem_classes="chips")
                            delivery = gr.Radio(list(DELIVERIES), value="Narration", label="Delivery style",
                                                elem_classes="chips")
                            intensity = gr.Radio(["Soft", "Medium", "Strong"], value="Medium", label="Intensity",
                                                 elem_classes="chips")
                            with gr.Row():
                                speed = gr.Slider(presets.SPEED_RANGE[0], presets.SPEED_RANGE[1], value=0, step=1,
                                                  label="Speed (%)")
                                pitch = gr.Slider(presets.PITCH_RANGE[0], presets.PITCH_RANGE[1], value=0, step=1,
                                                  label="Pitch (Hz)")
                            lab_note = gr.HTML()
                            rec_btn = gr.Button("Use recommended speed and pitch", elem_classes="ic ic-refresh")

                    with gr.Column(scale=2, min_width=340, elem_classes="desk-col"):
                        with gr.Column(elem_classes="sheet"):
                            head(3, "Test it")
                            test_text = gr.Textbox(label="Test sentence (optional)", lines=2,
                                                   placeholder="Leave empty for a standard sample sentence")
                            test_btn = gr.Button("Test this voice", elem_classes="ic ic-play")
                            test_audio = gr.Audio(label="Test clip", autoplay=True, visible=False,
                                                  interactive=False, type="filepath", elem_classes="well")
                        with gr.Column(elem_classes="sheet"):
                            head(4, "Save it", "Saving with an existing name updates that voice.")
                            lab_name = gr.Textbox(label="Voice name", placeholder="e.g. Narration – Female",
                                                  lines=1, max_lines=1)
                            lab_default = gr.Checkbox(label="Make this my default voice", value=False)
                            save_btn = gr.Button("Save voice", variant="primary", elem_classes="action ic ic-save")
                        with gr.Column(elem_classes="sheet"):
                            head(None, "My voices", "Select one to see its settings.")
                            lab_list = gr.Radio(profile_choices(), value=start_voice, show_label=False,
                                                label="My voices", elem_classes="picklist")
                            lab_card = gr.HTML(profile_html(start_voice))
                            with gr.Row(elem_classes="btns"):
                                load_btn = gr.Button("Load to edit", elem_classes="ic ic-edit")
                                def_btn = gr.Button("Set default", elem_classes="ic ic-star")
                                del_voice_btn = gr.Button("Delete", variant="stop", elem_classes="ic ic-trash")
                            with gr.Row(visible=False, elem_classes="confirm") as del_voice_confirm:
                                gr.HTML("<p>Delete this saved voice?</p>")
                                del_voice_yes = gr.Button("Yes, delete", variant="stop")
                                del_voice_no = gr.Button("Cancel")

            # ======================================================== HISTORY
            with gr.Tab("History", id="history") as history_tab:
                hist_items = gr.State([])
                hist_idx = gr.State(None)
                with gr.Row(equal_height=False, elem_classes="desk-row"):
                    with gr.Column(scale=3, min_width=380, elem_classes="sheet"):
                        head(None, "Your voiceovers", "Select a row to play it, reuse its script or delete it.")
                        with gr.Row(equal_height=True):
                            hist_summary = gr.HTML()
                            hist_refresh_btn = gr.Button("Refresh", elem_classes="ic ic-refresh", scale=0,
                                                         min_width=130)
                        hist_table = gr.Dataframe(headers=history.COLUMNS, interactive=False, wrap=True,
                                                  show_label=False, label="Voiceovers")
                    with gr.Column(scale=2, min_width=320, elem_classes="sheet"):
                        head(None, "Selected voiceover")
                        hist_player = gr.Audio(label="Listen", type="filepath", interactive=False, elem_classes="well")
                        hist_details = gr.Markdown("Select a voiceover from the list.")
                        hist_files = gr.File(label="Files", file_count="multiple", elem_classes="well")
                        with gr.Row(elem_classes="btns"):
                            reuse_btn = gr.Button("Reuse script", variant="primary", elem_classes="ic ic-refresh")
                            del_btn = gr.Button("Delete", variant="stop", elem_classes="ic ic-trash")
                        with gr.Row(visible=False, elem_classes="confirm") as del_confirm:
                            gr.HTML("<p>Delete this voiceover (MP3 + SRT) for good?</p>")
                            del_yes = gr.Button("Yes, delete", variant="stop")
                            del_no = gr.Button("Cancel")

            # ======================================================== SCRIPT GUIDE
            with gr.Tab("Script guide", id="guide"):
                gr.HTML("<div class='lead'><b>Get a ready-to-voice script from any AI chat.</b> Download or copy "
                        "this guide, paste it into ChatGPT, Claude or Gemini, and describe your video. Paste the "
                        "reply into the Studio. If it starts with a <code>[voicegen]</code> block, click "
                        "<b>Use script's voice</b>.</div>")
                with gr.Row(equal_height=False, elem_classes="desk-row"):
                    with gr.Column(scale=3, elem_classes="sheet"):
                        gr.Markdown(guide, elem_classes="guide-md")
                    with gr.Column(scale=2, elem_classes="sheet"):
                        gr.DownloadButton("Download SCRIPT_GUIDE.md", value=str(GUIDE_FILE), variant="primary",
                                          elem_classes="ic ic-download")
                        gr.Code(guide, language="markdown", label="Copy the whole guide (copy button, top right)",
                                lines=22, max_lines=22, interactive=False)

            # ======================================================== SETTINGS
            with gr.Tab("Settings", id="settings"):
                with gr.Row(equal_height=False, elem_classes="desk-row"):
                    with gr.Column(elem_classes="desk-col"):
                        with gr.Column(elem_classes="sheet"):
                            head(None, "Saved data")
                            data_html = gr.HTML(data_summary())
                            restore_btn = gr.Button("Restore starter voices", elem_classes="ic ic-refresh")
                        with gr.Column(elem_classes="sheet"):
                            head(None, "Files")
                            gr.HTML(f"<p class='note'>Voiceovers (MP3 + SRT) are saved in:<br><code>{OUTPUT_DIR}</code>"
                                    f"</p><p class='note'>Temporary previews and samples live in:<br>"
                                    f"<code>{PREVIEW_DIR.parent}</code></p>")
                            open_btn2 = gr.Button("Open outputs folder", elem_classes="ic ic-folder")
                    with gr.Column(elem_classes="desk-col"):
                        with gr.Column(elem_classes="sheet"):
                            head(None, "Pronunciations", "How the voice should say tricky words.")
                            gr.HTML("<p class='note'>Write the word as it appears in your scripts, and how it should "
                                    "sound, e.g. <code>ITIL</code> → <code>eye-till</code>. Only the audio changes; "
                                    "subtitles keep your spelling. Words with capitals match that exact spelling; "
                                    "all-lowercase words match any case.</p>")
                            pron_table = gr.Dataframe(value=pronounce.rows() or [["", ""]], headers=pronounce.COLUMNS,
                                                      datatype=["str", "str"], col_count=(2, "fixed"),
                                                      row_count=(1, "dynamic"), interactive=True,
                                                      show_label=False, label="Pronunciations")
                            pron_save = gr.Button("Save pronunciations", variant="primary", elem_classes="ic ic-save")
                            pron_text = gr.Textbox(label="Test a sentence (uses the Studio's voice)", lines=1,
                                                   placeholder="This ITIL course is by NovelVista.")
                            pron_test = gr.Button("Hear it", elem_classes="ic ic-speaker")
                            pron_audio = gr.Audio(label="Test clip", autoplay=True, visible=False,
                                                  interactive=False, type="filepath", elem_classes="well")
                        with gr.Column(elem_classes="sheet"):
                            head(None, "Engines")
                            eng_status = gr.Markdown(engine_status_md())
                            kokoro_btn = gr.Button("Download or check the Kokoro model (about 350 MB)",
                                                   elem_classes="ic ic-download")
                        with gr.Column(elem_classes="sheet"):
                            head(None, "Use it on other devices")
                            gr.Markdown(sharing_md())

        gr.HTML(f"<div class='app-footer'>{logo_svg(20)} Voice Gen Studio. Free, private, and it runs on "
                "your PC.</div>")

        # ============================================================ wiring
        LAB_OUT = [engine, accent, gender, voice, tone, delivery, intensity, speed, pitch, lab_note, engine_hint]
        lab_sel = [engine, accent, gender, voice, tone, delivery, intensity]
        theme_btn.click(None, js=TOGGLE_THEME_JS)

        # studio: script tools
        sample_dd.input(lambda k: SAMPLES.get(k, gr.update()), sample_dd, script)
        upload_btn.upload(on_upload, upload_btn, script)
        pause_btn.click(None, js="() => (" + INSERT_PAUSE_JS + ")('1s')")
        clear_btn.click(lambda: "", None, script)
        script.change(stats_html, [script, studio_voice], stats)

        # studio: voice
        studio_voice.change(on_profile, [studio_voice, script], [studio_card, stats])
        hear_btn.click(on_hear_profile, studio_voice, hear_audio)
        edit_btn.click(edit_in_lab, studio_voice, [*LAB_OUT, lab_name, lab_list, lab_card, tabs])
        new_btn.click(lambda: (gr.update(value=""), gr.Tabs(selected="lab")), None, [lab_name, tabs])
        script_voice_btn.click(on_use_script_voice, [script, file_name],
                               [studio_voice, studio_card, file_name, lab_list])

        # studio: generate + result
        hist_outs = [hist_items, hist_table, hist_summary, hist_idx, del_confirm]
        res_outs = [player, files, result, current, del_cur_btn, del_cur_confirm]
        studio_music = [studio_track, studio_vol, studio_duck]
        preview_btn.click(run_preview, [script, studio_voice, file_name, *studio_music], res_outs)
        gen_btn.click(run_full, [script, studio_voice, file_name, *studio_music], res_outs
                      ).then(hist_refresh, None, hist_outs)

        # background music (shared library, both tabs)
        studio_track.change(on_music_track, studio_track, studio_mopts)
        batch_track.change(on_music_track, batch_track, batch_mopts)
        studio_add.upload(on_music_add, studio_add, [studio_track, batch_track, studio_mopts])
        batch_add.upload(on_music_add, batch_add, [batch_track, studio_track, batch_mopts])
        del_cur_btn.click(lambda: gr.update(visible=True), None, del_cur_confirm)
        del_cur_no.click(lambda: gr.update(visible=False), None, del_cur_confirm)
        del_cur_yes.click(on_delete_current, current, res_outs).then(hist_refresh, None, hist_outs)
        open_btn.click(open_outputs)
        open_btn2.click(open_outputs)

        # voice lab
        engine.input(on_lab_engine, [engine, accent, gender, tone, delivery, intensity], LAB_OUT)
        accent.input(on_lab_engine, [engine, accent, gender, tone, delivery, intensity], LAB_OUT)
        gender.input(on_lab_engine, [engine, accent, gender, tone, delivery, intensity], LAB_OUT)
        for comp in (voice, tone, delivery, intensity):
            comp.input(on_lab_style, lab_sel, [speed, pitch, lab_note])
        rec_btn.click(on_lab_recommended, lab_sel, [speed, pitch])
        test_btn.click(on_lab_test, [*lab_sel, speed, pitch, test_text], test_audio)
        save_btn.click(on_lab_save, [*lab_sel, speed, pitch, lab_name, lab_default],
                       [lab_list, lab_card, studio_voice, studio_card])
        lab_list.input(on_lab_pick, lab_list, [lab_card, del_voice_confirm])
        load_btn.click(on_lab_load, lab_list, [*LAB_OUT, lab_name])
        def_btn.click(on_lab_default, lab_list, lab_card)
        del_voice_btn.click(lambda n: gr.update(visible=bool(n)), lab_list, del_voice_confirm)
        del_voice_no.click(lambda: gr.update(visible=False), None, del_voice_confirm)
        del_voice_yes.click(on_lab_delete, [lab_list, studio_voice],
                            [lab_list, lab_card, del_voice_confirm, studio_voice, studio_card])

        # history
        hist_refresh_btn.click(hist_refresh, None, hist_outs)
        history_tab.select(hist_refresh, None, hist_outs)
        hist_table.select(hist_select, hist_items, [hist_idx, hist_player, hist_files, hist_details, del_confirm])
        reuse_btn.click(hist_reuse, [hist_items, hist_idx], [script, studio_voice, studio_card, tabs])
        del_btn.click(lambda i: gr.update(visible=i is not None), hist_idx, del_confirm)
        del_no.click(lambda: gr.update(visible=False), None, del_confirm)
        del_yes.click(hist_delete, [hist_items, hist_idx], hist_outs)

        # batch
        batch_in = [batch_files, batch_text, batch_voice]
        batch_files.change(batch_preview, batch_in, [batch_queue, batch_status])
        batch_text.change(batch_preview, batch_in, [batch_queue, batch_status])
        batch_voice.change(batch_preview, batch_in, [batch_queue, batch_status])
        batch_voice.change(profile_html, batch_voice, batch_voice_card)
        save_mode.change(on_save_mode, [save_mode, batch_project], [batch_project, batch_dest])
        batch_project.change(dest_html, [save_mode, batch_project], batch_dest)
        batch_tab.select(on_batch_tab, [batch_voice, save_mode, batch_project],
                         [batch_voice, batch_voice_card, batch_project, batch_dest])
        batch_btn.click(batch_run, [batch_files, batch_text, batch_voice, save_mode, batch_project,
                                    batch_track, batch_vol, batch_duck],
                        [batch_results, batch_summary, batch_out, batch_folder, batch_project, batch_dest]
                        ).then(hist_refresh, None, hist_outs)
        batch_open.click(open_folder, batch_folder)

        # pronunciations
        pron_save.click(on_pron_save, pron_table, pron_table)
        pron_test.click(on_pron_test, [pron_text, studio_voice], pron_audio)

        # settings
        restore_btn.click(on_restore_starters, None, [data_html, studio_voice, lab_list])
        kokoro_btn.click(download_kokoro, None, eng_status)

        # on page load: latest voices, default voice, editor filled with it
        demo.load(on_load, None, [studio_voice, studio_card, lab_list, lab_card, data_html, *LAB_OUT])
        demo.load(hist_refresh, None, hist_outs)
        demo.load(music_lists, None, [studio_track, batch_track])
    return demo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lan", action="store_true", help="allow other PCs on your network")
    ap.add_argument("--port", type=int, default=int(os.getenv("PORT", "7860")))
    args = ap.parse_args()
    LAN_MODE.update(on=args.lan, port=args.port)

    OUTPUT_DIR.mkdir(exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    samples.SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    bgm.MUSIC_DIR.mkdir(exist_ok=True)
    host = "0.0.0.0" if args.lan else "127.0.0.1"
    auth = None
    if args.lan and os.getenv("APP_PASSWORD"):
        auth = (os.getenv("APP_USER", "admin"), os.getenv("APP_PASSWORD"))
    print(f"\n  Open on this PC:     http://127.0.0.1:{args.port}")
    if args.lan:
        print(f"  Open on other PCs:   http://{lan_ip()}:{args.port}  (same Wi-Fi/network)")
    print()
    build_ui().queue(default_concurrency_limit=2).launch(
        server_name=host, server_port=args.port, auth=auth, favicon_path=favicon_file(),
        allowed_paths=[str(OUTPUT_DIR), str(PREVIEW_DIR), str(samples.SAMPLE_DIR)],
        inbrowser=not args.lan, show_api=False)


if __name__ == "__main__":
    main()

<div align="center">

<img src="ui/logo.svg" width="88" alt="Voice Gen Studio logo">

# Voice Gen Studio

### Turn any script into a natural voiceover with subtitles. Free, private, and it runs on your own PC.

No sign-up. No API keys. No credits. No monthly plan. Paste a script, get an **MP3 + SRT** in seconds.

![License: MIT](https://img.shields.io/badge/license-MIT-1F6B45)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-1F6B45)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-1F6B45)
![Works offline](https://img.shields.io/badge/works-offline-1F6B45)
![46 voices](https://img.shields.io/badge/voices-46-1F6B45)

<a href="https://github.com/Ratan-Verma/voice-gen-studio/raw/main/docs/demo.mp4"><img src="docs/demo-preview.gif" alt="Demo: typing a script and generating a voiceover in Voice Gen Studio" width="900"></a>

**▶ [Download the full demo with sound (1:50, MP4)](https://github.com/Ratan-Verma/voice-gen-studio/raw/main/docs/demo.mp4)**: write a script, generate it, build a voice, voice a whole course in one batch.<br>
<sub>The narration in the demo was voiced by Voice Gen Studio itself.</sub>

</div>

---

## Why this exists

Text-to-speech tools are usually paid per character, locked behind a subscription, or a pile of Python scripts that only developers can run. **Voice Gen Studio** is a proper app that anyone can start with **two double-clicks**. It is made for people who make a lot of voiceovers: YouTubers, course creators, trainers, marketers and storytellers.

## Who it is for

| You are… | Use it to… |
|---|---|
| 🎬 **YouTuber / Reels creator** | Voice intros, explainers and 30-second hooks, with captions ready to upload. |
| 🎓 **Course creator / trainer** | Voice a whole course: **20 lessons in one click**, neatly numbered, with subtitles. |
| 📣 **Marketer** | Make ad and product-video voiceovers in minutes, and try different tones quickly. |
| 📖 **Storyteller** | Slow, warm narration in English or **Hindi**, with real pauses. |
| 🏢 **Teams** | Run it on one PC and let everyone on the office Wi-Fi use it from a browser. |

## What makes it different

- 🆓 **100% free.** Two free voice engines, no keys, no usage limits.
- 🔒 **Private.** The offline engine never sends your script anywhere.
- 🎙️ **46 voices.** US, UK and Indian English, plus Hindi, male and female.
- 🎭 **10 tones × 5 delivery styles × 3 intensities.** A cheerful ad, a calm story, a serious newscast…
- 📚 **Batch mode.** Up to 20 scripts at once, saved as `Script 01`, `Script 02`… in their own project folder.
- ⏸️ **Script tags that just work:** `[pause 2s]`, `[breath]`, `[slow]…[/slow]`, `[emphasis]…[/emphasis]`.
- 🗣️ **Pronunciation dictionary.** Teach it once that `ITIL` is "eye-till". The subtitles keep your spelling.
- 💾 **Saved voices.** Build a voice once ("Course Host") and reuse it everywhere, so every video sounds consistent.
- 🤖 **Works with ChatGPT, Claude and Gemini.** The included script guide makes any AI write scripts in this app's format, voice settings included.
- 🎵 **Background music.** Add a track once and it plays softly under any voiceover, single or batch. Short tracks repeat seamlessly, long ones are trimmed, and the music dips automatically while the voice speaks.
- 📝 **Subtitles included.** Every voiceover comes with a timed `.srt` file.
- 👓 **Easy on the eyes.** Large, high-contrast interface with light and dark themes.

## Screenshots

<img src="docs/screenshots/studio.png" alt="The Studio: paste a script, pick a voice, generate" width="100%">

<table>
<tr>
<td width="50%"><img src="docs/screenshots/studio-generate.png" alt="Length meter and Generate"><br><b>Studio</b>: live length meter, 15-second preview, one-click generate.</td>
<td width="50%"><img src="docs/screenshots/batch.png" alt="Batch tab"><br><b>Batch</b>: up to 20 scripts from text files or pasted text.</td>
</tr>
<tr>
<td width="50%"><img src="docs/screenshots/voice-lab.png" alt="Voice Lab"><br><b>Voice Lab</b>: pick a speaker, tone and style, test it, save it.</td>
<td width="50%"><img src="docs/screenshots/script-guide.png" alt="Script guide"><br><b>Script guide</b>: give it to any AI and get ready-to-voice scripts.</td>
</tr>
</table>

## Quick start (Windows, about 5 minutes)

1. Install **Python 3.12** from [python.org](https://www.python.org/downloads/). During the install, tick **"Add python.exe to PATH"**.
2. **Download this project.** Click the green **Code** button above, then **Download ZIP**, and unzip it. Or run:
   ```bash
   git clone https://github.com/Ratan-Verma/voice-gen-studio.git
   ```
3. Double-click **`setup.bat`**. It runs once and installs everything, including the offline voice model (about 350 MB).
4. Double-click **`run.bat`**. Your browser opens at `http://127.0.0.1:7860`.

That's it. Paste a script, pick a voice, and press **Ctrl + Enter**.

> It runs fine on an ordinary laptop: 8 GB of RAM is enough and no graphics card is needed.

## How it works

```
Your script  →  split into sentences  →  each piece is voiced  →  joined with your pauses  →  MP3 + timed SRT
```

| Engine | Internet | Speed | Voices |
|---|---|---|---|
| **Edge** (online) | Needed | Very fast: 10 minutes of audio in about 1 minute | US, UK and Indian English, Hindi |
| **Kokoro** (offline) | Only for the first download | Runs on your processor | Natural US and UK English, Hindi |

Tone is created by shaping speed, pitch and loudness. The voices don't truly act out emotions, so your words still carry most of the feeling.

## Write a script like this

```text
Welcome to lesson three. [breath] Today we cover incident management.

An incident is any unplanned interruption to a service.
[slow]Write that definition down.[/slow]

[pause 1s]

[emphasis]Restore the service first, investigate later.[/emphasis]
```

About **160 words make one minute**. Each voiceover can be up to 10 minutes long.

## Full user guide

📘 **[Voice Gen Studio - User Guide.pdf](Voice%20Gen%20Studio%20-%20User%20Guide.pdf)**: 24 friendly pages covering every feature and every voice, tones with examples, how speed and pitch change the sound, batch mode, background music, project folders, troubleshooting, and a one-page cheat sheet.

## The tabs

| Tab | What it does |
|---|---|
| **Studio** | Script, voice, optional background music, preview, generate, download. |
| **Batch** | Up to 20 scripts at once, with optional background music, saved to `outputs` or to `outputs/<Project>/audio` and `/srt`. |
| **Voice Lab** | Create, test, edit and delete your saved voices. |
| **History** | Play, download, reuse or delete everything you made. |
| **Script guide** | Instructions for ChatGPT, Claude or Gemini to write scripts for this app. |
| **Settings** | Pronunciations, engine status, files and sharing over Wi-Fi. |

## Background music

Pick a track in the **Background music** panel (Studio or Batch), or click **Add music** to add your own (.mp3, .wav, .m4a, .aac, .ogg, .flac).

| Your track is… | What happens |
|---|---|
| Shorter than the voiceover (e.g. a 30 s guitar loop under 12 minutes) | It repeats as often as needed, each repeat blended into the next, so there is no jump. |
| Longer than the voiceover | The extra part is trimmed and the music fades out gently. |

Volume is 15% by default (5 to 60%), and the music automatically dips while the voice speaks. Subtitle timing is unchanged. Only use music you have the right to use, such as the YouTube Audio Library.

## Use it from other devices

Double-click **`run_lan.bat`** and open the address it shows on any phone or PC on the same Wi-Fi. Set `APP_PASSWORD` in `.env` to require a login.

## Project layout

```
app.py              the web app (Gradio)
core/text.py        script tags, splitting, length estimate
core/voices.py      voice list, tones, delivery styles
core/presets.py     recommended speed and pitch
core/pipeline.py    script → MP3 + SRT
core/projects.py    batch numbering and project folders
core/pronounce.py   pronunciation dictionary
core/music.py       background music library
music/              your music tracks (kept on your PC)
core/audio.py       joining audio, pitch shift (ffmpeg is bundled)
tts/edge.py         Edge engine (online)
tts/kokoro.py       Kokoro engine (offline)
ui/                 theme, logo, sample scripts
```

Want more voices? Add them in `core/voices.py`.

## Privacy

- Your voices, history, pronunciations and music tracks are saved locally on your PC. They are **not** part of this repository.
- **Kokoro** runs fully offline. **Edge** sends your text to Microsoft's online speech service to be voiced.

## Contributing

Ideas, bug reports and pull requests are welcome. Good first contributions: more languages, macOS and Linux launch scripts, and more sample scripts.

If this saves you time or money, **please ⭐ star the repo.** It helps other creators find it.

## Credits

Built with [Gradio](https://www.gradio.app/), [edge-tts](https://github.com/rany2/edge-tts), [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) via [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), and [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg). Check each voice provider's terms before commercial use.

## License

[MIT](LICENSE): free to use, change and share.

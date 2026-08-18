# Voice cloning — read the improved script in your own voice, per model

Goal: take your recording (`10.mp4`), clone your voice, and produce **one labeled MP3 of the full
improved script per model** so you can A/B which sounds most like you with the best emotion.

Everything here is set up. What's left — actually running the models — is a GPU job on **your**
RTX 3090. I can't run these local models or hand you finished audio (they aren't installed, they're
multi-GB downloads, and synthesizing a 22-minute script through several of them is hours of compute).
I won't fake audio files. So: here's the one-command path. Pick either lane below.

## ⚠️ Read this first — disk

Your C: drive is at **99% full (~25 GB free)**. Each model + its weights is ~2–5 GB. Installing all
three below could get tight, and there's a background build running. **Free up ~30–40 GB first**, or
install/test **one model at a time** and delete its `.venv-*` folder before the next. Do not let the
disk hit zero while the dave workflow is running.

## What's already here

- `reference/` — your voice, extracted from `10.mp4`:
  - `ref_a_01m30.wav`, `ref_b_05m00.wav`, `ref_c_10m00.wav` — three 20–24 s candidate clips from
    different points. **Listen to all three and pick the one where you sound most like your natural,
    expressive self.** The clone copies whatever tone is in the clip. Default is `ref_a`.
  - `full_voice_24k.wav` — the entire 14.5 min, if you'd rather trim your own clip.
- `narration.txt` — the full improved script, spoken words only (no slide headers, no cues). This is
  what gets read aloud. Same text for every model, so the comparison is fair.
- `synth.py` — the driver: chunks the script, clones from your reference, writes `out/<label>.mp3`.
- `setup_*.bat` / `run_*.bat` — per-model, isolated environments (they reuse your existing torch, so
  no 2 GB re-download each).
- `out/` — where the labeled MP3s land.

---

## Lane A — the scripts (full automation, one command per model)

Open a terminal in this folder. For each model, run setup once, then run:

```bat
setup_chatterbox.bat        &&  run_chatterbox.bat          ::  -> out\chatterbox.mp3
                                run_chatterbox_emotive.bat  ::  -> out\chatterbox-emotive.mp3
setup_f5.bat                &&  run_f5.bat                  ::  -> out\f5-tts.mp3
setup_xtts.bat              &&  run_xtts.bat                ::  -> out\xtts-v2.mp3
```

You end up with clearly labeled files in `out/`:

| file | model | notes |
|---|---|---|
| `out/chatterbox.mp3` | Chatterbox (Resemble AI) | neutral, very natural |
| `out/chatterbox-emotive.mp3` | Chatterbox, emotion knob up | same voice, more expressive — the emotion showcase |
| `out/f5-tts.mp3` | F5-TTS | best raw naturalness / clone fidelity |
| `out/xtts-v2.mp3` | XTTS-v2 (Coqui) | the reliable classic |

To try a different reference clip, edit the `--ref` path in the `run_*.bat` (e.g. `reference\ref_b_05m00.wav`).

**Honesty note:** I wrote these scripts to each library's current API but could **not test them here**
(no space to install on the 99%-full disk without risking the running build). If a library updated its
API, the fix is usually one line in `synth.py` — the error message will point right at it. If you'd
rather not touch Python at all, use Lane B.

---

## Lane B — Pinokio (zero Python, most reliable, best for the finicky models)

[Pinokio](https://pinokio.computer) is a one-click installer that puts each TTS model in its own
isolated app with a GUI. This is the surest path, and the **only** sane way to try the two models that
are a pain to script:

- **Zonos (Zyphra)** — explicit emotion sliders (happiness/sadness/anger/…). Best emotional *control*.
- **GPT-SoVITS** — best clone fidelity if you do a ~2-minute fine-tune on your voice.

Install Pinokio, then from its discover page install any of: **Chatterbox, F5-TTS, XTTS, Zonos,
GPT-SoVITS**. In each app: set the voice reference to one of the `reference/*.wav` clips, paste text
from `narration.txt` (in chunks if it has a length limit), synthesize, and **save each export named for
its model** (`zonos.mp3`, `gpt-sovits.mp3`, …) so your A/B set stays labeled. Delete an app when done
to reclaim disk.

---

## How to judge them

Play the same one or two slides from each MP3 back to back. You're listening for: does it sound like
**you** (not a generic voice), does the emotion feel human rather than flat/robotic, and are the pauses
natural. My prior: **Chatterbox-emotive** or **Zonos** win on emotion; **F5-TTS** or a fine-tuned
**GPT-SoVITS** win on "that's actually me." Trust your ears over my prior.

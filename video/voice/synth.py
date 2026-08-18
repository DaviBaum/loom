#!/usr/bin/env python3
"""
synth.py — clone the voice in reference/ and read narration.txt aloud, one model at a time.
Writes a single labeled MP3 to out/<label>.mp3 so you can A/B the models.

Usage (inside the model's own venv — see the SETUP_*.bat / README):
    python synth.py --model chatterbox              --ref reference/ref_a_01m30.wav
    python synth.py --model chatterbox --emotive     --ref reference/ref_a_01m30.wav
    python synth.py --model f5                        --ref reference/ref_a_01m30.wav
    python synth.py --model xtts                      --ref reference/ref_a_01m30.wav

Nothing here downloads torch — your machine already has torch 2.6 + CUDA. Each SETUP
bat installs ONLY that model's package into an isolated venv that reuses the system torch.
"""
import argparse, os, subprocess, sys, tempfile, shutil, re

HERE = os.path.dirname(os.path.abspath(__file__))
NARR = os.path.join(HERE, "narration.txt")
OUTDIR = os.path.join(HERE, "out")
DEFAULT_REF = os.path.join(HERE, "reference", "ref_a_01m30.wav")
MAX_CHARS = 320   # per-chunk cap; safe for every model here

def log(*a): print("[synth]", *a, flush=True)

def chunks_from_narration():
    """Sentence-aware chunks, never crossing a slide boundary (blank line)."""
    text = open(NARR, encoding="utf-8").read()
    out = []
    for para in [p.strip() for p in text.split("\n\n") if p.strip()]:
        # split into sentences, keep the terminator
        sents = re.findall(r'[^.!?]*[.!?]+(?:["\')\]]+)?|\S[^.!?]*$', para)
        sents = [s.strip() for s in sents if s.strip()]
        cur = ""
        for s in sents:
            if len(cur) + len(s) + 1 <= MAX_CHARS:
                cur = (cur + " " + s).strip()
            else:
                if cur: out.append(cur)
                cur = s
        if cur: out.append(cur)
    return out

def ffmpeg_join(wavs, mp3_path, gap=0.35):
    """Concatenate chunk wavs with a small silence between, encode to mp3."""
    os.makedirs(os.path.dirname(mp3_path), exist_ok=True)
    listfile = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
    sil = os.path.join(os.path.dirname(wavs[0]), "_gap.wav")
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i",
                    f"anullsrc=r=24000:cl=mono","-t",str(gap),"-c:a","pcm_s16le",sil],
                   check=True, capture_output=True)
    for i, w in enumerate(wavs):
        listfile.write(f"file '{w.replace(chr(92),'/')}'\n")
        if i < len(wavs)-1:
            listfile.write(f"file '{sil.replace(chr(92),'/')}'\n")
    listfile.close()
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",listfile.name,
                    "-ar","24000","-ac","1","-b:a","192k",mp3_path],
                   check=True, capture_output=True)
    os.unlink(listfile.name)
    log("wrote", mp3_path)

# ---------------------------------------------------------------- model backends
def synth_chatterbox(ref, tmp, emotive):
    from chatterbox.tts import ChatterboxTTS
    import torchaudio as ta
    m = ChatterboxTTS.from_pretrained(device="cuda")
    exag = 0.65 if emotive else 0.5     # emotion-intensity knob; 0.65 = expressive but not over-acted
    cfg  = 0.40 if emotive else 0.5     # lower cfg = looser pacing, more natural emphasis
    wavs = []
    for i, c in enumerate(chunks_from_narration()):
        wav = m.generate(c, audio_prompt_path=ref, exaggeration=exag, cfg_weight=cfg)
        p = os.path.join(tmp, f"{i:04d}.wav"); ta.save(p, wav, m.sr); wavs.append(p)
        log(f"chunk {i+1}: {c[:50]!r}...")
    return wavs

def synth_f5(ref, tmp, emotive):
    from f5_tts.api import F5TTS
    import soundfile as sf
    reftxt_path = os.path.splitext(ref)[0] + ".txt"     # cached transcript (transcribe_ref.py)
    ref_text = open(reftxt_path, encoding="utf-8").read().strip() if os.path.exists(reftxt_path) else ""
    f5 = F5TTS()                        # F5TTS_v1_Base
    wavs = []
    for i, c in enumerate(chunks_from_narration()):
        wav, sr, _ = f5.infer(ref_file=ref, ref_text=ref_text, gen_text=c,
                              remove_silence=True, cross_fade_duration=0.15)
        p = os.path.join(tmp, f"{i:04d}.wav"); sf.write(p, wav, sr); wavs.append(p)
        log(f"chunk {i+1}: {c[:50]!r}...")
    return wavs

def synth_xtts(ref, tmp, emotive):
    os.environ["COQUI_TOS_AGREED"] = "1"
    from TTS.api import TTS
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cuda")
    wavs = []
    for i, c in enumerate(chunks_from_narration()):
        p = os.path.join(tmp, f"{i:04d}.wav")
        tts.tts_to_file(text=c, speaker_wav=ref, language="en", file_path=p)
        wavs.append(p); log(f"chunk {i+1}: {c[:50]!r}...")
    return wavs

BACKENDS = {"chatterbox": synth_chatterbox, "f5": synth_f5, "xtts": synth_xtts}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=list(BACKENDS))
    ap.add_argument("--ref", default=DEFAULT_REF)
    ap.add_argument("--emotive", action="store_true", help="chatterbox only: crank the emotion knob")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    if not os.path.exists(a.ref): sys.exit(f"reference not found: {a.ref}")
    label = {"chatterbox":"chatterbox-emotive" if a.emotive else "chatterbox",
             "f5":"f5-tts","xtts":"xtts-v2"}[a.model]
    out = a.out or os.path.join(OUTDIR, f"{label}.mp3")
    tmp = tempfile.mkdtemp(prefix="synth_")
    log(f"model={a.model} ref={os.path.basename(a.ref)} -> {out}")
    try:
        wavs = BACKENDS[a.model](os.path.abspath(a.ref), tmp, a.emotive)
        if not wavs: sys.exit("no audio produced")
        ffmpeg_join(wavs, out)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    log("DONE ->", out)

if __name__ == "__main__":
    main()

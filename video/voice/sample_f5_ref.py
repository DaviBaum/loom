"""Render the opening-confession sample with an arbitrary reference wav+txt.
Usage: python sample_f5_ref.py <ref.wav> <label>   (expects <ref>.txt alongside)"""
import os, sys, subprocess
from f5_tts.api import F5TTS
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
OUT  = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
REF   = sys.argv[1]
LABEL = sys.argv[2] if len(sys.argv) > 2 else "f5"
SPEED = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
NFE   = int(sys.argv[4]) if len(sys.argv) > 4 else 32
CFG   = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
SEED  = int(sys.argv[6]) if len(sys.argv) > 6 else -1
REFTXT = os.path.splitext(REF)[0] + ".txt"
ref_text = open(REFTXT, encoding="utf-8").read().strip() if os.path.exists(REFTXT) else ""

TEXT = ("Hey. Okay, small confession before we get into it, because you're gonna notice. "
        "That research report I turned in, the one the counselor uses to keep tabs on my projects? "
        "It's old. And honestly, I had an AI help me throw it together a while back, "
        "just so there'd be something on file. The actual work's been going on since then, "
        "and this video is me finally showing you what it really is.")

f5 = F5TTS()
kw = dict(ref_file=REF, ref_text=ref_text, gen_text=TEXT, remove_silence=True,
          cross_fade_duration=0.15, speed=SPEED, nfe_step=NFE, cfg_strength=CFG)
if SEED >= 0: kw["seed"] = SEED
wav, sr, _ = f5.infer(**kw)
tmp = os.path.join(OUT, f"_{LABEL}.wav"); sf.write(tmp, wav, sr)
mp3 = os.path.join(OUT, f"START_{LABEL}.mp3")
subprocess.run(["ffmpeg","-y","-i",tmp,"-ar","24000","-b:a","192k",mp3], check=True, capture_output=True)
os.remove(tmp)
print(f"WROTE {mp3}", flush=True)

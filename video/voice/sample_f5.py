import os, subprocess
from f5_tts.api import F5TTS
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
REF  = os.path.join(HERE, "reference", "ref_main.wav")
OUT  = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

# Same opening confession as the Chatterbox samples, for a direct A/B.
TEXT = ("Hey. Okay, small confession before we get into it, because you're gonna notice. "
        "That research report I turned in, the one the counselor uses to keep tabs on my projects? "
        "It's old. And honestly, I had an AI help me throw it together a while back, "
        "just so there'd be something on file. The actual work's been going on since then, "
        "and this video is me finally showing you what it really is.")

REFTXT = os.path.splitext(REF)[0] + ".txt"
ref_text = open(REFTXT, encoding="utf-8").read().strip() if os.path.exists(REFTXT) else ""

print("loading F5-TTS (first run downloads the model)...", flush=True)
f5 = F5TTS()   # F5TTS_v1_Base

# ref_text supplied -> no ASR at render time; emotion/tone come from the reference clip.
wav, sr, _ = f5.infer(ref_file=REF, ref_text=ref_text, gen_text=TEXT,
                      remove_silence=True, cross_fade_duration=0.15, speed=1.0)

tmp = os.path.join(OUT, "_f5.wav"); sf.write(tmp, wav, sr)
mp3 = os.path.join(OUT, "START_f5.mp3")
subprocess.run(["ffmpeg","-y","-i",tmp,"-ar","24000","-b:a","192k",mp3],
               check=True, capture_output=True)
os.remove(tmp)
print("WROTE", mp3, flush=True)
print("DONE", flush=True)

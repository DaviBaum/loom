import os, re, subprocess
from chatterbox.tts import ChatterboxTTS
import torchaudio as ta

HERE = os.path.dirname(os.path.abspath(__file__))
REF  = os.path.join(HERE, "reference", "ref_a_01m30.wav")
OUT  = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)

# The REAL start of the script — the confession. Conversational, makes sense on its own.
TEXT = ("Hey. Okay, small confession before we get into it, because you're gonna notice. "
        "That research report I turned in, the one the counselor uses to keep tabs on my projects? "
        "It's old. And honestly, I had an AI help me throw it together a while back, "
        "just so there'd be something on file. The actual work's been going on since then, "
        "and this video is me finally showing you what it really is.")

# Group sentences into ~240-char chunks so prosody flows across sentence breaks
# (one-sentence-at-a-time is what makes it sound clipped / robotic).
sents = [s.strip() for s in re.findall(r'[^.!?]*[.!?]+', TEXT) if s.strip()]
chunks, cur = [], ""
for s in sents:
    if len(cur) + len(s) + 1 <= 240: cur = (cur + " " + s).strip()
    else: chunks.append(cur); cur = s
if cur: chunks.append(cur)

print("loading Chatterbox...", flush=True)
m = ChatterboxTTS.from_pretrained(device="cuda")

def render(label, exag, cfg):
    wavs = []
    for i, c in enumerate(chunks):
        w = m.generate(c, audio_prompt_path=REF, exaggeration=exag, cfg_weight=cfg)
        p = os.path.join(OUT, f"_s{i}.wav"); ta.save(p, w, m.sr); wavs.append(p)
        print(f"  {label} chunk {i+1}/{len(chunks)}", flush=True)
    lst = os.path.join(OUT, "_list.txt")
    with open(lst, "w") as f:
        for w in wavs: f.write(f"file '{w.replace(os.sep,'/')}'\n")
    mp3 = os.path.join(OUT, f"{label}.mp3")
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,
                    "-ar","24000","-b:a","192k",mp3], check=True, capture_output=True)
    for w in wavs: os.remove(w)
    os.remove(lst)
    print("WROTE", mp3, flush=True)

# cfg 0.3 = natural pacing (the key to un-robotic). Two warmth levels to pick from.
render("START_natural", 0.50, 0.30)
render("START_warm",    0.62, 0.30)
print("DONE", flush=True)

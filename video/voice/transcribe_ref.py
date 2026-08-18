"""One-time: transcribe the reference clip so F5 gets an accurate ref_text
(better cloning) and never has to run the ASR pipeline during rendering.
Feeds a numpy array to Whisper so no file-decoder (torchcodec) is involved."""
import os, sys, soundfile as sf, numpy as np, torch, torchaudio
from transformers import pipeline

HERE = os.path.dirname(os.path.abspath(__file__))
REF  = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "reference", "ref_a_01m30.wav")
TXT  = os.path.splitext(REF)[0] + ".txt"

data, sr = sf.read(REF, dtype="float32")
if data.ndim > 1: data = data.mean(axis=1)
if sr != 16000:
    data = torchaudio.functional.resample(torch.from_numpy(data), sr, 16000).numpy()

print("loading whisper-large-v3-turbo (first run downloads ~1.6GB)...", flush=True)
asr = pipeline("automatic-speech-recognition",
               model="openai/whisper-large-v3-turbo",
               device=0 if torch.cuda.is_available() else -1,
               torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32)
res = asr({"array": data, "sampling_rate": 16000}, chunk_length_s=30,
          generate_kwargs={"task": "transcribe", "language": "en"})
text = " ".join(res["text"].split()).strip()
open(TXT, "w", encoding="utf-8").write(text)
print("REF_TEXT ->", TXT, flush=True)
print(">>>", text, flush=True)

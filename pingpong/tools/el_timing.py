"""ElevenLabs narration (audio/vo.mp3, one take) -> assets/vo/vo.wav + timing.json (word times from the ElevenLabs response, audio tags dropped)."""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); SR = 48000
RAW = json.load(open(os.path.join(HERE, "el_words.json")))
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "audio", "vo.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64); x *= 10 ** (-3 / 20) / np.max(np.abs(x))
os.makedirs(os.path.join(ROOT, "assets", "vo"), exist_ok=True)
w = wave.open(os.path.join(ROOT, "assets", "vo", "vo.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
words = [q for q in RAW if not q["text"].startswith("[")]
lines, cur = [], []
for q in words:
    cur.append({"w": q["text"], "t0": q["start"], "t1": q["end"]})
    if q["text"].endswith((".", "?")): lines.append(cur); cur = []
tm = [{"i": k, "id": f"v{k+1}", "text": " ".join(a["w"] for a in ln), "t0": ln[0]["t0"], "t1": ln[-1]["t1"], "words": ln} for k, ln in enumerate(lines)]
json.dump({"duration": tm[-1]["t1"], "lines": tm}, open(os.path.join(ROOT, "assets", "vo", "timing.json"), "w"), indent=1)
for l in tm: print(round(l["t0"], 2), round(l["t1"], 2), l["text"])

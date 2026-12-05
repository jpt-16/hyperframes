"""Lay the voice lines on one track at designed times -> assets/vo.wav, words.json (word times on the video clock), script.txt."""
import json, subprocess, wave, numpy as np
SR = 48000
AT = {"h1": 0.0, "s1": 3.2, "s2": 8.0, "b1": 12.0, "b2": 18.2, "b3": 24.4, "t1": 30.0, "t2": 34.2, "c1": 38.2}
D = 42.0
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
buf = np.zeros(int(D * SR)); lines = []
for ln in json.load(open("assets/vo/lines.json")):
    x = load(f"assets/vo/{ln['i']:02d}.wav"); nz = np.where(np.abs(x) > 0.004)[0]; a = max(0, nz[0] - int(0.01 * SR)); x = x[a: nz[-1] + int(0.05 * SR)]
    t = AT[ln["id"]]; buf[int(t * SR): int(t * SR) + len(x)] += x
    words = [{"w": w["w"], "t0": round(t + w["start"] - a / SR, 3), "t1": round(t + w["end"] - a / SR, 3)} for w in ln["words"]]
    lines.append({"id": ln["id"], "text": ln["text"], "t0": round(t, 2), "t1": round(t + len(x) / SR, 2), "words": words})
buf *= 10 ** (-3 / 20) / np.max(np.abs(buf))
w = wave.open("assets/vo.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes()); w.close()
json.dump({"duration": D, "lines": lines}, open("words.json", "w"), indent=1)
open("script.txt", "w").write("Baseball Decoded: Second base reel (voice: Kokoro am_michael). Times are seconds on the video clock.\n\n" + "\n".join(f"[{l['t0']:5.2f} - {l['t1']:5.2f}]  {l['text']}" for l in lines) + "\n\nFinal frame (40.2 - 42.0): matches the opening so the Reel loops.\n")
print(open("script.txt").read())

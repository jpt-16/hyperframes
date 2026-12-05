"""Voice + sound effects + quiet bed -> assets/mix.wav (-14 LUFS). Local sfx, synthesized extras, generated bed (no HeyGen sign-in)."""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.join("..", "jtb-shorts", "lib"))
from mix import read, master, ANCHOR
from audio import SR, make_bed
D = 42.0; n = int(D * SR)
db = lambda g: 10 ** (g / 20)
CUES = json.load(open("tools/cues.json"))
rng = np.random.default_rng(5)
def st(x): x = x / max(1e-9, np.max(np.abs(x))); return np.stack([x, x], 1)
def synth(name):
    t = np.arange(int(0.9 * SR)) / SR
    if name == "page":      # paper swish: band-limited noise burst with a quick rise and fall
        m = int(0.16 * SR); nz = rng.standard_normal(m); k = np.ones(6) / 6; nz = nz - np.convolve(nz, k, "same")
        e = np.sin(np.linspace(0, np.pi, m)) ** 1.5; return st(nz * e)
    if name == "womp":      # sad trombone-ish slide
        f = 330 * np.exp(-t * 0.9); ph = 2 * np.pi * np.cumsum(f) / SR
        x = (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.exp(-t * 2.2); return st(x)
    if name == "ding":
        t2 = t[: int(0.7 * SR)]; x = (np.sin(2 * np.pi * 1760 * t2) + 0.6 * np.sin(2 * np.pi * 2637 * t2)) * np.exp(-t2 * 7); return st(x)
LEVEL = {"impact": -3.0, "whoosh": -6.0, "glove": -1.0, "tick": -6.0, "popup": -8.0, "riser-m": -7.0, "riser-s": -6.0, "tap": -3.0, "hit": -3.0, "page": -8.0, "womp": -5.0, "ding": -6.0}
fx = np.zeros((n, 2)); cache = {}
for name, t, g in CUES:
    if name in ("page", "womp", "ding"): x = cache.setdefault(name, synth(name))
    else: x = cache.setdefault(name, read(os.path.join("assets", "sfx", f"{name}.wav")))
    lvl = LEVEL.get(name, -8.0)
    a = ANCHOR.get(name); stt = t - len(x) / SR if a == "end" else (t - np.argmax(np.abs(x).sum(1)) / SR if a == "peak" else t)
    i = int(round(stt * SR)); j = min(n, i + len(x))
    if i < 0: x = x[-i:]; i = 0
    if j > i: fx[i:j] += x[: j - i] * db(lvl + g)
crowd = read("assets/sfx/crowd.wav"); crowd = np.concatenate([crowd] * (n // len(crowd) + 1))[:n]; fx += crowd * db(-30)
make_bed("assets/bed.wav", D, 41.0, style="pulse", seed=412)
bed = read("assets/bed.wav")[:n]; bed = np.pad(bed, ((0, n - len(bed)), (0, 0)))
vo = read("assets/vo.wav")[:n]; vo = np.pad(vo, ((0, n - len(vo)), (0, 0)))
env = np.convolve(np.abs(vo).mean(1), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
duck = db(-8 * np.clip(env / 0.05, 0, 1)); duck = np.convolve(duck, np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
music = bed * duck[:, None] * db(-17)
full = (fx + music) * db(-6) + vo
def wav(path, x):
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * 0.5, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wav(".pre.wav", full); m = master(".pre.wav", "assets/mix.wav"); os.remove(".pre.wav"); print(m)

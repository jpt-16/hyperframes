"""Voice + sound effects + quiet bed -> assets/mix.wav (-14 LUFS). Local sfx and a generated bed (no HeyGen sign-in)."""
import json, os, sys, wave
import numpy as np
sys.path.insert(0, os.path.join("..", "jtb-shorts", "lib"))
from mix import read, master, ANCHOR
from audio import SR, make_bed
D = 42.0; n = int(D * SR)
T = json.load(open("tools/times.json"))
db = lambda g: 10 ** (g / 20)
CUES = []   # (sfx, time, dB)
def cue(name, t, g=0.0): CUES.append((name, t, g))
for t in [1.49, 3.0, T["s1"] - 0.05, 4.55, 6.45, 8.2, 9.45, 9.95, 11.95, 13.05, 14.2, 14.9, 15.55, 18.15, 20.0, 21.0, 24.4, 25.5, 27.0, 28.4, 31.5, 34.4, 35.85, 38.15, 40.15]: cue("whoosh", t, -12)
for t in [12.07, 18.26, 24.51, 6.5]: cue("tick", t, -2)
for t in [4.7, 12.15, 24.6]: cue("CRACK", t, 0)
cue("tap", 18.4, -2)
for t in [5.5, 13.1, 13.85, 15.6, 19.6, 20.65, 25.9, 29.08]: cue("glove", t, -3)
for t in [13.8, 15.6, 20.5]: cue("popup", t, -10)
cue("riser-m", 29.42, -3)
cue("impact", 30.0, 2); cue("impact", 35.95, -3); cue("impact", 38.15, -6); cue("impact", 1.49, -9); cue("impact", 0.0, -9)
def crack(rng):
    t = np.arange(int(0.6 * SR)) / SR
    click = rng.standard_normal(len(t)) * np.exp(-t / 0.0025)
    ring = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / d) for f, a, d in [(1150, .55, .05), (1720, .4, .035), (2380, .3, .025), (640, .3, .07)])
    x = click * 0.9 + ring + np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.03) * 0.5
    x /= np.max(np.abs(x)); return np.stack([x, x], 1)
LEVEL = {"impact": -3.0, "whoosh": -6.0, "glove": -1.0, "tick": -6.0, "popup": -8.0, "riser-m": -7.0, "tap": -3.0}
fx = np.zeros((n, 2)); cache = {}; rng = np.random.default_rng(9)
for name, t, g in CUES:
    if name == "CRACK": x = crack(rng); lvl = -3.0
    else: x = cache.setdefault(name, read(os.path.join("assets", "sfx", f"{name}.wav"))); lvl = LEVEL.get(name, -8.0)
    a = ANCHOR.get(name); st = t - len(x) / SR if a == "end" else (t - np.argmax(np.abs(x).sum(1)) / SR if a == "peak" else t)
    i = int(round(st * SR)); j = min(n, i + len(x))
    if i < 0: x = x[-i:]; i = 0
    if j > i: fx[i:j] += x[: j - i] * db(lvl + g)
crowd = read("assets/sfx/crowd.wav"); crowd = np.concatenate([crowd] * (n // len(crowd) + 1))[:n]; fx += crowd * db(-30)
make_bed("assets/bed.wav", D, 41.0, style="pulse", seed=311)
bed = read("assets/bed.wav")[:n]; bed = np.pad(bed, ((0, n - len(bed)), (0, 0)))
vo = read("assets/vo.wav")[:n]; vo = np.pad(vo, ((0, n - len(vo)), (0, 0)))
env = np.convolve(np.abs(vo).mean(1), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
duck = db(-8 * np.clip(env / 0.05, 0, 1)); duck = np.convolve(duck, np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
music = bed * duck[:, None] * db(-17)
# the silence before the twist: everything but the voice is cut for 0.55 s, then released
gate = np.ones(n); a, b = int(29.45 * SR), int(30.0 * SR); gate[a:b] = 0; gate[a - int(0.04 * SR):a] = np.linspace(1, 0, int(0.04 * SR))
full = (fx + music) * gate[:, None] * db(-6) + vo
def wav(path, x):
    w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * 0.5, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
wav(".pre.wav", full); m = master(".pre.wav", "assets/mix.wav"); os.remove(".pre.wav"); print(m)

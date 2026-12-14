"""ElevenLabs narration (audio/vo.mp3, one take) -> assets/vo/vo.wav + timing.json.
This take came back without word timestamps, so the speech segments are measured from the audio (ffmpeg silencedetect) and the words inside each segment are spread by letter count."""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); SR = 48000
SEG = [(0.0, 3.16, "Why is the best hitter on the team giving up an out on purpose?"), (3.49, 5.31, "He's trading his at-bat for a base."),
 (5.64, 8.45, "The runner moves up, and the bunter is usually out at first."), (8.83, 10.12, "Is one base worth an out?"), (10.51, 11.09, "Sometimes."),
 (11.44, 13.47, "A runner on second can score on a single,"), (13.70, 16.66, "and that same single only moves a runner on first to second."),
 (17.08, 18.73, "So why do analysts argue about it?"), (19.16, 20.39, "Because outs are limited."), (20.77, 23.83, "Give one away early and you've used a third of your chances in that inning."),
 (24.24, 26.11, "So when does it actually pay off?"), (26.45, 27.64, "Late in a close game,"), (27.84, 29.15, "when one run decides it,"), (29.39, 30.97, "and with a weak hitter at the plate."),
 (31.40, 32.95, "And how does a defense fight back?"), (33.34, 36.51, "The corner infielders charge the plate to take away the easy bunt."), (36.82, 38.27, "So how do you beat the charge?"),
 (38.57, 39.95, "That's a story for the next one."), (40.22, 41.55, "Follow so you don't miss it.")]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "audio", "vo.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64); x *= 10 ** (-3 / 20) / np.max(np.abs(x))
os.makedirs(os.path.join(ROOT, "assets", "vo"), exist_ok=True)
w = wave.open(os.path.join(ROOT, "assets", "vo", "vo.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
timing = []
for k, (a, b, text) in enumerate(SEG):
    ws = text.split(); n = [len(q) + 1 for q in ws]; tot = sum(n); t = a; out = []
    for q, m in zip(ws, n): out.append({"w": q, "t0": round(t, 3), "t1": round(t + (b - a) * m / tot * 0.92, 3)}); t += (b - a) * m / tot
    timing.append({"i": k, "id": f"v{k+1}", "text": text, "t0": a, "t1": b, "words": out})
json.dump({"duration": SEG[-1][1], "lines": timing}, open(os.path.join(ROOT, "assets", "vo", "timing.json"), "w"), indent=1)
print("duration", SEG[-1][1], "file", round(len(x) / SR, 2))

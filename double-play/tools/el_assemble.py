"""ElevenLabs narration (assets/el/vo.mp3, one take with [pause] tags) -> assets/vo/vo.wav + timing.json.
The take is cut into the script's four blocks at its pauses and each block is laid at its section anchor (2, 8, 16, 24 s)."""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, "..", "assets"); SR = 48000
W = """Ground .08 .32|ball .4 .48|to .56 .64|short. .8 1.08|Runner 1.28 1.44|breaking 1.52 1.76|from 1.84 1.92|first. 2 2.4|Second 2.56 2.72|base 2.8 2.96|has 3.08 3.2|one 3.28 3.44|job. 3.52 3.8|
Most 4.32 4.48|people 4.56 4.8|think 4.88 4.96|he 5.04 5.12|catches 5.2 5.52|it, 5.6 5.8|then 5.84 6.08|turns. 6.16 6.84|Watch 6.88 7.04|his 7.16 7.28|feet 7.36 7.52|instead. 7.6 8.18|
His 8.56 8.8|feet 8.84 9.04|move 9.16 9.28|before 9.52 9.76|the 9.84 9.92|ball 10 10.08|arrives. 10.16 10.84|Catch, 10.88 11.36|touch 11.44 11.6|the 11.68 11.76|bag, 11.88 12.24|throw. 12.56 12.96|One 13.04 13.12|motion, 13.2 13.653|with 13.707 13.76|the 13.84 13.92|runner 14.04 14.16|bearing 14.24 14.56|down. 14.72 15.28|
The 15.425 15.44|turn 15.56 15.68|starts 15.76 16.08|before 16.32 16.56|the 16.64 16.72|catch. 16.88 17.36|Send 17.44 17.52|this 17.6 17.68|to 17.72 17.76|your 17.84 17.92|second 18.04 18.16|baseman. 18.28 18.88"""
AT = [2.0, 8.0, 16.0, 24.0]; PAD_A, PAD_B = 0.06, 0.25
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(A, "el", "vo.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64)
blocks = [[(w.split()[0], float(w.split()[1]), float(w.split()[2])) for w in b.split("|")] for b in W.replace("\n", "").split("||")] if "||" in W else None
blocks = [[(p[0], float(p[1]), float(p[2])) for p in (w.split() for w in line.strip().strip("|").split("|"))] for line in W.split("\n")]
end = max(AT) + 8; buf = np.zeros(int(30 * SR)); timing = []
for k, (b, at) in enumerate(zip(blocks, AT)):
    s0 = max(0, b[0][1] - PAD_A); s1 = b[-1][2] + PAD_B
    seg = x[int(s0 * SR): int(s1 * SR)]; off = at - (b[0][1] - s0)
    i = int(round(off * SR)); buf[i:i + len(seg)] += seg
    timing.append({"i": k, "id": f"v{k+1}", "text": " ".join(w[0] for w in b), "t0": round(at, 3), "t1": round(at + b[-1][2] - b[0][1], 3),
                   "words": [{"w": w[0], "t0": round(at + w[1] - b[0][1], 3), "t1": round(at + w[2] - b[0][1], 3)} for w in b]})
D = timing[-1]["t1"]; buf = buf[: int((D + 0.3) * SR)]
buf *= 10 ** (-3 / 20) / np.max(np.abs(buf))
w = wave.open(os.path.join(A, "vo", "vo.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((buf * 32767).astype(np.int16).tobytes()); w.close()
json.dump({"duration": D, "lines": timing}, open(os.path.join(A, "vo", "timing.json"), "w"), indent=1)
for t in timing: print(f"{t['t0']:6.2f}-{t['t1']:6.2f}  {t['text']}")
print("duration", D)

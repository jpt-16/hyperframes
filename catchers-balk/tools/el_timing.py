"""ElevenLabs narration (audio/vo.mp3, one take) -> assets/vo/vo.wav + timing.json (word times from the ElevenLabs response; no cutting, the take is used as generated)."""
import json, os, subprocess, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); SR = 48000
W = """He .145 .16|scoops .24 .56|the .6 .64|pitch .72 .88|with .96 1.04|his 1.12 1.2|mask. 1.28 1.76|
Every 1.92 2.16|runner 2.24 2.48|moves 2.6 2.72|up. 2.8 3.16|
Everyone 3.36 3.68|calls 3.8 3.92|it 3.96 4|a 4.08 4.12|catcher's 4.16 4.56|balk. 4.64 5.04|
But 5.2 5.28|only 5.36 5.52|a 5.6 5.68|pitcher 5.8 6|can 6.08 6.24|balk. 6.28 6.72|
It's 6.947 7.04|actually 7.12 7.44|a 7.52 7.6|detached 7.68 7.92|equipment 8.08 8.4|rule. 8.48 9|
Mask 9.04 9.28|touches 9.36 9.6|a 9.64 9.68|pitched 9.76 10|ball, 10.12 10.4|everyone 10.56 10.88|gets 10.96 11.12|a 11.2 11.307|base. 11.413 11.76|
A 12 12.08|real 12.16 12.4|catcher's 12.48 12.88|balk 12.933 13.04|exists 13.12 13.52|though. 13.76 14.08|
Intentional 14.16 14.64|walk. 14.72 15.36|
Catcher 15.4 15.68|leaves 15.76 15.92|the 16 16.08|box 16.2 16.32|early. 16.4 17|
The 17.04 17.12|catcher 17.24 17.44|makes 17.52 17.68|the 17.72 17.76|mistake. 17.88 18.44|
The 18.48 18.56|pitcher 18.68 18.88|gets 18.96 19.12|the 19.16 19.2|balk. 19.28 19.92|
In 20.057 20.08|the 20.12 20.16|majors, 20.28 20.72|they 20.8 20.88|just 20.96 21.04|signal 21.2 21.36|the 21.44 21.52|walk 21.64 21.76|now. 21.88 22.32|
No 22.36 22.4|pitch, 22.48 23.04|no 23.08 23.12|balk. 23.2 23.92|
Send 24 24.16|this 24.24 24.4|to 24.44 24.48|a 24.56 24.64|catcher. 24.72 25.36"""
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "audio", "vo.mp3"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32).astype(np.float64)
x *= 10 ** (-3 / 20) / np.max(np.abs(x))
os.makedirs(os.path.join(ROOT, "assets", "vo"), exist_ok=True)
w = wave.open(os.path.join(ROOT, "assets", "vo", "vo.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
timing = []
for k, line in enumerate(W.split("\n")):
    ws = [(p[0], float(p[1]), float(p[2])) for p in (q.split() for q in line.strip().strip("|").split("|"))]
    timing.append({"i": k, "id": f"v{k+1}", "text": " ".join(a[0] for a in ws), "t0": ws[0][1], "t1": ws[-1][2], "words": [{"w": a[0], "t0": a[1], "t1": a[2]} for a in ws]})
D = timing[-1]["t1"]
json.dump({"duration": D, "lines": timing}, open(os.path.join(ROOT, "assets", "vo", "timing.json"), "w"), indent=1)
for t in timing: print(f"{t['t0']:6.2f}-{t['t1']:6.2f}  {t['text']}")
print("duration", D, "file", round(len(x) / SR, 2))

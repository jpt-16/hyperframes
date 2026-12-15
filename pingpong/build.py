"""'Hit like ping pong' (1080x1920, about 35 s). Picture follows the ElevenLabs voiceover's word times (assets/vo/timing.json).
Sound is ElevenLabs only (audio/*.mp3: the voiceover and eight effects, each generated once); no music, no other sound source.

    python3 tools/el_timing.py        # audio/vo.mp3 -> assets/vo/vo.wav + timing.json
    python3 build.py                  # index.html + assets/mix.wav (ElevenLabs voice + effects, -14 LUFS) + CUES.md
    node render_par.js . <chunk dir> 30 <dur> 90 <port>

The mask scoop is an illustration of the rule, not a real play; the rule wording follows the brief (MLB: a pitched ball that touches detached equipment awards each runner one base;
a balk is charged to the pitcher; MLB intentional walks no longer need pitches).
"""
import json, math, os, subprocess, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "jtb-shorts", "lib"))
from comp import Comp, o, esc

P = json.load(open(os.path.join(HERE, "assets", "play.json")))
TM = json.load(open(os.path.join(HERE, "assets", "vo", "timing.json")))
D = round(TM["duration"] + 0.04, 2)                                    # the video ends right after the last word
Y, CYAN, WHITE, HOT, MUTED, GREEN, RED, AMBER = "#FFD84D", "#56D1FF", "#F4F6F8", "#FF6A3D", "#AEB8C6", "#3DD68C", "#FF4D4D", "#FFB547"
BLUE = "#4DA3FF"
SR = 48000
WORD = {}                                                              # first start of each (line index, word index) for cues
def W(line, k): return TM["lines"][line]["words"][k]["t0"]

SHOTS = []
def shot(a, b, cam, vs, ts, **kw):
    SHOTS.append(dict(a=round(a, 4), b=round(b, 4), cam=cam, vs=[round(x, 4) for x in vs], ts=[round(x, 4) for x in ts], **kw))

# ---------------------------------------------------------------- ping pong (a rally, two players, a table) against the hitter at the plate; both tracked by the eyes
NEVER = 1e9
TCON = P["pitches"]["fb"]["t_contact"]
K = lambda k: round(TCON + k, 4)
SEG = 1.3                                                           # seconds between paddle hits in the rally (hit i at i*SEG; the near player hits at even i)
hit = lambda who, **kw: dict(who=who, rel=0.0, hit=who, **kw)
YOUNG, OKAY = hit("young"), hit("okay")
TOPP, BOTP = [0, 0, 1080, 960], [0, 960, 1080, 960]
FACE = dict(c0=[11.5, 4.2, -0.3], c1=[10.9, 4.15, -0.3], l=[-2.4, 3.6, -0.4], f0=46)
FACE2 = dict(c0=[6.6, 4.9, -0.6], c1=[6.2, 4.85, -0.5], l=[-2.4, 4.5, -0.3], f0=56)
LEGS = dict(c0=[7.6, 1.9, -2.6], c1=[6.8, 2.3, -2.2], l=[-1.6, 1.9, -0.2], f0=46, close=1)
HANDSC = dict(c0=[5.6, 5.4, -3.6], c1=[4.8, 5.2, -3.2], l=[-2.8, 4.8, -0.2], f0=42, close=1)
TQ2 = dict(c0=[8.0, 4.6, -7.0], c1=[6.9, 4.5, -6.0], l=[-2.6, 3.5, -0.3], f0=44)
FOLC = dict(c0=[-1.6, 6.6, 11.5], c1=[-1.3, 7.6, 9.8], l=[-0.8, 2.6, -15.0], f0=34, f1=40, lag=0.3, fw=0.4, bglow=1)
PUSHY = dict(c0=[11.5, 4.2, -0.3], c1=[8.2, 4.6, -0.6], l=[-2.4, 3.6, -0.4], l1=[-2.4, 4.0, -0.4], f0=46, f1=40)
PPE = dict(c0=[2.6, 6.6, 15.5], c1=[2.0, 6.2, 14.0], l=[0, 3.0, -3.0], f0=44)                    # behind the near player, down the table
PPF = dict(c0=[-2.6, 6.6, -15.5], c1=[-2.0, 6.2, -14.0], l=[0, 3.0, 3.0], f0=44)                 # behind the far player
PPQ = dict(c0=[15.0, 10.5, 15.0], c1=[14.0, 10.0, 13.5], l=[0, 2.6, 0.0], f0=48)                   # three-quarter, above the table
PPL = dict(c0=[6.5, 4.2, 9.5], c1=[5.8, 4.2, 8.6], l=[0, 3.0, -1.0], f0=44)                     # low, on the ball
pp = lambda a, b: dict(pp=1, glow=1)
VBRAND = round(D - 1.4, 2)
L_ = TM["lines"]; T0 = [l["t0"] for l in L_]
A1, A2, A3, A4, A5, A6, A7, A8, A9, A10, A11, A12, A13, A14, A15, A16 = [round(t - 0.05, 3) for t in T0[1:17]]
H1 = 1.0
shot(0.0, H1, "world", [0.0, H1], [3.0, 3.0], pp=1, glow=1, **PPQ)
shot(H1, A1, "world", [H1, A1], [3.0, 3.9], pp=1, glow=1, **PPQ)
shot(A1, 3.4, "world", [A1, 3.4], [1.2, 2.0], pp=1, **PPE)
shot(3.4, A2, "world", [3.4, A2], [2.0, 3.1], pp=1, **PPF)
shot(A2, A3, "world", [A2, A3], [2.4, 4.2], pp=1, glow=1, eyes=1, **PPE)
shot(A3, 7.4, "world", [A3, 7.4], [K(-1.0), K(-0.2)], hit=OKAY, **FACE)
shot(7.4, A4, "world", [7.4, A4], [K(-0.2), K(0.5)], hit=OKAY, ghost=0.014, **TQ2)
shot(A4, 10.3, "world", [A4, 10.3], [K(-1.0), K(-0.6)], hit=OKAY, **FACE)
shot(10.3, 11.1, "world", [10.3, 11.1], [K(-0.6), K(-0.4)], hit=OKAY, hl=dict(hands=[10.3, 11.1]), **HANDSC)
shot(11.1, 11.95, "world", [11.1, 11.95], [K(-0.4), K(-0.2)], hit=OKAY, hl=dict(hip=[11.1, 11.95]), **LEGS)
shot(11.95, A5, "world", [11.95, A5], [K(-0.2), K(0.0)], hit=OKAY, eyes=1, **FACE)
shot(A5, 15.5, "world", [A5, 15.5], [K(-1.0), K(-0.1)], hit=YOUNG, bal=[A5, NEVER], **FACE)
shot(15.5, A7, "world", [15.5, A7], [K(-0.1), K(0.6)], hit=YOUNG, bal=[A5, NEVER], **TQ2)
shot(A7, A8, "world", [A7, A8], [3.9, 5.0], pp=1, **PPQ)
shot(A8, A9, "world", [A8, A9], [5.2, 7.0], pp=1, glow=1, eyes=1, **PPL)
shot(A9, A10, "world", [A9, A10], [6.2, 7.9], pp=1, **PPE)
shot(A10, A12, "world", [A10, A12], [0.0, 0.0], panes=[dict(rect=TOPP, pp=1, glow=1, vs=[A10, A12], ts=[7.8, 9.8], c0=[14.0, 9.5, 14.0], c1=[13.0, 9.0, 12.5], l=[0, 2.7, 0.0], f0=50),
    dict(rect=BOTP, hit=OKAY, vs=[A10, A12], ts=[K(-0.85), K(0.4)], **FACE2)])
shot(A12, A13, "world", [A12, A13], [K(0.0), K(1.4)], hit=OKAY, streak=1, **FOLC)
shot(A13, A14, "world", [A13, A14], [K(-1.0), K(-0.3)], hit=OKAY, **FACE)
shot(A14, A15, "world", [A14, A15], [K(-0.3), K(0.1)], hit=OKAY, eyes=1, ghost=0.014, **FACE)
shot(A15, D, "world", [A15, D], [K(-0.5), K(0.5)], hit=OKAY, **PUSHY)
for x, y in zip(SHOTS, SHOTS[1:]): assert abs(x["b"] - y["a"]) < 1e-3 and x["b"] > x["a"], (x, y)
CUTS = [x["a"] for x in SHOTS[1:]]

# ---------------------------------------------------------------- overlays
c = Comp(D, 30)
PINS = []
c.clip("fieldl", 0, D, '<canvas id="field-gl" width="1080" height="1920" data-layout-ignore></canvas>', cls="layer", style="z-index:1")
c.clip("shade", 0, D, '<div class="shade-top"></div><div class="shade-bot"></div>', cls="layer", style="z-index:3")
c.clip("flash", 0, D, '<div class="flash" id="flash"></div>', cls="layer", style="z-index:40")
for f in CUTS:
    c.set("#flash", '{"opacity":0.2}', f); c.to("#flash", o(opacity=0, duration=0.1, ease="power2.out"), f + 0.001)
def pop(sel, t, dy=24):
    c.ft(sel, o(opacity=0, y=dy, scale=0.96), o(opacity=1, y=0, scale=1, duration=0.26, ease="back.out(1.7)"), t)
def title(tid, t0, t1, lines, top, cls="big", anim=True):
    k, spans = 0, []
    for ln, acc in lines:
        ws = []
        for w in ln.split(): ws.append(f'<span class="tw" id="{tid}{k}">{esc(w)}</span>'); k += 1
        spans.append(f'<span class="tl{(" " + acc) if acc else ""}">{" ".join(ws)}</span>')
    c.clip(tid, t0, t1, f'<div class="ttl {cls}" id="{tid}x" style="top:{top}px">{"".join(spans)}</div>', cls="layer", style="z-index:22")
    if anim:
        for i in range(k): c.ft(f"#{tid}{i}", o(opacity=0, scale=1.45, filter="blur(10px)"), o(opacity=1, scale=1, filter="blur(0px)", duration=0.16, ease="power3.out"), t0 + 0.05 * i)
def chip(cid, t0, t1, html, top, cls=""):
    c.clip(cid, t0, t1, f'<div class="chip {cls}" id="{cid}x" style="top:{top}px">{html}</div>', cls="layer", style="z-index:13"); pop(f"#{cid}x", t0, 10)
def tag(tid, t0, t1, text, top=290):
    c.clip(tid, t0, t1, f'<div class="stag" id="{tid}x" style="top:{top}px">{esc(text)}</div>', cls="layer", style="z-index:22"); pop(f"#{tid}x", t0, 12)
def spd(sid, t0, t1, text):
    c.clip(sid, t0, t1, f'<div class="spd on">{esc(text)}</div>', cls="layer", style="z-index:30")
def state(sid, t0, t1, bases, outs):                                  # the base-state widget (as in right-out): the diamond, the runners, the outs
    pos = {"b2": (50, 8), "b1": (88, 46), "b3": (12, 46), "home": (50, 84)}
    sq = "".join(f'<rect x="{x - 9}" y="{y - 9}" width="18" height="18" transform="rotate(45 {x} {y})" fill="{"#FFD84D" if k in bases else "#1b2330"}" stroke="#F4F6F8" stroke-width="2.5"/>' for k, (x, y) in pos.items())
    dots = "".join(f'<circle cx="{34 + 16 * i}" cy="112" r="6" fill="{"#FF4D4D" if i < outs else "none"}" stroke="#F4F6F8" stroke-width="2"/>' for i in range(3))
    html = f'<div class="bs"><svg viewBox="0 0 100 124" width="190" height="236"><polygon points="50,8 88,46 50,84 12,46" fill="none" stroke="rgba(244,246,248,.35)" stroke-width="2"/>{sq}{dots}</svg><b>{outs} OUT{"S" if outs != 1 else ""}</b></div>'
    c.clip(sid, t0, t1, html, cls="layer", style="z-index:15")

L = TM["lines"]
title("t1", 0.0, 1.75, [("What can ping pong", ""), ("teach a hitter?", "yl")], 300, "hook", anim=False)
spd("s0", 0.0, H1, "FREEZE"); spd("s1", H1, A1, "SLOW MOTION")
tag("g1t", A1, A3, "THE PING PONG RULE")
chip("k1", A2, A3, "WATCH THE BALL", 1540, "sm yl")
tag("g2t", A3, A7, "AT THE PLATE")
chip("k2", 10.35, 11.1, "HANDS HERE", 1540, "sm bl"); chip("k3", 11.15, 11.95, "HIPS THERE", 1540, "sm bl"); chip("k4", 12.0, A5, "EYES EVERYWHERE", 1540, "sm or")
chip("k5", A5, 16.4, "ATTENTION ON THE BODY", 1540, "sm or"); chip("k6", 16.45, A7, "OFF THE BALL", 1540, "sm rd")
tag("g3t", A7, A15, "THE FIX")
chip("k7", A8, A9, "PICKS IT UP EARLY", 1540, "sm yl"); chip("k8", A9, A10, "THE BODY LEARNED THE REST", 1540, "sm yl")
chip("k9", A10, A12, "REPS TEACH THE BODY", 1540, "sm gr")
chip("k10", A12, A13, "GAME TIME: THE TARGET", 1540, "sm yl")
chip("k11", A14, D - 1.45, "ONE THING: SEE THE BALL", 1540, "sm gr")
spd("s2", A1, A3, "SLOW MOTION"); spd("s3", A3, A7, "SLOW MOTION"); spd("s4", A8, A10, "SLOW MOTION"); spd("s5", A12, A13, "SLOW MOTION")

# ---------------------------------------------------------------- captions: balanced chunks of 2-4 words per sentence, timed to the voiceover's word times
KEY = {"ping","pong","hips","ball","react","eyes","cues","hands","attention","body","target","early","reads","reps","talent","see","plate","hitter","hitter", "out", "base", "runner", "bunter", "analysts", "argue", "outs", "limited", "third", "chances", "late", "close", "run", "weak", "defense", "charge", "corner", "infielders", "bunt", "follow", "sometimes", "single", "second", "first"}
CAPT = [(0.0, 1.75, "Hit like you play ping pong.")]                        # frame 0: the small hook caption
for li, ln in enumerate(L):
    if li == 0: continue                                              # the first sentence is the hook text
    wd = ln["words"]; sent, cur = [], []
    for n, w in enumerate(wd):
        cur.append(n)
        if w["w"].endswith((".", "!", "?", ",")) or n == len(wd) - 1: sent.append(cur); cur = []
    parts = []
    for sn in sent:
        k_ = -(-len(sn) // 4); size = len(sn) / k_
        parts += [sn[math.ceil(i * size - 1e-9):math.ceil((i + 1) * size - 1e-9)] for i in range(k_)]
    for pi, ch in enumerate(parts):
        a_ = wd[ch[0]]["t0"] - 0.05
        last = li == len(L) - 1 and pi + 1 == len(parts)
        b_ = D if last else (wd[parts[pi + 1][0]]["t0"] - 0.05 if pi + 1 < len(parts) else min(ln["t1"] + 0.3, L[li + 1]["words"][0]["t0"] - 0.04))
        CAPT.append((round(a_, 3), round(b_, 3), " ".join(wd[n]["w"].rstrip(",.") for n in ch)))
for k, (a, b, txt) in enumerate(CAPT):
    cid = f"cap{k}"; ws = txt.replace("'", "’").split(); sp = []
    for n, w in enumerate(ws):
        key = w.lower().strip(",.").replace("’", "'") in KEY
        sp.append(f'<span class="cw{" acc" if key else ""}" id="{cid}w{n}">{esc(w)}</span>')
    c.clip(cid, a, b, f'<div class="cap{" sm" if k == 0 else ""}" id="{cid}c"><span class="cl">{" ".join(sp)}</span></div>', cls="layer", style="z-index:20")
    if k > 0:
        for n in range(len(ws)): c.ft(f"#{cid}w{n}", o(opacity=0, y=34, filter="blur(10px)"), o(opacity=1, y=0, filter="blur(0px)", duration=0.15, ease="power3.out"), a + 0.04 * n)

c.clip("brand", VBRAND, D, """<div class="brand" id="brx"><div class="bmark"><svg viewBox="0 0 100 100" width="150" height="150"><circle cx="50" cy="50" r="44" fill="#f4f2ec" stroke="#05080d" stroke-width="3"/>
  <path d="M26 16 C40 34 40 66 26 84" fill="none" stroke="#ff6a3d" stroke-width="4" stroke-dasharray="6 5"/><path d="M74 16 C60 34 60 66 74 84" fill="none" stroke="#ff6a3d" stroke-width="4" stroke-dasharray="6 5"/></svg></div>
  <div class="bname"><span>Baseball</span><em>Decoded</em></div></div>""", cls="layer", style="z-index:24")
c.ft("#brx", o(opacity=0, y=40), o(opacity=1, y=0, duration=0.35, ease="power3.out"), VBRAND)
c.ft(".bmark", o(scale=0.4, rotation=-120), o(scale=1, rotation=0, duration=0.5, ease="back.out(1.6)"), VBRAND)

# ---------------------------------------------------------------- sound: ElevenLabs only (audio/*.mp3), each file generated once
def vat(vs, ts, t):                                                   # the video time at which a shot's play clock reaches t
    for i in range(1, len(vs)):
        if ts[i] != ts[i - 1] and min(ts[i - 1], ts[i]) <= t <= max(ts[i - 1], ts[i]): return vs[i - 1] + (t - ts[i - 1]) / (ts[i] - ts[i - 1]) * (vs[i] - vs[i - 1])
    return None
def vat(*a): pass
CUES = [("whoosh_short", 0.02, -9), ("ui_pop", A1, -15), ("ui_pop", A2, -15), ("ui_pop", A3, -15), ("ui_pop", 10.35, -15), ("ui_pop", 11.15, -15), ("ui_pop", 12.0, -15),
        ("error_buzz", A5, -14), ("ui_pop", 16.45, -15), ("ui_pop", A7, -15), ("ui_pop", A8, -15), ("ui_pop", A9, -15), ("success_ding", A10, -16), ("ui_pop", A12, -15),
        ("hit_impact", A12 + 0.0, -9), ("riser_short", A14 - 0.4, -14), ("ui_pop", A14, -15), ("hit_impact", A15, -9), ("whoosh_short", VBRAND, -8)]
for i in range(0, 12):                                              # a paddle tap at each hit in the rally shots
    pass
CUES = [x for x in CUES if x[1] < D]
def dec(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, 2)
def mixdown():
    n = int(round(D * SR)); fx = np.zeros((n, 2)); cache = {}
    vo = np.zeros((n, 2)); v_ = dec(os.path.join(HERE, "audio", "vo.mp3")); vo[:min(n, len(v_))] = v_[:n]; vo *= 10 ** (-3 / 20) / np.max(np.abs(vo))
    for name, t, db in CUES:
        if name not in cache: x = dec(os.path.join(HERE, "audio", f"{name}.mp3")); cache[name] = x / max(1e-9, np.max(np.abs(x)))
        x = cache[name]
        if name == "riser_short": x = x[: int(1.5 * SR)] * np.linspace(1, 0.0, int(1.5 * SR))[:, None] ** 0.3
        i = int(round(t * SR)); j = min(n, i + len(x))
        if i < 0: x = x[-i:]; i = 0
        if j > i: fx[i:j] += x[: j - i] * 10 ** (db / 20)
    env = np.convolve(np.abs(vo).mean(1), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same"); env = np.convolve((env > 0.02).astype(float), np.ones(int(0.18 * SR)) / int(0.18 * SR), "same")
    fx *= (1 - 0.55 * np.clip(env, 0, 1))[:, None]                      # the effects sit under the voice
    mx = vo + fx; pre = os.path.join(HERE, ".pre.wav"); w = wave.open(pre, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mx * 0.7, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    m1 = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(m1[m1.rindex("{"):m1.rindex("}") + 1])
    out = os.path.join(HERE, "assets", "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", pre, "-af", f"loudnorm=I=-14:TP=-1.0:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", "-ar", str(SR), "-ac", "2", out], check=True)
    os.remove(pre); return dict(lufs=-14, in_lufs=j["input_i"])

# ----------------------------------------------------------------- CSS
F = lambda fam, w, f: f'@font-face {{ font-family:"{fam}"; font-weight:{w}; font-display:block; src:url("assets/fonts/{f}") format("woff2"); }}'
MONO = 'font-family:"Plex Mono", monospace; font-weight:500; text-transform:uppercase;'
BC = 'font-family:"Barlow Condensed", sans-serif; font-weight:800; text-transform:uppercase;'
CSS = "\n".join([F("Barlow Condensed", 600, "BarlowCondensed-600.woff2"), F("Barlow Condensed", 700, "BarlowCondensed-700.woff2"),
                 F("Barlow Condensed", 800, "BarlowCondensed-800.woff2"), F("Inter", 700, "Inter-700-latin.woff2"), F("Inter", 800, "Inter-800-latin.woff2"),
                 F("Plex Mono", 500, "plex-mono-500.woff2"), f"""
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:#05080d; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; background:#05080d; font-family:"Barlow Condensed", sans-serif; color:{WHITE}; }}
#grid, #glow, #vignette {{ display:none; }}
.layer {{ position:absolute; inset:0; pointer-events:none; }}
#field-gl {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
.shade-top {{ position:absolute; left:0; right:0; top:0; height:560px; background:linear-gradient(180deg, rgba(3,6,12,.6), rgba(3,6,12,0)); }}
.shade-bot {{ position:absolute; left:0; right:0; bottom:0; height:620px; background:linear-gradient(0deg, rgba(3,6,12,.7) 0%, rgba(3,6,12,.3) 55%, rgba(3,6,12,0) 100%); }}
.flash {{ position:absolute; inset:0; background:#fff; opacity:0; }}
.spd {{ position:absolute; right:40px; top:1856px; display:inline-flex; align-items:center; gap:10px; padding:6px 14px; border-radius:8px; background:rgba(6,10,18,.72); {MONO} font-size:20px; letter-spacing:.14em; color:{Y}; opacity:0; }}
.spd::before {{ content:""; width:10px; height:10px; border-radius:50%; background:currentColor; }}
.hseam {{ position:absolute; left:0; right:0; top:958px; height:4px; background:rgba(255,255,255,.85); box-shadow:0 0 18px rgba(0,0,0,.6); }}

.cap {{ position:absolute; left:52px; right:52px; top:118px; text-align:center; }}
.cap .cl {{ display:block; {BC} font-size:74px; line-height:.98; color:#fff; text-shadow:0 6px 28px rgba(0,0,0,.85), 0 2px 4px rgba(0,0,0,.75); }}
.cap .cw {{ display:inline-block; }} .cap .cw.acc {{ color:{Y}; }}

.ttl {{ position:absolute; left:40px; right:40px; display:grid; justify-items:center; text-align:center; {BC} font-size:132px; line-height:.92; color:#fff; text-shadow:0 6px 30px rgba(0,0,0,.85), 0 2px 4px rgba(0,0,0,.6); }}
.ttl .tl {{ display:block; }} .ttl .tw {{ display:inline-block; }}
.ttl .acc {{ color:{HOT}; }} .ttl .yl {{ color:{Y}; }} .ttl .cy {{ color:{CYAN}; }} .ttl .or {{ color:{HOT}; }}
.ttl.big {{ font-size:150px; }} .ttl.q {{ font-size:96px; z-index:30; }} .ttl.mid {{ font-size:112px; left:0; right:0; padding:18px 30px 24px; background:rgba(5,8,13,.86); }}
.ttl.band {{ left:0; right:0; padding:18px 30px 22px; background:rgba(5,8,13,.86); font-size:86px; line-height:.98; }}

.plb {{ position:absolute; left:50%; transform:translateX(-50%); padding:4px 18px; border-radius:12px; background:rgba(6,10,18,.88); border:3px solid {CYAN}; {BC} font-size:44px; line-height:1.0; color:{CYAN}; white-space:nowrap; }}
.plb.or {{ border-color:{HOT}; color:{HOT}; }} .plb b {{ color:#fff; font-weight:700; }}
.chip {{ position:absolute; left:50%; transform:translateX(-50%); padding:12px 26px; border-radius:14px; background:rgba(6,10,18,.88); {BC} font-size:60px; white-space:nowrap; }}
.chip.big {{ font-size:96px; padding:10px 30px; }} .chip.or {{ color:{HOT}; border:3px solid {HOT}; }}
.chip .cyt {{ color:{CYAN}; }} .chip .yt {{ color:{Y}; }}
.pinw {{ position:absolute; left:0; top:0; width:0; height:0; }}
.pin {{ position:absolute; left:-300px; width:600px; bottom:24px; display:flex; justify-content:center; }}
.pin span {{ padding:8px 16px; border-radius:10px; background:{HOT}; color:#05080d; {BC} font-size:46px; white-space:nowrap; box-shadow:0 4px 18px rgba(0,0,0,.5); }}
.pin.sm span {{ font-size:38px; padding:6px 14px; }}
.pin.cy span {{ background:{CYAN}; }} .pin.yl span {{ background:{Y}; }} .pin.wh span {{ background:{WHITE}; }}

.brand {{ position:absolute; inset:0; display:grid; place-content:center; justify-items:center; gap:28px; padding-top:640px; background:linear-gradient(180deg, rgba(3,6,11,0) 42%, rgba(3,6,11,.8) 66%, rgba(3,6,11,.95)); }}
.bname {{ display:grid; justify-items:center; {BC} line-height:.9; }} .bname span {{ font-size:110px; color:#fff; }} .bname em {{ font-style:normal; font-size:140px; color:{HOT}; letter-spacing:.02em; }}

.ttl.am {{ color:{AMBER}; }} .ttl .am {{ color:{AMBER}; }}
.pin.am span {{ background:{AMBER}; }} .pin.gr span {{ background:{GREEN}; }}
.chip.sm {{ font-size:46px; padding:8px 20px; }} .chip .or {{ color:{HOT}; }}
.note {{ position:absolute; left:50%; transform:translateX(-50%); width:960px; text-align:center; {MONO} font-size:22px; letter-spacing:.06em; line-height:1.35; color:{MUTED}; text-transform:none; text-shadow:0 2px 10px rgba(0,0,0,.9); }}
.legend {{ position:absolute; left:0; right:0; display:flex; justify-content:center; gap:22px; {MONO} font-size:22px; letter-spacing:.08em; color:#e8edf4; text-shadow:0 2px 8px rgba(0,0,0,.9); }}
.legend .lg {{ display:inline-flex; align-items:center; gap:8px; }} .legend i {{ width:16px; height:16px; border-radius:50%; display:inline-block; box-shadow:0 0 10px currentColor; }}
.sup {{ position:absolute; left:110px; right:110px; top:1440px; }}
.sup .sl {{ display:flex; justify-content:space-between; align-items:baseline; {BC} font-size:40px; color:{AMBER}; margin-bottom:10px; text-shadow:0 2px 10px rgba(0,0,0,.9); }}
.sup .sl b {{ {MONO} font-size:22px; letter-spacing:.14em; color:{MUTED}; }}
.sup .st {{ position:relative; height:18px; border-radius:9px; background:linear-gradient(90deg, rgba(255,181,71,.85), rgba(255,181,71,.15) 50%, rgba(255,181,71,.85)); box-shadow:0 0 0 2px rgba(5,8,13,.8); }}
.sup .sk {{ position:absolute; top:50%; width:44px; height:44px; margin:-22px 0 0 -22px; border-radius:50%; background:#fff; border:6px solid {AMBER}; box-shadow:0 0 22px {AMBER}; left:50%; }}
.trw {{ position:absolute; left:80px; width:920px; top:1580px; padding:14px 20px 10px; border-radius:16px; background:rgba(5,8,13,.78); }}
.trw canvas {{ display:block; width:880px; height:250px; }}
.trl {{ display:flex; gap:28px; align-items:baseline; {BC} font-size:40px; }} .trl .or {{ color:{HOT}; }} .trl .cyt {{ color:{CYAN}; }}
.trl em {{ margin-left:auto; font-style:normal; {MONO} font-size:20px; letter-spacing:.12em; color:{MUTED}; }}
.trx {{ text-align:right; {MONO} font-size:20px; letter-spacing:.12em; color:{MUTED}; margin-top:-4px; }}
.ttl.big {{ font-size:150px; line-height:.88; }}
.chain {{ position:absolute; left:0; right:0; top:1450px; display:flex; justify-content:center; align-items:baseline; gap:10px; flex-wrap:nowrap; padding:0 16px; white-space:nowrap; {BC} font-size:58px; color:#fff; text-shadow:0 4px 24px rgba(0,0,0,.9); }}
.chain i {{ font-style:normal; color:{MUTED}; font-size:40px; }}
.hdiv {{ position:absolute; left:0; right:0; height:3px; background:rgba(255,255,255,.8); box-shadow:0 0 14px rgba(0,0,0,.7); }}
.chip.rd {{ color:{RED}; border:3px solid {RED}; }} .chip.gr {{ color:{GREEN}; border:3px solid {GREEN}; }} .chip.yl {{ color:{Y}; border:3px solid {Y}; }}
.vdiv {{ position:absolute; left:539px; width:3px; top:0; bottom:0; background:rgba(255,255,255,.8); box-shadow:0 0 14px rgba(0,0,0,.7); }}
.chip.or {{ color:{HOT}; border:3px solid {HOT}; }} .chip.cy {{ color:{CYAN}; border:3px solid {CYAN}; }}

.ttl .gr {{ color:{GREEN}; }}
.bs i {{ font-style:normal; {MONO} font-size:20px; letter-spacing:.12em; color:{MUTED}; margin-top:2px; }}

.stag {{ position:absolute; left:50%; transform:translateX(-50%); padding:10px 26px; border-radius:12px; background:rgba(5,8,13,.82); border-left:8px solid {Y}; {BC} font-size:62px; letter-spacing:.03em; color:#fff; white-space:nowrap; text-shadow:0 3px 14px rgba(0,0,0,.8); }}
.bs {{ position:absolute; left:34px; top:1480px; display:grid; justify-items:center; }}

.zi {{ position:absolute; right:40px; filter:drop-shadow(0 6px 18px rgba(0,0,0,.7)); }}
.bs b {{ font-family:"Barlow Condensed", sans-serif; font-weight:800; font-size:44px; color:#fff; letter-spacing:.04em; margin-top:-6px; text-shadow:0 3px 12px rgba(0,0,0,.9); }}
.bs svg {{ filter:drop-shadow(0 4px 14px rgba(0,0,0,.7)); }}

.strike {{ position:absolute; left:100px; width:880px; height:12px; background:{RED}; box-shadow:0 0 22px rgba(255,77,77,.7); transform-origin:left center; }}
.notrule {{ position:absolute; left:0; right:0; text-align:center; {BC} font-size:92px; color:{RED}; text-shadow:0 6px 28px rgba(0,0,0,.85); }}
.cross {{ display:inline-block; }}
.chip.big.rd {{ font-size:110px; padding:6px 36px; }} .chip.big.gr {{ font-size:110px; padding:6px 36px; }}
.plb.cy {{ color:{CYAN}; }}

.bs {{ position:absolute; left:34px; top:1480px; display:grid; justify-items:center; gap:0; }}
.bs b {{ font-family:"Barlow Condensed", sans-serif; font-weight:800; font-size:44px; color:#fff; letter-spacing:.04em; margin-top:-6px; text-shadow:0 3px 12px rgba(0,0,0,.9); }}
.bs svg {{ filter:drop-shadow(0 4px 14px rgba(0,0,0,.7)); }}

.dark {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 55%, rgba(4,7,12,.55), rgba(4,7,12,.96) 70%); opacity:0; }}
.gauge {{ position:absolute; left:50%; transform:translateX(-50%); width:560px; display:grid; justify-items:center; }}
.gauge svg {{ overflow:visible; filter:drop-shadow(0 8px 30px rgba(0,0,0,.7)); }}
.gauge .garc {{ fill:none; stroke:rgba(10,14,22,.82); stroke-width:46; stroke-linecap:round; }}
.gauge .ghot {{ fill:none; stroke:url(#none); stroke:{HOT}; stroke-width:8; stroke-dasharray:44 240; stroke-dashoffset:-196; opacity:.95; }}
.gauge .gtk line {{ stroke:#e9eef5; stroke-width:5; stroke-linecap:round; }}
.gauge .gnum text {{ fill:{MUTED}; font-family:"Plex Mono", monospace; font-size:26px; text-anchor:middle; dominant-baseline:middle; }}
.gauge .gnd {{ fill:{Y}; filter:drop-shadow(0 0 10px {Y}); }} .gauge .ghub {{ fill:#05080d; stroke:{Y}; stroke-width:6; }}
.gauge .gread {{ margin-top:-96px; display:flex; align-items:baseline; gap:12px; {BC} }}
.gauge .gread b {{ font-size:150px; line-height:1; color:#fff; text-shadow:0 6px 30px rgba(0,0,0,.85); font-variant-numeric:tabular-nums; }}
.gauge .gread span {{ font-size:54px; color:{Y}; }}

.cap.sm .cl {{ font-size:56px; }}
.ttl.hook {{ font-size:96px; line-height:.92; left:20px; right:20px; }}
.chip.bl {{ color:{BLUE}; border:3px solid {BLUE}; }}
.spd.on {{ opacity:1; }}
.stag {{ border-left-width:6px; font-size:46px; padding:8px 22px; }}
.chip.sm {{ font-size:50px; }}
.xm {{ position:absolute; left:50%; top:880px; width:300px; height:300px; margin-left:-150px; }}
.xm i {{ position:absolute; left:-40px; right:-40px; top:50%; height:34px; margin-top:-17px; border-radius:17px; background:{RED}; box-shadow:0 0 30px rgba(255,77,77,.7); transform:rotate(45deg); }}
.xm i + i {{ transform:rotate(-45deg); }}
.xm.sm {{ width:170px; height:170px; margin-left:-85px; }} .xm.sm i {{ height:22px; margin-top:-11px; }}
.chip.yl {{ color:{Y}; border:3px solid {Y}; }}
"""])

HEAD = '<script type="importmap">{"imports":{"three":"./assets/vendor/three.module.min.js"}}</script>'
SCENES = [(0.0, A1, "Hook", "A ping pong rally frozen, then slow motion", "WHAT CAN PING PONG TEACH A HITTER?"),
          (A1, A3, "The ping pong rule", "Behind the players: watch the ball and react", "THE PING PONG RULE"),
          (A3, A7, "At the plate", "A hitter loaded with cues: hands, hips, eyes", "AT THE PLATE"),
          (A7, A15, "The fix", "Ping pong and the hitter side by side; see the ball", "THE FIX"),
          (A15, D, "End", "The end card", "BASEBALL DECODED")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS, "gauge": []}
    h = c.page(CSS, "Hit like ping pong", script=True).replace('<script src="assets/gsap.min.js"></script>',
        '<script src="assets/vendor/gsap.min.js"></script>\n    ' + HEAD + f'\n    <script>window.__CC = {json.dumps(cc)}; window.__PLAY = {json.dumps(P)};</script>')
    h = h.replace("</body>", '  <script type="module" src="./assets/field.js"></script>\n  </body>')
    open(os.path.join(HERE, "index.html"), "w").write(h)
    lines = ["# Captions and scenes", "", f"The video is {D:.1f} s. Captions follow the voiceover word times (assets/vo/timing.json).", "", "| From | To | Caption |", "|---|---|---|"]
    lines += [f"| {a:.1f} | {b:.1f} | {t} |" for a, b, t in CAPT]
    lines += ["", "| From | To | Scene | Shots | On screen |", "|---|---|---|---|---|"] + [f"| {a:.1f} | {b:.1f} | {n} | {d} | {t} |" for a, b, n, d, t in SCENES]
    open(os.path.join(HERE, "CUES.md"), "w").write("\n".join(lines) + "\n")
    if "--nomix" not in sys.argv:
        m = mixdown(); print(f"index.html: {D}s, {len(SHOTS)} shots; {len(CUES)} sounds; mix -> {m['lufs']} LUFS (in {m['in_lufs']})")
    else: print(f"index.html: {D}s, {len(SHOTS)} shots")

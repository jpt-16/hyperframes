"""'The sacrifice bunt' (1080x1920, about 42 s). Picture follows the ElevenLabs voiceover's word times (assets/vo/timing.json).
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

# ---------------------------------------------------------------- the play: a sacrifice bunt with a runner on first (home at the origin, first base +x); t = 0 is the ball meeting the bat
BU = dict(kind="bunt"); BUC = dict(kind="bunt", charge3=1); DG = dict(kind="diag")
CAMS_ = dict(
    BUNTF=dict(c0=[8, 3.4, -9], c1=[7, 3.2, -8], l=[-2.6, 2.6, 0.4], f0=32, f1=30),
    BUNTS=dict(c0=[7, 2.6, -8], c1=[6, 2.4, -6], l=[-1.6, 1.8, -1.0], f0=30, f1=28),
    FOLLOW=dict(c0=[-22, 26, 20], c1=[-12, 24, 8], l=[26, 0, -34], f0=40, f1=40),
    OUT=dict(c0=[30, 14, -30], c1=[36, 12, -34], l=[56, 1.5, -58], f0=38, f1=38),
    R2N=dict(c0=[-14, 7, -108], c1=[-12, 6, -110], l=[2, 2, -124], f0=34, f1=34),
    OVER=dict(c0=[0, 175, -10], c1=[0, 170, -14], l=[0, 0, -82], f0=48, f1=48),
    LOW3=dict(c0=[-40, 9, -50], c1=[-36, 9, -54], l=[0, 2.6, -118], f0=36, f1=36),
    BEHIND=dict(c0=[-3, 6, 14], c1=[-2, 5.5, 11], l=[10, 2.0, -24], f0=44, f1=40),
    CHARGE=dict(c0=[-20, 9, 18], c1=[-16, 8, 12], l=[10, 2, -22], f0=40, f1=40),
    CHARGE2=dict(c0=[-6, 4, 6], c1=[-5, 3.8, 4], l=[12, 2.2, -14], f0=44, f1=40),
)
CM = lambda k, **kw: dict(CAMS_[k], **kw)
shot(0.0, 1.5, "world", [0.0, 1.5], [-0.12, -0.12], bb=BU, **CM("BUNTF"))
shot(1.5, 3.2, "world", [1.5, 3.2], [-0.12, 0.7], bb=BU, **CM("BUNTS"))
shot(3.2, 5.6, "world", [3.2, 5.6], [0.3, 2.3], bb=BU, **CM("FOLLOW"))
shot(5.6, 8.6, "world", [5.6, 8.6], [2.3, 4.2], bb=BU, **CM("OUT"))
shot(8.6, 11.3, "world", [8.6, 11.3], [4.0, 4.5], bb=BU, **CM("R2N"))
ARR1 = [dict(a=[-8.5, -118.8], b=[0, -2], v=[11.44, 99], dur=0.7, c=0xffd84d)]
ARR2 = ARR1 + [dict(a=[54.4, -72.8], b=[0, -127.28], v=[13.7, 99], dur=0.7, c=0xffd84d)]
shot(11.3, 13.6, "world", [11.3, 13.6], [0, 0], bb=DG, arr=ARR1, **CM("OVER"))
shot(13.6, 16.9, "world", [13.6, 16.9], [0, 0], bb=DG, arr=ARR2, **CM("OVER", c0=[0, 160, -30], c1=[0, 150, -50]))
shot(16.9, 19.0, "world", [16.9, 19.0], [-0.12, -0.12], bb=BU, **CM("BUNTF", c0=[8, 3.4, -9], c1=[-7, 3.2, -10]))
shot(19.0, 20.6, "world", [19.0, 20.6], [3.5, 4.0], bb=BU, **CM("OUT"))
shot(20.6, 24.1, "world", [20.6, 24.1], [-0.4, 4.2], bb=BU, **CM("FOLLOW"))
shot(24.1, 26.3, "world", [24.1, 26.3], [0, 0], bb=DG, **CM("LOW3"))
shot(26.3, 29.2, "world", [26.3, 29.2], [0, 0], bb=DG, **CM("R2N", c0=[14, 7, -108], c1=[10, 6, -110]))
shot(29.2, 31.2, "world", [29.2, 31.2], [-0.12, -0.05], bb=BU, **CM("BUNTF"))
shot(31.2, 33.2, "world", [31.2, 33.2], [-0.8, -0.7], bb=BUC, **CM("BEHIND"))
shot(33.2, 36.6, "world", [33.2, 36.6], [-0.7, 1.9], bb=BUC, **CM("CHARGE"))
shot(36.6, 38.4, "world", [36.6, 38.4], [1.2, 1.5], bb=BUC, **CM("CHARGE2"))
shot(38.4, D, "world", [38.4, D], [-0.12, 0.6], bb=BU, **CM("BUNTS"))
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
title("t1", 0.0, 3.16, [("Why give up an out", ""), ("on purpose?", "yl")], 300, "hook", anim=False)
spd("s0", 0.0, 1.5, "FREEZE"); spd("s1", 1.5, 3.2, "SLOW MOTION")
state("w1", 0.0, 6.9, ["b1"], 0); state("w2", 6.9, 24.1, ["b2"], 1)
tag("g1t", 3.49, 10.5, "THE TRADE")
chip("k1", 3.49, 5.6, "AT-BAT FOR A BASE", 1540, "sm yl")
chip("k2", 5.64, 8.6, "BUNTER OUT AT FIRST", 1540, "sm or")
chip("k3", 8.83, 11.3, "ONE BASE VS. ONE OUT", 1540, "sm bl")
chip("k4", 11.44, 13.6, "2ND: SCORES ON A SINGLE", 1540, "sm yl")
chip("k5", 13.7, 16.9, "1ST: ONLY TO 2ND", 1540, "sm yl")
tag("g2t", 17.08, 24.1, "THE ARGUMENT")
chip("k6", 19.16, 20.7, "3 OUTS PER INNING", 1540, "sm or")
chip("k7", 20.77, 24.1, "1 OF 3 OUTS GONE", 1540, "sm or")
spd("s2", 20.6, 24.1, "SLOW MOTION")
tag("g3t", 24.24, 31.2, "WHEN IT PAYS")
chip("k8", 26.45, 27.8, "LATE IN A CLOSE GAME", 1540, "sm yl")
chip("k9", 27.84, 29.3, "ONE RUN DECIDES IT", 1540, "sm yl")
chip("k10", 29.39, 31.2, "WEAK HITTER AT THE PLATE", 1540, "sm yl")
tag("g4t", 31.4, 38.4, "THE COUNTER")
chip("k11", 33.34, 36.8, "CORNERS CHARGE", 1540, "sm bl")
spd("s3", 33.2, 36.6, "SLOW MOTION")
VBRAND = round(D - 1.4, 2)
title("t7", 38.57, D, [("How do you", ""), ("beat the charge?", "yl")], 300, "hook")

# ---------------------------------------------------------------- captions: balanced chunks of 2-4 words per sentence, timed to the voiceover's word times
KEY = {"hitter", "out", "base", "runner", "bunter", "analysts", "argue", "outs", "limited", "third", "chances", "late", "close", "run", "weak", "defense", "charge", "corner", "infielders", "bunt", "follow", "sometimes", "single", "second", "first"}
CAPT = [(0.0, 3.1, "Best hitter on the team.")]                        # frame 0: the small hook caption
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
T_C1 = 1.5 + (0.12 / 0.82) * 1.7
CUES = [("hit_impact", 0.02, -9), ("ball_roll_dirt", T_C1, -14), ("ui_pop", 3.49, -15), ("ui_pop", 5.64, -15), ("ui_pop", 7.0, -13), ("ui_pop", 8.83, -15), ("ui_pop", 11.44, -15), ("ui_pop", 13.7, -15),
        ("ui_pop", 17.08, -15), ("error_buzz", 19.16, -13), ("ui_pop", 20.77, -15), ("ui_pop", 24.24, -15), ("success_ding", 26.45, -16), ("ui_pop", 31.4, -15),
        ("riser_short", 33.0, -14), ("ui_pop", 33.34, -15), ("hit_impact", 36.85, -10), ("whoosh_short", VBRAND, -8)]
for t_ in CUTS:
    if all(abs(t_ - x[1]) > 0.15 for x in CUES if x[0] == "whoosh_short"): CUES.append(("whoosh_short", t_ - 0.04, -19))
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
SCENES = [(0.0, 3.2, "Hook", "Freeze then slow motion: the best hitter squares to bunt, runner on first", "WHY GIVE UP AN OUT / ON PURPOSE?"),
          (3.2, 11.3, "The trade", "The runner moves up, the bunter is out at first", "THE TRADE / AT-BAT FOR A BASE"),
          (11.3, 16.9, "Sometimes", "Overhead: a runner on 2nd scores on a single, a runner on 1st only reaches 2nd", "2ND: SCORES ON A SINGLE / 1ST: ONLY TO 2ND"),
          (16.9, 24.1, "The argument", "Outs are limited: one of three gone", "THE ARGUMENT / 1 OF 3 OUTS GONE"),
          (24.1, 31.2, "When it pays", "Late, close, weak hitter", "WHEN IT PAYS"),
          (31.2, 38.4, "The counter", "The corner infielders charge", "THE COUNTER / CORNERS CHARGE"),
          (38.4, D, "End", "Replay and the end card", "HOW DO YOU BEAT THE CHARGE?")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS, "gauge": []}
    h = c.page(CSS, "The sacrifice bunt", script=True).replace('<script src="assets/gsap.min.js"></script>',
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

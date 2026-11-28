"""'Why center field is harder than it looks' (1080x1920), cut to the voiceover.

    python3 tools/physics.py                                       # the grounders (a hard one at him, a slow roller) -> assets/play.json
    $HYPERFRAMES_PYTHON tools/vo.py && python3 tools/assemble.py   # voiceover + per-word timing
    python3 build.py                                               # index.html + assets/mix.wav + CUES.md
    node render_par.js . <chunk dir> 30 <duration> 90 <port>

The series' fielding rig with an outfielder: fly balls with a catch point (tools/physics.py FLY), a curved running route with the glove up, the throw to third,
the left fielder yielding. Exit speeds are illustrative and never shown.
"""
import json, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "jtb-shorts", "lib"))
from comp import Comp, o, esc
from mix import read, master, ANCHOR
from audio import SR, make_bed

P = json.load(open(os.path.join(HERE, "assets", "play.json")))
TM = json.load(open(os.path.join(HERE, "assets", "vo", "timing.json")))
IDX = {x["id"]: k for k, x in enumerate(TM["lines"])}
LN = lambda lid: TM["lines"][IDX[lid]]
def W(lid, word, end=False, nth=0):
    hits = [w for w in LN(lid)["words"] if w["w"].strip(".,!?:").lower() == word.lower()]
    return hits[nth]["t1" if end else "t0"]
D = TM["duration"]
S = {x["id"]: round(x["t0"] - 0.08, 3) for x in TM["lines"]}
Y, CYAN, WHITE, HOT, MUTED, GREEN, RED, AMBER = "#FFD84D", "#56D1FF", "#F4F6F8", "#FF6A3D", "#AEB8C6", "#3DD68C", "#FF4D4D", "#FFB547"

SHOTS = []
def shot(a, b, cam, vs, ts, **kw):
    SHOTS.append(dict(a=round(a, 4), b=round(b, 4), cam=cam, vs=[round(x, 4) for x in vs], ts=[round(x, 4) for x in ts], **kw))
def vat(vs, ts, t):
    for i in range(1, len(vs)):
        if ts[i] != ts[i - 1] and min(ts[i - 1], ts[i]) <= t <= max(ts[i - 1], ts[i]): return vs[i - 1] + (t - ts[i - 1]) / (ts[i] - ts[i - 1]) * (vs[i] - vs[i - 1])
    return None
NEVER = 1e9


PLN = json.load(open(os.path.join(HERE, "tools", "plan.json"))) if os.path.exists(os.path.join(HERE, "tools", "plan.json")) else {}
HT = {k: P["hits"][k]["tf"] for k in ("gapR", "gapL", "shallow", "deep", "tag")}
TT = PLN.get("tag", dict(tr=HT["tag"] + 0.95, ta=HT["tag"] + 2.8))                 # the throw to third
TB = [[0, 0, 1080, 960], [0, 960, 1080, 960]]
# cameras: follow2 rides with a fielder; the batter is at home (the origin), center field toward -z, right field toward +x
PLATEC = dict(c0=[-22, 5, -26], c1=[-20, 5, -24], l=[-1.6, 3.2, -2.6], f0=36)                       # the hitter and the ball leaving
CONTC = dict(c0=[3.6, 2.9, -4.6], c1=[3.3, 2.9, -4.2], l=[0.15, 2.55, -2.62], f0=15, close=1)       # the ball against the bat
CFSIDE = dict(who="cf", off=[-24, 5, 12], lo=[8, 1.5, -6], f0=40)                                    # beside him as he runs
CFBACK = dict(who="cf", off=[-5, 5.5, 22], lo=[0, 2, -12], f0=42)                                    # from behind: the route and the ball ahead
CFFRONT = dict(who="cf", off=[9, 3.4, -15], lo=[0, 3.4, 3], f0=32)                                   # from ahead: the glove coming up
CFFACE = dict(who="cf", off=[3, 4.0, -7], lo=[0, 4.2, 0], f0=26, close=1)                           # his eyes and glove up
LFSIDE = dict(who="lf", off=[14, 4, 10], lo=[-4, 3.5, -2], f0=36)
TOPCF = dict(c0=[0, 520, -230], l=[0, 0, -230], up=[0, 0, -1], f0=40)                               # straight down on the outfield
TOPGAP = dict(c0=[-34, 205, -318], l=[-34, 0, -318], up=[0, 0, -1], f0=40)                          # the left-center gap
TOPR = dict(c0=[44, 205, -322], l=[44, 0, -322], up=[0, 0, -1], f0=40)                              # the right-center gap
TOPYL = dict(c0=[-62, 240, -300], l=[-62, 0, -300], up=[0, 0, -1], f0=44)                           # the left fielder and the center fielder
V2, V3, V4, V5, V6 = 4.0, S["p2"], S["p3"], S["p4"], S["e1"]

# ----------------------------------------------------------------- 1 the hook: contact, the take-off, the freeze, the catch
shot(0.0, 0.9, "world", [0.0, 0.9], [-0.22, 0.22], play="gapR", streak=1, **PLATEC)
shot(0.9, 1.9, "follow2", [0.9, 1.9], [0.15, 1.45], play="gapR", **CFBACK)
shot(1.9, 3.1, "follow2", [1.9, 3.1], [3.3, 4.2], play="gapR", **CFSIDE)
shot(3.1, V2, "follow2", [3.1, 3.7, V2], [4.2, HT["gapR"] - 0.1, HT["gapR"] + 0.25], play="gapR", **CFFRONT)

# ----------------------------------------------------------------- 2 point 1: covering the gaps
shot(V2, V2 + 1.5, "world", [V2, V2 + 1.5], [-0.9, -0.9], play="gapR", cov=dict(x=0, z=-290, r=125, v=[V2 + 0.1, V2 + 1.5]), **TOPCF)
shot(V2 + 1.5, V2 + 3.6, "world", [V2 + 1.5, V2 + 3.6], [0.3, HT["gapL"] + 0.3], play="gapL", route=dict(v=[V2 + 1.5, V2 + 3.6], straight=1), **TOPGAP)
shot(V2 + 3.6, V3, "world", [V2 + 3.6, V3], [0.3, HT["gapR"] + 0.1], play="gapR", route=dict(v=[V2 + 3.6, V3], straight=1), **TOPR)

# ----------------------------------------------------------------- 3 point 2: read it off the bat
R1, R2 = V3 + 1.2, V3 + 3.4
shot(V3, R1, "world", [V3, R1], [0.012, 0.012], play="shallow", **CONTC)
TOPN = lambda pl_, tr_: dict(rect=None, play=pl_, traj=[tr_])
shot(R1, R2, "follow2", [R1, R2], [0, 0], panes=[dict(rect=TB[0], play="shallow", vs=[R1, R2], ts=[0.1, 1.9], traj=[dict(hit="shallow", c=0x56d1ff)]),
                                               dict(rect=TB[1], play="deep", vs=[R1, R2], ts=[0.1, 1.9], traj=[dict(hit="deep", c=0xff6a3d)])], **dict(CFBACK, off=[-6, 6, 20], f0=46))
shot(R2, V4, "follow2", [R2, V4], [1.9, HT["deep"] + 0.05], play="deep", route=dict(v=[R2, V4]), **dict(CFBACK, off=[-4, 30, 34], lo=[0, 0, -16], f0=48))

# ----------------------------------------------------------------- 4 point 3: take charge
Y = dict(who="lf", t0=0.45, ts=3.1, frac=0.5)
shot(V4, V4 + 1.7, "world", [V4, V4 + 1.7], [1.6, 3.4], play="gapL", yield_=None, **TOPGAP) if False else None
shot(V4, V4 + 1.7, "world", [V4, V4 + 1.7], [1.2, 3.2], play="gapL", yield__=1, **TOPYL)
shot(V4 + 1.7, V4 + 3.1, "follow2", [V4 + 1.7, V4 + 3.1], [2.6, 3.5], play="gapL", yield__=1, **CFFACE)
shot(V4 + 3.1, V4 + 4.5, "follow2", [V4 + 3.1, V4 + 4.5], [2.9, 3.8], play="gapL", yield__=1, **LFSIDE)
shot(V4 + 4.5, V5, "follow2", [V4 + 4.5, V5], [3.9, HT["gapL"] + 0.35], play="gapL", yield__=1, **CFFRONT)

# ----------------------------------------------------------------- 5 point 4: finish the play
RUNT = [dict(who=1, **{"from": "b2"}, to="b3", t0=HT["tag"] + 0.06, lead=0)]
shot(V5, V5 + 1.3, "follow2", [V5, V5 + 1.3], [HT["tag"] - 0.45, HT["tag"] + 0.5], play="tag", rn=RUNT, **CFFRONT)
shot(V5 + 1.3, V5 + 2.7, "follow2", [V5 + 1.3, V5 + 2.7], [HT["tag"] + 0.3, TT["tr"] + 0.45], play="tag", rn=RUNT, **dict(CFSIDE, off=[-14, 4.5, 6]))
shot(V5 + 2.7, V6, "world", [V5 + 2.7, V6], [TT["tr"], TT["ta"] + 0.25], play="tag", rn=RUNT, streak=1, bglow=1, c0=[-30, 330, -170], l=[-30, 0, -170], up=[0, 0, -1], f0=40)

# ----------------------------------------------------------------- 6 the ending: the four, then the whole outfield
M1 = V6 + 1.0
shot(V6, M1, "follow2", [V6, M1], [HT["gapR"] - 0.4, HT["gapR"] + 0.2], play="gapR", **CFFRONT)
shot(M1, M1 + 1.0, "follow2", [M1, M1 + 1.0], [1.0, HT["deep"] - 0.5], play="deep", route=dict(v=[M1, M1 + 1.0]), **dict(CFBACK, off=[-4, 40, 40], lo=[0, 0, -20], f0=48))
shot(M1 + 1.0, M1 + 1.95, "follow2", [M1 + 1.0, M1 + 1.95], [3.0, 3.9], play="gapL", yield__=1, **dict(CFFACE, off=[5, 4.5, -9]))
shot(M1 + 1.95, D, "world", [M1 + 1.95, D], [HT["tag"] - 0.4, HT["tag"] + 0.7], play="tag", cov=dict(x=0, z=-290, r=165, v=[M1 + 2.0, D]), **TOPCF)

for x, y in zip(SHOTS, SHOTS[1:]): assert abs(x["b"] - y["a"]) < 1e-3 and x["b"] > x["a"], (x, y)
for sh in SHOTS:
    if sh.pop("yield__", None): sh["yield"] = Y
    for pn in sh.get("panes", []): pn.pop("yield__", None)
CUTS = [x["a"] for x in SHOTS[1:]]

# ----------------------------------------------------------------- overlays
c = Comp(D, 30)
PINS = []
c.clip("fieldl", 0, D, '<canvas id="field-gl" width="1080" height="1920" data-layout-ignore></canvas>', cls="layer", style="z-index:1")
c.clip("shade", 0, D, '<div class="shade-top"></div><div class="shade-bot"></div>', cls="layer", style="z-index:3")
c.clip("spdc", 0, D, '<div class="spd" id="spd"></div>', cls="layer", style="z-index:30")
c.clip("flash", 0, D, '<div class="flash" id="flash"></div>', cls="layer", style="z-index:40")
for f in CUTS:
    c.set("#flash", '{"opacity":0.2}', f); c.to("#flash", o(opacity=0, duration=0.1, ease="power2.out"), f + 0.001)
def pop(sel, t, dy=24):
    c.ft(sel, o(opacity=0, y=dy, scale=0.96), o(opacity=1, y=0, scale=1, duration=0.26, ease="back.out(1.7)"), t)
def title(tid, t0, t1, lines, top, cls="band"):
    k, spans = 0, []
    for ln, acc in lines:
        ws = []
        for w in ln.split(): ws.append(f'<span class="tw" id="{tid}{k}">{esc(w)}</span>'); k += 1
        spans.append(f'<span class="tl{(" " + acc) if acc else ""}">{" ".join(ws)}</span>')
    c.clip(tid, t0, t1, f'<div class="ttl {cls}" id="{tid}x" style="top:{top}px">{"".join(spans)}</div>', cls="layer", style=f"z-index:{26 if cls == 'q' else 22}")
    for i in range(k): c.ft(f"#{tid}{i}", o(opacity=0, scale=1.45, filter="blur(10px)"), o(opacity=1, scale=1, filter="blur(0px)", duration=0.16, ease="power3.out"), t0 + 0.05 * i)
def chip(cid, t0, t1, html, top, cls="", left=None):
    st = f"top:{top}px" + (f";left:{left}px;transform:none" if left is not None else "")
    c.clip(cid, t0, t1, f'<div class="chip {cls}" id="{cid}x" style="{st}">{html}</div>', cls="layer", style="z-index:13"); pop(f"#{cid}x", t0, 10)
def note(nid, t0, t1, text, top):
    c.clip(nid, t0, t1, f'<div class="note" id="{nid}x" style="top:{top}px">{esc(text)}</div>', cls="layer", style="z-index:14"); pop(f"#{nid}x", t0, 8)
def hdiv(did, t0, t1, tops):
    for i, tp in enumerate(tops): c.clip(f"{did}{i}", t0, t1, f'<div class="hdiv" style="top:{tp}px"></div>', cls="layer", style="z-index:11")






def pinl(pid, t0, t1, text, key, cls="", pane=0):
    c.clip(pid, t0, t1, f'<div class="pinw" id="{pid}w"><div class="pin {cls}" id="{pid}x"><span>{text}</span></div></div>', cls="layer", style="z-index:12")
    pop(f"#{pid}x", t0, 10); PINS.append([f"{pid}w", key, pane])
# 1 the hook: the question is on screen from the first frame
title("t1", 0.0, V2, [("The hardest", ""), ("outfield position?", "yl")], 250, "big")
def point(pid, t0, t1, num, name):
    title(pid, t0, t1, [(f"{num}.", "yl"), (name, "")], 250, "big")
point("p1", V2, V3, "1", "Covering the gaps")
chip("k2a", V2 + 0.1, V2 + 1.5, "THE BIGGEST AREA", 1500, "sm cy"); chip("k2b", V2 + 1.5, V3, "EFFICIENT ROUTE", 1500, "sm gr")
c.clip("lg2", V2 + 1.6, V3, '<div class="legend" style="top:1580px"><span class="lg"><i style="background:#3DD68C;color:#3DD68C"></i>HIS ROUTE</span><span class="lg"><i style="background:#FF4D4D;color:#FF4D4D"></i>STRAIGHT LINE</span></div>', cls="layer", style="z-index:13")
point("p2", V3 + 0.02, V4, "2", "Read it off the bat")
chip("k3a", V3 + 0.1, R1, "FROZEN AT CONTACT", 1500, "sm yl")
c.clip("pl3a", R1, R2, '<div class="plb" style="top:858px;left:50%">SHALLOW: COMES IN</div>', cls="layer", style="z-index:13")
c.clip("pl3b", R1, R2, '<div class="plb or" style="top:1818px;left:50%">DEEP: GOES BACK</div>', cls="layer", style="z-index:13")
c.clip("hd3", R1, R2, '<div class="hdiv" style="top:958px"></div>', cls="layer", style="z-index:11")
chip("k3b", R2, V4, "FIRST STEPS, RIGHT ROUTE", 1500, "sm gr")
point("p3", V4 + 0.02, V5, "3", "Take charge")
pinl("c1", V4 + 1.8, V4 + 3.1, "MINE!", "cfh", "")
pinl("c2", V4 + 3.2, V4 + 4.5, "YOURS", "lfh", "cy")
chip("k4a", V4 + 3.2, V5, "CF HAS PRIORITY", 1500, "sm yl")
point("p4", V5 + 0.02, V6, "4", "Finish the play")
chip("k5a", V5 + 2.8, V6, "THROW TO THIRD", 1500, "sm or")
# 6 the ending
VBRAND = round(D - 1.55, 3)
note("n6", V6, D - 1.6, "Priority and positioning vary by team and situation.", 1620)
title("t6", V6 + 0.1, D, [("The captain of", ""), ("the outfield.", "yl")], 290, "q")

# ----------------------------------------------------------------- captions: the voiceover, word by word, a few words at a time
KEY = {"center", "ground", "gaps", "gap", "biggest", "area", "speed", "read", "trajectory", "charge", "priority", "throw", "catch", "accurately", "outfield", "hit"}
CAPS = []
for ln in TM["lines"]:
    wd = ln["words"]; chunk = []
    for n, w in enumerate(wd):
        chunk.append(n)
        brk = w["w"].endswith((",", ".")) or len(chunk) >= 4
        if brk or n == len(wd) - 1: CAPS.append((ln["id"], chunk[0], chunk[-1])); chunk = []
for k, (lid, i0, i1) in enumerate(CAPS):
    ln = LN(lid); wd = ln["words"]
    start = wd[i0]["t0"] - 0.06
    if k + 1 < len(CAPS) and CAPS[k + 1][0] == lid: end = wd[CAPS[k + 1][1]]["t0"] - 0.06
    elif IDX[lid] + 1 < len(TM["lines"]): end = min(ln["t1"] + 0.35, TM["lines"][IDX[lid] + 1]["t0"] - 0.1)
    else: end = min(ln["t1"] + 0.3, D)
    if lid == "e1": end = min(end, VBRAND)
    if start >= end: continue
    cid = f"cap{k}"; sp = []
    for n in range(i0, i1 + 1):
        w = wd[n]["w"].rstrip(",.").replace("'", "’")
        acc = w.lower().strip("’s").rstrip("’") in KEY or w.lower() in KEY
        sp.append(f'<span class="cw{" acc" if acc else ""}" id="{cid}w{n - i0}">{esc(w)}</span>')
    c.clip(cid, start, end, f'<div class="cap" id="{cid}c"><span class="cl">{" ".join(sp)}</span></div>', cls="layer", style="z-index:20")
    for n in range(i0, i1 + 1): c.ft(f"#{cid}w{n - i0}", o(opacity=0, y=34, filter="blur(10px)"), o(opacity=1, y=0, filter="blur(0px)", duration=0.15, ease="power3.out"), wd[n]["t0"] - 0.04)

c.clip("brand", VBRAND, D, """<div class="brand" id="brx"><div class="bmark"><svg viewBox="0 0 100 100" width="150" height="150"><circle cx="50" cy="50" r="44" fill="#f4f2ec" stroke="#05080d" stroke-width="3"/>
  <path d="M26 16 C40 34 40 66 26 84" fill="none" stroke="#ff6a3d" stroke-width="4" stroke-dasharray="6 5"/><path d="M74 16 C60 34 60 66 74 84" fill="none" stroke="#ff6a3d" stroke-width="4" stroke-dasharray="6 5"/></svg></div>
  <div class="bname"><span>Baseball</span><em>Decoded</em></div></div>""", cls="layer", style="z-index:24")
c.ft("#brx", o(opacity=0, y=40), o(opacity=1, y=0, duration=0.35, ease="power3.out"), VBRAND)
c.ft(".bmark", o(scale=0.4, rotation=-120), o(scale=1, rotation=0, duration=0.5, ease="back.out(1.6)"), VBRAND)


# ----------------------------------------------------------------- sound
def cue(n, t, db=0.0):
    if t is not None and 0 <= t < D: c.cue(n, t, db)
for t_ in CUTS: cue("whoosh", t_, -15)
cue("riser-m", 0.0, -8)
for tt in [V2, V3 + 0.02, V4 + 0.02, V5 + 0.02, V6 + 0.1]: cue("impact", tt, -7)
def pv(sh, t, pi=0):
    p0 = sh["panes"][pi] if "panes" in sh else sh
    v = vat(p0.get("vs", sh["vs"]), p0.get("ts", sh["ts"]), t)
    return v if v is not None and sh["a"] <= v < sh["b"] else None
CRACKS = []
for sh in SHOTS:
    pls = [(p.get("play"), i) for i, p in enumerate(sh["panes"])][:1] if "panes" in sh else [(sh.get("play"), 0)]
    for pl, i in pls:
        if not pl: continue
        v = pv(sh, 0.0, i)
        if v is not None and sh["cam"] == "world" and sh.get("c0", [0, 0, 0])[2] > -100: CRACKS.append((v, False))
        v = pv(sh, HT[pl], i)
        if v is not None: cue("glove", v, -2)
        if pl == "tag":
            v = pv(sh, TT["tr"], i)
            if v is not None: cue("whoosh", v, -9)
cue("riser-m", VBRAND - 1.0, -10); cue("impact", VBRAND, -4)

LEVEL = {"impact": -3.0, "whoosh": -6.0, "glove": -1.0, "tick": -6.0, "popup": -8.0, "riser-m": -7.0, "riser-s": -7.0, "tap": -3.0}
def crack(rng, slow=False):
    """Maple bat on a ball: a hard broadband click and a short wooden ring (lower and longer in slow motion)."""
    k = 0.55 if slow else 1.0
    t = np.arange(int((1.2 if slow else 0.6) * SR)) / SR
    click = rng.standard_normal(len(t)) * np.exp(-t / (0.0025 / k))
    ring = sum(a * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6)) * np.exp(-t / (d / k)) for f, a, d in [(1150, .55, .05), (1720, .4, .035), (2380, .3, .025), (640, .3, .07)])
    x = click * 0.9 + ring + np.sin(2 * np.pi * 180 * k * t) * np.exp(-t / (0.03 / k)) * 0.5
    x /= np.max(np.abs(x)); return np.stack([x, x], 1)

def mixdown():
    n = int(round(D * SR)); fx = np.zeros((n, 2)); cache = {}
    for name, t, gdb in c.cues:
        x = cache.setdefault(name, read(os.path.join(HERE, "assets", "sfx", f"{name}.wav")))
        a = ANCHOR.get(name)
        st = t - len(x) / SR if a == "end" else (t - np.argmax(np.abs(x).sum(1)) / SR if a == "peak" else t)
        i = int(round(st * SR)); j = min(n, i + len(x))
        if i < 0: x = x[-i:]; i = 0
        if j > i: fx[i:j] += x[: j - i] * 10 ** ((LEVEL.get(name, -8.0) + gdb) / 20)
    rng = np.random.default_rng(9)
    for vt_, sp in CRACKS:
        x = crack(rng, sp); i = int(vt_ * SR); j = min(n, i + len(x)); fx[i:j] += x[: j - i] * 10 ** (-4 / 20)
    crowd = read(os.path.join(HERE, "assets", "sfx", "crowd.wav")); crowd = np.concatenate([crowd] * (n // len(crowd) + 1))[:n]
    fx += crowd * 10 ** (-26 / 20)
    bedp = os.path.join(HERE, "assets", "bed.wav"); make_bed(bedp, D, VBRAND, style="pulse", seed=311)
    bed = read(bedp)[:n]; bed = np.pad(bed, ((0, n - len(bed)), (0, 0)))
    ramp = np.clip(np.arange(n) / SR / 3.0, 0.5, 1.0)[:, None]
    vo = read(os.path.join(HERE, "assets", "vo", "vo.wav"))[:n]; vo = np.pad(vo, ((0, n - len(vo)), (0, 0)))
    env = np.convolve(np.abs(vo).mean(1), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
    duck = 10 ** (-7 * np.clip(env / 0.05, 0, 1) / 20)
    duck = np.convolve(duck, np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
    music = bed * ramp * duck[:, None] * 10 ** (-17 / 20)
    full = (fx + music) * 10 ** (-6 / 20) + vo
    def wav(path, x):
        w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x * 0.5, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    pre, pfx = os.path.join(HERE, ".pre.wav"), os.path.join(HERE, ".fx.wav")
    wav(pre, full); wav(pfx, (fx + bed * ramp * 10 ** (-17 / 20)) * 10 ** (-6 / 20))
    m = master(pre, os.path.join(HERE, "assets", "mix.wav"))
    master(pre, os.path.join(HERE, "assets", "mix-novo.wav"), fx_path=pfx)
    os.remove(pre); os.remove(pfx)
    return m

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
"""])

HEAD = '<script type="importmap">{"imports":{"three":"./assets/vendor/three.module.min.js"}}</script>'

SCENES = [(0.0, V2, "The hook", "Contact, the center fielder takes off, a freeze just before the catch, the running catch in the gap", "THE HARDEST OUTFIELD POSITION?"),
          (V2, V3, "1. Covering the gaps", "Overhead: his coverage area; two gap drives; his curved route against the straight line", "1. COVERING THE GAPS"),
          (V3, V4, "2. Read it off the bat", "The ball frozen at contact; a shallow fly and a deep drive side by side with trajectory lines; the first steps", "2. READ IT OFF THE BAT"),
          (V4, V5, "3. Take charge", "A ball in the left-center gap: he calls it, the left fielder yields, he makes the catch", "3. TAKE CHARGE"),
          (V5, V6, "4. Finish the play", "The catch, the momentum, the throw to third as the runner tags up", "4. FINISH THE PLAY"),
          (V6, D, "The ending", "The four plays in quick cuts; the whole outfield from above; the mark", "THE CAPTAIN OF THE OUTFIELD.")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS}
    h = c.page(CSS, "Why Center Field Is Harder Than It Looks", script=True).replace('<script src="assets/gsap.min.js"></script>',
        '<script src="assets/vendor/gsap.min.js"></script>\n    ' + HEAD + f'\n    <script>window.__CC = {json.dumps(cc)}; window.__PLAY = {json.dumps(P)};</script>')
    h = h.replace("</body>", '  <script type="module" src="./assets/field.js"></script>\n  </body>')
    open(os.path.join(HERE, "index.html"), "w").write(h)
    lines = ["# Voiceover cues", "", f"The video is {D:.1f} s. To record your own read over `assets/mix-novo.wav`, start each line at its time (seconds).", "",
             "| Start | End | Scene | Line |", "|---|---|---|---|"]
    for a, b, name, desc, _ in SCENES:
        for ln in TM["lines"]:
            if a - 0.01 <= ln["t0"] + 0.08 < b: lines.append(f"| {ln['t0']:.2f} | {ln['t1']:.2f} | {name} | {ln['text']} |")
    lines += ["", "## Scenes", "", "| From | To | Scene | Shots | On screen |", "|---|---|---|---|---|"] + [f"| {a:.2f} | {b:.2f} | {n} | {d} | {t} |" for a, b, n, d, t in SCENES]
    open(os.path.join(HERE, "CUES.md"), "w").write("\n".join(lines) + "\n")
    if "--nomix" not in sys.argv:
        m = mixdown(); print(f"index.html: {D}s, {len(SHOTS)} shots; {len(c.cues)} sounds; {m['lufs']} LUFS / {m['true_peak']} dBTP")
    else: print(f"index.html: {D}s, {len(SHOTS)} shots")

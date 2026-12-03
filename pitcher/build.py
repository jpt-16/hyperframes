"""'The pitcher has the hardest job in baseball' (1080x1920), cut to the voiceover.

    python3 tools/physics.py                                       # the grounders (a hard one at him, a slow roller) -> assets/play.json
    $HYPERFRAMES_PYTHON tools/vo.py && python3 tools/assemble.py   # voiceover + per-word timing
    python3 build.py                                               # index.html + assets/mix.wav + CUES.md
    node render_par.js . <chunk dir> 30 <duration> 90 <port>

One inning, two outs, a one-run lead, a runner on first: the same pitcher through everything he handles at once. Velocity is shown once, as an illustration;
the rest is sequencing, command, the runner, fielding, pressure and consistency. No outcome is guaranteed: a well-located pitch can beat a harder one, it doesn't always.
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


PLN = json.load(open(os.path.join(HERE, "tools", "plan.json"))) if os.path.exists(os.path.join(HERE, "tools", "plan.json")) else dict(gb1=dict(tf=1.0, tr=1.35, ta=2.2), comeb=dict(tf=0.45), pbunt=dict(tf=1.7))
GB = PLN["gb1"]
FLP = {k: P["pitches"][k]["flight"] for k in ("fb", "hi", "chl", "cedge", "cfb")}
TCON = P["pitches"]["fb"]["t_contact"]
K = lambda k: round(TCON + k, 4)
TB = [[0, 0, 1080, 960], [0, 960, 1080, 960]]
RUN1 = lambda lead=12: [dict(who=1, stay="b1", lead=lead)]
H = lambda pitch="fb", **kw: dict(who="quiet", rel=0.0, pitch=pitch, **kw)
QUIET = dict(who="quiet", rel=0.0, hit="quiet")
HR = dict(who="quiet", rel=0.0, hit="hr")
# cameras (home at the origin, the mound toward -z, first base toward +x)
HANDCU = dict(c0=[-3.4, 6.1, -51.2], c1=[-3.1, 6.0, -51.5], l=[-0.45, 5.4, -53.9], f0=26, close=1)                         # the fingertips at release
RELV = dict(c0=[-1.5, 6.2, -65.5], c1=[-1.2, 6.1, -65.0], l=[-0.3, 5.1, -54.0], f0=28, close=1)                            # the release point, a little back: the delivery and the dots
PICKP = dict(c0=[-8.0, 5.4, -50], c1=[-7.0, 5.3, -51], l=[1.0, 4.4, -59.8], f0=28)                                       # the pickoff move, from beside the mound
BEHINDC = dict(c0=[1.8, 5.0, 7.0], c1=[1.2, 4.4, 5.4], l=[0.3, 2.4, -8.0], f0=30, noump=1)                                  # over the catcher's shoulder, the pitch coming in
PULL = dict(c0=[0.2, 4.4, 5.4], c1=[-30, 60, 70], l=[0.3, 3.4, -20], l1=[0, 0, -70], f0=40, f1=50, noump=1)                 # the pull back to the whole field
PULLR = dict(c0=[-30, 60, 70], c1=[0.2, 4.4, 5.4], l=[0, 0, -70], l1=[0.3, 3.4, -20], f0=50, f1=40, noump=1)
ZONEV = dict(c0=[3.0, 4.6, 5.4], c1=[3.3, 4.6, 5.0], l=[0.3, 2.4, -1.4], f0=24, noump=1)                                  # the zone from behind and to his right
TUNNEL = dict(c0=[-2.4, 6.3, -64], c1=[-1.2, 5.4, -44], l=[0.3, 2.6, -20], l1=[0.3, 2.4, -6], f0=22, f1=18)               # down the line from behind the pitcher: two pitches, one release
FACE = dict(c0=[11.5, 4.2, -0.3], c1=[10.9, 4.15, -0.3], l=[-2.4, 3.6, -0.4], f0=46)                                       # the hitter's chest view
FACE2 = dict(c0=[6.6, 4.9, -0.6], c1=[6.2, 4.85, -0.5], l=[-2.4, 4.5, -0.3], f0=56)                                        # a half-height pane
FRAMEC = dict(c0=[-0.9, 2.6, -3.6], c1=[-0.5, 2.6, -2.8], l=[0.6, 2.4, 2.2], f0=24, close=1)                              # low in front: the mitt
LOOK1 = dict(c0=[-1.8, 6.5, -64], c1=[-1.4, 6.4, -63], l=[52, 2.4, -57], f0=24)                                          # over his shoulder toward first base
PCLOSE = dict(c0=[0.4, 5.2, -42], c1=[0.3, 5.2, -44], l=[0, 4.6, -60.2], f0=17)                                          # his face, from the plate side
FIRSTP = dict(c0=[78, 2.8, -48], c1=[76, 2.8, -52], l=[60, 2.6, -63], f0=32)                                             # the pickoff, low from the foul side
FIRSTP2 = dict(c0=[48, 3.2, -44], c1=[50, 3.2, -48], l=[58, 2.6, -64], f0=30)                                            # the pickoff, from the infield
CMBK = dict(c0=[-10, 5.0, -75], c1=[-8, 4.8, -72], l=[0.3, 3.0, -54], f0=34)                                              # behind and to the side of the mound
BUNTC = dict(c0=[12, 6.0, -60], c1=[10, 5.6, -58], l=[-8, 1.5, -42], f0=38)                                              # the bunt, from the first base side
COVC = dict(c0=[82, 6.5, -40], c1=[80, 6.0, -42], l=[48, 1.8, -72], f0=40)                                               # covering first, from the foul side
V1, V2, V3, V4, V5, V6, V7, V8 = S["h2"], S["p1"], S["p2"], S["p3"], S["p4"], S["p5"], S["p6"], S["e1"]

# ----------------------------------------------------------------- 1 the hook: 100 mph, the easy part; then everything else, at once
shot(0.0, 1.5, "world", [0.0, 1.5], [-0.55, 0.05], hit=H("fb", take=-0.3), streak=1, **HANDCU)
shot(1.5, V1, "world", [1.5, V1], [0.12, 0.62], hit=H("fb", take=-0.3), streak=1, **BEHINDC)
shot(V1, V2, "world", [V1, V2], [-1.8, -1.8], hit=H("fb", take=-0.3), rn=RUN1(), **PULL)

# ----------------------------------------------------------------- 2 the plan: a fastball up, then a changeup down from the same hand
shot(V2, V2 + 1.8, "world", [V2, V2 + 1.8], [-FLP["hi"] - 0.55, 0.35], c=dict(kind="recv", id="hi", base="set"), rn=RUN1(), zone=1, spots=[dict(x=0.2, y=3.9, c=0x56d1ff, v=[V2 + 1.0])], **ZONEV)
shot(V2 + 1.8, V2 + 4.2, "world", [V2 + 1.8, V2 + 4.2], [-0.95, 0.15], hit=H("hi", take=-0.3), expect=[dict(pitch="hi", v=[V2 + 2.0, NEVER], c="#56D1FF"), dict(pitch="chl", v=[V2 + 2.5, NEVER], c="#FF6A3D")], **TUNNEL)
shot(V2 + 4.2, V2 + 6.2, "world", [V2 + 4.2, V2 + 6.2], [-FLP["chl"] - 0.55, 0.35], c=dict(kind="recv", id="chl", base="low"), rn=RUN1(), zone=1, spots=[dict(x=0.2, y=3.9, c=0x56d1ff, v=[0]), dict(x=0.2, y=1.7, c=0xff6a3d, v=[V2 + 5.0])], **ZONEV)
shot(V2 + 6.2, V3, "world", [V2 + 6.2, V3], [K(-0.7), K(0.3)], hit=H("chl"), ghost=0.014, **FACE)

# ----------------------------------------------------------------- 3 command: location over velocity
CA, CB = V3 + 2.5, V3 + 5.0
shot(V3, CA, "world", [V3, CA], [0, 0], panes=[dict(rect=TB[0], hit=QUIET, vs=[V3, CA], ts=[K(-0.75), K(0.25)]), dict(rect=TB[1], hit=H("cedge"), vs=[V3, CA], ts=[K(-0.75), K(0.25)], ghost=0.014)], **FACE2)
RED = [(-0.6, 1.2), (0.9, 3.9), (1.5, 2.7), (-0.2, 0.9), (1.3, 1.1), (0.0, 3.8), (-1.0, 2.9), (0.4, 4.3)]
GRN = [(0.84, 2.3), (0.8, 2.36), (0.88, 2.26), (0.82, 2.2), (0.86, 2.34), (0.78, 2.28), (0.9, 2.32), (0.84, 2.2)]
SP = [dict(x=x, y=y, c=0xff4d4d, v=[CA + 0.1 + 0.16 * i, CA + 1.5]) for i, (x, y) in enumerate(RED)] + [dict(x=x, y=y, c=0x3dd68c, v=[CA + 1.55 + 0.12 * i]) for i, (x, y) in enumerate(GRN)]
shot(CA, CB, "world", [CA, CB], [-3.0, -3.0], c=dict(kind="rest", id="cfb"), rn=RUN1(), zone=1, spots=SP, **ZONEV)
shot(CB, V4, "world", [CB, V4], [-FLP["cedge"] - 0.4, 0.5], c=dict(kind="recv", id="cedge", base="mid"), rn=RUN1(), zone=1, mk=[0.86, 2.3], **FRAMEC)

# ----------------------------------------------------------------- 4 the runner: the look, the timing, the pickoff
shot(V4, V4 + 1.9, "world", [V4, V4 + 1.9], [-3.0, -3.0], hit=H("fb", take=-0.3), plook=1, rn=[dict(who=1, stay="b1", lead=13)], **LOOK1)
shot(V4 + 1.9, V4 + 3.5, "world", [V4 + 1.9, V4 + 3.5], [-1.6, 0.0], hit=H("fb", take=-0.3), tempo=0.7, plook=1, rn=[dict(who=1, stay="b1", lead=9)], **dict(LOOK1, c0=[-3.4, 6.2, -58], c1=[-2.4, 5.8, -54], l=[12, 3.2, -62], f0=36))
shot(V4 + 3.5, V4 + 5.4, "world", [V4 + 3.5, V4 + 5.4], [-2.8, -0.05], hit=H("fb", take=-0.3), plook=1, rn=[dict(who=1, stay="b1", lead=12)], **dict(LOOK1, c0=[-3.4, 6.2, -58], c1=[-2.4, 5.8, -54], l=[12, 3.2, -62], f0=36))
shot(V4 + 5.4, V4 + 6.7, "world", [V4 + 5.4, V4 + 6.7], [-0.95, 0.12], play="rt", pick=dict(lead=12), **PICKP)
shot(V4 + 6.7, V4 + 7.9, "world", [V4 + 6.7, V4 + 7.9], [-0.05, 0.85], play="rt", pick=dict(lead=12), streak=1, **FIRSTP)
shot(V4 + 7.9, V5, "world", [V4 + 7.9, V5], [-0.4, 0.7], play="rt", pick=dict(lead=12, dive=0.2), streak=1, **FIRSTP2)

# ----------------------------------------------------------------- 5 the fielding: a comebacker, a bunt, covering first
TAG = GB["ta"]
RUNG = [dict(who=1, **{"from": "home"}, to="b1", tArr=round(TAG + 0.45, 4), lead=0, short=1.7, touch=True)]
shot(V5, V5 + 1.7, "world", [V5, V5 + 1.7], [0.15, 1.35], play="comeb", streak=1, bglow=1, **CMBK)
shot(V5 + 1.7, V5 + 3.4, "world", [V5 + 1.7, V5 + 3.4], [0.8, 2.45], play="pbunt", **BUNTC)
shot(V5 + 3.4, V6, "world", [V5 + 3.4, V6], [GB["tf"] - 0.5, TAG + 0.55], play="gb1", rn=RUNG, noump=1, **COVC)

# ----------------------------------------------------------------- 6 the pressure: one mistake, then the next pitch
shot(V6, V6 + 1.6, "world", [V6, V6 + 1.6], [-3.0, -2.6], hit=H("fb", take=-0.3), breath=1, rn=RUN1(), **PCLOSE)
shot(V6 + 1.6, V6 + 3.2, "world", [V6 + 1.6, V6 + 3.2], [K(-0.55), K(0.55)], hit=HR, streak=1, bglow=1, **FACE)
shot(V6 + 3.2, V6 + 5.1, "world", [V6 + 3.2, V6 + 5.1], [-3.0, -2.6], hit=H("fb", take=-0.3), breath=1, **PCLOSE)
shot(V6 + 5.1, V7, "world", [V6 + 5.1, V7], [K(-0.75), K(0.35)], hit=H("cedge"), ghost=0.014, **FACE)

# ----------------------------------------------------------------- 7 the outing: the release point, pitch after pitch
import random
rnd = random.Random(7)
REL0 = json.load(open(os.path.join(HERE, "tools", "release.json")))["release"]
def dots(n, v0, dv, s0, s1, drop1):
    out = []
    for i in range(n):
        u = i / max(1, n - 1); sp = s0 + (s1 - s0) * u
        out.append(dict(v=round(v0 + dv * i, 3), p=[round(REL0[0] + rnd.gauss(0, sp) , 3), round(REL0[1] - drop1 * u + rnd.gauss(0, sp), 3), round(REL0[2] + rnd.gauss(0, sp * 0.6), 3)], c=0xffd84d if u < 0.5 else 0xff6a3d))
    return out
RDS = dots(12, V7 + 0.55, 0.4, 0.03, 0.34, 0.45)
saw = lambda a, b, n: ([x for i in range(n) for x in (a + (b - a) * i / n, a + (b - a) * i / n + 0.001)], [x for i in range(n) for x in (-0.25, 0.1)])
vs1, ts1 = saw(V7, V7 + 6.1, 12); vs1.append(V7 + 6.1); ts1.append(0.1)
# the pitcher's release again and again: each pass of the delivery ends at the release and a dot stays in the air
SEQ_V = []; SEQ_T = []
nrep = 12; per = (V8 - V7) / nrep
for i in range(nrep):
    SEQ_V += [V7 + i * per + 0.001, V7 + (i + 1) * per - 0.001]; SEQ_T += [-0.5, 0.06]
RDS = dots(nrep, V7 + per, per, 0.03, 0.36, 0.5)
shot(V7, V8, "world", SEQ_V, SEQ_T, hit=H("fb", take=-0.3), rd=RDS, **RELV)

# ----------------------------------------------------------------- 8 the ending: velocity is one number
shot(V8, V8 + 2.0, "world", [V8, V8 + 2.0], [K(-0.6), K(0.4)], hit=H("cedge"), ghost=0.012, **FACE)
shot(V8 + 2.0, D, "world", [V8 + 2.0, D], [-1.8, -1.8], hit=H("fb", take=-0.3), rn=RUN1(), **PULLR)

for x, y in zip(SHOTS, SHOTS[1:]): assert abs(x["b"] - y["a"]) < 1e-3 and x["b"] > x["a"], (x, y)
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








def state(sid, t0, t1, bases, outs):
    pos = {"b2": (50, 8), "b1": (88, 46), "b3": (12, 46), "home": (50, 84)}
    sq = "".join(f'<rect x="{x - 9}" y="{y - 9}" width="18" height="18" transform="rotate(45 {x} {y})" fill="{"#FFD84D" if k in bases else "#1b2330"}" stroke="#F4F6F8" stroke-width="2.5"/>' for k, (x, y) in pos.items())
    dots = "".join(f'<circle cx="{34 + 16 * i}" cy="112" r="6" fill="{"#FF4D4D" if i < outs else "none"}" stroke="#F4F6F8" stroke-width="2"/>' for i in range(3))
    html = f'<div class="bs"><svg viewBox="0 0 100 124" width="190" height="236"><polygon points="50,8 88,46 50,84 12,46" fill="none" stroke="rgba(244,246,248,.35)" stroke-width="2"/>{sq}{dots}</svg><b>{outs} OUT{"S" if outs != 1 else ""}</b></div>'
    c.clip(sid, t0, t1, html, cls="layer", style="z-index:15")


def hud(sid, t0, t1, bases, outs, count, scale=1.0):
    pos = {"b2": (50, 8), "b1": (88, 46), "b3": (12, 46), "home": (50, 84)}
    sq = "".join(f'<rect x="{x - 9}" y="{y - 9}" width="18" height="18" transform="rotate(45 {x} {y})" fill="{"#FFD84D" if k in bases else "#1b2330"}" stroke="#F4F6F8" stroke-width="2.5"/>' for k, (x, y) in pos.items())
    dots = "".join(f'<circle cx="{34 + 16 * i}" cy="112" r="6" fill="{"#FF4D4D" if i < outs else "none"}" stroke="#F4F6F8" stroke-width="2"/>' for i in range(3))
    html = f'<div class="bs" style="transform:scale({scale});transform-origin:left bottom"><svg viewBox="0 0 100 124" width="190" height="236"><polygon points="50,8 88,46 50,84 12,46" fill="none" stroke="rgba(244,246,248,.35)" stroke-width="2"/>{sq}{dots}</svg><b>{outs} OUT{"S" if outs != 1 else ""} · {count}</b><i>BOT 9 · UP 1</i></div>'
    c.clip(sid, t0, t1, html, cls="layer", style="z-index:15")
def gauge(gid, t0, t1, top):
    ticks = "".join(f'<line x1="0" y1="-208" x2="0" y2="{-186 if i % 2 else -176}" transform="rotate({-120 + i * 240 / 11:.2f})" />' for i in range(12))
    nums = "".join(f'<text transform="rotate({-120 + m / 110 * 240:.2f}) translate(0 -146) rotate({120 - m / 110 * 240:.2f})">{m}</text>' for m in range(0, 101, 20))
    c.clip(gid, t0, t1, f"""<div class="gauge" id="{gid}x" style="top:{top}px"><svg viewBox="-240 -240 480 330" width="560" height="385">
      <path d="M -180.1 104 A 208 208 0 1 1 180.1 104" class="garc"/><path d="M -180.1 104 A 208 208 0 1 1 180.1 104" class="ghot" pathLength="240" />
      <g class="gtk">{ticks}</g><g class="gnum">{nums}</g><g class="gneedle"><polygon points="-9,0 9,0 0,-196" class="gnd"/></g><circle r="20" class="ghub"/></svg>
      <div class="gread"><b class="gdig">0</b><span>MPH</span></div></div>""", cls="layer", style="z-index:24"); pop(f"#{gid}x", t0, 12)
GAUGE = [[0, 0], [0.9, 100], [V1 + 0.2, 100], [V1 + 0.9, 100], [D, 100]]
def tag(tid, t0, t1, text, top=250):
    c.clip(tid, t0, t1, f'<div class="stag" id="{tid}x" style="top:{top}px">{esc(text)}</div>', cls="layer", style="z-index:22"); pop(f"#{tid}x", t0, 12)
# 1 the hook
title("t1", 0.0, V1, [("The easy part", ""), ("of pitching.", "yl")], 250, "big")
gauge("g1", 0.1, V1, 1010)
note("n1", 0.2, V1, "Illustration. Velocity is the number everyone sees.", 1500)
title("t2", V1, V2, [("Everything", ""), ("else, at once.", "yl")], 250, "big")
hud("h0", V1 + 0.3, D - 1.55, ["b1"], 2, "3-2")
# 2 pitch sequencing
tag("g1t", V2, V3, "PITCH SEQUENCING")
chip("k2a", V2 + 0.3, V2 + 1.8, "FASTBALL UP", 1500, "sm cy"); chip("k2b", V2 + 1.8, V2 + 4.2, "SAME LOOK, SAME RELEASE", 1500, "sm yl")
chip("k2c", V2 + 4.2, V2 + 6.2, "THEN CHANGEUP DOWN", 1500, "sm or"); chip("k2d", V2 + 6.2, V3, "UNTIL IT ISN'T", 1500, "sm rd")
# 3 command
tag("g2t", V3, V4, "COMMAND")
c.clip("pl3a", V3 + 0.1, CA, '<div class="plb" style="top:858px;left:50%">RIGHT DOWN THE MIDDLE</div>', cls="layer", style="z-index:13")
c.clip("pl3b", V3 + 0.1, CA, '<div class="plb or" style="top:1818px;left:50%">ON THE CORNER</div>', cls="layer", style="z-index:13")
c.clip("hd3", V3, CA, '<div class="hdiv" style="top:958px"></div>', cls="layer", style="z-index:11")
chip("k3a", CA + 0.1, CA + 1.5, "ANYWHERE", 1500, "sm rd"); chip("k3b", CA + 1.55, CB, "WHERE HE WANTS IT", 1500, "sm gr"); chip("k3c", CB, V4, "ON THE EDGE", 1500, "sm yl")
note("n3", V3 + 0.2, CA, "A well-located pitch can beat a harder one. It doesn't always.", 1620)
# 4 runners
tag("g3t", V4, V5, "THE RUNNER")
chip("k4a", V4 + 0.2, V4 + 1.9, "PITCHING TO ONE, WATCHING ANOTHER", 1500, "sm cy"); chip("k4b", V4 + 1.9, V4 + 3.5, "QUICK TO THE PLATE", 1500, "sm yl"); chip("k4c", V4 + 3.5, V4 + 5.4, "A LONGER HOLD", 1500, "sm or")
chip("k4d", V4 + 5.4, V5, "THROWING OVER", 1500, "sm rd")
# 5 fielding
tag("g4t", V5, V6, "FIELDING")
chip("k5a", V5 + 0.1, V5 + 1.7, "COMEBACKER", 1500, "sm cy"); chip("k5b", V5 + 1.7, V5 + 3.4, "BUNT", 1500, "sm yl"); chip("k5c", V5 + 3.4, V6, "COVERING FIRST", 1500, "sm gr")
# 6 pressure
tag("g5t", V6, V7, "PRESSURE")
chip("k6a", V6 + 0.1, V6 + 1.6, "ONE RUN. TWO OUTS.", 1500, "sm yl"); chip("k6b", V6 + 1.6, V6 + 3.2, "ONE MISTAKE", 1500, "sm rd"); chip("k6c", V6 + 3.2, V6 + 5.1, "LET IT GO", 1500, "sm cy"); chip("k6d", V6 + 5.1, V7, "THE NEXT PITCH", 1500, "sm gr")
# 7 the outing
tag("g6t", V7, V8, "CONSISTENCY")
chip("k7a", V7 + 0.1, V7 + 2.6, "EARLY IN THE OUTING", 1500, "sm yl"); chip("k7b", V7 + 3.2, V8, "LATE IN THE OUTING", 1500, "sm or")
note("n7", V7 + 0.2, V8, "Illustration. Release points can drift as an outing goes on.", 1620)
# 8 the ending: the list, stacked
LST = ["SEQUENCING", "COMMAND", "RUNNERS", "FIELDING", "COMPOSURE", "CONSISTENCY"]
for i, w_ in enumerate(LST): chip(f"e{i}", V8 + 0.25 + 0.4 * i, D - 1.55, w_, 640 + 82 * i, "sm yl", 40)
VBRAND = round(D - 1.55, 3)
title("t9", V8 + 2.0, D, [("Much more", ""), ("than velocity.", "yl")], 250, "big")

# ----------------------------------------------------------------- captions: the voiceover, word by word, a few words at a time
KEY = {"pitching", "easy", "hundred", "plan", "fastball", "changeup", "location", "corner", "runner", "timing", "fielding", "comebackers", "bunts", "first", "mistake", "pitch", "consistency", "velocity", "hitters", "pressure", "mechanics", "command", "focus"}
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
for tt in [V1, V2, V3, V4, V5, V6, V7, V8 + 2.0]: cue("impact", tt, -7)
def pv(sh, t, pi=0):
    p0 = sh["panes"][pi] if "panes" in sh else sh
    v = vat(p0.get("vs", sh["vs"]), p0.get("ts", sh["ts"]), t)
    return v if v is not None and sh["a"] <= v < sh["b"] else None
CRACKS = []
for sh in SHOTS:
    p0 = sh["panes"] if "panes" in sh else [sh]
    for i, pn in enumerate(p0):
        h_ = pn.get("hit") or sh.get("hit"); c_ = pn.get("c") or sh.get("c")
        if h_ and h_.get("hit"):
            v = pv(sh, K(0.0), i)
            if v is not None: CRACKS.append((v, False))
        elif h_:
            v = pv(sh, FLP.get(h_.get("pitch", "fb"), 0.43) + 0.01, i)
            if v is not None: cue("glove", v, -3)
        if c_ and c_.get("kind") == "recv":
            v = pv(sh, 0.0, i)
            if v is not None: cue("glove", v, -2)
        if sh.get("pick"):
            v = pv(sh, 0.0)
            if v is not None: cue("whoosh", v, -8)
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
.bs i {{ font-style:normal; {MONO} font-size:20px; letter-spacing:.12em; color:{MUTED}; margin-top:2px; }}

.stag {{ position:absolute; left:50%; transform:translateX(-50%); padding:10px 26px; border-radius:12px; background:rgba(5,8,13,.82); border-left:8px solid {Y}; {BC} font-size:62px; letter-spacing:.03em; color:#fff; white-space:nowrap; text-shadow:0 3px 14px rgba(0,0,0,.8); }}
.bs {{ position:absolute; left:34px; top:1480px; display:grid; justify-items:center; }}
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
"""])

HEAD = '<script type="importmap">{"imports":{"three":"./assets/vendor/three.module.min.js"}}</script>'

SCENES = [(0.0, V2, "The hook", "A hundred miles an hour: the release, the catch, the gauge: the easy part; then the pull back to the whole situation: two outs, a one-run lead, a runner on first", "THE EASY PART OF PITCHING. EVERYTHING ELSE, AT ONCE."),
          (V2, V3, "Pitch sequencing", "A fastball up; two pitches from one release; a changeup down; the hitter fooled", "PITCH SEQUENCING"),
          (V3, V4, "Command", "A pitch down the middle against one on the corner; scattered locations against a tight group; the pitch on the edge", "COMMAND"),
          (V4, V5, "The runner", "The look over his shoulder, a quick delivery, a longer hold, the pickoff", "THE RUNNER"),
          (V5, V6, "Fielding", "A comebacker, a bunt, covering first", "FIELDING"),
          (V6, V7, "Pressure", "The situation, one mistake, letting it go, the next pitch", "PRESSURE"),
          (V7, V8, "Consistency", "The release point, pitch after pitch: tight early, drifting late", "CONSISTENCY"),
          (V8, D, "The ending", "Six jobs stacked up beside the one number everyone sees; the pull back; the line", "MUCH MORE THAN VELOCITY.")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS, "gauge": GAUGE}
    h = c.page(CSS, "The Pitcher Has the Hardest Job in Baseball", script=True).replace('<script src="assets/gsap.min.js"></script>',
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

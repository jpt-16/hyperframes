"""'Why MLB hitters take pitches right down the middle' (1080x1920), cut to the voiceover.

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
for _ln in TM["lines"]:       # "M L B" is read as three letters, written as one word
    _w = _ln["words"]
    for _i in range(len(_w) - 2):
        if [x["w"] for x in _w[_i:_i + 3]] == ["M", "L", "B"]: _w[_i:_i + 3] = [dict(w="MLB", t0=_w[_i]["t0"], t1=_w[_i + 2]["t1"])]; break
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


NEVER = 1e9

FLP = {k: P["pitches"][k]["flight"] for k in ("fb", "hi", "chl", "cedge", "cfb")}
TCON = P["pitches"]["fb"]["t_contact"]
K = lambda k: round(TCON + k, 4)
TB = [[0, 0, 1080, 960], [0, 960, 1080, 960]]
H = lambda pitch="fb", **kw: dict(who="quiet", rel=0.0, pitch=pitch, **kw)
QUIET = dict(who="quiet", rel=0.0, hit="quiet")
HR = dict(who="quiet", rel=0.0, hit="hr")
CY, RD, GR = 0x56d1ff, 0xff4d4d, 0x3dd68c
# cameras (home at the origin, the mound toward -z, first base toward +x; he stands at x = -3.2, facing +x)
FACE = dict(c0=[11.5, 4.2, -0.3], c1=[10.9, 4.15, -0.3], l=[-2.4, 3.6, -0.4], f0=46)                                       # his chest, face-on from the first-base side
FACEW = dict(c0=[14, 4.6, -1.0], c1=[12, 4.4, -0.5], l=[-1.0, 3.2, -0.6], f0=50)
ZONEH = dict(c0=[3.0, 6.4, 5.6], c1=[3.3, 6.4, 5.2], l=[0.25, 2.7, -1.4], f0=30, noump=1)                                   # the zone from behind and to his right
ZONEP = dict(c0=[3.0, 4.4, 5.6], c1=[3.2, 4.4, 5.2], l=[0.3, 2.5, -1.4], f0=28, noump=1)                                   # a half-height pane
TUNNEL = dict(c0=[-2.4, 6.3, -64], c1=[-1.2, 5.4, -44], l=[0.3, 2.6, -20], l1=[0.3, 2.4, -6], f0=22, f1=18)               # down the line from behind the pitcher
BCAST = dict(c0=[0.5, 13, -110], c1=[0.5, 12, -100], l=[-0.5, 3.0, -8], f0=11, noump=1)                                    # a broadcast camera: high, behind the mound
EYEC = dict(a0=18, a1=8, d0=2.2, d1=1.9, cy=0.16, f0=28, noump=1)
FACE2 = dict(c0=[6.6, 4.4, -0.6], c1=[6.2, 4.35, -0.5], l=[-2.4, 3.9, -0.3], f0=46)
V1, V2, V3, V4, V5, V6, V7, V8 = S["h2"], S["p1"], S["p2"], S["p3"], S["p4"], S["p5"], S["p6"], S["e1"]
tcross = lambda pk: FLP[pk]

# ----------------------------------------------------------------- 1 the hook: a pitch right down the middle, and he doesn't move
shot(0.0, 1.5, "hride", [0.0, 1.5], [-0.04, 0.2], hit=H("fb", take=-0.3), streak=1, off=[-0.9, 0.5, -2.0], f0=36, f1=46)
shot(1.5, 3.1, "hpov", [1.5, 3.1], [0.2, 0.55], hit=H("fb", take=-0.3), zone=1, spots=[dict(x=0.12, y=2.5, c=RD, v=[2.62])], f0=30, f1=44)
shot(3.1, V1, "world", [3.1, V1], [0.25, 0.7], hit=H("fb", take=-0.3), **dict(BCAST, c0=[-3.5, 4.8, 12], c1=[-2.5, 4.6, 11], l=[-1.6, 3.4, -2.0], f0=30))

# ----------------------------------------------------------------- 2 it looks like a mistake... or a decision
shot(V1, V1 + 1.6, "world", [V1, V1 + 1.6], [K(-0.5), K(0.45)], hit=H("fb", take=-0.3), noump=1, **FACE)
shot(V1 + 1.6, V2, "world", [V1 + 1.6, V2], [-3.0, -3.0], c=dict(kind="rest", id="cfb"), zone=1, grid=1,
     cells=[dict(c=[i, j], col=0xffffff, o=0.16, v=[V1 + 1.8 + 0.06 * (3 * j + i)]) for j in range(3) for i in range(3)], **ZONEH)

# ----------------------------------------------------------------- 3 hitters have a plan
shot(V2, V2 + 1.5, "world", [V2, V2 + 1.5], [-1.2, -0.6], hit=H("fb", take=-0.3), noump=1, **FACE)
CYC = lambda a: [dict(c=[2, 0], col=CY, o=0.5, v=[a], pulse=1)]
shot(V2 + 1.5, V3, "world", [V2 + 1.5, V3], [-FLP["fb"] - 0.9, 0.95], c=dict(kind="recv", id="fb", base="mid"), zone=1, grid=1,
     cells=CYC(V2 + 1.6) + [dict(c=[1, 1], col=RD, o=0.4, v=[V3 - 1.6])], spots=[dict(x=0.12, y=2.5, c=RD, v=[V3 - 1.75])], **ZONEH)

# ----------------------------------------------------------------- 4 recognition: type, location, movement, and the time to read them
RA, RB = V3 + 2.8, V3 + 5.3
shot(V3, RA, "hpov", [V3, RA], [0.0, 0.34], hit=H("fb", take=-0.3), zone=1, f0=13, f1=40)
shot(RA, RB, "world", [RA, RB], [-0.95, 0.15], hit=H("fb", take=-0.3), expect=[dict(pitch="fb", v=[RA + 0.2, NEVER], c="#56D1FF"), dict(pitch="chl", v=[RA + 0.6, NEVER], c="#FF6A3D")], ball2=dict(pitch="chl"), glow=1, bgs=0.045, gcol=0x56d1ff, gcol2=0xff6a3d, **TUNNEL)
shot(RB, V4, "hpov", [RB, V4], [0.0, 0.46], hit=H("chl", take=-0.3), zone=1, f0=13, f1=40)

# ----------------------------------------------------------------- 5 the count: the same pitch, a different decision
shot(V4, V5, "world", [V4, V5], [0, 0], panes=[
    dict(rect=TB[0], vs=[V4, V5], ts=[-0.75, 0.42], hit=H("cedge", take=-0.3), **FACE2),
    dict(rect=TB[1], vs=[V4, V5], ts=[-0.75, 0.42], hit=H("cedge", sk=0.012), ghost=0.014, **FACE2)], **FACE2)

# ----------------------------------------------------------------- 6 sequencing: two fastballs up, and the next one isn't what he expects
SA, SB = V5 + 1.45, V5 + 2.9
shot(V5, SA, "world", [V5, SA], [-FLP["hi"] - 0.5, 0.4], c=dict(kind="recv", id="hi", base="set"), zone=1, grid=1, spots=[dict(x=0.2, y=3.9, c=CY, v=[V5 + 0.75])], **ZONEH)
shot(SA, SB, "world", [SA, SB], [-FLP["hi"] - 0.5, 0.4], c=dict(kind="recv", id="hi", base="set"), zone=1, grid=1, spots=[dict(x=0.2, y=3.9, c=CY, v=[0]), dict(x=0.05, y=3.8, c=CY, v=[SA + 0.75])], **ZONEH)
shot(SB, V6, "hpov", [SB, V6], [0.0, 0.5], hit=H("fb", take=-0.3), zone=1, expect=[dict(pitch="hi", v=[SB + 0.1, SB + 1.6], c="#FF6A3D")], f0=13, f1=40)

# ----------------------------------------------------------------- 7 a strike is not a good pitch to hit
ST1, ST2, ST3 = V6 + 2.1, V6 + 3.5, V7
shot(V6, ST1, "world", [V6, ST1], [-FLP["cedge"] - 0.55, 0.45], c=dict(kind="recv", id="cedge", base="mid"), zone=1, grid=1,
     cells=[dict(c=[2, 1], col=RD, o=0.38, v=[V6 + 0.9])], spots=[dict(x=0.72, y=2.5, c=RD, v=[V6 + 0.75])], **ZONEH)
shot(ST1, ST2, "world", [ST1, ST2], [-3.0, -3.0], c=dict(kind="rest", id="cfb"), zone=1, grid=1, cells=[dict(c=[1, 1], col=GR, o=0.5, v=[ST1 + 0.1], pulse=1)], **ZONEH)
shot(ST2, ST3, "world", [ST2, ST3], [K(-0.2), K(0.55)], hit=HR, ghost=0.012, bglow=1, streak=1, noump=1, **FACE)

# ----------------------------------------------------------------- 8 not every take is a plan
shot(V7, V7 + 2.2, "eyes", [V7, V7 + 2.2], [-0.5, 0.5], hit=H("chl", take=-0.3), eyes=1, **EYEC)
shot(V7 + 2.2, V8, "world", [V7 + 2.2, V8], [K(-0.45), K(0.5)], hit=H("fb", sk=0.17), noump=1, **FACE)

# ----------------------------------------------------------------- 9 the ending: choose the pitch
shot(V8, V8 + 2.0, "world", [V8, V8 + 2.0], [-3.0, -3.0], c=dict(kind="rest", id="cfb"), zone=1, grid=1,
     cells=[dict(c=[i, j], col=0xffffff, o=0.2, v=[V8 + 0.1]) for j in range(3) for i in range(3)], **ZONEH)
shot(V8 + 2.0, D, "world", [V8 + 2.0, D], [-3.0, -3.0], c=dict(kind="rest", id="cfb"), zone=1, grid=1, cells=[dict(c=[1, 1], col=GR, o=0.55, v=[V8 + 2.1], pulse=1)], **dict(ZONEH, c0=[3.3, 4.6, 5.0], c1=[5.5, 5.5, 7.5], f1=30))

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
title("t1", 0.0, 3.2, [("Right down", ""), ("the middle.", "yl")], 250, "big")
chip("c1", 3.2, V1, "STRIKE", 1500, "big rd")
# 2 a mistake, or a decision
chip("k2a", V1, V1 + 1.6, "A MISTAKE?", 1500, "sm rd"); chip("k2b", V1 + 1.6, V2, "OR A DECISION.", 1500, "sm yl")
# 3 the plan
tag("g1t", V2, V3, "THE PLAN")
chip("k3a", V2 + 0.05, V2 + 1.5, "HE HAS A PLAN", 1500, "sm cy"); chip("k3b", V2 + 1.55, V3 - 1.7, "LOOKING FOR THIS", 1500, "sm cy"); chip("k3c", V3 - 1.7, V3, "A STRIKE. NOT HIS PITCH.", 1500, "sm rd")
# 4 recognition
tag("g2t", V3, V4, "RECOGNITION")
chip("k4a", W("p2", "type") - 0.1, W("p2", "location") - 0.1, "PITCH TYPE?", 1500, "sm cy"); chip("k4b", W("p2", "location") - 0.1, W("p2", "movement") - 0.1, "LOCATION?", 1500, "sm yl"); chip("k4c", W("p2", "movement") - 0.1, RA, "MOVEMENT?", 1500, "sm or")
chip("k4d", RA, RB, "SAME RELEASE. SAME PATH.", 1500, "sm yl"); chip("k4e", RB, V4, "TOO LATE.", 1500, "sm rd")
# 5 the count
tag("g3t", V4, V5, "THE COUNT")
chip("k5a", V4 + 0.1, V5, "AHEAD: HE CAN WAIT", 760, "sm cy"); chip("k5b", V4 + 0.1, V5, "TWO STRIKES: HE HAS TO PROTECT", 1720, "sm or")
hdiv("hd5", V4, V5, [958])
def inset(iid, t0, t1, top, cells, ring=None, dot=None):
    rects = "".join(f'<rect id="{iid}c{i}{j}" x="{21 + 26 * i}" y="{30 + 30 * (2 - j)}" width="26" height="30" fill="{col}" opacity="0"/>' for i in range(3) for j in range(3) for col in ["#56D1FF"] if (i, j) in [tuple(x[0]) for x in cells] or True)
    grid = "".join(f'<line x1="{21 + 26 * i}" y1="30" x2="{21 + 26 * i}" y2="120" />' for i in range(1, 3)) + "".join(f'<line x1="21" y1="{30 + 30 * j}" x2="99" y2="{30 + 30 * j}" />' for j in range(1, 3))
    c.clip(iid, t0, t1, f'<div class="zi" id="{iid}x" style="top:{top}px"><svg viewBox="0 0 120 150" width="260" height="325"><rect id="{iid}ring" x="8" y="17" width="104" height="116" rx="6" fill="none" stroke="#FF6A3D" stroke-width="3" opacity="0"/>{rects}<rect x="21" y="30" width="78" height="90" fill="none" stroke="#F4F6F8" stroke-width="2.2"/><g stroke="rgba(244,246,248,.55)" stroke-width="1">{grid}</g><circle id="{iid}dot" cx="{21 + 26 * 2.55:.1f}" cy="{30 + 30 * 1.5:.1f}" r="5.5" fill="#FF4D4D" opacity="0"/></svg></div>', cls="layer", style="z-index:16")
    pop(f"#{iid}x", t0, 10)
    for (i, j), col, a, op in cells:
        c.set(f"#{iid}c{i}{j}", o(fill=col), t0); c.ft(f"#{iid}c{i}{j}", o(opacity=0), o(opacity=op, duration=0.3, ease="power2.out"), a)
    if ring: c.ft(f"#{iid}ring", o(opacity=0), o(opacity=1, duration=0.3), ring)
    if dot: c.ft(f"#{iid}dot", o(opacity=0, scale=0.3, transformOrigin="center"), o(opacity=1, scale=1, duration=0.2, ease="back.out(2)"), dot)
inset("zi1", V4 + 0.1, V5, 340, [((0, 1), "#56D1FF", V4 + 0.5, 0.7)], None, V4 + 3.0)
inset("zi2", V4 + 0.1, V5, 1300, [((i, j), "#FF6A3D", V4 + 1.6 + 0.07 * (3 * j + i), 0.4) for j in range(3) for i in range(3)], V4 + 1.3, V4 + 3.0)
# 6 sequencing
tag("g4t", V5, V6, "SEQUENCING")
chip("k6a", V5 + 0.1, SA, "PITCH 1: FASTBALL", 1500, "sm cy"); chip("k6b", SA, SB, "PITCH 2: FASTBALL", 1500, "sm cy"); chip("k6c", SB, V6, "NOT WHAT HE EXPECTED", 1500, "sm or")
# 7 a strike is not a good pitch to hit
tag("g5t", V6, V7, "STRIKE VS. GOOD PITCH")
chip("k7a", V6 + 0.1, ST1, "A STRIKE ON THE EDGE", 1500, "sm rd"); chip("k7b", ST1, ST2, "HIS ZONE", 1500, "sm gr"); chip("k7c", ST2, V7, "DAMAGE", 1500, "sm gr")
note("n7", V6 + 0.2, ST1, "Illustration. Zone cells are not measured data.", 1620)
# 8 not every take is a plan
tag("g6t", V7, V8, "NOT EVERY TAKE IS A PLAN")
chip("k8a", V7 + 0.1, V7 + 2.2, "MISREAD THE PITCH", 1500, "sm yl"); chip("k8b", V7 + 2.2, V8, "DIDN'T COMMIT IN TIME", 1500, "sm rd")
# 9 the ending
title("t9", V8 + 2.0, D, [("Choose", ""), ("the pitch.", "yl")], 250, "big")
chip("k9a", V8 + 0.1, V8 + 2.0, "SEE A STRIKE, SWING?", 1500, "sm rd")
c.clip("x9", V8 + 0.7, V8 + 2.0, '<div class="notrule" style="top:1390px;font-size:80px;color:#FF4D4D">&#10005;</div>', cls="layer", style="z-index:15")
VBRAND = round(D - 1.55, 3)
GAUGE = []
NOTE = None

# ----------------------------------------------------------------- captions: the voiceover, word by word, a few words at a time
KEY = {"plan", "recognition", "count", "protect", "strike", "damage", "hittable", "zone", "pitch", "decision", "fastballs", "expecting", "misreads", "commit", "swinging", "swing", "middle", "hitter", "choosing"}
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
"""])

HEAD = '<script type="importmap">{"imports":{"three":"./assets/vendor/three.module.min.js"}}</script>'

SCENES = [(0.0, V2, "The hook", "A pitch right down the middle from the pitcher's hand, the hitter's eyes and the plate; he doesn't move; STRIKE; a mistake, or a decision", "RIGHT DOWN THE MIDDLE."),
          (V2, V3, "The plan", "Face-on, the zone grid with his pitch lit, and a strike in a different cell goes by", "THE PLAN"),
          (V3, V4, "Recognition", "The pitch from his eyes: type, location, movement; two pitches from one release; too late", "RECOGNITION"),
          (V4, V5, "The count", "Two panes, the same pitch: ahead he waits; with two strikes the zone widens", "THE COUNT"),
          (V5, V6, "Sequencing", "Two fastballs up, then the pitch he wasn't expecting", "SEQUENCING"),
          (V6, V7, "A strike is not a good pitch to hit", "A strike on the edge; his zone lights; the swing and contact", "STRIKE VS. GOOD PITCH"),
          (V7, V8, "Not every take is a plan", "A misread; a swing that starts too late", "NOT EVERY TAKE IS A PLAN"),
          (V8, D, "The ending", "See a strike, swing? Crossed out; his cell lights; the line", "CHOOSE THE PITCH.")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS, "gauge": GAUGE}
    h = c.page(CSS, "Why MLB Hitters Take Pitches Down the Middle", script=True).replace('<script src="assets/gsap.min.js"></script>',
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

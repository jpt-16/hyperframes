"""'Why catchers control the entire game' (1080x1920), cut to the voiceover.

    python3 tools/physics.py                                       # the grounders (a hard one at him, a slow roller) -> assets/play.json
    $HYPERFRAMES_PYTHON tools/vo.py && python3 tools/assemble.py   # voiceover + per-word timing
    python3 build.py                                               # index.html + assets/mix.wav + CUES.md
    node render_par.js . <chunk dir> 30 <duration> 90 <port>

One plate appearance seen from behind the plate, a runner on first and one out: the gaze overhead (everyone watches the hitter; the catcher watches everyone),
the sign and a shake-off, a borderline pitch framed and not framed, a curveball in the dirt blocked and missed, a steal and the threat of it, the talk with the infield.
Nothing is presented as guaranteed: framing can influence a call, the throw is only part of the running game.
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


PL = json.load(open(os.path.join(HERE, "tools", "plan.json")))      # the steal and the block, read back from the rig
GOT, TTAG, SREL, TCB = PL["GOT"], PL["tTag"], 0.75, PL["tcBlock"]
FL = {k: P["pitches"][k]["flight"] for k in ("cfb", "cslide", "cdirt", "csteal", "cedge")}
BNC = P["pitches"]["cdirt"]["bounce_t"] - FL["cdirt"]               # the dirt ball's bounce, in play time (t = 0 at the mitt)
TB = [[0, 0, 1080, 960], [0, 960, 1080, 960]]
RUN1 = lambda lead=12: [dict(who=1, stay="b1", lead=lead)]
# cameras (home at the origin, center field toward -z, first base toward +x; the catcher crouches at z = 3 facing -z)
HISVIEW = dict(c0=[0.2, 4.4, 5.4], c1=[0.2, 4.2, 4.6], l=[8, 3.0, -55], f0=58, noump=1)                                  # what he sees: the mound, the runner, the infield
TOPGZ = dict(c0=[0, 560, -170], l=[0, 0, -170], up=[0, 0, -1], f0=44)                                                       # straight down on the whole field
SIGNCU = dict(c0=[0.5, 0.9, -0.9], c1=[0.35, 0.95, -0.2], l=[0.25, 1.05, 2.5], f0=20, close=1)                           # the sign between his thighs
MOUNDV = dict(c0=[-3.2, 4.6, 5.0], c1=[-3.0, 4.6, 5.0], l=[-0.3, 4.4, -59.0], f0=14, noump=1)                            # down the line to the mound
ZONEV = dict(c0=[3.0, 4.6, 5.4], c1=[3.3, 4.6, 5.0], l=[0.3, 2.4, -1.4], f0=24, noump=1)                                  # the zone and the called location, from behind and to his right                                  # the zone from behind him
FRONTC = dict(c0=[-1.2, 2.4, -8.0], c1=[-0.9, 2.5, -6.0], look="ball", lo=[0.3, 0, 1.6], f0=30, close=1)                    # low in front: the pitch comes at the lens
FRAMEC = dict(c0=[-0.9, 2.6, -3.6], c1=[-0.5, 2.6, -2.8], l=[0.6, 2.4, 2.2], f0=24, close=1)                              # low in front: the mitt after the catch
UMPC = dict(c0=[-2.6, 4.8, -5.0], c1=[-2.0, 4.8, -4.4], l=[0.4, 4.3, 5.8], f0=20)                                          # the umpire, from the front: the call                                          # the umpire's call
LOWBLK = dict(c0=[-6.2, 1.1, -6.6], c1=[-4.5, 1.2, -4.0], l=[0.5, 1.0, 1.7], f0=36, close=1)                              # low in front, the dirt ball and the block
FIRSTCU = dict(c0=[67, 2.4, -58], c1=[65, 2.8, -60], l=[55, 3.2, -73], f0=34)                                           # the runner in his lead
RUNFAR = dict(c0=[70, 10, -40], c1=[66, 9, -44], l=[44, 2.5, -78], f0=40)                                                 # the runner's break, a little higher
STEALHI = dict(c0=[-6.5, 5.6, 9.4], c1=[-5.0, 5.2, 7.4], l=[0.3, 3.3, 0.8], f0=32, noump=1)                                # up, transfer, throw
SECCU = dict(c0=[-8.0, 3.4, -116.0], c1=[-6.6, 3.2, -117.5], l=[0.3, 1.9, -126.3], f0=34)                                 # at second: the throw, the tag
FIRSTLOOK = dict(c0=[-1.8, 4.7, 6.0], c1=[-1.2, 4.6, 5.6], l=[52, 3.0, -66], f0=22, noump=1)                             # his view of the runner on first
BIGLEAD = dict(c0=[34, 5, -94], c1=[34, 5, -94], l=[56, 2.5, -72], f0=26, noump=1)                                         # from the infield side: how far off the bag he leads
TALKB = dict(c0=[3.4, 5.4, 9.2], c1=[1.6, 5.2, 7.8], l=[-6, 3.2, -88], f0=38, noump=1)                                  # behind him, the infield in front
TOPINF = dict(c0=[15, 200, -96], l=[15, 0, -96], up=[1, 0, 0], f0=42)                                                    # overhead on the infield
V1, V2, V3, V4, V5, V6, V7 = S["h2"], S["c1"], S["c2"], S["c3"], S["c4"], S["c5"], S["e1"]

# ----------------------------------------------------------------- 1 the hook: his view, then everyone's eyes from above
shot(0.0, 1.5, "world", [0.0, 1.5], [-1.95, -0.05], c=dict(kind="recv", id="cfb", base="set"), rn=RUN1(), streak=1, **HISVIEW)
GZ = [(26, -116), (-27, -114), (-58, -76), (58, -72), (0, -60.5), (-118, -262), (0, -312), (118, -262)]
G1 = [dict(a=[x, z], b=[0, -4], v=[1.7 + 0.12 * i, V1 + 3.3], c=0x56d1ff, dur=0.55) for i, (x, z) in enumerate(GZ)]
G2 = [dict(a=[0, 6], b=[x * 0.97, z * 0.97 + 14], v=[V1 + 0.2 + 0.14 * i, V7 + 9], c=0xffd84d, dur=0.7) for i, (x, z) in enumerate(GZ)]
shot(1.5, V1, "world", [1.5, V1], [-3.0, -3.0], play="rt", gaze=1, arr=G1, **TOPGZ)
shot(V1, V2, "world", [V1, V2], [-3.0, -3.0], play="rt", gaze=1, arr=G1 + G2[:8], **TOPGZ)

# ----------------------------------------------------------------- 2 pitch calling: the sign, what he knows, a shake-off, a new sign, the nod
SEQ = [[-7.4, 1], [-6.75, 2], [-4.7, 2], [-4.05, 3]]
SG = dict(kind="sign", id="cfb", seq=SEQ, nod=-2.4, shake=[-5.95, -5.15])
shot(V2, V2 + 1.2, "world", [V2, V2 + 1.2], [-7.5, -6.5], c=SG, rn=RUN1(), **SIGNCU)
shot(V2 + 1.2, V2 + 2.7, "world", [V2 + 1.2, V2 + 2.7], [-6.5, -6.0], c=SG, rn=RUN1(), zone=1, mk=[1.05, 1.55], **ZONEV)
shot(V2 + 2.7, V2 + 4.0, "world", [V2 + 2.7, V2 + 4.0], [-6.0, -4.9], c=SG, rn=RUN1(), **MOUNDV)
shot(V2 + 4.0, V2 + 5.3, "world", [V2 + 4.0, V2 + 5.3], [-4.9, -3.7], c=SG, rn=RUN1(), **SIGNCU)
shot(V2 + 5.3, V2 + 6.5, "world", [V2 + 5.3, V2 + 6.5], [-3.7, -3.2], c=SG, rn=RUN1(), zone=1, mk=[0.86, 2.3], **ZONEV)
shot(V2 + 6.5, V3, "world", [V2 + 6.5, V3], [-3.2, -1.6], c=SG, rn=RUN1(), **MOUNDV)

# ----------------------------------------------------------------- 3 framing: a pitch on the edge, received two ways, the call
EDGE = dict(kind="recv", id="cedge", base="mid")
FRM = dict(EDGE, fr=[-0.16, 0.05, 0], frd=0.22)                       # a quiet glove that settles back toward the zone
YNK = dict(EDGE, fr=[0.2, -0.12, 0.08], frd=0.14)                     # a glove pulled out of the zone
FA = V3 + 4.0
shot(V3, V3 + 1.5, "track", [V3, V3 + 1.5], [-FL["cedge"] - 0.45, -0.04], c=EDGE, rn=RUN1(), streak=1, zone=1, **FRONTC)
shot(V3 + 1.5, FA, "world", [V3 + 1.5, FA], [0, 0], panes=[dict(rect=TB[0], c=FRM, vs=[V3 + 1.5, FA], ts=[-0.3, 0.55], zone=1), dict(rect=TB[1], c=YNK, vs=[V3 + 1.5, FA], ts=[-0.3, 0.55], zone=1)], rn=RUN1(), **FRAMEC)
shot(FA, V4, "world", [FA, V4], [0, 0], panes=[dict(rect=TB[0], c=FRM, vs=[FA, V4], ts=[0.4, 1.3], ucall=dict(kind="strike", t0=0.62)), dict(rect=TB[1], c=YNK, vs=[FA, V4], ts=[0.4, 1.3])], rn=RUN1(), **UMPC)

# ----------------------------------------------------------------- 4 blocking: a curveball in the dirt with the runner going; blocked, he holds; missed, he goes
DIRT = dict(kind="block", id="cdirt")
BRK = [dict(who=1, **{"from": "b1"}, to="b2", t0=round(-FL["cdirt"] - 0.05, 3), lead=12, slide=1)]
BRKR = [dict(who=1, **{"from": "b1"}, to="b2", t0=round(-FL["cdirt"] - 0.05, 3), lead=12, retreat=dict(t=TCB + 0.3, dur=1.1))]
shot(V4, V4 + 1.3, "world", [V4, V4 + 1.3], [-FL["cdirt"] - 0.7, -FL["cdirt"] + 0.1], c=DIRT, rn=BRK, **RUNFAR)
shot(V4 + 1.3, V4 + 2.7, "world", [V4 + 1.3, V4 + 1.9, V4 + 2.7], [BNC - 0.5, TCB - 0.05, TCB + 0.5], c=DIRT, rn=BRKR, **LOWBLK)
shot(V4 + 2.7, V5, "world", [V4 + 2.7, V5], [0, 0], panes=[dict(rect=TB[0], c=DIRT, vs=[V4 + 2.7, V5], ts=[TCB, TCB + 1.9], rn=BRKR), dict(rect=TB[1], c=dict(DIRT, miss=1), vs=[V4 + 2.7, V5], ts=[TCB, TCB + 1.9], rn=BRK)], **dict(RUNFAR, f0=44))

# ----------------------------------------------------------------- 5 the running game: the throw, the tag, and the threat
STL = dict(kind="steal", id="csteal")
shot(V5, V5 + 1.3, "world", [V5, V5 + 1.3], [GOT - 0.7, GOT + 0.55], c=STL, **FIRSTCU)
shot(V5 + 1.3, V5 + 2.9, "world", [V5 + 1.3, V5 + 2.9], [-0.5, 0.95], c=STL, streak=1, **STEALHI)
shot(V5 + 2.9, V5 + 4.2, "world", [V5 + 2.9, V5 + 4.2], [TTAG - 0.5, TTAG + 0.7], c=STL, **SECCU)
REST = dict(kind="rest", id="cfb")
shot(V5 + 4.2, V6, "world", [V5 + 4.2, V6], [0, 0], panes=[dict(rect=TB[0], c=REST, vs=[V5 + 4.2, V6], ts=[-4.0, -3.2], rn=RUN1(16)), dict(rect=TB[1], c=REST, vs=[V5 + 4.2, V6], ts=[-4.0, -3.2], rn=RUN1(5))], **BIGLEAD)

# ----------------------------------------------------------------- 6 leading the defense: the whole field in front of him
TK = dict(kind="talk", id="cfb", at=[0.55, 1.7, 2.3])
ARRI = [dict(a=[-27, -114], b=[0, -127], v=[V6 + 2.1, V7], c=0xffd84d, dur=0.5), dict(a=[26, -116], b=[58, -72], v=[V6 + 2.5, V7], c=0x56d1ff, dur=0.5), dict(a=[0, -60.5], b=[58, -72], v=[V6 + 3.0, V7], c=0xff6a3d, dur=0.5)]
shot(V6, V6 + 2.0, "world", [V6, V6 + 2.0], [0.0, 1.5], c=TK, rn=RUN1(), **TALKB)
shot(V6 + 2.0, V6 + 4.0, "world", [V6 + 2.0, V6 + 4.0], [-1.0, -1.0], play="rt", rn=RUN1(10), arr=ARRI, **TOPINF)
shot(V6 + 4.0, V7, "world", [V6 + 4.0, V7], [-3.0, -2.4], c=REST, rn=RUN1(), **dict(FIRSTLOOK, f0=30))

# ----------------------------------------------------------------- 7 the ending: his view, then the overhead again
shot(V7, V7 + 1.4, "world", [V7, V7 + 1.4], [-1.0, -0.05], c=dict(kind="recv", id="cfb", base="set"), rn=RUN1(), streak=1, **HISVIEW)
shot(V7 + 1.4, D, "world", [V7 + 1.4, D], [-3.0, -3.0], play="rt", gaze=1, arr=G1 + G2[:8], **TOPGZ)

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

def pinl(pid, t0, t1, text, key, cls="", pane=0):
    c.clip(pid, t0, t1, f'<div class="pinw" id="{pid}w"><div class="pin {cls}" id="{pid}x"><span>{text}</span></div></div>', cls="layer", style="z-index:12")
    pop(f"#{pid}x", t0, 10); PINS.append([f"{pid}w", key, pane])
def tag(tid, t0, t1, text, top=250):
    c.clip(tid, t0, t1, f'<div class="stag" id="{tid}x" style="top:{top}px">{esc(text)}</div>', cls="layer", style="z-index:22"); pop(f"#{tid}x", t0, 12)
# 1 the hook
title("t1", 0.0, V1, [("Everyone watches", ""), ("the hitter.", "yl")], 250, "big")
title("t1b", V1, V2, [("Except", ""), ("the catcher.", "yl")], 250, "big")
state("s0", 0.0, V4 + 2.7, ["b1"], 1); state("s0b", V4 + 2.7, V5, ["b1"], 1)
# 2 pitch calling
tag("g1", V2, V3, "PITCH CALLING")
chip("k2a", V2, V2 + 1.2, "THE SIGN", 1500, "sm yl")
chip("k2b", V2 + 1.2, V2 + 2.7, "THE HITTER", 1300, "sm cy"); chip("k2c", V2 + 1.65, V2 + 2.7, "THE PITCHER'S STUFF", 1390, "sm cy"); chip("k2d", V2 + 2.1, V2 + 2.7, "THE SITUATION", 1480, "sm cy")
chip("k2e", V2 + 2.7, V2 + 4.0, "SHAKE OFF", 1500, "sm rd"); chip("k2f", V2 + 4.0, V2 + 5.3, "A NEW SIGN", 1500, "sm yl")
chip("k2g", V2 + 5.3, V3, "A CONVERSATION, NOT AN ORDER", 1500, "sm gr")
# 3 framing
tag("g2", V3, V4, "PITCH FRAMING")
chip("k3a", V3 + 0.1, V3 + 1.5, "RIGHT ON THE EDGE", 1500, "sm yl")
c.clip("pl3a", V3 + 1.55, FA, '<div class="plb" style="top:858px;left:50%">QUIET GLOVE, BACK TOWARD THE ZONE</div>', cls="layer", style="z-index:13")
c.clip("pl3b", V3 + 1.55, FA, '<div class="plb or" style="top:1818px;left:50%">GLOVE PULLED OUT</div>', cls="layer", style="z-index:13")
c.clip("hd3", V3 + 1.5, V4, '<div class="hdiv" style="top:958px"></div>', cls="layer", style="z-index:11")
chip("k3b", FA + 0.2, V4, "STRIKE", 880, "sm gr", 40); chip("k3c", FA + 0.2, V4, "BALL", 1840, "sm rd", 40)
note("n3", FA + 0.1, V4, "Illustration. Framing can influence a call. It never guarantees one.", 1620)
# 4 blocking
tag("g3", V4, V5, "BLOCKING")
chip("k4a", V4 + 0.1, V4 + 1.3, "RUNNER GOING", 1500, "sm yl"); chip("k4b", V4 + 1.3, V4 + 2.7, "KEEP IT IN FRONT", 1500, "sm gr")
c.clip("pl4a", V4 + 2.75, V5, '<div class="plb" style="top:858px;left:50%">BLOCKED: HE STAYS AT FIRST</div>', cls="layer", style="z-index:13")
c.clip("pl4b", V4 + 2.75, V5, '<div class="plb or" style="top:1818px;left:50%">MISSED: HE GOES TO SECOND</div>', cls="layer", style="z-index:13")
c.clip("hd4", V4 + 2.7, V5, '<div class="hdiv" style="top:958px"></div>', cls="layer", style="z-index:11")
# 5 the running game
tag("g4", V5, V6, "THE RUNNING GAME")
chip("k5a", V5 + 0.1, V5 + 2.9, "RUNNER GOES", 1500, "sm yl"); chip("k5b", V5 + 2.9, V5 + 4.2, "THROWN OUT", 1500, "sm rd")
c.clip("pl5a", V5 + 4.25, V6, '<div class="plb" style="top:858px;left:50%">WEAK THREAT: A BIG LEAD</div>', cls="layer", style="z-index:13")
c.clip("pl5b", V5 + 4.25, V6, '<div class="plb or" style="top:1818px;left:50%">STRONG ARM: A SHORTER ONE</div>', cls="layer", style="z-index:13")
c.clip("hd5", V5 + 4.2, V6, '<div class="hdiv" style="top:958px"></div>', cls="layer", style="z-index:11")
# 6 leading the defense
tag("g5", V6, V7, "LEADING THE DEFENSE")
chip("k6a", V6 + 0.1, V6 + 2.0, "WHERE ARE THE RUNNERS?", 1500, "sm cy"); chip("k6b", V6 + 2.0, V6 + 4.0, "WHO COVERS?", 1500, "sm yl")
chip("k6c", V6 + 4.0, V7, "HOW MANY OUTS?", 1500, "sm gr")
# 7 the ending
VBRAND = round(D - 1.55, 3)
title("t7", V7 + 1.4, D, [("The only player", ""), ("facing the field.", "yl")], 250, "mid")

# ----------------------------------------------------------------- captions: the voiceover, word by word, a few words at a time
KEY = {"catcher", "sign", "hitter", "shake", "conversation", "edge", "umpire", "guarantees", "dirt", "block", "runner", "throw", "threat", "arm", "field", "runners", "outs", "watches", "except", "faces"}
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
for tt in [V1, V2, V3, V4, V5, V6, V7 + 1.4]: cue("impact", tt, -7)
def pv(sh, t, pi=0):
    p0 = sh["panes"][pi] if "panes" in sh else sh
    v = vat(p0.get("vs", sh["vs"]), p0.get("ts", sh["ts"]), t)
    return v if v is not None and sh["a"] <= v < sh["b"] else None
CRACKS = []
for sh in SHOTS:
    c0 = (sh["panes"][0] if "panes" in sh else sh).get("c")
    if not c0: continue
    k = c0.get("kind")
    if k == "recv":
        v = pv(sh, 0.0)
        if v is not None: cue("glove", v, -2)
    if k == "block":
        for tt in (BNC, TCB):
            v = pv(sh, tt)
            if v is not None: cue("tap", v, -3)
    if k == "steal":
        for tt, nme in ((0.0, "glove"), (SREL, "whoosh"), (TTAG, "glove")):
            v = pv(sh, tt)
            if v is not None: cue(nme, v, -3)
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

SCENES = [(0.0, V2, "The hook", "His view of a pitch and a runner leading off; from above, every fielder's eyes on the hitter, then the catcher's eyes on all of them", "EVERYONE WATCHES THE HITTER. EXCEPT THE CATCHER."),
          (V2, V3, "Pitch calling", "The sign, what he knows, the pitcher shakes him off, a new sign, the nod: a conversation", "PITCH CALLING"),
          (V3, V4, "Pitch framing", "A pitch on the edge of the plate received with a quiet glove and with a glove pulled out; the umpire's call", "PITCH FRAMING"),
          (V4, V5, "Blocking", "A curveball in the dirt with the runner going: blocked, he holds; missed, he goes to second", "BLOCKING"),
          (V5, V6, "The running game", "A steal and the throw to second; the threat of the throw shortens the runner's lead", "THE RUNNING GAME"),
          (V6, V7, "Leading the defense", "He stands and directs the infield; overhead, who covers where", "LEADING THE DEFENSE"),
          (V7, D, "The ending", "His view again, then the overhead: the only player facing the field; the mark", "THE ONLY PLAYER FACING THE FIELD.")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS}
    h = c.page(CSS, "Why Catchers Control the Entire Game", script=True).replace('<script src="assets/gsap.min.js"></script>',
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

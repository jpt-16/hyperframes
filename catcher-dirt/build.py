"""'How a catcher blocks a ball in the dirt' (1080x1920, <= 28 s), silent build: captions, overlays and sound effects only; the voiceover is still to come.

    python3 tools/physics.py          # the pitches -> assets/play.json  (cdirt is the one that bounces)
    python3 build.py                  # index.html + assets/mix.wav (effects only) + CUES.md
    node render_par.js . <chunk dir> 30 28 90 <port>

A runner on third, one out, a pitch in the dirt. The catcher does not reach for it: he drops to his knees, tucks his chin, puts the glove between his legs,
squares his body and keeps the ball in front of him. Slow-motion shots are labelled; the "reach" line is an illustration of the common idea, not data.
"""
import json, os, sys, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "jtb-shorts", "lib"))
from comp import Comp, o, esc
from mix import read, master, ANCHOR
from audio import SR

P = json.load(open(os.path.join(HERE, "assets", "play.json")))
TM = json.load(open(os.path.join(HERE, "assets", "vo", "timing.json")))
D = round(TM["duration"] + 0.04, 2)                                    # the video ends right after the last word
Y, CYAN, WHITE, HOT, MUTED, GREEN, RED, AMBER = "#FFD84D", "#56D1FF", "#F4F6F8", "#FF6A3D", "#AEB8C6", "#3DD68C", "#FF4D4D", "#FFB547"
BLUE = "#4DA3FF"

SHOTS = []
def shot(a, b, cam, vs, ts, **kw):
    SHOTS.append(dict(a=round(a, 4), b=round(b, 4), cam=cam, vs=[round(x, 4) for x in vs], ts=[round(x, 4) for x in ts], **kw))

# ---------------------------------------------------------------- cameras (home at the origin, the pitcher toward -z, first base +x, third base -x; he crouches at z = 3 facing -z)
BASE = dict(kind="block", id="cdirt")
RN = [dict(stay="b3", lead=12)]                                       # the runner, off third
CAMS_ = dict(
    HOOK=dict(c0=[16, 7.5, 16], c1=[15.5, 7.3, 15.5], l=[-34, 0.8, -44], f0=34, noump=1),                                # behind him, first-base side: catcher, batter, the runner off third, the ball
    WIDE=dict(c0=[16, 7.5, 16], c1=[15.5, 7.3, 15.5], l=[-30, 0.8, -40], f0=34, noump=1),
    BOUNCE=dict(c0=[16, 7.5, 16], c1=[14, 6.2, 13.5], l=[0, 0.3, -3.5], f0=24, f1=20, noump=1),
    GLOVE=dict(c0=[-5, 3, -8], c1=[-4.4, 3, -7.2], l=[0.2, 1.0, 1.0], f0=24, noump=1),                          # low in front: his glove
    GLOVE2=dict(c0=[12, 3.2, 7], c1=[11, 3.0, 6.4], l=[0, 1.0, 0.5], f0=24, noump=1),
    SIDE=dict(c0=[10, 2.4, 3], c1=[9.5, 2.2, 2.6], l=[0, 1.0, 1.8], f0=24, noump=1),                               # low from his first-base side: the drop
    FRONT=dict(c0=[-6, 2.5, -12], c1=[-5.5, 2.4, -10.5], l=[0, 0.5, 0], f0=22, noump=1),
    FRONTR=dict(c0=[4.5, 2.6, -6], c1=[3.6, 2.4, -5.0], l=[0.4, 0.9, 1.8], f0=20, noump=1),                          # from in front: chin down, glove between the legs, the ball dying
    RUN=dict(c0=[-46, 2.4, -44], c1=[-47.5, 2.5, -45.6], l=[-55.2, 3.2, -55.2], f0=24, f1=15, noump=1),                       # the runner off third, from behind
    RUNF=dict(c0=[-30, 3, -30], c1=[-34, 3, -34], l=[-55.2, 3.2, -55.2], f0=20, f1=13, noump=1),                              # the runner, facing us
    WIDE2=dict(c0=[16, 7.5, 16], c1=[15.5, 7.3, 15.5], l=[-34, 0.8, -44], f0=34, noump=1),
)
CM = lambda k, **kw: dict(CAMS_[k], **kw)
PL = P["pitches"]["cdirt"]; FL = PL["flight"]
# play time 0 = the ball at the catcher; ct = the catcher's own time (so the freeze can show him still in his crouch)
REACH = dict(pts=[[-0.39, 1.74, 0.83], [-0.1, 1.3, 0.2], [0.25, 0.7, -0.5], [0.4, 0.3, -1.0]], c="#E5484D")
RECV = dict(kind="recv", id="cdirt", base="low")
RC = dict(BASE, ct=-0.6)
shot(0.0, 1.2, "world", [0.0, 1.2], [-0.07, -0.07], c=RC, rn=RN, bglow=1, bgs=0.08, **CM("HOOK", f0=34, f1=27))                 # freeze, with a slow push
shot(1.2, 2.2, "world", [1.2, 2.2], [-0.9, -0.8], c=RC, rn=RN, **CM("RUN"))                                                     # "Runner on third." the runner
shot(2.2, 2.95, "world", [2.2, 2.95], [-0.8, -0.65], c=RC, rn=RN, **CM("RUNF"))                                                 # "One out." a fast cut to the front, pushing in
shot(2.95, 4.2, "world", [2.95, 4.2], [-0.45, 0.0], c=BASE, rn=RN, bglow=1, **CM("BOUNCE", f0=30, f1=19))                      # "The pitch bounces in the dirt." slow motion
shot(4.2, 5.7, "world", [4.2, 5.7], [-0.4, 0.05], c=RECV, rn=RN, trails=[dict(REACH, v=[4.4, 6.7])], **CM("GLOVE", f0=28, f1=17))   # "Most fans think he should catch it." the reach
shot(5.7, 6.7, "world", [5.7, 6.7], [-0.4, 0.05], c=RECV, rn=RN, trails=[dict(REACH, v=[4.4, 6.7], fin=0.01)], **CM("GLOVE2", f0=28, f1=18))
shot(6.7, 7.4, "world", [6.7, 7.4], [-0.7, -0.3], c=BASE, rn=RN, **CM("FRONT", f0=30, f1=14))                                    # "...he does instead." a hard push in
shot(7.4, 8.45, "world", [7.4, 8.45], [-0.5, -0.06], c=BASE, rn=RN, **CM("SIDE", f0=28, f1=22))                                 # "He doesn't reach." the drop starts
shot(8.45, 9.5, "world", [8.45, 9.5], [-0.15, 0.3], c=BASE, rn=RN, **CM("FRONTR", f0=24, f1=16))                                 # "He drops,"
shot(9.5, 10.5, "world", [9.5, 10.5], [0.3, 0.7], c=BASE, rn=RN, **CM("SIDE", c0=[8, 3.6, 8], c1=[7, 3.0, 6], l=[0, 0.9, 2], f0=26, f1=18))   # "closes his body,"
shot(10.5, 11.6, "world", [10.5, 11.6], [0.7, 1.4], c=BASE, rn=RN, **CM("FRONT", f0=24, f1=14))                                 # "smothers it right in front of him."
shot(11.6, 12.9, "world", [11.6, 12.9], [-0.3, 0.5], c=BASE, rn=RN, **CM("FRONTR", f0=22, f1=15))                                # the replay
shot(12.9, 14.3, "world", [12.9, 14.3], [1.2, 1.6], c=BASE, rn=RN, **CM("HOOK", f0=30, f1=22))                                  # he stays down; the runner holds
shot(14.3, D, "world", [14.3, D], [1.6, 1.8], c=BASE, rn=RN, **CM("WIDE2", f0=30, f1=34))                                       # end card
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

# the hook is on screen from frame 0 (no entrance animation); two section tags (THE SETUP, THE BLOCK)
title("t1", 0.0, 1.2, [("One ball in the dirt.", ""), ("One run.", "yl")], 300, "hook", anim=False)
spd("s0", 0.0, 1.2, "FREEZE")
tag("g1t", 1.2, 4.2, "THE SETUP")
chip("k2", 1.3, 4.2, "RUNNER ON 3RD &middot; 1 OUT", 1540, "sm bl")
chip("k3", 4.2, 7.4, "MOST PEOPLE GET THIS WRONG", 1540, "sm or")
tag("g2t", 7.4, 10.5, "THE BLOCK")
chip("k4", 7.4, 11.6, "BLOCK IT", 1540, "sm gr")
spd("s1", 2.95, 11.6, "SLOW MOTION")
VBRAND = round(D - 1.4, 2)
title("t5", 11.6, D, [("Don't catch it.", ""), ("Stop it.", "yl")], 300, "hook")
spd("s2", 11.6, 12.9, "SLOW MOTION")

# ---------------------------------------------------------------- captions (silent build: timed to a natural read of the script; retime to the voiceover when it arrives)
KEY = {"third", "dirt", "catch", "instead", "reach", "drops", "smothers", "front", "stop", "never", "past", "block", "job"}
CAPT = [(0.0, 1.2, "Runner on third.")]                              # frame 0: the small hook caption (the voice starts at 2.0)
for ln in TM["lines"]:
    wd, parts = ln["words"], []
    toks = ln["text"].split()
    assert len(toks) == len(wd), ln["id"]
    for n_, w_ in enumerate(wd): w_["w"] = toks[n_]
    sent, cur = [], []
    for n, w in enumerate(wd):
        cur.append(n)
        if w["w"].endswith((".", "!", "?", ",")) or n == len(wd) - 1: sent.append(cur); cur = []
    for sn in sent:                                                  # each sentence in balanced chunks of 2-4 words
        k_ = -(-len(sn) // 4); size = len(sn) / k_
        parts += [sn[round(i * size):round((i + 1) * size)] for i in range(k_)]
    for pi, ch in enumerate(parts):
        a_ = wd[ch[0]]["t0"] - 0.05
        b_ = wd[parts[pi + 1][0]]["t0"] - 0.05 if pi + 1 < len(parts) else min(ln["t1"] + 0.3, D, (TM["lines"][TM["lines"].index(ln) + 1]["t0"] - 0.04) if ln is not TM["lines"][-1] else D)
        CAPT.append((round(a_, 3), round(b_, 3), " ".join(wd[n]["w"].rstrip(",.") for n in ch)))
assert TM["duration"] <= D + 1e-6, TM["duration"]
for k, (a, b, txt) in enumerate(CAPT):
    cid = f"cap{k}"; ws = txt.replace("'", "’").split(); sp = []
    for n, w in enumerate(ws):
        key = w.lower().strip(",.’s").rstrip("’") in KEY or w.lower().strip(",.") in KEY
        sp.append(f'<span class="cw{" acc" if key else ""}" id="{cid}w{n}">{esc(w)}</span>')
    c.clip(cid, a, b, f'<div class="cap{" sm" if k == 0 else ""}" id="{cid}c"><span class="cl">{" ".join(sp)}</span></div>', cls="layer", style="z-index:20")
    if k > 0:
        for n in range(len(ws)): c.ft(f"#{cid}w{n}", o(opacity=0, y=34, filter="blur(10px)"), o(opacity=1, y=0, filter="blur(0px)", duration=0.15, ease="power3.out"), a + 0.04 * n)

c.clip("brand", VBRAND, D, """<div class="brand" id="brx"><div class="bmark"><svg viewBox="0 0 100 100" width="150" height="150"><circle cx="50" cy="50" r="44" fill="#f4f2ec" stroke="#05080d" stroke-width="3"/>
  <path d="M26 16 C40 34 40 66 26 84" fill="none" stroke="#ff6a3d" stroke-width="4" stroke-dasharray="6 5"/><path d="M74 16 C60 34 60 66 74 84" fill="none" stroke="#ff6a3d" stroke-width="4" stroke-dasharray="6 5"/></svg></div>
  <div class="bname"><span>Baseball</span><em>Decoded</em></div></div>""", cls="layer", style="z-index:24")
c.ft("#brx", o(opacity=0, y=40), o(opacity=1, y=0, duration=0.35, ease="power3.out"), VBRAND)
c.ft(".bmark", o(scale=0.4, rotation=-120), o(scale=1, rotation=0, duration=0.5, ease="back.out(1.6)"), VBRAND)

# ---------------------------------------------------------------- sound: light impact on the bounce and on the block; a quiet crowd; no music
def cue(n, t, db=0.0):
    if t is not None and 0 <= t < D: c.cue(n, t, db)
def vat(vs, ts, t):
    for i in range(1, len(vs)):
        if ts[i] != ts[i - 1] and min(ts[i - 1], ts[i]) <= t <= max(ts[i - 1], ts[i]): return vs[i - 1] + (t - ts[i - 1]) / (ts[i] - ts[i - 1]) * (vs[i] - vs[i - 1])
    return None
BNC = PL["bounce_t"] - FL                                              # play time of the bounce
for sh in SHOTS:
    for tt, nm, db in [(BNC, "tap", -4), (0.0, "glove", -2)]:
        v = vat(sh["vs"], sh["ts"], tt)
        if v is not None and sh["a"] <= v < sh["b"]: cue(nm, v, db)
for t_ in CUTS: cue("whoosh", t_, -22)
cue("impact", VBRAND, -10)
LEVEL = {"impact": -3.0, "whoosh": -6.0, "glove": -1.0, "tap": -3.0}

def mixdown():
    n = int(round(D * SR)); fx = np.zeros((n, 2))
    for name, t, gdb in c.cues:
        x = read(os.path.join(HERE, "assets", "sfx", f"{name}.wav")); a = ANCHOR.get(name)
        st = t - len(x) / SR if a == "end" else (t - np.argmax(np.abs(x).sum(1)) / SR if a == "peak" else t)
        i = int(round(st * SR)); j = min(n, i + len(x))
        if i < 0: x = x[-i:]; i = 0
        if j > i: fx[i:j] += x[: j - i] * 10 ** ((LEVEL.get(name, -8.0) + gdb) / 20)
    crowd = read(os.path.join(HERE, "assets", "sfx", "crowd.wav")); crowd = np.concatenate([crowd] * (n // len(crowd) + 1))[:n]
    fx += crowd * 10 ** (-30 / 20)
    vo = read(os.path.join(HERE, "assets", "vo", "vo.wav"))[:n]; vo = np.pad(vo, ((0, n - len(vo)), (0, 0)))
    fx = fx * 10 ** (-7 / 20) + vo                                          # voiceover on top, effects and crowd quietly under it; no music
    pre = os.path.join(HERE, ".pre.wav"); w = wave.open(pre, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(fx * 0.5, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    m = master(pre, os.path.join(HERE, "assets", "mix.wav")); os.remove(pre); return m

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
.ttl.hook {{ font-size:112px; line-height:.92; left:20px; right:20px; }}
.chip.bl {{ color:{BLUE}; border:3px solid {BLUE}; }}
.spd.on {{ opacity:1; }}
.stag {{ border-left-width:6px; font-size:46px; padding:8px 22px; }}
.chip.sm {{ font-size:50px; }}
"""])

HEAD = '<script type="importmap">{"imports":{"three":"./assets/vendor/three.module.min.js"}}</script>'
SCENES = [(0.0, 1.2, "Hook", "Freeze: catcher set, runner off third, the ball a few feet from the plate", "ONE BALL IN THE DIRT. / ONE RUN."),
          (1.2, 4.2, "Setup", "The runner, a fast cut, then the pitch bounces in slow motion", "THE SETUP / RUNNER ON 3RD - 1 OUT"),
          (4.2, 7.4, "Escalation", "Close on the glove: the reach most people expect (red line), then a hard push in", "MOST PEOPLE GET THIS WRONG"),
          (7.4, 11.6, "Punchline", "Drop, knees, chin down, glove between the legs, body square; the ball dies in front", "THE BLOCK / BLOCK IT"),
          (11.6, D, "CTA", "Slow-motion replay, the runner holds, end card", "DON'T CATCH IT. / STOP IT.")]
if __name__ == "__main__":
    cc = {"duration": D, "shots": {"list": SHOTS}, "pins": PINS, "gauge": []}
    h = c.page(CSS, "How a catcher blocks a ball in the dirt", script=True).replace('<script src="assets/gsap.min.js"></script>',
        '<script src="assets/vendor/gsap.min.js"></script>\n    ' + HEAD + f'\n    <script>window.__CC = {json.dumps(cc)}; window.__PLAY = {json.dumps(P)};</script>')
    h = h.replace("</body>", '  <script type="module" src="./assets/field.js"></script>\n  </body>')
    open(os.path.join(HERE, "index.html"), "w").write(h)
    lines = ["# Captions and scenes", "", f"The video is {D:.1f} s. Captions follow the voiceover word times (assets/vo/timing.json).", "", "| From | To | Caption |", "|---|---|---|"]
    lines += [f"| {a:.1f} | {b:.1f} | {t} |" for a, b, t in CAPT]
    lines += ["", "| From | To | Scene | Shots | On screen |", "|---|---|---|---|---|"] + [f"| {a:.1f} | {b:.1f} | {n} | {d} | {t} |" for a, b, n, d, t in SCENES]
    open(os.path.join(HERE, "CUES.md"), "w").write("\n".join(lines) + "\n")
    if "--nomix" not in sys.argv:
        m = mixdown(); print(f"index.html: {D}s, {len(SHOTS)} shots; {len(c.cues)} sounds; {m['lufs']} LUFS / {m['true_peak']} dBTP")
    else: print(f"index.html: {D}s, {len(SHOTS)} shots")

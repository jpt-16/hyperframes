"""Generate index.html (HyperFrames composition) from words.json. Run from the project root: python3 tools/build.py"""
import json, re
d = json.load(open("words.json")); D = 42.0
LN = {l["id"]: l for l in d["lines"]}
def w(lid, word, nth=0):
    hits = [x for x in LN[lid]["words"] if re.sub(r"[^a-z']", "", x["w"].lower()) == word.lower()]
    return hits[nth]["t0"]
KEY = {"underrated", "runner", "middle", "half", "hands", "double", "play", "hard", "throw", "bunt", "cover", "first", "relay", "cutoff", "bugs", "easy", "notices", "credit", "outs", "fight", "think"}
# ---------------------------------------------------------------- captions: 1-4 words, key word in red
CHUNKS = []
for l in d["lines"]:
    ws = l["words"]; cur = []
    for k, x in enumerate(ws):
        cur.append(x)
        if x["w"].endswith((".", "?", ",")) or len(cur) >= 3 or k == len(ws) - 1:
            CHUNKS.append((l["id"], cur)); cur = []
cap_html, cap_js = [], []
n = 0
for k, (lid, ch) in enumerate(CHUNKS):
    if lid == "c1" or (lid == "h1" and ch[0]["t0"] < 2.9): continue            # the big title is the caption there
    a = ch[0]["t0"] - 0.05
    nxt = CHUNKS[k + 1] if k + 1 < len(CHUNKS) else None
    b = (nxt[1][0]["t0"] - 0.05) if nxt and nxt[0] == lid else min(ch[-1]["t1"] + 0.3, 41.9)
    b = max(b, a + 0.35)
    spans = "".join(f'<span class="cw{" k" if re.sub(r"[^a-z]", "", x["w"].lower()) in KEY else ""}" id="c{n}w{i}">{x["w"].rstrip(".,?").upper()}</span>' for i, x in enumerate(ch))
    cap_html.append(f'<div id="c{n}" class="clip cap" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="5"><div class="cl">{spans}</div></div>')
    cap_js.append(f'cap("c{n}",{a:.3f},{len(ch)},{json.dumps([round(x["t0"] - 0.03, 3) for x in ch])});')
    n += 1

# ---------------------------------------------------------------- key times shared by the animation and the sound cues
TT = {
    "h": [w("h1", "second"), w("h1", "base"), w("h1", "is"), w("h1", "the"), w("h1", "most"), w("h1", "underrated"), w("h1", "position")],
    "s1": w("s1", "runner"), "s_hit": w("s1", "ground"), "s_half": w("s1", "half"), "s_hands": w("s2", "hands"), "s_think": w("s2", "time"),
    "b1": w("b1", "one"), "b1_turn": w("b1", "turn"), "b1_run": w("b1", "runner's"), "b1_hard": w("b1", "hard"), "b1_throw": w("b1", "throw"),
    "b2": w("b2", "two"), "b2_bunt": w("b2", "bunt"), "b2_cover": w("b2", "cover"), "b2_guess": w("b2", "guess"),
    "b3": w("b3", "three"), "b3_relay": w("b3", "relay"), "b3_gap": w("b3", "gap"), "b3_cut": w("b3", "cutoff"), "b3_read": w("b3", "read"), "b3_line": w("b3", "line"), "b3_throw": w("b3", "throw"),
    "t1": w("t1", "here's"), "t_easy": w("t1", "easy"), "t_second": w("t1", "second"), "t_nob": w("t2", "nobody"), "t_no": w("t2", "no"), "t_credit": w("t2", "credit"), "t_outs": w("t2", "outs"),
    "c1": w("c1", "what's"), "c_pos": w("c1", "position"), "c_played": w("c1", "played"),
}
json.dump(TT, open("tools/times.json", "w"), indent=1)

CSS = """
@font-face{font-family:"BC";font-weight:700;src:url("assets/fonts/BarlowCondensed-700.woff2") format("woff2");}
@font-face{font-family:"BC";font-weight:800;src:url("assets/fonts/BarlowCondensed-800.woff2") format("woff2");}
:root{--red:#D62828;--ink:#fff;--mute:#9aa3ad;}
*{margin:0;padding:0;box-sizing:border-box;}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000;}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"BC",sans-serif;font-weight:800;color:var(--ink);text-transform:uppercase;}
.layer{position:absolute;left:0;top:0;width:1080px;height:1920px;}
#cam{transform-origin:0 0;}
#field{position:absolute;left:0;top:300px;width:1080px;height:1188px;overflow:visible;}
.lbl{font-family:"BC",sans-serif;font-weight:800;font-size:25px;fill:#fff;text-anchor:middle;letter-spacing:.04em;}
.big{position:absolute;left:40px;width:1000px;text-align:center;line-height:.9;text-shadow:0 6px 30px rgba(0,0,0,.9);}
#title{top:170px;font-size:152px;}
#title .t{display:inline-block;margin:0 .12em;}
#title .r,.r{color:var(--red);}
.call{position:absolute;left:0;width:1080px;display:flex;justify-content:center;align-items:center;gap:26px;top:190px;}
.badge{width:116px;height:116px;border-radius:58px;background:var(--red);display:grid;place-items:center;font-size:92px;line-height:1;color:#fff;box-shadow:0 8px 30px rgba(0,0,0,.6);}
.ctext{font-size:112px;line-height:.9;text-shadow:0 6px 28px rgba(0,0,0,.9);}
.sub{position:absolute;left:0;width:1080px;text-align:center;top:350px;font-size:58px;color:#fff;text-shadow:0 4px 20px rgba(0,0,0,.9);}
.sub b{color:var(--red);font-weight:800;}
.pill{position:absolute;left:50%;transform:translateX(-50%);top:200px;padding:6px 26px;background:var(--red);border-radius:14px;font-size:76px;white-space:nowrap;}
.cap{position:absolute;left:0;top:1485px;width:1080px;height:150px;text-align:center;}
.cl{display:block;font-size:128px;line-height:1;text-shadow:0 6px 24px rgba(0,0,0,.95),0 2px 4px rgba(0,0,0,.9);}
.cw{display:inline-block;margin:0 .1em;}.cw.k{color:var(--red);}
.flash{background:#fff;opacity:0;}
.dim{background:#000;opacity:0;}
.outs{position:absolute;left:0;width:1080px;top:1230px;display:flex;justify-content:center;gap:40px;}
.out{width:96px;height:96px;border-radius:48px;border:8px solid #fff;background:transparent;}
.stamp{position:absolute;left:0;width:1080px;text-align:center;top:560px;font-size:210px;line-height:.85;color:var(--red);text-shadow:0 6px 30px rgba(0,0,0,.9);}
"""

SVG = """
<svg id="field" data-layout-allow-overlap viewBox="0 -100 1000 1100" xmlns="http://www.w3.org/2000/svg">
  <path d="M 70 330 Q 500 -420 930 330" fill="none" stroke="rgba(255,255,255,.16)" stroke-width="3"/>
  <line x1="500" y1="880" x2="0" y2="380" stroke="rgba(255,255,255,.18)" stroke-width="3"/><line x1="500" y1="880" x2="1000" y2="380" stroke="rgba(255,255,255,.18)" stroke-width="3"/>
  <polygon points="500,160 860,520 500,880 140,520" fill="rgba(255,255,255,.05)" stroke="rgba(255,255,255,.55)" stroke-width="4"/>
  <circle cx="500" cy="520" r="20" fill="none" stroke="rgba(255,255,255,.4)" stroke-width="3"/>
  <g fill="#fff"><rect x="843" y="503" width="34" height="34" transform="rotate(45 860 520)"/><rect x="483" y="143" width="34" height="34" transform="rotate(45 500 160)"/><rect x="123" y="503" width="34" height="34" transform="rotate(45 140 520)"/><polygon points="480,866 520,866 520,886 500,902 480,886"/></g>
  <circle id="ring2b" cx="640" cy="290" r="30" fill="none" stroke="#D62828" stroke-width="6" opacity="0"/>
  <path id="tr1" d="" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".0" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  <path id="tr2" d="" fill="none" stroke="#D62828" stroke-width="6" stroke-linecap="round" opacity="0" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  <path id="tr3" d="" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity="0" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  <path id="tr4" d="" fill="none" stroke="#D62828" stroke-width="6" stroke-linecap="round" opacity="0" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
  <path id="tr5" d="" fill="none" stroke="rgba(255,255,255,.6)" stroke-width="4" stroke-dasharray="14 12" opacity="0"/>
  <g id="players">
    <g id="d_c"><circle cx="500" cy="940" r="17" fill="#fff"/><text class="lbl" x="500" y="985">C</text></g>
    <g id="d_p"><circle id="p_c" cx="500" cy="520" r="17" fill="#fff"/><text class="lbl" x="500" y="568">P</text></g>
    <g id="d_1b"><circle id="p_1b" cx="835" cy="490" r="17" fill="#fff"/><text class="lbl" id="l_1b" x="835" y="458">1B</text></g>
    <g id="d_2b"><circle id="p_2b" cx="640" cy="290" r="21" fill="#D62828" stroke="#fff" stroke-width="4"/><text class="lbl" id="l_2b" x="640" y="248" style="fill:#fff;font-size:30px">2B</text></g>
    <g id="d_ss"><circle id="p_ss" cx="360" cy="290" r="17" fill="#fff"/><text class="lbl" id="l_ss" x="360" y="252">SS</text></g>
    <g id="d_3b"><circle id="p_3b" cx="165" cy="495" r="17" fill="#fff"/><text class="lbl" id="l_3b" x="165" y="462">3B</text></g>
    <g id="d_lf"><circle cx="180" cy="40" r="17" fill="#fff"/><text class="lbl" x="180" y="82">LF</text></g>
    <g id="d_cf"><circle cx="500" cy="-30" r="17" fill="#fff"/><text class="lbl" x="500" y="12">CF</text></g>
    <g id="d_rf"><circle id="p_rf" cx="820" cy="40" r="17" fill="#fff"/><text class="lbl" id="l_rf" x="820" y="82">RF</text></g>
  </g>
  <g id="runner"><circle id="p_r" cx="860" cy="520" r="17" fill="#D62828" stroke="#fff" stroke-width="4"/></g>
  <g id="bat"><circle id="p_b" cx="500" cy="880" r="17" fill="#D62828" stroke="#fff" stroke-width="4" opacity="0"/></g>
  <text class="lbl" id="l_run" x="860" y="568" style="fill:#D62828;font-size:30px" opacity="0">RUNNER</text>
  <text class="lbl" id="l_cut" x="700" y="205" style="fill:#fff;font-size:32px" opacity="0">CUTOFF</text>
  <circle id="ball" cx="500" cy="880" r="9" fill="#fff" stroke="#D62828" stroke-width="3" opacity="0"/>
  <g id="outpops"><text class="lbl out1" x="500" y="120" style="fill:#D62828;font-size:64px" opacity="0">OUT</text><text class="lbl out2" x="860" y="470" style="fill:#D62828;font-size:64px" opacity="0">OUT</text><text class="lbl out3" x="860" y="470" style="fill:#D62828;font-size:64px" opacity="0">OUT</text></g>
  <path id="align" d="M 820 40 L 700 235 L 500 880" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="10 10" opacity="0"/>
</svg>
"""

TITLE_WORDS = [("SECOND", ""), ("BASE", ""), ("IS", ""), ("THE", ""), ("MOST", ""), ("UNDERRATED", "r"), ("POSITION.", "")]
title_html = '<div id="title" class="big">' + "".join(f'<span class="t {c}" id="tw{i}">{t}</span>' + ("<br>" if i in (2, 4) else "") for i, (t, c) in enumerate(TITLE_WORDS)) + "</div>"
CTA_WORDS = ["WHAT'S", "THE", "HARDEST", "POSITION", "YOU'VE", "PLAYED?"]
cta_html = '<div id="cta" class="big" style="opacity:0;top:170px;font-size:140px">' + "".join(f'<span class="t{" r" if t in ("HARDEST",) else ""}" id="cw{i}" style="display:inline-block;margin:0 .1em">{t}</span>' + ("<br>" if i in (2, 4) else "") for i, t in enumerate(CTA_WORDS)) + "</div>"

def call(cid, num, text, sub):
    badge = f'<div class="badge" id="{cid}b">{num}</div>' if num else ""
    return f'<div id="{cid}" class="call" style="opacity:0">{badge}<div class="ctext" id="{cid}t">{text}</div></div>' + (f'<div id="{cid}s" class="sub" style="opacity:0">{sub}</div>' if sub else "")

HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="camwrap" class="clip layer" data-start="0" data-duration="{D}" data-track-index="0"><div id="cam" class="layer">{SVG}</div></div>
  <div id="dim" class="clip layer dim" data-start="0" data-duration="{D}" data-track-index="2"></div>
  <div id="titlew" class="clip layer" data-start="0" data-duration="{D}" data-track-index="3">{title_html}{cta_html}
    {call("k1", "1", "TURN TWO", "THE RUNNER IS <b>BEARING DOWN</b>")}{call("k2", "2", "COVER FIRST", "ON A <b>BUNT</b>")}{call("k3", "3", "THE RELAY", "READ THE <b>CUTOFF</b>")}
    {call("k4", "", "THEY MAKE IT LOOK EASY.", "")}
    {call("k5", "", "HALF A SECOND", "")}
    <div id="stamp1" class="stamp" style="opacity:0">NO<br>CREDIT.</div>
    <div id="outs" class="outs" style="opacity:0"><div class="out" id="o0"></div><div class="out" id="o1"></div><div class="out" id="o2"></div></div>
  </div>
  {"".join(cap_html)}
  <div id="flash" class="clip layer flash" data-start="0" data-duration="{D}" data-track-index="9"></div>
  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{D}" data-track-index="10" data-volume="1"></audio>
</div>
<script>
const T = {json.dumps(TT)};
const tl = gsap.timeline({{ paused: true }});
const CX = 0, S = 1.08;
const P = (x, y) => [x * S, 300 + (y + 100) * S];
const DUR = {D};
// ---- camera: focus an SVG point at screen (540, ty) at scale s
function cam(t, x, y, s, d = 0.5, ease = "power3.inOut", ty = 860) {{
  const [px, py] = P(x, y); tl.to("#cam", {{ x: 540 - px * s, y: ty - py * s, scale: s, duration: d, ease }}, t);
}}
function snap(t, x, y, s, ty = 860) {{ const [px, py] = P(x, y); tl.set("#cam", {{ x: 540 - px * s, y: ty - py * s, scale: s }}, t); }}
function flash(t, a = 0.2, d = 0.16) {{ tl.fromTo("#flash", {{ opacity: a }}, {{ opacity: 0, duration: d, ease: "power2.out", immediateRender: false }}, t); }}
function move(id, t, x, y, d, ease = "none") {{ tl.to(id, {{ attr: {{ cx: x, cy: y }}, duration: d, ease }}, t); }}
function moveT(id, t, x, y, d, ease = "none") {{ tl.to(id, {{ attr: {{ x, y }}, duration: d, ease }}, t); }}
function trail(id, t, path, d, hold = 1.2) {{
  tl.set(id, {{ attr: {{ d: path }}, opacity: 1, strokeDashoffset: 1 }}, t);
  tl.to(id, {{ strokeDashoffset: 0, duration: d, ease: "none" }}, t);
  tl.to(id, {{ opacity: 0, duration: 0.4 }}, t + d + hold);
}}
function ball(t, from, to, d, ease = "none", hold = 0.0) {{
  tl.set("#ball", {{ attr: {{ cx: from[0], cy: from[1] }}, opacity: 1 }}, t);
  tl.to("#ball", {{ attr: {{ cx: to[0], cy: to[1] }}, duration: d, ease }}, t);
  if (hold >= 0) tl.set("#ball", {{ opacity: hold > 0 ? 1 : 0 }}, t + d + (hold > 0 ? hold : 0.001));
}}
function pop(sel, t, from = {{ opacity: 0, y: 30, scale: 0.8 }}, d = 0.34) {{ tl.fromTo(sel, from, {{ opacity: 1, y: 0, scale: 1, duration: d, ease: "back.out(2.2)" }}, t); }}
function hide(sel, t, d = 0.2) {{ tl.to(sel, {{ opacity: 0, duration: d, ease: "power2.in" }}, t); }}
function cap(id, t, n, times) {{
  for (let i = 0; i < n; i++) tl.fromTo(`#${{id}}w${{i}}`, {{ opacity: 0, y: 46, scale: 0.55 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.6)" }}, times[i]);
}}
function outPop(cls, t, x, y) {{
  tl.set(cls, {{ attr: {{ x, y }} }}, t); tl.fromTo(cls, {{ opacity: 0, scale: 0.4, transformOrigin: "50% 50%" }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(3)" }}, t); tl.to(cls, {{ opacity: 0, duration: 0.3 }}, t + 1.0);
}}
const RING = (t, id = "#ring2b") => {{ tl.fromTo(id, {{ attr: {{ r: 30 }}, opacity: 0.95 }}, {{ attr: {{ r: 74 }}, opacity: 0, duration: 0.7, ease: "power2.out", immediateRender: false }}, t); }};
// ================================================================ 0-3 HOOK (frame 0 = the loop frame)
snap(0, 500, 420, 1);
tl.set("#cam", {{ x: 0, y: 0, scale: 1 }}, 0);
tl.set(["#runner", "#l_run"], {{ opacity: 0 }}, 0); tl.set("#runner", {{ opacity: 1 }}, 0.0);
T.h.forEach((tt, i) => tl.fromTo(`#tw${{i}}`, {{ scale: 1 }}, {{ scale: 1.14, duration: 0.1, yoyo: true, repeat: 1, ease: "power2.out", transformOrigin: "50% 60%" }}, tt));
cam(0.0, 640, 290, 1.28, 1.3, "power1.inOut");
tl.fromTo("#ring2b", {{ attr: {{ r: 30 }}, opacity: 0.95 }}, {{ attr: {{ r: 78 }}, opacity: 0, duration: 0.9, ease: "power2.out" }}, 0.0);
// "UNDERRATED" lands: ring + zoom snap
cam(T.h[5] - 0.05, 640, 290, 1.9, 0.35, "power4.out"); RING(T.h[5]); flash(T.h[5], 0.15);
cam(2.2, 500, 420, 1, 0.7, "power3.inOut");
tl.fromTo("#ring2b", {{ attr: {{ r: 30 }}, opacity: 0.95 }}, {{ attr: {{ r: 78 }}, opacity: 0, duration: 0.9, ease: "power2.out" }}, 2.55);
// ================================================================ 3-12 SETUP
flash(3.0, 0.22); tl.to("#title", {{ opacity: 0, y: -40, duration: 0.25, ease: "power2.in" }}, 2.95);
tl.set("#l_run", {{ opacity: 1 }}, T.s1); pop("#l_run", T.s1, {{ opacity: 0, y: 12 }});
cam(T.s1 - 0.05, 860, 520, 1.7, 0.45, "power4.out");
tl.fromTo("#p_r", {{ attr: {{ r: 17 }} }}, {{ attr: {{ r: 30 }}, duration: 0.2, yoyo: true, repeat: 1, ease: "power2.out" }}, T.s1 + 0.05);
// ground ball up the middle
cam(T.s_hit - 0.1, 500, 520, 1.0, 0.5, "power3.inOut");
tl.set("#p_b", {{ opacity: 1 }}, T.s_hit - 0.1);
ball(T.s_hit + 0.05, [500, 880], [560, 215], 1.0, "power1.out", 0);
trail("#tr1", T.s_hit + 0.05, "M 500 880 L 560 215", 1.0, 1.4);
move("#p_b", T.s_hit + 0.2, 560, 700, 0.8, "power1.in");
move("#p_2b", T.s_hit + 0.15, 560, 232, 0.8, "power2.out"); moveT("#l_2b", T.s_hit + 0.15, 560, 190, 0.8, "power2.out");
cam(T.s_half - 0.1, 560, 240, 2.1, 0.6, "power3.inOut");
// half a second: a ring closing on the 2B dot
tl.set("#k5", {{ opacity: 1 }}, T.s_half - 0.05); pop("#k5t", T.s_half - 0.05, {{ opacity: 0, scale: 0.6 }});
tl.fromTo("#ring2b", {{ attr: {{ r: 120, cx: 560, cy: 232 }}, opacity: 0.95 }}, {{ attr: {{ r: 22 }}, opacity: 0.95, duration: 0.7, ease: "power2.in" }}, T.s_half);
hide("#k5", T.s_half + 1.2);
cam(T.s_think - 0.15, 560, 232, 2.9, 0.5, "power3.inOut");
flash(T.s_think - 0.15, 0.2);
tl.fromTo("#p_2b", {{ attr: {{ r: 21 }} }}, {{ attr: {{ r: 27 }}, duration: 0.18, yoyo: true, repeat: 5, ease: "sine.inOut" }}, T.s_think);
cam(T.s_hands - 0.1, 560, 232, 3.6, 0.4, "power4.out"); flash(T.s_hands - 0.1, 0.15);
// reset for the beats
cam(9.95, 500, 420, 1.0, 0.55, "power3.inOut"); tl.to(["#p_2b"], {{ attr: {{ cx: 640, cy: 290 }}, duration: 0.5 }}, 10.0); moveT("#l_2b", 10.0, 640, 248, 0.5);
tl.set("#p_b", {{ opacity: 0 }}, 10.0); tl.to("#p_r", {{ attr: {{ cx: 860, cy: 520 }}, duration: 0.01 }}, 10.0);
hide("#l_run", 11.0);
// ================================================================ 12-30 ESCALATION
// ---- beat 1: the double play
flash(11.95, 0.25); pop("#k1", T.b1 - 0.05, {{ opacity: 0, scale: 0.6, y: 20 }}); tl.set("#k1", {{ opacity: 1 }}, T.b1 - 0.05);
tl.fromTo("#k1b", {{ scale: 0.3, rotation: -40 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.4)", transformOrigin: "50% 50%" }}, T.b1 - 0.05);
tl.fromTo("#k1t", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }}, T.b1_turn);
cam(T.b1, 500, 400, 1.15, 0.5, "power3.inOut");
tl.set("#p_b", {{ attr: {{ cx: 500, cy: 880 }}, opacity: 1 }}, 12.0);
ball(12.15, [500, 880], [385, 310], 0.85, "none", 0); trail("#tr1", 12.15, "M 500 880 L 385 310", 0.85, 1.2);
move("#p_r", 12.25, 520, 180, 2.7, "power1.inOut"); move("#p_b", 12.25, 860, 520, 4.0, "none");
tl.set("#l_run", {{ attr: {{ x: 860, y: 568 }}, opacity: 0 }}, 12.0);
move("#p_ss", 12.3, 385, 310, 0.7, "power2.out"); moveT("#l_ss", 12.3, 385, 272, 0.7, "power2.out");
flash(13.0, 0.18); cam(13.05, 440, 240, 1.7, 0.5, "power3.inOut");
ball(13.1, [385, 310], [500, 190], 0.7, "none", 1.5); trail("#tr3", 13.1, "M 385 310 L 500 190", 0.7, 1.0);
tl.set("#p_2b", {{ attr: {{ cx: 640, cy: 290 }} }}, 13.0); move("#p_2b", 13.0, 505, 205, 0.7, "power2.out"); moveT("#l_2b", 13.0, 505, 160, 0.7, "power2.out");
outPop(".out1", 13.8, 500, 105); RING(13.8, "#ring2b"); tl.set("#ring2b", {{ attr: {{ cx: 505, cy: 205 }} }}, 13.75);
cam(14.2, 520, 230, 2.3, 0.5, "power3.inOut"); flash(14.2, 0.15);
tl.fromTo("#p_2b", {{ attr: {{ r: 21 }} }}, {{ attr: {{ r: 26 }}, duration: 0.15, yoyo: true, repeat: 5 }}, 14.2);
tl.set("#ball", {{ attr: {{ cx: 505, cy: 205 }}, opacity: 1 }}, 13.85);
cam(14.9, 700, 360, 1.5, 0.45, "power3.inOut"); flash(14.9, 0.2);
ball(14.95, [505, 205], [850, 515], 0.65, "none", 0); trail("#tr4", 14.95, "M 505 205 L 850 515", 0.65, 1.0);
move("#p_2b", 14.9, 560, 222, 0.5, "power2.out"); moveT("#l_2b", 14.9, 560, 176, 0.5, "power2.out");
cam(15.55, 860, 520, 1.8, 0.4, "power4.out"); outPop(".out2", 15.6, 860, 470); flash(15.6, 0.2);
hide("#k1", 16.55);
// ---- beat 2: the bunt
flash(18.15, 0.25); cam(18.2, 560, 650, 1.1, 0.5, "power3.inOut");
tl.set("#k2", {{ opacity: 1 }}, T.b2 - 0.05); tl.fromTo("#k2b", {{ scale: 0.3, rotation: -40 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.4)", transformOrigin: "50% 50%" }}, T.b2 - 0.05);
tl.fromTo("#k2t", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }}, T.b2_bunt);
tl.set(["#p_b", "#p_r", "#p_2b"], {{ attr: {{ cx: 500, cy: 880 }} }}, 17.9); tl.set("#p_r", {{ attr: {{ cx: 860, cy: 520 }} }}, 17.9); tl.set("#p_2b", {{ attr: {{ cx: 640, cy: 290 }} }}, 17.9);
tl.set("#l_2b", {{ attr: {{ x: 640, y: 248 }} }}, 17.9); tl.set("#p_ss", {{ attr: {{ cx: 360, cy: 290 }} }}, 17.9); tl.set("#l_ss", {{ attr: {{ x: 360, y: 252 }} }}, 17.9);
tl.set("#p_b", {{ attr: {{ cx: 500, cy: 880 }}, opacity: 1 }}, 18.0);
ball(18.4, [500, 880], [700, 745], 0.7, "power2.out", 0.4); trail("#tr1", 18.4, "M 500 880 L 700 745", 0.7, 1.2);
move("#p_b", 18.45, 860, 520, 2.5, "none"); move("#p_r", 18.45, 510, 175, 2.3, "power1.inOut");
move("#p_1b", 18.5, 715, 725, 0.8, "power2.out"); moveT("#l_1b", 18.5, 715, 692, 0.8, "power2.out");
cam(T.b2_cover - 0.2, 760, 520, 1.45, 0.5, "power3.inOut"); flash(T.b2_cover - 0.2, 0.18);
move("#p_2b", T.b2_cover, 868, 540, 1.15, "power2.inOut"); moveT("#l_2b", T.b2_cover, 868, 500, 1.15, "power2.inOut");
tl.fromTo("#ring2b", {{ attr: {{ cx: 868, cy: 540, r: 22 }}, opacity: 0.95 }}, {{ attr: {{ r: 80 }}, opacity: 0, duration: 0.8 }}, 20.3);
ball(19.6, [715, 725], [862, 545], 0.65, "none", 0.6); trail("#tr4", 19.6, "M 715 725 L 862 545", 0.65, 1.0);
tl.fromTo("#k2s", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3 }}, T.b2_cover + 0.1);
tl.set("#l_1b", {{ attr: {{ x: 715, y: 692 }} }}, 18.5);
flash(T.b2_guess - 0.05, 0.22); outPop(".out3", 20.5, 860, 480);
cam(T.b2_guess, 868, 540, 2.4, 0.45, "power4.out");
tl.fromTo("#p_2b", {{ attr: {{ r: 21 }} }}, {{ attr: {{ r: 28 }}, duration: 0.2, yoyo: true, repeat: 3 }}, T.b2_guess);
hide("#k2", 22.0); hide("#k2s", 22.0);
// ---- beat 3: the relay
flash(24.4, 0.25);
tl.set(["#p_b", "#ball"], {{ opacity: 0 }}, 22.1);
tl.set("#p_2b", {{ attr: {{ cx: 640, cy: 290 }} }}, 22.5); tl.set("#l_2b", {{ attr: {{ x: 640, y: 248 }} }}, 22.5); tl.set("#p_r", {{ attr: {{ cx: 860, cy: 520 }} }}, 22.5);
tl.set("#p_1b", {{ attr: {{ cx: 835, cy: 490 }} }}, 22.5); tl.set("#l_1b", {{ attr: {{ x: 835, y: 458 }} }}, 22.5);
cam(24.5, 700, 250, 1.0, 0.5, "power3.inOut");
tl.set("#k3", {{ opacity: 1 }}, T.b3 - 0.05); tl.fromTo("#k3b", {{ scale: 0.3, rotation: -40 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.4)", transformOrigin: "50% 50%" }}, T.b3 - 0.05);
tl.fromTo("#k3t", {{ opacity: 0, x: 60 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power3.out" }}, T.b3_relay);
tl.set("#p_b", {{ attr: {{ cx: 500, cy: 880 }}, opacity: 1 }}, 24.45);
ball(24.6, [500, 880], [905, 5], 1.0, "power1.out", 0.9); trail("#tr1", 24.6, "M 500 880 L 905 5", 1.0, 1.5);
move("#p_b", 24.65, 860, 520, 3.0, "none"); move("#p_r", 24.65, 500, 175, 2.2, "power1.inOut");
move("#p_rf", 24.7, 905, 12, 1.2, "power2.out"); moveT("#l_rf", 24.7, 905, 54, 1.2, "power2.out");
cam(25.5, 850, 120, 1.2, 0.6, "power3.inOut"); flash(25.5, 0.18);
tl.set("#l_cut", {{ opacity: 1 }}, T.b3_cut); pop("#l_cut", T.b3_cut, {{ opacity: 0, y: 10 }});
move("#p_2b", T.b3_gap + 0.1, 715, 240, 1.4, "power2.inOut"); moveT("#l_2b", T.b3_gap + 0.1, 715, 198, 1.4, "power2.inOut"); moveT("#l_cut", T.b3_gap + 0.1, 715, 160, 1.4, "power2.inOut");
cam(T.b3_cut, 760, 230, 1.35, 0.6, "power3.inOut"); flash(T.b3_cut, 0.18);
tl.set("#align", {{ opacity: 0 }}, 0); tl.to("#align", {{ opacity: 1, duration: 0.25 }}, T.b3_read);
tl.to("#align", {{ attr: {{ d: "M 905 12 L 715 240 L 500 880" }}, duration: 0.8, ease: "power2.inOut" }}, T.b3_line - 0.1);
tl.to("#align", {{ attr: {{ stroke: "#D62828" }}, strokeWidth: 6, duration: 0.3 }}, T.b3_line + 0.35);
cam(T.b3_read, 715, 240, 1.6, 0.6, "power2.inOut");
ball(28.3, [905, 12], [718, 240], 0.7, "power1.in", 0.01);
tl.set("#ball", {{ attr: {{ cx: 718, cy: 240 }}, opacity: 1 }}, 29.0);
cam(28.45, 715, 240, 2.1, 1.0, "power1.inOut");
ball(T.b3_throw + 0.05, [718, 240], [150, 505], 0.45, "none", 0); trail("#tr4", T.b3_throw + 0.05, "M 718 240 L 150 505", 0.45, 0.3);
move("#p_r", 28.6, 150, 505, 0.9, "power1.in");
// the pull-down toward the twist: dim the whole field, hold on the cutoff
tl.to("#dim", {{ opacity: 0.55, duration: 1.4, ease: "power1.in" }}, 28.0);
tl.to("#dim", {{ opacity: 1, duration: 0.25, ease: "power2.in" }}, 29.45);
hide("#k3", 29.35, 0.1);
// ================================================================ 30-38 TWIST
// 29.45-30.0: a near-black silence; then the release
tl.set("#cam", {{ x: 0, y: 0, scale: 1 }}, 29.98);
tl.set("#dim", {{ opacity: 0 }}, 30.0); flash(30.0, 0.95, 0.5);
tl.set(["#p_b", "#ball", "#l_cut", "#align"], {{ opacity: 0 }}, 30.0);
tl.set("#p_r", {{ attr: {{ cx: 860, cy: 520 }} }}, 30.0);
tl.set("#p_2b", {{ attr: {{ cx: 640, cy: 290 }} }}, 30.0); tl.set("#l_2b", {{ attr: {{ x: 640, y: 248 }} }}, 30.0);
tl.set("#p_rf", {{ attr: {{ cx: 820, cy: 40 }} }}, 30.0); tl.set("#l_rf", {{ attr: {{ x: 820, y: 82 }} }}, 30.0);
tl.set("#p_ss", {{ attr: {{ cx: 360, cy: 290 }} }}, 30.0); tl.set("#l_ss", {{ attr: {{ x: 360, y: 252 }} }}, 30.0);
tl.set("#p_1b", {{ attr: {{ cx: 835, cy: 490 }} }}, 30.0); tl.set("#l_1b", {{ attr: {{ x: 835, y: 458 }} }}, 30.0);
cam(30.0, 500, 420, 1.0, 0.01);
tl.fromTo("#cam", {{ scale: 1.12 }}, {{ scale: 1.0, duration: 1.6, ease: "power2.out" }}, 30.0);
// a smooth, unhurried double play: nothing looks hard
ball(30.3, [385, 310], [500, 190], 0.8, "sine.inOut", 0); trail("#tr3", 30.3, "M 385 310 Q 440 230 500 190", 0.8, 0.8);
move("#p_2b", 30.5, 510, 200, 0.7, "sine.inOut");
ball(31.2, [510, 200], [850, 515], 0.9, "sine.inOut", 0); trail("#tr4", 31.2, "M 510 200 Q 700 300 850 515", 0.9, 0.8);
tl.set("#k4", {{ opacity: 1 }}, T.t_second - 0.2);
tl.fromTo("#k4t", {{ opacity: 0, scale: 0.7 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, T.t_second - 0.2);
tl.fromTo("#k4t", {{ color: "#fff" }}, {{ color: "#D62828", duration: 0.2 }}, T.t_easy);
cam(32.3, 640, 290, 1.5, 1.3, "power1.inOut");
flash(T.t_easy, 0.15);
hide("#k4", 33.9);
// so nobody notices: the field fades, the dot stays
tl.to("#dim", {{ opacity: 0.8, duration: 0.8 }}, T.t_nob - 0.1);
cam(T.t_nob - 0.1, 640, 290, 1.9, 0.8, "power2.inOut");
flash(T.t_no - 0.05, 0.25); tl.set("#stamp1", {{ opacity: 1 }}, T.t_no - 0.02);
tl.fromTo("#stamp1", {{ scale: 2.2, rotation: -14, opacity: 0 }}, {{ scale: 1, rotation: -5, opacity: 1, duration: 0.3, ease: "power4.in" }}, T.t_no - 0.02);
tl.to("#stamp1", {{ x: 6, duration: 0.05, yoyo: true, repeat: 3 }}, T.t_no + 0.28);
hide("#stamp1", 36.55, 0.15);
tl.set("#outs", {{ opacity: 1 }}, T.t_outs - 0.1);
["#o0", "#o1", "#o2"].forEach((o, i) => tl.to(o, {{ backgroundColor: "#D62828", borderColor: "#D62828", duration: 0.12 }}, T.t_outs + 0.1 + i * 0.28));
["#o0", "#o1", "#o2"].forEach((o, i) => tl.fromTo(o, {{ scale: 0.6 }}, {{ scale: 1, duration: 0.3, ease: "back.out(3)" }}, T.t_outs + 0.1 + i * 0.28));
hide("#outs", 38.0, 0.15);
// ================================================================ 38-42 CTA, then the opening frame again
flash(38.15, 0.9, 0.35);
tl.set("#dim", {{ opacity: 0 }}, 38.1);
tl.set("#title", {{ opacity: 0 }}, 38.1);
tl.set("#cam", {{ x: 0, y: 0, scale: 1 }}, 38.1);
tl.set("#cta", {{ opacity: 1 }}, 38.12);
const CTA = {json.dumps([w("c1", "what's"), w("c1", "the"), w("c1", "hardest"), w("c1", "position"), w("c1", "you've"), w("c1", "played")])};
CTA.forEach((tt, i) => tl.fromTo(`#cw${{i}}`, {{ opacity: 0, y: 40, scale: 0.6 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(2.4)" }}, tt - 0.04));
// every position takes a turn: a comment-bait pulse across the field
[["#p_c", 500, 520], ["#p_1b", 835, 490], ["#p_ss", 360, 290], ["#p_3b", 165, 495], ["#p_rf", 820, 40], ["#p_2b", 640, 290]].forEach((p, i) =>
  tl.fromTo(p[0], {{ attr: {{ r: 17 }} }}, {{ attr: {{ r: 34 }}, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out" }}, 38.5 + i * 0.26));
// 40.2: cut back to frame 0 so the Reel loops (title up, wide field, the 2B ring)
flash(40.15, 0.5, 0.3);
tl.set("#cta", {{ opacity: 0 }}, 40.15);
tl.set("#title", {{ opacity: 1, y: 0 }}, 40.15);
tl.set("#cam", {{ x: 0, y: 0, scale: 1 }}, 40.15);
tl.set("#p_2b", {{ attr: {{ r: 21 }} }}, 40.15);
tl.set(["#p_r"], {{ attr: {{ cx: 860, cy: 520 }} }}, 40.15);
{chr(10).join(cap_js)}
tl.set({{}}, {{}}, DUR);
window.__timelines["main"] = tl;
</script></body></html>
"""
open("index.html", "w").write(HTML)
print("index.html written;", n, "caption chunks")

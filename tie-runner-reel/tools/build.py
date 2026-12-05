"""Generate index.html + tools/cues.json from words.json. Run from the project root: python3 tools/build.py"""
import json, re
d = json.load(open("words.json")); D = 42.0
LN = {l["id"]: l for l in d["lines"]}
def W(lid, k): return LN[lid]["words"][k]["t0"]
def WE(lid, k): return LN[lid]["words"][k]["t1"]

# ---------------------------------------------------------------- word-by-word captions (active word red)
CHUNKS = []
for l in d["lines"]:
    ws, cur = l["words"], []
    for k, x in enumerate(ws):
        cur.append(x)
        chars = sum(len(re.sub(r"[^A-Za-z']", "", y["w"])) for y in cur)
        if x["w"].endswith((".", "?", "!", ",")) or len(cur) >= 3 or chars >= 13 or k == len(ws) - 1:
            CHUNKS.append((l["id"], cur)); cur = []
# merge chunks that would flash by (<0.45 s) into the next chunk of the same line when they fit
merged = []
for lid, ch in CHUNKS:
    if merged and merged[-1][0] == lid:
        p = merged[-1][1]; dur = p[-1]["t1"] - p[0]["t0"]
        if dur < 0.45 and len(p) + len(ch) <= 4 and sum(len(y["w"]) for y in p + ch) <= 18:
            merged[-1] = (lid, p + ch); continue
    merged.append((lid, ch))
CHUNKS = merged
cap_html, cap_js, n = [], [], 0
for k, (lid, ch) in enumerate(CHUNKS):
    if lid == "h1": continue                                   # the hook title is the caption
    a = ch[0]["t0"] - 0.06
    nxt = CHUNKS[k + 1] if k + 1 < len(CHUNKS) else None
    b = (nxt[1][0]["t0"] - 0.05) if nxt and nxt[0] == lid else ch[-1]["t1"] + 0.28
    b = min(max(b, a + 0.45), 40.68)
    spans = "".join(f'<span class="cw" id="c{n}w{i}">{re.sub(r"[“”]", "", x["w"]).upper()}</span>' for i, x in enumerate(ch))
    cap_html.append(f'<div id="c{n}" class="clip cap" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="5"><div class="cl">{spans}</div></div>')
    times = [[round(x["t0"] - 0.03, 3), round(x["t1"], 3)] for x in ch]
    cap_js.append(f'cap({n},{json.dumps(times)});')
    n += 1

T = {
    "tie": W("h1", 4), "goes": W("h1", 5), "to": W("h1", 6), "runner": W("h1", 8), "swears": W("h1", 2),
    "ground": W("b1", 4), "short": W("b1", 7), "runs": W("b1", 9), "speed": W("b1", 11),
    "throw": W("b2", 1), "foot": W("b2", 4), "exact": W("b2", 10), "same": W("b2", 11), "time": W("b2", 12),
    "ump": W("c1", 0), "out": W("c1", 2), "tie2": W("c2", 3), "show": W("c3", 2), "rule": W("c3", 5),
    "opens": W("c4", 2), "rulebook": W("c4", 4), "page": W("c4", 5), "nothing": W("c4", 8),
    "coach": W("c5", 1), "dugout": W("c5", 3), "mom": W("c5", 8), "phone": W("c5", 15),
    "reads": W("p1", 1), "rule_the": W("p1", 4), "r_out": W("p1", 7), "beats": W("p1", 11), "him": W("p1", 12), "base": W("p1", 15), "thats": W("p1", 16), "no": W("p1", 18), "notie": W("p1", 19),
    "so": W("p2", 3), "who": W("p2", 4), "team": W("p3", 2), "points": W("p3", 4), "coach2": W("p3", 6),
    "next": W("p4", 0), "whispers": W("p4", 6), "tie3": W("p4", 7), "runner3": W("p4", 11), "end": WE("p4", 11),
}
json.dump(T, open("tools/times.json", "w"), indent=1)

CSS = """
@font-face{font-family:"BC";font-weight:700;src:url("assets/fonts/BarlowCondensed-700.woff2") format("woff2");}
@font-face{font-family:"BC";font-weight:800;src:url("assets/fonts/BarlowCondensed-800.woff2") format("woff2");}
:root{--red:#D62828;}
*{margin:0;padding:0;box-sizing:border-box;}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000;}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"BC",sans-serif;font-weight:800;color:#fff;text-transform:uppercase;}
.layer{position:absolute;left:0;top:0;width:1080px;height:1920px;}
#cam{transform-origin:0 0;}
svg text{font-family:"BC",sans-serif;font-weight:800;}
.big{position:absolute;left:0;width:1080px;text-align:center;line-height:.88;text-shadow:0 6px 30px rgba(0,0,0,.9);}
.r{color:var(--red);}
.cap{position:absolute;left:0;top:1480px;width:1080px;height:140px;text-align:center;}
.cl{display:block;font-size:124px;line-height:1.05;text-shadow:0 6px 24px rgba(0,0,0,.95),0 2px 4px rgba(0,0,0,.9);white-space:nowrap;}
.cw{display:inline-block;margin:0 .1em;opacity:0;color:#fff;}
.flash{background:#fff;opacity:0;}
#hook{background:#000;}
#hook .big span{display:inline-block;}
#pc{top:196px;font-size:132px;opacity:0;}
#pc small{font-size:56px;display:block;color:#fff;letter-spacing:.08em;}
.stamp{opacity:0;font-size:300px;line-height:.85;color:var(--red);top:250px;}
#same{top:230px;font-size:190px;color:var(--red);opacity:0;}
#rule{position:absolute;top:250px;left:70px;width:940px;padding:34px 40px 40px;background:#fff;color:#000;border:10px solid #000;box-shadow:0 0 0 6px #fff;font-size:92px;line-height:.95;text-align:center;opacity:0;}
#rule span{display:inline-block;margin:0 .08em;}
#rule .tag{display:block;font-size:44px;color:var(--red);letter-spacing:.12em;margin-bottom:10px;}
#notie{top:560px;left:0;width:1080px;padding:50px 0 60px;background:var(--red);color:#fff;font-size:330px;line-height:.85;text-align:center;opacity:0;box-shadow:0 0 0 10px #000;}
.note{position:absolute;left:0;width:1080px;text-align:center;font-size:64px;letter-spacing:.06em;opacity:0;text-shadow:0 4px 18px #000;}
"""

# ---------------------------------------------------------------- static scenery (world = screen at camera scale 1)
fans = []
for r in range(4):
    for c in range(-6, 30):
        x = 20 + c * 68 + (34 if r % 2 else 0)
        if 1190 < x < 1340 and r >= 2: continue
        fans.append(f'<rect x="{x}" y="{412 + r * 72}" width="30" height="30" fill="{["#2b2b2b", "#3a3a3a", "#202020"][(r + c) % 3]}"/><rect x="{x - 6}" y="{446 + r * 72}" width="42" height="26" fill="#161616"/>')
DASH = ' stroke-dasharray="14 10"'
def bubble(i, x, y, w, h, lines, tail, fs=50, dash=False, fill="#fff", ink="#000"):
    tx = x + (w // 2 if tail >= 0 else w // 2)
    tl_ = f'<polygon points="{x + tail - 18},{y + h - 2} {x + tail + 18},{y + h - 2} {x + tail + (14 if tail > w / 2 else -14)},{y + h + 40}" fill="{fill}"/>'
    txt = "".join(f'<text x="{x + w / 2}" y="{y + 18 + fs * 0.95 + k * fs * 1.0}" text-anchor="middle" font-size="{fs}" fill="{ink}">{t}</text>' for k, t in enumerate(lines))
    return f'<g id="{i}" style="opacity:0"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="{fill}" stroke="#000" stroke-width="5"{DASH if dash else ""}/>{tl_}{txt}</g>'

STAGE = f"""
<svg id="stage" class="layer" style="overflow:visible" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-allow-overlap>
  <rect x="-600" y="330" width="2900" height="410" fill="#0c0c0c"/><rect x="-600" y="330" width="2900" height="6" fill="#fff" opacity=".4"/>
  {"".join(fans)}
  <rect x="-600" y="738" width="2900" height="14" fill="#fff"/>
  <rect x="-600" y="1130" width="2900" height="700" fill="#090909"/><rect x="-600" y="1126" width="2900" height="6" fill="#fff"/>
  <path d="M -600 1230 L 2300 1230" stroke="rgba(255,255,255,.08)" stroke-width="3"/><path d="M -600 1330 L 2300 1330" stroke="rgba(255,255,255,.06)" stroke-width="3"/>
  <rect x="20" y="860" width="340" height="270" fill="#111" stroke="#fff" stroke-width="5"/><rect x="8" y="822" width="364" height="40" fill="#fff"/>
  <rect x="34" y="1056" width="312" height="14" fill="#555"/>
  <polygon points="538,1128 582,1128 582,1146 560,1160 538,1146" fill="#fff"/>
  <rect id="base1" x="1216" y="1108" width="84" height="30" fill="#fff" stroke="#000" stroke-width="3"/>
  <text x="560" y="1216" font-size="40" fill="#fff" text-anchor="middle" opacity=".75">HOME</text>
  <text x="1258" y="1216" font-size="40" fill="#fff" text-anchor="middle" opacity=".75">FIRST</text>
  <text x="190" y="1000" font-size="1" fill="none">.</text>
  <g id="chars"></g>
  <line id="syncl" x1="1258" y1="1146" x2="1258" y2="982" stroke="#D62828" stroke-width="7" stroke-dasharray="12 9" style="opacity:0"/>
  <circle id="ball" cx="610" cy="1114" r="13" fill="#fff" stroke="#D62828" stroke-width="4" style="opacity:0"/>
  {bubble("bB1", 1020, 640, 420, 138, ["TIE GOES TO", "THE RUNNER!"], 280)}
  {bubble("bU2", 810, 700, 330, 138, ["SHOW ME", "THE RULE."], 300)}
  {bubble("bB2", 1010, 640, 400, 138, ["SO WHO TOLD", "ME THAT?"], 250)}
  {bubble("bW", 950, 680, 340, 140, ["TIE GOES TO", "THE RUNNER..."], 200, fs=46, dash=True, fill="#D62828", ink="#fff")}
</svg>
"""
OVL = """
<div id="sametxt" class="big" style="top:230px;font-size:190px;opacity:0"><span class="r">SAME</span> TIME</div>
<div id="outstamp" class="big stamp">OUT!</div>
<div id="pc" class="big"><small>RULEBOOK CHECK</small>PAGE <span id="pcn">1</span></div>
<div id="rule"><span class="tag">THE RULE</span><span>THE</span><span>RUNNER</span><span>IS</span><span id="rw_out">OUT</span><span>IF</span><span>THE</span><span id="rw_ball">BALL</span><span id="rw_beats">BEATS</span><span id="rw_him">HIM</span><span>TO THE</span><span id="rw_base">BASE.</span></div>
<div id="notie" class="big">NO<br>TIE.</div>
"""
BOOK = """
<svg id="bookv" class="layer" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-allow-overlap style="pointer-events:none">
  <g id="bk" style="opacity:0"><rect x="136" y="736" width="808" height="484" rx="14" fill="#D62828" stroke="#000" stroke-width="6"/>
    <rect x="166" y="756" width="374" height="444" fill="#f1f1f1"/><rect x="540" y="756" width="374" height="444" fill="#f1f1f1"/>
    <g id="pages"></g><rect x="534" y="756" width="12" height="444" fill="#bbb"/></g>
</svg>
"""
hook = """
<div id="hook" class="clip layer" data-start="0" data-duration="42" data-track-index="8">
  <div id="hookin" class="layer" style="transform-origin:540px 1100px">
    <div class="big" style="top:214px;font-size:218px;"><span id="hw0">TIE</span> <span id="hw1">GOES</span><br><span id="hw2">TO</span> <span id="hw3">THE</span><br><span id="hw4" class="r" style="font-size:268px">RUNNER</span></div>
    <svg class="layer" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg" data-layout-allow-overlap>
      <rect x="0" y="1400" width="1080" height="520" fill="#090909"/><rect x="0" y="1396" width="1080" height="6" fill="#fff"/><rect x="700" y="1378" width="150" height="40" fill="#fff"/>
      <g id="hookchars"></g>
    </svg>
  </div>
</div>"""
HTML = f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<script src="assets/vendor/gsap.min.js"></script>
<style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{D}" data-width="1080" data-height="1920">
  <div id="camwrap" class="clip layer" data-start="0" data-duration="{D}" data-track-index="0"><div id="cam" class="layer">{STAGE}</div></div>
  <div id="bookwrap" class="clip layer" data-start="0" data-duration="{D}" data-track-index="2">{BOOK}</div>
  <div id="ovl" class="clip layer" data-start="0" data-duration="{D}" data-track-index="3">{OVL}</div>
  {hook}
  {"".join(cap_html)}
  <div id="flash" class="clip layer flash" data-start="0" data-duration="{D}" data-track-index="9"></div>
  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{D}" data-track-index="10" data-volume="1"></audio>
</div>
<script>
const T = {json.dumps(T)};
const CAPS = [];
function cap(n, times) {{ CAPS.push([n, times]); }}
{chr(10).join(cap_js)}
{open("tools/scene.js").read()}
</script></body></html>
"""
open("index.html", "w").write(HTML)
print("index.html written;", n, "caption chunks")

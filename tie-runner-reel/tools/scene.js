const NS = "http://www.w3.org/2000/svg";
const DUR = 42;
function el(p, tag, a) { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; }
// ---- block characters: feet at (0,0) of the group, facing +x (dir -1 flips). Arm rotation -90 = pointing forward, 180 = up, +90 = back.
function mk(parent, id, o) {
  const g = el(parent, "g", { id }); const f = el(g, "g", { id: id + "_f" }); const st = o.stroke || "#fff", sw = 3;
  const limb = (sub, w, h, fill) => { const l = el(f, "g", { id: id + "_" + sub }); el(l, "rect", { x: -w / 2, y: 0, width: w, height: h, fill, stroke: st, "stroke-width": sw }); return l; };
  limb("al", 20, 90, o.arm || o.body); limb("ll", 24, 86, o.legs || o.body); limb("lr", 24, 86, o.legs || o.body);
  el(f, "rect", { x: -42, y: -206, width: 84, height: 124, fill: o.body, stroke: st, "stroke-width": sw });
  if (o.stripe) el(f, "rect", { x: -39, y: -152, width: 78, height: 20, fill: o.stripe });
  if (o.chest) el(f, "rect", { x: -28, y: -192, width: 56, height: 54, fill: "none", stroke: "#fff", "stroke-width": 4 });
  const h = el(f, "g", { id: id + "_h" });
  if (o.hair) el(h, "rect", { x: -42, y: -78, width: 40, height: 92, fill: "#000", stroke: st, "stroke-width": sw });
  el(h, "rect", { x: -36, y: -72, width: 72, height: 72, fill: o.head || "#e9e9e9", stroke: st, "stroke-width": sw });
  const eyes = el(h, "g", { id: id + "_eyes" }); el(eyes, "rect", { x: 3, y: -50, width: 9, height: 13, fill: "#000" }); el(eyes, "rect", { x: 21, y: -50, width: 9, height: 13, fill: "#000" });
  el(h, "path", { id: id + "_mouth", d: "M 5 -26 Q 18 -13 31 -26", fill: "none", stroke: "#000", "stroke-width": 5, "stroke-linecap": "round" });
  if (o.cap) { const cs = o.capStroke || "#fff"; el(h, "rect", { x: -39, y: -90, width: 78, height: 26, fill: o.cap, stroke: cs, "stroke-width": sw }); el(h, "rect", { x: 12, y: -68, width: 50, height: 11, fill: o.cap, stroke: cs, "stroke-width": sw }); }
  const ar = limb("ar", 20, 90, o.arm || o.body);
  if (o.mitt) el(ar, "rect", { x: -9, y: 80, width: 40, height: 40, fill: "#D62828", stroke: "#fff", "stroke-width": 3 });
  if (o.phone) { el(ar, "rect", { x: -10, y: 78, width: 30, height: 48, fill: "#222", stroke: "#fff", "stroke-width": 3 }); el(ar, "rect", { id: id + "_scr", x: -5, y: 84, width: 20, height: 36, fill: "#fff" }); }
  if (o.book) { el(ar, "rect", { x: -16, y: 70, width: 56, height: 70, fill: "#D62828", stroke: "#fff", "stroke-width": 3 }); el(ar, "rect", { id: id + "_pg", x: -10, y: 74, width: 40, height: 62, fill: "#f1f1f1" }); }
  gsap.set(f, { svgOrigin: "0 0", scaleX: (o.dir || 1) * (o.s || 1), scaleY: o.s || 1 });
  gsap.set([`#${id}_al`, `#${id}_ar`, `#${id}_ll`, `#${id}_lr`], { transformOrigin: "50% 0%" });
  gsap.set(`#${id}_al`, { x: -42, y: -196 }); gsap.set(`#${id}_ar`, { x: 42, y: -196 });
  gsap.set(`#${id}_ll`, { x: -14, y: -86 }); gsap.set(`#${id}_lr`, { x: 14, y: -86 });
  gsap.set(`#${id}_h`, { y: -206, transformOrigin: "50% 100%" });
  gsap.set(g, { x: o.x, y: o.y });
  return g;
}
const CH = document.getElementById("chars");
const BOY = { body: "#fff", stripe: "#D62828", cap: "#D62828", legs: "#fff" };
const MATE = { body: "#6e6e6e", legs: "#6e6e6e", head: "#d6d6d6" };
mk(CH, "NB", { ...MATE, x: 300, y: 1130, cap: "#000", body: "#8a8a8a", legs: "#8a8a8a" });
mk(CH, "M1", { ...MATE, x: 95, y: 1130, book: 1 }); mk(CH, "M2", { ...MATE, x: 185, y: 1130, book: 1 }); mk(CH, "M3", { ...MATE, x: 270, y: 1130, book: 1 });
mk(CH, "CO", { body: "#bdbdbd", legs: "#bdbdbd", cap: "#fff", capStroke: "#000", x: 398, y: 1130, book: 1 });
mk(CH, "SS", { ...MATE, x: 900, y: 1130, dir: -1 });
mk(CH, "UM", { body: "#0b0b0b", legs: "#0b0b0b", cap: "#0b0b0b", chest: 1, x: 1120, y: 1180 });
mk(CH, "B", { ...BOY, x: 560, y: 1130 });
mk(CH, "F1", { ...MATE, x: 1395, y: 1130, dir: -1, mitt: 1 });
mk(CH, "MOM", { body: "#fff", legs: "#fff", hair: 1, head: "#e9e9e9", x: 1250, y: 738, dir: -1, phone: 1 });
gsap.set("#NB", { opacity: 0 });
// hook: the same Your Boy, big, arms crossed
const HC = document.getElementById("hookchars");
mk(HC, "HB", { ...BOY, x: 540, y: 1560, s: 1.9 });
gsap.set(["#HB_al", "#HB_ar"], { opacity: 0 });
el(document.querySelector("#HB_f"), "rect", { x: -52, y: -176, width: 104, height: 26, fill: "#fff", stroke: "#fff", "stroke-width": 3 });
el(document.querySelector("#HB_f"), "rect", { x: -52, y: -176, width: 104, height: 26, fill: "none", stroke: "#000", "stroke-width": 3 });
gsap.set("#cam", { x: 0, y: 0, scale: 1, transformOrigin: "0 0" });
gsap.set(["#bB1", "#bU2", "#bB2", "#bW"], { transformOrigin: "50% 100%" });

const tl = gsap.timeline({ paused: true });
const CUES = [];
const cue = (n, t, g = 0) => CUES.push([n, +t.toFixed(3), g]);
const cam = (t, x, y, s, d = 0.4, ease = "power3.inOut", ty = 960) => tl.to("#cam", { x: 540 - x * s, y: ty - y * s, scale: s, duration: d, ease }, t);
const camF = (t, x, y, s, d, e, ty) => cam(t, x + 420, y, s, d, e, ty);
const flash = (t, a = 0.22, d = 0.16) => { tl.fromTo("#flash", { opacity: a }, { opacity: 0, duration: d, ease: "power2.out", immediateRender: false }, t); };
const pop = (sel, t, from = { opacity: 0, scale: 0.6, y: 24 }, d = 0.34) => tl.fromTo(sel, from, { opacity: 1, scale: 1, y: 0, duration: d, ease: "back.out(2.4)", immediateRender: false }, t);
const hide = (sel, t, d = 0.18) => tl.to(sel, { opacity: 0, duration: d, ease: "power2.in" }, t);
const cutw = (t, g = -9) => { flash(t, 0.35, 0.2); cue("whoosh", t, g); };
const swing = (sel, t, a, b, per, n, from, to) => tl.fromTo(sel, { rotation: from }, { rotation: to, duration: per, repeat: n, yoyo: true, ease: "sine.inOut", immediateRender: false }, t);

// ======================================================= 0-2.9 HOOK (frame 0 = the loop frame)
tl.to("#hookin", { scale: 1.09, duration: 2.8, ease: "power1.inOut" }, 0);
tl.to("#HB_lr", { rotation: 16, duration: 0.18, yoyo: true, repeat: 5, ease: "sine.inOut" }, 0.05);   // foot tap
tl.to("#HB_h", { rotation: 7, duration: 0.2, yoyo: true, repeat: 1, ease: "power2.out" }, T.swears);
tl.to("#HB_h", { rotation: -6, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }, T.tie - 0.1);
[["#hw0", T.tie], ["#hw1", T.goes], ["#hw2", T.to], ["#hw3", T.to + 0.075], ["#hw4", T.runner]].forEach(([s, t]) => tl.fromTo(s, { scale: 1 }, { scale: 1.16, duration: 0.11, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, t));
cue("impact", 0.0, -8); cue("tick", T.tie, -4); cue("tick", T.goes, -4); cue("tick", T.runner, -2);
// cut to the field
tl.set("#hook", { opacity: 0 }, 2.86); cutw(2.86, -7);

// ======================================================= 2.9-10.6 THE TEST: ground ball, the run, the throw, SAME TIME
camF(2.88, 200, 1000, 1.5, 0.3, "power4.out");
// Your Boy: crouch, then run. Run legs fast, then slow-mo for the last stretch.
tl.to("#B", { x: 980, duration: T.throw - 3.65 + 0.1, ease: "power1.in" }, 3.65);
tl.to("#B", { x: 1210, duration: 9.65 - (T.throw + 0.1), ease: "power2.out" }, T.throw + 0.1 + (3.65 - 3.65) + 3.65 - 3.65 + 0.0);
swing("#B_ll", 3.65, 0, 19, 0.15, 19, -45, 45); swing("#B_lr", 3.65, 0, 19, 0.15, 19, 45, -45);
swing("#B_al", 3.65, 0, 19, 0.15, 19, 50, -50); swing("#B_ar", 3.65, 0, 19, 0.15, 19, -50, 50);
swing("#B_ll", 6.7, 0, 5, 0.45, 5, -45, 45); swing("#B_lr", 6.7, 0, 5, 0.45, 5, 45, -45);
swing("#B_al", 6.7, 0, 5, 0.45, 5, 50, -50); swing("#B_ar", 6.7, 0, 5, 0.45, 5, -50, 50);
tl.to("#B_ll", { rotation: 38, duration: 0.2, ease: "power2.out" }, 9.42); tl.to("#B_lr", { rotation: -52, duration: 0.2, ease: "power2.out" }, 9.42);
tl.to("#B_ar", { rotation: -70, duration: 0.2 }, 9.42); tl.to("#B_al", { rotation: 55, duration: 0.2 }, 9.42);
// ground ball to short
tl.set("#ball", { opacity: 1, attr: { cx: 610, cy: 1114 } }, 3.62); cue("hit", 3.62, 0); cue("whoosh", 3.62, -10);
tl.to("#ball", { attr: { cx: 868 }, duration: 0.98, ease: "power1.out" }, 3.65);
tl.fromTo("#ball", { attr: { cy: 1114 } }, { attr: { cy: 1060 }, duration: 0.14, yoyo: true, repeat: 6, ease: "power1.out", immediateRender: false }, 3.65);
tl.to("#ball", { attr: { cy: 1054 }, duration: 0.1 }, 4.64);
tl.to("#SS_ar", { rotation: -40, duration: 0.3, ease: "power2.out" }, 4.2);
tl.to("#SS_f", { y: 14, duration: 0.2, yoyo: true, repeat: 1 }, 4.5); cue("glove", 4.64, -2);
camF(3.62, 340, 1000, 1.35, 0.55, "power2.out");            // follows the ball (starts as the first punch ends)
camF(4.55, 480, 1000, 1.6, 0.35, "power4.out");
camF(5.25, 560, 1000, 1.25, 0.9, "power2.inOut");
cue("whoosh", 5.25, -12);
// SS turns and throws
tl.to("#SS_f", { scaleX: 1, duration: 0.15 }, 6.35);
tl.to("#ball", { attr: { cx: 925, cy: 930 }, duration: 0.25, ease: "power2.out" }, 6.4);
tl.to("#SS_ar", { rotation: 140, duration: 0.25, ease: "power2.out" }, 6.4);
tl.to("#SS_ar", { rotation: -70, duration: 0.14, ease: "power3.in" }, 6.7);
tl.to("#ball", { attr: { cx: 1258 }, duration: 9.65 - 6.84, ease: "power2.out" }, 6.84);
tl.to("#ball", { attr: { cy: 800 }, duration: 1.3, ease: "power2.out" }, 6.84);
tl.to("#ball", { attr: { cy: 992 }, duration: 9.65 - 6.84 - 1.3, ease: "power1.in" }, 6.84 + 1.3);
cue("whoosh", 6.8, -4); cue("riser-s", 9.65, -4);
camF(6.65, 650, 1000, 1.45, 0.4, "power4.out");
camF(7.2, 790, 1040, 1.8, 2.4, "power1.inOut");
// first baseman stretches
tl.to("#F1_ar", { rotation: -55, duration: 0.8, ease: "power2.out" }, 7.6);
// the freeze: foot and ball arrive on the same frame
tl.to("#F1_ar", { rotation: -60, duration: 0.1, yoyo: true, repeat: 1 }, 9.65);
camF(9.64, 838, 1050, 2.7, 0.22, "power4.out");
tl.fromTo("#stage", { filter: "grayscale(0)" }, { filter: "grayscale(1)", duration: 0.12, immediateRender: false }, 9.65);
tl.to("#stage", { filter: "grayscale(0)", duration: 0.2 }, 10.55);
tl.fromTo("#syncl", { opacity: 0 }, { opacity: 1, duration: 0.1, immediateRender: false }, 9.68); hide("#syncl", 10.5);
tl.fromTo("#sametxt", { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.28, ease: "back.out(2.2)", immediateRender: false }, T.same);
hide("#sametxt", 10.52, 0.12);
flash(9.65, 0.55, 0.3); cue("impact", 9.65, 1); cue("glove", 9.65, 0);

tl.set("#ball", { opacity: 0 }, 10.58);
// ======================================================= 10.6-16.7 OUT! and the argument
cutw(10.6); camF(10.62, 690, 1000, 1.55, 0.3, "power3.out");
tl.to("#B_ll", { rotation: 0, duration: 0.2 }, 10.6); tl.to("#B_lr", { rotation: 0, duration: 0.2 }, 10.6);
tl.to("#UM_ar", { rotation: 175, duration: 0.3, ease: "power2.out" }, T.ump + 0.15);
tl.to("#UM_ar", { rotation: 150, duration: 0.1, yoyo: true, repeat: 3, ease: "power1.inOut" }, T.out);
tl.to("#UM_h", { rotation: -6, duration: 0.1, yoyo: true, repeat: 1 }, T.out);
camF(T.out - 0.1, 690, 990, 2.0, 0.22, "power4.out");
tl.fromTo("#outstamp", { opacity: 0, scale: 2.4, rotation: -14 }, { opacity: 1, scale: 1, rotation: -6, duration: 0.26, ease: "power4.in", immediateRender: false }, T.out);
tl.to("#outstamp", { x: 8, duration: 0.05, yoyo: true, repeat: 3 }, T.out + 0.28); hide("#outstamp", 12.15, 0.12);
flash(T.out, 0.4, 0.2); cue("impact", T.out, 1); cue("popup", T.out + 0.02, -8);
// Your Boy argues
camF(12.25, 790, 1000, 1.9, 0.3, "power3.out");
pop("#bB1", T.tie2 - 0.05, { opacity: 0, scale: 0.5 }); cue("popup", T.tie2 - 0.05, -6);
tl.to("#B_ar", { rotation: 170, duration: 0.14, yoyo: true, repeat: 7, ease: "sine.inOut" }, 12.4);
tl.to("#B_al", { rotation: -170, duration: 0.14, yoyo: true, repeat: 7, ease: "sine.inOut" }, 12.5);
tl.to("#B_h", { rotation: 8, duration: 0.12, yoyo: true, repeat: 9, ease: "sine.inOut" }, 12.4);
camF(T.tie2 + 0.1, 800, 970, 2.2, 0.3, "power3.out");
hide("#bB1", 14.62, 0.14);
// Ump: "Show me the rule."
cutw(14.7, -12); camF(14.72, 640, 980, 2.0, 0.3, "power3.out");
pop("#bU2", T.show - 0.08, { opacity: 0, scale: 0.5 }); cue("popup", T.show - 0.08, -6);
tl.to("#UM_ar", { rotation: -80, duration: 0.2 }, T.show); tl.to("#UM_ar", { rotation: -95, duration: 0.12, yoyo: true, repeat: 3 }, T.show + 0.3);
hide("#bU2", 16.5, 0.14);
camF(15.95, 740, 1000, 1.4, 0.45, "power2.inOut");

// ======================================================= 16.7-26.2 THE RULEBOOK
cutw(16.68, -8); camF(16.7, 560, 1000, 1.0, 0.5, "power2.inOut");
tl.fromTo("#bk", { opacity: 0, scale: 0.3, y: 160, transformOrigin: "540px 980px" }, { opacity: 1, scale: 1, y: 0, duration: 0.38, ease: "back.out(2)", immediateRender: false }, T.opens + 0.1); cue("popup", T.opens + 0.1, -6);
// pages
const PG = document.getElementById("pages"); const NP = 27;
for (let i = NP - 1; i >= 0; i--) {
  const g = el(PG, "g", { id: "pg" + i });
  el(g, "rect", { x: 540, y: 756, width: 374, height: 444, fill: "#f6f6f6", stroke: "#c7c7c7", "stroke-width": 2 });
  for (let k = 0; k < 7; k++) el(g, "rect", { x: 575, y: 800 + k * 52, width: 180 + ((i * 37 + k * 53) % 110), height: 14, fill: "#bdbdbd" });
  gsap.set(g, { svgOrigin: "540 0", scaleX: 1 });
}
const FA = [], FB = [];
for (let i = 0; i < 12; i++) FA.push(17.78 + i * 0.165);
for (let i = 0; i < 15; i++) FB.push(20.55 + i * 0.34);
FA.concat(FB).forEach((t, i) => { tl.fromTo("#pg" + i, { scaleX: 1 }, { scaleX: -1, duration: 0.22, ease: "power1.inOut", immediateRender: false }, t); cue("page", t, i < 12 ? -4 : -10); });
// page counter
const pcn = document.getElementById("pcn"); const ctr = { n: 1 };
tl.fromTo("#pc", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.25, ease: "back.out(2)", immediateRender: false }, 17.7);
tl.to(ctr, { n: 212, duration: T.nothing - 17.7, ease: "power2.out", onUpdate: () => { pcn.textContent = Math.round(ctr.n); } }, 17.7);
tl.to("#bk", { x: 6, duration: 0.05, yoyo: true, repeat: 5 }, T.nothing); cue("womp", T.nothing + 0.1, -10);
tl.fromTo("#pcn", { color: "#fff" }, { color: "#D62828", duration: 0.1, immediateRender: false }, T.nothing);
// the dugout joins in
cutw(20.4, -9);
tl.to("#bk", { scale: 0.42, x: 300, y: -420, duration: 0.5, ease: "power3.inOut", transformOrigin: "540px 980px" }, 20.45);
cam(20.42, 340, 1000, 1.25, 0.5, "power2.inOut");
tl.to("#CO_ar", { rotation: -80, duration: 0.2 }, T.coach); tl.to("#CO_al", { rotation: 80, duration: 0.2 }, T.coach);
["M1", "M2", "M3", "CO"].forEach((id, i) => {
  const t0 = id === "CO" ? T.coach : T.dugout + i * 0.12;
  tl.to(`#${id}_ar`, { rotation: -78, duration: 0.2, ease: "power2.out" }, t0);
  tl.fromTo(`#${id}_pg`, { scaleX: 1 }, { scaleX: -1, duration: 0.18, repeat: 13, yoyo: true, ease: "sine.inOut", immediateRender: false }, t0 + 0.2 + i * 0.05);
  tl.to(`#${id}_h`, { rotation: 9 - i * 4, duration: 0.3 + i * 0.04, repeat: 9, yoyo: true, ease: "sine.inOut" }, t0 + 0.1);
});
cam(T.dugout - 0.05, 300, 1000, 1.45, 0.4, "power3.out"); cue("popup", T.dugout, -9);
const ctr2 = { n: 212 };
tl.to(ctr2, { n: 389, duration: 25.4 - 20.4, ease: "none", onUpdate: () => { pcn.textContent = Math.round(ctr2.n); } }, 20.4);
tl.to("#pc", { scale: 0.7, y: -10, duration: 0.3 }, 20.45);
// Mom, checking her phone
cutw(T.mom - 0.05, -9); cam(T.mom - 0.05, 1270, 600, 1.7, 0.5, "power3.inOut");
tl.to("#MOM_ar", { rotation: -75, duration: 0.25, ease: "power2.out" }, T.mom);
tl.to("#MOM_h", { rotation: 14, duration: 0.3, ease: "power2.out" }, T.mom + 0.1);
tl.fromTo("#MOM_scr", { opacity: 0.4 }, { opacity: 1, duration: 0.18, repeat: 9, yoyo: true, immediateRender: false }, T.mom + 0.2);
tl.to("#MOM_ar", { y: -190, duration: 0.14, yoyo: true, repeat: 5 }, T.phone - 0.4);
cue("tick", T.phone - 0.1, -3); cue("ding", T.phone, -8);
hide("#pc", 25.45, 0.2);

// ======================================================= 26.2-31.8 THE RULE (Ump reads it) then NO TIE
cutw(25.7, -9); camF(25.72, 640, 1000, 1.0, 0.4, "power2.inOut");
tl.to("#bk", { opacity: 0, duration: 0.2 }, 25.7);
camF(T.reads - 0.1, 700, 1000, 1.7, 0.3, "power4.out");
tl.to("#UM_ar", { rotation: -88, duration: 0.2 }, T.reads);
tl.fromTo("#rule", { opacity: 0, y: -80, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "back.out(2)", immediateRender: false }, T.rule_the - 0.1);
cue("popup", T.rule_the - 0.1, -4); camF(T.rule_the, 700, 1000, 2.0, 0.3, "power3.out");
[["#rw_out", T.r_out], ["#rw_beats", T.beats], ["#rw_him", T.him], ["#rw_base", T.base]].forEach(([s, t]) => { tl.to(s, { color: "#D62828", scale: 1.12, duration: 0.14, ease: "power2.out" }, t); cue("tick", t, -2); });
camF(28.95, 700, 990, 2.5, 2.0, "power1.inOut");
cue("riser-s", T.no - 0.05, -3);
tl.to("#rule", { opacity: 0, duration: 0.1 }, T.no - 0.06);
// NO TIE.
tl.fromTo("#notie", { opacity: 0, scale: 2.2, rotation: -5 }, { opacity: 1, scale: 1, rotation: -3, duration: 0.24, ease: "power4.in", immediateRender: false }, T.no);
flash(T.no + 0.18, 0.6, 0.3); cue("impact", T.no + 0.2, 3);
tl.to("#notie", { x: 8, duration: 0.05, yoyo: true, repeat: 3 }, T.no + 0.46);
camF(T.no + 0.15, 790, 1000, 2.3, 0.2, "power4.out");
// Your Boy's face drops
tl.to("#B_mouth", { scaleY: -1, duration: 0.1 }, T.no + 0.5);
tl.to("#B_eyes", { y: 9, duration: 0.25 }, T.no + 0.5);
tl.to("#B_h", { rotation: 16, y: -196, duration: 0.35, ease: "power2.out" }, T.no + 0.5);
tl.to("#B_ar", { rotation: 4, duration: 0.3 }, T.no + 0.5); tl.to("#B_al", { rotation: -4, duration: 0.3 }, T.no + 0.5);
tl.to("#B", { y: 1142, duration: 0.3, ease: "power2.out" }, T.no + 0.5);
cue("womp", T.no + 0.55, -2);
hide("#notie", 32.2, 0.14);

// ======================================================= 32.2-36.8 so who told me that? / the team points at coach
camF(32.2, 790, 1000, 2.0, 0.3, "power3.out");
pop("#bB2", T.who - 0.1, { opacity: 0, scale: 0.5 }); cue("popup", T.who - 0.1, -6);
tl.to("#B_ar", { rotation: 150, duration: 0.2 }, T.who + 0.2); tl.to("#B_ar", { rotation: 4, duration: 0.2 }, T.who + 0.9);
hide("#bB2", 34.3, 0.14);
cutw(34.5, -8); cam(34.52, 760, 1000, 0.72, 0.5, "power2.inOut");
tl.to("#B_f", { scaleX: -1, duration: 0.12 }, T.team); tl.to("#SS_f", { scaleX: -1, duration: 0.12 }, T.team);
tl.to("#B_mouth", { scaleY: -1, duration: 0.01 }, T.team);
["M1", "M2", "M3"].forEach((id, i) => tl.to(`#${id}_ar`, { rotation: -90, duration: 0.25, ease: "back.out(2)" }, T.team + 0.2 + i * 0.28));
["B", "SS", "F1"].forEach((id, i) => tl.to(`#${id}_ar`, { rotation: -90, duration: 0.25, ease: "back.out(2)" }, T.team + 0.45 + i * 0.3));
["M1", "M2", "M3", "B", "SS", "F1"].forEach((id, i) => cue("popup", T.team + 0.25 + i * 0.28, -12));
tl.to("#UM", { x: 1430, duration: 1.4, ease: "power1.inOut" }, 34.7);
tl.to("#UM_ll", { rotation: 40, duration: 0.2, repeat: 6, yoyo: true }, 34.7); tl.to("#UM_lr", { rotation: -40, duration: 0.2, repeat: 6, yoyo: true }, 34.7);
tl.to("#CO_ar", { rotation: 170, duration: 0.2 }, T.points); tl.to("#CO_al", { rotation: -170, duration: 0.2 }, T.points);
tl.to("#CO_h", { rotation: 10, duration: 0.1, yoyo: true, repeat: 7 }, T.points);
cam(T.coach2 - 0.15, 400, 1000, 1.6, 0.35, "power3.out"); cue("impact", T.coach2, -6);

// ======================================================= 36.85-40.7 next batter + the whisper
cutw(36.84, -8); camF(36.85, 640, 1000, 1.5, 0.4, "power2.out");
tl.to("#NB", { opacity: 1, duration: 0.01 }, 36.84);
tl.to("#NB", { x: 1030, duration: 1.5, ease: "power1.out" }, T.next);
tl.to("#NB_ll", { rotation: 40, duration: 0.2, repeat: 6, yoyo: true }, T.next); tl.to("#NB_lr", { rotation: -40, duration: 0.2, repeat: 6, yoyo: true }, T.next);
tl.to("#B_ar", { rotation: 4, duration: 0.1 }, T.next); tl.to("#B", { x: 1200, duration: 0.01 }, T.next);
tl.to("#B_ar", { rotation: 160, duration: 0.25, ease: "power2.out" }, T.whispers - 0.3);     // hand up to the mouth
tl.to("#B", { rotation: -5, duration: 0.3, transformOrigin: "50% 100%" }, T.whispers - 0.3);
tl.to("#B_h", { rotation: -10, y: -206, duration: 0.3 }, T.whispers - 0.3);
tl.to("#B_mouth", { scaleY: 1, duration: 0.01 }, T.whispers - 0.3);
tl.to("#B_eyes", { y: 0, duration: 0.01 }, T.whispers - 0.3);
camF(T.whispers - 0.3, 700, 990, 1.9, 0.45, "power3.inOut");
pop("#bW", T.tie3 - 0.1, { opacity: 0, scale: 0.6 }); cue("popup", T.tie3 - 0.1, -8);
hide("#bW", T.end + 0.05, 0.12);
// ======================================================= back to the hook frame: the loop
tl.set("#hook", { opacity: 1 }, 40.7); tl.set("#hookin", { scale: 1 }, 40.7); flash(40.7, 0.7, 0.35); cue("whoosh", 40.7, -6); cue("impact", 40.7, -6);

// ======================================================= captions: word-by-word, the active word in red
CAPS.forEach(([n, ts]) => ts.forEach(([a, b], i) => {
  const s = `#c${n}w${i}`;
  tl.fromTo(s, { opacity: 0, y: 50, scale: 0.55 }, { opacity: 1, y: 0, scale: 1, duration: 0.28, ease: "back.out(2.6)", immediateRender: false }, a);
  tl.set(s, { color: "#D62828" }, a); tl.set(s, { color: "#fff" }, Math.max(b, a + 0.12));
}));
tl.set({}, {}, DUR);
window.__timelines = window.__timelines || {};
window.__timelines["main"] = tl;
window.__cues = CUES;

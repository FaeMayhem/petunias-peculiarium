/* Petunia's Peculiarium: the brass microscope on the study desk (1 January 2027, Marie: "yes to microscope").
   It stands there from Episode 9 on. Look through it, turn the brass wheel until the blood is sharp, and slide the glass about with a
   finger to lay a cell against the scale. Two slides are always in the tray, a man's and a horse's; the third, Episode 9's, is the one
   in the desk drawer (assets/weekly.js) and can only be looked at once it has been found.
   TRUE SIZES, from the doctors' evidence at Leavitt Alley's trial in 1873: a human red cell 1/3200 inch across (7.9 microns), a
   horse's 1/4200 (6.0). One line of the scale is 1/16,000 inch, so a man's cell covers five lines and a horse's not quite four. The cells
   on the unknown slide are dried and shrunken, between the two, which is what the jury was left with. Everything is drawn here in code.
   Nothing runs while nobody is touching it: the view is drawn once a slide and then only moved and blurred.
   To add a slide for a later episode: a line in SLIDES, and how it looks in paint().
   Preview: ?scene-day=2027-01-03 */
(function () {
  "use strict";
  var FROM = "2027-01-03", me = document.currentScript, root = me ? me.src.replace(/assets\/scope\.js.*$/, "") : "/", Keep = window.PeculiariumKeep;
  var UM = 25400, FIELD = 74, DIV = UM / 16000;                       // the field is 74 microns across; one line of the scale
  var SLIDES = [
    { id: "man", tag: "Man", size: UM / 3200, sharp: .62, blind: "A man’s blood. Turn the brass wheel, slowly.",
      line: "A man’s. I won’t say whose. Slide one up to my ruler and count the marks. About five." },
    { id: "horse", tag: "Horse", size: UM / 4200, sharp: .44, blind: "A horse’s. It wants the wheel again. Every slide does.",
      line: "A cab horse called Duke. He coughed on me the whole time. Not quite four marks across, and they will stack themselves up like pennies." },
    { id: "alley", tag: "Man, or horse?", find: "slide", size: 7.0, sharp: .55, blind: "There it is, the one from my drawer. Bring it up sharp.",
      line: "Bigger than the horse’s and smaller than the man’s. Blood shrinks when it dries. Now tell twelve men which it is." }
  ];
  function today() {
    var p = /[?&]scene-day=(\d{4}-\d{2}-\d{2})/.exec(location.search); if (p) return p[1];
    try { return new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()); } catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  if (today() < FROM) return;
  function has(s) { return !s.find || !!(Keep && Keep.finds.all("weekly")[s.find]); }
  function ting() { try { var a = new Audio(root + "assets/audio/glass-ting.mp3?v=1"); a.volume = .4; a.play().catch(function () {}); } catch (e) {} }

  /* ---- the blood ---- */
  function dice(seed) { return function () { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }; }
  var painted = {};
  function paint(s) {
    if (painted[s.id]) return painted[s.id];
    var S = 1500, W = FIELD * 1.9, k = S / W, c = document.createElement("canvas"); c.width = c.height = S; var g = c.getContext("2d");   // 1.9 fields across, so there is somewhere to slide to
    var R = dice({ man: 11, horse: 27, alley: 1872 }[s.id]), dry = s.id === "alley", i, x, y;
    function near(m, sd) { return m + sd * (R() + R() + R() + R() - 2) * 1.2; }
    function cell(x, y, d, squash, ang) {
      var r = d * k / 2, n = 56, j, a, q; g.save(); g.translate(x * k, y * k); g.rotate(ang);
      var w1 = R() * 6.3, w2 = dry ? .03 + R() * .05 : .018, kinks = [], t; if (dry) for (t = 0; t < 7; t++) kinks.push([R() * 6.3, .18 + R() * .34, (R() - .62) * .2]);   // dried cells crumple: a few dents and a point or two, no two alike
      g.beginPath();
      for (j = 0; j <= n; j++) { a = j / n * Math.PI * 2; q = 1 + w2 * Math.sin(a * 2 + w1); for (t = 0; t < kinks.length; t++) { var da = Math.atan2(Math.sin(a - kinks[t][0]), Math.cos(a - kinks[t][0])) / kinks[t][1]; q += kinks[t][2] * Math.exp(-da * da); } q *= r; g[j ? "lineTo" : "moveTo"](Math.cos(a) * q, Math.sin(a) * q * squash); }
      g.closePath();
      var f = g.createRadialGradient(-r * .06, -r * .06, r * .08, 0, 0, r * 1.02);
      if (dry) { f.addColorStop(0, "rgba(156,78,34,.62)"); f.addColorStop(.5, "rgba(146,66,28,.74)"); f.addColorStop(.86, "rgba(110,40,18,.86)"); f.addColorStop(1, "rgba(66,20,10,.95)"); }
      else { f.addColorStop(0, "rgba(232,176,112,.30)"); f.addColorStop(.34, "rgba(222,146,92,.46)"); f.addColorStop(.7, "rgba(198,98,62,.74)"); f.addColorStop(.92, "rgba(184,78,52,.80)"); f.addColorStop(1, "rgba(120,38,28,.92)"); }
      g.fillStyle = f; g.fill(); g.lineWidth = Math.max(1, .16 * k); g.strokeStyle = dry ? "rgba(48,14,8,.8)" : "rgba(108,34,24,.72)"; g.stroke();
      if (!dry) { g.beginPath(); g.arc(-r * .12, -r * .16, r * .78, 3.5, 4.9); g.lineWidth = .22 * k; g.strokeStyle = "rgba(255,226,180,.35)"; g.stroke(); }
      g.restore();
    }
    var put = []; function free(x, y, d) { return put.every(function (p) { var dx = p[0] - x, dy = p[1] - y, m = (p[2] + d) / 2 * (dry ? .9 : 1.04); return dx * dx + dy * dy > m * m; }); }
    // the light itself: a lamp behind ground glass, with a little dust on it
    g.fillStyle = dry ? "#ecd193" : "#f3dda6"; g.fillRect(0, 0, S, S);
    for (i = 0; i < 90; i++) { x = R() * S; y = R() * S; g.fillStyle = "rgba(120,80,40," + (.02 + R() * .05) + ")"; g.beginPath(); g.arc(x, y, (.3 + R() * 1.4) * k, 0, 7); g.fill(); }
    if (dry) {                                                         // plates of dried serum, cracked through
      var pts = []; for (i = 0; i < 46; i++) pts.push([R() * W, R() * W]);
      for (i = 0; i < 120; i++) { x = R() * W; y = R() * W; var rr = (5 + R() * 11) * k, al = .07 + R() * .12, sg = g.createRadialGradient(x * k, y * k, 0, x * k, y * k, rr); sg.addColorStop(0, "rgba(140,66,26," + al + ")"); sg.addColorStop(.55, "rgba(132,60,24," + al * .7 + ")"); sg.addColorStop(1, "rgba(128,58,22,0)"); g.fillStyle = sg; g.fillRect(x * k - rr, y * k - rr, rr * 2, rr * 2); }
      g.lineCap = "round";
      pts.forEach(function (p) { var q = pts.slice().sort(function (a, b) { return Math.hypot(a[0] - p[0], a[1] - p[1]) - Math.hypot(b[0] - p[0], b[1] - p[1]); }); for (var m = 1; m < 3; m++) { g.strokeStyle = "rgba(250,228,170,.8)"; g.lineWidth = (.25 + R() * .5) * k; g.beginPath(); g.moveTo(p[0] * k, p[1] * k); g.quadraticCurveTo((p[0] + q[m][0]) / 2 * k + (R() - .5) * 5 * k, (p[1] + q[m][1]) / 2 * k + (R() - .5) * 5 * k, q[m][0] * k, q[m][1] * k); g.stroke(); } });
    }
    if (s.id === "horse") for (i = 0; i < 9; i++) {                    // horses' blood stacks itself like pennies
      var n = 4 + Math.floor(R() * 5), a = i ? R() * 3.14 : .5, bx = i ? R() * W : W / 2 + 6, by = i ? R() * W : W / 2 + 9, st = 1.9, ok = true, t;
      for (t = 0; t < n; t++) if (!free(bx + Math.cos(a) * st * t, by + Math.sin(a) * st * t, s.size)) ok = false; if (!ok) continue;
      for (t = 0; t < n; t++) { x = bx + Math.cos(a) * st * t; y = by + Math.sin(a) * st * t; cell(x, y, near(s.size, .12), 1, a); } for (t = 0; t < n; t++) put.push([bx + Math.cos(a) * st * t, by + Math.sin(a) * st * t, s.size]);
    }
    if (!dry) for (i = 0; i < 2; i++) {                                // a white cell or two, pale and grainy, much bigger
      x = W * (.2 + R() * .6); y = W * (.2 + R() * .6); if (!free(x, y, 12)) continue; put.push([x, y, 12]); var wg = g.createRadialGradient(x * k, y * k, 0, x * k, y * k, 5.6 * k); wg.addColorStop(0, "rgba(206,188,156,.8)"); wg.addColorStop(.85, "rgba(226,208,168,.75)"); wg.addColorStop(1, "rgba(150,122,88,.5)"); g.fillStyle = wg; g.beginPath(); g.arc(x * k, y * k, 5.6 * k, 0, 7); g.fill(); g.fillStyle = "rgba(128,100,84,.28)"; [[-1.6, -.6, 2.3], [1.3, -1.2, 2.1], [.6, 1.7, 2.2]].forEach(function (l) { g.beginPath(); g.arc((x + l[0]) * k, (y + l[1]) * k, l[2] * k, 0, 7); g.fill(); });
      for (var m = 0; m < 110; m++) { var ra = Math.sqrt(R()) * 5, an = R() * 6.3; g.fillStyle = "rgba(104,78,62," + (.12 + R() * .22) + ")"; g.beginPath(); g.arc((x + Math.cos(an) * ra) * k, (y + Math.sin(an) * ra) * k, (.16 + R() * .3) * k, 0, 7); g.fill(); }
    }
    var want = dry ? 150 : 170; for (i = 0; i < 5200 && want; i++) { var d = near(s.size, dry ? .5 : .16); x = R() * W; y = R() * W; if (free(x, y, d)) { put.push([x, y, d]); cell(x, y, d, dry ? .9 + R() * .1 : .965 + R() * .035, R() * 6.3); want--; } }
    if (dry) for (i = 0; i < 60; i++) { g.fillStyle = "rgba(40,12,8," + (.5 + R() * .4) + ")"; g.beginPath(); g.arc(R() * S, R() * S, (.2 + R() * .5) * k, 0, 7); g.fill(); }
    return (painted[s.id] = c);
  }
  // the scale ruled in the eyepiece: it is always sharp, and it stays still while the slide moves
  function scale(c, px) {
    var g = c.getContext("2d"), k = px / FIELD, n = 20, x0 = px / 2 - n * DIV * k / 2, y = px * .5; c.width = c.height = px; g = c.getContext("2d");
    g.strokeStyle = "rgba(12,8,6,.96)"; g.fillStyle = "rgba(12,8,6,.96)"; g.lineWidth = Math.max(1, px / 380); g.textAlign = "center"; g.font = "bold " + Math.round(px / 28) + "px Georgia,serif";
    g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 + n * DIV * k, y);
    for (var i = 0; i <= n; i++) { var x = x0 + i * DIV * k; g.moveTo(x, y); g.lineTo(x, y - px * (i % 5 ? .018 : .034)); if (i % 5 === 0) g.fillText(i, x, y + px / 26); } g.stroke();
  }

  /* ---- what you see ---- */
  var css = document.createElement("style");
  css.textContent =
    ".study .st-scope{z-index:8}.study .st-scope::before{content:'';position:absolute;inset:-2px 12% -4px 14%}.study .st-scope img{filter:brightness(1.3) saturate(1.05)}" +
    ".scope-wrap{position:fixed;inset:0;z-index:61;display:flex;align-items:safe center;justify-content:center;overflow-y:auto;overscroll-behavior:contain;background:radial-gradient(circle at 50% 38%,#1d1510,#070504 72%);padding:1.5rem .8rem}body.in-house .scope-wrap{z-index:9701}" +
    ".scope{width:min(94vw,520px);display:flex;flex-direction:column;align-items:center;gap:.7rem;color:#ecdfc2;text-align:center;font-family:'Source Serif 4',Georgia,serif}" +
    ".sp-eye{position:relative;width:min(88vw,46vh,480px);aspect-ratio:1;border-radius:50%;overflow:hidden;cursor:grab;touch-action:none;background:#e9cf95;box-shadow:0 0 0 7px #0b0807,0 0 0 9px #6e5122,0 0 0 15px #2b1e0e,0 0 0 17px #a67c35,0 0 46px 8px rgba(240,190,100,.16)}" +
    ".sp-eye:active{cursor:grabbing}.sp-eye:focus-visible{outline:3px solid #f4d58a;outline-offset:20px}.sp-eye canvas{position:absolute;left:0;top:0;pointer-events:none}.sp-rule{width:100%;height:100%}" +
    ".sp-eye::after{content:'';position:absolute;inset:0;border-radius:50%;pointer-events:none;background:radial-gradient(circle at 47% 45%,rgba(255,244,208,.20) 0,rgba(255,236,190,0) 42%,rgba(60,28,8,.20) 74%,rgba(14,6,2,.86) 97%,#050302 100%)}" +
    ".sp-wheel{position:relative;width:min(78vw,330px);height:46px;border-radius:9px;overflow:hidden;background:linear-gradient(#4b3410 0,#c99a45 20%,#f6dc96 46%,#b98a38 72%,#3c2809 100%);box-shadow:0 3px 9px rgba(0,0,0,.6),inset 0 0 0 1px #2a1b06}" +
    ".sp-wheel i{position:absolute;inset:0 -40px;background:repeating-linear-gradient(90deg,rgba(40,24,4,.62) 0 2px,rgba(255,236,180,.28) 2px 4px,transparent 4px 10px)}.sp-wheel::after{content:'';position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,6,2,.78),transparent 26% 74%,rgba(10,6,2,.78));pointer-events:none}" +
    ".sp-wheel input{position:absolute;inset:0;width:100%;height:100%;margin:0;opacity:0;cursor:ew-resize;touch-action:pan-y}.sp-wheel:focus-within{outline:3px solid #f4d58a;outline-offset:3px}" +
    ".sp-tray{display:flex;gap:.55rem;justify-content:center;width:100%}" +
    ".sp-slip{flex:0 1 150px;min-height:46px;display:flex;align-items:stretch;padding:0;border:1px solid rgba(170,214,196,.6);border-radius:3px;background:linear-gradient(115deg,rgba(190,226,212,.30),rgba(150,196,180,.14) 55%,rgba(214,240,230,.30));cursor:pointer;font:italic .82rem/1.1 Georgia,serif;color:#3a2618;transition:transform .2s}" +
    ".sp-slip b{flex:1 1 62%;display:flex;align-items:center;justify-content:center;font-weight:400;background:#e7dbbc;padding:.2rem .25rem;border-radius:2px 0 0 2px}.sp-slip u{flex:1 1 38%;min-width:30px;position:relative}.sp-slip u::after{content:'';position:absolute;left:50%;top:50%;width:17px;height:14px;margin:-7px 0 0 -8px;border-radius:50% 46% 54% 50%;background:rgba(142,42,24,.78)}.sp-slip[data-s=alley] u::after{background:rgba(74,32,14,.9)}" +
    ".sp-slip[aria-pressed=true]{transform:translateY(-5px);box-shadow:0 0 0 2px #e2b65c,0 6px 14px rgba(0,0,0,.5)}.sp-slip.gone{border-style:dashed;background:none;color:#cbb88f;cursor:default}.sp-slip.gone b{background:none}.sp-slip.gone u{display:none}.sp-slip:focus-visible{outline:3px solid #f4d58a;outline-offset:3px}" +
    ".sp-say{margin:0;min-height:7.6em;font-size:1.02rem;line-height:1.35;max-width:30rem}.sp-say small{display:block;margin-top:.35rem;font-size:.84rem;color:#c9b78f}" +
    ".sp-shut{min-height:44px;padding:.45rem 1.3rem;border:1px solid #8c6a30;border-radius:4px;background:#1c130a;color:#f0dfb6;font:inherit;cursor:pointer}" +
    "@media (min-width:700px){.sp-say{min-height:5.2em}}@media (orientation:landscape) and (max-height:520px){.scope{width:min(96vw,900px);display:grid;grid-template-columns:auto 1fr;column-gap:1.6rem;align-items:center;justify-items:center}.sp-eye{width:84vh;grid-row:1/5;margin-left:18px}.sp-say{min-height:0;font-size:.95rem}}" +
    "html.calm .sp-slip{transition:none}@media (prefers-reduced-motion:reduce){.sp-slip{transition:none}}";
  document.head.appendChild(css);

  function open(first) {
    if (document.querySelector(".scope-wrap")) return;
    var back = document.activeElement, w = document.createElement("div"), at = null, seen = {}, focus = .06, ox = 0, oy = 0, body = document.body.style.overflow;
    w.className = "scope-wrap"; w.setAttribute("role", "dialog"); w.setAttribute("aria-modal", "true"); w.setAttribute("aria-label", "Looking through the microscope");
    w.innerHTML = '<div class="scope"><div class="sp-eye" tabindex="0" role="group"><canvas class="sp-blood"></canvas><canvas class="sp-rule"></canvas></div>' +
      '<div class="sp-wheel"><i></i><input type="range" min="0" max="1000" value="60" aria-label="The brass focusing wheel"></div>' +
      '<div class="sp-tray" role="group" aria-label="The slides">' + SLIDES.map(function (s) {
        return has(s) ? '<button type="button" class="sp-slip" data-s="' + s.id + '" aria-pressed="false"><b>' + s.tag + "</b><u></u></button>" : '<button type="button" class="sp-slip gone" data-gone="1"><b>An empty place</b></button>'; }).join("") + "</div>" +
      '<p class="sp-say" role="status"></p><button type="button" class="sp-shut">Step back from the desk</button></div>';
    var eye = w.querySelector(".sp-eye"), blood = w.querySelector(".sp-blood"), rule = w.querySelector(".sp-rule"), wheel = w.querySelector("input"), rib = w.querySelector(".sp-wheel i"), say = w.querySelector(".sp-say");
    document.body.appendChild(w); document.body.style.overflow = "hidden";
    function size() { var px = Math.round(eye.clientWidth * Math.min(2, window.devicePixelRatio || 1)); scale(rule, px); blood.style.width = blood.style.height = "190%"; move(); }
    function off() { return Math.abs(focus - at.sharp); }
    function move() {
      if (!at) return; var px = eye.clientWidth, lim = .43; ox = Math.max(-lim, Math.min(lim, ox)); oy = Math.max(-lim, Math.min(lim, oy));
      var o = off(), z = 1 + (focus - at.sharp) * .05, b = o < .012 ? 0 : Math.pow(o - .012, 1.15) * px * .11;
      blood.style.transform = "translate(" + (-.45 + ox) * px + "px," + (-.45 + oy) * px + "px) scale(" + z + ")"; blood.style.filter = b ? "blur(" + b.toFixed(2) + "px)" : "none";
      rib.style.transform = "translateX(" + ((focus * 900) % 10) + "px)"; eye.dataset.sharp = o < .03 ? "1" : "0";
      if (o < .03 && !seen[at.id]) { seen[at.id] = 1; tell(at.line + (at.id === "alley" ? "<small>At Leavitt Alley’s trial the doctors gave a man’s blood cell as 1/3200 of an inch, and a horse’s as 1/4200. Each mark on the ruler is 1/16,000.</small>" : "")); }
      eye.setAttribute("aria-label", "The round view: " + at.tag + (o < .03 ? ", sharp. " + (at.id === "man" ? "Each cell is about five marks of the ruler across." : at.id === "horse" ? "Each cell is not quite four marks of the ruler across, and some are stacked like coins." : "Dried, shrunken cells, most of them between four and five marks of the ruler across.") : ", a blur.") + " Arrow keys slide the glass.");
    }
    function tell(t) { say.innerHTML = t; }
    function lay(s) {
      at = s; ox = oy = 0; var c = paint(s); blood.width = blood.height = c.width; blood.getContext("2d").drawImage(c, 0, 0);
      w.querySelectorAll(".sp-slip[data-s]").forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.s === s.id ? "true" : "false"); });
      tell(seen[s.id] ? s.line : s.blind); if (s.id === "alley") ting(); move();
    }
    w.querySelector(".sp-tray").addEventListener("click", function (e) {
      var b = e.target.closest(".sp-slip"); if (!b) return;
      if (b.dataset.gone) { tell("There’s a third that belongs here. I put it somewhere sensible, and now I can’t find it."); return; }
      lay(SLIDES.filter(function (s) { return s.id === b.dataset.s; })[0]);
    });
    wheel.addEventListener("input", function () { focus = wheel.value / 1000; move(); });
    var drag = null;
    eye.addEventListener("pointerdown", function (e) { drag = [e.clientX, e.clientY, ox, oy]; try { eye.setPointerCapture(e.pointerId); } catch (x) {} });
    eye.addEventListener("pointermove", function (e) { if (!drag) return; var px = eye.clientWidth; ox = drag[2] + (e.clientX - drag[0]) / px; oy = drag[3] + (e.clientY - drag[1]) / px; move(); });
    ["pointerup", "pointercancel"].forEach(function (n) { eye.addEventListener(n, function () { drag = null; }); });
    eye.addEventListener("wheel", function (e) { e.preventDefault(); focus = Math.max(0, Math.min(1, focus + (e.deltaY > 0 ? .012 : -.012))); wheel.value = focus * 1000; move(); }, { passive: false });
    eye.addEventListener("keydown", function (e) { var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!d) return; e.preventDefault(); e.stopPropagation(); ox += d[0] * .03; oy += d[1] * .03; move(); });
    function keys(e) {
      if (e.key === "Escape") { e.stopPropagation(); shut(); return; }
      if (e.key === "Tab") { var f = w.querySelectorAll(".sp-eye,input,button"), a = f[0], z = f[f.length - 1]; if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); } }
    }
    function shut() { w.remove(); document.body.style.overflow = body; document.removeEventListener("keydown", keys, true); window.removeEventListener("resize", size); if (back && back.isConnected) back.focus({ preventScroll: true }); }
    document.addEventListener("keydown", keys, true); window.addEventListener("resize", size); w.querySelector(".sp-shut").addEventListener("click", shut);
    lay(SLIDES.filter(function (s) { return s.id === first && has(s); })[0] || SLIDES[0]); size(); wheel.focus({ preventScroll: true });
  }
  window.PeculiariumScope = { open: open };

  function onDesk() {
    var study = document.querySelector(".study"); if (!study) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "st st-scope"; b.setAttribute("aria-label", "A brass microscope. Look through it.");
    b.innerHTML = '<img alt="" draggable="false" src="' + root + 'assets/scene/microscope.png?v=1">';
    var X = 704, Y = 664, W = 112; b.style.left = (X - W / 2) / 824 * 100 + "%"; b.style.bottom = (820 - Y) / 820 * 100 + "%"; b.style.width = W / 824 * 100 + "%";
    b.addEventListener("click", function () { open(has(SLIDES[2]) ? "alley" : "man"); }); study.appendChild(b);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", onDesk); else onDesk();
})();

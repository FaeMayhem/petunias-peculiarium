/* Petunia's Peculiarium: the Subject (Season 1 body game).
   Every hidden specimen is also a numbered piece of a body Petunia is assembling.
   - The mark: a small pencil skull and a number ("No. 7"), the same on every piece. It is on each
     specimen card, on each jar in the ledger, and on the crate in the walk-in study.
   - Nos. 1-10: the frame (the ten brass specimens). Nos. 11-22: the works (organs, one jar at a time
     with the episodes; No. 22 arrives last and by other means). No. 23: the coat (the finale, Apr 11).
   - The ledger shows "The Subject": a faint outline that fills in as pieces are found.
   - Organs are kept in localStorage pec-organs ({id: time}); collect with PeculiariumSubject.collectOrgan(id).
   Loaded by curios.js on every page. */
(function () {
  "use strict";
  var me = document.currentScript;
  var root = me ? me.src.replace(/assets\/subject\.js.*$/, "") : "/";
  var ST = root + "assets/stickers/";
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function jget(k) { try { return JSON.parse(localStorage.getItem(k) || "{}") || {}; } catch (e) { return {}; } }

  // the frame: specimen id, number, bone, which drawings (index into BONES)
  var FRAME = [
    ["cabinet-key", 1, "the pelvis", [3]], ["splinter", 2, "the hands", [8, 9]], ["notebook", 3, "the forearms", [6, 7]],
    ["spiders", 4, "the upper arms", [4, 5]], ["lantern", 5, "the ribcage", [1]], ["orange-oil", 6, "the thighs", [10, 11]],
    ["teeth", 7, "the skull", [0]], ["broom", 8, "the spine", [2]], ["dime", 9, "the feet", [14, 15]], ["spectacles", 10, "the shins", [12, 13]]
  ];
  // drawings on a 360 x 580 stage (same as the reanimation and the laboratory slab)
  var BONES = [["skull.png", 151, 40, 58, 0], ["ribcage.png", 132, 104, 96, 0], ["spine.png", 168, 204, 24, 0], ["pelvis.png", 128, 244, 104, 0],
    ["humerus.png", 108, 114, 24, 6], ["humerus.png", 228, 114, 24, -6, "scaleX(-1)"], ["forearm.png", 101, 203, 24, 4], ["forearm.png", 235, 203, 24, -4, "scaleX(-1)"],
    ["hand-bones.png", 89, 282, 34, -4, "scaleY(-1)"], ["hand-bones.png", 237, 282, 34, 184], ["femur.png", 128, 280, 40, -3, "scaleX(-1)"], ["femur.png", 192, 280, 40, 3],
    ["shin.png", 132, 394, 36, -1, "scaleX(-1)"], ["shin.png", 192, 394, 36, 1], ["foot.png", 134, 498, 28, 4, "scaleX(-1)"], ["foot.png", 198, 498, 28, -4]];
  // where the number tag sits beside each piece of the frame (stage coords)
  var TAGS = { 1: [250, 262], 2: [40, 300], 3: [40, 222], 4: [40, 128], 5: [250, 140], 6: [250, 330], 7: [228, 52], 8: [196, 214], 9: [250, 520], 10: [250, 430] };

  // the works. Only those already arranged carry an episode; the rest arrive over the season.
  // organ: the jar it fills (a sticker in assets/stickers), or null until Marie chooses. placed: hidden on the site yet?
  var WORKS = [
    { n: 11, ep: "Episode 6, Boon Appétit", date: "2026-12-13", organ: null, placed: false }
  ];
  var ORGAN_ART = { brain: "brain.png", eyes: "eyeball.png", tongue: "tongue.png", larynx: "larynx.png", lungs: "lungs.png", heart: "heart.png",
    liver: "liver.png", spleen: "spleen.png", stomach: "stomach.png", kidneys: "kidneys.png", guts: "guts.png" };
  var ORGAN_NAMES = { brain: "the brain", eyes: "the eyes", tongue: "the tongue", larynx: "the larynx", lungs: "the lungs", heart: "the heart",
    liver: "the liver", spleen: "the spleen", stomach: "the stomach", kidneys: "the kidneys", guts: "the guts", pineal: "the pineal gland" };

  function frameOf(id) { for (var i = 0; i < FRAME.length; i++) if (FRAME[i][0] === id) return FRAME[i]; return null; }
  function found() { return jget("pec-specimens"); }
  function organs() { return jget("pec-organs"); }
  function total() {
    var f = found(), o = organs(), n = 0;
    FRAME.forEach(function (b) { if (f[b[0]]) n++; });
    for (var k in o) if (o.hasOwnProperty(k)) n++;
    return n;
  }

  // the mark: a little pencil skull and a number
  function skull(cls) {
    return '<svg class="' + (cls || "subj-skull") + '" viewBox="0 0 24 26" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M12 2.5c-5.3 0-8.5 3.6-8.5 8.2 0 3 1.4 5 3.2 6.2v3.4h10.6v-3.4c1.8-1.2 3.2-3.2 3.2-6.2 0-4.6-3.2-8.2-8.5-8.2z"/>' +
      '<path d="M7.6 10.6c.8-.9 2.6-.9 3.1.4-.4 1.4-2.4 1.8-3.1-.4zM16.4 10.6c-.8-.9-2.6-.9-3.1.4.4 1.4 2.4 1.8 3.1-.4z" fill="currentColor" fill-opacity=".55"/>' +
      '<path d="M11.2 15.2l.8-1.7.8 1.7M9 20.3v2.4M12 20.3v2.6M15 20.3v2.4"/></g></svg>';
  }
  function mark(n, extra) {
    return '<span class="subj-mark" title="A piece of the Subject">' + skull() + '<span class="subj-no">No.&nbsp;' + n + "</span>" + (extra || "") + "</span>";
  }

  /* ---------- styles ---------- */
  var css = document.createElement("style");
  css.textContent =
    ".subj-mark{display:inline-flex;align-items:center;gap:.25em;font-family:'Homemade Apple',cursive;color:#8a7a66;font-size:.78rem;line-height:1;transform:rotate(-4deg);white-space:nowrap}" +
    ".subj-skull{width:1.25em;height:1.35em;flex:none}" +
    ".specimen-card .sc-subject{text-align:right;margin:.2rem .2rem -.4rem;opacity:.9}" +
    ".specimen-card .sc-subject .subj-bone{font-size:.72rem;margin-left:.35em;opacity:.85}" +
    ".ledger .jar .subj-mark{position:absolute;right:.35rem;top:.3rem;font-size:.66rem;opacity:.85}.ledger .jar{position:relative}" +
    "#subject{margin:1.5rem 0 2rem}#subject h2{margin-bottom:.2rem}" +
    ".subj-wrap{display:grid;grid-template-columns:minmax(180px,300px) 1fr;gap:1.2rem;align-items:start}@media(max-width:620px){.subj-wrap{grid-template-columns:1fr}}" +
    ".subj-plate{position:relative;aspect-ratio:360/580;max-width:300px;margin:0 auto;width:100%;background:radial-gradient(ellipse at 50% 45%,rgba(236,224,196,.10),rgba(236,224,196,.02) 70%);border:1px solid rgba(201,162,79,.35);border-radius:6px}" +
    ".subj-plate .ghostline{position:absolute;inset:6% 18%;border:1.5px dashed rgba(201,162,79,.18);border-radius:46% 46% 30% 30%/18% 18% 12% 12%}" +
    ".subj-plate img{position:absolute;opacity:.10;filter:grayscale(1) brightness(1.4);transition:opacity .6s}" +
    ".subj-plate img.got{opacity:1;filter:none}" +
    ".subj-tag{position:absolute;font-family:'Homemade Apple',cursive;font-size:.62rem;color:#8a7a66;transform:translate(-50%,-50%) rotate(-6deg)}.subj-tag.got{color:#c9a24f}" +
    ".subj-list{list-style:none;padding:0;margin:.4rem 0 0;display:grid;gap:.35rem}" +
    ".subj-list li{display:flex;gap:.6rem;align-items:center;border-bottom:1px dotted rgba(201,162,79,.25);padding:.25rem 0;font-size:.9rem}" +
    ".subj-list li .subj-mark{min-width:4.6em}.subj-list li.got{color:inherit}.subj-list li:not(.got){color:var(--ink-soft,#a99)}" +
    ".subj-list li img{width:26px;height:26px;object-fit:contain}.subj-list li .crate{display:inline-block;width:26px;height:20px;border:1.5px solid #7a5a36;background:repeating-linear-gradient(90deg,#5a3e24 0 6px,#6a4a2c 6px 12px);border-radius:2px}" +
    ".subj-legend{display:flex;gap:.6rem;align-items:center;font-size:.9rem;margin:.2rem 0 .6rem}.subj-legend .subj-mark{font-size:.9rem}";
  document.head.appendChild(css);

  /* ---------- on a specimen card ---------- */
  // The Works is opt-in (16 Dec 2026): nothing of it shows unless you chose it in the tenancy agreement or at the gaming table
  function worksOn() { var G = window.PeculiariumGames; return !!(G && G.on("works")); }
  function cardMark(id, fresh) {
    if (!worksOn()) return "";
    var b = frameOf(id);
    if (!b) return "";
    var out = '<p class="sc-subject">' + mark(b[1], '<span class="subj-bone">' + b[2] + "</span>") + "</p>";
    if (fresh && ls("pec-subject-told") !== "1") {
      ls("pec-subject-told", "1");
      out += '<p class="sc-whisper"><span>Petunia leans close and whispers:</span> See the little skull in the corner? Every specimen you find is a piece of him. ' +
        'I have started his chart in <a href="' + root + 'ledger.html#subject">your ledger</a>.</p>';
    }
    return out;
  }

  /* ---------- the ledger: marks on the jars, and the chart ---------- */
  function decorateJars() {
    var box = document.getElementById("ledger");
    var C = window.PeculiariumCurios;
    if (!box || !C) return false;
    var lis = box.querySelectorAll("li");
    if (!lis.length) return false;
    C.specimens.forEach(function (s, i) {
      var b = frameOf(s.id), li = lis[i];
      if (!b || !li || li.querySelector(".subj-mark")) return;
      li.insertAdjacentHTML("beforeend", mark(b[1]));
    });
    return true;
  }

  function buildChart() {
    var main = document.querySelector("main.ledger-page");
    if (!main) return;
    var sec = document.getElementById("subject");
    if (!sec) {
      sec = document.createElement("section"); sec.id = "subject";
      var desk = main.querySelector(".ledger-desk");
      main.insertBefore(sec, desk ? desk.nextSibling : null);
    }
    var f = found(), o = organs(), n = total();
    var plate = '<div class="subj-plate" role="img" aria-label="A chart of the Subject: ' + n + ' of 23 pieces found"><span class="ghostline"></span>';
    FRAME.forEach(function (b) {
      var got = !!f[b[0]];
      b[3].forEach(function (i) {
        var p = BONES[i];
        plate += '<img class="' + (got ? "got" : "") + '" alt="" src="' + ST + p[0] + '?v=2" style="left:' + (p[1] / 3.6) + "%;top:" + (p[2] / 5.8) + "%;width:" + (p[3] / 3.6) +
          "%;transform:rotate(" + p[4] + "deg)" + (p[5] ? " " + p[5] : "") + '">';
      });
      var t = TAGS[b[1]];
      plate += '<span class="subj-tag' + (got ? " got" : "") + '" style="left:' + (t[0] / 3.6) + "%;top:" + (t[1] / 5.8) + '%">' + b[1] + "</span>";
    });
    plate += "</div>";

    var list = "";
    FRAME.slice().sort(function (a, b) { return a[1] - b[1]; }).forEach(function (b) {
      var got = !!f[b[0]];
      list += '<li class="' + (got ? "got" : "") + '">' + mark(b[1]) + "<span>" + (got ? b[2].charAt(0).toUpperCase() + b[2].slice(1) : "Out there somewhere, behind a keyhole") + "</span></li>";
    });
    WORKS.forEach(function (w) {
      var got = w.organ && o[w.organ];
      list += '<li class="' + (got ? "got" : "") + '">' + mark(w.n) +
        (got ? '<img alt="" src="' + ST + ORGAN_ART[w.organ] + '?v=2"><span>' + ORGAN_NAMES[w.organ].charAt(0).toUpperCase() + ORGAN_NAMES[w.organ].slice(1) + "</span>"
          : '<span class="crate" aria-hidden="true"></span><span>Arrives with ' + w.ep + (w.placed ? ". Out there somewhere." : ". Still being packed.") + "</span>") + "</li>";
    });
    var lastW = WORKS.length ? WORKS[WORKS.length - 1].n : 10;
    if (lastW < 21) list += '<li>' + mark((lastW + 1) + "–21") + '<span class="crate" aria-hidden="true"></span><span>The rest of the works arrive with the episodes, a jar at a time.</span></li>';
    list += '<li class="' + (o.pineal ? "got" : "") + '">' + mark(22) + '<span class="crate" aria-hidden="true"></span><span>' + (o.pineal ? "The pineal gland" : "Arrives last, and not by the post.") + "</span></li>";
    list += '<li>' + mark(23) + '<span class="crate" aria-hidden="true"></span><span>The coat. Arrives with the finale, April 11.</span></li>';

    sec.innerHTML = "<h2>The Subject</h2>" +
      '<p class="subj-legend">' + mark("") + "<span>Every specimen with this mark is a piece of him. Twenty-three pieces in all: the frame, the works, and a good coat.</span></p>" +
      '<p class="small">' + n + " of 23 found. The frame is hidden around the site now. The works come with the season, and he will be finished in April. Nobody is meant to have him all at once.</p>" +
      '<div class="subj-wrap">' + plate + '<ol class="subj-list">' + list + "</ol></div>";
  }

  function ledger() {
    if (!document.querySelector("main.ledger-page")) return;
    if (!worksOn()) return;
    buildChart();
    var tries = 0;
    (function again() { if (!decorateJars() && tries++ < 20) setTimeout(again, 150); })();
    if (location.hash === "#subject") setTimeout(function () { var s = document.getElementById("subject"); if (s) s.scrollIntoView({ block: "start" }); }, 300);
  }

  function collectOrgan(id) {
    var o = organs(); if (o[id]) return false;
    o[id] = Date.now(); ls("pec-organs", JSON.stringify(o)); return true;
  }

  window.PeculiariumSubject = { on: worksOn, cardMark: cardMark, mark: mark, skull: skull, total: total, collectOrgan: collectOrgan, frame: FRAME, works: WORKS };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ledger); else ledger();
  document.addEventListener("pec-games", function () { var sec = document.getElementById("subject"); if (worksOn()) ledger(); else if (sec) sec.remove(); });
})();

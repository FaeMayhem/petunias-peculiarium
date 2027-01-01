/* Petunia's Peculiarium: the weekly finds (the hunt that starts with Episode 9, 3 January 2027).
   Each episode's clue names a thing and a place. The thing turns up by itself on release day (Boston date), rattles now and
   then until somebody taps it, and stays findable afterwards. Finds have their own list in the ledger, apart from the ten
   keyholes, so nobody's whispers or locked drawer move, and apart from the body game (The Works). Saved through the shared keep
   (assets/keep.js, kind "weekly"), under the name it always had: pec-weekly {id: time}.
   Preview a date on the front page: ?scene-day=2027-01-03
   Two kinds of place: on the desk (x, y, w are the study's own pixels), or in the desk drawer (in: "drawer"; x, y, w are the drawer's
   own pixels, 824 x 520). A drawer find shows on the desk only as its paper tag, caught in the front of the drawer.
   The ting (assets/audio/glass-ting.mp3) is the one in the podcast: a real glass, struck once. BigSoundBank 2887, CC0.
   Hints about the hints (Marie, 21 Dec 2026), for people who find the show months later: every find wears a paper tag with its
   episode's number; a visitor's very first find says that things in the house belong to stories; only one find rattles at a time
   (the newest in its release week, otherwise the earliest one not yet found, so latecomers are led through in order); the card
   links to that episode's own page as soon as the front page lists it. Clues never say "this week" or "new".
   To add one: a sprite in assets/scene/ and a line in FINDS. x, y, w are the study's own pixels (scene.js, 824 x 820). */
(function () {
  "use strict";
  var FINDS = [
    { id: "slide", no: "9", from: "2027-01-03", art: "assets/scene/slide.png?v=1", in: "drawer", x: 272, y: 112, w: 188,
      name: "The microscope slide", see: "A microscope slide with a brown smear under the glass",
      ep: "Episode 9, The Barrels in the Charles",
      hint: "Listen for the glass. It’s in my desk drawer, and it slides about whenever somebody crosses the floor.",
      line: "I wrote “Man, or horse?” on the label and never did fill in the rest. Hold it up to the lamp if you like. It only looks like tea.",
      fact: "At Leavitt Alley’s trial in 1873, doctors told the jury that a human blood cell measures 1/3200 of an inch across, and a horse’s 1/4200.",
      link: "https://open.spotify.com/show/64ww9guxLLeLLj0aD7bXne", linkText: "Hear the episode" },
    { id: "salts", no: "10", from: "2027-01-10", art: "assets/scene/salts.png?v=1", x: 374, y: 648, w: 66,
      name: "The green bottle", see: "A small green bottle, knocking against the jars",
      ep: "Episode 10, The Medium Is the Message",
      hint: "Listen for the glass. It’s on my desk with the others, and it will not hold still.",
      line: "Smelling salts. They held one of these under Mrs. Piper’s nose while she was away, and she never so much as sniffed. I did. I had to sit down.",
      fact: "In England the physicist Oliver Lodge pushed a needle into Leonora Piper’s hand during a trance, and recorded “not the slightest flinching.”",
      link: "https://open.spotify.com/show/64ww9guxLLeLLj0aD7bXne", linkText: "Hear the episode" }
  ];
  // curios.js gives nearly the same line on a first keyhole
  var FIRST = "That belongs to a story. Most things in here do. I tell them on Sundays.";
  var me = document.currentScript, root = me ? me.src.replace(/assets\/weekly\.js.*$/, "") : "/", Keep = window.PeculiariumKeep;
  function load() { return Keep.finds.all("weekly"); }
  function today() {
    var p = /[?&]scene-day=(\d{4}-\d{2}-\d{2})/.exec(location.search); if (p) return p[1];
    try { return new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()); }
    catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  window.PeculiariumWeekly = { finds: FINDS.slice().sort(function (a, b) { return a.from < b.from ? -1 : 1; }), today: today() };   // for the notebook
  var out = FINDS.filter(function (f) { return f.from <= today(); });
  if (!out.length) return;
  out.sort(function (a, b) { return a.from < b.from ? -1 : 1; });
  function days(a, b) { return Math.round((Date.parse(b) - Date.parse(a)) / 864e5); }
  // the one find that may rattle now
  function restless() {
    var got = load(), last = out[out.length - 1];
    if (!got[last.id] && days(last.from, today()) < 7) return last;
    return out.filter(function (f) { return !got[f.id]; })[0] || null;
  }
  // the episode's own page, once the front page's list has it (until then, the show on Spotify)
  function page(f) {
    function look(doc) {
      var hit = null;
      Array.prototype.forEach.call(doc.querySelectorAll("ol.episodes > li"), function (li) {
        var n = li.querySelector(".num"), a = li.querySelector(".title a");
        if (n && a && n.textContent.replace(/No\.|\s/g, "") === f.no) hit = root + a.getAttribute("href");
      });
      return hit;
    }
    if (document.querySelector("ol.episodes")) return Promise.resolve(look(document));
    return fetch(root + "index.html").then(function (r) { return r.text(); }).then(function (t) { return look(new DOMParser().parseFromString(t, "text/html")); }).catch(function () { return null; });
  }

  var css = document.createElement("style");
  css.textContent =
    ".study .st-weekly{transform-origin:50% 100%;z-index:9}.study .st-weekly::before{content:'';position:absolute;inset:-10px -4px -12px}.specimen-card .sc-count a{color:#6b1f2a}.study .st-weekly.stirs{animation:wkRattle .9s ease-in-out}" +
    "@keyframes wkRattle{0%,100%{transform:none}12%,36%,60%{transform:rotate(-5deg)}24%,48%,72%{transform:rotate(4deg)}84%{transform:rotate(-2deg)}}" +
    "html.calm .study .st-weekly.stirs{animation:none}@media (prefers-reduced-motion:reduce){.study .st-weekly.stirs{animation:none}}" +
    ".st-weekly .wk-tag{position:absolute;left:38%;top:30%;z-index:1;white-space:nowrap;padding:.05em .4em .05em .95em;transform:rotate(8deg);transform-origin:0 50%;" +
      "background:#ece2c8;color:#3b2a1c;font:italic 700 clamp(8px,1.5vw,12px)/1.35 Georgia,'Source Serif 4',serif;clip-path:polygon(14% 0,100% 0,100% 100%,14% 100%,0 50%)}" +
    ".study .st-wktag{height:4%;z-index:9}.study .st-wktag::before{content:'';position:absolute;inset:-12px -14px -14px}.study .st-wktag .wk-tag{left:0;top:0;transform:rotate(14deg)}" +
    ".soc-item.wk-in{z-index:2}.soc-item.wk-in .wk-tag{position:absolute;left:46%;top:68%;padding:.05em .5em .05em 1em;transform:rotate(-9deg);background:#ece2c8;color:#3b2a1c;font:italic 700 clamp(9px,2.4vw,13px)/1.35 Georgia,'Source Serif 4',serif;clip-path:polygon(14% 0,100% 0,100% 100%,14% 100%,0 50%)}" +
    ".wk-art{display:block;margin:0 auto .5rem;height:150px;width:auto;max-width:100%;object-fit:contain}" +
    ".ledger .jar .wk-small{height:84px;width:auto;display:block;margin:0 auto}";
  document.head.appendChild(css);

  function card(f, fresh, first) {
    var old = document.querySelector(".specimen-card-wrap"); if (old) old.remove();
    var back = document.activeElement, w = document.createElement("div");
    w.className = "specimen-card-wrap"; w.setAttribute("role", "dialog"); w.setAttribute("aria-modal", "true"); w.setAttribute("aria-label", f.name);
    w.innerHTML = '<div class="specimen-card"><p class="sc-kicker">' + (fresh ? "It holds still at last" : "From your ledger") + "</p>" +
      '<img class="wk-art" alt="" src="' + root + f.art + '"><p class="sc-label">' + f.name + "</p>" +
      '<p class="sc-line">“' + f.line + '”<span class="sc-sig">P. P.</span></p><p class="sc-fact">' + f.fact + "</p>" +
      (first ? '<p class="sc-whisper"><span>Petunia leans close</span> ' + FIRST + "</p>" : "") +
      '<p class="sc-count">' + f.ep + '. <a class="wk-ep" href="' + f.link + '" target="_blank" rel="noopener">' + f.linkText + "</a></p>" +
      '<p class="sc-actions">' + (f.id === "slide" && window.PeculiariumScope ? '<button type="button" class="sc-scope">Put it under the microscope</button>' : "") + '<a href="' + root + 'ledger.html#weekly">Open the ledger</a><button type="button" class="sc-close">Put it back</button></p></div>';
    function esc(e) { if (e.key === "Escape") shut(); }
    function shut() { w.remove(); document.removeEventListener("keydown", esc); var to = back && back.isConnected && !back.closest(".soc-ov") ? back : document.querySelector(".st-wktag"); if (to) to.focus({ preventScroll: true }); }
    w.addEventListener("click", function (e) { if (e.target === w) shut(); });
    w.querySelector(".sc-close").addEventListener("click", shut); var sc = w.querySelector(".sc-scope"); if (sc) sc.addEventListener("click", function () { shut(); window.PeculiariumScope.open("slide" === f.id ? "alley" : ""); }); document.addEventListener("keydown", esc);
    document.body.appendChild(w); w.querySelector(".sc-close").focus();
    page(f).then(function (u) { var a = w.querySelector(".wk-ep"); if (u && a) { a.href = u; a.removeAttribute("target"); a.textContent = "Go to the episode"; } });
  }

  function ting(v) { try { var a = new Audio(root + "assets/audio/glass-ting.mp3?v=1"); a.volume = v; a.play().catch(function () {}); } catch (e) {} }
  function take(f) {
    var got = load(), fresh = !got[f.id], C = window.PeculiariumCurios, first = fresh && !Object.keys(got).length && !(C && C.count());
    if (fresh) { Keep.finds.add("weekly", f.id); ting(.8); }
    card(f, fresh, first);
  }
  // the paper tag caught in the front of the drawer: it jumps now and then, and a tap on it opens the drawer
  var rang = false;
  function tagOnDrawer(study, f) {
    var b = document.createElement("button"); b.type = "button"; b.className = "st st-weekly st-wktag";
    b.setAttribute("aria-label", "A paper tag caught in the desk drawer. It says No. " + f.no + ". Open the drawer.");
    b.innerHTML = '<span class="wk-tag" aria-hidden="true">No. ' + f.no + "</span>";
    b.style.left = 560 / 824 * 100 + "%"; b.style.bottom = (820 - 785) / 820 * 100 + "%"; b.style.width = 62 / 824 * 100 + "%";
    function stir() {
      if (restless() !== f) return; b.classList.remove("stirs"); void b.offsetWidth; b.classList.add("stirs");
      if (!rang && !document.hidden && navigator.userActivation && navigator.userActivation.hasBeenActive) { rang = true; ting(.35); }   // heard once a visit, no more
    }
    setTimeout(stir, 3500); setInterval(stir, 11000);
    b.addEventListener("click", function () { var d = study.querySelector(".st-drawer"); if (d) d.click(); });
    study.appendChild(b);
  }
  // society.js builds the open drawer; what belongs to an episode is laid in it here, each time it opens
  function inDrawer() {
    var mine = out.filter(function (f) { return f.in === "drawer"; }); if (!mine.length) return;
    new MutationObserver(function () {
      var items = document.querySelector(".soc-drawer .soc-items"); if (!items || items.querySelector(".wk-in")) return;
      mine.forEach(function (f) {
        var b = document.createElement("button"); b.type = "button"; b.className = "soc-item wk-in"; b.setAttribute("aria-label", f.see + ". Its paper tag says No. " + f.no);
        b.innerHTML = '<img alt="" draggable="false" src="' + root + f.art + '"><span class="wk-tag" aria-hidden="true">No. ' + f.no + "</span>";
        b.style.left = f.x / 824 * 100 + "%"; b.style.top = f.y / 520 * 100 + "%"; b.style.width = f.w / 824 * 100 + "%";
        b.addEventListener("click", function (e) { e.stopPropagation(); var shut = document.querySelector(".soc-drawer .soc-shut"); if (shut) shut.click(); var t = document.querySelector(".soc-toast.on"); if (t) t.classList.remove("on"); take(f); });   // the drawer shuts, or the card would lie under it
        items.appendChild(b); if (!load()[f.id]) setTimeout(function () { ting(.6); }, 450);
      });
    }).observe(document.body, { childList: true, subtree: true });
  }
  function onDesk() {
    var study = document.querySelector(".study"); if (!study) return;
    inDrawer();
    out.forEach(function (f) {
      if (f.in === "drawer") { tagOnDrawer(study, f); return; }
      var b = document.createElement("button"); b.type = "button"; b.className = "st st-weekly"; b.setAttribute("aria-label", f.see);
      b.innerHTML = '<img alt="" draggable="false" src="' + root + f.art + '"><span class="wk-tag" aria-hidden="true">No. ' + f.no + "</span>";
      b.setAttribute("aria-label", f.see + ". Its paper tag says No. " + f.no);
      b.style.left = (f.x - f.w / 2) / 824 * 100 + "%"; b.style.bottom = (820 - f.y) / 820 * 100 + "%"; b.style.width = f.w / 824 * 100 + "%";
      function stir() { if (restless() !== f) return; b.classList.remove("stirs"); void b.offsetWidth; b.classList.add("stirs"); }
      setTimeout(stir, 3500); setInterval(stir, 11000);
      b.addEventListener("click", function () { b.classList.remove("stirs"); take(f); });
      study.appendChild(b);
    });
    // on days when the glowing flask is out, it stands a little further off: the bottle's tag hung over it, and a tap on the tag
    // got the flask's line about Prussian blue instead (Marie, 21 Dec 2026)
    var fl = study.querySelector(".st-flask");
    if (fl && fl.style.left && study.querySelector(".st-weekly:not(.st-wktag)")) fl.style.left = "calc(" + fl.style.left + " + " + 38 / 824 * 100 + "%)";
  }
  function inLedger() {
    var ten = document.getElementById("ledger"); if (!ten) return;
    var got = load(), h = document.createElement("div"); h.id = "weekly";
    h.innerHTML = '<h2>From the episodes</h2><p class="small">Each one belongs to an episode; the number on its tag tells you which. When you hear glass in an episode, listen to the very next line. It tells you where to look.</p><ol class="ledger"></ol>';
    out.forEach(function (f) {
      var li = document.createElement("li"); li.className = "jar" + (got[f.id] ? " got" : "");
      if (got[f.id]) {
        li.innerHTML = '<button type="button" class="jar-btn"><img class="wk-small" alt="" src="' + root + f.art + '"><span class="jar-label">' + f.name + '</span><span class="jar-where">' + f.ep + "</span></button>";
        li.querySelector("button").addEventListener("click", function () { card(f, false); });
      } else li.innerHTML = '<div class="jar-btn"><span class="jar-glass empty" aria-hidden="true">?</span><span class="jar-label">' + f.ep + '</span><span class="jar-hint">' + f.hint + "</span></div>";
      h.querySelector("ol").appendChild(li);
    });
    ten.parentNode.appendChild(h);
  }
  onDesk(); inLedger();
})();

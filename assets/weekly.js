/* Petunia's Peculiarium: the weekly finds (the hunt that starts with Episode 9, 3 January 2027).
   Each episode's clue names a thing and a place. The thing turns up by itself on release day (Boston date), rattles now and
   then until somebody taps it, and stays findable afterwards. Finds have their own list in the ledger, apart from the ten
   keyholes, so nobody's whispers or locked drawer move. Kept in this browser: localStorage pec-weekly {id: time}.
   Preview a date on the front page: ?scene-day=2027-01-03
   To add one: a sprite in assets/scene/ and a line in FINDS. x, y, w are the study's own pixels (scene.js, 824 x 820). */
(function () {
  "use strict";
  var FINDS = [
    { id: "salts", from: "2027-01-03", art: "assets/scene/salts.png?v=1", x: 374, y: 648, w: 66,
      name: "The green bottle", see: "A small green bottle, knocking against the jars",
      ep: "Episode 9, My White Crow",
      hint: "Listen for the glass. It’s on my desk with the others, and it will not hold still.",
      line: "Smelling salts. They held one of these under Mrs. Piper’s nose while she was away, and she never so much as sniffed. I did. I had to sit down.",
      fact: "In England the physicist Oliver Lodge pushed a needle into Leonora Piper’s hand during a trance, and recorded “not the slightest flinching.”",
      link: "https://open.spotify.com/show/64ww9guxLLeLLj0aD7bXne", linkText: "Hear the episode" }
  ];
  var me = document.currentScript, root = me ? me.src.replace(/assets\/weekly\.js.*$/, "") : "/", KEY = "pec-weekly";
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { return {}; } }
  function keep(f) { try { localStorage.setItem(KEY, JSON.stringify(f)); } catch (e) {} }
  function today() {
    var p = /[?&]scene-day=(\d{4}-\d{2}-\d{2})/.exec(location.search); if (p) return p[1];
    try { return new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date()); }
    catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  var out = FINDS.filter(function (f) { return f.from <= today(); });
  if (!out.length) return;

  var css = document.createElement("style");
  css.textContent =
    ".study .st-weekly{transform-origin:50% 100%}.study .st-weekly::before{content:'';position:absolute;inset:-10px -4px -12px}.specimen-card .sc-count a{color:#6b1f2a}.study .st-weekly.stirs{animation:wkRattle .9s ease-in-out}" +
    "@keyframes wkRattle{0%,100%{transform:none}12%,36%,60%{transform:rotate(-5deg)}24%,48%,72%{transform:rotate(4deg)}84%{transform:rotate(-2deg)}}" +
    "html.calm .study .st-weekly.stirs{animation:none}@media (prefers-reduced-motion:reduce){.study .st-weekly.stirs{animation:none}}" +
    ".wk-art{display:block;margin:0 auto .5rem;height:150px;width:auto}" +
    ".ledger .jar .wk-small{height:84px;width:auto;display:block;margin:0 auto}";
  document.head.appendChild(css);

  function card(f, fresh) {
    var old = document.querySelector(".specimen-card-wrap"); if (old) old.remove();
    var back = document.activeElement, w = document.createElement("div");
    w.className = "specimen-card-wrap"; w.setAttribute("role", "dialog"); w.setAttribute("aria-modal", "true"); w.setAttribute("aria-label", f.name);
    w.innerHTML = '<div class="specimen-card"><p class="sc-kicker">' + (fresh ? "It holds still at last" : "From your ledger") + "</p>" +
      '<img class="wk-art" alt="" src="' + root + f.art + '"><p class="sc-label">' + f.name + "</p>" +
      '<p class="sc-line">“' + f.line + '”<span class="sc-sig">P. P.</span></p><p class="sc-fact">' + f.fact + "</p>" +
      '<p class="sc-count">' + f.ep + '. <a href="' + f.link + '" target="_blank" rel="noopener">' + f.linkText + "</a></p>" +
      '<p class="sc-actions"><a href="' + root + 'ledger.html#weekly">Open the ledger</a><button type="button" class="sc-close">Put it back</button></p></div>';
    function esc(e) { if (e.key === "Escape") shut(); }
    function shut() { w.remove(); document.removeEventListener("keydown", esc); if (back && back.focus) back.focus(); }
    w.addEventListener("click", function (e) { if (e.target === w) shut(); });
    w.querySelector(".sc-close").addEventListener("click", shut); document.addEventListener("keydown", esc);
    document.body.appendChild(w); w.querySelector(".sc-close").focus();
  }

  function onDesk() {
    var study = document.querySelector(".study"); if (!study) return;
    out.forEach(function (f) {
      var b = document.createElement("button"); b.type = "button"; b.className = "st st-weekly"; b.setAttribute("aria-label", f.see);
      b.innerHTML = '<img alt="" draggable="false" src="' + root + f.art + '">';
      b.style.left = (f.x - f.w / 2) / 824 * 100 + "%"; b.style.bottom = (820 - f.y) / 820 * 100 + "%"; b.style.width = f.w / 824 * 100 + "%";
      function stir() { if (load()[f.id]) return; b.classList.remove("stirs"); void b.offsetWidth; b.classList.add("stirs"); }
      setTimeout(stir, 3500); setInterval(stir, 11000);
      b.addEventListener("click", function () {
        var got = load(), fresh = !got[f.id];
        if (fresh) { got[f.id] = Date.now(); keep(got); b.classList.remove("stirs"); try { var a = new Audio(root + "assets/audio/drawer.mp3"); a.volume = .5; a.play().catch(function () {}); } catch (e) {} }
        card(f, fresh);
      });
      study.appendChild(b);
    });
  }
  function inLedger() {
    var ten = document.getElementById("ledger"); if (!ten) return;
    var got = load(), h = document.createElement("div"); h.id = "weekly";
    h.innerHTML = '<h2>From the episodes</h2><p class="small">When you hear glass in an episode, listen to the very next line. It tells you where to look.</p><ol class="ledger"></ol>';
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

/* Petunia's Peculiarium: the games of the house (16 Dec 2026, Marie).
   - The Jar Hunt is always in play: the specimens behind the brass keyholes, tied to the episodes.
   - Keeping House (look after Petunia and Atticus, as people: she is undead with a body, not a ghost; he comes over) and The Works (assemble the Subject) are opt-in.
   - A tenancy agreement asks once, the first time you step into the study; you can change your mind at any time
     at the gaming table in the study. Choices are kept on this device in pec-games: { house, works, signed }.
   Other scripts ask PeculiariumGames.on('works') / on('house') before they show anything belonging to those games. */
(function () {
  "use strict";
  var Keep = window.PeculiariumKeep;   // the choices are saved through the shared keep (assets/keep.js), under pec-games
  function get() { return Keep.games.all(); }
  function pages(x) { var mine = false; try { mine = localStorage.getItem("pec-curator") === "1"; } catch (e) {} return x.book.filter(function (p) { return !p[2] || mine; }); }
  function on(game) { if (game === "jars") return true; return !!get()[game]; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  var GAMES = [
    { id: "jars", name: "The Jar Hunt", always: true, short: "Specimens hide behind little brass keyholes on the site and in the house. The clues are in the episodes and on each episode’s page.",
      book: [
        ["What it is", "Petunia keeps specimens, and she has hidden them. Each one sits behind a small brass keyhole somewhere on the site: on an episode page, in the study, in a room of the house."],
        ["Where the clues are", "Two places. Listen to the episode: Petunia mentions the object, and that is your first hint. Then read that episode’s page on this site: each episode page carries a handwritten note from her that hints at where its keyhole is, and the keyhole is usually on that page too. Other pages have notes of their own."],
        ["What you get", "Each find goes into your ledger with a card from Petunia: what it is, why she kept it, and one true fact from the story. Finds open things in the house: a drawer, a door, a line she would not have told you otherwise."],
        ["Why it’s here", "So that Petunia’s world is a place you can walk around in, and not only a voice in your ears. Everything you find comes from a real story on the show."],
        ["How long it takes", "As long as you like. New keyholes arrive with new episodes. Nothing is ever lost, and there is no hurry."]] },
    { id: "house", name: "Keeping House", short: "Meet the neighbours. Petunia is at home, Atticus comes over, and you look after them both. Gentle, no puzzles, nothing to lose.",
      book: [
        ["What it is", "Without it, the house is yours to wander: the bath runs, the range takes coal, the lamps light, and nobody is home but you. Keeping House brings the neighbours in. Petunia lives here. Atticus lives underground and comes over, often. You share the house with them."],
        ["How it plays", "Each of them wants a few things. Petunia: something to study, a tidy laboratory, and a wrong put right. Atticus: his rest, his dignity, and company. Every room and every object helps with some of those. A hot bath rests Atticus; a stoked range warms them both; the library feeds Petunia’s curiosity. Ask one of them to do something, or leave them be and watch what they choose."],
        ["The two of them", "When they meet in a room, they talk: sometimes they get on, sometimes they bicker. How they feel about each other, and about you, changes with how the house is kept."],
        ["What you get", "Two neighbours who know you. They’ll greet you, thank you, and now and then argue in front of you. Nobody can starve, and nothing goes wrong while you’re away."],
        ["Who it’s for", "Anyone who would rather potter than puzzle. Leave it off and the house still works and still talks to you; you just won’t meet the neighbours or see what they need."],
        ["Still being built", "The bathroom and kitchen work now. The neighbours move in next."],
        // (a third item of true would keep a page to Marie's devices; this one went out to everyone on 27 Dec)
        ["When a question takes hold", "Now and then Petunia gets hold of a question, or it gets hold of her. She’ll work for hours without food, rest or her potions, and you’ll see it on her. Telling her to stop does no good. But Vesalius wants his supper, and she has never once let him go without. Let him get on with it, and don’t feed him yourself. If he gives up asking, use the speaking tube in the hall."]] },
    { id: "works", name: "The Works", short: "Help Petunia assemble the Subject, one piece at a time, as the season goes on. Anatomical, and a little gruesome.",
      book: [
        ["What it is", "Petunia is building someone. Every specimen you find is also a numbered piece of him, marked with a little pencil skull. A crate in the study waits for the parts."],
        ["How it plays", "The frame comes from the Jar Hunt: ten specimens, ten pieces of skeleton. The organs come one at a time with the episodes. Your ledger keeps his chart, and it fills in as you go."],
        ["What you get", "The chart, Petunia’s notes on each piece, and, at the end of the season, whatever she has been building toward."],
        ["Fair warning", "It’s anatomy, drawn plainly. Hearts, lungs, a brain in a jar. If that isn’t for you, leave it off. You’ll still find the specimens; they just won’t be pieces of anyone."],
        ["How long it takes", "One season. Someone who listens each week and looks around a little will have him finished by the finale."]] }
  ];

  var css = document.createElement("style");
  css.textContent =
    ".pg-wrap{position:fixed;inset:0;z-index:9800;display:flex;align-items:center;justify-content:center;padding:1rem;background:rgba(10,6,4,.62);opacity:0;transition:opacity .35s}" +
    ".pg-wrap.on{opacity:1}" +
    ".pg-card{position:relative;max-width:34rem;width:100%;max-height:88vh;overflow:auto;background:#efe4c9 linear-gradient(#f3ead2,#e6d7b4);color:#2b1d12;border:1px solid #9c7b45;" +
      "box-shadow:0 12px 40px rgba(0,0,0,.6),inset 0 0 40px rgba(120,80,30,.18);border-radius:4px;padding:1.4rem 1.5rem 1.2rem;font-family:'IM Fell English',Georgia,serif;font-size:1.02rem;line-height:1.45}" +
    ".pg-card h2{margin:0 0 .2rem;font-size:1.45rem;text-align:center;letter-spacing:.02em;color:#2b1d12!important;background:none!important;border:0!important;padding:0!important;text-shadow:none!important}" +
    ".pg-card h2::before,.pg-card h2::after,.pg-card h3::before,.pg-card h3::after{display:none!important}" +
    ".pg-card .pg-sub{text-align:center;font-style:italic;margin:0 0 .9rem;color:#5a4128}" +
    ".pg-card h3{font-size:1.05rem;margin:1rem 0 .3rem;border-bottom:1px solid rgba(120,80,40,.35);padding-bottom:.15rem;color:#6e2a24!important;text-shadow:none!important;font-family:inherit}" +
    ".pg-card ol{margin:.2rem 0 .4rem 1.2rem;padding:0}.pg-card ol li{margin:.1rem 0}" +
    ".pg-game{display:flex;gap:.7rem;align-items:flex-start;padding:.55rem .2rem;border-bottom:1px dotted rgba(120,80,40,.35)}" +
    ".pg-game:last-child{border-bottom:0}" +
    ".pg-game input{margin-top:.3rem;width:1.15rem;height:1.15rem;accent-color:#6e2a24;flex:none}" +
    ".pg-card input[type=checkbox]{-webkit-appearance:none;appearance:none;width:1.2rem;height:1.2rem;flex:none;border:2px solid #6e4a20;border-radius:3px;background:#fffaf0;cursor:pointer;display:inline-grid;place-content:center;margin:.25rem 0 0}" +
    ".pg-card input[type=checkbox]:checked{background:#6e2a24;border-color:#6e2a24}" +
    ".pg-card input[type=checkbox]:checked::before{content:'';width:.65rem;height:.35rem;border:solid #fffaf0;border-width:0 0 3px 3px;transform:translateY(-.08rem) rotate(-45deg)}" +
    ".pg-game input:disabled{opacity:.75;cursor:default}.pg-game .pg-alw{display:block;font-size:.82rem;color:#6e2a24;margin:.05rem 0 .15rem}.pg-pre{font-style:italic;margin:.2rem 0 .3rem;color:#4a3420}" +
    ".pg-game b{display:block;font-size:1.05rem}.pg-game span{color:#4a3420}" +
    ".pg-btns{display:flex;flex-wrap:wrap;gap:.6rem;justify-content:center;margin-top:1.1rem}" +
    ".pg-btn{font:inherit;cursor:pointer;border:1px solid #6e4a20;background:linear-gradient(#d9b46a,#b08a3c);color:#2b1a08;padding:.45rem 1rem;border-radius:3px;box-shadow:0 2px 4px rgba(0,0,0,.35)}" +
    ".pg-btn.ghost{background:transparent;box-shadow:none;color:#5a4128}" +
    ".pg-btn:focus-visible,.pg-book:focus-visible,.pg-x:focus-visible{outline:2px solid #6e2a24;outline-offset:2px}" +
    ".pg-note{font-size:.86rem;font-style:italic;text-align:center;color:#5a4128;margin:.8rem 0 0}" +
    ".pg-sig{text-align:right;font-style:italic;margin:.4rem 0 0}" +
    ".pg-x{position:absolute;top:.4rem;right:.5rem;border:0;background:none;font:1.5rem/1 Georgia,serif;cursor:pointer;color:#5a4128;padding:.2rem .4rem}" +
    ".pg-books{display:grid;gap:.6rem;margin-top:.4rem}" +
    ".pg-row{display:flex;gap:.5rem;align-items:stretch}.pg-row .pg-book{flex:1}.pg-book em{display:block;margin-top:.3rem;font-size:.85em;color:#6e4a20;text-decoration:underline}" +
    ".pg-tick{flex:none;width:5.2rem;display:flex;flex-direction:column;gap:.35rem;align-items:center;justify-content:center;text-align:center;font-size:.85em;font-style:italic;border:1px dashed rgba(110,42,36,.5);border-radius:3px;padding:.4rem;cursor:pointer}" +
    ".pg-tick input{-webkit-appearance:none;appearance:none;width:1.5rem;height:1.5rem;border:2px solid #6e4a20;border-radius:3px;background:#fffaf0;cursor:pointer;display:grid;place-items:center;margin:0}" +
    ".pg-tick input:checked{background:#6e2a24;border-color:#6e2a24}.pg-tick input:checked::before{content:'';width:.75rem;height:.4rem;border:solid #fffaf0;border-width:0 0 3px 3px;transform:translateY(-.1rem) rotate(-45deg)}.pg-tick input:disabled{opacity:.75;cursor:default}" +
    ".pg-toggle input{-webkit-appearance:none;appearance:none;width:1.4rem;height:1.4rem;border:2px solid #6e4a20;border-radius:3px;background:#fffaf0;display:grid;place-items:center}.pg-toggle input:checked{background:#6e2a24}.pg-toggle input:checked::before{content:'';width:.7rem;height:.38rem;border:solid #fffaf0;border-width:0 0 3px 3px;transform:translateY(-.1rem) rotate(-45deg)}" +
    ".pg-book{display:flex;gap:.8rem;align-items:center;text-align:left;font:inherit;cursor:pointer;background:rgba(255,255,255,.35);border:1px solid rgba(120,80,40,.45);border-radius:3px;padding:.6rem .7rem;color:inherit}" +
    ".pg-book i{flex:none;width:1.6rem;height:2.2rem;border-radius:2px 4px 4px 2px;box-shadow:inset 3px 0 0 rgba(0,0,0,.25),0 1px 2px rgba(0,0,0,.4)}" +
    ".pg-book small{display:block;font-style:italic;color:#6e2a24}" +
    ".pg-toggle{display:flex;gap:.6rem;align-items:center;justify-content:center;margin:1rem 0 0;padding:.6rem;border:1px dashed rgba(110,42,36,.5);border-radius:3px}" +
    ".pg-toggle input{width:1.2rem;height:1.2rem;accent-color:#6e2a24}" +
    "@media(prefers-reduced-motion:reduce){.pg-wrap{transition:none}}";
  document.head.appendChild(css);

  var COLORS = { jars: "#3d5a6e", house: "#6e2a24", works: "#3e4a2a" };
  var open = null;
  function show(html, label) {
    close();
    var w = document.createElement("div"); w.className = "pg-wrap";
    w.innerHTML = '<div class="pg-card" role="dialog" aria-modal="true" aria-label="' + esc(label) + '"><button type="button" class="pg-x" aria-label="Close">×</button>' + html + "</div>";
    // keep the house from turning while you read
    ["pointerdown", "touchstart", "mousedown", "wheel", "keydown"].forEach(function (ev) { w.addEventListener(ev, function (e) { e.stopPropagation(); if (ev === "keydown" && e.key === "Escape") close(); }); });
    w.addEventListener("click", function (e) { if (e.target === w) close(); });
    w.querySelector(".pg-x").addEventListener("click", close);
    document.body.appendChild(w); open = w;
    requestAnimationFrame(function () { w.classList.add("on"); var c = w.querySelector(".pg-card"); c.scrollTop = 0; var f = w.querySelector(".pg-book, .pg-x"); if (f) f.focus({ preventScroll: true }); });
    return w;
  }
  function close() { if (open) { var w = open; open = null; w.classList.remove("on"); setTimeout(function () { w.remove(); }, 350); } }
  function changed() { try { document.dispatchEvent(new CustomEvent("pec-games", { detail: get() })); } catch (e) {} }

  /* ---------- the tenancy agreement (once; then any time at the gaming table) ---------- */
  var RULES = ["Rent is due Fridays, in coin or in curiosities.", "No specimens in the bathtub.", "Do not feed Vesalius, the cat, after midnight. He will tell you he hasn’t eaten. He has.", "Come in as late as you please. If something else comes in with you, it pays rent too."];
  function agreement(then) {
    var g = get();
    var rows = GAMES.map(function (x) {
      return '<label class="pg-game">' + (x.always ? '<input type="checkbox" checked disabled aria-describedby="pg-alw">' : '<input type="checkbox" name="' + x.id + '"' + (g[x.id] ? " checked" : "") + ">") +
        "<span><b>" + esc(x.name) + "</b>" + (x.always ? '<em class="pg-alw" id="pg-alw">Always available. Already ticked for you.</em>' : "") + esc(x.short) + "</span></label>";
    }).join("");
    var w = show("<h2>Tenancy Agreement</h2><p class=\"pg-sub\">Pickman House, Beacon Hill</p>" +
      "<p>Welcome, lodger. The proprietor asks two things of you: mind the house rules, and choose which of the house’s games you’d like to be part of.</p>" +
      "<p>You needn’t play anything. Take the key from the hook by the door and look around first; see how you feel. Some rooms stay locked until you’ve earned them, one way or another.</p>" +
      "<h3>The house rules, in short</h3><ol>" + RULES.map(function (r) { return "<li>" + esc(r) + "</li>"; }).join("") + "</ol>" +
      "<p class=\"pg-note\">The full rules hang framed in the hall.</p>" +
      "<h3>The games of the house</h3><p class=\"pg-pre\">Tick the games you’d like to take part in. The Jar Hunt is always on. To join the other two, tick their boxes yourself.</p>" + rows +
      '<div class="pg-btns"><button type="button" class="pg-btn" data-a="sign">Sign the book</button><button type="button" class="pg-btn ghost" data-a="later">Just look around for now</button></div>' +
      '<p class="pg-note">Change your mind any time: at the gaming table in the study, or from your ledger.</p><p class="pg-sig">P. Pickman, landlady</p>', "Tenancy agreement");
    w.querySelector('[data-a="sign"]').addEventListener("click", function () {
      var n = {}; Array.prototype.forEach.call(w.querySelectorAll("input"), function (i) { if (i.name) n[i.name] = i.checked; });   // the Jar Hunt's tick has no name: it is always on
      Keep.games.answer(n); n = get(); changed(); close(); if (then) then("signed", n);
    });
    w.querySelector('[data-a="later"]').addEventListener("click", function () { Keep.games.answer({ house: false, works: false }, true); changed(); close(); if (then) then("later"); });
  }

  /* ---------- the gaming table: one book per game ---------- */
  function table(startWith) {
    var g = get();
    if (startWith) return book(startWith);
    var w = show("<h2>Games of the House</h2><p class=\"pg-sub\">Three books on a baize table. Read any of them; take part in any you like.</p>" +
      '<div class="pg-books">' + GAMES.map(function (x) {
        var state = x.always ? "Always in play" : (g[x.id] ? "You’re taking part" : "Not taking part");
        // 16 Dec, Marie: tick to take part right here at the table, without opening the book
        var tick = x.always ? '<label class="pg-tick" title="Always in play"><input type="checkbox" checked disabled> Always on</label>'
                            : '<label class="pg-tick"><input type="checkbox" data-t="' + x.id + '"' + (g[x.id] ? " checked" : "") + "> Take part</label>";
        return '<div class="pg-row">' + tick + '<button type="button" class="pg-book" data-g="' + x.id + '"><i style="background:' + COLORS[x.id] + '"></i><span><b>' + esc(x.name) + "</b><small>" + state + "</small>" + esc(x.short) + "<em>Read the book</em></span></button></div>";
      }).join("") + "</div>" +
      '<p class="pg-note">You don’t have to play any of them. With the key from the hook by the door, the house is yours to look around. Whatever you choose, nothing you have found is ever lost.</p>', "Games of the House");
    Array.prototype.forEach.call(w.querySelectorAll(".pg-book"), function (b) { b.addEventListener("click", function () { book(b.getAttribute("data-g")); }); });
    Array.prototype.forEach.call(w.querySelectorAll("input[data-t]"), function (cb) { cb.addEventListener("change", function () {
      Keep.settings.set(cb.getAttribute("data-t"), cb.checked); changed();
      var sm = cb.closest(".pg-row").querySelector("small"); if (sm) sm.textContent = cb.checked ? "You’re taking part" : "Not taking part";
    }); });
  }
  function book(id) {
    var x = GAMES.filter(function (y) { return y.id === id; })[0]; if (!x) return;
    var g = get();
    var w = show("<h2>" + esc(x.name) + "</h2><p class=\"pg-sub\">" + esc(x.short) + "</p>" +
      pages(x).map(function (p) { return "<h3>" + esc(p[0]) + "</h3><p>" + esc(p[1]) + "</p>"; }).join("") +
      (x.always ? '<p class="pg-toggle">Always in play. Nothing to sign.</p>'
                : '<label class="pg-toggle"><input type="checkbox"' + (g[id] ? " checked" : "") + "> Count me in for " + esc(x.name) + "</label>") +
      '<div class="pg-btns"><button type="button" class="pg-btn ghost" data-a="back">Back to the table</button></div>', x.name);
    var cb = w.querySelector(".pg-toggle input");
    if (cb) cb.addEventListener("change", function () { Keep.settings.set(id, cb.checked); changed(); });
    w.querySelector('[data-a="back"]').addEventListener("click", function () { table(); });
  }

  /* ---------- the Subject's pieces, for people who found some before The Works became opt-in ---------- */
  function movedNote() {
    if (on("works")) return;
    var had = false; try { had = localStorage.getItem("pec-subject-told") === "1" || Keep.finds.count("organs") > 0; } catch (e) {}
    if (!had) return;
    try { if (localStorage.getItem("pec-works-moved-told") === "1") return; localStorage.setItem("pec-works-moved-told", "1"); } catch (e) { return; }
    var w = show("<h2>Something has moved</h2><p class=\"pg-sub\">A note in Petunia’s hand</p>" +
      "<p>The little skull marks and the chart of the Subject you started are now part of a game of their own: The Works. To keep them, join it at Games of the House.</p>" +
      "<p>Nothing you found is lost. Every specimen is still in your ledger, and the pieces come back the moment you join.</p>" +
      '<div class="pg-btns"><button type="button" class="pg-btn" data-a="works">Read about The Works</button><button type="button" class="pg-btn ghost" data-a="no">Not now</button></div>', "Something has moved");
    w.querySelector('[data-a="works"]').addEventListener("click", function () { book("works"); });
    w.querySelector('[data-a="no"]').addEventListener("click", close);
  }
  function ledgerLink() {
    var main = document.querySelector("main.ledger-page"); if (!main || document.getElementById("pg-ledger")) return;
    var g = get(), parts = GAMES.map(function (x) { return x.always || g[x.id] ? x.name : null; }).filter(Boolean);
    var p = document.createElement("p"); p.id = "pg-ledger"; p.className = "pg-ledger";
    p.innerHTML = '<button type="button" class="pg-btn">Games of the House</button> <span>You’re taking part in ' + esc(parts.join(", ").replace(/, ([^,]*)$/, " and $1")) + ".</span>";
    var h = main.querySelector("h1"); if (h && h.nextSibling) main.insertBefore(p, h.nextSibling); else main.insertBefore(p, main.firstChild);
    p.querySelector("button").addEventListener("click", function () { table(); });
  }
  css.textContent += ".pg-ledger{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center;margin:.6rem 0 1rem;font-style:italic}.pg-ledger .pg-btn{font-style:normal}";
  document.addEventListener("pec-games", function () { var l = document.getElementById("pg-ledger"); if (l) { l.remove(); ledgerLink(); } });
  /* ---------- Marie's "View as visitor" (backstage): set her things aside, browse as a stranger, put them back ---------- */
  var SNAP = "pecpreview-snapshot", FLAG = "pecpreview-on";
  function pecKeys() { var k = []; for (var i = 0; i < localStorage.length; i++) { var n = localStorage.key(i); if (/^pec-/.test(n) && n !== "pec-access") k.push(n); } return k; }
  function rootUrl(page) { var me = document.querySelector('script[src*="assets/games.js"]'); var r = me ? me.src.replace(/assets\/games\.js.*$/, "") : "/"; return r + (page || ""); }
  function startPreview() {
    try {
      // already viewing as a visitor: her things are safely put by. Doing it again would put the visitor's things there instead (24 Dec)
      if (localStorage.getItem(FLAG) === "1" && localStorage.getItem(SNAP)) { location.href = rootUrl("index.html"); return; }
      var snap = {}; pecKeys().forEach(function (k) { snap[k] = localStorage.getItem(k); });
      localStorage.setItem(SNAP, JSON.stringify(snap)); localStorage.setItem(FLAG, "1");
      pecKeys().forEach(function (k) { localStorage.removeItem(k); }); sessionStorage.clear();
    } catch (e) { return; }
    location.href = rootUrl("index.html");
  }
  function freshVisitor() { try { pecKeys().forEach(function (k) { localStorage.removeItem(k); }); sessionStorage.clear(); } catch (e) {} location.href = rootUrl("index.html"); }
  function endPreview() {
    try {
      var snap = JSON.parse(localStorage.getItem(SNAP) || "null");
      if (!snap) { localStorage.removeItem(FLAG); location.href = rootUrl("backstage-7q2x.html"); return; }   // nothing put by: clear nothing
      pecKeys().forEach(function (k) { localStorage.removeItem(k); });
      for (var k in snap) if (snap.hasOwnProperty(k)) localStorage.setItem(k, snap[k]);
      localStorage.removeItem(SNAP); localStorage.removeItem(FLAG); sessionStorage.clear();
    } catch (e) {}
    location.href = rootUrl("backstage-7q2x.html");
  }
  function previewTab() {
    var on = false; try { on = localStorage.getItem(FLAG) === "1"; } catch (e) {}
    if (!on || document.getElementById("pg-preview")) return;
    var t = document.createElement("div"); t.id = "pg-preview";
    t.innerHTML = '<span>Viewing as a visitor</span><button type="button" data-a="fresh">Start over</button><button type="button" data-a="back">Back to curator view</button>';
    ["pointerdown", "touchstart", "mousedown"].forEach(function (ev) { t.addEventListener(ev, function (e) { e.stopPropagation(); }); });
    t.querySelector('[data-a="fresh"]').addEventListener("click", freshVisitor);
    t.querySelector('[data-a="back"]').addEventListener("click", endPreview);
    document.body.appendChild(t);
  }
  css.textContent += "#pg-preview{position:fixed;left:50%;bottom:.6rem;transform:translateX(-50%);z-index:9900;display:flex;gap:.5rem;align-items:center;flex-wrap:wrap;justify-content:center;" +
    "background:rgba(30,18,10,.92);color:#f0e2c0;border:1px solid #c9a24f;border-radius:999px;padding:.35rem .5rem .35rem .9rem;font:italic .9rem/1.2 'IM Fell English',Georgia,serif;box-shadow:0 4px 14px rgba(0,0,0,.5)}" +
    "#pg-preview button{font:inherit;font-style:normal;cursor:pointer;border:1px solid #c9a24f;background:#3a2514;color:#f0e2c0;border-radius:999px;padding:.25rem .7rem}" +
    "#pg-preview button[data-a=back]{background:linear-gradient(#d9b46a,#b08a3c);color:#2b1a08}";
  // Keeping House (27 Dec): the neighbours move about. Opened to visitors 27 Dec (Marie): anyone who ticked Keeping House fetches it;
  // on Marie's devices always, for the backstage panel. Ticking it later loads it then
  var fetched = false;
  function neighbours() {
    var mine = false; try { mine = localStorage.getItem("pec-curator") === "1"; } catch (e) {}
    if (fetched || !(mine || on("house")) || !(document.getElementById("keeping-house") || document.querySelector(".study"))) return;
    fetched = true; var k = document.createElement("script"); k.src = rootUrl("assets/keeping.js?v=6"); document.head.appendChild(k);
  }
  document.addEventListener("pec-games", neighbours);
  function boot() {
    neighbours();
    ledgerLink(); setTimeout(movedNote, 2500); previewTab();
    var b = document.getElementById("bs-visitor"); if (b) b.addEventListener("click", startPreview);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot); else boot();

  window.PeculiariumGames = { books: GAMES, pages: pages, on: on, get: get, signed: function () { return !!get().signed; }, agreement: agreement, table: table, book: book, close: close, show: show, esc: esc };
})();

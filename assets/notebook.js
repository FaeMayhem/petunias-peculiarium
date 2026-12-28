/* Petunia's Peculiarium: the lodger's notebook (Marie, 27 Dec 2026). A small book you always have on you, on every page and in every
   room: what you have found, what is still out there, and the rules of the games, so nobody has to go to the ledger or the gaming table.
   - It saves nothing of its own. Finds, rank and choices come from the shared keep (assets/keep.js), so it always agrees with the ledger.
   - Missing things show the ledger's own hint, or the episode they arrive with. Never the exact spot.
   - A game you haven't joined isn't mentioned (Marie, 16 Dec: opted out means invisible).
   - The rules are written once, in GAMES in games.js. The gaming table and this notebook both read them there.
   Loaded by curios.js, after games.js and subject.js. On the 3D pages curios.js brings only this.
   - The keys, one with each rank, lie in a hollow cut in the back pages (Marie, 27 Dec). Which doors: KEYS in keep.js. */
(function () {
  "use strict";
  if (window.PeculiariumNotebook) return;
  var me = document.currentScript, root = me ? me.src.replace(/assets\/notebook\.js.*$/, "") : "/", K = window.PeculiariumKeep;
  if (!K) return;
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  function n(x, one, many) { return x + " " + (x === 1 ? one : many); }
  function cap(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

  var css = document.createElement("style");
  css.textContent =
    ".nb-btn{position:fixed;left:12px;bottom:64px;z-index:30;width:44px;height:44px;padding:0;border-radius:50%;border:1px solid var(--brass-dim,#7a5a2a);background:rgba(17,22,20,.92);cursor:pointer;display:grid;place-items:center}" +
    ".nb-btn svg{width:26px;height:26px}.nb-btn:focus-visible{outline:2px dashed #c9a063;outline-offset:2px}" +
    // in the house it lies between “Step out” and Settings; the house stands above everything else on the page
    "body.in-house .nb-btn{z-index:9100;left:126px;top:max(6px,env(safe-area-inset-top));bottom:auto}html.embed .nb-btn{display:none}html.board-page .nb-btn{left:10px;bottom:56px;width:40px;height:40px;opacity:.75}" +
    ".nb-wrap{position:fixed;inset:0;z-index:9850;display:flex;align-items:center;justify-content:center;padding:.8rem;background:rgba(10,6,4,.62)}" +
    ".nb-book{position:relative;display:flex;flex-direction:column;width:100%;max-width:32rem;height:min(88vh,46rem);height:min(88dvh,46rem);box-sizing:border-box;background:#f3ead2 linear-gradient(90deg,#d9c79c 0,#efe4c9 1.4rem,#f3ead2 100%);color:#2b1d12;border:1px solid #6e4a20;border-left:.7rem solid #4a1f28;border-radius:4px 8px 8px 4px;" +
      "box-shadow:0 12px 40px rgba(0,0,0,.6);font-family:'IM Fell English',Georgia,serif;font-size:1.05rem;line-height:1.45}" +
    ".nb-book h2,.nb-book h3{color:#2b1d12!important;background:none!important;border:0!important;text-shadow:none!important;padding:0!important;font-family:inherit}.nb-book h2::before,.nb-book h2::after,.nb-book h3::before,.nb-book h3::after{display:none!important}" +
    ".nb-top{padding:.8rem 3.2rem 0 1.6rem}.nb-book h2{margin:0;font-size:1.4rem;text-align:left}.nb-rank{margin:.1rem 0 .5rem;font-style:italic;color:#5a4128}" +
    ".nb-x{position:absolute;top:.3rem;right:.3rem;width:44px;height:44px;border:0;background:none;font:1.6rem/1 Georgia,serif;color:#5a4128;cursor:pointer}" +
    ".nb-tabs{display:flex;gap:.3rem;padding:0 1rem 0 1.6rem;border-bottom:1px solid #9c7b45}.nb-tabs button{flex:1;min-height:44px;font:inherit;font-size:1rem;color:#4a3420;background:rgba(120,80,40,.12);border:1px solid #9c7b45;border-bottom:0;border-radius:6px 6px 0 0;cursor:pointer;padding:0 .3rem}" +
    ".nb-tabs button[aria-selected=true]{background:#6e2a24;color:#fff3d6;border-color:#6e2a24}" +
    ".nb-page{flex:1;overflow:auto;overscroll-behavior:contain;padding:.7rem 1.2rem 1.4rem 1.6rem}.nb-page:focus{outline:none}.nb-page h3{margin:1.1rem 0 .2rem;font-size:1.15rem;color:#6e2a24!important}.nb-page h3:first-child{margin-top:.2rem}.nb-page p{margin:.3rem 0 .6rem}" +
    ".nb-page a{color:#6e2a24}.nb-page ul{list-style:none;margin:0;padding:0}.nb-page li{padding:.45rem 0;border-bottom:1px dotted rgba(120,80,40,.5)}.nb-page li b{font-weight:600}.nb-page li span{display:block;color:#4a3420}.nb-page li em{color:#4a3420}" +
    ".nb-page summary{cursor:pointer;min-height:1.6rem}.nb-page details p{margin:.3rem 0 .2rem}" +
    ".nb-page .nb-go{display:block;width:100%;min-height:48px;margin:.5rem 0;padding:.5rem .8rem;text-align:left;font:inherit;color:inherit;background:rgba(255,255,255,.45);border:1px solid rgba(120,80,40,.55);border-radius:3px;cursor:pointer}.nb-page .nb-go span{display:block;font-size:.95rem;color:#4a3420}" +
    // the hollow: a hole cut through the last pages, with the keys lying in it
    ".nb-hollow{margin:.8rem 0;padding:.5rem .9rem;border-radius:5px;background:#24150d;color:#f0e2c0;border:1px solid #8d7648;box-shadow:inset 0 6px 16px #000,inset 0 -2px 6px rgba(0,0,0,.7),0 0 0 3px #e3d5b0,0 0 0 4px #b49a68,0 0 0 7px #e9dcb9,0 0 0 8px #b49a68}" +
    ".nb-page .nb-hollow li{display:flex;gap:.9rem;align-items:center;min-height:58px;border-color:rgba(201,160,99,.3)}.nb-page .nb-hollow li:last-child{border:0}.nb-page .nb-hollow li span{color:#cdbb94}.nb-hollow svg{flex:none;width:58px;height:22px}.nb-hollow .no svg{opacity:.3}.nb-hollow .no b{font-weight:400;color:#bfae88}" +
    ".nb-book button:focus-visible,.nb-book a:focus-visible,.nb-book summary:focus-visible{outline:2px solid #6e2a24;outline-offset:2px}";
  document.head.appendChild(css);

  var place = me && me.getAttribute("data-place");
  var btn = document.createElement("button"); if (place) btn.style.cssText = "left:auto;bottom:auto;" + place; btn.type = "button"; btn.className = "nb-btn"; btn.setAttribute("aria-label", "Your notebook: what you’ve found, what’s still out there, and the rules"); btn.setAttribute("aria-haspopup", "dialog");
  btn.innerHTML = '<svg viewBox="0 0 26 26" aria-hidden="true"><rect x="5" y="3" width="16" height="20" rx="1.8" fill="#6e2a24" stroke="#c9a063"/><path d="M8.5 3v20" stroke="#3a1210" stroke-width="1.6"/><rect x="11" y="7" width="7.5" height="5" rx=".6" fill="#efe4c9"/><path d="M12.3 9h5M12.3 10.6h3.4" stroke="#6e4a20" stroke-width=".8"/><path d="M16.5 23v-4.5l1.3 1.2 1.3-1.2V23" fill="#c9a063"/></svg>';

  /* ---------- the pages ---------- */
  function joined() { var G = window.PeculiariumGames; return G && G.books ? G.books.filter(function (g) { return g.always || G.on(g.id); }) : []; }
  function list(rows) { return "<ul>" + rows.join("") + "</ul>"; }
  function thing(name, from, line) { return "<li><details><summary><b>" + esc(name) + "</b></summary>" + (line ? "<p>“" + line + "”</p>" : "") + (from ? "<span>" + from + "</span>" : "") + "</details></li>"; }
  function lists() {
    var C = window.PeculiariumCurios, W = window.PeculiariumWeekly, S = window.PeculiariumSubject, V = (window.PeculiariumWonders || {}).visitors || [];
    var sp = K.finds.all("specimens"), we = K.finds.all("weekly"), vi = K.finds.all("visitors"), or = K.finds.all("organs"), have = "", want = "";
    // the ten, and the visiting ones
    var all = C ? C.specimens : [], got = all.filter(function (s) { return sp[s.id]; }), left = all.filter(function (s) { return !sp[s.id]; }), months = Object.keys(vi).sort();
    if (got.length || months.length) have += "<h3>The Jar Hunt</h3><p>" + got.length + " of " + all.length + " specimens" + (months.length ? ", and " + n(months.length, "visiting specimen", "visiting specimens") : "") + ".</p>" +
      list(got.map(function (s) { return thing(s.label, "From " + s.ep + ".", s.line); }).concat(months.map(function (m) { return thing(String(vi[m]), "A visiting specimen, " + m + ".", ""); })));
    var bos = {}; new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(new Date()).forEach(function (p) { bos[p.type] = p.value; });
    var caller = +bos.day <= 7 && !vi[bos.year + "-" + bos.month] ? V.filter(function (x) { return x.m === +bos.month && x.riddle; })[0] : null;
    want += "<h3>The Jar Hunt</h3>" + (left.length ? "<p>Each one hides behind a small brass keyhole.</p>" + list(left.map(function (s) { return "<li><b>Somewhere " + (/^the /.test(s.ep) ? "on" : "in") + " <a href=\"" + root + s.page + '">' + esc(s.ep) + "</a></b><span>" + s.hint + "</span></li>"; })) : "<p>You have all ten.</p>") +
      (caller ? list(["<li><b>Something is visiting this week</b><span>" + caller.riddle + " It leaves on the 8th.</span></li>"]) : "");
    // one with each episode
    if (W) {
      var out = W.finds.filter(function (f) { return f.from <= W.today; }), mine = out.filter(function (f) { return we[f.id]; }), rest = out.filter(function (f) { return !we[f.id]; }), next = W.finds.filter(function (f) { return f.from > W.today; })[0];
      if (mine.length) have += "<h3>From the episodes</h3>" + list(mine.map(function (f) { return thing(f.name, f.ep + ".", f.line); }));
      want += "<h3>From the episodes</h3>" + list(rest.map(function (f) { return "<li><b>" + f.ep + "</b><span>" + f.hint + "</span></li>"; })
        .concat(next ? ["<li><b>Something arrives with Episode " + next.no + "</b><span>" + new Date(next.from + "T12:00:00Z").toLocaleDateString("en-US", { month: "long", day: "numeric", timeZone: "UTC" }) + ".</span></li>"] : [])) + (rest.length || next ? "" : "<p>You have everything the episodes have left so far.</p>");
    }
    // the Subject, only for those who joined The Works. The frame is the same ten specimens
    if (S && S.on()) {
      var bones = S.frame.filter(function (b) { return sp[b[0]]; }).sort(function (a, b) { return a[1] - b[1]; }), organs = Object.keys(or).filter(function (k) { return or[k]; });
      if (bones.length || organs.length) have += "<h3>The Works</h3><p>" + (bones.length + organs.length) + ' of 23 pieces. <a href="' + root + 'ledger.html#subject">See his chart</a></p>' +
        list(bones.map(function (b) { return "<li><b>No. " + b[1] + "</b> " + b[2] + "</li>"; }).concat(organs.map(function (o) { return "<li><b>" + cap(S.names[o] || o) + "</b></li>"; })));
      want += "<h3>The Works</h3>" + list([].concat(bones.length < 10 ? ["<li><b>" + n(10 - bones.length, "bone", "bones") + "</b><span>Behind the brass keyholes above.</span></li>"] : [],
        ["<li><b>The organs</b><span>They arrive with the episodes, a jar at a time.</span></li>", "<li><b>The coat</b><span>Arrives with the finale, April 11.</span></li>"]));
    }
    // Atticus's notes, kept so you can look back at them. Marie's devices only, like the rest of Keeping House for now (keeping.js)
    // and her pages: what she found while a question had her, if you brought her back (27 Dec)
    var kept = null, pages = null; try { if (localStorage.getItem("pec-curator") === "1" && K.settings.get("house")) { var kh = JSON.parse(localStorage.getItem("pec-keeping") || "{}") || {}; kept = kh.notes; pages = kh.pages; } } catch (e) {}
    if (kept || pages) have += "<h3>Keeping House</h3>" + list(Object.keys(pages || {}).map(function (q) { return "<li><b>A page of Petunia’s notes</b><span>On " + esc(q) + ": “" + esc(String(pages[q])) + "”</span></li>"; })
      .concat(Object.keys(kept || {}).map(function (k) { return "<li><b>A note from Atticus</b><span>“" + esc(String(kept[k])) + "”</span></li>"; })));
    return { have: have || "<p>Nothing yet. The hints are on the next page.</p>", want: want };
  }
  var TABS = [["have", "Found"], ["want", "To find"], ["rules", "Rules"], ["keys", "Keys"]], wrap = null, tab = null, book = null, back = null;
  function pocket() {
    var ks = K.keys(), held = ks.filter(function (k) { return k.held; }).length;
    return "<p>Somebody has cut a hollow in the last pages. " + (held ? "Your keys are in it." : "It’s empty, for now.") + '</p><div class="nb-hollow"><ul>' + ks.map(function (k) {
      var c = k.held ? "#d9b36c" : "#8d7648";
      return '<li class="' + (k.held ? "yes" : "no") + '"><svg viewBox="0 0 64 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="' + c + '" stroke-width="4"/><path d="M21 12h36v5h-5v-3h-4v4h-5v-4h-4" fill="none" stroke="' + c + '" stroke-width="4" stroke-linejoin="round"/></svg>' +
        (k.held ? "<div><b>" + esc(k.name) + "</b><span>From when you became " + (/^[AEIOU]/.test(k.rank) ? "an " : "a ") + esc(k.rank) + ".</span></div>" : "<div><b>A key-shaped space</b><span>Comes with the rank of " + esc(k.rank) + ".</span></div>") + "</li>"; }).join("") + "</ul></div>";
  }
  function rules() {
    var g = book && joined().filter(function (x) { return x.id === book; })[0];
    if (g) return '<button type="button" class="nb-go" data-rules="">← All the rules</button><h3>' + esc(g.name) + "</h3>" + window.PeculiariumGames.pages(g).map(function (p) { return "<h3>" + esc(p[0]) + "</h3><p>" + esc(p[1]) + "</p>"; }).join("");
    return "<p>One page for each game you’re playing.</p>" + joined().map(function (x) { return '<button type="button" class="nb-go" data-rules="' + x.id + '"><b>' + esc(x.name) + "</b><span>" + esc(x.short) + "</span></button>"; }).join("") +
      '<h3>Change your games</h3><button type="button" class="nb-go" data-table="1"><b>Games of the House</b><span>Join or leave a game. Nothing you’ve found is ever lost.</span></button>';
  }
  function draw(keepPlace) {
    if (!wrap) return;
    var r = K.rank(), page = wrap.querySelector(".nb-page"), at = page.scrollTop, inside = page.contains(document.activeElement);
    wrap.querySelector(".nb-rank").textContent = r.name + (r.more ? ": " + n(r.more, "mark", "marks") + " to " + r.next : r.next ? ": " + r.next + " comes with the finale, April 11" : "");
    wrap.querySelectorAll(".nb-tabs button").forEach(function (b) { var on = b.dataset.tab === tab; b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; if (on) page.setAttribute("aria-labelledby", b.id); });
    page.innerHTML = tab === "rules" ? rules() : tab === "keys" ? pocket() : lists()[tab]; page.scrollTop = keepPlace ? at : 0;
    if (inside) page.focus({ preventScroll: true });   // whatever had the focus has just been redrawn
  }
  function shut() { if (!wrap) return; wrap.remove(); wrap = null; btn.setAttribute("aria-expanded", "false"); if (back && back.isConnected) back.focus({ preventScroll: true }); }
  // the episode finds are listed in weekly.js, which only the front page and the ledger load for themselves
  var asked = false;
  function weekly() { if (window.PeculiariumWeekly || asked) return; asked = true; var s = document.createElement("script"); s.src = root + "assets/weekly.js?v=6"; s.onload = function () { draw(true); }; document.head.appendChild(s); }
  function open(which, game) {
    shut(); weekly(); back = document.activeElement;
    tab = which || (["specimens", "weekly", "visitors"].some(function (k) { return K.finds.count(k); }) ? "have" : "want"); book = game || null;
    wrap = document.createElement("div"); wrap.className = "nb-wrap";
    wrap.innerHTML = '<div class="nb-book" role="dialog" aria-modal="true" aria-labelledby="nb-h"><div class="nb-top"><h2 id="nb-h">Your notebook</h2><p class="nb-rank"></p></div><div class="nb-tabs" role="tablist">' +
      TABS.map(function (t) { return '<button type="button" role="tab" id="nb-t-' + t[0] + '" aria-controls="nb-page" data-tab="' + t[0] + '">' + t[1] + "</button>"; }).join("") + '</div><div class="nb-page" id="nb-page" role="tabpanel" tabindex="0"></div><button type="button" class="nb-x" aria-label="Close the notebook">×</button></div>';
    // nothing in here should turn the room behind it, or set the ghosts chasing
    ["pointerdown", "touchstart", "mousedown", "wheel"].forEach(function (ev) { wrap.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
    wrap.addEventListener("keydown", function (e) {
      e.stopPropagation();
      if (e.key === "Escape") return shut();
      var i = TABS.map(function (t) { return t[0]; }).indexOf(tab);
      if (e.target.getAttribute("role") === "tab" && (e.key === "ArrowRight" || e.key === "ArrowLeft")) { e.preventDefault(); turn(TABS[(i + (e.key === "ArrowRight" ? 1 : TABS.length - 1)) % TABS.length][0]); return; }
      if (e.key !== "Tab") return;   // the focus stays in the book
      var f = [].filter.call(wrap.querySelectorAll("button, a, summary, .nb-page"), function (x) { return x.tabIndex >= 0; }), a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); } else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    });
    function turn(t) { tab = t; book = null; draw(); wrap.querySelector('[data-tab="' + t + '"]').focus(); }
    wrap.addEventListener("click", function (e) {
      e.stopPropagation();
      if (e.target === wrap || e.target.closest(".nb-x")) return shut();
      var t = e.target.closest("[data-tab]"), r = e.target.closest("[data-rules]");
      if (t) return turn(t.dataset.tab);
      if (r) { book = r.dataset.rules || null; draw(); wrap.querySelector(".nb-page").focus({ preventScroll: true }); return; }
      if (e.target.closest("[data-table]")) { shut(); window.PeculiariumGames.table(); }
    });
    document.body.appendChild(wrap); btn.setAttribute("aria-expanded", "true"); draw(); wrap.querySelector('[aria-selected="true"]').focus({ preventScroll: true });
  }
  ["pointerdown", "touchstart", "mousedown"].forEach(function (ev) { btn.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
  btn.addEventListener("click", function (e) { e.stopPropagation(); if (wrap) shut(); else open(); });
  K.on(function () { draw(true); }); document.addEventListener("pec-games", function () { draw(true); });
  function put() { document.body.appendChild(btn); }
  if (document.body) put(); else document.addEventListener("DOMContentLoaded", put);
  window.PeculiariumNotebook = { open: open, close: shut };
})();

/* Petunia's Peculiarium: hidden specimens and other curiosities.
   - Nine specimens hide behind small brass keyholes around the site.
     Each page also carries a handwritten hint in Petunia's hand.
   - Finds are kept on this device. The ledger (ledger.html) shows them.
   - Find all nine: a secret sticker, a collector's wax seal for notes,
     and the key to the locked drawer.
   - Tap the jar ghost three times and it gets out.
   - After midnight in Boston the cabinet changes. */
(function () {
  "use strict";
  var me = document.currentScript;
  var root = me ? me.src.replace(/assets\/curios\.js.*$/, "") : "/";
  // a 3D page asks only for the notebook, with data-notebook-only on this script's tag: the list of specimens, and none of the ghosts,
  // keyholes and hints that belong on ordinary pages. Its value places the notebook, e.g. "right:12px;top:64px"
  var ONLY = me && me.hasAttribute("data-notebook-only");
  // the Subject (body game): marks on cards, the chart in the ledger
  // the games of the house (which ones you've opted into) load first; the Subject asks them before showing anything
  (function () {
    var gj = document.createElement("script"); gj.src = root + "assets/games.js?v=14"; gj.async = false; document.head.appendChild(gj);
    var sj = document.createElement("script"); sj.src = root + "assets/subject.js?v=7"; sj.async = false; document.head.appendChild(sj);
    var nj = document.createElement("script"); nj.src = root + "assets/notebook.js?v=4"; nj.async = false; if (ONLY) nj.setAttribute("data-place", me.getAttribute("data-notebook-only")); document.head.appendChild(nj);   // the lodger's notebook, on every page
    if (ONLY) return;
    var bj = document.createElement("script"); bj.src = root + "assets/shelves.js?v=7"; bj.async = false; document.head.appendChild(bj);
    var mj = document.createElement("script"); mj.src = root + "assets/motion.js?v=1"; mj.async = true; document.head.appendChild(mj);
  })();
  var html = document.documentElement;

  var SPECIMENS = [
    { id: "cabinet-key", page: "index.html", where: "h2:Season 1", nohint: true,
      label: "The key to the cabinet", ep: "the front page",
      hint: "The first keyhole is on the front page, beside Season 1.",
      line: "Ah. You found the key to the cabinet itself. Now the real looking begins. Mind the jars.",
      fact: "Every episode page lists its sources, so you can check Petunia's work for yourself." },
    { id: "splinter", page: "episodes/ep01-forty-feet-down.html", where: "lastfig",
      label: "A splinter of Pickwick floor", ep: "Episode 1",
      hint: "Something fell forty feet. Look under the last photograph.",
      line: "Forty-four dead, twelve men indicted, and not one convicted. I kept the splinter because somebody ought to keep... Something.",
      fact: "The civil suits asked for about $6.1 million. They were settled, all of them together, for $40,000." },
    { id: "notebook", page: "episodes/ep01-footnotes-pickwick.html", where: "h2:Sources",
      label: "A policeman's notebook", ep: "Pickwick Footnotes",
      hint: "The officer was chasing a thief. His trail ends where the sources begin.",
      line: "He went in after a jewel thief, and the floor came down on both of them. Marie has the rest. She always does.",
      fact: "A police officer was inside the Pickwick Club tracking a jewel thief when the building collapsed." },
    { id: "spiders", page: "episodes/bonus-spider-diary.html", where: "h2:Visit",
      label: "Spiders in a pillbox", ep: "The Spider Diary",
      hint: "Mr. Adams found his in the linen. Mine are tucked in with the visiting hours.",
      line: "He found them in his linen, took a warm bath, and went to the office. I would have kept a few. For... Study.",
      fact: "John Quincy Adams kept his diary for more than sixty years. The Massachusetts Historical Society holds it, and it is free to read online." },
    { id: "lantern", page: "episodes/ep02-lady-in-black.html", where: "h2:Record and legend",
      label: "A sentry's lantern", ep: "Episode 2",
      hint: "A white shape passed the sentry twice. Look where the record meets the legend.",
      line: "He saw a white shape pass him twice and never called out. Very sensible. Ghosts so rarely know the password.",
      fact: "A sentinel near the Fort Warren graveyard reported a white form passing him twice, and admitted he did not challenge it for fear it was a ghost." },
    { id: "orange-oil", page: "episodes/ep03-ether-dome.html", where: "h2:Visit",
      label: "A phial of orange oil", ep: "Episode 3",
      hint: "Follow your nose to the place you can still visit.",
      line: "Mr. Morton scented his ether with orange oil so nobody would guess what was in the globe. I would have guessed. I would have... Sniffed.",
      fact: "Morton called his secret preparation \"Letheon\" and disguised the smell of the ether with orange oil." },
    { id: "teeth", page: "episodes/ep04-turkey-for-mr-littlefield.html", where: "h2:Read the trial for yourself",
      label: "A set of false teeth", ep: "Episode 4",
      hint: "The evidence went to court. So should you.",
      line: "The dentist who made them knew them again among the furnace ashes. Teeth are terribly loyal.",
      fact: "Dr. Parkman's false teeth were the first dental evidence offered in an American murder trial." },
    { id: "broom", page: "episodes/bonus-padihershef.html", where: "h2:Visit",
      label: "A broom handle", ep: "Padihershef",
      hint: "He stood in a corner of the operating theater for years. Find where you can visit him.",
      line: "When they scanned him in 2013 they found a broom handle holding him together. I have used worse.",
      fact: "A CT scan of Padihershef in 2013 found a broom handle inside the mummy, put there long ago to hold him upright." },
    { id: "dime", page: "episodes/ep05-worth-his-weight-in-dimes.html", where: "lastfig",
      label: "A worn dime", ep: "Episode 5",
      hint: "Ten cents gets you in. Look beside Mr. Barnum.",
      line: "Ten cents at the door, and Mr. Barnum paid Mr. Sprague eighty dollars a week. Which tells you who the attraction was.",
      fact: "P. T. Barnum hired Isaac W. Sprague in 1866 at eighty dollars a week. Sprague got out of the fire that burned Barnum's American Museum in 1868." },
    { id: "spectacles", page: "petunia.html", where: "figcap",
      label: "Petunia's amber spectacles", ep: "Meet Petunia",
      hint: "I've mislaid my spectacles. They were right under my portrait.",
      line: "You found my spare pair. I shall want them back. Eventually.",
      fact: "Petunia wears amber lenses. She says the lamplight is kinder through them." }
  ];

  // Petunia's whispers: one secret revealed for every two specimens found
  var WHISPERS = [
    { at: 2, text: "Tap the ghost in my jar three times, quickly. He has been waiting to get out." },
    { at: 3, text: "Take this little brass bell. Ring it, and one of us will keep you company while you look. We are very nosy." },
    { at: 4, text: "Come back after midnight, Boston time. The cabinet is not the same in the small hours." },
    { at: 5, text: "My ghost in the jar feels the Boston weather. Look in on it on a cold day, or a wet one. On the front page, I'll tell you what it's feeling." },
    { at: 6, text: "On the Music page, listen when you first touch the screen. The record cabinet does not always keep quiet." },
    { at: 8, text: "Turn on the cabinet sounds after midnight. The clock runs slow then. I've never found out why." },
    { at: 10, text: "Your wax seal and two secret stickers are waiting on the notice board. And the locked drawer... Is open." }
  ];

  var found = {};
  // saved through the shared keep (assets/keep.js), which adds to what other tabs found and never writes over it.
  // `found` is this page's copy, and stays one object: other scripts hold on to it through PeculiariumCurios.found
  var Keep = window.PeculiariumKeep;
  function look() { var now = Keep.finds.all("specimens"); Object.keys(now).forEach(function (k) { if (!found[k]) found[k] = now[k]; }); }
  look(); Keep.on(function (what) { if (what.kind === "specimens") look(); });
  var count = function () { return SPECIMENS.filter(function (s) { return found[s.id]; }).length; };
  var complete = function () { return count() >= SPECIMENS.length; };
  var save = function () { look(); Keep.finds.merge("specimens", found); };
  window.PeculiariumCurios = { specimens: SPECIMENS, found: found, complete: complete, count: count, root: root };
  // leavings (28 Dec): what a ghost leaves on the floor after it has gone; lives in its own file
  (function () { var sc = document.createElement("script"); sc.src = root + "assets/leavings.js?v=2"; sc.defer = true; document.head.appendChild(sc); })();
  function leaveBehind(kind, x, y, dir) { try { if (window.PeculiariumLeavings) window.PeculiariumLeavings.leave(kind, x, y, dir); } catch (e) {} }
  if (ONLY) return;

  var calm = function () { return html.classList.contains("calm"); };
  var path = location.pathname.replace(/\/+$/, "/index.html");
  var onPage = function (s) { return path.slice(-s.page.length) === s.page; };

  // handwriting for the hints
  var font = document.createElement("link");
  font.rel = "stylesheet";
  font.href = "https://fonts.googleapis.com/css2?family=Homemade+Apple&display=swap";
  document.head.appendChild(font);

  function anchorFor(where) {
    var main = document.querySelector("main");
    if (!main) return null;
    if (where === "lastfig") { var caps = main.querySelectorAll("figcaption"); return caps[caps.length - 1] || null; }
    if (where === "figcap") return main.querySelector("figcaption");
    if (where.indexOf("h2:") === 0) {
      var want = where.slice(3).toLowerCase();
      var hs = main.querySelectorAll("h2");
      for (var i = 0; i < hs.length; i++) if (hs[i].textContent.trim().toLowerCase().indexOf(want) === 0) return hs[i];
    }
    return null;
  }

  function drawerSound() {
    try { var a = new Audio(root + "assets/audio/drawer.mp3"); a.volume = 0.5; a.play().catch(function () {}); } catch (e) {}
  }

  // what sits inside each specimen jar once found (drawn on a 40 x 40 grid)
  var JAR_ITEMS = {
    "cabinet-key": "<g fill=\"none\" stroke=\"#d9b36c\" stroke-width=\"3\" stroke-linecap=\"round\"><circle cx=\"12\" cy=\"12\" r=\"6\"/><path d=\"M16.5 16.5L32 32M27.5 27.5l-3.5 3.5M31 31l-3.5 3.5\"/></g><circle cx=\"12\" cy=\"12\" r=\"2.2\" fill=\"#7a5a28\"/>",
    "splinter": "<path d=\"M9 34L29 7l3.5 2.5L12.5 35z\" fill=\"#9a6a3c\" stroke=\"#4e3018\" stroke-width=\"1.1\" stroke-linejoin=\"round\"/><path d=\"M14 28L28 10M12 31l3-6\" stroke=\"#c99a62\" stroke-width=\".9\"/>",
    "notebook": "<rect x=\"10\" y=\"7\" width=\"21\" height=\"27\" rx=\"2\" fill=\"#6b2b2e\" stroke=\"#2a1410\"/><rect x=\"13.5\" y=\"9\" width=\"15.5\" height=\"23\" fill=\"none\" stroke=\"#c9a063\" stroke-width=\".8\"/><rect x=\"10\" y=\"7\" width=\"3\" height=\"27\" fill=\"#431b1c\"/><path d=\"M26 7v27\" stroke=\"#1b0f08\" stroke-width=\"2\"/><path d=\"M16 15h10M16 18h8\" stroke=\"#c9a063\" stroke-width=\".7\"/>",
    "spiders": "<ellipse cx=\"20\" cy=\"29\" rx=\"12\" ry=\"5\" fill=\"#9aa0a8\" stroke=\"#4a4f56\"/><rect x=\"8\" y=\"24\" width=\"24\" height=\"5\" fill=\"#9aa0a8\"/><path d=\"M8 24v5M32 24v5\" stroke=\"#4a4f56\"/><ellipse cx=\"20\" cy=\"24\" rx=\"12\" ry=\"5\" fill=\"#2b2e33\" stroke=\"#4a4f56\"/><path d=\"M17 23l-4.0 -2.4000000000000004M17 23l-4.4 0.0M17 23l-4.0 2.4000000000000004M17 23l-3.2 4.0M17 23l4.0 -2.4000000000000004M17 23l4.4 0.0M17 23l4.0 2.4000000000000004M17 23l3.2 4.0\" stroke=\"#1a1414\" stroke-width=\"0.9\" fill=\"none\" stroke-linecap=\"round\"/><ellipse cx=\"17\" cy=\"23\" rx=\"2.08\" ry=\"2.5600000000000005\" fill=\"#1a1414\"/><circle cx=\"17\" cy=\"20.28\" r=\"1.2000000000000002\" fill=\"#1a1414\"/><path d=\"M26 13l-5 -3M26 13l-5.5 0M26 13l-5 3M26 13l-4 5M26 13l5 -3M26 13l5.5 0M26 13l5 3M26 13l4 5\" stroke=\"#1a1414\" stroke-width=\"0.9\" fill=\"none\" stroke-linecap=\"round\"/><ellipse cx=\"26\" cy=\"13\" rx=\"2.6\" ry=\"3.2\" fill=\"#1a1414\"/><circle cx=\"26\" cy=\"9.6\" r=\"1.5\" fill=\"#1a1414\"/>",
    "lantern": "<circle cx=\"20\" cy=\"22\" r=\"13\" fill=\"#ffcf70\" opacity=\".25\"/><path d=\"M15 9q5-6 10 0\" fill=\"none\" stroke=\"#3a2a1c\" stroke-width=\"1.5\"/><rect x=\"13\" y=\"9\" width=\"14\" height=\"4\" rx=\"1\" fill=\"#3a2a1c\"/><rect x=\"14\" y=\"13\" width=\"12\" height=\"15\" fill=\"#ffd27a\" stroke=\"#3a2a1c\" stroke-width=\"1.5\"/><path d=\"M20 13v15M14 20.5h12\" stroke=\"#3a2a1c\" stroke-width=\"1\"/><ellipse cx=\"20\" cy=\"21\" rx=\"2\" ry=\"3\" fill=\"#fff2c4\"/><rect x=\"12\" y=\"28\" width=\"16\" height=\"4\" rx=\"1\" fill=\"#3a2a1c\"/>",
    "orange-oil": "<rect x=\"17\" y=\"5\" width=\"6\" height=\"5\" rx=\"1\" fill=\"#a87a4a\" stroke=\"#5a3a1c\" stroke-width=\".8\"/><path d=\"M16.5 10h7v4l4 5v13a2 2 0 0 1-2 2h-11a2 2 0 0 1-2-2V19l4-5z\" fill=\"rgba(220,235,230,.35)\" stroke=\"#6f8a80\" stroke-width=\"1\"/><path d=\"M13 22h14v10a2 2 0 0 1-2 2H15a2 2 0 0 1-2-2z\" fill=\"#e88a2a\" opacity=\".9\"/><rect x=\"14.5\" y=\"18\" width=\"11\" height=\"6\" fill=\"#efe6d0\" stroke=\"#8a7a5a\" stroke-width=\".5\"/><circle cx=\"20\" cy=\"21\" r=\"1.6\" fill=\"#e88a2a\"/>",
    "teeth": "<path d=\"M7 21Q20 7 33 21L33 23Q20 13 7 23z\" fill=\"#d9808c\" stroke=\"#7a3340\" stroke-width=\".9\"/><rect x=\"9.0\" y=\"20.6\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"11.9\" y=\"19.8\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"14.8\" y=\"18.9\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"17.7\" y=\"17.9\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"20.6\" y=\"17.9\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"23.5\" y=\"18.9\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"26.4\" y=\"19.8\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"29.3\" y=\"20.6\" width=\"2.4\" height=\"3.6\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><path d=\"M8 25Q20 33 32 25L32 27Q20 37 8 27z\" fill=\"#d9808c\" stroke=\"#7a3340\" stroke-width=\".9\"/><rect x=\"9.6\" y=\"20.4\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"12.3\" y=\"21.0\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"15.0\" y=\"21.6\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"17.7\" y=\"22.2\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"20.4\" y=\"22.2\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"23.1\" y=\"21.6\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"25.8\" y=\"21.0\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/><rect x=\"28.5\" y=\"20.4\" width=\"2.3\" height=\"3.4\" rx=\"1\" fill=\"#f4efe2\" stroke=\"#b9ad92\" stroke-width=\".3\"/>",
    "broom": "<path d=\"M10 33L30 8\" stroke=\"#8a5a2e\" stroke-width=\"4.5\" stroke-linecap=\"round\"/><path d=\"M10 33L30 8\" stroke=\"#b88452\" stroke-width=\"1.4\" stroke-linecap=\"round\"/><path d=\"M27.5 11.5l3 2.4M26 13.3l3 2.4\" stroke=\"#c9a063\" stroke-width=\"1.3\"/><path d=\"M29.5 9l3-3.5M30.5 9.8l3.6-2.4M29 8.2l1.6-4\" stroke=\"#8a5a2e\" stroke-width=\"1\"/>",
    "dime": "<circle cx=\"20\" cy=\"21\" r=\"11\" fill=\"#cfd3d8\" stroke=\"#80868e\" stroke-width=\"1.6\"/><circle cx=\"20\" cy=\"21\" r=\"8.3\" fill=\"none\" stroke=\"#a3a9b0\" stroke-width=\".8\" stroke-dasharray=\"1.2 1\"/><text x=\"20\" y=\"20\" text-anchor=\"middle\" font-family=\"Georgia,serif\" font-size=\"5.2\" fill=\"#6b7179\">ONE</text><text x=\"20\" y=\"26\" text-anchor=\"middle\" font-family=\"Georgia,serif\" font-size=\"5.2\" fill=\"#6b7179\">DIME</text><path d=\"M13 14q3-2 6-2\" stroke=\"#fff\" stroke-width=\"1.2\" opacity=\".7\" fill=\"none\"/>",
    "spectacles": "<path d=\"M7 19L3 15M33 19l4-4\" stroke=\"#c9a063\" stroke-width=\"1.4\" fill=\"none\" stroke-linecap=\"round\"/><g fill=\"rgba(214,138,40,.6)\" stroke=\"#c9a063\" stroke-width=\"1.6\"><circle cx=\"13\" cy=\"21\" r=\"6\"/><circle cx=\"27\" cy=\"21\" r=\"6\"/></g><path d=\"M19 20q1-2 2 0\" stroke=\"#c9a063\" stroke-width=\"1.4\" fill=\"none\"/><path d=\"M10 18.5q1.5-1.5 3-1.2M24 18.5q1.5-1.5 3-1.2\" stroke=\"#fff\" stroke-width=\".9\" opacity=\".7\" fill=\"none\"/>"
    };
  function jarItem(id, cls) {
    var g = JAR_ITEMS[id];
    return g ? '<svg class="' + (cls || "jar-item") + '" viewBox="0 0 40 40" aria-hidden="true">' + g + "</svg>" : "";
  }

  function showCard(s, fresh) {
    var old = document.querySelector(".specimen-card-wrap");
    if (old) old.remove();
    var wrap = document.createElement("div");
    wrap.className = "specimen-card-wrap";
    wrap.setAttribute("role", "dialog");
    wrap.setAttribute("aria-modal", "true");
    wrap.setAttribute("aria-label", "Specimen: " + s.label);
    var n = count();
    wrap.innerHTML =
      '<div class="specimen-card">' +
        '<p class="sc-kicker">' + (fresh ? "A hidden drawer slides open" : "From your ledger") + "</p>" +
        (JAR_ITEMS[s.id] ? '<div class="sc-jar"><span class="jar-glass filled big">' + jarItem(s.id) + '<i class="jar-shine"></i></span></div>' : "") +
        '<p class="sc-label">' + s.label + "</p>" +
        '<p class="sc-line">“' + s.line + '”<span class="sc-sig">P. P.</span></p>' +
        '<p class="sc-fact">' + s.fact + "</p>" +
        (window.PeculiariumSubject ? window.PeculiariumSubject.cardMark(s.id, fresh) : "") +
        (fresh ? (function () {
          var w = WHISPERS.filter(function (x) { return x.at === n; })[0];
          return w ? '<p class="sc-whisper"><span>Petunia leans close and whispers:</span> ' + w.text + "</p>" : "";
        })() : "") +
        // a visitor's very first find: things in the house belong to stories (Marie, 21 Dec 2026; weekly.js has its own)
        (fresh && n === 1 && !Keep.finds.count("weekly") ?
          '<p class="sc-whisper"><span>Petunia leans close</span> Most things in here belong to a story. I tell them on Sundays. <a style="color:#6b1f2a" href="' + root + 'episodes/ep01-forty-feet-down.html">Start with the first</a></p>' : "") +
        (fresh ? messageForCard(n) : "") +
        '<p class="sc-count">Specimen ' + n + " of " + SPECIMENS.length + " found." +
          (complete() ? " <strong>Your collection is complete.</strong>" : "") + "</p>" +
        '<p class="sc-actions"><a href="' + root + 'ledger.html">Open the ledger</a><button type="button" class="sc-close">Close the drawer</button></p>' +
      "</div>";
    var close = function () { wrap.remove(); };
    wrap.addEventListener("click", function (e) { if (e.target === wrap) close(); });
    wrap.querySelector(".sc-close").addEventListener("click", close);
    document.addEventListener("keydown", function esc(e) { if (e.key === "Escape") { close(); document.removeEventListener("keydown", esc); } });
    document.body.appendChild(wrap);
    wrap.querySelector(".sc-close").focus();
  }

  function placeKeyholes() {
    SPECIMENS.forEach(function (s) {
      if (!onPage(s)) return;
      var a = anchorFor(s.where);
      if (!a) return;
      var note = null;
      var k = document.createElement("button");
      k.type = "button";
      k.className = "keyhole" + (found[s.id] ? " opened" : "");
      k.setAttribute("aria-label", found[s.id] ? "Hidden drawer, already opened: " + s.label : "A small brass keyhole");
      k.innerHTML = '<img src="' + root + 'assets/icons/keyhole.svg" alt="" width="14" height="18">';
      k.addEventListener("click", function (e) {
        e.preventDefault(); e.stopPropagation();
        var fresh = !found[s.id];
        if (fresh) {
          found[s.id] = Date.now(); save(); k.classList.add("opened");
          emit("found" + count());
          if (count() >= BELL_AT) bell();
          if (note) { note.classList.add("found"); note.insertAdjacentHTML("beforeend", '<span class="found-stamp">Found</span>'); }
        }
        drawerSound();
        showCard(s, fresh);
      });
      a.appendChild(document.createTextNode(" "));
      a.appendChild(k);
      // the hint, in Petunia's hand, near the top of the page
      var main = document.querySelector("main");
      var spot = main && (main.querySelector(":scope > h2") || main.querySelector("h2"));
      if (spot && !s.nohint) {
        var h = document.createElement("p");
        h.className = "margin-note" + (found[s.id] ? " found" : "");
        h.innerHTML = '<span class="sr-only">A handwritten note: </span>' + s.hint +
          (found[s.id] ? '<span class="found-stamp">Found</span>' : "");
        spot.parentNode.insertBefore(h, spot);
        note = h;
      }
    });
  }

  /* ---------- the ledger page ---------- */
  function buildLedger() {
    var box = document.getElementById("ledger");
    if (!box) return;
    var n = count();
    var prog = document.getElementById("ledger-progress");
    if (prog) prog.textContent = n + " of " + SPECIMENS.length + " specimens found";
    box.innerHTML = "";
    SPECIMENS.forEach(function (s) {
      var got = !!found[s.id];
      var li = document.createElement("li");
      li.className = "jar" + (got ? " got" : "");
      if (got) {
        li.innerHTML = '<button type="button" class="jar-btn"><span class="jar-glass filled" aria-hidden="true">' + jarItem(s.id) + '<i class="jar-shine"></i></span><span class="jar-label">' + s.label + '</span><span class="jar-where">' + s.ep + "</span></button>";
        li.querySelector("button").addEventListener("click", function () { showCard(s, false); });
      } else {
        li.innerHTML = '<div class="jar-btn"><span class="jar-glass empty" aria-hidden="true">?</span><span class="jar-label">Somewhere in <a href="' + root + s.page + '">' + s.ep + '</a></span><span class="jar-hint">' + s.hint + "</span></div>";
      }
      box.appendChild(li);
    });
    var wl = document.getElementById("whispers");
    if (wl) {
      wl.innerHTML = "";
      WHISPERS.forEach(function (w) {
        var li = document.createElement("li");
        if (n >= w.at) { li.className = "known"; li.textContent = w.text; }
        else { var more = w.at - n; li.innerHTML = '<span class="sealed-text">Sealed.</span> Find ' + more + " more specimen" + (more === 1 ? "" : "s") + " to hear this one."; }
        wl.appendChild(li);
      });
    }
    var prize = document.getElementById("ledger-prize");
    if (prize) prize.hidden = !complete();
    var locked = document.getElementById("ledger-locked");
    if (locked) locked.hidden = complete();
  }

  /* ---------- the locked drawer ---------- */
  function lockedDrawer() {
    var inside = document.getElementById("drawer-inside");
    var shut = document.getElementById("drawer-shut");
    if (!inside || !shut) return;
    inside.hidden = !complete();
    shut.hidden = complete();
    var c = document.getElementById("drawer-count");
    if (c) c.textContent = count() + " of " + SPECIMENS.length;
  }

  /* ---------- the ghost gets out ---------- */
  // the "oooh" plays through Web Audio, switched on inside the tap itself, so phones
  // (iPhones especially) still let it play when it comes half a second later
  var oooCtx = null, oooBuf = null, oooLoading = false;
  function oooReady() {
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!oooCtx) oooCtx = new AC();
      if (oooCtx.state === "suspended") oooCtx.resume();
      if (!oooBuf && !oooLoading) {
        oooLoading = true;
        fetch(root + "assets/audio/ghost-ooo.mp3").then(function (r) { return r.arrayBuffer(); }).then(function (b) {
          oooCtx.decodeAudioData(b, function (d) { oooBuf = d; }, function () { oooLoading = false; });
        }).catch(function () { oooLoading = false; });
      }
    } catch (err) {}
  }
  function oooPlay() {
    if (oooCtx && oooBuf) {
      try {
        var src = oooCtx.createBufferSource(), vol = oooCtx.createGain();
        vol.gain.value = 0.55; src.buffer = oooBuf; src.connect(vol); vol.connect(oooCtx.destination); src.start(0);
        return;
      } catch (err) {}
    }
    try { var ooo = new Audio(root + "assets/audio/ghost-ooo.mp3"); ooo.volume = 0.55; ooo.play().catch(function () {}); } catch (err) {}
  }
  function ghostTrick() {
    var jar = document.querySelector(".medallion");
    if (!jar) return;
    var taps = [], timer = null;
    jar.addEventListener("click", function (e) {
      var now = Date.now();
      taps = taps.filter(function (t) { return now - t < 2000; });
      taps.push(now);
      oooReady();
      var link = jar.closest("a");
      if (link) { e.preventDefault(); clearTimeout(timer); }
      // two taps (and no third) earn a little "oooh"
      clearTimeout(jar._ooo);
      if (taps.length === 2) {
        jar._ooo = setTimeout(function () {
          if (taps.length !== 2) return;
          oooPlay();
        }, 500);
      }
      if (taps.length >= 3) { taps = []; letGhostOut(); return; }
      // the jar is also the way home on inner pages: go there if no more taps come
      if (link) timer = setTimeout(function () { location.href = link.href; }, 650);
    }, true);
  }
  var GHOSTS = { plain: "drifting-ghost", petunia: "ghost-petunia", atticus: "ghost-atticus", celandine: "ghost-celandine" };
  // Celandine Cunning, Petunia's aunt from the witchy side (28 Dec): she drifts through now and then, rarer than the other two
  function pickKind() { var r = Math.random(); return r < 0.48 ? "plain" : r < 0.72 ? "petunia" : r < 0.9 ? "atticus" : "celandine"; }
  function makeGhost(scale, kind) {
    kind = kind || "plain";
    var g = document.createElement("div");
    g.className = "drifting-ghost ghost-" + kind;
    g.dataset.kind = kind;
    var img = document.createElement("img");
    img.alt = "";
    img.src = root + "assets/stickers/" + GHOSTS[kind] + ".svg?v=3";
    g.appendChild(img);
    g.img = img;
    if (kind === "atticus") {
      // his cane twirls around him
      g.insertAdjacentHTML("beforeend", '<span class="cane-orbit"><img class="cane" src="' + root + 'assets/stickers/cane.svg" alt=""></span>');
    }
    if (kind === "petunia") {
      // her little folding fan, fluttering
      g.insertAdjacentHTML("beforeend", '<span class="fan-hold"><img class="fan" src="' + root + 'assets/stickers/fan.svg" alt=""></span>');
    }
    if (kind === "celandine") {
      // a few celandine petals shed behind her as she goes
      g.insertAdjacentHTML("beforeend", '<span class="petal-trail" aria-hidden="true"><i></i><i></i><i></i></span>');
    }
    if (scale) g.style.width = (80 * scale) + "px";
    document.body.appendChild(g);
    return g;
  }
  // run one animation: fn(p) returns {x, y, r, s, flip, o, wave}
  function run(g, dur, fn, delay) {
    var t0 = null, waving = false;
    var frame = function (t) {
      if (!t0) t0 = t;
      var p = (t - t0) / dur;
      if (p >= 1) {
        // on the way out, the companions leave something where they passed the middle of the screen
        if (g._mid && !g.classList.contains("double")) leaveBehind(g.dataset.kind, g._mid.x + g.offsetWidth * 0.5, g._mid.y + g.offsetHeight * 0.95, g._mid.flip ? -1 : 1);
        g.remove(); return;
      }
      var f = fn(p);
      if (!g._mid && p >= 0.5) g._mid = { x: f.x, y: f.y, flip: f.flip };
      if (g.dataset.kind === "plain" && !!f.wave !== waving) {
        waving = !!f.wave;
        g.img.src = root + "assets/stickers/drifting-ghost" + (waving ? "-wave" : "") + ".svg";
      }
      g.style.transform = "translate(" + f.x + "px," + f.y + "px) rotate(" + (f.r || 0) + "deg) scale(" + ((f.flip ? -1 : 1) * (f.s || 1)) + "," + (f.s || 1) + ")";
      g.style.opacity = f.o == null ? 0.92 : f.o;
      requestAnimationFrame(frame);
    };
    setTimeout(function () { requestAnimationFrame(frame); }, delay || 0);
  }
  var fade = function (p, a, b) { return p < a ? p / a : p > b ? (1 - p) / (1 - b) : 1; };

  var ESCAPES = {
    // the original: a wavy drift across the screen
    drift: function (W, H, dir) {
      var y0 = H * (0.25 + Math.random() * 0.4);
      return { dur: 7000, fn: function (p) {
        return { x: dir > 0 ? -100 + p * (W + 200) : W + 100 - p * (W + 200), y: y0 + Math.sin(p * Math.PI * 4) * 40 - p * 60,
                 r: Math.sin(p * 20) * 6, flip: dir < 0, o: 0.92 * fade(p, 0.1, 0.85) };
      } };
    },
    // rises out of the jar, loops once, and flies off
    outOfJar: function (W, H, dir) {
      var jar = document.querySelector(".medallion"), r = jar ? jar.getBoundingClientRect() : { left: W / 2 - 40, top: H / 3, width: 80, height: 80 };
      var cx = r.left + r.width / 2 - 40, cy = r.top + r.height * 0.45 - 48;
      return { dur: 6500, fn: function (p) {
        var x, y, s = 1;
        if (p < 0.25) { var q = p / 0.25; x = cx; y = cy - q * 90; s = 0.35 + q * 0.65; }
        else if (p < 0.6) { var a = (p - 0.25) / 0.35 * Math.PI * 2; x = cx + Math.sin(a) * 60 * dir; y = cy - 90 - 60 + Math.cos(a) * 60; }
        else { var q2 = (p - 0.6) / 0.4; x = cx + dir * q2 * (W * 0.8); y = cy - 90 - q2 * 140 + Math.sin(q2 * 9) * 20; }
        return { x: x, y: y, s: s, r: p > 0.6 ? Math.sin(p * 30) * 8 : 0, flip: dir < 0, o: 0.92 * fade(p, 0.08, 0.9) };
      } };
    },
    // pops in from the side, looks around, and ducks back
    peekaboo: function (W, H, dir) {
      var y0 = H * (0.3 + Math.random() * 0.4), side = dir > 0 ? -80 : W, inX = dir > 0 ? -18 : W - 62;
      return { dur: 4200, fn: function (p) {
        var x;
        if (p < 0.2) x = side + (inX - side) * (p / 0.2);
        else if (p < 0.78) x = inX;
        else x = inX + (side - inX) * ((p - 0.78) / 0.22);
        var look = p > 0.25 && p < 0.75 ? Math.sin((p - 0.25) * 24) * 14 : 0;
        return { x: x, y: y0, r: (dir > 0 ? 18 : -18) + look, flip: dir < 0, o: 0.95 };
      } };
    },
    // tumbles across with a spin
    somersault: function (W, H, dir) {
      var y0 = H * (0.3 + Math.random() * 0.3);
      return { dur: 5200, fn: function (p) {
        return { x: dir > 0 ? -100 + p * (W + 200) : W + 100 - p * (W + 200), y: y0 - Math.sin(p * Math.PI) * 120,
                 r: dir * p * 720, flip: dir < 0, o: 0.92 * fade(p, 0.08, 0.9) };
      } };
    },
    // drifts across, stops at the far edge, turns and waves goodbye
    wave: function (W, H, dir) {
      var y0 = H * (0.3 + Math.random() * 0.35), stopX = dir > 0 ? W - 110 : 30;
      var startX = dir > 0 ? -100 : W + 100;
      return { dur: 7500, fn: function (p) {
        if (p < 0.5) { var q = p / 0.5; return { x: startX + (stopX - startX) * q, y: y0 + Math.sin(q * 12) * 18, flip: dir < 0, o: 0.92 * Math.min(1, q * 6) }; }
        if (p < 0.82) { return { x: stopX, y: y0, flip: dir > 0, wave: true, r: Math.sin((p - 0.5) * 40) * 6 }; }
        var q3 = (p - 0.82) / 0.18;
        return { x: stopX + (dir > 0 ? 1 : -1) * q3 * 160, y: y0 - q3 * 40, flip: dir < 0, o: 0.92 * (1 - q3) };
      } };
    }
  };
  var NAMES = Object.keys(ESCAPES);
  var lastEscape = "";

  function letGhostOut(forceName, forceKind) {
    var W = window.innerWidth, H = window.innerHeight;
    if (calm()) {
      var g0 = makeGhost();
      g0.style.left = (W / 2 - 40) + "px"; g0.style.top = (H / 3) + "px";
      g0.classList.add("still");
      setTimeout(function () { g0.remove(); }, 2600);
      return;
    }
    if (!forceName && Math.random() < 0.12) { waltz(); return; }
    if (!forceName && !comps.length && Math.random() < 0.06) { shoo(); return; }
    var name = forceName;
    if (!ESCAPES[name]) do { name = NAMES[Math.floor(Math.random() * NAMES.length)]; } while (name === lastEscape && NAMES.length > 1);
    lastEscape = name;
    var dir = Math.random() < 0.5 ? 1 : -1;
    var plan = ESCAPES[name](W, H, dir);
    var kind = forceKind || pickKind();
    if (!forceName && (kind === "petunia" || kind === "atticus") && comps.length && !calm()) { paradox([kind]); return; }
    run(makeGhost(0, kind), plan.dur, plan.fn);
    // now and then a little one follows
    if (Math.random() < 0.12 && name !== "peekaboo") {
      var small = ESCAPES[name](W, H, dir);
      run(makeGhost(0.55), small.dur, function (p) { var f = small.fn(p); f.y += 30; f.s = (f.s || 1); return f; }, 650);
    }
  }

  /* ---------- Petunia and Atticus waltz ---------- */
  var waltzing = false;
  // each dance: given progress p (0..1), the screen size and a direction, place both ghosts
  var DANCES = {
    waltz: { dur: 11000, place: function (p, W, H, dir) {
      var cx = dir > 0 ? -140 + p * (W + 280) : W + 140 - p * (W + 280), y0 = H * 0.38;
      var turn = p * 8 * Math.PI, beat = (p * 24) % 3, dip = beat < 1 ? Math.sin(beat * Math.PI) * 14 : 0;
      return [0, Math.PI].map(function (off) {
        // they sway around each other as a pair but never pass through each other
        var a = Math.sin(turn) * 0.75 + off;
        return { x: cx + Math.cos(a) * 70 - 45, y: y0 + Math.sin(a) * 30 + dip - 50, r: Math.sin(a) * 10, flip: Math.cos(a) > 0, z: off ? 71 : 70 };
      });
    } },
    // side by side, tumbling head over heels in little hops
    tumble: { dur: 8000, place: function (p, W, H, dir) {
      var y0 = H * 0.42;
      return [0, 1].map(function (k) {
        var q = Math.max(0, Math.min(1, p * 1.08 - k * 0.06));
        var x = dir > 0 ? -120 + q * (W + 240) : W + 120 - q * (W + 240);
        var hop = Math.abs(Math.sin(q * Math.PI * 5)) * 70;
        return { x: x - 40 - k * dir * 70, y: y0 - hop - 50, r: dir * q * 1800, flip: dir < 0, z: 70 + k };
      });
    } },
    // follow the leader through big loop-de-loops
    loops: { dur: 10000, place: function (p, W, H, dir) {
      var y0 = H * 0.55, R = Math.min(90, W * 0.2);
      return [0, 1].map(function (k) {
        var q = p - k * 0.05;
        var cx = dir > 0 ? -160 + q * (W + 320) : W + 160 - q * (W + 320);
        var a = q * Math.PI * 2 * 3;
        return { x: cx + dir * Math.sin(a) * R - 40, y: y0 - R * (1 - Math.cos(a)) - 50, r: dir * (a * 180 / Math.PI) * 0.15, flip: dir < 0, z: 70 + k };
      });
    } }
  };
  // a game of tag around the screen: Atticus is "it", then tags her and she chases him back
  DANCES.tag = { dur: 12000, place: function (p, W, H, dir) {
    var path = function (q) {
      return { x: W * 0.5 + Math.sin(q * Math.PI * 2 * 2) * W * 0.36 - 45, y: H * 0.45 + Math.sin(q * Math.PI * 2 * 3) * H * 0.22 - 50 };
    };
    var lag = 0.07, q = p * 1.0;
    var chaserIsAtticus = p < 0.5;
    var lead = path(q), follow = path(q - lag);
    var ahead = path(q + 0.01), dx = ahead.x - lead.x;
    var flip = dx < 0;
    var pet = chaserIsAtticus ? lead : follow, att = chaserIsAtticus ? follow : lead;
    return [
      { x: pet.x, y: pet.y, r: Math.sin(p * 60) * 6, flip: flip, z: 71 },
      { x: att.x, y: att.y, r: Math.sin(p * 60 + 1) * 6, flip: flip, z: 70 }
    ];
  }, faces: function (p) {
    // the one being chased looks alarmed, the chaser grins; at the halfway "tag!" they swap
    return p < 0.5 ? ["surprised", "happy"] : ["happy", "surprised"];
  } };
  var DANCE_NAMES = Object.keys(DANCES), lastDance = "";
  function waltz(which, noParadox) {
    if (waltzing) return;
    if (!noParadox && comps.length && !calm()) {
      // both out: each meets their own double. One out: only the other's double turns up, and gets chased off.
      if (comps.length >= 2) paradox(["petunia", "atticus"]);
      else paradox([comps[0].kind === "petunia" ? "atticus" : "petunia"]);
      return;
    }
    var W = window.innerWidth, H = window.innerHeight;
    var p1 = makeGhost(0, "petunia"), a1 = makeGhost(0, "atticus");
    if (calm()) {
      p1.style.left = (W / 2 - 90) + "px"; a1.style.left = (W / 2 + 10) + "px";
      p1.style.top = a1.style.top = (H / 3) + "px";
      p1.classList.add("still"); a1.classList.add("still");
      setTimeout(function () { p1.remove(); a1.remove(); }, 2600);
      return;
    }
    var name = which;
    if (!DANCES[name]) { do { name = DANCE_NAMES[Math.floor(Math.random() * DANCE_NAMES.length)]; } while (name === lastDance && DANCE_NAMES.length > 1); }
    lastDance = name;
    var dance = DANCES[name];
    waltzing = true;
    setTimeout(function () { emit("waltz"); }, 6000);
    var dir = Math.random() < 0.5 ? 1 : -1, t0 = null;
    var frame = function (t) {
      if (!t0) t0 = t;
      var p = (t - t0) / dance.dur;
      if (p >= 1) { p1.remove(); a1.remove(); waltzing = false; return; }
      var o = 0.95 * fade(p, 0.06, 0.92);
      var pos = dance.place(p, W, H, dir);
      if (dance.faces) {
        var fz = dance.faces(p);
        [["petunia", p1, fz[0]], ["atticus", a1, fz[1]]].forEach(function (x) {
          var src = root + "assets/stickers/ghost-" + x[0] + "-" + x[2] + ".svg";
          if (x[1].img.getAttribute("src") !== src) x[1].img.setAttribute("src", src);
        });
      }
      [p1, a1].forEach(function (g, i) {
        var f = pos[i];
        g.style.transform = "translate(" + f.x + "px," + f.y + "px) rotate(" + (f.r || 0) + "deg) scale(" + (f.flip ? -1 : 1) + ",1)";
        g.style.opacity = o;
        g.style.zIndex = f.z;
      });
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  window.PeculiariumCurios.waltz = waltz;

  /* ---------- shoo! the two of them chase a gang of stray ghosts off the page ---------- */
  var shooing = false;
  function shoo() {
    if (shooing || calm()) return;
    shooing = true;
    var W = window.innerWidth, H = window.innerHeight, dir = Math.random() < 0.5 ? 1 : -1, t0 = null, dur = 9000;
    var strays = [0, 1, 2].map(function (i) { var g = makeGhost(0.6 + Math.random() * 0.2, "plain"); g.style.zIndex = 69; return { el: g, off: i * 0.07, y: H * (0.3 + i * 0.13) }; });
    var pet = makeGhost(0, "petunia"), att = makeGhost(0, "atticus");
    pet.img.src = root + "assets/stickers/ghost-petunia-cross.svg";
    att.img.src = root + "assets/stickers/ghost-atticus-cross.svg";
    pet.classList.add("g-fan");
    var X = function (q) { return dir > 0 ? -160 + q * (W + 320) : W + 160 - q * (W + 320); };
    var frame = function (t) {
      if (!t0) t0 = t;
      var p = (t - t0) / dur;
      if (p >= 1) { strays.forEach(function (s) { s.el.remove(); }); pet.remove(); att.remove(); shooing = false; return; }
      var o = 0.95 * fade(p, 0.05, 0.93);
      strays.forEach(function (s, i) {
        var q = p * 1.25 - s.off + 0.12;
        // they zig and zag, and look back over their shoulders
        var y = s.y + Math.sin(q * 22 + i) * 30;
        s.el.style.transform = "translate(" + X(q) + "px," + y + "px) scale(" + ((Math.sin(q * 7 + i) > 0.85 ? -1 : 1) * dir) + ",1) rotate(" + Math.sin(q * 30) * 10 + "deg)";
        s.el.style.opacity = o;
      });
      var py = H * 0.4 + Math.sin(p * 18) * 40, ay = H * 0.52 + Math.sin(p * 16 + 2) * 40;
      pet.style.transform = "translate(" + X(p * 1.1 - 0.02) + "px," + py + "px) scale(" + (dir > 0 ? 1 : -1) + ",1)";
      att.style.transform = "translate(" + X(p * 1.1 - 0.08) + "px," + ay + "px) scale(" + (dir > 0 ? 1 : -1) + ",1) rotate(" + Math.sin(p * 40) * 5 + "deg)";
      pet.style.opacity = att.style.opacity = o;
      // halfway, Petunia lets out a scream for good measure
      if (p > 0.45 && !pet.screamed) {
        pet.screamed = true;
        pet.img.src = root + "assets/stickers/ghost-petunia-scream.svg";
        var wv = document.createElement("span"); wv.className = "scream-waves"; wv.innerHTML = "<i></i><i></i><i></i>"; pet.appendChild(wv);
        setTimeout(function () { wv.remove(); pet.img.src = root + "assets/stickers/ghost-petunia-cross.svg"; }, 1200);
      }
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  window.PeculiariumCurios.shoo = shoo;

  /* ---------- the ghost parade: a growing cast of little ghosts who knew Petunia and Atticus ---------- */
  // Add a character: draw assets/ghosts/parade/<id>.svg and add its id here.
  var PARADE = ["undertaker", "lamplighter", "sailor", "newsboy", "diva", "lady-in-black", "mummy", "surgeon", "spider-keeper", "barker", "resurrectionist", "cancan",
    "lighthouse-keeper", "bootlegger", "gravedigger", "medium", "molasses-worker", "doctor-hunt", "organ-grinder", "masquerade", "ghost-cat", "tightrope", "escape-artist", "strongman", "celandine"];
  var PARADE_KINDS = ["march", "conga", "chase"];
  window.PeculiariumCurios.paradeCast = PARADE;
  var parading = false;
  function parade(kind, leader) {
    if (parading || shooing || calm()) return;
    parading = true;
    kind = kind || PARADE_KINDS[Math.floor(Math.random() * PARADE_KINDS.length)];
    var W = window.innerWidth, H = window.innerHeight, dir = Math.random() < 0.5 ? 1 : -1;
    var size = Math.max(46, Math.min(70, W / 14)), gap = size * 0.95;
    var cast = PARADE.slice().sort(function () { return Math.random() - 0.5; }).slice(0, kind === "chase" ? 4 : 5 + Math.floor(Math.random() * 3));
    if (leader && PARADE.indexOf(leader) > -1) { cast = cast.filter(function (c) { return c !== leader; }); cast.unshift(leader); }
    var els = cast.map(function (id) {
      var im = document.createElement("img");
      im.src = root + "assets/ghosts/parade/" + id + ".svg"; im.alt = "";
      im.className = "parade-ghost"; im.style.width = size + "px";
      document.body.appendChild(im);
      return im;
    });
    // now and then Petunia or Atticus joins in at the front
    if (kind !== "chase" && !leader && Math.random() < 0.4) {
      var lead = Math.random() < 0.5 ? "petunia-happy" : "atticus-tip-happy";
      var li = document.createElement("img"); li.src = root + "assets/stickers/ghost-" + lead + ".svg"; li.alt = "";
      li.className = "parade-ghost"; li.style.width = (size * 1.1) + "px";
      document.body.appendChild(li); els.unshift(li);
    }
    try { var seen = JSON.parse(localStorage.getItem("pec-ghosts-seen") || "{}"); cast.forEach(function (c) { seen[c] = (seen[c] || 0) + 1; }); localStorage.setItem("pec-ghosts-seen", JSON.stringify(seen)); } catch (e) {}
    var span = W + els.length * gap + size * 2, dur = Math.max(9000, span * 11), t0 = null, base = H - size * 1.25 - 8;
    var X = function (q, i) { var x = -size - i * gap + q * span; return dir > 0 ? x : W - x - size; };
    var frame = function (t) {
      if (!t0) t0 = t;
      var p = (t - t0) / dur;
      if (p >= 1) {
        if (cast.indexOf("ghost-cat") > -1) leaveBehind("ghost-cat", W * (0.3 + Math.random() * 0.4), base + size * 1.1, dir);
        els.forEach(function (e) { e.remove(); }); parading = false; return;
      }
      els.forEach(function (e, i) {
        var q = p, x, y, r = 0, flip = dir > 0 ? 1 : -1;
        if (kind === "march") {
          var step = Math.abs(Math.sin(p * 60 + i * 0.6));
          y = base - step * 10; r = Math.sin(p * 60 + i * 0.6) * 4; x = X(q, i);
        } else if (kind === "conga") {
          // one, two, three, KICK
          var beat = (p * 40 + i * 0.25) % 4;
          y = base - Math.sin(p * 30 + i * 0.9) * 14; r = beat > 3 ? 14 : Math.sin(p * 30 + i * 0.9) * 6; x = X(q, i) * 1;
        } else {
          // chase: the first one runs off with something; halfway they turn and the rest are chased back
          var back = p > 0.55, k = back ? (1 - (p - 0.55) / 0.45) * 0.55 + 0 : p;
          var lead2 = i === 0 ? 0 : 1;
          x = X(k * (back ? 1.6 : 1.6), i + (lead2 ? 1.2 : 0));
          y = base - Math.abs(Math.sin(p * 80 + i)) * 18; r = Math.sin(p * 80 + i) * 10;
          if (back) flip = -flip;
        }
        e.style.transform = "translate(" + x + "px," + y + "px) rotate(" + r + "deg) scaleX(" + flip + ")";
        e.style.opacity = 0.95 * fade(p, 0.03, 0.97);
      });
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  window.PeculiariumCurios.parade = parade;
  // a parade passes now and then: at most once per visit, more likely after midnight
  (function () {
    if (location.pathname.indexOf("backstage") > -1) return;
    var done = false; try { done = sessionStorage.getItem("pec-paraded") === "1"; } catch (e) {}
    var odds = document.documentElement.classList.contains("witching") ? 0.3 : 0.12;
    if (done || Math.random() > odds) return;
    setTimeout(function () {
      if (document.hidden) return;
      try { sessionStorage.setItem("pec-paraded", "1"); } catch (e) {}
      parade();
    }, 8000 + Math.random() * 17000);
  })();

  /* ---------- a paradox: the companions meet their own doubles ---------- */
  function zap() {
    try {
      var A = window.AudioContext || window.webkitAudioContext, ctx = new A(), t0 = ctx.currentTime;
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "sawtooth"; o.frequency.setValueAtTime(900, t0); o.frequency.exponentialRampToValueAtTime(60, t0 + 0.5);
      g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.18, t0 + 0.03); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.55);
      o.connect(g).connect(ctx.destination); o.start(t0); o.stop(t0 + 0.6);
    } catch (e) {}
  }
  function puff(x, y) {
    for (var k = 0; k < 14; k++) {
      var s = document.createElement("span");
      s.className = "paradox-puff";
      s.style.left = x + "px"; s.style.top = y + "px";
      var a = Math.random() * Math.PI * 2, d = 30 + Math.random() * 60;
      s.style.setProperty("--dx", Math.cos(a) * d + "px"); s.style.setProperty("--dy", Math.sin(a) * d + "px");
      s.textContent = ["\u2726", "\u2727", "\u2735", "\u00b7"][k % 4];
      document.body.appendChild(s);
      setTimeout(function (el) { return function () { el.remove(); }; }(s), 900);
    }
  }
  var paradoxing = false;
  function paradox(kinds) {
    if (paradoxing) return;
    paradoxing = true;
    setTimeout(function () { emit("paradox"); }, 4000);
    kinds = kinds || ["petunia", "atticus"];
    var W = window.innerWidth, H = window.innerHeight, dir = Math.random() < 0.5 ? 1 : -1;
    var meet = [];
    kinds.forEach(function (k, i) {
      var c = comps.filter(function (x) { return x.kind === k; })[0];
      var d = makeGhost(0, k);
      d.classList.add("double");
      var y = H * (0.3 + i * 0.22);
      var sx = dir > 0 ? -120 : W + 40;
      // if this ghost's original isn't out, the other companion chases the double off instead
      var chaser = c ? null : comps.filter(function (x) { return x.kind !== k; })[0] || null;
      var st = { el: d, c: c, chaser: chaser, x: sx, y: y, tx: c ? (dir > 0 ? W * 0.5 - 110 : W * 0.5 + 30) : W * 0.5, ty: y };
      if (chaser) chaser.hold = Date.now() + 6000;
      if (c) { c.hold = Date.now() + 6000; c.tx = dir > 0 ? W * 0.5 + 10 : W * 0.5 - 130; c.ty = y; }
      meet.push(st);
    });
    var t0 = null;
    var place = function (s, x, y, flip, extra) {
      s.el.style.transform = "translate(" + x + "px," + y + "px) scaleX(" + flip + ")" + (extra || "");
      s.el.style.opacity = 0.92;
    };
    var frame = function (t) {
      if (!t0) t0 = t;
      var e = t - t0;
      meet.forEach(function (s) {
        var c = s.c;
        if (e < 1400) {                       // the doubles drift in, humming along
          s.x += (s.tx - s.x) * 0.06;
          place(s, s.x, s.y + Math.sin(e / 200) * 6, dir > 0 ? 1 : -1);
        } else if (e < 1500) {
          if (c && !s.seen) { s.seen = 1; setExpr(c, "surprised"); }
          if (!c && !s.seen) { s.seen = 1; }
        } else if (e < 2600) {                // they stare, then bristle
          if (c && !s.cross && e > 2000) { s.cross = 1; setExpr(c, "cross"); }
          var j = e > 2000 ? (Math.random() - 0.5) * 6 : 0;
          place(s, s.x + j, s.y + j, dir > 0 ? 1 : -1);
          if (c) c.el.classList.add("bristle");
          if (!c) {
            if (s.chaser) {
              if (!s.chased) { s.chased = 1; setExpr(s.chaser, "cross"); s.chaser.el.classList.add("bristle"); }
              s.chaser.tx = s.x - dir * 70; s.chaser.ty = s.y;
              s.x += dir * 9;
              place(s, s.x, s.y - Math.abs(Math.sin(e / 90)) * 14, dir > 0 ? 1 : -1);
            } else { s.x += dir * 6; place(s, s.x, s.y - (e - 1500) / 20, dir > 0 ? 1 : -1); }
          }
        } else if (!s.attack) {              // the original deals with the impostor
          s.attack = 1;
          if (c) {
            c.el.classList.remove("bristle");
            var implode = function () {
              puff(s.x + 40, s.y + 50);
              document.documentElement.classList.add("paradox-flash");
              setTimeout(function () { document.documentElement.classList.remove("paradox-flash"); }, 450);
              zap();
              s.el.classList.add("imploding");
              setExpr(c, "happy", 1800);
              setTimeout(function () { c.hold = 0; }, 1600);
              setTimeout(function () { s.el.remove(); }, 900);
            };
            if (c.kind === "petunia") {
              // she screams at it until it folds in on itself
              setExpr(c, "scream");
              c.el.classList.add("screaming");
              var wv = document.createElement("span"); wv.className = "scream-waves"; wv.innerHTML = "<i></i><i></i><i></i>"; c.el.appendChild(wv);
              s.el.classList.add("shaken");
              setTimeout(function () { wv.remove(); c.el.classList.remove("screaming"); s.el.classList.remove("shaken"); implode(); }, 1200);
            } else {
              // he flings his spinning cane at it
              var cane = c.el.querySelector(".cane-orbit");
              if (cane) cane.style.visibility = "hidden";
              var fl = document.createElement("img");
              fl.src = root + "assets/stickers/cane.svg"; fl.alt = ""; fl.className = "flung-cane";
              document.body.appendChild(fl);
              var x0 = c.x + 30, y0 = c.y + 40, x1 = s.x + 34, y1 = s.y + 30, f0 = null;
              var fly = function (tt) {
                if (!f0) f0 = tt;
                var q = Math.min(1, (tt - f0) / 450);
                var out = q;
                fl.style.transform = "translate(" + (x0 + (x1 - x0) * out) + "px," + (y0 + (y1 - y0) * out - Math.sin(out * Math.PI) * 40) + "px) rotate(" + (q * 900) + "deg)";
                if (q < 1) requestAnimationFrame(fly);
                else {
                  implode();
                  // and it boomerangs home
                  var b0 = null;
                  var back = function (tb) {
                    if (!b0) b0 = tb;
                    var r = Math.min(1, (tb - b0) / 500);
                    fl.style.transform = "translate(" + (x1 + (c.x + 30 - x1) * r) + "px," + (y1 + (c.y + 40 - y1) * r - Math.sin(r * Math.PI) * 30) + "px) rotate(" + (900 + r * 900) + "deg)";
                    if (r < 1) requestAnimationFrame(back);
                    else { fl.remove(); if (cane) cane.style.visibility = ""; }
                  };
                  requestAnimationFrame(back);
                }
              };
              requestAnimationFrame(fly);
            }
          } else {
            if (s.chaser) {
              var ch = s.chaser;
              ch.el.classList.remove("bristle");
              setExpr(ch, "happy", 1600);
              gesture(ch, ch.kind === "atticus" ? "tip" : "fan");
              setTimeout(function () { ch.hold = 0; }, 1200);
            }
            setTimeout(function () { s.el.remove(); }, 600);
          }
        }
      });
      if (e < 5200) requestAnimationFrame(frame);
      else { paradoxing = false; meet.forEach(function (s) { s.el.remove(); }); }
    };
    requestAnimationFrame(frame);
  }

  /* ---------- the theme, softly, in the background ---------- */
  var bg = null, BGKEY = "pec-theme-bg", HEARD = "pec-theme-heard";
  var getLS = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var setLS = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  function bgAudio() {
    if (!bg) {
      bg = new Audio(root + "assets/audio/theme-soft.mp3");
      bg.loop = true; bg.volume = 0.14;
      try { var at = parseFloat(sessionStorage.getItem("pec-theme-at") || "0"); if (at) bg.currentTime = at; } catch (e) {}
      window.addEventListener("pagehide", function () { try { sessionStorage.setItem("pec-theme-at", String(bg.currentTime || 0)); } catch (e) {} });
    }
    return bg;
  }
  var themeBtn = null;
  function setThemeBtn(on) {
    if (!themeBtn) return;
    themeBtn.classList.toggle("on", on);
    themeBtn.setAttribute("aria-pressed", on ? "true" : "false");
  }
  function themeToggle() {
    if (getLS(HEARD) !== "1" || themeBtn) return;
    themeBtn = document.createElement("button");
    themeBtn.type = "button";
    themeBtn.className = "room-tone theme-toggle";
    themeBtn.innerHTML = '<span class="dot"></span>&#9835; Theme, softly';
    themeBtn.title = "The Peculiarium theme, very quietly, while you look around";
    themeBtn.addEventListener("click", function () {
      var a = bgAudio();
      if (a.paused) { a.play().catch(function () {}); setLS(BGKEY, "1"); setThemeBtn(true); }
      else { a.pause(); setLS(BGKEY, "0"); setThemeBtn(false); }
    });
    document.body.appendChild(themeBtn);
    // remembered as on: start again at the first touch (browsers won't play sound before one)
    if (getLS(BGKEY) === "1") {
      setThemeBtn(true);
      var go = function (e) {
        document.removeEventListener("pointerdown", go, true);
        if (e && themeBtn.contains(e.target)) return;
        if (getLS(BGKEY) === "1") bgAudio().play().catch(function () {});
      };
      document.addEventListener("pointerdown", go, true);
    }
  }
  // the theme player on the Music page: the two of them dance, and the soft theme is unlocked
  function themePlayer() {
    var a = document.querySelector('audio[src*="peculiarium-theme"]');
    if (!a) return;
    a.addEventListener("play", function () {
      if (bg && !bg.paused) { bg.pause(); }
      setTimeout(waltz, 600);
      if (getLS(HEARD) !== "1") {
        setLS(HEARD, "1");
        themeToggle();
        if (themeBtn) { themeBtn.classList.add("new"); }
      }
    });
    a.addEventListener("ended", function () { if (getLS(BGKEY) === "1") bgAudio().play().catch(function () {}); });
  }

  /* ---------- companions: ring the bell and a ghost keeps you company ---------- */
  // To add a ghost later: draw ghost-<name>-<expression>.svg files and add it here.
  var COMPANIONS = {
    petunia: { label: "Petunia", gesture: "twirl" },
    atticus: { label: "Atticus", gesture: "bow" }
  };
  var EXPR = ["normal", "happy", "curious", "surprised", "sleepy", "wink", "cross", "scream"];
  var BELL_AT = 3, CKEY = "pec-companions";
  var comps = [], bellBtn = null, bellMenu = null, lastTouch = Date.now();
  function chosen() { var v = getLS(CKEY); return v ? v.split(",").filter(function (k) { return COMPANIONS[k]; }) : []; }
  function homeSpot(i) {
    var W = window.innerWidth, H = window.innerHeight;
    return { x: W - 86 - i * 72, y: H - 210 };
  }
  function setExpr(c, ex, ms) {
    if (EXPR.indexOf(ex) < 0) ex = "normal";
    c.img.src = root + "assets/stickers/ghost-" + c.kind + "-" + ex + ".svg";
    clearTimeout(c.exprT);
    if (ms) c.exprT = setTimeout(function () { setExpr(c, "normal"); }, ms);
  }
  function gesture(c, name) {
    name = name || COMPANIONS[c.kind].gesture;
    if (name === "tip") {
      // Atticus lifts his hat, smiles, and puts it back
      if (c.kind !== "atticus") return;
      clearTimeout(c.exprT);
      c.img.src = root + "assets/stickers/ghost-atticus-tip-happy.svg";
      c.exprT = setTimeout(function () { setExpr(c, "normal"); }, 1400);
      return;
    }
    if (name === "fan") {
      if (c.kind !== "petunia") return;
      c.el.classList.add("g-fan");
      setTimeout(function () { c.el.classList.remove("g-fan"); }, 2600);
      return;
    }
    c.el.classList.remove("g-twirl", "g-bow", "g-hop");
    void c.el.offsetWidth;
    c.el.classList.add("g-" + name);
    setTimeout(function () { c.el.classList.remove("g-" + name); }, 1300);
  }
  // Petunia's tour scream: she stops, squeezes her eyes shut, opens wide, and the sound rings out
  function scream(c) {
    if (c.kind !== "petunia" || c.screaming) return;
    c.screaming = true;
    setTimeout(function () { emit("scream"); }, 2500);
    c.hold = Date.now() + 2200;
    c.tx = c.x; c.ty = c.y;
    setExpr(c, "scream");
    c.el.classList.add("screaming");
    var w = document.createElement("span");
    w.className = "scream-waves";
    w.innerHTML = "<i></i><i></i><i></i>";
    c.el.appendChild(w);
    setTimeout(function () { w.remove(); c.el.classList.remove("screaming"); setExpr(c, "happy", 1200); c.screaming = false; }, 1900);
  }
  function makeCompanion(kind, i) {
    var el = document.createElement("div");
    el.className = "companion ghost-" + kind;
    el.setAttribute("role", "img");
    el.setAttribute("aria-label", COMPANIONS[kind].label + ", a small ghost keeping you company");
    var img = document.createElement("img");
    img.alt = "";
    el.appendChild(img);
    if (kind === "atticus") el.insertAdjacentHTML("beforeend", '<span class="cane-orbit"><img class="cane" src="' + root + 'assets/stickers/cane.svg" alt=""></span>');
    if (kind === "petunia") el.insertAdjacentHTML("beforeend", '<span class="fan-hold"><img class="fan" src="' + root + 'assets/stickers/fan.svg" alt=""></span>');
    document.body.appendChild(el);
    var h = homeSpot(i);
    var c = { kind: kind, i: i, el: el, img: img, x: h.x, y: h.y + 120, tx: h.x, ty: h.y, face: 1, hold: 0, exprT: null };
    setExpr(c, "happy", 1800);
    el.addEventListener("click", function () { lastTouch = Date.now(); poke(c); });
    return c;
  }
  /* ---------- poking the companions (Marie, 8 Dec): a different reaction most pokes, and they get cross if you keep at it ---------- */
  function fx(c, cls, text, ms) {                    // a little mark over the ghost's head: ! ♥ ★ a puff of mist
    var s = document.createElement("span");
    s.className = "g-fx " + cls; s.textContent = text || "";
    s.style.setProperty("--f", c.face);              // the ghost is mirrored when it faces the other way; keep marks readable
    c.el.appendChild(s);
    setTimeout(function () { s.remove(); }, ms || 1400);
  }
  function play(c, cls, ms) { c.el.classList.remove(cls); void c.el.offsetWidth; c.el.classList.add(cls); setTimeout(function () { c.el.classList.remove(cls); }, ms); }
  function dartAway(c, back) {
    var W = window.innerWidth, H = window.innerHeight;
    c.hold = Date.now() + 2600;
    c.tx = Math.max(10, Math.min(W - 90, c.x + (c.x > W / 2 ? -1 : 1) * (140 + Math.random() * 120)));
    c.ty = Math.max(70, Math.min(H - 200, c.y - 60 + Math.random() * 120));
    if (back) setTimeout(function () { setExpr(c, "curious", 1600); }, 1500);
  }
  var POKES = {
    squish: function (c) { setExpr(c, "surprised", 1100); play(c, "p-squish", 700); fx(c, "fx-bang", "!", 900); },
    giggle: function (c) { setExpr(c, "happy", 1800); play(c, "p-giggle", 1400); fx(c, "fx-note", "♪", 1400); },          // ticklish
    dizzy: function (c) { setExpr(c, "sleepy", 2200); play(c, "dizzy", 2000); },
    flee: function (c) { setExpr(c, "surprised", 1500); fx(c, "fx-bang", "!", 800); dartAway(c, true); },
    poof: function (c) {                                                                                   // vanishes in a puff, turns up somewhere else
      fx(c, "fx-puff", "", 900); c.el.classList.add("p-gone");
      setTimeout(function () {
        var W = window.innerWidth, H = window.innerHeight;
        c.x = c.tx = 20 + Math.random() * (W - 120); c.y = c.ty = 90 + Math.random() * (H - 320); c.hold = Date.now() + 2500;
        c.el.classList.remove("p-gone"); setExpr(c, "wink", 1600); fx(c, "fx-puff", "", 900);
      }, 650);
    },
    boo: function (c) { setExpr(c, "cross", 700); play(c, "p-boo", 900); setTimeout(function () { setExpr(c, "happy", 1200); }, 900); },   // boos you right back
    blush: function (c) { setExpr(c, "happy", 2000); play(c, "p-blush", 2000); fx(c, "fx-heart", "♥", 1500); },
    huff: function (c) { setExpr(c, "cross", 2400); play(c, "p-huff", 1200); fx(c, "fx-cloud", "", 2200); }                         // that's enough now
  };
  var OWN = {
    petunia: [function (c) { setExpr(c, "cross", 1400); gesture(c, "fan"); },                 // fans herself, affronted
              function (c) { setExpr(c, "happy", 1400); gesture(c, "twirl"); },
              function (c) { if (!c.screaming) scream(c); }],
    atticus: [function (c) { gesture(c, "tip"); },                                              // tips his hat, unbothered
              function (c) { setExpr(c, "cross", 1400); c.el.classList.add("bristle"); setTimeout(function () { c.el.classList.remove("bristle"); }, 1100); },
              function (c) { setExpr(c, "happy", 1400); gesture(c, "bow"); }]
  };
  function poke(c) {
    if (c.leaving || c.screaming) return;
    var now = Date.now();
    c.pokes = (now - (c.lastPoke || 0) < 3500) ? (c.pokes || 0) + 1 : 1;
    c.lastPoke = now;
    if (calm()) { setExpr(c, c.pokes > 3 ? "cross" : (Math.random() < 0.5 ? "happy" : "surprised"), 1400); return; }
    if (c.pokes === 4) { POKES.huff(c); return; }                                  // poked four times in a row: cross
    if (c.pokes === 5) { POKES.flee(c); return; }                                  // and again: it's off
    if (c.pokes > 5) { POKES.poof(c); c.pokes = 0; return; }
    var pool = ["squish", "giggle", "dizzy", "flee", "poof", "boo", "blush", "own", "own"];
    var pick = pool[Math.floor(Math.random() * pool.length)];
    if (pick === c.lastReaction) pick = pool[(pool.indexOf(pick) + 1 + Math.floor(Math.random() * 3)) % pool.length];
    c.lastReaction = pick;
    if (pick === "own") { var o = OWN[c.kind] || []; var f = o[Math.floor(Math.random() * o.length)]; if (c.kind === "petunia" && f === o[2] && Math.random() < 0.5) f = o[0]; if (f) f(c); }
    else POKES[pick](c);
    // the other one sometimes finds it funny
    var other = comps.filter(function (x) { return x !== c && !x.leaving; })[0];
    if (other && Math.random() < 0.35) setTimeout(function () { setExpr(other, "happy", 1400); gesture(other, "hop"); }, 500);
  }
  function interesting() {
    var H = window.innerHeight, W = window.innerWidth, list = [];
    var pick = function (sel, weight, kind) {
      document.querySelectorAll(sel).forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom > 60 && r.top < H - 120 && r.right > 0 && r.left < W && r.width > 0) list.push({ r: r, w: weight, kind: kind });
      });
    };
    pick(".keyhole:not(.opened)", 6, "keyhole");
    pick("main figure img, main iframe, .note, .song-card, .medallion", 1, "thing");
    if (!list.length) return null;
    var total = list.reduce(function (s, a) { return s + a.w; }, 0), r = Math.random() * total;
    for (var k = 0; k < list.length; k++) { r -= list[k].w; if (r <= 0) return list[k]; }
    return list[0];
  }
  var nosyT = null;
  function nosy() {
    clearTimeout(nosyT);
    nosyT = setTimeout(function () {
      if (!comps.length) return;
      var idle = Date.now() - lastTouch;
      if (comps.length >= 2 && idle < 30000 && Math.random() < 0.12 && !calm()) {
        companionTag();
      } else if (idle > 30000) {
        comps.forEach(function (c, i) { var h = homeSpot(i); c.tx = h.x; c.ty = h.y; setExpr(c, "sleepy"); });
      } else {
        var c = comps[Math.floor(Math.random() * comps.length)];
        var it = interesting();
        if (it && Math.random() < 0.75) {
          var leftSide = it.r.left > 90;
          c.tx = leftSide ? it.r.left - 70 : it.r.right + 6;
          c.ty = Math.max(70, Math.min(window.innerHeight - 200, it.r.top + it.r.height / 2 - 40));
          c.hold = Date.now() + 3500;
          setExpr(c, it.kind === "keyhole" ? "surprised" : "curious", 2600);
          if (it.kind === "keyhole") setTimeout(function () { setExpr(c, "curious", 2500); gesture(c, "hop"); }, 1200);
        } else if (c.kind === "petunia" && Math.random() < 0.15) {
          scream(c);
        } else if (Math.random() < 0.35) {
          gesture(c, c.kind === "atticus" ? "tip" : "fan");
        } else if (Math.random() < 0.5) {
          setExpr(c, Math.random() < 0.5 ? "wink" : "happy", 1500);
          gesture(c);
        }
      }
      nosy();
    }, 6000 + Math.random() * 5000);
  }
  // the two companions play tag around the screen for a while
  function companionTag() {
    var it = comps[Math.floor(Math.random() * 2)], other = comps[0] === it ? comps[1] : comps[0];
    var W = window.innerWidth, H = window.innerHeight, end = Date.now() + 9000, swapAt = Date.now() + 4500, swapped = false;
    [it, other].forEach(function (c) { c.hold = end; });
    var run = setInterval(function () {
      if (Date.now() > end || comps.indexOf(it) < 0 || comps.indexOf(other) < 0) {
        clearInterval(run);
        [it, other].forEach(function (c, i) { var h = homeSpot(i); c.tx = h.x; c.ty = h.y; c.hold = 0; setExpr(c, "happy", 1500); });
        return;
      }
      if (!swapped && Date.now() > swapAt) { swapped = true; var tmp = it; it = other; other = tmp; gesture(other, "hop"); }
      // the one being chased darts somewhere new; "it" heads straight for them
      other.tx = 20 + Math.random() * (W - 120); other.ty = 80 + Math.random() * (H - 300);
      it.tx = other.x; it.ty = other.y;
      setExpr(other, "surprised"); setExpr(it, "happy");
    }, 700);
  }
  var tick = null;
  function animateCompanions() {
    if (tick) return;
    var step = function (t) {
      if (!comps.length) { tick = null; return; }
      var still = calm();
      comps.forEach(function (c, i) {
        if (still) { var h = homeSpot(i); c.x = h.x; c.y = h.y; }
        else {
          var dx = c.tx - c.x;
          var k = c.hold > Date.now() ? 0.07 : 0.035;
          c.x += dx * k; c.y += (c.ty - c.y) * k;
          if (Math.abs(dx) > 2) c.face = dx > 0 ? -1 : 1;
        }
        var bob = still ? 0 : Math.sin(t / 600 + i * 2) * 6;
        c.el.style.transform = "translate(" + c.x + "px," + (c.y + bob) + "px) scaleX(" + c.face + ")";
      });
      tick = requestAnimationFrame(step);
    };
    tick = requestAnimationFrame(step);
  }
  function goodbye(c) {
    // a happy little wave, then they fade away where they are
    c.leaving = true;
    setExpr(c, "happy");
    c.el.classList.add("leaving");
    setTimeout(function () { c.el.remove(); }, 2300);
  }
  function summon(list) {
    var stay = [];
    comps.forEach(function (c) {
      if (list.indexOf(c.kind) > -1) stay.push(c); else goodbye(c);
    });
    comps = stay;
    list.forEach(function (k) {
      if (!comps.some(function (c) { return c.kind === k; })) comps.push(makeCompanion(k, comps.length));
    });
    comps.forEach(function (c, i) { c.i = i; });
    setLS(CKEY, list.join(","));
    if (bellBtn) bellBtn.classList.toggle("on", list.length > 0);
    if (comps.length) { animateCompanions(); nosy(); }
  }
  document.addEventListener("pointerdown", function (e) {
    lastTouch = Date.now();
    if (!comps.length || calm()) return;
    if (e.target.closest && e.target.closest(".companion, .bell-menu, .bell-btn, .access-panel, .access-btn, .room-tone, .nb-btn, .nb-wrap")) return;
    comps.forEach(function (c, i) {
      if (c.hold > Date.now()) return;
      var side = i === 0 ? -1 : 1;
      c.tx = Math.max(4, Math.min(window.innerWidth - 80, e.clientX + side * 70 - 40));
      c.ty = Math.max(60, Math.min(window.innerHeight - 190, e.clientY - 110));
      if (Math.random() < 0.3) setExpr(c, "curious", 1400);
      else if (c.img.src.indexOf("sleepy") > -1) setExpr(c, "surprised", 1000);
    });
  }, true);
  window.addEventListener("resize", function () { comps.forEach(function (c, i) { var h = homeSpot(i); c.tx = h.x; c.ty = h.y; }); });
  function bell() {
    if (count() < BELL_AT || bellBtn) return;
    bellBtn = document.createElement("button");
    bellBtn.type = "button";
    bellBtn.className = "bell-btn";
    bellBtn.setAttribute("aria-label", "Ring for a ghost");
    bellBtn.setAttribute("aria-expanded", "false");
    bellBtn.innerHTML = '<img src="' + root + 'assets/icons/bell.svg" alt="" width="22" height="24">';
    bellMenu = document.createElement("div");
    bellMenu.className = "bell-menu";
    bellMenu.hidden = true;
    var opts = [["petunia", "Petunia"], ["atticus", "Atticus"], ["petunia,atticus", "Both of them"], ["", "Send them home"]];
    bellMenu.innerHTML = '<p class="access-title">Ring for a ghost</p>' + opts.map(function (o) {
      return '<button type="button" data-c="' + o[0] + '">' + o[1] + "</button>";
    }).join("");
    bellMenu.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      bellMenu.hidden = true; bellBtn.setAttribute("aria-expanded", "false");
      summon(b.getAttribute("data-c") ? b.getAttribute("data-c").split(",") : []);
      if (b.getAttribute("data-c")) emit("bell");
      if (b.getAttribute("data-c")) { try { var r = new Audio(root + "assets/audio/drawer.mp3"); r.volume = 0.3; r.play().catch(function () {}); } catch (err) {} }
    });
    bellBtn.addEventListener("click", function () {
      bellMenu.hidden = !bellMenu.hidden;
      bellBtn.setAttribute("aria-expanded", bellMenu.hidden ? "false" : "true");
      bellBtn.classList.add("ring"); setTimeout(function () { bellBtn.classList.remove("ring"); }, 700);
    });
    document.body.appendChild(bellMenu);
    document.body.appendChild(bellBtn);
    var keep = chosen();
    if (keep.length) { summon(keep); setTimeout(pageReaction, 3500); }
  }
  // the companions have opinions about certain pages
  var REACTIONS = [
    ["ep01-forty-feet-down", { petunia: ["hop", "happy"], atticus: ["tip"] }],          // a Charleston, and a hat tipped to the dancers
    ["ep01-footnotes-pickwick", { atticus: ["tip"], petunia: [null, "curious"] }],      // to Lieutenant Alexander
    ["bonus-spider-diary", { petunia: [null, "happy"], atticus: ["bristle", "cross"] }],// she likes spiders; he itches
    ["ep02-lady-in-black", { petunia: [null, "wink"], atticus: [null, "surprised"] }],
    ["ep03-ether-dome", { petunia: ["fan"], atticus: [null, "sleepy"] }],               // the fumes
    ["ep04-turkey-for-mr-littlefield", { atticus: ["tip"], petunia: ["fan", "surprised"] }],
    ["bonus-padihershef", { petunia: [null, "surprised"], atticus: ["tip"] }],          // a bow to a gentleman of 2,600 years
    ["ep05-worth-his-weight-in-dimes", { atticus: ["tip"], petunia: [null, "happy"] }], // to Mr. Sprague
    ["noticeboard.html", { atticus: ["tip"], petunia: ["fan"] }],
    ["music.html", { petunia: ["hop", "happy"], atticus: ["bow"] }],
    ["ledger.html", { petunia: [null, "wink"], atticus: [null, "curious"] }]
  ];
  function pageReaction() {
    var r = REACTIONS.filter(function (x) { return location.pathname.indexOf(x[0]) > -1; })[0];
    if (!r || calm()) return;
    comps.forEach(function (c, i) {
      var what = r[1][c.kind];
      if (!what) return;
      setTimeout(function () {
        if (what[1]) setExpr(c, what[1], 2200);
        if (what[0] === "bristle") { c.el.classList.add("bristle"); setTimeout(function () { c.el.classList.remove("bristle"); }, 1400); }
        else if (what[0]) gesture(c, what[0]);
      }, i * 900);
    });
  }
  window.PeculiariumCurios.bell = bell;
  window.PeculiariumCurios.summon = summon;
  window.PeculiariumCurios.tag = function () { if (comps.length >= 2) companionTag(); };
  window.PeculiariumCurios.scream1 = function () { comps.forEach(function (c) { if (c.kind === "petunia") { c.screaming = false; scream(c); } }); };
  window.PeculiariumCurios.companions = function () { return comps; };
  window.PeculiariumCurios.setExpr = setExpr;
  window.PeculiariumCurios.gesture = gesture;
  window.PeculiariumCurios.calm = calm;
  window.PeculiariumCurios.whispers = WHISPERS;
  window.PeculiariumCurios.scream = function () { comps.forEach(scream); };


  /* ---------- messages from beyond: Atticus's spirit board, Petunia's necrophone ---------- */
  // Each message arrives once, when its moment comes. Lines are drafts for Marie to approve.
  // via "board": spelled out letter by letter (Atticus). via "phone": typed through crackle (Petunia).
  var MESSAGES = [
    { id: "a-hello", via: "board", when: "found1", text: "HELLO. DONT TELL HER I USE THIS." },
    { id: "p-hello", via: "phone", when: "found2", text: "This is an acoustic instrument, not an occult one. Can you hear me? Good. Ignore the board. Atticus believes in it, which is his business." },
    { id: "p-bell", via: "phone", when: "bell", text: "You rang. Please do not let Atticus tap the glass. He fogs it." },
    { id: "a-board", via: "board", when: "found4", text: "SHE SAYS IT IS NONSENSE. SHE OWNS TWO." },
    { id: "p-waltz", via: "phone", when: "waltz", text: "He trod on my hem twice. Do not mention it to him." },
    { id: "p-edison", via: "phone", when: "found6", text: "Mr. Edison never finished his apparatus. I finished mine. Mostly." },
    { id: "a-paradox", via: "board", when: "paradox", text: "WHICH OF US WAS THE REAL ONE" },
    { id: "p-scream", via: "phone", when: "scream", text: "I apologise for nothing. Good acoustics demand volume." },
    { id: "a-night", via: "board", when: "witching", text: "STILL UP? SO AM I. ALWAYS." },
    { id: "a-proud", via: "board", when: "found10", text: "SHE IS PROUD OF YOU. SHE WONT SAY IT. GOODBYE" }
  ];
  var MKEY = "pec-messages";
  var got = {};
  try { got = JSON.parse(localStorage.getItem(MKEY) || "{}") || {}; } catch (e) { got = {}; }
  var saveMsgs = function () { try { localStorage.setItem(MKEY, JSON.stringify(got)); } catch (e) {} };
  // Messages no longer pop up (Marie, 7 Dec). They wait at the seance table (seance.html, from Extras);
  // a small candle by Extras in the menu says one is waiting. A message earned by finding a specimen
  // is also read out on that specimen's card, right there.
  var WKEY = "pec-waiting";
  var waiting = [];
  try { waiting = JSON.parse(localStorage.getItem(WKEY) || "[]") || []; } catch (e) { waiting = []; }
  var saveWaiting = function () { try { localStorage.setItem(WKEY, JSON.stringify(waiting)); } catch (e) {} };
  var showing = false;
  function emit(when) {
    if (location.pathname.indexOf("backstage") > -1) return; // testing doesn't use up real messages
    var added = false;
    MESSAGES.forEach(function (m) {
      if (m.when === when && !got[m.id] && waiting.indexOf(m.id) < 0) { waiting.push(m.id); added = true; }
    });
    if (added) { saveWaiting(); candle(); }
  }
  function markReceived(m) {
    got[m.id] = Date.now(); saveMsgs();
    var i = waiting.indexOf(m.id);
    if (i > -1) { waiting.splice(i, 1); saveWaiting(); }
    candle();
  }
  // the message (if any) that this specimen count earns, to read on the card
  function messageForCard(n) {
    var m = MESSAGES.filter(function (x) { return x.when === "found" + n && !got[x.id]; })[0];
    if (!m) return "";
    markReceived(m);
    return '<p class="sc-beyond"><img src="' + root + "assets/icons/" + (m.via === "board" ? "planchette" : "necrophone") + '.svg" alt="" width="30" height="30"><span>' +
      (m.via === "board" ? "Meanwhile, Atticus's spirit board twitches:" : "Meanwhile, Petunia's necrophone crackles:") + '</span> <em class="' + (m.via === "board" ? "board-text" : "phone-text") + '">' + m.text + "</em></p>";
  }
  // a candle by Extras in the menu while anything waits at the table
  function candle() {
    var on = waiting.length > 0;
    document.querySelectorAll('nav.site-nav a[href$="extras.html"]').forEach(function (a) {
      var c = a.querySelector(".nav-candle");
      if (on && !c) { a.insertAdjacentHTML("beforeend", '<span class="nav-candle" aria-hidden="true"></span><span class="sr-only"> (a message is waiting)</span>'); }
      if (!on && c) { c.remove(); var sr = a.querySelector(".sr-only"); if (sr) sr.remove(); }
    });
    var d = document.getElementById("seance-drawer-note");
    if (d) {
      var n = MESSAGES.filter(function (m) { return got[m.id]; }).length;
      d.innerHTML = on ? '<span class="nav-candle" aria-hidden="true"></span> ' + (waiting.length === 1 ? "A message is waiting for you." : waiting.length + " messages are waiting for you.")
        : (n ? n + " of " + MESSAGES.length + " messages received so far." : "");
      var link = d.closest("a"); if (link) link.classList.toggle("is-waiting", on);
    }
    buildSeance();
  }
  var LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("");
  function boardHTML() {
    var row1 = LETTERS.slice(0, 13), row2 = LETTERS.slice(13);
    var arc = function (row, cy, r) {
      return row.map(function (L, i) {
        var a = Math.PI * (0.85 - 0.7 * i / (row.length - 1));
        return '<span class="bl" data-l="' + L + '" style="left:' + (50 + Math.cos(a) * r).toFixed(1) + "%;top:" + (cy - Math.sin(a) * r * 0.55).toFixed(1) + '%">' + L + "</span>";
      }).join("");
    };
    var nums = "1234567890".split("").map(function (n, i) { return '<span class="bl" data-l="' + n + '" style="left:' + (22 + i * 6.2) + '%;top:74%">' + n + "</span>"; }).join("");
    return '<div class="spirit-board"><span class="bl yes" data-l="YES" style="left:12%;top:12%">YES</span><span class="bl no" data-l="NO" style="left:88%;top:12%">NO</span>' +
      arc(row1, 46, 40) + arc(row2, 62, 34) + nums +
      '<span class="bl bye" data-l="GOODBYE" style="left:50%;top:88%">GOODBYE</span><img class="planchette" src="' + root + 'assets/icons/planchette.svg" alt=""></div>';
  }
  function receive(m, fresh, onClose) {
    showing = true;
    if (fresh) markReceived(m);
    var wrap = document.createElement("div");
    wrap.className = "beyond-wrap";
    wrap.setAttribute("role", "dialog");
    wrap.setAttribute("aria-modal", "true");
    wrap.setAttribute("aria-label", m.via === "board" ? "A message on the spirit board" : "A message on the necrophone");
    var inner = m.via === "board"
      ? '<p class="sc-kicker">The spirit board</p>' + boardHTML() + '<p class="beyond-text board-text" aria-live="polite"></p><p class="beyond-from">— A.</p>'
      : '<p class="sc-kicker">The necrophone</p><div class="necro"><img src="' + root + 'assets/icons/necrophone.svg" alt="" width="120" height="120"><div class="signal"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><p class="beyond-text phone-text" aria-live="polite"></p><p class="beyond-from">— P. P.</p>';
    wrap.innerHTML = '<div class="beyond-card">' + inner + '<button type="button" class="sc-close">Close</button></div>';
    var closed = false;
    var close = function () { closed = true; wrap.remove(); showing = false; buildMessages(); if (onClose) setTimeout(onClose, 500); };
    wrap.querySelector(".sc-close").addEventListener("click", close);
    wrap.addEventListener("click", function (e) { if (e.target === wrap) close(); });
    document.body.appendChild(wrap);
    var out = wrap.querySelector(".beyond-text");
    if (calm()) { out.textContent = m.text; return; }
    if (m.via === "phone") {
      try { var cr = new Audio(root + "assets/audio/crackle.mp3"); cr.volume = 0.2; cr.play().catch(function () {}); } catch (e) {}
      var k = 0;
      var type = function () { if (closed) return; out.textContent = m.text.slice(0, ++k); if (k < m.text.length) setTimeout(type, 38 + Math.random() * 50); else wrap.querySelector(".necro").classList.add("done"); };
      setTimeout(type, 700);
      return;
    }
    // the planchette glides from letter to letter
    var board = wrap.querySelector(".spirit-board"), pl = board.querySelector(".planchette");
    var steps = [], words = m.text.split(" ");
    words.forEach(function (w, wi) {
      if (w === "YES" || w === "NO" || w === "GOODBYE") steps.push({ l: w, show: w + (wi < words.length - 1 ? " " : "") });
      else w.split("").forEach(function (ch, ci) {
        var L = ch.toUpperCase();
        var show = ch + (ci === w.length - 1 && wi < words.length - 1 ? " " : "");
        if (/[A-Z0-9]/.test(L)) steps.push({ l: L, show: show }); else steps.push({ l: null, show: show });
      });
    });
    var s = 0, shown = "";
    var move = function () {
      if (closed) return;
      if (s >= steps.length) { pl.classList.add("rest"); return; }
      var st = steps[s++];
      shown += st.show;
      if (!st.l) { out.textContent = shown; setTimeout(move, 80); return; }
      var target = board.querySelector('[data-l="' + st.l + '"]');
      pl.style.left = target.style.left; pl.style.top = target.style.top;
      setTimeout(function () { if (!skipped) out.textContent = shown; target.classList.add("lit"); setTimeout(function () { target.classList.remove("lit"); }, 250); }, 280);
      setTimeout(move, skipped ? 0 : 450);
    };
    // tap the board to let the spirit hurry up
    var skipped = false;
    board.addEventListener("click", function () { skipped = true; out.textContent = m.text; pl.classList.add("rest"); s = steps.length; });
    setTimeout(move, 600);
  }
  // the ledger lists every message received, to read again
  function buildMessages() {
    var box = document.getElementById("beyond-log");
    if (!box) return;
    var have = MESSAGES.filter(function (m) { return got[m.id]; });
    box.innerHTML = have.length ? "" : '<li class="none">Nothing yet. Keep looking, and keep listening.</li>';
    have.forEach(function (m) {
      var li = document.createElement("li");
      li.innerHTML = '<button type="button"><img src="' + root + "assets/icons/" + (m.via === "board" ? "planchette" : "necrophone") + '.svg" alt="" width="26" height="26"> ' +
        (m.via === "board" ? "From Atticus, on the spirit board" : "From Petunia, on the necrophone") + "</button>";
      li.querySelector("button").addEventListener("click", function () { receive(m, false); });
      box.appendChild(li);
    });
    var more = document.getElementById("beyond-count");
    if (more) more.textContent = have.length + " of " + MESSAGES.length + " messages received";
  }
  // ---------- the seance table (seance.html) ----------
  var ANSWERS = ["YES", "NO", "PERHAPS", "ASK HER", "NOT TONIGHT", "THE SPIDERS KNOW", "ASK AGAIN AFTER MIDNIGHT",
    "I WAS NOT LISTENING", "YES BUT DONT TELL HER", "NO AND DONT ASK HER EITHER", "WHO WANTS TO KNOW", "IT IS IN THE DRAWER",
    "SOONER THAN YOU THINK", "LOOK BEHIND YOU. ONLY JOKING", "THE BOARD IS TIRED. GOODBYE"];
  var KEYWORDS = [
    [/petunia|pickman/i, "SHE IS LISTENING"], [/atticus/i, "PRESENT"], [/love|marry|kiss/i, "ASK HER YOURSELF"],
    [/ghost|haunt|spirit/i, "WE PREFER RESIDENTS"], [/dead|die|death/i, "IT IS NOT SO BAD. THE HOURS ARE GOOD"],
    [/episode|next|when/i, "SUNDAY. ALWAYS SUNDAY"], [/^\s*(hi|hello|hey)\b/i, "HELLO"]
  ];
  var INTERRUPT = [
    "That board is a parlour game. If you want a real answer, ask me. I won't give you one, but it will be real.",
    "Atticus, stop pushing the little pointer. I can hear it scraping from here.",
    "For the record, I disagree with whatever he just said.",
    "He spelt that correctly for once. I'm almost proud.",
    "Please don't encourage him. He'll be at it all night."
  ];
  // backstage reads these to list draft lines for Marie's Keep / Change pass
  window.PeculiariumCurios.drafts = { messages: MESSAGES, answers: ANSWERS, keywords: KEYWORDS.map(function (k) { return [String(k[0]), k[1]]; }), interrupt: INTERRUPT };
  var asked = 0;
  function askBoard(q) {
    if (showing) return;
    q = (q || "").trim();
    var text = !q ? "ASK ME SOMETHING" : null;
    if (!text) KEYWORDS.some(function (k) { if (k[0].test(q)) { text = k[1]; return true; } return false; });
    if (!text || Math.random() < 0.35) text = ANSWERS[Math.floor(Math.random() * ANSWERS.length)];
    asked++;
    var interrupt = q && (asked === 2 || Math.random() < 0.2);
    receive({ id: "ask", via: "board", text: text }, false, interrupt ? function () {
      receive({ id: "interrupt", via: "phone", text: INTERRUPT[Math.floor(Math.random() * INTERRUPT.length)] }, false);
    } : null);
  }
  function buildSeance() {
    var box = document.getElementById("seance-waiting");
    if (!box) return;
    box.innerHTML = "";
    var ms = waiting.map(function (id) { return MESSAGES.filter(function (x) { return x.id === id; })[0]; }).filter(Boolean);
    if (!ms.length) { box.innerHTML = '<li class="none">Nothing is waiting. The candle by Extras in the menu lights up when something comes through.</li>'; return; }
    // when something has come through, it goes to the top of the table, above the spirit board
    var head = box.previousElementSibling, ask = document.getElementById("ask-board"), askHead = ask;
    while (askHead && askHead.tagName !== "H2") askHead = askHead.previousElementSibling;
    if (head && head.tagName === "H2" && askHead && head.compareDocumentPosition(askHead) & 4) {
      askHead.parentNode.insertBefore(head, askHead); askHead.parentNode.insertBefore(box, askHead);
    }
    ms.forEach(function (m) {
      var li = document.createElement("li");
      li.innerHTML = '<button type="button" class="seance-waiting-btn"><img src="' + root + "assets/icons/" + (m.via === "board" ? "planchette" : "necrophone") + '.svg" alt="" width="30" height="30"> ' +
        (m.via === "board" ? "The spirit board is moving…" : "The necrophone is crackling…") + "</button>";
      li.querySelector("button").addEventListener("click", function () { receive(m, true); });
      box.appendChild(li);
    });
  }
  function seanceTable() {
    var f = document.getElementById("ask-board");
    if (!f) return;
    f.addEventListener("submit", function (e) { e.preventDefault(); var i = f.querySelector("input"); askBoard(i.value); i.value = ""; });
  }
  window.PeculiariumCurios.ask = askBoard;
  window.PeculiariumCurios.emit = emit;
  window.PeculiariumCurios.receiveById = function (id) { var m = MESSAGES.filter(function (x) { return x.id === id; })[0]; if (m) receive(m, false); };
  window.PeculiariumCurios.messages = MESSAGES;

  /* ---------- after midnight in Boston ---------- */
  function witching() {
    var h;
    try { h = parseInt(new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hour: "numeric", hourCycle: "h23" }).format(new Date()), 10); }
    catch (e) { h = new Date().getHours(); }
    if (h >= 0 && h < 4) {
      html.classList.add("witching");
      emit("witching");
      var foot = document.querySelector("footer.site .wrap");
      if (foot) {
        var n = document.createElement("p");
        n.className = "margin-note witching-note";
        n.textContent = "After midnight the cabinet is never quite still.";
        foot.insertBefore(n, foot.firstChild);
      }
    }
  }

  /* ---------- a crackle from the record cabinet ---------- */
  function crackle() {
    if (path.slice(-"music.html".length) !== "music.html") return;
    var once = function () {
      document.removeEventListener("pointerdown", once, true);
      if (calm() || Math.random() > 0.5) return;
      try { var a = new Audio(root + "assets/audio/crackle.mp3"); a.volume = 0.35; a.play().catch(function () {}); } catch (e) {}
    };
    document.addEventListener("pointerdown", once, true);
  }

  /* ---------- the invitation, on the home page ---------- */
  function invite() {
    if (!/(^|\/)(index\.html)?$/.test(location.pathname) || complete()) return;
    // the note sits right under the study and the welcome, where a first visitor is already looking
    var main = document.querySelector("main");
    var lede = main && main.querySelector(".lede");
    var spot = lede ? lede.nextElementSibling : main && main.querySelector("h2");
    if (!spot) return;
    var n = count();
    var W = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"];
    var word = function (k) { return W[k] || String(k); };
    var h = document.createElement("p");
    h.className = "margin-note invite-note";
    h.innerHTML = '<span class="sr-only">A handwritten note: </span>' +
      (n ? "You have found " + word(n) + " of my " + word(SPECIMENS.length) + " specimens. The rest are still hiding. " :
           "I have hidden " + word(SPECIMENS.length) + " specimens around this cabinet, each behind a little brass keyhole. The first is on this very page, beside Season 1. Every other page that hides one has a note from me. ") +
      '<a href="' + root + 'ledger.html">The ledger keeps count.</a>';
    spot.parentNode.insertBefore(h, spot);
  }

  window.PeculiariumCurios.escape = letGhostOut;
  window.PeculiariumCurios.escapes = function () { return Object.keys(ESCAPES); };
  window.PeculiariumCurios.paradox = function (k) { paradoxing = false; paradox(k); };
  window.PeculiariumCurios.ooo = function () { try { var o = new Audio(root + "assets/audio/ghost-ooo.mp3"); o.volume = 0.55; o.play(); } catch (e) {} };
  function start() {
    buildMessages();
    // catch up on anything already earned (for example, specimens found before messages existed)
    for (var n = 1; n <= count(); n++) emit("found" + n);
    candle();
    seanceTable();
    bell();
    themeToggle();
    themePlayer();
    invite();
    placeKeyholes();
    buildLedger();
    lockedDrawer();
    ghostTrick();
    witching();
    crackle();
  }

  /* ---------- Extras: some drawers stay locked until the visitor finds what they belong to ---------- */
  (function () {
    var path = location.pathname;
    var mark = function (k) { try { localStorage.setItem(k, "1"); } catch (e) {} };
    if (/\/noticeboard(\.html)?$/.test(path)) mark("pec-been-board");
    if (/\/seance(\.html)?$/.test(path)) mark("pec-been-seance");
    if (/\/ep03-ether-dome(\.html)?$/.test(path)) mark("pec-been-ep3");
    var tiles = document.querySelectorAll(".cabinet .drawer[data-lock]");
    if (!tiles.length) return;
    var get = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
    var msgs = 0; try { msgs = Object.keys(JSON.parse(get("pec-messages") || "{}")).length; } catch (e) {}
    var open = {
      ledger: function () { return count() > 0; },
      seance: function () { return count() > 0 || msgs > 0 || get("pec-been-seance") === "1" || get("pec-seen-planchette") === "1"; },
      ether: function () { return get("pec-been-ep3") === "1"; },
      board: function () { return get("pec-been-board") === "1"; }
    };
    var was = {}; try { was = JSON.parse(get("pec-extras-open") || "{}") || {}; } catch (e) {}
    var locked = 0, changed = false;
    tiles.forEach(function (t) {
      var id = t.getAttribute("data-lock"), test = open[id];
      if (!test || test()) {
        if (!was[id]) { was[id] = 1; changed = true; if (!html.classList.contains("calm")) t.classList.add("just-opened"); }
        return;
      }
      locked++;
      t.setAttribute("data-href", t.getAttribute("href"));
      t.removeAttribute("href");
      t.classList.add("is-locked");
      var clue = document.createElement("span");
      clue.className = "drawer-clue";
      clue.innerHTML = '<img src="' + root + 'assets/icons/keyhole.svg" alt="" width="12" height="16"><span class="sr-only">Locked. </span>';
      clue.appendChild(document.createTextNode(" " + t.getAttribute("data-clue")));
      t.appendChild(clue);
      t.addEventListener("click", function () { t.classList.remove("rattle"); void t.offsetWidth; t.classList.add("rattle"); });
    });
    if (changed) { try { localStorage.setItem("pec-extras-open", JSON.stringify(was)); } catch (e) {} }
    var note = document.getElementById("extras-lock-note");
    if (note) note.hidden = locked === 0;
  })();
  if (document.readyState !== "loading") start();
  else document.addEventListener("DOMContentLoaded", start);
})();

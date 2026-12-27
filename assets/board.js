/* Petunia's Peculiarium: the notice board.
   Notes come from the board helper (api_url in data/notes.json) when it is set,
   otherwise from the notes listed in data/notes.json.
   On noticeboard.html visitors can pin a note; it lands with a thunk and a sparkle. */
(function () {
  var full = document.getElementById("cork");
  var mini = document.getElementById("cork-mini");
  var board = full || mini;
  if (!board) return;
  var here = document.currentScript ? document.currentScript.src.replace(/assets\/board\.js.*$/, "") : "";
  var COLOURS = ["bone", "sage", "rose", "ochre", "lilac", "blue"];
  var REPLIES = [
    "Pinned. I shall read it by lamplight.",
    "There. Fixed fast with a good brass pin.",
    "Splendid. The board is better dressed already.",
    "Received, and pinned where the draught can't take it.",
    "Oh, I do like that one. Pinned.",
    "Into the cabinet's memory it goes."
  ];
  var STICKERS = [
    ["heart", "Anatomical heart", "png"], ["brain", "Brain", "png"], ["eyeball", "Eyeball", "png"], ["skull", "Skull", "png"],
    ["lungs", "Lungs", "png"], ["kidneys", "Kidneys", "png"], ["liver", "Liver", "png"], ["stomach", "Stomach", "png"],
    ["hand-bones", "Bones of the hand", "png"], ["spine", "Spine", "png"], ["ribcage", "Ribcage", "png"], ["uterus", "Uterus", "png"],
    ["eyeball-jar", "Eyeball in a jar", "png"], ["heart-jar", "Heart in a jar", "png"], ["jar-ghost", "The ghost in the jar", "png"],
    ["gravestone-death-head", "Death's-head gravestone", "png"], ["gravestone-willow", "Willow gravestone", "png"],
    ["gravestone-cross", "Mossy cross", "png"], ["gravestone-leaning", "Leaning headstone", "png"], ["obelisk", "Obelisk", "png"],
    ["coffin", "Coffin", "png"], ["raven-perched", "Raven", "png"], ["cemetery-lantern", "Cemetery lantern", "png"],
    ["candle", "Candle"], ["key", "Cabinet key"], ["moth", "Moth"], ["spider", "Mr. Adams's spider"], ["dime", "A dime"],
    ["pocket-watch", "Pocket watch"], ["cannonball", "Fort Warren cannonball"], ["dance-card", "Pickwick dance card"],
    ["raven", "Little raven"], ["skull-ornament", "Skull ornament"], ["holly", "Holly"], ["snowflake", "Snowflake"],
    // collectors only: unlocked by finding every hidden specimen
    ["wax-seal", "Collector's wax seal", "svg", true], ["drifting-ghost", "The ghost who got out", "svg", true]
  ];
  var SEAL = " \u2766";
  // the writer's rank that day travels in the name: " \u2767" and its place in the one ladder (assets/keep.js), before any seal.
  // Notes from before 27 Dec 2026 have 1, 2 or 3 for three, six or all ten jars, or only a seal, which is worth a House Pupil's marks
  var RANKS = window.PeculiariumKeep ? window.PeculiariumKeep.ladder().map(function (r) { return r.name; }) : [], SEALED = 2;
  var rankFor = function () {
    var K = window.PeculiariumKeep; return K && window.PeculiariumCurios ? K.rank().level : 0;
  };
  var isCollector = function () { try { return localStorage.getItem("pec-collector") === "1"; } catch (e) { return false; } };
  var stickerSrc = function (name) {
    for (var k = 0; k < STICKERS.length; k++) if (STICKERS[k][0] === name) return here + "assets/stickers/" + name + "." + (STICKERS[k][2] || "svg") + (STICKERS[k][2] === "png" ? "?v=3" : "");
    return "";
  };
  var layer = null;
  function stickerEl(s) {
    var src = stickerSrc(s.sticker);
    if (!src) return null;
    var img = document.createElement("img");
    img.className = "sticker";
    img.src = src; img.alt = "";
    if (s.id) img.dataset.id = s.id;
    img.style.left = s.x + "%"; img.style.top = s.y + "%";
    img.style.setProperty("--r", ((((s.id || 1) * 53) % 31) - 15) + "deg");
    return img;
  }
  var api = "";
  var count = 0;

  var esc = function (s) {
    return String(s || "").replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  };
  var safeLink = function (u) { return /^https?:\/\//i.test(u || "") ? u : ""; };

  function deckle(seed) {
    // a slightly torn, irregular paper edge, the same for the same note every time
    var s = seed * 9301 + 49297, rnd = function () { s = (s * 9301 + 49297) % 233280; return s / 233280; };
    var pts = [], k, n = 9;
    for (k = 0; k <= n; k++) pts.push((k / n * 100).toFixed(1) + "% " + (rnd() * 2.2).toFixed(1) + "%");
    for (k = 1; k <= n; k++) pts.push((100 - rnd() * 1.8).toFixed(1) + "% " + (k / n * 100).toFixed(1) + "%");
    for (k = n - 1; k >= 0; k--) pts.push((k / n * 100).toFixed(1) + "% " + (100 - rnd() * 2.6).toFixed(1) + "%");
    for (k = n - 1; k >= 1; k--) pts.push((rnd() * 1.8).toFixed(1) + "% " + (k / n * 100).toFixed(1) + "%");
    return "polygon(" + pts.join(",") + ")";
  }

  function noteEl(n, i) {
    var el = document.createElement("article");
    var colour = COLOURS.indexOf(n.colour) >= 0 ? n.colour : COLOURS[i % COLOURS.length];
    var seed = (n.id || i + 1) + (n.message || "").length;
    var tilt = (((n.id || i) * 37) % 9) - 4;
    el.className = "note " + colour;
    el.style.setProperty("--tilt", tilt + "deg");
    el.style.setProperty("--delay", Math.min(i, 12) * 0.08 + "s");
    el.style.setProperty("--fx", (20 + (seed * 13) % 60) + "%");
    el.style.setProperty("--fy", (15 + (seed * 29) % 70) + "%");
    var link = safeLink(n.link);
    var name = String(n.name || "");
    var sealed = name.slice(-SEAL.length) === SEAL;
    if (sealed) name = name.slice(0, -SEAL.length);
    var rank = 0, rm = name.match(/ \u2767([1-9])$/);
    if (rm) { rank = +rm[1]; name = name.slice(0, -3); }
    if (sealed && !rank) rank = SEALED;
    if (!RANKS[rank]) rank = 0;
    el.innerHTML = '<div class="paper" style="clip-path:' + deckle(seed) + '">' +
      '<p class="msg">' + esc(n.message) + "</p>" +
      (link ? '<p class="att"><a href="' + esc(link) + '" rel="nofollow noopener ugc" target="_blank">&#128206; See what they pinned</a></p>' : "") +
      '<p class="sig"><span class="sr-only">Signed </span>' + esc(name || "A visitor") + (rank ? ' <span class="rank' + (rank === RANKS.length - 1 ? " r3" : "") + '">' + RANKS[rank] + "</span>" : "") + "</p></div>" +
      (sealed ? '<img class="seal" src="' + here + 'assets/stickers/wax-seal.svg" alt="Sealed with a collector\'s wax seal">' : "");
    return el;
  }

  function render(all) {
    board.innerHTML = "";
    layer = document.createElement("div");
    layer.className = "sticker-layer";
    layer.setAttribute("aria-hidden", "true");
    board.appendChild(layer);
    var notes = all.filter(function (n) { return n.kind !== "sticker"; });
    all.filter(function (n) { return n.kind === "sticker"; }).slice(0, mini ? 8 : 30).forEach(function (s) { // newest first; older ones fall off
      var el = stickerEl(s); if (el) layer.appendChild(el);
    });
    var list = notes.slice(0, mini ? 3 : 200);
    list.forEach(function (n, i) { board.appendChild(noteEl(n, i)); });
    if (mini) {
      var invite = document.createElement("article");
      invite.className = "note invite";
      invite.style.setProperty("--tilt", "3deg");
      invite.style.setProperty("--delay", list.length * 0.08 + "s");
      invite.innerHTML = '<div class="paper" style="clip-path:' + deckle(7) + '"><p class="msg">Leave your greeting here!</p><p class="sig">you?</p></div>';
      board.appendChild(invite);
    }
    count = notes.length;
  }

  fetch(here + "data/notes.json", { cache: "no-store" })
    .then(function (r) { return r.json(); })
    .then(function (cfg) {
      api = cfg.api_url || "";
      var local = (cfg.notes || []).slice().reverse();
      if (!api) { render(local); return setupForm(); }
      return fetch(api.replace(/\/$/, "") + "/notes")
        .then(function (r) { return r.json(); })
        .then(function (d) { render(d.notes && d.notes.length ? d.notes : local); })
        .catch(function () { render(local); })
        .then(setupForm);
    })
    .catch(function () {
      board.innerHTML = '<p class="empty">The board is being re-pinned. Do come back.</p>';
    });

  /* ---------- the pinning ---------- */

  function thunk() {
    try {
      var A = window.AudioContext || window.webkitAudioContext;
      var ctx = new A();
      var t = ctx.currentTime;
      // the pin going into cork: a short, low knock
      var o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "triangle"; o.frequency.setValueAtTime(190, t); o.frequency.exponentialRampToValueAtTime(70, t + 0.12);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.5, t + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.16);
      o.connect(g).connect(ctx.destination); o.start(t); o.stop(t + 0.2);
      // a little brass ting after
      [1318.5, 1975.5].forEach(function (f, k) {
        var o2 = ctx.createOscillator(), g2 = ctx.createGain(), s = t + 0.14 + k * 0.09;
        o2.type = "sine"; o2.frequency.value = f;
        g2.gain.setValueAtTime(0.0001, s); g2.gain.exponentialRampToValueAtTime(0.12, s + 0.01); g2.gain.exponentialRampToValueAtTime(0.0001, s + 0.6);
        o2.connect(g2).connect(ctx.destination); o2.start(s); o2.stop(s + 0.7);
      });
    } catch (e) {}
  }

  function sparkle(el) {
    var r = el.getBoundingClientRect();
    var cx = r.left + r.width / 2, cy = r.top + 14;
    for (var k = 0; k < 14; k++) {
      var s = document.createElement("span");
      s.className = "spark";
      var ang = (Math.PI * 2 * k) / 14, d = 40 + Math.random() * 40;
      s.style.left = cx + "px"; s.style.top = cy + "px";
      s.style.setProperty("--dx", Math.cos(ang) * d + "px");
      s.style.setProperty("--dy", Math.sin(ang) * d + "px");
      document.body.appendChild(s);
      setTimeout(function (n) { return function () { n.remove(); }; }(s), 900);
    }
  }

  function toast(text) {
    var t = document.createElement("div");
    t.className = "petunia-toast";
    t.innerHTML = '<span class="pp">P.P.</span> ' + esc(text);
    document.body.appendChild(t);
    setTimeout(function () { t.classList.add("bye"); }, 3800);
    setTimeout(function () { t.remove(); }, 4500);
  }

  // Send a note or sticker. If the browser blocks the helper's reply (the site
  // not yet on https), send it again in "no-cors" mode: it still arrives, we
  // just can't read the answer, so we trust it went up.
  function send(data) {
    var url = api.replace(/\/$/, "") + "/notes";
    return fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
      .then(function (r) { return r.json().then(function (j) { return { ok: r.ok, j: j }; }); })
      .catch(function () {
        return fetch(url, { method: "POST", mode: "no-cors", headers: { "Content-Type": "text/plain" }, body: JSON.stringify(data) })
          .then(function () { return { ok: true, j: { ok: true, note: data, blind: true } }; });
      });
  }

  function setupForm() {
    var btn = document.getElementById("pin-a-note");
    var dlg = document.getElementById("pin-form");
    if (!btn || !dlg) return;
    if (!api) {
      btn.textContent = "Pinning opens very soon";
      btn.classList.add("waiting");
      btn.removeAttribute("href");
      return;
    }
    var form = dlg.querySelector("form");
    var msg = form.querySelector("[name=message]");
    var left = form.querySelector(".left");
    var err = form.querySelector(".err");
    var paper = form.querySelector(".paper-preview");
    var open = function () {
      dlg.hidden = false;
      document.body.classList.add("pinning");
      setTimeout(function () { form.querySelector("[name=name]").focus(); }, 50);
    };
    var close = function () { dlg.hidden = true; document.body.classList.remove("pinning"); };
    btn.addEventListener("click", function (e) { e.preventDefault(); open(); });
    dlg.querySelector(".close").addEventListener("click", close);
    dlg.addEventListener("click", function (e) { if (e.target === dlg) close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !dlg.hidden) close(); });
    if (location.hash === "#pin") open();

    if (isCollector()) {
      var opt = document.createElement("label");
      opt.className = "seal-opt";
      opt.innerHTML = '<input type="checkbox" name="seal" checked> <img src="' + here + 'assets/stickers/wax-seal.svg" alt=""> Seal it with my collector\'s seal';
      var submit = form.querySelector("button[type=submit]");
      submit.parentNode.insertBefore(opt, submit);
    }
    msg.addEventListener("input", function () { left.textContent = 400 - msg.value.length; });
    form.querySelectorAll("[name=colour]").forEach(function (r) {
      r.addEventListener("change", function () { paper.className = "paper-preview " + r.value; });
    });

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      err.textContent = "";
      var sealIt = form.querySelector("[name=seal]");
      var data = {
        name: (function () {   // forty letters at most, the marks included
          var sealing = !!(sealIt && sealIt.checked), r = rankFor(), tail = (r ? " \u2767" + r : "") + (sealing ? SEAL : "");
          return tail ? (form.name.value.trim().slice(0, 40 - tail.length) || (sealing ? "A collector" : "A visitor")) + tail : form.name.value;
        })(),
        message: msg.value,
        link: form.link.value,
        colour: (form.querySelector("[name=colour]:checked") || {}).value,
        website: form.website.value
      };
      if (data.message.trim().length < 2) { err.textContent = "The note is blank, dear. Write something first."; return; }
      var go = form.querySelector("button[type=submit]");
      go.disabled = true; go.textContent = "Pinning...";
      send(data)
        .then(function (res) {
          go.disabled = false; go.textContent = "Pin it to the board";
          if (!res.ok || !res.j.ok) { err.textContent = (res.j && res.j.error) || "The pin slipped. Try once more?"; return; }
          var n = res.j.note || data;
          close();
          form.reset(); left.textContent = "400"; paper.className = "paper-preview bone";
          var el = noteEl(n, 0);
          el.classList.add("fresh");
          el.style.setProperty("--delay", "0s");
          board.insertBefore(el, layer ? layer.nextSibling : board.firstChild);
          el.scrollIntoView({ behavior: "smooth", block: "center" });
          setTimeout(function () { thunk(); sparkle(el); }, 520);
          setTimeout(function () { toast(REPLIES[Math.floor(Math.random() * REPLIES.length)]); }, 700);
        })
        .catch(function () {
          go.disabled = false; go.textContent = "Pin it to the board";
          err.textContent = "The pin slipped. Try once more?";
        });
    });
    setupStickers();
  }

  function slap() {
    try {
      var A = window.AudioContext || window.webkitAudioContext, ctx = new A(), t = ctx.currentTime;
      var len = Math.floor(ctx.sampleRate * 0.18), buf = ctx.createBuffer(1, len, ctx.sampleRate), d = buf.getChannelData(0);
      for (var k = 0; k < len; k++) d[k] = (Math.random() * 2 - 1) * Math.pow(1 - k / len, 3);
      var src = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
      f.type = "bandpass"; f.frequency.setValueAtTime(2400, t); f.frequency.exponentialRampToValueAtTime(500, t + 0.15);
      g.gain.value = 0.6; src.buffer = buf; src.connect(f).connect(g).connect(ctx.destination); src.start(t);
    } catch (e) {}
  }

  // Peel the stickers off (or put them back) so they never hide a note. Remembered on this device.
  function setupPeel() {
    var b = document.getElementById("peel-stickers");
    if (!b || !full) return;
    var KEY = "pec-peeled", on = false;
    try { on = localStorage.getItem(KEY) === "1"; } catch (e) {}
    var paint = function () {
      full.classList.toggle("peeled", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
      b.innerHTML = on ? "&#10022; Put the stickers back" : "&#9851; Peel off the stickers";
    };
    b.addEventListener("click", function () {
      on = !on; paint();
      try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) {}
    });
    paint();
  }
  setupPeel();

  // Curator only: tap a sticker to remove it or move it. Needs the curator key saved on backstage.
  function setupTidy() {
    var key = "";
    try { key = localStorage.getItem("pec-curator-key") || ""; } catch (e) {}
    var actions = document.querySelector(".board-actions");
    if (!full || !key || !actions) return;
    var tb = document.createElement("button");
    tb.type = "button"; tb.className = "pin-btn tidy-btn"; tb.innerHTML = "&#128477; Tidy stickers";
    actions.appendChild(document.createTextNode(" ")); actions.appendChild(tb);
    var bar = document.createElement("div");
    bar.className = "tidy-bar"; bar.hidden = true;
    bar.innerHTML = '<span class="tidy-say">Drag a sticker, or tap one.</span> <button type="button" class="pin-btn" data-t="hide" disabled>Remove it</button> <button type="button" class="pin-btn" data-t="move" disabled>Move it</button>';
    actions.parentNode.insertBefore(bar, actions.nextSibling);
    var say = bar.querySelector(".tidy-say"), bHide = bar.querySelector('[data-t="hide"]'), bMove = bar.querySelector('[data-t="move"]');
    var on = false, sel = null, moving = false;
    var tidyUrl = function () { return api.replace(/\/$/, "") + "/tidy"; };
    var post = function (body) {
      body.key = key;
      return fetch(tidyUrl(), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
        .then(function (r) { return r.json(); });
    };
    var pick = function (el) {
      if (sel) sel.classList.remove("sel");
      sel = el; moving = false;
      if (sel) sel.classList.add("sel");
      bHide.disabled = bMove.disabled = !sel;
      say.textContent = sel ? "Remove it, or move it?" : "Drag a sticker, or tap one.";
    };
    tb.addEventListener("click", function () {
      on = !on; full.classList.toggle("tidying", on); bar.hidden = !on;
      tb.innerHTML = on ? "&#10003; Done tidying" : "&#128477; Tidy stickers";
      if (!on) pick(null);
    });
    bHide.addEventListener("click", function () {
      if (!sel) return;
      var el = sel; if (!el.dataset.id) { el.remove(); pick(null); return; }
      say.textContent = "Peeling...";
      post({ action: "hide", id: el.dataset.id }).then(function (j) {
        if (j.ok) { el.remove(); pick(null); say.textContent = "Gone. Tap another, or Done."; }
        else say.textContent = j.error || "It wouldn't come off.";
      }).catch(function () { say.textContent = "It wouldn't come off. Try again?"; });
    });
    bMove.addEventListener("click", function () { if (sel) { moving = true; say.textContent = "Now tap where it should go."; } });
    full.addEventListener("click", function (e) {
      if (!on || dragged) return;
      var st = e.target.closest && e.target.closest(".sticker");
      if (st && !moving) { e.preventDefault(); pick(st); return; }
      if (!moving || !sel) return;
      e.preventDefault();
      var p = spot(sel, e.clientX, e.clientY), el = sel, ox = el.style.left, oy = el.style.top;
      el.style.left = p.x + "%"; el.style.top = p.y + "%"; moving = false;
      save(el, ox, oy, p);
    }, true);
    // positions are percentages of the sticker layer (not the whole board frame)
    function spot(el, cx, cy) {
      var r = el.parentNode.getBoundingClientRect();
      return { x: Math.max(0, Math.min(100, Math.round(((cx - r.left) / r.width) * 1000) / 10)),
               y: Math.max(0, Math.min(100, Math.round(((cy - r.top) / r.height) * 1000) / 10)) };
    }
    function save(el, ox, oy, p) {
      say.textContent = "Moving...";
      post({ action: "move", id: el.dataset.id, x: p.x, y: p.y }).then(function (j) {
        if (j.ok) { pick(null); say.textContent = "Moved. Drag or tap another, or Done."; }
        else { el.style.left = ox; el.style.top = oy; say.textContent = j.error || "It wouldn't budge."; }
      }).catch(function () { el.style.left = ox; el.style.top = oy; say.textContent = "It wouldn't budge. Try again?"; });
    }
    // or just drag it (Marie tried dragging first, 8 Dec)
    var drag = null, dragged = false;
    full.addEventListener("pointerdown", function (e) {
      if (!on) return;
      var st = e.target.closest && e.target.closest(".sticker"); if (!st || !st.dataset.id) return;
      drag = { el: st, x0: e.clientX, y0: e.clientY, ox: st.style.left, oy: st.style.top, id: e.pointerId, live: false };
    }, true);
    window.addEventListener("pointermove", function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      if (!drag.live && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) < 6) return;
      if (!drag.live) { drag.live = true; pick(drag.el); drag.el.classList.add("dragging"); }
      e.preventDefault();
      var p = spot(drag.el, e.clientX, e.clientY); drag.el.style.left = p.x + "%"; drag.el.style.top = p.y + "%"; drag.p = p;
    }, true);
    full.addEventListener("dragstart", function (e) { if (on) e.preventDefault(); });   // a sticker is a picture: stop the browser's own picture-drag
    var endDrag = function () {
      if (!drag) return; var d = drag; drag = null;
      if (!d.live) return;
      d.el.classList.remove("dragging"); dragged = true; setTimeout(function () { dragged = false; }, 0);
      if (d.p) save(d.el, d.ox, d.oy, d.p);
    };
    window.addEventListener("pointerup", endDrag, true); window.addEventListener("pointercancel", endDrag, true);
    full.addEventListener("click", function (e) { if (dragged) { e.stopPropagation(); e.preventDefault(); } }, true);
  }
  setupTidy();

  function setupStickers() {
    var btn = document.getElementById("add-sticker");
    var tray = document.getElementById("sticker-tray");
    if (!btn || !tray) return;
    var grid = tray.querySelector(".tray-grid");
    var chosen = null, hint = document.getElementById("sticker-hint");
    STICKERS.forEach(function (s) {
      if (s[3] && !isCollector()) return;
      var b = document.createElement("button");
      b.type = "button"; b.className = "tray-item"; b.title = s[1]; b.setAttribute("aria-label", s[1]);
      b.innerHTML = '<img src="' + stickerSrc(s[0]) + '" alt="">';
      b.addEventListener("click", function () {
        chosen = s[0];
        tray.hidden = true;
        board.classList.add("placing");
        hint.hidden = false;
        board.scrollIntoView({ behavior: "smooth", block: "center" });
      });
      grid.appendChild(b);
    });
    btn.addEventListener("click", function () { tray.hidden = !tray.hidden; });
    tray.querySelector(".close").addEventListener("click", function () { tray.hidden = true; });
    board.addEventListener("click", function (e) {
      if (!chosen) return;
      var r = board.getBoundingClientRect();
      var x = Math.round(((e.clientX - r.left) / r.width) * 1000) / 10;
      var y = Math.round(((e.clientY - r.top) / r.height) * 1000) / 10;
      var name = chosen; chosen = null;
      board.classList.remove("placing"); hint.hidden = true;
      var temp = stickerEl({ sticker: name, x: x, y: y, id: Date.now() % 97 });
      temp.classList.add("fresh", "mine");   // stays visible even when the others are peeled off
      layer.appendChild(temp);
      setTimeout(slap, 180);
      send({ kind: "sticker", sticker: name, x: x, y: y, website: "" }).then(function (res) {
        if (!res.j.ok) { toast(res.j.error || "That one didn't stick. Try again?"); temp.remove(); }
      }).catch(function () { toast("That one didn't stick. Try again?"); temp.remove(); });
    });
  }
})();

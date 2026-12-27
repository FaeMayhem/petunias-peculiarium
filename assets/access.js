/* Petunia's Peculiarium: reading and accessibility options.
   - "Skip to content" link for keyboard and screen-reader users
   - an "Aa" button (bottom left) with: larger text, high contrast,
     easy-read font, plain background, calm motion, and read-aloud
   Settings are remembered on this device. Loaded in <head> so the
   chosen look applies before the page draws. */
(function () {
  "use strict";
  var KEY = "pec-access";
  var root = document.documentElement;
  var OPTIONS = [
    { id: "big", label: "Larger text" },
    { id: "contrast", label: "High contrast" },
    { id: "easyfont", label: "Easy-read font" },
    { id: "plain", label: "Plain background" },
    { id: "calm", label: "Calm motion" }
  ];

  var prefs = {};
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // the house's own Settings panel keeps "calm motion" here too, so look again before showing or changing anything (24 Dec)
  // Saved through the shared keep (assets/keep.js). A page that hasn't loaded it (experiment.html) reads and writes the same place directly.
  var Keep = window.PeculiariumKeep;
  function load() {
    if (Keep) { prefs = {}; OPTIONS.forEach(function (o) { var v = Keep.settings.get(o.id); if (v !== null) prefs[o.id] = v; }); }
    else try { prefs = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) {}
    if (prefs.calm === undefined && reduce) prefs.calm = true;
  }
  load();

  var fontLoaded = false;
  function loadFont() {
    if (fontLoaded) return;
    fontLoaded = true;
    var l = document.createElement("link");
    l.rel = "stylesheet";
    l.href = "https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:ital,wght@0,400;0,700;1,400&display=swap";
    document.head.appendChild(l);
  }
  function apply() {
    OPTIONS.forEach(function (o) { root.classList.toggle(o.id, !!prefs[o.id]); });
    if (prefs.easyfont) loadFont();
  }
  function save(id) { if (Keep) return Keep.settings.set(id, prefs[id]); try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch (e) {} }
  apply();

  function ready(fn) {
    if (document.readyState !== "loading") fn();
    else document.addEventListener("DOMContentLoaded", fn);
  }

  // Curator menu: on a device Marie has marked from backstage, every page gets a Backstage link.
  // Convenience only, not a lock: the private lore itself lives in Marie's own Claude artifacts.
  ready(function () {
    var cur = false;
    try { cur = localStorage.getItem("pec-curator") === "1" || localStorage.getItem("pec-member-backstage") === "1"; } catch (e) {}
    if (!cur) return;
    document.querySelectorAll("nav.site-nav").forEach(function (nav) {
      if (nav.querySelector(".nav-curator")) return;
      var a = document.createElement("a");
      a.className = "nav-curator"; a.href = "/backstage-7q2x.html"; a.innerHTML = "&#128477; Backstage";
      if (location.pathname.indexOf("backstage") > -1) a.setAttribute("aria-current", "page");
      nav.appendChild(a);
    });
  });
  // Marie's own cup is the curator (10 Dec). Once per visit, a device holding a member pass asks the house who it
  // is; on Petunia's devices the pass goes into the curator-key slot, so her tools and locked links open.
  ready(function () {
    var tok = null, k = "";
    try { tok = localStorage.getItem("pec-member"); k = localStorage.getItem("pec-curator-key") || ""; if (sessionStorage.getItem("pec-who")) return; } catch (e) { return; }
    if (!tok) return;
    fetch("/data/notes.json", { cache: "no-store" }).then(function (r) { return r.json(); }).then(function (c) {
      var api = String(c.api_url || "").replace(/\/$/, ""); if (!api) throw 0;
      return fetch(api + "/society/me", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ token: tok }) });
    }).then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.ok || !j.member) return;
      try { sessionStorage.setItem("pec-who", "1"); localStorage.setItem("pec-member-info", JSON.stringify(j.member)); } catch (e) {}
      var was = false; try { was = localStorage.getItem("pec-curator") === "1"; } catch (e) {}
      try {
        if (j.member.curator) {
          if (!k || k.indexOf("member:") === 0) localStorage.setItem("pec-curator-key", "member:" + tok);
          localStorage.setItem("pec-curator", "1"); localStorage.setItem("pec-member-backstage", "1");
          if (!was && /backstage/.test(location.pathname)) location.reload();
        } else if (k.indexOf("member:") === 0) { localStorage.removeItem("pec-curator-key"); localStorage.removeItem("pec-curator"); }
      } catch (e) {}
    }).catch(function () {});
  });

  // Ledger in the menu once the specimen hunt has begun (Marie, 10 Dec)
  ready(function () {
    var n = 0;
    try { n = Object.keys(Keep ? Keep.finds.all("specimens") : JSON.parse(localStorage.getItem("pec-specimens") || "{}") || {}).length; } catch (e) {}
    if (!n) return;
    document.querySelectorAll("nav.site-nav").forEach(function (nav) {
      if (nav.querySelector(".nav-ledger")) return;
      var a = document.createElement("a");
      a.className = "nav-ledger"; a.href = "/ledger.html"; a.textContent = "The Ledger";
      if (/\/ledger\.html$/.test(location.pathname)) a.setAttribute("aria-current", "page");
      var after = nav.querySelector('a[href$="extras.html"]');
      if (after && after.nextSibling) nav.insertBefore(a, after.nextSibling); else nav.appendChild(a);
    });
  });

  // Arriving from a click elsewhere on the site: skip the jar picture at the top and land on the thing
  // itself (Marie, 10 Dec). A page can mark its main object with data-arrive (centred on screen) or
  // data-arrive="top" (lined up under the menu). Other pages land with their title at the top.
  // Not on the home page, not on reload or back/forward, not when the address names a spot on the page.
  ready(function () {
    var path = location.pathname;
    if (path === "/" || /\/index\.html$/.test(path)) return;
    var nav = null;
    try { nav = performance.getEntriesByType("navigation")[0]; } catch (e) {}
    if (nav && nav.type && nav.type !== "navigate") return;
    var ref = null;
    try { ref = document.referrer ? new URL(document.referrer) : null; } catch (e) {}
    if (!ref || ref.origin !== location.origin || (ref.pathname === path && ref.search === location.search)) return;
    var h = location.hash.slice(1);
    if (h) { try { if (document.getElementById(decodeURIComponent(h))) return; } catch (e) {} }
    var moved = false, mine = false;
    var stop = function () { if (!mine) moved = true; };
    window.addEventListener("wheel", stop, { passive: true, once: true });
    window.addEventListener("touchstart", stop, { passive: true, once: true });
    window.addEventListener("keydown", stop, { once: true });
    function go() {
      if (moved) return;
      var bar = document.querySelector("nav.site-nav");
      var barH = bar ? bar.getBoundingClientRect().height : 0;
      var el = document.querySelector("[data-arrive]"), y;
      if (el) {
        var r = el.getBoundingClientRect(), top = r.top + window.scrollY;
        var room = window.innerHeight - barH;
        var lift = parseFloat(el.getAttribute("data-arrive-lift") || "0");
        if (el.getAttribute("data-arrive") === "top" || r.height + lift > room) y = top - lift - barH - 12;
        else y = top - lift - barH - (room - r.height - lift) / 2;
      } else {
        var k = document.querySelector("header.site .kicker, header.site h1");
        if (!k) return;
        y = k.getBoundingClientRect().top + window.scrollY - 14;
      }
      mine = true;
      window.scrollTo(0, Math.max(0, Math.round(y)));
      setTimeout(function () { mine = false; }, 50);
    }
    go();
    window.addEventListener("load", go, { once: true });
  });

  ready(function () {
    var main = document.querySelector("main");
    if (main && !main.id) main.id = "main";
    if (main) main.setAttribute("tabindex", "-1");

    /* ---------- skip link ---------- */
    if (main) {
      var skip = document.createElement("a");
      skip.className = "skip-link";
      skip.href = "#" + main.id;
      skip.textContent = "Skip to content";
      document.body.insertBefore(skip, document.body.firstChild);
    }

    /* ---------- the Aa button and panel ---------- */
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "access-btn";
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", "access-panel");
    btn.innerHTML = '<span aria-hidden="true">Aa</span><span class="sr-only">Reading and accessibility options</span>';

    var panel = document.createElement("div");
    panel.className = "access-panel";
    panel.id = "access-panel";
    panel.setAttribute("role", "region");
    panel.setAttribute("aria-label", "Reading and accessibility options");
    panel.hidden = true;

    var h = document.createElement("p");
    h.className = "access-title";
    h.textContent = "Reading options";
    panel.appendChild(h);

    OPTIONS.forEach(function (o) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "access-toggle";
      b.setAttribute("aria-pressed", prefs[o.id] ? "true" : "false");
      b.innerHTML = '<span class="box" aria-hidden="true"></span>' + o.label;
      b.setAttribute("data-opt", o.id);
      b.addEventListener("click", function () {
        var on = b.getAttribute("aria-pressed") !== "true";
        load(); prefs[o.id] = on;
        b.setAttribute("aria-pressed", prefs[o.id] ? "true" : "false");
        apply();
        save(o.id);
      });
      panel.appendChild(b);
    });

    /* ---------- read aloud ---------- */
    var synth = window.speechSynthesis;
    if (synth && main && window.SpeechSynthesisUtterance) {
      var rh = document.createElement("p");
      rh.className = "access-title";
      rh.textContent = "Read this page aloud";
      panel.appendChild(rh);

      var row = document.createElement("div");
      row.className = "access-read";
      var play = document.createElement("button");
      play.type = "button";
      play.textContent = "▶ Play";
      var stop = document.createElement("button");
      stop.type = "button";
      stop.textContent = "■ Stop";
      row.appendChild(play);
      row.appendChild(stop);
      panel.appendChild(row);
      var note = document.createElement("p");
      note.className = "access-note";
      note.textContent = "Uses your device's own voice. Tap any paragraph while it reads to jump there.";
      panel.appendChild(note);

      var blocks = [], idx = 0, playing = false, current = null;
      var collect = function () {
        var sel = "h1, h2, h3, p, li, figcaption, blockquote, dt, dd";
        var out = [];
        var head = document.querySelector("header.site h1");
        if (head) out.push(head);
        main.querySelectorAll(sel).forEach(function (el) {
          if (el.closest("nav, .access-panel, details.chapters, form, dialog, script, .sr-only, [hidden]")) return;
          if (el.querySelector(sel)) return; // read the innermost block only
          var t = (el.innerText || "").replace(/\s+/g, " ").trim();
          if (t.length > 1) out.push(el);
        });
        return out;
      };
      var pickVoice = function (u) {
        var vs = synth.getVoices() || [];
        var v = vs.filter(function (x) { return /^en(-|_)GB/i.test(x.lang); })[0] ||
                vs.filter(function (x) { return /^en/i.test(x.lang); })[0];
        if (v) u.voice = v;
        u.lang = v ? v.lang : "en-US";
      };
      var mark = function (el) {
        if (current) current.classList.remove("reading");
        current = el;
        if (el) {
          el.classList.add("reading");
          try { el.scrollIntoView({ behavior: prefs.calm ? "auto" : "smooth", block: "center" }); } catch (e) { el.scrollIntoView(); }
        }
      };
      var speakNext = function () {
        if (!playing) return;
        if (idx >= blocks.length) { finish(); return; }
        var el = blocks[idx];
        mark(el);
        var u = new SpeechSynthesisUtterance((el.innerText || "").replace(/\s+/g, " ").trim());
        pickVoice(u);
        u.rate = 0.95;
        u.onend = function () { if (playing) { idx++; speakNext(); } };
        u.onerror = function () { if (playing) { idx++; speakNext(); } };
        synth.speak(u);
      };
      var finish = function () {
        playing = false;
        synth.cancel();
        mark(null);
        idx = 0;
        play.textContent = "▶ Play";
      };
      play.addEventListener("click", function () {
        if (playing) { // pause: stop speaking but remember the place
          playing = false;
          synth.cancel();
          play.textContent = "▶ Resume";
          return;
        }
        if (!blocks.length || idx === 0) blocks = collect();
        playing = true;
        play.textContent = "❚❚ Pause";
        synth.cancel();
        speakNext();
      });
      stop.addEventListener("click", finish);
      main.addEventListener("click", function (e) {
        if (!playing) return;
        var i = blocks.indexOf(e.target.closest("h1, h2, h3, p, li, figcaption, blockquote, dt, dd"));
        if (i < 0) return;
        idx = i;
        synth.cancel();
        setTimeout(speakNext, 60);
      });
      window.addEventListener("pagehide", function () { synth.cancel(); });
    }

    var close = document.createElement("button");
    close.type = "button";
    close.className = "access-close";
    close.textContent = "Close";
    panel.appendChild(close);

    var toggle = function (open) {
      if (open) { load(); panel.querySelectorAll("[data-opt]").forEach(function (b) { b.setAttribute("aria-pressed", prefs[b.getAttribute("data-opt")] ? "true" : "false"); }); }
      panel.hidden = !open;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) { var f = panel.querySelector("button"); if (f) f.focus(); }
      else btn.focus();
    };
    btn.addEventListener("click", function () { toggle(panel.hidden); });
    close.addEventListener("click", function () { toggle(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !panel.hidden) toggle(false); });

    document.body.appendChild(panel);
    document.body.appendChild(btn);
  });
})();

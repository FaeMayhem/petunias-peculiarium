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
  try { prefs = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { prefs = {}; }
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (prefs.calm === undefined && reduce) prefs.calm = true;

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
  function save() { try { localStorage.setItem(KEY, JSON.stringify(prefs)); } catch (e) {} }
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
      b.addEventListener("click", function () {
        prefs[o.id] = !prefs[o.id];
        b.setAttribute("aria-pressed", prefs[o.id] ? "true" : "false");
        apply();
        save();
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

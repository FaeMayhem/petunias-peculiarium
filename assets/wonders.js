/* Petunia's Peculiarium: more wonders.
   - Seasonal outfits for the ghosts (by the date in Boston)
   - The jar ghost feels the Boston weather (revealed by a whisper at five specimens)
   - Petunia greets returning visitors
   - Little spiders dangle here and there; tap one and it climbs away
   - Collector ranks for notes on the board (see board.js)
   - A visiting specimen in the first week of each month
   - A locked drawer for the next episode that opens on release day
   Loaded after curios.js. */
(function () {
  "use strict";
  var me = document.currentScript;
  var root = me ? me.src.replace(/assets\/wonders\.js.*$/, "") : "/";
  var html = document.documentElement;
  var C = function () { return window.PeculiariumCurios || {}; };
  var calm = function () { return html.classList.contains("calm"); };
  var getLS = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
  var setLS = function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} };
  var path = location.pathname;
  var isHome = /(^|\/)(index\.html)?$/.test(path);

  // today's date in Boston, as YYYY-MM-DD, and the hour
  function bostonNow() {
    var parts = {};
    try {
      new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit", hour: "numeric", hourCycle: "h23" })
        .formatToParts(new Date()).forEach(function (p) { parts[p.type] = p.value; });
    } catch (e) {
      var d = new Date();
      parts = { year: String(d.getFullYear()), month: ("0" + (d.getMonth() + 1)).slice(-2), day: ("0" + d.getDate()).slice(-2), hour: String(d.getHours()) };
    }
    return { ymd: parts.year + "-" + parts.month + "-" + parts.day, y: +parts.year, m: +parts.month, d: +parts.day, h: +parts.hour };
  }
  var now = bostonNow();

  /* ---------- the jar, wrapped so things can sit on it ---------- */
  // the jar's stand on the study shelf (Marie, 8 Dec): cold days, a big knitted scarf and a winter hat wait on it, labelled "for cold days";
  // tap one and it goes on the jar, and the ghost stops shivering. Hot days, a tiny oscillating fan, "for hot days", with a switch.
  function standSpot(w) {
    var st = document.querySelector(".study .st-stand");
    if (!st) return null;
    var place = function () {
      var r = st.getBoundingClientRect(), W = w.getBoundingClientRect();
      var mouth = st.querySelector(".st-stand-mouth"); if (mouth) { var mr = mouth.getBoundingClientRect(); if (mr.height) r = { left: r.left, width: r.width, top: mr.top + mr.height * .6 }; }   // things sit down inside the open trunk
      if (!W.width || !r.width) return;
      w.style.setProperty("--sx", ((r.left - W.left) / W.width * 100).toFixed(2));
      w.style.setProperty("--sb", ((W.bottom - r.top) / W.height * 100).toFixed(2));
      w.style.setProperty("--sw", (r.width / W.width * 100).toFixed(2));
    };
    place(); window.addEventListener("resize", place); setTimeout(place, 600); setTimeout(place, 2000);
    return st;
  }
  function standLabel(st, text) {
    st.classList.add("kitted");
    var l = st.querySelector(".st-stand-label"); if (l) l.textContent = 'Weather things'; st.setAttribute('aria-label', 'The weather trunk, open: ' + text);
  }
  function heart(w) { var h = document.createElement("span"); h.className = "jar-warm-heart"; h.textContent = "\u2665"; w.appendChild(h); setTimeout(function () { h.remove(); }, 1600); }
  // the study is drawn by scene.js, which may arrive after this: wait a moment for the stand
  function onStand(fn, w, n) { if (document.querySelector(".study .st-stand")) return fn(w); if ((n || 0) < 40) setTimeout(function () { onStand(fn, w, (n || 0) + 1); }, 150); }
  function warmers(w) {
    var st = standSpot(w);
    if (!st) return;
    w.classList.add("has-stand");
    standLabel(st, "for cold days");
    var today = new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(new Date());
    var saved = {}; try { saved = JSON.parse(localStorage.getItem("pec-jar-warm") || "{}"); } catch (e) {}
    if (saved.day !== today) saved = { day: today };
    [["scarf", "A big knitted scarf on the stand. Tap to wrap it round the jar."], ["hat", "A knitted winter hat on the stand. Tap to pull it down over the jar."]].forEach(function (it) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "jar-warm jar-warm-" + it[0]; b.setAttribute("aria-label", it[1]);
      b.innerHTML = it[0] === "scarf" ? '<img class="folded" src="' + root + 'assets/icons/scarf.svg" alt=""><img class="worn" src="' + root + 'assets/icons/scarf.svg" alt="">' : '<img src="' + root + 'assets/icons/winter-hat.svg" alt="">';
      b.addEventListener("click", function (e) {
        e.stopPropagation(); e.preventDefault();
        var on = !b.classList.contains("on");
        b.classList.toggle("on", on); saved[it[0]] = on;
        try { localStorage.setItem("pec-jar-warm", JSON.stringify(saved)); } catch (er) {}
        w.classList.toggle("warmed", !!w.querySelector(".jar-warm.on"));
        b.setAttribute("aria-label", on ? (it[0] === "scarf" ? "The scarf, wrapped round the jar. Tap to put it back on the stand." : "The hat, pulled down over the top of the jar. Tap to put it back on the stand.") : it[1]);
        if (on) heart(w);
      });
      if (saved[it[0]]) b.classList.add("on");
      w.appendChild(b);
    });
    if (w.querySelector(".jar-warm.on")) w.classList.add("warmed");
  }
  // wet days: a folded umbrella stands in the trunk; tap it and it opens over the jar, and the rain stops falling on the ghost (11 Dec)
  function brolly(w) {
    var st = standSpot(w);
    if (!st) return;
    w.classList.add("has-stand");
    standLabel(st, "for wet days");
    var b = document.createElement("button");
    b.type = "button"; b.className = "jar-brolly"; b.setAttribute("aria-label", "A folded umbrella in the trunk. Tap to open it over the jar.");
    b.innerHTML = '<img src="' + root + 'assets/icons/umbrella.svg" alt="">';
    var on = false; try { on = sessionStorage.getItem("pec-jar-brolly") === "1"; } catch (e) {}
    var set = function (v) {
      on = v; b.classList.toggle("on", v); w.classList.toggle("sheltered", v);
      b.setAttribute("aria-label", v ? "The umbrella, open over the jar. Tap to fold it away." : "A folded umbrella in the trunk. Tap to open it over the jar.");
      try { sessionStorage.setItem("pec-jar-brolly", v ? "1" : "0"); } catch (e) {}
    };
    b.addEventListener("click", function (e) { e.stopPropagation(); e.preventDefault(); set(!on); if (on) heart(w); });
    w.appendChild(b); set(on);
  }
  function fan(w) {
    var st = standSpot(w);
    if (!st) return;
    w.classList.add("has-stand");
    standLabel(st, "for hot days");
    var b = document.createElement("button");
    b.type = "button"; b.className = "jar-fan"; b.setAttribute("aria-label", "A tiny desk fan on the stand. Flip the switch to turn it on.");
    b.innerHTML = '<span class="jar-fan-head"><img src="' + root + 'assets/icons/desk-fan.svg" alt=""><img class="jar-fan-blades" src="' + root + 'assets/icons/fan-blades.svg" alt=""></span><span class="jar-fan-breeze" aria-hidden="true"><i></i><i></i><i></i></span>';
    var on = false; try { on = sessionStorage.getItem("pec-jar-fan") === "1"; } catch (e) {}
    var set = function (v) {
      on = v; b.classList.toggle("on", v); w.classList.toggle("cooled", v);
      b.setAttribute("aria-label", v ? "The tiny fan, whirring away at the jar. Tap to switch it off." : "A tiny desk fan on the stand. Flip the switch to turn it on.");
      try { sessionStorage.setItem("pec-jar-fan", v ? "1" : "0"); } catch (e) {}
    };
    b.addEventListener("click", function (e) { e.stopPropagation(); e.preventDefault(); set(!on); if (on) heart(w); });
    w.appendChild(b); set(on);
  }
  function jarWrap() {
    var jar = document.querySelector("header.site .medallion, .study .medallion");
    if (!jar) return null;
    if (jar.parentNode.classList && jar.parentNode.classList.contains("jar-wrap")) return jar.parentNode;
    var holder = jar.closest("a") || jar;
    var w = document.createElement("span");
    w.className = "jar-wrap" + (jar.classList.contains("small") ? " small" : "");
    holder.parentNode.insertBefore(w, holder);
    w.appendChild(holder);
    return w;
  }

  /* ---------- seasons ---------- */
  function season() {
    var m = now.m, d = now.d;
    if ((m === 12) || (m === 1 && d <= 6)) return "winter";
    if ((m === 10 && d >= 15) || (m === 11 && d <= 1)) return "halloween";
    if (m === 2 && d >= 7 && d <= 14) return "valentine";
    return "";
  }
  var SEASON = season();
  var OUTFIT = {
    winter: { jar: ["xmas-tree", "present", "present-green"], plain: "santa-hat", petunia: "holly", atticus: "scarf" },
    halloween: { jar: ["pumpkin"], plain: "witch-hat", petunia: "pumpkin", atticus: "pumpkin" },
    valentine: { jar: ["heart"], plain: "heart", petunia: "heart", atticus: "heart" }
  };
  function accessory(name) {
    if (name === "holly") return root + "assets/stickers/holly.svg";
    if (name === "heart") return root + "assets/stickers/heart.png?v=2";
    if (name === "pumpkin") return root + "assets/icons/pumpkin.svg";
    return root + "assets/icons/" + name + ".svg";
  }
  function dress(el) {
    if (!SEASON || el.querySelector(".season-acc")) return;
    var kind = el.dataset.kind || (el.classList.contains("ghost-petunia") ? "petunia" : el.classList.contains("ghost-atticus") ? "atticus" : "plain");
    var name = OUTFIT[SEASON][kind];
    if (!name) return;
    var a = document.createElement("img");
    a.className = "season-acc acc-" + kind + " acc-" + name;
    a.src = accessory(name);
    a.alt = "";
    el.appendChild(a);
  }
  // seasonal things sit beside the jar, not on it
  function jarDecor() {
    var w = jarWrap();
    if (!w || !SEASON) return;
    OUTFIT[SEASON].jar.forEach(function (name) {
      var a = document.createElement("img");
      a.className = "jar-acc acc-" + name;
      a.src = accessory(name);
      a.alt = "";
      w.appendChild(a);
    });
  }
  function seasons() {
    if (!SEASON) return;
    html.classList.add("season-" + SEASON);
    jarDecor();
    // dress every ghost that appears from now on
    new MutationObserver(function (list) {
      list.forEach(function (m) {
        m.addedNodes.forEach(function (n) {
          if (n.nodeType === 1 && (n.classList.contains("drifting-ghost") || n.classList.contains("companion"))) dress(n);
        });
      });
    }).observe(document.body, { childList: true });
  }

  /* ---------- the Boston weather in the jar ---------- */
  var WEATHER_AT = 5;
  function describe(code) {
    if ([0].indexOf(code) > -1) return "clear";
    if ([1, 2].indexOf(code) > -1) return "partly cloudy";
    if (code === 3) return "overcast";
    if (code === 45 || code === 48) return "fog";
    if (code >= 51 && code <= 57) return "drizzle";
    if ((code >= 61 && code <= 67) || (code >= 80 && code <= 82)) return "rain";
    if ((code >= 71 && code <= 77) || code === 85 || code === 86) return "snow";
    if (code >= 95) return "thunderstorms";
    return "unsettled";
  }
  // the trunk opens on any day if you tap it (12 Dec): out come the scarf and hat
  document.addEventListener("pec-trunk-open", function () {
    var w = jarWrap(); if (!w || !isHome) return;
    if (w.querySelector(".jar-warm")) return;
    onStand(warmers, w);
  });
  // tapping the open trunk hands out the next thing: the hat, then the scarf; once both are on, both go back in
  document.addEventListener("pec-trunk-tap", function () {
    var all = [].slice.call(document.querySelectorAll(".jar-warm")); if (!all.length) return;
    var next = all.filter(function (b) { return !b.classList.contains("on"); }).sort(function (a) { return a.classList.contains("jar-warm-hat") ? -1 : 1; })[0];
    if (next) next.click(); else all.forEach(function (b) { b.click(); });
  });
  function weather() {
    var w = jarWrap();
    if (!w) return;
    var cached = null;
    try { cached = JSON.parse(sessionStorage.getItem("pec-weather") || "null"); } catch (e) {}
    var apply = function (cur) {
      if (!cur) return;
      var t = cur.temperature_2m, code = cur.weather_code, wind = cur.wind_speed_10m;
      var kind = describe(code);
      var cls = [];
      if (t <= 35) cls.push("wx-cold");
      if (t >= 85) cls.push("wx-hot");
      if (kind === "rain" || kind === "drizzle" || kind === "thunderstorms") cls.push("wx-rain");
      if (kind === "snow") cls.push("wx-snow");
      if (kind === "fog") cls.push("wx-fog");
      if (wind >= 22) cls.push("wx-wind");
      cls.forEach(function (c) { w.classList.add(c); });
      if (w.classList.contains("wx-rain")) w.insertAdjacentHTML("beforeend", '<img class="wx-cloud" src="' + root + 'assets/icons/cloud.svg" alt=""><span class="wx-drops" aria-hidden="true">' + new Array(9).join("<i></i>") + "</span>");
      if (w.classList.contains("wx-fog")) w.insertAdjacentHTML("beforeend", '<span class="wx-mist" aria-hidden="true"><i></i><i></i><i></i></span>');
      if (w.classList.contains("wx-wind")) w.insertAdjacentHTML("beforeend", '<span class="wx-gusts" aria-hidden="true"><i></i><i></i><i></i><b>\u{1F342}</b></span>');
      if (w.classList.contains("wx-snow")) w.insertAdjacentHTML("beforeend", '<span class="wx-flakes" aria-hidden="true">' + new Array(9).join("<i>❄</i>") + "</span>");
      if (w.classList.contains("wx-cold")) {
        // frost on the glass and icicles hanging from the lid
        w.insertAdjacentHTML("beforeend", '<span class="wx-frost" aria-hidden="true"></span><img class="wx-icicles" src="' + root + 'assets/icons/icicles.svg" alt="">');
        // only the little ghost shivers (Marie, 8 Dec): a copy of just the ghost, cut from the same picture, shakes on top
        w.insertAdjacentHTML("beforeend", '<span class="jar-shiver" aria-hidden="true" style="background-image:url(' + root + 'assets/img/jar-medallion.webp)"></span>');
        if (isHome) onStand(warmers, w);
      }
      if (w.classList.contains("wx-hot") && isHome) onStand(fan, w);
      if (w.classList.contains("wx-rain") && isHome && !w.classList.contains("wx-cold")) onStand(brolly, w);
      if (w.classList.contains("wx-hot")) w.insertAdjacentHTML("beforeend", '<img class="wx-sun" src="' + root + 'assets/icons/sun.svg" alt=""><span class="wx-heat" aria-hidden="true"><i></i><i></i><i></i></span><span class="wx-sweat" aria-hidden="true">\u{1F4A7}</span>');
      // the reveal: once the whisper is earned, a brass label tells you what the jar is feeling
      var n = C().count ? C().count() : 0;
      if (isHome && n >= WEATHER_AT) {
        var lab = document.createElement("p");
        lab.className = "wx-label";
        lab.textContent = "The jar reports from Boston: " + Math.round(t) + "°F, " + kind + (wind >= 22 ? ", windy" : "") + ".";
        var tag = document.querySelector(".glass-tag");
        (tag || w).insertAdjacentElement("afterend", lab);
      }
    };
    if (window.PecSky) { window.PecSky.wx(apply); return; }   // one feed for the whole site (sky.js)
    if (cached && Date.now() - cached.at < 30 * 60 * 1000) { apply(cached.cur); return; }
    fetch("https://api.open-meteo.com/v1/forecast?latitude=42.3601&longitude=-71.0589&current=temperature_2m,weather_code,wind_speed_10m&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York")
      .then(function (r) { return r.json(); })
      .then(function (j) {
        try { sessionStorage.setItem("pec-weather", JSON.stringify({ at: Date.now(), cur: j.current })); } catch (e) {}
        apply(j.current);
      })
      .catch(function () {});
  }

  /* ---------- the witching hours: a glowing grandfather clock beside the jar ---------- */
  function clockSVG() {
    var d = new Date(), t;
    try { t = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", hour: "numeric", minute: "numeric", hourCycle: "h23" }).formatToParts(d); } catch (e) { t = null; }
    var hh = t ? +t.filter(function (x) { return x.type === "hour"; })[0].value : d.getHours();
    var mm = t ? +t.filter(function (x) { return x.type === "minute"; })[0].value : d.getMinutes();
    var ha = ((hh % 12) + mm / 60) * 30, ma = mm * 6;
    var ticks = "";
    for (var k = 0; k < 12; k++) { var a = k * 30 * Math.PI / 180; ticks += '<line x1="' + (30 + Math.sin(a) * 15) + '" y1="' + (34 - Math.cos(a) * 15) + '" x2="' + (30 + Math.sin(a) * 17.5) + '" y2="' + (34 - Math.cos(a) * 17.5) + '" stroke="#2a211b" stroke-width="' + (k % 3 ? 1 : 2) + '"/>'; }
    return '<svg viewBox="0 0 60 150" xmlns="http://www.w3.org/2000/svg">' +
      '<path d="M8 14 Q30 -2 52 14 V60 H8z" fill="#3a1d12" stroke="#1b0f08" stroke-width="2"/>' +
      '<rect x="12" y="60" width="36" height="66" fill="#4a2616" stroke="#1b0f08" stroke-width="2"/>' +
      '<rect x="18" y="68" width="24" height="48" rx="12" fill="#0d1a14" stroke="#c9a063" stroke-width="1.5"/>' +
      '<g class="pendulum"><line x1="30" y1="68" x2="30" y2="102" stroke="#c9a063" stroke-width="1.5"/><circle cx="30" cy="104" r="6" fill="#c9a063" stroke="#7d5a2c"/></g>' +
      '<rect x="6" y="126" width="48" height="16" rx="2" fill="#3a1d12" stroke="#1b0f08" stroke-width="2"/>' +
      '<circle cx="30" cy="34" r="20" fill="#e6f5ea" stroke="#c9a063" stroke-width="3"/>' + ticks +
      '<line x1="30" y1="34" x2="' + (30 + Math.sin(ha * Math.PI / 180) * 9) + '" y2="' + (34 - Math.cos(ha * Math.PI / 180) * 9) + '" stroke="#1b1512" stroke-width="2.6" stroke-linecap="round"/>' +
      '<line x1="30" y1="34" x2="' + (30 + Math.sin(ma * Math.PI / 180) * 14) + '" y2="' + (34 - Math.cos(ma * Math.PI / 180) * 14) + '" stroke="#1b1512" stroke-width="1.6" stroke-linecap="round"/>' +
      '<circle cx="30" cy="34" r="1.8" fill="#9b2f35"/></svg>';
  }
  var clockTimer = null;
  function witchingClock(on) {
    var w = jarWrap();
    if (!w) return;
    var old = w.querySelector(".witch-clock");
    if (!on) { if (old) old.remove(); clearInterval(clockTimer); return; }
    if (old) return;
    var c = document.createElement("span");
    c.className = "witch-clock";
    c.setAttribute("role", "img");
    c.setAttribute("aria-label", "A grandfather clock glowing green. It is after midnight in Boston.");
    c.innerHTML = clockSVG();
    w.appendChild(c);
    clockTimer = setInterval(function () { c.innerHTML = clockSVG(); }, 30000);
  }

  /* ---------- Petunia greets returning visitors ---------- */
  function greet() {
    var last = parseInt(getLS("pec-last") || "0", 10), t = Date.now();
    setLS("pec-last", String(t));
    if (!isHome || !last) return;
    var gap = (t - last) / 36e5; // hours
    if (gap < 12) return;
    var days = Math.round(gap / 24);
    var lines = [
      "Back again? The spiders missed you.",
      "Ah, you. I kept your chair warm. Well. I kept your chair.",
      "Welcome back. Nothing in the jars has moved. Probably.",
      "There you are. The ghost in the jar has been asking. Silently. With its face."
    ];
    if (days >= 2) lines.push("You've been gone " + days + " days. I counted. I count everything.");
    if (days >= 14) lines = ["There you are. I was beginning to file you under “missing.”"];
    if (now.h >= 0 && now.h < 5) lines = ["Up at this hour? So is everything else in this house."];
    var main = document.querySelector("main");
    var spot = main && main.querySelector("h2");
    if (!spot) return;
    var g = document.createElement("p");
    g.className = "margin-note greet-note";
    g.innerHTML = '<span class="sr-only">A handwritten note: </span>' + lines[Math.floor(Math.random() * lines.length)];
    var invite = main.querySelector(".invite-note");
    (invite || spot).parentNode.insertBefore(g, invite || spot);
  }

  /* ---------- little spiders ---------- */
  function spiders() {
    var main = document.querySelector("main");
    if (!main) return;
    var hs = Array.prototype.slice.call(main.querySelectorAll("h2")).slice(1);
    if (!hs.length) return;
    var n = Math.min(hs.length, Math.random() < 0.5 ? 1 : 2);
    for (var k = 0; k < n; k++) {
      var h = hs.splice(Math.floor(Math.random() * hs.length), 1)[0];
      var s = document.createElement("button");
      s.type = "button";
      s.className = "dangle";
      s.setAttribute("aria-label", "A small spider on a thread");
      s.style.setProperty("--drop", (40 + Math.random() * 60) + "px");
      s.style.setProperty("--side", (10 + Math.random() * 70) + "%");
      s.style.setProperty("--delay", (Math.random() * 2) + "s");
      s.innerHTML = '<span class="thread"></span><img src="' + root + 'assets/icons/dangle-spider.svg" alt="">';
      s.addEventListener("click", function (e) { e.currentTarget.classList.add("climb"); });
      h.style.position = "relative";
      h.appendChild(s);
    }
  }

  /* ---------- a visiting specimen, the first week of each month ---------- */
  var VISITORS = [
    { m: 1, page: "episodes/ep02-lady-in-black.html", label: "A frozen mitten", line: "Left on the Fort Warren walls by somebody who never came back for it. I didn't ask whose.", riddle: "A woman in black once walked the walls of a fort in the harbor. Somebody left a mitten up there." },
    { m: 2, page: "petunia.html", label: "A pressed red rose", line: "From an admirer. Possibly. The card was signed only with a drawing of a skull.", riddle: "I've taken it with me. Come and meet me properly, and look about." },
    { m: 3, page: "episodes/ep03-ether-dome.html", label: "A cork that smells of oranges", line: "Don't sniff it. I said don't.", riddle: "Look under the dome, where they first put a man to sleep for the knife." },
    { m: 4, page: "noticeboard.html", label: "A brass drawing pin", line: "It holds up notes. It has held up worse.", riddle: "It's pinned up with everybody else's notes." },
    { m: 5, page: "episodes/bonus-spider-diary.html", label: "An empty eggshell, very small", line: "Whatever hatched out of it is somewhere in the linen cupboard.", riddle: "Ask the president who kept spiders in a box." },
    { m: 6, page: "music.html", label: "A broken wax cylinder", line: "It plays three seconds of somebody laughing, and then nothing at all.", riddle: "It's somewhere near the gramophone." },
    { m: 7, page: "episodes/ep01-forty-feet-down.html", label: "A spent firecracker", line: "Picked up on Beach Street on the Fourth of July. It went off, and so did everything else.", riddle: "Forty feet down, off Beach Street." },
    { m: 8, page: "episodes/bonus-padihershef.html", label: "A strip of old linen", line: "Two thousand years old and still better made than my curtains.", riddle: "It's with my oldest guest. He came wrapped." },
    { m: 9, page: "extras.html", label: "A ticket stub", line: "Admit one. To what, it does not say. I keep meaning to go.", riddle: "It's in with the odds and ends." },
    { m: 10, page: "episodes/ep04-turkey-for-mr-littlefield.html", label: "A wishbone", line: "From a Thanksgiving turkey. Nobody got their wish.", riddle: "Somebody was given a turkey and started to wonder why." },
    { m: 11, page: "transcripts.html", label: "A dried ink blot shaped like a moth", line: "Or a moth shaped like an ink blot. It moves when you aren't looking.", riddle: "Every word we've ever said is written down somewhere. Look there." },
    { m: 12, page: "episodes/ep05-worth-his-weight-in-dimes.html", label: "A silver dime, warm to the touch", line: "It was cold when I put it in the drawer. I've stopped asking.", riddle: "It's sitting with the money." }
  ];
  window.PeculiariumWonders = window.PeculiariumWonders || {};
  window.PeculiariumWonders.visitors = VISITORS;
  function visiting() {
    if (now.d > 7) return;
    var v = VISITORS.filter(function (x) { return x.m === now.m; })[0];
    if (!v || path.slice(-v.page.length) !== v.page) return;
    var key = now.y + "-" + ("0" + now.m).slice(-2);
    var got = window.PeculiariumKeep.finds.all("visitors");
    var main = document.querySelector("main");
    var spot = main && (main.querySelectorAll("h2")[1] || main.querySelector("h2"));
    if (!spot) return;
    var k = document.createElement("button");
    k.type = "button";
    k.className = "keyhole visiting" + (got[key] ? " opened" : "");
    k.setAttribute("aria-label", "A small green keyhole that wasn't here before");
    k.innerHTML = '<img src="' + root + 'assets/icons/keyhole.svg" alt="" width="14" height="18">';
    k.addEventListener("click", function () {
      window.PeculiariumKeep.finds.add("visitors", key, v.label);
      k.classList.add("opened");
      var wrap = document.createElement("div");
      wrap.className = "specimen-card-wrap";
      wrap.setAttribute("role", "dialog");
      wrap.setAttribute("aria-modal", "true");
      wrap.innerHTML = '<div class="specimen-card visiting-card"><p class="sc-kicker">A visiting specimen</p><p class="sc-label">' + v.label + '</p><p class="sc-line">“' + v.line +
        '”<span class="sc-sig">P. P.</span></p><p class="sc-fact">Visiting specimens only stay for the first week of the month. This one leaves on the 8th. Next month, something else will take its place, somewhere else.</p><p class="sc-actions"><a href="' + root + 'ledger.html">Open the ledger</a><button type="button" class="sc-close">Close the drawer</button></p></div>';
      wrap.querySelector(".sc-close").addEventListener("click", function () { wrap.remove(); });
      wrap.addEventListener("click", function (e) { if (e.target === wrap) wrap.remove(); });
      document.body.appendChild(wrap);
      try { var a = new Audio(root + "assets/audio/drawer.mp3"); a.volume = 0.5; a.play().catch(function () {}); } catch (e) {}
    });
    spot.appendChild(document.createTextNode(" "));
    spot.appendChild(k);
  }
  function visitingLedger() {
    var box = document.getElementById("visitors");
    if (!box) return;
    var got = window.PeculiariumKeep.finds.all("visitors");
    var keys = Object.keys(got).sort();
    var slip = "";
    if (now.d <= 7) {
      var cur = VISITORS.filter(function (x) { return x.m === now.m; })[0];
      var ck = now.y + "-" + ("0" + now.m).slice(-2);
      if (cur && cur.riddle && !got[ck]) {
        slip = '<li class="visitor-riddle"><span class="jar-where">This week</span> Something is visiting. Where to look: <em>' + cur.riddle + '</em> It leaves on the 8th.</li>';
      }
    }
    box.innerHTML = slip + (keys.length ? keys.map(function (k) { return "<li><span class=\"jar-where\">" + k + "</span> " + got[k] + "</li>"; }).join("") :
      (slip ? '' : '<li class="none">None yet. For the first week of every month, something new stops by somewhere on the site, behind a little green keyhole.</li>'));
  }

  /* ---------- the next episode's locked drawer ---------- */
  var COMING = [
    { date: "2026-12-13", label: "Episode 6", tease: "Fourteen sailors, one rock in the sea, and a very hard winter." },
    { date: "2026-12-20", label: "Episode 7", tease: "A Christmas story about a bottle that should never have been opened." },
    { date: "2026-12-27", label: "Episode 8", tease: "Where Boston kept its dead when the ground froze." },
    { date: "2027-01-03", label: "Episode 9", tease: "Two barrels came down the Charles. Somebody was in them." },
    { date: "2027-01-10", label: "Episode 10", tease: "A medium, a message, and a visitor who keeps coming back." }
  ];
  function nextDrawer() {
    if (!isHome) return;
    var up = COMING.filter(function (c) { return c.date >= now.ymd; })[0];
    var cab = document.querySelector("main .cabinet");
    if (!up || !cab) return;
    var d = new Date(up.date + "T12:00:00");
    var nice = d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" });
    var today = up.date === now.ymd;
    var el = document.createElement(today ? "a" : "button");
    el.className = "drawer has-icon next-drawer" + (today ? " open" : "");
    if (today) el.href = "https://open.spotify.com/show/64ww9guxLLeLLj0aD7bXne";
    else el.type = "button";
    el.innerHTML = '<img class="drawer-icon" src="' + root + 'assets/icons/keyhole.svg" alt="" width="56" height="56"><strong>' +
      (today ? up.label + " is out today" : "Locked: " + up.label) + "</strong><span>" +
      (today ? "The drawer is open. Listen on Spotify." : "Something rattles inside. It opens " + nice + ". " + '<em class="tease" hidden>' + up.tease + "</em>") + "</span>";
    if (!today) el.addEventListener("click", function () {
      el.classList.remove("rattle"); void el.offsetWidth; el.classList.add("rattle");
      var t = el.querySelector(".tease"); if (t) t.hidden = false;
      try { var a = new Audio(root + "assets/audio/drawer.mp3"); a.volume = 0.4; a.play().catch(function () {}); } catch (e) {}
    });
    cab.insertBefore(el, cab.firstChild);
  }

  // for the backstage page
  window.PeculiariumWonders = {
    witching: function (on) { html.classList.toggle("witching", on); witchingClock(on); },
    season: function (name) {
      SEASON = name || "";
      document.querySelectorAll(".jar-acc, .season-acc").forEach(function (e) { e.remove(); });
      ["winter", "halloween", "valentine"].forEach(function (s) { html.classList.remove("season-" + s); });
      if (!SEASON) return;
      html.classList.add("season-" + SEASON);
      jarDecor();
      document.querySelectorAll(".drifting-ghost, .companion").forEach(dress);
    },
    weather: function (t, code, wind) {
      var w = jarWrap(); if (!w) return;
      w.className = w.className.replace(/\bwx-\S+/g, "").trim();
      w.querySelectorAll(".wx-umbrella, .wx-flakes, .wx-scarf, .wx-sweat, .wx-frost, .wx-icicles, .wx-cloud, .wx-drops, .wx-mist, .wx-gusts, .wx-sun, .wx-heat").forEach(function (e) { e.remove(); });
      document.querySelectorAll(".wx-label").forEach(function (e) { e.remove(); });
      try { sessionStorage.setItem("pec-weather", JSON.stringify({ at: Date.now(), cur: { temperature_2m: t, weather_code: code, wind_speed_10m: wind } })); } catch (e) {}
      weather();
    }
  };
  function start() {
    seasons();
    if (html.classList.contains("witching")) witchingClock(true);
    weather();
    greet();
    spiders();
    visiting();
    visitingLedger();
    nextDrawer();
  }
  if (document.readyState !== "loading") start();
  else document.addEventListener("DOMContentLoaded", start);
})();

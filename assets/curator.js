/* Petunia's Peculiarium: the curator's desk on backstage.
   This week (release checklist), notice board inbox, draft lines (Keep / Change),
   ghost parade roster, story backlog. Saves to the notice-board worker's curator store
   when the curator key is saved on this device; otherwise ticks stay on this device. */
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var key = ""; try { key = localStorage.getItem("pec-curator-key") || ""; } catch (e) {}
  var api = "";

  // ---------- the season calendar (keep in step with the season plan) ----------
  var SCHEDULE = [
    { d: "2026-12-13", ep: 6, title: "Boon Appétit", story: "Boon Island, 1710: shipwrecked sailors on a bare rock, and what they ate." },
    { d: "2026-12-20", ep: 7, title: "A Long Winter's Nap", story: "Chicopee, Christmas 1919: bootleg whiskey cut with wood alcohol." },
    { d: "2026-12-27", ep: 8, title: "Receiving vaults", story: "Winter tombs for the dead who waited for the thaw. Atticus's letter." },
    { d: "2027-01-03", ep: 9, title: "Leonora Piper", story: "Boston's famous medium. Atticus speaks." },
    { d: "2027-01-10", ep: 10, title: "The Barrels in the Charles", story: "Bodies found in barrels in the river." },
    { d: "2027-01-17", ep: 11, title: "The Molasses Flood", story: "A tank bursts and a wave of molasses sweeps the North End, 1919." },
    { d: "2027-01-24", ep: 12, title: "Half-Hanged Mary", story: "Hanged as a witch, and still alive in the morning." },
    { d: "2027-01-31", ep: 13, title: "Mercy Brown", story: "A New England family digs up their dead to stop a vampire." },
    { d: "2027-02-07", ep: 14, title: "The Suit Case Mystery", story: "A young woman found in pieces in a suitcase, 1905." },
    { d: "2027-02-14", ep: 15, title: "Harriot Hunt", story: "The woman who practised medicine when Harvard wouldn't let her in." },
    { d: "2027-02-21", ep: 16, title: "The Gloucester Sea Serpent", story: "1817: hundreds of people see a sea serpent in Gloucester harbour, and learned men set out to prove it." },
    { d: "2027-02-28", ep: 17, title: "Smallpox", story: "Scripted as a bonus; grown into a full episode." },
    { d: "2027-03-07", ep: 18, title: "Dr. Tumblety", story: "A fake 'Indian Herb Doctor' flees a manslaughter case in Saint John and parades through Boston on a white horse. (If his Boston years hold up.)" },
    { d: "2027-03-14", ep: 19, title: "The Sleepwalker of Cedar Lane", story: "Boston, 1845: Albert Tirrell kills Maria Bickford, and the jury lets him go because he was sleepwalking." },
    { d: "2027-03-21", ep: 20, title: "The Cocoanut Grove Fire", story: "Boston, 1942: a nightclub fire kills 492 behind blocked and revolving doors." },
    { d: "2027-03-28", ep: 21, title: "Open", story: "Pick from the backlog." },
    { d: "2027-04-04", ep: 22, title: "Tewksbury, 1883", story: "The state poorhouse: bodies of the poor sold to medical schools, and their skin tanned. Leads into the finale." },
    { d: "2027-04-11", ep: 23, title: "James Allen (finale)", story: "The highwayman whose confession was bound in his own skin. The body game ends." }
  ];
  var CHECKS = [
    ["script", "Script final"], ["recorded", "Recorded"], ["mix", "Mix approved"], ["spotify", "Scheduled in Spotify, with notes"],
    ["page", "Episode page"], ["chapters", "Chapter list"], ["transcript", "Transcript"], ["images", "Images on the page"],
    ["specimen", "Hidden specimen"], ["cartoon", "How was your day cartoon"], ["song", "Song added to the playlist"],
    ["promos", "Promo clips posted"]
  ];
  var BACKLOG = [
    ["Tewksbury, 1883", "Hearings into the state poorhouse: bodies of the poor sold to medical schools, and their skin tanned into leather. Leads into the Allen finale.", "ne"],
    ["The sleepwalker of Cedar Lane, 1845", "Albert Tirrell cut Maria Bickford's throat and set the house alight. His lawyer argued he was sleepwalking, and the jury let him go.", "ne"],
    ["The Cocoanut Grove fire, 1942", "A nightclub fire kills 492 behind blocked and revolving doors, and changes how burns are treated. Listed as a bonus.", "ne"],
    ["Dr. Tumblety's jars", "A quack 'doctor' and Ripper suspect who showed guests his collection of wombs in jars (in Washington, D.C.). Irish-born, raised in Rochester, NY; lived flamboyantly in Boston after fleeing a manslaughter case in Saint John, 1860.", "out"],
    ["'Old Shakespeare', 1891", "Carrie Brown, an ageing woman from Salem who recited Shakespeare, murdered in a New York hotel. Called America's Jack the Ripper.", "out"],
    ["Edward Rulloff's brain", "A murderer who called himself a philologist, hanged in 1871. His enormous brain is still in a jar at Cornell.", "out"],
    ["The Gloucester sea serpent, 1817", "Hundreds of people see a sea serpent in Gloucester harbour, and learned men set out to prove it.", "ne"],
    ["Smallpox (bonus)", "Already scripted as a bonus; could grow into a full episode.", "ne"],
    ["Mother Goose (bonus)", "Already scripted as a bonus; could grow into a full episode.", "ne"]
  ];
  var BACKLOG_NOTE = "From memory, still to be researched. Full list: the Story map in the project.";

  // ---------- storage: the worker's curator store, else this device ----------
  var local = {}; try { local = JSON.parse(localStorage.getItem("pec-desk") || "{}") || {}; } catch (e) {}
  var saveLocal = function () { try { localStorage.setItem("pec-desk", JSON.stringify(local)); } catch (e) {} };
  var store = {};
  function post(body) {
    body.key = key;
    try { body.member = localStorage.getItem("pec-member") || ""; } catch (e) {}
    return fetch(api.replace(/\/$/, "") + "/tidy", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); });
  }
  var online = false;
  function load(prefix) {
    if (!online) return Promise.resolve();
    return post({ action: "kv_get", prefix: prefix }).then(function (j) {
      (j.items || []).forEach(function (it) { store[it.k] = it.v; });
    }).catch(function () {});
  }
  function get(k) { return k in store ? store[k] : local[k]; }
  function set(k, v) {
    local[k] = v; saveLocal(); store[k] = v;
    if (online) post({ action: "kv_set", k: k, v: v }).catch(function () {});
  }

  // ---------- this week ----------
  function today() {
    var p = new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
    return p; // YYYY-MM-DD
  }
  function nice(d) {
    var dt = new Date(d + "T12:00:00");
    return dt.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
  }
  function daysTo(d) { return Math.round((Date.parse(d + "T12:00:00") - Date.parse(today() + "T12:00:00")) / 864e5); }
  function drawWeek() {
    var box = $("desk-week"); if (!box) return;
    var t = today(), i = 0;
    while (i < SCHEDULE.length - 1 && SCHEDULE[i].d < t) i++;
    var cur = SCHEDULE[i], next = SCHEDULE[i + 1];
    var n = daysTo(cur.d), when = n === 0 ? "today" : n === 1 ? "tomorrow" : n > 1 ? "in " + n + " days" : "out";
    var done = CHECKS.filter(function (c) { return get("check:" + cur.d + ":" + c[0]) === "1"; }).length;
    box.innerHTML = '<div class="wk-head"><p class="wk-date">' + esc(nice(cur.d)) + ' <span>' + esc(when) + '</span></p>' +
      '<p class="wk-title">Episode ' + cur.ep + ': ' + esc(cur.title) + '</p><p class="small">' + esc(cur.story) + '</p>' +
      '<p class="wk-count">' + done + ' of ' + CHECKS.length + ' done</p></div>' +
      '<ul class="wk-list">' + CHECKS.map(function (c) {
        var on = get("check:" + cur.d + ":" + c[0]) === "1";
        return '<li><label><input type="checkbox" data-k="check:' + cur.d + ':' + c[0] + '"' + (on ? " checked" : "") + '> ' + esc(c[1]) + '</label></li>';
      }).join("") + '</ul>' +
      (next ? '<p class="small wk-next">Next: ' + esc(nice(next.d)) + ', Episode ' + next.ep + ': ' + esc(next.title) + '</p>' : "");
    box.querySelectorAll("input[type=checkbox]").forEach(function (cb) {
      cb.addEventListener("change", function () { set(cb.dataset.k, cb.checked ? "1" : "0"); drawWeek(); });
    });
    var all = $("desk-season");
    if (all) all.innerHTML = SCHEDULE.map(function (s) {
      var dn = CHECKS.filter(function (c) { return get("check:" + s.d + ":" + c[0]) === "1"; }).length;
      return '<li' + (s === cur ? ' class="now"' : "") + '><span class="sd">' + esc(nice(s.d)) + '</span> Ep ' + s.ep + ': ' + esc(s.title) + (dn ? ' <span class="small">(' + dn + '/' + CHECKS.length + ')</span>' : "") + '</li>';
    }).join("");
  }

  // ---------- inbox ----------
  function drawInbox() {
    var box = $("desk-inbox"); if (!box) return;
    if (!online) { box.innerHTML = '<p class="small">Save your curator key above, and paste the latest notice board code into Cloudflare, to see held notes here.</p>'; return; }
    box.innerHTML = '<p class="small">Checking the board...</p>';
    post({ action: "held" }).then(function (j) {
      if (!j.ok) { box.innerHTML = '<p class="small">' + esc(j.error || "The board didn't answer.") + ' (Has the new code been pasted into Cloudflare?)</p>'; return; }
      var items = j.held || [];
      if (!items.length) { box.innerHTML = '<p class="small">Nothing held back. Every note is on the board.</p>'; return; }
      box.innerHTML = items.map(function (n) {
        return '<div class="inbox-item" data-id="' + n.id + '"><p class="inbox-msg">' + (n.kind === "sticker" ? "A sticker: " + esc(n.sticker) : esc(n.message)) + '</p>' +
          '<p class="small">' + esc(n.name || "A visitor") + ' · ' + esc(n.created_at) + (n.link ? ' · link: ' + esc(n.link) : "") + '</p>' +
          '<p><button type="button" data-a="approve">Put it on the board</button> <button type="button" data-a="bin">Bin it</button></p></div>';
      }).join("");
      box.querySelectorAll("button[data-a]").forEach(function (b) {
        b.addEventListener("click", function () {
          var item = b.closest(".inbox-item");
          post({ action: b.dataset.a, id: item.dataset.id }).then(function (r) {
            if (r.ok) { item.innerHTML = '<p class="small">' + (b.dataset.a === "approve" ? "Pinned to the board." : "Binned.") + '</p>'; }
          });
        });
      });
    }).catch(function () { box.innerHTML = '<p class="small">The board couldn\'t be reached.</p>'; });
  }

  // ---------- draft lines ----------
  function lines() {
    var P = window.PeculiariumCurios || {}, W = window.PeculiariumWonders || {}, D = P.drafts || {}, out = [];
    (P.specimens || []).forEach(function (s) {
      out.push({ group: "Specimens", ref: "spec:" + s.id + ":line", label: s.label + " (Petunia's line)", text: s.line });
      if (s.hint && !s.nohint) out.push({ group: "Specimens", ref: "spec:" + s.id + ":hint", label: s.label + " (hint)", text: s.hint });
    });
    (W.visitors || []).forEach(function (v) {
      out.push({ group: "Visiting specimens", ref: "vis:" + v.m + ":line", label: v.label + " (Petunia's line)", text: v.line });
      out.push({ group: "Visiting specimens", ref: "vis:" + v.m + ":riddle", label: v.label + " (riddle)", text: v.riddle });
    });
    (P.whispers || []).forEach(function (w) { out.push({ group: "Whispers", ref: "whisper:" + w.at, label: "Whisper at " + w.at + " specimens", text: w.text }); });
    (D.messages || []).forEach(function (m) { out.push({ group: "Messages from beyond", ref: "msg:" + m.id, label: (m.via === "board" ? "Atticus, spirit board" : "Petunia, necrophone") + " (" + m.when + ")", text: m.text }); });
    (D.answers || []).forEach(function (a, i) { out.push({ group: "Spirit board answers", ref: "ans:" + i, label: "Stock answer", text: a }); });
    (D.keywords || []).forEach(function (k, i) { out.push({ group: "Spirit board answers", ref: "kw:" + i, label: "When asked about " + k[0].replace(/^\/|\/i?$/g, "").replace(/\|/g, ", "), text: k[1] }); });
    (D.interrupt || []).forEach(function (t, i) { out.push({ group: "Petunia interrupts", ref: "int:" + i, label: "Necrophone interruption", text: t }); });
    out.push({ group: "Site words", ref: "workshop:ai-line", label: "Workshop page credit", text: "Designed, written and directed by Marie, and built with the help of an AI coding assistant." });
    return out;
  }
  var lineFilter = "todo", openGroups = {};
  function drawLines() {
    var box = $("desk-lines"); if (!box) return;
    var all = lines(), groups = {};
    var verdict = function (l) { try { return JSON.parse(get("line:" + l.ref) || "null"); } catch (e) { return null; } };
    var todo = all.filter(function (l) { return !verdict(l); }).length;
    $("desk-lines-count").textContent = (all.length - todo) + " of " + all.length + " looked at";
    all.forEach(function (l) {
      var v = verdict(l);
      if (lineFilter === "todo" && v) return;
      if (lineFilter === "change" && !(v && v.verdict === "change")) return;
      (groups[l.group] = groups[l.group] || []).push({ l: l, v: v });
    });
    var html = Object.keys(groups).map(function (g) {
      return '<details class="line-group"' + (openGroups[g] ? " open" : "") + ' data-g="' + esc(g) + '"><summary>' + esc(g) + ' <span class="small">(' + groups[g].length + ')</span></summary>' + groups[g].map(function (x) {
        var l = x.l, v = x.v;
        return '<div class="line-card' + (v ? " " + v.verdict : "") + '" data-ref="' + esc(l.ref) + '"><p class="small">' + esc(l.label) + '</p>' +
          '<p class="line-text">' + esc(l.text) + '</p>' +
          (v && v.verdict === "change" ? '<p class="line-new">Change to: ' + esc(v.text) + '</p>' : "") +
          '<p><button type="button" data-a="keep">' + (v && v.verdict === "keep" ? "Kept ✓" : "Keep") + '</button> <button type="button" data-a="change">Change</button></p>' +
          '<div class="line-edit" hidden><textarea rows="3">' + esc(v && v.text ? v.text : l.text) + '</textarea><button type="button" data-a="save">Save the change</button></div></div>';
      }).join("") + '</details>';
    }).join("");
    box.innerHTML = html || '<p class="small">' + (lineFilter === "todo" ? "All looked at. Claude can apply your changes next time you ask." : "Nothing here.") + '</p>';
    box.querySelectorAll(".line-group").forEach(function (d) {
      d.addEventListener("toggle", function () { openGroups[d.dataset.g] = d.open; });
    });
    box.querySelectorAll(".line-card").forEach(function (c) {
      var ref = c.dataset.ref;
      c.querySelector('[data-a="keep"]').addEventListener("click", function () { set("line:" + ref, JSON.stringify({ verdict: "keep" })); drawLines(); });
      c.querySelector('[data-a="change"]').addEventListener("click", function () { c.querySelector(".line-edit").hidden = false; c.querySelector("textarea").focus(); });
      c.querySelector('[data-a="save"]').addEventListener("click", function () {
        var t = c.querySelector("textarea").value.trim(); if (!t) return;
        set("line:" + ref, JSON.stringify({ verdict: "change", text: t })); drawLines();
      });
    });
  }

  // ---------- parade roster ----------
  function drawRoster() {
    var box = $("desk-roster"); if (!box) return;
    var P = window.PeculiariumCurios || {}, cast = P.paradeCast || [], root = P.root || "";
    var seen = {}; try { seen = JSON.parse(localStorage.getItem("pec-ghosts-seen") || "{}"); } catch (e) {}
    box.innerHTML = cast.map(function (id) {
      return '<button type="button" class="roster-ghost" data-id="' + esc(id) + '"><img src="' + root + 'assets/ghosts/parade/' + esc(id) + '.svg" alt="" width="60" height="75"><span>' + esc(id.replace(/-/g, " ")) + '</span>' + (seen[id] ? '<span class="small">seen ' + seen[id] + '×</span>' : "") + '</button>';
    }).join("");
    box.querySelectorAll(".roster-ghost").forEach(function (b) {
      b.addEventListener("click", function () { if (P.parade) P.parade(["march", "conga", "chase"][Math.floor(Math.random() * 3)], b.dataset.id); });
    });
    var w = $("desk-wish"); if (w) {
      w.value = get("roster:wishlist") || "";
      w.onchange = function () { set("roster:wishlist", w.value); };
    }
  }

  // ---------- story backlog ----------
  function drawBacklog() {
    var box = $("desk-backlog"); if (!box) return;
    // Marie (8 Dec): this season is New England only; stories from elsewhere are kept apart for later
    var item = function (b, i) {
      var star = get("backlog:" + i) === "1";
      return '<li><button type="button" class="star" aria-pressed="' + star + '" data-i="' + i + '" aria-label="Mark as a favourite">' + (star ? "★" : "☆") + '</button> <strong>' + esc(b[0]) + '</strong><br><span class="small">' + esc(b[1]) + '</span></li>';
    };
    var group = function (region, title) {
      var rows = BACKLOG.map(function (b, i) { return b[2] === region ? item(b, i) : ""; }).join("");
      return rows ? '<li class="backlog-head" style="list-style:none;margin:1rem 0 .3rem"><strong>' + title + '</strong></li>' + rows : "";
    };
    box.innerHTML = group("ne", "New England (for this season)") + group("out", "Outside New England (for later seasons)");
    $("desk-backlog-note").textContent = BACKLOG_NOTE;
    box.querySelectorAll(".star").forEach(function (b) {
      b.addEventListener("click", function () { set("backlog:" + b.dataset.i, get("backlog:" + b.dataset.i) === "1" ? "0" : "1"); drawBacklog(); });
    });
  }

  function drawAll() { drawWeek(); drawInbox(); drawLines(); drawRoster(); drawBacklog(); }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-lines]").forEach(function (b) {
      b.addEventListener("click", function () {
        lineFilter = b.dataset.lines;
        document.querySelectorAll("[data-lines]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
        drawLines();
      });
    });
    var r = $("desk-inbox-refresh"); if (r) r.addEventListener("click", drawInbox);
    fetch("data/notes.json", { cache: "no-store" }).then(function (x) { return x.json(); }).then(function (c) {
      api = c.api_url || "";
      var mem = ""; try { mem = localStorage.getItem("pec-member") || ""; } catch (e) {}
      if ((!key && !mem) || !api) return;
      return post({ action: "kv_get", prefix: "" }).then(function (j) {
        if (j && j.ok) { online = true; (j.items || []).forEach(function (it) { store[it.k] = it.v; }); }
      }).catch(function () {});
    }).catch(function () {}).then(function () {
      var st = $("desk-status");
      if (st) st.textContent = online ? "Saving to the board's store, so ticks and choices follow you to any device with your key." : "Saving on this device only until your key is saved and the new board code is pasted.";
      // curios.js and wonders.js load deferred too; wait a moment so their lists exist
      setTimeout(drawAll, 300);
    });
  });
})();

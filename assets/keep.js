/* Petunia's Peculiarium: the keep (24 Dec 2026). One shared place for what a visitor has found, their rank and their settings.

   It moves nothing. Everything stays in this browser under the same names it always had (pec-specimens, pec-weekly, pec-games ...),
   so a page that uses the keep and a page that doesn't yet see the same things, and nobody's progress has to be carried over.
   Three promises:
   - A find is only ever added. No function in here can take one away.
   - It looks again before every write, so two open tabs, or two panels, can't undo each other.
   - If something saved can't be read, a copy is set aside (pec-rescue-<name>) before anything new is written over it.

     PeculiariumKeep.finds.has('specimens', 'splinter')     .add('weekly', 'salts')   .all('organs')   .merge('specimens', {...})
                                                            .fromCard(member.jars), the jars that come with a calling card
     PeculiariumKeep.rank()                                 the one rank, for the ledger and pinned notes: { level, name, marks, next, more, opens, waiting, games }
     PeculiariumKeep.keys()                                 the lodger's keys: [{ room, name, rank, held }]   .holds('lab')
     PeculiariumKeep.collector()                            how far along the ten specimens are, for the gilding on a teacup: { level (0 to 3), n, total }
     PeculiariumKeep.settings.get('calm')                   .set('calm', true)
     PeculiariumKeep.games.all()                            what the tenancy agreement holds: { signed, house, works, later }   .answer({ house, works }, later)
     PeculiariumKeep.on(function (what) { ... })            told of every change made on this page: { kind, id } or { setting, value }

   Load it before the scripts that use it. How it fits with the rest: docs/code-map.md. Tests: tests/keep.test.js. */
(function () {
  "use strict";
  if (window.PeculiariumKeep) return;

  /* ---------- the drawer itself: this browser's storage, or, when the browser won't lend any, this page's memory ---------- */
  var memory = {};
  function read(k) { try { var v = localStorage.getItem(k); return v === null && memory.hasOwnProperty(k) ? memory[k] : v; } catch (e) { return memory.hasOwnProperty(k) ? memory[k] : null; } }
  function write(k, v) { v = String(v); try { localStorage.setItem(k, v); delete memory[k]; return true; } catch (e) { memory[k] = v; return false; } }
  function plain(o) { return !!o && typeof o === "object" && !Array.isArray(o); }
  function readMap(k) { var o = null; try { o = JSON.parse(read(k) || "{}"); } catch (e) {} return plain(o) ? o : {}; }
  function unreadable(k) { var v = read(k); if (v === null || v === "" || v === "null") return false; try { return !plain(JSON.parse(v)); } catch (e) { return true; } }
  function writeMap(k, o) {
    if (unreadable(k) && read("pec-rescue-" + k.replace(/^pec-/, "")) === null) write("pec-rescue-" + k.replace(/^pec-/, ""), read(k));
    return write(k, JSON.stringify(o));
  }

  var ears = [];
  function tell(what) { ears.slice().forEach(function (fn) { try { fn(what); } catch (e) {} }); }

  /* ---------- finds: each kind is a map of { id: when it was found }; for the visitors, { month: what it was } ---------- */
  var KINDS = {
    specimens: "pec-specimens",   // the ten behind the brass keyholes (curios.js has the list)
    weekly: "pec-weekly",         // one with each episode, from Episode 9 (weekly.js)
    organs: "pec-organs",         // The Works (subject.js)
    visitors: "pec-visitors"      // the visiting specimens, first week of a month (wonders.js)
  };
  function keyOf(kind) { if (!KINDS.hasOwnProperty(kind)) throw new Error("The keep has no kind of find called " + kind); return KINDS[kind]; }
  // the ids that count. For the specimens that is curios.js's list, when the page has it; anything else saved is kept but not counted
  function counted(kind) { var C = window.PeculiariumCurios; return kind === "specimens" && C && C.specimens ? C.specimens.map(function (s) { return s.id; }) : null; }
  function all(kind) { return readMap(keyOf(kind)); }
  function has(kind, id) { var f = all(kind); return f.hasOwnProperty(id) && !!f[id]; }
  function count(kind) { var f = all(kind), ids = counted(kind) || Object.keys(f); return ids.filter(function (id) { return f.hasOwnProperty(id) && f[id]; }).length; }
  // adds whatever isn't there yet, keeps the older date of anything that is, and answers with the ids that were new
  function merge(kind, more) {
    var k = keyOf(kind), f = readMap(k), fresh = [];
    if (plain(more)) Object.keys(more).forEach(function (id) { if (id && more[id] && !f[id]) { f[id] = more[id]; fresh.push(id); } });
    if (!fresh.length) return fresh;
    writeMap(k, f);
    var ids = counted(kind);
    if (ids && ids.every(function (id) { return f[id]; })) { write("pec-collector", "1"); write("pec-earned", "1"); }   // the whole collection: the wax seal and the locked drawer
    fresh.forEach(function (id) { tell({ kind: kind, id: id }); });
    return fresh;
  }
  function add(kind, id, when) { var m = {}; m[id] = when || Date.now(); return merge(kind, m).length > 0; }

  // jars that come back with a calling card (the worker's { id: 1 }). Only specimens we know. The card doesn't say when they were
  // found, so they are saved as 1, "some time ago", and the ladder below counts them all at once
  function fromCard(jars) {
    var ids = counted("specimens"), m = {};
    if (plain(jars)) Object.keys(jars).forEach(function (id) { if (jars[id] && (!ids || ids.indexOf(id) >= 0)) m[id] = 1; });
    return merge("specimens", m);
  }

  /* ---------- the one rank ladder (games plan, 16 Dec 2026), shown in the ledger, and beside the name on a pinned note ----------
     Names, order and numbers confirmed by Marie, 27 Dec. To change one, change it here; nothing else knows them.
     Pinned notes keep a rank by its place in this list, so change names freely but don't slip a new one into the middle.
     Every find is a mark. marks = how many a rank asks for; from = a day before which nobody has it (Boston date).
     The pace: an episode's find each week from 3 January, plus seven others, is 22 by the finale on 11 April 2027. */
  var LADDER = [
    { name: "Visitor", marks: 0 },
    { name: "Dresser", marks: 3 },
    { name: "House Pupil", marks: 6 },
    { name: "Resurrectionist", marks: 11 },
    { name: "Demonstrator of Anatomy", marks: 16 },
    { name: "Mad Scientist", marks: 22, from: "2027-04-11" }
  ];
  // the lodger's keys (Marie, 27 Dec 2026): one with each rank, kept in the hollow at the back of the notebook. A key only ever opens
  // something; every other way in still works, and rank never goes down, so a key is never taken back. room is the name in rooms.js.
  // Claude's choice of doors, for Marie to check. The keys to the hill and to the case have nothing to turn yet: see docs/code-map.md
  var KEYS = [
    { rank: 1, room: "lab", name: "The cellar and laboratory" },
    { rank: 2, room: "penelope", name: "Penelope’s room" },
    { rank: 3, room: "copps", name: "Copp’s Hill, after dark" },
    { rank: 4, room: "occult", name: "The chained case in the library" },
    { rank: 5, room: "case", name: "The Season One case, in the attic" }
  ];
  function keys() { var l = rank().level; return KEYS.map(function (k) { return { room: k.room, name: k.name, rank: LADDER[k.rank].name, held: l >= k.rank }; }); }
  // what feeds it, and how many marks each may add in a week (Sunday to Saturday, Boston). Anything over waits its turn and goes in
  // by itself the next week: nothing is lost, nothing has to be done, and staying away costs nothing.
  // Keeping House adds nothing yet; when it opens to visitors, give it a kind of find above and a line here.
  var FEEDS = [
    { id: "jars", name: "The Jar Hunt", kinds: ["specimens", "visitors"], week: 3 },
    { id: "episodes", name: "From the episodes", kinds: ["weekly"], week: 2 },
    { id: "works", name: "The Works", kinds: ["organs"], week: 1 }   // the organs only: the frame is the ten specimens, already counted
  ];
  function bostonDay(ms) {
    try { return new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date(ms)); }
    catch (e) { return new Date(ms).toISOString().slice(0, 10); }
  }
  function weekOf(ms) { return Math.floor((Date.parse(bostonDay(ms)) / 864e5 + 4) / 7); }   // weeks turn over on Sunday, when the episodes come out
  // when something was found. The visitors are saved by month, not by time; anything without a real date counts as long ago
  function foundAt(kind, id, v) { var t = kind === "visitors" ? Date.parse(id + "-01T17:00:00Z") : v; return typeof t === "number" && t > 1e12 ? t : 0; }
  function feed(f, week) {
    var weeks = [], at = -1, used = 0, marks = 0;
    f.kinds.forEach(function (kind) { var m = all(kind), ids = counted(kind) || Object.keys(m); ids.forEach(function (id) { if (m.hasOwnProperty(id) && m[id]) weeks.push(Math.min(week, weekOf(foundAt(kind, id, m[id])))); }); });
    weeks.sort(function (a, b) { return a - b; }).forEach(function (w) {
      if (w > at) { at = w; used = 0; } else if (used >= f.week) { at++; used = 0; }
      used++; if (at <= week) marks++;
    });
    return { id: f.id, name: f.name, found: weeks.length, marks: marks, waiting: weeks.length - marks };
  }
  function rank() {
    var today = bostonDay(Date.now()), week = weekOf(Date.now()), games = FEEDS.map(function (f) { return feed(f, week); });
    var marks = games.reduce(function (n, g) { return n + g.marks; }, 0), level = 0;
    LADDER.forEach(function (r, i) { if (marks >= r.marks && (!r.from || today >= r.from)) level = i; });
    var up = LADDER[level + 1] || null;
    return { level: level, name: LADDER[level].name, marks: marks, next: up ? up.name : null, more: up ? Math.max(0, up.marks - marks) : 0, opens: up && up.from && today < up.from ? up.from : null,
      waiting: games.reduce(function (n, g) { return n + g.waiting; }, 0), games: games };
  }

  /* ---------- the ten specimens alone: how much gilding a teacup has earned, 0 to 3 (the worker keeps no higher) ---------- */
  function collector() {
    var ids = counted("specimens"), total = ids ? ids.length : 10, n = count("specimens"), level = n >= total ? 3 : n >= 6 ? 2 : n >= 3 ? 1 : 0;
    return { level: level, n: n, total: total };
  }

  /* ---------- settings: where each one lives, and how it is written there ---------- */
  function inside(k, field) {   // one tick among several kept together: only that one is changed
    return { get: function () { var o = readMap(k); return o.hasOwnProperty(field) ? !!o[field] : null; }, set: function (v) { var o = readMap(k); o[field] = !!v; writeMap(k, o); } };
  }
  function game(id) {           // joining or leaving a game also counts as having answered the tenancy agreement
    return { get: inside("pec-games", id).get, set: function (v) { var o = readMap("pec-games"); o[id] = !!v; o.signed = true; delete o.later; writeMap("pec-games", o); } };
  }
  var SETTINGS = {
    big: inside("pec-access", "big"), contrast: inside("pec-access", "contrast"), easyfont: inside("pec-access", "easyfont"), plain: inside("pec-access", "plain"), calm: inside("pec-access", "calm"),
    clock: { get: function () { var v = read("pec-clock-off"); return v === null ? null : v !== "1"; }, set: function (v) { write("pec-clock-off", v ? "0" : "1"); } },   // true = it ticks
    air: { get: function () { var v = read("pec-air"); return v === null || v === "" || isNaN(+v) ? null : Math.max(0, Math.min(1, +v)); }, set: function (v) { write("pec-air", Math.max(0, Math.min(1, +v || 0))); } },   // dust, 0 to 1
    house: game("house"), works: game("works")
  };
  // the tenancy agreement, answered in one go. later = "Just look around for now": signed, both games off
  function answer(ticks, later) { var o = { signed: true }; Object.keys(ticks).forEach(function (id) { o[id] = !!ticks[id]; }); if (later) o.later = true; writeMap("pec-games", o); Object.keys(ticks).forEach(function (id) { tell({ setting: id, value: !!ticks[id] }); }); }
  function setting(id) { if (!SETTINGS.hasOwnProperty(id)) throw new Error("The keep has no setting called " + id); return SETTINGS[id]; }

  window.PeculiariumKeep = {
    finds: { all: all, has: has, count: count, add: add, merge: merge, fromCard: fromCard },
    rank: rank, keys: keys, holds: function (room) { return keys().some(function (k) { return k.held && k.room === room; }); }, ladder: function () { return LADDER.map(function (r) { return { name: r.name, marks: r.marks, from: r.from || null }; }); }, collector: collector,
    // get answers null when the visitor has never chosen, so each script can go on using its own starting value
    settings: { get: function (id) { return setting(id).get(); }, set: function (id, v) { setting(id).set(v); tell({ setting: id, value: setting(id).get() }); } },
    games: { all: function () { return readMap("pec-games"); }, answer: answer },
    on: function (fn) { ears.push(fn); return function () { ears = ears.filter(function (x) { return x !== fn; }); }; }
  };
})();

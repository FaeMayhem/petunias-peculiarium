/* Petunia's Peculiarium: the keep (24 Dec 2026). One shared place for what a visitor has found, their rank and their settings.

   It moves nothing. Everything stays in this browser under the same names it always had (pec-specimens, pec-weekly, pec-games ...),
   so a page that uses the keep and a page that doesn't yet see the same things, and nobody's progress has to be carried over.
   Three promises:
   - A find is only ever added. No function in here can take one away.
   - It looks again before every write, so two open tabs, or two panels, can't undo each other.
   - If something saved can't be read, a copy is set aside (pec-rescue-<name>) before anything new is written over it.

     PeculiariumKeep.finds.has('specimens', 'splinter')     .add('weekly', 'salts')   .all('organs')   .merge('specimens', {...})
     PeculiariumKeep.rank()                                 { level, name, n, total, next, more }
     PeculiariumKeep.settings.get('calm')                   .set('calm', true)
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

  /* ---------- rank: worked out from the finds each time, never saved, so it can't disagree with them ---------- */
  // the ladder as it stands on the site (10 Dec). The longer one in the games plan waits for Marie's yes: it would go here, and only here
  var LADDER = [[0, "Visitor"], [3, "Apprentice"], [6, "Anatomist"], ["all", "Curator"]];
  function rank() {
    var ids = counted("specimens"), total = ids ? ids.length : 10, n = count("specimens"), level = 0;
    function need(i) { return LADDER[i][0] === "all" ? total : LADDER[i][0]; }
    LADDER.forEach(function (r, i) { if (n >= need(i)) level = i; });
    var up = LADDER[level + 1];
    return { level: level, name: LADDER[level][1], n: n, total: total, next: up ? up[1] : null, more: up ? need(level + 1) - n : 0 };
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
  function setting(id) { if (!SETTINGS.hasOwnProperty(id)) throw new Error("The keep has no setting called " + id); return SETTINGS[id]; }

  window.PeculiariumKeep = {
    finds: { all: all, has: has, count: count, add: add, merge: merge },
    rank: rank,
    // get answers null when the visitor has never chosen, so each script can go on using its own starting value
    settings: { get: function (id) { return setting(id).get(); }, set: function (id, v) { setting(id).set(v); tell({ setting: id, value: setting(id).get() }); } },
    on: function (fn) { ears.push(fn); return function () { ears = ears.filter(function (x) { return x !== fn; }); }; }
  };
})();

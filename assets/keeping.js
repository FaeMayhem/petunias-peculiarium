/* Petunia's Peculiarium: Keeping House, phase 2 (27 Dec 2026). In Marie's curator view only.
   Petunia and Atticus move about the house by themselves and use what is in it, whatever answers their lowest need, on Boston time.
   - Petunia lives here. She is undead, with a body, and not a ghost. Atticus lives underground, in the tunnels, and comes over.
   - Now and then a question takes hold of Petunia (Marie, 27 Dec 2026) and she works for days without food, rest or her potions. It shows,
     slowly: "it would have to take several days". The calendar decides, so everyone who calls that week finds her in the same state.
     Vesalius wants his supper and tries to get her up; when she's far gone he stops asking. Atticus knows nothing of it until the sixth
     evening, when he comes over and sees to her, so it always ends. What a visitor saw of it is the one thing saved, as pec-keeping.
   - Nothing runs while nobody looks. The house's day starts at four in the morning, and where they are at any
     minute is worked out from the date and the clock, so every device agrees and nothing can go wrong while you're away.
   - Each thing in THINGS says which needs it answers, a little a minute. Each takes the lowest need and the best thing for it.
     To add a thing, add a line. `thing` is how the room's own label for it begins (tests/keeping.test.js checks it is really there).
   - Step 2 (27 Dec, Marie's yes to the drafted lines): bringing her back is the game. In the room she's in, the visitor finds it in objects
     (SIGNS, no figure): cold tea, ink, her potion bottle full on the sill, the lamp burning down, the cat on the page and then under the chair.
     Four sideways things (COAX): trim the lamp, move her potion to her hand, Vesalius's empty dish in the kitchen (fill it yourself and
     he has no reason to bother her; not after midnight), and the speaking tube in the hall, which brings Atticus when she's fraying or
     worse. Which of the first three works changes by the day (dice on the spell and the day, the same for everyone). Telling her to stop
     never works. Brought back, she goes to the kitchen with the cat and sleeps; what she found (PAGES) goes in the visitor's notebook,
     unless she was far gone; each gentle success is counted (eased) and she grows blunter with that visitor (RETURN). The calendar still
     ends it on the sixth evening for everyone: nobody is punished for staying away. rooms.js places the taps; notebook.js shows the pages.
   - No figures yet: the notes are plain text, in nobody's voice, on the backstage house plan and, with Keeping House ticked, in the house.
   games.js loads this, and only on Marie's devices, so visitors never download it. Needs and numbers are proposed (games plan). */
(function () {
  "use strict";
  var ROOMS = { study: "the study", hall: "the hall", library: "the library", parlor: "the séance parlor", music: "the music room", map: "the map room", kitchen: "the kitchen", glass: "the glasshouse",
    society: "the Society room", private: "her rooms", land: "the landing", bath: "the bathroom", attic: "the attic", roof: "the roof", lab: "the laboratory", tunnels: "the tunnels" };
  // which room opens into which, as the doors go
  var DOORS = [["study", "land"], ["land", "hall"], ["land", "bath"], ["land", "attic"], ["attic", "roof"], ["hall", "library"], ["hall", "music"], ["hall", "map"], ["hall", "kitchen"], ["hall", "society"], ["hall", "lab"],
    ["library", "parlor"], ["kitchen", "glass"], ["society", "private"], ["lab", "tunnels"]];
  // the needs, and how fast each runs down in the house, points an hour out of a hundred
  var NEEDS = {
    petunia: { curiosity: 21, tidiness: 12, vengeance: 10, warmth: 10 },
    atticus: { rest: 13, dignity: 17, company: 14, warmth: 12 }
  };
  // at his own place he rests, and keeps himself more or less tidy and warm; what he goes short of there is company
  var ATHIS = { rest: 15, dignity: -3, company: -6, warmth: -2 };
  // gives: points a minute. mins: how long, at least and at most. hours: Boston clock, from and to (may run past midnight)
  var THINGS = [
    { id: "shelves", room: "library", thing: "Shelves of books", mins: [25, 60], petunia: { doing: "reading", gives: { curiosity: 1 } } },
    { id: "lectern", room: "library", thing: "A great book open", mins: [15, 35], petunia: { doing: "at the great book on the lectern", gives: { curiosity: 1.1 } } },
    { id: "sources", room: "library", thing: "The reference drawers", mins: [15, 40], petunia: { doing: "checking the sources", gives: { vengeance: 1, curiosity: .3 } } },
    { id: "wingchair", room: "library", thing: "A wing chair", mins: [25, 55], atticus: { doing: "resting in the wing chair", gives: { rest: 1.1 } } },
    { id: "desk", room: "study", mins: [20, 45], petunia: { doing: "writing letters at her desk", gives: { vengeance: 1.2 } } },
    { id: "scales", room: "lab", thing: "Brass apothecary scales", mins: [25, 60], petunia: { doing: "weighing things out on the scales", gives: { curiosity: 1.2 } } },
    { id: "instruments", room: "lab", thing: "A rack of surgical instruments", mins: [12, 30], petunia: { doing: "putting the instruments in order", gives: { tidiness: 1.3 } } },
    { id: "planchest", room: "map", thing: "A plan chest", mins: [15, 40], petunia: { doing: "going through the plan chest", gives: { curiosity: 1 } } },
    { id: "souvenirs", room: "map", thing: "The souvenir shelves", mins: [10, 25], petunia: { doing: "dusting the souvenirs", gives: { tidiness: 1.1 } } },
    { id: "watering", room: "glass", thing: "A watering can", mins: [10, 25], hours: [7, 20], petunia: { doing: "watering the plants", gives: { tidiness: 1, curiosity: .5 } } },
    { id: "seeds", room: "glass", thing: "A seed cabinet", mins: [10, 25], petunia: { doing: "at the seed cabinet", gives: { vengeance: 1.1 } } },
    { id: "range", room: "kitchen", thing: "The kitchen range", mins: [10, 30], petunia: { doing: "warming up by the range", gives: { warmth: 2 } }, atticus: { doing: "warming up by the range", gives: { warmth: 2 } } },
    { id: "sink", room: "kitchen", thing: "The stone sink", mins: [8, 20], petunia: { doing: "washing up", gives: { tidiness: 1.3 } } },
    { id: "fire", room: "parlor", thing: "A black marble fireplace", mins: [15, 35], petunia: { doing: "sitting by the fire", gives: { warmth: 1.7 } }, atticus: { doing: "sitting by the fire", gives: { warmth: 1.7, rest: .4 } } },
    { id: "tub", room: "bath", thing: "A claw-foot tub", mins: [25, 50], alone: true, petunia: { doing: "in the bath", gives: { warmth: 1.5, tidiness: 1 } }, atticus: { doing: "in the bath", gives: { rest: 1.2, warmth: 1.3 } } },
    { id: "washstand", room: "bath", thing: "A washstand", mins: [8, 18], alone: true, atticus: { doing: "at the washstand", gives: { dignity: 1.8 } } },
    { id: "piano", room: "music", thing: "The player piano", mins: [15, 45], atticus: { doing: "at the piano", gives: { dignity: 1.4 } } },
    { id: "hallstand", room: "hall", thing: "The hall stand", mins: [5, 10], atticus: { doing: "brushing his hat at the hall stand", gives: { dignity: 1.6 } } },
    { id: "windowseat", room: "land", thing: "A window seat", mins: [15, 40], atticus: { doing: "on the window seat", gives: { rest: 1 } } },
    { id: "telescope", room: "roof", thing: "Aunt Celandine", mins: [20, 45], hours: [20, 3], petunia: { doing: "at the telescope", gives: { curiosity: 1.2 } } },
    { id: "wardrobe", room: "private", thing: "The wardrobe", mins: [10, 25], alone: true, petunia: { doing: "putting her wardrobe straight", gives: { tidiness: 1.2 } } },
    // wherever she is, if it isn't somewhere private
    { id: "petunia", mins: [20, 60], atticus: { doing: "keeping Petunia company", gives: {} } }
  ];
  var RANGE = THINGS.filter(function (t) { return t.id === "range"; })[0];
  var TOGETHER = .9;                        // company, a minute, whenever the two are in one room
  var HERS = "private", HIS = "tunnels";    // his own place: nobody calls on him there
  var DAY = 1440, SHUT = 1405, LEAVE = 1385; // minutes after 4 a.m.: she goes up at 3:25, and he has started back by 3:05

  /* ---------- a question takes hold ---------- */
  // Each is about something from an episode that is already out. `at` is the thing in THINGS she sits down to
  var QUESTIONS = [
    { at: "sources", what: "how long a body keeps in a winter vault", page: "Nine weeks in the Receiving Tomb, by the sexton’s book, and the ground never thawed. The telephone in the tomb was not for the dead to call out. It was for the sexton to listen." },
    { at: "scales", what: "what wood alcohol does to an eye", page: "Blind by the second night, five grains to the eye. The bottle at Chicopee had no label. Neither has mine. Keep them apart." },
    { at: "planchest", what: "how near to shore the Nottingham Galley struck", page: "Struck within a hundred yards of the shore, in the dark, the eleventh of December. A hundred yards. Dean could have thrown the cheese to Maine." },
    { at: "desk", what: "how much ether is one breath too much", page: "One breath more than the patient can count. Morton counted for them. Ask Atticus what he counted to. He changes the subject." }
  ];
  // what a visitor finds in the room, in objects, with no figure (step 2, 27 Dec)
  var SIGNS = [
    ["A cup of tea by the book, gone cold, with the skin on it.", "Ink on the blotter, and on the arm of the chair.", "Her potion bottle on the sill, full, the cork in."],
    ["Two cups now, both cold.", "The lamp is burning low and nobody has trimmed it.", "The potion bottle hasn’t moved."],
    ["The lamp has gone out. She hasn’t lit it.", "The potion bottle is where it was. The dust on the cork hasn’t been touched."]
  ];
  // the sideways things, and what each does when it is the one that works today, and when it isn't
  var COAX = {
    lamp: { yes: "She looks up at the light the way you’d look up at a knock. Then she sees the clock.", no: "She moves the page nearer the light and goes on." },
    potion: { yes: "Her hand goes out for the pen and finds the bottle. She drinks it without looking, the way you’d drink water, and only then notices the hour.", no: "She moves it to the far edge of the table, where it can’t reach the ink." },
    cat: { dish: "Empty. He knows it’s empty. He’s gone to tell her about it.", yes: "He has her by the cuff, and she’s up, swearing at him in Latin, and halfway to the kitchen before she knows it.",
      no: "He sits on the page and looks at her. She writes round him.", fed: "He eats it, and he’s grateful, and he goes to sleep on the warm range. She goes on writing.",
      late: "He’s asleep on her shawl. Even he has given up for tonight.", gone: "He’s not asking any more. That’s the sign. Use the tube." }
  };
  var TUBE = { early: "He answers. “Is she eating? Then leave her be. She’ll come out of it by Thursday, and she’ll be unbearable if you fetch me for nothing.”", comes: "He answers, and then he doesn’t, and then you hear the cellar door." };
  var HAT = "Atticus’s hat is on the hall stand.";
  // what she says when she comes back, by how often this visitor has managed it gently before
  var RETURN = ["Well. It appears to be Wednesday. Thank you. Do not make a habit of it.", "You again. I was nearly somewhere with it. Put the kettle on, since you’re here.", "I was far gone, wasn’t I. Don’t answer. Sit down, I’ll tell you what I found."];
  var AFTER = "She’s gone down to the kitchen with the cat. ";
  function tier(n) { return n <= 0 ? 0 : n < 3 ? 1 : 2; }
  // which sideways thing brings her back on this day of this spell: the same for everyone, and different tomorrow
  function coaxOf(begin, day) { var r = dice("coax " + begin + " " + day); return ["lamp", "potion", "cat"][Math.floor(r() * 3)]; }
  // the days of it: two absorbed, two fraying, two far gone, and Atticus on the sixth evening. One in every fortnight, never on its first day
  var STAGES = [0, 0, 1, 1, 2, 2], LONG = STAGES.length, FORTNIGHT = 14, FIRST = "2026-12-28";
  // what a visitor would see. The same signs as her unwell skin (tools/face_build.py), so the pictures can take over from the words
  var LOOKS = SIGNS.map(function (x) { return x.join(" "); });   // in objects, not on her (Marie, 27 Dec): the four looks come with the dressed 3D Petunia
  var CAT = [
    "Vesalius is sitting on the page. She writes round him.",
    "Vesalius wants his supper. He has pushed her pen off the table twice, and now he’s shouting.",
    "Vesalius is sitting beside her. He has stopped asking."
  ];
  // Atticus's notes, approved by Marie with the rest of the words here (27 Dec 2026). Which one you get goes by how bad you saw her. The second teaches the sign to watch for, and what to do about it
  var NOTES = { fraying: "Petty will tell you she’d eaten. She hadn’t. She has now. A.", gone: "When the cat stops asking, don’t wait. Use the speaking tube in the hall. A." };
  function days(a, b) { return Math.round((Date.parse(b) - Date.parse(a)) / 864e5); }
  function plus(day, n) { return new Date(Date.parse(day) + n * 864e5).toISOString().slice(0, 10); }
  // the spell that has hold of her on this day, if any: n is which day of it, from and to are minutes of this day. Its own dice, so an ordinary day is the same as ever
  // o: { force: { begin, start }, over: { begin, day, minute } }, one started or ended by hand on this device
  function spellOf(day, o) {
    o = o || {}; var f = o.force, n = f ? days(f.begin, day) : -1, block = Math.floor(days(FIRST, day) / FORTNIGHT), begin, r, q, start, end;
    if (n >= 0 && n < LONG) begin = f.begin;
    else { f = null; r = dice("question " + block); begin = plus(FIRST, block * FORTNIGHT + 1 + Math.floor(r() * (FORTNIGHT - LONG - 1))); n = days(begin, day); if (n < 0 || n >= LONG) return null; }
    r = dice("question from " + begin); start = Math.round(420 + 600 * r()); end = Math.round(840 + 240 * r()); q = QUESTIONS[Math.abs(block) % QUESTIONS.length]; if (f) start = f.start;
    var to = n === LONG - 1 ? end : DAY, over = o.over;
    if (over && over.begin === begin) { if (day > over.day) return null; if (day === over.day) to = Math.min(to, over.minute); }
    return { begin: begin, n: n, stage: STAGES[n], from: n ? 0 : start, to: to, start: start, q: q, thing: THINGS.filter(function (t) { return t.id === q.at; })[0], coax: coaxOf(begin, day) };
  }

  /* ---------- Boston's clock ---------- */
  function boston(date) {
    var p = {}; new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).formatToParts(date).forEach(function (x) { p[x.type] = x.value; });
    var m = +p.hour * 60 + +p.minute - 240, day = p.year + "-" + p.month + "-" + p.day;
    if (m < 0) { m += DAY; day = new Date(Date.parse(day) - 864e5).toISOString().slice(0, 10); }   // before four it is still last night
    return { day: day, minute: m };
  }
  function clock(minute) { var t = (minute + 240) % DAY, h = Math.floor(t / 60), m = t % 60; return (h % 12 || 12) + ":" + ("0" + m).slice(-2) + (h < 12 ? " a.m." : " p.m."); }
  function openAt(hours, minute) { if (!hours) return true; var h = ((minute + 240) % DAY) / 60; return hours[0] < hours[1] ? h >= hours[0] && h < hours[1] : h >= hours[0] || h < hours[1]; }

  /* ---------- finding the way ---------- */
  var NEXT = {};
  DOORS.forEach(function (d) { (NEXT[d[0]] = NEXT[d[0]] || []).push(d[1]); (NEXT[d[1]] = NEXT[d[1]] || []).push(d[0]); });
  function way(a, b) {   // the rooms after a, ending in b
    var from = {}, q = [a], r; from[a] = a;
    while ((r = q.shift()) && r !== b) NEXT[r].forEach(function (n) { if (!from[n]) { from[n] = r; q.push(n); } });
    for (var out = []; b !== a; b = from[b]) out.unshift(b);
    return out;
  }

  /* ---------- one day, minute by minute ---------- */
  function dice(seed) { var a = 2166136261; for (var i = 0; i < seed.length; i++) a = Math.imul(a ^ seed.charCodeAt(i), 16777619); return function () { a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function live(day, until, o) {
    var S = spellOf(day, o), held = false, bed = SHUT;
    var rnd = dice("pickman " + day), between = function (a, b) { return Math.round(a + (b - a) * rnd()); };
    function person(who, room, lo, hi) { var n = {}; Object.keys(NEEDS[who]).forEach(function (k) { n[k] = between(lo, hi); }); return { who: who, room: room, needs: n, use: null, path: [], left: 0, last: [], since: 0 }; }
    var P = person("petunia", HERS, 55, 85), A = person("atticus", HIS, 55, 100), up = between(180, 300), stays = rnd() < .12, evening = between(720, 990);   // some days he doesn't come; when he does it is mostly from the evening on
    A.home = true;
    if (S && S.n) {   // she has been there all night, and he hasn't heard
      held = true; stays = true; P.room = S.thing.room; P.use = S.thing; P.left = DAY;
      Object.keys(P.needs).forEach(function (k) { P.needs[k] = k === "curiosity" ? 95 : Math.max(4, 50 - 12 * S.n); });
    }
    function shared(room) { return room !== HERS && room !== "bath" && room !== HIS; }
    function heading(x) { return x.path.length ? x.path[x.path.length - 1] : x.room; }
    function send(x, room, use) { x.path = way(x.room, room); x.use = use; x.left = use ? between(use.mins[0], use.mins[1]) : 0; x.since = 0; if (use) x.last = [use.id].concat(x.last).slice(0, 3); }
    function choose(x, minute) {
      var other = x === P ? A : P;
      var needs = Object.keys(x.needs).sort(function (a, b) { return x.needs[a] - x.needs[b]; });   // the lowest first; the next one if nothing answers it now
      for (var i = 0; i < needs.length; i++) {
        var best = null, top = 0;
        THINGS.forEach(function (t) {
          var mine = t[x.who]; if (!mine || !openAt(t.hours, minute)) return;
          var room = t.room, gives = mine.gives[needs[i]] || 0;
          if (t.id === "petunia") { room = heading(P); if (!shared(room)) return; gives = needs[i] === "company" ? TOGETHER : 0; }
          if (!gives || (t.alone && heading(other) === room)) return;
          var s = gives / (1 + .06 * way(x.room, room).length) * (x.last.indexOf(t.id) >= 0 ? .35 : 1) * (.7 + .6 * rnd());
          if (s > top) { top = s; best = { t: t, room: room }; }
        });
        if (best) return send(x, best.room, best.t);
      }
      x.left = 10;   // nothing to be done just now: stay put and think again
    }
    function minuteOf(x, minute) {
      var home = x === A && A.home, shut = x === P && P.room === HERS && !P.use && !P.path.length;   // in her rooms with the door shut she wants nothing
      if (x.path.length) x.room = x.path.shift();   // a room a minute
      Object.keys(x.needs).forEach(function (k) { if (!shut) x.needs[k] += (home ? ATHIS[k] : -NEEDS[x.who][k]) / 60; });
      if (x.use && !x.path.length) {
        var g = x.use[x.who].gives; Object.keys(g).forEach(function (k) { x.needs[k] += g[k]; });
        x.left--; x.since++;
      }
      if (x === A && !home && !A.path.length && A.room === P.room && !P.path.length) A.needs.company += TOGETHER;
      Object.keys(x.needs).forEach(function (k) { x.needs[k] = Math.max(0, Math.min(100, x.needs[k])); });
    }
    for (var minute = 0; minute <= until; minute++) {
      minuteOf(P, minute); minuteOf(A, minute);
      if (P.path.length === 0) {
        if (S && minute >= S.from && minute < S.to) { if (!held) { held = true; send(P, S.thing.room, S.thing); } P.left = DAY; }
        else if (held) {   // Atticus has come. He walks her down to the kitchen, and then she sleeps
          held = false; bed = Math.min(SHUT, minute + 75); send(P, "kitchen", RANGE); P.left = DAY;
          if (minute < LEAVE) { if (A.home) A.here = 0; A.home = false; send(A, "kitchen", THINGS[THINGS.length - 1]); A.left = 75; }
        }
        else if (minute >= bed) { if (P.room !== HERS || P.use) send(P, HERS, null); }
        else if (minute >= up && P.left <= 0) choose(P, minute);
      }
      if (A.path.length) continue;
      if (A.home) { if (!stays && minute >= 480 && minute < 1300 && A.needs.company < (minute < evening ? 20 : 55)) { A.home = false; A.here = 0; A.left = 0; choose(A, minute); if (!A.path.length) A.home = true; } continue; }
      A.here++;
      var content = A.left <= 0 && A.here > 100 && Object.keys(A.needs).every(function (k) { return A.needs[k] > 55; });   // nothing more he wants
      if (minute >= LEAVE || content) { A.home = true; send(A, HIS, null); continue; }
      if (A.use && A.use.id === "petunia" && A.since > 2 && P.room !== A.room && !P.path.length) A.left = 0;   // she has gone somewhere else
      if (A.left <= 0) choose(A, minute);
    }
    return { petunia: P, atticus: A, up: up, spell: held && !P.path.length ? S : null };
  }

  /* ---------- in plain words ---------- */
  function lowest(x) { return Object.keys(x.needs).sort(function (a, b) { return x.needs[a] - x.needs[b]; })[0]; }
  function inside(room) { return (room === "land" || room === "roof" ? "on " : "in ") + ROOMS[room]; }
  function inWords(x, day, minute) {
    var p = x.who === "petunia", name = p ? "Petunia" : "Atticus", to = x.path[x.path.length - 1];
    if (!p && x.home) return x.path.length ? "Atticus is on his way back to his own place, by way of " + ROOMS[x.room] + "." : "Atticus is at his own place, underground.";
    if (x.path.length) return name + " is " + inside(x.room) + ", on " + (p ? "her" : "his") + " way to " + ROOMS[to] + ".";
    if (x.use) return p ? "Petunia is " + inside(x.room) + ", " + x.use.petunia.doing + "." : "Atticus has come over. He’s " + inside(x.room) + ", " + x.use.atticus.doing + ".";
    return p && x.room === HERS && (minute < day.up || minute >= SHUT) ? "Petunia is in her rooms, with the door shut." : name + " is " + inside(x.room) + ".";
  }
  function weekday(day) { return new Date(day + "T12:00:00Z").toLocaleDateString("en-US", { weekday: "long", timeZone: "UTC" }); }
  // o: see spellOf. Without it, the day as it goes for everybody
  function at(date, o) { var b = date && date.day ? date : boston(date || new Date()); return look(b.day, b.minute, o); }
  function look(day, minute, o) {
    var d = live(day, Math.max(0, Math.min(DAY - 1, minute)), o), S = d.spell;
    function one(x) { var n = {}; Object.keys(x.needs).forEach(function (k) { n[k] = Math.round(x.needs[k]); }); return { room: x.room, to: x.path.length ? x.path[x.path.length - 1] : null, use: x.use && !x.path.length ? x.use.id : null, over: x === d.atticus ? !(x.home && x.room === HIS) : undefined, needs: n, lowest: lowest(x), note: inWords(x, d, minute) }; }
    var r = { day: day, minute: minute, clock: clock(minute), petunia: one(d.petunia), atticus: one(d.atticus), spell: null };
    if (S) {
      var g = S.stage; r.spell = { begin: S.begin, stage: g, question: S.q.what, looks: LOOKS[g], signs: SIGNS[g], cat: CAT[g], room: d.petunia.room, coax: S.coax, page: g < 2 ? S.q.page : null };
      r.petunia.note = "Petunia is " + inside(d.petunia.room) + ", and has been since " + (S.n ? weekday(S.begin) + "." : clock(S.start)) + " She wants to know " + S.q.what + ".";
    }
    return r;
  }
  window.PeculiariumKeeping = { at: at, boston: boston, clock: clock, rooms: ROOMS, doors: DOORS, things: THINGS, needs: NEEDS, way: way, spellOf: spellOf, coaxOf: coaxOf, looks: LOOKS, signs: SIGNS, cat: CAT, notes: NOTES, stages: STAGES, questions: QUESTIONS, coax: COAX, tube: TUBE, back: RETURN };

  /* ---------- Marie's view of it ---------- */
  if (typeof document === "undefined") return;
  function mine() { try { return localStorage.getItem("pec-curator") === "1"; } catch (e) { return false; } }
  function playing() { var K = window.PeculiariumKeep; return mine() || !!(K && K.settings.get("house")); }   // opened to visitors 27 Dec (Marie)
  if (!playing()) return;
  var css = document.createElement("style");
  css.textContent = "#keeping-house{border:1px solid var(--brass-dim,#7a5a2a);border-radius:4px;padding:.7rem .9rem .8rem;margin:.6rem 0 1rem}#keeping-house h3{margin:0 0 .3rem}#keeping-house p{margin:.2rem 0}" +
    "#keeping-house .kh-two{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.4rem 1.6rem;margin:.5rem 0}#keeping-house .kh-need{display:grid;grid-template-columns:6rem 1fr;gap:.6rem;align-items:center;font-size:.9rem;margin:.15rem 0}" +
    "#keeping-house meter{width:100%;height:.8rem}#keeping-house .kh-time{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center}#keeping-house .kh-time input{flex:1 1 12rem;min-height:44px}#keeping-house .kh-time button{min-height:44px;padding:0 .9rem}" +
    ".house-map .hm-who{pointer-events:none}.house-map .hm-who rect{fill:#7a1f2c;stroke:#f0e2c0;stroke-width:1}.house-map .hm-who text{font-size:11px;text-anchor:middle;fill:#fff3d6}" +
    ".kh-inhouse{position:absolute;left:12px;top:62px;z-index:30;max-width:min(15.5rem,46vw);padding:.4rem .6rem;border-radius:4px;border:1px solid rgba(201,162,79,.55);background:rgba(30,18,10,.8);color:#f0e2c0;font:italic 13px/1.35 'IM Fell English',Georgia,serif;pointer-events:none}.kh-inhouse p{margin:0}.kh-inhouse p+p{margin-top:.25rem}";
  document.head.appendChild(css);
  var NAME = { petunia: "Petunia", atticus: "Atticus" };

  /* ---------- what this visitor has seen of it: the only thing saved (pec-keeping) ---------- */
  // { seen: { begin, stage }, the worst they have seen her in this spell; left: { which, day }, a note waiting on the hall stand; notes: { fraying, gone }, in his words,
  //   so the notebook can show them on any page; force and over, from the backstage buttons or from bringing her back;
  //   eased: how many times this visitor has brought her back gently; pages: { question: her page }, what she found, for the notebook;
  //   spoilt: the day the cat was fed by hand; hat: the day Atticus came by the tube, so his hat is on the stand }
  var KEY = "pec-keeping";
  function state() { var s = null; try { s = JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) {} return s && typeof s === "object" ? s : {}; }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} }
  // before anything is shown: if they had seen her fraying or worse and it is over, Atticus has been, and has left them a note
  function settle() {
    var s = state(), b = boston(new Date()), was = JSON.stringify(s), now = look(b.day, b.minute, s);
    if (s.seen && !(now.spell && now.spell.begin === s.seen.begin)) {
      if (s.seen.stage) { var which = s.seen.stage === 2 ? "gone" : "fraying"; s.notes = s.notes || {}; s.notes[which] = NOTES[which]; s.left = { which: which, day: b.day }; s.hat = b.day; }
      delete s.seen;
    }
    if (s.left && days(s.left.day, b.day) > 1) delete s.left;
    if (s.spoilt && s.spoilt !== b.day) delete s.spoilt;
    if (s.hat && days(s.hat, b.day) > 1) delete s.hat;
    if (s.force && days(s.force.begin, b.day) >= LONG) delete s.force;
    if (s.over && days(s.over.day, b.day) > FORTNIGHT) delete s.over;
    if (JSON.stringify(s) !== was) save(s);
    return s;
  }
  function saw(now) {   // somebody is in the house, and there she is
    if (!now.spell) return; var s = state(), g = Math.max(now.spell.stage, s.seen && s.seen.begin === now.spell.begin ? s.seen.stage : 0);
    if (!s.seen || s.seen.begin !== now.spell.begin || s.seen.stage !== g) { s.seen = { begin: now.spell.begin, stage: g }; save(s); }
  }
  function lines(now, s) {
    var l = [now.petunia.note]; if (now.spell) l.push(now.spell.looks, now.spell.cat); l.push(now.atticus.note);
    if (s.hat && !now.spell) l.push(HAT);
    if (s.left && !now.spell) l.push("Atticus has left a note on the hall stand: “" + NOTES[s.left.which] + "”"); return l;
  }

  /* ---------- step 2: bringing her back. Called from the taps in rooms.js. Each returns the words to say ---------- */
  function spellNow() { var s = settle(), b = boston(new Date()), now = look(b.day, b.minute, s); return { s: s, b: b, now: now, S: now.spell ? spellOf(b.day, s) : null }; }
  // she comes back: the spell ends on this device, she goes to the kitchen with the cat, her page goes in the notebook, and she is a little blunter next time
  function eased(c) {
    var s = c.s, S = c.S, t = tier(s.eased || 0);
    s.over = { begin: S.begin, day: c.b.day, minute: c.b.minute }; s.eased = (s.eased || 0) + 1; delete s.seen;   // no note from Atticus: he never had to come
    if (S.stage < 2) { s.pages = s.pages || {}; s.pages[S.q.what] = S.q.page; }
    save(s);
    return RETURN[t] + " " + AFTER + (S.stage < 2 ? "A page of her notes is in your notebook." : "She found nothing she could use. Neither did you, and that’s as it should be.");
  }
  function coax(kind) {   // 'lamp' or 'potion', tapped in the room she's in
    var c = spellNow(); if (!c.S || !COAX[kind]) return null;
    if (c.S.coax !== kind) return COAX[kind].no;
    return COAX[kind].yes + " " + eased(c);
  }
  function dish(fill) {   // Vesalius's dish in the kitchen. fill: the visitor put something in it themselves
    var c = spellNow(); if (!c.S) return null;
    var hour = ((c.b.minute + 240) % DAY) / 60;
    if (c.S.stage === 2) return COAX.cat.gone;
    if (hour < 4 || hour >= 24) return COAX.cat.late;   // after midnight, by the house's clock (its day starts at four)
    if (fill) { c.s.spoilt = c.b.day; save(c.s); return COAX.cat.fed; }
    if (c.s.spoilt === c.b.day) return COAX.cat.fed;
    if (c.S.coax !== "cat") return COAX.cat.dish + " " + COAX.cat.no;
    return COAX.cat.dish + " " + COAX.cat.yes + " " + eased(c);
  }
  function tube() {   // the speaking tube in the hall: Atticus answers, and comes if she's fraying or worse
    var c = spellNow(); if (!c.S) return null;
    if (c.S.stage === 0) return TUBE.early;
    c.s.over = { begin: c.S.begin, day: c.b.day, minute: c.b.minute }; c.s.hat = c.b.day; save(c.s);   // he comes: seen stays, so his note follows
    return TUBE.comes + " " + HAT;
  }
  function here(room) { var c = spellNow(); return c.S && c.now.spell.room === room ? c.now.spell : null; }   // the spell, if she is in this room now
  window.PeculiariumKeeping.coax = coax; window.PeculiariumKeeping.dish = dish; window.PeculiariumKeeping.tube = tube; window.PeculiariumKeeping.here = here;
  window.PeculiariumKeeping.state = settle;

  function onPlan(now) {
    var svg = document.querySelector("svg.house-map"); if (!svg) return;
    svg.querySelectorAll(".hm-who").forEach(function (t) { t.remove(); });
    var used = {};
    ["petunia", "atticus"].forEach(function (who) {
      var room = now[who].room, a = svg.querySelector(room === "study" ? 'a[href="./"]' : 'a[href="./?room=' + room + '"]'), box = a && a.querySelector("rect, path"); if (!box) return;
      var b = box.getBBox(), n = used[room] = (used[room] || 0) + 1, t = document.createElementNS("http://www.w3.org/2000/svg", "g");
      var x = b.x + b.width / 2, y = n === 1 ? b.y + b.height - 11 : b.y + 11;
      if (room === "roof") { x = b.x + b.width / 2 + (n === 1 ? 62 : -62); y = b.y + 12; }   // the roof's box is only as big as its name
      t.setAttribute("class", "hm-who"); t.innerHTML = '<rect x="' + (x - 25) + '" y="' + (y - 8) + '" width="50" height="16" rx="3"/><text x="' + x + '" y="' + (y + 4) + '">' + NAME[who] + "</text>";
      svg.appendChild(t);
    });
  }
  function backstage(box) {
    var shown = null;   // a minute of today, when the slider has been moved; otherwise now
    box.hidden = false;
    box.innerHTML = "<h3>Keeping House: who is where</h3><p class=\"small\">Only on your devices. They go by their lowest need and Boston’s clock. No figures yet, so it’s written out.</p>" +
      '<div aria-live="polite" class="kh-say"></div><div class="kh-two"></div><label class="kh-time"><span>Look at another time today: <output></output></span><input type="range" min="0" max="' + (DAY - 1) + '" step="5"></label> <button type="button" class="kh-now">Back to now</button>' +
      '<p class="small" style="margin-top:.8rem">A question takes hold of her once a fortnight, for six days: two absorbed, two fraying, two far gone. On the sixth evening Atticus comes over and sees to her. <span class="kh-next"></span></p>' +
      '<p class="small">To try it out without waiting, on this device only:</p><div class="kh-time"><button type="button" class="kh-take">Let a question take hold now</button><button type="button" class="kh-go">Send for Atticus</button><label>Skip to <select class="kh-far"><option value="0">Absorbed (first day)</option><option value="1">Fraying (third day)</option><option value="2">Far gone (fifth day)</option></select></label></div>';
    var say = box.querySelector(".kh-say"), two = box.querySelector(".kh-two"), slide = box.querySelector("input"), far = box.querySelector(".kh-far"), go = box.querySelector(".kh-go"), next = box.querySelector(".kh-next"), out = box.querySelector("output");
    function draw() {
      var s = settle(), b = boston(new Date()), now = look(b.day, shown === null ? b.minute : shown, s);
      far.value = now.spell ? now.spell.stage : 0; far.disabled = go.disabled = !now.spell;
      var S = spellOf(b.day, s), n = 1, N; while (!S && n < 30 && !(N = spellOf(plus(b.day, n), s))) n++;
      next.textContent = S ? "This one began on " + weekday(S.begin) + ". What would bring her back today: " + { lamp: "the lamp", potion: "her potion", cat: "the cat" }[S.coax] + "." : N ? "The next begins on " + new Date(N.begin + "T12:00:00Z").toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric", timeZone: "UTC" }) + "." : "";
      var words = lines(now, s).map(function (x) { return "<p>" + x + "</p>"; }).join(""); if (say.innerHTML !== words) say.innerHTML = words;
      two.innerHTML = ["petunia", "atticus"].map(function (w) { return "<div><b>" + NAME[w] + "</b>" + Object.keys(now[w].needs).map(function (k) { var v = now[w].needs[k]; return '<div class="kh-need"><span>' + k.charAt(0).toUpperCase() + k.slice(1) + '</span><meter min="0" max="100" value="' + v + '" aria-label="' + NAME[w] + ", " + k + '">' + v + "</meter></div>"; }).join("") + "</div>"; }).join("");
      out.textContent = now.clock; if (shown === null) slide.value = b.minute; onPlan(now);
    }
    slide.addEventListener("input", function () { shown = +slide.value; draw(); });
    box.querySelector(".kh-now").addEventListener("click", function () { shown = null; draw(); });
    function change(fn) { var s = settle(), b = boston(new Date()); fn(s, b); save(s); shown = null; draw(); }
    function jump(s, b, stage) { var n = STAGES.indexOf(stage); s.force = { begin: plus(b.day, -n), start: n ? 600 : Math.max(0, b.minute - 60) }; delete s.over; delete s.left; s.seen = { begin: s.force.begin, stage: stage }; }
    box.querySelector(".kh-take").addEventListener("click", function () { change(function (s, b) { jump(s, b, 0); }); });
    far.addEventListener("change", function () { change(function (s, b) { jump(s, b, +far.value); }); });
    go.addEventListener("click", function () { change(function (s, b) { var S = spellOf(b.day, s); if (S) s.over = { begin: S.begin, day: b.day, minute: b.minute }; }); });
    draw(); setInterval(function () { if (!document.hidden && shown === null) draw(); }, 20000);
  }
  // in the house: a plain note in the corner, for Marie, once Keeping House is ticked at the gaming table
  // her potion bottle on the desk, when the question has her at her desk in the study (step 2). The study is the front page's own
  // picture, so the bottle goes in it the way the weekly finds do, and shows on the front page and inside the walk-in alike
  function studyBottle(now) {
    var st = document.querySelector(".study"), b = st && st.querySelector(".kh-bottle"), want = now.spell && now.spell.room === "study";
    if (!st) return;
    if (!want) { if (b) b.remove(); return; }
    if (b) return;
    b = document.createElement("button"); b.type = "button"; b.className = "kh-bottle"; b.setAttribute("aria-label", "Her potion bottle, full, the cork in");
    b.innerHTML = '<img src="assets/house/vial-prussian.png?v=3d1" alt="">'; b.style.cssText = "position:absolute;left:" + ((296 - 11) / 824 * 100) + "%;bottom:" + ((820 - 650) / 820 * 100) + "%;width:" + (22 / 824 * 100) + "%;background:none;border:0;padding:0;cursor:pointer;z-index:9";
    b.addEventListener("click", function (e) { e.stopPropagation(); var t = coax("potion"); if (t && window.PeculiariumHouse && window.PeculiariumHouse.ui) window.PeculiariumHouse.ui.say(t); else if (t) alert(t); if (t && !at(null, settle()).spell) b.remove(); });
    st.appendChild(b);
  }
  // the study's lamp: a tap on anything called a lamp in the study, while she is at her desk, trims it (rooms.js does the same in its rooms)
  document.addEventListener("click", function (e) {
    var b = e.target && e.target.closest ? e.target.closest("button") : null; if (!b || !/lamp/i.test(b.getAttribute("aria-label") || "")) return;
    if (window.PeculiariumRooms && window.PeculiariumRooms.current()) return;
    var now = at(null, settle()); if (!now.spell || now.spell.room !== "study") return;
    var t = coax("lamp"); if (t) { e.stopImmediatePropagation(); e.stopPropagation(); if (window.PeculiariumHouse && window.PeculiariumHouse.ui) window.PeculiariumHouse.ui.say(t); }
  }, true);
  // the one-house page in real 3D has its own names: its parlor is the front one, not the séance parlor
  function room3d() { var r = window.__pb && window.__pb.current && window.__pb.current(); return r === "parlor" ? "frontparlor" : r === "seance" ? "parlor" : r; }
  function inHouse() {
    var K = window.PeculiariumKeep, stage = document.querySelector(".house") || (window.__pb && window.__pb.current ? document.body : null), n = stage && stage.querySelector(".kh-inhouse");
    if (document.hidden) return;
    studyBottle(at(null, settle()));
    if (!stage) return;
    if (!K.settings.get("house")) { if (n) n.remove(); return; }
    if (!n) { n = document.createElement("div"); n.className = "kh-inhouse"; stage.appendChild(n); }
    var here = room3d() || (window.PeculiariumRooms && window.PeculiariumRooms.current()) || "study", s = settle(), now = at(null, s);
    if (document.body.classList.contains("in-house") || room3d()) saw(now);
    var words = lines(now, s).map(function (x) { return "<p>" + ((x === now.petunia.note && now.petunia.room === here) || (x === now.atticus.note && now.atticus.room === here) ? "<b>Here:</b> " : "") + x + "</p>"; }).join("");
    if (n.innerHTML !== words) n.innerHTML = words;
  }
  function start() {
    var box = document.getElementById("keeping-house"); if (box && mine()) backstage(box);   // the panel stays Marie's
    if (document.querySelector(".study") || document.getElementById("pb-list")) { setInterval(inHouse, 1500); document.addEventListener("pec-games", inHouse); document.addEventListener("pec-house-built", inHouse); }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();

/* Petunia's hours (28 Dec 2026): which rooms she keeps lit, and how high, at any Boston time.
   Marie, 27 Dec: "The rooms don't need to be dark for every visit because during parts of the evening, Petunia's awake. She would
   probably have some lights on in most of the common rooms as well as her own. But as it gets towards the sunrise, lights would start
   to go out and she would start to confine herself to her bedroom or the study until the sun came up, and then she would retire for
   the day just to get up later on, closer to lunch." The study always has some lamp on (it is the front page); the front hall keeps
   a dim light at all hours.
   One small file, read by the house page (the lamps) and by keeping.js (her routine), so both agree. No lamps are drawn here:
   it only answers `PecHours.at(date)`. Times are Boston's; sunrise and sunset are the real ones, worked out here for Boston. */
(function () {
  'use strict';
  var LAT = 42.36, LON = -71.06, RAD = Math.PI / 180;

  /* ---------- Boston's clock ---------- */
  function boston(date) {
    var p = {}; new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(date).forEach(function (x) { p[x.type] = x.value; });
    return { day: p.year + '-' + p.month + '-' + p.day, minute: +p.hour * 60 + +p.minute };
  }
  // sunrise and sunset for a Boston day, in minutes after that day's midnight, Boston time (NOAA's method; within a minute or two)
  function sunTimes(day) {
    var noon = new Date(day + 'T12:00:00Z'), jd = noon.getTime() / 864e5 + 2440587.5, n = jd - 2451545 + 0.0008 - LON / 360;
    var M = (357.5291 + 0.98560028 * n) % 360, C = 1.9148 * Math.sin(M * RAD) + 0.02 * Math.sin(2 * M * RAD) + 0.0003 * Math.sin(3 * M * RAD);
    var L = (M + C + 180 + 102.9372) % 360, transit = 2451545 + n + 0.0053 * Math.sin(M * RAD) - 0.0069 * Math.sin(2 * L * RAD);
    var dec = Math.asin(Math.sin(L * RAD) * Math.sin(23.4397 * RAD));
    var cosw = (Math.sin(-0.833 * RAD) - Math.sin(LAT * RAD) * Math.sin(dec)) / (Math.cos(LAT * RAD) * Math.cos(dec)), w = Math.acos(Math.max(-1, Math.min(1, cosw))) / (2 * Math.PI);
    function local(j) { var d = new Date((j - 2440587.5) * 864e5); return boston(d).minute; }
    return { rise: local(transit - w), set: local(transit + w) };
  }

  /* ---------- the rooms: which she keeps lit, and the order the lamps go out toward sunrise ---------- */
  // common rooms and her own, in the order she puts them out as the night ends (the far ones first, the study last; the hall never)
  var OUT_ORDER = ['music', 'map', 'kitchen', 'library', 'parlor', 'land', 'private'];
  var ALWAYS = { study: 0.3, hall: 0.18, wing: 0.18, seance: 0.25, astro: 0.15 };                           // never below this: the study is the front page, the hall keeps a dim light
  var HERS = ['private', 'study'];                                   // where she sits toward sunrise
  var NEVER = ['attic', 'lab', 'pantry', 'tunnels', 'guest', 'cellar', 'roof', 'glass', 'bath', 'society', 'occult', 'penelope', 'beyond', 'celkitchen', 'refuge', 'refuge1871', 'street1871'];   // dark until a visitor lights them
  var WINDOWED = { parlor: 1, library: 0.55, land: 1, kitchen: 1, study: 1, private: 1, music: 0, map: 0, hall: 0.3 };   // how much daylight reaches a room (a hall only through the side lights)

  var sm = function (a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

  /* What she is doing and which lamps are lit at a moment. `rooms` gives every room's lamp level, 0 to 1, as she left it:
     the page adds the daylight itself. `phase` is one of: evening, night, dimming (the two hours before sunrise, a room at a time),
     asleep (sunrise to about half past twelve), afternoon. `key` changes whenever she would next touch a room's lamps, so a
     visitor's own choice can be kept until then. */
  function at(date) {
    var b = boston(date || new Date()), s = sunTimes(b.day), m = b.minute, rooms = {}, phase, key, i, r;
    var up = 12 * 60 + 30, dusk = s.set - 60, dimFrom = s.rise - 120;
    if (m >= s.rise && m < up) phase = 'asleep';
    else if (m >= up && m < dusk) phase = 'afternoon';
    else if (m >= dusk && m < 23 * 60) phase = 'evening';
    else if (m >= dimFrom && m < s.rise) phase = 'dimming';
    else phase = 'night';
    var lit = phase === 'evening' || phase === 'night';
    for (i = 0; i < OUT_ORDER.length; i++) {
      r = OUT_ORDER[i];
      if (lit) rooms[r] = 1;
      else if (phase === 'dimming') {                                  // one room goes out every so often, far rooms first; her own stays while she is in it
        var step = 120 / OUT_ORDER.length, outAt = dimFrom + step * (i + 1);
        rooms[r] = HERS.indexOf(r) >= 0 ? (m < s.rise - 20 ? 0.6 : 0) : (m < outAt ? 1 : 0);
      } else if (phase === 'afternoon') {                              // she is up; daylight does most of it, lamps where it's dim and toward dusk
        rooms[r] = Math.max(1 - (WINDOWED[r] == null ? 0.5 : WINDOWED[r]), sm(dusk - 60, dusk, m)) * 0.8;
      } else rooms[r] = 0;
    }
    rooms.study = Math.max(ALWAYS.study, lit ? 1 : phase === 'dimming' ? 0.7 : phase === 'afternoon' ? 0.5 : ALWAYS.study);
    rooms.hall = Math.max(ALWAYS.hall, lit ? 0.9 : phase === 'dimming' ? 0.5 : phase === 'afternoon' ? 0.4 : ALWAYS.hall);
    rooms.stairs = rooms.hall;                                       // the main stairs: lit as the hall is, all night, because people fall down dark ones (2 Jan 2027)
    rooms.wing = rooms.hall;                                         // the lodgers' corridor, kept as the hall is: they come and go at all hours (29 Dec)
    rooms.dining = Math.max(0.35, rooms.library);                                    // the dining room: lit when the library is, and never below a low gas: its only window looks into the glasshouse (1 Jan)
    rooms.seance = ALWAYS.seance;                                    // the séance parlor: the gas turned low at all hours, and no higher ("Atticus prefers it dim"); its candles and embers are in house.json (30 Dec)
    rooms.astro = ALWAYS.astro;                                      // the astrology room: a glimmer of gas, so the candle isn't all there is to see by (30 Dec)
    for (i = 0; i < NEVER.length; i++) rooms[NEVER[i]] = 0;
    // the key: the phase, and within the dimming the number of rooms already out
    var outCount = 0; if (phase === 'dimming') for (i = 0; i < OUT_ORDER.length; i++) if (!rooms[OUT_ORDER[i]]) outCount++;
    key = b.day + ' ' + phase + (phase === 'dimming' ? ' ' + outCount : '');
    var where = phase === 'asleep' ? 'private' : phase === 'dimming' ? (m < s.rise - 20 ? 'study' : 'private') : null;
    return { phase: phase, rooms: rooms, key: key, sunrise: s.rise, sunset: s.set, minute: m, day: b.day, where: where, awake: phase !== 'asleep' };
  }
  function level(room, date) { var a = at(date); return a.rooms[room] == null ? 0 : a.rooms[room]; }

  window.PecHours = { at: at, level: level, boston: boston, sunTimes: sunTimes, always: ALWAYS, order: OUT_ORDER, never: NEVER };
})();

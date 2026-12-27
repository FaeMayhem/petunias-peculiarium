/* The live sky over Pickman House (17 Dec 2026, Marie: "It should reflect the real weather and, if possible, the real positions of
   stars, moon phase, and planets ... apply it universally to outside locations").
   One engine for every outside view: the roof, the yard, the street and both ends of it, every window, the guest-room window and the
   study window. It works out, for Boston (the North End) at this moment:
   - the sun's height, which sets the colour of the sky (no fixed hours: dusk comes at 4 in December and after 8 in June);
   - the moon's place, phase and the way its lit side faces the sun; it shows by day too, pale, as the real one does;
   - Mercury, Venus, Mars, Jupiter and Saturn, at their real places and brightness;
   - 726 bright stars (sky-stars.js), turning with the sky, as many as a city sky shows, fewer in twilight and moonlight;
   - the weather from Open-Meteo (the same free feed as the study window and the jar ghost): cloud cover drifting with the real
     wind, rain, snow, fog, lightning in a thunderstorm; under cloud at night the city glow lights the cloud orange.
   Everything is placed by compass direction, so the faces of a room meet without a seam and the moon over the roof sits where the
   real one is. Rooms face real directions: the house fronts north onto the street; Copp's Hill is west, the wharf east.
   Test with ?skyt=2026-12-18T22:00 (Boston time) and ?wx=code,cloud%,snowcm,wind,winddir  e.g. ?wx=73,100,5,12,300  */
(function () {
  'use strict';
  var LAT = 42.3650, LON = -71.0545, RAD = Math.PI / 180, DEG = 180 / Math.PI;
  var WX_URL = 'https://api.open-meteo.com/v1/forecast?latitude=42.3601&longitude=-71.0589&current=temperature_2m,weather_code,wind_speed_10m,wind_direction_10m,cloud_cover,snow_depth,precipitation,is_day&temperature_unit=fahrenheit&wind_speed_unit=mph&timezone=America%2FNew_York';
  var qs = location.search;
  function q(n) { var m = new RegExp('[?&]' + n + '=([^&]*)').exec(qs); return m ? decodeURIComponent(m[1]) : null; }
  var T_OFF = 0;
  (function () {   // ?skyt=YYYY-MM-DDTHH:MM in Boston time (EST or EDT worked out for that date)
    var s = q('skyt'); if (!s) return;
    var guess = Date.parse(s + ':00Z'); if (isNaN(guess)) return;
    var hb = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date(guess + 5 * 36e5));
    var off = ((new Date(guess + 5 * 36e5).getUTCHours() - hb) + 24) % 24;   // 5 (EST) or 4 (EDT)
    T_OFF = guess + off * 36e5 - Date.now();
  })();
  function now() { return Date.now() + T_OFF; }
  function rev(x) { return x - Math.floor(x / 360) * 360; }
  function sind(x) { return Math.sin(x * RAD); } function cosd(x) { return Math.cos(x * RAD); }

  /* ---------------- the weather (shared with scene.js, wonders.js and society.js through sessionStorage 'pec-weather') ---------------- */
  var wxCur = null, wxWait = [];
  function wxOverride() {
    var s = q('wx'); if (!s) return null; var v = s.split(',').map(Number);
    return { weather_code: v[0] || 0, cloud_cover: v[1] != null && !isNaN(v[1]) ? v[1] : 0, snow_depth: (v[2] || 0) / 100, wind_speed_10m: v[3] || 5,
             wind_direction_10m: v[4] != null && !isNaN(v[4]) ? v[4] : 270, temperature_2m: (v[2] || 0) > 0 || (v[0] >= 71 && v[0] <= 86) ? 28 : 45 };
  }
  function wx(cb) {
    if (wxCur) { cb && cb(wxCur); return; }
    if (cb) wxWait.push(cb); if (wxWait.length > 1 && cb) return;
    function done(c) { wxCur = c; var w = wxWait; wxWait = []; w.forEach(function (f) { try { f(c); } catch (e) {} }); }
    var o = wxOverride(); if (o) return done(o);
    var cached = null; try { cached = JSON.parse(sessionStorage.getItem('pec-weather') || 'null'); } catch (e) {}
    if (cached && cached.cur && cached.cur.cloud_cover != null && Date.now() - cached.at < 30 * 60 * 1000) return done(cached.cur);
    fetch(WX_URL).then(function (r) { return r.json(); }).then(function (j) {
      try { sessionStorage.setItem('pec-weather', JSON.stringify({ at: Date.now(), cur: j.current })); } catch (e) {}
      done(j.current);
    }).catch(function () { done(cached && cached.cur ? cached.cur : { weather_code: 1, cloud_cover: 20, wind_speed_10m: 5, wind_direction_10m: 270, snow_depth: 0, temperature_2m: 40 }); });
  }
  function kindOf(c) {   // WMO weather code to what the sky does
    c = c.weather_code;
    return c >= 95 ? 'storm' : (c >= 71 && c <= 77) || c === 85 || c === 86 ? 'snow' : (c >= 51 && c <= 67) || (c >= 80 && c <= 82) ? 'rain' : (c === 45 || c === 48) ? 'fog' : '';
  }

  /* ---------------- the astronomy: Paul Schlyter's method (good to a minute of arc or so), topocentric moon ---------------- */
  function kepler(M, e) { var E = M + e * DEG * sind(M) * (1 + e * cosd(M)); for (var k = 0; k < 6; k++) E = E - (E - e * DEG * sind(E) - M) / (1 - e * cosd(E)); return E; }
  function orbit(o) {   // heliocentric (or geocentric for the moon) ecliptic x,y,z and r, lon, lat
    var E = kepler(o.M, o.e), xv = o.a * (cosd(E) - o.e), yv = o.a * Math.sqrt(1 - o.e * o.e) * sind(E);
    var v = Math.atan2(yv, xv) * DEG, r = Math.sqrt(xv * xv + yv * yv), vw = v + o.w;
    var x = r * (cosd(o.N) * cosd(vw) - sind(o.N) * sind(vw) * cosd(o.i)), y = r * (sind(o.N) * cosd(vw) + cosd(o.N) * sind(vw) * cosd(o.i)), z = r * sind(vw) * sind(o.i);
    return { x: x, y: y, z: z, r: r, lon: rev(Math.atan2(y, x) * DEG), lat: Math.atan2(z, Math.sqrt(x * x + y * y)) * DEG };
  }
  function els(d) {
    return {
      sun: { N: 0, i: 0, w: 282.9404 + 4.70935e-5 * d, a: 1, e: 0.016709 - 1.151e-9 * d, M: rev(356.0470 + 0.9856002585 * d) },
      moon: { N: rev(125.1228 - 0.0529538083 * d), i: 5.1454, w: rev(318.0634 + 0.1643573223 * d), a: 60.2666, e: 0.0549, M: rev(115.3654 + 13.0649929509 * d) },
      Mercury: { N: 48.3313 + 3.24587e-5 * d, i: 7.0047 + 5e-8 * d, w: 29.1241 + 1.01444e-5 * d, a: 0.387098, e: 0.205635 + 5.59e-10 * d, M: rev(168.6562 + 4.0923344368 * d), m: [-0.36, 0.027, 2.2e-13, 6] },
      Venus: { N: 76.6799 + 2.4659e-5 * d, i: 3.3946 + 2.75e-8 * d, w: 54.891 + 1.38374e-5 * d, a: 0.72333, e: 0.006773 - 1.302e-9 * d, M: rev(48.0052 + 1.6021302244 * d), m: [-4.34, 0.013, 4.2e-7, 3] },
      Mars: { N: 49.5574 + 2.11081e-5 * d, i: 1.8497 - 1.78e-8 * d, w: 286.5016 + 2.92961e-5 * d, a: 1.523688, e: 0.093405 + 2.516e-9 * d, M: rev(18.6021 + 0.5240207766 * d), m: [-1.51, 0.016, 0, 1] },
      Jupiter: { N: 100.4542 + 2.76854e-5 * d, i: 1.303 - 1.557e-7 * d, w: 273.8777 + 1.64505e-5 * d, a: 5.20256, e: 0.048498 + 4.469e-9 * d, M: rev(19.895 + 0.0830853001 * d), m: [-9.25, 0.014, 0, 1] },
      Saturn: { N: 113.6634 + 2.3898e-5 * d, i: 2.4886 - 1.081e-7 * d, w: 339.3939 + 2.97661e-5 * d, a: 9.55475, e: 0.055546 - 9.499e-9 * d, M: rev(316.967 + 0.0334442282 * d), m: [-9.0, 0.044, 0, 1] }
    };
  }
  var PLANETS = ['Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn'];
  var PCOL = { Mercury: '#f1e6d2', Venus: '#fffbe8', Mars: '#ffb38a', Jupiter: '#fff3dc', Saturn: '#f7e3b0' };
  function altaz(ra, dec, lst) {   // degrees in, {alt, az} out; az from north through east
    var ha = (lst - ra) * RAD, de = dec * RAD, la = LAT * RAD;
    var x = Math.cos(ha) * Math.cos(de), y = Math.sin(ha) * Math.cos(de), z = Math.sin(de);
    var xh = x * Math.sin(la) - z * Math.cos(la), zh = x * Math.cos(la) + z * Math.sin(la);
    return { alt: Math.asin(Math.max(-1, Math.min(1, zh))) * DEG, az: rev(Math.atan2(y, xh) * DEG + 180) };
  }
  function eq(x, y, z, ecl) { var ye = y * cosd(ecl) - z * sind(ecl), ze = y * sind(ecl) + z * cosd(ecl); return { ra: rev(Math.atan2(ye, x) * DEG), dec: Math.atan2(ze, Math.sqrt(x * x + ye * ye)) * DEG }; }
  function refract(alt) { return alt > -1.5 ? alt + 1.02 / Math.tan((alt + 10.3 / (alt + 5.11)) * RAD) / 60 : alt; }
  var starEq = null, starEqD = -1e9;
  function compute(t) {
    var jd = t / 864e5 + 2440587.5, d = jd - 2451543.5, ecl = 23.4393 - 3.563e-7 * d;
    var lst = rev(280.46061837 + 360.98564736629 * (jd - 2451545) + LON);
    var E = els(d), so = orbit(E.sun), Ls = rev(E.sun.w + E.sun.M);
    var sx = so.r * cosd(so.lon), sy = so.r * sind(so.lon);
    var se = eq(sx, sy, 0, ecl), sun = altaz(se.ra, se.dec, lst); sun.alt = refract(sun.alt); sun.ra = se.ra; sun.dec = se.dec;
    // the moon, with its largest perturbations
    var mo = orbit(E.moon), Mm = E.moon.M, Ms = E.sun.M, Lm = rev(E.moon.N + E.moon.w + Mm), D = Lm - Ls, F = Lm - E.moon.N;
    var lon = mo.lon - 1.274 * sind(Mm - 2 * D) + 0.658 * sind(2 * D) - 0.186 * sind(Ms) - 0.059 * sind(2 * Mm - 2 * D) - 0.057 * sind(Mm - 2 * D + Ms)
      + 0.053 * sind(Mm + 2 * D) + 0.046 * sind(2 * D - Ms) + 0.041 * sind(Mm - Ms) - 0.035 * sind(D) - 0.031 * sind(Mm + Ms) - 0.015 * sind(2 * F - 2 * D) + 0.011 * sind(Mm - 4 * D);
    var lat = mo.lat - 0.173 * sind(F - 2 * D) - 0.055 * sind(Mm - F - 2 * D) - 0.046 * sind(Mm + F - 2 * D) + 0.033 * sind(F + 2 * D) + 0.017 * sind(2 * Mm + F);
    var mr = mo.r - 0.58 * cosd(Mm - 2 * D) - 0.46 * cosd(2 * D);
    var me = eq(cosd(lon) * cosd(lat), sind(lon) * cosd(lat), sind(lat), ecl), moon = altaz(me.ra, me.dec, lst);
    moon.alt = refract(moon.alt - Math.asin(1 / mr) * DEG * cosd(moon.alt));   // seen from the surface, not the centre: about a degree lower
    var elong = rev(lon - so.lon); moon.age = elong / 360; moon.lit = (1 - cosd(elong)) / 2; moon.ra = me.ra; moon.dec = me.dec;
    // the planets
    var pl = [];
    var Mj = E.Jupiter.M, Mst = E.Saturn.M;
    PLANETS.forEach(function (n) {
      var h = orbit(E[n]), hl = h.lon, hb = h.lat;
      if (n === 'Jupiter') hl += -0.332 * sind(2 * Mj - 5 * Mst - 67.6) - 0.056 * sind(2 * Mj - 2 * Mst + 21) + 0.042 * sind(3 * Mj - 5 * Mst + 21) - 0.036 * sind(Mj - 2 * Mst) + 0.022 * cosd(Mj - Mst) + 0.023 * sind(2 * Mj - 3 * Mst + 52) - 0.016 * sind(Mj - 5 * Mst - 69);
      if (n === 'Saturn') { hl += 0.812 * sind(2 * Mj - 5 * Mst - 67.6) - 0.229 * cosd(2 * Mj - 4 * Mst - 2) + 0.119 * sind(Mj - 2 * Mst - 3) + 0.046 * sind(2 * Mj - 6 * Mst - 69) + 0.014 * sind(Mj - 3 * Mst + 32);
                            hb += -0.02 * cosd(2 * Mj - 4 * Mst - 2) + 0.018 * sind(2 * Mj - 6 * Mst - 49); }
      var x = h.r * cosd(hl) * cosd(hb) + sx, y = h.r * sind(hl) * cosd(hb) + sy, z = h.r * sind(hb);
      var R = Math.sqrt(x * x + y * y + z * z), cfv = (h.r * h.r + R * R - so.r * so.r) / (2 * h.r * R), FV = Math.acos(Math.max(-1, Math.min(1, cfv))) * DEG;
      var c = E[n].m, mag = c[0] + 5 * Math.log10(h.r * R) + c[1] * FV + c[2] * Math.pow(FV, c[3]);
      var p = eq(x, y, z, ecl), a = altaz(p.ra, p.dec, lst); a.alt = refract(a.alt); a.name = n; a.mag = mag; pl.push(a);
    });
    // the stars: J2000, precessed to the date once a day
    if (Math.abs(d - starEqD) > 1 && window.PEC_STARS) {
      var S = window.PEC_STARS, pre = 3.82394e-5 * (d + 1.5), e0 = 23.4393, n = S.length / 4; starEq = new Float32Array(n * 4); starEqD = d;
      for (var k = 0; k < n; k++) {
        var ra = S[k * 4] / 100, de = S[k * 4 + 1] / 100;
        var X = cosd(ra) * cosd(de), Y = sind(ra) * cosd(de), Z = sind(de);
        var yl = Y * cosd(e0) + Z * sind(e0), zl = -Y * sind(e0) + Z * cosd(e0);            // to ecliptic J2000
        var lo = Math.atan2(yl, X) * DEG + pre, la = Math.asin(zl) * DEG;                      // precess along the ecliptic
        var q2 = eq(cosd(lo) * cosd(la), sind(lo) * cosd(la), sind(la), ecl);
        starEq[k * 4] = q2.ra; starEq[k * 4 + 1] = q2.dec; starEq[k * 4 + 2] = S[k * 4 + 2] / 100; starEq[k * 4 + 3] = S[k * 4 + 3] / 100;
      }
    }
    return { t: t, lst: lst, sun: sun, moon: moon, planets: pl, morning: sun.az < 180 };
  }
  var cache = null;
  function sky() { var t = now(); if (!cache || Math.abs(t - cache.t) > 20000) cache = compute(t); return cache; }

  /* ---------------- directions and projection ---------------- */
  function vec(alt, az) { return [sind(az) * cosd(alt), cosd(az) * cosd(alt), sind(alt)]; }   // x east, y north, z up
  function toRoom(v, head) { var c = cosd(head), s = sind(head); return [v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2]]; }   // room +y = heading
  function fromRoom(v, head) { var c = cosd(head), s = sind(head); return [v[0] * c + v[1] * s, -v[0] * s + v[1] * c, v[2]]; }
  var FACE = { front: [[0, 1, 0], [0, 0, 1]], right: [[1, 0, 0], [0, 0, 1]], back: [[0, -1, 0], [0, 0, 1]], left: [[-1, 0, 0], [0, 0, 1]], ceiling: [[0, 0, 1], [0, -1, 0]] };
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function View(o) {
    this.W = o.W || 824; this.H = o.H || (o.face === 'ceiling' ? 824 : 820); this.rect = o.rect || [0, 0, this.W, this.H];
    if (o.flat) {   // an illustrated window: a centre direction and a field of view
      var f = vec(o.flat.alt, o.flat.az), r = vec(0, o.flat.az + 90), u = cross(r, f);
      this.f = f; this.r = r; this.u = u; this.head = 0; this.sx = 1 / Math.tan(o.flat.hfov / 2 * RAD);
      this.sy = this.sx * (this.rect[2] - this.rect[0]) / (this.rect[3] - this.rect[1]); this.flat = true;
    } else {
      var F = FACE[o.face] || FACE.front; this.head = o.heading || 0;
      this.f = fromRoom(F[0], this.head); this.u = fromRoom(F[1], this.head); this.r = cross(this.f, this.u);
    }
  }
  View.prototype.proj = function (v) {   // world direction to pixel inside the rect, or null
    var df = dot(v, this.f); if (df <= 0.02) return null;
    var u = dot(v, this.r) / df, w = dot(v, this.u) / df, x, y;
    if (this.flat) { x = (u * this.sx + 1) / 2; y = (1 - w * this.sy) / 2; return [x * (this.rect[2] - this.rect[0]), y * (this.rect[3] - this.rect[1])]; }
    x = (u + 1) / 2 * this.W - this.rect[0]; y = (1 - w) / 2 * this.H - this.rect[1]; return [x, y];
  };
  View.prototype.dir = function (px, py) {   // pixel inside the rect to world direction
    var u, w;
    if (this.flat) { u = (px / (this.rect[2] - this.rect[0]) * 2 - 1) / this.sx; w = (1 - py / (this.rect[3] - this.rect[1]) * 2) / this.sy; }
    else { u = (px + this.rect[0]) / this.W * 2 - 1; w = 1 - (py + this.rect[1]) / this.H * 2; }
    var v = [this.f[0] + u * this.r[0] + w * this.u[0], this.f[1] + u * this.r[1] + w * this.u[1], this.f[2] + u * this.r[2] + w * this.u[2]];
    var n = Math.sqrt(dot(v, v)); return [v[0] / n, v[1] / n, v[2] / n];
  };

  /* ---------------- the colour of the sky, from the sun's real height ---------------- */
  var AT = [0, 8, 25, 60, 90];
  var PAL = { night: ['#24315c', '#1a2548', '#121b38', '#0b1228', '#090e20'], dawn: ['#f2c890', '#e2a27e', '#a98aa0', '#5b5a8a', '#474878'],
              day: ['#dbe7ee', '#bfd5e6', '#9fc2e1', '#7caad7', '#6d9ed1'], dusk: ['#e8905c', '#c96c6a', '#a0587a', '#4a3a6a', '#2b2a5a'] };
  var P = {}; Object.keys(PAL).forEach(function (k) { P[k] = PAL[k].map(function (h) { return [parseInt(h.substr(1, 2), 16), parseInt(h.substr(3, 2), 16), parseInt(h.substr(5, 2), 16)]; }); });
  function mix(a, b, t) { return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]; }
  function sm(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
  function palAt(p, el) { var k = 0; while (k < AT.length - 2 && el > AT[k + 1]) k++; return mix(p[k], p[k + 1], Math.min(1, Math.max(0, (el - AT[k]) / (AT[k + 1] - AT[k])))); }
  function phaseName(S) { var a = S.sun.alt; return a < -14 ? 'night' : a < -3 ? (S.morning ? 'dawn' : 'dusk') : a < 8 ? (S.morning ? 'dawn' : 'dusk') : 'day'; }
  function skyColour(S, W, v) {   // v: world direction
    var el = Math.asin(Math.max(0, v[2])) * DEG, sa = S.sun.alt, tw = S.morning ? P.dawn : P.dusk;
    var c, night = palAt(P.night, el), day = palAt(P.day, el), twc = palAt(tw, el);
    if (sa <= -16) c = night;
    else if (sa < -4) c = mix(night, twc, sm(-16, -4, sa) * 0.85);
    else if (sa < 10) c = mix(twc, day, sm(2, 10, sa));
    else c = day;
    // the sun's side of the sky is brighter and warmer at either end of the day; the far side goes darker sooner
    var sv = vec(Math.max(sa, -18), S.sun.az), cs = dot([v[0], v[1], 0], [sv[0], sv[1], 0]) / Math.max(1e-6, Math.hypot(v[0], v[1]));
    if (sa > -16 && sa < 12) { var g = (1 - sm(-16, -2, -Math.abs(sa + 2))) ; var k2 = (cs * 0.5 + 0.5); c = mix(c, mix(night, c, 0.55), (1 - k2) * 0.35 * (1 - sm(0, 10, sa)));
      c = mix(c, [255, 190, 130], k2 * k2 * 0.25 * (1 - sm(0, 30, el)) * (1 - sm(4, 12, sa)) * sm(-12, -3, sa)); }
    // a bright moon lifts the night sky a little
    if (sa < -10 && S.moon.alt > 0) c = mix(c, [60, 75, 110], 0.18 * S.moon.lit * sm(0, 25, S.moon.alt));
    // the city: a low glow of street light round the horizon at night
    var glow = (1 - sm(-14, -2, sa) * 0.8) * (1 - sm(0, 18, el));
    c = mix(c, [74, 60, 70], glow * 0.45);
    // cloud: the clear colour goes to grey of the same weight; at night overcast cloud reflects the city in dull orange
    var cc = W.cloud_cover / 100, kind = W.kind;
    if (cc > 0 || kind) {
      var lum = (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11), grey = sa > 2 ? [lum * 0.82 + 10, lum * 0.85 + 10, lum * 0.88 + 12] : mix([lum * 0.9, lum * 0.9, lum * 0.95], [86, 62, 52], (1 - sm(-10, 0, sa)) * 0.75);
      var amt = cc > 0.85 ? 0.9 : 0;   // overcast: the whole dome; lighter cover is drawn as clouds instead
      if (kind === 'rain' || kind === 'storm' || kind === 'snow') amt = Math.max(amt, 0.92);
      c = mix(c, grey, amt);
      if (kind === 'storm' && sa > 0) c = mix(c, [70, 78, 84], 0.4);
    }
    if (kind === 'fog') c = mix(c, sa > 0 ? [196, 200, 200] : [70, 62, 64], 0.82 * (1 - sm(-4, 2, sa)) + (sa > 0 ? 0.82 : 0) * sm(-4, 2, sa));
    return c;
  }

  /* ---------------- clouds: 3D value noise on a cloud deck, drifting with the real wind ---------------- */
  function hash(x, y) { var h = x * 374761393 + y * 668265263; h = (h ^ (h >>> 13)) * 1274126177; return ((h ^ (h >>> 16)) >>> 0) / 4294967295; }
  function vnoise(x, y) { var xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi, u = xf * xf * (3 - 2 * xf), w = yf * yf * (3 - 2 * yf);
    var a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1); return a + (b - a) * u + (c - a) * w + (a - b - c + d) * u * w; }
  function fbm(x, y) { var s = 0, a = 0.5; for (var o = 0; o < 4; o++) { s += a * vnoise(x, y); x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= 0.5; } return s / 0.9375; }

  /* ---------------- painting a sky element ---------------- */
  var live = [], css = false;
  function style() {
    if (css) return; css = true;
    var st = document.createElement('style');
    st.textContent = '.pec-sky{position:absolute;overflow:hidden}.pec-sky>canvas,.pec-sky>.pk-bg{position:absolute;left:0;top:0;width:100%;height:100%}' +
      '.pec-sky>.pk-bg{background-size:100% 100%}.pec-sky>.pk-cloud{transition:opacity 1.2s}' +
      '.pec-sky .pk-moon{position:absolute;pointer-events:none}.pec-sky .pk-moon canvas{position:static;display:block;width:100%;height:100%}' +
      '.pec-sky .pk-wx{position:absolute;inset:0;pointer-events:none}.pec-sky .pk-wx i{position:absolute;top:-12%;display:block}' +
      '.pec-sky .pk-wx .r{width:1px;height:9%;background:linear-gradient(rgba(200,215,230,0),rgba(200,215,230,.55));animation:pkrain .8s linear infinite}' +
      '.pec-sky .pk-wx .s{width:.9%;min-width:2px;aspect-ratio:1;border-radius:50%;background:rgba(255,255,255,.85);animation:pksnow 6s linear infinite}' +
      '@keyframes pkrain{to{transform:translate(var(--dx,-6%),1300%)}}@keyframes pksnow{25%{margin-left:1.5%}75%{margin-left:-1.5%}to{transform:translate(var(--dx,-4%),11000%)}}' +
      '.pec-sky .pk-flash{position:absolute;inset:0;background:#dfe6ff;opacity:0;pointer-events:none}.pec-sky .pk-flash.on{animation:pkfl .7s}' +
      '@keyframes pkfl{0%{opacity:0}8%{opacity:.75}16%{opacity:.1}26%{opacity:.6}100%{opacity:0}}' +
      '@media (prefers-reduced-motion: reduce){.pec-sky .pk-wx i{animation-duration:0s!important;display:none}}';
    document.head.appendChild(st);
  }
  function calm() { try { return matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('calm'); } catch (e) { return false; } }

  /* paint(el, view): el is an absolutely placed sky element; view is
       { face, rect:[x0,y0,x1,y1], W, H, heading (degrees, the compass direction of the room's front), moon (size as % of the rect's width) }
     or  { flat: {az, alt, hfov}, moon, star }  for an illustrated window. */
  function paint(el, o) {
    style(); el.classList.add('pec-sky');
    var V = new View(o), rw = V.rect[2] - V.rect[0], rh = V.rect[3] - V.rect[1];
    var bg = document.createElement('div'); bg.className = 'pk-bg'; el.appendChild(bg);
    var stars = document.createElement('canvas'); el.appendChild(stars);
    var moon = document.createElement('span'); moon.className = 'pk-moon'; moon.innerHTML = '<canvas aria-hidden="true"></canvas>'; el.appendChild(moon);
    var cl = document.createElement('canvas'); cl.className = 'pk-cloud'; el.appendChild(cl);
    var wxl = document.createElement('div'); wxl.className = 'pk-wx'; el.appendChild(wxl);
    var fl = document.createElement('div'); fl.className = 'pk-flash'; el.appendChild(fl);
    var it = { el: el, V: V, rw: rw, rh: rh, bg: bg, stars: stars, moon: moon, cl: cl, wxl: wxl, fl: fl, o: o, key: '' };
    live.push(it);
    wx(function (c) { it.W = norm(c); draw(it, true); precip(it); });
    if (!it.W) { it.W = norm({ weather_code: 1, cloud_cover: 0, wind_speed_10m: 5, wind_direction_10m: 270 }); draw(it, true); }
    loop();
    return it;
  }
  function norm(c) { return { cloud_cover: c.cloud_cover != null ? c.cloud_cover : (c.weather_code === 3 ? 95 : c.weather_code === 2 ? 50 : c.weather_code === 1 ? 20 : 0),
    wind: c.wind_speed_10m || 0, dir: c.wind_direction_10m != null ? c.wind_direction_10m : 270, kind: kindOf(c), snow: (c.snow_depth || 0) > 0.005, code: c.weather_code }; }

  function draw(it, full) {
    var S = sky(), W = it.W, V = it.V, rw = it.rw, rh = it.rh;
    // the background, at low resolution (it is all smooth gradients)
    var N = 64, nx = Math.max(8, Math.round(N * Math.min(1, rw / rh))), ny = Math.max(8, Math.round(N * Math.min(1, rh / rw)));
    var key = [Math.round(S.sun.alt * 2), Math.round(S.sun.az / 5), Math.round(S.moon.alt / 3), W.cloud_cover > 85, W.kind].join();
    if (key !== it.key) {
      it.key = key; var cv = document.createElement('canvas'); cv.width = nx; cv.height = ny; var g = cv.getContext('2d'), im = g.createImageData(nx, ny);
      for (var j = 0; j < ny; j++) for (var i = 0; i < nx; i++) {
        var c = skyColour(S, W, V.dir((i + 0.5) / nx * rw, (j + 0.5) / ny * rh)), p = (j * nx + i) * 4;
        im.data[p] = c[0]; im.data[p + 1] = c[1]; im.data[p + 2] = c[2]; im.data[p + 3] = 255;
      }
      g.putImageData(im, 0, 0); it.bg.style.backgroundImage = 'url(' + cv.toDataURL() + ')';
    }
    drawStars(it, S);
    drawMoon(it, S);
    drawClouds(it, S);
  }
  function limitMag(S, W) {   // the faintest star you could see: a city sky, twilight, moonlight, cloud
    var sa = S.sun.alt, L = 4.1 - 0.9 * S.moon.lit * sm(-5, 30, S.moon.alt);
    if (sa > -18) L = Math.min(L, -1 + 5 * (1 - sm(-18, -4, sa)));
    if (sa > -3) L = -4.6;                                  // daylight: nothing, though Venus in a clear sky is just visible near sunset
    if (W.kind === 'fog' || W.kind === 'rain' || W.kind === 'snow' || W.kind === 'storm' || W.cloud_cover > 92) L = -9;
    return L;
  }
  function bvCol(bv) { return bv < 0 ? [200, 215, 255] : bv < 0.4 ? [235, 238, 255] : bv < 0.8 ? [255, 248, 232] : bv < 1.3 ? [255, 228, 190] : [255, 205, 165]; }
  function drawStars(it, S) {
    var W = it.W, V = it.V, sc = Math.min(2, Math.max(1, 900 / Math.max(it.rw, it.rh))), cw = Math.round(it.rw * sc), ch = Math.round(it.rh * sc);
    var cv = it.stars; if (cv.width !== cw) { cv.width = cw; cv.height = ch; }
    var g = cv.getContext('2d'); g.clearRect(0, 0, cw, ch);
    var L = limitMag(S, W), cc = W.cloud_cover / 100;
    var px = (V.flat ? it.rw / (2 / V.sx) / 50 * (it.o.star || 1) : it.o.W ? (it.o.W) / 824 : 1) * sc;   // pixels per unit of star size (a flat window draws storybook stars; `star` scales them, e.g. 0.13 for stars the size the rooms' walls show)
    function dotAt(alt, az, mag, col, extra) {
      if (alt < 0.5 || mag > L) return;
      var p = V.proj(vec(alt, az)); if (!p || p[0] < -4 || p[1] < -4 || p[0] > it.rw + 4 || p[1] > it.rh + 4) return;
      var b = Math.min(1, (L - mag) / 2.2 + 0.15) * sm(0.5, 12, alt), r = Math.max(0.55, 1.6 - mag * 0.32 + (extra || 0)) * px;
      // gaps in the cloud: a star only shows where the deck is thin
      if (cc > 0.05) { var cd = cloudAt(V, vec(alt, az), it.t || 0, W); b *= 1 - cd; if (b < 0.04) return; }
      g.globalAlpha = Math.min(1, b); g.fillStyle = 'rgb(' + col + ')';
      if (mag < 0.6) { var gr = g.createRadialGradient(p[0] * sc, p[1] * sc, 0, p[0] * sc, p[1] * sc, r * 3.2); gr.addColorStop(0, 'rgba(' + col + ',.9)'); gr.addColorStop(0.3, 'rgba(' + col + ',.35)'); gr.addColorStop(1, 'rgba(' + col + ',0)');
        g.fillStyle = gr; g.beginPath(); g.arc(p[0] * sc, p[1] * sc, r * 3.2, 0, 7); g.fill(); g.fillStyle = 'rgb(' + col + ')'; }
      g.beginPath(); g.arc(p[0] * sc, p[1] * sc, r, 0, 7); g.fill();
    }
    if (starEq && L > -2) {
      for (var k = 0; k < starEq.length; k += 4) {
        if (starEq[k + 2] > L) break;   // sorted brightest first
        var a = altaz(starEq[k], starEq[k + 1], S.lst); dotAt(refract(a.alt), a.az, starEq[k + 2], bvCol(starEq[k + 3]).join(','));
      }
    }
    S.planets.forEach(function (p) { var c = PCOL[p.name]; dotAt(p.alt, p.az, p.mag, [parseInt(c.substr(1, 2), 16), parseInt(c.substr(3, 2), 16), parseInt(c.substr(5, 2), 16)].join(','), 0.5); });
    // the sun itself, when it's up and the cloud lets it through
    if (S.sun.alt > -0.5 && W.cloud_cover < 90 && W.kind !== 'fog') {
      var sp = V.proj(vec(S.sun.alt, S.sun.az));
      if (sp && sp[0] > -80 && sp[0] < it.rw + 80 && sp[1] > -80 && sp[1] < it.rh + 80) {
        var low = 1 - sm(0, 15, S.sun.alt), R = 12 * px, x = sp[0] * sc, y = sp[1] * sc, thin = 1 - W.cloud_cover / 100 * 0.6;
        var gr2 = g.createRadialGradient(x, y, 0, x, y, R * 9); gr2.addColorStop(0, 'rgba(255,' + Math.round(250 - 70 * low) + ',' + Math.round(225 - 120 * low) + ',' + 0.7 * thin + ')'); gr2.addColorStop(1, 'rgba(255,220,170,0)');
        g.globalAlpha = 1; g.fillStyle = gr2; g.beginPath(); g.arc(x, y, R * 9, 0, 7); g.fill();
        g.fillStyle = 'rgba(255,' + Math.round(252 - 60 * low) + ',' + Math.round(240 - 130 * low) + ',' + thin + ')'; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill();
      }
    }
    g.globalAlpha = 1;
  }
  var MOON_BASE = (function () { var s = document.currentScript; return s ? s.src.replace(/sky\.js.*$/, '') + 'rooms/moon/' : 'assets/rooms/moon/'; })();
  var PICS = {};
  function moonPic(src, then) {   // the picture's pixels, once it has loaded
    var P = PICS[src]; if (P && P.data) return P; if (P) { P.wait.push(then); return null; }
    P = PICS[src] = { wait: [then] }; var im = new Image();
    im.onload = function () { var c = document.createElement('canvas'); c.width = c.height = im.naturalWidth; var g = c.getContext('2d'); g.drawImage(im, 0, 0);
      try { P.data = g.getImageData(0, 0, c.width, c.width).data; P.width = c.width; } catch (e) { return; } P.wait.forEach(function (f) { f(); }); P.wait = []; };
    im.src = src; return null;
  }
  function drawMoon(it, S) {
    var m = S.moon, W = it.W, V = it.V, el = it.moon;
    var sizePct = it.o.moon || 9, p = m.alt > -2 && m.lit > 0.03 ? V.proj(vec(m.alt, m.az)) : null;
    var wpx = sizePct / 100 * it.rw;
    if (!p || p[0] < -wpx * 2.5 || p[0] > it.rw + wpx * 2.5 || p[1] < -wpx * 2.5 || p[1] > it.rh + wpx * 2.5) { el.style.display = 'none'; return; }
    var frame = Math.round(m.age * 24) % 24, img = el.firstChild, src = MOON_BASE + 'moon-' + ('0' + frame).slice(-2) + '.png';
    // Drawn pixel by pixel from the direction each pixel looks in, so a moon lying across the join of two faces (wall and ceiling, 45
    // degrees up) is one disc. It used to be a stretched picture on each face, and the halves didn't meet (Marie, 21 Dec 2026).
    var pic = moonPic(src, function () { it.mkey = ''; drawMoon(it, S); }); if (!pic) { el.style.display = 'none'; return; }
    var mv = vec(m.alt, m.az), sv = vec(S.sun.alt, S.sun.az), k = dot(sv, mv), t0 = [sv[0] - k * mv[0], sv[1] - k * mv[1], sv[2] - k * mv[2]], tn = Math.sqrt(dot(t0, t0)) || 1;
    // the lit side turns toward the sun, as it really points (the pictures are lit from the right when waxing, the left when waning)
    var sg = (m.age < 0.5 ? 1 : -1) / tn, e1 = [t0[0] * sg, t0[1] * sg, t0[2] * sg], e2 = cross(mv, e1);
    var half = 1.25 * (V.flat ? wpx / it.rw / V.sx : wpx / V.W);            // the picture's half width as a tangent; 1.25 leaves room for its glow
    var cos_ = Math.max(0.3, dot(mv, V.f)), rad = half * (V.flat ? V.sx * it.rw / 2 : V.W / 2) / (cos_ * cos_) * 1.35 + 4;
    var x0 = Math.max(0, Math.floor(p[0] - rad)), y0 = Math.max(0, Math.floor(p[1] - rad)), x1 = Math.min(it.rw, Math.ceil(p[0] + rad)), y1 = Math.min(it.rh, Math.ceil(p[1] + rad));
    if (x1 - x0 < 1 || y1 - y0 < 1) { el.style.display = 'none'; return; }
    var mkey = [src, x0, y0, x1, y1, Math.round(p[0] * 2), Math.round(p[1] * 2)].join();
    el.style.display = ''; el.style.left = (x0 / it.rw * 100) + '%'; el.style.top = (y0 / it.rh * 100) + '%'; el.style.width = ((x1 - x0) / it.rw * 100) + '%'; el.style.height = ((y1 - y0) / it.rh * 100) + '%';
    if (mkey !== it.mkey) {
      it.mkey = mkey; var Q = 2, cw = Math.round((x1 - x0) * Q), ch = Math.round((y1 - y0) * Q), g = img.getContext('2d'); img.width = cw; img.height = ch;
      var out = g.createImageData(cw, ch), D = out.data, B = pic.data, N = pic.width, df, a, b, u, v, u0, v0, fu, fv, c, w, al, o4, q;
      for (var y = 0; y < ch; y++) for (var x = 0; x < cw; x++) {
        var d = V.dir(x0 + (x + 0.5) / cw * (x1 - x0), y0 + (y + 0.5) / ch * (y1 - y0)); df = dot(d, mv); if (df < 0.5) continue;
        a = dot(d, e1) / df / half; b = dot(d, e2) / df / half; if (a < -1 || a > 1 || b < -1 || b > 1) continue;
        u = (a + 1) / 2 * N - 0.5; v = (b + 1) / 2 * N - 0.5; u0 = Math.floor(u); v0 = Math.floor(v); fu = u - u0; fv = v - v0; al = 0; var cr = 0, cg = 0, cb = 0;
        for (c = 0; c < 4; c++) {
          var ux = u0 + (c & 1), vy = v0 + (c >> 1); if (ux < 0 || vy < 0 || ux >= N || vy >= N) continue;
          w = ((c & 1) ? fu : 1 - fu) * ((c >> 1) ? fv : 1 - fv); q = (vy * N + ux) * 4; w *= B[q + 3]; al += w; cr += B[q] * w; cg += B[q + 1] * w; cb += B[q + 2] * w;
        }
        if (al < 0.5) continue; o4 = (y * cw + x) * 4; D[o4] = cr / al; D[o4 + 1] = cg / al; D[o4 + 2] = cb / al; D[o4 + 3] = al;
      }
      g.putImageData(out, 0, 0);
    }
    // by day the moon is pale; cloud and fog hide it, thin cloud only dims it
    var o = S.sun.alt > 0 ? 0.55 : S.sun.alt > -6 ? 0.8 : 1;
    if (W.kind === 'fog') o *= 0.08; else if (W.kind) o *= 0.1; else o *= 1 - 0.85 * sm(0.7, 1, W.cloud_cover / 100) - 0.5 * cloudAt(V, mv, it.t || 0, W);
    el.style.opacity = Math.max(0, o).toFixed(2); el.style.filter = S.sun.alt > 0 ? 'saturate(.3) brightness(1.15)' : '';
  }
  function cloudAt(V, v, t, W) {   // 0..1 cloud density in a world direction
    var cc = W.cloud_cover / 100; if (cc < 0.03) return 0;
    var z = Math.max(0.06, v[2]), k = 0.9 / z, wr = (W.dir + 180) * RAD, sp = (0.4 + W.wind * 0.05) * t / 1000 / 60;
    var n = fbm(v[0] * k + Math.sin(wr) * sp * 0.25, v[1] * k + Math.cos(wr) * sp * 0.25);
    return sm(1 - cc * 1.05, 1 - cc * 1.05 + 0.28, n);
  }
  function drawClouds(it, S) {
    var W = it.W, V = it.V, cc = W.cloud_cover / 100;
    if (cc < 0.03 || W.kind === 'fog') { it.cl.style.display = 'none'; return; } it.cl.style.display = '';
    it.t = calm() ? 0 : now() - T0;
    var N = 100, nx = Math.max(8, Math.round(N * Math.min(1, it.rw / it.rh))), ny = Math.max(8, Math.round(N * Math.min(1, it.rh / it.rw)));
    var cv = it.cl; if (cv.width !== nx) { cv.width = nx; cv.height = ny; }
    var g = cv.getContext('2d'), im = g.createImageData(nx, ny), sa = S.sun.alt;
    // cloud colour: white by day, gold and rose toward the low sun, slate by night with the city's orange underneath and moonlit tops
    var day = sm(-4, 8, sa), base = mix([58, 48, 50], [235, 236, 238], day), shade = mix([34, 30, 36], [150, 156, 166], day);
    if (sa > -8 && sa < 10) base = mix(base, S.morning ? [250, 200, 170] : [245, 165, 130], (1 - Math.abs(sa - 1) / 9) * 0.7);
    if (sa < -6 && S.moon.alt > 5) base = mix(base, [150, 158, 175], 0.35 * S.moon.lit);
    if (cc > 0.8 || W.kind) { base = mix(base, shade, 0.4); }
    for (var j = 0; j < ny; j++) for (var i = 0; i < nx; i++) {
      var v = V.dir((i + 0.5) / nx * it.rw, (j + 0.5) / ny * it.rh), p = (j * nx + i) * 4;
      if (v[2] < 0.01) { im.data[p + 3] = 0; continue; }
      var d = cloudAt(V, v, it.t, W), c = mix(base, shade, Math.max(0, d - 0.55) * 1.4), hz = 1 - sm(0.01, 0.15, v[2]) * 0.0;
      im.data[p] = c[0]; im.data[p + 1] = c[1]; im.data[p + 2] = c[2]; im.data[p + 3] = Math.round(255 * d * (0.95 - 0.25 * (1 - sm(0.02, 0.3, v[2]))) * hz);
    }
    g.putImageData(im, 0, 0);
  }
  function precip(it) {
    var W = it.W, k = W.kind; it.wxl.innerHTML = '';
    if (!(k === 'rain' || k === 'storm' || k === 'snow') || calm()) return;
    var n = k === 'snow' ? 34 : 40, dx = Math.round(-Math.sin((W.dir + 180) * RAD) * Math.min(30, W.wind) * (k === 'snow' ? 1.5 : 0.6)), h = '';
    for (var i = 0; i < n; i++) h += '<i class="' + (k === 'snow' ? 's' : 'r') + '" style="left:' + (Math.random() * 110 - 5).toFixed(1) + '%;animation-delay:-' + (Math.random() * 6).toFixed(2) + 's;animation-duration:' +
      (k === 'snow' ? 5 + Math.random() * 4 : 0.55 + Math.random() * 0.4).toFixed(2) + 's;--dx:' + dx + '%' + (k === 'snow' ? ';opacity:' + (0.5 + Math.random() * 0.5).toFixed(2) + ';transform:scale(' + (0.6 + Math.random() * 0.9).toFixed(2) + ')' : '') + '"></i>';
    it.wxl.innerHTML = h;
    if (k === 'storm') (function flash() { setTimeout(function () { if (!it.el.isConnected) return; it.fl.classList.remove('on'); void it.fl.offsetWidth; it.fl.classList.add('on'); flash(); }, 6000 + Math.random() * 14000); })();
  }
  var T0 = now(), ticking = false, lastFull = 0;
  function loop() {
    if (ticking) return; ticking = true;
    setInterval(function () {
      live = live.filter(function (it) { return it.el.isConnected; }); if (!live.length || document.hidden) return;
      var full = now() - lastFull > 60000; if (full) { lastFull = now(); }
      live.forEach(function (it) { if (!it.W) return; if (full) draw(it, true); else if (!calm()) drawClouds(it, sky()); });
    }, 1500);
  }

  /* the season outside, for the rooms that change with it: leaves by the calendar, snow when Boston has snow on the ground */
  function season(t) {
    var d = new Date(t || now()), md = (d.getMonth() + 1) * 100 + d.getDate();
    return md >= 1115 || md < 420 ? 'bare' : md < 601 ? 'spring' : md < 1001 ? 'summer' : 'autumn';
  }
  function groundNow() {   // the same, at once, from the weather already fetched (or cached this visit); '' if none yet
    var c = wxCur; if (!c) { var o = wxOverride(); if (o) c = o; else try { var k = JSON.parse(sessionStorage.getItem('pec-weather') || 'null'); c = k && k.cur; } catch (e) {} }
    var s = season(); return c && (c.snow_depth || 0) > 0.005 ? 'snow' : s;
  }
  function ground(cb) { wx(function (c) { var s = season(); cb(norm(c).snow ? 'snow' : s, s); }); }

  window.PecSky = { paint: paint, wx: wx, now: now, sky: sky, compute: compute, season: season, ground: ground, groundNow: groundNow, kind: kindOf, phase: function () { return phaseName(sky()); }, WX_URL: WX_URL,
                    heading: { gatel: 270, gater: 90 } };
})();

/* Petunia's Peculiarium: the rooms below the study (11 Dec 2026).
   The walk-in's box (house.js) is re-papered for each room, the way the guest room is (society.js):
   THE HALL (ground floor: front door, house rules, the china cupboard of members' cups, the visitors' book,
   the stairs up, the cellar door, the parlor doors, a longcase clock, a telephone),
   THE SÉANCE PARLOR (the round table with the spirit board, the necrophone, a veiled portrait, a crystal ball;
   the board and the necrophone open the séance table page inside the house),
   THE LABORATORY (basement: the slab, where the Subject's frame assembles from the specimens you've found;
   twelve jars for the works, which arrive with the season; the coil; the lever; the stairs back up).
   You get there from the landing (the study door, for Society members): "Down the stairs".
   Lines are drafts for Marie. Art: tools/rooms_art.py → assets/rooms/. */
(function () {
  'use strict';
  var A = 'assets/rooms/', ST = 'assets/stickers/';
  function H() { return window.PeculiariumHouse && window.PeculiariumHouse.ui; }
  function calm() { return document.documentElement.classList.contains('calm'); }
  function el(tag, cls, parent, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (parent) parent.appendChild(e); return e; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k); if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch (e) {} return null; }
  function pick(k, list) { var n = 0; try { n = +sessionStorage.getItem('rm-' + k) || 0; sessionStorage.setItem('rm-' + k, n + 1); } catch (e) {} return list[n % list.length]; }
  function say(t) { var h = H(); if (h) h.say(t); }
  var FACES = ['front', 'right', 'back', 'left', 'floor', 'ceiling'];
  var cur = null, bar = null, frame = null, dwBox = null;

  /* ---------- sounds (Web Audio, short and quiet) ---------- */
  var ac = null;
  function ctx() { try {             // sounds play in calm-motion mode too (16 Dec: calm is about movement, not sound)
     ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } }
  function tone(f, dur, type, vol, glide) {
    var c = ctx(); if (!c) return; var t = c.currentTime, o = c.createOscillator(), g = c.createGain();
    o.type = type || 'sine'; o.frequency.setValueAtTime(f, t); if (glide) o.frequency.exponentialRampToValueAtTime(glide, t + dur);
    g.gain.setValueAtTime(vol || .05, t); g.gain.exponentialRampToValueAtTime(.0001, t + dur); o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + dur + .05);
  }
  function noise(dur, freq, vol) {
    var c = ctx(); if (!c) return; var b = c.createBuffer(1, c.sampleRate * dur, c.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
    var s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = b; f.type = 'bandpass'; f.frequency.value = freq || 2000; g.gain.value = vol || .1;
    s.connect(f); f.connect(g); g.connect(c.destination); s.start();
  }
  /* ---------- outdoor sounds, for the glasshouse and the front steps: wind, birds, now and then a carriage going by ---------- */
  var outN = null, outG = null, outT = 0;
  function outdoors(on) {
    clearTimeout(outT);
    if (outG) { var g0 = outG, s0 = outN; try { g0.gain.setTargetAtTime(0, ac.currentTime, .4); } catch (e) {} setTimeout(function () { try { s0.stop(); } catch (e) {} }, 1500); outG = outN = null; }
    if (!on) return; var c = ctx(); if (!c) return;
    var len = c.sampleRate * 6, b = c.createBuffer(1, len, c.sampleRate), d = b.getChannelData(0), last = 0;
    for (var i = 0; i < len; i++) { last = (last + .02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.2; }       // brown noise: wind
    outN = c.createBufferSource(); outN.buffer = b; outN.loop = true;
    var f = c.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420;
    var lfo = c.createOscillator(), lg = c.createGain(); lfo.frequency.value = .09; lg.gain.value = 260; lfo.connect(lg); lg.connect(f.frequency); lfo.start();
    outG = c.createGain(); outG.gain.value = 0; outG.gain.setTargetAtTime(.22, c.currentTime, 1.2);
    outN.connect(f); f.connect(outG); outG.connect(c.destination); outN.start();
    var next = function () {
      if (!outG) return; var r = Math.random(), hr = bostonHour(), night = hr >= 17 || hr < 7;
      if (night && r < .5) { if (Math.random() < .5) { tone(380, .5, 'sine', .03, 360); setTimeout(function () { tone(340, .9, 'sine', .03, 320); }, 650); } outT = setTimeout(next, 6000 + Math.random() * 9000); return; }   // after dark: no songbirds, now and then an owl
      if (!night && r < .72) { var base = 2400 + Math.random() * 1600, n = 2 + Math.floor(Math.random() * 4);          // a bird
        for (var k = 0; k < n; k++) (function (k) { setTimeout(function () { tone(base, .09, 'sine', .018, base * (1.2 + Math.random() * .3)); }, k * (110 + Math.random() * 60)); })(k); }
      else { for (var k = 0; k < 14; k++) (function (k) { setTimeout(function () {                           // hooves on cobbles, and wheels
          var v = .012 + .02 * Math.sin(Math.PI * k / 13); tone(k % 2 ? 340 : 280, .07, 'triangle', v, 160); if (k % 3 === 0) noise(.25, 160, v * 2.5); }, k * 230 + (k % 2) * 60); })(k); }
      outT = setTimeout(next, 2500 + Math.random() * 6000);
    };
    outT = setTimeout(next, 1500);
  }
  function water(dur, freq, vol, sweep) {                // running water, or a flush when sweep is set
    var c = ctx(); if (!c) return; var len = Math.ceil(c.sampleRate * dur), b = c.createBuffer(1, len, c.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < len; i++) { var t = i / len; d[i] = (Math.random() * 2 - 1) * Math.min(1, t * 12) * (sweep ? Math.pow(1 - t, 1.4) : Math.min(1, (1 - t) * 6)); }
    var s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(), t0 = c.currentTime; s.buffer = b; f.type = 'bandpass'; f.Q.value = .7;
    f.frequency.setValueAtTime(freq, t0); if (sweep) f.frequency.exponentialRampToValueAtTime(freq * .25, t0 + dur);
    g.gain.value = vol; s.connect(f); f.connect(g); g.connect(c.destination); s.start();
    if (sweep) for (var k = 0; k < 7; k++) setTimeout(function () { tone(180 + Math.random() * 260, .12, 'sine', .03, 90); }, 600 + k * 180 + Math.random() * 120);   // the gurgle
  }
  function drip(n) { for (var k = 0; k < (n || 1); k++) setTimeout(function () { tone(1400 + Math.random() * 500, .08, 'sine', .035, 2600); }, k * (400 + Math.random() * 500)); }
  var scapeT = 0;
  var SCAPES = {
    bath: function () { drip(1 + Math.floor(Math.random() * 2)); },
    kitchen: function () { if (Math.random() < .5) tone(140 + Math.random() * 40, .9, 'sine', .012, 120); else tone(520, .2, 'sine', .01, 700); },   // the range, the kettle thinking about it
    attic: function () { tone(90 + Math.random() * 30, .6, 'triangle', .02, 60); },                                                                       // a beam settling
    tunnels: function () { drip(1); if (Math.random() < .3) noise(1.5, 120, .05); },
    lab: function () { tone(880 + Math.random() * 300, .25, 'sine', .008, 1100); },
    library: function () { noise(.25, 3500, .015); },                                                                                                      // a page turning
    wing: function () { if (Math.random() < .4) tone(110, .5, 'triangle', .02, 70); }                                                                     // a door somewhere
  };
  function scape(name) {
    clearTimeout(scapeT); var f = SCAPES[name]; if (!f) return;
    (function next() { scapeT = setTimeout(function () { if (cur !== name) return; f(); next(); }, 3000 + Math.random() * 6000); })();
  }
  function chime() { [523, 659, 784, 1047].forEach(function (f, i) { setTimeout(function () { tone(f, 1.6, 'sine', .045); }, i * 420); }); }
  function ring() { for (var i = 0; i < 6; i++) setTimeout(function () { tone(1250, .05, 'square', .02); tone(1500, .05, 'square', .02); }, i * 70); }
  function zap() { noise(.35, 3200, .16); tone(120, .4, 'sawtooth', .04, 60); }
  function creak() { tone(180, .5, 'sawtooth', .015, 110); }


  /* ---------- lights: every candle, gas lamp and lamp in the house can be lit or put out (Marie, 16 Dec 2026).
     The room keeps a steady light; only the flame and the air right around it flicker, a touch. Put a light out and the
     room dims; the house remembers how you left each one. Props marked img are lamps added for the era (tools/lamps_art.py). */
  var LIGHTS = {
    out:      [['front', 'street', 506, 362, .7]],
    // society: built in 3D; its lamps come from assets/rooms/society-hot.json
    // lamps added for the era
    attic:    [['right', 'oil', 206, 387, 1, [176, 350, 236, 500]]],
    maps:     [['left', 'gas', 250, 262, 1, [220, 240, 280, 350]], ['left', 'gas', 574, 262, 1, [544, 240, 604, 350]]]
  };
  var LNAME = { bulb: 'The gasolier', candle: 'A candle', candelabra: 'A candelabrum', gas: 'A gas lamp', lamp: 'A lamp', oil: 'A kerosene lamp', street: 'The street lamp', spirit: 'A spirit lamp', lantern: 'A lantern' };
  function lightState(room) { try { return JSON.parse(ls('pec-lights-' + room) || '{}'); } catch (e) { return {}; } }
  /* ---------- daylight through the windows (27 Dec 2026) ----------
     Marie: "apply that same logic to every window in the house. Don't forget to also take into account where the sun rises in
     relation to the windows. I am really interested in making this a semi-realistic virtual space."
     The rooms are pictures rendered by lamplight. For a room with a window, tools/room_daylight.py makes two more things, once:
     each face lit only by the window (the sky's light, white), and a small map per face of where each pixel is in the room and
     which way it faces. Here, with Boston's real sun and cloud (sky.js), each face gets one small picture laid over it: the
     sky's light, dimmed and tinted for the hour and the weather, plus the sun itself wherever a line from that spot toward the
     real sun passes out through the panes. So the patch of sun slides across the floor through the afternoon, turns orange as
     it sinks, and is not there at all when the sun is on the other side of the house. Rooms face real directions: front is
     north, so a window in the left wall looks west. Worked out on entering and once a minute; nothing is fetched at night. */
  var DAYROOMS = { library: 1, land: 1, penelope: 1, private: 1, bath: 1, celkitchen: 1, kitchen: 1, astro: 1 }, DAYV = 3, dayTimer = 0, dayData = {};
  function sunNow() {
    var S = window.PecSky; if (!S) return null;
    var k = S.sky(), alt = k.sun.alt, az = k.sun.az, r = Math.PI / 180, wxc = null;
    try { wxc = (JSON.parse(sessionStorage.getItem('pec-weather') || 'null') || {}).cur; } catch (e) {}
    var q = /[?&]wx=([^&]+)/.exec(location.search); if (q) { var w = q[1].split(','); wxc = { weather_code: +w[0], cloud_cover: w[1] != null ? +w[1] : null }; }
    var cloud = wxc && wxc.cloud_cover != null ? wxc.cloud_cover / 100 : 0.3, wet = wxc ? S.kind(wxc) : '';
    function sm(a, b, x) { var t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); }
    var up = sm(-7, 9, alt), high = sm(0, 38, alt), kk = sm(-3, 14, alt), lowsun = 1 - sm(2, 22, alt);
    var blue = [0.42, 0.52, 1], north = [0.8, 0.89, 1], grey = [0.93, 0.95, 0.97];
    return { alt: alt, az: az, dir: [Math.sin(az * r) * Math.cos(alt * r), Math.cos(az * r) * Math.cos(alt * r), Math.sin(alt * r)],   // east, north, up
      sky: up * (0.5 + 0.5 * high) * (1 - 0.62 * cloud) * (wet ? 0.75 : 1),
      tint: blue.map(function (b, i) { var c = b + (north[i] - b) * kk; return c + (grey[i] - c) * cloud * 0.85; }),
      sun: sm(-0.5, 5, alt) * (1 - sm(0.35, 0.92, cloud)) * (wet ? 0.3 : 1),
      sunTint: [1, 0.95 - 0.4 * lowsun, 0.85 - 0.62 * lowsun] };
  }
  function daylightFor(room, L) {
    clearInterval(dayTimer); dayTimer = 0; if (!DAYROOMS[room] || !window.PecSky) return;
    var v = visit, D = A + 'day/' + room, faces = ['front', 'right', 'back', 'left', 'floor', 'ceiling'], els = {};
    function img(src) { return new Promise(function (ok) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = function () { ok(null); }; i.src = src; }); }
    function px(i, n, raw) { if (!i) return null; var c = document.createElement('canvas'), w = raw ? i.naturalWidth : n, h = raw === 2 ? i.naturalHeight : n; c.width = w; c.height = h; var g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = !raw; g.drawImage(i, 0, 0, w, h); return g.getImageData(0, 0, w, h).data; }
    function load() {
      if (dayData[room]) return Promise.resolve(dayData[room]);
      return fetch(D + '.json?v=' + DAYV).then(function (r) { return r.json(); }).then(function (j) {
        var wins = j.wins || [j.win];
        return Promise.all([img(j.vox ? D + '-vox.png?v=' + DAYV : '')].concat(faces.map(function (f) {
          return Promise.all([img(D + '-pos-' + f + '.png?v=' + DAYV), img(D + '-nrm-' + f + '.png?v=' + DAYV), img(A + faceFile(room, f) + '.webp?v=61')].concat(wins.map(function (w, k) { return img(D + '-sky' + (k || '') + '-' + f + '.webp?v=' + DAYV); }))); })))
          .then(function (all) { var d = { j: j, wins: wins, vox: j.vox && all[0] ? px(all[0], 0, 2) : null, f: {} };
            faces.forEach(function (f, k) { var a = all[k + 1]; d.f[f] = { pos: px(a[0], j.n, true), nrm: px(a[1], j.n, true), base: px(a[2], j.n), sky: a.slice(3).map(function (i) { return px(i, j.n); }) }; }); return (dayData[room] = d); }); });
    }
    function paint() {
      if (v !== visit || cur !== room) { clearInterval(dayTimer); dayTimer = 0; return; }
      var s = sunNow(); if (!s || document.hidden) return;
      if (s.sky < 0.004 && s.sun < 0.004) { faces.forEach(function (f) { show(f, ''); }); return; }      // night: nothing to fetch, nothing to draw
      load().then(function (d) {
        if (v !== visit || cur !== room) return;
        var j = d.j, n = j.n, lo = j.lo, hi = j.hi, S = s.dir, vx = d.vox, vn = j.vox && j.vox.n, vs = j.vox && j.vox.size;
        // each window: how squarely the sun stands before it, how much sky light it lets in, and whether the sun can come straight through
        var W = d.wins.map(function (w) { var ax = w.axis === 'x' ? 0 : 1, outward = -w.in * S[ax], facing = Math.max(0, outward / Math.max(0.05, Math.hypot(S[0], S[1])));
          return { w: w, ax: ax, ot: 1 - ax, um: (w.u[0] + w.u[1]) / 2, zh: w.z[1] - w.z[0], skyK: s.sky * (0.8 + 0.5 * facing) * 0.45 + (outward > 0 ? s.sun * 0.2 * facing : 0), sunK: outward > 0.02 ? s.sun * 2.0 : 0 }; });
        var anySun = W.some(function (q) { return q.sunK > 0; });
        // how much of the sun reaches this spot past the furniture: four lines toward the window, a little apart, so a shadow's edge is soft
        var e1 = [S[1], -S[0], 0], el = Math.hypot(e1[0], e1[1]) || 1; e1 = [e1[0] / el, e1[1] / el, 0];
        var e2 = [S[1] * e1[2] - S[2] * e1[1], S[2] * e1[0] - S[0] * e1[2], S[0] * e1[1] - S[1] * e1[0]], OFF = [[0, 0], [0.045, 0.02], [-0.045, -0.02], [0.02, -0.045]];
        function clear(P, t) {
          if (!vx) return 1;
          var open = 0;
          for (var r4 = 0; r4 < 4; r4++) {
            var ox = e1[0] * OFF[r4][0] + e2[0] * OFF[r4][1], oy = e1[1] * OFF[r4][0] + e2[1] * OFF[r4][1], oz = e2[2] * OFF[r4][1], hit = false;
            for (var a = 0.14; a < t - 0.28; a += vs * 0.85) {
              var x = Math.floor((P[0] + ox + S[0] * a - lo[0]) / vs), y = Math.floor((P[1] + oy + S[1] * a - lo[1]) / vs), z = Math.floor((P[2] + oz + S[2] * a - lo[2]) / vs);
              if (x < 0 || y < 0 || z < 0 || x >= vn[0] || y >= vn[1] || z >= vn[2]) continue;
              if (vx[((z * vn[1] + y) * vn[0] + x) * 4] > 128) { hit = true; break; }
            }
            if (!hit) open++;
          }
          return open / 4;
        }
        faces.forEach(function (f) {
          var F = d.f[f]; if (!F.sky[0] || !F.pos) { show(f, ''); return; }
          var c = document.createElement('canvas'); c.width = c.height = n; var g = c.getContext('2d'), im = g.createImageData(n, n), o = im.data;
          for (var i = 0, pi = 0; i < n * n * 4; i += 4, pi = ((i >> 2) / n | 0) * n * 8 + ((i >> 2) % n) * 4) {            // pi: this pixel in the position map, which is two pictures side by side (high bytes, low bytes)
            var r = 0, gg = 0, b = 0, k, q;
            for (k = 0; k < W.length; k++) if (F.sky[k]) { r += F.sky[k][i] * s.tint[0] * W[k].skyK; gg += F.sky[k][i + 1] * s.tint[1] * W[k].skyK; b += F.sky[k][i + 2] * s.tint[2] * W[k].skyK; }
            if (anySun && F.pos[pi + 3] > 128) {
              var N0 = F.nrm[i] / 127.5 - 1, N1 = F.nrm[i + 1] / 127.5 - 1, N2 = F.nrm[i + 2] / 127.5 - 1, nl = N0 * S[0] + N1 * S[1] + N2 * S[2];
              if (nl > 0.02) {
                var pl = pi + n * 4, P = [lo[0] + (F.pos[pi] * 256 + F.pos[pl]) / 65535 * (hi[0] - lo[0]), lo[1] + (F.pos[pi + 1] * 256 + F.pos[pl + 1]) / 65535 * (hi[1] - lo[1]), lo[2] + (F.pos[pi + 2] * 256 + F.pos[pl + 2]) / 65535 * (hi[2] - lo[2])];
                for (k = 0; k < W.length; k++) { q = W[k]; if (!q.sunK) continue;
                  var w = q.w, t = (w.at - P[q.ax]) / S[q.ax]; if (!(t > 0.05)) continue;
                  var u = P[q.ot] + t * S[q.ot], z = P[2] + t * S[2];
                  // how far inside the opening, and clear of the glazing bars, the line passes: the edge is soft, and softer the further
                  // the light has travelled (the sun is a disc, not a point)
                  var soft = 0.03 + 0.012 * t, m = Math.min(u - w.u[0], w.u[1] - u, z - w.z[0], w.z[1] - z, Math.abs(u - q.um) - 0.025,
                    Math.abs(z - w.z[0] - q.zh * 0.5) - 0.03, Math.abs(z - w.z[0] - q.zh * 0.25) - 0.02, Math.abs(z - w.z[0] - q.zh * 0.75) - 0.02) / soft + 0.5;
                  var cl = m > 0 ? clear(P, t) : 0;
                  if (cl > 0) {
                    var k2 = q.sunK * nl * Math.min(1, m) * cl, B = F.base || F.sky[0];             // the sun brightens what is there, by its own colour
                    r += (B[i] * 0.85 + 12) * k2 * s.sunTint[0]; gg += (B[i + 1] * 0.85 + 12) * k2 * s.sunTint[1]; b += (B[i + 2] * 0.85 + 12) * k2 * s.sunTint[2]; break; }
                }
              }
            }
            o[i] = r; o[i + 1] = gg; o[i + 2] = b; o[i + 3] = 255;
          }
          g.putImageData(im, 0, 0); show(f, c.toDataURL('image/png'));
        });
      });
    }
    function show(f, url) {
      if (f === 'floor' || f === 'ceiling') {                                                   // these two are tiled: the light goes on each tile, over its piece of the picture
        [].forEach.call(L[f].querySelectorAll('.h-tile'), function (t) {
          if (!t.dataset.day0) t.dataset.day0 = t.style.backgroundImage;
          t.style.backgroundImage = url ? 'url(' + url + '), ' + t.dataset.day0 : t.dataset.day0; t.style.backgroundBlendMode = url ? 'screen, normal' : ''; });
        return;
      }
      if (!els[f]) { els[f] = el('img', 'rm-day', null); els[f].alt = ''; L[f].insertBefore(els[f], L[f].querySelector('img.h-gwall').nextSibling); }
      if (url) { els[f].src = url; els[f].style.display = ''; } else els[f].style.display = 'none';
    }
    paint(); if (window.PecSky.wx) window.PecSky.wx(function () { paint(); });
    dayTimer = setInterval(paint, 60000);
  }
  function lightsFor(room, L) {
    var list = LIGHTS[room] || LIGHTS[room === 'map' ? 'maps' : room]; if (!list) return;
    var h = H(), st = lightState(room), parts = [];
    h.stage.classList.add('rm-lights');
    function level() {
      var on = 0; parts.forEach(function (p) { if (p.on) on++; });
      h.stage.style.setProperty('--lit', (.6 + .4 * on / parts.length).toFixed(3));
    }
    list.forEach(function (d, i) {
      var face = d[0], kind = d[1], x = d[2], y = d[3], s = d[4], box = d[5];
      if (box) img(L, face, kind === 'oil' ? 'lamp-oil.png?v=3d1' : 'lamp-gas.png?v=3d1', box[0], box[1], box[2], box[3], 'rm-lampimg');
      var R = { candle: 70, candelabra: 95, gas: 105, lamp: 130, oil: 105, street: 170, spirit: 45, lantern: 80, bulb: 160 }[kind] * s;
      var halo = at(L, face, 'rm-halo rm-k-' + kind, x - R, y - R * .9, x + R, y + R * 1.1);
      halo.style.animationDelay = (-(i * .73) % 3).toFixed(2) + 's';
      var flames = [];
      var fx = d[6] ? [] : kind === 'candelabra' ? [-28, 0, 28] : (kind === 'candle' || kind === 'oil' || kind === 'spirit') ? [0] : [];   // 3D rooms: the flames are in the render
      fx.forEach(function (o, j) {
        var fw = 7 * s, fh = (kind === 'spirit' ? 14 : 22) * s, bx = x + o * s;
        var f = at(L, face, 'rm-flame' + (kind === 'spirit' ? ' rm-blue' : ''), bx - fw, y - fh, bx + fw, y + 2 * s);
        f.style.animationDelay = (-(i * .41 + j * .29) % 2).toFixed(2) + 's'; flames.push(f);
      });
      if (kind === 'gas' || kind === 'lamp' || kind === 'street' || kind === 'lantern') {
        var cr = { gas: 20, lamp: 26, street: 30, lantern: 16 }[kind] * s;
        flames.push(at(L, face, 'rm-core', x - cr, y - cr * .8, x + cr, y + cr * .8));
      }
      var hr = Math.max(18, 22 * s), p = { on: st[i] !== 0 };
      function flip() {
        p.on = !p.on; st[i] = p.on ? 1 : 0; ls('pec-lights-' + room, JSON.stringify(st)); show(); level();
        if (p.on) { noise(.12, 3200, .05); tone(kind === 'gas' || kind === 'street' ? 220 : 700, .25, 'sine', .015, kind === 'gas' ? 160 : 520); }
        else { noise(kind === 'gas' ? .35 : .18, kind === 'gas' ? 900 : 1600, .04); }
        if (!ls('pec-lights-told')) { ls('pec-lights-told', '1'); setTimeout(function () { say('Leave the lamps as you like them. The house remembers.'); }, own ? 2600 : 0); }
      }
      // if the room already has a button for this very lamp (with Petunia's line), that button lights it too
      var own = null;
      Array.prototype.forEach.call(L[face].querySelectorAll('.rm-hot'), function (e) {
        if (own || !/lamp|candle|lantern/i.test(e.getAttribute('aria-label') || '')) return;
        var x0 = parseFloat(e.style.left) * 8.24, y0 = parseFloat(e.style.top) * 8.2, x1 = x0 + parseFloat(e.style.width) * 8.24, y1 = y0 + parseFloat(e.style.height) * 8.2;
        if (x >= x0 && x <= x1 && y >= y0 && y <= y1) own = e;
      });
      var b = own || tap(L, face, '', x - hr, y - hr * 1.2, x + hr, y + hr * .8, flip);
      if (own) own.addEventListener('click', flip); else b.classList.add('rm-lightbtn');
      var baseLabel = own ? own.getAttribute('aria-label') + '. ' : '';
      function show() {
        halo.classList.toggle('off', !p.on); flames.forEach(function (f) { f.classList.toggle('off', !p.on); });
        b.setAttribute('aria-label', (baseLabel || LNAME[kind]) + (p.on ? (baseLabel ? 'Lit. Tap to put it out.' : ', lit. Tap to put it out.') : (baseLabel ? 'Out. Tap to light it.' : ', out. Tap to light it.')));
      }
      parts.push(p); show();
    });
    level();
  }

  /* ---------- building a room ---------- */
  function layers() { var h = H(), L = {}; FACES.forEach(function (n) { L[n] = h.layer(n); }); return L; }
  function clear() {
    var h = H(); if (!h) return;
    FACES.forEach(function (n) { var l = h.faces[n].querySelector(':scope > .h-glayer'); if (l) l.innerHTML = ''; });
    if (bar) { bar.remove(); bar = null; } closeFrame();
    stopRoll(); rollEl = null;
    h.stage.classList.remove('rm-hall', 'rm-parlor', 'rm-lab', 'rm-lights'); h.stage.style.removeProperty('--lit');
  }
  function at(L, face, cls, x0, y0, x1, y1, html) { var e = el('div', cls, L[face], html); H().pos(e, x0, y0, x1, y1); return e; }
  // shrink an overlay's lettering until it sits inside its frame (21 Dec, Marie: the lab chalkboard and Penelope's card spilled over).
  // Works in px against the box's own size; retries while the room is still hidden (a hidden box measures 0).
  function fitText(box, t, tries) {
    var e = t || box; tries = tries || 0;
    if (!box.isConnected) return;
    if (!box.clientHeight) { if (tries < 40) setTimeout(function () { fitText(box, t, tries + 1); }, 250); return; }
    var room = function () { var cs = getComputedStyle(box); return [box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight), box.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom)]; };
    var fs = Math.max(6, Math.min(box.clientHeight / 4, 30)), n = 0, too = function () { var r = room(); return t ? (e.scrollHeight > r[1] + 1 || e.scrollWidth > r[0] + 1) : (box.scrollHeight > box.clientHeight + 1 || box.scrollWidth > box.clientWidth + 1); };
    e.style.fontSize = fs + 'px';
    while (too() && fs > 3 && n++ < 60) { fs *= .93; e.style.fontSize = fs + 'px'; }
  }
  function img(L, face, src, x0, y0, x1, y1, cls) { return at(L, face, 'rm-img ' + (cls || ''), x0, y0, x1, y1, '<img alt="" src="' + A + src + '">'); }
  function tap(L, face, label, x0, y0, x1, y1, fn, html) {
    var b = el('button', 'h-hot rm-hot', L[face], html); b.type = 'button'; b.setAttribute('aria-label', label); H().pos(b, x0, y0, x1, y1);
    b.addEventListener('click', function (e) { e.stopPropagation(); fn(b, e); }); return b;
  }
  var NAMES = { refuge1871: 'Under Archway Street, 1871', refuge: 'Under Archway Street', street1871: 'The street, 1871', celkitchen: 'Celandine’s kitchen, 1871', beyond: 'Behind the linen cupboard', astro: 'Celandine’s astrology room', hall: 'The hall', parlor: 'The séance parlor', lab: 'The laboratory', out: 'The front yard', street: 'In the street', gatel: 'Up the hill: the burying ground', gater: 'Down the hill: the wharf', occult: 'Behind the chained case', land: 'The landing', music: 'The music room', map: 'The map room', attic: 'The attic', tunnels: 'Atticus’s tunnels', kitchen: 'The kitchen', bath: 'The bathroom', library: 'The library', society: 'The Society room', private: 'Petunia’s rooms', glass: 'The glasshouse', wing: 'The Lodger Wing', penelope: 'Penelope’s room', roof: 'The roof' };
  var visit = 0; window.addEventListener('pec-house-leave', function () { visit++; });   // a door still opening when you step out of the house opens on nothing (24 Dec)
  function fade(caption, then) {
    var v = visit;
    var f = el('div', 'rm-fade', document.body, '<p>' + esc(caption) + '</p>');
    requestAnimationFrame(function () { f.classList.add('on'); });
    setTimeout(function () { if (v === visit) then(); f.classList.remove('on'); setTimeout(function () { f.remove(); }, 600); }, calm() ? 60 : 650);
  }
  /* ---------- who may go where (24 Dec 2026, Marie: shut to visitors until they open, but beta testers can explore further) ----------
     The one list, asked by the doors, the ?room= address and go() alike. A room listed here isn't released: null = no day chosen yet, or
     the day it opens (Boston date). To open one, give it its day, or take it out. Testers are Society members Marie has ticked as testers. */
  var UNRELEASED = { penelope: null, occult: null, astro: null, beyond: null, celkitchen: null, refuge1871: null, street1871: null, refuge: null, tunnels: '2027-01-03' };
  function unreleased(r) { return UNRELEASED.hasOwnProperty(r) && !(UNRELEASED[r] && bostonDay() >= UNRELEASED[r]); }
  function curator() { return ls('pec-curator') === '1'; }
  function member() { var So = window.PeculiariumSociety; return !!(So && So.hasRoom && So.hasRoom()); }
  function tester() { var So = window.PeculiariumSociety, m = member() && So.member(); return !!(m && m.tester); }
  function holds(r) { var K = window.PeculiariumKeep; return !!(K && K.holds && K.holds(r)); }   // a key in the back of the lodger's notebook (keep.js)
  function mayEnter(r) {
    if (curator()) return true;
    if (r === 'private') return false;
    if (holds(r)) return true;
    if (unreleased(r)) return tester();
    if (r === 'society') return member();
    if (r === 'lab') { var G = window.PeculiariumGames; return member() || !!(G && G.on('works')) || Object.keys(found()).length >= 5; }
    return true;
  }
  var SHUT = { private: 'Only Petunia goes in there. Stay out.', occult: 'The chained case doesn’t open for you. Not yet.', society: 'Members only. The plate in the hall knows who you are.',
    lab: 'The cellar’s locked. Petunia lets people down there once she can trust them with specimens: five of them found, or a hand in The Works.' };
  function shut(r) { say(SHUT[r] || 'That door isn’t open yet. Listen to the show; the house will let you know.'); }
  // what a tester is told about a room that isn't out yet: once by itself, then whenever they tap the tag at the bottom
  function betaNote(name, then) {
    var day = UNRELEASED[name], when = day ? new Date(day + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'long', day: 'numeric', timeZone: 'UTC' }) : '';
    var f = card('<h2>Not released yet</h2><p class="rm-hand">' + esc(NAMES[name]) + ' isn’t open to the public. ' + (tester() ? 'You can come in because you’re one of our beta testers.' : 'Only this device and beta testers can come in.') + '</p>' +
      '<p>' + (when ? 'It opens to everyone on ' + when + '.' : 'There’s no opening day yet.') + ' Until then things may change, or be missing, or not work.</p>' +
      (tester() ? '<p>Please keep it to yourself for now, and tell Marie about anything broken, confusing or fun.</p>' : '') + '<div class="rm-btns"><button type="button" class="soc-btn rm-ok">Look around</button></div>');
    f.querySelector('.rm-ok').addEventListener('click', closeFrame);
    if (then) f.addEventListener('click', function () { setTimeout(function () { if (then && !f.isConnected && cur === name) { then(); then = null; } }, 0); });
  }
  function go(name, how) {
    var h = H(); if (!h) return;
    if (!mayEnter(name)) { shut(name); return; }
    var So = window.PeculiariumSociety; if (So && So.inRoom && So.inRoom()) So.closeRoom();
    var cap = how === 'stairs' ? (name === 'hall' ? 'Down the stairs…' : 'Up the stairs…') : how === 'cellar' ? 'Down to the cellar…' : how === 'up' ? 'Up the steps…' : how === 'door' ? 'Through the door…' : how === 'down' ? 'Down, down…' : NAMES[name];
    fade(cap, function () { build(name); });
  }
  /* ---------- rooms built in 3D (16 Dec 2026, tools/room3d*.py): Blender writes where everything landed, per face ---------- */
  var HOTV = 19;   // raise it when a room's -hot.json changes; every fetch of one uses it
  var R3D = { refuge1871: 1, refuge: 1, street1871: 1, celkitchen: 1, beyond: 1, astro: 1, society: 1, library: 1, hall: 1, private: 1, lab: 1, penelope: 1, kitchen: 1, wing: 1, bath: 1, parlor: 1, land: 1, music: 1, map: 1, occult: 1, tunnels: 1, roof: 1, attic: 1, glass: 1, out: 1, street: 1, gatel: 1, gater: 1 }, HOTJ = {};
  Object.keys(R3D).forEach(function (r) {
    fetch(A + r + '-hot.json?v=' + HOTV).then(function (x) { return x.json(); }).then(function (j) {
      HOTJ[r] = j; if (j.lights) LIGHTS[r] = j.lights.map(function (l) { return [l[0], l[1], l[2], l[3], l[4], null, true]; });
    }).catch(function () {});
  });
  function hotTaps(L, room, defs, after) {
    function place(j) {
      if (after) after(j);
      Object.keys(j.faces || {}).forEach(function (face) {
        var f = j.faces[face];
        Object.keys(defs).forEach(function (k) { var bx = f[k]; if (!bx) return; var b = tap(L, face, defs[k][0], bx[0], bx[1], bx[2], bx[3], defs[k][1]); if (defs[k][2]) { b.classList.add('rm-exit'); b.dataset.exit = defs[k][2]; } });
      });
    }
    if (HOTJ[room]) place(HOTJ[room]);
    else fetch(A + room + '-hot.json?v=' + HOTV).then(function (x) { return x.json(); }).then(function (j) { HOTJ[room] = j; if (cur === room) place(j); }).catch(function () {});
  }
  function T3(L, key, label, fn, exit) { var d = {}; d[key] = [label, fn, exit]; hotTaps(L, cur, d); }   // exit: words for a brass sign on a way out
  function B(face, key, def) { var j = HOTJ[cur]; var b = j && j.faces && j.faces[face] && j.faces[face][key]; return b || def; }
  /* ---------- the seasons outside (17 Dec 2026, Marie): the outdoor rooms have pictures for each season, rendered in Blender
     (PEC_SEASON in tools/room3d.py). Snow when Boston has snow on the ground (Open-Meteo snow depth, sky.js); otherwise leaves by the
     date: bare from mid-November to late April, bright green in spring, full in summer, turning in October. A room or face without a
     picture for the season keeps its usual one. ---------- */
  var ALLF = ['front', 'right', 'back', 'left', 'floor', 'ceiling'], LEAFY = ['front', 'right', 'left', 'ceiling', 'floor'], GTREES = ['front', 'left', 'right', 'ceiling'];
  var SEASONS = {"gatel": {"autumn": ["back", "ceiling", "floor", "front", "left", "right"], "snow": ["back", "ceiling", "floor", "front", "left", "right"], "spring": ["back", "ceiling", "floor", "front", "left", "right"], "summer": ["back", "ceiling", "floor", "front", "left", "right"]}, "gater": {"snow": ["back", "ceiling", "floor", "front", "left", "right"]}, "glass": {"snow": ["back", "ceiling", "floor", "front", "left", "right"]}, "out": {"autumn": ["back", "ceiling", "floor", "front", "left", "right"], "bare": ["back", "ceiling", "floor", "front", "left", "right"], "snow": ["back", "ceiling", "floor", "front", "left", "right"], "spring": ["back", "ceiling", "floor", "front", "left", "right"], "summer": ["back", "ceiling", "floor", "front", "left", "right"]}, "roof": {"snow": ["back", "ceiling", "floor", "front", "left", "right"]}, "street": {"snow": ["back", "ceiling", "floor", "front", "left", "right"]}};   // written by tools/seasons_manifest.py
  function faceFile(name, n) {
    var S = window.PecSky, v = S && S.groundNow ? S.groundNow() : '', set = SEASONS[name];
    if (set && v && set[v] && set[v].indexOf(n) >= 0) return name + '_' + v + '-' + n;
    return name + '-' + n;
  }
  /* the rooms rebuilt in real 3D (29 Dec 2026, Marie: "everything that's been done to be visible to anyone who has access"): their doors open onto the one-house page,
     lab/house.html, for everybody. IN3D is the `open` rooms of assets/house3d/house.json (a test compares them). The picture rooms' code below stays until the whole
     house is rebuilt: the tests of what hasn't been moved use it (pec-old-rooms), and nothing on the site leads there. FROM3D: which door you come in by. */
  var IN3D = { hall: 1, music: 1, library: 1, map: 1, land: 1, bath: 1, wing: 1 };
  var FROM3D = { hall: { kitchen: 'baize', lab: 'cellar', out: 'frontdoor' }, library: { parlor: 'swing' }, land: { attic: 'ladder', penelope: 'penny', study: 'study' } };
  function in3d(name) { return IN3D[name] === 1 && ls('pec-old-rooms') !== '1'; }
  function url3d(name) { var f = FROM3D[name] && FROM3D[name][cur || 'study']; return 'lab/house.html?room=' + name + (f ? '&from=' + f : ''); }
  /* Out leads through the room's own door to the room next to it, not to the study from everywhere (Marie, 29 Dec: "That makes no sense"). The landing's leads to the study, the study's out of the house. */
  var OUTTO = { hall: 'land', music: 'hall', map: 'hall', library: 'hall', kitchen: 'hall', lab: 'hall', society: 'hall', out: 'hall', bath: 'land', wing: 'land', attic: 'land', penelope: 'land', beyond: 'land', parlor: 'library', occult: 'library',
    astro: 'parlor', private: 'society', roof: 'attic', glass: 'kitchen', tunnels: 'lab', street: 'out', gatel: 'street', gater: 'street', refuge: 'hall', refuge1871: 'beyond', street1871: 'refuge1871', celkitchen: 'street1871' };
  var OUTSAY = { hall: 'the hall', land: 'the landing', library: 'the library', society: 'the Society room', parlor: 'the séance parlor', attic: 'the attic', kitchen: 'the kitchen', lab: 'the laboratory', out: 'the yard', street: 'the street', beyond: 'the clearing', refuge1871: 'the office', street1871: 'the street' };
  function leaveRoom() { var to = OUTTO[cur]; if (!to || !mayEnter(to)) { out(); return; } closeFrame(); creak(); go(to, 'door'); }
  function build(name) {
    if (in3d(name)) { location.href = url3d(name); return; }
    if (R3D[name] && !HOTJ[name]) {
      var v = visit;
      fetch(A + name + '-hot.json?v=' + HOTV).then(function (x) { return x.json(); }).then(function (j) { HOTJ[name] = j; if (j.lights) LIGHTS[name] = j.lights.map(function (l) { return [l[0], l[1], l[2], l[3], l[4], null, true]; }); if (v === visit) build(name); })
        .catch(function () { HOTJ[name] = { faces: {} }; if (v === visit) build(name); });
      return;
    }
    var h = H(); clear(); var L = layers();
    ['front', 'right', 'back', 'left'].forEach(function (n) { L[n].innerHTML = '<img class="h-gwall" alt="" src="' + A + faceFile(name, n) + '.webp?v=61">'; });
    // floor and ceiling in 64 tiles, like the house's own: a browser drops a whole flat surface that crosses the eye
    ['floor', 'ceiling'].forEach(function (n) {
      for (var i = 0; i < 64; i++) { var t = el('span', 'h-tile', L[n]), cx = i % 8, cy = Math.floor(i / 8);
        t.style.left = (cx * 100 / 8) + '%'; t.style.top = (cy * 100 / 8) + '%';
        t.style.backgroundImage = 'url(' + A + faceFile(name, n) + '.webp?v=61)'; t.style.backgroundPosition = (cx / 7 * 100) + '% ' + (cy / 7 * 100) + '%'; }
    });
    h.stage.classList.add('rm-' + name); h.guest(true); cur = name; window.dispatchEvent(new CustomEvent('pec-room', { detail: NAMES[name] }));
    if (window.PeculiariumAtmos) window.PeculiariumAtmos.set(name, h.stage);
    wireSet(); if (h.roomTone) h.roomTone(name === 'hall' || name === 'kitchen'); outdoors(name === 'glass' || name === 'roof' || name === 'out' || name === 'street' || name === 'gatel' || name === 'gater' || name === 'beyond'); scape(name);
    bar = el('div', 'soc-gbar rm-bar', h.stage, '<span class="soc-r-plate">' + esc(NAMES[name]) + '</span><button type="button" class="soc-btn rm-study">Back to ' + (OUTTO[name] ? OUTSAY[OUTTO[name]] : 'the study') + '</button>');
    bar.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    if (unreleased(name) && (curator() || tester())) { var bt = el('button', 'soc-btn rm-beta', null, 'Not released yet'); bt.type = 'button'; bar.insertBefore(bt, bar.querySelector('.rm-study')); bt.addEventListener('click', function () { betaNote(name); }); }
    bar.querySelector('.rm-study').addEventListener('click', leaveRoom);
    if (ls('pec-curator') === '1') { var kb = el('button', 'soc-btn rm-keys', null, '<span aria-hidden="true">\u{1F5DD}\uFE0E</span> My keys'); kb.type = 'button'; bar.insertBefore(kb, bar.querySelector('.rm-study')); kb.addEventListener('click', keyRing); }
    ({ refuge1871: refuge1871, refuge: refugeNow, street1871: street1871, celkitchen: celkitchen, hall: hall, parlor: parlor, lab: lab, out: outside, street: street, gatel: gateL, gater: gateR, occult: occult, roof: roof, land: landing, music: music, map: maps, attic: attic, tunnels: tunnels, kitchen: kitchen, bath: bath, library: library, society: society, private: privateRooms, glass: glasshouse, wing: wing, penelope: penelope, astro: astro, beyond: beyond })[name](L);
    organHere(L, name);
    lightsFor(name, L); daylightFor(name, L);
    keepingHere(L, name);   // after the lamps, so it finds their buttons
    var k = 'pec-rm-seen-' + name, kb2 = 'pec-beta-told-' + name, hello = !ls(k) && function () { say(FIRST[name]); };
    if (hello) ls(k, '1');
    if (unreleased(name) && tester() && !ls(kb2)) { ls(kb2, '1'); setTimeout(function () { if (cur === name) betaNote(name, hello); }, 700); }
    else if (hello) setTimeout(hello, 900);
  }
  var FIRST = {
    beyond: 'Snow. Pine. The stars are right, which is the strange part. Mind the open grave, and don’t ring the bell.',
    refuge1871: 'A coal vault. Mine, for now. The cot is mine, the crates are mine, the lease is in order. Don’t read the signature.',
    refuge: 'My office. You’ll find no plaque. The light comes down through the pavement; the people on the pavement don’t know that.',
    street1871: 'Snow on the setts and gas in the lamps. Nobody here has heard of me yet. Number 13 has its light on.',
    celkitchen: 'Somebody’s been cooking. Somebody’s always cooking in here. Sit by the fire; she won’t mind. She’ll have known you were coming.',
    astro: 'Great-Aunt Celandine’s room. Don’t touch the charts. Don’t sit in the chair. And if the shawl moves, it was the draught. There is no draught.',
    roof: 'The widow’s walk. That’s the whole North End, and the harbour, and the hill. Mind the rail; the last lodger who leaned on it is in Copp’s Hill.',
    hall: 'The hall. Wipe your feet. The library’s on your left, with the séance parlor beyond it; the cellar’s beside the stairs, and the cups are behind you.',
    parlor: 'The parlor. Sit, if you like. Atticus will want to use the board; let him.',
    lab: 'Mind the step. This is where the work gets done. The Subject is on the slab, as far as he’s got.',
    out: 'Fresh air. Don’t get used to it. That’s us behind you: Pickman House, rooms to let. The path goes out to the street, if you want to stretch your legs.',
    street: 'The street. Left, up the hill; right, down it. Neither goes far tonight.',
    gatel: 'Copp’s Hill. They lock it at dusk. The dead don’t mind.',
    gater: 'Commercial Wharf. Keep your hand on your purse and your eyes off the water.',
    occult: 'You found the way in. Mind the chalk. Don’t step over the line unless you mean it.',
    land: 'The landing. The study, the Lodger Wing, the stairs, and the ladder to the attic. The red door is Penelope’s.',
    wing: 'The Lodger Wing. A room for every lodger, and a few still being aired for whoever comes next.',
    penelope: 'Penelope’s room. Mind the papers. Everything on that wall is evidence, she says, of something.',
    music: 'The music room. Atticus plays the piano. Nobody asked him to.',
    map: 'The map room. The season’s route, pinned as we go.',
    attic: 'The attic. Where seasons go when they’re over. Mind your head on the beams.',
    tunnels: 'His tunnels. He’ll pretend he doesn’t mind you being here.',
    kitchen: 'The kitchen. Warmest room in the house. Vesalius knows it; that’s him on the range.',
    bath: 'The bathroom. Hot water, if the geyser’s in a good mood. Read rule one again.',
    library: 'The library. Everything we know, and a shelf of things we wish we didn’t. The séance parlor is through the bookcase at the back, on the left.',
    society: 'You found it. The Lantern & Lancet meets here. Sit anywhere except the head of the table.',
    private: 'My rooms. You weren’t here. Nobody is ever here.',
    glass: 'The glasshouse. Half of these will heal you and half will kill you, and two of them are the same plant.'
  };
  function out(quiet) {
    var h = H(); if (!h || !cur) return;
    clear(); cur = null; wireSet(); outdoors(false); if (h.roomTone) h.roomTone(true);
    if (window.PeculiariumAtmos) window.PeculiariumAtmos.set('study', h.stage);
    if (!quiet) { h.guest(false); h.turn(180); }
  }
  window.addEventListener('pec-house-leave', function () { wireOff(); if (cur) out(true); });

  /* ---------- the séance table page, inside the house ---------- */
  function openFrame(src, title) {
    closeFrame(); var h = H();
    frame = el('div', 'rm-frame', h.stage, '<div class="rm-frame-card"><button type="button" class="rm-x" aria-label="Close">&times;</button><iframe title="' + esc(title) + '" src="' + src + '"></iframe></div>');
    frame.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    frame.addEventListener('wheel', function (e) { e.stopPropagation(); }, { passive: true });
    frame.querySelector('.rm-x').addEventListener('click', closeFrame);
    requestAnimationFrame(function () { if (frame) frame.classList.add('on'); });
  }
  function closeFrame() { if (frame) { frame.remove(); frame = null; } }
  function card(html) {
    closeFrame(); var h = H();
    frame = el('div', 'rm-frame rm-paper', h.stage, '<div class="rm-frame-card rm-note"><button type="button" class="rm-x" aria-label="Close">&times;</button>' + html + '</div>');
    frame.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    frame.addEventListener('click', function (e) { if (e.target === frame) closeFrame(); });
    frame.querySelector('.rm-x').addEventListener('click', closeFrame);
    requestAnimationFrame(function () { if (frame) frame.classList.add('on'); });
    return frame;
  }

  /* ---------- Petunia's keys (Marie's devices only, 11 Dec): every door in the house, on one ring ---------- */
  var KEYS = [['out', 'The front door', '#c49a48'], ['street', 'The front gate, to the street', '#3a3a40'], ['gatel', 'Up the hill, to the burying ground gates', '#3a3a40'], ['copps', 'Copp’s Hill burying ground', '#6a7a5a'], ['gater', 'Down the hill, to the wharf', '#4a6a80'], ['hall', 'The hall', '#c49a48'], ['frontparlor', 'The front parlor', '#c49a48'], ['library', 'The library', '#b07a3a'], ['occult', 'Behind the chained case', '#5a2a6a'], ['astro', 'Celandine’s astrology room', '#2a3a6a'], ['beyond', 'Behind the linen cupboard', '#c8d4e8'], ['parlor', 'The séance parlor', '#b07a3a'],
    ['music', 'The music room', '#c49a48'], ['map', 'The map room', '#c49a48'], ['kitchen', 'The kitchen', '#8a8a90'], ['glass', 'The glasshouse', '#6a9a70'],
    ['land', 'The landing', '#c49a48'], ['bath', 'The bathroom', '#8a8a90'], ['attic', 'The attic', '#7a6a5a'], ['roof', 'The roof', '#4a5a8a'], ['lab', 'The cellar: the laboratory', '#5a5a60'],
    ['tunnels', 'Atticus’s tunnels', '#4a4a50'], ['society', 'The Society room', '#a03040'], ['private', 'Petunia’s rooms', '#2a2a30'], ['mine', 'Marie’s room', '#8a5aa0'], ['max', 'Max’s room', '#5a2a6a'], ['cassidy', 'Cassidy’s room', '#a03040'], ['theatre', 'The theatre: a phantasmagoria', '#7a1a28'], ['room3d', 'Your room in 3D (test run)', '#8a5aa0'], ['sandbox', 'The sandbox (Claude’s experiments)', '#7a7a6a'], ['archive', 'The experiments archive', '#2c3d33'], ['petunia3d', 'Petunia in the round (private 3D test)', '#b8431a'], ['board', 'The board (behind the wardrobe)', '#a02020'], ['plan', 'The house plan, to scale', '#c49a48'], ['refuge', 'My office under Archway Street', '#6a5a4a'], ['refuge1871', 'The same office, 1871', '#6a5a4a'], ['street1871', 'The street, 1871', '#4a6a80'], ['celkitchen', 'Celandine’s kitchen, 1871', '#2a3a6a'], ['wing', 'The Lodger Wing', '#c49a48'],  ['penelope', 'Penelope’s room', '#9a2a2a']];
  // Copp's Hill is its own real-3D page and still being built: only Petunia's own devices have the key for now (Marie, 21 Dec 2026)
  function copps() { creak();
    // after hours the chain is still on, but somebody didn't snap the padlock shut (Marie, 22 Dec: let them feel they're getting away with it)
    say(coppsOpenHours() ? 'The gate’s open. Mind the slates.' : pick('sneak', ['Huh. The padlock’s hanging open. Somebody didn’t lock up properly. Quick, in you go.', 'The chain’s on, but the lock never clicked shut. Don’t tell the sexton.', 'Oops. Someone forgot to snap the padlock. Well. It would be rude not to.'])); setTimeout(function () { location.href = 'lab/copps-hill.html'; }, 2200); }
  /* the lodgers' rooms Marie has made ready: she owns the house and has their keys; everyone else can only knock, except the lodger, whose own
     door opens for them (Marie, 28 Dec) */
  var LODGERS = { max: 'Max', cassidy: 'Cassidy' };
  function lodger(id) { var So = window.PeculiariumSociety; if (!So || !So.peek || !curator()) return; creak(); fade(LODGERS[id] + '’s room…', function () { if (So.inRoom && So.inRoom()) So.closeRoom(); out(true); So.peek(id); }); }
  function keySVG(c) { return '<svg viewBox="0 0 64 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="' + c + '" stroke-width="4"/><circle cx="12" cy="12" r="3" fill="' + c + '"/><path d="M21 12h36v5h-5v-3h-4v4h-5v-4h-4" fill="none" stroke="' + c + '" stroke-width="4" stroke-linejoin="round"/></svg>'; }
  function keyRing() {
    var f = card('<h2 style="color:#2a1a10">My keys</h2><p class="rm-hand">Every door in the house, on one ring. Two of them are mine alone.</p><div class="rm-keyring">' +
      KEYS.map(function (k) { return '<button type="button" class="rm-key' + (k[0] === cur ? ' here' : '') + '" data-room="' + k[0] + '">' + keySVG(k[2]) + '<span>' + esc(k[1]) + '</span></button>'; }).join('') + '</div>');
    f.querySelectorAll('.rm-key').forEach(function (b) {
      b.addEventListener('click', function () {
        var r = b.getAttribute('data-room');
        for (var j = 0; j < 7; j++) (function (j) { setTimeout(function () { tone(2600 + Math.random() * 2600, .2, 'triangle', .035); }, j * 45 + Math.random() * 30); })(j);
        if (r === cur) { closeFrame(); return; }
        if (r === 'copps') { closeFrame(); copps(); return; }
        if (r === 'frontparlor') { closeFrame(); frontParlor(); return; }
        var LAB = { theatre: 'lab/theatre.html', room3d: 'lab/marie-room-3d.html', sandbox: 'lab/sandbox.html', archive: 'lab/archive.html', board: 'lab/board.html', petunia3d: 'lab/petunia-3d.html', plan: 'lab/house-plan.html' };   // the board on the ring too (Marie, 23 Dec)   // 22 Dec 2026 (Marie: add the second experiment room to the keys)
        if (LAB[r]) { closeFrame(); creak(); fade('…', function () { location.href = LAB[r]; }); return; }
        if (LODGERS[r]) { closeFrame(); lodger(r); return; }
        if (r === 'mine') {                                   // 16 Dec (Marie): her own guest room, the one with her name card in the Lodger Wing
          closeFrame(); var S2 = window.PeculiariumSociety;
          if (S2 && S2.hasRoom && S2.hasRoom()) { creak(); fade('Marie’s room…', function () { out(true); S2.enterRoom(); }); }
          else say('Marie’s room opens with her Society cup, and this device hasn’t got it. Sign in with the cup on this phone and the key will turn.');
          return;
        }
        closeFrame(); var So = window.PeculiariumSociety; fade(NAMES[r], function () { if (So && So.inRoom && So.inRoom()) So.closeRoom(); build(r); });
      });
    });
  }

  /* ================= THE HALL ================= */
  /* the house rules (16 Dec, Marie: "update the rules card to match the house rules elsewhere"): the first four are the ones in the
     tenancy agreement (games.js), word for word and in the same order; the rest are the long version on the card in the hall */
  var RULES = ['Rent is due Fridays, in coin or in curiosities.', 'No specimens in the bathtub.', 'Do not feed Vesalius, the cat, after midnight. He will tell you he hasn’t eaten. He has.',
    'Lights out at three. The house prefers it.',
    'The cellar opens to lodgers who have found five specimens, or have a hand in The Works, or belong to the Society. The cellar knows which.',
    'Gentlemen callers leave their hats in the hall. Ladies may keep theirs, and their hatpins.', 'Anything left on the slab overnight is considered donated.',
    'Keep the lid down. Whatever comes up the pipes, do not feed it.'];
  /* ================= THE HALL, built in 3D (16 Dec 2026: tools/room3d_hall.py) ================= */
  function hall(L) {
    var So = window.PeculiariumSociety, cups = [];
    hotTaps(L, 'hall', {
      frontdoor: ['The front door, out to the street', function () { creak(); go('out', 'door'); }],
      coats: ['The hall stand: a black coat, an opera cape and a tall hat', function () { say(pick('coat', ['My second-best coat. The best one is at the cleaner’s, for reasons.', 'The cape is for the opera, and for nights when I want to be looked at. Most nights.', 'Don’t touch the hat. There’s a hatpin in it, and the hatpin has opinions.'])); }],
      rules: ['The house rules, framed', function () { card('<h2>House rules</h2><ol class="rm-rules">' + RULES.map(function (r) { return '<li>' + esc(r) + '</li>'; }).join('') + '</ol><p class="rm-sig">P. Pickman, landlady</p>'); }],
      book: ['The visitors’ book, open on its stand', function () {
        var names = cups.map(function (c) { return c.label; });
        card('<h2>The visitors’ book</h2><p class="rm-hand">' + (names.length ? 'Signed in this season:</p><ul class="rm-book">' + names.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : 'No names yet. The ink’s fresh.</p>') +
          '<p class="rm-small">Members whose cups are on the shelf are listed here, the way they chose to be shown. Private cups stay private.</p>');
      }],
      umbrella: ['An umbrella stand, with a sword-stick in it', function () { say('Two umbrellas and a cane. The cane has a blade in it. This is Boston; it rains, and people follow you.'); }],
      musicdoor: ['The music room door', function () { creak(); go('music', 'door'); }],
      mapdoor: ['The map room door', function () { creak(); go('map', 'door'); }],
      // (Marie, 26 Dec) the front parlor, brought to the front of the house: its door is in the hall now
      parlordoor: ['The front parlor door', frontParlor],
      cupboard: ['The china cupboard', function () { say(pick('china', ['Every member’s cup comes down here when they’re not using it. The good china, and the Society.', 'Glass doors, so everyone can see who’s in the house.'])); }],
      plate: ['A brass plate: Lantern & Lancet', function (b) {
        if (So && So.hasRoom && So.hasRoom()) { tone(90, 1.4, 'sawtooth', .02, 60); fade('The cupboard swings out from the wall…', function () { build('society'); }); return; }
        b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); say('The plate is loose, and warm. Behind it, something clicks, and stops. Members only.');
      }],
      stairs: ['The stairs, up to the landing', function () { creak(); go('land', 'stairs'); }],
      cellar: ['The cellar door, beside the stairs', function (b) {
        var found = 0; try { found = Object.keys(JSON.parse(ls('pec-specimens') || '{}')).length; } catch (e) {}
        if (mayEnter('lab')) { creak(); go('lab', 'cellar'); return; }
        b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
        say('Locked. I let people down there once I know they can be trusted with specimens: five of them found, or a hand in The Works. You have ' + found + '.');
      }],
      baize: ['A green baize door to the kitchen', function () { creak(); go('kitchen', 'door'); }],
      libdoors: ['The double doors to the library, and the séance parlor beyond it', function () { creak(); go('library', 'door'); }],
      clock: ['A longcase clock', function () {
        chime(); var t = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: '2-digit' }).format(new Date());
        say(pick('clock', ['It says ' + t + '. It’s usually right, which is more than I can say for most clocks in this house.', t + '. Boston time. The house keeps Boston time even when it’s somewhere else.']));
      }],
      phone: ['A candlestick telephone', function () { ring(); say(pick('phone', ['Hello? … Nobody. There’s never anybody. There’s breathing, sometimes.', 'The exchange says the line was disconnected in 1919. It rings anyway.', 'Wrong number. They wanted the undertaker. Easy mistake on this street.'])); }],
      tube: ['A speaking tube, marked TUNNELS', function () {
        tone(1800, .6, 'sine', .03, 2200);
        say(pick('tube', ['You blow the whistle. A long way down, Atticus: “Is it supper?” It is not supper.', 'You blow the whistle. Nothing. Then, very faintly, dripping. Then something that might be humming.', 'You blow the whistle. “If that’s about the furnace,” says the tube, “I know.”']));
      }],
      lantern: ['The hall lantern', function () { say('Gas, with a glass box round it so the draught from the door doesn’t put it out. The draught has tried.'); }]
    }, function (j) {
      // the members' cups on the cupboard's three glass shelves
      var R = j.faces.right || {}, rows = [R.cups1, R.cups2, R.cups3].filter(Boolean);
      if (!rows.length || !So || !So.shelf) return;
      So.shelf().then(function (jj) {
        cups = (jj && jj.cups) || [];
        cups.slice(0, rows.length * 4).forEach(function (c, i) {
          var r = rows[Math.floor(i / 4)], w = (r[2] - r[0]) / 4, x = r[0] + (i % 4) * w, h = Math.min(r[3] - r[1], w * .9);
          var b = tap(L, 'right', 'A teacup marked ' + c.label, x + 2, r[3] - h, x + w - 2, r[3], function () { say('A cup marked ' + c.label + '. ' + pick('hcup', ['One of ours.', 'They come down for tea when the house is quiet.', 'Not yours, I suspect. Put it back.'])); });
          b.classList.add('rm-cup'); b.innerHTML = So.cup(c.pattern, '', c.rank, { alt: '' });
        });
      }).catch(function () {});
    });
  }
  function stairsUp() {
    var So = window.PeculiariumSociety;
    var c = card('<h2>The stairs</h2><p class="rm-small">Up to the landing.</p><div class="rm-btns"><button type="button" class="soc-btn" data-go="study">The study</button>' +
      (So && So.hasRoom && So.hasRoom() ? '<button type="button" class="soc-btn" data-go="room">Your room</button>' : '') + '</div>');
    c.querySelectorAll('[data-go]').forEach(function (b) {
      b.addEventListener('click', function () {
        closeFrame();
        if (b.dataset.go === 'room') fade('Up the stairs…', function () { out(true); So.enterRoom(); });
        else fade('Up the stairs…', function () { out(); });
      });
    });
  }

  /* ================= THE SÉANCE PARLOR ================= */
  // Celandine's astrology room (22 Dec 2026, Marie): built and open on Marie's devices; for visitors it stays 'not yet' until she chooses a day
  function astroOpen() { return mayEnter('astro'); }
  /* Behind the linen cupboard (22 Dec 2026, Marie: the snowy clearing with the family stones, 1871, "liminal space, back rooms",
     Westworld's many built worlds). tools/room3d_beyond.py. Open on Marie's devices; for visitors the cupboard still says not yet. */
  function bellRing(k) { [0, 380, 760].slice(0, k || 3).forEach(function (t, i) { setTimeout(function () { tone(1320 - i * 6, 1.6, 'sine', .03, 1300); tone(2640, .6, 'sine', .008); }, t); }); }
  function beyond(L) {
    ['front', 'right', 'left', 'back', 'ceiling'].forEach(function (f) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, null); });
    T3(L, 'cupboard', 'The back of the linen cupboard, open, the landing’s light beyond it', function () { creak(); fade('Back through the sheets…', function () { go('land', 'door'); }); });
    T3(L, 'stones', 'The Pickman family stones', function () { say(pick('bst', ['Abel and Hannah, my great-grandparents. Thomas, lost at sea, whose stone stands over nobody. The infant has no name; that was usual, and it still isn’t right.', 'Family stones, in a field that isn’t on any map of Boston. I asked my mother once where this was. She said “behind the linen”, and went on folding.', 'Slate for the men, marble for Hannah. She paid for her own.'])); });
    T3(L, 'celandine', 'Celandine’s stone, and her grave, dug and empty', function () { say(pick('bcel', ['CELANDINE PICKMAN, 1806 to 1871. NOT HERE. She had that cut herself, the summer before. The grave’s been open since the thaw of 1872.', 'The coffin is empty and the lid is lying in the snow. I am a woman of science, and I would like it noted that I did not do this.', 'Not here. Then where? She leaves notes on the bathroom mirror, signed C. Make of that what you will. I make condensation of it.'])); });
    T3(L, 'bell', 'A safety bell on a post, its cord running down into the empty grave', function () { bellRing(3); say(pick('bbell', ['A safety bell. In case the buried wake up. Hers rings now and then, and nothing is pulling the cord.', 'That’s the bell you hear from the landing, very far off. Don’t ring it again. Something might answer.', 'Celandine insisted on one. “In case,” she said. In case of what, Aunt? She only smiled.'])); });
    T3(L, 'lost', 'Things lost from the house, half sunk in the snow', function () { say(pick('blost', ['A willow-pattern cup from the kitchen. A spoon. A key nobody could find. Somebody’s pearl earring. Everything the house loses ends up out here, eventually.', 'A specimen jar, empty, its label gone. I know which one. I’m not telling.', 'A goose feather, from the kitchen spread. The Lodger Below gets the food; this field gets everything else.'])); });
    T3(L, 'door1871', 'A door standing on its own in the snow, numbered 1871, light under it', function () { creak();
      if (mayEnter('refuge1871')) { fade('The winter of 1871…', function () { go('refuge1871', 'wayback'); }); return; }   // 22 Dec (Marie): open on her devices, a draft
      say(pick('b1871', ['The door opens on the landing, but the gas is lit and the paper is the old paper. It’s the winter of 1871. Celandine is alive in there. Not yet; when it opens, you’ll know.', 'Listen at it. A clock, a kettle, and her voice, reading dates aloud. It is not locked. It simply doesn’t open for me.', 'Same house, built another way. As if somebody tried it once before and kept the drawings.'])); });
    T3(L, 'prints', 'Footprints in the snow, going in between the pines', function () { say(pick('bprint', ['Footprints. Not mine, not Atticus’s. They go in between the pines and stop where the trees close. I have never followed them.', 'Somebody walks in from somewhere else and walks back. The snow says they come often.', 'Another way out of this field. It isn’t ours. When it’s time, I expect it will say whose it is.'])); });
    if (Math.random() < .5) setTimeout(function () { if (cur === 'beyond') { bellRing(2); say('The bell. Nothing pulled it.'); } }, 6000 + Math.random() * 9000);
  }
  /* Celandine's kitchen, 1871 (22 Dec 2026, Marie: a draft; her house before it was Petunia's: older conventions, exposed wood and brick,
     a cottage version of Petunia's, herbs and roots and stew pots instead of flasks). tools/room3d_celkitchen.py. Through the 1871 door. */
  /* Petunia's refuge office under Archway Street, and the street, winter 1871 (24 Dec 2026, Marie). tools/room3d_refuge.py and
     room3d_street1871.py. The office is Celandine's (Marie): the lease is signed only "C.", and Petunia won't say whose initial it is.
     The clearing's 1871 door opens into the 1871 office; up the coal-hole steps to the street; across to number 13 and Celandine's
     kitchen. Today's office is on Marie's key ring until the tunnel walk reaches it. All three are UNRELEASED. */
  function refugeCommon(L, now) {
    T3(L, 'vaultlights', 'Glass set in the pavement overhead', function () { say(now ? pick('rvl', ['Vault lights. Thirty-five lenses, eleven cracked, one replaced in 1937 by a man who never asked what was down here.', 'At night my lamp lights them from below. People step round the glow. Nobody ever looks down twice.']) : pick('rvl', ['Glass in the pavement, to light a coal vault. Feet go over it all day. Nobody looks down.', 'Every shadow that crosses those is somebody who doesn’t know I’m here. I find that restful.'])); });
    T3(L, 'arch', now ? 'The arch in the back wall, open, a lamp far off down the tunnel' : 'A bricked-up arch in the back wall, one brick loose', function () {
      if (now) { say('The old tunnel. It goes under the street toward the wharves, and from there to places I won’t list. Not open yet; Atticus is still clearing his end.'); return; }
      noise(.25, 500, .02); say(pick('rarch', ['One brick is loose. Behind it, cold air that smells of the harbour. The coal men bricked this up. I have unbricked one brick. So far.', 'Older than the vault. Older than the street, I think. I’ve put my ear to it at night. Something down there breathes in, and doesn’t breathe out for a very long time.'])); });
    T3(L, 'crates', 'Crates of salvaged work', function () { say(now ? 'The crates I carried down in 1871. I never unpacked them. I know what’s in every one.' : pick('rcr', ['Everything I could carry out of my labs before they found the body. Notes, jars, my good knives. Not my books. They kept my books.', 'Four crates. Seventeen years of work. I counted twice.'])); });
    T3(L, 'table', now ? 'Two work tables, a newer top laid over the old' : 'Her work table', function () { say(now ? 'I put the new top on in 1922 and kept the old one underneath. It has my uncle’s blood in the grain. It seemed wasteful to throw it out.' : 'A kitchen table from a sale in Fleet Street. It doesn’t wobble. I made sure of that with a folded page of my father’s will.'); });
    T3(L, 'instruments', 'Bottles, a microscope, papers', function () { say(pick('rins', ['My bloodline formula, attempt thirty-one. Don’t sniff it.', 'The microscope is Zeiss. I sold my mother’s pearls for it, which she would have hated, which helped.'])); });
    T3(L, 'lamp', now ? 'A green-shaded electric lamp' : 'An oil lamp', function () { say(now ? 'Wired in 1911. The wiring is original. I would ask you not to touch the wall.' : 'One lamp, turned low. Light carries up through the glass at night.'); });
    T3(L, 'stove', now ? 'A small iron stove, lit' : 'A small iron stove, cold', function () { say(now ? 'Lit. I can afford to be noticed now.' : 'Cold. Smoke from a coal hole makes people curious. I keep my gloves on and my temper warm.'); });
    T3(L, 'lease', 'The lease, pinned to the wall', function () { say(pick('rlease', ['A lease for one coal vault, for a term of years I will describe as generous. Signed by the owner’s agent. Countersigned C.', 'C. A common initial. Many people have it. I won’t be taking questions.', 'I drove a very hard bargain with that agent. That is the version I tell, and I tell it well.'])); });
    T3(L, 'coal', 'A heap of coal', function () { say(now ? pick('rcoal', ['Coal. What’s left of it. I keep a little for the look of the thing.', 'House coal, 1871 vintage. It still burns. So do I, on the right evening.']) : pick('rcoal', ['Coal. The merchant still delivers, every second Tuesday, to a cellar he thinks is empty.', 'The shovel came with the vault. The coal came with the merchant. I came with the lease.'])); });
    T3(L, 'cot', now ? 'The old cot, folded against the wall' : 'A cot in the corner, her black dress folded at the foot', function () { say(now ? 'I slept on that for two winters. I kept it, the way you keep a scar.' : 'I don’t sleep much. When I do, I sleep here, with the knife under the pillow and the lamp lit.'); });
  }
  function refuge1871(L) {
    refugeCommon(L, false);
    T3(L, 'steps', 'Steps up to the coal hole and the street', function () { creak(); fade('Up into the snow…', function () { go('street1871', 'coalhole'); }); }, 'Up to the street');
    T3(L, 'wayback', 'The door you came in by', function () { creak(); fade('Back into the snow…', function () { go('beyond', 'door1871'); }); }, 'Back to the clearing');
  }
  function refugeNow(L) {
    refugeCommon(L, true);
    T3(L, 'chaise', 'A velvet chaise where the cot was', function () { say('Upholstered in 1889 and again in 1952. The velvet is the same colour both times. I am consistent.'); });
    T3(L, 'cabinets', 'Tall filing cabinets', function () { say(pick('rcab', ['A hundred and fifty years of notes, filed by organ.', 'The bottom drawer is labelled MISCELLANEOUS. Atticus is in it.'])); });
    T3(L, 'steps', 'Steps up to Archway Street', function () { say('Archway Street. Not today; it’s full of people taking pictures of the glass.'); });
    T3(L, 'wayback', 'The door back to the house', function () { creak(); fade('Back to the house…', function () { go('hall', 'door'); }); }, 'Back to the house');
  }
  function street1871(L) {
    ['front', 'right', 'left', 'back', 'ceiling'].forEach(function (f) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, f === 'front' ? [20, 10, 9] : null); });
    T3(L, 'coalhole', 'The coal hole you came up through, the hatch propped open', function () { creak(); fade('Down the coal hole…', function () { go('refuge1871', 'steps'); }); }, 'Down to the office');
    T3(L, 'door13', 'The front door of number 13, a light in the fanlight', function () { creak(); fade('In from the cold…', function () { go('celkitchen', 'door'); }); }, 'In to Celandine’s');
    T3(L, 'house', 'Number 13', function () { say(pick('s13', ['Number 13. It isn’t mine yet. It belongs to a woman who leaves her light on for anyone.', 'The step is swept. She sweeps it herself, in the mornings, and nods to everyone, and everyone nods back a little too quickly.'])); });
    T3(L, 'vaultlights', 'Vault lights in the pavement, glowing faintly', function () { say('There’s a lamp burning down there. Nobody on this street has ever wondered why.'); });
    T3(L, 'warehouse', 'A warehouse, shut for the night', function () { say('A chandler’s warehouse. The coal vault under it isn’t on his books.'); });
    T3(L, 'across', 'The houses across the street', function () { say('Gas in the front parlours, oil in the back. Somebody is practising a hymn, badly.'); });
    T3(L, 'towharves', 'Down toward the wharves', function () { say('The wharves are that way. Not tonight.'); });
    T3(L, 'tohill', 'Up toward the hill', function () { say('The hill and the burying ground. The gate’s chained, in 1871 as in any year.'); });
  }
  function celkitchen(L) {
    T3(L, 'door', 'The door to the hall, and out to the street', function () { creak(); fade('Out into the snow…', function () { go('street1871', 'door13'); }); }, 'Out to the street');
    T3(L, 'hearth', 'The great brick hearth', function () { say(pick('ckh', ['She kept the open hearth when every house on the street put in a range. Ranges don’t talk back, she said. This one does.', 'The bake oven’s still warm. Bread on Thursdays, and something on Fridays that isn’t bread.'])); });
    T3(L, 'fire', 'The fire', function () { tone(70, 1.4, 'sine', .03, 50); say('Apple wood. She burns apple wood and nothing else, and the whole street knows when Miss Celandine has her fire in.'); });
    T3(L, 'pot', 'The stew pot on the crane', function () { say(pick('ckp', ['Barley, mutton, leeks, and a bundle of something tied in muslin that she fishes out before anyone eats. Don’t ask. It’s good for you.', 'Swing the crane out to stir it, never lean over the fire. She’ll say it three times and then let you learn.'])); });
    T3(L, 'kettle', 'A copper kettle on the hob', function () { say('Always just short of the boil. Tea’s the first thing she offers, and the last thing she’d let you leave without.'); });
    T3(L, 'mantel', 'The mantel shelf, bunches drying under it', function () { say('Yarrow, tansy, feverfew, rue. And the one at the end, which isn’t for tea, and which she’d rather you didn’t touch.'); });
    T3(L, 'settle', 'A high-backed settle by the fire, a shawl, a basket of herbs', function () { say(pick('cks', ['Her seat. The shawl is still warm. The basket’s from the morning: she walks to the Common before light, while the dew’s on.', 'Sit. The settle keeps the draught off your back. Petunia used to fall asleep here as a child, when she was allowed to visit. She was not often allowed.'])); });
    T3(L, 'dresser', 'The dresser: crocks, stoneware and pewter', function () { say('Lard, honey, salt, goose grease, and a crock marked DON’T in her hand. Every jar on this dresser is food. Every jar on the other wall is not.'); });
    T3(L, 'jars', 'The jar wall: tinctures in brown and green glass, labelled by hand', function () { say(pick('ckj', ['Tinctures, steeped in brandy. Valerian, motherwort, skullcap, black cohosh, and a dozen with labels in a script that isn’t English.', 'Her labels say what it is, what it’s for, and who it’s for. Some just have a name. Some of the names are family.', 'Petunia keeps bottles. Her aunt keeps jars. Same shelves, a hundred years apart; one of them will tell you she learned nothing here.'])); });
    T3(L, 'table', 'The long scrubbed table', function () { say('Scrubbed white with sand every morning. Herbs at this end, bread at that end, and never the two shall meet.'); });
    T3(L, 'mortar', 'A marble mortar and pestle', function () { tone(420, .2, 'triangle', .02); say('She grinds with the left hand and stirs with the right, and she won’t say why. Petunia does the same. She doesn’t know she does.'); });
    T3(L, 'roots', 'Roots on the board, earth still on them, a knife', function () { say(pick('ckr', ['Burdock, angelica, a twist of mandrake that came off a ship from Lisbon. The knife is for the burdock.', 'Dug this morning, out past the Neck. Roots tell you more than leaves do, she says. They’ve been underground.'])); });
    T3(L, 'rosehips', 'A bowl of rosehips', function () { say('For the winter. A spoonful of the syrup and you won’t catch what’s going round. She makes enough for half the North End and charges none of them.'); });
    T3(L, 'receipts', 'Her receipt book, open', function () { say(pick('ckb', ['Receipts, in her hand: for soup, for a cough, for a fever, for a broken heart. The pages near the back are in a cipher. Petunia cracked it at fourteen and pretends she didn’t.', 'Today’s page: “For one who will not sleep. Lavender, hops, and a door left open.”'])); });
    T3(L, 'lamp', 'An oil lamp on the table', function () { say('Whale oil. The gas is in, all down the street. She won’t have it in the house. “It burns blue and it lies.”'); });
    T3(L, 'window', 'The window, herbs on the sill', function () { say('Rosemary, thyme, and a pot of something with a black leaf she only waters at night.'); });
    T3(L, 'bench', 'A bench along the table', function () { say('Sit. Nobody leaves this kitchen without eating something. Nobody.'); });
    T3(L, 'sink', 'The soapstone sink and the pump', function () { say('The pump comes up from a well under the house. The water tastes of iron and of something else. She says the something else is good for you.'); });
    T3(L, 'lodger', 'By the drain under the sink: a dish of scraps, and a tag in her hand', function () { noise(.3, 600, .02); say(pick('ckl', ['A dish of scraps by the drain, and a tag: For Him Below. Mind your manners. — C.', 'The dish is licked clean every morning. She puts it down at night, says good night to the drain, and means it.', 'Something under the house has been fed here every night for forty years. It has never once taken the cat. It has, once, brought her back a ring she lost.', 'The bell over the door rings once, from below. She picks up the dish and says, “Coming, my dear.” Nobody has painted over her name on the plaque yet.'])); });
    T3(L, 'pans', 'Copper pans on the rail', function () { tone(1240, .6, 'sine', .015); say('Polished every Saturday. You can see the fire in them from across the room. That’s the point.'); });
    T3(L, 'cupboard', 'A corner cupboard', function () { say('Linen, candles, a mourning brooch, and a child’s drawing of a woman with a red hat. It is signed P.'); });
    T3(L, 'besom', 'A besom by the door', function () { say('For the floor. Only for the floor. Whatever you’ve heard.'); });
    T3(L, 'rug', 'A rag rug before the hearth', function () { say('Braided from old dresses. There’s a stripe of Delphine’s wedding silk in it, down near the edge, where you step.'); });
  }
  function astro(L) {
    var aw = B('front', 'window', null); if (aw) skyAt(L, 'front', aw[0], aw[1], aw[2], aw[3], [24, 12, 12]);   // the real sky through her window
    var ae = B('right', 'window_e', null); if (ae) skyAt(L, 'right', ae[0], ae[1], ae[2], ae[3], [24, 12, 12]);   // and through the east window (27 Dec): the only one in the house that gets the morning sun
    T3(L, 'window_e', 'The east window, where things rise', function () { say('The east window. Everything that rises, rises there: the sun, the moon, and whatever sign is coming up over the harbour at the hour you were born.'); });
    T3(L, 'door', 'The door back to the séance parlor', function () { creak(); go('parlor', 'door'); });
    T3(L, 'telescope', 'Celandine’s brass telescope, aimed out of the window', function () { var P = window.PecSky; say(pick('atel', ['Her telescope. Tonight it shows ' + (P && P.moonPhaseName ? P.moonPhaseName() : 'the moon') + ', and whatever else is up over Boston. She logged every clear night for forty years.', 'Look through it and the planets are where the sky says, not where the family wants them. That’s the whole quarrel, in one brass tube.', 'Aimed at the gap between the Old North steeple and the chimney pots. She said it was the only honest bit of sky in the North End.'])); });
    T3(L, 'window', 'The window, onto tonight’s sky', function () { say('The real sky over Boston, tonight. Celandine sat up for it every clear night of her life, and a few since.'); });
    T3(L, 'desk', 'Celandine’s desk: the ephemeris open, a date circled in red', function () { say(pick('adesk', ['Her ephemeris: where every planet will be, night by night, for fifty years. One date is circled in red. Count the days. — C.', 'An astrolabe, a quill, a candle she lights herself. Petunia says it’s a draught. It is not a draught.', 'The circled date. When the planets stand in a row, the back of the linen cupboard stops being the back of the linen cupboard.'])); });
    T3(L, 'chart0', 'A star chart, pinned', function () { say('Her own chart of the winter sky, every star pricked through with a pin so she could hold it up to a candle.'); });
    T3(L, 'chart1', 'A star chart, pinned', function () { say('The summer sky, with the planets drawn in where they stood on the day she was born. And on the day she died. She drew that one first.'); });
    T3(L, 'chart2', 'A star chart, pinned', function () { say('A chart of a sky that isn’t ours. The constellations have no names, only initials. Some of them are family.'); });
    T3(L, 'chair', 'Her chair, a lavender shawl over the back', function () { say('Her shawl. It is always a little warm. Nobody sits in that chair, and nobody needs to be told.'); });
    T3(L, 'armillary', 'An armillary sphere', function () { tone(880, .4, 'sine', .02, 660); say('The heavens in brass rings, the earth in the middle where the Church wanted it. Celandine kept it for the look of the thing; her sums went round the sun.'); });
    T3(L, 'chest', 'A plan chest of star charts', function () { say(pick('achest', ['Five drawers of charts: one for every member of the family, cast at birth. Mine is in the bottom drawer. I have read it. I disagree with it.', 'Atticus’s chart is in here twice. The second one has a later date. Nobody will explain that.'])); });
    T3(L, 'wheel', 'A horoscope wheel, framed', function () { say('The twelve houses. Celandine set the house’s own chart the night it was built. It says “a house of many returns”. Atticus laughed for a week.'); });
    T3(L, 'meteorites', 'A shelf of meteorites', function () { say(pick('amet', ['Stones that fell out of the sky. She bought them from sailors and believed every story they told. Hold one: they’re heavier than they should be.', 'Iron from somewhere that isn’t here. Petunia uses the small one as a paperweight, and is sorry she told you.'])); });
  }
  function parlor(L) {
    // front: the table, the spirit board, two candles
    img(L, 'front', 'parlor-board.png?v=3d2', ...B('front', 'a-board', [292, 488, 532, 588]), 'rm-board');
    tap(L, 'front', 'The spirit board on the table. Tap to sit down.', ...B('front', 'table', [200, 470, 624, 610]), function () { openFrame('seance.html?embed=1', 'The séance table'); });
    tap(L, 'front', 'A chair, pulled up to the table', ...B('front', 'chair1', [96, 370, 206, 780]), function () { say('Atticus’s chair. He sits on the edge of it.'); });
    tap(L, 'front', 'A chair, pulled up to the table', ...B('front', 'chair2', [618, 370, 728, 780]), function () { say('Mine. The cushion’s flat on one side; I lean toward the board.'); });
    // right: the veiled portrait, the necrophone
    tap(L, 'right', 'A portrait under a black veil', ...B('right', 'veil', [70, 120, 310, 470]), function () { say(pick('veil', ['Leave the veil where it is.', 'Family. We don’t talk about her in the parlor. She can hear the parlor.', 'Not yet.'])); });
    tap(L, 'right', 'The necrophone: a cabinet with a brass horn. Tap to listen.', ...B('right', 'necro', [500, 360, 740, 780]), function () { openFrame('seance.html?embed=1#messages', 'The séance table'); });
    // back: the door to the hall, the drapes, the crystal ball
    tap(L, 'back', 'A door marked ASTROLOGY', ...B('back', 'astro', [316, 166, 508, 780]), function (b) { if (astroOpen()) { creak(); go('astro', 'door'); return; } b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); say(pick('astro', ['Locked. The astrology room isn’t ready. The way back to the library is the bookcase: it swings.', 'The astrology room. Great-Aunt Celandine’s charts, and her telescope. It opens when the planets say so, and they haven’t.', 'Locked. The key is on a chain round Celandine’s neck, and Celandine has been dead since 1871. She still won’t give it up.'])); });
    // the way out (21 Dec 2026, Marie got stuck): the 3D wall drew the library doors as a bookcase on hinges, so it says so, and it swings
    var lib = tap(L, 'back', 'The bookcase swings open: back to the library', ...B('back', 'libdoors', [578, 120, 806, 780]), function () { creak(); go('library', 'door'); });
    lib.classList.add('rm-exit'); lib.dataset.exit = 'To the library';
    // the crystal ball sits on its little table in the corner (it was set on the wrong wall, in mid-air)
    img(L, 'right', 'parlor-ball.png?v=3d1', ...B('right', 'a-ball', [758, 511, 824, 616]), 'rm-ball');
    // 16 Dec (Marie): more detail, shelves, artwork. tools/rooms_art13.py
    tap(L, 'front', 'A spirit photograph: a woman, and someone behind her', ...B('front', 'sp1', [40, 110, 230, 364]), function () { say(pick('sp1', ['William Mumler, Boston, 1862. He photographed Mary Todd Lincoln with Abraham’s hands on her shoulders. He was tried for fraud and acquitted.', 'Double exposure, the sceptics said. She paid five dollars for it, and she looked at it every day.'])); });
    tap(L, 'front', 'Another spirit photograph', ...B('front', 'sp2', [594, 110, 784, 364]), function () { say(pick('sp2', ['The extra is always a little blurred. The dead don’t sit still for the exposure.', 'I know who that is behind her. So does she. Neither of us will say.'])); });
    tap(L, 'right', 'A whatnot of séance things: a trumpet, a slate, a planchette, a bell jar of wax flowers, a skull', ...B('right', 'whatnot', [320, 140, 490, 790]), function () { say(pick('what', ['The trumpet floats round the table in the dark, and the voices come out of it. Luminous paint on the rim, so you can see it fly.', 'Slate writing: you hold the slate under the table and a message appears. The chalk is in a fingernail. Usually.', 'Wax flowers under glass, from a funeral in 1858. They’ve outlasted everyone at it.'])); });
    tap(L, 'back', 'A hair wreath in a shadow box: In Memory', ...B('back', 'wreath', [60, 200, 260, 410]), function () { say('A wreath made from the hair of everyone in the family who died that decade. You can see the different colours. The grey loops are Grandmother. The red ones I won’t talk about.'); });
    tap(L, 'left', 'Cabinet photographs of the departed', ...B('left', 'cab1', [40, 140, 236, 330]), function () { say(pick('pm', ['Post-mortem portraits. You sat for one photograph in your life, and sometimes it was after it.', 'The one on the chaise is a girl of ten, with violets. They propped her eyes open with a little paint. I won’t.'])); });
    tap(L, 'left', 'Shelves: books, black-ribboned candles, witch balls', ...B('left', 'shelves', [40, 330, 236, 780]), function () { say(pick('lsh', ['Witch balls: hang one in the window and anything coming in gets caught in the glass. Mine are full.', 'Candles with black ribbon, for the anniversaries. I go through a lot of candles.'])); });
    tap(L, 'left', 'A stuffed owl and a jet casket', ...B('left', 'owl', [590, 330, 786, 640]), function () { say(pick('owl', ['The owl came from a medium in Lynn. She said it carried the messages. It does look like it knows something.', 'Jet beads on the casket. Inside: one glove, one tooth, one letter. All different people.'])); });
    tap(L, 'left', 'More cabinet photographs', ...B('left', 'cab2', [590, 140, 786, 330]), function () { say('Cartes de visite of the family. Never put the dead ones and the living ones on the same shelf. They argue.'); });
    // the ball stands in the corner, so its table shows on two walls; the ball itself is on the right-hand one (24 Dec: it looked for it on the other, and never answered)
    var bx = B('right', 'a-ball', [758, 511, 824, 616]);
    var other = 'back'; tap(L, other, 'A crystal ball on a small table', ...B(other, 'balltable', [0, 596, 81, 820]), askBall);   // one card in the library's catalogue, not two
    tap(L, 'right', 'A crystal ball on a small table', bx[0] - 30, bx[1], 824, 820, askBall);
    function askBall() {
      var bl = L.right.querySelector('.rm-ball'); if (bl) { bl.classList.remove('swirl'); void bl.offsetWidth; bl.classList.add('swirl'); }
      // ask it a question (16 Dec, Marie: a Magic 8 Ball, Pickman style): a random answer each time, swirling up out of the fog
      var ANS = ['The spirits say yes.', 'The spirits say no, and they’re laughing.', 'Ask again after midnight.', 'It is certain. Unfortunately.', 'Fog. Only fog.',
        'Not while Atticus is listening.', 'Yes, but you won’t like it.', 'The cards say no. The ball says maybe. The cat says feed him.', 'Signs point to the cellar.',
        'Better not tell you now. Better not tell you ever.', 'Without a doubt. Bring a lantern.', 'My sources say no. My sources are dead.', 'Outlook grim. Outlook fascinating.',
        'Concentrate, and ask again. Louder. The dead are a little deaf.', 'Yes. Mind the stairs.', 'Very doubtful. Very, very doubtful.', 'It will happen on a Tuesday.',
        'Ask Penelope. She’ll find out by morning.', 'Most likely, if the planets behave.', 'I see a ship, again. I don’t know what it wants.'];
      var ansEl = L.right.querySelector('.rm-ballans') || at(L, 'right', 'rm-ballans', ...B('right', 'a-ballans', [711, 393, 824, 495]));
      var q = ANS[Math.floor(Math.random() * ANS.length)];
      ansEl.textContent = q; ansEl.classList.remove('on'); void ansEl.offsetWidth; ansEl.classList.add('on');
      tone(880, 1.4, 'sine', .02, 660);
      say('Hold a question in your head, and look into the glass… “' + q + '”');
    }
    // left: the fireplace, the stopped clock, the mirror
    tap(L, 'left', 'A clock on the mantel, stopped', ...B('left', 'clock', [250, 318, 322, 382]), function () { say('Stopped at three. We stop the clocks when someone dies. Nobody remembers who.'); });
    tap(L, 'left', 'A dark mirror over the mantel', ...B('left', 'pmirror', [266, 146, 558, 312]), function () { say(pick('pmirror', ['Don’t look too long. It’s an old mirror; it’s seen a lot of séances.', 'You, and the room behind you. Count the chairs.'])); });
    tap(L, 'left', 'A black marble fireplace, nearly out', ...B('left', 'fire', [322, 500, 502, 772]), function () { say('Embers. Atticus prefers it dim. He says the dead are shy.'); });
  }


  /* ---------- the sky behind a window or over an outdoor room: the real Boston sky (sky.js, 17 Dec 2026). The sun's real height sets
     the colour, the real moon, planets and stars sit where they are in the sky, and the live weather (cloud, rain, snow, fog, storm)
     is drawn over it. Rooms face real directions (sky.js heading): the house fronts north; Copp's Hill is west, the wharf east. ---------- */
  var skyMoon = {};
  function skyAt(L, face, x0, y0, x1, y1, moonPos) {
    var S = window.PecSky, tod = S ? S.phase() : 'night';
    var sky = el('div', 'soc-sky rm-sky sky-' + tod); L[face].insertBefore(sky, L[face].firstChild); H().pos(sky, x0, y0, x1, y1);
    if (moonPos) skyMoon[cur] = moonPos[2] / 100 * (x1 - x0);               // the moon's size in face pixels, the same on every face of a room
    var mpx = skyMoon[cur] || 74;
    if (S) S.paint(sky, { face: face, rect: [x0, y0, x1, y1], W: 824, H: face === 'ceiling' || face === 'floor' ? 824 : 820,
                          heading: (S.heading[cur] || 0), moon: mpx / (x1 - x0) * 100 });
    return tod;
  }
  function bostonDay() { return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()); }
  function tunnelsOpen() { return mayEnter('tunnels'); }

  /* ================= OUTSIDE: the front steps ================= */
  function outside(L) {
    // 16 Dec: rebuilt in 3D, tools/room3d_outdoor.py; the sky everywhere above the roofs
    ['front', 'right', 'back', 'left', 'ceiling'].forEach(function (f, i) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, i === 0 ? [20, 10, 9] : null); });
    T3(L, 'door', 'The front door of Pickman House. Tap to go in.', function () { creak(); go('hall', 'door'); });
    T3(L, 'knocker', 'The knocker', function (b, e) { e.stopPropagation(); tone(160, .12, 'square', .05); setTimeout(function () { tone(150, .12, 'square', .05); }, 220); setTimeout(function () { tone(150, .12, 'square', .05); }, 440); say(pick('knock', ['Nobody answers. You live here, more or less. Use the door.', 'Somebody inside says “It’s open,” in a voice you don’t recognise.'])); });
    T3(L, 'sign', 'A sign: Pickman House, Rooms to Let', function () { say('Rooms to let. Respectable lodgers only. We decide what respectable means.'); });
    T3(L, 'litwindow', 'A lit window', function () { say(pick('win', ['The parlor. Somebody’s left a candle going. Somebody always has.', 'A shadow crosses it. Atticus, pacing.'])); });
    T3(L, 'gate', 'The path, out through the gate to the street', function () { tone(300, .2, 'triangle', .02, 240); go('street', 'door'); });
    T3(L, 'lamp', 'A gas lamp across the street', function () { say(pick('lamp', ['The lamplighter comes at dusk. He doesn’t look at our house.', 'Gas. It hisses if you stand close.'])); });
    T3(L, 'geraniums', 'Pots of geraniums along the path', function () { say('Red geraniums. They come in for the winter, mostly. These are stubborn.'); });
    T3(L, 'fig', 'A fig tree, wrapped up for the winter', function () { say('Every fig in the North End gets wrapped like a mummy for the winter: burlap, twine, a bucket for a hat. Mine is the only one with a toe tag.'); });
    T3(L, 'table', 'An iron table and chairs, under a striped umbrella', function () { say(pick('ytab', ['Coffee out here in the mornings, if there is a morning. Atticus takes his black, and spills it.', 'The umbrella’s for the sun. We get very little sun. We bought it on principle.'])); });
    T3(L, 'potfig', 'A fig tree in a pot, wrapped in burlap', function () { say('Don’t unwrap it. It’s sleeping. It bites.'); });
    T3(L, 'herbs', 'Pots of rosemary and basil', function () { say('Rosemary for remembrance, basil for the sauce. The basil is not long for this world.'); });
    T3(L, 'tomatoes', 'Tomatoes on their stakes, finished for the year', function () { say('One green tomato, holding on. I admire that in a tomato.'); });
    T3(L, 'can', 'A watering can', function () { drip(5); say(pick('wcan', ['You water the pots. They look grateful. It’s hard to tell with geraniums.', 'Rainwater. The good stuff. Petunia says it remembers where it fell.'])); });
    // the crow playground (16 Dec, Marie: Petunia gets on with animals, crows especially). Put out peanuts and a crow comes down;
    // now and then it leaves something shiny in the saucer. Gifts are kept in pec-crow.
    var crow = img(L, 'right', 'yard-crow.png?v=3d1', ...B('right', 'a-crow', [690, 380, 780, 462]), 'rm-crow');
    var cs = {}; try { cs = JSON.parse(ls('pec-crow') || '{}'); } catch (e) {}
    var GIFTS = ['a brass button', 'a thimble', 'a bent spoon', 'a little key', 'a bit of red glass', 'a tooth (not a crow’s)', 'a ring with no stone', 'a marble', 'a cufflink marked A.N.'];
    function caw(n) { for (var k = 0; k < (n || 2); k++) setTimeout(function () { tone(520, .22, 'sawtooth', .03, 360); }, k * 320); }
    T3(L, 'post', 'A crow feeding post: peanuts, a perch, water, and a saucer of shiny things', function () {
      // he flies down, wings spread, lands on the post to eat, and flies back up to his branch (21 Dec 2026, Marie: he slid down standing up)
      var STAND = A + 'yard-crow.png?v=3d1', FLY = A + 'yard-crow-fly.png?v=1', fl = function (on) { var im = crow.querySelector('img'); if (im) im.src = on ? FLY : STAND; crow.classList.toggle('flying', on); };
      crow.classList.remove('hop'); void crow.offsetWidth; crow.classList.add('hop'); caw(2);
      if (!calm()) { fl(true); setTimeout(function () { fl(false); }, 900); setTimeout(function () { fl(true); }, 1850); setTimeout(function () { fl(false); }, 2550); }
      var day = Math.floor(Date.now() / 864e5), gift = '';
      if (cs.day !== day && Math.random() < .5) { gift = GIFTS[Math.floor(Math.random() * GIFTS.length)]; cs.day = day; cs.gifts = (cs.gifts || []).concat([gift]).slice(-20); ls('pec-crow', JSON.stringify(cs)); }
      setTimeout(function () { say(gift ? 'Peanuts out. Down he comes, takes two, and leaves ' + gift + ' in the saucer. Fair trade.' : pick('crow', ['Peanuts out. They know my face; they know yours now too. Crows remember faces for years.', 'That’s Bartholomew. He brings me things. I bring him peanuts. It’s the most honest arrangement in this house.', 'Two of them today. They’ll tell the others about you.'])); }, 700);
    });
    T3(L, 'a-crow', 'A crow, watching from the branch', function () { caw(1); say(pick('crow2', ['Bartholomew. He’s judging you. Bring peanuts and he’ll stop.', 'He followed me home from Copp’s Hill one winter and never left.'])); });
    // the rest of the merged crow playground (20 Dec)
    T3(L, 'bath', 'A stone bird bath, with a crow drinking at the rim', function () { drip(3); say(pick('cbath', ['Fresh water every morning. Bartholomew washes his peanuts in it before he eats them. Fastidious.', 'In January I pour a kettle in to thaw it. They wait on the wall and supervise.'])); });
    T3(L, 'toys', 'The perch tree, hung with spoons, a bell, a wooden ring, a key and a bit of mirror', function () {
      tone(1320, .5, 'sine', .02, 1400); caw(1);
      say(pick('ctoys', ['They pull the strings to ring the bell. Then they look at me, as if I rang it.', 'The key fits nothing in this house. The crows brought it. I hung it up so they could admire it.', 'The swing was Atticus\u2019s idea. Nobody has ever seen a crow use it. Everyone has seen it moving.']));
    });
    T3(L, 'slate', 'A slate on a stake: PEANUTS, paid in shinies', function () { say(pick('cslate', ['My terms, chalked up. They read better than most lodgers.', 'The rate has never changed. They keep paying it.'])); });
    T3(L, 'saucer', 'A saucer of shiny gifts', function () { var g = (cs.gifts || []); say(g.length ? 'Gifts from the crows: ' + g.slice(-5).join(', ') + '.' : 'Buttons, a key, a thimble. The crows bring them. Bring peanuts and they’ll bring you something too.'); });
    T3(L, 'across', 'The houses across the street', function () { say(pick('across', ['The neighbours. They keep their curtains open and their opinions shut, mostly.', 'Number 14 had a lodger who left in a hurry. We bought his furniture.'])); });
    // the storm drain, where the Lodger Below looks up through the grate, and gives back what it took
    T3(L, 'drain', 'A storm drain in the path, with an iron grate', function () {
      var took = lodgerTook(), dw = B('front', 'a-drain', [300, 700, 420, 760]), eyes = at(L, 'front', 'rm-draineyes' + (calm() ? ' calm' : ''), dw[0], dw[1] - 10, dw[2], dw[3]);
      setTimeout(function () { eyes.remove(); }, 4200); lodgerLog('drain'); tone(48, 2.2, 'sine', .05, 40);
      if (took.length) {
        var t = took.shift(); ls('pec-lodger-took', JSON.stringify(took));
        caw(5); setTimeout(function () { caw(3); }, 900);
        say('Two eyes under the grate, the colour of old pennies. Then something pushes ' + t[0] + ' up between the bars, and the crows come down all at once, shouting, and it’s gone. Rent paid. Bartholomew takes the payment.');
        return;
      }
      if (Math.random() < .3) { caw(6); say('An arm, grey and much too long, comes up through the grate, feeling about. Every crow on the street drops on it at once. It goes back down. The crows are very pleased with themselves.'); return; }
      say(pick('drain', ['You look down through the grate. Something looks back up. Atticus says it’s the Lodger Below, and it’s harmless, and he says it a bit too quickly.', 'Water, a long way down, and a smell of the harbour. And breathing that isn’t yours.', 'A note, wedged in the bars, gone soft with rain: the tide tables. Somebody down there knows when the harbour comes in.']));
    });
  }

  /* ================= THE STREET (16 Dec, Marie): out of the gate, left or right, as far as the locked gates ================= */
  function street(L) {
    ['front', 'right', 'left', 'back', 'ceiling'].forEach(function (f) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, f === 'front' ? [20, 10, 9] : null); });
    T3(L, 'gate', 'The gate of Pickman House, back into the yard', function () { creak(); go('out', 'door'); });
    T3(L, 'house', 'Pickman House', function () { say('Number 13. From out here it looks almost respectable.'); });
    T3(L, 'uphill', 'Walk left, up the hill', function () { tone(220, .15, 'triangle', .02); go('gatel', 'door'); });
    T3(L, 'downhill', 'Walk right, down the hill', function () { tone(220, .15, 'triangle', .02); go('gater', 'door'); });
    T3(L, 'across', 'The houses across the street', function () { say(pick('across', ['The neighbours. They keep their curtains open and their opinions shut, mostly.', 'Number 14 had a lodger who left in a hurry. We both know why.'])); });
  }
  function gateEnd(L, kind) {
    ['front', 'right', 'left', 'back', 'ceiling'].forEach(function (f) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, f === 'front' ? [30, 10, 9] : null); });
    T3(L, 'back', 'Walk back along the street', function () { tone(220, .15, 'triangle', .02); go('street', 'door'); });
    T3(L, 'gates', kind === 'grave' ? (COPPS_ALWAYS_OPEN || coppsOpenHours() || holds('copps') || ls('pec-curator') === '1' || ls('pec-sexton-open') === '1' ? 'The gates of the burying ground, open' : 'The gates of the burying ground, chained for the night') : 'The gates of the Medical College, locked', function (b) {
      if (kind === 'grave' && (COPPS_ALWAYS_OPEN || ls('pec-curator') === '1' || ls('pec-sexton-open') === '1' || holds('copps') || coppsOpenHours())) { copps(); return; }
      if (kind === 'grave') { padlock(); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); tone(120, .3, 'square', .03);
      say(kind === 'grave' ? pick('grv', ['Chained. The sexton has the key, and the sexton is asleep, or something like it.', 'Copp’s Hill. Cotton Mather is in there, and he doesn’t take visitors.', 'Not tonight. Bring a lantern another time, and maybe the gate will remember you.'])
                           : pick('mcg', ['Locked. The porter knows my face, which is exactly why it’s locked.', 'The anatomy theatre is up those stairs. They still talk about me in there.', 'Not tonight. The resurrection men use the back way anyway.']));
    });
    if (kind !== 'grave') T3(L, 'college', 'One lit window in the college', function () { say(pick('clw', ['The anatomy theatre. Somebody’s working late. Somebody is always working late in there.', 'That was my window, once. Third from the left. They’ve never had the nerve to give it to anyone else.'])); });
  }
  /* Copp's Hill keeps the real ground's hours, about 9 to 4 Boston time; after dark the gates are chained with a padlock.
     The padlock's code is invented (never a real combination). Petunia's sexton gives it in trade; until that favour is
     built, the dials can be tried by anyone and the code is held in pec-sexton-code once learned. */
  var COPPS_ALWAYS_OPEN = false;   // Marie, 22 Dec: open day and night while coworkers visited; 27 Dec: the night padlock is back, so the Resurrectionist's key has something to open
  function coppsOpenHours() { var h = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date()); return h >= 9 && h < 16; }
  var COPPS_CODE = '1659'.split('').reverse().join('');   // stored backwards, so it isn't read off at a glance
  function padlock() {
    var f = card('<h3>A padlock on the chain</h3><p class="rm-lock-say">Brass, four dials, cold enough to stick to your fingers.</p><div class="rm-dials"></div><button type="button" class="rm-lock-try">Pull</button>');
    var dials = f.querySelector('.rm-dials'), v = [0, 0, 0, 0];
    v.forEach(function (_, i) { var d = el('button', 'rm-dial', dials, '0'); d.type = 'button'; d.setAttribute('aria-label', 'Dial ' + (i + 1) + ', showing 0');
      d.addEventListener('click', function () { v[i] = (v[i] + 1) % 10; d.textContent = v[i]; d.setAttribute('aria-label', 'Dial ' + (i + 1) + ', showing ' + v[i]); tone(900 + v[i] * 20, .04, 'square', .01); }); });
    f.querySelector('.rm-lock-try').addEventListener('click', function () {
      if (v.join('') === COPPS_CODE.split('').reverse().join('')) { ls('pec-sexton-open', '1'); closeFrame(); tone(420, .2, 'triangle', .03); copps(); return; }
      tone(120, .3, 'square', .03); f.querySelector('.rm-lock-say').textContent = pick('lk', ['It holds. The sexton chose his numbers better than that.', 'Nothing. Come back in daylight, when the gate is open like a decent gate.', 'The chain rattles. Somewhere on the hill, something rattles back.']);
    });
  }
  function gateL(L) { gateEnd(L, 'grave'); }
  /* the waterfront (17 Dec, Marie: "wharfs, masts and the harbor. Gets a bit seedy down there"). tools/room3d_outdoor.py */
  function gateR(L) {
    ['front', 'right', 'left', 'back', 'ceiling'].forEach(function (f) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, f === 'front' ? [30, 10, 9] : null); });
    T3(L, 'back', 'Walk back up the hill', function () { tone(220, .15, 'triangle', .02); go('street', 'door'); });
    T3(L, 'ship', 'A schooner tied up at the wharf, lamps lit below', function () { tone(90, 1.2, 'sine', .03, 70);
      say(pick('ship', ['The Margaret Ann, out of Halifax, they say. Her papers say salt cod. Her hold says otherwise, and it says it in a whisper.', 'Somebody aboard is singing. It’s not a song I know, and I know most of them.', 'She came in last night without lights. She’ll go out tonight the same way. Don’t wave.'])); });
    T3(L, 'tavern', 'The Black Dog: a tavern, lit, with rooms upstairs', function () { noise(.8, 900, .03);
      say(pick('dog', ['The Black Dog. Rooms upstairs, no questions, and the stew is better than it has any right to be.', 'A fiddle, a fight starting, a fight stopping. A normal night.', 'I bought a skull in there once, from a sailor who swore it was his grandfather. It was. He was very sad about it the next morning.'])); });
    T3(L, 'crates', 'Crates, barrels and a coil of rope', function () { say(pick('crate', ['Stencilled HARDWARE. Hardware doesn’t usually breathe.', 'Molasses, by the smell. Don’t stand under them.', 'One crate is addressed to Pickman House. It’s not due till spring.'])); });
    T3(L, 'bollards', 'Granite bollards at the wharf’s edge', function () { say('Mind the edge. The water is black and cold and it keeps what it’s given.'); });
    T3(L, 'outfall', 'Under the wharf: the culvert’s outfall, and something in it', function () {
      lodgerLog('outfall'); tone(44, 2.4, 'sine', .05, 36);
      say(pick('outf', ['That’s where the tunnel under our street comes out: right here, under the wharf. Two eyes in the dark. The Lodger Below, taking the air.', 'The tide’s in, and the outfall is half under. Something moves the water from inside it.', 'Atticus says the Lodger comes down here to trade with the ships. I’ve stopped asking what it trades.'])); });
  }

  /* ================= BEHIND THE CHAINED CASE (Petunia only, for now) ================= */
  function occult(L) {
    tap(L, 'back', 'The arch, back to the library', ...B('back', 'arch', [300, 80, 525, 800]), function () { tone(70, 1.2, 'sawtooth', .02, 50); fade('Back through the case…', function () { build('library'); }); });
    tap(L, 'front', 'An altar, with candles, a cup and a book', ...B('front', 'altar', [180, 440, 650, 720]), function () { say(pick('alt', ['My grandmother’s altar. She believed in it. I believe in her.', 'Don’t touch the cup. It isn’t wine and it isn’t empty.'])); });
    // Lévi's own engraving, sharp, laid in the frame; tap to look closer (21 Dec 2026, Marie: the Baphomet wanted more detail)
    (function () { var pb = B('front', 'print', [329, 212, 495, 421]), iw = (pb[2] - pb[0]) * .085, ih = (pb[3] - pb[1]) * .07;
      img(L, 'front', 'occult-print.webp?v=1', pb[0] + iw, pb[1] + ih, pb[2] - iw, pb[3] - ih * .45, 'rm-print'); })();
    tap(L, 'front', 'A print: Éliphas Lévi’s Baphomet, 1856. Tap to look closer', ...B('front', 'print', [270, 50, 550, 340]), function () {
      H().closer('assets/rooms/occult-print-big.webp?v=1', 'Éliphas Lévi, Baphomet, 1856', pick('baph', ['Lévi drew him for his book on high magic. The family thought he looked like Uncle Ambrose.', 'Solve on one arm, coagula on the other: take apart, put together. That’s anatomy, too.']));
    });
    tap(L, 'right', 'Grimoires on the shelves', ...B('right', 'grimoires', [38, 60, 500, 560]), function () { if (window.PeculiariumShelves) { window.PeculiariumShelves.open('occult'); return; } say(pick('grim', ['The family library. Half of it is nonsense, and the other half works.', 'The Key of Solomon, three copies. They disagree with each other.'])); });
    tap(L, 'right', 'Aunt Celandine’s case: a spirit trumpet, notebooks, a black mirror', ...B('right', 'celandine', [540, 260, 780, 796]), function () { say('Aunt Celandine’s things. The trumpet still hums when someone dies on our street.'); });
    tap(L, 'back', 'A zodiac wheel', ...B('back', 'zodiac', [70, 190, 240, 340]), function () { say('When the planets line up just so, the linen cupboard upstairs goes somewhere else. Not yet.'); });
    tap(L, 'back', 'A chart: salt, sulphur, mercury', ...B('back', 'chart', [560, 120, 770, 420]), function () { say('Body, soul and spirit. Paracelsus. I keep the body part; the rest I leave to the family.'); });
    tap(L, 'left', 'A divination table: cards, runes, a pendulum, a teacup', ...B('left', 'divination', [120, 500, 640, 620]), function () { say(pick('div', ['The cards say a journey. They always say a journey.', 'The pendulum swings yes. It always swings yes. That’s why I trust it least.', 'Tea leaves: a skull, a ship, and something that might be a cat.'])); });
    tap(L, 'left', 'A brass orrery: the planets, where the family wants them', ...B('left', 'orrery', [650, 300, 800, 700]), function () {
      tone(660, .8, 'sine', .02, 880); say(pick('orr', ['The planets as the family wants them, not as they are. When the sky catches up with the orrery, the linen cupboard opens. Not yet.', 'Grandmother wound it every full moon. I wind it when I remember. It doesn’t seem to mind.'])); });
  }

  /* ================= THE ROOF (16 Dec 2026, Marie: "a roof with a view of the city"; tools/room3d_roof.py) =================
     Up a hatch from the attic: the widow's walk, the live sky all round, the North End and the harbour. */
  function planetsUp() {
    // rough geocentric longitudes (circular orbits), enough to say which planets are well away from the sun tonight
    var d = Date.now() / 864e5 - 10957.5, P = [['Mercury', .387, 87.97, 252.25], ['Venus', .723, 224.7, 181.98], ['Mars', 1.524, 686.98, 355.43], ['Jupiter', 5.203, 4332.6, 34.35], ['Saturn', 9.537, 10759, 50.08]];
    function hel(a, T, L0) { var L = (L0 + 360 * d / T) * Math.PI / 180; return [a * Math.cos(L), a * Math.sin(L)]; }
    var e = hel(1, 365.256, 100.46), sun = Math.atan2(-e[1], -e[0]);
    return P.filter(function (p) { var h = hel(p[1], p[2], p[3]), g = Math.atan2(h[1] - e[1], h[0] - e[0]), el = Math.abs(((g - sun) * 180 / Math.PI + 540) % 360 - 180); return el > 28; }).map(function (p) { return p[0]; });
  }
  function roof(L) {
    ['front', 'right', 'back', 'left'].forEach(function (f, i) { skyAt(L, f, 0, 0, 824, 560, i === 0 ? [30, 22, 10] : null); }); skyAt(L, 'ceiling', 0, 0, 824, 824, null);
    var bh = bostonHour(), night = bh >= 17 || bh < 7;
    hotTaps(L, 'roof', {
      hatch: ['The hatch, back down to the attic', function () { creak(); go('attic', 'stairs'); }],
      telescope: ['Aunt Celandine’s brass telescope', function () {
        var age = ((Date.now() / 864e5 - 10962.75) % 29.530588 + 29.530588) % 29.530588, ph = age < 1.8 ? 'new' : age < 7.4 ? 'a waxing crescent' : age < 9.2 ? 'at first quarter' : age < 14 ? 'waxing gibbous' : age < 16 ? 'full' : age < 22 ? 'waning gibbous' : age < 24 ? 'at last quarter' : 'a waning crescent';
        var up = planetsUp();
        card('<h2>Celandine’s telescope</h2><p class="rm-hand">The moon is ' + ph + ' tonight.' + (up.length ? ' Clear of the sun’s glare, and up at some hour of the night: ' + up.join(', ') + '.' : ' The planets are all hiding in the sun’s glare.') + '</p>' +
          '<p class="rm-hand">A card tucked in the tripod, in her hand: <i>When they stand as the orrery says, the cupboard opens. Not yet. — C.</i></p><p class="rm-small">Planet positions worked out roughly from the date; good for “is it up tonight”, not for navigation.</p>');
      }],
      steeple: ['The Old North Church steeple', function () {
        var two = Math.floor(Date.now() / 864e5) % 7 === 3;
        say(night ? (two ? 'Two lanterns in the steeple tonight. Two if by sea. Somebody up there knows something.' : 'One lantern in the steeple. One if by land. It’s always lit, whatever the sexton says.') : 'Old North. Christ Church, 1723. The lanterns go up at dusk; I’ve never seen who lights them.');
      }],
      chimneys: ['The chimney pots. Shout down one.', function () {
        tone(300, .4, 'sawtooth', .02, 200);
        say(pick('chim', ['You shout down the chimney. From the kitchen, very faintly: “Is it supper?” It’s Atticus. He’s in the tunnels. The chimneys don’t make sense.', 'You shout down the chimney. The study answers with the clock striking. It’s not the hour.', 'You shout down the chimney. Vesalius, from somewhere below: one long, offended miaow.', 'You shout down the chimney. Something shouts back, a word you don’t know, in a voice you nearly do.']));
      }],
      washing: ['The washing line. Take the sheets in.', function () {
        var k = 'pec-washing', day = String(Math.floor(Date.now() / 864e5));
        if (ls(k) === day) { say('Taken in already. Folded, more or less.'); return; }
        ls(k, day); noise(.6, 1800, .04); say(pick('wash', ['Sheets in. Never quite dry; it’s Boston. They smell of smoke and the harbour.', 'In they come. One’s got a handprint on it in soot. Small. Don’t think about it.']));
      }],
      vane: ['A weathervane: a crow, of course', function () { say('It turns to face whoever’s on the roof. Not the wind. Whoever’s on the roof.'); }],
      rod: ['A lightning rod', function () { zap(); say('Atticus put it up. He says it’s for safety. He stands under it in storms.'); }],
      bench: ['A bench, for sitting up here', function () { say('Sit. You can see the harbour, the hill, and half the city’s chimneys. Most nights I come up here with tea and pretend I’m not counting lit windows.'); }],
      moonplant: ['A pot of something pale, that grows better in moonlight', function () { say('Moonflowers. They open at dusk and close when anyone looks at them directly. So: don’t.'); }],
      crow: ['A crow on the ridge', function () { tone(520, .22, 'sawtooth', .03, 360); say('Bartholomew. He followed you up. He follows everyone up.'); }],
      monument: ['The Bunker Hill Monument, across the river', function () { say('Bunker Hill, which was mostly fought on Breed’s Hill. Two hundred and twenty-one feet of granite, finished in 1843. They hauled the stone on the first railway in America.'); }],
      burying: ['Copp’s Hill burying ground, below', function () { say('Copp’s Hill. The Mathers are down there, and a few thousand others. The gate’s chained at night. I know someone with the combination.'); }],
      ships: ['Ships in the harbour', function () { say('Masthead lights. Some of them leave before dawn and come back with things that aren’t on the manifest.'); }],
      customhouse: ['The Custom House tower', function () { say('They put a tower on top of a perfectly good customs house in 1915. Tallest building in Boston. The clock’s been wrong every time I’ve checked.'); }],
      statehouse: ['The gold dome of the State House', function () { say('Gold leaf over Paul Revere’s copper. They painted it black in the war so it wouldn’t guide the bombers. It’s gold again now.'); }]
    });
    // the way down, where you can see it (21 Dec 2026, Marie: the hatch was only on the floor, so the roof seemed to have no exit)
    ['front', 'right', 'back', 'left'].forEach(function (f) {
      var b = tap(L, f, 'The hatch, back down to the attic', 322, 610, 502, 670, function () { creak(); go('attic', 'stairs'); });
      b.classList.add('rm-exit'); b.dataset.exit = '↓ Down to the attic';
    });
  }

  /* ================= THE LANDING ================= */
  function landing(L) {
    var So = window.PeculiariumSociety, me = So && So.member && So.member();
    skyAt(L, 'left', ...B('left', 'window', [476, 84, 776, 600]), [16, 12, 16]);
    tap(L, 'front', 'The bathroom door', ...B('front', 'bath', [610, 160, 790, 800]), function () { creak(); go('bath', 'door'); });
    tap(L, 'front', 'The study door', ...B('front', 'study', [296, 178, 528, 800]), function () { creak(); fade('Into the study…', function () { out(); }); });
    tap(L, 'right', 'An archway: the Lodger Wing', ...B('right', 'arch', [70, 60, 300, 800]), function () { go('wing', 'door'); });
    // the linen cupboard opens (16 Dec, Marie): odd things in the linen, and at the back, a way that isn't open yet
    tap(L, 'right', 'The linen cupboard. Tap to open it.', ...B('right', 'linen', [520, 160, 730, 800]), function () { creak(); linen(); });
    tap(L, 'right', 'A gas lamp', ...B('right', 'lamp', [340, 60, 420, 180]), function () { say('Turned low. The landing doesn’t need to be bright. It needs to be a landing.'); });
    tap(L, 'back', 'The stairs, down to the hall', ...B('back', 'stairs', [40, 300, 500, 820]), function () { creak(); go('hall', 'stairs'); });
    tap(L, 'back', 'A ladder up through a hatch to the attic', ...B('back', 'ladder', [540, 0, 800, 820]), function () { creak(); go('attic', 'stairs'); });
    tap(L, 'left', 'A red door marked PENELOPE, with a press card tucked in the frame', ...B('left', 'penny', [120, 200, 330, 800]), function (b) {
      if (mayEnter('penelope')) { creak(); go('penelope', 'door'); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say(pick('penny', ['Penelope’s. Locked: she’s out on a story. Her press card stays in the frame so you know whose door it is.', 'She lets people in when she has something to show them. Not yet.']));
    });
    tap(L, 'left', 'A window seat with cushions, and books in the base', ...B('left', 'seat', [436, 560, 816, 800]), function () { say(pick('seat', ['A good place to sit and watch the street. Vesalius thinks so too.', 'The cushion’s warm. Something was just sitting here.', 'The books under the seat are the ones I read twice. The ones I read three times are upstairs.'])); });
    tap(L, 'left', 'The tall window, drapes tied back', ...B('left', 'window', [476, 84, 776, 560]), function () { say(pick('lwin', ['Beacon Hill under the gas lamps. On a clear night you can see the State House dome.', 'Someone across the street is always at their window when I’m at mine.'])); });
    tap(L, 'left', 'A little side table with a lamp', ...B('left', 'lamptable', [346, 480, 440, 800]), function () { say('A lamp for reading in the window. Turn it up; the landing is darker than it ought to be.'); });
    tap(L, 'left', 'An oval portrait', ...B('left', 'portrait', [346, 250, 440, 380]), function () { say('Great-Grandmother Pickman, on her wedding day. She looks happier than she was. That was the photographer’s skill.'); });
  }

  /* ================= THE KITCHEN (through the baize door) ================= */
  function bostonHour() { return +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date()); }
  function kitchen(L) {
    /* the table's spread (16 Dec, Marie: things on the counter change every few hours): five times of day, two versions each, picked by the day */
    var bh = bostonHour(), slot = bh >= 5 && bh < 11 ? 'morning' : bh < 14 && bh >= 11 ? 'midday' : bh >= 14 && bh < 18 ? 'afternoon' : bh >= 18 && bh < 23 ? 'evening' : 'night';
    var dn = Math.floor(Date.now() / 864e5), wd = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', weekday: 'short' }).format(new Date());
    var spread = (wd === 'Sat' && slot === 'evening') ? 'saturday' : slot + (dn % 2);
    var lw = L.left.querySelector('img.h-gwall'); if (lw && B('left', 'spread-' + spread, null)) lw.src = A + 'kitchen-left-' + spread + '.webp?v=6';
    var SPREAD = {
      morning0: 'Bread dough rising under a cloth, the coffee pot, eggs in a bowl. Don’t poke the dough. It pokes back.',
      morning1: 'Pickled beets, a loaf and the butter. Beets for breakfast. I won’t hear a word against it.',
      midday0: 'A goose, half plucked, onions and the cleaver. Feathers everywhere. Vesalius has been helping.',
      midday1: 'Tripe, onions and a jug of milk. Honeycomb tripe, stewed slow. You’ll love it or you’ll leave. Both are fine.',
      afternoon0: 'A meat pie cooling, and a tray of scones. The scones are for anyone. The pie is for people who are perfectly comfortable not knowing what kind of meat it is.',
      afternoon1: 'A jelly setting in its mould, and beets roasting. The jelly is calf’s foot. The beets are beets. Both wobble.',
      evening0: 'The soup pot and the roast. Supper, if you’re here for it. Sit anywhere except the end; that’s the cat’s.',
      evening1: 'Liver and onions in the pan, and a calf’s heart on the board. Heart is a muscle like any other. It just works harder.',
      night0: 'A jar of leeches and the brining crock. The leeches are hungry and so is the crock. Don’t lean on either.',
      night1: 'A tray of very small bones laid out to dry, marrow bones, and a pie with a tag on it. The tag says DO NOT. Read it again.',
      saturday: 'Saturday night: Boston brown bread and a pot of beans, the way the city has had it since before anyone can remember. Even I keep Saturday.'
    };
    var TAKE = { morning0: 'an egg', morning1: 'a pickled beet', midday0: 'a goose wing', midday1: 'a strip of tripe', afternoon0: 'a slice of the pie', afternoon1: 'a roasted beet',
      evening0: 'a kidney', evening1: 'a chop', night0: 'a leech', night1: 'a very small bone', saturday: 'a ladle of beans' };
    var sb = B('left', 'spread-' + spread, null);
    if (sb) setTimeout(function () { tap(L, 'left', 'On the table: ' + SPREAD[spread].split('.')[0].toLowerCase(), sb[0], sb[1], sb[2], sb[3], function () { say(SPREAD[spread]); }); }, 0);
    skyAt(L, 'back', ...B('back', 'window', [410, 90, 740, 420]), [24, 14, 10]);
    // the sampler and its note: tap and you can read the note (21 Dec 2026, Marie: it said 'look' but there was nothing to look at)
    tap(L, 'front', 'A cross-stitch sampler: Home is where the heart is, with a note pinned underneath. Tap to look closer', ...B('front', 'sampler', [250, 120, 430, 300]), function () {
      card('<h2>The sampler</h2><p class="rm-hand" style="font-size:1.25em;text-align:center;letter-spacing:.04em">✣ HOME IS WHERE THE HEART IS ✣</p>' +
        '<p class="rm-small" style="text-align:center">red and black cross-stitch on linen, the hearts anatomically correct</p>' +
        '<p class="rm-hand" style="background:#f3ead4;color:#2a1a10;padding:.6em .8em;transform:rotate(-1.5deg);box-shadow:2px 3px 6px #0006;max-width:20em;margin:1em auto">Pinned underneath, in Petunia’s small hand: <b>the icebox, second shelf.</b></p>' +
        '<p class="rm-hand">' + pick('smp', ['I stitched it the winter I took the house. The note is not a joke.', 'Every stitch by hand. Go and look in the icebox. Second shelf.']) + '</p>');
    });
    tap(L, 'front', 'The kitchen clock', ...B('front', 'clock', [510, 150, 610, 250]), function () { say('Kitchen time runs five minutes fast, so supper is never late. It has never once been on time.'); });
    /* Keeping House, phase 1 (16 Dec 2026): the kitchen works. Stoke the range or bank it down; the kettle boils and whistles
       only on a stoked range; the pump fills the stone sink and the plug empties it. Kept in pec-kitchen. */
    var ks = {}; try { ks = JSON.parse(ls('pec-kitchen') || '{}'); } catch (e) {}
    function ksave() { ls('pec-kitchen', JSON.stringify(ks)); }
    var fire = at(L, 'front', 'rm-kfire', ...B('front', 'a-fire', [382, 520, 458, 770]), '<i></i><i></i><i></i>'), fglow = at(L, 'front', 'rm-halo rm-kglow', ...(function (f) { return [f[0] - 150, f[1] - 60, f[2] + 150, f[3] + 60]; })(B('front', 'a-fire', [382, 520, 458, 770])));
    var kst = at(L, 'front', 'rm-ksteam', ...B('front', 'a-steam', [300, 250, 400, 400]), '<i></i><i></i><i></i>');
    // Vesalius sleeps on the warm end of a banked range; stoke it and he hops down to the floor (16 Dec, Marie)
    var CATBOX = [461, 411, 691, 560];   // cat-sized: about half a metre of cat along the range top (21 Dec 2026, Marie: he was thumb-sized)
    var cat = img(L, 'front', 'kitchen-cat.png?v=3d1', ...CATBOX, 'rm-cat'), shooed = false, backT = 0;
    function range() {
      fire.classList.toggle('on', !!ks.stoked); fglow.classList.toggle('off', !ks.stoked); if (!ks.stoked) kst.classList.remove('on');
      var dn = !!ks.stoked || shooed; cat.classList.toggle('down', dn);
      if (catBtn) H().pos(catBtn, ...(dn ? [576, 656, 806, 805] : CATBOX));
    }
    tap(L, 'front', 'The kitchen range. Tap to stoke it up or bank it down', ...B('front', 'range', [160, 470, 680, 800]), function () {
      ks.stoked = !ks.stoked; ksave(); cat.classList.add('hop'); setTimeout(function () { cat.classList.remove('hop'); }, 700); range();
      if (ks.stoked) { setTimeout(function () { tone(620, .12, 'triangle', .03, 900); tone(90, .15, 'sine', .04); }, 250); noise(.5, 300, .12); setTimeout(function () { noise(1.4, 700, .05); }, 300);
        say(pick('rngu', ['Coal on, damper open. Hear it roar? It eats more than the lodgers.', 'Stoked. The left oven bakes bread. The right oven is for other things, at low heat, for a long time.'])); }
      else { noise(.6, 500, .06); say(pick('rngd', ['Banked down for the night. It keeps a little red heart in there, always.', 'Damper shut. The cat will complain.'])); }
    });
    range();
    tap(L, 'front', 'Copper pans', ...B('front', 'pans', [150, 400, 680, 470]), function () { tone(880, .8, 'triangle', .03); say('Copper. You can see your face in them. Don’t look too long; sometimes it isn’t your face.'); });
    var boiling = false;
    tap(L, 'front', 'The kettle on the range. Tap to put it on to boil', ...B('front', 'kettle', [360, 340, 540, 466]), function () {
      if (!ks.stoked) { tone(300, .2, 'triangle', .02); say(pick('ktlc', ['Cold. The range is banked down. Stoke it first.', 'Nothing boils on a banked range. Not even tempers.'])); return; }
      if (boiling) return; boiling = true; water(1.5, 600, .03); say('On to boil. Give it a moment.');
      setTimeout(function () { kst.classList.add('on'); tone(1400, 2.2, 'sine', .03, 1900); setTimeout(function () { tone(1900, 1.2, 'sine', .025, 2100); }, 2000);
        say(pick('ktl', ['There she blows. Tea’s in the pantry cabinet in your room.', 'Boiled. This kettle is for emergencies, and for the cat.', 'Whistling. Take it off before Atticus complains about the noise. He will.']));
        setTimeout(function () { kst.classList.remove('on'); boiling = false; }, 9000); }, 3500);
    });
    var catBtn = tap(L, 'front', 'Vesalius, the cat. Tap to shoo him off the range', ...CATBOX, function () {
      // shoo him and he jumps down to the floor; he's back up on the warm range in half a minute (21 Dec 2026, Marie)
      if (!ks.stoked && !shooed) {
        shooed = true; tone(90, .5, 'sawtooth', .025, 50); cat.classList.add('hop'); setTimeout(function () { cat.classList.remove('hop'); }, 700); range();
        say(pick('shoo', ['Off! He goes, but slowly, so you know it was his idea.', 'Down he jumps. He’ll sit by the door and stare at you until you feel it.', 'Shooed. He lands without a sound and washes a paw at you.']));
        clearTimeout(backT); backT = setTimeout(function () { if (ks.stoked) return; shooed = false; cat.classList.add('hop'); setTimeout(function () { cat.classList.remove('hop'); }, 700); range(); }, 30000);
        return;
      }
      if (shooed && !ks.stoked) { tone(70, .9, 'sawtooth', .02, 60); say(pick('catfl', ['He’s on the floor, sulking. Give him a minute and he’ll be back up.', 'Not speaking to you. He’ll be back on the range when you’re not looking.'])); return; }
      if (ks.stoked) { tone(70, .9, 'sawtooth', .02, 60); say(pick('catd', ['Down on the floor, sulking. He likes the range warm, not on fire.', 'He’ll be back up the moment it’s banked. He keeps an eye on it.'])); return; }
      tone(70, .9, 'sawtooth', .02, 60);
      var hr = bostonHour();
      if (hr < 6) say(pick('catn', ['He says he hasn’t eaten. It’s after midnight. He has. Rule three.', 'Don’t. He’s had two suppers and a moth.']));
      else say(pick('cat', ['Vesalius. Named for the anatomist. He has opinions about bones too, mostly that they’re for him.', 'He purrs like a coffin lid sliding. Lovely, if you know the sound.', 'Asleep. Or listening. With him it’s the same thing.']));
    });
    range();
    tap(L, 'right', 'A glazed door to the glasshouse', ...B('right', 'glassdoor', [14, 120, 186, 800]), function () { creak(); go('glass', 'door'); });
    tap(L, 'right', 'The dresser, with the good china', ...B('right', 'dresser', [200, 60, 640, 800]), function () { say(pick('chn', ['The willow pattern. The two birds on it were lovers once. Everybody in this house was something once.', 'Count the cups. There’s always one more than yesterday.'])); });
    tap(L, 'right', 'The bread crock', ...B('right', 'crock', [680, 586, 790, 800]), function () { say('Bread from the baker on Charles Street. Day-old, because day-old is cheaper and nobody here is fussy.'); });
    tap(L, 'left', 'The icebox. Tap to open it', ...B('left', 'icebox', [590, 230, 780, 800]), function () { creak(); setTimeout(function () { drip(3); }, 300); icebox(); });
    tap(L, 'left', 'Herbs drying, and a ham', ...B('left', 'herbs', [60, 70, 530, 310]), function () { say('Sage, thyme, rosemary, and some things that are not for cooking. They hang the same way. Ask before you use any.'); });
    tap(L, 'left', 'The scrubbed table: a loaf, a knife, a bowl', ...B('left', 'table', [60, 500, 520, 800]), function () { tone(300, .06, 'triangle', .03); say('Scrubbed white with sand every morning. You can still see the knife marks. Some of them aren’t from bread.'); });
    tap(L, 'back', 'The baize door, back to the hall', ...B('back', 'baize', [60, 150, 260, 800]), function () { creak(); go('hall', 'door'); });
    /* the bell board over the baize door (19 Dec 2026, Marie): nine bells on coiled springs, a plaque under each. Tap one to ring it;
       now and then one rings by itself. The ninth plaque was painted over before Petunia came. It rings anyway. */
    (function () {
      var bb = B('back', 'bellboard', [410, 184, 813, 280]), mpp = (bb[2] - bb[0]) / 1.66, top = bb[1] + (.2 - .115 - .016) * mpp;
      img(L, 'back', 'kitchen-bellboard.png?v=1', bb[0], bb[1], bb[2], bb[3], 'rm-bellboard');
      var BELLS = [
        ['the front door', ['The front door. Whoever it is, they pulled the handle and then stepped back. People do, here.', 'The front door. If it’s carol singers, there’s a tin of humbugs on the hall table. If it isn’t, don’t open it.']],
        ['the parlor', ['The parlor. Nobody’s in the parlor. The table’s been tapping again; the bell wire runs right under it.', 'The parlor. They’ll want tea. They always want tea, and they never drink it.']],
        ['the study', ['The study. My study. I’m standing here in the kitchen. Do you see the difficulty.', 'The study. Probably Vesalius, on the desk, on the bell pull. Probably.']],
        ['the library', ['The library. Someone wants a book fetched down from the top shelf. Nobody here is tall enough.', 'The library. It rings when a book falls. Two books, two rings. I count them.']],
        ['the laboratory', ['The laboratory. If that bell rings twice, stay in the kitchen.', 'The laboratory. The wire runs past the galvanic battery. It rings in thunderstorms all by itself.']],
        ['Madam’s room', ['Madam: that’s me. I’m down here. I don’t ring for myself.', 'My own bell. I keep a hatpin on the pull so nobody else touches it. Somebody has.']],
        ['Miss Penelope', ['Penelope. She rings for cocoa and then goes back to her typewriter and forgets she rang.', 'Penelope’s bell. Three short rings means she has a story. One long ring means she has a story and it’s about you.']],
        ['the Lodger Wing', ['The Lodger Wing. Mr. Nobody, probably, wanting his supper sent up in the dumbwaiter.', 'The Lodger Wing. Every lodger rings that bell once, their first night. Never again after.']],
        ['the ninth bell', ['The ninth. Somebody painted over its plaque before I came, very thickly. I followed the wire once. It goes into the wall and down.', 'That one. It rang the night I signed for the house, and on the night the old cook left. I don’t answer it.', 'The ninth bell. I’ve had the wire cut. Twice.']]
      ];
      var bells = BELLS.map(function (b, k) {
        var cx = bb[0] + (-.72 + k * .18 + .83) * mpp, hw = .06 * mpp;
        return img(L, 'back', 'kitchen-bell.png?v=1', cx - hw, top, cx + hw, top + .146 * mpp, 'rm-bell');
      });
      function ring(k, quiet) {
        var e = bells[k]; e.classList.remove('ring'); void e.offsetWidth; e.classList.add('ring');
        var f = k === 8 ? 1180 : 1500 + k * 70;
        for (var i = 0; i < (k === 8 ? 5 : 3); i++) (function (i) { setTimeout(function () { tone(f, .9, 'triangle', .022); tone(f * 2.7, .35, 'sine', .006); }, i * 170); })(i);
        if (!quiet) say(pick('bell' + k, BELLS[k][1]));
      }
      BELLS.forEach(function (b, k) {
        var cx = bb[0] + (-.72 + k * .18 + .83) * mpp;
        tap(L, 'back', k === 8 ? 'The ninth bell on the bell board. Its plaque is painted over' : 'The bell board: the bell for ' + b[0], cx - .085 * mpp, bb[1], cx + .085 * mpp, bb[3], function () { ring(k); });
      });
      // now and then a bell rings by itself, a little while after you come in
      if (!calm() && Math.random() < .45) setTimeout(function () {
        if (cur !== 'kitchen' || !bells[0].isConnected) return;
        var k = Math.random() < .12 ? 8 : Math.floor(Math.random() * 8); ring(k, true);
        setTimeout(function () { if (cur === 'kitchen') say(k === 8 ? 'Did you hear that? Don’t look at the board. Look at me.' : 'There goes ' + BELLS[k][0] + '. Nobody here rang it. Nobody here ever does.'); }, 900);
      }, 5000 + Math.random() * 7000);
    })();
    // the dumbwaiter's box rides in its shaft (16 Dec): up when you send something, back down with the answer
    dwBox = at(L, 'back', 'rm-dwshaft', ...B('back', 'a-dw', [274, 264, 372, 474]), '<i class="rm-dwrope"></i><i class="rm-dwrope r"></i><b class="rm-dwbox"></b>').querySelector('.rm-dwbox');
    tap(L, 'back', 'The dumbwaiter', ...B('back', 'dumbwaiter', [266, 222, 380, 510]), function () { dumbwaiter(); });
    at(L, 'back', 'rm-spout', 220, 462, 250, 476);   // the pump's spout, and its water into the stone sink (21 Dec 2026: it gushed by the green door)
    var gush = at(L, 'back', 'rm-stream rm-gush', 239, 472, 246, 524), sink = at(L, 'back', 'rm-sinkwater', 184, 514, 330, 530), handle = at(L, 'back', 'rm-handle', ...B('back', 'a-handle', [640, 400, 750, 450]));
    function sinkShow() { sink.classList.toggle('on', !!ks.sink); }
    var pumping = false;
    tap(L, 'back', 'The stone sink and the hand pump. Tap to pump, or to pull the plug', ...B('back', 'sink', [380, 400, 770, 800]), function () {
      if (pumping) return;
      // 21 Dec, Marie hadn't seen it once at one in four: now it always comes up the first time, then two times in five
      if (ks.sink && (!ks.tent || Math.random() < .4) && !calm()) {
        ks.tent = 1; ks.sink = 0; ksave(); sink.classList.add('draining'); water(2.4, 800, .14, true);
        var sw = B('back', 'a-sink', [404, 540, 748, 588]), tc = (sw[0] + sw[2]) / 2, tt = img(L, 'back', 'kitchen-tentacle.png?v=1', tc - 106, sw[1] - 440, tc + 106, sw[1] + 12, 'rm-wctent rm-sway');   // one great arm up out of the plughole, standing in the sink (17 Dec, Marie)
        var thing = TAKE[spread] || 'a spoon'; lodgerTake(thing); tone(70, 1.4, 'sawtooth', .03, 45);
        setTimeout(function () { tt.classList.add('down'); }, 2200); setTimeout(function () { tt.remove(); sink.classList.remove('draining'); sinkShow(); }, 3200);
        say('Plug out, and the water goes, and something comes up the other way. It takes ' + thing + ' off the table and goes back down with it. The Lodger Below. It always gives things back, eventually. Check the drain in the yard.');
        return;
      }
      if (ks.sink) { ks.sink = 0; ksave(); sink.classList.add('draining'); water(2.4, 800, .14, true); setTimeout(function () { sink.classList.remove('draining'); sinkShow(); }, 2400);
        say(pick('sinkd', ['Plug out. It goes to the drain, then the sewer, then the harbour. Everything in Boston ends up in the harbour.', 'Empty. Rinse the jar before you put it back.'])); return; }
      pumping = true;
      [0, 1, 2].forEach(function (i) { setTimeout(function () { handle.classList.remove('pump'); void handle.offsetWidth; handle.classList.add('pump'); tone(220 - i * 30, .25, 'sine', .04, 120); }, i * 420); });
      setTimeout(function () { gush.classList.add('on'); water(2.6, 1300, .14); }, 1300);
      setTimeout(function () { gush.classList.remove('on'); ks.sink = 1; ksave(); sinkShow(); pumping = false; }, 3800);
      say(pick('pump', ['Hand pump. Three good pulls and it coughs up water, cold as a cellar.', 'Pump, pump, pump. There. The pipes in this house prefer to be asked nicely.']));
    });
    sinkShow();
  }

  /* ================= THE BATHROOM (off the landing) ================= */
  function bath(L) {
    /* Phase 1 of Keeping House (16 Dec 2026): the bathroom works. The geyser lights, the tub fills (hot if the geyser is lit,
       cold if not) and drains, the jug pours into the basin, the chain flushes. Everyone can use these; no numbers are shown.
       The state is kept in pec-bath so the house is as you left it. */
    var st = {}; try { st = JSON.parse(ls('pec-bath') || '{}'); } catch (e) {}
    function save() { ls('pec-bath', JSON.stringify(st)); }
    skyAt(L, 'left', ...B('left', 'window', [380, 130, 520, 330]), [10, 8, 10]);

    // the geyser: lit or not; hot water only when it's lit
    var gFlame = at(L, 'left', 'rm-gflame', ...B('left', 'a-gflame', [656, 306, 724, 374])), gGlow = at(L, 'left', 'rm-halo rm-gglow', ...(function (f) { return [f[0] - 80, f[1] - 70, f[2] + 80, f[3] + 70]; })(B('left', 'a-gflame', [656, 306, 724, 374])));
    function geyser() { gFlame.classList.toggle('off', !st.gey); gGlow.classList.toggle('off', !st.gey); }
    tap(L, 'left', 'A copper gas geyser: light with caution', ...B('left', 'geyser', [600, 150, 790, 540]), function () {
      st.gey = !st.gey; save(); geyser();
      if (st.gey) { tone(70, .3, 'sawtooth', .05, 40); setTimeout(function () { noise(1.2, 500, .14); }, 200);
        say(pick('gey', ['Whoomp. Hot water in ten minutes, eyebrows in a fortnight.', 'Turn the gas, count to three, strike the match. Never count to four.', 'Light with caution, it says. The last lodger read it afterwards.'])); }
      else { noise(.4, 900, .05); say(pick('geyo', ['Off. Good. It hums when it’s lit, and I don’t trust a thing that hums.', 'Gas off. The house breathes easier.'])); }
    });
    geyser();

    // the tub: the tap runs, the water rises to the rim, steam if hot; tap again to pull the plug
    var stream = at(L, 'front', 'rm-stream', ...B('front', 'a-stream', [622, 408, 638, 506])), surf = at(L, 'front', 'rm-surface', ...B('front', 'a-surface', [126, 490, 706, 512]));
    var steam = at(L, 'front', 'rm-steam', ...B('front', 'a-steam', [140, 300, 700, 500]), '<i></i><i></i><i></i><i></i><i></i>');
    var fog = at(L, 'right', 'rm-fog', ...B('right', 'mirror', [296, 136, 544, 364]), '<span>' + esc(pick('fog', ['hello', 'behind you', 'not yet', 'P. P.'])) + '</span>');
    function tub() {
      surf.classList.toggle('on', st.tub === 'full'); surf.classList.toggle('hot', st.tub === 'full' && !!st.hot);
      steam.classList.toggle('on', st.tub === 'full' && !!st.hot); fog.classList.toggle('on', st.tub === 'full' && !!st.hot);
    }
    var busy = false;
    tap(L, 'front', 'A claw-foot tub. Tap to run a bath, or to pull the plug', ...B('front', 'tub', [110, 500, 720, 810]), function () {
      if (busy) return; busy = true;
      if (st.tub === 'full') {
        water(3.2, 700, .16, true); surf.classList.add('draining');
        setTimeout(function () { st.tub = ''; st.hot = false; save(); surf.classList.remove('draining'); tub(); busy = false; }, 3200);
        say(pick('drain', ['Out it goes. All the way down to the harbour, eventually.', 'Plug pulled. Mind the jar; it doesn’t like the gurgle.']));
        return;
      }
      st.hot = !!st.gey; stream.classList.add('on'); water(5.5, st.hot ? 1500 : 2000, .12);
      say(st.hot ? pick('tubh', ['Hot water, thanks to the geyser. It takes an hour, usually. I hurried it.', 'Run it deep. The lion’s feet like it deep.']) : pick('tubc', ['Cold. Light the geyser if you want it hot.', 'Brr. That’s straight from the main. The geyser’s on the wall, if you’re brave.']));
      setTimeout(function () { stream.classList.remove('on'); st.tub = 'full'; save(); tub(); busy = false; if (st.hot) setTimeout(function () { say('Look at the mirror.'); }, 1800); }, 5200);
    });
    tub();
    // the specimen jar (16 Dec, Marie): lift it out of the tub and onto the console table, so you can have a proper bath
    var jarIn = { f: 'front', b: B('front', 'a-jarin', [320, 366, 480, 500]) }, jarOut = { f: 'back', b: B('back', 'a-jarout', [196, 464, 276, 544]) };
    var jarEl = null, jarTap = null;
    function jar() {
      if (jarEl) jarEl.remove(); if (jarTap) jarTap.remove(); var w = st.jar === 'out' ? jarOut : jarIn;
      jarEl = img(L, w.f, 'bath-jar.png?v=3d2', w.b[0], w.b[1], w.b[2], w.b[3], 'rm-bjar');
      jarTap = tap(L, w.f, st.jar === 'out' ? 'The specimen jar, on the console table. Tap to put it back in the tub.' : 'A specimen jar, standing in the bathtub. Tap to lift it out.', w.b[0], w.b[1], w.b[2], w.b[3], function () {
        if (st.tub === 'full' && st.jar !== 'out') { say(pick('jarw', ['It’s having a soak. Pull the plug first.', 'Not while it’s in the water. Drain the tub.'])); return; }
        st.jar = st.jar === 'out' ? '' : 'out'; save(); tone(300, .2, 'triangle', .02); jar();
        say(st.jar === 'out' ? pick('jarout', ['There. The tub is yours. Light the candles, run it hot, and don’t look at the jar.', 'Rule one: no specimens in the bathtub. You’ve restored order.']) : 'Back it goes. It missed the tub. Don’t ask me how I know.');
      });
    }
    jar();
    tap(L, 'front', 'Candles on the rim of the bath', ...B('front', 'candles', [130, 420, 210, 500]), function () { say('Lit for you. A bath by candlelight, a glass of something green, and a book you’re not supposed to get wet.'); });
    tap(L, 'front', 'Botanical plates: foxglove and belladonna', ...B('front', 'plate1', [60, 80, 230, 320]), function () { say('Digitalis. One leaf steadies the heart and two stop it. I hang it where I can see it from the bath.'); });
    tap(L, 'front', 'A botanical plate: deadly nightshade', ...B('front', 'plate2', [594, 80, 764, 320]), function () { say('Belladonna. Ladies dropped it in their eyes to make their pupils large and lovely. Some of them went blind. They were very lovely.'); });
    tap(L, 'front', 'A shelf of bath oils in coloured glass, and a fern', ...B('front', 'oils', [260, 230, 560, 304]), function () { if (window.PeculiariumPotion) window.PeculiariumPotion('bathoil', 'Rose oil, lavender oil, bergamot, and one small brown bottle at the end that Petunia keeps an eye on.'); });
    tap(L, 'back', 'A console table: flowers, bath oils, a powder box, a candle, and towels', ...B('back', 'console', [26, 500, 290, 800]), function () { say(pick('cons', ['Fresh towels on the shelf. Warm ones, if the geyser’s been on.', 'Lavender, rose and bergamot. The flowers are from the glasshouse; they’re only slightly poisonous.', 'Help yourself to the powder. It’s rice powder. The other box is arsenic. The other box is not here.'])); });
    tap(L, 'back', 'A little painting of the sea at dusk, signed P.P.', ...B('back', 'painting', [60, 330, 230, 470]), function () { say('Mine. I painted it from the window at Nahant. The ship on the horizon wasn’t there. I painted it anyway.'); });

    // the washstand: pour the jug into the basin; tap again to tip it out
    var pour = at(L, 'right', 'rm-pour', ...B('right', 'a-pour', [396, 392, 466, 470])), basin = at(L, 'right', 'rm-basin', ...B('right', 'a-basin', [318, 452, 434, 482]));
    function bowl() { basin.classList.toggle('on', !!st.basin); }
    tap(L, 'right', 'A washstand, basin and jug. Tap to pour, or to empty the basin', ...B('right', 'washstand', [250, 380, 590, 800]), function () {
      if (st.basin) { st.basin = 0; save(); bowl(); water(1.2, 1100, .1, true); say('Into the slop pail. Somebody else carries it down.'); return; }
      pour.classList.add('on'); water(1.8, 2400, .1);
      setTimeout(function () { pour.classList.remove('on'); st.basin = 1; save(); bowl(); }, 1800);
      say(pick('basin', ['Cold water in the jug. Hot water from the geyser, if you’re brave.', 'Wash your hands. You’ve been touching things in this house.']));
    });
    bowl();
    // write in the mirror (16 Dec, Marie): your words in the steam, and after a moment, an answer underneath
    tap(L, 'right', 'The mirror over the washstand. Tap to write in the steam.', ...B('right', 'mirror', [280, 120, 560, 380]), function () { mirrorWrite(fog, function () { tub(); }); });
    tap(L, 'right', 'Towels on a brass rail', ...B('right', 'towels', [640, 290, 800, 520]), function () { say('The red one’s Atticus’s. He doesn’t use it. He doesn’t need to dry off. Don’t ask.'); });
    tap(L, 'right', 'A shelf: soap, a razor, a little brown bottle', ...B('right', 'shelf', [40, 390, 200, 470]), function () { say('Carbolic soap, a cutthroat razor, and laudanum. A Victorian bathroom in three objects.'); });

    // the WC: pull the chain
    var chain = at(L, 'left', 'rm-chain', ...B('left', 'a-chain', [252, 196, 268, 486]), '<i></i>');
    tap(L, 'left', 'The water closet. Tap to pull the chain', ...B('left', 'wc', [80, 110, 300, 800]), function () {
      chain.classList.remove('pull'); void chain.offsetWidth; chain.classList.add('pull');
      tone(900, .05, 'square', .02); setTimeout(function () { water(2.6, 1600, .22, true); }, 250);
      var back = Math.random() < .17;
      if (back) setTimeout(function () { [0, 1, 2].forEach(function (k) { setTimeout(function () { tone(120 - k * 20, .3, 'sine', .04, 70); }, k * 320); }); say('…It flushed back. That’s just the pipes. Probably.'); }, 3200);
      else say(pick('wc', ['Pull the chain firmly. Then step back. It has opinions.', 'Mr. Crapper’s patent. Well, one of his. The man had a lot of patents.', 'The pipes have a lot to say.']));
    });
    tap(L, 'left', 'A small window, frosted', ...B('left', 'window', [380, 130, 530, 340]), function () { say('Frosted, so the neighbours can’t see in. They try anyway.'); });
    tap(L, 'back', 'The door, back to the landing', ...B('back', 'door', [300, 160, 524, 800]), function () { creak(); go('land', 'door'); });
    tap(L, 'back', 'A dressing gown on a hook', ...B('back', 'gown', [550, 240, 700, 700]), function () { say('Mine. Silk, from a widow who no longer needed it. She insisted.'); });
    tap(L, 'back', 'The linen basket', ...B('back', 'basket', [712, 640, 810, 800]), function () { say('Sheets. Clean ones. The clean ones go on the bottom.'); });

    /* the plumbing has opinions (16 Dec, Marie): now and then a tentacle comes up out of the WC and gets in the way until you push it
       back down and shut the lid; a snake coils up out of the tub drain; spiders run down the shower curtain (or moths, with the switch).
       One of the three, about one visit in four. Each dealt with counts for Keeping House (pec-plumbing). Calm mode: no crawling. */
    var plum = {}; try { plum = JSON.parse(ls('pec-plumbing') || '{}'); } catch (e) {}
    function settled(what) { plum[what] = (plum[what] || 0) + 1; plum.n = (plum.n || 0) + 1; ls('pec-plumbing', JSON.stringify(plum)); if (window.PeculiariumGames && window.PeculiariumGames.note) try { window.PeculiariumGames.note('plumbing'); } catch (e) {} }
    var r = Math.random(), moths = ls('pec-moths') === '1';
    if (r < .1 || /[?&]tentacle=1/.test(location.search)) {
      var bw = B('left', 'a-bowl', [120, 560, 260, 640]), up = true;
      var tcx = (bw[0] + bw[2]) / 2, tb = [tcx - 100, bw[1] - 400, tcx + 100, bw[1] + 22];   // one great arm up out of the bowl (17 Dec, Marie: the single tentacle everywhere)
      var t = img(L, 'left', 'kitchen-tentacle.png?v=1', tb[0], tb[1], tb[2], tb[3], 'rm-wctent' + (calm() ? '' : ' rm-sway'));
      tone(80, 1, 'sawtooth', .03, 50); water(1.2, 300, .1);
      var t1 = tap(L, 'left', 'A tentacle, up out of the water closet. Push it back down.', tb[0], tb[1], tb[2], tb[3], function () {
        if (!up) return; up = false; t.classList.add('down'); water(1.4, 260, .14, true); tone(60, .6, 'sine', .05, 40);
        say('Down it goes, with a noise like a boot leaving mud. Now shut the lid, quickly.');
        var lid = tap(L, 'left', 'The lid of the water closet. Shut it.', bw[0] - 20, bw[1] - 40, bw[2] + 20, bw[3] + 30, function () {
          lid.remove(); t.remove(); t1.remove(); tone(220, .08, 'square', .05); settled('tentacle');
          say(pick('lidd', ['Lid down. Atticus calls it the Lodger Below. It pays its rent in lost things. Rule eight: keep the lid down.', 'Shut. It’ll sulk in the pipes for a day or two. Don’t flush the good spoons.']));
        });
      });
      setTimeout(function () { if (up) say('Something has come up the pipes. It’s fond of the towels. Push it back down before it takes one.'); }, 900);
    } else if (r < .18) {
      var dr = B('front', 'a-drain', [210, 600, 260, 620]);
      var sn = at(L, 'front', 'rm-snake' + (calm() ? ' calm' : ''), dr[0] - 40, dr[1] - 120, dr[2] + 80, dr[3] + 10, '<img alt="" src="' + A + 'bath-snake.png?v=3d1">');
      var st1 = tap(L, 'front', 'A snake, coiled up out of the bath drain. Coax it back down, then put the plug in.', dr[0] - 40, dr[1] - 120, dr[2] + 80, dr[3] + 10, function () {
        sn.classList.add('down'); st1.remove(); tone(300, .4, 'sine', .02, 120); setTimeout(function () { sn.remove(); water(.8, 900, .08, true); settled('snake'); say('Back down the drain, and the plug in after it. It wasn’t poisonous. Probably. Petunia says it’s a garter snake. Atticus says it’s Gerald.'); }, 900);
      });
      say('Hiss. There’s a snake in the bath. Not mine. It came up the drain.');
    } else if (r < .26) {
      var cu = B('front', 'a-curtain', [60, 160, 120, 560]);
      var sp = at(L, 'front', 'rm-spiders' + (moths ? ' moths' : '') + (calm() ? ' calm' : ''), cu[0] - 30, cu[1], cu[2] + 60, cu[3], new Array(9).join('<i></i>'));
      var st2 = tap(L, 'front', moths ? 'Moths, fluttering out of the shower head' : 'Spiders, running down the shower curtain from the shower head', cu[0] - 30, cu[1], cu[2] + 60, cu[3], function () {
        st2.remove(); water(2.2, 2600, .12); sp.classList.add('gone'); setTimeout(function () { sp.remove(); }, 1200); settled('spiders');
        var f = card('<h2>The shower</h2><p class="rm-hand">' + (moths ? 'Rinsed away. The moths go up the chimney, offended.' : 'Rinsed off and down the drain. They’ll be back; they like the damp.') + '</p>' +
          '<div class="rm-btns"><button type="button" class="soc-btn" data-m="1">' + (moths ? 'Spiders again, please' : 'From now on, moths instead of spiders') + '</button></div>');
        f.querySelector('[data-m]').addEventListener('click', function () { ls('pec-moths', moths ? null : '1'); closeFrame(); say(moths ? 'Spiders it is. Brave of you.' : 'Moths from now on. Petunia says they’re more decorative anyway.'); });
      });
      say(moths ? 'The shower head coughs, and out come moths. Dozens.' : 'The shower head coughs, and out come spiders. Lots. Turn it on to rinse them away.');
    }
  }


  /* ================= THE LIBRARY (off the parlor) ================= */
  /* ================= THE LIBRARY, built in 3D (16 Dec 2026: tools/room3d_library.py), with Petunia's bar cart ================= */
  var BAR = [['port', 'Port, in the crystal decanter'], ['amontillado', 'Amontillado'], ['madeira', 'Madeira'], ['absinthe', 'Absinthe, with the slotted spoon'],
    ['gin', 'Old Tom gin'], ['cherry', 'Cherry brandy'], ['chartreuse', 'Chartreuse'], ['resurrect', 'The Resurrectionist (hers)'], ['dust', 'Graveyard Dust (hers)'], ['ethanol', 'Spirits of wine, 190 proof']];
  function barCart() {
    var f = card('<h2>The bar cart</h2><p class="rm-hand">Brass and mahogany, and a little sticky. Help yourself. Some of these are hers, and she’ll know.</p><div class="rm-btns rm-bar">' +
      BAR.map(function (d) { return '<button type="button" class="soc-btn" data-d="' + d[0] + '">' + esc(d[1]) + '</button>'; }).join('') + '</div>');
    f.querySelectorAll('[data-d]').forEach(function (b) { b.addEventListener('click', function () { closeFrame(); pour(b.getAttribute('data-d')); }); });
  }
  function pour(id) { tone(900, .15, 'sine', .02, 600); setTimeout(function () { noise(.5, 1800, .03); }, 120); if (window.PeculiariumPotion) window.PeculiariumPotion(id, 'From the bar cart in the library.'); }
  function library(L) {
// (the earlier 3D Petunia stood here from 21 to 27 Dec 2026; Marie took her out when the new one moved to the front parlor)
    var shelf = function () { if (window.PeculiariumShelves) { window.PeculiariumShelves.open('library'); return; } say('Anatomy, law, folklore, ghost stories, and three copies of Gray’s.'); };
    var defs = {
      shelves: ['Shelves of books, floor to ceiling. Tap to read them.', shelf], 'shelves-r': ['More shelves. Tap to read them.', shelf],
      lectern: ['A great book open on a lectern', function () { card('<h2>The Footnotes</h2><p class="rm-hand">Everything that didn’t fit in an episode ends up written in here: the dates, the doubts, the bits I can’t prove.</p><p><a class="soc-btn" href="transcripts.html">Read the transcripts</a></p>'); }],
      ladder: ['The rolling library ladder', function () { tone(300, .5, 'sawtooth', .015, 200); say(pick('lad', ['It rolls. Wheee. Don’t do that again.', 'The top shelf is where I keep the books I don’t want Atticus reading. He floats. It doesn’t help.'])); }],
      catalogue: ['The card catalogue: every room, person, episode and curious thing in the house, cross-referenced', function () { openFrame('catalogue.html?embed=1', 'The card catalogue'); }],   // the whole house on cards (Marie, 23 Dec); transcripts are filed under Episodes
      drawers: ['The reference drawers: every source, for every episode', function () { openFrame('sources.html?embed=1', 'The reference shelf'); }],
      chair: ['A wing chair by a lamp', function () { say(pick('wing', ['My chair. It’s still warm. I haven’t been in it.', 'Sit. Read. Pour yourself something from the cart; the lamp stays lit as long as you do.'])); }],
      barcart: ['Petunia’s bar cart: decanters, bottles, the absinthe spoon', barCart],
      doors: ['The doors, back to the hall', function () { creak(); go('hall', 'door'); }],
      swing: ['A bookcase that swings: through to the séance parlor', function () { tone(70, 1.4, 'sawtooth', .02, 50); fade('The bookcase swings back on its hinge…', function () { build('parlor'); }); }],
      case: ['A glass case, chained: not for lending', function (b) {
        if (mayEnter('occult')) { tone(70, 1.2, 'sawtooth', .02, 50); fade('The chain falls loose for you. The case swings back…', function () { build('occult'); }); return; }
        b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
        say(pick('restr', ['Not for lending. Not for reading, mostly. One of them is bound in something it shouldn’t be.', 'The chain isn’t to keep you out. Think about that.', 'Locked. Ask again in February.']));
      }],
      window: ['A tall window, with a seat', function () { say('The street. The lamplighter, the late cab, and once, a man carrying a coffin on his own. I didn’t ask.'); }]
    };
    BAR.forEach(function (d) { defs[d[0]] = [d[1] + ', on the bar cart', function () { pour(d[0]); }]; });
    hotTaps(L, 'library', defs, function (j) {
      var w = (j.faces.left || {}).window; if (w) skyAt(L, 'left', w[0], w[1], w[2], w[3], [18, 14, 12]);    // the live sky behind the panes
    });
  }

  /* ================= THE SOCIETY ROOM (behind the Lantern & Lancet cupboard) ================= */
  /* ================= THE SOCIETY ROOM, built in 3D (16 Dec 2026: tools/room3d_society.py) =================
     The taps come from assets/rooms/society-hot.json, which Blender writes: where each thing landed on each face. */
  function society(L) {
    var RINGS = ['An iron ring let into the floor, with a chain and an open shackle', function () { noise(.35, 900, .06); tone(180, .3, 'triangle', .03, 150); say(pick('shk3', ['For demonstrations. The Society believes in hands-on learning.', 'Some members volunteer for the demonstrations. They come back, too. Some of them more than once.', 'Resurrection men delivered, and sometimes the delivery wasn’t quite finished being alive. Hence the rings.', 'They’re open. That’s the polite way to leave them.'])); }];
    hotTaps(L, 'society', {
      crest: ['The crest of the Lantern & Lancet', function () { say('A lantern to see by and a lancet to find out. That’s the whole of it. The motto is in Latin and means roughly “we looked.”'); }],
      table: ['The long table, set for a meeting', function () { say(pick('soct', ['Places laid for everyone. Nobody sits at the head. That chair is for whoever finds the next story.', 'The candles are always lit before anyone arrives. Nobody admits to lighting them.', 'Mahogany. You can see your face in it, and on meeting nights, other faces.'])); }],
      headchair: ['The chair at the head of the table', function () { say('Empty. It belongs to whoever brings the next story. Sit in it and you’d better have one.'); }],
      reviver: ['A decanter, on the table: Corpse Reviver', function () { if (window.PeculiariumPotion) window.PeculiariumPotion('reviver', 'Corpse Reviver, for after meetings. Brandy, vermouth, and something Petunia adds from a dropper.'); }],
      'portrait-warren': ['A portrait: Dr. John Collins Warren', function () { say('Warren. He held the knife at the first operation under ether, across the river in 1846, and said “Gentlemen, this is no humbug.” We drink to him.'); }],
      'portrait-morton': ['A portrait: William Morton', function () { say('Morton, the dentist who held the ether. He spent the rest of his life trying to get paid for it. We drink to him too, a little less.'); }],
      'ether-painting': ['A painting: the first operation under ether', function () { say('The Ether Dome, October 1846. Episode three, if you were listening. The man on the table felt nothing, and said so afterwards.'); }],
      robes: ['The members’ robes, hooded, on their pegs', function () { say(pick('robe', ['One for each member. The hoods are for dramatic effect. The Society is very keen on dramatic effect.', 'Crimson for officers, black for the rest. Nobody remembers voting on that.', 'Put one on. Not that one. That one’s mine.'])); }],
      instruments: ['A glass case of surgical instruments', function () { say(pick('inst', ['The amputation saw, the trephine for the skull, bone forceps, the long catlin knife, the mallet, a tourniquet. All clean. Mostly.', 'Before ether, a surgeon was judged by his speed. Robert Liston took a leg off in under three minutes.', 'Don’t tap the glass. They wake up.'])); }],
      slab: ['The dissection table: zinc, with a drain', function () { tone(320, .6, 'sine', .02, 300); say(pick('dslab', ['For demonstrations. The Society believes in learning by looking.', 'Zinc. It cleans up beautifully. The drain runs into the bucket, and the bucket runs into the garden.', 'The sheet is folded. That means it’s free tonight.'])); }],
      ring1: RINGS, ring2: RINGS, ring3: RINGS, ring4: RINGS,
      roll: ['The roll of members', function () {
        var So = window.PeculiariumSociety, p = So && So.shelf && So.shelf();
        if (p && p.then) p.then(function (j) { var n = ((j && j.cups) || []).length; say(n ? 'The roll. ' + n + (n === 1 ? ' name' : ' names') + ' signed in ink, and a few in something darker.' : 'The roll. Your name will go on it, near the top. The ink’s still wet.'); }).catch(function () { say('The roll. The ink’s still wet.'); });
        else say('The roll. Your name will go on it, near the top. The ink’s still wet.');
      }],
      ballot: ['A ballot box, a black ball and a white', function () { tone(200, .3, 'square', .03); say('Black ball, white ball. We vote on what to look into next. The black balls always win.'); }],
      backdoor: ['The back of the cupboard: out to the hall', function () { tone(90, 1.4, 'sawtooth', .02, 60); fade('Back through the cupboard…', function () { build('hall'); }); }],
      ppdoor: ['A door marked P. P., private', function (b) {
        if (ls('pec-curator') === '1') { creak(); go('private', 'door'); return; }
        b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); say('Only Petunia goes in there. Stay out.');
      }],
      minutes: ['The minute book, on its lectern', function () { say('The minutes of every meeting. Item one, every time: “Atticus moved that the meeting be held at midnight. Carried.”'); }],
      radiator: ['A radiator, ticking', function () { tone(400, .1, 'square', .02); say('The furnace is in the cellar, and Atticus is in charge of it. The radiators knock when he’s pleased.'); }],
      gasolier: ['The gasolier, wired for electric bulbs', function () { say('It was gas until 1911. Atticus wired it himself. It only shocks people he doesn’t like.'); }],
      candelabrum1: ['A candelabrum', function () { say('Beeswax. Tallow smells of the butcher’s, and we have enough of that downstairs.'); }],
      candelabrum2: ['A candelabrum', function () { say('Three candles each end. Six for a meeting, one for a vigil.'); }]
    });
  }

  /* ================= PETUNIA'S ROOMS (Marie's devices only) ================= */
  /* ================= PETUNIA'S ROOMS, built in 3D (16 Dec 2026: tools/room3d_private.py) ================= */
  function privateRooms(L) {
    var POTS = ['wake', 'sleep', 'forget', 'nightshade'], NTH = ['first', 'second', 'third', 'one she won’t talk about'], defs = {
      bed: ['A four-poster bed with black velvet hangings', function () { say(pick('pbed', ['Black hangings. They hide the dust and the bloodstains, and they look marvellous.', 'The dent at the foot is Vesalius. He thinks this is his room. He is not entirely wrong.'])); }],
      cuff: ['A ring in the floor at the foot of the bed, a chain, and a cuff lined in red velvet', function () { noise(.2, 1300, .03); say(pick('shk4', ['Velvet-lined. I’m not a monster. Well. Not in that respect.', 'That’s not for experiments. Or not that kind.', 'You weren’t meant to notice that. Now you’ve noticed, don’t mention it to Atticus. He blushes, and it’s very slow.'])); }],
      skull: ['A skull, made into a candle lamp', function () { say('Yorick. Not that one. Another one. He doesn’t mind the candle.'); }],
      dressing: ['Her toilette: carved mahogany, poppies and petunias, a moth over the mirror, the hatpins', function () { say(pick('hat', ['Hatpins, nine inches, sharpened. A lady walking home alone in 1890 needed more than a smile.', 'Powder, rouge, and something in a green jar I don’t put on my face.', 'From Nancy, 1902. The carver gave me poppies and moths without being asked. I tipped him well and never went back.', 'Petunias along the apron. I didn’t order those. I suspect the dealer of a sense of humour; I suspect my aunt of telling him.', 'The mirror tilts. I keep it tipped down. You see your hands first that way, which is the part of me I’d rather you watched.'])); }],
      /* 22 Dec 2026 (Marie): behind the gowns, on her devices, the wardrobe's back opens on the void with the board (lab/board.html) */
      wardrobe: ['The wardrobe, one door open on her gowns', function () {
        if (!curator()) { say(pick('ward', ['The good black dress, the better black dress, and the one I was buried in. Joke. Mostly.', 'The costumes. Every one of them has a story; two of them have stains.'])); return; }
        creak(); card('<h2>The wardrobe</h2><p class="rm-hand">The good black dress, the better black dress, the burgundy. Behind them the back panel isn’t there. There’s no draught, no smell, no sound. Only dark, and a long way off, a lamp with a coloured shade, left on for somebody.</p>' +
          '<p><button type="button" class="soc-btn rm-board">Push past the gowns</button></p>');
        var b = document.querySelector('.rm-board'); if (b) b.addEventListener('click', function () { closeFrame(); tone(60, 2.5, 'sine', .03, 50);
          fade('Past the gowns…', function () { location.href = 'lab/board.html'; }); });
      }],
      door: ['The door, back to the Society room', function () { creak(); go('society', 'door'); }],
      // (the brass EXPERIMENTS plate was here until 26 Dec; that room is the front parlor now, off the hall)
      strongbox: ['A strongbox marked Parcels', function () { say('The parcels. Mine to open.'); }],
      desk: ['The writing desk: the scripts', function () { card('<h2>The writing desk</h2><p class="rm-hand">The scripts, the season plan, the parcels, the post. Everything that runs the place.</p><p><a class="soc-btn" href="backstage-7q2x.html">Open the drawer: backstage</a></p>'); }],
      cage: ['A birdcage with a very small skeleton in it', function () { tone(1800, .15, 'sine', .03); setTimeout(function () { tone(2100, .15, 'sine', .03); }, 180); say('Pip. He still sings, on the anniversary. Don’t ask which anniversary.'); }],
      chaise: ['A chaise longue, and a book left face down: Poe', function () { say('Poe: Tales of Mystery and Imagination. I keep him face down so he can’t see what I get up to.'); }],
      window: ['A window, curtains half drawn', function () { say('Across the way, a window that’s always lit and never has anyone in it. I watch it as much as it watches me.'); }]
    };
    POTS.forEach(function (id, i) { defs['potion' + (i + 1)] = ['Her potions', function () { if (window.PeculiariumPotion) window.PeculiariumPotion(id, 'Her restoratives. One to wake, one to sleep, one to forget she needs the other two. This is the ' + NTH[i] + '.'); }]; });
    sheeted(L);
    hotTaps(L, 'private', defs, function (j) { var w = (j.faces.left || {}).window; if (w) skyAt(L, 'left', w[0], w[1], w[2], w[3], [20, 12, 12]); });
  }

  /* Petunia herself, under a dust sheet until she has clothes (Marie, 28 Dec: out of the front parlor and into her own rooms for now). She stands beside the
     birdcage: 36 pictures of her from all round (tools/parlor_petunia.py); a tap has her say something and turn a little further round. */
  function sheeted(L) {
    var D = A + 'petunia-turn/', n = 0, v = visit, turning = 0, src = function (i) { return D + ('0' + i % 36).slice(-2) + '.webp?v=2'; };
    at(L, 'left', 'rm-img rm-sheet-sh', 78, 704, 252, 736);
    var fig = at(L, 'left', 'rm-img rm-sheeted', 62, 352, 267, 721, '<img alt="" src="' + src(0) + '">'), im = fig.querySelector('img');
    tap(L, 'left', 'Petunia, under a dust sheet', 104, 380, 225, 716, function () {
      say(pick('sheet', ['Don’t stare. I’m between gowns. The burgundy is at the dressmaker’s, being argued with.', 'A dust sheet. It’s what one wears when one is being altered.', 'Go on, walk round. Everyone does. The back is just as finished as the front.',
        'If one more person says “boo” to me, I shall say it back, and I’ve had more practice.', 'I am not a ghost. The ghosts have complained about it.', 'I’m told I look like a covered birdcage. Caruso agrees. Caruso can mind his own business.']));
      if (turning) return; var to = n + 6, left = 6;
      if (calm()) { n = to; im.src = src(n); return; }
      turning = 1; (function step() { if (v !== visit || !document.body.contains(im)) return; if (!left--) { turning = 0; return; } var i = new Image(); i.onload = i.onerror = function () { n++; im.src = i.src; setTimeout(step, 90); }; i.src = src(n + 1); })();
    });
  }

  /* ================= THE GLASSHOUSE (off the kitchen) ================= */
  function glasshouse(L) {
    // 16 Dec: rebuilt in 3D, tools/room3d_glass.py; the sky shows through every pane
    ['front', 'right', 'left', 'ceiling'].forEach(function (f, i) { skyAt(L, f, 0, 0, 824, f === 'ceiling' ? 824 : 820, i === 0 ? [24, 10, 9] : null); });
    var gt = B('front', 'a-tent', [560, 251, 824, 648]), gx = (gt[0] + gt[2]) / 2; img(L, 'front', 'glass-tentacle.png?v=4', gx - 95, gt[3] - 395, gx + 95, gt[3] + 10, 'rm-sway');   // one great arm, planted (17 Dec)
    // 25 Dec 2026: this is the lantern for the tunnel walk (pec-lantern). Until now nothing in the house gave one, so nobody could reach the culvert.
    var lanternAsked = false;
    T3(L, 'lantern', 'A lantern hanging from the roof', function () {
      if (ls('pec-lantern') === '1') { say(pick('glantern', ['You have it already. Mind the wick, and mind what you point it at.', 'Paraffin. It keeps the frost off the belladonna on the bad nights. The tentacled one leans toward it.'])); return; }
      if (!lanternAsked) { lanternAsked = true; say('Paraffin. It keeps the frost off the belladonna on the bad nights. The tentacled one leans toward it. Tap it again if you mean to borrow it.'); return; }
      ls('pec-lantern', '1'); chime(); say('Take it, then. It wants to go below; lanterns do. Have it back before the frost.');
    });
    // the arm itself answers too, not just its pot (21 Dec 2026, Marie: tapping the tentacle did nothing)
    tap(L, 'front', 'A great tentacle, standing up out of its pot: do not feed', gx - 95, gt[3] - 395, gx + 95, gt[3] - 60, function () { var u = document.querySelector('[aria-label="Something with tentacles, in a big pot: do not feed"]'); if (u) u.click(); });
    T3(L, 'tentacle', 'Something with tentacles, in a big pot: do not feed', function (b) {
      var t = L.front.querySelector('.rm-sway'); if (t) { t.classList.remove('grab'); void t.offsetWidth; t.classList.add('grab'); }
      tone(80, .8, 'sawtooth', .025, 50);
      say(pick('tent', ['Atticus brought it back from somewhere he won’t name. It isn’t in any book. Don’t feed it.', 'It likes you. That’s not good news.', 'It ate a sparrow on Tuesday. And a glove. The glove was still on someone.']));
    });
    T3(L, 'foxglove', 'Foxglove', function () { say('Foxglove. Digitalis. A little steadies a failing heart; a little more stops it. Doctors learned the dose from a Shropshire herb woman.'); });
    T3(L, 'belladonna', 'Belladonna, with black berries', function () { say('Belladonna. Ladies put the juice in their eyes to make the pupils big and dark. Very fetching. Rather blinding.'); });
    T3(L, 'mandrake', 'A mandrake, with a face', function () { tone(900, .6, 'sawtooth', .02, 1400); say('Don’t pull it up. The old herbals say its scream kills whoever hears it. I’ve never tested it. I’ve been tempted.'); });
    T3(L, 'poppies', 'Red poppies', function () { say('Papaver somniferum. Laudanum, morphine, sweet dreams and no waking. Every Victorian medicine cabinet had a little of this.'); });
    T3(L, 'wolfsbane', 'Wolfsbane', function () { say('Wolfsbane. Aconite. Poisonous enough that you should wear gloves to pick it. Werewolves are said to dislike it. I haven’t asked one.'); });
    T3(L, 'pitchers', 'Pitcher plants', function () { say('Pitcher plants. Insects go in. Insects don’t come out. I find them restful.'); });
    /* tending (16 Dec, Marie): water, feed and mist; sow seeds from the cabinet and watch them come up over the next days.
       Kept in pec-glass: { w: day watered, f: day fed, sown: [[seedIndex, day sown], ...] }. Nothing dies; plants only sulk. */
    var gs = {}; try { gs = JSON.parse(ls('pec-glass') || '{}'); } catch (e) {}
    function gsave() { ls('pec-glass', JSON.stringify(gs)); }
    var today = Math.floor(Date.now() / 864e5);
    function thirsty() { return !gs.w || today - gs.w >= 2; }
    T3(L, 'can', 'A watering can. Tap to water the glasshouse.', function () {
      water(2.4, 2600, .1); if (!thirsty()) { say('They’ve had plenty. Drown a belladonna and it sulks for a week.'); return; }
      gs.w = today; gsave(); say(pick('wat', ['Rainwater, from the butt by the door. The foxgloves perk up; the mandrake pretends it didn’t need it.', 'Watered. The tentacled one gets something else. Don’t ask what.']));
    });
    T3(L, 'bonemeal', 'A sack of bone meal by the door. Tap to feed the plants.', function () {
      if (gs.f && today - gs.f < 3) { say('Fed already. Too much bone meal and the roses start asking for more.'); return; }
      gs.f = today; gsave(); noise(.6, 600, .05); say('Bone meal, from downstairs. Ground fine. I don’t tell the roses where it came from, and they don’t ask.');
    });
    T3(L, 'ferns', 'The fern case. Tap to mist the ferns.', function () { noise(.8, 4000, .03); say(pick('mist', ['Misted. Fern madness, they called it in the 1850s: every parlor in Boston had a case like this.', 'They like it damp and dim. So do I.'])); });
    T3(L, 'tools', 'A tool board: the shears, a trowel, a hand fork, gloves and a dibber', function () { say('The shears are back on their nail, where they belong. They were floating. I asked them not to.'); });
    // the plants say if they're thirsty
    if (thirsty()) setTimeout(function () { if (cur === 'glass') say('The foxgloves are drooping. The watering can is by the bench.'); }, 4000);
    // the seed cabinet
    var SEEDS = [['Mandragora officinarum', 'Mandrake', 'Plant it at night. When it’s pulled, it screams. Use cotton wool in your ears, or a dog. I prefer cotton wool.'],
      ['Aconitum napellus', 'Wolfsbane', 'Monkshood. A purple helmet of a flower, and every part of it will stop your heart.'],
      ['Atropa belladonna', 'Deadly nightshade', 'Beautiful lady. Three berries for a child, ten for a grown man.'],
      ['Digitalis purpurea', 'Foxglove', 'Dr. Withering found the heart medicine in it in 1785, from a Shropshire herb woman’s recipe.'],
      ['Papaver somniferum', 'Opium poppy', 'Sleep-bringing. Laudanum starts here, and so do a great many sad stories.'],
      ['Hyoscyamus niger', 'Henbane', 'Hag’s herb. Witches’ flying ointment, if you believe the trials. I believe the trials believed it.'],
      ['Datura stramonium', 'Thorn apple', 'Jimsonweed. Jamestown soldiers ate it in 1676 and spent eleven days being very silly.'],
      ['Conium maculatum', 'Hemlock', 'Socrates. Purple spots on the stem. Smells of mice.'],
      ['Artemisia absinthium', 'Wormwood', 'For the absinthe. The green fairy starts as a grey-green leaf.'],
      ['Valeriana officinalis', 'Valerian', 'For sleep. Smells of old socks. Vesalius rolls in it.'],
      ['Ricinus communis', 'Castor bean', 'Castor oil from the seed. Something much worse from the seed as well.'],
      ['Tanacetum parthenium', 'Feverfew', 'For headaches. One of the few things in here that only helps.']];
    var tray = at(L, 'right', 'rm-tray', ...B('right', 'a-tray', [314, 592, 546, 648]));
    function trayDraw() {
      var sown = gs.sown || [];
      tray.innerHTML = sown.slice(-6).map(function (sv, i) {
        var age = today - sv[1], h = age < 1 ? 0 : age < 3 ? 14 : 30;
        return '<i style="left:' + (8 + i * 16) + '%;--h:' + h + 'px"' + (age >= 3 ? ' class="grown"' : '') + '></i>';
      }).join('');
    }
    trayDraw();
    function cabinet() {
      var sown = gs.sown || [];
      card('<h2>The seed cabinet</h2><p class="rm-hand">Rare, medicinal and poisonous, a drawer for each. Pick one and sow it in the tray; come back over the next few days to see what comes up.</p>' +
        (sown.length ? '<p class="rm-hand">In the tray: ' + sown.slice(-6).map(function (sv) { var age = today - sv[1]; return SEEDS[sv[0]][1] + (age < 1 ? ' (just sown)' : age < 3 ? ' (a seedling)' : ' (up and growing)'); }).join(', ') + '.</p>' : '') +
        '<div class="rm-drawers">' + SEEDS.map(function (sd, i) { return '<button type="button" class="rm-drawer" data-s="' + i + '"><b>' + sd[1] + '</b><small>' + sd[0] + '</small></button>'; }).join('') + '</div>');
      Array.prototype.forEach.call(document.querySelectorAll('.rm-drawer[data-s]'), function (b) { b.addEventListener('click', function () {
        var i = +b.getAttribute('data-s'), sd = SEEDS[i];
        card('<h2>' + sd[1] + '</h2><p class="rm-hand"><i>' + sd[0] + '</i></p><p>' + sd[2] + '</p><p><button type="button" class="soc-btn rm-sow">Sow a few in the tray</button> <button type="button" class="soc-btn rm-back">Back to the cabinet</button></p>');
        document.querySelector('.rm-back').addEventListener('click', cabinet);
        document.querySelector('.rm-sow').addEventListener('click', function () {
          gs.sown = (gs.sown || []).concat([[i, today]]).slice(-6); gsave(); trayDraw(); closeFrame(); tone(600, .2, 'triangle', .02);
          say('Sown. Water them, and give them a day or two. ' + (i === 0 ? 'Don’t be here when the mandrake comes up.' : 'They’ll come up when they’re ready, not when you are.'));
        });
      }); });
    }
    T3(L, 'cabinet', 'A seed cabinet: rare, medicinal and poisonous seeds. Tap to open it.', function () { tone(160, .4, 'sawtooth', .012, 120); cabinet(); });
    T3(L, 'door', 'The glazed door, back to the kitchen', function () { creak(); go('kitchen', 'door'); });
    T3(L, 'aloe', 'Aloe', function () { say('Aloe, for burns. In this house there are a lot of burns.'); });
    // 21 Dec 2026 (Marie: "a big lush cannabis plant... because Petunia absolutely would"), by the door, in front of the aloe
    img(L, 'back', 'glass-cannabis.png?v=1', 505, 362, 786, 799, 'rm-cannabis');
    tap(L, 'back', 'A big, lush cannabis plant in a terracotta pot', 530, 380, 760, 792, function () {
      tone(330, .25, 'sine', .015);
      say(pick('cann', ['Cannabis indica. Every chemist in Boston sells the tincture for pain and sleeplessness; I prefer to know where mine has been.', 'Hemp, Atticus calls it, as if that makes it rope. It does not make it rope.', 'For the patients. Mostly. The leaves go in the tincture, the flowers go in the tin, and the tin goes missing.', 'Water her on Sundays. Talk to her on Thursdays. She’s the only thing in this glasshouse that has never tried to poison anyone.']));
    });
    T3(L, 'feverfew', 'Feverfew', function () { say('Feverfew, for the headaches. Also for the fevers, in theory. Mostly the headaches.'); });
    T3(L, 'potions', 'Three potions on the bench, by the shears', function () { if (window.PeculiariumPotion) window.PeculiariumPotion('tonic', 'Fresh from the bench. Brewed from something in this room. She won’t say which.'); });
    T3(L, 'none', 'A glass fern case', function () { say('A Wardian case. Every parlor in Boston had ferns in glass in the 1850s. Fern madness, they called it.'); });
    T3(L, 'skull', 'A skull with something growing out of it', function () { say('Moss, and a little yellow flower. Nature finds a way to make even me look sentimental.'); });
    T3(L, 'seeds', 'Seed packets and a trowel', function () { say('Seeds labelled in my hand. Some of them I don’t remember buying.'); });
  }

  /* ================= THE DUMBWAITER (in the kitchen): send things up, see what comes down ================= */
  var DW = [
    ['A cup of tea', ['It comes back down empty. And washed. Nobody here washes cups.', 'It comes back down still full, and stone cold, with a note: “Wrong floor.”', 'It does not come back. Somewhere upstairs, someone says “ah.”']],
    ['The cat', ['Vesalius comes back down looking pleased with himself, and with a moth in his mouth.', 'He comes back down. He goes back up on his own. He does this for an hour.', 'He comes back down three minutes later, with the ham.']],
    ['The ham', ['The ham does not come back. The rope is very slightly lighter.', 'It comes back with one bite out of it. A neat bite. Small teeth. Very small teeth.', 'The ham comes back down. It is wearing a hat.']],
    ['The jar from the bathtub', ['It comes back with a label written on it: “NOT IN THE TUB.” That’s my handwriting. I don’t remember writing it.', 'It comes back down. The thing in the jar has turned round to face the other way.', 'It comes back with a second, smaller jar. Nobody sent that one.']],
    ['A note for Atticus', ['The note comes back. Under your words, in brown ink: “No.”', 'The note comes back folded into a very small bird. It flies out of the window.', 'The note comes back blank. All of it. Even your part.']],
    ['Yourself', ['You do not fit. You knew you wouldn’t fit. You tried anyway, and so did everyone who ever lived here.', 'You fold yourself in. The rope creaks, the box lurches, and you get as far as the second floor before you think better of it.']]];
  var DW_DOWN = ['A single glove comes down. Left hand. Still warm.', 'A cup marked with somebody’s name comes down. It’s full of buttons.', 'A tray comes down with a boiled egg on it, still in its cup, and a spoon bent double.', 'A bone comes down. A small one. Not one of yours. Probably.', 'A letter comes down, sealed in black wax, addressed to “Whoever rang.”', 'Nothing comes down. Then the rope moves on its own, up, and up, and up.', 'Vesalius comes down. He wasn’t sent up. Nobody ever sends him up.'];
  /* ---------- the icebox (16 Dec, Marie): food, odd things, and cold storage on the bottom shelf ---------- */
  /* the open icebox in 3D (19 Dec 2026, Marie: “that 3D image is delightful”): tools/props_icebox.py renders icebox-open.webp (900 × 1300);
     each thing is [name, its box in that picture, Petunia’s line] */
  var ICE_KEYS = ['ice', 'milk', 'butter', 'heart', 'cheese', 'eggs', 'oysters', 'brain', 'eyes', 'hand', 'lemon'];
  var TT_URL = (function () { try { return new URL('turntable.js?v=1', document.currentScript.src).href; } catch (e) { return 'assets/turntable.js?v=1'; } })();
  var ICE3D_URL = (function () { try { return new URL('3d/', document.currentScript.src).href; } catch (e) { return 'assets/3d/'; } })();
  var ICE = [
    ['A block of ice from Fresh Pond', [180, 180, 515, 430], 'Cut on Fresh Pond in January. The iceman comes Tuesdays and Fridays, a block on his shoulder with tongs.'],
    ['A bottle of milk', [570, 185, 650, 425], 'From the dairy on Charles Street. Atticus can’t drink it. He likes to watch me drink it, which is worse.'],
    ['Butter in a crock', [650, 330, 765, 445], 'Butter. Salted, because I am not a monster.'],
    ['A heart on a china plate', [135, 690, 330, 810], 'Home is where the heart is. Second shelf, exactly as the sampler says. It isn’t for supper.'],
    ['A wedge of cheese', [332, 726, 458, 802], 'Cheddar. Hard as a boot. Shipwrecked men would have killed for it. One or two did.'],
    ['A bowl of eggs', [435, 690, 590, 805], 'Eggs. One of them is not a hen’s. I’m keeping it warm on the off chance. Well, cold. On the off chance.'],
    ['A jar of oysters in brine', [610, 628, 718, 805], 'Oysters, a penny apiece at the market. Boston eats them by the barrel. So, now and then, do the barrels.'],
    ['A brain in a pudding basin', [160, 1015, 348, 1165], 'Labelled NOT PUDDING, in my hand, underlined. There was an incident.'],
    ['A jar of eyes', [392, 990, 508, 1162], 'They do follow you. It’s the brine. Mostly.'],
    ['A hand wrapped in muslin, labelled MONDAY', [515, 1112, 680, 1168], 'Monday’s hand. There is no Tuesday’s hand. Don’t ask about Tuesday.'],
    ['A single lemon', [680, 1112, 768, 1185], 'A lemon. Perfectly ordinary. It is the most suspicious thing in here.']
  ];
  function icebox() {
    var f = card('<h2>The icebox</h2><p class="rm-hand">Oak outside, zinc inside, and a drip tray that is always full. Tap anything.</p><div class="rm-ice3d"><img alt="The icebox standing open: ice, milk and butter on the top shelf; a heart, cheese, eggs and oysters on the second; a brain, a jar of eyes, a wrapped hand and a lemon at the bottom" src="' + A + 'icebox-open.webp?v=2">' +
      ICE.map(function (it, i) { var b = it[1]; return '<button type="button" class="rm-ice-item" data-i="' + i + '" aria-label="' + esc(it[0]) + '" style="left:' + (b[0] / 9) + '%;top:' + (b[1] / 13) + '%;width:' + ((b[2] - b[0]) / 9) + '%;height:' + ((b[3] - b[1]) / 13) + '%"></button>'; }).join('') +
      '</div><p class="rm-hand rm-ice-out" aria-live="polite"></p><div class="rm-ice-spin" aria-label="The thing you took out, turning in your hand. Drag to turn it."></div>');
    var out = f.querySelector('.rm-ice-out'), sp = f.querySelector('.rm-ice-spin');
    // take it out and turn it round: each thing is a real 3D model (21 Dec 2026, Marie: "can contents rotate?")
    f.querySelectorAll('.rm-ice-item').forEach(function (b) { b.addEventListener('click', function () {
      var i = +b.getAttribute('data-i'), it = ICE[i]; out.innerHTML = '<b>' + esc(it[0]) + '.</b> ' + esc(it[2]); drip(1);
      import(TT_URL).then(function (T) { T.spin(sp, ICE3D_URL + 'ice-' + ICE_KEYS[i] + '.glb?v=1'); sp.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }).catch(function () {});
    }); });
    var stopSpin = function () { import(TT_URL).then(function (T) { T.stop(); }).catch(function () {}); };
    new MutationObserver(function (m, o) { if (!document.body.contains(f)) { stopSpin(); o.disconnect(); } }).observe(document.body, { childList: true, subtree: true });
  }

  /* ---------- the front parlor (28 Dec 2026): the first room rebuilt in real 3D, on the one-house page (lab/house.html, assets/house3d/). It took over from
     the cartoon parlor, which had been the experiment room; there is no notice on the door any more. ---------- */
  function frontParlor() { creak(); fade('The front parlor…', function () { location.href = 'lab/house.html?room=parlor&from=parlordoor'; }); }

  function dumbwaiter() {
    tone(160, .7, 'sawtooth', .015, 120);
    var f = card('<h2>The dumbwaiter</h2><p class="rm-hand">A box on ropes that goes up to the rooms. Put something in, give it a tug, and see what comes down. Or ring the bell.</p><div class="rm-dw">' +
      DW.map(function (d, i) { return '<button type="button" class="soc-btn" data-dw="' + i + '">Send up: ' + esc(d[0]) + '</button>'; }).join('') +
      '<button type="button" class="soc-btn" data-dw="ring">Ring the bell</button></div><p class="rm-hand rm-dw-out" aria-live="polite"></p>');
    var outP = f.querySelector('.rm-dw-out'), busy = false;
    f.querySelectorAll('[data-dw]').forEach(function (b) {
      b.addEventListener('click', function () {
        if (busy) return; busy = true; outP.textContent = 'Creak… creak… creak…';
        if (dwBox) { dwBox.classList.remove('down'); void dwBox.offsetWidth; dwBox.classList.add('up'); setTimeout(function () { dwBox.classList.remove('up'); dwBox.classList.add('down'); }, 1200); }
        var k = b.getAttribute('data-dw');
        if (k === 'ring') { tone(1500, .5, 'sine', .04); setTimeout(function () { tone(1500, .5, 'sine', .04); }, 400); }
        [0, 1, 2, 3].forEach(function (i) { setTimeout(function () { tone(150 + i * 10, .3, 'sawtooth', .012, 110); }, 300 + i * 450); });
        setTimeout(function () {
          busy = false; tone(120, .2, 'square', .03);
          if (k === 'ring' || Math.random() < .12) outP.textContent = (k === 'ring' ? '' : 'Before it comes back, something else comes down instead. ') + DW_DOWN[Math.floor(Math.random() * DW_DOWN.length)];
          else { var list = DW[+k][1]; outP.textContent = list[Math.floor(Math.random() * list.length)]; }
        }, 2300);
      });
    });
  }

  /* ---------- straight into a room from a link: index.html?room=kitchen (used by the backstage house plan) ----------
     ?room=study stops in the walk-in study; &keys=1 also opens Marie's key ring, for the 3D rooms, which are pages of their own (Marie, 27 Dec: "it brings you back to home page, not even in the house") */
  (function () {
    var re = false; try { re = sessionStorage.getItem('pec-reenter') === '1'; sessionStorage.removeItem('pec-reenter'); } catch (e) {}
    if (re) { var t0 = 0; (function back() { var k = document.querySelector('.study .st-key'); if (k && !H()) { k.click(); return; } if (t0++ < 40) setTimeout(back, 200); })(); return; }   // back into the walk-in after a change that needed a reload
    var m = /[?&]room=([a-z0-9-]+)/.exec(location.search); if (!m || !(NAMES[m[1]] || m[1] === 'study' || m[1] === 'mine' || /^peek-/.test(m[1]))) return;
    var want = m[1], tries = 0, S0 = window.PeculiariumSociety, ring = /[?&]keys=1/.test(location.search);
    if (in3d(want) && !ring && ((S0 && S0.hasRoom && S0.hasRoom()) || ls('pec-housekey') === '1' || ls('pec-curator') === '1')) { location.replace(url3d(want)); return; }   // replace, so Back doesn't bounce
    (function wait() {
      var key = document.querySelector('.study .st-key');
      if (!key) { if (tries++ < 60) setTimeout(wait, 200); return; }
      if (!H()) { key.click(); setTimeout(wait, 900); return; }
      if (want === 'study') { if (ring && ls('pec-curator') === '1') setTimeout(keyRing, 900); return; }
      var So = window.PeculiariumSociety;
      if (!(So && So.hasRoom && So.hasRoom()) && ls('pec-housekey') !== '1' && ls('pec-curator') !== '1') { say('The house key hangs on the hook beside the study door. Take it, and the house is yours to look around.'); return; }
      if (NAMES[want] && !mayEnter(want)) { shut(want); return; }
      if (want === 'mine') { if (So && So.hasRoom && So.hasRoom()) So.enterRoom(); else say('Your own room comes with a Society cup. Find yours first.'); return; }
      if (/^peek-/.test(want)) { if (ls('pec-curator') === '1' && So.peek) So.peek(want.slice(5)); return; }
      fade(NAMES[want], function () { build(want); if (/[?&]keys=1/.test(location.search) && ls('pec-curator') === '1') setTimeout(keyRing, 900); });
    })();
  })();

  /* ================= THE LODGER WING (11 Dec, Marie): a corridor of guest rooms off the landing ================= */
  function wing(L) {
    var So = window.PeculiariumSociety, me = So && So.member && So.member();
    // 3D (16 Dec): the four doors and their card holders come from wing-hot.json
    var doors = [['left', 'door-left-0', 'card-left-0'], ['left', 'door-left-1', 'card-left-1'], ['right', 'door-right-1', 'card-right-1'], ['right', 'door-right-0', 'card-right-0']].map(function (d, i) {
      var b = B(d[0], d[1], [80 + (i % 2) * 440, 200, 290 + (i % 2) * 440, 800]), c = B(d[0], d[2], [b[0] + 52, 158, b[2] - 52, 188]); return [d[0], b, c]; }), cards = [];
    doors.forEach(function (dd) { var c = at(L, dd[0], 'soc-namecard rm-namecard', dd[2][0] - 10, dd[2][1] - 4, dd[2][2] + 10, dd[2][3] + 4); cards.push(c); });
    function fill(names) {
      if (curator()) Object.keys(LODGERS).forEach(function (id) { if (names.length < 4 && names.indexOf(LODGERS[id]) < 0) names.push(LODGERS[id]); });   // on her devices their doors have their names up already
      doors.forEach(function (dd, i) {
        var nm = names[i] || '';
        cards[i].textContent = nm || (i === 0 && me ? '' : 'Vacant');
        tap(L, dd[0], i === 0 && me ? 'Your door' : nm ? 'A lodger’s door: ' + nm : 'An empty room, being aired', dd[1][0], dd[1][1], dd[1][2], dd[1][3], function (b) {
          if (i === 0 && So && So.hasRoom && So.hasRoom()) { creak(); fade('Your room…', function () { out(true); So.enterRoom(); }); return; }
          var hers = curator() && Object.keys(LODGERS).filter(function (id) { return LODGERS[id] === nm; })[0]; if (hers) { lodger(hers); return; }
          if (nm) { tone(140, .12, 'square', .04); setTimeout(function () { tone(140, .12, 'square', .04); }, 220); say(pick('knock', [nm + '’s room. You knock. Somewhere inside, something stops moving.', 'Their cup is on the shelf, so they’re about. Not answering, though.', 'A note on the door: back after the next episode.'])); return; }
          say(pick('vac', ['Aired and waiting. Whoever’s next gets fresh sheets and the good candle.', 'Empty. The bed’s made. The house is patient.']));
        });
      });
    }
    var mine = me ? [me.name || 'You'] : [];
    if (So && So.shelf) So.shelf().then(function (j) {
      var others = ((j && j.cups) || []).filter(function (c) { return !me || c.id !== me.id; }).map(function (c) { return c.label; });
      fill(mine.concat(others).slice(0, 4));
    }).catch(function () { fill(mine); }); else fill(mine);
    tap(L, 'back', 'The arch, back to the landing', ...B('back', 'arch', [290, 90, 534, 800]), function () { go('land', 'door'); });
    // the family on the walls (16 Dec, Marie: ancestor portraits): cut-paper silhouettes, each with a word from Petunia
    var FAM = { celandine: ['Great-Aunt Celandine', 'The medium. She signs everything “C.”, including, lately, the bathroom mirror.'], ambrose: ['Uncle Ambrose', 'He looked exactly like Lévi’s drawing of Baphomet. The family took it as a compliment.'],
      delphine: ['Delphine, my mother', 'Mother. She cut that silhouette herself, from a mirror, with nail scissors. She was proud of the nose.'], obadiah: ['Captain Obadiah Pickman', 'He sailed out of Salem in 1798 and came back with a crate he never opened. It’s in the attic. Still shut.'],
      hieronymus: ['Cousin Hieronymus', 'He went to one of Mr. Crowley’s parties in 1910 and came back with a tattoo and opinions.'], prudence: ['Great-Grandmother Prudence', 'She married at sixteen, buried three husbands, and kept the rings in a jar on the mantel. Labelled.'],
      lucretia: ['Aunt Lucretia', 'Poisoner. Allegedly. Acquitted, definitely. She made wonderful jam.'], josiah: ['Josiah Pickman, 1692', 'He sat on a jury in Salem in 1692. We don’t talk about which way he voted. We don’t talk about him at all, so I’ve put him in the corridor.'] };
    hotTaps(L, 'wing', {}, function (j) {
      Object.keys(j.faces || {}).forEach(function (face) { Object.keys(j.faces[face]).forEach(function (k) {
        var f = FAM[k.slice(4)]; if (k.indexOf('sil-') !== 0 || !f) return; var b = j.faces[face][k];
        tap(L, face, 'A silhouette: ' + f[0], b[0], b[1], b[2], b[3], function () { say(f[1]); });
      }); });
    });
    // the corridor ran on to the experiment room until 26 Dec; that room became the front parlor, with its door in the hall
    tap(L, 'front', 'The corridor, running on', ...B('front', 'corridor', [250, 160, 574, 760]), function () {
      say(pick('cor', ['It goes on further than the house is wide. There was a door at the end, for a while. I’ve moved it to the front hall, where a parlor belongs.', 'More rooms down there, for the lodgers to come.']));
    });
  }

  /* ================= PENELOPE'S ROOM (Marie's devices; visitors later, by her invitation) ================= */
  /* ================= PENELOPE'S ROOM, built in 3D (16 Dec 2026: tools/room3d_penelope.py) =================
     The case wall rotates through her stories, a new one every few days, starting with the Pickwick Club; the radio flips through
     her six reports (Marie will record them: assets/audio/penelope/report-N.mp3; until then the script shows). */
  var PEN = [
    ['The Pickwick Club', 'Beach Street, July 1925', 'This is Penelope Pickman, on Beach Street, and it is a quarter past five in the morning. Three hours ago, the Pickwick Club was full. A band, a crowd, the Fourth of July just starting. At half past three, the whole building went down into the hole they’d dug next door. The firemen are still lifting bricks by hand. Every so often, they call for quiet, and everyone listens. They’re already saying it was the Charleston. Ladies and gentlemen, a dance does not bring down a building. A fire-damaged wall and an open pit beside it will. Write that down.', 'FORTY-FOUR DEAD IN CLUB COLLAPSE', 'episodes/ep01-forty-feet-down.html'],
    ['The verdicts', 'the courthouse', 'Penelope Pickman, at the courthouse. Forty-four people died at the Pickwick Club. Twelve men were indicted: the building inspector, the contractors, the people who ran the club. Today we learned how many of them will answer for it. None. I’m told that is how the law works. I’m told a great many things. The families were offered a settlement that, divided up, would not bury them all. I’ll be here tomorrow, and the day after. Somebody ought to be.', 'NO ONE TO BLAME?'],
    ['Molasses, and the men who said it wasn’t their tank', 'North End', 'Penelope Pickman, North End. Six years ago this month, a tank of molasses on Commercial Street burst, and a brown wave two storeys high came down the street. Twenty-one people died. A horse was found in it days later. The company has spent six years saying anarchists did it. Today the court’s auditor said what every child on Commercial Street knew: the tank was badly built, and it leaked from the day they filled it. On hot afternoons, you can still smell it.', 'TANK WAS UNSAFE, AUDITOR FINDS'],
    ['A séance on Lime Street', 'Beacon Hill', 'Penelope Pickman, Beacon Hill, and I’ve been somewhere I oughtn’t. Every Boston paper wants a seat at the Crandons’ table on Lime Street, where the medium they call Margery brings voices out of the dark. A prize is waiting from the Scientific American, and Mr. Houdini has come to town to see she doesn’t win it. I went. A bell rang that nobody touched. A cold hand touched mine that I am fairly sure belonged to the gentleman on my left. My aunt says the dead have better manners. She would know.', 'HOUDINI AT LIME STREET'],
    ['Mr. Ponzi’s fifty per cent', 'School Street', 'Penelope Pickman, School Street. The line outside the Securities Exchange Company went round the corner this week, and then it went home crying. Mr. Charles Ponzi promised fifty per cent in forty-five days, on something to do with postage coupons. It turns out the only thing being stamped was the paperwork. The people in that line were clerks, washerwomen, a priest or two. Mr. Ponzi wore a very good hat. I’ll say it plainly: if a man promises to double your money, ask where he keeps his. Then ask the police.', 'PONZI’S FIFTY PER CENT'],
    ['Sign-off: why I do this', 'at my desk', 'Penelope Pickman, at my desk, with the window open and the city still awake. People ask why a Beacon Hill girl climbs over rubble at four in the morning. My family has kept secrets in this city for a very long time. I would like to keep a few true things instead. Every story on that wall behind me is somebody who was told it was their own fault. It usually isn’t. That’s all from me tonight. Lock your doors, and keep your lamps lit. Goodnight, Boston.', 'GOODNIGHT, BOSTON']
  ];
  var penAudio = null;
  /* The live station (21 Dec 2026, Marie: "Is it possible to have Arctic Outpost as a radio station that broadcasts through the radio
     in Penelope's room? And if it works, can we do it all over the house?"). Arctic Outpost Radio, AM1270, Longyearbyen, Svalbard:
     78s from 1902 to 1958. Once it's on it stays on as you walk round the house, full in Penelope's room and quieter elsewhere, as if
     left playing upstairs; it stops when you step out of the house. Any wireless in the house can turn it on or off. */
  var LIVE = { name: 'Arctic Outpost AM1270', where: 'live from Longyearbyen, Svalbard', urls: ['https://radio.streemlion.com:3475/stream', 'https://radio.streemlion.com:3715/stream'] };   // 22 Dec: 3475 is the station's main secure stream (3470 is the same without https, which a secure page can't play); 3715 the direct air feed
  var wire = { au: null, on: false, k: 0 };
  function wireVol() { return !wire.on ? 0 : cur === 'penelope' ? .8 : (cur === 'land' || cur === 'wing' || cur === 'private') ? .32 : .16; }
  function wireSet() { if (wire.au) { wire.au.volume = wireVol(); } if (wire.on && window.PirateRadio && PirateRadio.isOn()) PirateRadio.setVolume(wireVol()); }
  var PR = function () { return window.PirateRadio; };
  function wireOn(then) {
    if (penAudio) { try { penAudio.pause(); } catch (e) {} penAudio = null; }
    if (wire.au) { wire.on = true; wireSet(); wire.au.play().catch(function () {}); if (then) then(true); return; }
    var tryUrl = function () {
      if (wire.k >= LIVE.urls.length) { wire.k = 0; wire.au = null; wire.on = false; if (then) then(false); return; }
      var au = new Audio(); au.preload = 'none'; au.src = LIVE.urls[wire.k];
      var next = function () { if (wire.au === au) { clearTimeout(tmo); try { au.pause(); } catch (e) {} au.src = ''; wire.au = null; wire.k++; tryUrl(); } };
      var tmo = setTimeout(next, 9000);                                    // a stream that never starts counts as a miss
      au.addEventListener('error', next, { once: true });
      au.addEventListener('playing', function () { clearTimeout(tmo); if (then) then(true); then = null; }, { once: true });
      wire.au = au; wire.on = true; wireSet();
      au.play().catch(function (e) { if (e && e.name === 'NotAllowedError') { clearTimeout(tmo); wire.au = null; wire.on = false; if (then) then(false); then = null; return; } next(); });
    };
    tryUrl();
  }
  function wireOff() { wire.on = false; if (wire.au) { try { wire.au.pause(); } catch (e) {} wire.au.src = ''; wire.au = null; } if (PR()) PR().off(); }
  /* Petunia's Pirate Radio (27 Dec): Marie's own station of pre-1926 78s, hand-picked (assets/pirate.js). Same rules as Svalbard:
     plays on through the house, fades with distance from Penelope's room, stops at the door. */
  function pirateOn(then) {
    if (penAudio) { try { penAudio.pause(); } catch (e) {} penAudio = null; }
    if (wire.au) { try { wire.au.pause(); } catch (e) {} wire.au.src = ''; wire.au = null; }
    if (!PR()) { if (then) then(false); return; }
    wire.on = true; PR().setVolume(wireVol()); PR().on();
    var done = false, tmo = setTimeout(function () { if (!done) { done = true; if (then) then(!!PR().now()); } }, 12000);
    PR().listen(function (now, on) { if (!done && (now || !on)) { done = true; clearTimeout(tmo); if (then) then(!!now); } });
  }
  function wireCard(title) {
    // 27 Dec: the full-screen set (assets/wireless.js) replaces the text card wherever it has loaded; the card stays as the fallback
    if (window.Wireless) { if (penAudio) { try { penAudio.pause(); } catch (e) {} penAudio = null; } if (wire.au) { try { wire.au.pause(); } catch (e) {} wire.au.src = ''; wire.au = null; } wire.on = true; Wireless.open(); return null; }
    var pir = PR() && PR().isOn(), live = wire.on && !pir;
    var f = card('<h2 style="color:#2a1a10">' + (title || 'The wireless') + '</h2>' +
      '<p class="rm-small">Two stations on the dial: <b>' + esc(LIVE.name) + '</b>, ' + esc(LIVE.where) + ' · <b>Petunia’s Pirate Radio</b>, her own crate of 78s, all recorded before 1926</p>' +
      '<p class="rm-hand rm-wire" aria-live="polite">' + (pir ? 'Playing Petunia’s own records. ' + esc(PR().nowText()) : live ? 'Playing. Old 78s, from the top of the world.' : 'The valves warm up with a hum. Turn the dial far enough north and you find Svalbard; turn it the other way and you find Petunia.') + '</p>' +
      '<div class="rm-btns"><button type="button" class="soc-btn" data-a="live">' + (live ? 'Switch it off' : 'Tune to Svalbard') + '</button>' +
      '<button type="button" class="soc-btn" data-a="pirate">' + (pir ? 'Switch it off' : 'Petunia’s Pirate Radio') + '</button>' +
      (pir ? '<button type="button" class="soc-btn" data-a="skip">Next record ▸</button>' : '') + '</div>' +
      '<p class="rm-small">Svalbard is a real station and nobody in this house controls what it plays; records and radio dramas of the 1900s–1940s can carry the racism and other prejudices of their time. Petunia’s crate is picked by hand.</p>' +
      '<p class="rm-small">Both play on as you go round the house, softer the further you are from Penelope’s room, and stop when you step out. ' +
      'Got a Roku? <a href="https://github.com/FaeMayhem/roku-link#readme" target="_blank" rel="noopener">Put the station on your TV</a>.</p>');
    var b = f.querySelector('[data-a="live"]'), pb = f.querySelector('[data-a="pirate"]'), sk = f.querySelector('[data-a="skip"]'), msg = f.querySelector('.rm-wire');
    b.addEventListener('click', function () {
      if (wire.on && !(PR() && PR().isOn())) { wireOff(); tone(330, .15, 'triangle', .02); msg.textContent = 'Off. The valves tick as they cool.'; b.textContent = 'Tune to Svalbard'; return; }
      if (PR()) PR().off(); pb.textContent = 'Petunia’s Pirate Radio'; if (sk) sk.remove();
      noise(.6, 2400, .03); msg.textContent = 'Turning the dial… static… a fiddle, faint… there.';
      wireOn(function (ok) {
        if (ok) { msg.textContent = 'Playing. Old 78s, from the top of the world.'; b.textContent = 'Switch it off'; }
        else { msg.textContent = 'Static. Svalbard isn’t answering tonight. Try again later.'; b.textContent = 'Tune to Svalbard'; }
      });
    });
    pb.addEventListener('click', function () {
      if (PR() && PR().isOn()) { wireOff(); tone(330, .15, 'triangle', .02); msg.textContent = 'Off. The valves tick as they cool.'; pb.textContent = 'Petunia’s Pirate Radio'; if (sk) sk.remove(); return; }
      b.textContent = 'Tune to Svalbard';
      noise(.6, 2400, .03); msg.textContent = 'Turning the dial the other way… static… a needle drops…';
      pirateOn(function (ok) {
        if (ok) { msg.textContent = 'Playing Petunia’s own records. ' + esc(PR().nowText()); pb.textContent = 'Switch it off'; }
        else { msg.textContent = 'Static. The crate is empty tonight, or the Archive isn’t answering. Try again later.'; pb.textContent = 'Petunia’s Pirate Radio'; }
      });
    });
    if (sk) sk.addEventListener('click', function () { noise(.3, 2400, .03); PR().skip(); });
    if (PR()) PR().listen(function (now, on) { if (on && now && document.body.contains(msg) && PR().isOn()) msg.textContent = 'Playing Petunia’s own records. ' + esc(PR().nowText()); });
    return f;
  }
  function penCase() { return PEN[Math.floor(Date.now() / 864e5 / 4) % 5]; }       // a new story on the wall every four days
  function penRadio(start) {
    var i = start || 0;
    function show() {
      if (penAudio) { try { penAudio.pause(); } catch (e) {} penAudio = null; }
      var r = PEN[i], f = card('<h2 style="color:#2a1a10">The wireless</h2><p class="rm-small">Station ' + (i + 1) + ' of ' + PEN.length + ' · ' + esc(r[0]) + ' · ' + esc(r[1]) + '</p>' +
        '<p class="rm-hand rm-pen" aria-live="polite">' + esc(r[2]) + '</p><div class="rm-btns"><button type="button" class="soc-btn" data-a="prev">◂ Turn the dial back</button><button type="button" class="soc-btn" data-a="next">Turn the dial on ▸</button><button type="button" class="soc-btn" data-a="live">The wireless: stations</button><button type="button" class="soc-btn" data-a="pirate">Petunia’s Pirate Radio</button></div>');
      tone(523, .2, 'triangle', .02); noise(.4, 2600, .03);
      if (wire.on) wireOff();
      var au = new Audio('assets/audio/penelope/report-' + (i + 1) + '.mp3'); au.volume = .9;
      au.addEventListener('canplay', function () { f.querySelector('.rm-pen').classList.add('playing'); }, { once: true });
      au.play().then(function () { penAudio = au; }).catch(function () {});     // her recordings, once Marie has made them; the script shows meanwhile
      f.querySelector('[data-a="prev"]').addEventListener('click', function () { i = (i + PEN.length - 1) % PEN.length; show(); });
      f.querySelector('[data-a="next"]').addEventListener('click', function () { i = (i + 1) % PEN.length; show(); });
      f.querySelector('[data-a="live"]').addEventListener('click', function () { if (penAudio) { try { penAudio.pause(); } catch (e) {} penAudio = null; } wireCard('Penelope’s wireless'); });
      f.querySelector('[data-a="pirate"]').addEventListener('click', function () {
        if (penAudio) { try { penAudio.pause(); } catch (e) {} penAudio = null; }
        var w = wireCard('Penelope’s wireless'); if (!w) { if (PR() && !PR().isOn()) { PR().setVolume(wireVol()); PR().on(); } return; }
        var pb = w.querySelector('[data-a="pirate"]'); if (pb && !(PR() && PR().isOn())) pb.click();
      });
    }
    show();
  }
  function penelope(L) {
    hotTaps(L, 'penelope', {
      casewall: ['The case wall: clippings, photographs and red string', function () {
        var c = penCase();
        card('<h2 style="color:#2a1a10">The case wall</h2><p class="rm-hand">Clippings, photographs, and red string from one to the next. Pinned in the middle this week: <b>' + esc(c[3]) + '</b>, ' + esc(c[0].toLowerCase()) + ', ' + esc(c[1]) + '.</p>' +
          '<p class="rm-hand">In Penelope’s hand, on a card at the bottom: <b>Who? Why? Where next?</b></p>' + (c[4] ? '<p><a class="soc-btn" href="' + c[4] + '">The story, in full</a></p>' : '') +
          '<p class="rm-small">The wall changes every few days, as she moves on to the next story.</p>');
      }],
      typewriter: ['A typewriter with a page in it', function () { var c = penCase(); card('<h2 style="color:#2a1a10">The page in the typewriter</h2><p class="rm-hand" style="font-family:\'Courier Prime\',monospace">' + esc(c[2].split('. ').slice(0, 3).join('. ')) + '. — more —</p>'); }],
      phone: ['A candlestick telephone', function () { say(pick('ptel', ['Penelope’s line goes straight to the city desk. The city desk does not always want it to.', 'Operator? Get me the Globe. No, the other Globe.'])); }],
      camera: ['A press camera with a flash', function () { say('A press camera. The flash takes your eyebrows and gives you a headline.'); }],
      papers: ['A stack of newspapers', function () { say('Every paper in Boston, every morning. She reads them to see who got it wrong.'); }],
      banker: ['A green banker’s lamp', function () { say('Green glass. She says it’s easier on the eyes at three in the morning. She would know.'); }],
      desk: ['Her desk', function () { say('Three drawers of notes, one of stockings, one locked. The locked one is for sources.'); }],
      frontpage: ['Her first front page, framed', function () { say('PICKWICK CLUB COLLAPSES, by P. Pickman. Her first front page. Episode one, if you were listening.'); }],
      daybed: ['A brass daybed with a striped quilt, and a cloche hat on the bedpost', function () { say(pick('pbed', ['A daybed. She sleeps when the story does, and not before.', 'The cloche hat on the bedpost goes everywhere with her. So does the hatpin.'])); }],
      walllamp: ['A wall lamp over the daybed', function () { say('Electric. She had it put in herself and didn’t ask. The house sulked for a week.'); }],
      radio: ['A cathedral radio: her reports', function () { penRadio(0); }],
      door: ['The door, back to the landing', function () { creak(); go('land', 'door'); }],
      coat: ['A trench coat and a fedora on the stand, a press card in the band', function () { say('PRESS, says the card in the hat. It gets her into most places, and her smile gets her into the rest.'); }],
      trunk: ['A steamer trunk with labels, and a suitcase on top', function () { say('Paris, New York, Cairo. She went for the stories and came back with three more trunks. The suitcase is always packed. Always.'); }],
      bookcase: ['A bookcase of detective stories', function () { say('Detective stories, train timetables and a dictionary with half the pages turned down.'); }],
      gramophone: ['A portable gramophone and a jazz record', function () { tone(392, .2, 'square', .02); setTimeout(function () { tone(466, .2, 'square', .02); }, 160); setTimeout(function () { tone(523, .3, 'square', .02); }, 320); say('Jazz, loud. Petunia bangs on the ceiling. Penelope turns it up.'); }],
      pearls: ['Pearls on the windowsill', function () { say('Her pearls. A reporter at the opera, a socialite at the docks: she dresses for whoever will talk.'); }],
      fern: ['A fern', function () { say('A Boston fern. It’s survived three editors and a fire.'); }],
      window: ['The window', function () { say('Down there, the cab rank, and a boy selling the late edition. She’s usually in it.'); }]
    }, function (j) {
      var w = (j.faces.left || {}).window; if (w) skyAt(L, 'left', w[0], w[1], w[2], w[3], [24, 12, 12]);
      // 21 Dec 2026 (Marie): her ashtray and cigarettes on the sill, one still burning, and a real-looking cathedral wireless by the bed
      img(L, 'left', 'pen-sill.png?v=1', 470, 497, 564, 542, 'rm-pensill');
      at(L, 'left', 'rm-smoke', 520, 456, 536, 522);
      tap(L, 'left', 'An ashtray on the sill, a cigarette still burning, and a pack of Harbour Lights', 478, 500, 556, 545, function () {
        say(pick('pash', ['Harbour Lights, Turkish blend. She says they keep her awake on a story. They keep her awake, full stop.', 'One still burning. She’ll be back for it; she always is.', 'Three ends in the tray. That’s a hard story, or a slow one.', 'She smokes at the open window so the room won’t smell of it. The room smells of it.']));
      });
      var rb = (j.faces.right || {}).radio || [26, 547, 160, 731];
      img(L, 'right', 'pen-radio.png?v=1', rb[0], rb[1], rb[2], rb[3], 'rm-penradio');
      var bd = (j.faces.front || {}).board; if (bd) { var c = penCase(), pp = at(L, 'front', 'rm-penpin', bd[0] + (bd[2] - bd[0]) * .28, bd[1] + (bd[3] - bd[1]) * .32, bd[0] + (bd[2] - bd[0]) * .72, bd[1] + (bd[3] - bd[1]) * .66, '<span>' + esc(c[3]) + '</span>'); fitText(pp, pp.firstChild); }
    });
  }

  /* ================= THE MUSIC ROOM ================= */
  var themeAudio = null;
  /* ================= THE MUSIC ROOM (redone 16 Dec, Marie): a player piano with rolls you can choose, shelves of instruments
     that each make their sound, a pedal harp, and three family portraits. All the music is synthesised here (Web Audio). ================= */
  function mtof(m) { return 440 * Math.pow(2, (m - 69) / 12); }
  function pianoNote(f, t0, dur, vol) {
    var c = ctx(); if (!c) return;
    var g = c.createGain(), lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2600;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + .01); g.gain.exponentialRampToValueAtTime(vol * .35, t0 + .25); g.gain.exponentialRampToValueAtTime(.0001, t0 + dur + .6);
    [[1, 'triangle', 1], [2, 'sine', .35], [1.003, 'triangle', .5]].forEach(function (h) {      // a slightly honky, out-of-true upright
      var o = c.createOscillator(), og = c.createGain(); o.type = h[1]; o.frequency.value = f * h[0]; og.gain.value = h[2]; o.connect(og); og.connect(g); o.start(t0); o.stop(t0 + dur + .7);
    });
    g.connect(lp); lp.connect(c.destination);
  }
  function pluck(f, t0, vol, damp) {                    // a plucked string (Karplus-Strong): harp, banjo, a pizzicato fiddle
    var c = ctx(); if (!c) return; var n = Math.round(c.sampleRate / f), len = Math.round(c.sampleRate * 2.2), b = c.createBuffer(1, len, c.sampleRate), d = b.getChannelData(0), ring = new Float32Array(n);
    for (var i = 0; i < n; i++) ring[i] = Math.random() * 2 - 1; var k = 0, dm = damp || .996;
    for (i = 0; i < len; i++) { var nx = (k + 1) % n; d[i] = ring[k]; ring[k] = (ring[k] + ring[nx]) * .5 * dm; k = nx; }
    var src = c.createBufferSource(), g = c.createGain(); src.buffer = b; g.gain.value = vol || .25; src.connect(g); g.connect(c.destination); src.start(t0 || c.currentTime);
  }
  function voice(type, f, dur, vol, opts) {             // a held note with vibrato: fiddle, flute, horn, the saw
    var c = ctx(); if (!c) return; opts = opts || {}; var t0 = c.currentTime;
    var o = c.createOscillator(), g = c.createGain(), lp = c.createBiquadFilter(), lfo = c.createOscillator(), lg = c.createGain();
    o.type = type; o.frequency.setValueAtTime(f, t0); if (opts.glide) o.frequency.exponentialRampToValueAtTime(opts.glide, t0 + dur);
    lfo.frequency.value = opts.vib || 5.5; lg.gain.value = f * (opts.depth || .008); lfo.connect(lg); lg.connect(o.frequency);
    lp.type = 'lowpass'; lp.frequency.value = opts.lp || 2400;
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + (opts.att || .12)); g.gain.setValueAtTime(vol, t0 + dur - .2); g.gain.linearRampToValueAtTime(0, t0 + dur);
    o.connect(lp); lp.connect(g); g.connect(c.destination); o.start(t0); lfo.start(t0); o.stop(t0 + dur + .05); lfo.stop(t0 + dur + .05);
    if (opts.breath) noise(dur * .6, 1800, .02);
  }
  function phrase(notes, step, fn) { notes.forEach(function (m, i) { if (m) setTimeout(function () { fn(mtof(m)); }, i * step); }); }
  // the piano rolls: [midi or 0 for a rest, length in beats]; all long out of copyright
  var ROLLS = [
    ['Für Elise', 'Beethoven, 1810', 150, [[76,1],[75,1],[76,1],[75,1],[76,1],[71,1],[74,1],[72,1],[69,3],[48,1],[52,1],[57,1],[71,3],[52,1],[56,1],[71,1],[72,3],[52,1],[76,1],[75,1],[76,1],[75,1],[76,1],[71,1],[74,1],[72,1],[69,3],[48,1],[52,1],[57,1],[71,3],[52,1],[72,1],[71,1],[69,4]]],
    ['Toccata in D minor', 'J. S. Bach, about 1704', 150, [[81,1],[79,1],[81,6],[79,1],[77,1],[76,1],[74,1],[73,3],[74,6],[0,2],[69,1],[67,1],[69,6],[64,2],[65,2],[61,2],[62,6]]],
    ['Funeral March', 'Chopin, 1837', 430, [[58,1.5],[58,1],[58,.5],[58,2],[61,1.5],[60,.5],[60,1],[58,.5],[58,1],[57,.5],[58,2]]],
    ['Dies Irae', 'plainchant, 13th century', 420, [[65,1],[64,1],[65,1],[62,1],[64,1],[60,1],[62,1],[62,2],[65,1],[65,1],[67,1],[65,1],[64,1],[62,1],[60,1],[64,1],[62,2]]],
    ['Silent Night', 'Gruber, 1818', 300, [[67,1.5],[69,.5],[67,1],[64,3],[67,1.5],[69,.5],[67,1],[64,3],[74,2],[74,1],[71,3],[72,2],[72,1],[67,3]]],
    ['Tango of the Lodgers', 'an unsigned roll, Buenos Aires, 1913', 210, [[62,1.5],[62,.5],[65,1],[69,1],[70,2],[69,1],[67,1],[69,1.5],[67,.5],[65,1],[64,1],[62,2],[0,1],[57,1],[62,1.5],[61,.5],[62,1],[64,1],[65,2],[67,1],[69,1],[74,1.5],[73,.5],[70,1],[69,1],[67,1],[65,1],[64,1],[61,1],[62,3]]],
    ['Greensleeves', 'English ballad, 1580s', 260, [[69,1],[72,2],[74,1],[76,1.5],[77,.5],[76,1],[74,2],[71,1],[67,1.5],[69,.5],[71,1],[72,2],[69,1],[69,1.5],[68,.5],[69,1],[71,2],[68,1],[64,2]]]
  ];
  var rollT = [], rollEl = null;
  function stopRoll() { rollT.forEach(clearTimeout); rollT = []; if (rollEl) rollEl.classList.remove('on'); }
  function playRoll(r) {
    stopRoll(); var c = ctx(); if (!c) return; var t = 0, beat = r[2] / 1000;
    r[3].forEach(function (n) {
      var at = t; if (n[0]) rollT.push(setTimeout(function () { var cc = ctx(); if (!cc) return; var now = cc.currentTime;
        pianoNote(mtof(n[0]), now, n[1] * beat, .09); if (n[1] >= 2) pianoNote(mtof(n[0] - 24), now, n[1] * beat, .045); }, at * 1000));
      t += n[1] * beat;
    });
    if (rollEl) rollEl.classList.add('on');
    rollT.push(setTimeout(stopRoll, (t + 1.2) * 1000));
  }
  function music(L) {
    rollEl = at(L, 'front', 'rm-roll', ...B('front', 'a-roll', [258, 386, 566, 484]));
    tap(L, 'front', 'The player piano. Tap to choose a roll', ...B('front', 'piano', [170, 330, 654, 800]), function () {
      var f = card('<h2>The player piano</h2><p class="rm-hand">Pick a roll, pump the pedals, and the keys go down by themselves. Atticus finds this restful. Nobody else does.</p><div class="rm-dw">' +
        ROLLS.map(function (r, i) { return '<button type="button" class="soc-btn" data-r="' + i + '">' + esc(r[0]) + ' <small>(' + esc(r[1]) + ')</small></button>'; }).join('') +
        '<button type="button" class="soc-btn" data-r="stop">Stop the roll</button></div>');
      f.querySelectorAll('[data-r]').forEach(function (b) { b.addEventListener('click', function () { var k = b.getAttribute('data-r'); if (k === 'stop') { stopRoll(); return; } stopTheme(); closeFrame(); playRoll(ROLLS[+k]); say('“' + ROLLS[+k][0] + '.” The roll turns, and the keys go down on their own.'); }); });
    });
    tap(L, 'front', 'Sheet music on the piano', ...B('front', 'sheet', [330, 280, 494, 330]), function () { say('“Rocked in the Cradle of the Deep.” Atticus sings the low part, very low, very badly.'); });
    tap(L, 'right', 'A gramophone on the record cabinet. Tap to play the theme.', ...B('right', 'gramophone', [300, 110, 620, 480]), function () {
      if (themeAudio && !themeAudio.paused) { themeAudio.pause(); say('There. Silence. It has its own tune.'); return; }
      stopRoll(); themeAudio = themeAudio || new Audio('assets/audio/theme-soft.mp3'); themeAudio.volume = .6; themeAudio.currentTime = 0; themeAudio.play().catch(function () {});
      say('The theme. Wind it up, put the needle down, and stand back.');
    });
    tap(L, 'right', 'The record cabinet', ...B('right', 'records', [270, 480, 590, 800]), function () { openFrame('music.html?embed=1', 'The record cabinet'); });
    tap(L, 'back', 'The door, back to the hall', ...B('back', 'door', [300, 170, 524, 800]), function () { stopTheme(); stopRoll(); creak(); go('hall', 'door'); });
    tap(L, 'back', 'A pedal harp. Tap to run your hand across the strings', ...B('back', 'harp', [606, 240, 800, 800]), function () {
      var c = ctx(); if (!c) return; [48, 52, 55, 60, 64, 67, 72, 76, 79, 84].forEach(function (m, i) { pluck(mtof(m), c.currentTime + i * .07, .22, .997); });
      say(pick('harp', ['Nobody plays it. It plays itself, on wet nights.', 'Forty-seven strings. The red ones are the Cs. The one that’s missing, I needed for something.']));
    });
    // the family portraits
    tap(L, 'left', 'A portrait: P.P.', ...B('left', 'por-pp', [70, 70, 190, 236]), function () { say(pick('pp', ['Me, in my best hat. The painter asked me to smile. I declined.', 'P.P. The frame cost more than the painter.'])); });
    tap(L, 'left', 'A portrait: A.N.', ...B('left', 'por-an', [230, 60, 360, 240]), function () { say(pick('an', ['Atticus, tipping his hat to the painter. He was doing it to annoy me.', 'A.N. He sat for it for eleven hours and never once blinked. He doesn’t need to.'])); });
    tap(L, 'left', 'A portrait: C.P.', ...B('left', 'por-cp', [400, 70, 520, 236]), function () { say(pick('cp', ['Great-Aunt Celandine. She played the glass harmonica until it drove her out of her mind, or she said it did.', 'C.P. Asleep, as usual. She taught me my scales, and my poisons.'])); });
    // the instruments, each with its own sound
    tap(L, 'left', 'A violin', ...B('left', 'violin', [70, 250, 170, 340]), function () { voice('sawtooth', mtof(76), 1.2, .05, { lp: 3200, vib: 6, depth: .01 }); say(pick('vln', ['A fiddle. Every family has one. Ours plays at night with no one holding it.', 'Gut strings. Sheep, not people. I checked.'])); });
    tap(L, 'left', 'A wooden flute', ...B('left', 'flute', [185, 310, 335, 345]), function () { voice('sine', mtof(84), 1.3, .07, { breath: 1, vib: 5, depth: .006 }); say('Boxwood. It plays one tune, and I don’t know where it learned it.'); });
    tap(L, 'left', 'A French horn', ...B('left', 'horn', [345, 255, 470, 345]), function () { voice('sawtooth', mtof(53), 1.6, .07, { lp: 900, att: .2, vib: 4 }); say('Atticus played it at a funeral once. Not his own. The guests thought he was the ghost of someone.'); });
    tap(L, 'left', 'A concertina', ...B('left', 'concertina', [465, 280, 560, 345]), function () { [57, 61, 64].forEach(function (m) { voice('square', mtof(m), 1.1, .025, { lp: 1600 }); }); say('A concertina off a whaling ship. It wheezes like the man who sold it to me.'); });
    tap(L, 'left', 'A banjo', ...B('left', 'banjo', [60, 380, 190, 500]), function () { var c = ctx(); if (!c) return; [62, 67, 71, 74, 79].forEach(function (m, i) { pluck(mtof(m), c.currentTime + i * .11, .2, .99); }); say('The banjo was a lodger’s. He left in a hurry. He left the banjo.'); });
    tap(L, 'left', 'A tambourine', ...B('left', 'tambourine', [240, 440, 300, 500]), function () { for (var k = 0; k < 6; k++) (function (k) { setTimeout(function () { noise(.12, 6500, .08); }, k * 90); })(k); say('For séances. The spirits like a bit of rhythm.'); });
    tap(L, 'left', 'A musical saw', ...B('left', 'saw', [300, 456, 470, 500]), function () { voice('sine', mtof(72), 2.4, .08, { glide: mtof(79), vib: 6.5, depth: .02, att: .3 }); say('A carpenter’s saw, played with a bow. It sounds exactly like the house at three in the morning.'); });
    tap(L, 'left', 'An ocarina', ...B('left', 'ocarina', [510, 456, 560, 500]), function () { phrase([79, 76, 72], 280, function (f) { voice('sine', f, .4, .07, { vib: 4 }); }); say('A clay ocarina. Little sweet potato, the Italians call it. Hollow, like me.'); });
    tap(L, 'left', 'A cello, leaning on the wall', ...B('left', 'cello', [170, 560, 330, 800]), function () { voice('sawtooth', mtof(43), 2.2, .07, { lp: 700, vib: 4.5, depth: .006, att: .3 }); say(pick('cel', ['The cello. Atticus’s, though he says he only holds it for a friend.', 'Low enough to rattle the jars in the cellar.'])); });
    tap(L, 'left', 'A music stand', ...B('left', 'stand', [630, 380, 770, 780]), function () { say('A song Marie hums. I wrote it down. Don’t tell her.'); });
  }
  function stopTheme() { if (themeAudio) { themeAudio.pause(); } }
  window.addEventListener('pec-house-leave', function () { stopRoll(); });
  window.addEventListener('pec-house-leave', stopTheme);

  /* ================= THE MAP ROOM ================= */
  // Pins and souvenirs appear on episode release days (Boston time).
  var PINS = [['2026-11-01', 470, 330, 'Boston', 'Boston. Every story so far happened here; the inset shows where.'],
    ['2026-11-01', 238, 252, 'the Pickwick Club', 'The Pickwick Club, Hanover Street. July 1925: the floor went, and the dancers with it.'],
    ['2026-11-01', 312, 332, 'Fort Warren, Georges Island', 'Fort Warren, on Georges Island. The Lady in Black walks the ramparts. Wear a coat.'],
    ['2026-11-01', 190, 248, 'the Ether Dome', 'The Ether Dome, Mass General. October 1846: the first public operation under ether. Padihershef the mummy lives upstairs.'],
    ['2026-11-26', 206, 268, 'the Medical College', 'The Medical College, North Grove Street. Dr. Parkman went in. Most of him didn’t come out.'],
    ['2026-12-06', 222, 290, 'the Dime Museum', 'Scollay Square, and the dime museums. Ten cents to see a wonder, and the wonder got nothing.'],
    ['2026-12-13', 500, 136, 'Boon Island', 'Boon Island, off York, Maine. December 1710. Fourteen men on a rock. You know the rest, or you will.'],
    ['2026-12-20', 396, 482, 'Chicopee Falls', 'Chicopee Falls, Christmas Eve, 1919. Good French whiskey had come upriver. It wasn’t French, and it wasn’t whiskey.']];
  function svgs(body) { return '<svg viewBox="0 0 60 50">' + body + '</svg>'; }
  var SOUV = [['2026-11-01', 'A dance card, Pickwick Club, 1925', svgs('<rect x="14" y="4" width="32" height="42" rx="2" fill="#efe4c8" stroke="#8a6a3a"/><line x1="20" y1="14" x2="40" y2="14" stroke="#8a6a3a"/><line x1="20" y1="22" x2="40" y2="22" stroke="#8a6a3a"/><line x1="20" y1="30" x2="34" y2="30" stroke="#8a6a3a"/><path d="M30 4 Q30 -2 36 0" stroke="#b02040" fill="none" stroke-width="2"/>'), 'A dance card from the Pickwick Club, the night of the collapse. Three dances pencilled in. The fourth never happened.'],
    ['2026-11-01', 'A spider in a matchbox', svgs('<rect x="10" y="18" width="40" height="22" fill="#c84a30" stroke="#6a2a10"/><rect x="10" y="12" width="26" height="10" fill="#e8d8b0" stroke="#6a2a10"/><circle cx="40" cy="14" r="4" fill="#111"/><path d="M36 12 L30 8 M36 16 L30 20 M44 12 L50 8 M44 16 L50 20" stroke="#111" stroke-width="1.5"/>'), 'From John Quincy Adams’s spider diary. He watched them for hours. This one watches back.'],
    ['2026-11-01', 'A scrap of black veil', svgs('<path d="M8 8 Q30 2 52 8 L46 44 Q30 36 14 44 Z" fill="#111" opacity=".85"/><path d="M12 14 L48 14 M14 22 L46 22 M16 30 L44 30" stroke="#444" stroke-width=".8"/>'), 'Caught on a bramble on Georges Island. Nobody on the island owns a veil. Nobody living.'],
    ['2026-11-01', 'Morton’s ether inhaler', svgs('<path d="M16 44 L16 22 Q30 4 44 22 L44 44 Z" fill="#cfe4e4" opacity=".5" stroke="#9ab"/><ellipse cx="30" cy="38" rx="10" ry="6" fill="#e8d890"/><rect x="12" y="44" width="36" height="4" fill="#7a5a30"/>'), 'Morton’s inhaler, from the Ether Dome, October 1846. A glass globe, a sponge soaked in ether, a brass mouthpiece. Don’t sniff it. Don’t look at me like that.'],
    ['2026-11-29', 'A strip of very old linen', svgs('<path d="M6 30 Q20 20 30 28 T54 22 L54 30 Q40 36 30 34 T6 38 Z" fill="#c8b48a" stroke="#8a7040"/><path d="M14 32 L22 28 M30 31 L38 28" stroke="#8a7040"/>'), 'Padihershef’s. Mummy linen. He gave it freely, by which I mean he didn’t object.'],
    ['2026-11-26', 'A turkey wishbone', svgs('<path d="M30 46 L30 34 M30 34 Q18 20 14 6 M30 34 Q42 20 46 6" stroke="#e8dcc0" stroke-width="5" fill="none" stroke-linecap="round"/>'), 'Professor Webster gave the janitor a Thanksgiving turkey. The janitor still went through the wall. Make a wish.'],
    ['2026-12-06', 'A ticket: admit one, ten cents', svgs('<rect x="4" y="14" width="52" height="24" fill="#d8b860" stroke="#7a5a20"/><circle cx="4" cy="26" r="5" fill="#2a1c12"/><circle cx="56" cy="26" r="5" fill="#2a1c12"/><text x="30" y="30" font-size="9" text-anchor="middle" fill="#3a2a10" font-family="Georgia">ADMIT 10¢</text>'), 'Austin & Stone’s, Scollay Square. Ten cents. The exhibits paid a good deal more.'],
    ['2026-12-13', 'A wedge of cheese, under a cloth', '<svg viewBox="0 0 60 40"><path d="M4 34 L56 34 L56 20 Z" fill="#e8c860" stroke="#8a6a20" stroke-width="2"/><circle cx="40" cy="28" r="3" fill="#c8a040"/><circle cx="48" cy="24" r="2" fill="#c8a040"/></svg>', 'From Boon Island. Don’t eat it. Really, don’t.'],
    ['2026-12-20', 'A little brown whiskey bottle, corked', '', 'From the American House in Chicopee Falls, Christmas Eve, 1919. There’s still a finger of it in the bottom. The cork went in hard, and it stays in.']];
  function maps(L) {
    var day = bostonDay();
    PINS.forEach(function (p) {
      if (day < p[0]) return;
      var pin = at(L, 'front', 'rm-pin', p[1] - 10, p[2] - 22, p[1] + 10, p[2] + 2);
      tap(L, 'front', 'A pin on the map: ' + p[3], p[1] - 22, p[2] - 30, p[1] + 22, p[2] + 10, function () { say(p[4]); });
    });
    tap(L, 'front', 'A great chart of New England. Tap to open the map board.', ...B('front', 'chart', [60, 60, 764, 512]), function () { openFrame('map-board.html?embed=1', 'The map board'); });
    // the shelves' own tap goes in first, so each souvenir's tap sits on top of it (21 Dec 2026, Marie: some souvenirs said nothing)
    tap(L, 'right', 'The souvenir shelves', ...B('right', 'shelves', [360, 80, 780, 140]), function () { say('Something comes home from every story. The shelf fills as the season goes.'); });
    var shelf = SOUV.filter(function (it) { return day >= it[0]; });
    shelf.forEach(function (it, i) {
      // five or more to a board once the shelf fills up (21 Dec 2026)
      // standing on the two boards of the re-rendered wall (tops at y 262 and 325), four to a board (21 Dec 2026: they floated)
      var per = Math.max(4, Math.ceil(shelf.length / 2)), gap = 328 / per, w = Math.min(76, gap + 8), row = i < per ? 0 : 1, col = i % per, x = 380 + col * gap, yb = row ? 325 : 262;
      at(L, 'right', 'rm-souvenir', x, yb - 55, x + w, yb, '<img alt="" src="' + A + 'souv-' + SOUV.indexOf(it) + '.png?v=3d2">');   // modelled in Blender: tools/props_curios3d.py
      tap(L, 'right', it[1], x - 2, yb - 60, x + gap - 2, yb + 4, function () { say(it[3]); });
    });
    tap(L, 'right', 'A globe', ...B('right', 'globe', [76, 406, 284, 800]), function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); say(pick('globe', ['It spins. It always stops at Boston. I’ve stopped asking why.', 'Somebody has drawn a small skull on Massachusetts.'])); });
    tap(L, 'back', 'The door, back to the hall', ...B('back', 'door', [300, 170, 524, 800]), function () { creak(); go('hall', 'door'); });
    // the map cabinet (16 Dec, Marie): one drawer per story; open one and the map unrolls. Maps: tools/rooms_art10.py
    var MAPS = [['ep01', 'Beach Street', 'Episode 1: Forty Feet Down', 'episodes/ep01-forty-feet-down.html'], ['ep02', 'Boston Harbor', 'Episode 2: The Lady in Black', 'episodes/ep02-lady-in-black.html'],
      ['ep03', 'The Ether Dome', 'Episode 3', 'episodes/ep03-ether-dome.html'], ['ep04', 'The Medical College', 'Episode 4: A Turkey for Mr. Littlefield', 'episodes/ep04-turkey-for-mr-littlefield.html'],
      ['ep05', 'Scollay Square', 'Episode 5: Worth His Weight in Dimes', 'episodes/ep05-worth-his-weight-in-dimes.html'], ['ep06', 'Boon Island', 'Episode 6: Boon Appétit', 'episodes/ep06-boon-appetit.html'],
      ['ep07', 'The Whiskey’s Road', 'Episode 7: A Long Winter’s Nap', 'episodes/ep07-a-long-winters-nap.html'],
      ['padihershef', 'Padihershef’s Journey', 'Bonus episode', 'episodes/bonus-padihershef.html']];
    function chest() {
      card('<h2>Maps of the Stories</h2><p class="rm-hand">One drawer for every story. I drew them myself, from memory, so don’t navigate by them.</p><div class="rm-drawers">' +
        MAPS.map(function (m, i) { return '<button type="button" class="rm-drawer" data-m="' + i + '"><b>' + m[1] + '</b><small>' + m[2] + '</small></button>'; }).join('') + '<button type="button" class="rm-drawer" disabled><b>Empty</b><small>The next story’s. I haven’t drawn it yet.</small></button></div>');
      Array.prototype.forEach.call(document.querySelectorAll('.rm-drawer[data-m]'), function (b) { b.addEventListener('click', function () {
        var m = MAPS[+b.getAttribute('data-m')]; tone(180, .4, 'sawtooth', .015, 120);
        card('<h2>' + m[1] + '</h2><p class="rm-hand">' + m[2] + '</p><img class="rm-map" alt="Petunia’s hand-drawn map: ' + m[1] + '" src="images/maps/' + m[0] + '.webp"><p><a class="soc-btn" href="' + m[3] + '">The story</a> <button type="button" class="soc-btn rm-back">Back to the drawers</button></p>');
        var bk = document.querySelector('.rm-back'); if (bk) bk.addEventListener('click', chest);
      }); });
    }
    tap(L, 'back', 'A plan chest: maps of the stories, one drawer each', ...B('back', 'plan', [20, 440, 280, 800]), function () { tone(160, .5, 'sawtooth', .015, 110); chest(); });
    tap(L, 'left', 'Framed sea charts', ...B('left', 'charts', [60, 100, 790, 340]), function () { say(pick('chrt', ['Soundings off Cape Ann. The numbers are fathoms. The little crosses are wrecks.', 'Charts of the harbour, 1790s. Two of the islands aren’t there any more.'])); });
    tap(L, 'left', 'A barrel of rolled charts', ...B('left', 'barrel', [10, 560, 160, 800]), function () { say('Charts nobody has unrolled since 1880. One of them is warm.'); });
    tap(L, 'back', 'Tide tables, framed', ...B('back', 'tides', [600, 160, 780, 420]), function () { say('High water at the wrong times, mostly. They were printed for 1910.'); });
    tap(L, 'left', 'A sea chest', ...B('left', 'chest', [110, 600, 430, 790]), function () { say('A sailor’s chest. The sailor is not included. Probably.'); });
    tap(L, 'left', 'A ship in a bottle', ...B('left', 'ship', [180, 540, 380, 600]), function () { say('The Nottingham Galley, before the rock. I like her better in the bottle.'); });
    tap(L, 'left', 'A brass telescope on a tripod', ...B('left', 'telescope', [520, 500, 780, 780]), function () { say('It points out to sea. On a clear night you can see a light where there oughtn’t to be one.'); });
  }

  /* ================= THE ATTIC ================= */
  function attic(L) {
    // 16 Dec: rebuilt in 3D, tools/room3d_attic.py
    skyAt(L, 'front', 0, 0, 824, 820, [22, 20, 34]);
    // the attic was Celandine's sickroom in the 1860s (22 Dec 2026, Marie; a nod to Gilman's The Yellow Wallpaper, never quoted):
    // a strip of the old paper left behind the boxes, and four bolt holes in the boards where a bed was fixed to the floor
    img(L, 'back', 'attic-yellowpaper.png?v=2', 138, 318, 206, 548, 'rm-yellowpaper');
    tap(L, 'back', 'A strip of old yellow wallpaper, left behind the boxes', 132, 312, 212, 552, function () {
      say(pick('ayp', ['The paper came down the year I moved in. I missed a strip. I didn’t like the way it watched, and I’d rather not discuss it.', 'Yellow paper, at the top of the house, where the family kept people they didn’t care to explain. Somebody lay up here a long time, looking at that pattern.', 'Leave it. If you look at it long enough the pattern starts to look back, and then you have to decide whether you believe in that sort of thing.']));
    });
    tap(L, 'floor', 'Four old bolt holes in the floorboards', 330, 300, 470, 420, function () {
      say(pick('abolt', ['Four bolt holes, a bed’s width apart. A bed was fixed to the floor up here once, so it couldn’t be moved. Or so nobody in it could move it.', 'The boards are worn in a path round where the bed stood. Someone walked round and round it for years. I know who.']));
    });
    hotTaps(L, 'attic', {
      roofhatch: ['A hatch in the roof, with a short ladder: up to the widow’s walk', function () { creak(); fade('Up through the hatch…', function () { build('roof'); }); }],
      case: ['A glass case, locked: Season One', function () {
        // the Mad Scientist's key (keep.js KEYS) opens it, and Marie's: what this visitor has of the season so far, laid out as the museum it becomes in April
        if (!(holds('case') || ls('pec-curator') === '1')) { say('The season museum. Season One goes in here when it’s over, in April. Locked till then; I have the only key, and I’ve put it somewhere clever.'); return; }
        var Kp = window.PeculiariumKeep, S = window.PeculiariumSubject, f = Kp.finds.all('specimens'), w = Kp.finds.all('weekly'), o = Kp.finds.all('organs'), vis = Kp.finds.all('visitors');
        var rows = [];
        rows.push('<li><b>The ten specimens:</b> ' + Object.keys(f).length + ' of 10</li>');
        rows.push('<li><b>From the episodes:</b> ' + Object.keys(w).length + '</li>');
        if (S && S.on()) rows.push('<li><b>The Works:</b> ' + Object.keys(o).length + ' of 12 jars, and the frame ' + Object.keys(f).length + ' of 10</li>');
        rows.push('<li><b>Visiting specimens:</b> ' + Object.keys(vis).length + '</li>');
        card('<h2>Season One</h2><p class="rm-hand">Your key fits. The case is empty but for the labels; the season goes in on April 11, and what you found goes in with it.</p><ul class="rm-book">' + rows.join('') + '</ul><p class="rm-small">Petunia: “Don’t breathe on the glass. Nothing in here is finished, and neither are you.”</p>');
      }],
      window: ['A round window', function () { say('The only window up here. The pigeons think it’s theirs.'); }],
      raven: ['A stuffed raven on the case', function () { tone(300, .2, 'sawtooth', .02, 200); say(pick('rav', ['Nevermore, says nobody. He was a gift from a Mr. Poe’s admirer. He came stuffed. I checked.', 'His eye follows you. It’s glass. It still follows you.'])); }],
      lamb: ['A two-headed lamb under a glass dome', function () { say(pick('lamb', ['A two-headed lamb, stuffed and mounted under glass. Born in Vermont in 1858, lived a day. The left head was the clever one.', 'Taxidermy oddities are a weakness of mine. So are lambs. Don’t tell the butcher.'])); }],
      trunks: ['Three old trunks, and a stack of hatboxes', function () { say(pick('trunk', ['Costumes, mostly. And one trunk nobody has the key to.', 'Labels from Liverpool, Calcutta and Lowell. Somebody in this family travelled, and came back with less than they took.', 'Hatboxes. One of them is heavy. Hats aren’t heavy.'])); }],
      jewel: ['A tray of mourning jewellery: jet beads, a hairwork brooch', function () { say('Jet from Whitby, and a brooch woven from someone’s hair. I collect them. Every one is somebody who was missed.'); }],
      dressform: ['A dress form in a half-mourning dress: plum silk, trimmed in black', function () { say(pick('form', ['It came with the house, like most things up here. It moves when you’re not looking. It’s fine.', 'Half-mourning: after the two years in black crape you were allowed plum, with black at the edges. I wore the black for a week and then took up anatomy instead.', 'Plum means the worst is over. Somebody wore that and felt better. Mostly.'])); }],
      bones: ['A classroom skeleton on a stand: Mr. Bones', function (b) {
        b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); for (var k = 0; k < 5; k++) setTimeout(function () { tone(900 + Math.random() * 600, .05, 'square', .02); }, k * 70);
        say(pick('bones', ['Mr. Bones, from the Medical College. Retired. He clatters when the trams go by. There are no trams.', 'Articulated with brass wire. I did his left hand myself; the college did it backwards.', 'Two hundred and six bones. Count them. He’s got two hundred and seven. I don’t know where the extra came from.']));
      }],
      lady: ['A mannequin in an enormous dress and an enormous hat', function () { say(pick('lady', ['Aunt Celandine’s afternoon dress, 1885, with the bustle. The hat has a whole ostrich on it, more or less.', 'Nobody puts the hat on. The last person who did started speaking in Celandine’s voice for a week.', 'She faces the window at night. I turn her back every morning.'])); }],
      horse: ['A rocking horse', function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); tone(120, .4, 'triangle', .02, 100); say(pick('horse', ['It rocks by itself sometimes. Draughts. Let’s say draughts.', 'Its name is Bucephalus. Nobody rode it. Something does.'])); }],
      hatchdown: ['The hatch, down to the landing', function () { creak(); go('land', 'down'); }],
      phono: ['A phonograph with a great brass horn, and a crate of 78s', function () {
        // a crackly tango, from her collection of old recordings
        say(pick('phono', ['A tango, on a record from Buenos Aires, 1913. Atticus won’t dance it. The coat stand will.', 'Old recordings are a weakness of mine. Voices that stopped, still going round.']));
        var n = [392, 0, 392, 440, 466, 0, 440, 392, 349, 0, 392, 330, 294, 0, 0, 294, 330, 349, 392, 440, 0, 392, 349, 330];
        n.forEach(function (f, i) { setTimeout(function () { if (f) tone(f, .26, 'triangle', .035); if (i % 4 === 0) tone(f ? f / 2 : 98, .2, 'sine', .03); noise(.05, 2500, .006); }, i * 210); });
      }],
      boxes: ['Boxes for when the neighbours move in', function () {
        var G = window.PeculiariumGames;
        if (G && G.on('house')) say(pick('nbx', ['The guest room things, a tea set, and Atticus’s coats. Petunia had them brought up when you signed for Keeping House. They come down when the ghosts do.', 'A.N. – coats. He has eleven. They all look the same. He says they don’t.']));
        else say('Boxes marked GUEST ROOM, TEA SET and A.N. – COATS. Things for when the neighbours move in. That’s Keeping House, at the gaming table, if you’d like them to.');
      }],
      bulb: ['A bare bulb on a cord', function () { say('Atticus wired it in 1911. It hums a note he says is a B flat. It flickers when someone says his name downstairs.'); }]
    });
  }

  /* ================= ATTICUS'S TUNNELS ================= */
  // Atticus's workshop under the cellar (11 Dec, from Marie's notes on him): the furnace, the long bench and its retorts, the Charles
  // through the brick at high tide, his father's cane, THE ANIMUS on the wall, the tally, his notes against forgetting, the bricked-up
  // way through to the receiving vault (Ep 8, 27 Dec). All lines are drafts for Marie.
  var ANOTES = ['You are Atticus Nobody. You live here.', 'Petunia is upstairs. She will want to know you are back. Tell her before she finds out.', 'Mind the third stair.', 'Your coat is on the nail. Your hat is on the coat.', 'Do not open the vault before the thaw.', 'If you have forgotten the snuffbox: you sold it. On a Wednesday.', 'Eat something. She will ask.', 'The furnace must not go out.', 'Whatever you found last time, write it down this time.', 'The tide comes in at the hour on the card by the bench. Move the books.', 'Whatever you are looking for, write it down before you go looking.'];
  /* the dark walk (16 Dec, Marie): a short way into the tunnel, in the dark. It bends, and bends, and brings you back out where you
     went in. No light to see by; that comes later, with a lantern (pec-lantern). */
  /* the household as people (16 Dec, Marie): Petunia and Atticus, built in Blender (tools/char_blender.py), rendered into the
     room they stand in. assets/rooms/chars/chars.json says which face and where. */
  var CHARS = null, CHARV = 4;
  // Petunia's hat lines, kept for when she has her hats again (Marie, 21 Dec 2026: out of use until then)
  var HAT_LINES = { petunia: ['Mind the hat pins. Nine inches. I’ve never needed a second one, but I like to be prepared.',
    'Noli me tangere. It’s on the ribbon so I don’t have to keep saying it.'] };
  var WHO = {
    petunia: ['Petunia', ['Port? It’s the good one. The bad one is for guests I don’t like. You’re getting the good one, for now.', 'Don’t mind the stitches. Everyone has seams; mine are just honest about it.', 'I am not a ghost. I am a triumph of science. Sit down.']]
  };
  function figure(L, room, who) {
    function put(J) {
      var f = J && J[room] && J[room][who]; if (!f || cur !== room) return;
      // an idle loop (breathing, a slow turn of the head) when there is one; the still picture otherwise and in calm mode
      var still = 'chars/' + who + '-' + room + '.png?v=' + CHARV, loop = 'chars/' + who + '-' + room + '-idle.webp?v=' + CHARV;
      var calm = false; try { calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
      var b = f.box, im = img(L, f.face, (f.anim && !calm) ? loop : still, b[0], b[1], b[2], b[3], 'rm-fig');
      var w = b[2] - b[0]; tap(L, f.face, WHO[who][0], b[0] + w * .18, b[1], b[2] - w * .25, b[3], function () { say(pick('fig-' + who, WHO[who][1])); });
    }
    if (CHARS) { put(CHARS); return; }
    fetch(A + 'chars/chars.json?v=' + CHARV).then(function (x) { return x.json(); }).then(function (j) { CHARS = j; put(j); }).catch(function () {});
  }
  /* the Lodger Below (16 Dec, Marie): it lives in the pipes and the culvert, it steals from the kitchen, and what it takes turns up
     later in the yard drain, where the crows mob it. pec-lodger logs sightings; pec-lodger-took holds what it has taken. */
  function lodgerLog(where) { try { var lg = JSON.parse(ls('pec-lodger') || '[]'); lg.push([where, Date.now()]); ls('pec-lodger', JSON.stringify(lg.slice(-30))); } catch (e) {} }
  function lodgerTook() { try { return JSON.parse(ls('pec-lodger-took') || '[]'); } catch (e) { return []; } }
  function lodgerTake(thing) { var t = lodgerTook(); t.push([thing, Date.now()]); ls('pec-lodger-took', JSON.stringify(t.slice(-12))); lodgerLog('sink'); }
  function darkWalk() {
    var lamp = ls('pec-lantern') === '1', step = 0, h = H();
    var STEPS = lamp ? ['Your lantern makes a small room of light, and the tunnel walks along inside it.', 'Old brick, then older stone. Chalk marks at shoulder height: arrows, and a name you nearly read.', 'The way splits. One side smells of the river. The other smells of lilies. Not tonight.', 'You turn back, and the workshop is right there, closer than it should be.']
                      : ['Ten steps in, the furnace light gives up. You put a hand on the wall. It’s wet, and colder than the air.', 'Your feet find the floor sloping down. Water somewhere, dripping in no rhythm at all.', 'The tunnel bends left. Then left again. Something breathes out, slowly, a long way ahead. Or behind.', 'Left again. A warm glow ahead: the furnace. You’re back where you started, and you never turned round.'];
    /* 16 Dec (Marie): with a lantern, the walk ends at the culvert under the street, where the Lodger Below lives, and something
       much bigger than you throws its shadow across the brick. It never comes closer. You always want to back off. */
    if (lamp) STEPS = STEPS.slice(0, -1).concat(['The tunnel ends at a brick culvert: a black mouth running off under the street. The water in it moves, and there is no current.',
      'Your lantern throws your shadow on the far wall. Then a second shadow rises beside it, much larger, and it moves when you don’t.', STEPS[STEPS.length - 1]]);
    var v = el('div', 'rm-dark', h.stage, '<p></p><div class="rm-dark-btns"><button type="button" class="rm-dark-go">Keep going</button><button type="button" class="rm-dark-back">Turn back</button></div>');
    v.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    var p = v.querySelector('p');
    function show() {
      p.textContent = STEPS[step]; p.classList.remove('in'); void p.offsetWidth; p.classList.add('in'); v.style.setProperty('--d', Math.min(1, .86 + step * .05));
      drip(1 + step); if (step === 2) tone(55, 2.4, 'sine', .04, 48);
      if (lamp && /second shadow/.test(STEPS[step])) {
        var sh = el('i', 'rm-lurk' + (calm() ? ' calm' : ''), v); tone(38, 3.5, 'sawtooth', .05, 30); noise(2.5, 120, .08);
        try { var lg = JSON.parse(ls('pec-lodger') || '[]'); lg.push(['culvert', Date.now()]); ls('pec-lodger', JSON.stringify(lg.slice(-30))); } catch (e) {}
        v.querySelector('.rm-dark-go').textContent = 'Back away';
      }
      if (step === STEPS.length - 1) { v.querySelector('.rm-dark-go').textContent = 'Step out'; v.querySelector('.rm-dark-back').hidden = true; }
    }
    function done() { v.classList.add('off'); setTimeout(function () { v.remove(); }, 900);
      say(lamp ? 'Not tonight. But it goes somewhere.' : pick('dark', ['It doesn’t go anywhere, says Atticus. Not without a light, it doesn’t.', 'Bring a lantern next time. The tunnel likes to be looked at.', 'You were gone four minutes. It felt like one. It always does, in there.'])); }
    v.querySelector('.rm-dark-go').addEventListener('click', function () { if (step >= STEPS.length - 1) { done(); return; } step++; show(); });
    v.querySelector('.rm-dark-back').addEventListener('click', function () { done(); });
    requestAnimationFrame(function () { v.classList.add('on'); show(); });
  }
  /* who answers in the mirror (16 Dec, Marie): any spirit at all, but most often Great-Aunt Celandine, who has opinions.
     Petunia, who doesn't believe in ghosts, is annoyed whenever she has to acknowledge it. */
  var MIRROR = [
    [/\b(who|what) are you\b/i, ['a lodger, like you', 'older than the glass', 'Celandine. Tell Petunia to sit up straight. — C.']],
    [/\b(hello|hi|hey|good (evening|morning|night))\b/i, ['hello', 'hello yourself', 'I see you', 'Finally, a caller. — C.']],
    [/\b(help|scared|afraid)\b/i, ['you are safe here', 'light a candle', 'not in this house', 'Nothing here will hurt you. Not tonight. — C.']],
    [/\b(petunia|pickman)\b/i, ['she knows', 'upstairs', 'behind you', 'My niece. She never visits. — C.']],
    [/\b(atticus)\b/i, ['downstairs', 'he hears you', 'tell him nothing', 'That boy owes me a waltz. — C.']],
    [/\b(celandine|aunt)\b/i, ['Present. — C.', 'You rang? — C.', 'Don’t touch my hat in the attic. — C.']],
    [/\b(love)\b/i, ['so did I', 'once', 'black ribbon', 'The letters behind the book. Ask her. — C.']],
    [/\b(planet|portal|linen|astrology|stars)\b/i, ['not yet', 'the planets in a row', 'Count the days in my ephemeris. — C.']],
    [/\?$/, ['yes', 'no', 'ask the ball', 'after the thaw', 'not in this house', 'Yes, dear. — C.', 'Certainly not. — C.']]];
  var MDEF = ['I see you', 'behind you', 'stay', 'not yet', 'we were here first', 'who let you in', 'Lovely handwriting. — C.', 'wipe it before she sees'];
  var MPET = ['There’s no one in the mirror. It’s condensation. I’m a woman of science.', 'If that was Aunt Celandine, she can stop it. She’s been dead since 1871 and she still interrupts.', 'Don’t encourage it.', 'The steam writes back sometimes. I don’t. Mostly.'];
  // Celandine's face drifts up through the steam when she's the one answering (a small Lottie loop, assets/lottie/celandine.json)
  function wisp(host) {
    if (calm()) return;
    function go() {
      var d = el('div', 'rm-wisp', host); var an = window.lottie.loadAnimation({ container: d, renderer: 'svg', loop: false, autoplay: true, path: 'assets/lottie/celandine.json?v=1' });
      an.addEventListener('complete', function () { an.destroy(); d.remove(); });
    }
    if (window.lottie) { go(); return; }
    var sc = document.createElement('script'); sc.src = 'assets/vendor/lottie/lottie_light.min.js?v=5122'; sc.onload = go; document.head.appendChild(sc);
  }
  function mirrorWrite(fog, after) {
    card('<h2>Write in the mirror</h2><p class="rm-hand">Breathe on the glass and write something with your finger. Keep it short; the steam doesn’t last.</p><form class="rm-mw"><input maxlength="28" autocomplete="off" aria-label="What you write in the mirror" placeholder="hello?"><button type="submit" class="soc-btn">Write it</button></form>');
    var f = document.querySelector('.rm-mw'), inp = f && f.querySelector('input'); if (!f) return; setTimeout(function () { inp.focus(); }, 300);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var t = (inp.value || '').trim().slice(0, 28); if (!t) return; closeFrame();
      var ans = MDEF; MIRROR.some(function (m) { if (m[0].test(t)) { ans = m[1]; return true; } return false; });
      var reply = ans[Math.floor(Math.random() * ans.length)], sp = fog.querySelector('span');
      sp.textContent = t; fog.classList.add('on'); tone(1800, .4, 'sine', .01, 1700);
      setTimeout(function () { sp.textContent = t + ' … ' + reply; tone(220, 1.2, 'sine', .02, 200); if (/— C\.$/.test(reply)) wisp(fog); }, 3200);
      setTimeout(function () { say(pick('mwr', MPET)); }, 4200);
      setTimeout(function () { fog.classList.remove('on'); after && after(); }, 9000);
    });
  }
  function linen() {
    card('<h2>The linen cupboard</h2><img class="rm-map" alt="Inside the linen cupboard: folded sheets and towels, some odd things tucked among them, and a faint glow at the back" src="' + A + 'linen-open.webp?v=2">' +
      '<p class="rm-hand">Sheets, towels, lavender. And a set of false teeth, a porcelain doll’s arm, a horseshoe, and a box that says do not move these.</p>' +
      '<p><button type="button" class="soc-btn rm-dig">Reach in behind the linen</button></p>');
    var b = document.querySelector('.rm-dig'); if (!b) return;
    b.addEventListener('click', function () {
      tone(110, 2.5, 'sine', .03, 90); setTimeout(function () { tone(165, 2, 'sine', .02, 140); }, 400);
      card('<h2>Behind the linen</h2><p class="rm-hand">Your hand goes past the sheets, past the back of the cupboard, and keeps going. The air on the other side is cold and smells of snow and pine. Somewhere a bell is ringing, very far off.</p>' +
        '<p class="rm-hand">Then the wood is there again, solid, and your fingers are dusty.</p>' +
        (mayEnter('beyond') ? '<p class="rm-hand">The cold keeps coming through. This time the wood doesn’t come back.</p><p><button type="button" class="soc-btn rm-through">Step through</button></p>'
         : '<p>Not yet. The family says the way opens when the planets stand in a row. Great-Aunt Celandine kept the dates in her ephemeris. Someone has circled one.</p>'));
      var t = document.querySelector('.rm-through');
      if (t) t.addEventListener('click', function () { closeFrame(); tone(80, 2, 'sine', .03, 60); fade('Through the sheets, into the cold…', function () { go('beyond', 'door'); }); });
    });
  }
  function tunnels(L) {
    var vaultDay = '2026-12-27', day = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
    tap(L, 'front', 'The furnace, glowing', ...B('front', 'furnace', [30, 40, 270, 800]), function () { tone(70, 1.2, 'sawtooth', .03, 50); say(pick('furn', ['His furnace. It hasn’t gone out in sixty years. He has, several times.', 'Warm your hands. Not too close; it remembers who it’s burned.', 'He keeps it fed day and night. Something down here needs the heat.'])); });
    tap(L, 'front', 'The tunnel, going on into the dark. Tap to walk in.', ...B('front', 'tunnel', [290, 200, 534, 800]), function () { darkWalk(); });
    tap(L, 'front', 'A bricked-up arch, the mortar still pale: VAULT, not till the thaw', ...B('front', 'vault', [556, 150, 806, 800]), function (b) {
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      if (day >= vaultDay) say('The receiving vault. In winter the ground was too hard to dig, so the dead waited here for spring. Some of them are still waiting.');
      else say(pick('vlt', ['Bricked up, recently. Behind it, the receiving vault, where the winter dead waited for the thaw. Not until the twenty-seventh.', 'Knock if you like. Don’t wait for an answer. Or do.']));
    });
    tap(L, 'right', 'Retorts and an alembic over a spirit lamp', ...B('right', 'retorts', [100, 370, 370, 545]), function () { tone(900, .3, 'sine', .02); setTimeout(function () { tone(700, .3, 'sine', .02); }, 400); say(pick('ret', ['Something distilling, a drop at a time. He says it’s the Animus. It smells of sulphur and the river.', 'Don’t touch the green one. Don’t touch the gold one either. He labels nothing, on purpose.'])); });
    tap(L, 'right', 'The long bench, with leather straps', ...B('right', 'bench', [60, 545, 764, 800]), function () { say(pick('bnch', ['The long bench. The straps are for the work, he says. Some nights the work struggles.', 'Scrubbed, mostly. The stains are older than either of us.'])); });
    tap(L, 'right', 'Bottles in a row', ...B('right', 'bottles', [374, 450, 504, 545]), function () { say('Mercury, sulphur, salt, and one he only calls “the fourth”.'); });
    tap(L, 'right', 'A letter on the bench, sealed, addressed to P.', ...B('right', 'letter', [556, 486, 646, 540]), function () { say(day >= vaultDay ? 'His letter to Petunia, about Mrs. Piper. It’s been opened. By her. She read it twice.' : 'His letter to Petunia, sealed, about a medium in Boston. Not to be opened until the twenty-seventh. He wrote that on the back, twice.'); });
    tap(L, 'right', 'Letters, in his hand', ...B('right', 'letters', [510, 490, 680, 540]), function () { say('Letters he never sent. He writes them so the next Atticus will know what this one thought.'); });
    tap(L, 'right', 'A candle', ...B('right', 'candle', [680, 430, 720, 540]), function () { say('Lit. He’s always just stepped out.'); });
    tap(L, 'right', 'Tools on a rail', ...B('right', 'tools', [140, 220, 680, 330]), function () { say('Lock picks, mostly. And a spoon. Ask him about the spoon.'); });
    tap(L, 'back', 'The steps, up to the laboratory', ...B('back', 'steps', [300, 160, 524, 800]), function () { creak(); go('lab', 'up'); });
    tap(L, 'back', 'His father’s cane, leaning by the steps', ...B('back', 'cane', [532, 440, 620, 800]), function () { say('His father’s cane. The initials on the head are worn nearly smooth under his thumb.'); });
    tap(L, 'back', 'THE ANIMUS, chalked on the brick', ...B('back', 'animus', [40, 190, 290, 440]), function () { say('THE ANIMUS. He’s crossed out the soul, memory, the will and the name. Under them, in fresher chalk: “Is this what remains once we’re gone?”'); });
    tap(L, 'back', 'A tally scratched into the brick', ...B('back', 'animus', [40, 460, 290, 600]), function () { say(pick('tally', ['A tally. Every mark is a time he came back. He doesn’t remember most of them; the marks do.', 'Thirty-three. He says thirty-three. The wall says otherwise, but the wall has had a hard life.'])); });
    var nIdx = -1;
    tap(L, 'back', 'Notes he’s pinned up for himself, in case he forgets', ...B('back', 'notes', [600, 170, 800, 560]), function () { nIdx = (nIdx + 1) % ANOTES.length; say('“' + ANOTES[nIdx] + '”'); });
    tap(L, 'left', 'A narrow cot', ...B('left', 'cot', [70, 600, 470, 790]), function () { say('He doesn’t sleep. He lies down to be polite.'); });
    tap(L, 'left', 'A trunk marked A. N.', ...B('left', 'trunk', [656, 670, 814, 800]), function () { say('A. N. Atticus Nobody, last of the Nobodys. The trunk is the only thing he hasn’t sold.'); });
    tap(L, 'left', 'His coat rack: the long black coat, the top hat, a red muffler', ...B('left', 'coat', [496, 64, 676, 810]), function () { say(pick('coat', ['His other coat. The hat’s the same hat. He only has the one.', 'Petunia bought him the coat rack. Before that, the coat lived on the floor and the hat lived on the skull.', 'The muffler is red so she can find him in the fog.'])); });
    tap(L, 'left', 'Water dripping from the ceiling', ...B('left', 'drip', [336, 0, 400, 590]), function () { [0, 1, 2].forEach(function (i) { setTimeout(function () { tone(1200 - i * 150, .12, 'sine', .03, 600); }, i * 900); }); say('The Charles comes through the brick at high tide. You can see the line on the walls. Keep your books off the floor.'); });
  }

  /* ================= THE LABORATORY ================= */
  // The Subject's frame (Marie's list: skull, spine, pelvis, ribcage, upper arms, lower arms, hands, upper legs,
  // lower legs, feet) is made of the ten brass specimens. Which specimen becomes which bone: DRAFT, for Marie.
  // Positions on a 360 x 580 stage are the reanimation's (assets/reanimate.js BONES).
  var BONES = [["skull.png", 151, 40, 58, 0], ["ribcage.png", 132, 104, 96, 0], ["spine.png", 168, 204, 24, 0], ["pelvis.png", 128, 244, 104, 0],
    ["humerus.png", 108, 114, 24, 6], ["humerus.png", 228, 114, 24, -6, "scaleX(-1)"], ["forearm.png", 101, 203, 24, 4], ["forearm.png", 235, 203, 24, -4, "scaleX(-1)"],
    ["hand-bones.png", 89, 282, 34, -4, "scaleY(-1)"], ["hand-bones.png", 237, 282, 34, 184], ["femur.png", 128, 280, 40, -3, "scaleX(-1)"], ["femur.png", 192, 280, 40, 3],
    ["shin.png", 132, 394, 36, -1, "scaleX(-1)"], ["shin.png", 192, 394, 36, 1], ["foot.png", 134, 498, 28, 4, "scaleX(-1)"], ["foot.png", 198, 498, 28, -4]];
  var FRAME = [['teeth', 'the skull', [0]], ['broom', 'the spine', [2]], ['cabinet-key', 'the pelvis', [3]], ['lantern', 'the ribcage', [1]],
    ['spiders', 'the upper arms', [4, 5]], ['notebook', 'the forearms', [6, 7]], ['splinter', 'the hands', [8, 9]], ['orange-oil', 'the thighs', [10, 11]],
    ['spectacles', 'the shins', [12, 13]], ['dime', 'the feet', [14, 15]]];
  var WORKS = [['brain', 'Brain', 'brain.png'], ['eyes', 'Eyes', 'eyeball.png'], ['tongue', 'Tongue', 'tongue.png'], ['larynx', 'Larynx', 'larynx.png'],
    ['lungs', 'Lungs', 'lungs.png'], ['heart', 'Heart', 'heart.png'], ['liver', 'Liver', 'liver.png'], ['spleen', 'Spleen', 'spleen.png'],
    ['stomach', 'Stomach', 'stomach.png'], ['kidneys', 'Kidneys', 'kidneys.png'], ['guts', 'Guts', 'guts.png'], ['pineal', 'Pineal gland', null]];
  function found() { var f = {}; try { f = JSON.parse(localStorage.getItem('pec-specimens') || '{}') || {}; } catch (e) {} return f; }
  function organs() { var o = {}; try { o = JSON.parse(localStorage.getItem('pec-organs') || '{}') || {}; } catch (e) {} return o; }
  /* ---------- THE WORKS, out in the house (27 Dec 2026, Marie's yes to the organ list in "Pickman House – organs, keys and Keeping House
     phase 3"). From its episode's Sunday each organ waits in a jar in the room its story points to (the schedule and the ledger's hints are
     WORKS in assets/subject.js; only where each jar stands is here). Tap it and it goes down to the laboratory, where its shelf jar fills.
     Only for people who chose The Works. Boxes are on the 824 x 820 face, standing on the surface named; a face re-rendered with that
     surface moved needs its box moved too (tests/taps.test.js looks). The lines are drafts for Marie. ---------- */
  var ORGANS = {
    liver:   ['gater', 'front', [520, 403, 550, 448], 'A jar on the crates, labelled: the liver (disputed)',
      'The liver. It came up with the salvage, and two parties still dispute who had the first of it. I have written disputed on the label and left it at that.'],
    eyes:    ['library', 'right', [512, 529, 538, 568], 'A jar on the bar cart: a pair of eyes',
      'A pair of eyes. Wood alcohol goes for the eyes first; these two never saw the new year. Mind the bottle beside them. It isn’t labelled either.'],
    tongue:  ['parlor', 'right', [388, 655, 418, 700], 'A jar on the whatnot: a tongue',
      'The tongue. It belonged to a lady who lent it to the dead at a dollar a sitting. Hold it to the light and you’ll see it still wants to say something.'],
    stomach: ['kitchen', 'right', [440, 500, 470, 545], 'A jar on the dresser, by the cups: a stomach',
      'The stomach. Found full. It has sat on the dresser all these years with a spoon of molasses for company, and the molasses has not let go.'],
    larynx:  ['attic', 'right', [452, 509, 478, 548], 'A jar by the jewel box: a larynx',
      'The larynx. She hung all night from an oak and walked home in the morning, hoarse. The rope’s mark is still on it. The oak was less lucky.'],
    lungs:   ['wing', 'right', [342, 490, 366, 526], 'A jar on the console table: a pair of lungs',
      'The lungs, from a lodger who went the way of the Browns of Exeter. Her people dug her up to be sure. I’d have told them what they’d find for a shilling and saved them the shovel.'],
    heart:   ['music', 'front', [318, 408, 346, 450], 'A jar on the piano: a heart',
      'The heart, on a day for hearts. Dr. Hunt kept hers thirty years in practice and the medical men never once let her sit beside them. It’s a good strong one.'],
    guts:    ['map', 'left', [330, 561, 358, 603], 'A jar on the plan chest: the guts',
      'The guts. Not a sea serpent’s. Something that saw a sea serpent and never got over it. The longest thing I own, and I am obliged to coil it.'],
    brain:   ['library', 'left', [695, 193, 725, 238], 'A jar on top of the chained case: a brain',
      'The brain. An iron bar once went clean through one very like it, and the man got up and asked after his dinner. This one hasn’t asked for anything.'],
    spleen:  ['tunnels', 'right', [332, 485, 362, 530], 'A jar on the bench: a spleen',
      'The spleen. The man who gave it dug eleven years on a ghost’s say-so and found clay. Vent it, the doctors said. He did, at length, and look where it got him.'],
    kidneys: ['glass', 'left', [455, 518, 483, 560], 'A jar by the potions: a pair of kidneys',
      'The kidneys. Poison leaves by way of them, which is how the nurse was caught, and how I know these two were in good order. Until they weren’t.']
  };
  /* ---------- KEEPING HOUSE, step 2: bringing her back (27 Dec 2026, Marie's yes to the lines). Marie's devices only, with Keeping House
     ticked, while a question has hold of Petunia (assets/keeping.js). In the room she's in: her potion bottle on the sill (tap: move it to
     her hand) and the room's lamp (tap: trim it). In the kitchen: Vesalius's dish by the range (one tap leaves it empty for him, a second
     fills it yourself, which spoils it for today). In the hall: the speaking tube brings Atticus when she's fraying or worse. Which of the
     three works changes by the day; keeping.js decides and says the words. Nobody is drawn: the room shows it in things. ---------- */
  var BOTTLE = { library: ['right', [352, 526, 374, 568]], lab: ['left', [485, 452, 507, 496]], map: ['back', [120, 476, 142, 520]] };
  function keepingHere(L, room) {
    var K = window.PeculiariumKeeping, Kp = window.PeculiariumKeep; if (!K || !K.here || !Kp || !Kp.settings.get('house')) return;
    var spell = K.here(room), hall = room === 'hall', kit = room === 'kitchen';
    function tell(t) { if (t) say(t); }
    if (spell && BOTTLE[room]) {
      var bf = BOTTLE[room][0], bb = BOTTLE[room][1];
      var bt = img(L, bf, '../house/vial-prussian.png?v=3d1', bb[0], bb[1], bb[2], bb[3], 'rm-potion');
      var btn = tap(L, bf, 'Her potion bottle, full, the cork in', bb[0], bb[1], bb[2], bb[3], function () { var t = K.coax('potion'); tell(t); if (t && !K.here(room)) { bt.classList.add('gone'); btn.remove(); } });
    }
    if (spell) {   // the lamp: the room's own lamp buttons, whichever face they are on
      ['front', 'right', 'back', 'left'].forEach(function (f) {
        Array.prototype.forEach.call(L[f].querySelectorAll('.rm-hot'), function (e) {
          if (!/lamp|gasolier|candle|lantern/i.test(e.getAttribute('aria-label') || '')) return;
          e.addEventListener('click', function (ev) { var t = K.coax('lamp'); if (t) { ev.stopImmediatePropagation(); ev.stopPropagation(); tell(t); } }, true);
        });
      });
    }
    if (kit) {
      var d = at(L, 'front', 'rm-dish', 260, 765, 335, 800, '<i></i>'), filled = false;
      tap(L, 'front', 'Vesalius’s dish, by the range', 260, 760, 335, 802, function () {
        var t = K.dish(filled); if (!t) { say(pick('dish', ['His dish. Empty, which is the natural state of a cat’s dish.', 'Vesalius eats at six and at ten, and at any other time he can arrange.'])); return; }
        tell(t); filled = true; d.classList.add('full');
      });
    }
    if (hall) {
      Array.prototype.forEach.call(L.front.querySelectorAll('.rm-hot'), function (e) {
        if (!/speaking tube/i.test(e.getAttribute('aria-label') || '')) return;
        e.addEventListener('click', function (ev) { var t = K.tube(); if (t) { ev.stopImmediatePropagation(); ev.stopPropagation(); tell(t); } }, true);
      });
    }
  }
  function organHere(L, room) {
    var S = window.PeculiariumSubject; if (!S || !S.on() || !S.waiting) return;
    S.waiting().forEach(function (w) {
      var o = ORGANS[w.organ]; if (!o || o[0] !== room) return;
      var face = o[1], b = o[2], art = w.organ === 'eyes' ? 'eyeball' : w.organ;
      var jar = at(L, face, 'rm-jar rm-works', b[0], b[1], b[2], b[3], '<img alt="" src="' + A + 'lab-jar.png?v=3d1"><img class="rm-organ" alt="" src="' + A + 'organ-' + art + '.png?v=3d2">');
      var t = tap(L, face, o[3], b[0], b[1], b[2], b[3], function () {
        if (!S.collectOrgan(w.organ)) return;
        say(o[4]); jar.classList.add('gone'); t.remove();
        setTimeout(function () { if (cur === room) say('Down to the laboratory with it. No. ' + w.n + ' of twenty-three. Your ledger has the chart.'); }, 6500);
      });
    });
  }
  /* ================= THE LABORATORY, built in 3D (16 Dec 2026: tools/room3d_lab.py). The game pieces (the bones on the slab,
     the chalk tally, the lever, the twelve jars) are the site's own, laid over the render where Blender says things are. ================= */
  function lab(L) {
    var f = found(), have = FRAME.filter(function (b) { return f[b[0]]; }), og = organs(), haveW = WORKS.filter(function (w) { return og[w[0]]; });
    var RING = function () { noise(.3, 900, .05); say(pick('shk1', ['For the subjects who wake up early. It happens more than the textbooks admit.', 'Bolted through the flagstones into the bedrock. Nobody has pulled one out yet. Several have tried.', 'Open, you’ll notice. I always leave them open. It’s a courtesy.'])); };
    var defs = {
      ring1: ['An iron ring let into the flagstones by the slab, with a chain and an open shackle', RING], ring2: ['An iron ring let into the flagstones by the slab, with a chain and an open shackle', RING], ring3: ['An iron ring in the floor, a chain, an open shackle', RING],
      chalkboard: ['A chalkboard: the Subject’s tally', function () { say('My tally. The frame, the works, and a good coat. The coat comes last.'); }],
      lamp: ['The operating lamp', function () { say('Electric, these days. Atticus wired it. It hums when someone’s on the slab.'); }],
      coil: ['An induction coil', function () { zap(); var sp = L.right.querySelector('.rm-spark'); if (sp) { sp.classList.remove('on'); void sp.offsetWidth; sp.classList.add('on'); }
        say(pick('coil', ['Don’t. Well. You did. Now your hair’s standing up.', 'Forty thousand volts, give or take. Mostly give.', 'It’s for the lever. And for keeping Atticus out of the cellar.'])); }],
      workslabel: ['A label: the works, keep cool', function () { say('The works: everything that makes a body more than a coat rack. One jar for each, as the season brings them.'); }],
      alembic: ['A copper alembic on a little furnace', function () { tone(140, 1, 'sine', .02, 120); drip(3); say(pick('alem', ['The alembic. Heat in the pot, vapour in the head, drops down the beak. The Pickmans have distilled everything in this house at least once.', 'Rosewater, spirits, and once, something from a chemist’s widow that she said was her husband. It wasn’t. Probably.'])); }],
      stairs: ['The stairs, up to the hall', function () { creak(); go('hall', 'up'); }],
      tunneldoor: ['An arched door, chained shut', function (b) {
        if (tunnelsOpen()) { creak(); go('tunnels', 'down'); return; }
        b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); noise(.3, 900, .08);
        say(pick('chain', ['Chained. Atticus keeps his own hours. After the third of January, he says.', 'His door, his chain, his padlock. January, he says. He’s very firm about January.'])); }],
      labkit: ['The lab kit on its pegs: a holland coat, a leather apron, face shields, goggles, gauntlets, and waders', function () { say(pick('kit', ['My apron. That stain was there when I bought it, I promise you.', 'Goggles for the coil, the shield for the alembic, gauntlets for the jars. The waders are for… reasons. We don’t discuss the waders.', 'The holland coat is the clean one. It has never once been clean.'])); }],
      rack: ['A rack of surgical instruments on the wall', function () { tone(2400, .2, 'triangle', .02); say(pick('rack', ['The amputation saw, a trephine for opening skulls, bone forceps, a catlin knife, a mallet, and a tourniquet. In that order, usually.', 'The trephine. Twist it and it cuts a neat round door in the skull. People have been doing that for seven thousand years, and some of them lived.'])); }],
      roll: ['A roll of surgical instruments', function () { tone(2200, .25, 'triangle', .03); say('Scalpels, lancets, a tenaculum. Clean, all of them. Cleaner than you’d think.'); }],
      bowl: ['A pewter bleeding bowl on a hook', function () { say('A bleeding bowl, with the lines for measuring ounces. Bleeding never cured anything. I keep it to remind me.'); }],
      retort: ['A glass retort over a spirit lamp', function () { tone(500, .6, 'sine', .015, 520); say(pick('ret', ['Something purple, reducing nicely. Don’t breathe in for a bit.', 'The retort: the oldest shape in chemistry. The alchemists drew it as a bird.'])); }],
      scales: ['Brass apothecary scales', function () { say('Grains and scruples. Twenty grains to a scruple, and I have very few scruples.'); }],
      mask: ['A wire-frame ether mask', function () { if (!calm()) { var v = el('div', 'rm-veil', H().stage); setTimeout(function () { v.remove(); }, 3200); }
        say(pick('mask', ['The mask goes over the nose and mouth, the gauze takes the drops, and you count backwards from ten. Nobody gets past six.', 'Morton used a glass globe with a sponge in it. This is kinder. Lie down first.'])); }],
      ether: ['A brown bottle labelled ETHER', function () { if (!calm()) { var v = el('div', 'rm-veil', H().stage); setTimeout(function () { v.remove(); }, 3200); }
        say(pick('ether', ['Don’t sniff it! … Well. Sit down a moment.', 'Ether. They first used it for surgery across the river, at the Mass General, in 1846. Before that, they just held you down.'])); }],
      mortar: ['A mortar and pestle', function () { say('Ground bone, for the garden. The roses love it.'); }],
      demijohn: ['A stone demijohn: Aqua Vitae', function () { say('Water of life. Alcohol, for the specimens and occasionally for me.'); }],
      books: ['A shelf of books', function () { say(pick('books', ['Gray’s, Vesalius, Bell on the nerves, and a cookbook. The cookbook is the most dangerous.', 'Somebody’s been at the Vesalius. Pawprints.'])); }],
      crate: ['A crate stamped: the Subject, parts to follow', function () { say('Parts to follow. They come with the episodes. The first of the works is due with the next one.'); }]
    };
    hotTaps(L, 'lab', defs, function (j) {
      var Fr = j.faces.front || {}, Ri = j.faces.right || {};
      // the Subject on the slab: the bones you've found, laid over the zinc
      var sb = Fr.slab;
      if (sb) {
        var body = at(L, 'front', 'rm-body', sb[0], sb[1] + (sb[3] - sb[1]) * .06, sb[2], sb[3] - (sb[3] - sb[1]) * .06);
        FRAME.forEach(function (b) { b[2].forEach(function (i) {
          var p = BONES[i], im = el('img', 'rm-bone' + (f[b[0]] ? ' got' : ''), body); im.src = A + 'bone-' + p[0] + '?v=3d1'; im.alt = '';   // sculpted in 3D (17 Dec): tools/props_anatomy.py
          im.style.left = (p[1] / 360 * 100) + '%'; im.style.top = (p[2] / 580 * 100) + '%'; im.style.width = (p[3] / 360 * 100) + '%';
          im.style.transform = 'rotate(' + p[4] + 'deg)' + (p[5] ? ' ' + p[5] : '');
        }); });
        img(L, 'front', 'lab-straps.png?v=3d1', sb[0], sb[1], sb[2], sb[3], 'rm-straps');
        tap(L, 'front', 'The Subject, on the slab', sb[0], sb[1], sb[2], sb[3], function () {
          var miss = FRAME.filter(function (b) { return !f[b[0]]; });
          say(!have.length ? 'Nothing on the slab yet. The frame comes from the specimens: find the keyholes, and the bones come down here.'
            : miss.length ? 'The frame so far: ' + have.length + ' of 10. Still wanted: ' + miss.map(function (b) { return b[1]; }).join(', ') + '.'
            : pick('whole', ['The whole frame. Every bone accounted for. Now he needs the works.', 'A fine skeleton. You found every piece of him.']));
        });
      }
      var c = Fr.chalk; if (c) fitText(at(L, 'front', 'rm-chalk', c[0], c[1], c[2], c[3], '<b>SUBJECT</b><span>Frame&nbsp;' + have.length + '/10</span><span>Works&nbsp;' + haveW.length + '/12</span><span>Coat&nbsp;–</span><i>' + (have.length === 10 ? 'Frame done.' : 'Bones upstairs.') + '</i>'));
      var pn = Fr.panel;
      if (pn) {
        var pw = pn[2] - pn[0], ph = pn[3] - pn[1], lever = img(L, 'front', 'lab-lever.png?v=3d1', pn[0] + pw * .25, pn[1] + ph * .35, pn[0] + pw * .75, pn[1] + ph * .75, 'rm-lever');
        tap(L, 'front', 'A great lever on the electrical panel', pn[0], pn[1], pn[2], pn[3], function () {
          lever.classList.add('pulled'); zap(); setTimeout(function () { lever.classList.remove('pulled'); }, 900);
          if (have.length === 10 && haveW.length === 12) { reanimate(); return; }
          if (ls('pec-curator') === '1') { say('Curator’s privilege: a rehearsal. Nobody else gets one.'); setTimeout(reanimate, 900); return; }
          say(have.length < 10 ? pick('lev1', ['Not with half a frame. Find the rest of his bones first.', 'Sparks, and nothing for them to land in. Bones first.'])
            : pick('lev2', ['A frame, but no works. The organs arrive with the season, a jar at a time.', 'Not yet. He needs a heart, at the very least.']));
        });
      }
      var co = Ri.coil; if (co) at(L, 'right', 'rm-spark', co[0] - 60, co[1] - 40, co[2] + 60, co[1] + (co[3] - co[1]) * .35, '<svg viewBox="0 0 250 180"><path d="M125 90 L90 30 L104 34 L70 0 M125 90 L170 40 L160 52 L210 10 M125 90 L40 100 L52 92 L0 110 M125 90 L210 120 L198 112 L250 140"/></svg>');
      // twelve jars for the works, four to a shelf
      WORKS.forEach(function (w, i) {
        var r = Ri['shelf' + (Math.floor(i / 4) + 1)]; if (!r) return;
        var cw = (r[2] - r[0]) / 4, x0 = r[0] + (i % 4) * cw + cw * .12, x1 = x0 + cw * .76, h = Math.min((r[3] - r[1]) * 1.1, (x1 - x0) * 1.5), got = og[w[0]];
        at(L, 'right', 'rm-jar' + (got ? ' got' : ''), x0, r[3] - h, x1, r[3], '<img alt="" src="' + A + 'lab-jar.png?v=3d1">' + (got && w[2] ? '<img class="rm-organ" alt="" src="' + A + 'organ-' + w[2] + '?v=3d2">' : '') + '<span>' + esc(w[1]) + '</span>');
        tap(L, 'right', 'A specimen jar labelled ' + w[1], x0, r[3] - h, x1, r[3], function () {
          var S = window.PeculiariumSubject, ww = S && S.works ? S.works.filter(function (x) { return x.organ === w[0]; })[0] : null, outNow = ww && S.waiting().indexOf(ww) >= 0;
          say(got ? 'The ' + w[1].toLowerCase() + '. Yours, safe in spirits.' : w[0] === 'pineal' ? 'Misfiled. Somebody wrote “seat of the s…” on the label and I crossed it out. It arrives last.'
            : outNow ? 'Empty. The ' + w[1].toLowerCase() + ' came with ' + ww.ep + ' and it’s somewhere upstairs still. ' + ww.hint
            : ww ? 'Empty. The ' + w[1].toLowerCase() + ' arrives with ' + ww.ep + '.' : 'Empty. The ' + w[1].toLowerCase() + ' arrives with the season, with one of the episodes.');
        });
      });
    });
    if (have.length && !ls('pec-rm-bonesnote')) { ls('pec-rm-bonesnote', '1'); setTimeout(function () { say('Look at that. Every specimen you found upstairs is a bone down here. ' + have.length + ' of 10, on the slab.'); }, 4200); }
  }
  function reanimate() {
    if (window.PeculiariumReanimate) { window.PeculiariumReanimate.play(); return; }
    var s = document.createElement('script'); s.src = 'assets/reanimate.js?v=7';
    s.onload = function () { if (window.PeculiariumReanimate) window.PeculiariumReanimate.play(); };
    document.head.appendChild(s);
  }

  // the style sheet for the rooms, alongside the house's
  (function () { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'assets/rooms.css?v=44'; document.head.appendChild(l); })();
  window.PeculiariumRooms = { go: go, out: out, current: function () { return cur; }, keys: keyRing };
})();

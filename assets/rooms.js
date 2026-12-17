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
    parlor:   [['front', 'candle', 240, 468, 1], ['front', 'candle', 588, 484, 1], ['left', 'candle', 534, 338, .8], ['left', 'candle', 553, 345, .8]],
    hall:     [['back', 'gas', 790, 209, 1.1]],
    out:      [['front', 'street', 506, 362, .7]],
    land:     [['right', 'gas', 378, 102, 1], ['left', 'lamp', 392, 518, .9]],
    music:    [['front', 'candle', 240, 266, 1], ['front', 'candle', 590, 266, 1]],
    library:  [['right', 'lamp', 383, 322, 1.3]],
    private:  [['front', 'candle', 744, 500, .9], ['back', 'lamp', 778, 385, 1.1]],
    penelope: [['front', 'lamp', 610, 494, 1.1]],
    lab:      [['front', 'lamp', 412, 125, 1.5]],
    tunnels:  [['front', 'lantern', 415, 250, 1], ['right', 'candle', 697, 453, .9], ['right', 'spirit', 155, 528, .8]],
    society:  [['front', 'candelabra', 259, 468, .9], ['front', 'candelabra', 565, 468, .9], ['back', 'gas', 120, 216, 1], ['back', 'gas', 697, 216, 1], ['left', 'lamp', 656, 509, 1.1]],
    wing:     [['right', 'gas', 409, 92, 1], ['left', 'gas', 409, 92, 1]],
    // lamps added for the era
    bath:     [['back', 'gas', 150, 222, 1, [120, 200, 180, 310]], ['front', 'candle', 150, 430, .55], ['front', 'candle', 190, 450, .45], ['front', 'candle', 690, 440, .5], ['back', 'candle', 270, 510, .45]],
    kitchen:  [['left', 'oil', 660, 147, 1, [630, 110, 690, 260]]],   // on top of the icebox
    attic:    [['right', 'oil', 206, 387, 1, [176, 350, 236, 500]]],
    maps:     [['left', 'gas', 250, 262, 1, [220, 240, 280, 350]], ['left', 'gas', 574, 262, 1, [544, 240, 604, 350]]]
  };
  (function () {   // the wing's corridor: three gas lamps a side, smaller as they go
    for (var side = -1; side <= 1; side += 2) for (var k = 0; k < 3; k++) {
      var t = .22 + k * .2; LIGHTS.wing.push(['front', 'gas', 412 + side * (412 * (1 - t) + 60 * t), 130 + 240 * t, 1.2 * (1 - t) + .2]);
    }
  })();
  var LNAME = { candle: 'A candle', candelabra: 'A candelabrum', gas: 'A gas lamp', lamp: 'A lamp', oil: 'A kerosene lamp', street: 'The street lamp', spirit: 'A spirit lamp', lantern: 'A lantern' };
  function lightState(room) { try { return JSON.parse(ls('pec-lights-' + room) || '{}'); } catch (e) { return {}; } }
  function lightsFor(room, L) {
    var list = LIGHTS[room === 'map' ? 'maps' : room]; if (!list) return;
    var h = H(), st = lightState(room), parts = [];
    h.stage.classList.add('rm-lights');
    function level() {
      var on = 0; parts.forEach(function (p) { if (p.on) on++; });
      h.stage.style.setProperty('--lit', (.6 + .4 * on / parts.length).toFixed(3));
    }
    list.forEach(function (d, i) {
      var face = d[0], kind = d[1], x = d[2], y = d[3], s = d[4], box = d[5];
      if (box) img(L, face, kind === 'oil' ? 'lamp-oil.png' : 'lamp-gas.png', box[0], box[1], box[2], box[3], 'rm-lampimg');
      var R = { candle: 70, candelabra: 95, gas: 105, lamp: 130, oil: 105, street: 170, spirit: 45, lantern: 80 }[kind] * s;
      var halo = at(L, face, 'rm-halo rm-k-' + kind, x - R, y - R * .9, x + R, y + R * 1.1);
      halo.style.animationDelay = (-(i * .73) % 3).toFixed(2) + 's';
      var flames = [];
      var fx = kind === 'candelabra' ? [-28, 0, 28] : (kind === 'candle' || kind === 'oil' || kind === 'spirit') ? [0] : [];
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
  function img(L, face, src, x0, y0, x1, y1, cls) { return at(L, face, 'rm-img ' + (cls || ''), x0, y0, x1, y1, '<img alt="" src="' + A + src + '">'); }
  function tap(L, face, label, x0, y0, x1, y1, fn, html) {
    var b = el('button', 'h-hot rm-hot', L[face], html); b.type = 'button'; b.setAttribute('aria-label', label); H().pos(b, x0, y0, x1, y1);
    b.addEventListener('click', function (e) { e.stopPropagation(); fn(b, e); }); return b;
  }
  var NAMES = { hall: 'The hall', parlor: 'The séance parlor', lab: 'The laboratory', out: 'The front yard', street: 'In the street', gatel: 'Up the hill: the burying ground', gater: 'Down the hill: the Medical College', occult: 'Behind the chained case', land: 'The landing', music: 'The music room', map: 'The map room', attic: 'The attic', tunnels: 'Atticus’s tunnels', kitchen: 'The kitchen', bath: 'The bathroom', library: 'The library', society: 'The Society room', private: 'Petunia’s rooms', glass: 'The glasshouse', wing: 'The Lodger Wing', penelope: 'Penelope’s room' };
  function fade(caption, then) {
    var f = el('div', 'rm-fade', document.body, '<p>' + esc(caption) + '</p>');
    requestAnimationFrame(function () { f.classList.add('on'); });
    setTimeout(function () { then(); f.classList.remove('on'); setTimeout(function () { f.remove(); }, 600); }, calm() ? 60 : 650);
  }
  function go(name, how) {
    var h = H(); if (!h) return;
    var So = window.PeculiariumSociety; if (So && So.inRoom && So.inRoom()) So.closeRoom();
    var cap = how === 'stairs' ? (name === 'hall' ? 'Down the stairs…' : 'Up the stairs…') : how === 'cellar' ? 'Down to the cellar…' : how === 'up' ? 'Up the steps…' : how === 'door' ? 'Through the door…' : how === 'down' ? 'Down, down…' : NAMES[name];
    fade(cap, function () { build(name); });
  }
  function build(name) {
    var h = H(); clear(); var L = layers();
    ['front', 'right', 'back', 'left'].forEach(function (n) { L[n].innerHTML = '<img class="h-gwall" alt="" src="' + A + name + '-' + n + '.webp?v=32">'; });
    // floor and ceiling in 64 tiles, like the house's own: a browser drops a whole flat surface that crosses the eye
    ['floor', 'ceiling'].forEach(function (n) {
      for (var i = 0; i < 64; i++) { var t = el('span', 'h-tile', L[n]), cx = i % 8, cy = Math.floor(i / 8);
        t.style.left = (cx * 100 / 8) + '%'; t.style.top = (cy * 100 / 8) + '%';
        t.style.backgroundImage = 'url(' + A + name + '-' + n + '.webp?v=32)'; t.style.backgroundPosition = (cx / 7 * 100) + '% ' + (cy / 7 * 100) + '%'; }
    });
    h.stage.classList.add('rm-' + name); h.guest(true); cur = name;
    if (window.PeculiariumAtmos) window.PeculiariumAtmos.set(name, h.stage);
    if (h.roomTone) h.roomTone(name === 'hall' || name === 'kitchen'); outdoors(name === 'glass' || name === 'out' || name === 'street' || name === 'gatel' || name === 'gater'); scape(name);
    bar = el('div', 'soc-gbar rm-bar', h.stage, '<span class="soc-r-plate">' + esc(NAMES[name]) + '</span><button type="button" class="soc-btn rm-study">Back to the study</button>');
    bar.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    bar.querySelector('.rm-study').addEventListener('click', function () { out(); });
    if (ls('pec-curator') === '1') { var kb = el('button', 'soc-btn rm-keys', null, '<span aria-hidden="true">\u{1F5DD}\uFE0E</span> My keys'); kb.type = 'button'; bar.insertBefore(kb, bar.querySelector('.rm-study')); kb.addEventListener('click', keyRing); }
    ({ hall: hall, parlor: parlor, lab: lab, out: outside, street: street, gatel: gateL, gater: gateR, occult: occult, land: landing, music: music, map: maps, attic: attic, tunnels: tunnels, kitchen: kitchen, bath: bath, library: library, society: society, private: privateRooms, glass: glasshouse, wing: wing, penelope: penelope })[name](L);
    lightsFor(name, L);
    var k = 'pec-rm-seen-' + name; if (!ls(k)) { ls(k, '1'); setTimeout(function () { say(FIRST[name]); }, 900); }
  }
  var FIRST = {
    hall: 'The hall. Wipe your feet. The library’s on your left, with the séance parlor beyond it; the cellar’s beside the stairs, and the cups are behind you.',
    parlor: 'The parlor. Sit, if you like. Atticus will want to use the board; let him.',
    lab: 'Mind the step. This is where the work gets done. The Subject is on the slab, as far as he’s got.',
    out: 'Fresh air. Don’t get used to it. That’s us behind you: Pickman House, rooms to let. The path goes out to the street, if you want to stretch your legs.',
    street: 'The street. Left, up the hill; right, down it. Neither goes far tonight.',
    gatel: 'Copp’s Hill. They lock it at dusk. The dead don’t mind.',
    gater: 'The Medical College. Locked. They know me here, and they still lock it.',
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
    clear(); cur = null; outdoors(false); if (h.roomTone) h.roomTone(true);
    if (window.PeculiariumAtmos) window.PeculiariumAtmos.set('study', h.stage);
    if (!quiet) { h.guest(false); h.turn(180); }
  }
  window.addEventListener('pec-house-leave', function () { if (cur) out(true); });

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
  var KEYS = [['out', 'The front door', '#c49a48'], ['hall', 'The hall', '#c49a48'], ['library', 'The library', '#b07a3a'], ['parlor', 'The séance parlor', '#b07a3a'],
    ['music', 'The music room', '#c49a48'], ['map', 'The map room', '#c49a48'], ['kitchen', 'The kitchen', '#8a8a90'], ['glass', 'The glasshouse', '#6a9a70'],
    ['land', 'The landing', '#c49a48'], ['bath', 'The bathroom', '#8a8a90'], ['attic', 'The attic', '#7a6a5a'], ['lab', 'The cellar: the laboratory', '#5a5a60'],
    ['tunnels', 'Atticus’s tunnels', '#4a4a50'], ['society', 'The Society room', '#a03040'], ['private', 'Petunia’s rooms', '#2a2a30'], ['mine', 'Marie’s room', '#8a5aa0'], ['experiment', 'The experiment room', '#6a8a7a'], ['wing', 'The Lodger Wing', '#c49a48'], ['penelope', 'Penelope’s room', '#9a2a2a']];
  function keySVG(c) { return '<svg viewBox="0 0 64 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="' + c + '" stroke-width="4"/><circle cx="12" cy="12" r="3" fill="' + c + '"/><path d="M21 12h36v5h-5v-3h-4v4h-5v-4h-4" fill="none" stroke="' + c + '" stroke-width="4" stroke-linejoin="round"/></svg>'; }
  function keyRing() {
    var f = card('<h2 style="color:#2a1a10">My keys</h2><p class="rm-hand">Every door in the house, on one ring. Two of them are mine alone.</p><div class="rm-keyring">' +
      KEYS.map(function (k) { return '<button type="button" class="rm-key' + (k[0] === cur ? ' here' : '') + '" data-room="' + k[0] + '">' + keySVG(k[2]) + '<span>' + esc(k[1]) + '</span></button>'; }).join('') + '</div>');
    f.querySelectorAll('.rm-key').forEach(function (b) {
      b.addEventListener('click', function () {
        var r = b.getAttribute('data-room');
        for (var j = 0; j < 7; j++) (function (j) { setTimeout(function () { tone(2600 + Math.random() * 2600, .2, 'triangle', .035); }, j * 45 + Math.random() * 30); })(j);
        if (r === cur) { closeFrame(); return; }
        if (r === 'experiment') { closeFrame(); expNotice('private'); return; }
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
  var RULES = ['No specimens in the bathtub.', 'Rent is due Fridays, in coin or in curiosities.', 'Do not feed Vesalius, the cat, after midnight. He will tell you he hasn’t eaten. He has.',
    'The cellar is for members of the Society. The cellar knows who is a member.', 'Gentlemen callers leave their hats in the hall. Ladies may keep theirs, and their hatpins.',
    'Anything left on the slab overnight is considered donated.', 'Lights out at three. The house prefers it.'];
  function hall(L) {
    // front: the door to the street, the hall tree, the house rules, the umbrella stand
    img(L, 'front', 'hall-rules.png', 620, 230, 790, 450);
    tap(L, 'front', 'The house rules, framed', 620, 230, 790, 450, function () {
      card('<h2>House rules</h2><ol class="rm-rules">' + RULES.map(function (r) { return '<li>' + esc(r) + '</li>'; }).join('') + '</ol><p class="rm-sig">P. Pickman, landlady</p>');
    });
    tap(L, 'front', 'The front door, out to the street', 300, 160, 524, 800, function () { creak(); go('out', 'door'); });
    tap(L, 'front', 'A hall tree with a black coat and a tall hat', 60, 140, 200, 640, function () { say(pick('coat', ['My second-best coat. The best one is at the cleaner’s, for reasons.', 'Don’t touch the hat. There’s a hatpin in it, and the hatpin has opinions.'])); });
    var bookAt = [590, 520, 730, 612];
    // right: the china cupboard with the Society's cups, the barometer, the visitors' book
    var cupsBox = at(L, 'right', 'rm-cups', 322, 166, 608, 560);
    var So = window.PeculiariumSociety, cups = [];
    if (So && So.shelf) So.shelf().then(function (j) {
      cups = (j && j.cups) || [];
      var rows = [[180, 286], [306, 416], [436, 552]];
      cups.slice(0, 12).forEach(function (c, i) {
        var r = rows[Math.floor(i / 4)], x = 330 + (i % 4) * 70;
        var b = tap(L, 'right', 'A teacup marked ' + c.label, x, r[1] - 62, x + 64, r[1] - 4, function () { say('A cup marked ' + c.label + '. ' + pick('hcup', ['One of ours.', 'They come down for tea when the house is quiet.', 'Not yours, I suspect. Put it back.'])); });
        b.classList.add('rm-cup'); b.innerHTML = So.cup(c.pattern, '', c.rank, { alt: '' });
      });
    }).catch(function () {});
    tap(L, 'right', 'A brass plate: Lantern & Lancet', 380, 120, 550, 150, function (b) {
      var So = window.PeculiariumSociety;
      if (So && So.hasRoom && So.hasRoom()) { tone(90, 1.4, 'sawtooth', .02, 60); fade('The cupboard swings out from the wall…', function () { build('society'); }); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say('The plate is loose, and warm. Behind it, something clicks, and stops. Members only.');
    });
    tap(L, 'right', 'The china cupboard', 306, 560, 624, 796, function () { say(pick('china', ['Every member’s cup comes down here when they’re not using it. The good china, and the Society.', 'Glass doors, so everyone can see who’s in the house.'])); });
    tap(L, 'right', 'The music room door', 60, 200, 236, 796, function () { creak(); go('music', 'door'); });
    tap(L, 'right', 'The map room door', 680, 200, 810, 796, function () { creak(); go('map', 'door'); });
    tap(L, 'front', 'The visitors’ book, open on its stand', bookAt[0], bookAt[1], bookAt[2], bookAt[3], function () {
      var names = cups.map(function (c) { return c.label; });
      card('<h2>The visitors’ book</h2><p class="rm-hand">' + (names.length ? 'Signed in this season:</p><ul class="rm-book">' + names.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : 'No names yet. The ink’s fresh.</p>') +
        '<p class="rm-small">Members whose cups are on the shelf are listed here, the way they chose to be shown. Private cups stay private.</p>');
    });
    // back: the stairs up, and the cellar door under them
    tap(L, 'back', 'The stairs, up to the landing', 60, 60, 560, 800, function () { creak(); go('land', 'stairs'); });
    tap(L, 'back', 'The cellar door, under the stairs', 560, 404, 750, 800, function (b) {
      var So = window.PeculiariumSociety;
      // 16 Dec (Marie): the cellar opens for Society members, for anyone taking part in The Works, or (no game needed) for a lodger who has found five specimens
      var G = window.PeculiariumGames, found = 0; try { found = Object.keys(JSON.parse(ls('pec-specimens') || '{}')).length; } catch (e) {}
      if ((So && So.hasRoom && So.hasRoom()) || (G && G.on('works')) || found >= 5 || ls('pec-curator') === '1') { creak(); go('lab', 'cellar'); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say('Locked. I let people down there once I know they can be trusted with specimens: five of them found, or a hand in The Works. You have ' + found + '.');
    });
    // left: the parlor doors, the clock, the telephone
    tap(L, 'left', 'The double doors to the library, and the séance parlor beyond it', 266, 160, 558, 800, function () { creak(); go('library', 'door'); });
    tap(L, 'left', 'A longcase clock', 630, 100, 730, 800, function () {
      chime();
      var t = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: '2-digit' }).format(new Date());
      say(pick('clock', ['It says ' + t + '. It’s usually right, which is more than I can say for most clocks in this house.', t + '. Boston time. The house keeps Boston time even when it’s somewhere else.']));
    });
    tap(L, 'left', 'A green baize door to the kitchen', 30, 150, 230, 800, function () { creak(); go('kitchen', 'door'); });
    img(L, 'left', 'hall-phone.png', 745, 410, 815, 560);
    tap(L, 'left', 'A candlestick telephone', 738, 400, 822, 566, function () {
      ring(); say(pick('phone', ['Hello? … Nobody. There’s never anybody. There’s breathing, sometimes.', 'The exchange says the line was disconnected in 1919. It rings anyway.', 'Wrong number. They wanted the undertaker. Easy mistake on this street.']));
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
  function parlor(L) {
    // front: the table, the spirit board, two candles
    img(L, 'front', 'parlor-board.png', 292, 488, 532, 588, 'rm-board');
    tap(L, 'front', 'The spirit board on the table. Tap to sit down.', 200, 470, 624, 610, function () { openFrame('seance.html?embed=1', 'The séance table'); });
    tap(L, 'front', 'A chair, pulled up to the table', 96, 370, 206, 780, function () { say('Atticus’s chair. He sits on the edge of it.'); });
    tap(L, 'front', 'A chair, pulled up to the table', 618, 370, 728, 780, function () { say('Mine. The cushion’s flat on one side; I lean toward the board.'); });
    // right: the veiled portrait, the necrophone
    tap(L, 'right', 'A portrait under a black veil', 70, 120, 310, 470, function () { say(pick('veil', ['Leave the veil where it is.', 'Family. We don’t talk about her in the parlor. She can hear the parlor.', 'Not yet.'])); });
    tap(L, 'right', 'The necrophone: a cabinet with a brass horn. Tap to listen.', 500, 360, 740, 780, function () { openFrame('seance.html?embed=1#messages', 'The séance table'); });
    // back: the door to the hall, the drapes, the crystal ball
    tap(L, 'back', 'A door marked ASTROLOGY: not yet', 316, 166, 508, 780, function (b) { b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); say(pick('astro', ['The astrology room. Great-Aunt Celandine’s charts, and her telescope. It opens when the planets say so, and they haven’t.', 'Locked. The key is on a chain round Celandine’s neck, and Celandine has been dead since 1871. She still won’t give it up.'])); });
    tap(L, 'back', 'Double doors, back to the library', 578, 120, 806, 780, function () { creak(); go('library', 'door'); });
    img(L, 'back', 'parlor-ball.png', 116, 470, 206, 570, 'rm-ball');
    // 16 Dec (Marie): more detail, shelves, artwork. tools/rooms_art13.py
    tap(L, 'front', 'A spirit photograph: a woman, and someone behind her', 40, 110, 230, 364, function () { say(pick('sp1', ['William Mumler, Boston, 1862. He photographed Mary Todd Lincoln with Abraham’s hands on her shoulders. He was tried for fraud and acquitted.', 'Double exposure, the sceptics said. She paid five dollars for it, and she looked at it every day.'])); });
    tap(L, 'front', 'Another spirit photograph', 594, 110, 784, 364, function () { say(pick('sp2', ['The extra is always a little blurred. The dead don’t sit still for the exposure.', 'I know who that is behind her. So does she. Neither of us will say.'])); });
    tap(L, 'right', 'A whatnot of séance things: a trumpet, a slate, a planchette, a bell jar of wax flowers, a skull', 320, 140, 490, 790, function () { say(pick('what', ['The trumpet floats round the table in the dark, and the voices come out of it. Luminous paint on the rim, so you can see it fly.', 'Slate writing: you hold the slate under the table and a message appears. The chalk is in a fingernail. Usually.', 'Wax flowers under glass, from a funeral in 1858. They’ve outlasted everyone at it.'])); });
    tap(L, 'back', 'A hair wreath in a shadow box: In Memory', 60, 200, 260, 410, function () { say('A wreath made from the hair of everyone in the family who died that decade. You can see the different colours. The grey loops are Grandmother. The red ones I won’t talk about.'); });
    tap(L, 'left', 'Cabinet photographs of the departed', 40, 140, 236, 330, function () { say(pick('pm', ['Post-mortem portraits. You sat for one photograph in your life, and sometimes it was after it.', 'The one on the chaise is a girl of ten, with violets. They propped her eyes open with a little paint. I won’t.'])); });
    tap(L, 'left', 'Shelves: books, black-ribboned candles, witch balls', 40, 330, 236, 780, function () { say(pick('lsh', ['Witch balls: hang one in the window and anything coming in gets caught in the glass. Mine are full.', 'Candles with black ribbon, for the anniversaries. I go through a lot of candles.'])); });
    tap(L, 'left', 'A stuffed owl and a jet casket', 590, 330, 786, 640, function () { say(pick('owl', ['The owl came from a medium in Lynn. She said it carried the messages. It does look like it knows something.', 'Jet beads on the casket. Inside: one glove, one tooth, one letter. All different people.'])); });
    tap(L, 'left', 'More cabinet photographs', 590, 140, 786, 330, function () { say('Cartes de visite of the family. Never put the dead ones and the living ones on the same shelf. They argue.'); });
    tap(L, 'back', 'A crystal ball on a small table', 108, 460, 214, 580, function (b) {
      var bl = L.back.querySelector('.rm-ball'); bl.classList.remove('swirl'); void bl.offsetWidth; bl.classList.add('swirl');
      // ask it a question (16 Dec, Marie: a Magic 8 Ball, Pickman style): a random answer each time, swirling up out of the fog
      var ANS = ['The spirits say yes.', 'The spirits say no, and they’re laughing.', 'Ask again after midnight.', 'It is certain. Unfortunately.', 'Fog. Only fog.',
        'Not while Atticus is listening.', 'Yes, but you won’t like it.', 'The cards say no. The ball says maybe. The cat says feed him.', 'Signs point to the cellar.',
        'Better not tell you now. Better not tell you ever.', 'Without a doubt. Bring a lantern.', 'My sources say no. My sources are dead.', 'Outlook grim. Outlook fascinating.',
        'Concentrate, and ask again. Louder. The dead are a little deaf.', 'Yes. Mind the stairs.', 'Very doubtful. Very, very doubtful.', 'It will happen on a Tuesday.',
        'Ask Penelope. She’ll find out by morning.', 'Most likely, if the planets behave.', 'I see a ship, again. I don’t know what it wants.'];
      var ansEl = L.back.querySelector('.rm-ballans') || at(L, 'back', 'rm-ballans', 60, 380, 262, 470);
      var q = ANS[Math.floor(Math.random() * ANS.length)];
      ansEl.textContent = q; ansEl.classList.remove('on'); void ansEl.offsetWidth; ansEl.classList.add('on');
      tone(880, 1.4, 'sine', .02, 660);
      say('Hold a question in your head, and look into the glass… “' + q + '”');
    });
    // left: the fireplace, the stopped clock, the mirror
    tap(L, 'left', 'A clock on the mantel, stopped', 250, 318, 322, 382, function () { say('Stopped at three. We stop the clocks when someone dies. Nobody remembers who.'); });
    tap(L, 'left', 'A dark mirror over the mantel', 266, 146, 558, 312, function () { say(pick('pmirror', ['Don’t look too long. It’s an old mirror; it’s seen a lot of séances.', 'You, and the room behind you. Count the chairs.'])); });
    tap(L, 'left', 'A black marble fireplace, nearly out', 322, 500, 502, 772, function () { say('Embers. Atticus prefers it dim. He says the dead are shy.'); });
  }


  /* ---------- the sky behind a window (same as the guest room's): Boston time of day, the real moon, stars ---------- */
  function skyAt(L, face, x0, y0, x1, y1, moonPos) {
    var bh = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date());
    var bm = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', minute: 'numeric' }).format(new Date());
    var hr = bh + bm / 60, tod = hr < 5.5 || hr >= 19 ? 'night' : hr < 7.5 ? 'dawn' : hr < 16 ? 'day' : 'dusk';
    var sky = el('div', 'soc-sky rm-sky sky-' + tod); L[face].insertBefore(sky, L[face].firstChild); H().pos(sky, x0, y0, x1, y1);
    if (tod === 'night' || tod === 'dusk') {
      var age = ((Date.now() / 864e5 - 10962.75) % 29.530588 + 29.530588) % 29.530588, ph = age / 29.530588, lit = ph < 0.5 ? ph * 2 : (1 - ph) * 2;
      if (moonPos && lit > 0.06) { var mo = el('span', 'soc-moon', sky, '<i></i>'); mo.firstChild.style.left = (ph < 0.5 ? -1 : 1) * Math.round(lit * 100) + '%'; mo.style.right = moonPos[0] + '%'; mo.style.top = moonPos[1] + '%'; mo.style.width = moonPos[2] + '%'; }
      if (tod === 'night') el('span', 'soc-stars', sky);
    }
    return tod;
  }
  function bostonDay() { return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()); }
  function tunnelsOpen() { return bostonDay() >= '2027-01-03' || ls('pec-curator') === '1'; }

  /* ================= OUTSIDE: the front steps ================= */
  function outside(L) {
    ['front', 'right', 'left'].forEach(function (f, i) { skyAt(L, f, 0, 0, 824, 660, i === 0 ? [20, 10, 9] : null); });
    tap(L, 'back', 'The front door of Pickman House. Tap to go in.', 316, 150, 508, 600, function () { creak(); go('hall', 'door'); });
    tap(L, 'back', 'The knocker', 390, 224, 434, 268, function (b, e) { e.stopPropagation(); tone(160, .12, 'square', .05); setTimeout(function () { tone(150, .12, 'square', .05); }, 220); setTimeout(function () { tone(150, .12, 'square', .05); }, 440); say(pick('knock', ['Nobody answers. You live here, more or less. Use the door.', 'Somebody inside says “It’s open,” in a voice you don’t recognise.'])); });
    tap(L, 'back', 'A sign: Pickman House, Rooms to Let', 560, 450, 780, 560, function () { say('Rooms to let. Respectable lodgers only. We decide what respectable means.'); });
    tap(L, 'back', 'A lit window', 640, 120, 790, 420, function () { say(pick('win', ['The parlor. Somebody’s left a candle going. Somebody always has.', 'A shadow crosses it. Atticus, pacing.'])); });
    tap(L, 'front', 'The path, out through the gate to the street', 330, 470, 494, 820, function () { tone(300, .2, 'triangle', .02, 240); go('street', 'door'); });
    tap(L, 'front', 'A gas lamp across the street', 480, 300, 540, 500, function () { say(pick('lamp', ['The lamplighter comes at dusk. He doesn’t look at our house.', 'Gas. It hisses if you stand close.'])); });
    tap(L, 'front', 'Pots of geraniums along the path', 140, 560, 320, 700, function () { say('Red geraniums. They come in for the winter, mostly. These are stubborn.'); });
    tap(L, 'front', 'A fig tree, wrapped up for the winter', 560, 380, 620, 560, function () { say('Every fig in the North End gets wrapped like a mummy for the winter: burlap, twine, a bucket for a hat. Mine is the only one with a toe tag.'); });
    tap(L, 'left', 'An iron table and chairs, under a striped umbrella', 290, 300, 760, 796, function () { say(pick('ytab', ['Coffee out here in the mornings, if there is a morning. Atticus takes his black, and spills it.', 'The umbrella’s for the sun. We get very little sun. We bought it on principle.'])); });
    tap(L, 'left', 'A fig tree in a pot, wrapped in burlap', 40, 440, 150, 796, function () { say('Don’t unwrap it. It’s sleeping. It bites.'); });
    tap(L, 'left', 'Pots of rosemary and basil', 170, 660, 260, 796, function () { say('Rosemary for remembrance, basil for the sauce. The basil is not long for this world.'); });
    tap(L, 'right', 'Tomatoes on their stakes, finished for the year', 30, 560, 220, 796, function () { say('One green tomato, holding on. I admire that in a tomato.'); });
    tap(L, 'right', 'A watering can', 420, 680, 560, 796, function () { drip(5); say(pick('wcan', ['You water the pots. They look grateful. It’s hard to tell with geraniums.', 'Rainwater. The good stuff. Petunia says it remembers where it fell.'])); });
    // the crow playground (16 Dec, Marie: Petunia gets on with animals, crows especially). Put out peanuts and a crow comes down;
    // now and then it leaves something shiny in the saucer. Gifts are kept in pec-crow.
    var crow = img(L, 'right', 'yard-crow.png', 690, 380, 780, 462, 'rm-crow');
    var cs = {}; try { cs = JSON.parse(ls('pec-crow') || '{}'); } catch (e) {}
    var GIFTS = ['a brass button', 'a thimble', 'a bent spoon', 'a little key', 'a bit of red glass', 'a tooth (not a crow’s)', 'a ring with no stone', 'a marble', 'a cufflink marked A.N.'];
    function caw(n) { for (var k = 0; k < (n || 2); k++) setTimeout(function () { tone(520, .22, 'sawtooth', .03, 360); }, k * 320); }
    tap(L, 'right', 'A crow feeding post: peanuts, a perch, water, and a saucer of shiny things', 520, 440, 770, 800, function () {
      crow.classList.remove('hop'); void crow.offsetWidth; crow.classList.add('hop'); caw(2);
      var day = Math.floor(Date.now() / 864e5), gift = '';
      if (cs.day !== day && Math.random() < .5) { gift = GIFTS[Math.floor(Math.random() * GIFTS.length)]; cs.day = day; cs.gifts = (cs.gifts || []).concat([gift]).slice(-20); ls('pec-crow', JSON.stringify(cs)); }
      setTimeout(function () { say(gift ? 'Peanuts out. Down he comes, takes two, and leaves ' + gift + ' in the saucer. Fair trade.' : pick('crow', ['Peanuts out. They know my face; they know yours now too. Crows remember faces for years.', 'That’s Bartholomew. He brings me things. I bring him peanuts. It’s the most honest arrangement in this house.', 'Two of them today. They’ll tell the others about you.'])); }, 700);
    });
    tap(L, 'right', 'A crow, watching from the branch', 690, 380, 780, 462, function () { caw(1); say(pick('crow2', ['Bartholomew. He’s judging you. Bring peanuts and he’ll stop.', 'He followed me home from Copp’s Hill one winter and never left.'])); });
    tap(L, 'right', 'A saucer of shiny gifts', 520, 764, 604, 800, function () { var g = (cs.gifts || []); say(g.length ? 'Gifts from the crows: ' + g.slice(-5).join(', ') + '.' : 'Buttons, a key, a thimble. The crows bring them. Bring peanuts and they’ll bring you something too.'); });
    tap(L, 'front', 'The houses across the street', 0, 200, 330, 470, function () { say(pick('across', ['The neighbours. They keep their curtains open and their opinions shut, mostly.', 'Number 14 had a lodger who left in a hurry. We bought his furniture.'])); });
  }

  /* ================= THE STREET (16 Dec, Marie): out of the gate, left or right, as far as the locked gates ================= */
  function street(L) {
    ['front', 'right', 'left', 'back'].forEach(function (f) { skyAt(L, f, 0, 0, 824, f === 'front' ? 640 : 520, f === 'front' ? [20, 10, 9] : null); });
    tap(L, 'back', 'The gate of Pickman House, back into the yard', 300, 520, 524, 820, function () { creak(); go('out', 'door'); });
    tap(L, 'back', 'Pickman House', 132, 60, 692, 520, function () { say('Number 13. From out here it looks almost respectable.'); });
    tap(L, 'left', 'Walk left, up the hill', 250, 300, 574, 700, function () { tone(220, .15, 'triangle', .02); go('gatel', 'door'); });
    tap(L, 'right', 'Walk right, down the hill', 250, 300, 574, 700, function () { tone(220, .15, 'triangle', .02); go('gater', 'door'); });
    tap(L, 'front', 'The houses across the street', 0, 200, 824, 640, function () { say(pick('across', ['The neighbours. They keep their curtains open and their opinions shut, mostly.', 'Number 14 had a lodger who left in a hurry. We both know why.'])); });
  }
  function gateEnd(L, kind) {
    ['front', 'right', 'left', 'back'].forEach(function (f) { skyAt(L, f, 0, 0, 824, 520, f === 'front' ? [30, 10, 9] : null); });
    tap(L, 'back', 'Walk back along the street', 250, 300, 574, 760, function () { tone(220, .15, 'triangle', .02); go('street', 'door'); });
    tap(L, 'front', kind === 'grave' ? 'The gates of the burying ground, chained' : 'The gates of the Medical College, locked', 230, 260, 594, 760, function (b) {
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); tone(120, .3, 'square', .03);
      say(kind === 'grave' ? pick('grv', ['Chained. The sexton has the key, and the sexton is asleep, or something like it.', 'Copp’s Hill. Cotton Mather is in there, and he doesn’t take visitors.', 'Not tonight. Bring a lantern another time, and maybe the gate will remember you.'])
                           : pick('mcg', ['Locked. The porter knows my face, which is exactly why it’s locked.', 'The anatomy theatre is up those stairs. They still talk about me in there.', 'Not tonight. The resurrection men use the back way anyway.']));
    });
  }
  function gateL(L) { gateEnd(L, 'grave'); }
  function gateR(L) { gateEnd(L, 'college'); }

  /* ================= BEHIND THE CHAINED CASE (Petunia only, for now) ================= */
  function occult(L) {
    tap(L, 'back', 'The arch, back to the library', 300, 80, 525, 800, function () { tone(70, 1.2, 'sawtooth', .02, 50); fade('Back through the case…', function () { build('library'); }); });
    tap(L, 'front', 'An altar, with candles, a cup and a book', 180, 440, 650, 720, function () { say(pick('alt', ['My grandmother’s altar. She believed in it. I believe in her.', 'Don’t touch the cup. It isn’t wine and it isn’t empty.'])); });
    tap(L, 'front', 'A print of a winged figure', 270, 50, 550, 340, function () { say('Eliphas Lévi drew him in 1856. The family thought he looked like Uncle Ambrose.'); });
    tap(L, 'right', 'Grimoires on the shelves', 38, 60, 500, 560, function () { if (window.PeculiariumShelves) { window.PeculiariumShelves.open('occult'); return; } say(pick('grim', ['The family library. Half of it is nonsense, and the other half works.', 'The Key of Solomon, three copies. They disagree with each other.'])); });
    tap(L, 'right', 'Aunt Celandine’s case: a spirit trumpet, notebooks, a black mirror', 540, 260, 780, 796, function () { say('Aunt Celandine’s things. The trumpet still hums when someone dies on our street.'); });
    tap(L, 'back', 'A zodiac wheel', 70, 190, 240, 340, function () { say('When the planets line up just so, the linen cupboard upstairs goes somewhere else. Not yet.'); });
    tap(L, 'back', 'A chart: salt, sulphur, mercury', 560, 120, 770, 420, function () { say('Body, soul and spirit. Paracelsus. I keep the body part; the rest I leave to the family.'); });
    tap(L, 'left', 'A divination table: cards, runes, a pendulum, a teacup', 120, 500, 640, 620, function () { say(pick('div', ['The cards say a journey. They always say a journey.', 'The pendulum swings yes. It always swings yes. That’s why I trust it least.', 'Tea leaves: a skull, a ship, and something that might be a cat.'])); });
  }

  /* ================= THE LANDING ================= */
  function landing(L) {
    var So = window.PeculiariumSociety, me = So && So.member && So.member();
    skyAt(L, 'left', 476, 84, 776, 600, [16, 12, 16]);
    tap(L, 'front', 'The bathroom door', 610, 160, 790, 800, function () { creak(); go('bath', 'door'); });
    tap(L, 'front', 'The study door', 296, 178, 528, 800, function () { creak(); fade('Into the study…', function () { out(); }); });
    tap(L, 'right', 'An archway: the Lodger Wing', 70, 60, 300, 800, function () { go('wing', 'door'); });
    // the linen cupboard opens (16 Dec, Marie): odd things in the linen, and at the back, a way that isn't open yet
    tap(L, 'right', 'The linen cupboard. Tap to open it.', 520, 160, 730, 800, function () { creak(); linen(); });
    tap(L, 'right', 'A gas lamp', 340, 60, 420, 180, function () { say('Turned low. The landing doesn’t need to be bright. It needs to be a landing.'); });
    tap(L, 'back', 'The stairs, down to the hall', 40, 300, 500, 820, function () { creak(); go('hall', 'stairs'); });
    tap(L, 'back', 'A ladder up through a hatch to the attic', 540, 0, 800, 820, function () { creak(); go('attic', 'stairs'); });
    tap(L, 'left', 'A red door marked PENELOPE, with a press card tucked in the frame', 120, 200, 330, 800, function (b) {
      if (ls('pec-curator') === '1') { creak(); go('penelope', 'door'); return; }       // Marie has every key
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say(pick('penny', ['Penelope’s. Locked: she’s out on a story. Her press card stays in the frame so you know whose door it is.', 'She lets people in when she has something to show them. Not yet.']));
    });
    tap(L, 'left', 'A window seat with cushions, and books in the base', 436, 560, 816, 800, function () { say(pick('seat', ['A good place to sit and watch the street. Vesalius thinks so too.', 'The cushion’s warm. Something was just sitting here.', 'The books under the seat are the ones I read twice. The ones I read three times are upstairs.'])); });
    tap(L, 'left', 'The tall window, drapes tied back', 476, 84, 776, 560, function () { say(pick('lwin', ['Beacon Hill under the gas lamps. On a clear night you can see the State House dome.', 'Someone across the street is always at their window when I’m at mine.'])); });
    tap(L, 'left', 'A little side table with a lamp', 346, 480, 440, 800, function () { say('A lamp for reading in the window. Turn it up; the landing is darker than it ought to be.'); });
    tap(L, 'left', 'An oval portrait', 346, 250, 440, 380, function () { say('Great-Grandmother Pickman, on her wedding day. She looks happier than she was. That was the photographer’s skill.'); });
  }

  /* ================= THE KITCHEN (through the baize door) ================= */
  function bostonHour() { return +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date()); }
  function kitchen(L) {
    skyAt(L, 'back', 410, 90, 740, 420, [24, 14, 10]);
    tap(L, 'front', 'A cross-stitch sampler: Home is where the heart is. Underneath, smaller: the icebox, second shelf', 250, 120, 430, 300, function () { say(pick('smp', ['I stitched it the winter I took the house. The little note underneath is not a joke. Look.', 'Every stitch by hand. The hearts are anatomically correct. I insisted.'])); });
    tap(L, 'front', 'The kitchen clock', 510, 150, 610, 250, function () { say('Kitchen time runs five minutes fast, so supper is never late. It has never once been on time.'); });
    /* Keeping House, phase 1 (16 Dec 2026): the kitchen works. Stoke the range or bank it down; the kettle boils and whistles
       only on a stoked range; the pump fills the stone sink and the plug empties it. Kept in pec-kitchen. */
    var ks = {}; try { ks = JSON.parse(ls('pec-kitchen') || '{}'); } catch (e) {}
    function ksave() { ls('pec-kitchen', JSON.stringify(ks)); }
    var fire = at(L, 'front', 'rm-kfire', 382, 520, 458, 770, '<i></i><i></i><i></i>'), fglow = at(L, 'front', 'rm-halo rm-kglow', 240, 470, 600, 830);
    var kst = at(L, 'front', 'rm-ksteam', 300, 250, 400, 400, '<i></i><i></i><i></i>');
    // Vesalius sleeps on the warm end of a banked range; stoke it and he hops down to the floor (16 Dec, Marie)
    var cat = img(L, 'front', 'kitchen-cat.png', 530, 376, 700, 486, 'rm-cat');
    function range() {
      fire.classList.toggle('on', !!ks.stoked); fglow.classList.toggle('off', !ks.stoked); if (!ks.stoked) kst.classList.remove('on');
      cat.classList.toggle('down', !!ks.stoked);
      if (catBtn) { if (ks.stoked) H().pos(catBtn, 654, 706, 824, 816); else H().pos(catBtn, 556, 380, 694, 482); }
    }
    tap(L, 'front', 'The kitchen range. Tap to stoke it up or bank it down', 160, 470, 680, 800, function () {
      ks.stoked = !ks.stoked; ksave(); cat.classList.add('hop'); setTimeout(function () { cat.classList.remove('hop'); }, 700); range();
      if (ks.stoked) { setTimeout(function () { tone(620, .12, 'triangle', .03, 900); tone(90, .15, 'sine', .04); }, 250); noise(.5, 300, .12); setTimeout(function () { noise(1.4, 700, .05); }, 300);
        say(pick('rngu', ['Coal on, damper open. Hear it roar? It eats more than the lodgers.', 'Stoked. The left oven bakes bread. The right oven is for other things, at low heat, for a long time.'])); }
      else { noise(.6, 500, .06); say(pick('rngd', ['Banked down for the night. It keeps a little red heart in there, always.', 'Damper shut. The cat will complain.'])); }
    });
    range();
    tap(L, 'front', 'Copper pans', 150, 400, 680, 470, function () { tone(880, .8, 'triangle', .03); say('Copper. You can see your face in them. Don’t look too long; sometimes it isn’t your face.'); });
    var boiling = false;
    tap(L, 'front', 'The kettle on the range. Tap to put it on to boil', 360, 340, 540, 466, function () {
      if (!ks.stoked) { tone(300, .2, 'triangle', .02); say(pick('ktlc', ['Cold. The range is banked down. Stoke it first.', 'Nothing boils on a banked range. Not even tempers.'])); return; }
      if (boiling) return; boiling = true; water(1.5, 600, .03); say('On to boil. Give it a moment.');
      setTimeout(function () { kst.classList.add('on'); tone(1400, 2.2, 'sine', .03, 1900); setTimeout(function () { tone(1900, 1.2, 'sine', .025, 2100); }, 2000);
        say(pick('ktl', ['There she blows. Tea’s in the pantry cabinet in your room.', 'Boiled. This kettle is for emergencies, and for the cat.', 'Whistling. Take it off before Atticus complains about the noise. He will.']));
        setTimeout(function () { kst.classList.remove('on'); boiling = false; }, 9000); }, 3500);
    });
    var catBtn = tap(L, 'front', 'Vesalius, the cat', 556, 380, 694, 482, function () {
      if (ks.stoked) { tone(70, .9, 'sawtooth', .02, 60); say(pick('catd', ['Down on the floor, sulking. He likes the range warm, not on fire.', 'He’ll be back up the moment it’s banked. He keeps an eye on it.'])); return; }
      tone(70, .9, 'sawtooth', .02, 60);
      var hr = bostonHour();
      if (hr < 6) say(pick('catn', ['He says he hasn’t eaten. It’s after midnight. He has. Rule three.', 'Don’t. He’s had two suppers and a moth.']));
      else say(pick('cat', ['Vesalius. Named for the anatomist. He has opinions about bones too, mostly that they’re for him.', 'He purrs like a coffin lid sliding. Lovely, if you know the sound.', 'Asleep. Or listening. With him it’s the same thing.']));
    });
    range();
    tap(L, 'right', 'A glazed door to the glasshouse', 14, 120, 186, 800, function () { creak(); go('glass', 'door'); });
    tap(L, 'right', 'The dresser, with the good china', 200, 60, 640, 800, function () { say(pick('chn', ['The willow pattern. The two birds on it were lovers once. Everybody in this house was something once.', 'Count the cups. There’s always one more than yesterday.'])); });
    tap(L, 'right', 'The bread crock', 680, 586, 790, 800, function () { say('Bread from the baker on Charles Street. Day-old, because day-old is cheaper and nobody here is fussy.'); });
    tap(L, 'left', 'The icebox. Tap to open it', 590, 230, 780, 800, function () { creak(); setTimeout(function () { drip(3); }, 300); icebox(); });
    tap(L, 'left', 'Herbs drying, and a ham', 60, 70, 530, 310, function () { say('Sage, thyme, rosemary, and some things that are not for cooking. They hang the same way. Ask before you use any.'); });
    tap(L, 'left', 'The scrubbed table: a loaf, a knife, a bowl', 60, 500, 520, 800, function () { tone(300, .06, 'triangle', .03); say('Scrubbed white with sand every morning. You can still see the knife marks. Some of them aren’t from bread.'); });
    tap(L, 'back', 'The baize door, back to the hall', 60, 150, 260, 800, function () { creak(); go('hall', 'door'); });
    // the dumbwaiter's box rides in its shaft (16 Dec): up when you send something, back down with the answer
    dwBox = at(L, 'back', 'rm-dwshaft', 274, 264, 372, 474, '<i class="rm-dwrope"></i><i class="rm-dwrope r"></i><b class="rm-dwbox"></b>').querySelector('.rm-dwbox');
    tap(L, 'back', 'The dumbwaiter', 266, 222, 380, 510, function () { dumbwaiter(); });
    var gush = at(L, 'back', 'rm-stream rm-gush', 636, 524, 662, 576), sink = at(L, 'back', 'rm-sinkwater', 404, 540, 748, 588), handle = at(L, 'back', 'rm-handle', 640, 400, 750, 450);
    function sinkShow() { sink.classList.toggle('on', !!ks.sink); }
    var pumping = false;
    tap(L, 'back', 'The stone sink and the hand pump. Tap to pump, or to pull the plug', 380, 400, 770, 800, function () {
      if (pumping) return;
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
    skyAt(L, 'left', 380, 130, 520, 330, [10, 8, 10]);

    // the geyser: lit or not; hot water only when it's lit
    var gFlame = at(L, 'left', 'rm-gflame', 656, 306, 724, 374), gGlow = at(L, 'left', 'rm-halo rm-gglow', 600, 240, 780, 440);
    function geyser() { gFlame.classList.toggle('off', !st.gey); gGlow.classList.toggle('off', !st.gey); }
    tap(L, 'left', 'A copper gas geyser: light with caution', 600, 150, 790, 540, function () {
      st.gey = !st.gey; save(); geyser();
      if (st.gey) { tone(70, .3, 'sawtooth', .05, 40); setTimeout(function () { noise(1.2, 500, .14); }, 200);
        say(pick('gey', ['Whoomp. Hot water in ten minutes, eyebrows in a fortnight.', 'Turn the gas, count to three, strike the match. Never count to four.', 'Light with caution, it says. The last lodger read it afterwards.'])); }
      else { noise(.4, 900, .05); say(pick('geyo', ['Off. Good. It hums when it’s lit, and I don’t trust a thing that hums.', 'Gas off. The house breathes easier.'])); }
    });
    geyser();

    // the tub: the tap runs, the water rises to the rim, steam if hot; tap again to pull the plug
    var stream = at(L, 'front', 'rm-stream', 622, 408, 638, 506), surf = at(L, 'front', 'rm-surface', 126, 490, 706, 512);
    var steam = at(L, 'front', 'rm-steam', 140, 300, 700, 500, '<i></i><i></i><i></i><i></i><i></i>');
    var fog = at(L, 'right', 'rm-fog', 296, 136, 544, 364, '<span>' + esc(pick('fog', ['hello', 'behind you', 'not yet', 'P. P.'])) + '</span>');
    function tub() {
      surf.classList.toggle('on', st.tub === 'full'); surf.classList.toggle('hot', st.tub === 'full' && !!st.hot);
      steam.classList.toggle('on', st.tub === 'full' && !!st.hot); fog.classList.toggle('on', st.tub === 'full' && !!st.hot);
    }
    var busy = false;
    tap(L, 'front', 'A claw-foot tub. Tap to run a bath, or to pull the plug', 110, 500, 720, 810, function () {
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
    var jarIn = { f: 'front', b: [320, 366, 480, 500] }, jarOut = { f: 'back', b: [196, 464, 276, 544] };
    var jarEl = null, jarTap = null;
    function jar() {
      if (jarEl) jarEl.remove(); if (jarTap) jarTap.remove(); var w = st.jar === 'out' ? jarOut : jarIn;
      jarEl = img(L, w.f, 'bath-jar.png', w.b[0], w.b[1], w.b[2], w.b[3], 'rm-bjar');
      jarTap = tap(L, w.f, st.jar === 'out' ? 'The specimen jar, on the console table. Tap to put it back in the tub.' : 'A specimen jar, standing in the bathtub. Tap to lift it out.', w.b[0], w.b[1], w.b[2], w.b[3], function () {
        if (st.tub === 'full' && st.jar !== 'out') { say(pick('jarw', ['It’s having a soak. Pull the plug first.', 'Not while it’s in the water. Drain the tub.'])); return; }
        st.jar = st.jar === 'out' ? '' : 'out'; save(); tone(300, .2, 'triangle', .02); jar();
        say(st.jar === 'out' ? pick('jarout', ['There. The tub is yours. Light the candles, run it hot, and don’t look at the jar.', 'Rule one: no specimens in the bathtub. You’ve restored order.']) : 'Back it goes. It missed the tub. Don’t ask me how I know.');
      });
    }
    jar();
    tap(L, 'front', 'Candles on the rim of the bath', 130, 420, 210, 500, function () { say('Lit for you. A bath by candlelight, a glass of something green, and a book you’re not supposed to get wet.'); });
    tap(L, 'front', 'Botanical plates: foxglove and belladonna', 60, 80, 230, 320, function () { say('Digitalis. One leaf steadies the heart and two stop it. I hang it where I can see it from the bath.'); });
    tap(L, 'front', 'A botanical plate: deadly nightshade', 594, 80, 764, 320, function () { say('Belladonna. Ladies dropped it in their eyes to make their pupils large and lovely. Some of them went blind. They were very lovely.'); });
    tap(L, 'front', 'A shelf of bath oils in coloured glass, and a fern', 260, 230, 560, 304, function () { if (window.PeculiariumPotion) window.PeculiariumPotion('bathoil', 'Rose oil, lavender oil, bergamot, and one small brown bottle at the end that Petunia keeps an eye on.'); });
    tap(L, 'back', 'A console table: flowers, bath oils, a powder box, a candle, and towels', 26, 500, 290, 800, function () { say(pick('cons', ['Fresh towels on the shelf. Warm ones, if the geyser’s been on.', 'Lavender, rose and bergamot. The flowers are from the glasshouse; they’re only slightly poisonous.', 'Help yourself to the powder. It’s rice powder. The other box is arsenic. The other box is not here.'])); });
    tap(L, 'back', 'A little painting of the sea at dusk, signed P.P.', 60, 330, 230, 470, function () { say('Mine. I painted it from the window at Nahant. The ship on the horizon wasn’t there. I painted it anyway.'); });

    // the washstand: pour the jug into the basin; tap again to tip it out
    var pour = at(L, 'right', 'rm-pour', 396, 392, 466, 470), basin = at(L, 'right', 'rm-basin', 318, 452, 434, 482);
    function bowl() { basin.classList.toggle('on', !!st.basin); }
    tap(L, 'right', 'A washstand, basin and jug. Tap to pour, or to empty the basin', 250, 380, 590, 800, function () {
      if (st.basin) { st.basin = 0; save(); bowl(); water(1.2, 1100, .1, true); say('Into the slop pail. Somebody else carries it down.'); return; }
      pour.classList.add('on'); water(1.8, 2400, .1);
      setTimeout(function () { pour.classList.remove('on'); st.basin = 1; save(); bowl(); }, 1800);
      say(pick('basin', ['Cold water in the jug. Hot water from the geyser, if you’re brave.', 'Wash your hands. You’ve been touching things in this house.']));
    });
    bowl();
    // write in the mirror (16 Dec, Marie): your words in the steam, and after a moment, an answer underneath
    tap(L, 'right', 'The mirror over the washstand. Tap to write in the steam.', 280, 120, 560, 380, function () { mirrorWrite(fog, function () { tub(); }); });
    tap(L, 'right', 'Towels on a brass rail', 640, 290, 800, 520, function () { say('The red one’s Atticus’s. He doesn’t use it. He doesn’t need to dry off. Don’t ask.'); });
    tap(L, 'right', 'A shelf: soap, a razor, a little brown bottle', 40, 390, 200, 470, function () { say('Carbolic soap, a cutthroat razor, and laudanum. A Victorian bathroom in three objects.'); });

    // the WC: pull the chain
    var chain = at(L, 'left', 'rm-chain', 252, 196, 268, 486, '<i></i>');
    tap(L, 'left', 'The water closet. Tap to pull the chain', 80, 110, 300, 800, function () {
      chain.classList.remove('pull'); void chain.offsetWidth; chain.classList.add('pull');
      tone(900, .05, 'square', .02); setTimeout(function () { water(2.6, 1600, .22, true); }, 250);
      var back = Math.random() < .17;
      if (back) setTimeout(function () { [0, 1, 2].forEach(function (k) { setTimeout(function () { tone(120 - k * 20, .3, 'sine', .04, 70); }, k * 320); }); say('…It flushed back. That’s just the pipes. Probably.'); }, 3200);
      else say(pick('wc', ['Pull the chain firmly. Then step back. It has opinions.', 'Mr. Crapper’s patent. Well, one of his. The man had a lot of patents.', 'The pipes have a lot to say.']));
    });
    tap(L, 'left', 'A small window, frosted', 380, 130, 530, 340, function () { say('Frosted, so the neighbours can’t see in. They try anyway.'); });
    tap(L, 'back', 'The door, back to the landing', 300, 160, 524, 800, function () { creak(); go('land', 'door'); });
    tap(L, 'back', 'A dressing gown on a hook', 550, 240, 700, 700, function () { say('Mine. Silk, from a widow who no longer needed it. She insisted.'); });
    tap(L, 'back', 'The linen basket', 712, 640, 810, 800, function () { say('Sheets. Clean ones. The clean ones go on the bottom.'); });
  }


  /* ================= THE LIBRARY (off the parlor) ================= */
  function library(L) {
    skyAt(L, 'left', 70, 90, 330, 640, [18, 14, 12]);
    tap(L, 'front', 'A great book open on a lectern', 120, 480, 320, 590, function () {
      card('<h2>The Footnotes</h2><p class="rm-hand">Everything that didn’t fit in an episode ends up written in here: the dates, the doubts, the bits I can’t prove.</p><p><a class="soc-btn" href="transcripts.html">Read the transcripts</a></p>');
    });
    tap(L, 'front', 'The rolling library ladder', 420, 70, 580, 800, function () { tone(300, .5, 'sawtooth', .015, 200); say(pick('lad', ['It rolls. Wheee. Don’t do that again.', 'The top shelf is where I keep the books I don’t want Atticus reading. He floats. It doesn’t help.'])); });
    tap(L, 'front', 'Shelves of books, floor to ceiling. Tap to read them.', 30, 60, 794, 470, function () { if (window.PeculiariumShelves) { window.PeculiariumShelves.open('library'); return; } say(pick('lbk', ['Anatomy, law, folklore, ghost stories, sea stories, and three copies of Gray’s, because people keep giving it to me.', 'Arranged by how much they frightened me. The top left is fine. The bottom right, less so.'])); });
    tap(L, 'right', 'The card catalogue: every episode, transcribed', 440, 400, 740, 600, function () { openFrame('transcripts.html?embed=1', 'The card catalogue'); });
    tap(L, 'right', 'The reference drawers: every source, for every episode', 440, 600, 740, 796, function () { openFrame('sources.html?embed=1', 'The reference shelf'); });
    tap(L, 'right', 'A wing chair by a lamp', 60, 260, 430, 796, function () { say(pick('wing', ['My chair. It’s still warm. I haven’t been in it.', 'Sit. Read. The lamp stays lit as long as you do.'])); });
    tap(L, 'back', 'The doors, back to the hall', 290, 120, 534, 800, function () { creak(); go('hall', 'door'); });
    tap(L, 'back', 'A bookcase that swings: through to the séance parlor', 20, 0, 270, 800, function () { tone(70, 1.4, 'sawtooth', .02, 50); fade('The bookcase swings back on its hinge…', function () { build('parlor'); }); });
    tap(L, 'left', 'A glass case, chained: not for lending', 430, 100, 750, 796, function (b) {
      if (ls('pec-curator') === '1') { tone(70, 1.2, 'sawtooth', .02, 50); fade('The chain falls loose for you. The case swings back…', function () { build('occult'); }); return; }   // 16 Dec: Petunia's own way in
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say(pick('restr', ['Not for lending. Not for reading, mostly. One of them is bound in something it shouldn’t be.', 'The chain isn’t to keep you out. Think about that.', 'Locked. Ask again in February.']));
    });
    tap(L, 'left', 'A tall window', 70, 90, 330, 640, function () { say('The street. The lamplighter, the late cab, and once, a man carrying a coffin on his own. I didn’t ask.'); });
  }

  /* ================= THE SOCIETY ROOM (behind the Lantern & Lancet cupboard) ================= */
  function society(L) {
    // shackles (16 Dec, Marie): the Society's lectures are not all lectures
    img(L, 'back', 'shackle-wall.png', 80, 330, 220, 498, 'rm-shackle'); img(L, 'back', 'shackle-floor.png', 60, 724, 280, 808, 'rm-shackle');
    tap(L, 'back', 'Cuffs bolted to the wall, and a ring in the floor beneath them', 60, 330, 280, 808, function () { noise(.3, 1000, .05); say(pick('shk3', ['For demonstrations. The Society believes in hands-on learning.', 'Some members volunteer for the demonstrations. We find they come back, too.', 'Resurrection men delivered, and sometimes the delivery wasn’t quite finished being alive. Hence the ring.'])); });
    tap(L, 'front', 'The crest of the Lantern & Lancet', 300, 120, 524, 400, function () { say('A lantern to see by and a lancet to find out. That’s the whole of it. The motto is in Latin and means roughly “we looked.”'); });
    tap(L, 'front', 'The long table, set for a meeting', 24, 420, 800, 796, function () { say(pick('soct', ['Places laid for everyone. Nobody sits at the head. That chair is for whoever finds the next story.', 'The candles are always lit before anyone arrives. Nobody admits to lighting them.'])); });
    tap(L, 'right', 'Hooded cloaks on pegs', 40, 110, 460, 540, function () { say('One for each member. The hoods are for dramatic effect. The Society is very keen on dramatic effect.'); });
    tap(L, 'right', 'The roll of members', 520, 110, 770, 500, function () {
      var So = window.PeculiariumSociety, cups = (So && So.shelf && So.shelf()) || [];
      say(cups.length ? 'The roll. ' + cups.length + (cups.length === 1 ? ' name' : ' names') + ' signed in ink, and a few in something darker.' : 'The roll. Your name is on it, near the top. The ink’s still wet.');
    });
    tap(L, 'right', 'A ballot box', 530, 540, 750, 796, function () { tone(200, .3, 'square', .03); say('Black ball, white ball. We vote on what to look into next. The black balls always win.'); });
    tap(L, 'back', 'The back of the cupboard: out to the hall', 290, 100, 534, 800, function () { tone(90, 1.4, 'sawtooth', .02, 60); fade('Back through the cupboard…', function () { build('hall'); }); });
    tap(L, 'left', 'A door marked P. P., private', 280, 140, 500, 800, function (b) {
      if (ls('pec-curator') === '1') { creak(); go('private', 'door'); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say('Only Petunia goes in there. Stay out.');
    });
    tap(L, 'left', 'The minute book', 570, 430, 750, 580, function () { say('The minutes of every meeting. Item one, every time: “Atticus moved that the meeting be held at midnight. Carried.”'); });
  }

  /* ================= PETUNIA'S ROOMS (Marie's devices only) ================= */
  function privateRooms(L) {
    // at the foot of the four-poster (16 Dec, Marie): a ring in the floor, a chain, a cuff lined in red velvet
    img(L, 'front', 'shackle-velvet.png', 30, 726, 220, 806, 'rm-shackle');
    tap(L, 'front', 'A ring bolted to the floor at the foot of the bed, with a velvet-lined cuff', 30, 726, 220, 806, function () { noise(.2, 1300, .03); say(pick('shk4', ['Velvet-lined. I’m not a monster. Well. Not in that respect.', 'That’s not for experiments. Or not that kind.', 'You weren’t meant to notice that. Now you’ve noticed, don’t mention it to Atticus. He blushes, and it’s very slow.'])); });
    skyAt(L, 'left', 420, 110, 720, 520, [20, 12, 12]);
    tap(L, 'front', 'A four-poster bed with black hangings', 120, 100, 704, 720, function () { say(pick('pbed', ['Black hangings. They hide the dust and the bloodstains, and they look marvellous.', 'The dent at the foot is Vesalius. He thinks this is his room. He is not entirely wrong.'])); });
    tap(L, 'front', 'A skull, made into a reading lamp', 690, 480, 806, 600, function () { say('Yorick. Not that one. Another one. He doesn’t mind the candle.'); });
    tap(L, 'right', 'The dressing table, with the hatpins', 90, 160, 430, 790, function () { say(pick('hat', ['Hatpins, nine inches, sharpened. A lady walking home alone in 1890 needed more than a smile.', 'Powder, rouge, and something in a green jar I don’t put on my face.'])); });
    tap(L, 'right', 'The wardrobe, one door open', 500, 90, 780, 796, function () { say(pick('ward', ['The good black dress, the better black dress, and the one I was buried in. Joke. Mostly.', 'The costumes. Every one of them has a story; two of them have stains.'])); });
    tap(L, 'back', 'The door, back to the Society room', 300, 160, 520, 800, function () { creak(); go('society', 'door'); });
    tap(L, 'back', 'The writing desk: the scripts', 570, 340, 800, 796, function () { card('<h2>The writing desk</h2><p class="rm-hand">The scripts, the season plan, the parcels, the post. Everything that runs the place.</p><p><a class="soc-btn" href="backstage-7q2x.html">Open the drawer: backstage</a></p>'); });
    // the experiment room (11 Dec): a brass plate by the door; Marie's devices only, like these rooms
    at(L, 'back', 'rm-xplate', 70, 300, 250, 352, '<span style="display:grid;place-items:center;height:100%;background:#a87c34;border:3px solid #5a3a14;border-radius:3px;color:#2a1608;font:clamp(7px,1.6vw,15px)/1 \'IM Fell English\',Georgia,serif;letter-spacing:.08em;box-shadow:0 2px 4px #0008">EXPERIMENTS</span>').style.position = 'absolute';
    tap(L, 'back', 'A brass plate: Experiments. Through there.', 60, 290, 260, 362, function () { creak(); expNotice('private'); });
    tap(L, 'back', 'A strongbox marked Parcels', 44, 560, 236, 790, function () { say('The parcels. Mine to open.'); });
    tap(L, 'left', 'A birdcage with a very small skeleton in it', 100, 40, 260, 440, function () { tone(1800, .15, 'sine', .03); setTimeout(function () { tone(2100, .15, 'sine', .03); }, 180); say('Pip. He still sings, on the anniversary. Don’t ask which anniversary.'); });
    [['front', 680, 560, 806, 600], ['right', 310, 480, 370, 524], ['back', 560, 450, 780, 506], ['left', 420, 470, 720, 524]].forEach(function (p) {
      tap(L, p[0], 'Her potions', p[1], p[2], p[3], p[4], function () { if (window.PeculiariumPotion) { window.PeculiariumPotion(['wake', 'sleep', 'forget', 'nightshade'][['front', 'right', 'back', 'left'].indexOf(p[0])], 'Her restoratives. One to wake, one to sleep, one to forget she needs the other two. This is the ' + ['first', 'second', 'third', 'one she won’t talk about'][['front', 'right', 'back', 'left'].indexOf(p[0])] + '.'); return; } say(pick('ppot', ['Her restoratives. One to wake, one to sleep, one to forget she needs the other two.', 'Don’t uncork the green one. It remembers being opened.', 'They’re everywhere because she is: a bottle in every room she’s ever stopped in.'])); });
    });
    tap(L, 'left', 'A chaise longue, and a book left face down: Poe', 330, 540, 780, 796, function () { say('Poe: Tales of Mystery and Imagination. I keep him face down so he can’t see what I get up to.'); });
  }

  /* ================= THE GLASSHOUSE (off the kitchen) ================= */
  function glasshouse(L) {
    ['front', 'right', 'left'].forEach(function (f, i) { skyAt(L, f, 0, 0, 824, 512, i === 0 ? [24, 10, 9] : null); });
    skyAt(L, 'back', 0, 0, 290, 512, null); skyAt(L, 'back', 534, 0, 824, 512, null);
    img(L, 'front', 'glass-tentacle.png', 520, 140, 760, 520, 'rm-sway');
    tap(L, 'front', 'Something with tentacles, in a big pot: do not feed', 500, 130, 790, 790, function (b) {
      var t = L.front.querySelector('.rm-sway'); if (t) { t.classList.remove('grab'); void t.offsetWidth; t.classList.add('grab'); }
      tone(80, .8, 'sawtooth', .025, 50);
      say(pick('tent', ['Atticus brought it back from somewhere he won’t name. It isn’t in any book. Don’t feed it.', 'It likes you. That’s not good news.', 'It ate a sparrow on Tuesday. And a glove. The glove was still on someone.']));
    });
    tap(L, 'front', 'Foxglove', 60, 240, 160, 612, function () { say('Foxglove. Digitalis. A little steadies a failing heart; a little more stops it. Doctors learned the dose from a Shropshire herb woman.'); });
    tap(L, 'front', 'Belladonna, with black berries', 190, 380, 310, 612, function () { say('Belladonna. Ladies put the juice in their eyes to make the pupils big and dark. Very fetching. Rather blinding.'); });
    tap(L, 'front', 'A mandrake, with a face', 320, 400, 440, 612, function () { tone(900, .6, 'sawtooth', .02, 1400); say('Don’t pull it up. The old herbals say its scream kills whoever hears it. I’ve never tested it. I’ve been tempted.'); });
    tap(L, 'right', 'Red poppies', 60, 300, 240, 612, function () { say('Papaver somniferum. Laudanum, morphine, sweet dreams and no waking. Every Victorian medicine cabinet had a little of this.'); });
    tap(L, 'right', 'Wolfsbane', 310, 270, 410, 612, function () { say('Wolfsbane. Aconite. Poisonous enough that you should wear gloves to pick it. Werewolves are said to dislike it. I haven’t asked one.'); });
    tap(L, 'right', 'Pitcher plants', 460, 360, 690, 612, function () { say('Pitcher plants. Insects go in. Insects don’t come out. I find them restful.'); });
    /* tending (16 Dec, Marie): water, feed and mist; sow seeds from the cabinet and watch them come up over the next days.
       Kept in pec-glass: { w: day watered, f: day fed, sown: [[seedIndex, day sown], ...] }. Nothing dies; plants only sulk. */
    var gs = {}; try { gs = JSON.parse(ls('pec-glass') || '{}'); } catch (e) {}
    function gsave() { ls('pec-glass', JSON.stringify(gs)); }
    var today = Math.floor(Date.now() / 864e5);
    function thirsty() { return !gs.w || today - gs.w >= 2; }
    tap(L, 'right', 'A watering can. Tap to water the glasshouse.', 650, 680, 800, 800, function () {
      water(2.4, 2600, .1); if (!thirsty()) { say('They’ve had plenty. Drown a belladonna and it sulks for a week.'); return; }
      gs.w = today; gsave(); say(pick('wat', ['Rainwater, from the butt by the door. The foxgloves perk up; the mandrake pretends it didn’t need it.', 'Watered. The tentacled one gets something else. Don’t ask what.']));
    });
    tap(L, 'back', 'A sack of bone meal by the door. Tap to feed the plants.', 560, 700, 640, 800, function () {
      if (gs.f && today - gs.f < 3) { say('Fed already. Too much bone meal and the roses start asking for more.'); return; }
      gs.f = today; gsave(); noise(.6, 600, .05); say('Bone meal, from downstairs. Ground fine. I don’t tell the roses where it came from, and they don’t ask.');
    });
    tap(L, 'left', 'The fern case. Tap to mist the ferns.', 60, 290, 330, 560, function () { noise(.8, 4000, .03); say(pick('mist', ['Misted. Fern madness, they called it in the 1850s: every parlor in Boston had a case like this.', 'They like it damp and dim. So do I.'])); });
    tap(L, 'left', 'A tool board: the shears, a trowel, a hand fork, gloves and a dibber', 286, 236, 430, 494, function () { say('The shears are back on their nail, where they belong. They were floating. I asked them not to.'); });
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
    var tray = at(L, 'right', 'rm-tray', 314, 592, 546, 648);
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
    tap(L, 'right', 'A seed cabinet: rare, medicinal and poisonous seeds. Tap to open it.', 296, 560, 564, 800, function () { tone(160, .4, 'sawtooth', .012, 120); cabinet(); });
    tap(L, 'back', 'The glazed door, back to the kitchen', 290, 96, 534, 800, function () { creak(); go('kitchen', 'door'); });
    tap(L, 'back', 'Aloe', 60, 380, 240, 612, function () { say('Aloe, for burns. In this house there are a lot of burns.'); });
    tap(L, 'back', 'Feverfew', 600, 380, 770, 612, function () { say('Feverfew, for the headaches. Also for the fevers, in theory. Mostly the headaches.'); });
    tap(L, 'left', 'Three potions on the bench, by the shears', 320, 500, 440, 562, function () { if (window.PeculiariumPotion) window.PeculiariumPotion('tonic', 'Fresh from the bench. Brewed from something in this room. She won’t say which.'); });
    tap(L, 'left', 'A glass fern case', 60, 290, 330, 560, function () { say('A Wardian case. Every parlor in Boston had ferns in glass in the 1850s. Fern madness, they called it.'); });
    tap(L, 'left', 'A skull with something growing out of it', 430, 400, 540, 560, function () { say('Moss, and a little yellow flower. Nature finds a way to make even me look sentimental.'); });
    tap(L, 'left', 'Seed packets and a trowel', 590, 470, 790, 560, function () { say('Seeds labelled in my hand. Some of them I don’t remember buying.'); });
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
  function svgI(inner) { return '<svg viewBox="0 0 60 60" aria-hidden="true">' + inner + '</svg>'; }
  var ICE = [
    ['A block of ice from Fresh Pond', svgI('<rect x="8" y="14" width="44" height="34" rx="3" fill="#d8eef4" stroke="#8ab" stroke-width="2"/><path d="M14 20l10 8M30 18l8 12M20 38l14-6" stroke="#fff" stroke-width="2"/>'), 'Cut on Fresh Pond in January. The iceman comes Tuesdays and Fridays, a block on his shoulder with tongs.', 0],
    ['A bottle of milk', svgI('<path d="M24 10h12v8l4 6v26a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4V24l4-6z" fill="#f8f6ee" stroke="#889" stroke-width="2"/><rect x="23" y="7" width="14" height="5" fill="#c33"/>'), 'From the dairy on Charles Street. Atticus can’t drink it. He likes to watch me drink it, which is worse.', 0],
    ['Butter in a crock', svgI('<path d="M12 26h36l-3 22H15z" fill="#e8dcc2" stroke="#865" stroke-width="2"/><rect x="18" y="18" width="24" height="10" rx="2" fill="#f2d25a"/>'), 'Butter. Salted, because I am not a monster.', 0],
    ['A heart on a china plate', svgI('<ellipse cx="30" cy="46" rx="24" ry="7" fill="#f4f0e6" stroke="#557" stroke-width="2"/><path d="M30 44c-10-6-16-12-14-20 2-6 9-7 14-1 5-6 12-5 14 1 2 8-4 14-14 20z" fill="#a8323c" stroke="#5a1418" stroke-width="2"/><path d="M28 18c0-4 2-6 5-7M33 20c2-3 5-4 8-3" stroke="#8a2a30" stroke-width="3" fill="none"/>'), 'Home is where the heart is. Second shelf, exactly as the sampler says. It isn’t for supper.', 1],
    ['A wedge of cheese', svgI('<path d="M8 44L48 26v18z" fill="#f0c650" stroke="#a87" stroke-width="2"/><circle cx="34" cy="38" r="3" fill="#d8a838"/><circle cx="22" cy="41" r="2" fill="#d8a838"/>'), 'Cheddar. Hard as a boot. Shipwrecked men would have killed for it. One or two did.', 1],
    ['A bowl of eggs', svgI('<ellipse cx="30" cy="42" rx="22" ry="9" fill="#7a8a9a"/><ellipse cx="22" cy="34" rx="7" ry="9" fill="#f4ead4"/><ellipse cx="34" cy="32" rx="7" ry="9" fill="#efe0c0"/><ellipse cx="28" cy="38" rx="7" ry="8" fill="#f8f0de"/>'), 'Eggs. One of them is not a hen’s. I’m keeping it warm on the off chance. Well, cold. On the off chance.', 1],
    ['A jar of oysters in brine', svgI('<rect x="14" y="14" width="32" height="38" rx="4" fill="#c8dcd6" opacity=".8" stroke="#577" stroke-width="2"/><rect x="12" y="10" width="36" height="6" fill="#9a7a3a"/><ellipse cx="24" cy="38" rx="6" ry="4" fill="#d8d0c0"/><ellipse cx="34" cy="30" rx="6" ry="4" fill="#cfc6b4"/>'), 'Oysters, a penny apiece at the market. Boston eats them by the barrel. So, now and then, do the barrels.', 1],
    ['A brain in a pudding basin', svgI('<path d="M10 30h40l-5 20H15z" fill="#e8e2d2" stroke="#887" stroke-width="2"/><path d="M14 30c0-10 8-16 16-16s16 6 16 16" fill="#e4a6a6" stroke="#a46" stroke-width="2"/><path d="M20 24c4 2 6-2 10 0s6-2 10 0" stroke="#a46" stroke-width="2" fill="none"/>'), 'Labelled NOT PUDDING, in my hand, underlined. There was an incident.', 2],
    ['A jar of eyes', svgI('<rect x="14" y="12" width="32" height="40" rx="4" fill="#d8eae4" opacity=".75" stroke="#577" stroke-width="2"/><rect x="12" y="8" width="36" height="6" fill="#9a7a3a"/><circle cx="24" cy="36" r="6" fill="#fff"/><circle cx="25" cy="36" r="2.5" fill="#357"/><circle cx="36" cy="28" r="6" fill="#fff"/><circle cx="35" cy="28" r="2.5" fill="#583"/><circle cx="32" cy="44" r="5" fill="#fff"/><circle cx="33" cy="44" r="2" fill="#622"/>'), 'They do follow you. It’s the brine. Mostly.', 2],
    ['A hand wrapped in muslin, labelled MONDAY', svgI('<path d="M12 40c2-10 8-16 18-16h14c4 0 6 4 4 8l-6 10c-2 4-6 6-10 6H18c-4 0-7-4-6-8z" fill="#efe6d4" stroke="#998" stroke-width="2"/><path d="M38 24l6-10M32 24l3-12M26 26l-1-12" stroke="#d8c8b8" stroke-width="5" stroke-linecap="round"/><rect x="18" y="44" width="18" height="6" fill="#c9a24f"/>'), 'Monday’s hand. There is no Tuesday’s hand. Don’t ask about Tuesday.', 2],
    ['A single lemon', svgI('<ellipse cx="30" cy="34" rx="16" ry="12" fill="#f4dc3a" stroke="#b9a020" stroke-width="2"/><path d="M44 30l5-2" stroke="#6a8a3a" stroke-width="3"/>'), 'A lemon. Perfectly ordinary. It is the most suspicious thing in here.', 2]
  ];
  function icebox() {
    var shelves = ['Top: the ice', 'Second shelf', 'Bottom: cold storage'];
    var f = card('<h2>The icebox</h2><p class="rm-hand">Oak outside, zinc inside, and a drip tray that is always full. Tap anything.</p><div class="rm-ice">' +
      shelves.map(function (t, k) { return '<div class="rm-ice-shelf"><span class="rm-ice-label">' + t + '</span><div class="rm-ice-row">' +
        ICE.map(function (it, i) { return it[3] === k ? '<button type="button" class="rm-ice-item" data-i="' + i + '" aria-label="' + esc(it[0]) + '">' + it[1] + '</button>' : ''; }).join('') + '</div></div>'; }).join('') +
      '</div><p class="rm-hand rm-ice-out" aria-live="polite"></p>');
    var out = f.querySelector('.rm-ice-out');
    f.querySelectorAll('.rm-ice-item').forEach(function (b) { b.addEventListener('click', function () { var it = ICE[+b.getAttribute('data-i')]; out.innerHTML = '<b>' + esc(it[0]) + '.</b> ' + esc(it[2]); drip(1); }); });
  }

  /* ---------- the notice on the experiment room door (16 Dec, Marie) ---------- */
  function expNotice(from) {
    var f = card('<h2>Notice</h2><p class="rm-hand" style="font-size:1.1em">THE EXPERIMENT ROOM</p>' +
      '<p>This room is where the house tries out new textures and new ways of building. It may glitch, load slowly, or look different from the rest of the house. That is the point of it.</p>' +
      '<p class="rm-sig">P. Pickman, proprietor</p><div class="rm-btns"><button type="button" class="soc-btn" data-a="in">Go in anyway</button><button type="button" class="soc-btn" data-a="no">Not now</button></div>');
    f.querySelector('[data-a="in"]').addEventListener('click', function () { closeFrame(); creak(); fade('The experiment room…', function () { location.href = 'experiment.html?from=' + from; }); });
    f.querySelector('[data-a="no"]').addEventListener('click', closeFrame);
  }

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

  /* ---------- straight into a room from a link: index.html?room=kitchen (used by the backstage house plan) ---------- */
  (function () {
    var re = false; try { re = sessionStorage.getItem('pec-reenter') === '1'; sessionStorage.removeItem('pec-reenter'); } catch (e) {}
    if (re) { var t0 = 0; (function back() { var k = document.querySelector('.study .st-key'); if (k && !H()) { k.click(); return; } if (t0++ < 40) setTimeout(back, 200); })(); return; }   // back into the walk-in after a change that needed a reload
    var m = /[?&]room=([a-z-]+)/.exec(location.search); if (!m || !(NAMES[m[1]] || m[1] === 'mine' || /^peek-/.test(m[1]))) return;
    var want = m[1], tries = 0;
    (function wait() {
      var key = document.querySelector('.study .st-key');
      if (!key) { if (tries++ < 60) setTimeout(wait, 200); return; }
      if (!H()) { key.click(); setTimeout(wait, 900); return; }
      var So = window.PeculiariumSociety;
      if (!(So && So.hasRoom && So.hasRoom()) && ls('pec-housekey') !== '1' && ls('pec-curator') !== '1') { say('The house key hangs on the hook beside the study door. Take it, and the house is yours to look around.'); return; }
      if (want === 'private' && ls('pec-curator') !== '1') { say('Only Petunia goes in there. Stay out.'); return; }
      if (want === 'occult' && ls('pec-curator') !== '1') { say('The chained case doesn’t open for you. Not yet.'); return; }
      if (want === 'mine') { if (So && So.hasRoom && So.hasRoom()) So.enterRoom(); else say('Your own room comes with a Society cup. Find yours first.'); return; }
      if (/^peek-/.test(want)) { if (ls('pec-curator') === '1' && So.peek) So.peek(want.slice(5)); return; }
      fade(NAMES[want], function () { build(want); });
    })();
  })();

  /* ================= THE LODGER WING (11 Dec, Marie): a corridor of guest rooms off the landing ================= */
  function wing(L) {
    var So = window.PeculiariumSociety, me = So && So.member && So.member();
    var doors = [['left', 80], ['left', 520], ['right', 80], ['right', 520]], cards = [];
    doors.forEach(function (dd) { var c = at(L, dd[0], 'soc-namecard rm-namecard', dd[1] + 52, 158, dd[1] + 158, 188); cards.push(c); });
    function fill(names) {
      doors.forEach(function (dd, i) {
        var nm = names[i] || '';
        cards[i].textContent = nm || (i === 0 && me ? '' : 'Vacant');
        tap(L, dd[0], i === 0 && me ? 'Your door' : nm ? 'A lodger’s door: ' + nm : 'An empty room, being aired', dd[1], 200, dd[1] + 210, 800, function (b) {
          if (i === 0 && So && So.hasRoom && So.hasRoom()) { creak(); fade('Your room…', function () { out(true); So.enterRoom(); }); return; }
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
    tap(L, 'back', 'The arch, back to the landing', 290, 90, 534, 800, function () { go('land', 'door'); });
    // the corridor runs on to the experiment room (open to anyone who wanders, Marie 11 Dec)
    tap(L, 'front', 'The corridor, running on', 250, 160, 574, 760, function () {
      say(pick('cor', ['It goes on further than the house is wide. There’s a door at the end that wasn’t there yesterday.', 'More rooms down there, for the lodgers to come. And one that isn’t for lodgers.']));
      setTimeout(function () { expNotice('wing'); }, 1400);
    });
  }

  /* ================= PENELOPE'S ROOM (Marie's devices; visitors later, by her invitation) ================= */
  function penelope(L) {
    skyAt(L, 'left', 300, 110, 560, 470, [24, 12, 12]);
    tap(L, 'front', 'The case wall: clippings, photographs and red string', 150, 60, 680, 412, function () { card('<h2 style="color:#2a1a10">The case wall</h2><p class="rm-hand">Clippings, photographs, and red string from one to the next. In Penelope’s hand, on a card at the bottom: <b>Who? Why? Where next?</b></p><p class="rm-hand">This is where the clues to the next story will go, a new one each week. (Draft: Marie writes these.)</p>'); });
    tap(L, 'front', 'A typewriter with a page in it', 320, 404, 512, 560, function () { card('<h2 style="color:#2a1a10">The page in the typewriter</h2><p class="rm-hand" style="font-family:\'Courier Prime\',monospace">BOSTON, Dec. -- Your correspondent has taken a room at a lodging house on the Hill, where the landlady keeps bones in the sitting room and claims the house keeps its own counsel. More to follow.</p><p class="soc-small">Draft: Penelope’s reports, a new page each week.</p>'); });
    tap(L, 'front', 'A candlestick telephone', 190, 450, 266, 566, function () { say(pick('ptel', ['Penelope’s line goes straight to the city desk. The city desk does not always want it to.', 'Operator? Get me the Globe. No, the other Globe.'])); });
    tap(L, 'front', 'A press camera with a flash', 656, 486, 720, 560, function () { say('A press camera. The flash takes your eyebrows and gives you a headline.'); });
    tap(L, 'front', 'A stack of newspapers', 126, 520, 196, 566, function () { say('Every paper in Boston, every morning. She reads them to see who got it wrong.'); });
    tap(L, 'front', 'A green banker’s lamp', 566, 450, 654, 560, function () { say('Green glass. She says it’s easier on the eyes at three in the morning. She would know.'); });
    tap(L, 'right', 'Her first front page, framed', 250, 90, 560, 330, function () { say('PICKWICK CLUB COLLAPSES, by P. Pickman. Her first front page. Episode one, if you were listening.'); });
    tap(L, 'right', 'A brass daybed with a striped quilt', 140, 418, 690, 800, function () { say(pick('pbed', ['A daybed. She sleeps when the story does, and not before.', 'The cloche hat on the bedpost goes everywhere with her. So does the hatpin.'])); });
    tap(L, 'right', 'A cathedral radio', 700, 500, 800, 800, function () { tone(523, .3, 'triangle', .03); setTimeout(function () { tone(659, .3, 'triangle', .03); }, 180); setTimeout(function () { tone(784, .4, 'triangle', .03); }, 360); say('Dance music from the Copley Plaza, and between songs, the news she’ll be correcting tomorrow.'); });
    tap(L, 'back', 'The door, back to the landing', 300, 160, 520, 800, function () { creak(); go('land', 'door'); });
    tap(L, 'back', 'A trench coat and a fedora, a press card in the band', 600, 100, 716, 806, function () { say('PRESS, says the card in the hat. It gets her into most places, and her smile gets her into the rest.'); });
    tap(L, 'back', 'A travel trunk with labels: Paris, New York, Cairo', 80, 680, 250, 790, function () { say('Paris, New York, Cairo. She went for the stories and came back with three more trunks.'); });
    tap(L, 'left', 'A bookcase of detective stories', 50, 470, 250, 796, function () { say('Detective stories, train timetables and a dictionary with half the pages turned down.'); });
    tap(L, 'left', 'A portable gramophone and a jazz record', 600, 480, 790, 796, function () { tone(392, .2, 'square', .02); setTimeout(function () { tone(466, .2, 'square', .02); }, 160); setTimeout(function () { tone(523, .3, 'square', .02); }, 320); say('Jazz, loud. Petunia bangs on the ceiling. Penelope turns it up.'); });
    tap(L, 'left', 'Pearls on the windowsill', 340, 420, 420, 470, function () { say('Her pearls. A reporter at the opera, a socialite at the docks: she dresses for whoever will talk.'); });
    tap(L, 'left', 'A fern', 400, 520, 560, 796, function () { say('A Boston fern. It’s survived three editors and a fire.'); });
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
    rollEl = at(L, 'front', 'rm-roll', 258, 386, 566, 484);
    tap(L, 'front', 'The player piano. Tap to choose a roll', 170, 330, 654, 800, function () {
      var f = card('<h2>The player piano</h2><p class="rm-hand">Pick a roll, pump the pedals, and the keys go down by themselves. Atticus finds this restful. Nobody else does.</p><div class="rm-dw">' +
        ROLLS.map(function (r, i) { return '<button type="button" class="soc-btn" data-r="' + i + '">' + esc(r[0]) + ' <small>(' + esc(r[1]) + ')</small></button>'; }).join('') +
        '<button type="button" class="soc-btn" data-r="stop">Stop the roll</button></div>');
      f.querySelectorAll('[data-r]').forEach(function (b) { b.addEventListener('click', function () { var k = b.getAttribute('data-r'); if (k === 'stop') { stopRoll(); return; } stopTheme(); closeFrame(); playRoll(ROLLS[+k]); say('“' + ROLLS[+k][0] + '.” The roll turns, and the keys go down on their own.'); }); });
    });
    tap(L, 'front', 'Sheet music on the piano', 330, 280, 494, 330, function () { say('“Rocked in the Cradle of the Deep.” Atticus sings the low part, very low, very badly.'); });
    tap(L, 'right', 'A gramophone on the record cabinet. Tap to play the theme.', 300, 110, 620, 480, function () {
      if (themeAudio && !themeAudio.paused) { themeAudio.pause(); say('There. Silence. It has its own tune.'); return; }
      stopRoll(); themeAudio = themeAudio || new Audio('assets/audio/theme-soft.mp3'); themeAudio.volume = .6; themeAudio.currentTime = 0; themeAudio.play().catch(function () {});
      say('The theme. Wind it up, put the needle down, and stand back.');
    });
    tap(L, 'right', 'The record cabinet', 270, 480, 590, 800, function () { openFrame('music.html?embed=1', 'The record cabinet'); });
    tap(L, 'back', 'The door, back to the hall', 300, 170, 524, 800, function () { stopTheme(); stopRoll(); creak(); go('hall', 'door'); });
    tap(L, 'back', 'A pedal harp. Tap to run your hand across the strings', 606, 240, 800, 800, function () {
      var c = ctx(); if (!c) return; [48, 52, 55, 60, 64, 67, 72, 76, 79, 84].forEach(function (m, i) { pluck(mtof(m), c.currentTime + i * .07, .22, .997); });
      say(pick('harp', ['Nobody plays it. It plays itself, on wet nights.', 'Forty-seven strings. The red ones are the Cs. The one that’s missing, I needed for something.']));
    });
    // the family portraits
    tap(L, 'left', 'A portrait: P.P.', 70, 70, 190, 236, function () { say(pick('pp', ['Me, in my best hat. The painter asked me to smile. I declined.', 'P.P. The frame cost more than the painter.'])); });
    tap(L, 'left', 'A portrait: A.N.', 230, 60, 360, 240, function () { say(pick('an', ['Atticus, tipping his hat to the painter. He was doing it to annoy me.', 'A.N. He sat for it for eleven hours and never once blinked. He doesn’t need to.'])); });
    tap(L, 'left', 'A portrait: C.P.', 400, 70, 520, 236, function () { say(pick('cp', ['Great-Aunt Celandine. She played the glass harmonica until it drove her out of her mind, or she said it did.', 'C.P. Asleep, as usual. She taught me my scales, and my poisons.'])); });
    // the instruments, each with its own sound
    tap(L, 'left', 'A violin', 70, 250, 170, 340, function () { voice('sawtooth', mtof(76), 1.2, .05, { lp: 3200, vib: 6, depth: .01 }); say(pick('vln', ['A fiddle. Every family has one. Ours plays at night with no one holding it.', 'Gut strings. Sheep, not people. I checked.'])); });
    tap(L, 'left', 'A wooden flute', 185, 310, 335, 345, function () { voice('sine', mtof(84), 1.3, .07, { breath: 1, vib: 5, depth: .006 }); say('Boxwood. It plays one tune, and I don’t know where it learned it.'); });
    tap(L, 'left', 'A French horn', 345, 255, 470, 345, function () { voice('sawtooth', mtof(53), 1.6, .07, { lp: 900, att: .2, vib: 4 }); say('Atticus played it at a funeral once. Not his own. The guests thought he was the ghost of someone.'); });
    tap(L, 'left', 'A concertina', 465, 280, 560, 345, function () { [57, 61, 64].forEach(function (m) { voice('square', mtof(m), 1.1, .025, { lp: 1600 }); }); say('A concertina off a whaling ship. It wheezes like the man who sold it to me.'); });
    tap(L, 'left', 'A banjo', 60, 380, 190, 500, function () { var c = ctx(); if (!c) return; [62, 67, 71, 74, 79].forEach(function (m, i) { pluck(mtof(m), c.currentTime + i * .11, .2, .99); }); say('The banjo was a lodger’s. He left in a hurry. He left the banjo.'); });
    tap(L, 'left', 'A tambourine', 240, 440, 300, 500, function () { for (var k = 0; k < 6; k++) (function (k) { setTimeout(function () { noise(.12, 6500, .08); }, k * 90); })(k); say('For séances. The spirits like a bit of rhythm.'); });
    tap(L, 'left', 'A musical saw', 300, 456, 470, 500, function () { voice('sine', mtof(72), 2.4, .08, { glide: mtof(79), vib: 6.5, depth: .02, att: .3 }); say('A carpenter’s saw, played with a bow. It sounds exactly like the house at three in the morning.'); });
    tap(L, 'left', 'An ocarina', 510, 456, 560, 500, function () { phrase([79, 76, 72], 280, function (f) { voice('sine', f, .4, .07, { vib: 4 }); }); say('A clay ocarina. Little sweet potato, the Italians call it. Hollow, like me.'); });
    tap(L, 'left', 'A cello, leaning on the wall', 170, 560, 330, 800, function () { voice('sawtooth', mtof(43), 2.2, .07, { lp: 700, vib: 4.5, depth: .006, att: .3 }); say(pick('cel', ['The cello. Atticus’s, though he says he only holds it for a friend.', 'Low enough to rattle the jars in the cellar.'])); });
    tap(L, 'left', 'A music stand', 630, 380, 770, 780, function () { say('A song Marie hums. I wrote it down. Don’t tell her.'); });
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
    ['2026-12-13', 500, 136, 'Boon Island', 'Boon Island, off York, Maine. December 1710. Fourteen men on a rock. You know the rest, or you will.']];
  function svgs(body) { return '<svg viewBox="0 0 60 50">' + body + '</svg>'; }
  var SOUV = [['2026-11-01', 'A dance card, Pickwick Club, 1925', svgs('<rect x="14" y="4" width="32" height="42" rx="2" fill="#efe4c8" stroke="#8a6a3a"/><line x1="20" y1="14" x2="40" y2="14" stroke="#8a6a3a"/><line x1="20" y1="22" x2="40" y2="22" stroke="#8a6a3a"/><line x1="20" y1="30" x2="34" y2="30" stroke="#8a6a3a"/><path d="M30 4 Q30 -2 36 0" stroke="#b02040" fill="none" stroke-width="2"/>'), 'A dance card from the Pickwick Club, the night of the collapse. Three dances pencilled in. The fourth never happened.'],
    ['2026-11-01', 'A spider in a matchbox', svgs('<rect x="10" y="18" width="40" height="22" fill="#c84a30" stroke="#6a2a10"/><rect x="10" y="12" width="26" height="10" fill="#e8d8b0" stroke="#6a2a10"/><circle cx="40" cy="14" r="4" fill="#111"/><path d="M36 12 L30 8 M36 16 L30 20 M44 12 L50 8 M44 16 L50 20" stroke="#111" stroke-width="1.5"/>'), 'From John Quincy Adams’s spider diary. He watched them for hours. This one watches back.'],
    ['2026-11-01', 'A scrap of black veil', svgs('<path d="M8 8 Q30 2 52 8 L46 44 Q30 36 14 44 Z" fill="#111" opacity=".85"/><path d="M12 14 L48 14 M14 22 L46 22 M16 30 L44 30" stroke="#444" stroke-width=".8"/>'), 'Caught on a bramble on Georges Island. Nobody on the island owns a veil. Nobody living.'],
    ['2026-11-01', 'An ether sponge in a glass bell', svgs('<path d="M16 44 L16 22 Q30 4 44 22 L44 44 Z" fill="#cfe4e4" opacity=".5" stroke="#9ab"/><ellipse cx="30" cy="38" rx="10" ry="6" fill="#e8d890"/><rect x="12" y="44" width="36" height="4" fill="#7a5a30"/>'), 'From the Ether Dome. Don’t lift the glass. Don’t sniff the glass. Don’t look at me like that.'],
    ['2026-11-29', 'A strip of very old linen', svgs('<path d="M6 30 Q20 20 30 28 T54 22 L54 30 Q40 36 30 34 T6 38 Z" fill="#c8b48a" stroke="#8a7040"/><path d="M14 32 L22 28 M30 31 L38 28" stroke="#8a7040"/>'), 'Padihershef’s. Mummy linen. He gave it freely, by which I mean he didn’t object.'],
    ['2026-11-26', 'A turkey wishbone', svgs('<path d="M30 46 L30 34 M30 34 Q18 20 14 6 M30 34 Q42 20 46 6" stroke="#e8dcc0" stroke-width="5" fill="none" stroke-linecap="round"/>'), 'Professor Webster gave the janitor a Thanksgiving turkey. The janitor still went through the wall. Make a wish.'],
    ['2026-12-06', 'A ticket: admit one, ten cents', svgs('<rect x="4" y="14" width="52" height="24" fill="#d8b860" stroke="#7a5a20"/><circle cx="4" cy="26" r="5" fill="#2a1c12"/><circle cx="56" cy="26" r="5" fill="#2a1c12"/><text x="30" y="30" font-size="9" text-anchor="middle" fill="#3a2a10" font-family="Georgia">ADMIT 10¢</text>'), 'Austin & Stone’s, Scollay Square. Ten cents. The exhibits paid a good deal more.'],
    ['2026-12-13', 'A wedge of cheese, under a cloth', '<svg viewBox="0 0 60 40"><path d="M4 34 L56 34 L56 20 Z" fill="#e8c860" stroke="#8a6a20" stroke-width="2"/><circle cx="40" cy="28" r="3" fill="#c8a040"/><circle cx="48" cy="24" r="2" fill="#c8a040"/></svg>', 'From Boon Island. Don’t eat it. Really, don’t.']];
  function maps(L) {
    var day = bostonDay();
    PINS.forEach(function (p) {
      if (day < p[0]) return;
      var pin = at(L, 'front', 'rm-pin', p[1] - 10, p[2] - 22, p[1] + 10, p[2] + 2);
      tap(L, 'front', 'A pin on the map: ' + p[3], p[1] - 22, p[2] - 30, p[1] + 22, p[2] + 10, function () { say(p[4]); });
    });
    tap(L, 'front', 'A great chart of New England. Tap to open the map board.', 60, 60, 764, 512, function () { openFrame('map-board.html?embed=1', 'The map board'); });
    var shelf = SOUV.filter(function (it) { return day >= it[0]; });
    shelf.forEach(function (it, i) {
      var row = i < 4 ? 0 : 1, col = i % 4, x = 372 + col * 102, y = row ? 336 : 176;
      at(L, 'right', 'rm-souvenir', x, y, x + 86, y + 62, it[2]);
      tap(L, 'right', it[1], x, y - 6, x + 86, y + 66, function () { say(it[3]); });
    });
    tap(L, 'right', 'The souvenir shelves', 360, 80, 780, 140, function () { say('Something comes home from every story. The shelf fills as the season goes.'); });
    tap(L, 'right', 'A globe', 76, 406, 284, 800, function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); say(pick('globe', ['It spins. It always stops at Boston. I’ve stopped asking why.', 'Somebody has drawn a small skull on Massachusetts.'])); });
    tap(L, 'back', 'The door, back to the hall', 300, 170, 524, 800, function () { creak(); go('hall', 'door'); });
    // the map cabinet (16 Dec, Marie): one drawer per story; open one and the map unrolls. Maps: tools/rooms_art10.py
    var MAPS = [['ep01', 'Beach Street', 'Episode 1: Forty Feet Down', 'episodes/ep01-forty-feet-down.html'], ['ep02', 'Boston Harbor', 'Episode 2: The Lady in Black', 'episodes/ep02-lady-in-black.html'],
      ['ep03', 'The Ether Dome', 'Episode 3', 'episodes/ep03-ether-dome.html'], ['ep04', 'The Medical College', 'Episode 4: A Turkey for Mr. Littlefield', 'episodes/ep04-turkey-for-mr-littlefield.html'],
      ['ep05', 'Scollay Square', 'Episode 5: Worth His Weight in Dimes', 'episodes/ep05-worth-his-weight-in-dimes.html'], ['ep06', 'Boon Island', 'Episode 6: Boon Appétit', 'episodes/ep06-boon-appetit.html'],
      ['padihershef', 'Padihershef’s Journey', 'Bonus episode', 'episodes/bonus-padihershef.html']];
    function chest() {
      card('<h2>Maps of the Stories</h2><p class="rm-hand">One drawer for every story. I drew them myself, from memory, so don’t navigate by them.</p><div class="rm-drawers">' +
        MAPS.map(function (m, i) { return '<button type="button" class="rm-drawer" data-m="' + i + '"><b>' + m[1] + '</b><small>' + m[2] + '</small></button>'; }).join('') + '<button type="button" class="rm-drawer" disabled><b>Episode 7</b><small>Not yet drawn. Sunday.</small></button></div>');
      Array.prototype.forEach.call(document.querySelectorAll('.rm-drawer[data-m]'), function (b) { b.addEventListener('click', function () {
        var m = MAPS[+b.getAttribute('data-m')]; tone(180, .4, 'sawtooth', .015, 120);
        card('<h2>' + m[1] + '</h2><p class="rm-hand">' + m[2] + '</p><img class="rm-map" alt="Petunia’s hand-drawn map: ' + m[1] + '" src="images/maps/' + m[0] + '.webp"><p><a class="soc-btn" href="' + m[3] + '">The story</a> <button type="button" class="soc-btn rm-back">Back to the drawers</button></p>');
        var bk = document.querySelector('.rm-back'); if (bk) bk.addEventListener('click', chest);
      }); });
    }
    tap(L, 'back', 'A plan chest: maps of the stories, one drawer each', 20, 440, 280, 800, function () { tone(160, .5, 'sawtooth', .015, 110); chest(); });
    tap(L, 'left', 'Framed sea charts', 60, 100, 790, 340, function () { say(pick('chrt', ['Soundings off Cape Ann. The numbers are fathoms. The little crosses are wrecks.', 'Charts of the harbour, 1790s. Two of the islands aren’t there any more.'])); });
    tap(L, 'left', 'A barrel of rolled charts', 10, 560, 160, 800, function () { say('Charts nobody has unrolled since 1880. One of them is warm.'); });
    tap(L, 'back', 'Tide tables, framed', 600, 160, 780, 420, function () { say('High water at the wrong times, mostly. They were printed for 1910.'); });
    tap(L, 'left', 'A sea chest', 110, 600, 430, 790, function () { say('A sailor’s chest. The sailor is not included. Probably.'); });
    tap(L, 'left', 'A ship in a bottle', 180, 540, 380, 600, function () { say('The Nottingham Galley, before the rock. I like her better in the bottle.'); });
    tap(L, 'left', 'A brass telescope on a tripod', 520, 500, 780, 780, function () { say('It points out to sea. On a clear night you can see a light where there oughtn’t to be one.'); });
  }

  /* ================= THE ATTIC ================= */
  function attic(L) {
    // 16 Dec (Marie): weirder, creepier, explorable. tools/rooms_art9.py
    skyAt(L, 'front', 330, 200, 494, 364, [22, 20, 34]);
    tap(L, 'front', 'A glass case, locked: Season One', 180, 420, 644, 800, function () { say('The season museum. Season One goes in here when it’s over, in April. Locked till then; I have the only key, and I’ve put it somewhere clever.'); });
    tap(L, 'front', 'A round window', 330, 200, 494, 364, function () { say('The only window up here. The pigeons think it’s theirs.'); });
    tap(L, 'front', 'A stuffed raven on the case', 186, 310, 334, 420, function () { tone(300, .2, 'sawtooth', .02, 200); say(pick('rav', ['Nevermore, says nobody. He was a gift from a Mr. Poe’s admirer. He came stuffed. I checked.', 'His eye follows you. It’s glass. It still follows you.'])); });
    tap(L, 'front', 'A two-headed lamb under a glass dome', 496, 296, 624, 424, function () { say(pick('lamb', ['Born in Vermont in 1858, lived a day. The left head was the clever one.', 'Taxidermy oddities are a weakness of mine. So are lambs. Don’t tell the butcher.'])); });
    tap(L, 'right', 'Three old trunks, and a stack of hatboxes', 40, 460, 300, 800, function () { say(pick('trunk', ['Costumes, mostly. And one trunk nobody has the key to.', 'Labels from Liverpool, Calcutta and Lowell. Somebody in this family travelled, and came back with less than they took.', 'Hatboxes. One of them is heavy. Hats aren’t heavy.'])); });
    tap(L, 'right', 'A tray of mourning jewellery: jet beads, a hairwork brooch', 340, 630, 500, 676, function () { say('Jet from Whitby, and a brooch woven from someone’s hair. I collect them. Every one is somebody who was missed.'); });
    tap(L, 'right', 'A dress form in a mourning dress', 600, 220, 790, 800, function () { say(pick('form', ['It came with the house, like most things up here. It moves when you’re not looking. It’s fine.', 'Full mourning: two years in black crape. I wore it for a week and then took up anatomy instead.'])); });
    tap(L, 'left', 'A classroom skeleton on a stand: Mr. Bones', 60, 100, 280, 800, function (b) {
      b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); for (var k = 0; k < 5; k++) setTimeout(function () { tone(900 + Math.random() * 600, .05, 'square', .02); }, k * 70);
      say(pick('bones', ['Mr. Bones, from the Medical College. Retired. He clatters when the trams go by. There are no trams.', 'Articulated with brass wire. I did his left hand myself; the college did it backwards.', 'Two hundred and six bones. Count them. He’s got two hundred and seven. I don’t know where the extra came from.']));
    });
    tap(L, 'left', 'A mannequin in an enormous dress and an enormous hat', 300, 120, 640, 800, function () { say(pick('lady', ['Aunt Celandine’s afternoon dress, 1885, with the bustle. The hat has a whole ostrich on it, more or less.', 'Nobody puts the hat on. The last person who did started speaking in Celandine’s voice for a week.', 'She faces the window at night. I turn her back every morning.'])); });
    tap(L, 'left', 'A rocking horse', 560, 520, 824, 800, function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); tone(120, .4, 'triangle', .02, 100); say(pick('horse', ['It rocks by itself sometimes. Draughts. Let’s say draughts.', 'Its name is Bucephalus. Nobody rode it. Something does.'])); });
    tap(L, 'back', 'The hatch, down to the landing', 264, 500, 560, 800, function () { creak(); go('land', 'down'); });
    tap(L, 'back', 'A phonograph with a great brass horn, and a crate of 78s', 40, 380, 320, 800, function () {
      // a crackly tango, from her collection of old recordings
      say(pick('phono', ['A tango, on a record from Buenos Aires, 1913. Atticus won’t dance it. The coat stand will.', 'Old recordings are a weakness of mine. Voices that stopped, still going round.']));
      var n = [392, 0, 392, 440, 466, 0, 440, 392, 349, 0, 392, 330, 294, 0, 0, 294, 330, 349, 392, 440, 0, 392, 349, 330];
      n.forEach(function (f, i) { setTimeout(function () { if (f) tone(f, .26, 'triangle', .035); if (i % 4 === 0) tone(f ? f / 2 : 98, .2, 'sine', .03); noise(.05, 2500, .006); }, i * 210); });
    });
    tap(L, 'back', 'Boxes for when the neighbours move in', 590, 520, 790, 800, function () {
      var G = window.PeculiariumGames;
      if (G && G.on('house')) say(pick('nbx', ['The guest room things, a tea set, and Atticus’s coats. Petunia had them brought up when you signed for Keeping House. They come down when the ghosts do.', 'A.N. – coats. He has eleven. They all look the same. He says they don’t.']));
      else say('Boxes marked GUEST ROOM, TEA SET and A.N. – COATS. Things for when the neighbours move in. That’s Keeping House, at the gaming table, if you’d like them to.');
    });
  }

  /* ================= ATTICUS'S TUNNELS ================= */
  // Atticus's workshop under the cellar (11 Dec, from Marie's notes on him): the furnace, the long bench and its retorts, the Charles
  // through the brick at high tide, his father's cane, THE ANIMUS on the wall, the tally, his notes against forgetting, the bricked-up
  // way through to the receiving vault (Ep 8, 27 Dec). All lines are drafts for Marie.
  var ANOTES = ['You are Atticus Nobody. You live here.', 'Petunia is upstairs. She will want to know you are back. Tell her before she finds out.', 'Mind the third stair.', 'Your coat is on the nail. Your hat is on the coat.', 'Do not open the vault before the thaw.', 'If you have forgotten the snuffbox: you sold it. On a Wednesday.', 'Eat something. She will ask.', 'The furnace must not go out.', 'Whatever you found last time, write it down this time.', 'The tide comes in at the hour on the card by the bench. Move the books.', 'Whatever you are looking for, write it down before you go looking.'];
  /* the dark walk (16 Dec, Marie): a short way into the tunnel, in the dark. It bends, and bends, and brings you back out where you
     went in. No light to see by; that comes later, with a lantern (pec-lantern). */
  function darkWalk() {
    var lamp = ls('pec-lantern') === '1', step = 0, h = H();
    var STEPS = lamp ? ['Your lantern makes a small room of light, and the tunnel walks along inside it.', 'Old brick, then older stone. Chalk marks at shoulder height: arrows, and a name you nearly read.', 'The way splits. One side smells of the river. The other smells of lilies. Not tonight.', 'You turn back, and the workshop is right there, closer than it should be.']
                      : ['Ten steps in, the furnace light gives up. You put a hand on the wall. It’s wet, and colder than the air.', 'Your feet find the floor sloping down. Water somewhere, dripping in no rhythm at all.', 'The tunnel bends left. Then left again. Something breathes out, slowly, a long way ahead. Or behind.', 'Left again. A warm glow ahead: the furnace. You’re back where you started, and you never turned round.'];
    var v = el('div', 'rm-dark', h.stage, '<p></p><div class="rm-dark-btns"><button type="button" class="rm-dark-go">Keep going</button><button type="button" class="rm-dark-back">Turn back</button></div>');
    v.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    var p = v.querySelector('p');
    function show() {
      p.textContent = STEPS[step]; p.classList.remove('in'); void p.offsetWidth; p.classList.add('in'); v.style.setProperty('--d', Math.min(1, .86 + step * .05));
      drip(1 + step); if (step === 2) tone(55, 2.4, 'sine', .04, 48);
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
    card('<h2>The linen cupboard</h2><img class="rm-map" alt="Inside the linen cupboard: folded sheets and towels, some odd things tucked among them, and a faint glow at the back" src="' + A + 'linen-open.webp?v=1">' +
      '<p class="rm-hand">Sheets, towels, lavender. And a set of false teeth, a porcelain doll’s arm, a horseshoe, and a box that says do not move these.</p>' +
      '<p><button type="button" class="soc-btn rm-dig">Reach in behind the linen</button></p>');
    var b = document.querySelector('.rm-dig'); if (!b) return;
    b.addEventListener('click', function () {
      tone(110, 2.5, 'sine', .03, 90); setTimeout(function () { tone(165, 2, 'sine', .02, 140); }, 400);
      card('<h2>Behind the linen</h2><p class="rm-hand">Your hand goes past the sheets, past the back of the cupboard, and keeps going. The air on the other side is cold and smells of snow and pine. Somewhere a bell is ringing, very far off.</p>' +
        '<p class="rm-hand">Then the wood is there again, solid, and your fingers are dusty.</p>' +
        '<p>Not yet. The family says the way opens when the planets stand in a row. Great-Aunt Celandine kept the dates in her ephemeris. Someone has circled one.</p>');
    });
  }
  function tunnels(L) {
    var vaultDay = '2026-12-27', day = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
    tap(L, 'front', 'The furnace, glowing', 30, 40, 270, 800, function () { tone(70, 1.2, 'sawtooth', .03, 50); say(pick('furn', ['His furnace. It hasn’t gone out in sixty years. He has, several times.', 'Warm your hands. Not too close; it remembers who it’s burned.', 'He keeps it fed day and night. Something down here needs the heat.'])); });
    tap(L, 'front', 'The tunnel, going on into the dark. Tap to walk in.', 290, 200, 534, 800, function () { darkWalk(); });
    tap(L, 'front', 'A bricked-up arch, the mortar still pale: VAULT, not till the thaw', 556, 150, 806, 800, function (b) {
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      if (day >= vaultDay) say('The receiving vault. In winter the ground was too hard to dig, so the dead waited here for spring. Some of them are still waiting.');
      else say(pick('vlt', ['Bricked up, recently. Behind it, the receiving vault, where the winter dead waited for the thaw. Not until the twenty-seventh.', 'Knock if you like. Don’t wait for an answer. Or do.']));
    });
    tap(L, 'right', 'Retorts and an alembic over a spirit lamp', 100, 370, 370, 545, function () { tone(900, .3, 'sine', .02); setTimeout(function () { tone(700, .3, 'sine', .02); }, 400); say(pick('ret', ['Something distilling, a drop at a time. He says it’s the Animus. It smells of sulphur and the river.', 'Don’t touch the green one. Don’t touch the gold one either. He labels nothing, on purpose.'])); });
    tap(L, 'right', 'The long bench, with leather straps', 60, 545, 764, 800, function () { say(pick('bnch', ['The long bench. The straps are for the work, he says. Some nights the work struggles.', 'Scrubbed, mostly. The stains are older than either of us.'])); });
    tap(L, 'right', 'Bottles in a row', 374, 450, 504, 545, function () { say('Mercury, sulphur, salt, and one he only calls “the fourth”.'); });
    tap(L, 'right', 'A letter on the bench, sealed, addressed to P.', 556, 486, 646, 540, function () { say(day >= vaultDay ? 'His letter to Petunia, about Mrs. Piper. It’s been opened. By her. She read it twice.' : 'His letter to Petunia, sealed, about a medium in Boston. Not to be opened until the twenty-seventh. He wrote that on the back, twice.'); });
    tap(L, 'right', 'Letters, in his hand', 510, 490, 680, 540, function () { say('Letters he never sent. He writes them so the next Atticus will know what this one thought.'); });
    tap(L, 'right', 'A candle', 680, 430, 720, 540, function () { say('Lit. He’s always just stepped out.'); });
    tap(L, 'right', 'Tools on a rail', 140, 220, 680, 330, function () { say('Lock picks, mostly. And a spoon. Ask him about the spoon.'); });
    tap(L, 'back', 'The steps, up to the laboratory', 300, 160, 524, 800, function () { creak(); go('lab', 'up'); });
    tap(L, 'back', 'His father’s cane, leaning by the steps', 532, 440, 620, 800, function () { say('His father’s cane. The initials on the head are worn nearly smooth under his thumb.'); });
    tap(L, 'back', 'THE ANIMUS, chalked on the brick', 40, 190, 290, 440, function () { say('THE ANIMUS. He’s crossed out the soul, memory, the will and the name. Under them, in fresher chalk: “Is this what remains once we’re gone?”'); });
    tap(L, 'back', 'A tally scratched into the brick', 40, 460, 290, 600, function () { say(pick('tally', ['A tally. Every mark is a time he came back. He doesn’t remember most of them; the marks do.', 'Thirty-three. He says thirty-three. The wall says otherwise, but the wall has had a hard life.'])); });
    var nIdx = -1;
    tap(L, 'back', 'Notes he’s pinned up for himself, in case he forgets', 600, 170, 800, 560, function () { nIdx = (nIdx + 1) % ANOTES.length; say('“' + ANOTES[nIdx] + '”'); });
    tap(L, 'left', 'A narrow cot', 70, 600, 470, 790, function () { say('He doesn’t sleep. He lies down to be polite.'); });
    tap(L, 'left', 'A trunk marked A. N.', 656, 670, 814, 800, function () { say('A. N. Atticus Nobody, last of the Nobodys. The trunk is the only thing he hasn’t sold.'); });
    tap(L, 'left', 'His coat rack: the long black coat, the top hat, a red muffler', 496, 64, 676, 810, function () { say(pick('coat', ['His other coat. The hat’s the same hat. He only has the one.', 'Petunia bought him the coat rack. Before that, the coat lived on the floor and the hat lived on the skull.', 'The muffler is red so she can find him in the fog.'])); });
    tap(L, 'left', 'Water dripping from the ceiling', 336, 0, 400, 590, function () { [0, 1, 2].forEach(function (i) { setTimeout(function () { tone(1200 - i * 150, .12, 'sine', .03, 600); }, i * 900); }); say('The Charles comes through the brick at high tide. You can see the line on the walls. Keep your books off the floor.'); });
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
  function lab(L) {
    var f = found(), have = FRAME.filter(function (b) { return f[b[0]]; }), og = organs(), haveW = WORKS.filter(function (w) { return og[w[0]]; });
    // front: the Subject on the slab, the straps over him, the chalkboard tally, the lever
    var body = at(L, 'front', 'rm-body', 262, 196, 562, 680);
    FRAME.forEach(function (b) {
      b[2].forEach(function (i) {
        var p = BONES[i], im = el('img', 'rm-bone' + (f[b[0]] ? ' got' : ''), body); im.src = ST + p[0]; im.alt = '';
        im.style.left = (p[1] / 360 * 100) + '%'; im.style.top = (p[2] / 580 * 100) + '%'; im.style.width = (p[3] / 360 * 100) + '%';
        im.style.transform = 'rotate(' + p[4] + 'deg)' + (p[5] ? ' ' + p[5] : '');
      });
    });
    img(L, 'front', 'lab-straps.png', 262, 140, 562, 770, 'rm-straps');
    tap(L, 'front', 'The Subject, on the slab', 262, 140, 562, 770, function () {
      var miss = FRAME.filter(function (b) { return !f[b[0]]; });
      say(!have.length ? 'Nothing on the slab yet. The frame comes from the specimens: find the keyholes, and the bones come down here.'
        : miss.length ? 'The frame so far: ' + have.length + ' of 10. Still wanted: ' + miss.map(function (b) { return b[1]; }).join(', ') + '.'
        : pick('whole', ['The whole frame. Every bone accounted for. Now he needs the works.', 'A fine skeleton. You found every piece of him.']));
    });
    at(L, 'front', 'rm-chalk', 52, 158, 206, 414, '<b>SUBJECT</b><span>Frame&nbsp;' + have.length + '/10</span><span>Works&nbsp;' + haveW.length + '/12</span><span>Coat&nbsp;–</span><i>' + (have.length === 10 ? 'Frame done.' : 'Bones upstairs.') + '</i>');
    tap(L, 'front', 'A chalkboard: the Subject’s tally', 36, 140, 222, 440, function () { say('My tally. The frame, the works, and a good coat. The coat comes last.'); });
    var lever = img(L, 'front', 'lab-lever.png', 646, 300, 766, 500, 'rm-lever');
    tap(L, 'front', 'A great lever on the electrical panel', 616, 214, 794, 600, function () {
      lever.classList.add('pulled'); zap(); setTimeout(function () { lever.classList.remove('pulled'); }, 900);
      var cur8 = ls('pec-curator') === '1';
      if (have.length === 10 && haveW.length === 12) { reanimate(); return; }
      if (cur8) {
        say('Curator’s privilege: a rehearsal. Nobody else gets one.');
        setTimeout(reanimate, 900); return;
      }
      say(have.length < 10 ? pick('lev1', ['Not with half a frame. Find the rest of his bones first.', 'Sparks, and nothing for them to land in. Bones first.'])
        : pick('lev2', ['A frame, but no works. The organs arrive with the season, a jar at a time.', 'Not yet. He needs a heart, at the very least.']));
    });
    // shackles (16 Dec, Marie): gothic horror, and an adult implication. Suggestive, never explicit.
    img(L, 'front', 'shackle-floor.png', 570, 716, 790, 800, 'rm-shackle');
    img(L, 'front', 'shackle-wall.png', 70, 470, 190, 614, 'rm-shackle');
    tap(L, 'front', 'An iron ring bolted to the floor by the slab, with a chain and an open cuff', 570, 716, 790, 800, function () { noise(.3, 900, .05); say(pick('shk1', ['For the subjects who wake up early. It happens more than the textbooks admit.', 'Bolted through the flagstones into the bedrock. Nothing has ever pulled it out. Things have tried.', 'Science needs its subject to hold still. So, occasionally, does pleasure. The ring doesn’t ask which.'])); });
    tap(L, 'front', 'Cuffs on chains, bolted to the wall', 70, 470, 190, 614, function () { noise(.25, 1100, .04); say(pick('shk2', ['Wrists, by the look of the wear. I keep the hinges oiled.', 'Don’t ask who they were put up for. Ask who asked.'])); });
    tap(L, 'front', 'The operating lamp', 344, 30, 480, 136, function () { say('Gas, not electric. Electric is for the lever.'); });
    // right: the coil, and twelve jars for the works
    var spark = at(L, 'right', 'rm-spark', 60, 120, 310, 300, '<svg viewBox="0 0 250 180"><path d="M125 90 L90 30 L104 34 L70 0 M125 90 L170 40 L160 52 L210 10 M125 90 L40 100 L52 92 L0 110 M125 90 L210 120 L198 112 L250 140"/></svg>');
    tap(L, 'right', 'An induction coil', 70, 180, 300, 800, function () {
      zap(); spark.classList.remove('on'); void spark.offsetWidth; spark.classList.add('on');
      say(pick('coil', ['Don’t. Well. You did. Now your hair’s standing up.', 'Forty thousand volts, give or take. Mostly give.', 'It’s for the lever. And for keeping Atticus out of the cellar.']));
    });
    WORKS.forEach(function (w, i) {
      var shelfY = [260, 430, 600][Math.floor(i / 4)], x = 404 + (i % 4) * 100, got = og[w[0]];
      var j = at(L, 'right', 'rm-jar' + (got ? ' got' : ''), x, shelfY - 96, x + 64, shelfY, '<img alt="" src="' + A + 'lab-jar.png">' + (got && w[2] ? '<img class="rm-organ" alt="" src="' + ST + w[2] + '">' : '') + '<span>' + esc(w[1]) + '</span>');
      tap(L, 'right', 'A specimen jar labelled ' + w[1], x, shelfY - 96, x + 64, shelfY, function () {
        say(got ? 'The ' + w[1].toLowerCase() + '. Yours, safe in spirits.' : w[0] === 'pineal' ? 'Misfiled. Somebody wrote “seat of the s…” on the label and I crossed it out. It arrives last.' : 'Empty. The ' + w[1].toLowerCase() + ' arrives with the season, with one of the episodes.');
      });
    });
    tap(L, 'right', 'A label: the works, keep cool', 470, 110, 710, 148, function () { say('The works: everything that makes a body more than a coat rack. One jar for each, as the season brings them.'); });
    // back: the stairs up, the barrels, the apron
    tap(L, 'back', 'The stairs, up to the hall', 150, 40, 740, 806, function () { creak(); go('hall', 'up'); });
    tap(L, 'back', 'An arched door, chained shut', 36, 420, 236, 800, function (b) {
      if (tunnelsOpen()) { creak(); go('tunnels', 'down'); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); noise(.3, 900, .08);
      say(pick('chain', ['Chained. Atticus keeps his own hours. After the third of January, he says.', 'His door, his chain, his padlock. January, he says. He’s very firm about January.']));
    });
    tap(L, 'back', 'A leather apron on a hook', 744, 246, 824, 566, function () { say('My apron. That stain was there when I bought it, I promise you.'); });
    // left: the workbench
    tap(L, 'left', 'A roll of surgical instruments', 96, 460, 330, 504, function () { tone(2200, .25, 'triangle', .03); say('Scalpels, lancets, a tenaculum. Clean, all of them. Cleaner than you’d think.'); });
    // 16 Dec (Marie): recognisable equipment, the tools on the wall, the ether mask. tools/rooms_art11.py
    tap(L, 'left', 'A rack of surgical instruments on the wall', 90, 248, 720, 384, function () { tone(2400, .2, 'triangle', .02);
      say(pick('rack', ['The amputation saw, a trephine for opening skulls, bone forceps, a catlin knife, a mallet, and a tourniquet. In that order, usually.', 'The trephine. Twist it and it cuts a neat round door in the skull. People have been doing that for seven thousand years, and some of them lived.', 'A good surgeon in 1840 could take a leg off in under a minute. Speed was the only anaesthetic.'])); });
    tap(L, 'left', 'A pewter bleeding bowl on a hook', 724, 270, 830, 340, function () { say('A bleeding bowl, with the lines for measuring ounces. Bleeding never cured anything. I keep it to remind me.'); });
    tap(L, 'left', 'A glass retort over a spirit lamp', 320, 400, 520, 504, function () { tone(500, .6, 'sine', .015, 520); say(pick('ret', ['Something purple, reducing nicely. Don’t breathe in for a bit.', 'The retort: the oldest shape in chemistry. The alchemists drew it as a bird.'])); });
    tap(L, 'left', 'Brass apothecary scales', 460, 400, 580, 504, function () { say('Grains and scruples. Twenty grains to a scruple, and I have very few scruples.'); });
    tap(L, 'left', 'A wire-frame ether mask', 630, 420, 720, 504, function () {
      if (!calm()) { var v = el('div', 'rm-veil', H().stage); setTimeout(function () { v.remove(); }, 3200); }
      say(pick('mask', ['The mask goes over the nose and mouth, the gauze takes the drops, and you count backwards from ten. Nobody gets past six.', 'Morton used a glass globe with a sponge in it. This is kinder. Lie down first.']));
    });
    tap(L, 'left', 'A stone demijohn: Aqua Vitae', 150, 600, 310, 800, function () { say('Water of life. Alcohol, for the specimens and occasionally for me.'); });
    tap(L, 'right', 'A copper alembic on a little furnace', 270, 500, 600, 800, function () { tone(140, 1, 'sine', .02, 120); drip(3);
      say(pick('alem', ['The alembic. Heat in the pot, vapour in the head, drops down the beak. The Pickmans have distilled everything in this house at least once.', 'Rosewater, spirits, and once, something from a chemist’s widow that she said was her husband. It wasn’t. Probably.'])); });
    tap(L, 'left', 'A brown bottle labelled ETHER', 576, 356, 626, 504, function () {
      if (!calm()) { var v = el('div', 'rm-veil', H().stage); setTimeout(function () { v.remove(); }, 3200); }
      say(pick('ether', ['Don’t sniff it! … Well. Sit down a moment.', 'Ether. They first used it for surgery across the river, at the Mass General, in 1846. Before that, they just held you down.']));
    });
    tap(L, 'left', 'A mortar and pestle', 680, 400, 770, 504, function () { say('Ground bone, for the garden. The roses love it.'); });
    tap(L, 'left', 'A shelf of books', 96, 100, 734, 236, function () { say(pick('books', ['Gray’s, Vesalius, Bell on the nerves, and a cookbook. The cookbook is the most dangerous.', 'Somebody’s been at the Vesalius. Pawprints.'])); });
    tap(L, 'left', 'A crate stamped: the Subject, parts to follow', 470, 610, 720, 800, function () {
      say('Parts to follow. They come with the episodes. The first of the works is due with the next one.');
    });
    if (have.length && !ls('pec-rm-bonesnote')) { ls('pec-rm-bonesnote', '1'); setTimeout(function () { say('Look at that. Every specimen you found upstairs is a bone down here. ' + have.length + ' of 10, on the slab.'); }, 4200); }
  }
  function reanimate() {
    if (window.PeculiariumReanimate) { window.PeculiariumReanimate.play(); return; }
    var s = document.createElement('script'); s.src = 'assets/reanimate.js?v=6';
    s.onload = function () { if (window.PeculiariumReanimate) window.PeculiariumReanimate.play(); };
    document.head.appendChild(s);
  }

  // the style sheet for the rooms, alongside the house's
  (function () { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'assets/rooms.css?v=21'; document.head.appendChild(l); })();
  window.PeculiariumRooms = { go: go, out: out, current: function () { return cur; }, keys: keyRing };
})();

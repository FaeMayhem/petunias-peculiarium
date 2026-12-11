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
  var cur = null, bar = null, frame = null;

  /* ---------- sounds (Web Audio, short and quiet) ---------- */
  var ac = null;
  function ctx() { if (calm()) return null; try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; } catch (e) { return null; } }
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
  function chime() { [523, 659, 784, 1047].forEach(function (f, i) { setTimeout(function () { tone(f, 1.6, 'sine', .045); }, i * 420); }); }
  function ring() { for (var i = 0; i < 6; i++) setTimeout(function () { tone(1250, .05, 'square', .02); tone(1500, .05, 'square', .02); }, i * 70); }
  function zap() { noise(.35, 3200, .16); tone(120, .4, 'sawtooth', .04, 60); }
  function creak() { tone(180, .5, 'sawtooth', .015, 110); }

  /* ---------- building a room ---------- */
  function layers() { var h = H(), L = {}; FACES.forEach(function (n) { L[n] = h.layer(n); }); return L; }
  function clear() {
    var h = H(); if (!h) return;
    FACES.forEach(function (n) { var l = h.faces[n].querySelector(':scope > .h-glayer'); if (l) l.innerHTML = ''; });
    if (bar) { bar.remove(); bar = null; } closeFrame();
    h.stage.classList.remove('rm-hall', 'rm-parlor', 'rm-lab');
  }
  function at(L, face, cls, x0, y0, x1, y1, html) { var e = el('div', cls, L[face], html); H().pos(e, x0, y0, x1, y1); return e; }
  function img(L, face, src, x0, y0, x1, y1, cls) { return at(L, face, 'rm-img ' + (cls || ''), x0, y0, x1, y1, '<img alt="" src="' + A + src + '">'); }
  function tap(L, face, label, x0, y0, x1, y1, fn, html) {
    var b = el('button', 'h-hot rm-hot', L[face], html); b.type = 'button'; b.setAttribute('aria-label', label); H().pos(b, x0, y0, x1, y1);
    b.addEventListener('click', function (e) { e.stopPropagation(); fn(b, e); }); return b;
  }
  var NAMES = { hall: 'The hall', parlor: 'The séance parlor', lab: 'The laboratory', out: 'Outside, on the steps', land: 'The landing', music: 'The music room', map: 'The map room', attic: 'The attic', tunnels: 'Atticus’s tunnels', kitchen: 'The kitchen', bath: 'The bathroom' };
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
    ['front', 'right', 'back', 'left'].forEach(function (n) { L[n].innerHTML = '<img class="h-gwall" alt="" src="' + A + name + '-' + n + '.png?v=9">'; });
    // floor and ceiling in 64 tiles, like the house's own: a browser drops a whole flat surface that crosses the eye
    ['floor', 'ceiling'].forEach(function (n) {
      for (var i = 0; i < 64; i++) { var t = el('span', 'h-tile', L[n]), cx = i % 8, cy = Math.floor(i / 8);
        t.style.left = (cx * 100 / 8) + '%'; t.style.top = (cy * 100 / 8) + '%';
        t.style.backgroundImage = 'url(' + A + name + '-' + n + '.png?v=9)'; t.style.backgroundPosition = (cx / 7 * 100) + '% ' + (cy / 7 * 100) + '%'; }
    });
    h.stage.classList.add('rm-' + name); h.guest(true); cur = name;
    bar = el('div', 'soc-gbar rm-bar', h.stage, '<span class="soc-r-plate">' + esc(NAMES[name]) + '</span><button type="button" class="soc-btn rm-study">Back to the study</button>');
    bar.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    bar.querySelector('.rm-study').addEventListener('click', function () { out(); });
    ({ hall: hall, parlor: parlor, lab: lab, out: outside, land: landing, music: music, map: maps, attic: attic, tunnels: tunnels, kitchen: kitchen, bath: bath })[name](L);
    var k = 'pec-rm-seen-' + name; if (!ls(k)) { ls(k, '1'); setTimeout(function () { say(FIRST[name]); }, 900); }
  }
  var FIRST = {
    hall: 'The hall. Wipe your feet. The parlor’s on your left, the cellar’s under the stairs, and the cups are behind you.',
    parlor: 'The parlor. Sit, if you like. Atticus will want to use the board; let him.',
    lab: 'Mind the step. This is where the work gets done. The Subject is on the slab, as far as he’s got.',
    out: 'Fresh air. Don’t get used to it. That’s us behind you: Pickman House, rooms to let.',
    land: 'The landing. The study, your room, the stairs. The red door is Penelope’s. She isn’t here yet.',
    music: 'The music room. Atticus plays the piano. Nobody asked him to.',
    map: 'The map room. The season’s route, pinned as we go.',
    attic: 'The attic. Where seasons go when they’re over. Mind your head on the beams.',
    tunnels: 'His tunnels. He’ll pretend he doesn’t mind you being here.',
    kitchen: 'The kitchen. Warmest room in the house. Vesalius knows it; that’s him on the range.',
    bath: 'The bathroom. Hot water, if the geyser’s in a good mood. Read rule one again.'
  };
  function out(quiet) {
    var h = H(); if (!h || !cur) return;
    clear(); cur = null;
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

  /* ================= THE HALL ================= */
  var RULES = ['No specimens in the bathtub.', 'Rent is due Fridays, in coin or in curiosities.', 'Do not feed the cat after midnight. He will tell you he hasn’t eaten. He has.',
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
      if (So && So.hasRoom && So.hasRoom()) { creak(); go('lab', 'cellar'); return; }
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say('Locked. The cellar is for members of the Society.');
    });
    at(L, 'back', 'rm-gas', 250, 140, 350, 260);
    // left: the parlor doors, the clock, the telephone
    tap(L, 'left', 'The parlor doors', 266, 160, 558, 800, function () { creak(); go('parlor', 'door'); });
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
    [[234, 462], [582, 478]].forEach(function (c) { at(L, 'front', 'rm-candle', c[0] - 30, c[1] - 40, c[0] + 30, c[1] + 10); });
    tap(L, 'front', 'The spirit board on the table. Tap to sit down.', 200, 470, 624, 610, function () { openFrame('seance.html?embed=1', 'The séance table'); });
    tap(L, 'front', 'A chair, pulled up to the table', 96, 370, 206, 780, function () { say('Atticus’s chair. He sits on the edge of it.'); });
    tap(L, 'front', 'A chair, pulled up to the table', 618, 370, 728, 780, function () { say('Mine. The cushion’s flat on one side; I lean toward the board.'); });
    // right: the veiled portrait, the necrophone
    tap(L, 'right', 'A portrait under a black veil', 70, 120, 310, 470, function () { say(pick('veil', ['Leave the veil where it is.', 'Family. We don’t talk about her in the parlor. She can hear the parlor.', 'Not yet.'])); });
    tap(L, 'right', 'The necrophone: a cabinet with a brass horn. Tap to listen.', 500, 360, 740, 780, function () { openFrame('seance.html?embed=1#messages', 'The séance table'); });
    // back: the door to the hall, the drapes, the crystal ball
    tap(L, 'back', 'The door, back to the hall', 316, 166, 508, 780, function () { creak(); go('hall', 'door'); });
    tap(L, 'back', 'Heavy drapes, drawn', 566, 96, 808, 760, function () { say(pick('drape', ['Keep them shut. The neighbours talk, and so does the moon.', 'There’s a window behind there. I don’t recommend it.'])); });
    img(L, 'back', 'parlor-ball.png', 116, 470, 206, 570, 'rm-ball');
    tap(L, 'back', 'A crystal ball on a small table', 108, 460, 214, 580, function (b) {
      var bl = L.back.querySelector('.rm-ball'); bl.classList.remove('swirl'); void bl.offsetWidth; bl.classList.add('swirl');
      say(pick('ball', ['Fog. Then a ship. Then fog again. It’s been showing me that ship all week.', 'I see… a listener. In bed, when they ought to be asleep.', 'It’s a paperweight, mostly.']));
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
    tap(L, 'front', 'A gas lamp at the kerb', 600, 200, 700, 800, function () { say(pick('lamp', ['The lamplighter comes at dusk. He doesn’t look at our house.', 'Gas. It hisses if you stand close.'])); });
    tap(L, 'front', 'The houses across the street', 0, 200, 600, 640, function () { say(pick('across', ['The neighbours. They keep their curtains open and their opinions shut, mostly.', 'Number 14 had a lodger who left in a hurry. We bought his furniture.'])); });
    tap(L, 'right', 'Iron railings, and the street going on', 0, 300, 824, 660, function () { say('Down that way: the Common, the river, the Medical College. Most of the season is within a long walk.'); });
    tap(L, 'left', 'Iron railings, and the street going on', 0, 300, 824, 660, function () { say('Up that way: the hill, the old burying ground, and the harbour beyond.'); });
  }

  /* ================= THE LANDING ================= */
  function landing(L) {
    var So = window.PeculiariumSociety, me = So && So.member && So.member();
    skyAt(L, 'left', 470, 120, 760, 520, [16, 12, 16]);
    tap(L, 'front', 'The bathroom door', 610, 160, 790, 800, function () { creak(); go('bath', 'door'); });
    tap(L, 'front', 'The study door', 296, 178, 528, 800, function () { creak(); fade('Into the study…', function () { out(); }); });
    var card = at(L, 'right', 'soc-namecard rm-namecard', 140, 158, 230, 188); card.textContent = (me && me.name) || '';
    tap(L, 'right', 'Your door', 80, 200, 290, 800, function () {
      if (So && So.hasRoom && So.hasRoom()) { creak(); fade('Your room…', function () { out(true); So.enterRoom(); }); }
      else say('Somebody else’s room. Knock first, or better yet, don’t.');
    });
    tap(L, 'right', 'Another lodger’s door', 520, 200, 730, 800, function () { say(pick('lodger', ['A lodger’s room. Do not disturb, says the card. Somebody is snoring.', 'It’s the room for the next one of you. It’s being aired.'])); });
    tap(L, 'right', 'A gas lamp', 340, 60, 420, 180, function () { say('Turned low. The landing doesn’t need to be bright. It needs to be a landing.'); });
    tap(L, 'back', 'The stairs, down to the hall', 40, 300, 500, 820, function () { creak(); go('hall', 'stairs'); });
    tap(L, 'back', 'A steep stair up to the attic', 560, 0, 780, 820, function () { creak(); go('attic', 'stairs'); });
    tap(L, 'left', 'A red door, with a press card tucked in the frame', 120, 200, 330, 800, function (b) {
      b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600);
      say(pick('penny', ['Penelope’s. Locked. She hasn’t arrived, but her press card has; that’s Penelope all over.', 'Not yet. When she comes, she’ll want the room with the best view of everybody else’s business. This is it.']));
    });
    tap(L, 'left', 'A window seat', 450, 120, 780, 600, function () { say(pick('seat', ['A good place to sit and watch the street. Vesalius thinks so too.', 'The cushion’s warm. Something was just sitting here.'])); });
  }

  /* ================= THE KITCHEN (through the baize door) ================= */
  function bostonHour() { return +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date()); }
  function kitchen(L) {
    skyAt(L, 'back', 410, 90, 740, 420, [24, 14, 10]);
    tap(L, 'front', 'A sampler: Bless this house, and whatever is in it', 250, 120, 430, 300, function () { say('I stitched it the winter I took the house. The second line took longer than the first.'); });
    tap(L, 'front', 'The kitchen clock', 510, 150, 610, 250, function () { say('Kitchen time runs five minutes fast, so supper is never late. It has never once been on time.'); });
    tap(L, 'front', 'The kitchen range', 160, 470, 680, 800, function () { say(pick('rng', ['Coal range. Black-leaded every Saturday. It eats more than the lodgers.', 'The left oven bakes bread. The right oven is for other things, at low heat, for a long time.'])); });
    tap(L, 'front', 'Copper pans', 150, 400, 680, 470, function () { tone(880, .8, 'triangle', .03); say('Copper. You can see your face in them. Don’t look too long; sometimes it isn’t your face.'); });
    tap(L, 'front', 'The kettle on the range', 360, 340, 540, 466, function () {
      tone(1400, 1.6, 'sine', .03, 1900);
      say(pick('ktl', ['It’s always nearly boiling. Take a cup up to your room; there’s a stove up there now.', 'Tea’s in the pantry cabinet in your room. This kettle is for emergencies, and for the cat.']));
    });
    tap(L, 'front', 'Vesalius, the cat, asleep on the warm end of the range', 556, 380, 694, 482, function () {
      tone(70, .9, 'sawtooth', .02, 60);
      var hr = bostonHour();
      if (hr < 6) say(pick('catn', ['He says he hasn’t eaten. It’s after midnight. He has. Rule three.', 'Don’t. He’s had two suppers and a moth.']));
      else say(pick('cat', ['Vesalius. Named for the anatomist. He has opinions about bones too, mostly that they’re for him.', 'He purrs like a coffin lid sliding. Lovely, if you know the sound.', 'Asleep. Or listening. With him it’s the same thing.']));
    });
    tap(L, 'right', 'The dresser, with the good china', 200, 60, 640, 800, function () { say(pick('chn', ['The willow pattern. The two birds on it were lovers once. Everybody in this house was something once.', 'Count the cups. There’s always one more than yesterday.'])); });
    tap(L, 'right', 'The bread crock', 680, 640, 790, 800, function () { say('Bread from the baker on Charles Street. Day-old, because day-old is cheaper and nobody here is fussy.'); });
    tap(L, 'back', 'The baize door, back to the hall', 60, 150, 260, 800, function () { creak(); go('hall', 'door'); });
    tap(L, 'back', 'The stone sink and the pump', 380, 430, 770, 800, function () { [0, 1, 2].forEach(function (i) { setTimeout(function () { tone(220 - i * 30, .25, 'sine', .04, 120); }, i * 280); }); say('Hand pump. Three good pulls and it coughs up water, cold as a cellar.'); });
    tap(L, 'left', 'The kitchen table, with bread and a cleaver', 60, 460, 520, 800, function () { say(pick('tbl', ['Scrubbed with sand every morning. It has seen bread, and it has seen other things. Mostly bread.', 'Leave the cleaver where it is. It has a place, and it likes it.'])); });
    tap(L, 'left', 'Herbs drying, and a ham', 60, 60, 520, 310, function () { say('Sage, thyme, rosemary, rue. The ham is a ham. I checked.'); });
    tap(L, 'left', 'The icebox', 590, 230, 780, 800, function () { say(pick('ice', ['The ice man comes Tuesdays. Nothing in here is a specimen. Nothing on the top shelf, anyway.', 'Milk, butter, and a jar I don’t remember labelling. Shut it.'])); });
  }

  /* ================= THE BATHROOM (off the landing) ================= */
  function bath(L) {
    skyAt(L, 'left', 380, 130, 520, 330, [10, 8, 10]);
    tap(L, 'front', 'A claw-foot tub', 110, 500, 720, 810, function () { say(pick('tub', ['Cast iron. It takes an hour to fill and a whole evening to get out of.', 'The feet are lion’s feet. At night they shift a little. Not much.'])); });
    tap(L, 'front', 'A specimen jar, standing in the bathtub', 320, 366, 480, 520, function () { say(pick('jar', ['Rule one: no specimens in the bathtub. Who did this? … Fine. It was me.', 'It needed a soak. Don’t look at me like that.', 'I’ll move it after. After what? After.'])); });
    tap(L, 'right', 'The mirror over the washstand', 280, 120, 560, 380, function () {
      var f = at(L, 'right', 'rm-fog', 296, 136, 544, 364, '<span>' + esc(pick('fog', ['hello', 'behind you', 'not yet', 'P. P.'])) + '</span>');
      requestAnimationFrame(function () { f.classList.add('on'); });
      setTimeout(function () { f.classList.remove('on'); setTimeout(function () { f.remove(); }, 1600); }, 3600);
      say('The steam writes on it sometimes. Nobody’s run a bath.');
    });
    tap(L, 'right', 'A washstand, basin and jug', 250, 380, 590, 800, function () { say('Cold water in the jug. Hot water from the geyser, if you’re brave.'); });
    tap(L, 'right', 'Towels on a brass rail', 640, 290, 800, 520, function () { say('The red one’s Atticus’s. He doesn’t use it. He doesn’t need to dry off. Don’t ask.'); });
    tap(L, 'right', 'A shelf: soap, a razor, a little brown bottle', 40, 390, 200, 470, function () { say('Carbolic soap, a cutthroat razor, and laudanum. A Victorian bathroom in three objects.'); });
    tap(L, 'back', 'The door, back to the landing', 300, 160, 524, 800, function () { creak(); go('land', 'door'); });
    tap(L, 'back', 'A dressing gown on a hook', 540, 240, 700, 700, function () { say('Mine. Silk, from a widow who no longer needed it. She insisted.'); });
    tap(L, 'back', 'The linen basket', 90, 600, 200, 800, function () { say('Sheets. Clean ones. The clean ones go on the bottom.'); });
    tap(L, 'left', 'The water closet, with a pull chain', 90, 120, 290, 800, function () { tone(140, 1.4, 'sawtooth', .02, 60); setTimeout(function () { tone(300, 1.2, 'sine', .02, 500); }, 300); say(pick('wc', ['Pull the chain and stand back. The pipes have a lot to say.', 'Mr. Crapper’s patent. The house is very modern, in places.'])); });
    tap(L, 'left', 'A copper gas geyser: light with caution', 600, 40, 780, 600, function () { tone(90, .6, 'sawtooth', .03, 50); say(pick('gey', ['Whoomp. Hot water in ten minutes, eyebrows in a fortnight.', 'Light with caution, it says. The last lodger read it afterwards.'])); });
    tap(L, 'left', 'A small window', 380, 130, 520, 330, function () { say('Frosted, so the neighbours can’t see in. They try.'); });
  }

  /* ================= THE MUSIC ROOM ================= */
  var themeAudio = null;
  function music(L) {
    tap(L, 'front', 'An upright piano', 170, 330, 654, 800, function () {
      [440, 523, 659, 622, 523, 440, 415, 440].forEach(function (f, i) { setTimeout(function () { tone(f, .9, 'triangle', .05); }, i * 260); });
      say(pick('piano', ['Atticus taught himself. It shows.', 'Middle C sticks. Something is lodged in it. We don’t look.', 'Out of tune, and proud of it.']));
    });
    tap(L, 'front', 'Sheet music on the piano', 330, 280, 494, 330, function () { say('“Rocked in the Cradle of the Deep.” Atticus sings the low part, very low, very badly.'); });
    tap(L, 'right', 'A gramophone on the record cabinet. Tap to play the theme.', 300, 110, 620, 480, function () {
      if (themeAudio && !themeAudio.paused) { themeAudio.pause(); say('There. Silence. It has its own tune.'); return; }
      themeAudio = themeAudio || new Audio('assets/audio/theme-soft.mp3'); themeAudio.volume = .6; themeAudio.currentTime = 0; themeAudio.play().catch(function () {});
      say('The theme. Wind it up, put the needle down, and stand back.');
    });
    tap(L, 'right', 'The record cabinet', 270, 480, 590, 800, function () { openFrame('music.html?embed=1', 'The record cabinet'); });
    tap(L, 'back', 'The door, back to the hall', 300, 170, 524, 800, function () { stopTheme(); creak(); go('hall', 'door'); });
    tap(L, 'back', 'A harp in the corner', 640, 240, 800, 800, function () { [262, 330, 392, 523, 659, 784, 1047].forEach(function (f, i) { setTimeout(function () { tone(f, 1.2, 'sine', .04); }, i * 70); }); say('Nobody plays it. It plays itself, on damp nights.'); });
    tap(L, 'left', 'Three portraits of composers', 80, 140, 690, 360, function () { say(pick('comp', ['Composers, all three. Well. Two composers and one who decomposed.', 'The one in the middle doesn’t take requests.'])); });
    tap(L, 'left', 'A music stand', 630, 380, 770, 780, function () { say('A song Marie hums. I wrote it down. Don’t tell her.'); });
    tap(L, 'left', 'A fiddle case', 100, 640, 400, 720, function () { say('Not a fiddle. Never ask what’s in a fiddle case in this house.'); });
  }
  function stopTheme() { if (themeAudio) { themeAudio.pause(); } }
  window.addEventListener('pec-house-leave', stopTheme);

  /* ================= THE MAP ROOM ================= */
  // Pins and souvenirs appear on episode release days (Boston time).
  var PINS = [['2026-11-01', 470, 330, 'Boston', 'Boston. Most of the season so far happened within a long walk of the Common: the Pickwick Club, the Medical College, the Ether Dome.'],
    ['2026-12-13', 500, 136, 'Boon Island', 'Boon Island, off York, Maine. December 1710. Fourteen men on a rock. You know the rest, or you will.']];
  function maps(L) {
    var day = bostonDay();
    PINS.forEach(function (p) {
      if (day < p[0]) return;
      var pin = at(L, 'front', 'rm-pin', p[1] - 10, p[2] - 22, p[1] + 10, p[2] + 2);
      tap(L, 'front', 'A pin on the map: ' + p[3], p[1] - 22, p[2] - 30, p[1] + 22, p[2] + 10, function () { say(p[4]); });
    });
    tap(L, 'front', 'A great chart of New England', 60, 60, 764, 512, function () { say('The season’s route. A pin goes in for every place we’ve been. It fills in as the episodes come out.'); });
    var shelf = [];
    if (day >= '2026-12-13') shelf.push(['A wedge of cheese, under a cloth', '<svg viewBox="0 0 60 40"><path d="M4 34 L56 34 L56 20 Z" fill="#e8c860" stroke="#8a6a20" stroke-width="2"/><circle cx="40" cy="28" r="3" fill="#c8a040"/><circle cx="48" cy="24" r="2" fill="#c8a040"/></svg>', 'From Boon Island. Don’t eat it. Really, don’t.']);
    shelf.forEach(function (it, i) {
      var x = 400 + i * 110; var e = at(L, 'right', 'rm-souvenir', x, 180, x + 90, 240, it[1]);
      tap(L, 'right', it[0], x, 170, x + 90, 244, function () { say(it[2]); });
    });
    tap(L, 'right', 'The souvenir shelves', 360, 240, 780, 420, function () { say(shelf.length ? 'Something from every stop. More to come.' : 'Empty, for now. Something comes home from every stop.'); });
    tap(L, 'right', 'A globe', 76, 406, 284, 800, function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); say(pick('globe', ['It spins. It always stops at Boston. I’ve stopped asking why.', 'Somebody has drawn a small skull on Massachusetts.'])); });
    tap(L, 'back', 'The door, back to the hall', 300, 170, 524, 800, function () { creak(); go('hall', 'door'); });
    tap(L, 'back', 'Tide tables, framed', 600, 160, 780, 420, function () { say('High water at the wrong times, mostly. They were printed for 1910.'); });
    tap(L, 'left', 'A sea chest', 110, 600, 430, 790, function () { say('A sailor’s chest. The sailor is not included. Probably.'); });
    tap(L, 'left', 'A ship in a bottle', 180, 540, 380, 600, function () { say('The Nottingham Galley, before the rock. I like her better in the bottle.'); });
    tap(L, 'left', 'A brass telescope on a tripod', 520, 500, 780, 780, function () { say('It points out to sea. On a clear night you can see a light where there oughtn’t to be one.'); });
  }

  /* ================= THE ATTIC ================= */
  function attic(L) {
    skyAt(L, 'front', 330, 200, 494, 364, [22, 20, 34]);
    tap(L, 'front', 'A glass case, locked: Season One', 180, 420, 644, 800, function () { say('The season museum. Season One goes in here when it’s over, in April. Locked till then; I have the only key, and I’m not telling.'); });
    tap(L, 'front', 'A round window', 330, 200, 494, 364, function () { say('The only window up here. The pigeons think it’s theirs.'); });
    tap(L, 'right', 'Three old trunks', 60, 500, 600, 800, function () { say(pick('trunk', ['Costumes, mostly. And one trunk nobody has the key to.', 'Labels from Liverpool, Calcutta and Lowell. Busy trunk.'])); });
    tap(L, 'right', 'A dress form in a mourning dress', 610, 220, 790, 800, function () { say('It came with the house, like most things up here. It moves when you’re not looking. It’s fine.'); });
    tap(L, 'back', 'The hatch, down to the landing', 300, 540, 524, 800, function () { creak(); go('land', 'down'); });
    tap(L, 'left', 'Picture frames, leaning', 60, 480, 520, 790, function () { say('Empty frames. The pictures got out.'); });
    tap(L, 'left', 'A rocking horse', 520, 460, 780, 720, function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); say('It rocks by itself sometimes. Draughts. Let’s say draughts.'); });
  }

  /* ================= ATTICUS'S TUNNELS ================= */
  function tunnels(L) {
    tap(L, 'front', 'The tunnel, going on into the dark', 200, 200, 624, 760, function () { say(pick('tun', ['It goes under the street. Atticus says it comes out somewhere old. He won’t say where.', 'Don’t follow the green light. He means that, and so do I.'])); });
    tap(L, 'right', 'Atticus’s workbench, covered in letters', 110, 440, 720, 800, function () { say('His letters. To whom, he won’t say. The ink’s still wet on one.'); });
    tap(L, 'right', 'Tools hanging over the bench', 160, 220, 680, 340, function () { say('Lock picks, mostly. And a spoon. Ask him about the spoon.'); });
    tap(L, 'back', 'The steps, up to the laboratory', 300, 160, 524, 800, function () { creak(); go('lab', 'up'); });
    tap(L, 'left', 'A narrow cot', 70, 600, 470, 790, function () { say('He doesn’t sleep. He lies down to be polite.'); });
    tap(L, 'left', 'A trunk marked A. N.', 520, 640, 760, 790, function () { say('A. N. Atticus Nobody. The trunk is the only thing he’s ever signed for.'); });
    tap(L, 'left', 'A coat and top hat on a nail', 580, 180, 720, 560, function () { say('His other coat. The hat’s the same hat. He only has the one.'); });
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
    tap(L, 'left', 'A roll of surgical instruments', 106, 440, 336, 504, function () { tone(2200, .25, 'triangle', .03); say('Scalpels, lancets, a tenaculum. Clean, all of them. Cleaner than you’d think.'); });
    tap(L, 'left', 'A bone saw', 356, 470, 544, 510, function () { say('The saw. Don’t look at it like that; it’s a tool, like a spoon.'); });
    tap(L, 'left', 'A brown bottle labelled ETHER', 576, 376, 636, 504, function () {
      if (!calm()) { var v = el('div', 'rm-veil', H().stage); setTimeout(function () { v.remove(); }, 3200); }
      say(pick('ether', ['Don’t sniff it! … Well. Sit down a moment.', 'Ether. They first used it for surgery across the river, at the Mass General, in 1846. Before that, they just held you down.']));
    });
    tap(L, 'left', 'A mortar and pestle', 656, 420, 736, 504, function () { say('Ground bone, for the garden. The roses love it.'); });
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
  (function () { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'assets/rooms.css?v=3'; document.head.appendChild(l); })();
  window.PeculiariumRooms = { go: go, out: out, current: function () { return cur; } };
})();

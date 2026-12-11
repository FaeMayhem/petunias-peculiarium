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
  var NAMES = { hall: 'The hall', parlor: 'The séance parlor', lab: 'The laboratory' };
  function fade(caption, then) {
    var f = el('div', 'rm-fade', document.body, '<p>' + esc(caption) + '</p>');
    requestAnimationFrame(function () { f.classList.add('on'); });
    setTimeout(function () { then(); f.classList.remove('on'); setTimeout(function () { f.remove(); }, 600); }, calm() ? 60 : 650);
  }
  function go(name, how) {
    var h = H(); if (!h) return;
    var So = window.PeculiariumSociety; if (So && So.inRoom && So.inRoom()) So.closeRoom();
    var cap = how === 'stairs' ? (name === 'hall' ? 'Down the stairs…' : 'Up the stairs…') : how === 'cellar' ? 'Down to the cellar…' : how === 'up' ? 'Up from the cellar…' : how === 'door' ? 'Through the door…' : NAMES[name];
    fade(cap, function () { build(name); });
  }
  function build(name) {
    var h = H(); clear(); var L = layers();
    ['front', 'right', 'back', 'left'].forEach(function (n) { L[n].innerHTML = '<img class="h-gwall" alt="" src="' + A + name + '-' + n + '.png?v=4">'; });
    // floor and ceiling in 64 tiles, like the house's own: a browser drops a whole flat surface that crosses the eye
    ['floor', 'ceiling'].forEach(function (n) {
      for (var i = 0; i < 64; i++) { var t = el('span', 'h-tile', L[n]), cx = i % 8, cy = Math.floor(i / 8);
        t.style.left = (cx * 100 / 8) + '%'; t.style.top = (cy * 100 / 8) + '%';
        t.style.backgroundImage = 'url(' + A + name + '-' + n + '.png?v=4)'; t.style.backgroundPosition = (cx / 7 * 100) + '% ' + (cy / 7 * 100) + '%'; }
    });
    h.stage.classList.add('rm-' + name); h.guest(true); cur = name;
    bar = el('div', 'soc-gbar rm-bar', h.stage, '<span class="soc-r-plate">' + esc(NAMES[name]) + '</span><button type="button" class="soc-btn rm-study">Back to the study</button>');
    bar.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    bar.querySelector('.rm-study').addEventListener('click', function () { out(); });
    ({ hall: hall, parlor: parlor, lab: lab })[name](L);
    var k = 'pec-rm-seen-' + name; if (!ls(k)) { ls(k, '1'); setTimeout(function () { say(FIRST[name]); }, 900); }
  }
  var FIRST = {
    hall: 'The hall. Wipe your feet. The parlor’s on your left, the cellar’s under the stairs, and the cups are behind you.',
    parlor: 'The parlor. Sit, if you like. Atticus will want to use the board; let him.',
    lab: 'Mind the step. This is where the work gets done. The Subject is on the slab, as far as he’s got.'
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
    tap(L, 'front', 'The front door, to the street', 300, 160, 524, 800, function () { say(pick('fdoor', ['That’s the street. Not tonight; it’s raining somewhere out there, I can feel it.', 'Bolted. The lodgers come and go by the side door, and so do the bodies.', 'The knocker’s been muffled. We don’t encourage callers.'])); });
    tap(L, 'front', 'A hall tree with a black coat and a tall hat', 60, 140, 200, 640, function () { say(pick('coat', ['My second-best coat. The best one is at the cleaner’s, for reasons.', 'Don’t touch the hat. There’s a hatpin in it, and the hatpin has opinions.'])); });
    tap(L, 'front', 'An umbrella stand', 612, 500, 700, 800, function () { say('Three umbrellas, a cane, and something that isn’t either. Leave that one.'); });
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
    tap(L, 'right', 'A barometer', 116, 196, 200, 504, function (b) { b.classList.remove('tapped'); void b.offsetWidth; b.classList.add('tapped'); say(pick('baro', ['It says Change. It has said Change since 1871.', 'Falling. Something’s coming in off the harbour.'])); });
    tap(L, 'right', 'The visitors’ book, open on its stand', 664, 530, 800, 610, function () {
      var names = cups.map(function (c) { return c.label; });
      card('<h2>The visitors’ book</h2><p class="rm-hand">' + (names.length ? 'Signed in this season:</p><ul class="rm-book">' + names.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>' : 'No names yet. The ink’s fresh.</p>') +
        '<p class="rm-small">Members whose cups are on the shelf are listed here, the way they chose to be shown. Private cups stay private.</p>');
    });
    // back: the stairs up, and the cellar door under them
    tap(L, 'back', 'The stairs, up to the landing', 60, 60, 560, 800, function () { creak(); stairsUp(); });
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
    img(L, 'left', 'hall-phone.png', 104, 410, 174, 560);
    tap(L, 'left', 'A candlestick telephone', 96, 400, 184, 566, function () {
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
    tap(L, 'right', 'The necrophone: a cabinet with a great brass horn. Tap to listen.', 440, 100, 790, 772, function () { openFrame('seance.html?embed=1#messages', 'The séance table'); });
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
    tap(L, 'back', 'Two barrels', 36, 596, 246, 806, function () { say(pick('barrel', ['Brine. For the cucumbers. Mostly the cucumbers.', 'Don’t lift the lid on that one.'])); });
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
  (function () { var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'assets/rooms.css?v=1'; document.head.appendChild(l); })();
  window.PeculiariumRooms = { go: go, out: out, current: function () { return cur; } };
})();

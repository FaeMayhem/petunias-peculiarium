/* Petunia's study, walk-in version (home page only).
   A brass key hangs on the wall of the header study. Tap it and you are pulled into the study:
   the page falls away and the study becomes a room you stand in and turn around in
   (drag/swipe, arrow keys, or by turning the phone). Behind you is a door; to the sides, a fireplace and a
   bookcase, still under dust sheets. The real study (with all its taps) is the front wall.
   Step out with the key tag, Esc, or the phone's back button. Art: assets/house/*.png (tools/house_art.py).
   Preview: ?house=1 opens the key's hint swing at once. */
(function () {
  var A = 'assets/house/', SW = 824, SH = 820;
  var html = document.documentElement;
  function calm() { return html.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  // what has been unveiled depends on the date in Boston (episode release days). Preview: ?house-day=YYYY-MM-DD
  function bostonDay() {
    var m = /[?&]house-day=(\d{4}-\d{2}-\d{2})/.exec(location.search); if (m) return m[1];
    try { return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date()); } catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  var DAY = bostonDay();
  var IS_CURATOR = false; try { IS_CURATOR = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
  var FIRE_OPEN = DAY >= '2026-12-13';          // Ep 6, Boon Appétit: the fireplace sheet comes off
  try { if (IS_CURATOR && localStorage.getItem('pec-cur-fire') === '1') FIRE_OPEN = true; } catch (e) {}   // Marie may take it off early, for herself only (11 Dec)
  var link = document.createElement('link'); link.rel = 'stylesheet'; link.href = 'assets/house.css?v=35'; document.head.appendChild(link);

  function start() {
    var study = document.querySelector('header.site .study');
    if (!study) return setTimeout(start, 200);
    if (study.querySelector('.st-key')) return;

    /* ---------- the key on the wall (under the mourning wreath) ---------- */
    var key = document.createElement('button'); key.type = 'button'; key.className = 'st st-key';
    key.setAttribute('aria-label', 'A brass key on a hook. Tap to step into the study.');
    var ki = document.createElement('img'); ki.src = A + 'key.png?v=3d1'; ki.alt = ''; ki.draggable = false; key.appendChild(ki);
    key.style.left = ((40 - 26) / SW * 100) + '%'; key.style.bottom = ((SH - 452) / SH * 100) + '%'; key.style.width = (52 / SW * 100) + '%';
    // a little paper tag on the key, in Petunia's hand
    var tag = document.createElement('span'); tag.className = 'st-key-tag'; tag.setAttribute('aria-hidden', 'true'); tag.textContent = 'Come in'; key.appendChild(tag);
    study.appendChild(key);
    // a glint now and then, and one swing on a first visit so people notice it
    // until someone has stepped in once, the key keeps catching the eye: a swing every so often, and a
    // glint when a cursor wanders near it. No words; the key does the asking.
    function glint() { if (calm() || key.classList.contains('glint')) return; key.classList.add('glint'); setTimeout(function () { key.classList.remove('glint'); }, 1300); }
    function swing() { if (calm() || document.body.classList.contains('in-house')) return; key.classList.remove('swing'); void key.offsetWidth; key.classList.add('swing'); setTimeout(function () { key.classList.remove('swing'); }, 2400); }
    var unseen = function () { return !store('pec-house-seen') || /[?&]house=1/.test(location.search); };
    setInterval(function () { if (!document.body.classList.contains('in-house') && Math.random() < (unseen() ? .8 : .5)) glint(); }, 9000);
    // the ghost in the jar wants out too: it drifts to the side of the jar nearest the key, presses a little
    // arm against the glass toward it, and the key swings as if it felt that.
    var jar = study.querySelector('.medallion'), jarOpen = jar && jar.getAttribute('src'), reachBox, reachImg, R;
    if (jar && /jar-medallion\.png/.test(jarOpen) && jar.parentNode) {
      R = { empty: jarOpen.replace('jar-medallion.png', 'jar-medallion-empty.png'), alone: jarOpen.replace('jar-medallion.png', 'jar-ghost-alone.png'), reach: jarOpen.replace('jar-medallion.png', 'jar-ghost-reach.png') };
      [R.empty, R.alone, R.reach].forEach(function (u) { new Image().src = u; });
      reachBox = document.createElement('span'); reachBox.className = 'jar-reach'; reachBox.setAttribute('aria-hidden', 'true');
      reachImg = document.createElement('img'); reachImg.alt = ''; reachImg.draggable = false; reachBox.appendChild(reachImg);
      jar.parentNode.appendChild(reachBox);
    }
    function reach() {
      if (!reachBox || calm() || document.hidden || document.body.classList.contains('in-house') || jar.classList.contains('reaching')) return false;
      jar.classList.add('reaching'); reachImg.src = R.alone; jar.src = R.empty; reachBox.classList.add('on');
      setTimeout(function () { reachImg.src = R.reach; swing(); }, 1100);
      setTimeout(function () { reachImg.src = R.alone; }, 3300);
      setTimeout(function () { reachBox.classList.remove('on'); jar.src = jarOpen; jar.classList.remove('reaching'); }, 4300);
      return true;
    }
    function cue() { if (!reach()) swing(); }
    if (unseen()) {
      setTimeout(cue, 6000);
      var swings = setInterval(function () { if (!unseen()) return clearInterval(swings); cue(); }, 22000);
    }
    study.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse' || document.body.classList.contains('in-house')) return;
      var r = key.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
      if (dx * dx + dy * dy < Math.pow(r.height * 0.9, 2)) glint();
    });
    key.addEventListener('click', function (e) { e.stopPropagation(); enter(); });

    /* ---------- the room (built once, on first entry) ---------- */
    var stage, world, cube, veil, faces = {}, holder, noteEl, noteT, tone, raf = 0;
    var gyroOff = 0, lastFacing = '', yaw = 0, pitch = 0, tYaw = 0, tPitch = 0, dragYaw = 0, dragPitch = 0, gyro = null, gyroOn = false, inside = false, busy = false;
    var S = 0, HH = 0, LIFT = 0;

    function el(tag, cls, parent) { var e = document.createElement(tag); if (cls) e.className = cls; if (parent) parent.appendChild(e); return e; }
    function build() {
      stage = el('div', 'house', document.body);
      stage.setAttribute('role', 'dialog'); stage.setAttribute('aria-modal', 'true'); stage.setAttribute('aria-label', 'Inside Petunia’s study. Drag or use the arrow keys to look around, and Tab to go from one thing to the next. Press Escape to step out.');
      veil = el('div', 'h-veil', stage);
      el('div', 'h-lens', stage);
      var hush = el('button', 'h-hush', stage); hush.type = 'button';
      function hushLabel() { var off = hushed(); hush.innerHTML = '<span aria-hidden="true">&#128339;&#xFE0E;</span> ' + (off ? 'Clock: off' : 'Clock: on'); hush.setAttribute('aria-pressed', off ? 'false' : 'true'); hush.setAttribute('aria-label', off ? 'The ticking clock is off. Tap to turn it on.' : 'The ticking clock is on. Tap to hush it.'); }
      hushLabel();
      hush.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
      hush.addEventListener('click', function (e) { e.stopPropagation(); var off = !hushed(); window.PeculiariumKeep.settings.set('clock', !off); hushLabel(); ambience(!off && inside); });
      // Settings, beside the clock (22 Dec 2026, Marie: the dust in the air gets in the way on a small screen; "there should probably be
      // a setting for these things somewhere that's visible"). The dust slider (pec-air), the ticking clock, calm motion (shared with the Aa panel).
      var gear = el('button', 'h-hush h-gear', stage); gear.type = 'button'; gear.innerHTML = '<span aria-hidden="true">&#9881;&#xFE0E;</span> Settings';
      gear.setAttribute('aria-haspopup', 'dialog'); gear.setAttribute('aria-expanded', 'false');
      var gp = el('div', 'h-gearpanel', stage); gp.hidden = true; gp.setAttribute('role', 'dialog'); gp.setAttribute('aria-label', 'Settings');
      function drawGear() {
        var A = window.PeculiariumAtmos, air = A && A.level ? Math.round(A.level() * 100) : 0;
        gp.innerHTML = '<h2>Settings</h2>' +
          '<label class="hg-row"><span>Dust in the air <output>' + (air ? air + '%' : 'off') + '</output></span><input type="range" min="0" max="100" step="10" value="' + air + '" data-k="air"></label>' +
          '<label class="hg-row hg-check"><input type="checkbox" data-k="clock"' + (hushed() ? '' : ' checked') + '> The ticking clock</label>' +
          '<label class="hg-row hg-check"><input type="checkbox" data-k="calm"' + (html.classList.contains('calm') ? ' checked' : '') + '> Calm motion (nothing drifts or sways)</label>' +
          '<p class="hg-note">Kept on this device.</p><button type="button" class="hg-done">Done</button>';
        var r = gp.querySelector('[data-k="air"]'), out = gp.querySelector('output');
        r.addEventListener('input', function () { var v = +r.value; out.textContent = v ? v + '%' : 'off'; if (A && A.setLevel) A.setLevel(v / 100); else window.PeculiariumKeep.settings.set('air', v / 100); });
        gp.querySelector('[data-k="clock"]').addEventListener('change', function (e) { var off = !e.target.checked; window.PeculiariumKeep.settings.set('clock', !off); hushLabel(); ambience(!off && inside); });
        gp.querySelector('[data-k="calm"]').addEventListener('change', function (e) {
          window.PeculiariumKeep.settings.set('calm', e.target.checked);
          document.documentElement.classList.toggle('calm', e.target.checked);
          if (window.PeculiariumAtmos && window.PeculiariumRooms) window.PeculiariumAtmos.set(window.PeculiariumRooms.current() || 'study', stage);
        });
        gp.querySelector('.hg-done').addEventListener('click', function () { openGear(false); });
      }
      function openGear(on) { gp.hidden = !on; gear.setAttribute('aria-expanded', on ? 'true' : 'false'); if (on) { drawGear(); var f = gp.querySelector('input'); if (f) f.focus(); } else gear.focus(); }
      ['pointerdown', 'wheel', 'touchstart'].forEach(function (ev) { gp.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
      gear.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
      gear.addEventListener('click', function (e) { e.stopPropagation(); openGear(gp.hidden); });
      gp.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); openGear(false); } });
      world = el('div', 'h-world', stage);
      cube = el('div', 'h-cube', world);
      ['front', 'right', 'back', 'left', 'floor', 'ceiling'].forEach(function (n) { faces[n] = el('div', 'h-face h-' + n, cube); });
      // the three painted walls are cut into upright strips: a browser can drop the far end of one big flat
      // surface that passes beside the eye, but a strip is small enough to survive
      [['right', FIRE_OPEN ? 'wall-fire-open' : 'wall-fire'], ['back', 'wall-door'], ['left', 'wall-books']].forEach(function (w) {
        faces[w[0]].classList.add('h-tiled');
        for (var i = 0; i < 8; i++) { var t = el('span', 'h-strip', faces[w[0]]); t.style.left = (i * 12.5) + '%';
          t.style.backgroundImage = 'url(' + A + w[1] + '.webp?v=10)'; t.style.backgroundPosition = (i / 7 * 100) + '% 0'; }
      });
      // floor and ceiling pass under and over you, so they are cut into tiles: a browser drops a whole
      // flat surface that crosses the eye, but only the one tile right under your feet goes missing
      ['floor', 'ceiling'].forEach(function (n) {
        for (var i = 0; i < 64; i++) { var t = el('span', 'h-tile', faces[n]); var cx = i % 8, cy = Math.floor(i / 8);
          t.style.left = (cx * 100 / 8) + '%'; t.style.top = (cy * 100 / 8) + '%';
          t.style.backgroundImage = 'url(' + A + n + '.webp?v=6)'; t.style.backgroundPosition = (cx / 7 * 100) + '% ' + (cy / 7 * 100) + '%'; }
      });

      // things on the other walls
      if (!FIRE_OPEN) {
        hot(faces.right, 'Something on the mantelpiece, under a dust sheet', 190, 392, 634, 780, function () {
          if (IS_CURATOR) {                                        // Petunia's own house: she can pull the sheet off whenever she likes; guests still see it covered
            try { localStorage.setItem('pec-cur-fire', '1'); sessionStorage.setItem('pec-reenter', '1'); } catch (e) {}
            say('You pull the sheet off. Only for you: everyone else still sees it covered until Sunday.'); setTimeout(function () { location.reload(); }, 1400); return;
          }
          say(pickLine('fire', ['Dust sheets. I’m still unpacking.', 'Leave the sheet where it is. The fireplace isn’t ready to be seen.', 'It was warm a minute ago. It hasn’t been lit in years.']));
        });
        hot(faces.right, 'Something hanging over the mantel, under a sheet', 296, 104, 528, 330, function () {
          say(pickLine('mirror', ['A mirror. I keep it covered. Mirrors in this house show who is standing behind you.', 'Not yet. You’re not ready, and neither is it.']));
        });
        hot(faces.left, 'A tall bookcase under a dust sheet', 126, 76, 698, 800, function () {
          say(pickLine('books', ['My books are under there. One of them keeps turning its own pages at night.', 'Not that shelf. Not yet.', 'The sheet stays on until the books have calmed down.']));
        });
      } else {
        // unveiled for Ep 6 (Boon Appétit): the fire is lit; a ship in a bottle, framed rockweed, a deer skull
        var fire = el('div', 'h-fire', faces.right); pos(fire, 312, 610, 512, 772);   // kept inside the firebox (19 Dec, Marie: it stuck out)
        fire.innerHTML = '<i></i><i></i><i></i><i></i><i></i><b></b>';
        var glow = el('span', 'h-fireglow', faces.right); pos(glow, 120, 380, 704, 820);
        var ep6 = 'episodes/ep06-boon-appetit.html', ep6ok = false;
        fetch(ep6, { method: 'HEAD' }).then(function (r) { ep6ok = r.ok; }).catch(function () {});
        var story = function (t) { say(t + (ep6ok ? ' <a href="' + ep6 + '">Hear the story</a>' : ''), ep6ok); };
        hot(faces.right, 'A ship in a bottle on the mantel', 212, 332, 362, 392, function () {
          story(pickLine('ship', ['The Nottingham Galley, out of London, 1710. Fourteen men went onto Boon Island. Not all of them came off it.', 'Look at the mast. I didn’t break it. The sea did, and I kept it that way.']));
        });
        hot(faces.right, 'A sprig of rockweed, pressed in a little frame', 496, 292, 594, 390, function () {
          story(pickLine('weed', ['Rockweed, from the rock. The men on Boon Island ate it raw, with the mussels. It kept them alive. Mostly.', 'Pressed and framed. It still smells of the sea when it rains.']));
        });
        hot(faces.right, 'A deer skull mounted over the mantel', 300, 92, 524, 350, function () {
          say(pickLine('deer', ['A gift from Atticus. He says he found it in the woods. I’ve decided to believe him.', 'Don’t look it in the eye sockets after midnight. It looks back.']));
        });
        hot(faces.right, 'The fire, lit and crackling', 264, 440, 560, 790, function () {
          crackle(1.2); say(pickLine('fire2', ['Sit closer. It’s the warmest spot in the house, and the only one that doesn’t whisper.', 'Mind the sparks. Vesalius has lost one whisker to them already.', 'There. The dust sheet’s off. One down.']));
        });
        hot(faces.right, 'An oval mirror in a gilt frame', 50, 104, 198, 334, function () {
          say(pickLine('mirror2', ['The sheet’s off. Look all you like. Mirrors in this house show who is standing behind you, so don’t turn round too fast.', 'Foxed and old. On a good night it shows you. On a bad night it shows the room as it was in 1861.']));
        });
      }
      // 16 Dec (Marie): the dust sheets are off. The bookcase, full
      hot(faces.left, 'Petunia’s bookcase. Tap to read the shelves.', 140, 88, 684, 800, function () {
        if (window.PeculiariumShelves) { window.PeculiariumShelves.open('study'); return; }
        say(pickLine('books3', ['Vesalius, the Fabrica, top shelf. The cat is named for it, not the other way round.', 'Gray’s Anatomy, the first edition. I have notes in the margins. Some of them are corrections.',
          'Frankenstein. Mary Shelley got most of it right. The lightning is optional.', 'Burton’s Anatomy of Melancholy. Never finished it. Nobody has.', 'Carmilla, Varney the Vampire, and The Monk. For the bath. Don’t judge me.',
          'Goblin Market. Read it aloud once, at a dinner. We weren’t asked back.', 'Poe, all of him. He came to Boston and hated it. We hated him back, affectionately.', 'Darwin. Atticus borrows it to argue with.',
          'The jars are specimens; the skulls are bookends. Try not to mix them up when you put a book back.']));
      });
      hot(faces.left, 'A basket of novels beside the bookcase', 10, 700, 134, 800, function () { if (window.PeculiariumShelves) window.PeculiariumShelves.open('study'); else say('Not mine. Somebody keeps leaving them here.'); });
      // a note pinned beside the bookcase (Marie's words): the house is still being built
      var NOTE = 'The dust sheets are off. More will be unveiled the next time we come back.';
      var wip = el('button', 'h-hot h-wip', faces.left); wip.type = 'button'; pos(wip, 700, 210, 816, 470);
      wip.setAttribute('aria-label', 'A note pinned to the wall: ' + NOTE);
      wip.innerHTML = '<span>' + NOTE + '</span>';
      wip.addEventListener('click', function () { say(NOTE); });
      hot(faces.left, 'A red book that has slipped from the shelf', 700, 636, 780, 790, function (b) {
        b.classList.add('nudge'); setTimeout(function () { b.classList.remove('nudge'); }, 700);
        say('It won’t go back on the shelf. It wants to be read. Later.');
      });
      // the door: locked, with a keyhole you can peer through and light underneath
      var light = el('span', 'h-under', faces.back); pos(light, 300, 794, 524, 808);
      var fan = el('span', 'h-transom', faces.back); pos(fan, 296, 160, 528, 178);
      // 16 Dec (Marie): no barrier to the house. Take the key from the hook beside the door and the door opens for anyone.
      function hasKey() { try { return localStorage.getItem('pec-housekey') === '1' || localStorage.getItem('pec-curator') === '1'; } catch (e) { return false; } }
      var door = hot(faces.back, hasKey() ? 'The study door, out into the house' : 'The study door. It is locked.', 296, 178, 528, 800, function (b) {
        var So = window.PeculiariumSociety;                     // a Society member's room key fits it. Everyone steps straight out onto the landing (Marie, 29 Dec: not in front of a door with your own name on it)
        if ((hasKey() || (So && So.hasRoom())) && window.PeculiariumRooms) { latch(); window.PeculiariumRooms.go('land', 'door'); return; }   // onto the landing, where the study is (29 Dec 2026; it used to open into the hall, a floor below)
        b.classList.add('rattle'); setTimeout(function () { b.classList.remove('rattle'); }, 600); knock();
        if (!hasKey()) { var gt = stage.querySelector('.h-gtable'); if (gt) gt.classList.remove('h-glint'); ring.classList.add('h-glint'); say(pickLine('doorkey', ['Locked. There’s a key on the hook, just to the left.', 'Locked. You’ll want the iron key off the hook beside it.'])); return; }
        say(pickLine('door', ['Locked. You could always try the keyhole.', 'Locked. That door opens when it’s ready, and not before.', 'Not yet. Keep listening to the show; the house will let you know.', 'That door has opinions about you. Come back another night.']) + ' <a href="ledger.html#carry">Already a member? Bring your cup.</a>', true);
      });
      var hole = hot(faces.back, 'The keyhole. Tap to look through it.', 462, 524, 526, 616, function (b, ev) {
        ev.stopPropagation(); peek();
      });
      door.classList.add('h-door'); hole.classList.add('h-hole');
      // Petunia's ring of house keys on the hook left of the door
      var ring = hot(faces.back, 'A ring of old keys on a hook. Tap to jingle them.', 196, 356, 254, 497, function (b) {
        b.classList.remove('jingle'); void b.offsetWidth; b.classList.add('jingle'); jingle();
        var curator = false; try { curator = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
        if (curator && window.PeculiariumRooms && window.PeculiariumRooms.keys) { window.PeculiariumRooms.keys(); return; }   // Petunia's own keys open every door (Marie's devices)
        if (!hasKey()) {                                         // a lodger takes the house key
          try { localStorage.setItem('pec-housekey', '1'); } catch (e) {}
          ring.classList.remove('h-glint'); door.setAttribute('aria-label', 'The study door, out into the house');
          say('You take the big iron one. That’s the house key: the study door will open for you now. Look around as much as you like.'); return;
        }
        say(pickLine('keys', ['Not yours. Not yet.', 'The cellar, the attic, the jar cabinet, and one nobody remembers.', 'Every key in the house but the one you want.', 'They’re warm. Someone was just holding them.']));
      });
      ring.classList.add('h-keyring'); ring.innerHTML = '<img src="assets/house/keyring.png?v=3d1" alt="">';
      function tableSeen() { try { return localStorage.getItem('pec-table-seen') === '1'; } catch (e) { return true; } }
      if (!hasKey() && tableSeen()) ring.classList.add('h-glint');   // one thing asks at a time (31 Dec): the gaming table first, then the key
      // PAINTINGS (9 Dec). Uncle Mortimer, right of the door: his eyes follow you.
      var mort = hot(faces.back, 'A portrait of Uncle Mortimer in an oval gilt frame. His eyes follow you.', 614, 72, 774, 304, function (b) {
        b.classList.remove('nudge'); void b.offsetWidth; b.classList.add('nudge');
        say(pickLine('mort', ['Uncle Mortimer. You’ve met his skull. It’s on the shelf.', 'He never liked visitors. He still doesn’t.', 'Painted the week before he died. He sat very still for it. Practice, perhaps.', 'Don’t stare back. He wins.']));
      });
      mort.classList.add('h-painting', 'h-mort');
      mort.innerHTML = '<img src="assets/house/portrait-mortimer.webp?v=3d1" alt=""><i class="h-pupil" style="left:41.5%;top:40.7%"></i><i class="h-pupil" style="left:58.5%;top:40.7%"></i>';
      var pupils = mort.querySelectorAll('.h-pupil'), wander = 0;
      function lookAt(x, y) {
        if (calm()) return;
        var r = mort.getBoundingClientRect(); if (!r.width) return;
        var dx = x - (r.left + r.width / 2), dy = y - (r.top + r.height * .41), m = Math.sqrt(dx * dx + dy * dy) || 1;
        var ox = dx / m * Math.min(1, m / 200) * 2.2, oy = dy / m * Math.min(1, m / 200) * 1.1;
        for (var i = 0; i < pupils.length; i++) pupils[i].style.transform = 'translate(calc(-50% + ' + ox + 'cqw), calc(-50% + ' + oy + 'cqw))';
      }
      stage.addEventListener('pointermove', function (e) { lookAt(e.clientX, e.clientY); }, { passive: true });
      stage.addEventListener('pointerdown', function (e) { lookAt(e.clientX, e.clientY); }, { passive: true });
      window.addEventListener('pec-facing', function () { lookAt(innerWidth / 2, innerHeight / 2); });   // turn round, and he's already looking at you
      // The real paintings (public domain, Marie's picks, 9 Dec): framed by tools/paintings.py, hung here. Lines are drafts.
      [['right', 'nightmare', 605, 90, 815, 264, 'Henry Fuseli, The Nightmare, 1781', 'I sleep on my back on purpose. Let him try.'],
       ['right', 'isle', 625, 286, 815, 429, 'Arnold Böcklin, Isle of the Dead, 1880', 'He painted it five times. I like to think he was trying to get it right for someone.'],
       ['right', 'vangogh', 650, 440, 760, 582, 'Vincent van Gogh, Head of a Skeleton with a Burning Cigarette, 1886', 'A student’s joke about the drawing-class skeleton. I approve of the joke. Not the cigarette. The pipe is different.'],
       ['back', 'burial', 16, 76, 206, 213, 'Antoine Wiertz, The Premature Burial', '“Died of cholera. Certified by us, doctors.” Always check twice.'],
       ['left', 'vesalius', 12, 96, 116, 266, 'Andreas Vesalius, De humani corporis fabrica, 1543', 'My cat’s namesake. “Genius lives on; all else is mortal.” He would know.'],
       ['left', 'gravedigger', 12, 296, 116, 438, 'Carlos Schwabe, The Death of the Gravedigger', 'He spent his life putting people in the ground. She came to tuck him in.'],
       ['left', 'fiddle', 710, 74, 814, 200, 'Arnold Böcklin, Self-Portrait with Death Playing the Fiddle, 1872', 'Death only knows one string. It’s enough.'],
       ['left', 'flight', 710, 482, 814, 625, 'Francisco Goya, Witches’ Flight, 1798', 'The man under the sheet thinks if he can’t see them, they can’t see him.'],
       ['back', 'rosine', 10, 392, 114, 532, 'Antoine Wiertz, The Beautiful Rosine, 1847', 'The skull has her name on it. She hasn’t noticed yet.'],
       ['back', 'sabbath', 337, 66, 487, 127, 'Francisco Goya, Witches’ Sabbath (The Great He-Goat)', 'Goya painted this straight onto a wall of his own house. Imagine passing the potatoes.']
      ].forEach(function (p) {
        var b = hot(faces[p[0]], 'A painting: ' + p[6] + '. Tap to look closer.', p[2], p[3], p[4], p[5], function () { closer('assets/house/paintings/' + p[1] + '.png', p[6], p[7]); });
        b.classList.add('h-painting'); b.innerHTML = '<img src="assets/house/paintings/' + p[1] + '.png" alt="">';
      });
      // the covered mirror (9 Dec, Marie): now and then a corner of the sheet lifts and, for a moment, a faint skeletal face looks out. Touch it: "Not yet."
      var MR = FIRE_OPEN ? [50, 104, 198, 334] : [296, 104, 528, 330];
      var peekM = el('div', 'h-mpeek', faces.right); pos(peekM, MR[0], MR[1], MR[2], MR[3]);
      peekM.innerHTML = '<div class="h-mglass"><svg viewBox="0 0 100 100" aria-hidden="true"><g fill="none" stroke="rgba(225,232,236,.55)" stroke-width="2.2" stroke-linecap="round">' +
        '<path d="M50 22c-17 0-27 12-27 27 0 9 4 15 9 19v8h36v-8c5-4 9-10 9-19 0-15-10-27-27-27z" fill="rgba(210,220,226,.10)"/>' +
        '<ellipse cx="40" cy="50" rx="6" ry="7" fill="rgba(5,8,10,.75)"/><ellipse cx="60" cy="50" rx="6" ry="7" fill="rgba(5,8,10,.75)"/>' +
        '<path d="M50 58l-3 7h6z" fill="rgba(5,8,10,.7)"/><path d="M38 76v5M44 76v6M50 76v6M56 76v6M62 76v5"/></g></svg></div><span class="h-mflap"></span>';
      var mTimer = 0;
      function mirrorPeek() {
        clearTimeout(mTimer);
        mTimer = setTimeout(function () {
          if (inside && !calm() && facing() === 'right') { peekM.classList.remove('lift'); void peekM.offsetWidth; peekM.classList.add('lift'); }
          mirrorPeek();
        }, 18000 + Math.random() * 30000);
      }
      mirrorPeek();
      var mHot = hot(faces.right, 'The covered mirror. Touch it.', MR[0], MR[1], MR[2], MR[3], function () {
        peekM.classList.remove('lift'); say('Not yet.');
      });
      mHot.style.zIndex = 3;
      // by the fireplace (9 Dec): a wingback armchair, and a little table with her craft basket and a kerosene lamp
      // FREE-STANDING THINGS (9 Dec): props stand on the floor inside the room, not flat on a wall. X/Z in wall-widths from the
      // middle of the room (+X = the fireplace wall, -Z = the desk wall); w = width in wall-widths; they turn to face you.
      function prop(cls, src, X, Z, w, ratio, turn, label, fn) {
        var b = el(fn ? 'button' : 'div', 'h-prop ' + cls, cube); if (fn) { b.type = 'button'; b.setAttribute('aria-label', label); b.addEventListener('click', function (ev) { fn(b, ev); }); }
        var ang = -Math.atan2(X, -Z) * 180 / Math.PI + (turn || 0);
        b.style.width = 'calc(var(--S) * ' + w + ')'; b.style.height = 'calc(var(--S) * ' + (w * ratio) + ')';
        b.style.left = 'calc(var(--S) * ' + (-w / 2) + ')'; b.style.top = 'calc(var(--S) * ' + (-w * ratio) + ')';
        b.style.transform = 'var(--cam) translate3d(calc(var(--S) * ' + X + '), calc(var(--H) / 2), calc(var(--S) * ' + Z + ')) rotateY(' + ang + 'deg)';
        if (src) b.innerHTML = '<img src="' + src + '" alt="">';
        return b;
      }
      // a braided hearth rug, lying flat on the floor in front of the fire
      var rug = el('div', 'h-prop h-rug', cube); rug.innerHTML = '<img src="assets/house/hearthrug.webp?v=2" alt="">';
      rug.style.width = 'calc(var(--S) * .36)'; rug.style.height = 'calc(var(--S) * .24)'; rug.style.left = 'calc(var(--S) * -.18)'; rug.style.top = 'calc(var(--S) * -.12)';
      rug.style.transform = 'var(--cam) translate3d(calc(var(--S) * .33), calc(var(--H) / 2 - 1px), 0px) rotateX(90deg) rotateZ(90deg)';
      // the armchair, on the rug in front of the fireplace, turned toward the fire
      var chairB = prop('h-armchair', 'assets/house/armchair.webp?v=3d1', .3, -.2, .27, 300 / 180, -35, 'A red wingback armchair with a knitted throw, in front of the fire', function (b) {
        b.classList.remove('nudge'); void b.offsetWidth; b.classList.add('nudge');
        say(pickLine('armchair', ['Her reading chair. The dent in the cushion is exactly her shape.', 'Sit, if you like. Vesalius will want it back.', 'The throw is half-finished. So is the chair, honestly. The springs have opinions.']));
      });
      // a footstool in front of the chair, toward the fire (19 Dec, Marie)
      prop('h-footstool', 'assets/house/footstool.webp?v=1', .42, -.08, .13, 220 / 300, -35, 'A buttoned velvet footstool in front of the armchair', function (b) {
        b.classList.remove('nudge'); void b.offsetWidth; b.classList.add('nudge');
        say(pickLine('footstool', ['Feet up. Nobody in this house stands on ceremony, and nobody stands at all after ten.', 'Vesalius sleeps on it when the chair is taken. He considers it his chair’s chair.']));
      });
      // the little table beside it, with her craft basket and the kerosene lamp
      var tbl = prop('h-sidetable', 'assets/house/sidetable.webp?v=3d1', .4, .34, .2, 220 / 150, 15, '', null);   // bigger (Marie, 11 Dec: it was minuscule next to the chair)
      tbl.insertAdjacentHTML('beforeend', '<span class="h-lampglow"></span><span class="h-lampflame"></span>');
      function pbtn(parent, cls, label, x0, y0, x1, y1, fn) { var b = el('button', 'h-pbtn ' + cls, parent); b.type = 'button'; b.setAttribute('aria-label', label); b.style.left = x0 + '%'; b.style.top = y0 + '%'; b.style.width = (x1 - x0) + '%'; b.style.height = (y1 - y0) + '%'; b.addEventListener('click', fn); return b; }
      pbtn(tbl, '', 'A craft basket full of yarn and knitting needles', 8, 24, 56, 58, function () {
        say(pickLine('basket', ['Her knitting. The little scarf for the ghost in the jar came out of this basket.', 'Three balls of yarn: blood red, moss green, bone. Petunia does not do pastels.', 'The needles are bone, not ivory. She’s particular about whose.']));
      });
      var lampLit = true;
      pbtn(tbl, '', 'A kerosene lamp. Tap to turn the wick up or down.', 60, 4, 92, 56, function () {
        lampLit = !lampLit; tbl.classList.toggle('low', !lampLit);
        say(lampLit ? pickLine('lampup', ['There. Better. Never trust a room you can’t see the corners of.', 'Wick up. The shadows step back a little.']) : pickLine('lampdn', ['Wick down. Now the fire does the talking.', 'Low light. That’s when the paintings start looking back.']));
      });
      // THE GAMING TABLE (16 Dec, Marie): one place that explains the games of the house. A baize card table with three books.
      var gtable = prop('h-gtable', null, -.34, .04, .34, 1.055, 0, 'A small gaming table with three books on it: the games of the house', function (b) {
        b.classList.remove('nudge'); void b.offsetWidth; b.classList.add('nudge');
        b.classList.remove('h-glint'); try { localStorage.setItem('pec-table-seen', '1'); } catch (e) {} if (!hasKey()) ring.classList.add('h-glint');
        if (window.PeculiariumGames) window.PeculiariumGames.table();
      });
      try { if (localStorage.getItem('pec-table-seen') !== '1') gtable.classList.add('h-glint'); } catch (e) {}
      // a note for new lodgers, pinned by the bookcase above the gaming table
      var lodger = el('button', 'h-hot h-wip h-lodger', faces.left); lodger.type = 'button'; pos(lodger, 352, 300, 472, 470);
      lodger.innerHTML = '<span>New lodgers: start at the gaming table, just below. The house key hangs on the hook by the door. P.&nbsp;P.</span>';
      lodger.setAttribute('aria-label', 'A note for new lodgers: start at the gaming table, just below. The house key hangs on the hook by the door.');
      lodger.addEventListener('click', function () { if (window.PeculiariumGames) window.PeculiariumGames.table(); });
      gtable.innerHTML = '<img src="assets/house/gtable.webp?v=3d1" alt="">';   // modelled in Blender (17 Dec): tools/props_gtable.py
      // THE CRATE (15 Dec, Marie): by the door, waiting to go down to the cellar. It carries the Subject's mark
      // (the pencil skull, as on the specimen cards and in the ledger) so the body game has a clue in plain sight.
      var crate = prop('h-crate', null, -.3, .36, .2, .72, 10, 'A wooden crate by the door, stamped THE SUBJECT, parts to follow, with a tag: to the basement', function (b) {
        b.classList.remove('nudge'); void b.offsetWidth; b.classList.add('nudge');
        var S = window.PeculiariumSubject, n = S ? S.total() : 0, G = window.PeculiariumGames;
        if (G && !G.on('works')) {   // The Works is opt-in: the crate stays, with one jar on it and a note, as the single sign of that game
          say('A jar sits on the crate: a heart. A note is tied round its neck: <i>This belongs to another game, The Works. If you’d like to take part, look over your choices at the gaming table.</i> <a href="#" data-pg="works">Read about The Works</a>', true);
          return;
        }
        say(n ? pickLine('crate1', ['THE SUBJECT. Parts to follow. That’s him, a piece at a time. You’ve found ' + n + ' of 23. Your ledger keeps the chart.',
                                    'The tag says “To the basement.” He goes down when he’s ready. ' + n + ' of 23 so far.'])
              : pickLine('crate0', ['Stamped THE SUBJECT, parts to follow. Every keyhole in this house hides a piece of him. Start looking.',
                                    'The tag says “To the basement.” It’s empty for now. The pieces are hidden all over the house, behind little brass keyholes.']));
      });
      crate.innerHTML = '<img src="assets/house/crate.webp?v=3d1" alt="">';   // modelled in Blender (17 Dec): tools/props_gtable.py
      var heart = el('img', 'h-heartjar', crate); heart.src = 'assets/stickers/heart-jar.png?v=3'; heart.alt = '';
      function worksShown() { var G = window.PeculiariumGames; heart.style.display = G && G.on('works') ? 'none' : ''; }
      worksShown(); document.addEventListener('pec-games', worksShown);
      // HIDDEN POTIONS (9 Dec, Marie: surprises, nothing to collect). Tiny glowing vials tucked into corners; which ones are out changes daily.
      var VIALS = [
        ['left', 650, 742, 676, 790, '#9548ff', 'Tucked beside the bookcase. Nightshade cordial. She hides the good ones.', 'nightshade'],
        ['right', 444, 318, 468, 358, '#86e04f', 'Behind the ship in the bottle. Labelled only “DO NOT”. So you won’t. Will you?', 'donot'],
        ['back', 540, 760, 562, 800, '#ff5fa5', 'By the door, where you’d kick it on the way out. Rose and laudanum. A lady’s restorative.', 'laudanum'],
        ['left', 40, 600, 62, 640, '#3c86ff', 'On the wainscot ledge. Prussian blue. It hums if you hold it to your ear.', 'prussian']];
      var vday = Math.floor(Date.now() / 864e5);
      VIALS.forEach(function (v, i) {
        if ((vday + i) % 3 === 2) return;                       // a couple are away each day
        if (window.PeculiariumShelves && window.PeculiariumShelves.snatched && window.PeculiariumShelves.snatched(v[7])) return;   // Petunia took it off you today
        if (v[0] === 'right' && !FIRE_OPEN) return;           // the mantel is under its sheet until Dec 13
        var b = hot(faces[v[0]], 'A tiny glowing vial', v[1], v[2], v[3], v[4], function () {
          b.classList.remove('vpop'); void b.offsetWidth; b.classList.add('vpop'); if (window.PeculiariumPotion) window.PeculiariumPotion(v[7], v[6], b); else say(v[6]);
        });
        b.classList.add('h-vial'); b.style.setProperty('--v', v[5]);
        b.innerHTML = '<img alt="" src="assets/house/vial-' + v[7] + '.png?v=3d1">';   // modelled in Blender (17 Dec): tools/props_curios3d.py
      });
      // Boon Island light, left of the door, above the keys: the sea is different every time you look back at it.
      var SEA = ['calm', 'storm', 'ship', 'empty'], seaI = 0;
      var sea = hot(faces.back, 'A small painting of a lighthouse on a rock at sea', 16, 234, 186, 365, function () {
        say(pickLine('sea-' + SEA[seaI], {
          calm: ['Boon Island light. A calm day, for once.', 'Look away and look back. Go on.'],
          storm: ['It was calm a moment ago. I’m sure it was.', 'The light is lit. Someone out there needs it.'],
          ship: ['A ship. Far too close to the rocks.', 'The Nottingham Galley, 1710. Don’t watch. It doesn’t end well.'],
          empty: ['Someone is standing on the rock. There’s nobody on Boon Island.', 'He’s waving. Don’t wave back.']
        }[SEA[seaI]]));
      });
      sea.classList.add('h-painting', 'h-sea');
      sea.innerHTML = '<img src="assets/house/seascape-calm.png?v=3d1" alt="">';
      var seaImg = sea.querySelector('img');
      window.addEventListener('pec-facing', function (e) {
        if (e.detail === 'back') return;                     // changes only while your back is turned
        seaI = (seaI + 1 + Math.floor(Math.random() * 3)) % SEA.length;
        seaImg.src = 'assets/house/seascape-' + SEA[seaI] + '.png?v=3d1';
      });
      // the letter slot: leave a note for Miss Pickman (goes to the board worker's letters; Marie reads them on backstage)
      var slot = el('button', 'h-hot h-slot', faces.back); slot.type = 'button'; pos(slot, 352, 432, 472, 452);
      slot.setAttribute('aria-label', 'A brass letter slot in the door. Tap to leave a note for Miss Pickman.');
      slot.addEventListener('click', function (ev) { ev.stopPropagation(); letterForm(); });
      setInterval(function () { if (inside && !calm() && facing() === 'back' && Math.random() < .35) { light.classList.add('step'); setTimeout(function () { light.classList.remove('step'); }, 2600); } }, 12000);

      noteEl = el('div', 'h-note', stage); noteEl.setAttribute('role', 'status');
      var out = el('button', 'h-out', stage); out.type = 'button'; out.innerHTML = '<span>Step out</span>';
      out.setAttribute('aria-label', 'Step out of the study');
      out.addEventListener('click', function () { if (history.state && history.state.pecHouse) history.back(); else leave(); });
      var tl = el('button', 'h-turn h-turn-l', stage); tl.type = 'button'; tl.setAttribute('aria-label', 'Turn left'); tl.innerHTML = '&#8249;';
      var tr = el('button', 'h-turn h-turn-r', stage); tr.type = 'button'; tr.setAttribute('aria-label', 'Turn right'); tr.innerHTML = '&#8250;';
      tl.addEventListener('click', function () { dragYaw -= 90; }); tr.addEventListener('click', function () { dragYaw += 90; });
      dragging();
      window.addEventListener('resize', function () { if (inside) size(); });
      document.addEventListener('keydown', function (e) {
        if (!inside) return;
        if (e.target && e.target.closest && e.target.closest('.soc-ov, .soc-room')) return;   // typing in a Society card
        if (formEl) { if (e.key === 'Escape') { e.preventDefault(); closeForm(); } return; }
        if (e.key === 'Escape') { e.preventDefault(); escape(); return; }
        if (cardOpen() || (e.target && e.target.closest && e.target.closest('input, select, textarea'))) return;   // the arrow keys belong to the card, or to the slider
        touchedAt = Date.now();
        if (e.key === '0') { unzoomBtn.click(); }
        else if (e.key === 'ArrowLeft') { dragYaw -= 30; } else if (e.key === 'ArrowRight') { dragYaw += 30; }
        else if (e.key === 'ArrowUp') { dragPitch = Math.min(pitchLimit(), dragPitch + 10); } else if (e.key === 'ArrowDown') { dragPitch = Math.max(-pitchLimit(), dragPitch - 10); }
        else if (e.key === '+' || e.key === '=') { tZoom = Math.min(ZMAX, tZoom * 1.25); } else if (e.key === '-') { tZoom = Math.max(ZMIN, tZoom / 1.25); }
      });
      minder(); keyboardLook(); thumbs(); gleams();
      // what the Lantern & Lancet Society (assets/society.js) needs to put things in the room
      window.PeculiariumHouse.ui = { stage: stage, faces: faces, pos: pos, hot: hot, say: say, leave: function () { if (history.state && history.state.pecHouse) history.back(); else leave(); }, turn: function (deg) { dragYaw += deg; },
        closer: function (src, t, l) { closer(src, t, l); }, facing: function () { return facing(); },
        // a second room in the same box (the guest room, society.js): each wall gets a layer that covers the study's while 'guest' is on
        layer: function (name) { var f = faces[name], l = f.querySelector(':scope > .h-glayer'); if (!l) { l = el('div', 'h-glayer', f); } return l; },
        roomTone: function (on) { ambience(!!on && inside); },             // the ticking clock: only in rooms that have one
        guest: function (on) { stage.classList.toggle('guest', !!on); if (on) { dragYaw = Math.round(yaw / 360) * 360; dragPitch = 0; tZoom = 1; } } };
      try { window.dispatchEvent(new CustomEvent('pec-house-built')); } catch (e) {}
    }
    function wallImg(n) { var i = document.createElement('img'); i.src = A + n + '.png?v=2'; i.alt = ''; i.draggable = false; i.className = 'h-wall'; return i; }
    function pos(e, x0, y0, x1, y1) { e.style.left = (x0 / SW * 100) + '%'; e.style.top = (y0 / SH * 100) + '%'; e.style.width = ((x1 - x0) / SW * 100) + '%'; e.style.height = ((y1 - y0) / SH * 100) + '%'; return e; }
    function hot(face, label, x0, y0, x1, y1, fn) {
      var b = el('button', 'h-hot', face); b.type = 'button'; b.setAttribute('aria-label', label); pos(b, x0, y0, x1, y1);
      b.addEventListener('click', function (ev) { fn(b, ev); }); return b;
    }
    function pickLine(k, list) { var n = 0; try { n = +sessionStorage.getItem('h-' + k) || 0; sessionStorage.setItem('h-' + k, n + 1); } catch (e) {} return list[n % list.length]; }
    // look closer at a painting: it fills the screen, with its label; tap anywhere to put it back
    function closer(src, title, line) {
      var o = el('div', 'h-closer', stage);
      o.innerHTML = '<button type="button" class="h-x" aria-label="Step back from the picture">&times;</button><figure><img src="' + src + '" alt=""><figcaption><b></b><span></span></figcaption></figure>';
      o.setAttribute('aria-label', title); o.querySelector('b').textContent = title; o.querySelector('span').textContent = line;
      o.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
      o.addEventListener('click', function (e) { e.stopPropagation(); o.classList.remove('on'); setTimeout(function () { o.remove(); }, 300); });
      setTimeout(function () { o.classList.add('on'); }, 20);
    }
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-pg]'); if (!a) return;
      e.preventDefault(); if (window.PeculiariumGames) window.PeculiariumGames.table(a.getAttribute('data-pg'));
    });
    function say(t, isHtml) {
      if (isHtml) noteEl.innerHTML = t; else noteEl.textContent = t;
      var len = (noteEl.textContent || '').length;      // 25 Dec 2026: a long line stays long enough to read (it was 4.6 s whatever its length)
      noteEl.classList.add('on'); clearTimeout(noteT); noteT = setTimeout(function () { noteEl.classList.remove('on'); }, Math.max(isHtml ? 7000 : 4600, Math.min(16000, 1800 + len * 65)));
    }
    function peek() {
      var p = el('div', 'h-peek', stage); p.innerHTML = '<div class="h-peek-hole"><span class="h-lamp"></span><span class="h-stair"></span><span class="h-shadow"></span></div>';
      p.addEventListener('click', function () { p.remove(); });
      setTimeout(function () { p.classList.add('on'); }, 20);
      say('A hallway. A gas lamp. The bottom of a staircase. Something on the stairs just moved.');
      setTimeout(function () { if (p.parentNode) { p.classList.remove('on'); setTimeout(function () { p.remove(); }, 500); } }, 5200);
    }

    /* ---------- one way to close, one way to be reached (31 Dec 2026) ----------
       Every card laid over the house closes the same three ways: its × at the top right, a tap outside it, or Escape. Whoever is using a keyboard
       or a screen reader is taken into a card when it opens, kept there, and put back on the thing they opened it from. */
    var CARDS = '.rm-frame, .h-closer, .h-letter, .soc-ov, .h-peek', touchedAt = 0;
    function shown(e) { return !!(e.offsetWidth || e.offsetHeight) && getComputedStyle(e).visibility !== 'hidden'; }
    function cardOpen() { return [].some.call(document.querySelectorAll('[role="dialog"], .h-peek'), function (x) { return x !== stage && x.isConnected && shown(x); }); }
    function escape() {
      var c = [].filter.call(stage.querySelectorAll('.h-peek, .h-closer, .rm-frame'), shown).pop(); if (c) { (c.querySelector('.rm-x') || c).click(); return; }
      var gear = stage.querySelector('.h-gearpanel:not([hidden]) .hg-done'); if (gear) { gear.click(); return; }
      var more = stage.querySelector('.pbar [data-b="more"][aria-expanded="true"]'); if (more) { more.click(); more.focus(); return; }
      if (cardOpen()) return;                                 // the notebook, the gaming table, a drawer: each shuts itself
      var bar = stage.querySelector('.pbar [data-b="out"]'); (bar || stage.querySelector('.h-out')).click();   // the same as Out on the bar: the room next door, and from the study out of the house
    }
    function minder() {
      function stops(c) { return [].filter.call(c.querySelectorAll('button, a[href], input:not([type="hidden"]), textarea, select, iframe, [tabindex="0"]'), function (x) { return !x.disabled && x.tabIndex >= 0 && shown(x); }); }
      function mind(c) {
        if (c._minded || c.classList.contains('h-peek')) return; c._minded = true;
        c._from = document.activeElement; var h = c.querySelector('h2, iframe');
        if (!c.querySelector('[role="dialog"]')) { c.setAttribute('role', 'dialog'); c.setAttribute('aria-modal', 'true'); if (!c.getAttribute('aria-label')) c.setAttribute('aria-label', h ? h.title || h.textContent.trim() : 'A card'); }
        setTimeout(function () { if (!c.isConnected || c.contains(document.activeElement)) return; var s = stops(c)[0]; if (s) s.focus({ preventScroll: true }); else { c.tabIndex = -1; c.focus({ preventScroll: true }); } }, 80);
        c.addEventListener('keydown', function (e) {
          if (e.key !== 'Tab') return; var s = stops(c); if (!s.length) return; var a = document.activeElement;
          if (e.shiftKey && a === s[0]) { e.preventDefault(); s[s.length - 1].focus(); } else if (!e.shiftKey && a === s[s.length - 1]) { e.preventDefault(); s[0].focus(); }
        });
      }
      new MutationObserver(function (list) {
        list.forEach(function (m) {
          [].forEach.call(m.addedNodes, function (n) { if (n.nodeType === 1 && n.matches(CARDS)) mind(n); });
          [].forEach.call(m.removedNodes, function (n) {
            if (n.nodeType !== 1 || !n._minded || !inside) return; var a = document.activeElement;
            if ((!a || a === document.body || a === stage) && !cardOpen()) { if (n._from && n._from.isConnected && n._from !== document.body && shown(n._from)) n._from.focus({ preventScroll: true }); else stage.focus({ preventScroll: true }); }
          });
        });
      }).observe(stage, { childList: true });
      stage.addEventListener('scroll', function () { stage.scrollTop = stage.scrollLeft = 0; });   // a browser tries to scroll to whatever has the focus, which would slide the whole room
    }
    /* the room turns to face whatever the Tab key has reached: it may be on the wall behind you */
    function keyboardLook() {
      cube.addEventListener('focusin', function (e) {
        var b = e.target, face = b.closest && b.closest('.h-face'); if (!face) return;
        try { if (!b.matches(':focus-visible')) return; } catch (er) {}
        touchedAt = Date.now();
        var n = ['front', 'right', 'back', 'left', 'floor', 'ceiling'].filter(function (k) { return faces[k] === face; })[0], x = 0, y = 0, e2 = b;
        while (e2 && e2 !== face) { x += e2.offsetLeft; y += e2.offsetTop; e2 = e2.offsetParent; }
        var u = (x + b.offsetWidth / 2) / (face.offsetWidth || 1) * 2 - 1, v = (y + b.offsetHeight / 2) / (face.offsetHeight || 1) * 2 - 1, r = 180 / Math.PI, to, up;   // -1 to 1 across the wall, which stands one unit away
        if (n === 'floor' || n === 'ceiling') { var ahead = n === 'floor' ? -v : v; to = Math.atan2(u, ahead) * r; up = (n === 'floor' ? -1 : 1) * Math.atan2(1, Math.max(.2, Math.hypot(u, v))) * r; }
        else { to = { front: 0, right: 90, back: 180, left: 270 }[n] + Math.atan(u) * r; up = Math.abs(v) > .6 ? -Math.atan(v) * r * .7 : 0; }
        var g = gyroOn && gyro ? gyro.yaw : 0; dragYaw = to - g + Math.round((yaw - to) / 360) * 360; dragPitch = Math.max(-pitchLimit(), Math.min(pitchLimit(), up));   // the short way round
        if (tZoom > 1.2) tZoom = 1;
      });
    }
    /* a thumb is wider than a teaspoon: a tap that lands on bare wall, within a finger's width of something, counts as that thing; and a small
       thing on a big one (the knocker on the front door) is helped the same way. Fingers only; a mouse can point. The hidden vials get no help. */
    function thumbs() {
      var kind = 'mouse', NEAR = 22, INSIDE = 14, SMALL = 44;
      stage.addEventListener('pointerdown', function (e) { kind = e.pointerType; touchedAt = Date.now(); }, true);
      stage.addEventListener('click', function (e) {
        if (kind !== 'touch' || !e.isTrusted || e.defaultPrevented || !e.target.closest) return; var face = e.target.closest('.h-face'); if (!face) return;
        var on = e.target.closest('button, a, input'), was = on && on.getBoundingClientRect(), best = null, far = (on ? INSIDE : NEAR) + .1;
        if (on && Math.min(was.width, was.height) < SMALL * 2) return;      // already on something finger-sized: that is what was meant
        face.querySelectorAll('button:not(.h-vial)').forEach(function (b) {
          if (b === on || !shown(b)) return; var r = b.getBoundingClientRect(); if (on && Math.min(r.width, r.height) >= SMALL) return;
          var q = Math.hypot(Math.max(r.left - e.clientX, 0, e.clientX - r.right), Math.max(r.top - e.clientY, 0, e.clientY - r.bottom)); if (q < far) { far = q; best = b; }
        });
        if (best) { e.stopPropagation(); e.preventDefault(); best.click(); }
      }, true);
    }
    /* nobody is told what can be touched. If you stand still a while, one thing in view that you haven't touched yet catches the light, once, and
       lets it go: one at a time, three times at most in a visit to a room, and never the hidden vials or a way out. */
    function gleams() {
      var known = {}, room = null, left = 0, next = 0, WAIT = 9000, AGAIN = 16000;
      stage.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('.h-hot, .h-prop'); if (b) known[b.getAttribute('aria-label')] = 1; }, true);
      setInterval(function () {
        if (!inside || busy || document.hidden) return; var R = window.PeculiariumRooms, now = Date.now(), at = (R && R.current()) || 'study';
        if (at !== room) { room = at; left = 3; next = now + WAIT; touchedAt = now; return; }
        if (left < 1 || now < next || now - touchedAt < WAIT || noteEl.classList.contains('on') || cardOpen() || document.querySelector('.rm-fade')) return;
        if ([].some.call(stage.querySelectorAll('.h-glint'), shown)) return;      // something is already asking
        var face = faces[facing()], set = [].filter.call(face.querySelectorAll('.h-hot:not(.h-vial):not(.rm-exit):not(.h-wip)'), function (b) {
          if (!shown(b) || known[b.getAttribute('aria-label')]) return false; var r = b.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
          return r.width < innerWidth * .8 && x > innerWidth * .1 && x < innerWidth * .9 && y > innerHeight * .08 && y < innerHeight * .82;
        });
        if (!set.length) return; var b = set[Math.floor(Math.random() * set.length)];
        known[b.getAttribute('aria-label')] = 1; left--; next = now + AGAIN; try { window.dispatchEvent(new CustomEvent('pec-gleam', { detail: b.getAttribute('aria-label') })); } catch (e) {}
        var g = el('span', 'h-gleam', b); g.setAttribute('aria-hidden', 'true'); setTimeout(function () { g.remove(); }, 2700);
      }, 1000);
    }

    var formEl = null;
    function letterForm() {
      if (formEl) return;
      formEl = el('div', 'h-letter', stage);
      formEl.innerHTML = '<form class="h-paper" autocomplete="off">' +
        '<h2>A note for Miss Pickman</h2>' +
        '<label for="h-msg" class="sr-only">Your note</label><textarea id="h-msg" maxlength="1000" rows="6" placeholder="Dear Miss Pickman,"></textarea>' +
        '<label for="h-name">Sign it, if you like</label><input id="h-name" maxlength="40" placeholder="(you may stay a mystery)">' +
        '<input class="h-hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">' +
        '<p class="h-small">Only Petunia (and Marie) will read it. Please leave out addresses and phone numbers.</p>' +
        '<p class="h-err" role="alert"></p>' +
        '<div class="h-btns"><button type="button" class="h-cancel">Not now</button><button type="submit">Post it through the slot</button></div></form>';
      var f = formEl.querySelector('form'), msg = f.querySelector('#h-msg'), nm = f.querySelector('#h-name'), err = f.querySelector('.h-err');
      formEl.addEventListener('pointerdown', function (e) { e.stopPropagation(); });   // typing isn't turning
      f.querySelector('.h-cancel').addEventListener('click', closeForm);
      msg.addEventListener('input', function () { err.textContent = ''; });
      f.addEventListener('submit', function (e) {
        e.preventDefault();
        if (msg.value.trim().length < 2) { err.textContent = 'Write something first, dear.'; msg.focus(); return; }
        var T = window.PeculiariumTraces, api = T && T.api();
        var send = api ? Promise.resolve(api) : fetch('data/notes.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) { return String(c.api_url || '').replace(/\/$/, ''); });
        f.classList.add('sending');
        send.then(function (a) {
          return fetch(a + '/letter', { method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ vid: T ? T.vid() : '', name: nm.value, message: msg.value, trail: T ? T.trail() : {}, website: f.querySelector('.h-hp').value }) });
        }).then(function (r) { return r.json().then(function (j) { return { ok: r.ok && j.ok, j: j }; }); }).then(function (res) {
          f.classList.remove('sending');
          if (!res.ok) { err.textContent = (res.j && res.j.error) || 'The slot is stuck. Try again in a moment.'; return; }
          formEl.classList.add('posted'); thunk(300, 0, .06); thunk(180, .25, .09);
          try { window.dispatchEvent(new CustomEvent('pec-find', { detail: 'posted a letter' })); } catch (er) {}
          setTimeout(function () { closeForm(); say('Received. I read everything, eventually.'); }, 900);
        }).catch(function () { f.classList.remove('sending'); err.textContent = 'The slot is stuck. Try again in a moment.'; });
      });
      setTimeout(function () { formEl && formEl.classList.add('on'); msg.focus(); }, 20);
    }
    function closeForm() { if (!formEl) return; var x = formEl; formEl = null; x.classList.remove('on'); setTimeout(function () { x.remove(); }, 350); }

    /* ---------- sound: a latch going in and out, the house's ticking clock, a knock ---------- */
    var ac = null;
    function audio() { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); } catch (e) {} return ac; }
    function thunk(f, t, v) {
      var c = audio(); if (!c) return; var t0 = c.currentTime + (t || 0);
      var o = c.createOscillator(), g = c.createGain(); o.type = 'square'; o.frequency.setValueAtTime(f, t0); o.frequency.exponentialRampToValueAtTime(f * .4, t0 + .08);
      var flt = c.createBiquadFilter(); flt.type = 'lowpass'; flt.frequency.value = 900;
      g.gain.setValueAtTime(v || .12, t0); g.gain.exponentialRampToValueAtTime(.0001, t0 + .14);
      o.connect(flt); flt.connect(g); g.connect(c.destination); o.start(t0); o.stop(t0 + .16);
    }
    var crackT = 0;
    function crackle(level) {                        // a few pops of a wood fire
      var c = audio(); if (!c) return;
      var n = Math.round(3 + Math.random() * 5 * (level || 1));
      for (var k = 0; k < n; k++) {
        var t0 = c.currentTime + Math.random() * 0.9, len = 0.01 + Math.random() * 0.03;
        var b = c.createBuffer(1, Math.ceil(c.sampleRate * len), c.sampleRate), dd = b.getChannelData(0);
        for (var i = 0; i < dd.length; i++) dd[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / dd.length, 3);
        var src = c.createBufferSource(), g = c.createGain(), f = c.createBiquadFilter();
        src.buffer = b; f.type = 'highpass'; f.frequency.value = 900 + Math.random() * 2500;
        g.gain.value = (0.04 + Math.random() * 0.08) * (level || 1);
        src.connect(f); f.connect(g); g.connect(c.destination); src.start(t0);
      }
    }
    function fireLoop() {
      clearTimeout(crackT); if (!inside || !FIRE_OPEN || calm()) return;
      crackle(lastFacing === 'right' ? .9 : .25);
      crackT = setTimeout(fireLoop, 700 + Math.random() * 900);
    }
    function latch() { thunk(220, 0, .1); thunk(140, .12, .14); }
    function jingle() {
      var c = audio(); if (!c) return;
      for (var i = 0; i < 7; i++) {
        var t0 = c.currentTime + i * .045 + Math.random() * .03, o = c.createOscillator(), g = c.createGain();
        o.type = 'triangle'; o.frequency.value = 2600 + Math.random() * 2600;
        g.gain.setValueAtTime(.05, t0); g.gain.exponentialRampToValueAtTime(.0001, t0 + .22);
        o.connect(g); g.connect(c.destination); o.start(t0); o.stop(t0 + .24);
      }
    }
    function knock() { thunk(120, 0, .16); thunk(110, .18, .14); }
    // the ticking clock, quieter now (16 Dec, Marie), and it can be hushed with the little clock button (kept in pec-clock-off)
    var TICK = .14;
    function hushed() { return window.PeculiariumKeep.settings.get('clock') === false; }
    function ambience(on) {
      if (on && hushed()) on = false;
      if (on) {
        if (!tone) { tone = new Audio('assets/audio/cabinet-room-tone.mp3'); tone.loop = true; }
        tone.volume = 0; var p = tone.play(); if (p && p.catch) p.catch(function () {});
        var v = 0, f = setInterval(function () { v = Math.min(TICK, v + .02); tone.volume = v; if (v >= TICK) clearInterval(f); }, 120);
      } else if (tone) {
        var w = tone.volume, g = setInterval(function () { w = Math.max(0, w - .05); tone.volume = w; if (w <= 0) { clearInterval(g); tone.pause(); } }, 60);
      }
    }

    /* ---------- looking around ---------- */
    function size() {
      var vw = innerWidth, vh = innerHeight;
      S = Math.round(Math.min(vw, vh * .98, 900)); HH = Math.round(S * SH / SW);
      LIFT = vh > vw * 1.3 ? Math.round((vh - HH) / 2 * .65) : 0;   // tall phones: pull the room up so there's no empty band above it
      stage.style.setProperty('--S', S + 'px'); stage.style.setProperty('--H', HH + 'px');
      // 17 Dec (Marie: "why does the floor bend upwards?"): the lift used to move the box itself, so the eye was no longer in its
      // middle and the floor and walls stopped meeting. Now the eye and the box move up together: a lens shift, no bending.
      stage.style.perspectiveOrigin = '50% calc(50% - ' + LIFT + 'px)';
      if (cube) cube.style.top = 'calc(50% - ' + LIFT + 'px)';
    }
    // zoom (pinch, or the mouse wheel) narrows the view instead of letting the browser magnify the page
    var zoom = 1, tZoom = 1, ZMAX = 2.8, ZMIN = .75,   /* ZMIN: pull back for a wider view (21 Dec, Marie: "a little ability to pull back") */ unzoomBtn = null, lastTap = 0, lastCam = '', lastP = 0;
    function straighten() { dragPitch = 0; if (gyro) gyroOff = gyro.pitch; }   // eye level again, however the phone is held (16 Dec)
    function pitchLimit() { return 44 + Math.max(0, tZoom - 1) * 14; }      // zoomed in, you can look further up and down
    function render() {
      yaw += (tYaw - yaw) * .18; pitch += (tPitch - pitch) * .18; zoom += (tZoom - zoom) * .2;
      if (unzoomBtn) { var tilted = Math.abs(pitch) > 8;   /* 21 Dec, Marie: even a small tilt can feel like floating above the room, so offer it sooner */ unzoomBtn.classList.toggle('on', tZoom > 1.05 || tZoom < .95 || tilted); var lab = tZoom > 1.05 ? 'Zoom out' : tZoom < .95 ? 'Normal view' : 'Straighten up'; if (unzoomBtn.textContent !== lab) unzoomBtn.textContent = lab; }
      if (Math.abs(tYaw - yaw) < .02) yaw = tYaw; if (Math.abs(tPitch - pitch) < .02) pitch = tPitch; if (Math.abs(tZoom - zoom) < .001) zoom = tZoom;
      // the lens (16 Dec, Marie: "very Alice in Wonderland"). A flat-wall 3D view stretches badly past about 50 degrees off centre.
      // Up and down: never wider than ~100 degrees (tall phones). Across: the view is framed at ~100 degrees with soft dark sides (lens frame below),
      // instead of the old 120-degree fisheye on wide screens.
      var base = Math.max(S / 2, innerHeight * .42), lens = Math.round(base * 1.19);
      // 21 Dec (Marie, on a PC: "black on either side of the screen"): on a landscape screen, fill the full width at about 100 degrees
      // across, and trim the height instead (about 65 degrees on 16:9), as first-person games do. Never narrower than ~55 degrees
      // top to bottom on very wide monitors. Only a soft shadow at the very edges. Phones held upright are unchanged.
      if (innerWidth > innerHeight * 1.05) { base = Math.min(innerWidth * .42, innerHeight * .96); lens = Math.round(innerWidth / 2 + 10); }
      var p = Math.round(base * zoom * 10) / 10;
      // only touch the page when the view has actually moved: every change restyles hundreds of tiles, which an iPad feels (11 Dec)
      var cam = 'translateZ(' + (p - 2) + 'px) rotateX(' + (Math.round(pitch * 20) / 20) + 'deg) rotateY(' + (Math.round(yaw * 20) / 20) + 'deg)';
      if (p !== lastP) { lastP = p; stage.style.perspective = p + 'px'; stage.style.setProperty('--lens', lens + 'px'); }
      // the camera goes on every face, not on the box: a box turned edge-on can't be tapped through
      if (cam !== lastCam) { lastCam = cam; cube.style.setProperty('--cam', cam); }
    }
    function loop() {
      tYaw = dragYaw + (gyroOn && gyro ? gyro.yaw : 0);
      var lim = pitchLimit() + 5;
      if (gyroOn && gyro) { var over = dragPitch + gyro.pitch - gyroOff; if (Math.abs(over) > lim) gyroOff += (over - (over > 0 ? lim : -lim)) * .04; }   // held well up or down for a while: quietly re-centre, so you're never stuck looking at the floor
      tPitch = Math.max(-lim, Math.min(lim, dragPitch + (gyroOn && gyro ? gyro.pitch - gyroOff : 0)));
      render(); raf = inside ? requestAnimationFrame(loop) : 0;
      var f = facing(); if (f !== lastFacing) { lastFacing = f; try { window.dispatchEvent(new CustomEvent('pec-facing', { detail: f })); } catch (e) {} }
    }
    function facing() { var a = ((Math.round(yaw / 90) % 4) + 4) % 4; return ['front', 'right', 'back', 'left'][a]; }
    function dragging() {
      var down = null, moved = false, pts = {}, pinch = null;
      function two() { var k = Object.keys(pts); return k.length >= 2 ? [pts[k[0]], pts[k[1]]] : null; }
      stage.addEventListener('pointerdown', function (e) {
        if (e.target.closest('.h-out, .h-turn, .h-note a, .h-letter, .soc-ov')) return;
        if (e.isPrimary) { pts = {}; pinch = null; }             // a new gesture: forget any finger we never heard lift (it made one-finger looks zoom)
        pts[e.pointerId] = { x: e.clientX, y: e.clientY };
        var t = two();
        if (t && magnified()) { pinch = null; down = null; moved = true; return; }   // two fingers shrink the page itself first
        if (t) { pinch = { d: Math.hypot(t[0].x - t[1].x, t[0].y - t[1].y), z: tZoom }; down = null; moved = true; return; }
        down = { x: e.clientX, y: e.clientY, yaw: dragYaw, pitch: dragPitch, id: e.pointerId }; moved = false;
      });
      stage.addEventListener('pointermove', function (e) {
        if (pts[e.pointerId]) { pts[e.pointerId].x = e.clientX; pts[e.pointerId].y = e.clientY; }
        if (pinch) { var t = two(); if (t) { var d = Math.hypot(t[0].x - t[1].x, t[0].y - t[1].y); tZoom = Math.max(ZMIN, Math.min(ZMAX, pinch.z * d / Math.max(20, pinch.d))); } return; }
        if (!down || e.pointerId !== down.id) return;
        var dx = e.clientX - down.x, dy = e.clientY - down.y;
        if (!moved && Math.hypot(dx, dy) < 8) return;
        if (!moved) { moved = true; try { stage.setPointerCapture(e.pointerId); } catch (er) {} stage.classList.add('grabbing');
          if (gyroOn && gyro) { var gp = gyro.pitch - gyroOff, l0 = pitchLimit(); dragPitch = Math.max(-l0, Math.min(l0, dragPitch + gp)); gyroOff = gyro.pitch; down.pitch = dragPitch; } }   // the finger takes over the tilt from here
        var k = 90 / (S * .9) / tZoom;                            // a wall-width drag turns about a quarter (less when zoomed in)
        var lim = pitchLimit();
        dragYaw = down.yaw - dx * k; dragPitch = Math.max(-lim, Math.min(lim, down.pitch + dy * k * .8));
      });
      // a way back out of a zoom: the 'Zoom out' button, or double-tap anywhere in the room
      unzoomBtn = el('button', 'h-unzoom', stage); unzoomBtn.type = 'button'; unzoomBtn.textContent = 'Zoom out';
      unzoomBtn.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
      unzoomBtn.addEventListener('click', function (e) { e.stopPropagation(); tZoom = 1; pinch = null; pts = {}; straighten(); });
      function up(e) {
        if (!moved && !pinch && pts[e.pointerId] && Object.keys(pts).length === 1) {
          var now = Date.now(); if (now - lastTap < 320) { tZoom = 1; straighten(); } lastTap = now;
        }
        delete pts[e.pointerId];
        if (pinch && !two()) { pinch = null; setTimeout(function () { moved = false; }, 0); }
        if (moved && !pinch) { stage.classList.remove('grabbing'); setTimeout(function () { moved = false; }, 0); }
        down = null;
      }
      window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);   // on the window, so a lift over a card still counts
      stage.addEventListener('click', function (e) { if (moved) { e.stopPropagation(); e.preventDefault(); } }, true);
      stage.addEventListener('wheel', function (e) { if (!inside || formEl) return; e.preventDefault(); tZoom = Math.max(ZMIN, Math.min(ZMAX, tZoom * Math.exp(-e.deltaY * .0015))); }, { passive: false });
      // keep the browser itself from magnifying the page while you're inside (two fingers zoom the view instead)
      document.addEventListener('touchmove', function (e) { if (inside && !formEl && e.touches.length > 1 && !magnified()) e.preventDefault(); }, { passive: false });
      document.addEventListener('gesturestart', function (e) { if (inside && !magnified()) e.preventDefault(); });
      window.PeculiariumHouse && (window.PeculiariumHouse.zoomBy = function (f) { tZoom = Math.max(ZMIN, Math.min(ZMAX, tZoom * f)); });
      window.PeculiariumHouse && (window.PeculiariumHouse.zoom = function (z) { tZoom = Math.max(ZMIN, Math.min(ZMAX, z)); });
    }
    // turning the phone: where the back of the phone points, relative to where it pointed when you came in
    function orient(e) {
      if (e.alpha == null) return;
      var r = Math.PI / 180, a = e.alpha * r, b = e.beta * r, g = e.gamma * r;
      var x = -Math.sin(g) * Math.cos(a) - Math.cos(g) * Math.sin(b) * Math.sin(a);
      var y = -Math.sin(g) * Math.sin(a) + Math.cos(g) * Math.sin(b) * Math.cos(a);
      var z = -Math.cos(g) * Math.cos(b);
      var head = Math.atan2(x, y) / r, elev = Math.asin(Math.max(-1, Math.min(1, z))) / r;
      // 16 Dec (Marie, phone on the bed): lying flat, the phone points at the ceiling or the floor and its heading means nothing.
      // So while it's flat the room holds still, and "straight ahead" is taken only once the phone is held up.
      if (Math.abs(elev) > 60) { if (gyro) gyro.flat = true; return; }
      if (gyro && gyro.flat) { gyro.flat = false; gyro.h0 = head - gyro.yaw; gyro.raw = gyro.yaw; }   // picked up again: carry on from where the view was, no jump
      if (!gyro) { gyro = { h0: head, yaw: 0, pitch: 0, raw: 0 }; gyroOff = elev; }   // however you're holding it when you first raise it counts as looking straight ahead
      var dh = head - gyro.h0; dh = ((dh + 540) % 360) - 180;             // unwrap
      var cont = gyro.raw + (((dh - gyro.raw + 540) % 360) - 180);       // keep turning past 180 smoothly
      gyro.raw = cont; if (Math.abs(cont - gyro.yaw) > .25) gyro.yaw = cont; if (Math.abs(elev - gyro.pitch) > .25) gyro.pitch = elev;   // a steady hand shouldn't redraw the room
    }
    function askGyro() {
      if (calm() || !window.DeviceOrientationEvent) return;
      function on() { gyroOn = true; gyro = null; gyroOff = 0; window.addEventListener('deviceorientation', orient); }
      if (typeof DeviceOrientationEvent.requestPermission === 'function') {
        DeviceOrientationEvent.requestPermission().then(function (s) { if (s === 'granted') on(); }).catch(function () {});
      } else on();
    }

    /* ---------- in and out ---------- */
    function frontRect() { return { left: (innerWidth - S) / 2, top: (innerHeight - HH) / 2 - LIFT, width: S, height: HH }; }
    function flipFrom(r) {
      var f = frontRect(), k = r.width / f.width;
      var dx = (r.left + r.width / 2) - innerWidth / 2, dy = (r.top + r.height / 2) - innerHeight / 2;
      return 'translate(' + dx + 'px,' + dy + 'px) scale(' + k + ')';
    }
    // The phone's own page zoom (a pinch or double-tap before stepping in) pushed Step out and the arrows off the
    // screen, and inside the house that pinch is blocked, so there was no way back (Marie, 11 Dec). Changing the
    // viewport's maximum-scale snaps the browser back to normal size; it goes back to the usual one on the way out.
    var vpMeta = document.querySelector('meta[name="viewport"]'), vpWas = vpMeta ? vpMeta.getAttribute('content') : '';
    function unmagnify(on) {
      if (!vpMeta) return;
      vpMeta.setAttribute('content', on ? 'width=device-width, initial-scale=1, maximum-scale=1' : vpWas);
    }
    function magnified() { return !!(window.visualViewport && visualViewport.scale > 1.02); }
    function pinOut() {                         // if the page is still magnified, keep Step out on the visible part
      var vv = window.visualViewport, o = stage && stage.querySelector('.h-out');
      if (stage) stage.classList.toggle('magnified', inside && magnified());   // CSS lets the browser's own pinch through then
      if (!o || !vv) return;
      if (inside && vv.scale > 1.02) { o.style.transformOrigin = '0 0'; o.style.transform = 'translate(' + vv.offsetLeft + 'px,' + vv.offsetTop + 'px) scale(' + (1 / vv.scale) + ')'; }
      else o.style.transform = '';
    }
    if (window.visualViewport) { visualViewport.addEventListener('resize', pinOut); visualViewport.addEventListener('scroll', pinOut); }
    function enter() {
      if (inside || busy) return; busy = true;
      unmagnify(true); setTimeout(pinOut, 400);
      askGyro();                                  // must be asked inside the tap, for iPhones
      if (!stage) build();
      store('pec-house-seen', '1');
      var r = study.getBoundingClientRect();
      holder = document.createElement('div'); holder.className = 'study-holder'; holder.style.height = r.height + 'px';
      study.parentNode.insertBefore(holder, study);
      size(); yaw = tYaw = dragYaw = 0; pitch = tPitch = dragPitch = 0; zoom = tZoom = 1; gyro = null;
      render();
      faces.front.appendChild(study);
      document.body.classList.add('in-house'); stage.classList.add('open');
      inside = true; lastFacing = ''; loop(); latch(); ambience(true); fireLoop();
      if (window.PeculiariumAtmos) window.PeculiariumAtmos.set('study', stage);   // dust in the lamplight (atmos.js)
      // first time in the study: the landlady's tenancy agreement (the games you'd like to be part of). Asked once; changed at the gaming table.
      setTimeout(function () { var G = window.PeculiariumGames; if (inside && G && !G.signed()) G.agreement(function (how) {
        say(how === 'later' ? 'As you like. The gaming table is by the bookcase, whenever you want it.' : 'Signed. Welcome to the house. The gaming table is by the bookcase, if you change your mind.');
      }); }, 2200);
      try { history.pushState({ pecHouse: 1 }, '', location.pathname + location.search + '#study'); } catch (e) {}
      var quick = calm();
      world.style.transition = 'none'; world.style.transform = flipFrom(r);
      stage.classList.remove('lit'); veil.style.opacity = 0;
      requestAnimationFrame(function () { requestAnimationFrame(function () {
        world.style.transition = quick ? 'none' : 'transform 1.1s cubic-bezier(.55,0,.2,1)';
        world.style.transform = 'none'; veil.style.opacity = 1; stage.classList.add('lit');
        setTimeout(function () {
          busy = false; stage.focus && stage.setAttribute('tabindex', '-1'); stage.focus && stage.focus();
          if (!store('pec-house-turned') && !quick) {           // show, don't tell: the view drifts to say "this turns"
            store('pec-house-turned', '1');
            var steps = [[-28, 900], [24, 1700], [0, 1300]], i = 0;
            (function next() { if (i >= steps.length || !inside) return; dragYaw = steps[i][0]; setTimeout(next, steps[i++][1]); })();
          }
        }, quick ? 50 : 1150);
      }); });
    }
    function leave() {
      if (!inside || busy) return; busy = true; closeForm();
      unmagnify(false);
      try { window.dispatchEvent(new CustomEvent('pec-house-leave')); } catch (e) {}
      if (window.PeculiariumAtmos) window.PeculiariumAtmos.set(null);
      stage.classList.remove('guest', 'gdark');
      gyroOn = false; window.removeEventListener('deviceorientation', orient);
      var quick = calm();
      dragYaw = Math.round(yaw / 360) * 360; dragPitch = 0; tZoom = 1;   // turn back to face the desk by the short way
      setTimeout(function () {
        latch(); ambience(false);
        var r = holder.getBoundingClientRect();
        stage.classList.remove('lit'); veil.style.opacity = 0;
        world.style.transition = quick ? 'none' : 'transform .9s cubic-bezier(.5,0,.3,1)';
        world.style.transform = flipFrom(r);
        setTimeout(function () {
          inside = false; cancelAnimationFrame(raf);
          holder.parentNode.insertBefore(study, holder); holder.remove();
          stage.classList.remove('open'); document.body.classList.remove('in-house');
          world.style.transition = 'none'; world.style.transform = 'none'; noteEl.classList.remove('on');
          busy = false; key.focus();
        }, quick ? 30 : 920);
      }, quick ? 0 : 650);
    }
    window.addEventListener('popstate', function () { if (inside) leave(); });
    window.PeculiariumHouse = { enter: enter, leave: leave };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

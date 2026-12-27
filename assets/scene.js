/* Petunia's study: the scene around the jar portrait on the home page.
   A desk at a window. Things on it change by the day (Boston time), more on weekends, and for holidays.
   Most things answer a tap. Art: assets/scene/*.png, drawn by tools/scene_art.py.
   Coordinates below are "design pixels" on an 824 x 820 canvas (2x a 412px phone). */
(function () {
  var header = document.querySelector('header.site .wrap');
  var jarImg = document.querySelector('header.site .medallion');
  if (!header || !jarImg || jarImg.classList.contains('small')) return;
  var SW = 824, SH = 820, A = 'assets/scene/';
  var html = document.documentElement;
  var calm = function () { return html.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); };

  /* ---------- Boston date and time ---------- */
  function boston() {
    var d = new Date(), o = {};
    try {
      new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', second: 'numeric', weekday: 'short', hourCycle: 'h23' })
        .formatToParts(d).forEach(function (p) { o[p.type] = p.value; });
    } catch (e) { o = { year: d.getFullYear(), month: d.getMonth() + 1, day: d.getDate(), hour: d.getHours(), minute: d.getMinutes(), second: d.getSeconds(), weekday: ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][d.getDay()] }; }
    var y = +o.year, m = +o.month, day = +o.day;
    var fake = /[?&]scene-day=(\d{4})-(\d{2})-(\d{2})/.exec(location.search);   // preview any day's desk
    if (fake) { y = +fake[1]; m = +fake[2]; day = +fake[3]; o.weekday = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'][new Date(Date.UTC(y, m - 1, day)).getUTCDay()]; }
    return { y: y, m: m, d: day, h: +o.hour, min: +o.minute, s: +o.second, wd: o.weekday,
      dayNum: Math.floor(Date.UTC(y, m - 1, day) / 864e5) };
  }
  var T = boston();
  window.PeculiariumScene = window.PeculiariumScene || {}; window.PeculiariumScene.T = T;   // potions.js reads the day too
  var weekend = T.wd === 'Sat' || T.wd === 'Sun';
  function pick(list, salt, every) { var n = Math.floor(T.dayNum / (every || 1)); var h = Math.abs(Math.sin(n * 12.9898 + salt * 78.233) * 43758.5453); return list[Math.floor((h % 1) * list.length)]; }
  var season = (T.m === 12 || (T.m === 1 && T.d <= 6)) ? 'winter' : (T.m === 10 ? 'halloween' : (T.m === 2 && T.d <= 14 ? 'valentine' : ''));

  /* ---------- building blocks ---------- */
  var study = document.createElement('div');
  study.className = 'study' + (weekend ? ' weekend' : '') + (season ? ' st-' + season : '');
  study.setAttribute('role', 'group');
  study.setAttribute('aria-label', "Petunia's study. Tap things on the desk, the shelf and the window.");
  function pct(v, of) { return (v / of * 100) + '%'; }
  // place by centre x, bottom y and width (all design pixels)
  function place(el, x, yb, w) { el.style.left = pct(x - w / 2, SW); el.style.bottom = pct(SH - yb, SH); el.style.width = pct(w, SW); return el; }
  // the heavy sprites are served as WebP (tools/webp_sprites.py makes them from the PNGs; re-run it after re-rendering one)
  var WEBP = {'backdrop': 1, 'backdrop-weekend': 1, 'stool': 1, 'org-kidney': 1, 'jar-l-back': 1, 'jar-l-front': 1, 'tv': 1};
  function img(src, cls) { var i = document.createElement('img'); i.src = A + src + (WEBP[src] ? '.webp?v=1' : '.png?v=3d1'); i.alt = ''; i.draggable = false; if (cls) i.className = cls; return i; }
  function thing(name, label, x, yb, w, src) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'st st-' + name; b.setAttribute('aria-label', label);
    if (src) b.appendChild(img(src));
    study.appendChild(place(b, x, yb, w)); return b;
  }
  var noteEl = null, noteTimer = null;
  function note(text, near, html_) {
    if (!noteEl) { noteEl = document.createElement('div'); noteEl.className = 'st-note'; noteEl.setAttribute('role', 'status'); study.appendChild(noteEl); }
    if (html_) noteEl.innerHTML = text; else noteEl.textContent = text;
    var r = near.getBoundingClientRect(), s = study.getBoundingClientRect();
    var cx = (r.left + r.width / 2 - s.left) / s.width * 100;
    var half = noteEl.offsetWidth / s.width * 50 + 2;            // keep the whole note inside the picture
    half = Math.min(50, Math.max(22, half));
    noteEl.style.left = Math.min(100 - half, Math.max(half, cx)) + '%';
    noteEl.style.bottom = Math.min(80, (s.bottom - r.top) / s.height * 100 + 2) + '%';
    noteEl.classList.add('on'); clearTimeout(noteTimer);
    noteTimer = setTimeout(function () { noteEl.classList.remove('on'); }, html_ ? 6500 : 4200);
  }
  // little lights laid over a picture (tree, garland): they twinkle softly, and glow properly once the candle's out (Marie, 8 Dec)
  function lights(el, ratio, pts, cls) {
    var L = document.createElement('span'); L.className = 'st-lights ' + cls; L.setAttribute('aria-hidden', 'true');
    L.style.left = el.style.left; L.style.bottom = el.style.bottom; L.style.width = el.style.width; L.style.aspectRatio = ratio;
    L.innerHTML = pts.map(function (p, i) { return '<i class="' + (p[2] || '') + '" style="left:' + p[0] + '%;top:' + p[1] + '%;animation-delay:-' + ((i * 0.73) % 2.6).toFixed(2) + 's"></i>'; }).join('');
    study.appendChild(L); return L;
  }
  function cycle(list, key) { var i = 0; try { i = (+sessionStorage.getItem(key) || 0); sessionStorage.setItem(key, i + 1); } catch (e) { i = Math.floor(Math.random() * list.length); } return list[i % list.length]; }
  var ac = null;
  function audio() { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); } catch (e) {} return ac; }
  function chime(n) {
    var c = audio(); if (!c) return;
    for (var k = 0; k < (n || 1); k++) [1, 2.76, 5.4].forEach(function (mult, j) {
      var o = c.createOscillator(), g = c.createGain(), t0 = c.currentTime + k * 0.9;
      o.frequency.value = 880 * mult; g.gain.setValueAtTime(0.08 / (j + 1), t0); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 1.6);
      o.connect(g); g.connect(c.destination); o.start(t0); o.stop(t0 + 1.7);
    });
  }
  function hush(except) { document.querySelectorAll('audio, video').forEach(function (m) { if (m !== except && !m.muted) try { m.pause(); } catch (e) {} }); }

  /* ---------- the window: sky, moon, weather, branch, raven ---------- */
  var sky = document.createElement('div'); sky.className = 'st-sky';
  sky.style.left = pct(430, SW); sky.style.top = pct(80, SH); sky.style.width = pct(370, SW); sky.style.height = pct(468, SH);
  // the real Boston sky (sky.js, 17 Dec 2026): the study window looks south, where the moon and the planets cross; the sun's real height
  // sets the colour, and the stars, planets, moon, cloud, rain and snow are the real ones
  var tod = window.PecSky ? window.PecSky.phase() : 'night';
  sky.classList.add('sky-' + tod);
  if (window.PecSky) window.PecSky.paint(sky, { flat: { az: 180, alt: 24, hfov: 58 }, rect: [0, 0, 370, 468], moon: 17 });
  study.appendChild(sky);
  if (/[?&]frost=1/.test(location.search)) study.classList.add('wx-freezing');
  var wx = document.createElement('div'); wx.className = 'st-wx'; sky.appendChild(wx);
  var branch = img('branch', 'st-branch'); branch.src = A + 'branch.png?v=3d2';   // re-rendered 21 Dec: thick end behind the right curtain
  study.appendChild(place(branch, 690, 268, 300));
  var ledge = img('snowledge', 'st-ledge'); study.appendChild(place(ledge, 615, 552, 370));
  var raven = thing('raven', 'A raven on the window ledge', 735, 548, 104, 'raven');
  raven.classList.add('away');
  raven.addEventListener('click', function () { raven.classList.add('fly'); setTimeout(function () { raven.classList.remove('fly'); raven.classList.add('away'); }, 1400); });
  function ravenVisit() { if (!raven.classList.contains('away') || calm() || (typeof spider !== 'undefined' && !spider.classList.contains('up'))) return; raven.classList.remove('away'); setTimeout(function () { if (!raven.classList.contains('fly')) raven.classList.add('away'); }, 20000 + Math.random() * 25000); }
  if (Math.random() < 0.6) setTimeout(ravenVisit, 4000 + Math.random() * 12000);
  setInterval(function () { if (Math.random() < 0.25) ravenVisit(); }, 30000);

  function applyWeather(cur) {
    if (!cur) return;
    var c = cur.weather_code, t = cur.temperature_2m, w = cur.wind_speed_10m;
    var kind = c >= 95 ? 'storm' : (c >= 71 && c <= 77) || c === 85 || c === 86 ? 'snow' : (c >= 51 && c <= 67) || (c >= 80 && c <= 82) ? 'rain' : (c === 45 || c === 48) ? 'fog' : c === 3 ? 'overcast' : '';
    if (kind) study.classList.add('wx-' + kind);
    if (w >= 18) study.classList.add('wx-windy');
    if (t <= 32 || kind === 'snow') study.classList.add('wx-freezing');
    // (rain and snow in the window are drawn by sky.js)
    Array.prototype.forEach.call(wx.children, function (e, i) { e.style.left = (Math.random() * 100) + '%'; e.style.animationDelay = (Math.random() * 3) + 's'; e.style.animationDuration = (kind === 'snow' ? 4 + Math.random() * 3 : 0.7 + Math.random() * 0.5) + 's'; });
  }
  (function weather() {
    if (window.PecSky) return window.PecSky.wx(applyWeather);
    var cached = null;
    try { cached = JSON.parse(sessionStorage.getItem('pec-weather') || 'null'); } catch (e) {}
    if (cached && Date.now() - cached.at < 30 * 60 * 1000) return applyWeather(cached.cur);
  })();

  /* ---------- the room itself ---------- */
  study.appendChild(img(weekend ? 'backdrop-weekend' : 'backdrop', 'st-backdrop'));
  if (season === 'winter') {
    var gar = place(img('garland', 'st-garland'), 610, 118, 400); study.appendChild(gar);
    lights(gar, '400 / 60', [[3.5,38],[7,45],[10.5,49],[14,50],[17.8,49],[21.5,48],[25,46],[28.5,40],[32,32],[35.5,25],[39.2,18],[42.7,13],[46.2,9],[50,8],[53.5,9],[57,12],[60.5,17],[64,23],[67.8,29],[71.4,38],[75,46],[78.5,50],[82,52],[85.6,51],[89.2,50],[92.7,45],[96.2,38]], 'st-fairy');
  }

  // the portrait: the jar medallion, hung on the wall by a wire
  var wire = document.createElement('span'); wire.className = 'st-wire'; wire.innerHTML = '<svg viewBox="0 0 250 90" preserveAspectRatio="none"><path d="M60 88 L125 6 L190 88" fill="none" stroke="#a8823e" stroke-width="3"/><circle cx="125" cy="6" r="5" fill="#c9a063"/></svg>';
  study.appendChild(place(wire, 200, 150, 220));
  var portrait = document.createElement('div'); portrait.className = 'st-portrait';
  study.appendChild(place(portrait, 200, 400, 250));
  function hang() {
    var wrap = jarImg.parentNode.classList.contains('jar-wrap') ? jarImg.parentNode : jarImg;
    portrait.appendChild(wrap);
  }
  thing('plate', 'A brass plate: No. 1', 200, 432, 66, 'plate').addEventListener('click', function (e) { note('Specimen No. 1. The first thing I ever kept. It kept me back.', e.currentTarget); });

  // wall gallery
  var silP = thing('silp', 'A silhouette of Petunia', 378, 186, 66, 'sil-p');
  var silA = thing('sila', 'A silhouette of Atticus', 378, 292, 66, 'sil-a');
  [silP, silA].forEach(function (b) { b.addEventListener('click', function () { silP.classList.toggle('turned'); silA.classList.toggle('turned'); }); });
  thing('wreath', 'A Victorian mourning wreath, its flowers made from the hair of dead relatives', 40, 300, 76, 'wreath').addEventListener('click', function (e) { note(cycle(['A mourning wreath. Every flower is made of hair, cut from the family’s dead and woven into loops. Victorians did this to keep their people close.', 'Four generations of Pickmans, in their own hair. Please don’t touch it. They notice.'], 'st-wreath'), e.currentTarget); });

  // the shelf under the portrait
  thing('bottles', 'Apothecary bottles: laudanum, arsenic and tonic', 345, 472, 96, 'bottles').addEventListener('click', function (e) {
    note(cycle(['Arsenic. It’s what made Victorian wallpaper that lovely green. Lick at your own risk.', 'Laudanum. For guests who won’t leave.', 'Petunia’s Patent Tonic. Do not ask what’s in it. I’ve stopped asking.'], 'st-bottles'), e.currentTarget);
  });
  // one slot on the left of the shelf; under the jar, a little wooden stand for the jar's scarf and hat (cold days) or its fan (hot days) (Marie, 8 Dec: the shell's gone)
  var SHELF = ['belljar', 'phreno', 'skull'];
  shelfThing(pick(SHELF, 1, 3), 140);
  // under the jar: a miniature steamer trunk for the jar ghost's weather things (Marie, 11 Dec: "a tiny trunk... clothes for the weather").
  // Closed most days. On cold days its lid stands open with the scarf and hat; on hot days, the little fan; on wet days, an umbrella.
  var stand = thing('stand', 'A miniature trunk under the jar: weather things', 262, 472, 96);
  stand.innerHTML = '<svg viewBox="0 0 96 52" aria-hidden="true">' +
    '<g class="trk-open"><path d="M8 24 L14 3 Q48 -3 82 3 L88 24 Z" fill="#3a1c12" stroke="#1a0c06" stroke-width="1.5"/><path d="M14 22 L18 7 Q48 2 78 7 L82 22 Z" fill="#7a2a2a"/><path d="M20 20 L22 10 M74 20 L72 10" stroke="#b08a40" stroke-width="1"/></g>' +
    '<rect class="st-stand-mouth" x="6" y="24" width="84" height="5" fill="#140a05"/>' +
    '<rect x="4" y="26" width="88" height="24" rx="2" fill="#4a2616" stroke="#1a0c06" stroke-width="1.5"/>' +
    '<g class="trk-closed"><path d="M4 28 Q4 10 48 10 Q92 10 92 28 Z" fill="#5a2e1a" stroke="#1a0c06" stroke-width="1.5"/><path d="M10 24 Q12 14 48 14 Q84 14 86 24" fill="none" stroke="#6e3a22" stroke-width="2"/><rect x="42" y="23" width="12" height="9" rx="1.5" fill="#c49a48" stroke="#6a4a18"/><circle cx="48" cy="27.5" r="1.3" fill="#1a0c06"/><path d="M40 11 Q48 5 56 11" fill="none" stroke="#2a140a" stroke-width="2.5"/></g>' +
    '<rect x="20" y="26" width="5" height="24" fill="#2a1a10"/><rect x="71" y="26" width="5" height="24" fill="#2a1a10"/>' +
    '<path d="M4 26h7v-0 M85 26h7 M4 50h7v-6 M92 50h-7v-6 M4 26v6 M92 26v6" stroke="#c49a48" stroke-width="2" fill="none"/>' +
    '<circle cx="22.5" cy="38" r="1.6" fill="#c49a48"/><circle cx="73.5" cy="38" r="1.6" fill="#c49a48"/></svg><span class="st-stand-label">Weather things</span>';
  // tap the shut trunk on any day and the lid opens on the scarf and hat (Marie, 12 Dec: she wanted them on a mild night); wonders.js listens for pec-trunk-open
  stand.addEventListener('click', function (e) { if (stand.classList.contains('kitted')) { try { document.dispatchEvent(new CustomEvent('pec-trunk-tap')); } catch (er) {} return; } note(cycle(['The weather trunk. A scarf and a hat, in case the jar feels a draught.', 'Not cold enough for it, strictly. Still, a ghost likes to be fussed over.', 'Clothes for the weather. The jar ghost has a better wardrobe than I do.'], 'st-trunk'), e.currentTarget); try { document.dispatchEvent(new CustomEvent('pec-trunk-open')); } catch (er) {} });
  function shelfThing(n, x) {
    if (n === 'belljar') {
      var b = thing('belljar', 'Pinned moths under a bell jar', x, 472, 64, 'belljar');
      b.addEventListener('click', function () { mothFlight(b); });
      setInterval(function () { if (Math.random() < 0.12 && !calm()) mothFlight(b); }, 20000);
    } else if (n === 'phreno') {
      thing('phreno', 'A phrenology head', x, 472, 60, 'phreno').addEventListener('click', function (e) {
        note(cycle(['Organ of Secretiveness: enlarged. Naturally.', 'Organ of Hope: absent. Replaced with a spare.', 'Organ of Curiosity: bulging. Dangerously.', 'Organ of Tidiness: not found. We looked.', 'Organ of Patience: worn smooth. Atticus.'], 'st-phreno'), e.currentTarget);
      });
    } else if (n === 'skull') {
      thing('skull', 'A skull', x, 472, 62, 'skull').addEventListener('click', function (e) { e.currentTarget.classList.add('nod'); setTimeout(function () { e.currentTarget.classList.remove('nod'); }, 700); note(cycle(['Uncle Mortimer says hello.', 'Uncle Mortimer is not taking visitors.', 'Uncle Mortimer has been moved again. He moves himself.'], 'st-skull'), e.currentTarget); });
    }
  }
  function mothFlight(from) {
    if (calm()) return;
    var m = img('moth', 'st-moth'); var r = from.style;
    m.style.left = r.left; m.style.bottom = r.bottom; study.appendChild(m);
    requestAnimationFrame(function () { m.classList.add('go'); });
    setTimeout(function () { m.remove(); }, 6200);
  }

  // the window: radio on the sill, air plants hanging in glass globes
  var radio = thing('radio', 'A radio. Tap to tune in.', 500, 574, 104, 'radio');
  (function () { var ri = radio.querySelector('img'); if (ri) ri.src = A + 'radio.png?v=2'; })();   // re-rendered 19 Dec: the fretwork no longer pokes up above the case
  if (T.dayNum % 3 !== 1) {                                   // a hidden potion behind the radio (Marie: surprises)
    var vial = thing('vial', 'A tiny glowing vial behind the radio', 548, 560, 16, null);
    vial.innerHTML = '<svg viewBox="0 0 20 40" aria-hidden="true"><rect x="7" y="1" width="6" height="6" rx="1" fill="#8a5a32"/><path d="M7 7h6v6l4 7v14a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V20l4-7z" fill="rgba(210,230,236,.18)" stroke="rgba(235,244,248,.8)" stroke-width="1.2"/><path d="M4 24h12v10a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4z" fill="#d6e03a"/></svg>';
    vial.style.zIndex = 1; vial.style.filter = 'drop-shadow(0 0 4px #d6e03a)';
    vial.addEventListener('click', function (e) { note('Hidden behind the radio. Bile, distilled. Don’t let Vesalius near it.', e.currentTarget); });
  }
  var dial = document.createElement('span'); dial.className = 'st-dial'; radio.appendChild(dial);
  [[482, 262, 86, 'hangpot-a'], [772, 228, 74, 'hangpot-b']].forEach(function (g) {
    var s = document.createElement('span'); s.className = 'st-string'; s.style.left = pct(g[0], SW); s.style.top = pct(84, SH); s.style.height = pct(Math.max(4, g[1] - 84 - g[2] * 1.35), SH); study.appendChild(s);
    var gl = thing('hang', 'An air plant in a little hanging pot', g[0], g[1], g[2], g[3]);
    gl.addEventListener('click', function (e) { e.currentTarget.classList.add('swing'); setTimeout(function () { e.currentTarget.classList.remove('swing'); }, 1600); note(cycle(['Air plants. They don\u2019t need soil. They need something, though.', 'Don\u2019t put your finger too close. It remembers.'], 'st-air'), e.currentTarget); });
  });

  // the spider, now and then
  var spider = thing('spider', 'A spider on a thread', 360, 120, 46, 'spider'); spider.classList.add('up');
  var thread = document.createElement('span'); thread.className = 'st-thread'; spider.appendChild(thread);
  function spiderDown() { if (calm() || !spider.classList.contains('up') || !raven.classList.contains('away')) return; /* one visitor at a time */ spider.classList.remove('up'); setTimeout(function () { spider.classList.add('up'); }, 9000 + Math.random() * 8000); }
  spider.addEventListener('click', function () { spider.classList.add('up'); });
  setTimeout(function () { if (Math.random() < 0.7) spiderDown(); }, 7000 + Math.random() * 15000);
  setInterval(function () { if (Math.random() < 0.3) spiderDown(); }, 40000);

  /* ---------- the desk ---------- */
  var DESK = 640;
  // the little television: the newest cartoon, silent, on a loop
  var tv = thing('tv', 'The Televisor. Tap to watch.', 75, DESK, 110, null);
  var scr = document.createElement('span'); scr.className = 'st-screen'; tv.appendChild(scr); tv.appendChild(img('tv'));
  var knob = document.createElement('span'); knob.className = 'st-knob'; knob.setAttribute('role', 'button'); knob.setAttribute('tabindex', '0'); knob.setAttribute('aria-label', 'Switch the television off or on'); tv.appendChild(knob);
  var tvOff = false; try { tvOff = sessionStorage.getItem('st-tv-off') === '1'; } catch (e) {}
  function tvPower(off) {
    tvOff = off; tv.classList.toggle('off', off); var v = scr.querySelector('video');
    if (v) { if (off) v.pause(); else if (!calm()) v.play().catch(function () {}); }
    try { sessionStorage.setItem('st-tv-off', off ? '1' : '0'); } catch (e) {}
  }
  function knobHit(e) { e.stopPropagation(); e.preventDefault(); tvPower(!tvOff); }
  knob.addEventListener('click', knobHit); knob.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') knobHit(e); });
  tv.addEventListener('click', function () { if (tvOff) { tvPower(false); return; } location.href = 'tv.html' + (tv.dataset.id ? '#' + tv.dataset.id : ''); });
  fetch('data/tv.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (data) {
    var today = T.y + '-' + ('0' + T.m).slice(-2) + '-' + ('0' + T.d).slice(-2);
    var on = (data.programmes || []).map(function (p, i) { return [p, i]; }).filter(function (x) { return x[0].release <= today; })
      .sort(function (a, b) { return a[0].release === b[0].release ? a[1] - b[1] : (a[0].release < b[0].release ? 1 : -1); });
    if (!on.length) return; var p = on[0][0]; tv.dataset.id = p.id;
    var v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', '');
    v.preload = 'metadata'; v.poster = 'assets/video/' + p.file + '.jpg';
    if (!calm()) { v.autoplay = true; v.src = 'assets/video/' + p.file + '.mp4'; }
    scr.appendChild(v); if (tvOff) tvPower(true); else if (!calm()) v.play().catch(function () {});
  }).catch(function () {});

  // jars: a small eye jar in front, a tall heart jar behind, and a middle one that changes daily
  function jar(name, size, organ, x, yb, w, orgW, orgY) {
    var b = thing(name, 'A specimen jar', x, yb, w, null);
    b.appendChild(img('jar-' + size + '-back'));
    var o = img('org-' + organ, 'st-organ'); o.src = A + 'org-' + organ + '.png?v=3d2';   /* sculpted in 3D (17 Dec): tools/props_anatomy.py */ o.style.maxWidth = orgW + '%'; o.style.maxHeight = (orgW * 0.62) + '%'; o.style.width = 'auto'; o.style.top = orgY + '%'; b.appendChild(o);
    b.appendChild(img('jar-' + size + '-front'));
    var lab = document.createElement('span'); lab.className = 'st-jlabel'; lab.textContent = LABELS[organ] || organ; b.appendChild(lab);
    b.setAttribute('aria-label', 'A specimen jar: ' + (LABELS[organ] || organ).toLowerCase());
    return b;
  }
  var LABELS = { brain: 'Brain', kidneys: 'Kidneys', tongue: 'Tongue', larynx: 'Larynx', kidney: 'Kidney', 'hand-bones': 'Hand', stomach: 'Stomach', lungs: 'Lungs', heart: 'Heart', eyeball: 'Eye' };
  var ORG = ['brain', 'kidneys', 'tongue', 'larynx', 'kidney', 'hand-bones', 'stomach', 'lungs'];
  var midOrgan = ORG[((T.dayNum % ORG.length) + ORG.length) % ORG.length];      // a new one every day
  var mid = jar('jarm', 'm', midOrgan, 318, DESK - 2, 78, 66, 44);
  mid.addEventListener('click', function (e) { var o = e.currentTarget.querySelector('.st-organ'); o.classList.add('bob'); setTimeout(function () { o.classList.remove('bob'); }, 1200); note('Today’s jar: ' + (LABELS[midOrgan] || midOrgan).toLowerCase() + '. Tomorrow’s is a surprise, even to me.', e.currentTarget); });
  var heart = jar('heart', 'l', 'heart', 252, DESK - 4, 98, 70, 40);
  heart.addEventListener('click', function (e) { heart.classList.add('racing'); setTimeout(function () { heart.classList.remove('racing'); }, 4000); note(cycle(['Still beating. Don’t ask whose.', 'It speeds up when you look at it. So do I.'], 'st-heart'), e.currentTarget); });
  var eye = jar('eye', 's', 'eyeball', 192, DESK + 3, 80, 62, 46);    // raised (16 Dec, Marie): it was hovering off the front of the desk
  /* the eye (16 Dec, Marie: "it doesn't look like the eyeball is watching it at all, or me"): the old picture was a side view and
     could only face left. Now it's modelled in Blender (tools/eye_blender.py) and rendered at 11 turns x 5 tilts in one sheet,
     so it really turns: to the Televisor while it's on, to your pointer, and now and then straight out at you. */
  var oldEye = eye.querySelector('.st-organ'), eyeball = document.createElement('i'); eyeball.className = 'st-organ st-eyeball';
  oldEye.parentNode.replaceChild(eyeball, oldEye);
  var eyeC = 5, eyeR = 2, eyeTC = 5, eyeTR = 2, eyeStep = 0;
  function eyeDraw() { eyeball.style.backgroundPosition = (eyeC * 10) + '% ' + (eyeR * 25) + '%'; }
  function eyeTurn() {                                 // one frame at a time, so it rolls round rather than jumping
    if (eyeC === eyeTC && eyeR === eyeTR) { eyeStep = 0; return; }
    eyeC += Math.sign(eyeTC - eyeC); eyeR += Math.sign(eyeTR - eyeR); eyeDraw(); eyeStep = setTimeout(eyeTurn, calm() ? 0 : 55);
  }
  function aim(yaw, pitch) {
    eyeTC = Math.max(0, Math.min(10, Math.round((yaw + 100) / 20))); eyeTR = Math.max(0, Math.min(4, Math.round((40 - pitch) / 20)));
    if (calm()) { eyeC = eyeTC; eyeR = eyeTR; eyeDraw(); return; }
    if (!eyeStep) eyeTurn();
  }
  function look(cx, cy, depth) {                       // depth: how far in front of the screen the thing it looks at is (px)
    var r = eye.getBoundingClientRect(), dx = cx - (r.left + r.width / 2), dy = cy - (r.top + r.height * .6), D = depth || 420;
    aim(Math.atan2(dx, D) * 180 / Math.PI, -Math.atan2(dy, D) * 180 / Math.PI);
  }
  eyeDraw();
  var lastPtr = 0, glanceUntil = 0;
  document.addEventListener('pointermove', function (e) { lastPtr = Date.now(); look(e.clientX, e.clientY); }, { passive: true });
  document.addEventListener('pointerdown', function (e) { lastPtr = Date.now(); look(e.clientX, e.clientY); }, { passive: true });
  // when the Televisor is on, the eye watches it (16 Dec, Marie); it glances at you when you move, and every so often on its own
  function tvRunning() { var v = scr.querySelector('video'); return !tvOff && !!v; }
  setInterval(function () {
    var now = Date.now();
    if (now - lastPtr < 2500 || now < glanceUntil) return;
    if (tvRunning()) {
      if (Math.random() < .08) { glanceUntil = now + 1800; aim(0, 0); return; }          // a look straight out at you, then back to the programme
      var t = scr.getBoundingClientRect(); look(t.left + t.width * (.4 + Math.random() * .2), t.top + t.height * (.45 + Math.random() * .1), 110);
    } else if (Math.random() < .35) {
      if (Math.random() < .4) { aim(0, 0); return; }                                     // it looks at you
      aim(Math.random() * 160 - 80, Math.random() * 60 - 30);                              // it looks about the room
    }
  }, 1200);
  eye.addEventListener('click', function (e) { eye.classList.add('blink'); setTimeout(function () { eye.classList.remove('blink'); }, 500); note('It sees you. It always has.', e.currentTarget); });

  // the rotating middle of the desk: notebook most days, the frog some weekends
  var SLOT_B = ['notebook', 'letter', 'stereoscope', 'planchette', 'notebook', 'musicbox', 'flask'];
  var slotB = pick(SLOT_B, 3, 2);
  if (/[?&]flask=1/.test(location.search)) slotB = 'flask';      // preview
  var weekN = Math.floor((T.dayNum + 4) / 7);
  if (T.wd === 'Sat' && weekN % 2 === 0) slotB = 'frog';
  if (T.wd === 'Sun' && weekN % 3 === 0) slotB = 'frog';
  var SLOT_C = season === 'winter' ? ['xmas'] : season === 'halloween' ? ['pumpkin'] : ['wardian', 'musicbox'];
  var slotC = pick(SLOT_C, 4, 3);
  if (slotB === 'musicbox' && slotC === 'musicbox') slotC = 'wardian';
  deskThing(slotB, 440); deskThing(slotC, 748);
  function deskThing(n, x) {
    if (n === 'notebook') {
      thing('notebook', 'Petunia’s notebook', x, DESK + 6, 176, 'notebook').addEventListener('click', function (e) {
        note(cycle(['Bought more jars. Need more jars.', 'The raven came back. I have decided not to name it. (Edgar.)', 'Atticus says the wallpaper is “a lot.” Atticus is a lot.', 'Feed the plants. Remember which plants eat what.', 'The clock is wrong again after midnight. I’ve stopped arguing with it.', 'Ether: excellent. Chloroform: also excellent. Dentists: insufferable.'], 'st-nb'), e.currentTarget);
      });
    } else if (n === 'letter') {
      thing('letter', 'A sealed letter from Atticus', x, DESK + 4, 140, 'letter').addEventListener('click', function (e) {
        note(cycle(['P. — Don’t open the bottom drawer. I mean it this time. — A.', 'P. — Your raven followed me home. Please collect it. — A.', 'P. — I have returned your femur. — A.', 'P. — Dinner Thursday? Somewhere without specimens. — A.'], 'st-letter'), e.currentTarget);
      });
    } else if (n === 'stereoscope') {
      var CARDS = [['images/ep03/board-morton-giving-ether-wellcome.jpg', 'episodes/ep03-ether-dome.html', 'The first public operation under ether'],
        ['images/ep05/barnum-nga.jpg', 'episodes/ep05-worth-his-weight-in-dimes.html', 'Mr. Barnum, who sold Boston its wonders'],
        ['images/ep04/littlefield-and-articles-nlm.jpg', 'episodes/ep04-turkey-for-mr-littlefield.html', 'Ephraim Littlefield, janitor and detective'],
        ['images/ep02/dimick-portrait.jpg', 'episodes/ep02-lady-in-black.html', 'Colonel Dimick of Fort Warren'],
        ['images/padihershef/hinckley-first-operation-under-ether.jpg', 'episodes/bonus-padihershef.html', 'The Ether Dome, where Padihershef stands']];
      thing('stereoscope', 'A stereoscope. Tap to look through it.', x, DESK + 2, 140, 'stereoscope').addEventListener('click', function (e) {
        var c = cycle(CARDS, 'st-stereo');
        note('<img src="' + c[0] + '" alt=""><span>' + c[2] + '</span><a href="' + c[1] + '">Hear the story</a>', e.currentTarget, true);
      });
    } else if (n === 'planchette') {
      var pl = thing('planchette', 'A planchette on a little spirit board. Tap to visit the séance table.', x, DESK + 4, 150, 'planchette');
      try { localStorage.setItem('pec-seen-planchette', '1'); } catch (e) {}   // on the desk today, so the séance drawer on Extras opens
      pl.addEventListener('click', function () { pl.classList.add('glide'); setTimeout(function () { location.href = 'seance.html'; }, 900); });
    } else if (n === 'frog') {
      thing('frog', 'A frog, mid-dissection, pinned in a wax tray', x, DESK + 6, 190, 'frog').addEventListener('click', function (e) {
        note(cycle(['Rana pipiens, day three. He has stopped objecting.', 'Weekend project. Don’t tell Atticus, he’s fond of frogs.', 'Look at that liver. Magnificent.'], 'st-frog'), e.currentTarget);
      });
    } else if (n === 'musicbox') {
      var mb = thing('musicbox', 'A music box. Tap to open it.', x, DESK + 2, 112, 'musicbox');
      var tune = null, boxImg = mb.querySelector('img');
      // little Petunia on her turntable: her own image so she can turn while the tune plays
      var dancer = img('musicbox-petunia', 'st-mb-dancer'); dancer.alt = ''; mb.appendChild(dancer);
      if (!document.getElementById('st-mb-css')) {
        var mbcss = document.createElement('style'); mbcss.id = 'st-mb-css';
        mbcss.textContent = '.study .st-musicbox .st-mb-dancer{position:absolute;left:35.33%;top:11.67%;width:29.33%;display:none;transform-origin:50% 100%;animation:none!important}' +
          '.study .st-musicbox.open .st-mb-dancer{display:block;animation:st-mb-turn 3.2s linear infinite!important}' +
          '@keyframes st-mb-turn{0%{transform:scaleX(1) translateY(0)}25%{transform:scaleX(.08) translateY(-3%)}50%{transform:scaleX(-1) translateY(0)}75%{transform:scaleX(-.08) translateY(-3%)}100%{transform:scaleX(1) translateY(0)}}' +
          'html.calm .study .st-musicbox.open .st-mb-dancer{animation:none!important}' +
          '@media (prefers-reduced-motion: reduce){.study .st-musicbox.open .st-mb-dancer{animation:none!important}}';
        document.head.appendChild(mbcss);
      }
      function closeBox() { mb.classList.remove('open'); boxImg.src = A + 'musicbox.png'; }
      mb.addEventListener('click', function () {
        var open = mb.classList.toggle('open'); boxImg.src = A + (open ? 'musicbox-open' : 'musicbox') + '.png';
        if (open) { hush(); var t = tune = new Audio('assets/audio/theme-soft.mp3'); tune.volume = 0.6; tune.play().catch(function () {}); setTimeout(function () { if (tune === t) { tune.pause(); tune = null; closeBox(); } }, 22000); }
        else if (tune) { tune.pause(); tune = null; }
      });
    } else if (n === 'flask') {
      // an Erlenmeyer flask of something glowing; the brew changes every day
      var BREWS = [
        ['#86e04f', 'Absinthe, more or less. Mostly less.', 'Wormwood, anise, and one ingredient I won’t write down.'],
        ['#d0182f', 'Not blood. Probably not blood.', 'It was blue this morning. I don’t like that it changed.'],
        ['#9548ff', 'Tincture of nightshade. For the moths. Not for you.', 'It hums if you hold it to your ear. Don’t.'],
        ['#ffb22e', 'Amber tonic. Restores vigour, or removes it, depending.', 'Smells of burnt sugar and a closed church.'],
        ['#3c86ff', 'Prussian blue, dissolved. It stains everything it touches, including Atticus.', 'The glow is a side effect. So is the humming.'],
        ['#d6e03a', 'Bile, distilled. It’s for science. It’s always for science.', 'Don’t let Vesalius near it. He got near it.'],
        ['#ff5fa5', 'Rose water and laudanum. A lady’s restorative.', 'Two drops for nerves. Three for Thursdays.'],
        ['#cfdbe8', 'Quicksilver tonic. It moves on its own when nobody’s looking.', 'Victorian doctors swore by mercury. Swore at it, too.'],
        ['#2fd6b2', 'Verdigris and something luminous from the harbour.', 'It’s brighter at night. It was brighter last night than tonight.']];
      var br = BREWS[((T.dayNum % BREWS.length) + BREWS.length) % BREWS.length], col = br[0];
      var fl = thing('flask', 'A glowing flask on the desk. Tap it.', x, DESK + 2, 96, null);
      fl.style.setProperty('--brew', col);
      fl.innerHTML = '<span class="st-flask-glow"></span>' +
        '<svg viewBox="0 0 60 84" aria-hidden="true"><defs><clipPath id="st-fl-in"><path d="M25 30 V12 h10 V30 L53 72 q2 7 -5 8 H12 q-7 -1 -5 -8 Z"/></clipPath></defs>' +
        '<g clip-path="url(#st-fl-in)"><path class="st-flask-liq" d="M0 48 q15 -3 30 0 t30 0 V84 H0 Z" fill="' + col + '"/>' +
        '<circle class="st-fb st-fb1" cx="24" cy="76" r="1.8"/><circle class="st-fb st-fb2" cx="33" cy="78" r="1.3"/><circle class="st-fb st-fb3" cx="38" cy="75" r="2.1"/><circle class="st-fb st-fb4" cx="28" cy="79" r="1.1"/></g>' +
        '<path d="M25 30 V12 h10 V30 L53 72 q2 7 -5 8 H12 q-7 -1 -5 -8 Z" fill="rgba(210,230,236,.14)" stroke="rgba(235,244,248,.8)" stroke-width="1.6"/>' +
        '<path d="M14 70 L27 40" stroke="rgba(255,255,255,.55)" stroke-width="1.6" stroke-linecap="round"/>' +
        '<path d="M40 58 h5 M42 64 h5 M44 52 h3" stroke="rgba(235,244,248,.6)" stroke-width="1"/>' +
        '<rect x="23" y="3" width="14" height="11" rx="2" fill="#8a5a32" stroke="#3a2412" stroke-width="1.2"/><path d="M23 6 h14" stroke="#5e3a1e" stroke-width="1"/></svg>';
      fl.addEventListener('click', function (e) {
        fl.classList.remove('stirred'); void fl.offsetWidth; fl.classList.add('stirred');
        note(cycle([br[1], br[2]], 'st-flask'), e.currentTarget);
      });
      if (!document.getElementById('st-flask-css')) {
        var fcss = document.createElement('style'); fcss.id = 'st-flask-css';
        fcss.textContent =
          '.study .st-flask{overflow:visible}.study .st-flask svg{position:relative;display:block;width:100%;height:auto;filter:drop-shadow(0 0 6px var(--brew)) drop-shadow(0 0 2px var(--brew))}' +
          '.study .st-flask-glow{position:absolute;left:-40%;right:-40%;top:15%;bottom:-25%;border-radius:50%;background:radial-gradient(closest-side,var(--brew),transparent);opacity:.32;animation:st-flask-pulse 3.4s ease-in-out infinite;pointer-events:none}' +
          '.study.candle-out .st-flask-glow{opacity:.75}.study.candle-out .st-flask svg{filter:drop-shadow(0 0 10px var(--brew)) drop-shadow(0 0 4px var(--brew))}' +
          '@keyframes st-flask-pulse{50%{opacity:.5;transform:scale(1.08)}}' +
          '.study .st-flask-liq{animation:st-flask-wave 2.8s ease-in-out infinite;transform-box:fill-box}@keyframes st-flask-wave{50%{transform:translateX(-12%)}}' +
          '.study .st-fb{fill:rgba(255,255,255,.75);animation:st-flask-bub 2.6s ease-in infinite;transform-box:fill-box}.study .st-fb2{animation-delay:.7s}.study .st-fb3{animation-delay:1.4s}.study .st-fb4{animation-delay:2s}' +
          '@keyframes st-flask-bub{0%{transform:translateY(0);opacity:0}15%{opacity:1}80%{opacity:.9}100%{transform:translateY(-26px);opacity:0}}' +
          '.study .st-flask.stirred svg{animation:st-flask-shake .7s ease-in-out}.study .st-flask.stirred .st-fb{animation-duration:.8s}' +
          '@keyframes st-flask-shake{20%{transform:rotate(-7deg)}45%{transform:rotate(6deg)}70%{transform:rotate(-3deg)}}' +
          'html.calm .study .st-flask *{animation:none!important}@media (prefers-reduced-motion: reduce){.study .st-flask *{animation:none!important}}';
        document.head.appendChild(fcss);
      }
    } else if (n === 'wardian') {
      var wc = thing('wardian', 'A Wardian case full of ferns', x, DESK + 2, 150, 'wardian');
      var tend = document.createElement('span'); tend.className = 'st-tendril'; wc.appendChild(tend);
      wc.addEventListener('click', function (e) { wc.classList.add('stir'); setTimeout(function () { wc.classList.remove('stir'); }, 2400); note('Something is growing in there. It wasn’t on the seed packet.', e.currentTarget); });
    } else if (n === 'airshell') {
      var as = thing('airshell', 'An air plant curling out of a seashell', x, DESK + 4, 130, 'shell');
      var ap2 = img('airplant', 'st-curl'); ap2.style.cssText = 'position:absolute;left:18%;bottom:40%;width:80%'; as.appendChild(ap2);
      as.addEventListener('click', function (e) { note('Don’t put your finger too close. It remembers.', e.currentTarget); });
    } else if (n === 'xmas') {
      var tree = thing('tree', 'A little Christmas tree', x + 6, DESK, 96, 'xmas-tree');
      lights(tree, '110 / 151', [[50,8,'star'],[44,26,'r'],[57,29,'w'],[30,47,'a'],[42,51,'t'],[55,51,'r'],[68,47,'w'],[24,61,'t'],[50,62,'a'],[73,62,'r'],[22,70,'w'],[36,74,'r'],[54,74,'t'],[72,70,'a'],[18,81,'a'],[84,80,'w']], 'st-treelights');
      thing('present', 'A present', x + 52, DESK + 8, 50, 'present').addEventListener('click', function (e) { note(cycle(['Not until the 25th.', 'It’s a femur. Don’t tell him.'], 'st-gift'), e.currentTarget); });
    } else if (n === 'pumpkin') {
      thing('pumpkin', 'A carved pumpkin', x, DESK + 4, 96, 'pumpkin');
    }
  }

  // the candle: the room's light. Blow it out and the room goes dark.
  var candle = thing('candle', 'A candle. Tap to blow it out.', 560, DESK + 2, 60, 'candle');
  var flame = document.createElement('span'); flame.className = 'st-flame'; candle.appendChild(flame);
  var glow = document.createElement('div'); glow.className = 'st-glow'; study.appendChild(glow);
  var dark = document.createElement('div'); dark.className = 'st-dark'; study.appendChild(dark);
  var eyes = thing('eyes', 'Two eyes under the desk', 222, 770, 70, null); eyes.innerHTML = '<i></i><i></i>';
  // a workbench stool at the kneehole (the desk is her dissection bench); the eyes still show between its legs
  var chairEl = thing('stool', 'Petunia’s workbench stool', 225, 832, 200, 'stool'); chairEl.style.zIndex = 7;
  chairEl.addEventListener('click', function (e) {
    chairEl.classList.remove('creak'); void chairEl.offsetWidth; chairEl.classList.add('creak');
    note(cycle(['Her stool. The leather is worn shiny where she sits through the long dissections.', 'That stain on the seat is older than you. Don’t ask.', 'Still warm. She was just here. Or something was.'], 'st-stool'), e.currentTarget);
  });
  eyes.addEventListener('click', function () { eyes.classList.add('gone'); });
  candle.addEventListener('click', function () {
    var out = study.classList.toggle('candle-out');
    candle.setAttribute('aria-label', out ? 'A candle, blown out. Tap to light it again.' : 'A candle. Tap to blow it out.');
    if (out) { eyes.classList.remove('gone'); var p = document.createElement('span'); p.className = 'st-smoke'; candle.appendChild(p); setTimeout(function () { p.remove(); }, 2200); }
  });

  // something at the window: only ever with the candle out, not every time. It goes the moment the light comes back.
  // The shape sits in the sky behind the glass and mullions; its eyes sit above the darkness so they can glow.
  var PK = { y0: 548, h: 176, w: 128 };
  var pkFig = document.createElement('span'); pkFig.className = 'st-peeper';
  pkFig.innerHTML = '<svg viewBox="0 0 128 176" preserveAspectRatio="none"><path d="M64 8 C40 8 32 28 33 50 C34 70 42 84 50 92 C30 98 10 110 4 132 L0 176 L128 176 L124 132 C118 110 98 98 78 92 C88 84 96 68 95 48 C94 26 86 8 64 8 Z" fill="#04050b" stroke="rgba(150,162,210,.55)" stroke-width="2.5"/></svg>';
  sky.appendChild(pkFig);
  var pkEyes = document.createElement('button'); pkEyes.type = 'button'; pkEyes.className = 'st-peeper-eyes'; pkEyes.setAttribute('aria-label', 'Something looking in at the window');
  pkEyes.innerHTML = '<i></i><i></i>'; study.appendChild(pkEyes);
  var pkTimers = [], pkOn = false, pkSeen = false;
  try { pkSeen = localStorage.getItem('pec-peeper') === '1'; } catch (e) {}
  function pkAt(x, lift, ms) {                       // x: centre in design px; lift: how far up out of the sill (0..1)
    var dur = calm() ? 0 : ms || 0;
    [pkFig, pkEyes].forEach(function (e) { e.style.transition = 'left ' + dur + 'ms linear, bottom ' + dur + 'ms ease-in-out, opacity ' + (calm() ? 300 : 1800) + 'ms'; });
    var bottomY = PK.y0 + PK.h * (1 - lift);         // design px of the figure's bottom edge (below the sill when lift < 1)
    pkFig.style.left = pct(x - PK.w / 2 - 430, 370); pkFig.style.width = pct(PK.w, 370); pkFig.style.height = pct(PK.h, 468);
    pkFig.style.bottom = pct(548 - bottomY, 468);
    pkEyes.style.left = pct(x - 13, SW); pkEyes.style.width = pct(26, SW); pkEyes.style.height = pct(8, SH);
    pkEyes.style.bottom = pct(SH - (bottomY - PK.h + 48), SH);
  }
  function pkClear() { pkTimers.forEach(clearTimeout); pkTimers = []; }
  function pkLater(fn, ms) { pkTimers.push(setTimeout(fn, ms)); }
  function pkHide(fast) {
    pkOn = false; pkClear();
    [pkFig, pkEyes].forEach(function (e) { e.style.transition = 'opacity ' + (fast ? 250 : 1600) + 'ms'; e.classList.remove('on'); });
    study.classList.remove('peeped'); frostFade();
    var c = study.querySelector('.st-cat'); if (c && raven.classList.contains('away')) c.classList.remove('stalk');
  }
  var talking = false;                                 // true while you and it are writing to each other
  function pkShow() {
    if (pkOn || !study.classList.contains('candle-out')) return;
    pkOn = true; talking = false;
    var x = Math.random() < .5 ? 528 : 712;          // lower left pane or lower right pane
    pkX = x; pkAt(x, 0, 0);
    pkLater(function () {
      pkFig.classList.add('on'); pkAt(x, 1, 3200);                 // rises slowly from under the sill
      var writes = study.classList.contains('wx-freezing') && (/[?&]peeper=1/.test(location.search) || Math.random() < .6);
      pkLater(function () { pkEyes.classList.add('on'); study.classList.add('peeped'); var c = study.querySelector('.st-cat'); if (c) c.classList.add('stalk');
        if (writes) pkLater(function () { itWrites(cycle(FROST_NOTES, 'st-frostnote'), true); }, calm() ? 0 : 1600);   // on a cold night it leaves a note in the frost
      }, calm() ? 0 : 2600);
      try { localStorage.setItem('pec-peeper', '1'); } catch (e) {}
      pkLater(function decide() {                                  // then, sometimes, it leaves on its own
        if (talking) return pkLater(decide, 5000);                 // not while you're writing to each other
        var r = Math.random();
        if (r < .3) return;                                        // stays and watches
        if (r < .55) pkGo('fade'); else if (r < .8) pkGo('walk'); else pkGo('sink');
      }, (writes ? 12000 : 6000) + Math.random() * 9000);
    }, 30);
  }
  var pkX = 528;
  function pkGo(how) {
    if (how === 'walk') { pkAt(pkX + (pkX < 615 ? -230 : 230), 1, 5200); pkLater(function () { pkHide(); }, 4800); }
    else if (how === 'sink') { pkEyes.classList.remove('on'); pkAt(pkX, 0, 2400); pkLater(function () { pkHide(); }, 2400); }
    else { pkEyes.classList.remove('on'); pkLater(function () { pkHide(); }, 900); }
  }
  // Something silly, written with a finger in the frost low on the glass beside it. Drawn stroke by stroke with a
  // fingertip, then it fogs over a few seconds later. You can write back; it answers.
  var FROST_NOTES = [
    'M22 20 L22 80 M22 56 Q22 42 34 42 Q46 42 46 56 L46 80 M66 46 L66 80 M66 30 L66.6 31.4',                                   // hi
    'M50 78 C20 56 10 40 22 28 C32 18 46 22 50 34 C54 22 68 18 78 28 C90 40 80 56 50 78',                                       // a heart
    'M14 18 L14 80 M14 52 A12 14 0 0 1 14 80 M46 52 A10 13 0 1 1 46 78 A10 13 0 1 1 46 52 M76 52 A10 13 0 1 1 76 78 A10 13 0 1 1 76 52', // boo
    'M50 14 A34 34 0 1 1 49.9 14 M38 40 L38 45 M62 40 L62 45 M34 58 Q50 74 66 58',                                             // a smiling face
    'M18 20 L18 80 M18 56 Q18 42 30 42 Q42 42 42 56 L42 80 M60 46 L60 80 M60 30 L60.6 31.4 M80 20 L80 64 M80 78 L80.6 79.4',    // hi!
    'M30 84 L30 40 Q30 14 50 14 Q70 14 70 40 L70 84 L63 76 L57 84 L50 76 L43 84 L37 76 L30 84 M42 40 L42 45 M58 40 L58 45',     // a little ghost
    'M38 14 L34 86 M64 14 L60 86 M14 38 L86 34 M14 62 L86 58 M17 17 L29 29 M29 17 L17 29'                                       // noughts and crosses, one X
  ];
  // what you can write back, and what it writes in answer
  var REPLIES = [
    { label: 'Write “hi”', d: FROST_NOTES[0], answer: FROST_NOTES[4] },
    { label: 'Draw a heart', d: FROST_NOTES[1], answer: FROST_NOTES[1] },
    { label: 'Draw a smiling face', d: FROST_NOTES[3], answer: FROST_NOTES[3] },
    { label: 'Ask who it is', d: 'M34 30 Q34 14 50 14 Q66 14 66 30 Q66 42 50 48 L50 62 M50 76 L50.6 77.4', answer: FROST_NOTES[5], then: 'sink' }
  ];
  var SVGNS = 'http://www.w3.org/2000/svg', frostNote = null, replySlip = null;
  function fog(box, ms) { if (!box) return; box.style.transition = 'opacity ' + (ms || 2500) + 'ms ease'; box.classList.add('fog'); setTimeout(function () { box.remove(); }, (ms || 2500) + 100); if (frostNote === box) frostNote = null; }
  function drawNote(d, mine, done) {
    if (frostNote) fog(frostNote, 400);
    var box = document.createElement('div'); box.className = 'st-frostnote' + (mine ? ' mine' : '');
    var cx = pkX < 615 ? 708 : 522, w = 112, top = 334;            // low on the glass, in the pane beside it
    box.style.left = pct(cx - w / 2 - 430, 370); box.style.top = pct(top - 80, 468); box.style.width = pct(w, 370); box.style.height = pct(112, 468);
    var svg = document.createElementNS(SVGNS, 'svg'); svg.setAttribute('viewBox', '0 0 100 100'); box.appendChild(svg);
    sky.appendChild(box); frostNote = box;
    var strokes = d.split(/(?=M)/).map(function (part) {
      var rim = document.createElementNS(SVGNS, 'path'), line = document.createElementNS(SVGNS, 'path');
      rim.setAttribute('class', 'rim'); line.setAttribute('class', 'line'); rim.setAttribute('d', part); line.setAttribute('d', part);
      svg.appendChild(rim); svg.appendChild(line);
      var len = Math.max(1, line.getTotalLength());
      [rim, line].forEach(function (p) { p.style.strokeDasharray = len + ' ' + len; p.style.strokeDashoffset = calm() ? 0 : len; });
      return { rim: rim, line: line, len: len };
    });
    if (calm()) { setTimeout(function () { done && done(box); }, 300); return box; }
    // the fingertip: its is dark, pressed to the outside of the glass; yours is pale, from inside
    var tip = document.createElementNS(SVGNS, 'circle'); tip.setAttribute('r', mine ? '6.5' : '5.5'); tip.setAttribute('class', 'tip'); svg.appendChild(tip);
    var i = 0;
    (function stroke() {
      if (!box.parentNode) return;
      if (i >= strokes.length) { tip.classList.remove('down'); done && done(box); return; }
      var st = strokes[i++], t0 = null, dur = 240 + st.len * (mine ? 10 : 14);
      var p0 = st.line.getPointAtLength(0); tip.setAttribute('cx', p0.x); tip.setAttribute('cy', p0.y); tip.classList.add('down');
      setTimeout(function () {
        requestAnimationFrame(function step(ts) {
          if (!box.parentNode) return;
          if (t0 === null) t0 = ts;
          var k = Math.min(1, (ts - t0) / dur), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
          var off = st.len * (1 - e), pt = st.line.getPointAtLength(st.len * e);
          st.line.style.strokeDashoffset = off; st.rim.style.strokeDashoffset = off;
          tip.setAttribute('cx', pt.x); tip.setAttribute('cy', pt.y);
          if (k < 1) requestAnimationFrame(step);
          else { tip.classList.remove('down'); setTimeout(stroke, 260); }   // lift, then the next stroke
        });
      }, 160);
    })();
    return box;
  }
  // it writes; then a little slip offers you the chance to write back (twice at most)
  var rounds = 0;
  function itWrites(d, first, then) {
    if (!pkOn) return;
    if (first) { rounds = 0; try { window.dispatchEvent(new CustomEvent('pec-find', { detail: 'frost note' })); } catch (e) {} }
    talking = true;
    drawNote(d, false, function (box) {
      if (then) { talking = false; pkLater(function () { fog(box); pkGo(then); }, 1600); return; }
      if (rounds < 2 && pkOn) offerReply(box); else talking = false;
      pkLater(function () { if (!replySlip && !box._answered) { fog(box); talking = false; } }, 3200);   // fogs over shortly after
    });
  }
  function offerReply(box) {
    closeSlip();
    var slip = document.createElement('div'); slip.className = 'st-reply'; slip.setAttribute('role', 'group'); slip.setAttribute('aria-label', 'Write back in the frost');
    slip.innerHTML = '<span>Write back in the frost?</span><div></div>'; var row = slip.querySelector('div');
    REPLIES.forEach(function (r) {
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', r.label);
      b.innerHTML = '<svg viewBox="0 0 100 100"><path d="' + r.d + '"/></svg>';
      b.addEventListener('click', function (e) {
        e.stopPropagation(); box._answered = true; closeSlip(); rounds++;
        drawNote(r.d, true, function (mine) {                     // you write; it reads; it answers
          pkLater(function () { fog(mine, 900); pkLater(function () { itWrites(r.answer, false, r.then); }, 1000); }, 1400);
        });
      });
      row.appendChild(b);
    });
    slip.style.left = pct(615 - 200, SW); slip.style.width = pct(400, SW); slip.style.bottom = pct(34, SH);   // on the front of the desk, clear of the window
    study.appendChild(slip); replySlip = slip;
    requestAnimationFrame(function () { slip.classList.add('on'); });
    slip._t = setTimeout(function () { closeSlip(); fog(frostNote); talking = false; }, 7000);   // unanswered: it fogs over
  }
  function closeSlip() { if (!replySlip) return; var s2 = replySlip; replySlip = null; clearTimeout(s2._t); s2.classList.remove('on'); setTimeout(function () { s2.remove(); }, 300); }
  function frostFade() { closeSlip(); talking = false; if (frostNote) fog(frostNote, 2500); }
  candle.addEventListener('click', function () {
    if (!study.classList.contains('candle-out')) return pkHide(true);
    var odds = /[?&]peeper=1/.test(location.search) ? 1 : (pkSeen ? .35 : .6);   // not every time; more likely the first time
    if (Math.random() < odds) pkLater(pkShow, 1800 + Math.random() * 3500);
  });
  pkEyes.addEventListener('click', function (e) {
    note(cycle(['There’s no one out there. We’re on the second floor.', 'Don’t wave. It takes that as an invitation.', 'It comes when the candle’s out. Light it, and it remembers it has somewhere else to be.'], 'st-peeper'), e.currentTarget);
    pkEyes.classList.remove('on'); pkLater(function () { pkHide(); }, 700);
  });

  // the carriage clock: real Boston time; glows green from midnight to four
  var clock = thing('clock', 'A carriage clock', 642, DESK + 2, 78, 'clock');
  var hh = document.createElement('i'), mm = document.createElement('i'); hh.className = 'hand h'; mm.className = 'hand m'; clock.appendChild(hh); clock.appendChild(mm);
  function tick() { var t = boston(); hh.style.transform = 'rotate(' + ((t.h % 12) * 30 + t.min / 2) + 'deg)'; mm.style.transform = 'rotate(' + (t.min * 6) + 'deg)'; study.classList.toggle('witching-hour', t.h < 4); }
  tick(); setInterval(tick, 20000);
  clock.addEventListener('click', function (e) { var t = boston(); chime(1); var hr = t.h % 12 || 12; note((t.h < 4 ? 'It’s ' + hr + ' in the morning in Boston. The clock is running slow again. Or you are.' : 'It’s ' + hr + ':' + ('0' + t.min).slice(-2) + (t.h < 12 ? ' a.m.' : ' p.m.') + ' in Boston.'), e.currentTarget); });

  // the drawer: the site's "Open a drawer"
  var drawer = thing('drawer', 'The desk drawer. Tap to open it.', 535, 768, 230, null);
  drawer.style.height = pct(66, SH);
  drawer.addEventListener('click', function () { drawer.classList.add('pulled'); var d = document.querySelector('[data-drawer]'); setTimeout(function () { if (d) d.click(); else location.href = 'episodes/ep01-forty-feet-down.html'; }, 350); });

  /* ---------- Vesalius, Petunia's cat. Where he is depends on the day. ---------- */
  var catSpot = pick(['sill', 'sill', 'curl', 'away'], 5, 1);
  var purr = function () {
    var c = audio(); if (!c) return;
    var o = c.createOscillator(), lfo = c.createOscillator(), lg = c.createGain(), g = c.createGain(), f = c.createBiquadFilter();
    o.type = 'sawtooth'; o.frequency.value = 26; f.type = 'lowpass'; f.frequency.value = 220;
    lfo.frequency.value = 2.2; lg.gain.value = 0.05; lfo.connect(lg); lg.connect(g.gain);
    g.gain.setValueAtTime(0.06, c.currentTime); g.gain.linearRampToValueAtTime(0, c.currentTime + 2.6);
    o.connect(f); f.connect(g); g.connect(c.destination); o.start(); lfo.start(); o.stop(c.currentTime + 2.7); lfo.stop(c.currentTime + 2.7);
  };
  function sillCat(arriving) {
    var cat = thing('cat', 'Vesalius the cat, on the windowsill, watching', 632, 558, 130, 'cat-sit');
    study.insertBefore(cat, tv);                   // sits back on the sill, behind what's on the desk
    var tail = img('cat-tail', 'st-tail'); cat.appendChild(tail);
    if (arriving) { cat.classList.add('arriving'); setTimeout(function () { cat.classList.remove('arriving'); }, 1600); }
    cat.addEventListener('click', function (e) { cat.classList.add('swish'); setTimeout(function () { cat.classList.remove('swish'); }, 1500);
      note(cycle(['Vesalius. Named for the anatomist. He has opinions about the raven.', 'He is not allowed on the sill. He has never once cared.', 'Mrrp.'], 'st-cat'), e.currentTarget); });
    // when the raven lands, he leans in
    new MutationObserver(function () { cat.classList.toggle('stalk', !raven.classList.contains('away')); }).observe(raven, { attributes: true, attributeFilter: ['class'] });
  }
  if (catSpot === 'sill') sillCat(false);
  else if (catSpot === 'curl') {
    var cc = thing('cat', 'Vesalius the cat, asleep on the windowsill', 684, 558, 165, 'cat-curl');
    study.insertBefore(cc, tv);
    cc.addEventListener('click', function (e) { purr(); cc.classList.add('purring'); setTimeout(function () { cc.classList.remove('purring'); }, 2600);
      note(cycle(['Vesalius, asleep. Don\u2019t. He bites.', 'He\u2019s purring. That\u2019s worse.'], 'st-catc'), e.currentTarget); });
  } else {
    // a day he's out: but if you stay a while (and the candle's lit), he hops up onto the sill
    setTimeout(function () {
      if (catSpot !== 'away' || study.classList.contains('candle-out')) return;
      catSpot = 'sill'; sillCat(true);
    }, 25000 + Math.random() * 35000);
  }
  // the eyes under the desk are his
  eyes.setAttribute('aria-label', 'Two eyes under the desk');
  eyes.addEventListener('click', function (e) { note(catSpot === 'away' ? 'Vesalius. He prefers the dark.' : 'Those aren\u2019t Vesalius\u2019s. He\u2019s on the sill.', e.currentTarget); });

  /* ---------- the radio ---------- */
  var stations = [], playing = null, stTimer = null;
  fetch('data/radio.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : []; }).then(function (j) { stations = j.stations || (Array.isArray(j) ? j : []); }).catch(function () {});
  function staticNoise(sec, sweep) {
    var c = audio(); if (!c) return;
    var n = c.createBufferSource(), b = c.createBuffer(1, c.sampleRate * sec, c.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * 0.35;
    n.buffer = b; var f = c.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1800; f.Q.value = 0.7;
    var g = c.createGain(); g.gain.setValueAtTime(0.0, c.currentTime); g.gain.linearRampToValueAtTime(0.18, c.currentTime + 0.1); g.gain.linearRampToValueAtTime(0.0, c.currentTime + sec);
    n.connect(f); f.connect(g); g.connect(c.destination); n.start();
    if (sweep) { var o = c.createOscillator(), og = c.createGain(); o.type = 'sine'; o.frequency.setValueAtTime(400, c.currentTime); o.frequency.exponentialRampToValueAtTime(2400, c.currentTime + sec * 0.6); o.frequency.exponentialRampToValueAtTime(700, c.currentTime + sec);
      og.gain.setValueAtTime(0.025, c.currentTime); og.gain.linearRampToValueAtTime(0, c.currentTime + sec); o.connect(og); og.connect(c.destination); o.start(); o.stop(c.currentTime + sec); }
  }
  // Two channels (Marie, 10 Dec): STORY HOUR (episode clips from data/radio.json "stations", Claude picks,
  // Marie approves) and the MUSIC CHANNEL (her own songs from radio.json "songs" [{title, file}], hosted
  // here, plus the Spotify playlist "Petunia's Peculiarium" in a little wireless set).
  var PLAYLIST = '780GZ5rDdSZimPeTTZgKmv', songs = [], wireless = null;
  fetch('data/radio.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.ok ? r.json() : {}; }).then(function (j) { songs = (j && j.songs) || []; }).catch(function () {});
  function story(target) {
    if (!stations.length) { stTimer = setTimeout(function () { radio.classList.remove('on'); }, 1800); note('Story hour is all static tonight. Something is trying to come through. Try again soon.', target); return; }
    var s = cycle(stations, 'st-radio');
    stTimer = setTimeout(function () {
      playing = new Audio(s.file); playing.volume = 0; playing.play().catch(function () {});
      var v = 0, fade = setInterval(function () { v = Math.min(1, v + 0.1); if (playing) playing.volume = v; if (v >= 1) clearInterval(fade); }, 80);
      note('Story hour · ' + s.title + (s.link ? ' <a href="' + s.link + '">Hear the whole story</a>' : ''), target, true);
      playing.onended = function () { staticNoise(1.2, false); setTimeout(function () { radio.classList.remove('on'); }, 1200); playing = null; };
    }, 1300);
  }
  function pirate(target) {
    var PR = window.PirateRadio;
    if (!PR) { note('The dial sticks. Try again later.', target); return; }
    if (window.Wireless) { radio.classList.add('on'); Wireless.open(); PR.listen(function (now, on) { radio.classList.toggle('on', !!on); }); return; }   // 27 Dec: the full set
    if (PR.isOn()) { PR.off(); radio.classList.remove('on'); staticNoise(0.5, false); return; }
    PR.setVolume(1); PR.on(); radio.classList.add('on');
    var shown = false;
    PR.listen(function (now, on) {
      if (!on) { radio.classList.remove('on'); return; }
      if (now) { shown = true; note('Petunia’s Pirate Radio · ' + PR.nowText() + ' <a href="https://github.com/FaeMayhem/roku-link#readme" target="_blank" rel="noopener">On your TV, too</a>', target, true); }
    });
    setTimeout(function () { if (!shown && PR.isOn() && !PR.now()) note('Petunia’s Pirate Radio · winding the gramophone…', target); }, 1500);
  }
  function music() {
    if (wireless) { wireless.classList.remove('st-w-away'); wireless.querySelector('.st-w-off').focus({ preventScroll: true }); return; }   // still playing: bring the set back
    var w = document.createElement('div'); w.className = 'st-wireless'; w.setAttribute('role', 'dialog'); w.setAttribute('aria-label', 'The music channel');
    var own = songs.map(function (x, i) { return '<li><button type="button" data-i="' + i + '">&#9654; ' + x.title + '</button></li>'; }).join('');
    w.innerHTML = '<div class="st-w-card"><p class="st-w-kick">The Peculiarium wireless</p><h3>The music channel</h3>' +
      (own ? '<p class="st-w-sub">From the house band</p><ul class="st-w-own">' + own + '</ul>' : '') +
      '<p class="st-w-sub">Petunia’s gramophone records</p>' +
      // 17 Dec (Marie: "still doesn't connect"): a browser that keeps Spotify's sign-in out of other sites' frames only gives the
      // embed 30-second previews, or nothing. So the app is one tap away, above the set, as well as the set itself.
      '<p class="st-w-app"><a class="st-w-appbtn" href="https://open.spotify.com/playlist/' + PLAYLIST + '" target="_blank" rel="noopener">&#9654; Play the whole playlist in Spotify</a></p>' +
      '<iframe title="Petunia’s Peculiarium playlist on Spotify" src="https://open.spotify.com/embed/playlist/' + PLAYLIST + '?utm_source=generator&theme=0" height="352" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture"></iframe>' +
      '<p class="st-w-foot"><a href="https://open.spotify.com/playlist/' + PLAYLIST + '" target="_blank" rel="noopener">Open in Spotify</a><button type="button" class="st-w-close">Close, keep playing</button><button type="button" class="st-w-off">Switch off</button></p></div>';
    // close = the set goes away but the music plays on from the radio (Marie, 12 Dec: the original design); switch off = silence
    var off = function () { if (playing) { playing.pause(); playing = null; } w.remove(); wireless = null; radio.classList.remove('on'); document.removeEventListener('keydown', esc); };
    var away = function () { w.classList.add('st-w-away'); radio.classList.add('on'); };
    var esc = function (e) { if (e.key === 'Escape' && !w.classList.contains('st-w-away')) away(); };
    w.addEventListener('click', function (e) { if (e.target === w) away(); });
    w.querySelector('.st-w-close').addEventListener('click', away);
    w.querySelector('.st-w-off').addEventListener('click', off);
    w.querySelectorAll('.st-w-own button').forEach(function (bt) {
      bt.addEventListener('click', function () {
        var x = songs[+bt.dataset.i]; if (playing) playing.pause(); hush();
        playing = new Audio(x.file); playing.play().catch(function () {});
        w.querySelectorAll('.st-w-own button').forEach(function (o) { o.classList.toggle('now', o === bt); });
      });
    });
    document.addEventListener('keydown', esc);
    document.body.appendChild(w); wireless = w; w.querySelector('.st-w-off').focus({ preventScroll: true });
  }
  radio.addEventListener('click', function (e) {
    var target = e.currentTarget;
    if (wireless && wireless.classList.contains('st-w-away')) { music(); return; }
    if (playing) { playing.pause(); playing = null; }
    if (window.PirateRadio && PirateRadio.isOn()) { PirateRadio.off(); radio.classList.remove('on'); staticNoise(0.5, false); return; }   // one tap on a playing set switches it off
    clearTimeout(stTimer); radio.classList.add('on'); hush(); staticNoise(1.6, true);
    stTimer = setTimeout(function () {
      // Petunia's Pirate Radio (27 Dec): her own crate of pre-1926 78s, assets/pirate.js; the same station the house wireless plays
      var PR = window.PirateRadio, pon = PR && PR.isOn();
      note('Turn the dial: <span class="st-dials"><button type="button" data-ch="music">&#9835; Music</button><button type="button" data-ch="story">Story hour</button><button type="button" data-ch="pirate">' + (pon ? '&#9835; The wireless (playing)' : '&#9835; The wireless') + '</button></span>', target, true);
      document.querySelectorAll('.st-dials button').forEach(function (bt) {
        bt.addEventListener('click', function (ev) {
          ev.stopPropagation(); staticNoise(0.7, true);
          document.querySelector('.study .st-note').classList.remove('on');
          if (bt.dataset.ch === 'pirate') { pirate(target); return; }
          if (PR && PR.isOn()) PR.off();
          if (bt.dataset.ch === 'music') music(); else story(target);
        });
      });
    }, 900);
  });

  /* ---------- assemble ---------- */
  header.insertBefore(study, jarImg.parentNode.classList.contains('jar-wrap') ? jarImg.parentNode : jarImg);
  hang();
  // wonders.js may wrap the jar after us: keep it in the frame
  new MutationObserver(function () { if (!portrait.contains(jarImg)) hang(); }).observe(header, { childList: true, subtree: false });
  setTimeout(hang, 600);
})();

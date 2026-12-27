/* Petunia's Pirate Radio (27 Dec 2026, Marie: "Petunia's Pirate Radio … broadcasts music from the 1930s and before";
   then "pre-1920, whatever the line for becoming public domain is" and "I have to curate a personal stream").
   A crate of 78s Marie has picked by hand, all recorded before 1926 (public domain in the US), served by the
   Internet Archive's Great 78 Project. The crate lives in her roku-link repo so the Roku channel and this site
   read the same file; records marked "private" play on her Roku but never here.
   One player for the whole house: any wireless can turn it on or off, and the room code sets its volume. */
(function () {
  var CRATE = 'https://faemayhem.github.io/roku-link/crate.json';
  var P = { on: false, au: null, now: null, vol: 1, crate: null, queue: [], listeners: [], mode: null };
  // the same stations as Roku Link's Radio tab (real broadcasters; nobody here controls what they play)
  var STATIONS = [
    { n: 'Arctic Outpost AM1270', d: '78s from Svalbard, 1902–1958', u: 'https://radio.streemlion.com:3475/stream' },
    { n: 'Radio Dismuke', d: 'pop & jazz, 1925–1935', u: 'https://stream2.early1900s.org:8000/' },
    { n: 'Swing Street Radio', d: 'big band & swing, 1920s–40s', u: 'https://s1.voscast.com:10413/stream' },
    { n: 'J-Club Bandstand', d: 'big band, 1930s–40s', u: 'https://cast1.torontocast.com:2060/stream' },
    { n: 'WALM Old Time Radio', d: 'radio shows of the 30s–50s, from 78s', u: 'https://icecast.walmradio.com:8443/otr' }
  ];

  function shuffle(a) { for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; } return a; }
  function emit() { P.listeners.forEach(function (f) { try { f(P.now, P.on); } catch (e) {} }); }

  function crate() {
    if (P.crate) return Promise.resolve(P.crate);
    return fetch(CRATE + '?v=' + Math.floor(Date.now() / 3e5), { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : []; })
      .then(function (j) { P.crate = (j || []).filter(function (r) { return r && r.id && !r.private; }); return P.crate; })
      .catch(function () { P.crate = []; return P.crate; });
  }

  // the Archive item → its MP3 (the Great 78 Project keeps several transfers; any non-sample MP3 will do)
  function resolve(rec) {
    return fetch('https://archive.org/metadata/' + rec.id).then(function (r) { return r.json(); }).then(function (m) {
      var f = (m.files || []).filter(function (x) { return /\.mp3$/i.test(x.name) && !/sample/i.test(x.name); });
      f.sort(function (a, b) { return (/vbr/i.test(b.format || '') - /vbr/i.test(a.format || '')) || ((+b.size || 0) - (+a.size || 0)); });
      if (!f.length) return null;
      return { url: 'https://archive.org/download/' + rec.id + '/' + encodeURIComponent(f[0].name), title: rec.title || (m.metadata && m.metadata.title) || rec.id, artist: rec.artist || '', year: rec.year || '' };
    }).catch(function () { return null; });
  }

  // a needle drop between records: a short burst of filtered noise, so it sounds like a station and not a playlist
  var ctx = null;
  function crackle(sec) {
    try {
      ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
      var n = ctx.createBufferSource(), b = ctx.createBuffer(1, ctx.sampleRate * sec, ctx.sampleRate), d = b.getChannelData(0);
      for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (Math.random() < 0.02 ? 0.5 : 0.08);
      n.buffer = b; var f = ctx.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 2200; f.Q.value = 0.6;
      var g = ctx.createGain(); g.gain.setValueAtTime(0, ctx.currentTime); g.gain.linearRampToValueAtTime(0.12 * P.vol, ctx.currentTime + 0.1); g.gain.linearRampToValueAtTime(0, ctx.currentTime + sec);
      n.connect(f); f.connect(g); g.connect(ctx.destination); n.start();
    } catch (e) {}
  }

  function stopAu() { if (P.au) { try { P.au.pause(); } catch (e) {} P.au.src = ''; P.au = null; } }
  // a live station, or one record on demand, through the same set
  function single(url, t, live) {
    stopAu(); P.queue = []; P.on = true; P.mode = live ? 'station' : 'record'; P.now = t; emit();
    var au = new Audio(url); au.preload = 'auto'; au.volume = P.vol;
    au.addEventListener('ended', function () { if (P.au === au) { P.au = null; crackle(0.8); P.now = null; P.on = false; P.mode = null; emit(); } });
    au.addEventListener('error', function () { if (P.au === au) { P.au = null; P.now = null; P.on = false; P.mode = null; emit(); } });
    P.au = au; au.play().catch(function () { if (P.au === au) { P.au = null; P.on = false; P.now = null; P.mode = null; emit(); } });
  }
  function next() {
    if (!P.on || P.mode !== 'crate') return;
    if (!P.queue.length) {
      crate().then(function (c) {
        if (!c.length) { P.on = false; P.now = null; emit(); return; }
        P.queue = shuffle(c.slice());
        next();
      });
      return;
    }
    var rec = P.queue.shift();
    resolve(rec).then(function (t) {
      if (!P.on) return;
      if (!t) { next(); return; }
      crackle(1.1);
      setTimeout(function () {
        if (!P.on) return;
        var au = new Audio(t.url); au.preload = 'auto'; au.volume = P.vol;
        au.addEventListener('ended', function () { if (P.au === au && P.mode === 'crate') { P.au = null; crackle(0.8); setTimeout(next, 700); } });
        au.addEventListener('error', function () { if (P.au === au) { P.au = null; setTimeout(next, 300); } });
        P.au = au; P.now = t; emit();
        au.play().catch(function () { if (P.au === au) { P.au = null; P.on = false; P.now = null; emit(); } });
      }, 900);
    });
  }

  window.PirateRadio = {
    name: 'Petunia’s Pirate Radio',
    where: 'shellac, static and the century before last',
    on: function () { if (P.on && P.mode === 'crate') return; stopAu(); P.on = true; P.mode = 'crate'; P.now = null; emit(); next(); },
    off: function () { P.on = false; P.now = null; P.mode = null; stopAu(); emit(); },
    toggle: function () { P.on ? this.off() : this.on(); return P.on; },
    skip: function () { if (!P.on || P.mode !== 'crate') return; stopAu(); next(); },
    tune: function (st) { crackle(0.9); single(st.u, { title: st.n, artist: st.d, year: '', live: true }, true); },
    play: function (rec) {   // one record from the Archive, on demand (the "dig" box)
      crackle(1.0); P.on = true; P.mode = 'record'; P.now = { title: 'finding ' + (rec.title || rec.id) + '…', artist: '', year: '' }; emit();
      resolve(rec).then(function (t) { if (P.mode !== 'record') return; if (!t) { P.on = false; P.now = null; P.mode = null; emit(); return; } single(t.url, t, false); });
    },
    mode: function () { return P.mode; },
    stations: STATIONS,
    setVolume: function (v) { P.vol = Math.max(0, Math.min(1, v)); if (P.au) P.au.volume = P.vol; },
    isOn: function () { return P.on; },
    now: function () { return P.now; },
    nowText: function () { var t = P.now; return t ? t.title + (t.artist ? ' — ' + t.artist : '') + (t.year ? ' (' + t.year + ')' : '') : ''; },
    listen: function (f) { P.listeners.push(f); },
    crate: crate
  };
})();

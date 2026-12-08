// Ghost promos: they wait backstage until their episode's release date, then step on stage.
// data/tv.json lists each programme with its release date (YYYY-MM-DD, Boston time).
// On a page with #promo-shelf only released ones show, newest first.
// On backstage (#promo-wings) every one shows, marked "on stage" or "in the wings until ...".
(function () {
  var stage = document.getElementById('promo-shelf');
  var wings = document.getElementById('promo-wings');
  if (!stage && !wings) return;

  function today() {
    // the date in Boston, so a Sunday release goes up at midnight Eastern
    try {
      return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    } catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  function nice(d) {
    var p = d.split('-').map(Number);
    return new Date(p[0], p[1] - 1, p[2]).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
  }
  function card(p, note) {
    var f = document.createElement('figure'); f.className = 'anim-card';
    var v = document.createElement('video');
    v.controls = true; v.playsInline = true; v.preload = 'none';
    v.poster = 'assets/video/' + p.file + '.jpg'; v.src = 'assets/video/' + p.file + '.mp4';
    var c = document.createElement('figcaption');
    function span(cls, txt) { var s = document.createElement('span'); s.className = cls; s.textContent = txt; c.appendChild(s); }
    span('song-title', p.title); span('song-tag', p.tag || p.kind);
    if (p.desc) span('song-desc', p.desc);
    if (note) span('song-tag promo-note', note);
    f.appendChild(v); f.appendChild(c);
    return f;
  }

  fetch('data/tv.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (data) {
    var list = (data.programmes || []).slice();
    var now = today();
    list.sort(function (a, b) { return a.release < b.release ? 1 : -1; });
    if (stage) {
      var out = list.filter(function (p) { return p.release <= now; });
      out.forEach(function (p) { stage.appendChild(card(p)); });
      var sec = document.getElementById('promo-section');
      if (sec) sec.hidden = out.length === 0;
    }
    if (wings) {
      list.slice().reverse().forEach(function (p) {
        wings.appendChild(card(p, p.release <= now ? 'On the Televisor since ' + nice(p.release) : 'In the wings until ' + nice(p.release)));
      });
    }
  }).catch(function () {});

  document.addEventListener('play', function (e) {
    document.querySelectorAll('.anim-card video').forEach(function (v) { if (v !== e.target) v.pause(); });
  }, true);
})();

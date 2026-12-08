// A little television beside the jar on the home page, so the jar ghost has something to watch.
// It plays the newest cartoon on the Televisor, silently, on a loop. Tap it to go to tv.html.
(function () {
  function today() {
    try { return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date()); }
    catch (e) { return new Date().toISOString().slice(0, 10); }
  }
  function build(p) {
    var jar = document.querySelector('header.site .medallion');
    if (!jar) return;
    var host = jar.parentNode.classList.contains('jar-wrap') ? jar.parentNode : null;
    if (!host) { setTimeout(function () { build(p); }, 300); return; }   // wait for the jar's wrapper
    if (host.querySelector('.mini-tv')) return;
    var a = document.createElement('a');
    a.className = 'mini-tv'; a.href = 'tv.html#' + p.id;
    a.setAttribute('aria-label', 'The Televisor: now showing ' + p.title + '. Tap to watch.');
    var scr = document.createElement('span'); scr.className = 'mini-tv-screen';
    var v = document.createElement('video');
    v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('muted', '');
    v.preload = 'metadata'; v.poster = 'assets/video/' + p.file + '.jpg';
    var calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!calm) { v.autoplay = true; v.src = 'assets/video/' + p.file + '.mp4'; }
    scr.appendChild(v);
    var knobs = document.createElement('span'); knobs.className = 'mini-tv-knobs'; knobs.innerHTML = '<i></i><i></i>';
    var lab = document.createElement('span'); lab.className = 'mini-tv-label'; lab.textContent = 'now showing';
    a.appendChild(scr); a.appendChild(knobs); a.appendChild(lab);
    host.appendChild(a);
    if (!calm) v.play().catch(function () {});
  }
  fetch('data/tv.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (data) {
    var d = today();
    var on = (data.programmes || []).map(function (p, i) { return [p, i]; }).filter(function (x) { return x[0].release <= d; })
      .sort(function (a, b) { return a[0].release === b[0].release ? a[1] - b[1] : (a[0].release < b[0].release ? 1 : -1); });
    if (on.length) build(on[0][0]);
  }).catch(function () {});
})();

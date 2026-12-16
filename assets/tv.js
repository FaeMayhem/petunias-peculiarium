// The Peculiarium Televisor: plays the ghost cartoons one after another.
// data/tv.json holds the programmes; each appears on its release date (Boston time).
// Before that it waits backstage ("in the wings"), where assets/promos.js shows it.
(function () {
  var video = document.getElementById('tv-video');
  if (!video) return;
  var off = document.getElementById('tv-off'), stat = document.getElementById('tv-static');
  var now = document.getElementById('tv-now'), guide = document.getElementById('tv-guide');
  var binge = document.getElementById('tv-binge'), share = document.getElementById('tv-share');
  var list = [], cur = 0, on = false;
  var screen = video.closest('.tv-screen');
  if (screen) {
    video.addEventListener('playing', function () { screen.classList.add('live'); });
    ['pause', 'ended', 'emptied'].forEach(function (ev) { video.addEventListener(ev, function () { screen.classList.remove('live'); }); });
  }

  function today() {
    try { return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date()); }
    catch (e) { return new Date().toISOString().slice(0, 10); }
  }

  // a burst of static between programmes
  var sctx = stat.getContext('2d'), sTimer = null;
  function staticBurst(ms) {
    stat.classList.add('on');
    var img = sctx.createImageData(stat.width, stat.height);
    clearInterval(sTimer);
    sTimer = setInterval(function () {
      for (var i = 0; i < img.data.length; i += 4) { var v = Math.random() * 255 | 0; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 255; }
      sctx.putImageData(img, 0, 0);
    }, 50);
    setTimeout(function () { clearInterval(sTimer); stat.classList.remove('on'); }, ms || 350);
  }

  function show(i, play) {
    if (!list.length) return;
    cur = (i + list.length) % list.length;
    var p = list[cur];
    video.poster = 'assets/video/' + p.file + '.jpg';
    video.src = 'assets/video/' + p.file + '.mp4';
    now.innerHTML = '';
    var t = document.createElement('span'); t.className = 'song-title'; t.textContent = p.title;
    var k = document.createElement('span'); k.className = 'song-tag'; k.textContent = p.kind + ' · ' + (cur + 1) + ' of ' + list.length;
    var d = document.createElement('span'); d.className = 'song-desc'; d.textContent = p.desc || '';
    now.appendChild(t); now.appendChild(k); now.appendChild(d);
    if (p.spotify) { var a = document.createElement('a'); a.href = p.spotify; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Hear the episode on Spotify'; a.className = 'song-desc'; now.appendChild(a); }
    Array.prototype.forEach.call(guide.querySelectorAll('.tv-card'), function (c) { var me = +c.dataset.i === cur; c.classList.toggle('playing', me); if (me && c.parentNode.scrollTo) { var sh = c.parentNode; sh.scrollTo({ left: c.offsetLeft - sh.offsetLeft - (sh.clientWidth - c.clientWidth) / 2, behavior: 'smooth' }); } });
    try { history.replaceState(null, '', '#' + p.id); } catch (e) {}
    if (play) { staticBurst(); setTimeout(function () { video.play().catch(function () {}); }, 300); }
  }

  function switchOn() {
    if (on) return; on = true; off.style.display = 'none'; video.controls = true; var pb = document.getElementById('tv-power'); if (pb) pb.innerHTML = '&#x23FB; Switch off';
    staticBurst(500); setTimeout(function () { video.play().catch(function () {}); }, 450);
  }
  off.addEventListener('click', switchOn);
  off.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); switchOn(); } });
  document.getElementById('tv-next').addEventListener('click', function () { if (!on) { on = true; off.style.display = 'none'; video.controls = true; } show(cur + 1, true); });
  document.getElementById('tv-prev').addEventListener('click', function () { if (!on) { on = true; off.style.display = 'none'; video.controls = true; } show(cur - 1, true); });
  function full() {
    if (!on) switchOn();
    var el = video;
    try {
      if (el.requestFullscreen) el.requestFullscreen().then(function () { try { screen.orientation.lock('portrait').catch(function () {}); } catch (e) {} }).catch(function () {});
      else if (el.webkitEnterFullscreen) el.webkitEnterFullscreen();
      else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
    } catch (e) {}
    video.play().catch(function () {});
  }
  document.getElementById('tv-full').addEventListener('click', full);
  var pbtn = document.getElementById('tv-power');
  pbtn.addEventListener('click', function () {
    if (!on) { switchOn(); pbtn.innerHTML = '&#x23FB; Switch off'; return; }
    video.pause(); on = false; off.style.display = ''; video.controls = false; staticBurst(250); pbtn.innerHTML = '&#x23FB; Switch on';
  });
  video.addEventListener('dblclick', full);
  var lastTap = 0;
  video.addEventListener('touchend', function (e) { var n = Date.now(); if (n - lastTap < 320) { e.preventDefault(); full(); } lastTap = n; });
  video.addEventListener('ended', function () { if (binge.checked) show(cur + 1, true); });
  function linkFor(p) { return location.href.split('#')[0] + '#' + (p ? p.id : ''); }
  function shareProgramme(p, btn, label) {
    var url = linkFor(p), title = p ? p.title + ' | Petunia\'s Peculiarium' : 'Petunia\'s Peculiarium';
    function done(msg) { btn.textContent = msg; setTimeout(function () { btn.innerHTML = label; }, 1800); }
    if (navigator.share) { navigator.share({ title: title, text: p && p.desc ? p.desc : '', url: url }).catch(function () {}); return; }
    (navigator.clipboard ? navigator.clipboard.writeText(url) : Promise.reject()).then(function () { done('Link copied'); })
      .catch(function () { prompt('Copy this link:', url); });
  }
  share.addEventListener('click', function () { shareProgramme(list[cur], share, '&#x2934; Share this one'); });

  fetch('data/tv.json?v=' + Date.now(), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (data) {
    var d = today();
    list = (data.programmes || []).filter(function (p) { return p.release <= d; });
    // newest first; keep the file's order for things released the same day
    list = list.map(function (p, i) { return [p, i]; }).sort(function (a, b) { return a[0].release === b[0].release ? a[1] - b[1] : (a[0].release < b[0].release ? 1 : -1); }).map(function (x) { return x[0]; });
    // shelves: one short sideways strip per kind of programme, newest first in each
    var SHELVES = [
      ['New episodes', function (p) { return /^Episode/.test(p.kind); }],
      ['Holidays you\u2019ve never heard of', function (p) { return p.kind === 'Holiday'; }],
      ['Atticus tries modern things', function (p) { return p.series === 'atticus-modern'; }],
      ['Petunia', function (p) { return p.series === 'petunia'; }],
      ['Sketches and oddities', function (p) { return p.kind === 'Sketch' || p.kind === 'Oddity'; }],
      ['Early sketches', function () { return true; }]
    ];
    var placed = {};
    SHELVES.forEach(function (sh) {
      var items = [];
      list.forEach(function (p, i) { if (!placed[i] && sh[1](p)) { placed[i] = 1; items.push(i); } });
      if (!items.length) return;
      var box = document.createElement('section'); box.className = 'tv-shelf';
      var h = document.createElement('h3'); h.textContent = sh[0];
      var n = document.createElement('small'); n.textContent = ' ' + items.length; h.appendChild(n);
      var strip = document.createElement('div'); strip.className = 'tv-strip';
      items.forEach(function (i) {
        var p = list[i];
        var card = document.createElement('button'); card.className = 'tv-card'; card.type = 'button'; card.dataset.i = i;
        card.setAttribute('aria-label', 'Tune in: ' + p.title);
        var im = document.createElement('img'); im.src = 'assets/video/' + p.file + '.jpg'; im.alt = ''; im.loading = 'lazy';
        var s = document.createElement('span'); s.textContent = p.title;
        card.appendChild(im); card.appendChild(s);
        card.addEventListener('click', function () { if (!on) { on = true; off.style.display = 'none'; video.controls = true; } show(i, true); var t = document.querySelector('.televisor'), r = t.getBoundingClientRect(), nb = document.querySelector('nav.site-nav'), nh = nb ? nb.getBoundingClientRect().height : 0, room = innerHeight - nh, hh = r.height + 30; window.scrollTo({ top: Math.max(0, r.top + scrollY - 30 - nh - Math.max(12, (room - hh) / 2)), behavior: 'smooth' }); });
        strip.appendChild(card);
      });
      box.appendChild(h); box.appendChild(strip); guide.appendChild(box);
    });
    var want = location.hash.slice(1), start = 0;
    list.forEach(function (p, i) { if (p.id === want) start = i; });
    show(start, false);
    var soc = document.getElementById('tv-socials');
    (data.socials || []).forEach(function (s) {
      var a = document.createElement('a'); a.href = s.url; a.textContent = s.name; a.target = '_blank'; a.rel = 'noopener'; soc.appendChild(a);
    });
  }).catch(function () { now.textContent = 'The televisor is warming up. Try again in a moment.'; });
})();

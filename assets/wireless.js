/* The wireless, full screen (27 Dec 2026, Marie: "click through to the radio screen that we're using currently on my Roku,
   so people can see that radio image … and be given the same options"). The console picture, a dial of stations,
   Petunia's Pirate Radio with now-playing and next record, a box to dig the Archive for any pre-1926 record, and the
   Roku route. An overlay, not a page, so the set keeps playing as people walk round the house. Audio: assets/pirate.js. */
(function () {
  var W = null, PR = function () { return window.PirateRadio; };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function css() {
    if (document.getElementById('wl-css')) return;
    var st = document.createElement('style'); st.id = 'wl-css';
    st.textContent =
      '.wl{position:fixed;inset:0;z-index:9000;background:#120d14 url(assets/img/wireless-console.jpg) center/cover no-repeat;color:#eadfc6;font-family:Georgia,serif;overflow:auto;-webkit-overflow-scrolling:touch}' +
      '.wl::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(18,13,20,.15) 0,rgba(18,13,20,.0) 35%,rgba(18,13,20,.88) 62%,#120d14 100%);pointer-events:none}' +
      '.wl-in{position:relative;max-width:720px;margin:0 auto;padding:46vh 16px 40px}' +
      '.wl-top{position:absolute;top:10px;right:12px;display:flex;gap:8px}' +
      '.wl button{font:inherit;cursor:pointer;border:1px solid rgba(234,223,198,.35);background:rgba(30,20,28,.75);color:#eadfc6;border-radius:6px;padding:9px 13px}' +
      '.wl button.on{background:#6a3fb0;border-color:#8a5cd8;color:#fff}' +
      '.wl button:disabled{opacity:.5}' +
      '.wl h3{margin:18px 0 8px;font-weight:normal;font-style:italic;color:#c9b7e8;font-size:1.05rem}' +
      '.wl-now{min-height:1.5em;margin:0 0 6px;font-size:1.05rem}' +
      '.wl-row{display:flex;flex-wrap:wrap;gap:8px}' +
      '.wl-st{display:grid;gap:6px}' +
      '.wl-st button{text-align:left;display:flex;flex-direction:column;gap:2px}' +
      '.wl-st small{opacity:.7;font-size:.85em}' +
      '.wl input{font:inherit;width:100%;box-sizing:border-box;padding:10px;border-radius:6px;border:1px solid rgba(234,223,198,.35);background:rgba(30,20,28,.8);color:#fff;margin:0 0 8px}' +
      '.wl-list{display:grid;gap:4px;max-height:40vh;overflow:auto}' +
      '.wl-list button{text-align:left}' +
      '.wl-list button span{display:block;opacity:.7;font-size:.85em}' +
      '.wl p.wl-sm{font-size:.85rem;opacity:.75;line-height:1.4}' +
      '.wl a{color:#c9b7e8}';
    document.head.appendChild(st);
  }

  function nowLine() {
    var P = PR(); if (!P || !P.isOn()) return 'The set is warm and silent.';
    var n = P.now(); if (!n) return 'Winding the gramophone…';
    if (n.live) return 'Tuned to ' + n.title + ' — ' + n.artist;
    if (P.mode() === 'record') return '♪ ' + n.title + (n.artist ? ' — ' + n.artist : '') + (n.year ? ' (' + n.year + ')' : '');
    return 'Petunia’s Pirate Radio ♪ ' + P.nowText();
  }

  function render() {
    if (!W) return; var P = PR();
    W.querySelector('.wl-now').textContent = nowLine();
    var crateOn = P && P.isOn() && P.mode() === 'crate';
    W.querySelector('[data-a="crate"]').textContent = crateOn ? '■ Switch off' : '▶ Petunia’s Pirate Radio';
    W.querySelector('[data-a="crate"]').classList.toggle('on', crateOn);
    W.querySelector('[data-a="skip"]').disabled = !crateOn;
    W.querySelectorAll('.wl-st button').forEach(function (b) { b.classList.toggle('on', !!(P && P.isOn() && P.now() && P.now().live && P.now().title === b.dataset.n)); });
  }

  function open() {
    css();
    if (W) { W.style.display = ''; render(); return; }
    var P = PR();
    W = document.createElement('div'); W.className = 'wl'; W.setAttribute('role', 'dialog'); W.setAttribute('aria-label', 'The wireless');
    W.innerHTML = '<div class="wl-top"><button type="button" data-a="close">Close, keep playing</button><button type="button" data-a="off">Switch off</button></div>' +
      '<div class="wl-in">' +
      '<p class="wl-now" aria-live="polite"></p>' +
      '<div class="wl-row"><button type="button" data-a="crate"></button><button type="button" data-a="skip">Next record ▸</button></div>' +
      '<p class="wl-sm">Petunia’s own crate: 78s she has picked by hand, all recorded before 1926. The crate grows as she digs.</p>' +
      '<h3>Turn the dial</h3><div class="wl-st">' +
      (P ? P.stations.map(function (s) { return '<button type="button" data-n="' + esc(s.n) + '">' + esc(s.n) + '<small>' + esc(s.d) + '</small></button>'; }).join('') : '') + '</div>' +
      '<p class="wl-sm">These are real broadcasters and nobody in this house controls what they play. Records and radio dramas of the 1900s–1940s can carry the racism and other prejudices of their time.</p>' +
      '<h3>Dig the Archive</h3><input type="search" placeholder="Any record before 1926: a song, a singer, “ragtime”, “hawaiian”…" aria-label="Search the Great 78 Project">' +
      '<div class="wl-list"></div>' +
      '<p class="wl-sm">Records from the Internet Archive’s Great 78 Project, played straight from their shelves. ' +
      'Got a Roku? <a href="https://github.com/FaeMayhem/roku-link#readme" target="_blank" rel="noopener">The same set, on your TV</a>.</p>' +
      '</div>';
    var close = function () { W.style.display = 'none'; };
    W.querySelector('[data-a="close"]').addEventListener('click', close);
    W.querySelector('[data-a="off"]').addEventListener('click', function () { if (P) P.off(); close(); });
    W.querySelector('[data-a="crate"]').addEventListener('click', function () { if (!P) return; if (P.isOn() && P.mode() === 'crate') P.off(); else { P.setVolume(1); P.on(); } render(); });
    W.querySelector('[data-a="skip"]').addEventListener('click', function () { if (P) P.skip(); });
    W.querySelectorAll('.wl-st button').forEach(function (b) {
      b.addEventListener('click', function () {
        var st = P.stations.filter(function (s) { return s.n === b.dataset.n; })[0]; if (!st) return;
        if (P.isOn() && P.now() && P.now().live && P.now().title === st.n) { P.off(); } else { P.setVolume(1); P.tune(st); }
        render();
      });
    });
    var q = W.querySelector('input'), list = W.querySelector('.wl-list'), dug = [];
    var dig = function () {
      var t = q.value.trim(); if (!t) return;
      list.innerHTML = '<button type="button" disabled>Digging…</button>';
      var qq = 'collection:georgeblood AND date:[1890-01-01 TO 1925-12-31] AND (' + t.replace(/[()]/g, ' ') + ')';
      fetch('https://archive.org/advancedsearch.php?q=' + encodeURIComponent(qq) + '&fl[]=identifier&fl[]=title&fl[]=creator&fl[]=date&sort[]=downloads+desc&rows=40&output=json')
        .then(function (r) { return r.json(); }).then(function (j) {
          dug = (j.response.docs || []).map(function (x) { return { id: x.identifier, title: x.title || x.identifier, artist: Array.isArray(x.creator) ? x.creator[0] : (x.creator || ''), year: (x.date || '').slice(0, 4) }; });
          list.innerHTML = dug.length ? dug.map(function (d, i) { return '<button type="button" data-i="' + i + '">' + esc(d.title) + '<span>' + esc(d.artist) + (d.year ? ' · ' + d.year : '') + '</span></button>'; }).join('') : '<button type="button" disabled>Nothing in the crates by that name.</button>';
          list.querySelectorAll('button[data-i]').forEach(function (b) { b.addEventListener('click', function () { P.setVolume(1); P.play(dug[+b.dataset.i]); render(); }); });
        }).catch(function () { list.innerHTML = '<button type="button" disabled>The Archive isn’t answering. Try again later.</button>'; });
    };
    q.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); dig(); } });
    q.addEventListener('search', dig);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && W && W.style.display !== 'none') close(); });
    if (P) P.listen(function () { render(); });
    document.body.appendChild(W); render();
  }

  window.Wireless = { open: open };
})();

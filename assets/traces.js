/* The house's visitor log (home page). Anonymous: a random id made on this phone, no names, no addresses.
   Counts what gets tapped in the study and the walk-in study, which walls people turn to, whether they step in,
   how long they stay and the last thing they tapped. Sends one small summary when the page is put away.
   Not sent from Marie's own devices (backstage "this device is mine"), nor when the browser asks not to be tracked.
   Worker: POST {api_url}/visit (api_url in data/notes.json). Read on backstage: "The house ledger". */
(function () {
  var mine = false, quiet = false;
  try { mine = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
  quiet = navigator.globalPrivacyControl === true || navigator.doNotTrack === '1' || window.doNotTrack === '1';
  var vid = '';
  try { vid = localStorage.getItem('pec-vid') || ''; if (!/^[a-z0-9]{8,24}$/.test(vid)) { vid = (Math.random().toString(36).slice(2) + Date.now().toString(36)).slice(0, 16); localStorage.setItem('pec-vid', vid); } } catch (e) { vid = Math.random().toString(36).slice(2, 14); }

  var api = '';
  fetch('data/notes.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) { api = String(c.api_url || '').replace(/\/$/, ''); }).catch(function () {});

  var taps = {}, walls = {}, finds = {}, last = '', entered = false, seconds = 0, all = {};
  function bump(o, k) { if (!k) return; k = String(k).toLowerCase().replace(/\s+/g, ' ').trim().slice(0, 44); o[k] = (o[k] || 0) + 1; }
  function nameOf(el) {
    if (el.matches('.st-key')) return 'key';
    if (el.matches('.st-peeper-eyes')) return 'window visitor';
    if (el.closest('.st-reply')) return 'write back: ' + (el.getAttribute('aria-label') || '').replace(/^(write|draw|ask)\s+/i, '');
    if (el.matches('.h-out')) return 'step out';
    if (el.matches('.h-turn')) return 'turn arrows';
    if (el.matches('.h-slot')) return 'letter slot';
    if (el.matches('.h-wip')) return 'dust-cover note';
    if (el.matches('.h-hot')) return (el.getAttribute('aria-label') || 'something').split(/[.,:]/)[0];
    var c = (el.className && el.className.baseVal === undefined ? el.className : '') .split(/\s+/).filter(function (x) { return /^st-[a-z]/.test(x); })[0];
    if (c) return c.slice(3);
    if (el.tagName === 'A') return 'link ' + (el.getAttribute('href') || '').replace(/^https?:\/\/[^/]+/, '').slice(0, 30);
    return '';
  }
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('.st, .st-peeper-eyes, .st-reply button, .h-hot, .h-out, .h-turn, .h-slot, header a, main a');
    if (!el) return;
    var n = nameOf(el); if (!n) return;
    bump(taps, n); bump(all, n); last = n;
  }, true);
  // every room gone into, the picture rooms and the 3D ones (Marie, 28 Dec: "no accounting for who's been where"); sent among the taps as "room: the kitchen"
  window.addEventListener('pec-room', function (e) { var r = String(e.detail || '').normalize('NFD').replace(/[\u0300-\u036f]/g, ''); if (!r) return; entered = true; bump(taps, 'room: ' + r); last = 'room: ' + r.toLowerCase(); });
  // stepping in, the walls you turn to, and things you saw
  new MutationObserver(function () { if (document.body.classList.contains('in-house')) entered = true; }).observe(document.body, { attributes: true, attributeFilter: ['class'] });
  window.addEventListener('pec-facing', function (e) { bump(walls, e.detail); });
  window.addEventListener('pec-find', function (e) { bump(finds, e.detail); });
  function watchStudy() {
    var st = document.querySelector('.study'); if (!st) return setTimeout(watchStudy, 500);
    new MutationObserver(function () { if (st.classList.contains('peeped') && !finds['window visitor']) bump(finds, 'window visitor'); }).observe(st, { attributes: true, attributeFilter: ['class'] });
  }
  watchStudy();
  // time on the page, only while it's showing
  setInterval(function () { if (!document.hidden) seconds++; }, 1000);

  function send() {
    if (mine || quiet || !api) return;
    if (seconds < 3 && !Object.keys(taps).length) return;
    var m = ''; try { m = window.PeculiariumSocietyToken ? window.PeculiariumSocietyToken() : (localStorage.getItem('pec-member') || ''); } catch (e) {}
    var body = JSON.stringify({ vid: vid, m: m, page: location.pathname.replace(/index\.html$/, '') || '/', seconds: seconds, entered: entered, walls: walls, taps: taps, finds: finds, last: last,
      device: (window.matchMedia && matchMedia('(pointer: coarse)').matches) ? 'phone' : 'desktop' });
    try { navigator.sendBeacon(api + '/visit', new Blob([body], { type: 'text/plain' })); } catch (e) {}
    taps = {}; walls = {}; finds = {}; seconds = 0; entered = document.body.classList.contains('in-house');   // if they come back, the next summary counts only what's new
  }
  document.addEventListener('visibilitychange', function () { if (document.visibilityState === 'hidden') send(); });
  window.addEventListener('pagehide', send);

  // one plain line in the footer, so nobody is counted without being told
  var f = document.querySelector('footer.site .wrap');
  if (f) { var p = document.createElement('p'); p.className = 'small traces-note';
    p.textContent = 'The house keeps a tally of what gets tapped and how long people stay, so it can get better. It keeps no addresses, and no names except for the few people helping test it.';
    f.appendChild(p); }

  window.PeculiariumTraces = { vid: function () { return vid; }, trail: function () { return all; }, api: function () { return api; } };
})();

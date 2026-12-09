/* The Lantern & Lancet Society (home page, inside the walk-in study).
   - The DESK DRAWER (front wall) pulls out to show what's in it: sealed envelopes addressed to someone
     (personal parcels Marie makes on backstage), the SIGIL TOKEN, and the old "take an episode" programme.
   - An envelope opens only with the word Marie gave its owner (checked by the worker, first claim wins;
     everyone else then sees "Already collected."). Inside: a teacup to paint, a room key, sometimes a tester pin.
   - The SIGIL TOKEN can be seen by everyone, but only lifts for Marie (curator key on this phone) and for members
     she has let backstage. Activated, it opens a portal to backstage. On a new phone: press and hold it, then give
     the word (Marie: her curator key; a member: her three-word calling card).
   - The SOCIETY SHELF beside the study door shows members' public cups. A member's room key hangs on the hook,
     and the study door opens onto the landing and her GUEST ROOM.
   Worker: {api_url}/society/* (worker/board-worker.js). Art: assets/society/*.png (tools/society_art.py).
   Preview without the worker: ?society-preview=1 (the envelope's word is "preview"; nothing is saved).
   All of Petunia's lines here are drafts for Marie. */
(function () {
  var PREVIEW = /[?&]society-preview=1/.test(location.search);
  var SUF = PREVIEW ? '-preview' : '';
  var A = 'assets/society/', SW = 824, SH = 820;
  var html = document.documentElement;
  function calm() { return html.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function ls(k, v) { try { if (v === undefined) return localStorage.getItem(k + SUF); if (v === null) localStorage.removeItem(k + SUF); else localStorage.setItem(k + SUF, v); } catch (e) { return null; } }
  function lsRaw(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function el(tag, cls, parent, htmlStr) { var e = document.createElement(tag); if (cls) e.className = cls; if (htmlStr != null) e.innerHTML = htmlStr; if (parent) parent.appendChild(e); return e; }
  var link = document.createElement('link'); link.rel = 'stylesheet'; link.href = 'assets/society.css?v=3'; document.head.appendChild(link);

  /* ---------- talking to the worker ---------- */
  var apiP = fetch('data/notes.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (c) { return String(c.api_url || '').replace(/\/$/, ''); }).catch(function () { return ''; });
  var mock = { parcels: [{ id: 1, addressee: 'C.', collected: false }], member: null };
  function call(path, body) {
    if (PREVIEW) return Promise.resolve(fake(path, body || {}));
    return apiP.then(function (api) {
      if (!api) throw new Error('no api');
      return fetch(api + path, body ? { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) } : { cache: 'no-store' });
    }).then(function (r) { return r.json().then(function (j) { j.status = r.status; return j; }); });
  }
  function fake(path, b) {
    if (path === '/society/parcels') return { ok: true, parcels: mock.parcels };
    if (path === '/society/shelf') return { ok: true, cups: [{ id: 9, label: 'M. A.', pattern: 'roses', rank: 3 }].concat(mock.member && mock.member.painted && mock.member.shown !== 'private' ? [{ id: 1, label: mock.member.shown === 'name' ? mock.member.public_name : initials(mock.member.name), pattern: mock.member.pattern, rank: mock.member.rank }] : []) };
    if (path === '/society/open') {
      if (String(b.word || '').trim().toLowerCase() !== 'preview') return { ok: false, error: 'That isn’t the word. The seal stays shut.', status: 403 };
      mock.parcels[0].collected = true;
      mock.member = { id: 1, name: 'C.', shown: 'initials', public_name: '', pattern: 'willow', room: {}, jars: {}, rank: 0, tester: true, backstage: true, painted: false };
      return { ok: true, token: 'p'.repeat(48), card: 'lantern-thistle-wren', member: mock.member, gives: { cup: true, room: true, tester: true, backstage: true } };
    }
    if (path === '/society/save') { var m = mock.member || (mock.member = me || {}); ['name', 'shown', 'public_name', 'pattern'].forEach(function (k) { if (b[k] != null) m[k] = b[k]; }); m.room = Object.assign({}, m.room, b.room || {}); m.painted = true; return { ok: true, member: m }; }
    if (path === '/society/me') return mock.member ? { ok: true, member: mock.member } : { ok: false };
    if (path === '/society/sigil') return (b.key || (me && me.backstage)) ? { ok: true } : { ok: false, error: 'It won’t come out of the drawer for you.' };
    if (path === '/society/restore') return { ok: false, error: 'No cup in this house answers to that card.' };
    return { ok: false };
  }
  function initials(n) { var p = String(n || '').trim().split(/\s+/).filter(Boolean).slice(0, 3); return p.length ? p.map(function (x) { return x[0].toUpperCase() + '.'; }).join(' ') : '?'; }

  /* ---------- who is this phone? ---------- */
  var token = ls('pec-member') || '', me = null;
  try { me = JSON.parse(ls('pec-member-info') || 'null'); } catch (e) { me = null; }
  if (PREVIEW && me) mock.member = me;
  function remember(t, m) {
    if (t) { token = t; ls('pec-member', t); }
    if (m) { me = m; ls('pec-member-info', JSON.stringify(m)); ls('pec-member-backstage', m.backstage ? '1' : null); }
  }
  if (token && !PREVIEW) call('/society/me', { token: token }).then(function (j) { if (j.ok) { remember(null, j.member); paintShelf(); } }).catch(function () {});
  function hasRoom() { return !!(token && me); }
  function jarsFound() { var C = window.PeculiariumCurios; var out = {}; if (C) C.specimens.forEach(function (s) { if (C.found[s.id]) out[s.id] = 1; }); return out; }
  function rankNow() { var C = window.PeculiariumCurios, n = C && C.count ? C.count() : 0; return n >= 10 ? 3 : n >= 6 ? 2 : n >= 3 ? 1 : 0; }
  function curatorKey() { return lsRaw('pec-curator-key') || ''; }

  /* ---------- pictures: the teacup, the sigil, an envelope ---------- */
  var PATTERNS = [['willow', 'Blue willow'], ['roses', 'Roses'], ['moths', 'Moths'], ['skull', 'A small skull']];
  var uid = 0;
  function cupSVG(pattern, name, rank, opts) {
    opts = opts || {}; var id = 'cup' + (++uid);
    var body = { willow: '#f4f1ea', roses: '#f6eedf', moths: '#5d5a63', skull: '#f2efe8' }[pattern] || '#f4f1ea';
    var gold = '#d9b25f', ink = { willow: '#2c4f8f', roses: '#b4546a', moths: '#e8e0c8', skull: '#1d1a1c' }[pattern];
    var art = '';
    if (pattern === 'willow') art = '<path d="M30 70 q10 -22 22 -8 q8 -18 18 -2" fill="none" stroke="' + ink + '" stroke-width="3"/><path d="M40 74 l0 -14 M42 60 q-8 8 -14 4 M42 62 q8 6 12 2" stroke="' + ink + '" stroke-width="2" fill="none"/><rect x="56" y="62" width="16" height="10" fill="' + ink + '"/><path d="M54 62 l10 -7 l10 7z" fill="' + ink + '"/><path d="M30 52 l4 3 l4 -3 M44 48 l4 3 l4 -3" stroke="' + ink + '" stroke-width="2" fill="none"/>';
    else if (pattern === 'roses') art = [[34, 62], [58, 70], [76, 58]].map(function (p) { return '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="8" fill="' + ink + '"/><path d="M' + (p[0] - 3) + ' ' + p[1] + ' a3 3 0 1 1 5 2" stroke="#f6eedf" stroke-width="1.6" fill="none"/><path d="M' + (p[0] + 7) + ' ' + (p[1] + 4) + ' q6 2 9 -3" stroke="#5f8a55" stroke-width="3" fill="none"/>'; }).join('');
    else if (pattern === 'moths') art = [[36, 60], [66, 70], [80, 54]].map(function (p) { var x = p[0], y = p[1]; return '<path d="M' + x + ' ' + y + ' l-10 -6 l-2 8 l8 4z M' + x + ' ' + y + ' l10 -6 l2 8 l-8 4z" fill="' + ink + '"/><path d="M' + x + ' ' + (y - 5) + ' l0 11" stroke="#3a3840" stroke-width="2.4"/>'; }).join('');
    else art = [[40, 64], [72, 64]].map(function (p) { var x = p[0], y = p[1]; return '<path d="M' + (x - 7) + ' ' + (y - 2) + ' a7 7 0 1 1 14 0 l0 5 l-3 0 l0 3 l-8 0 l0 -3 l-3 0z" fill="' + ink + '"/><circle cx="' + (x - 3) + '" cy="' + (y - 2) + '" r="2" fill="' + body + '"/><circle cx="' + (x + 3) + '" cy="' + (y - 2) + '" r="2" fill="' + body + '"/>'; }).join('');
    var rim = rank >= 1 ? gold : ink, foot = rank >= 2 ? gold : ink, handle = rank >= 3 ? gold : body;
    var label = name ? '<text x="56" y="' + (pattern === 'roses' || pattern === 'willow' ? 50 : 48) + '" text-anchor="middle" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" font-size="' + (String(name).length > 10 ? 9 : 12) + '" fill="' + gold + '" stroke="#6b4a14" stroke-width=".35">' + esc(name) + '</text>' : '';
    return '<svg class="soc-cup-svg" viewBox="0 0 120 100" role="img" aria-label="' + esc(opts.alt || 'A teacup') + '">' +
      '<defs><clipPath id="' + id + '"><path d="M14 30 h84 q-2 40 -24 52 h-36 q-22 -12 -24 -52z"/></clipPath></defs>' +
      '<ellipse cx="56" cy="90" rx="50" ry="8" fill="' + body + '" stroke="' + foot + '" stroke-width="2.5"/><ellipse cx="56" cy="88" rx="30" ry="4" fill="rgba(0,0,0,.12)"/>' +
      '<path d="M96 40 q20 -2 18 16 q-2 16 -26 20" fill="none" stroke="' + handle + '" stroke-width="7"/><path d="M96 40 q20 -2 18 16 q-2 16 -26 20" fill="none" stroke="rgba(0,0,0,.25)" stroke-width="7" stroke-dasharray="0" opacity="' + (rank >= 3 ? 0 : .25) + '"/>' +
      '<path d="M14 30 h84 q-2 40 -24 52 h-36 q-22 -12 -24 -52z" fill="' + body + '" stroke="rgba(0,0,0,.35)" stroke-width="1.2"/>' +
      '<g clip-path="url(#' + id + ')">' + art + '<rect x="0" y="30" width="120" height="5" fill="' + rim + '"/><rect x="30" y="78" width="60" height="4" fill="' + foot + '"/></g>' +
      '<ellipse cx="56" cy="30" rx="42" ry="6" fill="#3b2418" stroke="' + rim + '" stroke-width="2.5"/>' + label + '</svg>';
  }
  function sigilSVG() {
    return '<svg class="soc-sigil-svg" viewBox="0 0 100 100" aria-hidden="true"><defs><radialGradient id="sgb" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#f1d58e"/><stop offset=".45" stop-color="#b88a3c"/><stop offset="1" stop-color="#5e4218"/></radialGradient></defs>' +
      '<circle cx="50" cy="50" r="47" fill="url(#sgb)" stroke="#4a3210" stroke-width="2"/><circle cx="50" cy="50" r="38" fill="none" stroke="#5e4218" stroke-width="1.5"/>' +
      '<path id="sgt" d="M50 50 m-31 0 a31 31 0 1 1 62 0 a31 31 0 1 1 -62 0" fill="none"/>' +
      '<text font-family="Georgia, serif" font-size="7.4" letter-spacing="1.6" fill="#4a3210"><textPath href="#sgt" startOffset="3%">LANTERN · &amp; · LANCET · SOCIETY ·</textPath></text>' +
      '<g transform="rotate(-35 50 50)" fill="#3a2508"><rect x="48.5" y="28" width="3" height="30" rx="1"/><path d="M50 22 l3 6 h-6z"/><rect x="47" y="58" width="6" height="16" rx="2"/></g>' +
      '<g transform="rotate(35 50 50)" fill="#3a2508"><path d="M44 36 h12 l-2 -4 h-8z"/><rect x="44" y="37" width="12" height="20" rx="2" fill="none" stroke="#3a2508" stroke-width="2.4"/><path d="M50 41 q3 5 0 10 q-3 -5 0 -10z" fill="#fff3c4"/><rect x="43" y="57" width="14" height="3"/><path d="M47 32 q3 -6 6 0" fill="none" stroke="#3a2508" stroke-width="2"/></g></svg>';
  }
  function envelopeSVG(to, open) {
    return '<svg class="soc-env-svg" viewBox="0 0 160 110" aria-hidden="true">' +
      '<rect x="4" y="' + (open ? 30 : 10) + '" width="152" height="' + (open ? 76 : 96) + '" rx="3" fill="#e9dfc6" stroke="#a8946a" stroke-width="2"/>' +
      (open ? '<path d="M4 30 l76 -26 l76 26" fill="#ddd0b0" stroke="#a8946a" stroke-width="2"/><path d="M4 30 l76 40 l76 -40" fill="none" stroke="#bfae86" stroke-width="2"/>'
            : '<path d="M4 12 l76 52 l76 -52" fill="none" stroke="#bfae86" stroke-width="2"/><circle cx="80" cy="62" r="13" fill="#8e1d24"/><circle cx="80" cy="62" r="9" fill="none" stroke="#5e1016" stroke-width="2"/><path d="M74 68 l12 -12 M76 56 l9 11" stroke="#5e1016" stroke-width="2.4"/>') +
      (open ? '' : '<text x="24" y="98" font-family="\'Brush Script MT\', \'Segoe Script\', cursive" font-size="20" fill="#2a2030">' + esc(to) + '</text>') + '</svg>';
  }

  /* ---------- overlays (paper cards inside the house) ---------- */
  var open = [];
  function overlay(cls, inner, onClose) {
    var stage = document.querySelector('.soc-room') || (inHouse() && document.querySelector('.house')) || document.body;   // on top of the guest room when it's open
    var o = el('div', 'soc-ov ' + cls, stage, inner);
    o.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    o._close = function () { var i = open.indexOf(o); if (i > -1) open.splice(i, 1); o.classList.remove('on'); setTimeout(function () { o.remove(); }, 350); if (onClose) onClose(); };
    open.push(o); setTimeout(function () { o.classList.add('on'); }, 20);
    return o;
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && open.length) { e.preventDefault(); e.stopImmediatePropagation(); open[open.length - 1]._close(); } }, true);
  function H() { return window.PeculiariumHouse && window.PeculiariumHouse.ui; }
  function inHouse() { return document.body.classList.contains('in-house'); }
  var toastEl = null, toastT = 0;
  function say(t) {
    var h = H(); if (h && inHouse()) { h.say(t); return; }
    // outside the walk-in: a little note on top of the page
    if (!toastEl) { toastEl = el('div', 'soc-toast', document.body); toastEl.setAttribute('role', 'status'); }
    toastEl.textContent = t; toastEl.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 4600);
  }
  window.PeculiariumSay = say;

  /* ---------- the drawer ---------- */
  var parcels = [];
  function loadParcels() { return call('/society/parcels').then(function (j) { parcels = (j && j.parcels) || []; }).catch(function () { parcels = []; }); }
  document.addEventListener('click', function (e) {
    var d = e.target.closest && e.target.closest('.st-drawer');
    if (!d) return;                                   // the same drawer, inside the walk-in or in the picture at the top
    e.stopImmediatePropagation(); e.preventDefault();
    d.classList.add('pulled'); setTimeout(function () { d.classList.remove('pulled'); }, 600);
    openDrawer();
  }, true);
  function openDrawer() {
    if (document.querySelector('.soc-drawer')) return;
    var o = overlay('soc-drawer', '<div class="soc-drawer-box"><img class="soc-drawer-img" src="' + A + 'drawer.png" alt=""><div class="soc-items"></div></div>' +
      '<p class="soc-drawer-cap">The desk drawer</p><button type="button" class="soc-btn soc-shut">Shut the drawer</button>');
    o.querySelector('.soc-shut').addEventListener('click', function () { o._close(); });
    var items = o.querySelector('.soc-items');
    function put(cls, label, x, y, w, inner, fn) {
      var b = el('button', 'soc-item ' + cls, items, inner); b.type = 'button'; b.setAttribute('aria-label', label);
      b.style.left = (x / 824 * 100) + '%'; b.style.top = (y / 520 * 100) + '%'; b.style.width = (w / 824 * 100) + '%';
      b.addEventListener('click', function (ev) { ev.stopPropagation(); fn(b, ev); }); return b;
    }
    // the programme: the drawer's old job, taking you to an episode
    put('soc-prog', 'A folded programme. Take an episode.', 470, 250, 190, '<span>The Peculiarium<br><small>take an episode</small></span>', function () {
      var dr = document.querySelector('[data-drawer]'); o._close(); var h = H(); if (h && inHouse()) h.leave();
      setTimeout(function () { if (dr) dr.click(); else location.href = 'episodes/ep01-forty-feet-down.html'; }, 900);
    });
    // the sigil token
    var sig = put('soc-sigil', 'A brass token stamped with a lantern and a lancet', 610, 70, 120, sigilSVG(), function () { sigil(sig); });
    var held = 0, holdT = 0;
    sig.addEventListener('pointerdown', function () { held = 0; clearTimeout(holdT); holdT = setTimeout(function () { held = 1; whisper(sig); }, 900); });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (t) { sig.addEventListener(t, function () { clearTimeout(holdT); }); });
    sig.addEventListener('click', function (e) { if (held) { e.stopImmediatePropagation(); held = 0; } }, true);
    sig.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    // envelopes
    loadParcels().then(function () {
      var x = 90;
      parcels.forEach(function (p, i) {
        if (p.collected && me && ls('pec-member-parcel') === String(p.id)) return;     // yours, already taken out
        var env = put('soc-env' + (p.collected ? ' collected' : ''), p.collected ? 'An opened envelope. Already collected.' : 'A sealed envelope, addressed ' + p.addressee,
          x + (i % 3) * 30, 110 + (i % 3) * 40 + (i ? 20 : 0), 230, envelopeSVG(p.addressee, p.collected) + (p.collected ? '<span class="soc-slip">Already collected.</span>' : ''), function () {
            if (p.collected) { say(pick('env', ['Already collected. Whatever was in it found its owner.', 'Empty. Somebody had the word.'])); return; }
            seal(p);
          });
        env.style.zIndex = 3 + i;
      });
      if (!parcels.length) say('Pencils, a stub of sealing wax, a brass token. Somebody keeps this drawer almost tidy.');
    });
  }
  var picks = {};
  function pick(k, list) { picks[k] = (picks[k] || 0) + 1; return list[(picks[k] - 1) % list.length]; }

  /* ---------- the sigil ---------- */
  function sigil(b) {
    var key = curatorKey();
    if (!key && !(me && me.backstage && token)) { refuse(b); return; }
    b.classList.add('lifting');
    call('/society/sigil', key ? { key: key } : { token: token }).then(function (j) {
      if (j && j.ok) portal(b); else { b.classList.remove('lifting'); refuse(b); }
    }).catch(function () { b.classList.remove('lifting'); say('The token is warm, but nothing answers. Try again in a moment.'); });
  }
  function refuse(b) {
    b.classList.add('stuck'); setTimeout(function () { b.classList.remove('stuck'); }, 700);
    say(pick('sigil', ['It won’t come out of the drawer for you.', 'Stuck fast. It knows whose hand it wants, and that isn’t yours.', 'Cold, and heavier than it looks. Leave it be.']));
  }
  function whisper(b) {
    var o = overlay('soc-paper soc-whisper', '<form class="soc-card" autocomplete="off"><h2>The token warms in your hand</h2>' +
      '<label for="soc-wh">Say the word</label><input id="soc-wh" type="password" autocomplete="off" autocapitalize="off" spellcheck="false">' +
      '<p class="soc-err" role="alert"></p><div class="soc-btns"><button type="button" class="soc-btn soc-x">Put it back</button><button type="submit" class="soc-btn soc-go">Speak</button></div></form>');
    var f = o.querySelector('form'), inp = f.querySelector('input'), err = f.querySelector('.soc-err');
    o.querySelector('.soc-x').addEventListener('click', function () { o._close(); });
    setTimeout(function () { inp.focus(); }, 60);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var w = inp.value.trim(); if (!w) return; err.textContent = '';
      var words = w.toLowerCase().replace(/[^a-z]+/g, ' ').trim().split(' ');
      var tryCard = words.length === 3 && /^[a-z -]+$/i.test(w);
      var first = tryCard ? call('/society/restore', { card: w }).then(function (j) {
        if (j.ok) { remember(j.token, j.member); if (j.member.backstage) return { ok: true }; return { ok: false, error: 'Your cup is back on this phone, but the token still won’t lift for you.' }; }
        return call('/society/sigil', { key: w }).then(function (k) { if (k.ok) { try { localStorage.setItem('pec-curator-key', w); localStorage.setItem('pec-curator', '1'); } catch (er) {} } return k; });
      }) : call('/society/sigil', { key: w }).then(function (k) { if (k.ok) { try { localStorage.setItem('pec-curator-key', w); localStorage.setItem('pec-curator', '1'); } catch (er) {} } return k; });
      first.then(function (j) {
        if (j && j.ok) { o._close(); setTimeout(function () { portal(b); }, 300); }
        else err.textContent = (j && j.error && j.error.indexOf('drawer') < 0 ? j.error : 'Nothing happens. The token stays cold.');
      }).catch(function () { err.textContent = 'Nothing answers. Try again in a moment.'; });
    });
  }
  function portal(b) {
    var dest = '/backstage-7q2x.html';
    if (PREVIEW) dest = 'backstage-7q2x.html';
    var p = el('div', 'soc-portal', document.body, '<div class="soc-portal-ring"></div><div class="soc-portal-ring r2"></div><div class="soc-portal-core"></div><div class="soc-portal-sigil">' + sigilSVG() + '</div>');
    var r = b.getBoundingClientRect(); p.style.setProperty('--px', (r.left + r.width / 2) + 'px'); p.style.setProperty('--py', (r.top + r.height / 2) + 'px');
    hum();
    requestAnimationFrame(function () { p.classList.add('on'); });
    setTimeout(function () { p.classList.add('through'); }, calm() ? 200 : 1900);
    setTimeout(function () { location.href = dest; }, calm() ? 500 : 2700);
  }
  function hum() {
    try {
      var c = new (window.AudioContext || window.webkitAudioContext)(), t = c.currentTime;
      [55, 82.5, 110.3].forEach(function (f, i) {
        var o = c.createOscillator(), g = c.createGain(); o.type = i ? 'sine' : 'triangle';
        o.frequency.setValueAtTime(f, t); o.frequency.exponentialRampToValueAtTime(f * 2.02, t + 2.5);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.07 / (i + 1), t + .6); g.gain.linearRampToValueAtTime(0, t + 2.7);
        o.connect(g); g.connect(c.destination); o.start(t); o.stop(t + 2.8);
      });
    } catch (e) {}
  }

  /* ---------- an envelope: the word, then the cup, the card, the key ---------- */
  function seal(p) {
    var o = overlay('soc-paper', '<form class="soc-card" autocomplete="off"><div class="soc-env-big">' + envelopeSVG(p.addressee, false) + '</div>' +
      '<p class="soc-small">Sealed in red wax with a lantern and a lancet. On the front, only: <b>' + esc(p.addressee) + '</b></p>' +
      '<label for="soc-word">The word</label><input id="soc-word" autocomplete="off" autocapitalize="off" spellcheck="false">' +
      '<p class="soc-err" role="alert"></p><div class="soc-btns"><button type="button" class="soc-btn soc-x">Put it back</button><button type="submit" class="soc-btn soc-go">Break the seal</button></div></form>');
    var f = o.querySelector('form'), inp = f.querySelector('input'), err = f.querySelector('.soc-err');
    o.querySelector('.soc-x').addEventListener('click', function () { o._close(); });
    setTimeout(function () { inp.focus(); }, 60);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); if (!inp.value.trim()) { err.textContent = 'It wants a word.'; return; }
      f.classList.add('sending');
      call('/society/open', { id: p.id, word: inp.value }).then(function (j) {
        f.classList.remove('sending');
        if (!j.ok) { err.textContent = j.error || 'The seal stays shut.'; if (j.collected) p.collected = true; return; }
        remember(j.token, j.member); ls('pec-member-parcel', String(p.id)); if (j.card) ls('pec-member-card', j.card);
        try { window.dispatchEvent(new CustomEvent('pec-find', { detail: 'opened an envelope' })); } catch (er) {}
        o._close(); var d = document.querySelector('.soc-drawer'); if (d) d._close();
        setTimeout(function () { unwrap(j); }, 380);
      }).catch(function () { f.classList.remove('sending'); err.textContent = 'The seal won’t give. Try again in a moment.'; });
    });
  }
  function unwrap(j) {
    var g = j.gives || {};
    var things = ['a teacup wrapped in tissue', 'a room key on a black ribbon'];
    if (g.tester) things.push('a small brass pin stamped “Society tester”');
    var o = overlay('soc-paper', '<div class="soc-card soc-letter-card"><p class="soc-hand">My dear C.,</p>' +
      '<p class="soc-hand">' + (rankNow() >= 3 || lsRaw('pec-collector') === '1' ? 'You found every jar in this house before the paint was dry. That earns a cup with your name on it and a bed upstairs.' : 'A cup with your name on it, and a bed upstairs. The Society looks after its own.') +
      (g.backstage ? ' And the run of the back rooms. Touch whatever you like. Gently.' : '') + '</p>' +
      '<p class="soc-hand soc-sign">P. Pickman<br><small>for the Lantern &amp; Lancet Society</small></p>' +
      '<p class="soc-small">In the envelope: ' + things.join(', ').replace(/, ([^,]*)$/, ' and $1') + '.</p>' +
      '<div class="soc-btns"><button type="button" class="soc-btn soc-go">Unwrap the cup</button></div></div>');
    o.querySelector('.soc-go').addEventListener('click', function () { o._close(); setTimeout(function () { paint(true); }, 360); });
  }
  function paint(first) {
    var cur = { name: me && me.name && me.name !== 'C.' ? me.name : '', pattern: (me && me.pattern) || 'willow', shown: (me && me.shown) || 'initials', public_name: (me && me.public_name) || '' };
    var o = overlay('soc-paper soc-paint', '<form class="soc-card" autocomplete="off"><h2>' + (first ? 'Paint your cup' : 'Your cup') + '</h2>' +
      '<div class="soc-cup-big"></div>' +
      '<label for="soc-name">Your name, in gold</label><input id="soc-name" maxlength="18" value="' + esc(cur.name) + '" placeholder="as it should read on the cup">' +
      '<fieldset class="soc-pats"><legend>The pattern</legend>' + PATTERNS.map(function (p) { return '<label><input type="radio" name="pat" value="' + p[0] + '"' + (p[0] === cur.pattern ? ' checked' : '') + '><span class="soc-pat">' + cupSVG(p[0], '', 0, { alt: p[1] }) + '<small>' + p[1] + '</small></span></label>'; }).join('') + '</fieldset>' +
      '<fieldset class="soc-show"><legend>Who sees it?</legend>' +
      '<label><input type="radio" name="show" value="initials"' + (cur.shown === 'initials' ? ' checked' : '') + '> Initials only, on the Society shelf</label>' +
      '<label><input type="radio" name="show" value="name"' + (cur.shown === 'name' ? ' checked' : '') + '> My name, on the Society shelf</label>' +
      '<p class="soc-warn" hidden>Everyone who visits the house will see this name on the shelf.</p>' +
      '<label><input type="radio" name="show" value="private"' + (cur.shown === 'private' ? ' checked' : '') + '> Keep it private, in my room</label></fieldset>' +
      '<p class="soc-err" role="alert"></p><div class="soc-btns">' + (first ? '' : '<button type="button" class="soc-btn soc-x">Leave it as it was</button>') + '<button type="submit" class="soc-btn soc-go">Fire the cup</button></div></form>');
    var f = o.querySelector('form'), big = f.querySelector('.soc-cup-big'), nm = f.querySelector('#soc-name'), warn = f.querySelector('.soc-warn'), err = f.querySelector('.soc-err');
    function val(n) { var c = f.querySelector('input[name=' + n + ']:checked'); return c ? c.value : ''; }
    function draw() { big.innerHTML = cupSVG(val('pat'), nm.value.trim(), Math.max(rankNow(), (me && me.rank) || 0), { alt: 'Your teacup' }); warn.hidden = val('show') !== 'name'; }
    f.addEventListener('input', draw); f.addEventListener('change', draw); draw();
    var x = f.querySelector('.soc-x'); if (x) x.addEventListener('click', function () { o._close(); });
    f.addEventListener('submit', function (e) {
      e.preventDefault(); var name = nm.value.trim();
      if (!name) { err.textContent = 'A cup with no name gets borrowed. Put your name on it.'; nm.focus(); return; }
      f.classList.add('sending');
      call('/society/save', { token: token, name: name, shown: val('show'), public_name: val('show') === 'name' ? name : '', pattern: val('pat'), jars: jarsFound(), rank: rankNow(), room: (me && me.room) || {} }).then(function (j) {
        f.classList.remove('sending');
        if (!j.ok) { err.textContent = j.error || 'The kiln went out. Try again in a moment.'; return; }
        remember(null, j.member); paintShelf();
        o._close();
        setTimeout(function () { if (first) callingCard(true, j.held); else say(j.held ? 'Fired. The name waits for Miss Pickman’s nod before it goes on the shelf.' : 'Fired, and back where it belongs.'); }, 360);
      }).catch(function () { f.classList.remove('sending'); err.textContent = 'The kiln went out. Try again in a moment.'; });
    });
  }
  function callingCard(first, heldName) {
    var card = ls('pec-member-card') || '';
    var o = overlay('soc-paper', '<div class="soc-card"><h2>Your calling card</h2>' +
      (card ? '<p class="soc-callcard">' + esc(card.replace(/-/g, ' · ')) + '</p>' +
        '<p class="soc-small">Keep these three words somewhere safe. On another phone, give them to the brass token in the desk drawer (press and hold it), and your cup and your room come with you. Nobody else will ever be shown them, not even here again on another phone.</p>' +
        '<div class="soc-btns"><button type="button" class="soc-btn soc-copy">Copy the words</button></div>'
        : '<p class="soc-small">This phone doesn’t hold your card. If you wrote it down, it still works.</p>') +
      (first ? '<p class="soc-small">' + (me && me.shown === 'private' ? 'Your cup waits on the nightstand in your room.' : heldName ? 'Your cup is fired. The name goes on the Society shelf once Miss Pickman has looked at it.' : 'Your cup is on the Society shelf now, beside the study door.') + ' The room key fits that door too.</p>' : '') +
      '<div class="soc-btns"><button type="button" class="soc-btn soc-go">' + (first ? 'Turn round' : 'Done') + '</button></div></div>');
    var cp = o.querySelector('.soc-copy');
    if (cp) cp.addEventListener('click', function () { try { navigator.clipboard.writeText(card.replace(/-/g, ' ')).then(function () { cp.textContent = 'Copied'; }); } catch (e) { cp.textContent = 'Write them down instead'; } });
    o.querySelector('.soc-go').addEventListener('click', function () {
      o._close();
      if (first) { var h = H(); if (h) h.turn(180); setTimeout(function () { var dk = document.querySelector('.soc-door-glow'); if (dk) dk.classList.add('on'); say('The door behind you isn’t locked any more. Not for you.'); }, 900); }
    });
  }

  /* ---------- in the study: the Society shelf, the room key on its hook, the door ---------- */
  var shelfEl = null, hookEl = null;
  function setupStudy() {
    var h = H(); if (!h || shelfEl) return;
    var back = h.faces.back;
    shelfEl = el('div', 'soc-shelf', back); h.pos(shelfEl, 572, 270, 816, 390);
    shelfEl.innerHTML = '<div class="soc-shelf-cups"></div><div class="soc-shelf-board"></div><span class="soc-shelf-plate">L &amp; L</span>';
    shelfEl.addEventListener('click', function (e) { if (e.target === shelfEl || e.target.classList.contains('soc-shelf-board') || e.target.classList.contains('soc-shelf-plate')) say(pick('shelf', ['The Society shelf. Members keep their cups here, so everyone knows who’s in the house.', 'A cup for every lodger. Some keep theirs in their rooms. They have their reasons.'])); });
    hookEl = el('button', 'h-hot soc-hook', back); hookEl.type = 'button'; h.pos(hookEl, 186, 360, 226, 440);
    hookEl.setAttribute('aria-label', 'Your room key, on a hook');
    hookEl.innerHTML = '<img src="assets/house/key.png" alt="">';
    hookEl.addEventListener('click', function (e) { e.stopPropagation(); if (hasRoom()) openRoom(); });
    var glow = el('span', 'soc-door-glow', back); h.pos(glow, 296, 178, 528, 800);
    paintShelf();
  }
  function paintShelf() {
    if (hookEl) hookEl.classList.toggle('on', hasRoom());
    var dg = document.querySelector('.soc-door-glow'); if (dg && hasRoom()) dg.classList.add('member');
    if (!shelfEl) return;
    call('/society/shelf').then(function (j) {
      var cups = (j && j.cups) || [], box = shelfEl.querySelector('.soc-shelf-cups'); box.innerHTML = '';
      var mine = me && me.painted && me.shown !== 'private' ? me.id : -1;
      cups.slice(0, 4).forEach(function (c) {
        var b = el('button', 'soc-shelfcup' + (c.id === mine ? ' mine' : ''), box, cupSVG(c.pattern, '', c.rank, { alt: 'A teacup marked ' + c.label })); b.type = 'button';
        b.setAttribute('aria-label', 'A teacup marked ' + c.label);
        b.addEventListener('click', function (e) { e.stopPropagation(); say(c.id === mine ? 'Yours. ' + (me.shown === 'name' ? 'Your name, in gold, for anyone to read.' : 'Just your initials. Discreet.') : 'A cup marked ' + c.label + '. ' + pick('cup', ['One of ours.', 'Still warm. Somebody was here not long ago.', 'Don’t drink from another member’s cup. It’s the one rule we actually keep.'])); });
      });
      if (!cups.length) el('span', 'soc-shelf-empty', box, 'no cups yet');
    }).catch(function () {});
  }

  /* ---------- the guest room ---------- */
  var ROOM = { wall: [['damask', 'Green damask'], ['stripe', 'Plum stripe'], ['moth', 'Moths on grey']], quilt: [['crazy', 'Crazy quilt'], ['star', 'Red stars'], ['velvet', 'Black velvet']], lamp: [['oil', 'Oil lamp'], ['candle', 'Candlestick'], ['dragonfly', 'Dragonfly shade']] };
  function roomPrefs() { var r = (me && me.room) || {}; return { wall: r.wall || 'damask', quilt: r.quilt || 'crazy', lamp: r.lamp || 'oil' }; }
  function openRoom() {
    if (!hasRoom() || document.querySelector('.soc-room')) return;
    var name = me.name || 'C.';
    // the landing: the other side of the study door, with her name card on it
    var land = el('div', 'soc-landing', document.body, '<div class="soc-land-scene"><img src="assets/house/wall-door.png" alt=""><span class="soc-namecard">' + esc(name) + '</span><span class="soc-land-lamp"></span></div><p class="soc-land-cap">The landing</p>');
    requestAnimationFrame(function () { land.classList.add('on'); });
    setTimeout(function () { land.classList.add('through'); }, calm() ? 100 : 1500);
    setTimeout(function () { buildRoom(); land.remove(); }, calm() ? 300 : 2300);
  }
  function buildRoom() {
    var p = roomPrefs(), name = me.name || 'C.';
    var o = el('div', 'soc-room', document.body);
    o.setAttribute('role', 'dialog'); o.setAttribute('aria-modal', 'true'); o.setAttribute('aria-label', name + '’s room, upstairs in Pickman House');
    o.innerHTML = '<div class="soc-room-scene">' +
      '<img class="soc-r-wall" alt="" src="' + A + 'room-' + p.wall + '.png">' +
      '<span class="soc-r-label"></span><div class="soc-r-jars"></div><div class="soc-r-stickers"></div>' +
      '<img class="soc-r-desk" alt="" src="' + A + 'desk.png"><img class="soc-r-stand" alt="" src="' + A + 'nightstand.png">' +
      '<span class="soc-r-glow"></span><img class="soc-r-lamp" alt="" src="' + A + 'lamp-' + p.lamp + '.png">' +
      '<img class="soc-r-bed" alt="" src="' + A + 'bed-' + p.quilt + '.png"><div class="soc-r-cup"></div>' +
      '<button type="button" class="soc-r-hot soc-r-letters" aria-label="Letters addressed to you"><span></span></button>' +
      '<button type="button" class="soc-r-hot soc-r-book" aria-label="The register book. Open the register."><span></span></button>' +
      (me.tester ? '<button type="button" class="soc-r-hot soc-r-pin" aria-label="A brass pin: Society tester"><span>TESTER</span></button>' : '') +
      '<button type="button" class="soc-r-hot soc-r-card" aria-label="Your calling card"><span></span></button>' +
      '<button type="button" class="soc-r-hot soc-r-guide" aria-label="House notes, pinned to the wall. A short guide to the house."><span>House<br>notes</span></button>' +
      '<span class="soc-r-dark"></span></div>' +
      '<div class="soc-r-bar"><span class="soc-r-plate">' + esc(name) + '</span><button type="button" class="soc-btn soc-r-change">Change the room</button><button type="button" class="soc-btn soc-r-out">Back to the study</button></div>';
    var sc = o.querySelector('.soc-room-scene');
    o.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    function place(sel, x0, y0, w, hgt) { var n = sc.querySelector(sel); n.style.left = (x0 / SW * 100) + '%'; n.style.top = (y0 / SH * 100) + '%'; n.style.width = (w / SW * 100) + '%'; if (hgt) n.style.height = (hgt / SH * 100) + '%'; return n; }
    place('.soc-r-desk', 18, 540, 240); place('.soc-r-stand', 316, 574, 120); place('.soc-r-lamp', 300, 430, 110); place('.soc-r-glow', 200, 330, 300, 300);
    place('.soc-r-bed', 418, 466, 400); place('.soc-r-cup', 388, 536, 52); place('.soc-r-label', 524, 114, 214, 32);
    place('.soc-r-guide', 64, 436, 84, 96);
    place('.soc-r-letters', 40, 548, 70, 36); place('.soc-r-book', 120, 546, 48, 36); place('.soc-r-card', 172, 556, 40, 26);
    if (me.tester) place('.soc-r-pin', 216, 556, 38, 26);
    place('.soc-r-jars', 462, 170, 338, 200); place('.soc-r-stickers', 222, 90, 192, 260);
    sc.querySelector('.soc-r-label').textContent = 'Specimens of ' + name;
    // her cup on the nightstand
    var cupBox = sc.querySelector('.soc-r-cup'); cupBox.innerHTML = cupSVG(me.pattern, '', Math.max(me.rank || 0, rankNow()), { alt: 'Your teacup' });
    cupBox.setAttribute('role', 'button'); cupBox.tabIndex = 0;
    cupBox.addEventListener('click', function () { paint(false); });
    // her jars, two shelves of five
    var C = window.PeculiariumCurios, specs = C ? C.specimens : [], jars = sc.querySelector('.soc-r-jars');
    var found = C ? C.found : {}, mj = me.jars || {};
    for (var i = 0; i < 10; i++) {
      var s = specs[i], got = s && (found[s.id] || mj[s.id]);
      var j = el('button', 'soc-jar' + (got ? ' got' : ''), jars, '<i></i>'); j.type = 'button';
      j.style.left = ((i % 5) * 20 + 3) + '%'; j.style.top = (i < 5 ? 2 : 62) + '%';
      j.setAttribute('aria-label', got ? s.label : 'An empty jar');
      (function (s, got) { j.addEventListener('click', function () { rsay(got ? s.label + '. ' + pick('jar', ['Yours, fair and square.', 'Labelled in your hand. Mostly legible.', 'Dust it now and then.']) : 'Empty. Something belongs in it.'); }); })(s, got);
    }
    // stickers round the mirror (the collector's two, if she has them)
    var stk = sc.querySelector('.soc-r-stickers'), list = ['moth', 'key', 'candle'];
    if (lsRaw('pec-collector') === '1' || Object.keys(mj).length >= 10) list = ['wax-seal', 'drifting-ghost', 'moth', 'key'];
    var spots = [[2, 8, -14], [76, 6, 12], [0, 70, 8], [78, 72, -10]];
    list.slice(0, 4).forEach(function (n, k) { var im = el('img', 'soc-stk', stk); im.alt = ''; im.src = 'assets/stickers/' + n + '.svg'; im.style.left = spots[k][0] + '%'; im.style.top = spots[k][1] + '%'; im.style.transform = 'rotate(' + spots[k][2] + 'deg)'; });
    // things to tap
    var rnote = el('div', 'soc-r-note', o); rnote.setAttribute('role', 'status'); var rt = 0;
    function rsay(t) { rnote.textContent = t; rnote.classList.add('on'); clearTimeout(rt); rt = setTimeout(function () { rnote.classList.remove('on'); }, 4800); }
    sc.querySelector('.soc-r-letters').addEventListener('click', function () { letters(); });
    sc.querySelector('.soc-r-book').addEventListener('click', function () { location.href = 'ledger.html'; });
    sc.querySelector('.soc-r-card').addEventListener('click', function () { callingCard(false); });
    sc.querySelector('.soc-r-guide').addEventListener('click', function () { houseNotes(); });
    var pin = sc.querySelector('.soc-r-pin'); if (pin) pin.addEventListener('click', function () { rsay('Society tester. Wear it backstage and nobody asks what you’re doing there.'); });
    var lampOn = true;
    function lampHit() { lampOn = !lampOn; o.classList.toggle('dark', !lampOn); rsay(lampOn ? 'Better.' : pick('dark', ['Dark. The moon does what it can.', 'Lamp out. The house is listening now.'])); }
    sc.querySelector('.soc-r-lamp').addEventListener('click', lampHit);
    sc.querySelector('.soc-r-bed').addEventListener('click', function () { rsay(pick('bed', ['Clean sheets. I don’t ask what lodgers dream about.', 'The springs complain. Ignore them.', 'Nobody has died in this bed. That I know of.'])); });
    sc.querySelector('.soc-r-wall').addEventListener('click', function (e) {
      var r = sc.getBoundingClientRect(), x = (e.clientX - r.left) / r.width * SW, y = (e.clientY - r.top) / r.height * SH;
      if (x < 210 && y < 400) rsay(pick('win', ['Boston, asleep. Mostly.', 'Rooftops all the way to the harbor.']));
      else if (x > 240 && x < 400 && y < 340) rsay(pick('mir', ['It shows you. Just you. In this room, anyway.', 'Stick whatever you like round the frame.']));
    });
    // change the room
    o.querySelector('.soc-r-change').addEventListener('click', function () { chooser(o, sc); });
    function out() {
      var i = open.indexOf(o); if (i > -1) open.splice(i, 1);
      o.classList.remove('on'); setTimeout(function () { o.remove(); }, 400);
      var bk = document.querySelector('.soc-door-glow'); if (bk) bk.classList.remove('on');
    }
    o.querySelector('.soc-r-out').addEventListener('click', out);
    o._close = out; open.push(o);
    requestAnimationFrame(function () { o.classList.add('on'); });
    if (!ls('pec-room-seen')) { ls('pec-room-seen', '1'); setTimeout(function () { rsay('Your room. Make yourself at home. Letters on the desk.'); }, 900); }
    // keep the cloud copy of her jars up to date
    if (C && !PREVIEW) call('/society/save', { token: token, jars: jarsFound(), rank: rankNow() }).then(function (j) { if (j.ok) remember(null, j.member); }).catch(function () {});
  }
  function chooser(o, sc) {
    if (o.querySelector('.soc-choose')) return;
    var p = roomPrefs();
    var c = el('div', 'soc-choose', o, Object.keys(ROOM).map(function (k) {
      return '<fieldset><legend>' + { wall: 'Wallpaper', quilt: 'Quilt', lamp: 'Lamp' }[k] + '</legend>' + ROOM[k].map(function (v) { return '<label><input type="radio" name="' + k + '" value="' + v[0] + '"' + (p[k] === v[0] ? ' checked' : '') + '> ' + v[1] + '</label>'; }).join('') + '</fieldset>';
    }).join('') + '<div class="soc-btns"><button type="button" class="soc-btn soc-go">Done</button></div>');
    c.addEventListener('change', function () {
      var room = {}; Object.keys(ROOM).forEach(function (k) { room[k] = c.querySelector('input[name=' + k + ']:checked').value; });
      sc.querySelector('.soc-r-wall').src = A + 'room-' + room.wall + '.png';
      sc.querySelector('.soc-r-bed').src = A + 'bed-' + room.quilt + '.png';
      sc.querySelector('.soc-r-lamp').src = A + 'lamp-' + room.lamp + '.png';
      me.room = room; ls('pec-member-info', JSON.stringify(me));
      call('/society/save', { token: token, room: room }).then(function (j) { if (j.ok) remember(null, j.member); }).catch(function () {});
    });
    c.querySelector('.soc-go').addEventListener('click', function () { c.remove(); });
  }
  // a plain list of what to try, pinned up in the guest room (Marie: simple bullet points, not a book)
  function houseNotes() {
    var li = function (a) { return '<ul class="soc-notes">' + a.map(function (t) { return '<li>' + t + '</li>'; }).join('') + '</ul>'; };
    var o = overlay('soc-paper', '<div class="soc-card"><h2>House notes</h2>' +
      '<h3>In the study</h3>' + li([
        'Blow out the candle. Wait a while and watch the window.',
        'Turn on the radio and the Televisor.',
        'Tap the jar twice, then three times.',
        'Ring the bell (top of the page) to bring Petunia, Atticus or both along.',
        'On cold days, bundle the jar ghost up in the scarf and hat under it.',
        'Come back between midnight and 4 a.m., Boston time.',
        'The brass key under the wreath takes you inside. Turn all the way round.',
        'Post a letter to Petunia through the slot in the door.']) +
      '<h3>Around the site</h3>' + li([
        'The ledger keeps your jars, whispers and messages.',
        'First week of each month, a visiting specimen hides. The ledger gives a riddle.',
        'Pin notes and stickers on the notice board.']) +
      '<h3>Yours, as a member</h3>' + li([
        'Tap your cup on the nightstand to repaint it.',
        '“Change the room” for wallpaper, quilt and lamp.',
        'Your calling card (on the desk) brings your cup and room to another phone: press and hold the brass token in the study’s desk drawer and say the three words.'].concat(me && me.backstage ? ['Tap the brass token in the desk drawer to go backstage. Look at anything you like there.'] : [])) +
      '<h3>Coming</h3>' + li(['The fireplace is unveiled on Sunday, December 13.', 'More rooms open as the podcast goes on.', 'A map of the house, in the desk drawer.']) +
      (me && me.tester ? '<p class="soc-small">You’re a tester: tell Marie anything that’s broken, confusing or fun.</p>' : '') +
      '<div class="soc-btns"><button type="button" class="soc-btn soc-go">Pin it back up</button></div></div>');
    o.querySelector('.soc-go').addEventListener('click', function () { o._close(); });
  }
  function letters() {
    var name = (me && me.name) || 'C.';
    var o = overlay('soc-paper soc-letters', '<div class="soc-card soc-letter-card"><p class="soc-small">On the desk, one letter so far:</p>' +
      '<p class="soc-hand">' + esc(name) + ',</p><p class="soc-hand">The room is yours for as long as you want it. Wipe your feet on the landing; the stairs were done last week.</p>' +
      '<p class="soc-hand">Breakfast is at dusk. Rent is due Fridays, in coin or in curiosities. If you hear somebody on the stairs after midnight, it isn’t a lodger. Don’t wait up for it.</p>' +
      '<p class="soc-hand soc-sign">P. P.</p>' +
      '<p class="soc-small">More letters will come to this desk.</p><div class="soc-btns"><button type="button" class="soc-btn soc-go">Fold it up</button></div></div>');
    o.querySelector('.soc-go').addEventListener('click', function () { o._close(); });
  }

  /* ---------- hook into the walk-in study ---------- */
  window.addEventListener('pec-house-built', setupStudy);
  if (H()) setupStudy();
  window.PeculiariumSociety = { hasRoom: hasRoom, openRoom: openRoom, cup: cupSVG, member: function () { return me; }, token: function () { return token; } };
  // tell the visitor log who's here, for Marie's testers (worker tags only members she marked as testers)
  window.PeculiariumSocietyToken = function () { return PREVIEW ? '' : token; };
})();

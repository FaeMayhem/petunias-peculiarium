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
  var link = document.createElement('link'); link.rel = 'stylesheet'; link.href = 'assets/society.css?v=17'; document.head.appendChild(link);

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
    if (m) { me = m; ls('pec-member-info', JSON.stringify(m)); ls('pec-member-backstage', m.backstage ? '1' : null); mergeJars(m.jars); curatorPass(m); }
  }
  // Marie's own cup is the curator (10 Dec): her devices keep a member pass in the curator-key slot, so the
  // board's tidy tools, parcels, backstage and the locked links all know her without a separate key.
  function curatorPass(m) {
    if (PREVIEW) return;
    var k = lsRaw('pec-curator-key') || '';
    try {
      if (m.curator && token) {
        if (!k || k.indexOf('member:') === 0) localStorage.setItem('pec-curator-key', 'member:' + token);
        localStorage.setItem('pec-curator', '1');
      } else if (k.indexOf('member:') === 0) {
        localStorage.removeItem('pec-curator-key'); localStorage.removeItem('pec-curator');
      }
    } catch (e) {}
  }
  // Jars saved with the cup come back with it (10 Dec: restoring on the laptop brought the cup but not the jars).
  // Union only: a find is never taken away.
  function mergeJars(mj) {
    window.PeculiariumKeep.finds.fromCard(mj);   // curios.js hears of any new ones from the keep
  }
  if (me && me.jars && !PREVIEW) mergeJars(me.jars);
  if (token && !PREVIEW) call('/society/me', { token: token }).then(function (j) { if (j.ok) { remember(null, j.member); paintShelf(); } }).catch(function () {});
  function hasRoom() { return !!(token && me); }
  function jarsFound() { var C = window.PeculiariumCurios; var out = {}; if (C) C.specimens.forEach(function (s) { if (C.found[s.id]) out[s.id] = 1; }); if (me && me.jars) Object.keys(me.jars).forEach(function (k) { if (me.jars[k]) out[k] = 1; }); return out; }
  function rankNow() { return window.PeculiariumKeep.collector().level; }   // the gilding on a teacup: for the ten specimens alone, 0 to 3 (the worker keeps no higher). The ledger's rank is another thing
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
  function envelopeSVG(to, open) {   // modelled in Blender (17 Dec): tools/props_drawer.py; the address is written on it live
    return '<span class="soc-env3d"><img alt="" src="assets/house/' + (open ? 'drawer-envelope-open' : 'drawer-envelope') + '.png?v=3d1">' + (open ? '' : '<span class="soc-env-to">' + esc(to) + '</span>') + '</span>';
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
  // AN INVITATION LINK (Marie, 11 Dec): petuniaspeculiarium.com/?invite=<envelope number> opens straight onto that person's envelope,
  // with a card from the house first. Marie copies the link backstage and sends it with the word.
  (function () {
    var m = /[?&]invite=(\d+)/.exec(location.search); if (!m) return;
    var id = +m[1];
    setTimeout(function () {
      loadParcels().then(function () {
        var p = parcels.filter(function (x) { return x.id === id; })[0];
        if (!p) { say('That invitation has been taken back, or the house can’t find it. Ask whoever sent it.'); return; }
        if (p.collected) {
          if (hasRoom && hasRoom()) say('You’ve already moved in. Your room is through the study door: tap the key at the top of the page, then the door behind you.');
          else say('This invitation has been accepted already. If it was yours, bring your cup with your calling card: the lockbox in the desk drawer.');
          return;
        }
        var o = overlay('soc-paper soc-invite', '<div class="soc-card"><p class="soc-small" style="letter-spacing:.12em;text-transform:uppercase">Pickman House · Rooms to Let</p>' +
          '<h2>A room has been made ready for ' + esc(p.addressee) + '</h2>' +
          '<p class="soc-hand">Miss Pickman requests the pleasure of your company. A room in the house has been set aside for you, and there is an envelope with your name on it in the desk drawer. Break the seal with the word you were given, paint your cup, and then the room is yours to arrange as you like.</p>' +
          '<div class="soc-env-big">' + envelopeSVG(p.addressee, false) + '</div>' +
          '<div class="soc-btns"><button type="button" class="soc-btn soc-x">Later</button><button type="button" class="soc-btn soc-go">Open the envelope</button></div></div>');
        o.querySelector('.soc-x').addEventListener('click', function () { o._close(); });
        o.querySelector('.soc-go').addEventListener('click', function () { o._close(); setTimeout(function () { seal(p); }, 360); });
      });
    }, 900);
  })();
  document.addEventListener('click', function (e) {
    var d = e.target.closest && e.target.closest('.st-drawer');
    if (!d) return;                                   // the same drawer, inside the walk-in or in the picture at the top
    e.stopImmediatePropagation(); e.preventDefault();
    d.classList.add('pulled'); setTimeout(function () { d.classList.remove('pulled'); }, 600);
    openDrawer();
  }, true);
  function openDrawer() {
    if (document.querySelector('.soc-drawer')) return;
    var o = overlay('soc-drawer', '<div class="soc-drawer-box"><img class="soc-drawer-img" src="' + A + 'drawer.png?v=3d1" alt=""><div class="soc-items"></div></div>' +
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
    // THE LOCKBOX (Marie, 11 Dec): three word dials. Set them to your calling card and your cup, room and jars come to this device,
    // without going round by the ledger. Works from the drawer in the picture at the top as well as inside the walk-in.
    put('soc-lockbox', 'A little brass lockbox with three word dials. Set them to your calling card to bring your cup to this device.', 652, 206, 128,
      '<img alt="" src="assets/house/drawer-lockbox.png?v=3d1">', function () { lockbox(); });
    // Marie's key ring (25 Dec 2026, Marie: "I'm the only one who's going to be able to pick them up"): on her devices it opens the key
    // ring straight from the study, without going round by the hall and her room. Everyone else sees it and can't lift it.
    var kr = put('soc-keyring', 'A heavy iron key ring, every key in the house on it', 335, 2, 130, '<img alt="" src="assets/house/drawer-keyring.png?v=1">', function () {
      if (lsRaw('pec-curator') === '1' && window.PeculiariumRooms && window.PeculiariumRooms.keys) { o._close(); setTimeout(function () { window.PeculiariumRooms.keys(); }, 250); return; }
      kr.classList.add('stuck'); setTimeout(function () { kr.classList.remove('stuck'); }, 700);
      say(pick('keyring', ['Too heavy to lift. Or it doesn’t want to be lifted by you. One of those.', 'It won’t come out of the drawer for you. Every key in the house, and none of them yours.', 'The ring is cold and it stays put. Somebody’s keys. Not yours.']));
    });
    // the sigil token
    var sig = put('soc-sigil', 'A brass token stamped with a lantern and a lancet', 610, 70, 120, '<img alt="" src="assets/house/drawer-sigil.png?v=3d1">', function () { sigil(sig); });   // modelled in Blender (17 Dec): tools/props_drawer.py
    var held = 0, holdT = 0;
    sig.addEventListener('pointerdown', function () { held = 0; clearTimeout(holdT); holdT = setTimeout(function () { held = 1; whisper(sig); }, 900); });
    ['pointerup', 'pointerleave', 'pointercancel'].forEach(function (t) { sig.addEventListener(t, function () { clearTimeout(holdT); }); });
    sig.addEventListener('click', function (e) { if (held) { e.stopImmediatePropagation(); held = 0; } }, true);
    sig.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    // envelopes
    loadParcels().then(function () {
      var x = 60;
      // collected envelopes leave the drawer (16 Dec, Marie): only sealed ones stay, stacked at the back so the pipe and tins show
      parcels = parcels.filter(function (p) { return !p.collected; });
      parcels.forEach(function (p, i) {
        var env = put('soc-env', 'A sealed envelope, addressed ' + p.addressee,
          x + (i % 3) * 26, 18 + (i % 3) * 22, 200, envelopeSVG(p.addressee, p.collected) + (p.collected ? '<span class="soc-slip">Already collected.</span>' : ''), function () {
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

  /* ---------- the lockbox: three word dials for a calling card ---------- */
  var CARD_WORDS = 'amber anchor attic ballast bellows bonnet brass bramble candle cellar chalk chapel cinder clover cobweb copper crow dahlia drawer ember fennel ferry fiddle flint gable garnet gaslight glove harbor hatpin hearth heron inkwell ivory jasper kettle lantern larkspur latch ledger linen locket mantel marble meadow mitten moth nutmeg oaken orchard oyster parlor pewter pigeon pillar plum quill raven ribbon rook rowan saffron satchel scarab shutter silver sparrow spindle spool steeple stile taper thimble thistle tinder trellis tulip velvet violet walnut wick willow wren yarrow'.split(' ');
  function lockbox() {
    var dl = '<datalist id="soc-card-words">' + CARD_WORDS.map(function (w) { return '<option value="' + w + '">'; }).join('') + '</datalist>';
    var o = overlay('soc-paper', '<form class="soc-card soc-lock" autocomplete="off"><h2>The lockbox</h2>' +
      '<p class="soc-hand">Three dials, a word on each. Set them to your calling card, and your cup, your room and your jars come to this device.</p>' +
      '<div class="soc-dials">' + [1, 2, 3].map(function (n) { return '<label class="soc-dial"><span class="sr-only">Word ' + n + '</span><input list="soc-card-words" name="w' + n + '" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="word ' + n + '"></label>'; }).join('') + '</div>' + dl +
      '<p class="soc-err" role="alert"></p><p class="soc-small soc-lock-say" aria-live="polite">Lost your card? It’s on the writing desk in your room, on the device you used before.</p>' +
      '<div class="soc-btns"><button type="button" class="soc-btn soc-x">Shut it</button><button type="submit" class="soc-btn soc-go">Open</button></div></form>');
    var f = o.querySelector('form'), err = f.querySelector('.soc-err'), msg = f.querySelector('.soc-lock-say'), go = f.querySelector('.soc-go');
    var ins = f.querySelectorAll('input');
    o.querySelector('.soc-x').addEventListener('click', function () { o._close(); });
    setTimeout(function () { ins[0].focus(); }, 60);
    // pasting or typing all three words into the first dial spreads them across the three
    ins[0].addEventListener('input', function () { var w = ins[0].value.toLowerCase().replace(/[^a-z]+/g, ' ').trim().split(' '); if (w.length === 3) { ins[0].value = w[0]; ins[1].value = w[1]; ins[2].value = w[2]; ins[2].focus(); } });
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.textContent = '';
      var w = [].map.call(ins, function (i) { return i.value.toLowerCase().replace(/[^a-z]/g, ''); });
      if (w.some(function (x) { return !x; })) { err.textContent = 'All three dials need a word.'; return; }
      if (PREVIEW) { err.textContent = 'Preview only: nothing is checked here.'; return; }
      go.disabled = true; msg.textContent = 'Click… click… click…';
      call('/society/restore', { card: w.join('-') }).then(function (j) {
        go.disabled = false;
        if (!j || !j.ok) { msg.textContent = ''; err.textContent = (j && j.error) || 'The lid stays shut. Check the words.'; return; }
        remember(j.token, j.member);
        msg.textContent = 'The lid springs open. Welcome back' + (j.member.name ? ', ' + j.member.name : '') + '. Your cup is on this device now.';
        setTimeout(function () { location.reload(); }, 1800);
      }).catch(function () { go.disabled = false; msg.textContent = ''; err.textContent = 'Nothing answers. Try again in a moment.'; });
    });
  }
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
    say(pick('sigil', ['It won’t come out of the drawer for you.', 'Stuck fast. It knows whose hand it wants, and that isn’t yours.', 'Cold, and heavier than it looks. Leave it be.']) + ' (Holding a calling card? The lockbox in this drawer takes your three words.)');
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
    var o = overlay('soc-paper soc-paint', '<form class="soc-card" autocomplete="off">' + (first ? '' : '<button type="button" class="soc-x soc-xtop" aria-label="Close">&times;</button>') + '<h2>' + (first ? 'Paint your cup' : 'Your cup') + '</h2>' +
      '<div class="soc-cup-big"></div>' +
      '<label for="soc-name">Your name, in gold</label><input id="soc-name" maxlength="18" value="' + esc(cur.name) + '" placeholder="as it should read on the cup">' +
      '<fieldset class="soc-pats"><legend>The pattern</legend>' + PATTERNS.map(function (p) { return '<label><input type="radio" name="pat" value="' + p[0] + '"' + (p[0] === cur.pattern ? ' checked' : '') + '><span class="soc-pat">' + cupSVG(p[0], '', 0, { alt: p[1] }) + '<small>' + p[1] + '</small></span></label>'; }).join('') + '</fieldset>' +
      '<fieldset class="soc-show"><legend>Who sees it?</legend>' +
      '<label><input type="radio" name="show" value="initials"' + (cur.shown === 'initials' ? ' checked' : '') + '> Initials only, on the Society shelf. My door says Occupied</label>' +
      '<label><input type="radio" name="show" value="name"' + (cur.shown === 'name' ? ' checked' : '') + '> My name, on the Society shelf and on my door</label>' +
      '<p class="soc-warn" hidden>Everyone who visits the house will see this name, on the shelf and on your door.</p>' +
      '<label><input type="radio" name="show" value="private"' + (cur.shown === 'private' ? ' checked' : '') + '> Keep it private, in my room. My door says Occupied</label></fieldset>' +
      '<p class="soc-err" role="alert"></p><div class="soc-btns">' + (first ? '' : '<button type="button" class="soc-btn soc-x">Leave it as it was</button>') + '<button type="submit" class="soc-btn soc-go">Fire the cup</button></div></form>');
    var f = o.querySelector('form'), big = f.querySelector('.soc-cup-big'), nm = f.querySelector('#soc-name'), warn = f.querySelector('.soc-warn'), err = f.querySelector('.soc-err');
    function val(n) { var c = f.querySelector('input[name=' + n + ']:checked'); return c ? c.value : ''; }
    function draw() { big.innerHTML = cupSVG(val('pat'), nm.value.trim(), Math.max(rankNow(), (me && me.rank) || 0), { alt: 'Your teacup' }); warn.hidden = val('show') !== 'name'; }
    f.addEventListener('input', draw); f.addEventListener('change', draw); draw();
    f.querySelectorAll('.soc-x').forEach(function (x) { x.addEventListener('click', function () { o._close(); }); });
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
        '<p class="soc-small">Keep these three words somewhere safe. On another phone or computer, give them on the ledger page (Bring your collection), or press and hold the brass token in the desk drawer, and your cup, your room and your jars come with you. Nobody else will ever be shown them, not even here again on another phone.</p>' +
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
    shelfEl = el('div', 'soc-shelf', back); h.pos(shelfEl, 572, 420, 816, 540);
    shelfEl.innerHTML = '<div class="soc-shelf-cups"></div><div class="soc-shelf-board"></div><span class="soc-shelf-plate">L &amp; L</span>';
    shelfEl.addEventListener('click', function (e) { if (e.target === shelfEl || e.target.classList.contains('soc-shelf-board') || e.target.classList.contains('soc-shelf-plate')) say(pick('shelf', ['The Society shelf. Members keep their cups here, so everyone knows who’s in the house.', 'A cup for every lodger. Some keep theirs in their rooms. They have their reasons.'])); });
    hookEl = el('button', 'h-hot soc-hook', back); hookEl.type = 'button'; h.pos(hookEl, 186, 360, 226, 440);
    hookEl.setAttribute('aria-label', 'Your room key, on a hook');
    hookEl.innerHTML = '<img src="assets/house/key.png?v=3d1" alt="">';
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
  // 11 Dec: Marie's ivy (wallpaper, quilt, ivy round the window, a potted ivy on the new dresser), and a room that can wait, ready-made,
  // for someone Marie invites (gifts and a pillow note come from their envelope). The dragon paper and scale quilt are only offered to
  // a room that already has them.
  var ROOM = { wall: [['damask', 'Green damask'], ['stripe', 'Plum stripe'], ['moth', 'Moths on grey'], ['ivy', 'Ivy vine'], ['dragon', 'Green and black, with dragons'], ['lace', 'Black lace']],
    quilt: [['crazy', 'Crazy quilt'], ['star', 'Red stars'], ['velvet', 'Black velvet'], ['ivy', 'Ivy'], ['scales', 'Dragon scales'], ['roses', 'Red roses on black']],
    rug: [['none', 'The red rug that came with the room'], ['rag', 'A braided rag rug'], ['persian', 'A Persian carpet'], ['moth', 'Black, with a border of moths'], ['ivy', 'Green, with a border of ivy'], ['bear', 'A bearskin, head and all']],
    lamp: [['oil', 'Oil lamp'], ['candle', 'Candlestick'], ['dragonfly', 'Dragonfly shade']],
    vine: [['none', 'Bare'], ['window', 'Ivy round the window']], plant: [['none', 'Nothing'], ['ivy', 'A little potted ivy']],
    trunk: [['none'], ['yes']], chair: [['none'], ['yes']], readlamp: [['none'], ['yes']], shelves: [['none'], ['yes']], stand: [['none'], ['yes']] };
  // furniture a lodger can add (Marie, 11 Dec), offered as tick boxes
  var FURN = [['trunk', 'A trunk for clothes, at the foot of the bed'], ['chair', 'An armchair by the desk'], ['readlamp', 'A reading lamp behind the chair'], ['shelves', 'Bookshelves over the desk and dresser'], ['stand', 'A coat stand: dressing gown, shawl, bonnet, slippers']];
  var ROOM_KEEP = { wall: ['dragon', 'lace'], quilt: ['scales', 'roses'] };
  var ROOM_LEGEND = { wall: 'Wallpaper', quilt: 'Quilt', rug: 'Rug', lamp: 'Lamp', vine: 'At the window', plant: 'On the dresser' };
  function roomPrefs() { var r = (me && me.room) || {}; return { wall: r.wall || 'damask', quilt: r.quilt || 'crazy', rug: r.rug || 'none', lamp: r.lamp || 'oil', vine: r.vine || 'none', plant: r.plant || 'none', trunk: r.trunk || 'none', chair: r.chair || 'none', readlamp: r.readlamp || 'none', shelves: r.shelves || 'none', stand: r.stand || 'none', gifts: Array.isArray(r.gifts) ? r.gifts : [], note: r.note || '' }; }
  function openRoom() {
    if (!hasRoom() || G) return;
    var name = me.name || 'C.';
    landingThen(name, buildRoom);
  }
  function landingThen(name, fn) {
    var land = el('div', 'soc-landing', document.body, '<div class="soc-land-scene"><img src="assets/house/wall-door.png?v=3d1" alt=""><span class="soc-namecard">' + esc(name) + '</span><span class="soc-land-lamp"></span></div><p class="soc-land-cap">The landing</p>');
    requestAnimationFrame(function () { land.classList.add('on'); });
    setTimeout(function () { land.classList.add('through'); }, calm() ? 100 : 1500);
    setTimeout(function () { fn(); land.remove(); }, calm() ? 300 : 2300);
  }
  // ---------- the guest room: a 360 room in the walk-in's box (9 Dec). Walls: front = bed, right = window + specimens,
  //            back = the door + the mirror, left = the writing desk. ----------
  var ARTS = [['nightmare', 'Fuseli, The Nightmare'], ['isle', 'Böcklin, Isle of the Dead'], ['gravedigger', 'Schwabe, The Death of the Gravedigger'], ['flight', 'Goya, Witches’ Flight']];
  function roomArt() { var a = ls('pec-room-art'); return ARTS.some(function (x) { return x[0] === a; }) ? a : 'nightmare'; }
  var G = null;      // the open guest room
  // Marie (curator) can look into the rooms she has made ready for her guests, as they'll first see them. Nothing is saved while peeking.
  var PEEKS = { max: { name: 'Max', room: { wall: 'dragon', quilt: 'scales', lamp: 'candle', gifts: ['bedshelf', 'dragons', 'egg', 'records', 'map', 'desk', 'tunnel', 'note'], note: '(Your pillow note to Max goes here.)' } },
                cassidy: { name: 'Cassidy', room: { wall: 'lace', quilt: 'roses', lamp: 'candle', rug: 'moth', gifts: ['tv', 'studio', 'candelabra', 'roses', 'raven', 'cameo', 'note'], note: 'Cassidy,\nThe lace is black because the white had moths in it, and I grew fond of the moths. The raven bites. Offer him the crust and never the finger.\nThe little television plays your show. I stand out in the hall in my stocking feet and listen at the door, so do sing out.\nThe sheets are clean. The tea is mostly tea. Stay as long as you like.\nP. Pickman' } } };
  var PEEK = null;
  function buildRoom() {
    var H = window.PeculiariumHouse && window.PeculiariumHouse.ui; if (!H) return;
    var p = roomPrefs(), name = me.name || 'C.';
    var L = { front: H.layer('front'), right: H.layer('right'), back: H.layer('back'), left: H.layer('left') };
    var FL = H.layer('floor');
    function rugFloor(rug) {
      FL.innerHTML = ''; if (!rug || rug === 'none') return;     // 'none' keeps the study's own floor and its red rug
      for (var i = 0; i < 64; i++) { var t = el('span', 'h-tile', FL), cx = i % 8, cy = Math.floor(i / 8);
        t.style.left = (cx * 100 / 8) + '%'; t.style.top = (cy * 100 / 8) + '%';
        t.style.backgroundImage = 'url(' + A + 'floor-' + rug + '.webp?v=5)'; t.style.backgroundPosition = (cx / 7 * 100) + '% ' + (cy / 7 * 100) + '%'; }
    }
    rugFloor(p.rug);
    Object.keys(L).forEach(function (k) { L[k].innerHTML = '<img class="h-gwall" alt="" src="' + A + 'gwall-' + p.wall + '-' + k + '.webp?v=7">'; });
    // the window's glass is clear in the art: behind it, the real sky over Boston (sky.js: the sun's real height, the moon, planets and
    // stars where they are, the live weather). The guest rooms are on the house's east side, so the window looks east, over the harbour.
    (function () {
      var S = window.PecSky, sky = document.createElement('div'); sky.className = 'soc-sky sky-' + (S ? S.phase() : 'night');
      L.right.insertBefore(sky, L.right.firstChild); H.pos(sky, 66, 116, 304, 444);
      if (S) S.paint(sky, { face: 'right', rect: [66, 116, 304, 444], W: 824, H: 820, heading: 0, moon: 18 });
    })();
    function at(face, cls, x0, y0, x1, y1, inner) { var n = el('div', cls, L[face], inner || ''); H.pos(n, x0, y0, x1, y1); return n; }
    function tap(face, label, x0, y0, x1, y1, fn) { return H.hot(L[face], label, x0, y0, x1, y1, fn); }
    function rsay(t) { H.say(t); }
    // FRONT: the bed, a painting over it, the nightstand with lamp and cup
    var art = roomArt();
    var artEl = tap('front', 'The painting over the bed. Tap to look closer.', 312, 130, 512, 292, function () { var a = ARTS.filter(function (x) { return x[0] === roomArt(); })[0]; H.closer('assets/house/paintings/' + a[0] + '.png?v=3d1', a[1], pick('art', ['Your choice. Petunia has opinions, but she’s keeping them to herself.', 'Choose another with “Change the room”.'])); });
    artEl.classList.add('h-painting', 'soc-g-art'); artEl.innerHTML = '<img alt="" src="assets/house/paintings/' + art + '.png?v=3d1">';
    var bed = tap('front', 'Your bed', 196, 340, 640, 820,   // seen from its foot, head to the wall (Marie, 19 Dec: it looked miniature)
      function () { rsay(pick('bed', ['Clean sheets. I don’t ask what lodgers dream about.', 'The springs complain. Ignore them.', 'Nobody has died in this bed. That I know of.'])); });
    bed.classList.add('soc-g-img'); bed.innerHTML = '<img alt="" src="' + A + 'bed-' + p.quilt + '.png?v=3d2">';
    at('front', 'soc-g-img', 652, 642, 772, 812, '<img alt="" src="' + A + 'nightstand.png?v=3d1">');
    var glow = at('front', 'soc-r-glow soc-g-glow', 560, 380, 860, 700);
    var lamp = tap('front', 'Your lamp. Tap to put it out.', 676, 500, 796, 650, function () { lampHit(); });
    lamp.classList.add('soc-g-img'); lamp.innerHTML = '<img alt="" src="' + A + 'lamp-' + p.lamp + '.png?v=3d1">';
    var cup = tap('front', 'Your teacup', 654, 604, 698, 646, function () {      // repainting lives under Change the room now (Marie, 11 Dec)
      if (cup.classList.contains('tea')) rsay(pick('sip', ['You sip. Still hot.', 'Good and strong.', 'Mind the leaves at the bottom. They tell fortunes, and not nice ones.']));
      else rsay(pick('cupnote', ['Your cup. Empty, for now. The kettle’s on the stove.', 'It’s yours, gold name and all. To repaint it: Change the room.']));
    });
    cup.classList.add('soc-r-cup'); cup.innerHTML = cupSVG(me.pattern, '', Math.max(me.rank || 0, rankNow()), { alt: 'Your teacup' });
    // RIGHT: the window and two shelves of specimens
    tap('right', 'The window', 40, 90, 330, 460, function () { rsay(pick('win', ['Boston, asleep. Mostly.', 'Rooftops all the way to the harbor.', 'Something on the roof opposite is watching the moon. Let it.'])); });
    at('right', 'soc-r-label', 504, 114, 738, 146).textContent = 'Specimens of ' + name;
    var jars = at('right', 'soc-g-jars', 432, 170, 800, 370);
    var C = window.PeculiariumCurios, specs = C ? C.specimens : [], found = C ? C.found : {}, mj = me.jars || {};
    for (var i = 0; i < 10; i++) {
      var sp = specs[i], got = sp && (found[sp.id] || mj[sp.id]);
      var j = el('button', 'soc-jar' + (got ? ' got' : ''), jars, '<img alt="" draggable="false" src="assets/rooms/roomjar-' + (got ? sp.id : 'empty') + '.png?v=1">'); j.type = 'button';   // the real things (tools/props_roomjars.py), 21 Dec 2026: they were dots
      j.style.left = ((i % 5) * 20 + 1.5) + '%'; j.style.top = (i < 5 ? -6 : 54) + '%';
      j.setAttribute('aria-label', got ? sp.label : 'An empty jar');
      (function (sp, got) { j.addEventListener('click', function (e) { e.stopPropagation(); rsay(got ? sp.label + '. ' + pick('jar', ['Yours, fair and square.', 'Labelled in your hand. Mostly legible.', 'Dust it now and then.']) : 'Empty. Something belongs in it.'); }); })(sp, got);
    }
    // BACK: the door back to the study, and the mirror (it works)
    tap('back', 'The door. Back to the study.', 296, 178, 528, 800, function () { out(); });
    var stk = at('back', 'soc-g-stickers', 572, 120, 796, 460), list = ['moth', 'key', 'candle'];
    if (lsRaw('pec-collector') === '1' || Object.keys(mj).length >= 10) list = ['wax-seal', 'drifting-ghost', 'moth', 'key'];
    [[2, 4, -14], [80, 2, 12], [0, 80, 8], [82, 84, -10]].forEach(function (sp, k) { if (!list[k]) return; var im = el('img', 'soc-stk', stk); im.alt = ''; im.src = 'assets/stickers/' + list[k] + '.svg'; im.style.left = sp[0] + '%'; im.style.top = sp[1] + '%'; im.style.transform = 'rotate(' + sp[2] + 'deg)'; });
    var glass = at('back', 'soc-g-glass', 618, 170, 750, 410, '<div class="soc-g-refl"></div><svg class="soc-g-skull" viewBox="0 0 100 100" aria-hidden="true"><g fill="none" stroke="rgba(225,232,236,.6)" stroke-width="2.2" stroke-linecap="round"><path d="M50 22c-17 0-27 12-27 27 0 9 4 15 9 19v8h36v-8c5-4 9-10 9-19 0-15-10-27-27-27z" fill="rgba(210,220,226,.10)"/><ellipse cx="40" cy="50" rx="6" ry="7" fill="rgba(5,8,10,.75)"/><ellipse cx="60" cy="50" rx="6" ry="7" fill="rgba(5,8,10,.75)"/><path d="M50 58l-3 7h6z" fill="rgba(5,8,10,.7)"/><path d="M38 76v5M44 76v6M50 76v6M56 76v6M62 76v5"/></g></svg>');
    tap('back', 'The mirror. Tap to look into it.', 598, 150, 770, 430, function () { mirror(glass); });
    // BACK-LEFT CORNER: a little wood stove under a dust sheet (Marie, 11 Dec). Unveiled once, it stays unveiled on this
    // device (pec-room-stove); tap its door to light it or damp it down (pec-room-stove-lit). It glows even with the lamp out.
    var stoveOpen = ls('pec-room-stove') === '1', stoveLit = stoveOpen && ls('pec-room-stove-lit') === '1';
    var sGlow = at('back', 'soc-stove-glow', -160, 360, 440, 820);
    var sPipe = at('back', 'soc-g-img soc-stove-pipe', 118, -14, 162, 506, '<img alt="" src="' + A + 'stovepipe.png?v=3d1">');
    var sBody = tap('back', 'A little wood stove. Tap to light it.', 40, 494, 240, 804, function () { stoveHit(); });
    sBody.classList.add('soc-g-img', 'soc-stove'); sBody.innerHTML = '<img alt="" src="' + A + 'stove.png?v=3d1"><img alt="" class="soc-stove-hot" src="' + A + 'stove-lit.png?v=3d1">';
    var sFire = at('back', 'soc-stove-fire', 92, 612, 188, 700);
    var sSheet = tap('back', 'Something under a dust sheet. Tap to pull the sheet off.', 28, 478, 252, 808, function () { unveil(); });
    sSheet.classList.add('soc-g-img', 'soc-stove-sheet'); sSheet.innerHTML = '<img alt="" src="' + A + 'stove-sheet.png?v=3d1">';
    var stoveShow = function () {
      sSheet.classList.toggle('gone', stoveOpen); sSheet.hidden = stoveOpen && !sSheet.classList.contains('lifting');
      [sPipe, sBody].forEach(function (n) { n.classList.toggle('shown', stoveOpen); });
      [sBody, sFire, sGlow].forEach(function (n) { n.classList.toggle('lit', stoveLit); });
      sBody.setAttribute('aria-label', stoveLit ? 'Your wood stove, burning. Tap to damp it down.' : 'Your wood stove. Tap to light it.');
      if (stoveLit) crackleOn(); else crackleOff();
    };
    function unveil() {
      if (stoveOpen) return;
      stoveOpen = true; ls('pec-room-stove', '1'); sSheet.classList.add('lifting');
      setTimeout(function () { sSheet.classList.remove('lifting'); stoveShow(); }, calm() ? 0 : 1100);
      stoveShow();
      rsay(pick('stove-unveil', ['A stove. Small, but it heats the room and the kettle both.', 'There. It came with the house. So did the soot.', 'Cast iron. Older than me, and in better shape.']));
    }
    function stoveHit() {
      stoveLit = !stoveLit; ls('pec-room-stove-lit', stoveLit ? '1' : null); stoveShow();
      rsay(stoveLit ? pick('stove-lit', ['There she goes.', 'Warm in a minute. Keep your hem away from it.', 'Birch. It smells like somebody’s cabin.']) : pick('stove-out', ['Damped down. The iron stays warm a long while.', 'Banked for the night.']));
    }
    var crk = null;
    function crackleOn() {
      if (crk || calm()) return;
      var Ctx = window.AudioContext || window.webkitAudioContext; if (!Ctx) return;
      try { crk = { c: new Ctx(), t: null }; } catch (e) { crk = null; return; }
      var c = crk.c, buf = c.createBuffer(1, c.sampleRate * .06, c.sampleRate), dt = buf.getChannelData(0);
      for (var i = 0; i < dt.length; i++) dt[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / dt.length, 3);
      (function pop() {
        if (!crk) return;
        var s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
        s.buffer = buf; f.type = 'bandpass'; f.frequency.value = 900 + Math.random() * 2600; g.gain.value = .05 + Math.random() * .09;
        s.connect(f); f.connect(g); g.connect(c.destination); s.start();
        crk.t = setTimeout(pop, 60 + Math.random() * (Math.random() < .2 ? 900 : 260));
      })();
    }
    function crackleOff() { if (!crk) return; clearTimeout(crk.t); try { crk.c.close(); } catch (e) {} crk = null; }
    // TEA (Marie, 11 Dec): a kettle on the stove and a tea-and-sundries cupboard in the corner beside it (right wall).
    // Pick a tin in the cupboard (pec-room-tea), tap the kettle on a lit stove: it steams, whistles, and your cup on the
    // nightstand fills and steams.
    var TEAS = [['lapsang', 'Lapsang souchong', 'Smoky as a ship’s galley. My favourite.'], ['earlgrey', 'Earl Grey', 'Bergamot. Very civilised. Too civilised, some days.'],
      ['gunpowder', 'Gunpowder green', 'Rolled tight as shot. It opens up in the pot.'], ['chamomile', 'Chamomile', 'For lodgers who would like to sleep tonight.'],
      ['wormwood', 'Wormwood and peppermint', 'My own blend. Bitter, then cool. Don’t ask what else.']];
    var tea = ls('pec-room-tea'), brewing = null;
    var sKettle = tap('back', 'The kettle, on the stove', 44, 476, 138, 557,   // a full-size kettle (Marie, 19 Dec: it was thimble-sized)
      function () { kettleHit(); });
    sKettle.classList.add('soc-g-img', 'soc-kettle'); sKettle.innerHTML = '<img alt="" src="' + A + 'kettle.png?v=3d2">';
    var sSteam = at('back', 'soc-steam soc-kettle-steam', 104, 404, 164, 492, '<i></i><i></i><i></i>');
    var pan = tap('right', 'A cupboard: tea and sundries', 548, 444, 788, 804, function () { pantryOpen(); });
    pan.classList.add('soc-g-img', 'soc-pantry'); pan.innerHTML = '<img alt="" src="' + A + 'pantry.png?v=3d1">';
    var cupSteam = at('front', 'soc-steam soc-cup-steam', 650, 540, 702, 606, '<i></i><i></i><i></i>');
    function teaName() { var t = TEAS.filter(function (x) { return x[0] === tea; })[0]; return t ? t[1] : ''; }
    function kettleShow() { sKettle.classList.toggle('shown', stoveOpen); sKettle.hidden = !stoveOpen; }
    function pantryOpen() {
      var old = H.stage.querySelector('.soc-tea'); if (old) { old.remove(); }
      pan.querySelector('img').src = A + 'pantry-open.png?v=3d1';
      var card = el('div', 'soc-choose soc-tea', H.stage, '<p class="soc-tea-h">Tea and sundries</p><p class="soc-small">Pick a tin. Sugar, honey and biscuits are on the shelf below; help yourself.</p><div class="soc-tea-list">' +
        TEAS.map(function (t) { return '<button type="button" class="soc-btn soc-tea-tin' + (t[0] === tea ? ' on' : '') + '" data-t="' + t[0] + '"><i class="soc-tin soc-tin-' + t[0] + '"></i>' + esc(t[1]) + '</button>'; }).join('') +
        '</div><button type="button" class="soc-btn soc-tea-shut">Shut the cupboard</button>');
      card.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
      var shut = function () { card.remove(); pan.querySelector('img').src = A + 'pantry.png?v=3d1'; };
      card.querySelector('.soc-tea-shut').addEventListener('click', shut);
      card.querySelectorAll('.soc-tea-tin').forEach(function (b) {
        b.addEventListener('click', function () {
          tea = b.dataset.t; ls('pec-room-tea', tea); shut();
          var t = TEAS.filter(function (x) { return x[0] === tea; })[0];
          rsay(t[2] + (stoveLit ? ' Now the kettle.' : ' Light the stove, then the kettle.'));
        });
      });
    }
    function kettleHit() {
      if (!stoveLit) { rsay(pick('kettle-cold', ['Cold as a tombstone. Light the stove first.', 'Nothing boils on a cold stove. I’ve tried.'])); return; }
      if (brewing) { rsay('Patience. A watched kettle, and so on.'); return; }
      if (!tea) { rsay('Water’s in. Which tea, though? The cupboard in the corner.'); return; }
      var slow = calm() ? 800 : 6500;
      sKettle.classList.add('heating'); sSteam.classList.add('on', 'low');
      rsay('On the boil. Give it a minute.');
      brewing = [setTimeout(function () { sSteam.classList.remove('low'); }, slow * .55),
        setTimeout(function () {
          whistle(); sKettle.classList.remove('heating');
          setTimeout(function () { sSteam.classList.remove('on'); }, 2600);
          cup.classList.add('tea'); cupSteam.classList.add('on'); brewing = null;
          rsay(pick('poured', ['Your ' + teaName() + ', poured. It’s on the nightstand, by your lamp.', teaName() + '. Mind, it’s hot. On the nightstand.']));
          setTimeout(function () { cupSteam.classList.remove('on'); }, 90000);
        }, slow)];
    }
    function whistle() {
      if (calm()) return;
      var Ctx = window.AudioContext || window.webkitAudioContext; if (!Ctx) return;
      try {
        var c = new Ctx(), t = c.currentTime, o = c.createOscillator(), v = c.createOscillator(), vg = c.createGain(), g = c.createGain();
        o.type = 'sine'; o.frequency.setValueAtTime(1300, t); o.frequency.linearRampToValueAtTime(2100, t + 1.1);
        v.frequency.value = 7; vg.gain.value = 22; v.connect(vg); vg.connect(o.frequency);
        g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.035, t + .4); g.gain.setValueAtTime(.035, t + 1.3); g.gain.linearRampToValueAtTime(0, t + 1.9);
        o.connect(g); g.connect(c.destination); o.start(t); v.start(t); o.stop(t + 2); v.stop(t + 2);
        setTimeout(function () { try { c.close(); } catch (e) {} }, 2400);
      } catch (e) {}
    }
    var _stoveShow = stoveShow;
    stoveShow = function () { _stoveShow(); kettleShow(); if (!stoveLit && brewing) { brewing.forEach(clearTimeout); brewing = null; sKettle.classList.remove('heating'); sSteam.classList.remove('on', 'low'); } };
    // GAS LIGHTS on the walls (Marie, 11 Dec): brass sconces with frosted shades; tap one to turn its gas down or up.
    [['front', 120, 230], ['front', 620, 230], ['left', 228, 214], ['left', 540, 214]].forEach(function (g) {
      var x = g[1], y = g[2];
      var glow = at(g[0], 'soc-gas-glow', x - 54, y - 54, x + 146, y + 146);
      var sc = tap(g[0], 'A gas lamp on the wall. Tap to turn the gas down.', x, y, x + 70, y + 110, function () {
        var low = sc.classList.toggle('low'); glow.classList.toggle('low', low);
        sc.setAttribute('aria-label', low ? 'A gas lamp, turned down low. Tap to turn it up.' : 'A gas lamp on the wall. Tap to turn the gas down.');
        rsay(low ? pick('gas-low', ['Turned down. It hisses a little lower.', 'Just a blue bead of flame now.']) : pick('gas-up', ['Up again.', 'There. Gaslight. Don’t let anyone tell you you’re imagining it.']));
      });
      sc.classList.add('soc-g-img', 'soc-gas'); sc.innerHTML = '<img alt="" src="' + A + 'sconce.png?v=3d1"><span class="soc-gas-flame"></span>';
    });
    stoveShow();
    // LEFT: the writing desk: letters, the register book, calling card, tester pin; House notes; a small seascape
    at('left', 'soc-g-img', 292, 602, 532, 812, '<img alt="" src="' + A + 'desk.png?v=3d1">');
    tap('left', 'Letters addressed to you', 300, 588, 368, 624, function () { letters(); }); (function (n) { n.classList.add('soc-r-letters'); n.innerHTML = '<span></span>'; })(L.left.lastChild);
    tap('left', 'The register book. Open the register.', 376, 586, 424, 622, function () { location.href = 'ledger.html'; }); (function (n) { n.classList.add('soc-r-book'); n.innerHTML = '<span></span>'; })(L.left.lastChild);
    tap('left', 'Your calling card', 430, 596, 470, 622, function () { callingCard(false); }); (function (n) { n.classList.add('soc-r-card'); n.innerHTML = '<span></span>'; })(L.left.lastChild);
    if (me.tester) { var pin = tap('left', 'A brass pin: Society tester', 476, 596, 516, 622, function () { rsay('Society tester. Wear it backstage and nobody asks what you’re doing there.'); }); pin.classList.add('soc-r-pin'); pin.innerHTML = '<span>TESTER</span>'; }
    var guide = tap('left', 'House notes, pinned to the wall. A short guide to the house.', 150, 400, 240, 500, function () { houseNotes(); });
    guide.classList.add('soc-r-guide'); guide.innerHTML = '<span>House<br>notes</span>';
    var sea = tap('left', 'A small painting of the sea', 322, 200, 502, 339, function () { H.closer('assets/house/seascape-calm.png?v=3d1', 'A calm sea, unsigned', 'It came with the room. The previous lodger said it was calm when he hung it, too.'); });
    sea.classList.add('h-painting'); sea.innerHTML = '<img alt="" src="assets/house/seascape-calm.png?v=3d1">';
    // THE DRESSER (every room, 11 Dec), left wall right of the desk; Marie's ivy on it if chosen, ivy round the window if chosen
    var drs = tap('left', 'A chest of drawers', 572, 546, 804, 814, function () { rsay(pick('drs', ['Four drawers. Three of them open.', 'Your things, folded. Petunia doesn’t look. Much.', 'The bottom drawer sticks. Leave it.'])); });
    drs.classList.add('soc-g-img'); drs.innerHTML = '<img alt="" src="' + A + 'dresser.png?v=3d2">';
    var plantEl = tap('left', 'A little potted ivy', 632, 448, 742, 578, function () { rsay(pick('ivy', ['Ivy. It clings to whatever it loves and won’t be talked out of it.', 'It’s grown an inch since yesterday. Toward you.', 'Water it on Sundays. It knows when you forget.'])); });
    plantEl.classList.add('soc-g-img'); plantEl.innerHTML = '<img alt="" src="' + A + 'ivyplant.png?v=3d1">'; if (p.plant !== 'ivy') plantEl.style.display = 'none';
    var vineEl = at('right', 'soc-g-img soc-ivywin', 0, 0, 824, 820, '<img alt="" src="' + A + 'ivywin.png?v=3d1">'); vineEl.style.pointerEvents = 'none'; if (p.vine !== 'window') vineEl.style.display = 'none';
    // FURNITURE the lodger has chosen (Change the room > Furniture)
    var furn = {};
    function fpiece(key, face, label, x0, y0, x1, y1, src, lines) {
      var n = lines ? tap(face, label, x0, y0, x1, y1, function () { rsay(pick('f-' + key + label.length, lines)); }) : at(face, 'soc-g-img', x0, y0, x1, y1);
      n.classList.add('soc-g-img'); n.innerHTML = '<img alt="" src="' + (src.indexOf('/') > -1 ? src : A + src) + '">';
      (furn[key] = furn[key] || []).push(n); if (p[key] !== 'yes') n.style.display = 'none'; return n;
    }
    fpiece('trunk', 'front', 'A trunk for clothes at the foot of the bed', 40, 712, 210, 812, 'g-trunk.png?v=3d1', ['Your clothes, folded. The winter things are at the bottom, where winter belongs.', 'It locks. You have the only key. Probably.']);
    var rl = fpiece('readlamp', 'left', 'A reading lamp, leaning over the chair', 14, 396, 134, 816, 'g-floorlamp.png?v=3d1', ['A good lamp. It leans in when the story gets good.', 'Reading light. Petunia approves of reading in bed, in chairs, and in the bath, in that order.']);
    var rlg = at('left', 'soc-r-glow soc-g-glow', -60, 360, 240, 620); (furn.readlamp = furn.readlamp || []).push(rlg); if (p.readlamp !== 'yes') rlg.style.display = 'none';
    fpiece('chair', 'left', 'An armchair in the corner by the desk', 60, 512, 240, 812, 'assets/house/armchair.webp?v=3d1', ['Sit. The springs only complain a little.', 'The best chair in the room. Vesalius thinks so too.']);
    fpiece('shelves', 'left', 'Books on a shelf over the desk', 292, 344, 532, 408, 'g-shelf-desk.png?v=3d1', ['Your books. One of them has been borrowed and put back in the wrong place.', 'There’s a skull for a bookend. Of course there is.']);
    fpiece('shelves', 'left', 'Books on a shelf over the dresser', 572, 360, 802, 424, 'g-shelf-dresser.png?v=3d1', ['More books. A room without them isn’t a room, it’s a corridor with a bed.']);
    fpiece('stand', 'right', 'A coat stand: a dressing gown, a shawl, a bonnet, slippers', 346, 374, 536, 814, 'g-coatstand.png?v=3d1', ['Your dressing gown, your shawl, your bonnet, your slippers. The slippers are warm. Don’t ask why.', 'Everything for a cold night and a dark landing.']);
    // GIFTS: things waiting in a room Marie got ready for someone (from their envelope)
    var gifts = p.gifts || [];
    function has(g) { return gifts.indexOf(g) > -1; }
    if (has('bedshelf')) {         // Max: two long shelves over the bed, under the painting
      L.front.insertBefore(at('front', 'soc-g-img', 212, 296, 612, 424, '<img alt="" src="' + A + 'g-shelf-bed.png?v=3d1">'), bed);   // behind the headboard
      tap('front', 'Two long bookshelves over the bed', 212, 296, 612, 344, function () { rsay(pick('mxb', ['Dragons, wizards, a sea voyage or two, and a very old book of fairy tales with the scary bits left in.', 'The dragon at the end guards the shelf. It has opinions about who borrows what.', 'More books than a lodger needs. Exactly as many as Max needs.'])); });
    }
    if (has('dragons')) {
      at('right', 'soc-g-img', 46, 474, 336, 644, '<img alt="" src="' + A + 'dragons.png?v=3d1">');
      [['A jade dragon', 'Jade, from a market stall that wasn’t there the next day.'], ['A red dragon, mid-roar', 'Red lacquer. It was roaring when it arrived; nobody taught it that.'], ['A brass dragon, the biggest', 'Brass, and heavy. The pride of the collection, and it knows it.'], ['A blue dragon, looking back', 'Blue glaze, looking over its shoulder. They always look back, the clever ones.'], ['A small black dragon', 'Black iron, the smallest. Never underestimate the smallest.']].forEach(function (d, i) {
        var x = 46 + [34, 88, 150, 214, 262][i] - 26;
        tap('right', d[0], x, 520, x + 52, 604, function () { rsay(d[1]); });
      });
    }
    if (has('egg')) {
      var day = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
      var stg = day >= '2027-01-03' ? 3 : day >= '2026-12-27' ? 2 : day >= '2026-12-20' ? 1 : 0;
      var eg = tap('right', stg === 3 ? 'A baby dragon, just hatched, on the windowsill' : 'A green egg on the windowsill', 246, 388, 290, 444, function () {
        rsay([['Warm. Something inside it shifts when you’re near.', 'Keep it on the sill. It likes the moon.'], ['A crack. Just one. Don’t tell anyone yet.', 'It tapped back. Twice.'], ['More cracks, and an eye at one of them.', 'Any day now. It sounds impatient.'], ['Hatched. It’s yours, apparently. It has decided.', 'It sneezed a spark. The curtains are fine. Mostly.']][stg][Math.floor(Math.random() * 2)]);
      });
      eg.classList.add('soc-g-img'); eg.innerHTML = '<img alt="" src="' + A + 'egg-' + stg + '.png?v=3d1">';
    }
    if (has('records')) {
      var RECS = [['A wax cylinder of a sea shanty', [392, 440, 494, 440, 392, 330, 392]], ['A waltz from Vienna', [440, 554, 659, 554, 440, 554, 659]], ['A ragtime piano roll', [523, 659, 784, 659, 587, 698, 523]], ['Something with bagpipes, and a dragon on the label', [392, 392, 440, 494, 440, 392, 330]], ['A blues record, scratched in all the right places', [330, 392, 440, 466, 440, 392, 330]], ['A Baroque harpsichord, very fast and very pleased with itself', [587, 659, 740, 784, 740, 659, 587]]];
      var gr = tap('front', 'A gramophone on a crate of records, every kind of music. Tap to put one on.', 20, 552, 210, 812, function () {
        var mine = me.room && me.room.spotify;
        if (mine) {
          var sp = mine.split(':'), o = overlay('soc-paper soc-tvbox', '<div class="soc-card"><h2>Your records</h2><iframe src="https://open.spotify.com/embed/' + esc(sp[0]) + '/' + esc(sp[1]) + '" title="Your playlist" style="width:100%;height:380px;border:0;border-radius:12px" allow="autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture" loading="lazy"></iframe>' +
            '<p class="soc-small">Signed in to Spotify in this browser, the whole songs play; otherwise, a taste of each.</p><div class="soc-btns"><button type="button" class="soc-btn soc-go">Lift the needle</button></div></div>');
          o.querySelector('.soc-go').addEventListener('click', function () { o._close(); }); return;
        }
        var r = RECS[Math.floor(Math.random() * RECS.length)]; rsay(r[0] + '.');
        try { var c = new (window.AudioContext || window.webkitAudioContext)(), t = c.currentTime + .05;
          r[1].forEach(function (f, i) { var o = c.createOscillator(), g = c.createGain(); o.type = i % 2 ? 'triangle' : 'sine'; o.frequency.value = f; g.gain.setValueAtTime(0, t + i * .22); g.gain.linearRampToValueAtTime(.05, t + i * .22 + .02); g.gain.exponentialRampToValueAtTime(.001, t + i * .22 + .4); o.connect(g); g.connect(c.destination); o.start(t + i * .22); o.stop(t + i * .22 + .45); });
          setTimeout(function () { try { c.close(); } catch (e) {} }, 2600); } catch (e) {}
      });
      gr.classList.add('soc-g-img'); gr.innerHTML = '<img alt="" src="' + A + 'gramophone.png?v=3d1">';
    }
    if (has('map')) {
      var mp = tap('front', 'A hand-drawn map of a land that isn’t on any chart', 8, 224, 112, 364, function () { H.closer(A + 'fantasymap-big.png?v=3d1', 'A land not on any chart', 'Hand-drawn, pinned up with brass tacks. Somebody has written “here be dragons” in the corner, and meant it.'); });
      mp.classList.add('soc-g-img'); mp.innerHTML = '<img alt="" src="' + A + 'fantasymap.png?v=3d1">';
    }
    if (has('desk')) {
      at('left', 'soc-g-img', 572, 462, 804, 582, '<img alt="" src="' + A + 'maxdesk.png?v=3d1">');
      tap('left', 'A script tied with green ribbon: ATTICUS', 574, 534, 674, 584, function () { rsay('ATTICUS, it says on the front, and under it, in Petunia’s hand: “The part is yours, if you’ll take it.”'); });
      tap('left', 'Two inkwells and a notebook between them', 676, 494, 744, 584, function () { rsay(pick('ink', ['Two inkwells, one black and one green. The notebook between them is half full, in two hands.', 'The last page stops mid-line. It’s waiting for the other hand.'])); });
      tap('left', 'An old microphone', 750, 462, 804, 584, function () { rsay(pick('mic', ['A ribbon microphone. Waiting for a voice.', 'Say something. It’s been listening for a while.'])); });
    }
    if (has('tunnel')) {
      var td = tap('left', 'A small arched door marked A.N.', 24, 592, 144, 812, function () { var R = window.PeculiariumRooms; if (R) { out(true); R.go('tunnels', 'door'); } else rsay('A little door, and cold air under it. It goes down a long way.'); });
      td.classList.add('soc-g-img'); td.innerHTML = '<img alt="" src="' + A + 'smalldoor.png?v=3d1">';
    }
    // Cassidy's things (11 Dec): her show on a little television, a candelabra, roses, a raven, a silhouette cameo
    if (has('tv')) {
      var tv = tap('front', 'A little television set. Tap to tune in to Whimsical Blasphemy.', 20, 560, 210, 812, function () {
        var host = location.hostname || 'petuniaspeculiarium.com';
        var src = 'https://player.twitch.tv/?channel=whimsicalblasphemy&parent=' + encodeURIComponent(host) + '&parent=petuniaspeculiarium.com&parent=www.petuniaspeculiarium.com&parent=faemayhem.github.io&autoplay=true';
        var o = overlay('soc-paper soc-tvbox', '<div class="soc-card"><h2>Whimsical Blasphemy</h2><div class="soc-tv-screen"><iframe src="' + src + '" title="Whimsical Blasphemy on Twitch" allowfullscreen allow="autoplay; fullscreen"></iframe></div>' +
          '<p class="soc-small">If she isn’t on the air, the screen says so. <a href="https://www.twitch.tv/whimsicalblasphemy" target="_blank" rel="noopener">Her channel on Twitch</a></p><div class="soc-btns"><button type="button" class="soc-btn soc-go">Switch it off</button></div></div>');
        o.querySelector('.soc-go').addEventListener('click', function () { o._close(); });
      });
      tv.classList.add('soc-g-img'); tv.innerHTML = '<img alt="" src="' + A + 'c-tv.png?v=3d1">';
    }
    if (has('candelabra')) {
      var cb = tap('right', 'A black candelabra in the window, all three candles lit', 176, 282, 260, 446, function () { rsay(pick('cand', ['Three candles, never shorter. Nobody trims them. Nobody needs to.', 'Blow one out and the other two lean toward you.'])); });
      cb.classList.add('soc-g-img'); cb.innerHTML = '<img alt="" src="' + A + 'c-candelabra.png?v=3d1">';
      at('right', 'soc-r-glow soc-g-glow', 80, 200, 360, 470);
    }
    if (has('studio')) {
      var sd = tap('left', 'Her broadcast corner: a laptop, a microphone, headphones', 572, 462, 712, 582, function () { rsay(pick('std', ['Her show goes out from here. Petunia pretends not to listen and knows every word.', 'A microphone, a laptop and headphones, in a house that was built for candles. The house is coping.', 'The little light says ON AIR. The house goes quiet for her.'])); });
      sd.classList.add('soc-g-img'); sd.innerHTML = '<img alt="" src="' + A + 'c-studio.png?v=3d1">';
    }
    if (has('roses')) {
      var rs = tap('left', 'Black roses and red ones, in a pewter vase', 700, 434, 800, 580, function () { rsay(pick('rose', ['Black roses. They were red when they arrived. They prefer it this way.', 'They never wilt. Don’t ask what they drink.'])); });
      rs.classList.add('soc-g-img'); rs.innerHTML = '<img alt="" src="' + A + 'c-roses.png?v=3d1">';
    }
    if (has('raven')) {
      var rv = tap('front', 'A raven on the bedpost', 534, 262, 634, 354, function () { rsay(pick('rv', ['It says one word, and you know which. It says it to the music, mostly.', 'It keeps time with whatever’s playing. Badly, on purpose.'])); });
      rv.classList.add('soc-g-img'); rv.innerHTML = '<img alt="" src="' + A + 'c-raven.png?v=3d1">';
    }
    if (has('cameo')) {
      var cm = tap('front', 'A silhouette in an oval frame', 528, 132, 610, 236, function () { rsay('A silhouette, cut from black paper by a man on Washington Street who did a profile in ninety seconds. He was never wrong about a chin.'); });
      cm.classList.add('soc-g-img', 'h-painting'); cm.innerHTML = '<img alt="" src="' + A + 'c-cameo.png?v=3d1">';
    }
    if (has('note')) {
      var nt = tap('front', 'A note on the pillow, sealed with red wax', 462, 508, 522, 552, function () {
        var o = overlay('soc-paper', '<div class="soc-card"><p class="soc-hand">' + (p.note ? esc(p.note).replace(/\n/g, '<br>') : 'Welcome home.') + '</p><div class="soc-btns"><button type="button" class="soc-btn soc-go">Fold it away</button></div></div>');
        o.querySelector('.soc-go').addEventListener('click', function () { o._close(); });
      });
      nt.classList.add('soc-g-img'); nt.innerHTML = '<img alt="" src="' + A + (has('tv') ? 'note-cassidy.png?v=3d1' : 'note-max.png?v=3d1') + '">';
    }
    // the bar: name plate, change the room, back to the study
    var bar = el('div', 'soc-gbar', H.stage, '<span class="soc-r-plate">' + esc(name) + '</span><button type="button" class="soc-btn soc-g-change">Change the room</button>' + (window.PeculiariumRooms ? '<button type="button" class="soc-btn soc-g-down">The landing</button>' : '') + '<button type="button" class="soc-btn soc-g-out">Back to ' + (window.PeculiariumRooms ? 'the Lodger Wing' : 'the study') + '</button>');
    bar.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    bar.querySelector('.soc-g-change').addEventListener('click', function () { chooser(); });
    bar.querySelector('.soc-g-out').addEventListener('click', function () { if (window.PeculiariumRooms) { out(true); window.PeculiariumRooms.go('wing', 'door'); } else out(); });   // its door is in the Lodger Wing
    if (lsRaw('pec-curator') === '1' && window.PeculiariumRooms && window.PeculiariumRooms.keys) { var kb = el('button', 'soc-btn soc-g-keys', null, 'My keys'); kb.type = 'button'; bar.insertBefore(kb, bar.querySelector('.soc-g-out')); kb.addEventListener('click', function () { window.PeculiariumRooms.keys(); }); }
    var dn = bar.querySelector('.soc-g-down'); if (dn) dn.addEventListener('click', function () { out(true); window.PeculiariumRooms.go('land', 'door'); });
    var lampOn = true;
    // lamp out: by day, the window lights the room, brightly on a clear Boston day and greyly on a dull one (11 Dec, Marie)
    function daylight() {
      var bh = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date());
      if (bh < 7 || bh >= 17) return '';
      var code = 1; try { var w = JSON.parse(sessionStorage.getItem('pec-weather') || 'null'); if (w && w.cur && w.cur.weather_code != null) code = w.cur.weather_code; } catch (e) {}
      return code <= 2 ? 'gsun' : 'gcloud';
    }
    function lampHit() {
      lampOn = !lampOn; var day = lampOn ? '' : daylight();
      H.stage.classList.toggle('gdark', !lampOn); H.stage.classList.toggle('gsun', day === 'gsun'); H.stage.classList.toggle('gcloud', day === 'gcloud');
      rsay(lampOn ? 'Better.' : day === 'gsun' ? pick('sun', ['Lamp out. No need for it: the sun’s doing the work today.', 'Daylight. Even this house gets some.']) : day === 'gcloud' ? pick('cloud', ['Lamp out. Grey light from the window; a Boston sort of day.', 'Dull out there. The room goes the colour of pewter.']) : pick('dark', ['Dark. The moon does what it can.', 'Lamp out. The house is listening now.']));
    }
    function out(quiet) {
      stopMirror(); crackleOff(); H.stage.classList.remove('gdark', 'gsun', 'gcloud'); bar.remove();
      var tc = H.stage.querySelector('.soc-tea'); if (tc) tc.remove();
      Object.keys(L).forEach(function (k) { L[k].innerHTML = ''; }); FL.innerHTML = '';
      if (!quiet) { H.guest(false); H.turn(180); } G = null; if (H.roomTone) H.roomTone(true);
      if (PEEK) { me = PEEK; PEEK = null; }
      var bk = document.querySelector('.soc-door-glow'); if (bk) bk.classList.remove('on');
    }
    G = { out: out, L: L, p: p, art: artEl, bed: bed, lamp: lamp, vine: vineEl, plant: plantEl, furn: furn, rug: rugFloor };
    H.guest(true); if (H.roomTone) H.roomTone(false);
    if (!ls('pec-room-seen')) { ls('pec-room-seen', '1'); setTimeout(function () { rsay('Your room. Make yourself at home. Letters on the desk, behind you.'); }, 900); }
    if (!PEEK) setTimeout(askDoor, 7000);      // after the welcome line has gone
    if (C && !PREVIEW && !PEEK) call('/society/save', { token: token, jars: jarsFound(), rank: rankNow() }).then(function (j) { if (j.ok) remember(null, j.member); }).catch(function () {});
  }
  window.addEventListener('pec-house-leave', function () { if (G) G.out(); });
  // ---------- the mirror: your own face, faintly (front camera, only after you tap and say yes; nothing saved or sent).
  //            If there's no camera or you say no, it shows a ghostly figure made from your cup. A skull drifts through now and then. ----------
  var mStream = null, mSkullT = 0;
  function stopMirror() { clearTimeout(mSkullT); if (mStream) { mStream.getTracks().forEach(function (t) { t.stop(); }); mStream = null; } }
  function skullNow(glass) {
    clearTimeout(mSkullT); if (calm()) return;
    mSkullT = setTimeout(function () { glass.classList.remove('skull'); void glass.offsetWidth; glass.classList.add('skull'); skullNow(glass); }, 9000 + Math.random() * 16000);
  }
  function avatar(glass) {
    var col = { willow: '#7fa3c8', roses: '#d58a9a', moths: '#c9bfa6', skull: '#e6e1d4' }[me.pattern] || '#d8d4c8';
    glass.querySelector('.soc-g-refl').innerHTML = '<svg viewBox="0 0 100 140" class="soc-g-ava" aria-hidden="true"><defs><radialGradient id="gav"><stop offset="0" stop-color="' + col + '" stop-opacity=".7"/><stop offset="1" stop-color="' + col + '" stop-opacity="0"/></radialGradient></defs>' +
      '<ellipse cx="50" cy="56" rx="26" ry="32" fill="url(#gav)"/><ellipse cx="50" cy="122" rx="40" ry="34" fill="url(#gav)"/><ellipse cx="41" cy="54" rx="4" ry="5" fill="rgba(8,10,12,.5)"/><ellipse cx="59" cy="54" rx="4" ry="5" fill="rgba(8,10,12,.5)"/>' +
      '<text x="50" y="132" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="9" fill="' + col + '" fill-opacity=".6"></text></svg>';
    glass.querySelector('text').textContent = me.name || '';
    glass.classList.add('on'); skullNow(glass);
  }
  function mirror(glass) {
    var H = window.PeculiariumHouse.ui;
    if (glass.classList.contains('on')) { H.say(pick('mir2', ['Still there. Faintly.', 'Don’t look too long. It starts looking back.', 'That’s you. Mostly.'])); if (!calm()) { glass.classList.remove('skull'); void glass.offsetWidth; glass.classList.add('skull'); } return; }
    if (ls('pec-mirror-cam') === 'no' || !(navigator.mediaDevices && navigator.mediaDevices.getUserMedia)) { avatar(glass); H.say('The glass shows what it likes. Tonight it shows this.'); return; }
    H.say('Look closer. Your phone will ask to use the camera: the mirror only shows you, here, and keeps nothing.');
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: 320, height: 320 }, audio: false }).then(function (st) {
      mStream = st; ls('pec-mirror-cam', 'yes');
      var v = document.createElement('video'); v.className = 'soc-g-video'; v.muted = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.autoplay = true; v.srcObject = st;
      var r = glass.querySelector('.soc-g-refl'); r.innerHTML = ''; r.appendChild(v); v.play().catch(function () {});
      glass.classList.add('on'); skullNow(glass);
      setTimeout(function () { H.say(pick('mir3', ['There you are. Faintly.', 'Hm. You look tired. Everyone does, in this glass.'])); }, 1200);
    }).catch(function () { ls('pec-mirror-cam', 'no'); avatar(glass); H.say('No camera, then. The glass shows what it likes instead.'); });
  }
  window.addEventListener('pec-facing', function (e) { if (mStream && e.detail !== 'back') { stopMirror(); var g = document.querySelector('.soc-g-glass'); if (g) { g.classList.remove('on', 'skull'); g.querySelector('.soc-g-refl').innerHTML = ''; } } });
  /* your name on your door in the Lodger Wing, or not (Marie, 29 Dec). It is the same choice as on the cup (`shown`), so the server needs nothing new. Until a lodger says yes, other
     people read "Occupied"; Marie, the landlady, sees every name. Asked once, the first time they are in their room; Change the room has it afterwards. */
  function doorName(yes) {
    var shown = yes ? 'name' : me.shown === 'private' ? 'private' : 'initials';
    return call('/society/save', { token: token, name: me.name, shown: shown, public_name: yes ? me.name : '', pattern: me.pattern, jars: jarsFound(), rank: rankNow(), room: me.room || {} }).then(function (j) {
      if (!j.ok) throw new Error(j.error || ''); remember(null, j.member); paintShelf(); return j; });
  }
  function askDoor() {
    if (PEEK || !G || !me || me.shown === 'name' || ls('pec-door-asked')) return;
    var o = overlay('soc-paper soc-doorask', '<div class="soc-card"><h2>Your name on your door?</h2><p>Right now your door in the Lodger Wing says “Occupied”. I can paint your name on it instead: <b>' + esc(me.name) + '</b>.</p>' +
      '<p><b>If I do, everyone else in the house can see it:</b> the other lodgers, and anyone who visits. Your cup on the Society shelf will show it too.</p>' +
      '<p class="soc-small">You can change this at any time, under “Change the room”. I know who you are either way. I’m the landlady.</p><p class="soc-err" role="alert"></p>' +
      '<div class="soc-btns"><button type="button" class="soc-btn soc-door-no">Leave it as Occupied</button><button type="button" class="soc-btn soc-go soc-door-yes">Paint my name on it</button></div></div>');
    o.querySelector('.soc-door-no').addEventListener('click', function () { ls('pec-door-asked', '1'); o._close(); say('Occupied it is. Nobody will hear it from me.'); });
    o.querySelector('.soc-door-yes').addEventListener('click', function () {
      doorName(true).then(function (j) { ls('pec-door-asked', '1'); o._close(); say(j.held ? 'I’ll have a look at it first, and then it goes up.' : 'Done. In gold. Mind the wet paint.'); })
        .catch(function () { o.querySelector('.soc-err').textContent = 'The paint won’t take. Try again in a moment.'; }); });
  }
  function chooser() {
    var H = window.PeculiariumHouse.ui; if (!G || H.stage.querySelector('.soc-choose')) return;
    var p = roomPrefs(), art = roomArt();
    var c = el('div', 'soc-choose soc-choose-g', H.stage, Object.keys(ROOM).filter(function (k) { return !FURN.some(function (f) { return f[0] === k; }); }).map(function (k) {
      return '<fieldset><legend>' + ROOM_LEGEND[k] + '</legend>' + ROOM[k].filter(function (v) { return !(ROOM_KEEP[k] && ROOM_KEEP[k].indexOf(v[0]) > -1) || p[k] === v[0]; }).map(function (v) { return '<label><input type="radio" name="' + k + '" value="' + v[0] + '"' + (p[k] === v[0] ? ' checked' : '') + '> ' + v[1] + '</label>'; }).join('') + '</fieldset>';
    }).join('') + '<fieldset><legend>Furniture</legend>' + FURN.map(function (f) { return '<label><input type="checkbox" name="' + f[0] + '"' + (p[f[0]] === 'yes' ? ' checked' : '') + '> ' + f[1] + '</label>'; }).join('') + '</fieldset>' + '<fieldset><legend>Over the bed</legend>' + ARTS.map(function (v) { return '<label><input type="radio" name="art" value="' + v[0] + '"' + (art === v[0] ? ' checked' : '') + '> ' + v[1] + '</label>'; }).join('') + '</fieldset>' +
      ((me.room && Array.isArray(me.room.gifts) && me.room.gifts.indexOf('records') > -1) ? '<fieldset><legend>Your own records</legend><label style="display:block">A Spotify playlist link for the gramophone<input type="url" name="spotify" inputmode="url" placeholder="https://open.spotify.com/playlist/…" value="' + esc(me.room.spotify ? 'https://open.spotify.com/' + me.room.spotify.replace(':', '/') : '') + '" style="width:100%;min-height:40px;font-size:16px"></label></fieldset>' : '') +
      (PEEK ? '' : '<fieldset class="soc-doorset"><legend>On your door, in the Lodger Wing</legend><label><input type="radio" name="doorname" value="no"' + (me.shown === 'name' ? '' : ' checked') + '> Occupied</label><label><input type="radio" name="doorname" value="yes"' + (me.shown === 'name' ? ' checked' : '') + '> My name. Other lodgers and visitors can see it, here and on my cup</label></fieldset>') +
      '<div class="soc-btns"><button type="button" class="soc-btn soc-repaint">Repaint my cup</button><button type="button" class="soc-btn soc-go">Done</button></div>');
    c.addEventListener('pointerdown', function (e) { e.stopPropagation(); });
    c.querySelector('.soc-repaint').addEventListener('click', function () { c.remove(); paint(false); });
    c.addEventListener('change', function (e) {
      if (e.target && e.target.name === 'doorname') { var yes = e.target.value === 'yes'; ls('pec-door-asked', '1');
        doorName(yes).then(function (j) { say(!yes ? 'Occupied. Nobody will hear it from me.' : j.held ? 'I’ll have a look at it first, and then it goes up.' : 'Your name’s on the door.'); }).catch(function () { say('The paint won’t take. Try again in a moment.'); c.querySelector('input[name=doorname][value=' + (yes ? 'no' : 'yes') + ']').checked = true; });
        return; }
      var room = Object.assign({}, me.room || {}); Object.keys(ROOM).forEach(function (k) { var i = c.querySelector('input[name=' + k + ']:checked'); if (i) room[k] = i.value; });
      FURN.forEach(function (f) { var i = c.querySelector('input[name=' + f[0] + ']'); room[f[0]] = i && i.checked ? 'yes' : 'none'; (G.furn[f[0]] || []).forEach(function (n) { n.style.display = room[f[0]] === 'yes' ? '' : 'none'; }); });
      if (G.vine) G.vine.style.display = room.vine === 'window' ? '' : 'none';
      if (G.rug && room.rug !== (me.room || {}).rug) G.rug(room.rug);
      if (G.plant) G.plant.style.display = room.plant === 'ivy' ? '' : 'none';
      Object.keys(G.L).forEach(function (k) { var w = G.L[k].querySelector('.h-gwall'); if (w) w.src = A + 'gwall-' + room.wall + '-' + k + '.webp?v=7'; });
      G.bed.querySelector('img').src = A + 'bed-' + room.quilt + '.png?v=3d2';
      G.lamp.querySelector('img').src = A + 'lamp-' + room.lamp + '.png?v=3d1';
      var a = c.querySelector('input[name=art]:checked').value; ls('pec-room-art', a); G.art.querySelector('img').src = 'assets/house/paintings/' + a + '.png?v=3d1';
      me.room = room; ls('pec-member-info', JSON.stringify(me));
      var sendRoom = {}; Object.keys(ROOM).forEach(function (k) { sendRoom[k] = room[k]; });
      var sp = c.querySelector('input[name=spotify]');
      if (sp) { var sm = /open\.spotify\.com\/(?:intl-[a-z]{2}\/)?(playlist|album)\/([A-Za-z0-9]{10,40})/.exec(sp.value); sendRoom.spotify = sp.value.trim(); if (sm) room.spotify = sm[1] + ':' + sm[2]; else if (!sp.value.trim()) delete room.spotify; }
      if (!PREVIEW && !PEEK) call('/society/save', { token: token, room: sendRoom, jars: jarsFound(), rank: rankNow() }).then(function (j) { if (j.ok) remember(null, j.member); }).catch(function () {});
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
        'To repaint your cup: Change the room, then Repaint my cup.',
        '“Change the room” for wallpaper, quilt and lamp, and whether your name is on your door.',
        'Your calling card (on the desk) brings your cup, room and jars to another phone or computer: give the three words on the ledger page, or press and hold the brass token in the study’s desk drawer.'].concat(me && me.backstage ? ['Tap the brass token in the desk drawer to go backstage. Look at anything you like there.'] : [])) +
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
  window.PeculiariumSociety = { hasRoom: hasRoom, openRoom: openRoom, cup: cupSVG, member: function () { return me; }, token: function () { return token; },
    enterRoom: function () { if (!G && hasRoom()) buildRoom(); }, closeRoom: function () { if (G) G.out(true); }, inRoom: function () { return !!G; },
    shelf: function () { return call('/society/shelf'); },
    peek: function (who) { var P = PEEKS[who]; if (!P || G || PEEK) return; PEEK = me; me = { name: P.name, room: JSON.parse(JSON.stringify(P.room)) }; buildRoom();
      setTimeout(function () { var h = H(); if (h) h.say('Peeking: ' + P.name + '’s room as it will look the day they open the envelope. Nothing you change here is kept.'); }, 900); } };
  // tell the visitor log who's here, for Marie's testers (worker tags only members she marked as testers)
  window.PeculiariumSocietyToken = function () { return PREVIEW ? '' : token; };
})();

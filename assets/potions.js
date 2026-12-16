/* Petunia's potions and vices (index.html, after society.js).
   - Her pipe is nearly always in the desk drawer (one day in ten it's missing: Atticus borrowed it), with one to three
     tins of her herbal blends (ten in all; usually two or three a day), a different mix each day. Tap a tin to pack the pipe with it; tap the pipe to take a puff.
     Each blend has its own haze (window.PeculiariumHaze(blendId)).
   - Preview: ?pipe=1 = pipe every day; ?blends=mourning,sailor = those tins.
   The glowing flask on the desk lives in scene.js (slot B, 'flask'). */
(function () {
  var html = document.documentElement;
  function calm() { return html.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function day() { var s = window.PeculiariumScene; return s && s.T ? s.T.dayNum : Math.floor(Date.now() / 864e5); }
  function pipeDay() {
    if (/[?&]pipe=1/.test(location.search)) return true;
    var h = Math.abs(Math.sin(day() * 7.31 + 3.7) * 43758.5453) % 1;
    return h > 0.1;                                    // nearly every day
  }
  function say(t) { if (window.PeculiariumSay) window.PeculiariumSay(t); }
  var said = 0;
  function line(list) { var t = list[said % list.length]; said++; return t; }

  /* ---------- the art ---------- */
  var PIPE = '<svg viewBox="0 0 220 90" aria-hidden="true">' +
    '<path d="M8 40 q60 -6 120 4 l10 2" stroke="#2a1a10" stroke-width="9" fill="none" stroke-linecap="round"/>' +
    '<path d="M8 40 q60 -6 120 4" stroke="#6b4426" stroke-width="5" fill="none" stroke-linecap="round"/>' +
    '<rect x="2" y="35" width="16" height="10" rx="3" fill="#1a1210"/>' +
    '<path d="M128 22 h46 l-4 46 q-2 14 -19 14 q-17 0 -19 -14 Z" fill="#7a4a26" stroke="#2a1a10" stroke-width="3"/>' +
    '<path d="M134 30 l-2 34" stroke="rgba(255,220,170,.35)" stroke-width="3" stroke-linecap="round"/>' +
    '<ellipse cx="151" cy="22" rx="23" ry="6" fill="#2a1a10"/><ellipse cx="151" cy="22" rx="18" ry="4" fill="#5a3a20"/>' +
    '<path d="M126 44 h50" stroke="#c9a24a" stroke-width="3"/></svg>';
  /* ---------- the blends: tin colours, label, and what the haze does ---------- */
  var BLENDS = {
    special:  { name: 'Special Herbal Blend', tin: '#3c5a44', lid: '#4a6e52', ember: '#ffb060',
                tint: 'radial-gradient(ellipse at 50% 55%,rgba(255,220,120,.10),rgba(90,160,70,.28) 70%,rgba(40,70,30,.5))',
                warp: 'saturate(1.6) hue-rotate(28deg) blur(1.4px)', sway: 'pot-sway', bits: 'smoke', smoke: '235,232,220',
                lines: ['Medicinal. Strictly medicinal.', 'Breathe out, dear. Slowly. There.', 'Grandmother’s recipe. Grandmother was asked to leave several cities.'],
                tinLines: ['“Special Herbal Blend.” The “special” is underlined twice.', 'It smells of cloves, hay and a library on fire.'] },
    mourning: { name: 'Mourning Mixture', tin: '#1e1a22', lid: '#2c2632', ember: '#b48cff',
                tint: 'radial-gradient(ellipse at 50% 50%,rgba(80,40,120,.12),rgba(40,20,70,.45) 70%,rgba(10,5,20,.7))',
                warp: 'saturate(.45) brightness(.85) blur(1px)', sway: 'pot-drift-slow', bits: 'smoke', smoke: '190,170,230',
                lines: ['Memento mori, dear. Then memento vivere. In that order, and never skip the second.', 'For grief, for fog, for Sundays.', 'Everything is very slow and very purple. As it should be.', 'Hush. The jar is listening.'],
                tinLines: ['Black tin, violet label. Black-edged, like a funeral card. Under the lid: “Memento mori. Memento vivere.”', 'Lavender, poppy, and something from a churchyard yew.'] },
    wormwood: { name: 'Wormwood & Anise', tin: '#2f5a2a', lid: '#6fae3c', ember: '#a8ff70',
                tint: 'radial-gradient(ellipse at 50% 50%,rgba(170,255,120,.08),rgba(80,200,90,.3) 70%,rgba(20,60,20,.55))',
                warp: 'saturate(1.9) hue-rotate(45deg) blur(.8px)', sway: 'pot-sway', bits: 'fairies', smoke: '200,255,170',
                lines: ['The green fairy sends her regards.', 'Don’t look directly at the little lights. They’re shy.', 'Everything is green. Everything was always green.'],
                tinLines: ['Wormwood & Anise. There’s a tiny winged lady painted on the lid.', 'It smells like black licorice and bad decisions.'] },
    sailor:   { name: 'Sailor’s Comfort', tin: '#1e3a5e', lid: '#2f5a8a', ember: '#7cc8ff',
                tint: 'radial-gradient(ellipse at 50% 60%,rgba(120,200,255,.08),rgba(40,110,170,.32) 70%,rgba(10,30,60,.6))',
                warp: 'saturate(1.3) hue-rotate(-30deg) blur(.9px)', sway: 'pot-roll', bits: 'bubbles', smoke: '200,230,255',
                lines: ['Steady as she goes.', 'The floor is a deck now. Mind the swell.', 'Bought off a whaler in New Bedford. He didn’t say what was in it. He didn’t say much.'],
                tinLines: ['Sailor’s Comfort. A whale on the lid, looking worried.', 'Salt, tar, and rum. Mostly rum.'] },
    mandrake: { name: 'Mandrake Root', tin: '#5a3a22', lid: '#7a5030', ember: '#ff7050',
                tint: 'radial-gradient(ellipse at 50% 50%,rgba(255,120,80,.10),rgba(170,60,40,.3) 70%,rgba(50,15,10,.6))',
                warp: 'hue-rotate(160deg) saturate(1.4) blur(.8px)', sway: 'pot-wobble', bits: 'smoke', smoke: '255,200,180',
                lines: ['Did you hear it scream? No? Good.', 'The colours have gone the wrong way round. They’ll come back. Usually.', 'Pulled at midnight, by a dog, as is proper.'],
                tinLines: ['Mandrake Root. A little screaming face drawn on the label.', 'The tin is warm. And slightly damp. I wouldn’t.'] },
    ether:    { name: 'Ether Frolic', tin: '#cfd6dc', lid: '#e8eef2', ember: '#ffffff',
                tint: 'radial-gradient(ellipse at 50% 50%,rgba(255,255,255,.16),rgba(220,230,240,.32) 70%,rgba(150,160,175,.5))',
                warp: 'brightness(1.18) saturate(.6) blur(1.8px)', sway: 'pot-float-up', bits: 'sparkles', smoke: '255,255,255',
                lines: ['Massachusetts General, 1846. They called them ether frolics.', 'Light as a feather. Lighter. Where did the floor go?', 'Don’t tell the dentists.'],
                tinLines: ['Ether Frolic. Pale tin, and it rattles like it’s empty. It isn’t.', 'Sweet, cold, a little like a hospital corridor.'] }
  };
  // four more (16 Dec 2026, Marie: more mixes, and more than one tin on most days)
  BLENDS.chamomile = { name: 'Chamomile & Valerian', tin: '#b0882e', lid: '#d4aa48', ember: '#ffd27a',
    tint: 'radial-gradient(ellipse at 50% 55%,rgba(255,230,150,.12),rgba(200,160,70,.26) 70%,rgba(70,50,20,.5))',
    warp: 'sepia(.35) saturate(1.2) blur(1.2px)', sway: 'pot-drift-slow', bits: 'sparkles', smoke: '255,240,200',
    lines: ['Sleepy. So very sleepy. The cat approves.', 'Valerian. The cat will be up here in a minute; he can smell it through two floors.', 'Everything is warm and gold and slightly slower.'],
    tinLines: ['Chamomile & Valerian. “For the nerves, and for lodgers who will not go to bed.”', 'Apples, hay and old socks. That last one is the valerian.'] };
  BLENDS.graveyard = { name: 'Graveyard Dust', tin: '#5c5a56', lid: '#7a7872', ember: '#d8d4c8',
    tint: 'radial-gradient(ellipse at 50% 50%,rgba(220,220,210,.10),rgba(120,120,115,.34) 70%,rgba(30,30,30,.6))',
    warp: 'grayscale(.85) contrast(1.1) blur(1px)', sway: 'pot-drift-slow', bits: 'smoke', smoke: '215,215,205',
    lines: ['The colour has gone out of everything. It’s restful, isn’t it?', 'Granary, King’s Chapel, Copp’s Hill. A pinch from each. For luck.', 'Shh. Somebody’s walking over your grave. It’s only Atticus.'],
    tinLines: ['Graveyard Dust. Gathered by moonlight, from three Boston burying grounds, with permission. Mostly.', 'It smells like rain on old stone.'] };
  BLENDS.peppermint = { name: 'Peppermint & Camphor', tin: '#2e7a78', lid: '#58b0aa', ember: '#a8fff4',
    tint: 'radial-gradient(ellipse at 50% 50%,rgba(200,255,250,.14),rgba(90,200,200,.28) 70%,rgba(20,70,80,.55))',
    warp: 'saturate(1.3) hue-rotate(-60deg) brightness(1.08) blur(.6px)', sway: 'pot-float-up', bits: 'sparkles', smoke: '220,255,250',
    lines: ['Bracing! Your eyes are watering. That means it’s working.', 'Clears the head. Clears the room, too.', 'For the dissection of a very old specimen. You’ll thank me.'],
    tinLines: ['Peppermint & Camphor. “For the anatomy theatre, when the subject has been waiting a while.”', 'Cold enough to make your teeth ache.'] };
  BLENDS.rose = { name: 'Rose & Clove', tin: '#7a2a40', lid: '#a84a62', ember: '#ff8aa8',
    tint: 'radial-gradient(ellipse at 50% 50%,rgba(255,170,190,.14),rgba(190,70,110,.28) 70%,rgba(60,15,30,.55))',
    warp: 'saturate(1.5) hue-rotate(-20deg) blur(1.1px)', sway: 'pot-sway', bits: 'fairies', smoke: '255,200,215',
    lines: ['Everyone in the room is suddenly rather lovely. Even Mortimer.', 'A love philter, they called it. It isn’t. Probably.', 'Don’t look at the portrait. He’s blushing.'],
    tinLines: ['Rose & Clove. “A philter for the lovelorn,” in very curly handwriting.', 'Like a valentine that has been kept in a spice drawer.'] };
  var ORDER = ['special', 'mourning', 'chamomile', 'wormwood', 'graveyard', 'sailor', 'peppermint', 'mandrake', 'rose', 'ether'];
  function todaysBlends() {
    var q = /[?&]blends=([a-z,]+)/.exec(location.search);
    if (q) return q[1].split(',').filter(function (k) { return BLENDS[k]; });
    var n = day(), r = function (salt) { return Math.abs(Math.sin(n * 3.17 + salt * 11.3) * 43758.5453) % 1; };
    var count = r(1) < 0.15 ? 1 : (r(2) < 0.55 ? 2 : 3);           // two or three tins on most days
    var out = [], i = Math.floor(r(3) * ORDER.length);
    while (out.length < count) { out.push(ORDER[i % ORDER.length]); i += 1 + Math.floor(r(4 + out.length) * 2); }
    return out;
  }
  function tinSVG(b) {
    var words = b.name.split(' '), l1 = words.slice(0, Math.ceil(words.length / 2)).join(' '), l2 = words.slice(Math.ceil(words.length / 2)).join(' ');
    return '<svg viewBox="0 0 120 90" aria-hidden="true">' +
      '<rect x="6" y="20" width="108" height="62" rx="8" fill="' + b.tin + '" stroke="#18141a" stroke-width="3"/>' +
      '<rect x="2" y="12" width="116" height="20" rx="6" fill="' + b.lid + '" stroke="#18141a" stroke-width="3"/>' +
      '<rect x="16" y="40" width="88" height="34" rx="3" fill="#e8dcbc" stroke="#8a7650" stroke-width="1.5"/>' +
      '<text x="60" y="54" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="11" fill="#3a2414">' + l1 + '</text>' +
      '<text x="60" y="68" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="11" fill="#3a2414">' + l2 + '</text></svg>';
  }
  var packed = null;      // the blend in the pipe
  /* ---------- the drawer: add the pipe and tin on pipe days ---------- */
  new MutationObserver(function () {
    var items = document.querySelector('.soc-drawer .soc-items');
    if (!items || items._potions) return;
    items._potions = 1;
    if (!pipeDay()) return;
    function put(cls, label, x, y, w, inner, fn) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'soc-item ' + cls; b.setAttribute('aria-label', label); b.innerHTML = inner;
      b.style.left = (x / 824 * 100) + '%'; b.style.top = (y / 520 * 100) + '%'; b.style.width = (w / 824 * 100) + '%';
      b.addEventListener('click', function (ev) { ev.stopPropagation(); fn(b, ev); }); items.appendChild(b); return b;
    }
    var list = todaysBlends(); if (!packed || list.indexOf(packed) < 0) packed = list[0];
    var pipe = put('pot-pipe', 'Petunia’s pipe. Tap to take a puff.', 40, 255, 300, PIPE + '<span class="pot-ember"></span>', function () {
      if (html.classList.contains('pec-hazy')) { say('Steady now. One at a time.'); return; }
      var d = document.querySelector('.soc-drawer'); if (d && d._close) d._close();
      setTimeout(function () { haze(packed); }, 350);
    });
    function ember() { pipe.style.setProperty('--ember', BLENDS[packed].ember); pipe.classList.remove('packed'); void pipe.offsetWidth; pipe.classList.add('packed'); pipe.setAttribute('aria-label', 'Petunia’s pipe, packed with ' + BLENDS[packed].name + '. Tap to take a puff.'); }
    ember(); pipe.style.zIndex = 12;      // always on top of the envelopes (16 Dec, Marie: it was hidden under them)
    try { if (!sessionStorage.getItem('pec-pipe-hint')) { sessionStorage.setItem('pec-pipe-hint', '1'); setTimeout(function () { say('Her pipe. Tap one of the tins to fill it, then tap the pipe to take a puff.'); }, 900); } } catch (e) {}
    list.forEach(function (k, i) {
      var b = BLENDS[k];
      var at = [[335, 270], [470, 120], [345, 120]][i]; var t = put('pot-tin', 'A tin of ' + b.name + '. Tap to pack the pipe with it.', at[0], at[1], 130, tinSVG(b), function (el) {
        el.classList.remove('wiggle'); void el.offsetWidth; el.classList.add('wiggle');
        if (packed !== k) { packed = k; ember(); say('You pack the pipe with ' + b.name + '. ' + b.tinLines[0]); }
        else say(b.tinLines[1]);
      });
      t.style.zIndex = 5 + i;
    });
  }).observe(document.body, { childList: true, subtree: true });

  /* ---------- the haze ---------- */
  var css = document.createElement('style'); css.id = 'pot-css';
  css.textContent =
    '.soc-item.pot-pipe,.soc-item.pot-tin{background:none;border:0;padding:0;cursor:pointer;filter:drop-shadow(2px 5px 4px rgba(0,0,0,.55))}' +
    '.soc-item.pot-pipe svg,.soc-item.pot-tin svg{display:block;width:100%;height:auto}' +
    '.soc-item.pot-pipe{transform:rotate(-8deg);position:absolute}.soc-item.pot-tin{transform:rotate(6deg)}' +
    '.pot-ember{position:absolute;left:59%;top:15%;width:20%;height:13%;border-radius:50%;background:radial-gradient(#fff6d0 0,var(--ember,#ffb060) 35%,rgba(160,40,10,.9) 62%,transparent 72%);box-shadow:0 0 14px 4px var(--ember,#ffb060);opacity:.8;animation:pot-ember 2.4s ease-in-out infinite;pointer-events:none}' +
    '@keyframes pot-ember{50%{opacity:1;transform:scale(1.12)}}' +
    '.soc-item.pot-pipe.packed .pot-ember{animation:pot-flare .9s ease-out}@keyframes pot-flare{0%{transform:scale(1);opacity:.8}30%{transform:scale(1.8);opacity:1}100%{transform:scale(1);opacity:.8}}' +
    'html.calm .pot-ember{animation:none!important}' +
    '.soc-item.pot-tin.wiggle{animation:pot-wiggle .5s ease-in-out}@keyframes pot-wiggle{30%{transform:rotate(-2deg)}60%{transform:rotate(10deg)}}' +
    '.pot-haze{position:fixed;inset:0;z-index:9800;pointer-events:none;opacity:0;transition:opacity 2.5s ease}' +
    '.pot-haze.on{opacity:1}' +
    '.pot-haze .pot-warp{position:absolute;inset:0}' +
    '.pot-haze .pot-tint{position:absolute;inset:0;mix-blend-mode:soft-light;animation:pot-breathe 5s ease-in-out infinite}' +
    '.pot-haze .pot-vig{position:absolute;inset:-10%;box-shadow:inset 0 0 120px 60px rgba(20,30,10,.55);animation:pot-breathe 4s ease-in-out infinite reverse}' +
    '@keyframes pot-breathe{50%{opacity:.55}}' +
    '.pot-wisp{position:absolute;bottom:-30%;width:60vmax;height:40vmax;border-radius:50%;background:radial-gradient(closest-side,rgba(var(--smoke),.42),rgba(var(--smoke),0));filter:blur(14px);animation:pot-drift 13s ease-out forwards}' +
    '.pot-bit{position:absolute;bottom:-5%;border-radius:50%;animation:pot-rise var(--d,9s) ease-in var(--dl,0s) infinite}' +
    '.pot-bit.fairies{width:9px;height:9px;background:radial-gradient(#f4ffd0,#9cff60 45%,transparent 70%);box-shadow:0 0 12px 4px rgba(150,255,100,.55)}' +
    '.pot-bit.sparkles{width:6px;height:6px;background:#fff;box-shadow:0 0 10px 3px rgba(255,255,255,.8)}' +
    '.pot-bit.bubbles{width:16px;height:16px;border:2px solid rgba(220,240,255,.75);background:radial-gradient(circle at 35% 35%,rgba(255,255,255,.6),transparent 40%)}' +
    '@keyframes pot-rise{0%{transform:translate(0,0);opacity:0}10%{opacity:1}50%{transform:translate(var(--wx,20px),-55vh)}90%{opacity:.9}100%{transform:translate(0,-110vh);opacity:0}}' +
    '@keyframes pot-drift-slow{0%,100%{transform:scale(1)}50%{transform:scale(1.04) rotate(-.6deg)}}' +
    '@keyframes pot-roll{0%,100%{transform:rotate(0) translateY(0)}25%{transform:rotate(-3deg) translateY(1%)}75%{transform:rotate(3deg) translateY(-1%)}}' +
    '@keyframes pot-wobble{0%,100%{transform:skewX(0) scale(1)}25%{transform:skewX(2.5deg) scale(1.02,.98)}50%{transform:skewX(0) scale(.98,1.03)}75%{transform:skewX(-2.5deg) scale(1.02,.98)}}' +
    '@keyframes pot-float-up{0%,100%{transform:translateY(0) scale(1)}50%{transform:translateY(-2.5%) scale(1.03)}}' +
    '@keyframes pot-drift{0%{transform:translate(0,0) scale(.4);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),-120vh) scale(1.4) rotate(40deg);opacity:0}}' +
    'html.pec-hazy .house .h-world{animation:var(--sway,pot-sway) 5.5s ease-in-out infinite}' +
    'html.pec-hazy body:not(.in-house) .study{animation:var(--sway,pot-sway2) 5.5s ease-in-out infinite}' +
    '@keyframes pot-sway{0%,100%{transform:rotate(0) scale(1)}25%{transform:rotate(-1.1deg) scale(1.025)}75%{transform:rotate(1.1deg) scale(1.03)}}' +
    '@keyframes pot-sway2{0%,100%{transform:none}25%{transform:rotate(-.6deg)}75%{transform:rotate(.6deg)}}' +
    /* odd little things while it lasts */
    'html.pec-hazy .study .st-organ{animation:pot-float 4s ease-in-out infinite}@keyframes pot-float{50%{transform:translateY(-10%) rotate(14deg)}}' +
    'html.pec-hazy .study .st-cat{animation:pot-tilt 3.5s ease-in-out infinite;transform-origin:50% 100%}@keyframes pot-tilt{50%{transform:rotate(-7deg) scale(1.04)}}' +
    'html.pec-hazy .study .st-flask-glow{animation-duration:1.2s}' +
    /* calm motion: colour wash and smoke only, nothing moves */
    'html.calm.pec-hazy .house .h-world,html.calm.pec-hazy .study,html.calm.pec-hazy .study *{animation:none!important}' +
    'html.calm .pot-haze .pot-warp{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}' +
    'html.calm .pot-haze .pot-tint,html.calm .pot-haze .pot-vig{animation:none}html.calm .pot-wisp{animation:none;opacity:.5;transform:none;bottom:0}html.calm .pot-bit{display:none}' +
    '@media (prefers-reduced-motion: reduce){html.pec-hazy .house .h-world,html.pec-hazy .study,html.pec-hazy .study *{animation:none!important}.pot-wisp{animation:none!important;opacity:.5;bottom:0}.pot-bit{display:none}.pot-haze .pot-warp{-webkit-backdrop-filter:none!important;backdrop-filter:none!important}}';
  document.head.appendChild(css);

  var hazeT = 0;
  function haze(id) {
    if (html.classList.contains('pec-hazy')) return;
    var b = BLENDS[id] || BLENDS.special, still = calm();
    var ov = document.createElement('div'); ov.className = 'pot-haze'; ov.setAttribute('aria-hidden', 'true');
    ov.style.setProperty('--smoke', b.smoke);
    ov.innerHTML = '<div class="pot-warp"></div><div class="pot-tint"></div><div class="pot-vig"></div>';
    var warp = ov.querySelector('.pot-warp'); warp.style.webkitBackdropFilter = b.warp; warp.style.backdropFilter = b.warp;
    ov.querySelector('.pot-tint').style.background = b.tint;
    for (var i = 0; i < 5; i++) {
      var w = document.createElement('span'); w.className = 'pot-wisp';
      w.style.left = (10 + i * 17 - 20) + '%'; w.style.setProperty('--dx', ((i % 2 ? 1 : -1) * (10 + i * 6)) + 'vw');
      w.style.animationDelay = (i * 1.6) + 's'; ov.appendChild(w);
    }
    if (b.bits !== 'smoke') for (var j = 0; j < 14; j++) {
      var p = document.createElement('span'); p.className = 'pot-bit ' + b.bits;
      p.style.left = (Math.random() * 96) + '%'; p.style.setProperty('--d', (6 + Math.random() * 6) + 's'); p.style.setProperty('--dl', (Math.random() * 5) + 's');
      p.style.setProperty('--wx', (Math.random() * 60 - 30) + 'px'); ov.appendChild(p);
    }
    document.body.appendChild(ov);
    html.style.setProperty('--sway', b.sway);
    html.classList.add('pec-hazy');
    setTimeout(function () { ov.classList.add('on'); }, 30);
    say(b.lines[Math.floor(Math.random() * b.lines.length)]);
    clearTimeout(hazeT);
    hazeT = setTimeout(function () {
      ov.classList.remove('on');
      setTimeout(function () { html.classList.remove('pec-hazy'); html.style.removeProperty('--sway'); ov.remove(); }, 2600);
      setTimeout(function () { say(line(['…Where was I?', 'Right. Back to work.', 'That’s quite enough of that until Thursday.'])); }, 2800);
    }, still ? 9000 : 15000);
  }
  window.PeculiariumHaze = haze;
})();

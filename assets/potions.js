/* Petunia's potions and vices (index.html, after society.js).
   - Some days her pipe and a tin of her "special herbal blend" turn up in the desk drawer of the walk-in study.
     Tap the pipe to take a puff: the room goes hazy for a while (window.PeculiariumHaze()).
   - Preview: ?pipe=1 puts the pipe in the drawer every day.
   The glowing flask on the desk lives in scene.js (slot B, 'flask'). */
(function () {
  var html = document.documentElement;
  function calm() { return html.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function day() { var s = window.PeculiariumScene; return s && s.T ? s.T.dayNum : Math.floor(Date.now() / 864e5); }
  function pipeDay() {
    if (/[?&]pipe=1/.test(location.search)) return true;
    var h = Math.abs(Math.sin(day() * 7.31 + 3.7) * 43758.5453) % 1;
    return h < 0.34;                                   // about one day in three
  }
  function say(t) { var h = window.PeculiariumHouse && window.PeculiariumHouse.ui; if (h) h.say(t); }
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
  var TIN = '<svg viewBox="0 0 120 90" aria-hidden="true">' +
    '<rect x="6" y="20" width="108" height="62" rx="8" fill="#3c5a44" stroke="#18241a" stroke-width="3"/>' +
    '<rect x="2" y="12" width="116" height="20" rx="6" fill="#4a6e52" stroke="#18241a" stroke-width="3"/>' +
    '<rect x="16" y="40" width="88" height="34" rx="3" fill="#e8dcbc" stroke="#8a7650" stroke-width="1.5"/>' +
    '<text x="60" y="54" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="11" fill="#3a2414">Special</text>' +
    '<text x="60" y="68" text-anchor="middle" font-family="Georgia, serif" font-style="italic" font-size="11" fill="#3a2414">Herbal Blend</text></svg>';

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
    put('pot-tin', 'A tin labelled Special Herbal Blend', 330, 262, 135, TIN, function (b) {
      b.classList.remove('wiggle'); void b.offsetWidth; b.classList.add('wiggle');
      say(line(['“Special Herbal Blend.” In Petunia’s handwriting. The “special” is underlined twice.',
                'It smells of cloves, hay and a library on fire.',
                'Prescribed by herself, for herself.']));
    });
    put('pot-pipe', 'Petunia’s pipe. Tap to take a puff.', 40, 255, 300, PIPE + '<span class="pot-ember"></span>', function (b) {
      if (html.classList.contains('pec-hazy')) { say('Steady now. One at a time.'); return; }
      var d = document.querySelector('.soc-drawer'); if (d && d._close) d._close();
      setTimeout(haze, 350);
    });
  }).observe(document.body, { childList: true, subtree: true });

  /* ---------- the haze ---------- */
  var css = document.createElement('style'); css.id = 'pot-css';
  css.textContent =
    '.soc-item.pot-pipe,.soc-item.pot-tin{background:none;border:0;padding:0;cursor:pointer;filter:drop-shadow(2px 5px 4px rgba(0,0,0,.55))}' +
    '.soc-item.pot-pipe svg,.soc-item.pot-tin svg{display:block;width:100%;height:auto}' +
    '.soc-item.pot-pipe{transform:rotate(-8deg);position:absolute}.soc-item.pot-tin{transform:rotate(6deg)}' +
    '.pot-ember{position:absolute;left:62%;top:17%;width:14%;height:9%;border-radius:50%;background:radial-gradient(#ffb060,#c03a10 60%,transparent 70%);opacity:.0;animation:pot-ember 3s ease-in-out infinite}' +
    '@keyframes pot-ember{50%{opacity:.55}}' +
    '.soc-item.pot-tin.wiggle{animation:pot-wiggle .5s ease-in-out}@keyframes pot-wiggle{30%{transform:rotate(-2deg)}60%{transform:rotate(10deg)}}' +
    '.pot-haze{position:fixed;inset:0;z-index:9800;pointer-events:none;opacity:0;transition:opacity 2.5s ease}' +
    '.pot-haze.on{opacity:1}' +
    '.pot-haze .pot-warp{position:absolute;inset:0;-webkit-backdrop-filter:saturate(1.6) hue-rotate(28deg) blur(1.4px);backdrop-filter:saturate(1.6) hue-rotate(28deg) blur(1.4px)}' +
    '.pot-haze .pot-tint{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%,rgba(255,220,120,.10),rgba(90,160,70,.28) 70%,rgba(40,70,30,.5));mix-blend-mode:soft-light;animation:pot-breathe 5s ease-in-out infinite}' +
    '.pot-haze .pot-vig{position:absolute;inset:-10%;box-shadow:inset 0 0 120px 60px rgba(20,30,10,.55);animation:pot-breathe 4s ease-in-out infinite reverse}' +
    '@keyframes pot-breathe{50%{opacity:.55}}' +
    '.pot-wisp{position:absolute;bottom:-30%;width:60vmax;height:40vmax;border-radius:50%;background:radial-gradient(closest-side,rgba(235,232,220,.42),rgba(235,232,220,0));filter:blur(14px);animation:pot-drift 13s ease-out forwards}' +
    '@keyframes pot-drift{0%{transform:translate(0,0) scale(.4);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),-120vh) scale(1.4) rotate(40deg);opacity:0}}' +
    'html.pec-hazy .house .h-world{animation:pot-sway 5.5s ease-in-out infinite}' +
    'html.pec-hazy body:not(.in-house) .study{animation:pot-sway2 5.5s ease-in-out infinite}' +
    '@keyframes pot-sway{0%,100%{transform:rotate(0) scale(1)}25%{transform:rotate(-1.1deg) scale(1.025)}75%{transform:rotate(1.1deg) scale(1.03)}}' +
    '@keyframes pot-sway2{0%,100%{transform:none}25%{transform:rotate(-.6deg)}75%{transform:rotate(.6deg)}}' +
    /* odd little things while it lasts */
    'html.pec-hazy .study .st-organ{animation:pot-float 4s ease-in-out infinite}@keyframes pot-float{50%{transform:translateY(-10%) rotate(14deg)}}' +
    'html.pec-hazy .study .st-cat{animation:pot-tilt 3.5s ease-in-out infinite;transform-origin:50% 100%}@keyframes pot-tilt{50%{transform:rotate(-7deg) scale(1.04)}}' +
    'html.pec-hazy .study .st-flask-glow{animation-duration:1.2s}' +
    /* calm motion: colour wash and smoke only, nothing moves */
    'html.calm.pec-hazy .house .h-world,html.calm.pec-hazy .study,html.calm.pec-hazy .study *{animation:none!important}' +
    'html.calm .pot-haze .pot-warp{-webkit-backdrop-filter:saturate(1.4) hue-rotate(20deg);backdrop-filter:saturate(1.4) hue-rotate(20deg)}' +
    'html.calm .pot-haze .pot-tint,html.calm .pot-haze .pot-vig{animation:none}html.calm .pot-wisp{animation:none;opacity:.5;transform:none;bottom:0}' +
    '@media (prefers-reduced-motion: reduce){html.pec-hazy .house .h-world,html.pec-hazy .study,html.pec-hazy .study *{animation:none!important}.pot-wisp{animation:none!important;opacity:.5;bottom:0}.pot-haze .pot-warp{backdrop-filter:saturate(1.4) hue-rotate(20deg)}}';
  document.head.appendChild(css);

  var hazeT = 0;
  function haze() {
    if (html.classList.contains('pec-hazy')) return;
    var still = calm();
    var ov = document.createElement('div'); ov.className = 'pot-haze'; ov.setAttribute('aria-hidden', 'true');
    ov.innerHTML = '<div class="pot-warp"></div><div class="pot-tint"></div><div class="pot-vig"></div>';
    for (var i = 0; i < 5; i++) {
      var w = document.createElement('span'); w.className = 'pot-wisp';
      w.style.left = (10 + i * 17 - 20) + '%'; w.style.setProperty('--dx', ((i % 2 ? 1 : -1) * (10 + i * 6)) + 'vw');
      w.style.animationDelay = (i * 1.6) + 's'; ov.appendChild(w);
    }
    document.body.appendChild(ov);
    html.classList.add('pec-hazy');
    setTimeout(function () { ov.classList.add('on'); }, 30);
    say(line(['Medicinal. Strictly medicinal.', 'Breathe out, dear. Slowly. There.', 'Grandmother’s recipe. Grandmother was asked to leave several cities.',
              'The wallpaper is breathing. It does that. Ignore it.']));
    var last = still ? 9000 : 15000;
    clearTimeout(hazeT);
    hazeT = setTimeout(function () {
      ov.classList.remove('on');
      setTimeout(function () { html.classList.remove('pec-hazy'); ov.remove(); }, 2600);
      setTimeout(function () { say(line(['…Where was I?', 'Right. Back to work.', 'That’s quite enough of that until Thursday.'])); }, 2800);
    }, last);
  }
  window.PeculiariumHaze = haze;
})();

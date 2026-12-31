/* One bar, the same in every room (Marie, 27 Dec 2026: "a singular bar with everything on the same bar no matter what room they're in without
   changing"). Eight buttons, always these, always in this order, in the house and on the 3D pages:
     Out · Notebook · Keys · Closer · Straighten · Farther · Full screen · More
   and, at the two ends of the room's name, Turn left and Turn right (31 Dec): the picture rooms had floating arrows and the 3D rooms had none.
   - It does nothing itself: each button presses the control that already did the job, wherever it lives (JOBS). The old controls are still
     there, only not shown (HIDE), so nothing that listens to them had to change. More holds whatever belongs to one room alone.
   - A new 3D page needs only this script's tag, after its other scripts, and a way out it can find (a[data-out], .r3-out, .ch-out, #back).
   - One set of keys, the same everywhere: left and right turn, + and - come closer and stand back, 0 straightens up, Escape shuts whatever is
     open and, with nothing open, goes Out. (Up and down look up and down in a picture room, and walk in a 3D one, where there is somewhere to walk.)
   - A 3D page that answers the left and right arrow keys gets the two turning buttons: put data-turns on its <html>. The house (__pb) needs nothing.
   Load it in the house with data-house. Not for the sandbox and night shift rooms. */
(function () {
  'use strict';
  var d = document, house = d.currentScript && d.currentScript.hasAttribute('data-house'), root = /\/lab\//.test(location.pathname) ? '../' : '';
  if (d.documentElement.classList.contains('embed')) return;
  function $(s) { return d.querySelector(s); }
  function press(s) { var b = typeof s === 'string' ? $(s) : s; if (b) { b.click(); return true; } return false; }
  function mine() { try { return localStorage.getItem('pec-curator') === '1'; } catch (e) { return false; } }
  function inRoom() { return $('.house .soc-gbar'); }
  function track(key, n) { var t = $('.stepb-t'); if (!t) return false; for (var i = 0; i < n; i++) t.dispatchEvent(new KeyboardEvent('keydown', { key: key, bubbles: false })); return true; }
  function wheel(dy) { var c = $('canvas'); if (c) c.dispatchEvent(new WheelEvent('wheel', { deltaY: dy, bubbles: true, cancelable: true })); }
  function zoom(f) { var H = window.PeculiariumHouse; if (H && H.zoomBy) H.zoomBy(f); }
  var JOBS = {
    out: function () { if (house) { var g = inRoom(); if (!(g && press(g.querySelector('.rm-study, .soc-g-out')))) press('.house .h-out'); } else if (window.__pb && window.__pb.leave) window.__pb.leave(); else { var a = $('a[data-out], .r3-out, .ch-out, #back'); if (a) location.href = a.href; } },
    notebook: function () { press('.nb-btn'); },
    keys: function () {
      if (mine()) { if (house && window.PeculiariumRooms && window.PeculiariumRooms.keys) window.PeculiariumRooms.keys(); else if (window.__pb && window.__pb.keys) window.__pb.keys(); else location.href = root + 'index.html?room=study&keys=1'; return; }
      if (window.PeculiariumNotebook) window.PeculiariumNotebook.open('keys');
    },
    closer: function () { if (house) zoom(1.25); else if (!press('#pb-fwd:not(:disabled)')) track('ArrowUp', 2) || wheel(-200); },
    straighten: function () { if (house) press('.house .h-unzoom'); else press('.stepb button') || press('[data-straighten]'); },
    farther: function () { if (house) zoom(.8); else if (!press('#pb-back:not(:disabled)')) track('ArrowDown', 2) || wheel(200); },
    full: function () { press('.pec-full'); },
    more: function () { sheet(); },
    left: function () { turn('l'); }, right: function () { turn('r'); }
  };
  /* a quarter turn. In the house the old arrows do it; on a 3D page it is the page's own arrow key, pressed as often as it takes */
  var turning = 0;
  function turn(way) {
    if (house) { press('.house .h-turn-' + way); return; }
    var n = 13, still = d.documentElement.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches), key = way === 'l' ? 'ArrowLeft' : 'ArrowRight';
    function one() { d.body.dispatchEvent(new KeyboardEvent('keydown', { key: key, bubbles: true, cancelable: true })); }
    clearInterval(turning); if (still) { while (n--) one(); return; }
    turning = setInterval(function () { one(); if (!--n) clearInterval(turning); }, 32);
  }
  function turns() { return house || (!$('#pb-flat') && (window.__pb || d.documentElement.hasAttribute('data-turns'))); }
  var P = {   // drawn with one pen, 24 by 24
    out: 'M14 4h5v16h-5M10 8l-4 4 4 4M6 12h9', notebook: 'M6 4h12v16H6zM9 4v16M12 8h4', keys: 'M7.500 7.500a4.500 4.500 0 1 0 .1 0M12 12h9.500v4M17.500 12v3.500',
    closer: 'M10.500 4a6.500 6.500 0 1 0 .1 0M15.500 15.500L20 20M10.500 7.500v6M7.500 10.500h6', farther: 'M10.500 4a6.500 6.500 0 1 0 .1 0M15.500 15.500L20 20M7.500 10.500h6',
    straighten: 'M3 12h4M17 12h4M12 9a3 3 0 1 0 .1 0M12 3v3M12 18v3', left: 'M21 9.500c0 3.600-4 6.500-9 6.500-3.600 0-6.700-1.500-8.200-3.700M3 17v-5.200h5.200', right: 'M3 9.500c0 3.600 4 6.500 9 6.500 3.600 0 6.700-1.500 8.200-3.700M21 17v-5.200h-5.200',
    full: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5', more: 'M5 7h14M5 12h14M5 17h14'
  };
  var BUTTONS = [['out', 'Out', 'Out: back to the house, or out of the study'], ['notebook', 'Notebook', 'Your notebook'], ['keys', 'Keys', 'Keys'], ['closer', 'Closer', 'Closer'],
    ['straighten', 'Straight', 'Straighten up: stand as you came in'], ['farther', 'Farther', 'Farther back'], ['full', 'Full', 'Full screen'], ['more', 'More', 'More: settings, and what belongs to this room']];
  var HIDE = house ? ['.h-out', '.h-hush', '.h-unzoom', '.h-turn', '.soc-gbar', '.pec-full'].map(function (s) { return '.house ' + s; }).join(',') + ',body.in-house .nb-btn'
    : '.nb-btn,.pec-full,.stepb,.steps,.r3-bar,.r3-out,.ch-bar,.ch-out,body>.bar,.pb-bar,.p3-bar';
  var css = d.createElement('style');
  css.textContent = HIDE + '{display:none!important}' +
    '.pbar{position:fixed;left:0;right:0;bottom:0;z-index:36;box-sizing:border-box;padding:0 max(2px,env(safe-area-inset-right)) max(4px,env(safe-area-inset-bottom)) max(2px,env(safe-area-inset-left));background:linear-gradient(rgba(24,15,11,.86),rgba(18,11,8,.97));border-top:1px solid #8a6a3a;color:#f0e2c0;font-family:"IM Fell English",Georgia,serif}' +
    '.house .pbar{position:absolute;opacity:0;transition:opacity .5s}.house.lit .pbar{opacity:1}' +
    '.pbar-n{margin:0;padding:4px 10px 0;text-align:center;font:italic 15px/1.2 "IM Fell English",Georgia,serif;color:#f0e2c0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.pbar-t{position:absolute;bottom:calc(100% - 26px);width:64px;height:46px;padding:0;border:1px solid #8a6a3a;border-bottom:0;background:linear-gradient(rgba(40,26,18,.9),rgba(24,15,11,.9));color:inherit;cursor:pointer;display:grid;place-items:center}.pbar-t[hidden]{display:none}' +
    '.pbar-t[data-b="left"]{left:0;border-left:0;border-radius:0 12px 0 0}.pbar-t[data-b="right"]{right:0;border-right:0;border-radius:12px 0 0 0}.pbar-t svg{width:26px;height:26px;fill:none;stroke:#e0b868;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.pbar-t:active{background:#5a3f22}.pbar-t+.pbar-t+.pbar-n{padding-left:70px;padding-right:70px}' +
    '.pbar-b{display:flex;justify-content:center;max-width:760px;margin:0 auto}.pbar-b button{flex:1 1 0;min-width:0;min-height:50px;padding:3px 0 2px;border:0;border-radius:6px;background:none;color:inherit;font:12px/1.1 Georgia,serif;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px}' +
    '.pbar-b svg{width:22px;height:22px;fill:none;stroke:#e0b868;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}.pbar-b button:active,.pbar-b button[aria-expanded="true"]{background:rgba(224,184,104,.18)}.pbar button:focus-visible{outline:2px dashed #e0b868;outline-offset:-3px}' +
    '.pbar-s{max-width:420px;margin:0 auto;padding:8px 12px;display:flex;flex-wrap:wrap;gap:8px;justify-content:center}.pbar-s[hidden]{display:none}.pbar-s button{min-height:44px;padding:0 14px;border:1px solid #8a6a3a;border-radius:6px;background:#2a1820;color:#f0e2c0;font:16px Georgia,serif;cursor:pointer}.pbar-s button[aria-pressed="true"]{background:#8a6a3a;color:#1a0f10}' +
    '.house .h-note{bottom:calc(106px + env(safe-area-inset-bottom))!important}.house .kh-inhouse{top:12px!important}' +
    'body>.say,#r3-say,#ch-say,#p3-say{bottom:calc(106px + env(safe-area-inset-bottom))!important}#pb-num,#p3-num{bottom:calc(106px + env(safe-area-inset-bottom))!important}body>.panel{bottom:92px!important}#ch-card{bottom:calc(106px + env(safe-area-inset-bottom))!important}';
  d.head.appendChild(css);
  var box = d.createElement('nav'); box.className = 'pbar'; box.setAttribute('aria-label', 'The house bar');
  function icon(k) { return '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + P[k] + '"/></svg>'; }
  box.innerHTML = '<button type="button" class="pbar-t" data-b="left" aria-label="Turn left" hidden>' + icon('left') + '</button><button type="button" class="pbar-t" data-b="right" aria-label="Turn right" hidden>' + icon('right') + '</button><p class="pbar-n" aria-live="polite"></p><div class="pbar-s" hidden></div><div class="pbar-b">' + BUTTONS.map(function (b) { return '<button type="button" data-b="' + b[0] + '" aria-label="' + b[2] + '"' + (b[0] === 'more' ? ' aria-expanded="false"' : '') + '>' + icon(b[0]) + '<span>' + b[1] + '</span></button>'; }).join('') + '</div>';
  var name = box.querySelector('.pbar-n'), extra = box.querySelector('.pbar-s'), moreBtn = box.querySelector('[data-b="more"]');
  // what belongs to one room alone: its own old buttons, less the ones the bar already has
  function extras() {
    var had = '.rm-study,.soc-g-out,.rm-keys,.soc-g-keys,#keys,[data-out],#back,.nb-btn,.pec-full,#pb-fwd,#pb-back';
    var from = house ? '.house .h-gear, .house .h-hush:not(.h-gear), .house .soc-gbar button' : '.r3-bar button, .ch-bar button, body > .bar button, .steps button, .pb-bar button, .p3-bar button, .p3-bar a, .pb-bar a';
    return [].filter.call(d.querySelectorAll(from), function (b) { return !b.matches(had) && !b.hidden && b.style.display !== 'none' && !/keys=1/.test(b.getAttribute('href') || ''); });
  }
  function fold() { extra.hidden = true; moreBtn.setAttribute('aria-expanded', 'false'); }
  function sheet() {
    if (!extra.hidden) return fold();
    extra.innerHTML = '';
    extras().forEach(function (b) {
      var n = d.createElement('button'); n.type = 'button'; n.textContent = b.textContent.replace(/^[^A-Za-z]+/, '').trim(); if (b.disabled) n.disabled = true;
      if (b.hasAttribute('aria-pressed') && !b.classList.contains('h-hush')) n.setAttribute('aria-pressed', b.getAttribute('aria-pressed'));
      n.addEventListener('click', function () { b.click(); var stays = b.hasAttribute('aria-pressed'); fold(); if (stays) { sheet(); } });
      extra.appendChild(n);
    });
    if (!extra.children.length) extra.innerHTML = '<span>Nothing more in here.</span>';
    extra.hidden = false; moreBtn.setAttribute('aria-expanded', 'true');
  }
  function title() {
    var t; if (house) { var pl = $('.house .soc-gbar .soc-r-plate'); t = pl ? pl.textContent : 'Petunia’s study'; } else { var h = $('.r3-bar .t, .ch-bar .t, body > .bar h1, .pb-bar .t, .p3-bar .t'); t = h ? h.textContent.split(' · ')[0] : d.title.split(/ [·|] /)[0]; }
    if (name.textContent !== t) { name.textContent = t; fold(); }
    var tn = !turns(); box.querySelectorAll('.pbar-t').forEach(function (b) { if (b.hidden !== tn) b.hidden = tn; });
    var f = box.querySelector('[data-b="full"]'), pf = $('.pec-full'); f.style.display = pf ? '' : 'none'; if (pf) f.setAttribute('aria-label', pf.getAttribute('aria-label') || 'Full screen');
  }
  ['pointerdown', 'wheel', 'touchstart'].forEach(function (ev) { box.addEventListener(ev, function (e) { e.stopPropagation(); }, { passive: true }); });
  box.addEventListener('click', function (e) { var b = e.target.closest('[data-b]'); e.stopPropagation(); if (!b) return; var w = b.getAttribute('data-b'); if (w !== 'more') fold(); JOBS[w](); });
  box.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !extra.hidden) { e.stopPropagation(); fold(); moreBtn.focus(); } });
  /* Escape and the closer/farther keys on the 3D pages (house.js has the same ones for the picture rooms). OPEN: what a page may have open, and what shuts it */
  var OPEN = [['#ch-card:not([hidden])', '#ch-card .ch-x'], ['#ch-find:not([hidden])', '#ch-search'], ['#th-card.on', '#th-close'], ['#pb-lampsbox.on', '#pb-lampsbtn'], ['#pb-notebox.on', '#pb-notex']];
  if (!house) d.addEventListener('keydown', function (e) {
    var typing = e.target.closest && e.target.closest('input,select,textarea'), k = e.key; if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    if (k === 'Escape') {
      if (!extra.hidden) { fold(); moreBtn.focus(); return; }
      for (var i = 0; i < OPEN.length; i++) if ($(OPEN[i][0])) { press(OPEN[i][1]); return; }
      if ([].some.call(d.querySelectorAll('[role="dialog"]'), function (x) { return x.offsetWidth && getComputedStyle(x).visibility !== 'hidden' && getComputedStyle(x).pointerEvents !== 'none'; })) return;   // a card that shuts itself
      e.preventDefault(); JOBS.out(); return;
    }
    if (typing) return;
    var w = { '+': 'closer', '=': 'closer', '-': 'farther', '0': 'straighten' }[k]; if (w) { e.preventDefault(); JOBS[w](); }
  });
  (function into() {
    var at = house ? $('.house') : d.body; if (!at) { setTimeout(into, 300); return; }
    at.appendChild(box); title(); setInterval(title, 500);
  })();
})();

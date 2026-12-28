/* Full screen, in the house and the 3D rooms (Marie, 27 Dec 2026). A small button that hides the phone's own bars, and again to bring them back.
   - Not on iPhones: Safari there has no full screen for a page, so the button isn't shown.
   - A browser ends full screen whenever a new page opens, and the 3D rooms are pages of their own. So if you were in full screen, the next
     room goes back to it at your first tap (sessionStorage pec-full; forgotten when you turn it off or close the tab).
   Load it with a plain script tag. data-at places the button, as CSS. On the front page it shows only once you're in the house. */
(function () {
  'use strict';
  var d = document, root = d.documentElement, me = d.currentScript, house = !!(me && me.hasAttribute('data-house'));
  var ask = root.requestFullscreen || root.webkitRequestFullscreen, quit = d.exitFullscreen || d.webkitExitFullscreen;
  if (!ask || !(d.fullscreenEnabled || d.webkitFullscreenEnabled) || window.top !== window) return;
  function is() { return !!(d.fullscreenElement || d.webkitFullscreenElement); }
  function keep(v) { try { if (v) sessionStorage.setItem('pec-full', '1'); else sessionStorage.removeItem('pec-full'); } catch (e) {} }
  function kept() { try { return sessionStorage.getItem('pec-full') === '1'; } catch (e) { return false; } }
  function quiet(p) { if (p && p.catch) p.catch(function () {}); }
  function go() { quiet(ask.call(root, { navigationUI: 'hide' })); }
  function stop() { keep(false); if (is()) quiet(quit.call(d)); }
  var css = d.createElement('style');
  css.textContent = '.pec-full{position:fixed;z-index:6;' + (me && me.getAttribute('data-at') || 'right:12px;top:64px') + ';width:44px;height:44px;min-height:44px;padding:0;border-radius:50%;border:1px solid #8a6a3a;background:rgba(17,22,20,.92);color:#e9dcc4;cursor:pointer;display:grid;place-items:center}' +
    '.pec-full svg{width:20px;height:20px}.pec-full:focus-visible{outline:2px dashed #c9a063;outline-offset:2px}.pec-full[hidden]{display:none}' + (house ? '.pec-full{display:none}.house .pec-full{position:absolute;display:grid;z-index:31}' : '');
  d.head.appendChild(css);
  var b = d.createElement('button'); b.type = 'button'; b.className = 'pec-full';
  function draw() {
    var on = is(); b.setAttribute('aria-label', on ? 'Leave full screen' : 'Full screen'); b.title = on ? 'Leave full screen' : 'Full screen';
    b.innerHTML = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="' + (on ? 'M7 2v5H2M13 2v5h5M7 18v-5H2M13 18v-5h5' : 'M2 7V2h5M18 7V2h-5M2 13v5h5M18 13v5h-5') + '"/></svg>';
  }
  b.addEventListener('click', function (e) { e.stopPropagation(); if (is()) stop(); else { keep(true); go(); } });
  function changed() { draw(); if (is()) keep(true); else setTimeout(function () { if (!is()) keep(false); }, 600); }   // the wait: going to another room also ends it, and that isn't turning it off
  d.addEventListener('fullscreenchange', changed); d.addEventListener('webkitfullscreenchange', changed);
  function start() {
    draw(); d.body.appendChild(b);
    if (kept() && !is()) d.addEventListener('click', function back(e) { if (house && !d.body.classList.contains('in-house')) return; d.removeEventListener('click', back, true); if (!b.contains(e.target) && kept() && !is()) go(); }, true);
    if (!house) return;
    window.addEventListener('pec-house-leave', stop);
    (function into() { var st = d.querySelector('.house'); if (st) st.appendChild(b); else setTimeout(into, 400); })();   // inside the house's own picture, so cards and Settings lie over it
  }
  if (d.body) start(); else d.addEventListener('DOMContentLoaded', start);
})();

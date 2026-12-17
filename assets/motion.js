/* Cards, drawers and notes open with a little weight (16 Dec 2026), using GSAP. Every card on the site (the games table,
   shelves, potions, the rooms' cards) rises and settles instead of just appearing. Calm motion: nothing moves. */
(function () {
  'use strict';
  var me = document.currentScript, root = me ? me.src.replace(/assets\/motion\.js.*$/, '') : '/';
  function calm() { var h = document.documentElement; return h.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  if (calm()) return;
  var ready = false, queue = [];
  var sc = document.createElement('script'); sc.src = root + 'assets/vendor/gsap/gsap.min.js?v=3125';
  sc.onload = function () { ready = !!window.gsap; queue.forEach(play); queue = []; };
  document.head.appendChild(sc);
  var SEL = '.pg-card, .rm-frame-card, .ps-sims, .rm-drawer, .ps-book';
  function play(el) {
    if (!ready) { queue.push(el); return; }
    if (el.__pm) return; el.__pm = 1;
    if (el.matches('.rm-drawer, .ps-book')) {                   // drawers and books slide out one after another
      var sib = Array.prototype.indexOf.call(el.parentNode.children, el);
      gsap.from(el, { x: -18, opacity: 0, duration: .35, delay: Math.min(.6, sib * .035), ease: 'power2.out', clearProps: 'transform,opacity' }); return;
    }
    if (el.matches('.ps-sims')) { gsap.from(el, { rotate: -4, y: 20, opacity: 0, duration: .6, ease: 'back.out(1.4)', clearProps: 'transform,opacity' }); return; }
    gsap.fromTo(el, { y: 22, scale: .96, opacity: 0, transformPerspective: 900, rotateX: 7 }, { y: 0, scale: 1, opacity: 1, rotateX: 0, duration: .5, ease: 'back.out(1.5)', clearProps: 'transform,opacity' });
  }
  new MutationObserver(function (ms) {
    ms.forEach(function (m) { m.addedNodes.forEach(function (n) {
      if (n.nodeType !== 1) return;
      if (n.matches && n.matches(SEL)) play(n);
      if (n.querySelectorAll) Array.prototype.forEach.call(n.querySelectorAll(SEL), play);
    }); });
  }).observe(document.body, { childList: true, subtree: true });
})();

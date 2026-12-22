/* The air in the rooms (16 Dec 2026, Marie: "the nicest possible thing, with the balance given for functionality").
   A PixiJS (WebGL) layer over the house: dust turning in the lamplight, mist along cellar floors, pollen and fireflies in
   the glasshouse, snow or rain outdoors when Boston has it. Loaded only once you're inside the house; nothing on phones
   that ask for calm motion; it pauses when the tab is hidden and thins itself out if the phone struggles.
   window.PeculiariumAtmos.set(roomName | 'study' | null, stageElement) */
(function () {
  'use strict';
  var me = document.currentScript, root = me ? me.src.replace(/assets\/atmos\.js.*$/, '') : '/';
  var app = null, layer = null, parts = [], want = null, stageEl = null, loading = false, tex = {}, budget = 1, slow = 0;
  function calm() { var h = document.documentElement; return h.classList.contains('calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function wx() { var s = document.querySelector('.study'); if (!s) return ''; return s.classList.contains('wx-snow') ? 'snow' : (s.classList.contains('wx-rain') || s.classList.contains('wx-storm')) ? 'rain' : s.classList.contains('wx-fog') ? 'fog' : ''; }
  function night() { var h = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date()); return h >= 18 || h < 6; }
  var DUSTY = { study: 1, hall: .7, library: 1.2, attic: 1.6, lab: 1, tunnels: 1.1, music: .8, map: .9, parlor: .9, society: .8, wing: .7, private: .8, occult: 1.2, land: .7, kitchen: .6, penelope: .7, bath: .3 };
  var MISTY = { tunnels: 1, lab: .6, gatel: .8, gater: .5 };
  var OUT = { out: 1, street: 1, gatel: 1, gater: 1 };
  // how much floats in the air, 0 to 1 (22 Dec 2026, Marie: on a small screen the dust gets in the way of looking round; nice on a big one).
  // Set from the house's Settings panel and kept in pec-air; until someone chooses, small screens start with none, big screens with all.
  function level() {
    var v = null; try { v = localStorage.getItem('pec-air'); } catch (e) {}
    if (v !== null && v !== '' && !isNaN(+v)) return Math.max(0, Math.min(1, +v));
    return Math.min(innerWidth, innerHeight) < 700 ? 0 : 1;
  }
  function preset(name) {
    var p = [], k = level();
    if (!k) return p;
    if (DUSTY[name]) p.push(['dust', Math.round(46 * DUSTY[name])]);
    if (MISTY[name]) p.push(['mist', Math.round(9 * MISTY[name])]);
    if (name === 'glass') { p.push(['pollen', 26]); if (night()) p.push(['firefly', 12]); }
    if (OUT[name]) { var w = wx(); if (w === 'snow') p.push(['snow', 90]); else if (w === 'rain') p.push(['rain', 110]); else if (w === 'fog') p.push(['mist', 10]); else if (night()) p.push(['moth', 4]); }
    if (name === 'tunnels' || name === 'gatel') p.push(['firefly', name === 'gatel' ? 4 : 0]);
    return p;
  }
  function soft(r, col, a) {   // a round, soft-edged dot, drawn once and reused
    var k = r + '|' + col + '|' + a; if (tex[k]) return tex[k];
    var c = document.createElement('canvas'); c.width = c.height = r * 2; var g = c.getContext('2d'), gr = g.createRadialGradient(r, r, 0, r, r, r);
    gr.addColorStop(0, 'rgba(' + col + ',' + a + ')'); gr.addColorStop(.45, 'rgba(' + col + ',' + (a * .45) + ')'); gr.addColorStop(1, 'rgba(' + col + ',0)');
    g.fillStyle = gr; g.fillRect(0, 0, r * 2, r * 2); return (tex[k] = PIXI.Texture.from(c));
  }
  function make(kind, W, H) {
    var s, P = PIXI;
    if (kind === 'dust') { s = new P.Sprite(soft(16, '255,226,170', 1)); var z = Math.random(); s.scale.set(.12 + z * .32); s.alpha0 = .18 + z * .5; s.vx = (Math.random() - .5) * .12; s.vy = -.04 - Math.random() * .1; s.ph = Math.random() * 6.3; s.blend = 'add'; }
    else if (kind === 'mist') { s = new P.Sprite(soft(128, '200,210,205', .5)); s.scale.set(1.6 + Math.random() * 1.6, .45 + Math.random() * .3); s.alpha0 = .25 + Math.random() * .25; s.vx = (Math.random() < .5 ? -1 : 1) * (.08 + Math.random() * .12); s.vy = 0; s.ph = Math.random() * 6.3; s.y0 = H * (.78 + Math.random() * .2); }
    else if (kind === 'pollen') { s = new P.Sprite(soft(12, '230,240,150', 1)); s.scale.set(.2 + Math.random() * .3); s.alpha0 = .5; s.vx = .1 + Math.random() * .2; s.vy = (Math.random() - .5) * .1; s.ph = Math.random() * 6.3; s.blend = 'add'; }
    else if (kind === 'firefly') { s = new P.Sprite(soft(18, '200,255,120', 1)); s.scale.set(.35); s.alpha0 = .9; s.vx = (Math.random() - .5) * .5; s.vy = (Math.random() - .5) * .3; s.ph = Math.random() * 6.3; s.blink = true; s.blend = 'add'; }
    else if (kind === 'snow') { s = new P.Sprite(soft(10, '255,255,255', 1)); var d = Math.random(); s.scale.set(.25 + d * .6); s.alpha0 = .45 + d * .5; s.vx = -.2 + Math.random() * .3; s.vy = .5 + d * 1.3; s.ph = Math.random() * 6.3; }
    else if (kind === 'rain') { s = new P.Graphics(); s.lineStyle(1.2, 0xc8d8e8, .5); s.moveTo(0, 0); s.lineTo(-3, 16); s.alpha0 = .4 + Math.random() * .4; s.vx = -1.2; s.vy = 9 + Math.random() * 5; s.ph = 0; }
    else if (kind === 'moth') { s = new P.Sprite(soft(8, '240,230,210', 1)); s.scale.set(.5); s.alpha0 = .7; s.vx = 0; s.vy = 0; s.ph = Math.random() * 6.3; s.moth = true; }
    if (s.blend === 'add') s.blendMode = P.BLEND_MODES.ADD;
    s.anchor && s.anchor.set(.5); s.x = Math.random() * W; s.y = s.y0 || Math.random() * H; s.kind = kind; s.alpha = s.alpha0; return s;
  }
  function fill() {
    if (!app) return; parts.forEach(function (s) { s.destroy(); }); parts = []; layer.removeChildren();
    if (!want) return;
    var W = app.renderer.width / app.renderer.resolution, H = app.renderer.height / app.renderer.resolution;
    var k = level(); preset(want).forEach(function (pr) { var n = (pr[0] === 'snow' || pr[0] === 'rain') ? pr[1] * Math.max(k, .35) : pr[1] * k; for (var i = 0; i < Math.round(n * budget); i++) { var s = make(pr[0], W, H); parts.push(s); layer.addChild(s); } });
  }
  function tick(dt) {
    if (!want || document.hidden) return;
    var W = app.renderer.width / app.renderer.resolution, H = app.renderer.height / app.renderer.resolution, t = performance.now() / 1000;
    if (app.ticker.FPS < 28) { if (++slow > 120 && budget > .35) { budget *= .6; slow = 0; fill(); } } else slow = 0;
    for (var i = 0; i < parts.length; i++) {
      var s = parts[i];
      if (s.moth) { s.x = W * .62 + Math.cos(t * 2.1 + s.ph) * 30 + Math.sin(t * 5 + s.ph) * 8; s.y = H * .3 + Math.sin(t * 1.7 + s.ph) * 22; continue; }
      s.x += (s.vx + Math.sin(t * .4 + s.ph) * (s.kind === 'snow' ? .4 : .06)) * dt; s.y += s.vy * dt;
      if (s.kind === 'mist') { s.y = s.y0 + Math.sin(t * .2 + s.ph) * 6; s.alpha = s.alpha0 * (.7 + .3 * Math.sin(t * .3 + s.ph)); }
      else if (s.blink) s.alpha = Math.max(0, Math.sin(t * 1.3 + s.ph)) * s.alpha0;
      else if (s.kind === 'dust') s.alpha = s.alpha0 * (.6 + .4 * Math.sin(t * .9 + s.ph));
      if (s.x < -60) s.x = W + 50; if (s.x > W + 60) s.x = -50; if (s.y < -30) s.y = H + 20; if (s.y > H + 30) { s.y = -20; s.x = Math.random() * W; }
    }
  }
  function start() {
    if (app || loading) return; loading = true;
    var sc = document.createElement('script'); sc.src = root + 'assets/vendor/pixi/pixi.min.js?v=742';
    sc.onload = function () {
      loading = false; if (!window.PIXI || !stageEl) return;
      try {
        app = new PIXI.Application({ backgroundAlpha: 0, antialias: false, resolution: Math.min(1.5, window.devicePixelRatio || 1), autoDensity: true, resizeTo: stageEl, powerPreference: 'low-power' });
      } catch (e) { app = null; return; }   // no WebGL: the house simply goes without
      var c = app.view; c.className = 'pa-air'; c.setAttribute('aria-hidden', 'true');
      layer = new PIXI.Container(); app.stage.addChild(layer); app.ticker.add(tick);
      attach(); fill();
    };
    document.head.appendChild(sc);
  }
  function attach() { if (app && stageEl && app.view.parentNode !== stageEl) { stageEl.appendChild(app.view); app.resizeTo = stageEl; app.resize(); } }
  function set(name, stage) {
    want = calm() ? null : name; if (stage) stageEl = stage;
    if (!want) { if (app) { fill(); app.ticker.stop(); } return; }
    if (!app) { start(); return; }
    attach(); app.ticker.start(); fill();
  }
  var css = document.createElement('style');
  css.textContent = '.pa-air{position:absolute;inset:0;width:100%!important;height:100%!important;pointer-events:none;z-index:40;mix-blend-mode:screen}';
  document.head.appendChild(css);
  document.addEventListener('visibilitychange', function () { if (!app) return; if (document.hidden) app.ticker.stop(); else if (want) app.ticker.start(); });
  window.PeculiariumAtmos = { set: set, level: level, setLevel: function (v) { try { localStorage.setItem('pec-air', String(v)); } catch (e) {} if (want && !app && v > 0) { start(); return; } if (app) fill(); } };
})();

/* A slider for standing closer or farther back, and a button that puts you back where you came in (24 Dec 2026, Marie: she'd drifted off towards
   the ceiling in the experiment room, and a lot of the 3D rooms had nothing on screen to move you back from things). Used by every 3D room.
   Load it with a plain script tag before the room's own script, then in the room:
     StepBack({ cam, min, home, max, get, set, move, reset })
   get() and set(v) read and change how wide the view is, from min (closest) through home (as you came in) to max (widest).
   move(x, z) stands you at a spot, kept inside the walls by the room. Leave it out and only the view widens. reset() puts everything back.
   Pulling down past where you are walks you backwards as well as widening the view. Pushing up only looks closer, so nobody ends up inside the furniture. */
(function () {
  'use strict';
  window.StepBack = function (o) {
    var css = document.createElement('style'); css.textContent =
      '.stepb{position:fixed;z-index:4;left:max(.5rem,env(safe-area-inset-left));top:50%;transform:translateY(-50%);display:flex;flex-direction:column;align-items:center;width:58px;padding:.35rem 0;border-radius:8px;background:rgba(28,18,14,.72);border:1px solid rgba(143,106,58,.8);color:#f0e6d0;font:13px/1.1 Georgia,serif;-webkit-user-select:none;user-select:none;touch-action:none}' +
      '.stepb-t{position:relative;box-sizing:border-box;width:56px;height:clamp(84px,22vh,170px);cursor:ns-resize;touch-action:none;border-radius:6px}' +
      '.stepb-t::before{content:"";position:absolute;left:50%;top:12px;bottom:12px;width:4px;margin-left:-2px;border-radius:2px;background:#8f6a3a}' +
      '.stepb-t i{position:absolute;left:50%;width:26px;height:26px;margin:-13px 0 0 -13px;box-sizing:border-box;border-radius:50%;background:linear-gradient(#f0d598,#b08a44);border:1px solid #5a3c14;box-shadow:0 2px 6px rgba(0,0,0,.6)}' +
      '.stepb button{box-sizing:border-box;min-height:44px;width:50px;margin:.35rem 0 0;padding:0;justify-content:center;display:flex;align-items:center;font:14px Georgia,serif;color:#2a1a0c;background:linear-gradient(#e6c784,#b08a44);border:1px solid #6a4a1c;border-radius:4px;cursor:pointer}' +
      '.stepb-t:focus-visible,.stepb button:focus-visible{outline:2px solid #ffce86;outline-offset:2px}';
    document.head.appendChild(css);
    var box = document.createElement('div'); box.className = 'stepb';
    box.innerHTML = '<span aria-hidden="true">Closer</span><div class="stepb-t" role="slider" tabindex="0" aria-orientation="vertical" aria-label="How far back you stand" aria-valuemin="0" aria-valuemax="100"><i></i></div><span aria-hidden="true">Farther</span><button type="button" aria-label="Reset: back to where you came in">Reset</button>';
    document.body.appendChild(box);
    var track = box.querySelector('.stepb-t'), knob = track.querySelector('i'), drag = null, shown = -1, REACH = 3.6;
    function toS(v) { v = Math.max(o.min, Math.min(o.max, v)); return v <= o.home ? .5 * Math.log(v / o.min) / Math.log(o.home / o.min) : .5 + .5 * Math.log(v / o.home) / Math.log(o.max / o.home); }   // 0 closest, .5 as you came in, 1 farthest
    function toV(s) { return s <= .5 ? o.min * Math.pow(o.home / o.min, s * 2) : o.home * Math.pow(o.max / o.home, (s - .5) * 2); }
    function draw(s) { if (Math.abs(s - shown) < .002) return; shown = s; knob.style.top = 'calc(13px + (100% - 26px) * ' + s.toFixed(3) + ')'; track.setAttribute('aria-valuenow', Math.round(s * 100)); track.setAttribute('aria-valuetext', Math.abs(s - .5) < .03 ? 'as you came in' : s < .5 ? 'closer' : 'farther back'); }
    function begin() { var e = o.cam.matrixWorld.elements, x = e[8], z = e[10], l = Math.hypot(x, z); return { s: toS(o.get()), x: o.cam.position.x, z: o.cam.position.z, bx: l > .05 ? x / l : 0, bz: l > .05 ? z / l : 0 }; }   // which way is backwards from here
    function to(s, a) { s = Math.max(0, Math.min(1, s)); o.set(toV(s)); if (o.move && s > a.s) o.move(a.x + a.bx * (s - a.s) * REACH, a.z + a.bz * (s - a.s) * REACH); else if (o.move && a.moved) o.move(a.x, a.z); if (s > a.s) a.moved = true; draw(s); }
    function at(e) { var r = track.getBoundingClientRect(); return (e.clientY - r.top - 13) / (r.height - 26); }
    track.addEventListener('pointerdown', function (e) { e.preventDefault(); track.setPointerCapture(e.pointerId); drag = begin(); drag.off = Math.abs(at(e) - drag.s) < .16 ? drag.s - at(e) : 0; to(at(e) + drag.off, drag); });
    track.addEventListener('pointermove', function (e) { if (drag) to(at(e) + drag.off, drag); });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (n) { track.addEventListener(n, function () { drag = null; }); });
    track.addEventListener('keydown', function (e) { var k = { ArrowUp: -.06, ArrowLeft: -.06, ArrowDown: .06, ArrowRight: .06, PageUp: -.2, PageDown: .2 }[e.key]; if (!k) return; e.preventDefault(); e.stopPropagation(); var a = begin(); to(a.s + k, a); });
    box.querySelector('button').addEventListener('click', function () { drag = null; o.reset(); draw(toS(o.get())); });
    setInterval(function () { if (!drag) draw(toS(o.get())); }, 200); draw(toS(o.get()));   // keeps up with pinching and the room's own buttons
    return box;
  };
})();

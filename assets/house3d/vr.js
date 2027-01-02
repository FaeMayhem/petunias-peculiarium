/* The house in VR goggles (2 Jan 2027, step 9b of the rebuild, started early at Marie's word). Marie: "point and pull one trigger to walk,
   open doors and tap things. Nothing should need the thumbstick, fast presses or a held grip, and either hand should work"; "comfortable
   movement: short jumps, turning in steps, and it should work sitting down"; "Petunia's lines on a floating card I can make bigger";
   "a lighter setting for two eyes". Her headset is an Oculus Quest; this is planned for the original model, the slowest.

   ALL of the VR is in this file. house.js only hands it the page's own things in one line (look for `vr.js` there), because other chats are
   changing house.js. Nothing here runs, and nothing is drawn twice, until somebody presses Enter VR; leaving VR puts everything back.

   How it works, for whoever carries it to the other rooms:
   - THE RIG. The camera is put in a group (`rig`) for as long as the goggles are on. The page's own `pos` (where you stand, at eye height) is
     where the rig puts your head when you land; after that your head moves as it really moves. The reference space is `local` (head at the
     origin), and your height is taken once, when you come in: so sitting or standing, your eyes are at the room's own eye height.
   - MOVING. The page's own route round the furniture is used (`r.goTo`), but taken in jumps of about 4 ft with a short dip of the light, never
     a glide. The page never swings the view for you in here (`r.turn` is dropped). Turning is 30 degrees a press, from the belt.
   - POINTING. Either controller's ray. A trigger pull acts at once, on the way down: no hold, no double press. It tries, in order: the belt's
     buttons, the thing under the ray (the page's own rule for which thing, `aim` is `under` with a ray), the floor.
   - THE BUTTONS (`belt`) are HIDDEN until asked for (A, X, B, Y or one squeeze of a grip), then hang in front of you, a little below your
     eyes, and follow you round; the same press, or "Hide these", puts them away. (First they hung always, at the left: Marie, on her Quest:
     "It keeps moving to the left. It doesn't turn when I turn... it keeps blocking my visuals." "I would prefer this to be something I can also hide.")
   - THE CARD shows whatever the page says in `#pb-say` (it watches that box; nothing in house.js knows about it). Four sizes, remembered.
   - THE PAGE'S OWN CLOCKWORK. Headset browsers stop the page's requestAnimationFrame while the goggles are on. The page's frame is called from
     the headset's frames here, and anything else waiting on requestAnimationFrame (the eye opening in the dark, the lights dipping) is run from
     the headset's frames too, once it is plain the browser isn't running them (`pump`). A simulated headset does run them, so nothing is run twice;
     and so `pump` itself has NEVER been run by a test (the simulator drives its own frames through the page's, and stops dead if they are held).
     If walking works on the real Quest but the room stays too dark or too bright after a lamp is switched, look at `pump` first.
   - LIGHTER FOR TWO EYES (`SET`): a smaller picture, sharp only in the middle (fixed foveation), the cheaper of the page's own ways of
     drawing a room (`setWay`), and the mirror (below). `light` is what she gets first.
   - THE FLAT TRICKS, checked for two eyes:
       the flames are real crossed sheets in the hearth, so they have depth; nothing to change.
       the street is real shapes outside the window; nothing to change.
       the mirror is drawn once for each eye (two glasses, each seen by one eye: three.js layers 1 and 2), or it would look like a picture
         stuck on the glass. In `light` each eye's glass is redrawn every other frame, turn about; in `lightest` only when you land.
       the sky is a web-page layer BEHIND the 3D picture, and goggles don't show web-page layers. In VR the sky is one plain colour, the same
         one the page works out for the hour and the cloud. NO moon, stars or clouds in VR yet: that wants the sky drawn inside the 3D picture. */
export default function vr(H) {
  const { THREE, Reflector, renderer, scene, camera, q } = H, $ = id => document.getElementById(id), xr = navigator.xr;
  const SET = { light: { scale: 0.85, fov: 1, way: 1, px: 640, ms: 4, name: 'Light' }, lightest: { scale: 0.7, fov: 1, way: 2, px: 512, ms: 0, name: 'Lightest' }, full: { scale: 1, fov: 0, way: 0, px: 768, ms: 4, name: 'Full' } };
  const HOP = 1.2, HOP_MS = 380, TURN = Math.PI / 6, SIZES = [1, 1.3, 1.7, 2.2], PULL_MS = 350;
  let keep = { card: 1, level: 'light' }; try { Object.assign(keep, JSON.parse(localStorage.getItem('pec-vr') || '{}')); } catch (e) {} if (!SET[keep.level]) keep.level = 'light'; keep.card = Math.max(0, Math.min(SIZES.length - 1, keep.card | 0));
  const save = () => { try { localStorage.setItem('pec-vr', JSON.stringify(keep)); } catch (e) {} };
  const state = { on: false, why: '', fps: 0, hops: 0, pulls: 0, pump: false, said: '' }; let session = null, btn = null;

  /* ---------- the button: only where a headset is ---------- */
  const note = t => { state.why = t; if (q.get('vr') === null) return; let n = $('pb-vrwhy'); if (!n) { n = document.createElement('div'); n.id = 'pb-vrwhy'; n.style.cssText = 'position:fixed;left:.8rem;top:max(4rem,calc(env(safe-area-inset-top) + 3.6rem));z-index:9;max-width:16rem;font:13px/1.4 Georgia,serif;color:#cbb894;background:rgba(12,9,8,.8);padding:.35rem .55rem;border-radius:4px'; document.body.append(n); } n.textContent = 'VR: ' + t; };
  function offer() {
    if (btn) return; const n = $('pb-vrwhy'); if (n) n.remove(); state.why = 'ready';
    btn = document.createElement('button'); btn.type = 'button'; btn.id = 'pb-vr'; btn.textContent = 'Enter VR';
    btn.style.cssText = 'position:fixed;left:.8rem;top:max(4rem,calc(env(safe-area-inset-top) + 3.6rem));z-index:9;min-height:52px;padding:.6rem 1.1rem;font:inherit;font-size:1.05rem;color:#1a0f10;background:#ffce86;border:1px solid #8f6a3a;border-radius:6px;cursor:pointer';
    btn.addEventListener('click', () => { if (session) session.end(); else start(); }); document.body.append(btn);
  }
  function look() {
    if (!xr || !xr.isSessionSupported) { note('this browser has no VR.'); return; }
    let allowed = true; try { const pp = document.permissionsPolicy || document.featurePolicy; if (pp && pp.allowsFeature && !pp.allowsFeature('xr-spatial-tracking')) allowed = false; } catch (e) {}
    if (!allowed) { note('the frame this page is shown in doesn’t allow VR.'); return; }
    xr.isSessionSupported('immersive-vr').then(ok => {
      // a phone says yes too (a cardboard viewer): the button is for goggles with controllers, or a computer with a headset plugged in
      const ua = navigator.userAgent, phone = /Android|iPhone|iPad/.test(ua) && !/OculusBrowser|Quest|Pico|Wolvic|VR/i.test(ua);
      void phone; if (ok && q.get('vr') === '1') offer(); else note(ok ? 'a headset is here.' : 'no headset found.');      // FOR NOW (Marie's yes, 2 Jan, 1:10 p.m.): the button shows only at the address with ?vr=1 (vr.html forwards there), so no visitor meets it before she has tried it. When it opens to everyone, this becomes: ok && (!phone || q.get('vr') === '1')
    }, e => note(e && e.name === 'SecurityError' ? 'the frame this page is shown in doesn’t allow VR.' : 'couldn’t ask for a headset.'));
  }
  look(); if (xr && xr.addEventListener) xr.addEventListener('devicechange', () => { if (!btn) look(); });

  /* ---------- the rig, the rays, the dot ---------- */
  const rig = new THREE.Group(), head = { x: 0, y: 0, z: 0, yaw: 0, got: false }, off = new THREE.Vector3(); let vyaw = 0, yOff = 0, lastR = null, frameNo = 0;
  const V = () => new THREE.Vector3(), v1 = V(), v2 = V(), qt = new THREE.Quaternion();
  const headWorld = o => o.set(head.x, head.y, head.z).applyAxisAngle(THREE.Object3D.DEFAULT_UP, vyaw).add(rig.position);
  function setRig() { rig.position.set(H.pos.x + off.x, H.pos.y + yOff, H.pos.z + off.z); rig.rotation.y = vyaw; rig.updateMatrixWorld(true); }
  /* put the head exactly where the page says you stand (after a jump, a turn, a door) */
  function land() { v1.set(head.x, 0, head.z).applyAxisAngle(THREE.Object3D.DEFAULT_UP, vyaw); off.set(-v1.x, 0, -v1.z); setRig(); belt.due = true; mirrorDue = true; }
  const hands = [0, 1].map(i => {
    const c = renderer.xr.getController(i), line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(), new THREE.Vector3(0, 0, -1)]), new THREE.LineBasicMaterial({ color: 0xffce86, transparent: true, opacity: 0.55, depthTest: false, toneMapped: false }));
    line.renderOrder = 990; line.scale.z = 2.5; c.add(line); const dot = new THREE.Mesh(new THREE.SphereGeometry(0.012, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffe2b0, depthTest: false, toneMapped: false })); dot.renderOrder = 991; dot.visible = false;
    const h = { c, line, dot, live: false, at: 0 };
    c.addEventListener('connected', () => { h.live = true; }); c.addEventListener('disconnected', () => { h.live = false; dot.visible = false; });
    c.addEventListener('selectstart', () => pull(h));                       // acts on the way down: a slow squeeze is as good as a quick one, and nothing is ever held
    rig.add(c); return h; });
  const rc = new THREE.Raycaster(), hit = V(), FLOOR = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  const rayOf = h => { h.c.updateMatrixWorld(true); rc.ray.origin.setFromMatrixPosition(h.c.matrixWorld); rc.ray.direction.set(0, 0, -1).transformDirection(h.c.matrixWorld); rc.near = 0; rc.far = 30; return rc.ray; };
  /* the page's own rule for what is under a finger (`under` in house.js), for a ray from the hand */
  function aim(r, ray, quick) {
    const from = ray.origin, seen = quick ? null : rc.intersectObjects(r.solids, false).find(x => !/glass/.test(x.object.userData.stuff || '') && !(x.object.userData.loose && !x.object.userData.loose.visible)), far = seen ? seen.distance : 1e9, crossed = [];
    r.boxes.forEach(o => { if (o.box.containsPoint(from)) return; const p = ray.intersectBox(o.box, hit); if (p) { const d = p.distanceTo(from); if (d < far + 0.03) crossed.push([o, d]); } });
    const size = o => { const s = o.box.getSize(v2); return s.x * s.y * s.z; }; let got = crossed.filter(([o]) => size(o) < 0.07).sort((a, b) => a[1] - b[1])[0];
    if (!got && seen) got = crossed.filter(([o]) => o.box.distanceToPoint(seen.point) < 0.03).sort((a, b) => size(a[0]) - size(b[0]))[0];
    if (!got) got = crossed.sort((a, b) => a[1] - b[1])[0];
    const f = ray.intersectPlane(FLOOR, hit), fd = f ? f.distanceTo(from) : 1e9, floor = f && Math.abs(f.x) < r.RX && Math.abs(f.z) < r.RZ && fd < 9 && (fd < far + 0.1 || seen.point.y < 0.12) ? f.clone() : null;      // a carpet or a rug is the floor too
    if (got && !(floor && fd < got[1] - 0.02 && quick)) return { o: got[0], d: got[1] };
    return floor ? { floor, d: fd } : seen ? { d: far } : null;
  }

  /* ---------- the belt: buttons at waist height, for what a thumbstick would do ---------- */
  const BTN = [['left', '↶  Turn left'], ['right', 'Turn right  ↷'], ['bigger', 'Words bigger'], ['smaller', 'Words smaller'], ['level', ''], ['height', 'Set my height'], ['hide', 'Hide these'], ['leave', 'Leave VR']];
  const belt = (() => {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 352; const g = c.getContext('2d'), tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.generateMipmaps = false; tx.minFilter = THREE.LinearFilter;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.72 * 352 / 1024), new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthTest: false, toneMapped: false })); m.renderOrder = 980; m.rotation.order = 'YXZ';
    const box = i => [8 + (i % 4) * 254, 8 + Math.floor(i / 4) * 150, 246, 142]; let hot = -1, flash = -1;
    function paint() {
      g.clearRect(0, 0, 1024, 352); g.textAlign = 'center'; g.textBaseline = 'middle';
      BTN.forEach(([k, t], i) => { const [x, y, w, h] = box(i); g.fillStyle = i === flash ? '#ffce86' : i === hot ? '#6b4a2a' : 'rgba(40,26,22,.94)'; g.strokeStyle = '#8f6a3a'; g.lineWidth = 3; g.beginPath(); g.roundRect(x, y, w, h, 14); g.fill(); g.stroke();
        g.fillStyle = i === flash ? '#1a0f10' : '#e9dcc4'; g.font = '34px Georgia, serif'; if (k === 'level') { g.fillText('Picture:', x + w / 2, y + 48); g.fillText(SET[keep.level].name, x + w / 2, y + 96); } else g.fillText(t, x + w / 2, y + h / 2); });
      g.fillStyle = '#cbb894'; g.font = '24px Georgia, serif'; g.fillText((state.fps ? state.fps + ' pictures a second  ·  ' : '') + 'A, X or a squeeze of the grip hides these', 512, 330); tx.needsUpdate = true;
    }
    return { m, paint, due: true, at(uv) { const x = uv.x * 1024, y = (1 - uv.y) * 352; return BTN.findIndex((b, i) => { const [bx, by, w, h] = box(i); return x >= bx && x <= bx + w && y >= by && y <= by + h; }); },
      hover(i) { if (i !== hot) { hot = i; paint(); } }, press(i) { flash = i; paint(); setTimeout(() => { flash = -1; paint(); }, 260); },
      place() { const wy = vyaw + head.yaw; headWorld(v1); m.position.set(v1.x - Math.sin(wy) * 0.8, v1.y - 0.34, v1.z - Math.cos(wy) * 0.8); m.rotation.set(-0.4, wy, 0); this.due = false; },
      shown: false, show(on) { this.shown = on; m.visible = on; if (on) { paint(); this.place(); } } };
  })();
  function press(k) {
    if (k === 'left' || k === 'right') { vyaw += k === 'left' ? TURN : -TURN; land(); dip(0.3); }
    else if (k === 'bigger' || k === 'smaller') { keep.card = Math.max(0, Math.min(SIZES.length - 1, keep.card + (k === 'bigger' ? 1 : -1))); save(); card.show(card.title, card.text || 'This is how big my words will be.', true); }
    else if (k === 'level') { const L = Object.keys(SET); keep.level = L[(L.indexOf(keep.level) + 1) % L.length]; save(); if (H.R) lighter(H.R); card.show('', SET[keep.level].name + ' picture. ' + (keep.level === 'full' ? 'Everything drawn in full for both eyes.' : keep.level === 'light' ? 'A little less sharp at the edges.' : 'The least work: plainer shine, a softer mirror.') + ' The sharpness changes the next time you come into VR.', true); belt.paint(); }
    else if (k === 'height') { yOff = -head.y; land(); card.show('', 'Your eyes are at standing height now, however you’re sitting.', true); }
    else if (k === 'hide') belt.show(false);
    else if (k === 'leave' && session) session.end();
  }

  /* ---------- the card: what the page says, floating where you were looking ---------- */
  const card = (() => {
    const c = document.createElement('canvas'); c.width = 1024; c.height = 512; const g = c.getContext('2d'); let tx = null;
    const fresh = () => { if (tx) tx.dispose(); tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; tx.generateMipmaps = false; tx.minFilter = THREE.LinearFilter; m.material.map = tx; m.material.needsUpdate = true; };   // a picture of a new size is a new picture: the old one's place on the chip can't grow
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.5), new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, toneMapped: false })); m.renderOrder = 985; fresh(); m.visible = false; m.rotation.order = 'YXZ';
    const o = { m, title: '', text: '', until: 0, show(title, text, stay) {
      o.title = title || ''; o.text = text; state.said = text; const F = '46px "IM Fell English", Georgia, serif', words = text.split(/\s+/), lines = []; g.font = 'italic ' + F; let line = '';
      words.forEach(w => { const t = line ? line + ' ' + w : w; if (g.measureText(t).width > 920 && line) { lines.push(line); line = w; } else line = t; }); if (line) lines.push(line);
      const hgt = Math.min(1024, 64 + (title ? 50 : 0) + lines.length * 60); if (c.height !== hgt) { c.height = hgt; fresh(); }
      g.fillStyle = '#efe4cc'; g.beginPath(); g.roundRect(0, 0, 1024, hgt, 18); g.fill(); g.fillStyle = '#2a1810'; g.textBaseline = 'top'; g.textAlign = 'left'; let y = 30;
      if (title) { g.font = '34px Georgia, serif'; g.fillText(title, 52, y); y += 50; } g.font = 'italic ' + F; lines.forEach(l => { g.fillText(l, 52, y); y += 60; }); tx.needsUpdate = true;
      const w = 0.6 * SIZES[keep.card], wy = vyaw + head.yaw; m.scale.set(w, w * hgt / 1024 * 2, 1); headWorld(v1); m.position.set(v1.x - Math.sin(wy) * 1.25, v1.y - 0.2 - w * hgt / 2048, v1.z - Math.cos(wy) * 1.25); m.rotation.set(-0.12, wy, 0);
      m.visible = true; o.until = performance.now() + (stay ? 9000 : 6000 + 70 * text.length); } };
    return o; })();
  // whatever the page says goes on the card; a paper card the page opens (the flat page's pop-ups) is read out on it too
  const sayEl = $('pb-say'); let sayWas = '';
  const heard = () => { if (!state.on || !sayEl) return; const on = sayEl.classList.contains('on'), b = sayEl.querySelector('b'), title = b ? b.textContent : '', text = [...sayEl.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' ').trim();
    if (on && text && title + '|' + text !== sayWas) card.show(title, text); sayWas = on ? title + '|' + text : ''; };
  if (sayEl) new MutationObserver(heard).observe(sayEl, { attributes: true, attributeFilter: ['class'], childList: true, characterData: true, subtree: true });
  new MutationObserver(ms => { if (!state.on) return; ms.forEach(mu => mu.addedNodes.forEach(n => { if (n.nodeType === 1 && n.classList.contains('pb-card')) { const h = n.querySelector('h2'); card.show(h ? h.textContent : '', (n.innerText || n.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 420) + ' (This opens as a paper card on the flat page: leave VR to use it.)', true); } })); }).observe(document.body, { childList: true });

  /* ---------- the light dipping: between rooms (the page's own dark), and for a moment at each jump ---------- */
  const fade = new THREE.Mesh(new THREE.SphereGeometry(0.3, 12, 8), new THREE.MeshBasicMaterial({ color: 0x0c0908, side: THREE.BackSide, transparent: true, opacity: 0, depthTest: false, depthWrite: false, toneMapped: false })); fade.renderOrder = 970; fade.visible = false;
  let kick = 0; const dip = k => { kick = Math.max(kick, k); };

  /* ---------- the mirror for two eyes ---------- */
  let eyes = [], mirrorDue = true;
  function mirrors(r) {
    eyes.forEach(m => { scene.remove(m); m.dispose(); }); eyes = []; if (!r || !r.mirror || !r.mirrorAt || !Reflector) return;
    const A = r.mirrorAt, S = SET[keep.level]; r.mirror.layers.set(3);                       // the page's own glass goes where neither eye looks, until you leave VR
    eyes = [1, 2].map((layer, e) => {
      const m = new Reflector(new THREE.PlaneGeometry(A.w, A.h), { textureWidth: S.px, textureHeight: Math.round(S.px * A.h / A.w), color: r.mirror.material.uniforms.color.value.getHex(), multisample: S.ms });
      if (A.side) m.rotation.y = -A.sg * Math.PI / 2; m.position.copy(A.at); m.layers.set(layer); const draw0 = m.onBeforeRender; let shot = false;
      m.onBeforeRender = function () {
        if (shot && keep.level === 'lightest' && !mirrorDue && frameNo % 2) return;             // lightest: every other frame, BOTH eyes on the same one. Never turn about: each eye then sees a different moment and the glass swims (Marie, on her Quest: "very wavy... hard on the eyes")
        const b = r.backdrop, bw = b && b.visible; if (b) b.visible = true; belt.m.visible = false; try { draw0.apply(this, arguments); } finally { if (b) b.visible = bw; belt.m.visible = belt.shown; } shot = true; if (e) mirrorDue = false; };
      scene.add(m); return m; });
  }
  function lighter(r) { const S = SET[keep.level]; if (r.wayWas === undefined) r.wayWas = r.way; const w = Math.max(r.wayWas, S.way); if (w !== r.way) { H.setWay(r, w); H.shine(r); } mirrors(r); }

  /* ---------- the sky: one plain colour, the page's own for the hour ---------- */
  const skyC = new THREE.Color(); let skyAt = 0;
  function sky(now) { if (now < skyAt) return; skyAt = now + 2000; try { const s = getComputedStyle($('pb-sky')).backgroundColor; if (s) { skyC.setStyle(s); scene.background = skyC; } } catch (e) {} }

  /* ---------- moving: the page's route, in jumps ---------- */
  let walk = null;
  function grab(r) { if (r.walk) { walk = { p: r.walk.p, then: r.walk.then, next: 0 }; r.walk = null; } r.turn = null; }
  function hops(now, r) {
    grab(r); if (!walk || now < walk.next) return; const p = walk.p, pos = H.pos; let left = HOP;
    while (p.length && left > 0) { const [x, z] = p[0], d = Math.hypot(x - pos.x, z - pos.z); if (d <= left) { pos.x = x; pos.z = z; left -= d; p.shift(); } else { pos.x += (x - pos.x) / d * left; pos.z += (z - pos.z) / d * left; left = 0; } }
    state.hops++; land(); dip(0.42); walk.next = now + HOP_MS; if (!p.length) { const t = walk.then; walk = null; if (t) t(); }
  }
  function arrived(r) { lastR = r; walk = null; vyaw = H.yaw - head.yaw; land(); r.skyWas = r.skyPanels; r.skyPanels = null; (r.panels || []).forEach(p => { p.el.style.visibility = 'hidden'; }); lighter(r); skyAt = 0; }

  /* ---------- a trigger pull ---------- */
  let pulled = 0;
  function pull(h) {
    const now = performance.now(), r = H.R; if (!state.on || now - pulled < PULL_MS) return; pulled = now; state.pulls++; H.touched(); const ray = rayOf(h);
    const b = belt.shown && rc.intersectObject(belt.m, false)[0], bi = b ? belt.at(b.uv) : -1; if (bi >= 0) { belt.press(bi); press(BTN[bi][0]); return; }   // between the buttons the ray goes on through
    if (card.m.visible && sayEl && sayEl.onclick && sayEl.classList.contains('on') && rc.intersectObject(card.m, false)[0]) { card.m.visible = false; sayEl.onclick(); return; }   // only a card the page itself made tappable; any other card lets the ray through
    card.m.visible = false;                                                       // the card never stands in the way: doing the next thing puts it away
    if (!r || H.busy) return; const a = aim(r, ray, false); state.aim = a ? (a.o ? a.o.id : a.floor ? 'floor ' + a.floor.x.toFixed(2) + ',' + a.floor.z.toFixed(2) : 'wall') : 'nothing'; if (!a) return;
    if (a.o) { r.use(a.o.id); grab(r); } else if (a.floor) { r.goTo(a.floor.x, a.floor.z); grab(r); }
  }
  /* Thumbsticks and buttons (Marie, on her Quest: "I'm using the controllers to move, and I would like that to be the native way of movement").
     Sideways: a turn of one step. Forward or back: a jump that way, the way you are facing, and another every half second while it is held.
     A or X, B or Y, or one squeeze of a grip: the buttons come up in front of you, or go away. The trigger and the floor still do everything too. */
  let stick = 0, stepAt = 0; const was = new Map();
  function sticks(now) { if (!session) return; let x = 0, y = 0, tog = false;
    for (const s of session.inputSources) { const g = s.gamepad; if (!g) continue; const a = g.axes; if (a && a.length >= 4) { if (Math.abs(a[2]) > Math.abs(x)) x = a[2]; if (Math.abs(a[3]) > Math.abs(y)) y = a[3]; }
      [1, 4, 5].forEach(i => { const b = g.buttons[i], k = s.handedness + i, down = !!(b && b.pressed); if (down && !was.get(k)) tog = true; was.set(k, down); }); }
    if (tog) { belt.show(!belt.shown); H.touched(); }
    if (Math.abs(x) < 0.3) stick = 0; else if (!stick && Math.abs(x) > 0.7 && Math.abs(x) > Math.abs(y)) { stick = 1; press(x < 0 ? 'left' : 'right'); }
    const r = H.R; if (r && !H.busy && !walk && Math.abs(y) > 0.7 && Math.abs(y) > Math.abs(x) && now > stepAt) { stepAt = now + 500; const wy = vyaw + head.yaw, k = y < 0 ? 1 : -0.7; card.m.visible = false; r.goTo(H.pos.x - Math.sin(wy) * HOP * k, H.pos.z - Math.cos(wy) * HOP * k); grab(r); H.touched(); } }

  /* ---------- the page's own clockwork, run from the headset's frames ---------- */
  const raf0 = window.requestAnimationFrame, caf0 = window.cancelAnimationFrame, render0 = renderer.render; let pend = new Map(), native = 0, inFrame = false, t0 = 0;
  function takeOver() {
    window.requestAnimationFrame = cb => { const id = raf0.call(window, t => { if (!pend.has(id)) return; native++; pend.delete(id); cb(t); }); pend.set(id, cb); return id; };
    window.cancelAnimationFrame = id => { pend.delete(id); caf0.call(window, id); };
    renderer.render = function (s, c) { if (state.on && !inFrame && c === camera) return; return render0.call(renderer, s, c); };   // the page's own frame, if the browser still runs it, must not draw into the goggles between their frames
  }
  function giveBack() { window.requestAnimationFrame = raf0; window.cancelAnimationFrame = caf0; renderer.render = render0; pend = new Map(); }

  let fpsN = 0, fpsAt = 0, last = 0, awake = 0;
  function loop(stamp, xf) {
    if (!state.on || !renderer.xr.isPresenting) return; frameNo++; const now = performance.now() /* the page's own clock, whatever the headset stamps its frames with */, dt = Math.min(0.1, (now - last) / 1000) || 0.014; last = now;
    const pose = xf && xf.getViewerPose(renderer.xr.getReferenceSpace());
    if (pose) { const p = pose.transform.position, o = pose.transform.orientation; head.x = p.x; head.y = p.y; head.z = p.z; v1.set(0, 0, -1).applyQuaternion(qt.set(o.x, o.y, o.z, o.w)); head.yaw = Math.atan2(-v1.x, -v1.z); if (!head.got) { head.got = true; yOff = -head.y; vyaw = H.yaw - head.yaw; land(); } }
    const r = H.R; if (r && r !== lastR && head.got) arrived(r);
    if (r) hops(now, r); setRig(); sticks(now);
    if (!belt.shown) belt.due = false; else if (belt.due) belt.place();
    else { const wy = vyaw + head.yaw; headWorld(v1); v2.copy(belt.m.position).sub(v1); const a = Math.atan2(-v2.x, -v2.z) - wy; if (Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) > 0.9) { belt.lost = (belt.lost || 0) + dt; if (belt.lost > 0.8) { belt.place(); belt.lost = 0; } } else belt.lost = 0; }
    // where each hand points: quick (boxes and floor only) every frame; the careful look through the room's shapes waits for the trigger
    let over = -1; hands.forEach(h => { h.line.visible = h.live && h.c.visible; if (!h.line.visible) { h.dot.visible = false; return; } const ray = rayOf(h); let d = 2.5, show = false;
      const b = belt.shown && rc.intersectObject(belt.m, false)[0], bi = b ? belt.at(b.uv) : -1; if (bi >= 0) { d = b.distance; show = true; over = bi; } else if (r && !H.busy) { const a = aim(r, ray, true); if (a && (a.o || a.floor)) { d = a.d; show = true; } }
      h.line.scale.z = Math.min(d, 6); h.dot.visible = show; if (show) { h.dot.position.copy(ray.origin).addScaledVector(ray.direction, d); h.dot.scale.setScalar(Math.max(1, d * 0.9)); } });
    belt.hover(over);
    if (card.m.visible && now > card.until) card.m.visible = false;
    const dark = $('pb-dark'), want = Math.max(dark && dark.classList.contains('on') || !r ? 1 : 0, kick); kick = Math.max(0, kick - dt * 3); fade.material.opacity += (want - fade.material.opacity) * Math.min(1, dt * 14); fade.visible = fade.material.opacity > 0.01;
    sky(now); if (now > awake) { awake = now + 10000; H.touched(); }           // looking round counts as being here: the fire doesn't bank itself on somebody wearing the goggles
    if (r && document.hidden && r.flameStep && r.on.fire && !r.banked) r.flameStep(dt);
    if (!state.pump && now - t0 > 700 && native === 0) state.pump = true;      // the browser has stopped the page's own frames (a real headset): run what is waiting on them from here
    if (state.pump && pend.size) { const run = [...pend]; pend.clear(); run.forEach(([id, cb]) => { caf0.call(window, id); try { cb(now); } catch (e) { console.warn('house3d vr:', e); } }); }
    inFrame = true; try { if (r) { H.dirty = true; H.frame(now); } else render0.call(renderer, scene, camera); } finally { inFrame = false; }
    if (window.__pbvr.after) window.__pbvr.after();                            // for the simulated headset's pictures (tools/house_vr.js)
    fpsN++; if (now - fpsAt > 2000) { state.fps = Math.round(fpsN * 1000 / (now - fpsAt)); fpsN = 0; fpsAt = now; belt.paint(); }
  }

  /* ---------- in and out ---------- */
  /* Marie's first try on her Quest (2 Jan, 2:37 p.m.) said "There is already an active immersive XR session". Two ways to that, both closed here:
     a second press while the first was still starting (one pull can come through as two clicks), whose failure then switched the first one's
     picture off; and a session that had started but then failed part way, left open behind a black picture. */
  let starting = false; const tell = (step, e) => { const t = step + ': ' + String(e && e.message || e).slice(0, 110); state.why = t; note(t); try { H.say('The goggles wouldn’t start. ' + t); } catch (x) {} };
  async function start() {
    if (session || starting || !H.R) return; starting = true; const S = SET[keep.level]; let s = null; if (btn) btn.textContent = 'Starting…';
    try { s = await xr.requestSession('immersive-vr', { optionalFeatures: ['local-floor'] }); }
    catch (e) { starting = false; if (btn) btn.textContent = 'Enter VR'; tell('asking for the headset', e); return; }
    try { renderer.xr.setReferenceSpaceType('local'); renderer.xr.setFramebufferScaleFactor(S.scale); renderer.xr.enabled = true; await renderer.xr.setSession(s); try { renderer.xr.setFoveation(S.fov); } catch (e) {} }
    catch (e) { renderer.xr.enabled = false; starting = false; if (btn) btn.textContent = 'Enter VR'; tell('setting the picture up', e); try { await s.end(); } catch (x) {} return; }
    session = s; s.addEventListener('end', stop); const n = $('pb-vrwhy'); if (n) n.remove();
    try { begin(); } catch (e) { tell('laying the room out', e); starting = false; try { await s.end(); } catch (x) {} return; }
    starting = false;
  }
  function begin() {
    state.on = true; state.pump = false; native = 0; t0 = performance.now(); head.got = false; lastR = null; frameNo = 0; walk = null; kick = 0; fpsN = 0; fpsAt = last = t0; state.hops = state.pulls = 0;
    scene.add(rig); rig.add(camera); camera.add(fade); scene.add(belt.m, card.m); hands.forEach(h => scene.add(h.dot)); belt.show(false);
    takeOver(); raf0.call(window, () => { native++; });      // one plain frame asked of the browser: if it never comes, the browser has stopped the page's frames (see `pump`)
    let bad = 0; renderer.setAnimationLoop((t, f) => { try { loop(t, f); bad = 0; } catch (e) { if (++bad > 20 && session) { tell('drawing the room', e); const x = session; session = null; x.end().catch(() => {}); } } });   // a fault that comes back every frame ends VR and says why on the flat page, so nobody is left in the dark
    if (btn) btn.textContent = 'Leave VR'; H.touched();
    setTimeout(() => { if (state.on && !card.m.visible) card.show('', 'Point at the floor and pull the trigger to go there, or push a thumbstick. Point at a door or a thing and pull to use it. For the buttons (turning, bigger words, leaving), press A or X, or squeeze a grip once.', true); }, 900);
  }
  function stop() {
    session = null; starting = false; if (btn) btn.textContent = 'Enter VR'; if (!state.on) return; state.on = false; renderer.setAnimationLoop(null); giveBack(); renderer.xr.enabled = false;
    const wy = vyaw + head.yaw; rig.remove(camera); camera.remove(fade); scene.remove(rig, belt.m, card.m); hands.forEach(h => scene.remove(h.dot)); card.m.visible = false; scene.background = null;
    eyes.forEach(m => { scene.remove(m); m.dispose(); }); eyes = [];
    const r = H.R; if (r) { if (r.mirror) r.mirror.layers.set(0); if (r.skyWas !== undefined) { r.skyPanels = r.skyWas; delete r.skyWas; } if (r.wayWas !== undefined && r.wayWas !== r.way) { H.setWay(r, r.wayWas); H.shine(r); } delete r.wayWas; if (walk && walk.then) walk.then(); }
    walk = null; lastR = null; camera.scale.set(1, 1, 1); H.yaw = wy; H.pitch = 0; if (btn) btn.textContent = 'Enter VR';
    setTimeout(() => { renderer.setSize(innerWidth, innerHeight); H.lens(); H.draw(); }, 60);
  }
  window.__pbvr = { state, start, stop: () => session && session.end(), press, keep: () => keep, head: () => ({ ...head, vyaw, world: headWorld(V()).toArray() }), belt: () => belt.m, card: () => card.m, eyes: () => eyes, walking: () => !!walk };
}

/* Copp's Hill burying ground, walkable in real 3D (21 Dec 2026, Marie's plan of 16 Dec: walk up from Pickman House, through the gate,
   wander the stones, read every legible one word for word, search by name).
   The stones stand where the City of Boston's survey map (1987, from the 1903 map) draws them, area by area and row by row; the words
   are William H. Whitmore's, from The Graveyards of Boston, Vol. 1: Copp's Hill Epitaphs (1878). Data and the map-reading script: tools/copps-hill-src/.
   Drag to look (or turn the phone), tap the grass to walk, tap a stone to read it. */
import * as THREE from '../vendor/three/three.module.min.js';

const stage = document.getElementById('ch-stage'), card = document.getElementById('ch-card'), say = document.getElementById('ch-say');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, EYE = 1.6;
const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(66, 1, .05, 400); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

/* ---------- the Boston hour sets the sky and the light ---------- */
const hour = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date());
const force = new URLSearchParams(location.search).get('time');
const night = force ? force === 'night' : (hour < 7 || hour >= 17), dusk = !force && (hour === 16 || hour === 7);
const skyTop = night ? 0x0b1026 : dusk ? 0x3a3a6a : 0x86aacb, skyLow = night ? 0x1a2240 : dusk ? 0xd6936a : 0xcfdbe3;
scene.background = new THREE.Color(skyLow); scene.fog = new THREE.Fog(skyLow, 25, night ? 70 : 130);
scene.add(new THREE.HemisphereLight(skyTop, 0x3a3020, night ? .7 : 1.1));
const sun = new THREE.DirectionalLight(night ? 0x9fb0d8 : 0xfff1dc, night ? .9 : 2.2); sun.position.set(-40, 60, 30); scene.add(sun);
const lantern = new THREE.PointLight(0xffb060, night ? 6 : 0, 14, 1.6); scene.add(lantern);   // you carry a lantern after dark

/* ---------- the ground: grass, a gentle rise toward Snow Hill Street, brick walks ---------- */
const tl = new THREE.TextureLoader(), here = f => new URL(f, import.meta.url).href;
function tex(u, rep, srgb = true) { const t = tl.load(here(u)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
const W = 104, D = 114;
const rise = (x, z) => .9 * (1 - z / D) + .25 * Math.sin(x * .09) * Math.cos(z * .07);   // a little higher toward the Snow Hill side, a little uneven
const gg = new THREE.PlaneGeometry(W + 20, D + 20, 64, 64); gg.rotateX(-Math.PI / 2); gg.translate(W / 2, 0, D / 2);
const gp = gg.attributes.position; for (let i = 0; i < gp.count; i++) gp.setY(i, rise(gp.getX(i), gp.getZ(i))); gg.computeVertexNormals();
const ground = new THREE.Mesh(gg, new THREE.MeshStandardMaterial({ map: tex('grass_ground-col.jpg', 28), normalMap: tex('grass_ground-nor.jpg', 28, false), roughness: .95 }));
ground.userData.ground = true; scene.add(ground);
const brick = new THREE.MeshStandardMaterial({ map: tex('brick_pavement_02-col.jpg', 1), normalMap: tex('brick_pavement_02-nor.jpg', 1, false), roughness: .9 });
function walk(x0, z0, x1, z1, w = 1.6) {
  const L = Math.hypot(x1 - x0, z1 - z0), g = new THREE.PlaneGeometry(L, w); g.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(g, brick.clone()); m.material.map = tex('brick_pavement_02-col.jpg', 1); m.material.map.repeat.set(L / 2, w / 2);
  m.position.set((x0 + x1) / 2, rise((x0 + x1) / 2, (z0 + z1) / 2) + .03, (z0 + z1) / 2); m.rotation.y = -Math.atan2(z1 - z0, x1 - x0); m.userData.ground = true; scene.add(m);
}
walk(2, 57, 100, 57); walk(48, 14, 48, 57); walk(2, 8, 2, 112, 1.4); walk(4, 110, 100, 110);   // the long walk between the parts, the cross walk, along the walls
for (const [cx, cz] of [[22, 52], [68, 52]]) {     // the two round beds with their brick rings (E and B on the map)
  const g = new THREE.RingGeometry(6.2, 7.6, 64); g.rotateX(-Math.PI / 2);
  const m = new THREE.Mesh(g, brick); m.position.set(cx, rise(cx, cz) + .03, cz); m.userData.ground = true; scene.add(m);
}
// the wall and iron railing round it all
const stoneWall = new THREE.MeshStandardMaterial({ color: 0x5a564e, roughness: .95 }), iron = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: .5, metalness: .6 });
for (const [x0, z0, x1, z1] of [[0, 0, W, 0], [W, 0, W, D], [W, D, 0, D], [0, D, 0, 0]]) {
  const L = Math.hypot(x1 - x0, z1 - z0), a = -Math.atan2(z1 - z0, x1 - x0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  const wl = new THREE.Mesh(new THREE.BoxGeometry(L, .7, .5), stoneWall); wl.position.set(cx, rise(cx, cz) + .35, cz); wl.rotation.y = a; scene.add(wl);
  const n = Math.floor(L / .25), bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(.012, .012, 1.1, 6), iron, n), mm = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { const t = i / n, x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; mm.makeTranslation(x, rise(x, z) + 1.25, z); bars.setMatrixAt(i, mm); }
  scene.add(bars);
}

/* ---------- the stones ---------- */
// a slate headstone: shoulders and a round tympanum, cut from a unit outline and set in the ground
function stoneShape() {
  const s = new THREE.Shape(), w = .5, sh = 1.0, ty = 1.22;
  s.moveTo(-w, -.25); s.lineTo(w, -.25); s.lineTo(w, sh - .08);
  s.quadraticCurveTo(w, sh, w - .1, sh); s.lineTo(.26, sh); s.absarc(0, sh, .26, 0, Math.PI, false);   // a shoulder, then the round top
  s.lineTo(-w + .1, sh); s.quadraticCurveTo(-w, sh, -w, sh - .08); s.lineTo(-w, -.25); return s;
}
const sg = new THREE.ExtrudeGeometry(stoneShape(), { depth: .07, bevelEnabled: true, bevelSize: .012, bevelThickness: .012, bevelSegments: 2 }); sg.translate(0, 0, -.035);
const slate = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .82, metalness: 0 });
let STONES = [], REG = [], SRC = '';
const stonesMesh = { mesh: null };
fetch(here('stones.json?v=1')).then(r => r.json()).then(d => {
  STONES = d.stones.filter(s => !s.tomb); REG = d.register.concat(d.stones.filter(s => s.tomb)); SRC = d.source;
  const im = new THREE.InstancedMesh(sg, slate, STONES.length), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color();
  let rnd = 7; const R = () => (rnd = (rnd * 16807) % 2147483647) / 2147483647;
  STONES.forEach((s, i) => {
    const w = Math.min(1.3, Math.max(.42, s.w * 1.15)), h = w * (.9 + R() * .5);
    e.set((R() - .5) * .14, -s.rot, (R() - .5) * .12);                           // old stones lean, a little, every way
    q.setFromEuler(e); m.compose(new THREE.Vector3(s.x, rise(s.x, s.z) - .05, s.z), q, new THREE.Vector3(w, h, 1)); im.setMatrixAt(i, m);
    const marble = s.year && s.year >= 1790 && R() < .55;                       // the later stones are often marble, the early ones slate
    c.set(marble ? 0xc9c6bd : 0x3a3f47).offsetHSL(0, 0, (R() - .5) * .08); im.setColorAt(i, c);
  });
  im.userData.stones = true; scene.add(im); stonesMesh.mesh = im;
  for (const t of d.stones.filter(s => s.tomb)) {                                 // the Mather tomb: a brick vault under a slab
    const g = new THREE.Group(), y = rise(t.x, t.z);
    const b = new THREE.Mesh(new THREE.BoxGeometry(2.6, .9, 1.6), new THREE.MeshStandardMaterial({ color: 0x7a3a2a, roughness: .9 })); b.position.y = .45; g.add(b);
    const sl = new THREE.Mesh(new THREE.BoxGeometry(2.8, .12, 1.8), new THREE.MeshStandardMaterial({ color: 0x3a3f47, roughness: .8 })); sl.position.y = .96; g.add(sl);
    g.position.set(t.x, y, t.z); g.traverse(o => { o.userData.tomb = t; }); scene.add(g);
  }
  document.documentElement.classList.add('ch-ready');
  say_(night ? 'The gate is chained after dark. You came in anyway. Keep the lantern low.' : 'Copp’s Hill. Mind where you step; most of them don’t mind, but some do.');
});

/* ---------- reading a stone ---------- */
function esc(t) { return String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function read(s) {
  card.innerHTML = '<button class="ch-x" aria-label="Close">×</button><p class="ch-no">Whitmore No. ' + s.n + (s.year ? ' · ' + s.year : '') + '</p>' +
    '<p class="ch-text">' + esc(s.text) + '</p><p class="ch-src">' + esc(SRC) + '</p>';
  card.hidden = false; card.querySelector('.ch-x').onclick = () => { card.hidden = true; };
}
let sayT = 0; function say_(t) { say.textContent = t; say.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => say.classList.remove('on'), 5000); }

/* ---------- finding a name ---------- */
const find = document.getElementById('ch-find'), q = document.getElementById('ch-q'), res = document.getElementById('ch-res');
document.getElementById('ch-search').onclick = () => { find.hidden = !find.hidden; if (!find.hidden) q.focus(); };
q.addEventListener('input', () => {
  const v = q.value.trim().toLowerCase(); if (v.length < 2) { res.innerHTML = ''; return; }
  const hits = STONES.map((s, i) => [s, i]).filter(([s]) => s.text.toLowerCase().includes(v)).slice(0, 40)
    .concat(REG.filter(s => s.text.toLowerCase().includes(v)).slice(0, 20).map(s => [s, -1]));
  res.innerHTML = hits.map(([s, i]) => '<li><button data-i="' + i + '" data-n="' + s.n + '">' + esc(s.name || 'No. ' + s.n) + (s.year ? ' <span>' + s.year + '</span>' : '') + (i < 0 && !s.tomb ? ' <em>not standing</em>' : '') + '</button></li>').join('') || '<li class="none">No stone with that in it.</li>';
  res.querySelectorAll('button').forEach(b => b.onclick = () => {
    const i = +b.dataset.i, s = i >= 0 ? STONES[i] : REG.find(r => r.n === +b.dataset.n); find.hidden = true; read(s);
    if (i >= 0) { walkTo = new THREE.Vector3(s.x - Math.sin(-s.rot) * 1.6, 0, s.z + Math.cos(-s.rot) * 1.6); lookAt = s; }
  });
});

/* ---------- looking and walking (the room follows your finger, as in the house) ---------- */
let yaw = 0, pitch = .1, tYaw = 0, tPitch = .1, walkTo = null, lookAt = null;
cam.position.set(10, 0, 106);                                                          // in at the Charter Street gate, looking up the hill
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let down = null;
stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() }; });
stage.addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = cam.fov / stage.clientHeight * Math.PI / 180; tYaw = down.yaw - dx * k; tPitch = Math.max(-1.1, Math.min(1.1, down.pitch - dy * k)); lookAt = null; });
stage.addEventListener('pointerup', e => { if (down && down.moved < 8 && performance.now() - down.t < 600) tap(e.clientX, e.clientY); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); cam.fov = Math.max(30, Math.min(95, cam.fov + e.deltaY * .03)); cam.updateProjectionMatrix(); }, { passive: false });
function tap(cx, cy) {
  const r = stage.getBoundingClientRect(); ndc.set((cx - r.left) / r.width * 2 - 1, -((cy - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, cam);
  const hit = ray.intersectObjects(scene.children, true)[0]; if (!hit) return;
  if (hit.object.userData.stones && hit.instanceId != null) return read(STONES[hit.instanceId]);
  if (hit.object.userData.tomb) return read(hit.object.userData.tomb);
  if (hit.object.userData.ground) walkTo = new THREE.Vector3(Math.max(1.5, Math.min(W - 1.5, hit.point.x)), 0, Math.max(1.5, Math.min(D - 1.5, hit.point.z)));
}
const clock = new THREE.Clock();
(function frame() {
  const dt = Math.min(clock.getDelta(), .05);
  if (walkTo) { const p = cam.position, d = new THREE.Vector3(walkTo.x - p.x, 0, walkTo.z - p.z), L = d.length(), step = calm ? L : Math.min(L, dt * 3.2);
    if (L < .05) walkTo = null; else { p.x += d.x / L * step; p.z += d.z / L * step; if (!lookAt && L > .5) tYaw = -Math.atan2(-d.x, -d.z); } }
  if (lookAt) { tYaw = -Math.atan2(-(lookAt.x - cam.position.x), -(lookAt.z - cam.position.z)); tPitch = .25; }
  cam.position.y = rise(cam.position.x, cam.position.z) + EYE;
  const ease = calm ? 1 : 1 - Math.pow(.001, dt); yaw += (tYaw - yaw) * ease; pitch += (tPitch - pitch) * ease;
  cam.rotation.set(-pitch, -yaw, 0); lantern.position.copy(cam.position).add(new THREE.Vector3(.3, -.4, 0));
  renderer.render(scene, cam); requestAnimationFrame(frame);
})();
window.CH = { cam, STONES: () => STONES, tap, go(x, z) { cam.position.set(x, 0, z); walkTo = null; }, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; } };

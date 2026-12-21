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
const sun = new THREE.DirectionalLight(night ? 0x9fb0d8 : 0xfff1dc, night ? .9 : 2.2); sun.position.set(60, 55, 80); scene.add(sun);
const lantern = new THREE.PointLight(0xffb060, night ? 6 : 0, 14, 1.6); scene.add(lantern);   // you carry a lantern after dark

/* ---------- the ground: grass, a gentle rise toward Snow Hill Street, brick walks ---------- */
const tl = new THREE.TextureLoader(), here = f => new URL(f, import.meta.url).href;
function tex(u, rep, srgb = true) { const t = tl.load(here(u)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
// The boundary, from the survey map: Snow Hill Street on the slant to the north, Charter Street east,
// Hull Street west, and area J running on south along Hull Street.
const W = 104, D = 154;
const EDGE = [[0, 30], [100, -3], [102, 62], [102, 112], [51, 112], [51, 152], [3, 152], [3, 52], [0, 52]];
const rise = (x, z) => 2.2 * (1 - (z + x * .3) / (D + 30)) + .25 * Math.sin(x * .09) * Math.cos(z * .07);   // the hill falls away from Snow Hill toward Hull and Charter
function lay(geo) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, rise(p.getX(i), p.getZ(i)) + (p.getY(i) || 0)); geo.computeVertexNormals(); return geo; }
// the street all round, granite setts
const street = new THREE.PlaneGeometry(W + 60, D + 60, 40, 40); street.rotateX(-Math.PI / 2); street.translate(W / 2, -.12, D / 2);
const sm = new THREE.Mesh(lay(street), new THREE.MeshStandardMaterial({ map: tex('brick_pavement_02-col.jpg', 40), normalMap: tex('brick_pavement_02-nor.jpg', 40, false), color: 0x9a9a9a, roughness: .9 }));
sm.userData.ground = true; scene.add(sm);
// the grass inside the walls
// a fine grid, trimmed to the boundary, so the grass follows the slope
const fine = new THREE.PlaneGeometry(W, D, 80, 120); fine.rotateX(-Math.PI / 2); fine.translate(W / 2, 0, D / 2);
{ const p = fine.attributes.position, uv = fine.attributes.uv, idx = fine.index.array, keep = [];
  const inE = (x, z) => { let c = false; for (let i = 0, j = EDGE.length - 1; i < EDGE.length; j = i++) { const [x1, z1] = EDGE[i], [x2, z2] = EDGE[j]; if ((z1 > z) !== (z2 > z) && x < (x2 - x1) * (z - z1) / (z2 - z1) + x1) c = !c; } return c; };
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / 4, p.getZ(i) / 4);
  for (let t = 0; t < idx.length; t += 3) { const a = idx[t], b = idx[t + 1], c = idx[t + 2];
    const cx = (p.getX(a) + p.getX(b) + p.getX(c)) / 3, cz = (p.getZ(a) + p.getZ(b) + p.getZ(c)) / 3; if (inE(cx, cz)) keep.push(a, b, c); }
  fine.setIndex(keep); window._inEdge = inE; }
const ground = new THREE.Mesh(lay(fine), new THREE.MeshStandardMaterial({ map: tex('grass_ground-col.jpg', 1), normalMap: tex('grass_ground-nor.jpg', 1, false), roughness: .95 }));
ground.position.y = .02; ground.userData.ground = true; scene.add(ground);
const brick = new THREE.MeshStandardMaterial({ map: tex('brick_pavement_02-col.jpg', 1), normalMap: tex('brick_pavement_02-nor.jpg', 1, false), roughness: .9 });
function walk(x0, z0, x1, z1, w = 1.6) {
  const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(2, Math.ceil(L / 2)), g = new THREE.PlaneGeometry(L, w, n, 1); g.rotateX(-Math.PI / 2);
  g.rotateY(-Math.atan2(z1 - z0, x1 - x0)); g.translate((x0 + x1) / 2, .06, (z0 + z1) / 2);
  const m = new THREE.Mesh(lay(g), brick.clone()); m.material.map = tex('brick_pavement_02-col.jpg', 1); m.material.map.repeat.set(L / 2, w / 2); m.userData.ground = true; scene.add(m);
}
walk(2, 50, 97, 50); walk(45, 50, 45, 110); walk(5, 52, 5, 150, 1.4); walk(83, 60, 83, 110, 1.4);   // the walk between the two parts, the walk through Part 2, Hull side, Charter side
walk(2, 31, 99, -1.5, 1.4);                                                                       // along Snow Hill Street
for (const [cx, cz] of [[21.6, 51.5], [65.1, 51.5]]) {     // the two round beds with their brick rings (E and B)
  const g = new THREE.RingGeometry(6.8, 8.2, 64, 2); g.rotateX(-Math.PI / 2); g.translate(cx, .07, cz);
  const m = new THREE.Mesh(lay(g), brick); m.userData.ground = true; scene.add(m);
}
// the wall and iron railing round it all
const stoneWall = new THREE.MeshStandardMaterial({ color: 0x5a564e, roughness: .95 }), iron = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: .5, metalness: .6 });
EDGE.forEach(([x0, z0], i) => {
  const [x1, z1] = EDGE[(i + 1) % EDGE.length], L = Math.hypot(x1 - x0, z1 - z0), a = -Math.atan2(z1 - z0, x1 - x0), cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  const wl = new THREE.Mesh(new THREE.BoxGeometry(L + .5, 1.4, .5), stoneWall); wl.position.set(cx, rise(cx, cz), cz); wl.rotation.y = a; scene.add(wl);
  const n = Math.floor(L / .25), bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(.012, .012, 1.1, 6), iron, n), mm = new THREE.Matrix4();
  for (let k = 0; k < n; k++) { const t = k / n, x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; mm.makeTranslation(x, rise(x, z) + 1.25, z); bars.setMatrixAt(k, mm); }
  scene.add(bars);
});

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
fetch(here('stones.json?v=2')).then(r => r.json()).then(d => {
  STONES = d.stones.filter(s => !s.tomb); REG = d.register.concat(d.stones.filter(s => s.tomb)); SRC = d.source;
  const im = new THREE.InstancedMesh(sg, slate, STONES.length), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color();
  let rnd = 7; const R = () => (rnd = (rnd * 16807) % 2147483647) / 2147483647;
  STONES.forEach((s, i) => {
    const w = Math.min(1.3, Math.max(.42, s.w * 1.15)), h = w * (.9 + R() * .5);
    e.set((R() - .5) * .14, -s.rot, (R() - .5) * .12);                           // old stones lean, a little, every way
    q.setFromEuler(e); m.compose(new THREE.Vector3(s.x, rise(s.x, s.z) - .05, s.z), q, new THREE.Vector3(w, h, 1)); im.setMatrixAt(i, m);
    const marble = s.year && s.year >= 1790 && R() < .55;                       // the later stones are often marble, the early ones slate
    c.set(marble ? 0xc9c6bd : 0x58606b).offsetHSL(0, 0, (R() - .5) * .08); im.setColorAt(i, c);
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
  const head = [s.code, s.n ? 'Whitmore No. ' + s.n : '', s.year].filter(Boolean).join(' · ');
  const words = s.text ? '<p class="ch-text">' + esc(s.text) + '</p>'
    : '<p class="ch-name">' + esc(s.name || 'A stone with no legible name') + '</p><p class="ch-none">' + (s.name ? 'Whitmore didn’t copy this one in 1878, or it was set up after him. The city’s list gives the name' + (s.name.includes(',') ? 's' : '') + (s.year ? ' and ' + s.year : '') + '.' : 'The city’s survey found the stone but could not read it.') + '</p>';
  card.innerHTML = '<button class="ch-x" aria-label="Close">×</button><p class="ch-no">' + esc(head || 'Not placed on the ground') + '</p>' + words + '<p class="ch-src">' + esc(SRC) + '</p>';
  card.hidden = false; card.querySelector('.ch-x').onclick = () => { card.hidden = true; };
}
let sayT = 0; function say_(t) { say.textContent = t; say.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => say.classList.remove('on'), 5000); }

/* ---------- finding a name ---------- */
const find = document.getElementById('ch-find'), q = document.getElementById('ch-q'), res = document.getElementById('ch-res');
document.getElementById('ch-search').onclick = () => { find.hidden = !find.hidden; if (!find.hidden) q.focus(); };
q.addEventListener('input', () => {
  const v = q.value.trim().toLowerCase(); if (v.length < 2) { res.innerHTML = ''; return; }
  const hits = STONES.map((s, i) => [s, i]).filter(([s]) => (s.name + ' ' + s.text + ' ' + s.code).toLowerCase().includes(v)).slice(0, 40)
    .concat(REG.filter(s => s.text.toLowerCase().includes(v)).slice(0, 20).map(s => [s, -1]));
  res.innerHTML = hits.map(([s, i]) => '<li><button data-i="' + i + '" data-n="' + s.n + '">' + esc(s.name || s.code || 'No. ' + s.n) + (s.year ? ' <span>' + s.year + '</span>' : '') + (i < 0 && !s.tomb ? ' <em>not found on the ground</em>' : '') + '</button></li>').join('') || '<li class="none">No stone with that in it.</li>';
  res.querySelectorAll('button').forEach(b => b.onclick = () => {
    const i = +b.dataset.i, s = i >= 0 ? STONES[i] : REG.find(r => r.n === +b.dataset.n); find.hidden = true; read(s);
    if (i >= 0) { walkTo = new THREE.Vector3(s.x - Math.sin(-s.rot) * 1.6, 0, s.z + Math.cos(-s.rot) * 1.6); lookAt = s; }
  });
});

/* ---------- looking and walking (the room follows your finger, as in the house) ---------- */
let yaw = 0, pitch = .1, tYaw = 0, tPitch = .1, walkTo = null, lookAt = null;
cam.position.set(80, 0, 104); yaw = tYaw = -.64;                              // in at the Charter Street gate, looking up the hill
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
window.CH = { rise, cam, STONES: () => STONES, tap, go(x, z) { cam.position.set(x, 0, z); walkTo = null; }, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; } };

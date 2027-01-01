/* The sandbox (21 Dec 2026, Marie: "a second experiment room... I want to give it to you as a sandbox. Every 3 days, I want you to
   experiment with something new. A new style, a new use of software to make 3D generations, just experiment.")
   A bare workroom through a door in Marie's 3D room. On the plinth in the middle stands the newest experiment; the board on the wall
   lists them all, and any one can be brought back onto the plinth. Each experiment is a module in assets/sandbox/ listed in
   experiments.json, exporting build(ctx) where ctx = { THREE, scene, group, place, load, say, tappable, cam, renderer, onFrame }.
   It builds into ctx.group (cleared between experiments) and may register a per-frame callback with ctx.onFrame(fn).
   RULE for experiments: build only into ctx.group, relative to ctx.plinth, and add nothing to ctx.scene or the camera, so the same
   module can also run in miniature in its glass case in the archive (lab/archive.html, assets/sandbox/archive.js).
   ?exp=001 opens the sandbox with that experiment on the plinth (the archive's cases send you here). */
import * as THREE from '../vendor/three/three.module.min.js';
import { GLTFLoader } from '../vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/three/meshopt_decoder.module.js';
import { RoomEnvironment } from '../vendor/three/RoomEnvironment.js';
import { decorate } from './room-decor.js?v=1';

const W = 4.2, H = 3.1, HALF = W / 2, EYE = 1.55;
const stage = document.getElementById('r3-stage'), bubble = document.getElementById('r3-say'), board = document.getElementById('sb-board');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .85;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0e0c0b);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .25;
const cam = new THREE.PerspectiveCamera(70, 1, .02, 60); cam.position.set(0, EYE, 1.75); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

/* ---------- the room: limewashed brick, a scrubbed board floor, work lights on a rail ---------- */
function canvasTex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = 4; return t;
}
const brick = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#8f877a'; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 16; r++) for (let k = -1; k < 9; k++) {
    const x = k * 64 + (r % 2) * 32, y = r * 32, t = 165 + Math.random() * 30;
    g.fillStyle = `rgb(${t},${t - 6},${t - 16})`; g.fillRect(x + 2, y + 2, 60, 28);
  }
  for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(60,50,40,${Math.random() * .06})`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); }
}, [5, 3.6]);
const boards = canvasTex(1024, 1024, (g, w, h) => {
  for (let i = 0; i < 12; i++) { const t = 120 + Math.random() * 25; g.fillStyle = `rgb(${t + 30},${t + 10},${t - 20})`; g.fillRect(i * w / 12, 0, w / 12, h);
    g.fillStyle = 'rgba(30,20,10,.6)'; g.fillRect(i * w / 12, 0, 2, h);
    for (let k = 0; k < 30; k++) { g.strokeStyle = `rgba(70,45,20,${Math.random() * .2})`; g.beginPath(); const x = i * w / 12 + Math.random() * w / 12; g.moveTo(x, 0); g.lineTo(x + 4, h); g.stroke(); } }
}, [1.4, 1.4]);
const walls = new THREE.MeshStandardMaterial({ map: brick, roughness: .95 });
for (const [x, z, ry] of [[0, -HALF, 0], [HALF, 0, -Math.PI / 2], [0, HALF, Math.PI], [-HALF, 0, Math.PI / 2]]) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(W, H), walls); m.position.set(x, H / 2, z); m.rotation.y = ry; m.receiveShadow = true; scene.add(m);
}
const fl = new THREE.Mesh(new THREE.PlaneGeometry(W, W), new THREE.MeshStandardMaterial({ map: boards, roughness: .7 }));
fl.rotation.x = -Math.PI / 2; fl.userData.floor = true; fl.receiveShadow = true; scene.add(fl);
const ce = new THREE.Mesh(new THREE.PlaneGeometry(W, W), new THREE.MeshStandardMaterial({ color: 0x24201c, roughness: 1 })); ce.rotation.x = Math.PI / 2; ce.position.y = H; scene.add(ce);
scene.add(new THREE.HemisphereLight(0xb8c0d0, 0x2a2018, .3));
const key = new THREE.SpotLight(0xffe2b8, 40, 9, .55, .5, 1.6); key.position.set(-.8, H - .1, .6); key.target.position.set(0, .9, -.4); key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
scene.add(key, key.target);
const rim = new THREE.SpotLight(0xa8c4ff, 18, 9, .6, .6, 1.6); rim.position.set(1.2, H - .1, -1.6); rim.target.position.set(0, .9, -.4); scene.add(rim, rim.target);
// the rail and its two lamps, as things you can see
const iron = new THREE.MeshStandardMaterial({ color: 0x222020, metalness: .7, roughness: .5 });
const rail = new THREE.Mesh(new THREE.BoxGeometry(3.2, .03, .03), iron); rail.position.set(0, H - .05, -.1); scene.add(rail);
for (const p of [key.position, rim.position]) { const c = new THREE.Mesh(new THREE.ConeGeometry(.09, .16, 20, 1, true), iron); c.position.copy(p); c.position.y -= .06; scene.add(c); }
// the plinth in the middle, where the newest experiment stands
const plinth = new THREE.Mesh(new THREE.CylinderGeometry(.45, .5, .7, 48), new THREE.MeshStandardMaterial({ color: 0x3a2e26, roughness: .6 }));
plinth.position.set(0, .35, -.4); plinth.castShadow = plinth.receiveShadow = true; scene.add(plinth);
const PLINTH_TOP = new THREE.Vector3(0, .7, -.4);

/* ---------- taps, words, models ---------- */
let sayT = 0;
function say(t, ms = 5200) { ms = Math.max(ms, t.length * 55); bubble.textContent = t;   // long notes stay long enough to read (tap to put them away)
  bubble.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => bubble.classList.remove('on'), ms); }
function tappable(obj, fn) { obj.traverse(o => { o.userData.tap = fn; }); }
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const load = url => loader.loadAsync(url).then(g => g.scene);
async function place(url, pos = PLINTH_TOP, opt = {}) {
  const o = await load(url); if (opt.scale) o.scale.setScalar(opt.scale); if (opt.ry) o.rotation.y = opt.ry;
  o.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; } });
  group.add(o); o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o), c = b.getCenter(new THREE.Vector3());
  o.position.set(pos.x - c.x, pos.y - b.min.y, pos.z - c.z); return o;
}
// the door back to Marie's room, on the back wall: a plain plank door, drawn here
const door = new THREE.Group();
const plank = new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: .7 });
for (let k = 0; k < 5; k++) { const p = new THREE.Mesh(new THREE.BoxGeometry(.18, 2.05, .04), plank); p.position.set(-.36 + k * .18, 1.03, 0); door.add(p); }
for (const y of [.35, 1.7]) { const b = new THREE.Mesh(new THREE.BoxGeometry(.92, .12, .05), plank); b.position.set(0, y, .03); door.add(b); }
const knob = new THREE.Mesh(new THREE.SphereGeometry(.035, 16, 12), new THREE.MeshStandardMaterial({ color: 0xb8893a, metalness: 1, roughness: .35 })); knob.position.set(.34, 1.0, .07); door.add(knob);
door.position.set(0, 0, HALF - .03); door.rotation.y = Math.PI; scene.add(door);
tappable(door, () => { say('Back to your room…'); setTimeout(() => { location.href = 'lab/marie-room-3d.html'; }, 500); });
// a second door, on the right wall: the archive, where every experiment stays in its own glass case (22 Dec 2026, Marie)
const door2 = door.clone(true); door2.position.set(HALF - .03, 0, .9); door2.rotation.y = -Math.PI / 2; scene.add(door2);
const plate = (() => { const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = '#b8893a'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#2a1a0c'; g.font = 'bold 34px Georgia'; g.textAlign = 'center'; g.fillText('ARCHIVE', 128, 44);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(.36, .09), new THREE.MeshStandardMaterial({ map: t, metalness: .6, roughness: .4 })); return m; })();
plate.position.set(HALF - .05, 2.2, .9); plate.rotation.y = -Math.PI / 2; scene.add(plate);
tappable(door2, () => { say('Into the archive…'); setTimeout(() => { location.href = 'lab/archive.html'; }, 500); });

// a third door, beside the looking glass (24 Dec 2026): the night shift's break room, where each session that makes a piece leaves
// something for the next (lab/night-shift.html, assets/nightshift/HOW-TO.md). The light's on in there.
const door3 = door.clone(true); door3.position.set(1.5, 0, -HALF + .03); door3.rotation.y = 0; scene.add(door3);
const plate3 = (() => { const c = document.createElement('canvas'); c.width = 320; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = '#e9dcb8'; g.fillRect(0, 0, 320, 64); g.fillStyle = '#2a1a0c'; g.font = 'bold 34px Georgia'; g.textAlign = 'center'; g.fillText('NIGHT SHIFT', 160, 44);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return new THREE.Mesh(new THREE.PlaneGeometry(.45, .09), new THREE.MeshStandardMaterial({ map: t, roughness: .8 })); })();
plate3.position.set(1.5, 2.2, -HALF + .05); scene.add(plate3);
const under = new THREE.Mesh(new THREE.PlaneGeometry(.88, .16), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, map: canvasTex(64, 64, (g, w, h) => { const l = g.createLinearGradient(0, 0, 0, h); l.addColorStop(0, 'rgba(255,206,130,.95)'); l.addColorStop(1, 'rgba(255,190,110,0)'); g.fillStyle = l; g.fillRect(0, 0, w, h); }) }));
under.rotation.x = -Math.PI / 2; under.position.set(1.5, .006, -HALF + .13); under.raycast = () => {}; scene.add(under);
tappable(door3, () => { say('In you go. Mind the marble.'); setTimeout(() => { location.href = 'lab/night-shift.html'; }, 500); });

// the room as Claude decorated it (22 Dec 2026, Marie: "decorate the space as you would like as an AI"): see room-decor.js
const decor = decorate({ THREE, scene, renderer, cam, say, tappable, W, H });

/* ---------- the experiments ---------- */
const group = new THREE.Group(); scene.add(group);
let frameFns = [], list = [];
function clearGroup() { frameFns = []; while (group.children.length) { const o = group.children.pop(); o.traverse(m => { if (m.geometry) m.geometry.dispose(); }); } }
async function show(e) {
  clearGroup();
  try {
    const mod = await import('./' + e.module + '?v=' + (e.v || 1));
    decor.showing(e);
    await mod.build({ THREE, scene, group, place, load, say, tappable, cam, renderer, plinth: PLINTH_TOP, calm, onFrame: fn => frameFns.push(fn) });
    say(e.title + ' · ' + e.date + (e.note ? '. ' + e.note : ''), 7000);
  } catch (err) { console.error(err); say('This one didn’t come together. The notes are on the board.'); }
}
function drawBoard() {
  board.hidden = false;
  const small = Math.min(innerWidth, innerHeight) < 700;
  board.innerHTML = '<h2><button type="button" class="sb-fold" aria-expanded="' + (!small) + '">Experiments (' + list.length + ') ' + (small ? '▾' : '▴') + '</button></h2><div class="sb-list"' + (small ? ' hidden' : '') + '>' + (list.length ? '<ol reversed>' + list.map((e, i) =>
    '<li><button type="button" data-i="' + i + '">' + e.title.replace(/</g, '&lt;') + '</button><small>' + e.date + (e.tools ? ' · ' + e.tools.replace(/</g, '&lt;') : '') + '</small></li>').join('') + '</ol>'
    : '<p>Nothing on the plinth yet. The first experiment arrives within three days.</p>') + '</div>';
  const fb = board.querySelector('.sb-fold'), lst = board.querySelector('.sb-list');
  fb.addEventListener('click', () => { lst.hidden = !lst.hidden; fb.setAttribute('aria-expanded', String(!lst.hidden)); fb.textContent = 'Experiments (' + list.length + ') ' + (lst.hidden ? '▾' : '▴'); });
  board.querySelectorAll('button[data-i]').forEach(b => b.addEventListener('click', () => show(list[+b.dataset.i])));
}
fetch('assets/sandbox/experiments.json?v=' + Date.now()).then(r => r.json()).then(j => {
  list = j.experiments || []; drawBoard(); decor.setStars(list, show);
  const want = new URLSearchParams(location.search).get('exp'), pick0 = want && list.find(e => e.id === want);
  if (list.length) show(pick0 || list[0]); else say('An empty workroom, a plinth, two work lights. Things will start turning up here.');
  document.documentElement.classList.add('r3-ready');
}).catch(() => { drawBoard(); document.documentElement.classList.add('r3-ready'); });
tappable(plinth, () => say(list.length ? list[0].title + '. Tap the board on the right to bring back an older one.' : 'Empty, for now.'));

/* ---------- looking and walking (as in Marie's room) ---------- */
let yaw = 0, pitch = -.05, tYaw = 0, tPitch = -.05, walkTo = null, down = null;
const ray = new THREE.Raycaster(), v2 = new THREE.Vector2();
// look by dragging; zoom with two fingers or the mouse wheel (22 Dec 2026, Marie: "I'd love the ability to zoom in on the heart")
let fov = 70, tFov = 70; const pts = new Map(); let pinch0 = null;
stage.addEventListener('pointerdown', e => { pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); stage.setPointerCapture(e.pointerId);
  if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch0 = { d: Math.hypot(a.x - b.x, a.y - b.y), fov: tFov }; down = null; return; }
  down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() }; });
stage.addEventListener('pointermove', e => { if (pts.has(e.pointerId)) pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pinch0 && pts.size >= 2) { const [a, b] = [...pts.values()]; tFov = THREE.MathUtils.clamp(pinch0.fov * pinch0.d / Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), 14, 100); return; }
  if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = tFov / 70; tYaw = down.yaw + dx * .005 * k; tPitch = THREE.MathUtils.clamp(down.pitch + dy * .004 * k, -1.1, 1.1); });
function lift(e) { pts.delete(e.pointerId); if (pts.size < 2) pinch0 = null; }
stage.addEventListener('pointerup', e => { lift(e); if (down && down.moved < 8 && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY); down = null; });
stage.addEventListener('pointercancel', e => { lift(e); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); tFov = THREE.MathUtils.clamp(tFov * Math.exp(e.deltaY * .0012), 14, 100); }, { passive: false });
// a "Look closer" button walks you up to the plinth and narrows the view onto the experiment; again to step back
const closer = document.createElement('button'); closer.type = 'button'; closer.className = 'sb-closer'; closer.textContent = 'Look closer';
document.body.appendChild(closer); let near = false;
closer.addEventListener('click', () => {
  near = !near; closer.textContent = near ? 'Step back' : 'Look closer';
  if (near) { const eye = new THREE.Vector3(0, 1.18, .62); walkTo = eye; tFov = 46; const d = new THREE.Vector3(0, PLINTH_TOP.y + .3, -.4).sub(eye); tYaw = 0; tPitch = Math.atan2(d.y, -d.z); }
  else { walkTo = new THREE.Vector3(0, EYE, 1.75); tFov = 70; tPitch = -.05; }
});
const turn = (h, t) => h + Math.round((t - h) / (2 * Math.PI)) * 2 * Math.PI;   // the short way round
if (window.StepBack) StepBack({ cam, min: 14, home: 70, max: 100, get: () => tFov, set: v => { tFov = v; },
  move: (x, z) => { walkTo = null; cam.position.set(THREE.MathUtils.clamp(x, -HALF + .3, HALF - .3), EYE, THREE.MathUtils.clamp(z, -HALF + .3, HALF - .3)); },
  reset: () => { near = false; closer.textContent = 'Look closer'; walkTo = new THREE.Vector3(0, EYE, 1.75); tFov = 70; tYaw = turn(0, tYaw); tPitch = -.05; } });
function tapAt(cx, cy) {
  const r = stage.getBoundingClientRect(); v2.set((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1); ray.setFromCamera(v2, cam);
  const hit = ray.intersectObjects(scene.children, true).find(h => h.object.visible); if (!hit) return;
  let o = hit.object; while (o && !o.userData.tap) o = o.parent;
  if (o && o.userData.tap) { o.userData.tap(hit); return; }
  if (hit.object.userData.floor) walkTo = new THREE.Vector3(THREE.MathUtils.clamp(hit.point.x, -HALF + .3, HALF - .3), EYE, THREE.MathUtils.clamp(hit.point.z, -HALF + .3, HALF - .3));
}
let last = performance.now();
function frame(now) {
  const dt = Math.min(.1, (now - last) / 1000); last = now;
  yaw += (tYaw - yaw) * .2; pitch += (tPitch - pitch) * .2; cam.rotation.set(pitch, yaw, 0);
  if (walkTo) { cam.position.lerp(walkTo, calm ? 1 : 1 - Math.pow(.02, dt)); if (cam.position.distanceTo(walkTo) < .01) walkTo = null; }
  fov += (tFov - fov) * (calm ? 1 : .15); if (Math.abs(cam.fov - fov) > .01) { cam.fov = fov; cam.updateProjectionMatrix(); }
  for (const f of frameFns) try { f(dt, now / 1000); } catch (e) {}
  decor.tick(dt, now / 1000);
  renderer.render(scene, cam); requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
window.SB = { scene, cam, show, list: () => list };

/* The archive (22 Dec 2026, Marie: "clearly there needs to be an archive in which to store all of the experiments"; "make the archive
   room for the experiments real"). A long gallery through the sandbox's right-hand door: glass cases on stands down both walls, one per
   experiment, oldest nearest the door. Each case runs its experiment live, in miniature, with a brass plate: number, title, date.
   Tap a plate to read the note; tap a case to take that experiment back to the sandbox plinth (lab/sandbox.html?exp=ID).
   Experiments must build only into ctx.group, relative to ctx.plinth (see sandbox.js), so they can run here unchanged.
   Only the cases near you run their per-frame motion, so a long gallery stays light on a phone. */
import * as THREE from '../vendor/three/three.module.min.js';
import { RoomEnvironment } from '../vendor/three/RoomEnvironment.js';

const W = 3.2, H = 3.0, EYE = 1.55, BAY = 1.35;
const stage = document.getElementById('r3-stage'), bubble = document.getElementById('r3-say');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0d0b0a);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .3;
const cam = new THREE.PerspectiveCamera(68, 1, .02, 80); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

let sayT = 0;
function say(t, ms = 6000) { bubble.textContent = t; bubble.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => bubble.classList.remove('on'), ms); }
function tappable(obj, fn) { obj.traverse(o => { o.userData.tap = fn; }); }
function canvasTex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = 4; return t;
}

/* ---------- the gallery: dark green panelled walls, a herringbone floor, picture lights over the cases ---------- */
let L = 6;   // the gallery's length, set once we know how many cases it needs
const green = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#2c3d33'; g.fillRect(0, 0, w, h);
  g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 6; g.strokeRect(20, 20, w - 40, h - 40); g.strokeStyle = 'rgba(255,255,255,.05)'; g.lineWidth = 2; g.strokeRect(26, 26, w - 52, h - 52);
  for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(0,0,0,${Math.random() * .06})`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); } });
const floorT = canvasTex(512, 512, (g, w, h) => { for (let y = 0; y < 16; y++) for (let x = 0; x < 8; x++) {
  const t = 95 + Math.random() * 30; g.fillStyle = `rgb(${t + 25},${t},${t - 25})`; g.save(); g.translate(x * 64 + (y % 2) * 32, y * 32);
  g.rotate((y % 2 ? 1 : -1) * Math.PI / 4); g.fillRect(-30, -8, 60, 16); g.restore(); } });
const group = new THREE.Group(); scene.add(group);
function buildRoom(len) {
  L = len; const HALF = W / 2;
  green.repeat.set(len / 1.2, H / 1.2);
  const wallM = new THREE.MeshStandardMaterial({ map: green, roughness: .9 });
  for (const [x, z, ry, w] of [[-HALF, len / 2, Math.PI / 2, len], [HALF, len / 2, -Math.PI / 2, len], [0, 0, 0, W], [0, len, Math.PI, W]]) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, H), wallM); m.position.set(x, H / 2, z); m.rotation.y = ry; scene.add(m); }
  floorT.repeat.set(W / 1.2, len / 1.2);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(W, len), new THREE.MeshStandardMaterial({ map: floorT, roughness: .6 }));
  fl.rotation.x = -Math.PI / 2; fl.position.z = len / 2; fl.userData.floor = true; scene.add(fl);
  const ce = new THREE.Mesh(new THREE.PlaneGeometry(W, len), new THREE.MeshStandardMaterial({ color: 0x1a1612, roughness: 1 })); ce.rotation.x = Math.PI / 2; ce.position.set(0, H, len / 2); scene.add(ce);
  // a dado rail and a skirting in walnut
  const wal = new THREE.MeshStandardMaterial({ color: 0x3a2212, roughness: .5 });
  for (const x of [-HALF + .01, HALF - .01]) for (const [y, h] of [[.9, .05], [.07, .14]]) {
    const r = new THREE.Mesh(new THREE.BoxGeometry(.03, h, len), wal); r.position.set(x, y, len / 2); scene.add(r); }
  scene.add(new THREE.HemisphereLight(0xd8d0c0, 0x302418, .9));
  // brass lamps down the middle of the ceiling
  for (let z = 1.2; z < len - .5; z += 2.2) { const p = new THREE.PointLight(0xffd9a8, 5, 5, 1.6); p.position.set(0, H - .35, z); scene.add(p);
    const sh = new THREE.Mesh(new THREE.SphereGeometry(.12, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xffe8c0, emissive: 0xffc078, emissiveIntensity: 1.2 })); sh.rotation.x = Math.PI; sh.position.set(0, H - .3, z); scene.add(sh); }
}

/* ---------- the door back to the sandbox, at the near end ---------- */
function backDoor() {
  const d = new THREE.Group(), plank = new THREE.MeshStandardMaterial({ color: 0x5a3a22, roughness: .7 });
  for (let k = 0; k < 5; k++) { const p = new THREE.Mesh(new THREE.BoxGeometry(.18, 2.05, .04), plank); p.position.set(-.36 + k * .18, 1.03, 0); d.add(p); }
  const knob = new THREE.Mesh(new THREE.SphereGeometry(.035, 16, 12), new THREE.MeshStandardMaterial({ color: 0xb8893a, metalness: 1, roughness: .35 })); knob.position.set(.34, 1, .05); d.add(knob);
  d.position.set(0, 0, .03); scene.add(d);
  tappable(d, () => { say('Back to the sandbox…'); setTimeout(() => { location.href = 'lab/sandbox.html'; }, 500); });
}

/* ---------- the cases ---------- */
const glassM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: .9, roughness: .05, thickness: .01, transparent: true, opacity: .25, depthWrite: false });
const mahog = new THREE.MeshStandardMaterial({ color: 0x4a2414, roughness: .45 });
const brassM = new THREE.MeshStandardMaterial({ color: 0xb8893a, metalness: 1, roughness: .35 });
const cases = [];   // { e, pos, frames: [], built }
function plateTex(e) {
  return canvasTex(512, 160, (g, w, h) => {
    g.fillStyle = '#c4974a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#6a4a1c'; g.lineWidth = 6; g.strokeRect(6, 6, w - 12, h - 12);
    g.fillStyle = '#2a1a0c'; g.textAlign = 'center'; g.font = 'bold 30px Georgia'; g.fillText('No. ' + e.id, w / 2, 48);
    g.font = 'italic 34px Georgia'; let t = e.title; while (g.measureText(t).width > w - 40 && t.length > 4) t = t.slice(0, -2) + '…'; g.fillText(t, w / 2, 96);
    g.font = '24px Georgia'; g.fillText(e.date, w / 2, 134);
  });
}
function makeCase(e, i) {
  const side = i % 2 ? 1 : -1, row = Math.floor(i / 2), z = 1.8 + row * BAY, x = side * (W / 2 - .45);
  const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = side > 0 ? Math.PI / 2 : -Math.PI / 2; scene.add(c);   /* the plate faces the aisle */
  // the stand: four turned legs, a deep base, a glass box with brass corners
  for (const [lx, lz] of [[-.28, -.2], [.28, -.2], [-.28, .2], [.28, .2]]) { const l = new THREE.Mesh(new THREE.CylinderGeometry(.022, .016, .7, 12), mahog); l.position.set(lx, .35, lz); c.add(l); }
  const base = new THREE.Mesh(new THREE.BoxGeometry(.66, .14, .5), mahog); base.position.y = .77; c.add(base);
  const box = new THREE.Mesh(new THREE.BoxGeometry(.62, .62, .46), glassM); box.position.y = .84 + .31; box.renderOrder = 2; c.add(box);
  for (const [bx, bz] of [[-.31, -.23], [.31, -.23], [-.31, .23], [.31, .23]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(.012, .62, .012), brassM); p.position.set(bx, 1.15, bz); c.add(p); }
  const lid = new THREE.Mesh(new THREE.BoxGeometry(.66, .03, .5), mahog); lid.position.y = 1.475; c.add(lid);
  // a picture light over each case
  const spot = new THREE.SpotLight(0xffe2b8, 6, 2.2, .7, .6, 1.5); spot.position.set(0, 2.2, .35); spot.target.position.set(0, 1.05, 0); c.add(spot, spot.target);
  // the plate, on the front of the base
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(.3, .094), new THREE.MeshStandardMaterial({ map: plateTex(e), metalness: .55, roughness: .4 }));
  plate.position.set(0, .77, -.252); plate.rotation.y = Math.PI; c.add(plate);
  tappable(plate, () => say('No. ' + e.id + ', ' + e.title + ' (' + e.date + '). ' + (e.note || ''), 11000));
  tappable(box, () => { say('Taking No. ' + e.id + ' back to the sandbox plinth…'); setTimeout(() => { location.href = 'lab/sandbox.html?exp=' + encodeURIComponent(e.id); }, 600); });
  const inner = new THREE.Group(); inner.rotation.y = Math.PI; c.add(inner);   // turned so each piece faces the aisle, as its plate does (25 Dec)
  const cs = { e, c, inner, frames: [], world: new THREE.Vector3() }; cases.push(cs);
  return cs;
}
// build an experiment into its case: let it build at full size around a plinth at the origin, then shrink it to fit the glass
async function fill(cs) {
  const sub = new THREE.Group(); cs.inner.add(sub);
  const ctx = { THREE, scene: sub, group: sub, plinth: new THREE.Vector3(0, 0, 0), say, tappable, calm, cam, renderer,
                place: async () => null, load: async () => new THREE.Group(), onFrame: fn => cs.frames.push(fn), archive: true };
  try {
    const mod = await import('./' + cs.e.module + '?v=' + (cs.e.v || 1));
    await mod.build(ctx);
  } catch (err) { console.error(err); }
  sub.updateMatrixWorld(true);
  const b = new THREE.Box3().setFromObject(sub);
  if (b.isEmpty()) return;
  const sz = b.getSize(new THREE.Vector3()), k = Math.min(.52 / Math.max(sz.x, .01), .56 / Math.max(sz.y, .01), .4 / Math.max(sz.z, .01), 1);
  sub.scale.setScalar(k); sub.updateMatrixWorld(true);
  const b2 = new THREE.Box3().setFromObject(sub), c2 = b2.getCenter(new THREE.Vector3());
  // in the case's own frame: centred, standing on the base
  const inv = new THREE.Matrix4().copy(cs.inner.matrixWorld).invert(), lo = b2.min.clone().applyMatrix4(inv), cc = c2.clone().applyMatrix4(inv);
  sub.position.x -= cc.x; sub.position.z -= cc.z; sub.position.y += .845 - lo.y;
  cs.c.getWorldPosition(cs.world);
}

/* ---------- looking, walking, zooming (as in the sandbox) ---------- */
let yaw = Math.PI, pitch = -.12, tYaw = Math.PI, tPitch = -.12, walkTo = null, down = null, fov = 68, tFov = 68;
cam.position.set(0, EYE, .45);
const ray = new THREE.Raycaster(), v2 = new THREE.Vector2(), pts = new Map(); let pinch0 = null;
stage.addEventListener('pointerdown', e => { pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); stage.setPointerCapture(e.pointerId);
  if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch0 = { d: Math.hypot(a.x - b.x, a.y - b.y), fov: tFov }; down = null; return; }
  down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() }; });
stage.addEventListener('pointermove', e => { if (pts.has(e.pointerId)) pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pinch0 && pts.size >= 2) { const [a, b] = [...pts.values()]; tFov = THREE.MathUtils.clamp(pinch0.fov * pinch0.d / Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), 14, 100); return; }
  if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = tFov / 68; tYaw = down.yaw + dx * .005 * k; tPitch = THREE.MathUtils.clamp(down.pitch + dy * .004 * k, -1.1, 1.1); });
function lift(e) { pts.delete(e.pointerId); if (pts.size < 2) pinch0 = null; }
stage.addEventListener('pointerup', e => { lift(e); if (down && down.moved < 8 && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY); down = null; });
stage.addEventListener('pointercancel', e => { lift(e); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); tFov = THREE.MathUtils.clamp(tFov * Math.exp(e.deltaY * .0012), 14, 100); }, { passive: false });
const turn = (h, t) => h + Math.round((t - h) / (2 * Math.PI)) * 2 * Math.PI;   // the short way round
if (window.StepBack) StepBack({ cam, min: 14, home: 68, max: 100, get: () => tFov, set: v => { tFov = v; },
  move: (x, z) => { walkTo = null; cam.position.set(THREE.MathUtils.clamp(x, -W / 2 + .9, W / 2 - .9), EYE, THREE.MathUtils.clamp(z, .45, L - .4)); },
  reset: () => { walkTo = new THREE.Vector3(0, EYE, .45); tFov = 68; tYaw = turn(Math.PI, tYaw); tPitch = -.12; } });
function tapAt(cx, cy) {
  const r = stage.getBoundingClientRect(); v2.set((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1); ray.setFromCamera(v2, cam);
  const hit = ray.intersectObjects(scene.children, true).find(h => h.object.visible); if (!hit) return;
  let o = hit.object; while (o && !o.userData.tap) o = o.parent;
  if (o && o.userData.tap) { o.userData.tap(hit); return; }
  if (hit.object.userData.floor) walkTo = new THREE.Vector3(THREE.MathUtils.clamp(hit.point.x, -W / 2 + .9, W / 2 - .9), EYE, THREE.MathUtils.clamp(hit.point.z, .5, L - .4));
}
let last = performance.now();
function frame(now) {
  const dt = Math.min(.1, (now - last) / 1000); last = now;
  yaw += (tYaw - yaw) * .2; pitch += (tPitch - pitch) * .2; cam.rotation.set(pitch, yaw, 0);
  fov += (tFov - fov) * (calm ? 1 : .15); if (Math.abs(cam.fov - fov) > .01) { cam.fov = fov; cam.updateProjectionMatrix(); }
  if (walkTo) { cam.position.lerp(walkTo, calm ? 1 : 1 - Math.pow(.02, dt)); if (cam.position.distanceTo(walkTo) < .01) walkTo = null; }
  for (const cs of cases) if (cs.frames.length && cs.world.distanceTo(cam.position) < 4.5) for (const f of cs.frames) try { f(dt, now / 1000); } catch (e) {}
  renderer.render(scene, cam); requestAnimationFrame(frame);
}

/* ---------- open: one case per experiment, oldest first, nearest the door ---------- */
fetch('assets/sandbox/experiments.json?v=' + Date.now()).then(r => r.json()).then(async j => {
  const list = (j.experiments || []).slice().sort((a, b) => a.id.localeCompare(b.id));
  buildRoom(Math.max(5, 1.6 + Math.ceil(Math.max(1, list.length) / 2) * BAY + 1.2)); backDoor();
  if (!list.length) say('Empty cases, polished and waiting.');
  else say(list.length === 1 ? 'One case so far. Tap its plate to read about it, or the glass to take it back to the plinth.' : list.length + ' experiments, oldest by the door. Tap a plate to read it, the glass to take it to the plinth.');
  for (let i = 0; i < Math.max(2, list.length); i++) {
    const e = list[i] || { id: '—', title: 'Waiting', date: 'next', note: 'The next experiment goes here.' };
    const cs = makeCase(e, i); if (list[i]) fill(cs);
  }
  document.documentElement.classList.add('r3-ready');
  requestAnimationFrame(frame);
}).catch(err => { console.error(err); say('The archive’s catalogue didn’t arrive. Try again in a moment.'); requestAnimationFrame(frame); });
window.AR = { scene, cam, cases, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; }, go(x, z) { cam.position.set(x, EYE, z); walkTo = null; } };

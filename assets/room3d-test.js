/* Marie's room in real 3D: the test run (21 Dec 2026, Marie: "I kind of want 3D models to begin with... We could do a test run").
   Everything in the room is a real model (tools/props_guest.py, tools/props_specimens.py, exported with PEC_GLB=1), so nothing turns
   to paper when you look at it from the side. Look around by dragging or by turning the iPad; tap the floor to walk there; tap things. */
import * as THREE from './vendor/three/three.module.min.js';
import { GLTFLoader } from './vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/three/meshopt_decoder.module.js';
import { RoomEnvironment } from './vendor/three/RoomEnvironment.js';

const M = 'assets/3d/', W = 3.4, WH = W * 820 / 824, HALF = W / 2, EYE = 1.55, V = '?v=2';
const stage = document.getElementById('r3-stage'), bubble = document.getElementById('r3-say');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- renderer, scene, camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x120c0a);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .35;
const cam = new THREE.PerspectiveCamera(72, 1, .02, 40); cam.position.set(0, EYE, 1.15);   // start back by the door, so the room is in view (Marie, 21 Dec)
cam.rotation.order = 'YXZ';   // turn, then tilt: never roll (22 Dec, Marie: the view went diagonal; this line had slipped into the comment above)
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

/* ---------- light: the oil lamp on the nightstand, the window's cool light, a little fill ---------- */
scene.add(new THREE.HemisphereLight(0x8a90a8, 0x2a1a10, .55));
const lampLight = new THREE.PointLight(0xffb066, 9, 7, 1.6); scene.add(lampLight);
const winLight = new THREE.PointLight(0x9fb4d8, 3, 6, 1.8); winLight.position.set(1.45, 2.1, -.2); scene.add(winLight);

/* ---------- the room: the same papered walls as the 2D room, now a real box you stand in ---------- */
const tl = new THREE.TextureLoader();
function tex(url, srgb = true) { const t = tl.load(url); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
const wallFaces = { front: [0, 0, -HALF, 0], right: [HALF, 0, 0, -Math.PI / 2], back: [0, 0, HALF, Math.PI], left: [-HALF, 0, 0, Math.PI / 2] };
const wall = new URLSearchParams(location.search).get('wall') || 'damask';
// the right wall's painted shelves come off (the real shelves stand lower, at eye height, so you can see into the jars): plain paper from
// the front wall, which is papered the same, laid over them with soft edges
function clearShelves(wall) {
  const c = document.createElement('canvas'); c.width = 824; c.height = 820; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const a = new Image(), b = new Image(); let n = 0;
  const go = () => { if (++n < 2) return; const g = c.getContext('2d'); g.drawImage(a, 0, 0);
    const P = [410, 96, 420, 310], pc = document.createElement('canvas'); pc.width = P[2]; pc.height = P[3]; const pg = pc.getContext('2d');
    pg.drawImage(b, P[0], P[1], P[2], P[3], 0, 0, P[2], P[3]); pg.globalCompositeOperation = 'destination-in';
    const f = 22; for (const [x0, y0, x1, y1] of [[0, 0, f, 0], [P[2], 0, P[2] - f, 0], [0, 0, 0, f], [0, P[3], 0, P[3] - f]]) {
      const gr = pg.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,1)'); pg.fillStyle = gr; pg.fillRect(0, 0, P[2], P[3]); }
    g.drawImage(pc, P[0], P[1]); t.needsUpdate = true; };
  a.onload = b.onload = go; a.src = 'assets/society/gwall-' + wall + '-right.webp?v=5'; b.src = 'assets/society/gwall-' + wall + '-front.webp?v=5';
  return t;
}
for (const [face, [x, , z, ry]] of Object.entries(wallFaces)) {
  const map = face === 'right' ? clearShelves(wall) : tex('assets/society/gwall-' + wall + '-' + face + '.webp?v=5');
  const m = new THREE.Mesh(new THREE.PlaneGeometry(W, WH), new THREE.MeshStandardMaterial({ map, roughness: .9, alphaTest: .5 }));
  m.position.set(x, WH / 2, z); m.rotation.y = ry; m.userData.face = face; scene.add(m);
}
// a point on a wall picture (824 x 820 design pixels) -> the world
function onWall(face, px, py, out = .0) {
  const u = px / 824 * W - HALF, y = WH - py / 820 * WH, [x, , z, ry] = wallFaces[face];
  const v = new THREE.Vector3(u, y, out).applyAxisAngle(new THREE.Vector3(0, 1, 0), ry); return v.add(new THREE.Vector3(x, 0, z));
}
// floor: wide oak boards; ceiling: dark plaster
(function () {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d');
  for (let i = 0; i < 16; i++) {
    const tone = 70 + Math.floor(Math.random() * 22); g.fillStyle = `rgb(${tone + 18},${tone - 8},${tone - 38})`; g.fillRect(i * 64, 0, 64, 1024);
    for (let k = 0; k < 40; k++) { g.strokeStyle = `rgba(30,15,5,${Math.random() * .25})`; g.beginPath(); const x = i * 64 + Math.random() * 64; g.moveTo(x, 0); g.bezierCurveTo(x + 6, 300, x - 6, 700, x + 3, 1024); g.stroke(); }
    g.fillStyle = 'rgba(15,8,4,.8)'; g.fillRect(i * 64, 0, 2, 1024); g.fillRect(i * 64, (i * 377) % 1024, 64, 2);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.6, 1.6);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(W, W), new THREE.MeshStandardMaterial({ map: t, roughness: .55 }));
  fl.rotation.x = -Math.PI / 2; fl.userData.floor = true; scene.add(fl);
  const ce = new THREE.Mesh(new THREE.PlaneGeometry(W, W), new THREE.MeshStandardMaterial({ color: 0x2a2320, roughness: 1 }));
  ce.rotation.x = Math.PI / 2; ce.position.y = WH; scene.add(ce);
})();
// the sky behind the window glass (the guest rooms look east over the harbour): its colour by the Boston hour
(function () {
  const h = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date());
  const [top, bot] = h >= 7 && h < 16 ? ['#8fb4d8', '#c9dbe6'] : h >= 16 && h < 18 ? ['#2b2a5a', '#e48a5a'] : h >= 5 && h < 7 ? ['#5b5a8a', '#f2c890'] : ['#0b1228', '#1d2a4e'];
  const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, top); gr.addColorStop(1, bot); g.fillStyle = gr; g.fillRect(0, 0, 256, 512);
  if (top === '#0b1228') for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(255,255,240,${Math.random()})`; g.fillRect(Math.random() * 256, Math.random() * 380, 1.4, 1.4); }
  g.fillStyle = '#1a1c24'; for (let x = 0; x < 256; x += 18) { const hh = 40 + Math.random() * 70; g.fillRect(x, 512 - hh, 16, hh); }   // rooftops toward the harbour
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 2.6), new THREE.MeshBasicMaterial({ map: t }));
  const p = onWall('right', 178, 278, -.6); sky.position.copy(p); sky.rotation.y = -Math.PI / 2; scene.add(sky);
})();

/* ---------- things you can tap ---------- */
const taps = [];   // [object, fn]
function tappable(obj, fn) { taps.push([obj, fn]); obj.traverse(o => { o.userData.tap = fn; }); }
let sayT = 0;
function say(t) { bubble.textContent = t; bubble.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => bubble.classList.remove('on'), 4600); }
const pick = (k, l) => { let i = 0; try { i = +sessionStorage.getItem('r3-' + k) || 0; sessionStorage.setItem('r3-' + k, i + 1); } catch (e) {} return l[i % l.length]; };

/* ---------- the models ---------- */
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const cache = {};
function load(name) { return cache[name] || (cache[name] = loader.loadAsync(M + name + '.glb' + V).then(g => {
  // Blender's bump came across as a 'normal map' made from the grey detail picture, which streaks the wood: drop it
  g.scene.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.normalMap) { m.normalMap = null; m.needsUpdate = true; } }); });
  return g.scene; })); }
function bounds(o) { return new THREE.Box3().setFromObject(o); }
// put a model on the floor (or a surface) at x, z, turned to face into the room; `against` pushes its back to that wall
async function place(name, x, y, z, ry = 0, opt = {}) {
  const src = await load(name), o = src.clone(true); o.rotation.y = ry;
  if (opt.scale) o.scale.setScalar(opt.scale);
  scene.add(o); o.updateMatrixWorld(true);
  const b = bounds(o), c = b.getCenter(new THREE.Vector3());
  o.position.set(x - c.x, y - b.min.y, z - c.z);
  if (opt.against) { o.updateMatrixWorld(true); const b2 = bounds(o);
    if (opt.against === 'front') o.position.z += (-HALF + .01) - b2.min.z;
    if (opt.against === 'back') o.position.z += (HALF - .01) - b2.max.z;
    if (opt.against === 'left') o.position.x += (-HALF + .01) - b2.min.x;
    if (opt.against === 'right') o.position.x += (HALF - .01) - b2.max.x; }
  o.updateMatrixWorld(true); return o;
}
const topOf = o => bounds(o).max.y;
// keep a model wholly inside the walls (22 Dec, Marie: the gramophone's horn poked through the wall)
function keepInside(o, pad = .03) {
  o.updateMatrixWorld(true); const b = bounds(o);
  if (b.max.x > HALF - pad) o.position.x -= b.max.x - (HALF - pad); if (b.min.x < -HALF + pad) o.position.x += (-HALF + pad) - b.min.x;
  if (b.max.z > HALF - pad) o.position.z -= b.max.z - (HALF - pad); if (b.min.z < -HALF + pad) o.position.z += (-HALF + pad) - b.min.z;
  o.updateMatrixWorld(true); return o;
}

(async function furnish() {
  const R = Math.PI;
  // front wall: the bed, head to the wall, seen from its foot; the nightstand and lamp to its right
  // 21 Dec 2026 (Marie): the bed becomes low Middle Eastern sectional seating, a majlis: a long section on the front wall, a shorter one
  // turning the corner along the right-hand side, and a brass tray table on its stand in front (tools/props_majlis.py)
  const ml = await place('majlis-long', 0, 0, -1.2, 0, { against: 'front' });
  const ms = await place('majlis-short', -1.2, 0, -.3, R / 2, { against: 'left' });
  const sit = () => say(pick('majlis', ['Sink in. The cushions are stuffed with wool, and they win.', 'Kilim, woven in madder and indigo. Lean back; the wall holds you.', 'Low seats, so the talk goes on longer. That’s the idea.']));
  tappable(ml, sit); tappable(ms, sit);
  const tray = await place('sini', -.3, 0, -.35, 0);
  tappable(tray, () => say(pick('sini', ['Coffee with cardamom, in cups the size of thimbles. Shake the cup when you’ve had enough.', 'An engraved brass tray on a folding stand. It hums if you tap the rim.'])));
  const ns = await place('nightstand', 1.25, 0, -1.4, 0, { against: 'front' });
  tappable(ns, () => say('The nightstand. The drawer sticks. It always has.'));
  const nb = bounds(ns), lamp = await place('lamp-oil', (nb.min.x + nb.max.x) / 2, topOf(ns), (nb.min.z + nb.max.z) / 2);
  const lb = bounds(lamp); lampLight.position.set((lb.min.x + lb.max.x) / 2, lb.min.y + (lb.max.y - lb.min.y) * .55, (lb.min.z + lb.max.z) / 2 + .05);
  let lit = true;
  tappable(lamp, () => { lit = !lit; lampLight.intensity = lit ? 9 : 0; say(lit ? 'There. Light.' : 'Dark. Your eyes will catch up. So will whatever else is in here.'); });
  // left wall: the writing desk; the stove in the front-left corner
  const desk = await place('desk', -1.0, 0, 1.2, R, { against: 'back' });
  tappable(desk, () => say(pick('desk', ['Write home. Or don’t. Nobody here will tell.', 'The ink is real. The blotter remembers everything written on it.'])));
  const stove = await place('stove', -1.25, 0, -1.25, R / 4);
  // feed it (22 Dec 2026, Marie: "Little stove tells me to feed it, but it's not doing anything"): each tap puts a scoop of coal in;
  // the fire behind its door glows up, lights the corner, crackles, and settles back over a minute or so
  const sb = bounds(stove), sc = sb.getCenter(new THREE.Vector3());
  const toRoom = new THREE.Vector3(-sc.x, 0, -sc.z).normalize();          // the stove's door faces into the room
  const glowAt = new THREE.Vector3(sc.x, sb.min.y + (sb.max.y - sb.min.y) * .32, sc.z).addScaledVector(toRoom, Math.min(sb.max.x - sb.min.x, sb.max.z - sb.min.z) * .52);
  const ember = new THREE.Mesh(new THREE.CircleGeometry(.07, 24), new THREE.MeshBasicMaterial({ color: 0xff7a26, transparent: true, opacity: 0, depthWrite: false }));
  ember.position.copy(glowAt); ember.lookAt(glowAt.clone().add(toRoom)); scene.add(ember);
  const fireLight = new THREE.PointLight(0xff8a3a, 0, 4.5, 1.8); fireLight.position.copy(glowAt).addScaledVector(toRoom, .12); scene.add(fireLight);
  stoveFire.ember = ember; stoveFire.light = fireLight;
  tappable(stove, () => {
    stoveFire.heat = Math.min(1, stoveFire.heat + .45); crackle(1.2 + stoveFire.heat);
    say(stoveFire.heat > .95 ? pick('stoveh', ['Roaring. That’s enough; it gets ideas.', 'Any more and it’ll want the curtains.']) :
        pick('stovef', ['A scoop of coal. It takes it with a little rumble, like a cat.', 'There. Hear it? That’s the purr.', 'Fed. It’ll settle down in a minute and want more.']));
  });
  // back wall: the dresser under the mirror, the gramophone on it; the plant by the door
  const dr = await place('dresser', 1.0, 0, 1.2, R, { against: 'back' });
  tappable(dr, () => say('Your dresser. The bottom drawer is for things you don’t want to see again.'));
  const db = bounds(dr); const gr = await place('gramophone', (db.min.x + db.max.x) / 2 + .1, topOf(dr), (db.min.z + db.max.z) / 2, R - .5, { scale: .8 }); keepInside(gr, .05);
  tappable(gr, () => say('A gramophone. It plays one waltz, and not always the one you put on.'));
  // a real door, modelled (21 Dec 2026, Marie: the painted door's grain was blurry): six panels in mahogany, its frame and transom, brass
  // with patina; it stands over the painted one, and opens back to the study
  const door = await place('door-six-panel', 0, 0, 1.5, R, { against: 'back' });
  tappable(door, () => { say('Back to the study…'); setTimeout(() => { location.href = 'index.html?room=study'; }, 500); });
  const ivy = await place('ivyplant', 1.4, 0, .1, -R / 2);
  tappable(ivy, () => say('Ivy. It’s been trying to reach the window for a year.'));
  // a second door, on the left wall: into the sandbox (21 Dec 2026, Marie: "a series of experiment rooms")
  const sbd = await place('door-six-panel', -HALF, 0, .7, R / 2, { against: 'left', scale: .86 });
  tappable(sbd, () => { say('Into the sandbox…'); setTimeout(() => { location.href = 'lab/sandbox.html'; }, 500); });
  // right wall: the window, and two real shelves of specimens where the painted ones were
  await jars();
  document.documentElement.classList.add('r3-ready');
})().catch(e => { console.error(e); say('Something in the room didn’t arrive. Try again in a moment.'); });

/* ---------- the specimens: real objects in real jars ---------- */
const SPECS = [['cabinet-key', 'key', 'The key to the cabinet'], ['splinter', 'splinter', 'A splinter of Pickwick floor'], ['notebook', 'notebook', 'A policeman’s notebook'],
  ['spiders', 'spiders', 'Spiders in a pillbox'], ['lantern', 'lantern', 'A sentry’s lantern'], ['orange-oil', 'orange-oil', 'A phial of orange oil'],
  ['teeth', 'teeth', 'A set of false teeth'], ['broom', 'broom', 'A broom handle'], ['dime', 'dime', 'A worn dime'], ['spectacles', 'spectacles', 'Petunia’s amber spectacles']];
function foundSet() {
  const f = {}; let all = /[?&]all=1/.test(location.search);
  try { if (localStorage.getItem('pec-curator') === '1') all = true; Object.assign(f, JSON.parse(localStorage.getItem('pec-specimens') || '{}')); } catch (e) {}
  try { const m = JSON.parse(localStorage.getItem('pec-member-info') || 'null'); if (m && m.jars) Object.assign(f, m.jars); } catch (e) {}
  return id => all || !!f[id];
}
async function jars() {
  const has = foundSet(), shelfWood = new THREE.MeshStandardMaterial({ color: 0x4a2c18, roughness: .6 });
  const name = (() => { try { return (JSON.parse(localStorage.getItem('pec-member-info') || '{}').name) || 'Marie'; } catch (e) { return 'Marie'; } })();
  // the brass plate over the shelves, lettered
  const c = document.createElement('canvas'); c.width = 512; c.height = 72; const g = c.getContext('2d');
  g.fillStyle = '#b8924a'; g.fillRect(0, 0, 512, 72); g.strokeStyle = '#6a4a1c'; g.lineWidth = 6; g.strokeRect(3, 3, 506, 66);
  g.fillStyle = '#3a2414'; g.font = 'italic 34px "IM Fell English", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Specimens of ' + name, 256, 38);
  const pt = new THREE.CanvasTexture(c); pt.colorSpace = THREE.SRGBColorSpace;
  const plate = new THREE.Mesh(new THREE.PlaneGeometry(.96, .96 * 72 / 512), new THREE.MeshStandardMaterial({ map: pt, metalness: .6, roughness: .35 }));
  plate.position.copy(onWall('right', 616, 392)); plate.position.x -= .008; plate.rotation.y = -Math.PI / 2; scene.add(plate);
  for (const [row, py] of [[0, 494], [1, 588]]) {   // 1.35 m and 0.96 m: just under eye height, so you look into the jars
    const a = onWall('right', 432, py), b = onWall('right', 800, py);
    const board = new THREE.Mesh(new THREE.BoxGeometry(.22, .03, Math.abs(b.z - a.z) + .06), shelfWood);
    board.position.set(HALF - .11, a.y - .015, (a.z + b.z) / 2); scene.add(board);
    for (let k = 0; k < 5; k++) {
      const i = row * 5 + k, [id, model, label] = SPECS[i], got = has(id);
      const z = a.z + (b.z - a.z) * (k + .5) / 5, x = HALF - .12;
      const jar = await place('spec-jar', x, a.y, z, -Math.PI / 2 + (k - 2) * .12, { scale: 1.7 });
      let thing = null;
      if (got) {
        thing = await place('spec-' + model, x, a.y + .006, z, -Math.PI / 2 + k * .7);
        const tb = bounds(thing), sz = tb.getSize(new THREE.Vector3()), fit = Math.min(2.6, .1 / Math.max(sz.x, sz.z), .14 / sz.y);   // fills the glass, life-size or a little larger, so it reads across the room
        if (Math.abs(fit - 1) > .02) { thing.scale.multiplyScalar(fit); thing.updateMatrixWorld(true); const t2 = bounds(thing); thing.position.y += a.y + .006 - t2.min.y; const cc = t2.getCenter(new THREE.Vector3()); thing.position.x += x - cc.x; thing.position.z += z - cc.z; }
      }
      const fn = got ? () => say(label + '. ' + pick('jar', ['Yours, fair and square.', 'Labelled in your hand. Mostly legible.', 'Dust it now and then.'])) : () => say('Empty. Something belongs in it.');
      tappable(jar, fn); if (thing) tappable(thing, fn);
    }
  }
  tappable(scene.children.find(o => o.userData.face === 'right'), () => say(pick('win', ['The harbour, and the masts. Some of those ships have been tied up since before I was born.', 'Rooftops all the way to the water.', 'Something on the roof opposite is watching the moon. Let it.'])));
  // the back wall: the door really opens, back to the study (Marie, 21 Dec: it only talked); the mirror beside it talks
  tappable(scene.children.find(o => o.userData.face === 'back'), (hit) => {
    const px = hit && hit.uv ? hit.uv.x * 824 : 412;
    if (px < 280 || px > 545) say('The mirror works, mostly. Don’t wave at it.');
  });
}

/* ---------- looking and walking ---------- */
let yaw = 0, pitch = .12, tYaw = 0, tPitch = .12, fov = 72, walkTo = null;
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
const ptrs = new Map(); let down = null, pinch0 = 0, fov0 = fov;
stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptrs.size === 1) down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() };
  if (ptrs.size === 2) { const [p, q] = [...ptrs.values()]; pinch0 = Math.hypot(p[0] - q[0], p[1] - q[1]); fov0 = fov; down = null; } });
stage.addEventListener('pointermove', e => { if (!ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptrs.size === 2) { const [p, q] = [...ptrs.values()]; fov = THREE.MathUtils.clamp(fov0 * pinch0 / Math.max(20, Math.hypot(p[0] - q[0], p[1] - q[1])), 30, 105); return; }
  if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = cam.fov / stage.clientHeight * Math.PI / 180;
  tYaw = down.yaw - dx * k; tPitch = THREE.MathUtils.clamp(down.pitch - dy * k, -1.2, 1.2); });   // the room follows your finger, like pulling a picture (Marie, 21 Dec)
function up(e) { ptrs.delete(e.pointerId); if (down && down.moved < 8 && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY); down = null; }
stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', e => { ptrs.delete(e.pointerId); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); fov = THREE.MathUtils.clamp(fov + e.deltaY * .03, 30, 105); }, { passive: false });
const turn = (h, t) => h + Math.round((t - h) / (2 * Math.PI)) * 2 * Math.PI;   // the short way round
if (window.StepBack) StepBack({ cam, min: 30, home: 72, max: 105, get: () => fov, set: v => { fov = v; },
  move: (x, z) => { walkTo = null; cam.position.set(THREE.MathUtils.clamp(x, -HALF + .3, HALF - .3), EYE, THREE.MathUtils.clamp(z, -HALF + .3, HALF - .3)); },
  reset: () => { walkTo = new THREE.Vector3(0, EYE, 1.15); fov = 72; if (!gyro) { tYaw = turn(0, tYaw); tPitch = .12; } } });
function tapAt(cx, cy) {
  const r = stage.getBoundingClientRect(); ndc.set((cx - r.left) / r.width * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, cam); const hit = ray.intersectObjects(scene.children, true)[0]; if (!hit) return;
  if (hit.object.userData.floor) {     // walk there, keeping clear of the walls
    walkTo = new THREE.Vector3(THREE.MathUtils.clamp(hit.point.x, -HALF + .3, HALF - .3), EYE, THREE.MathUtils.clamp(hit.point.z, -HALF + .3, HALF - .3)); return; }
  if (hit.object.userData.tap) hit.object.userData.tap(hit);
}

/* the iPad's own turning: the camera follows the device (the standard device-orientation sum), started from where you were looking */
let gyro = null, gyroBase = null;
const zee = new THREE.Vector3(0, 0, 1), q1 = new THREE.Quaternion(-Math.sqrt(.5), 0, 0, Math.sqrt(.5)), euler = new THREE.Euler(), q0 = new THREE.Quaternion();
function onOrient(e) { if (e.alpha == null) return; gyro = e; }
const gyroBtn = document.getElementById('r3-gyro');
if (window.DeviceOrientationEvent && 'ontouchstart' in window) {
  gyroBtn.hidden = false;
  gyroBtn.addEventListener('click', async () => {
    if (gyroBase !== null || gyro) { removeEventListener('deviceorientation', onOrient); gyro = null; gyroBase = null; gyroBtn.textContent = 'Look with the iPad'; return; }
    try { if (DeviceOrientationEvent.requestPermission && (await DeviceOrientationEvent.requestPermission()) !== 'granted') return say('The iPad said no. Drag to look instead.'); } catch (e) {}
    addEventListener('deviceorientation', onOrient); gyroBase = 'pending'; gyroBtn.textContent = 'Stop following the iPad';
  });
}
function deviceQuat(e) {
  const a = THREE.MathUtils.degToRad(e.alpha), b = THREE.MathUtils.degToRad(e.beta), g = THREE.MathUtils.degToRad(e.gamma);
  const o = THREE.MathUtils.degToRad((screen.orientation && screen.orientation.angle) || window.orientation || 0);
  euler.set(b, a, -g, 'YXZ'); const q = new THREE.Quaternion().setFromEuler(euler); q.multiply(q1); q.multiply(q0.setFromAxisAngle(zee, -o)); return q;
}

const clock = new THREE.Clock();
const stoveFire = { heat: 0, ember: null, light: null };
let actx = null;
function crackle(k) {     // a few dry pops over a low rumble, made here, no file
  try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
  const t0 = actx.currentTime, len = 1.4, buf = actx.createBuffer(1, actx.sampleRate * len, actx.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < d.length; i++) { const t = i / actx.sampleRate; d[i] = (Math.random() * 2 - 1) * .05 * Math.exp(-t * 1.5) * k * .5; }
  for (let p = 0; p < 9 * k; p++) { const at = Math.floor(Math.random() * d.length * .8); for (let j = 0; j < 220; j++) d[at + j] += (Math.random() * 2 - 1) * .5 * Math.exp(-j / 40); }
  const src = actx.createBufferSource(), f = actx.createBiquadFilter(), g = actx.createGain();
  src.buffer = buf; f.type = 'lowpass'; f.frequency.value = 2600; g.gain.value = .5; src.connect(f).connect(g).connect(actx.destination); src.start(t0);
}
function frame() {
  if (stoveFire.light) {     // the fire settles back over about a minute, with a flicker while it's going
    stoveFire.heat = Math.max(0, stoveFire.heat - .00028);
    const fl = stoveFire.heat * (calm ? 1 : .85 + .15 * Math.sin(performance.now() / 90) * Math.sin(performance.now() / 233));
    stoveFire.light.intensity = 6 * fl; stoveFire.ember.material.opacity = Math.min(.9, fl * 1.1);
  }
  const dt = Math.min(clock.getDelta(), .05), ease = calm ? 1 : 1 - Math.pow(.0005, dt);
  if (walkTo) { cam.position.lerp(walkTo, calm ? 1 : 1 - Math.pow(.02, dt)); if (cam.position.distanceTo(walkTo) < .01) walkTo = null; }
  cam.fov += (fov - cam.fov) * ease; cam.updateProjectionMatrix();
  if (gyro) {
    const q = deviceQuat(gyro), e = new THREE.Euler().setFromQuaternion(q, 'YXZ');
    if (gyroBase === 'pending') gyroBase = { yaw: e.y - tYaw };   // whatever way you hold it when you start is straight ahead
    yaw = e.y - gyroBase.yaw + (tYaw - (down ? down.yaw : tYaw)); pitch = THREE.MathUtils.clamp(e.x, -1.2, 1.2); tYaw = yaw;
  } else { yaw += (tYaw - yaw) * ease; pitch += (tPitch - pitch) * ease; }
  cam.rotation.set(pitch * -1, yaw * -1, 0);
  if (gyro) cam.rotation.set(pitch, yaw, 0);
  renderer.render(scene, cam); requestAnimationFrame(frame);
}
frame();
window.R3 = { scene, cam, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; }, go(x, z) { cam.position.set(x, EYE, z); walkTo = null; }, bounds };

/* The house to scale, floor by floor, in 3D (28 Dec 2026, Marie: "a series of schematics that show me the layout of the house, like it
   would if it were real life"). Backstage only. plan.json holds every room in metres (written by tools/house_plan.py); this page raises
   the walls to waist height and lets you turn it, pinch it, change floor and tap a room to go there. It draws only when something moves.
   ?floor=ground&shot=1 hides the buttons, for pictures. ?stack=1 shows the floors one above the other. */
import * as THREE from '../vendor/three/three.module.min.js';
const Q = new URLSearchParams(location.search), stage = document.getElementById('hp-stage'), labels = document.getElementById('hp-labels');
const data = await (await fetch('assets/house-plan/plan.json?v=5')).json();
const KIND = { room: 0xe9dcbc, planned: 0xd9a441, members: 0xb9574f, private: 0x9a6f8e, secret: 0x5f7488, soon: 0x9c9484, glass: 0xa9cbb0, way: 0xc9b48c, hidden: 0x5f7488, stairs: 0xb59a6c, idea: 0x3a4a5a, out: 0x8d8a86 };
const THING = { wood: 0x6b4226, brick: 0x8a4636, red: 0x8c2430, rug: 0xa8442e, brass: 0xc09a45, iron: 0x3a3a3c, marble: 0xe6e2da, green: 0x4f7a4a, dark: 0x241a14, stair: 0x8a6b45 };
const LV = { cellar: 0, ground: 1, upstairs: 2, attic: 3, roof: 3.65 }, WALL = 1.25, T = .14;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: Q.has('shot') });
renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x17120f);
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, -200, 400);
scene.add(new THREE.HemisphereLight(0xfff4e0, 0x5a4a40, 1.7));
const sun = new THREE.DirectionalLight(0xffe6c0, 2.2); sun.position.set(-18, 34, 14); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -26, right: 26, top: 26, bottom: -26, near: 1, far: 90 }); sun.shadow.normalBias = .05; scene.add(sun);
const mats = {}, mat = (c, o) => mats[c + '/' + (o || 1)] = mats[c + '/' + (o || 1)] || new THREE.MeshLambertMaterial({ color: c, transparent: !!o, opacity: o || 1, depthWrite: !o });
// house metres (x east, y north) to the page (the street is nearest you, so west is on your right, as it is when you walk in)
function block(g, x0, x1, y0, y1, z0, z1, m, cast) {
  if (x1 - x0 < .01 || y1 - y0 < .01) return; const b = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0), m);
  b.position.set(-(x0 + x1) / 2, (z0 + z1) / 2, (y0 + y1) / 2); b.castShadow = cast !== false; b.receiveShadow = true; g.add(b); return b;
}
function wall(g, rm, s, m) {                                    // one side of a room, with its doorways cut and its windows let in
  const [x0, y0, x1, y1] = rm.box, ns = s === 'N' || s === 'S', a = ns ? x0 : y0, z = ns ? x1 : y1;
  const put = (p, q, z0, z1, mm, off) => { const o = off || 0; if (ns) { const y = s === 'N' ? y1 - T : y0; block(g, p, q, y + o, y + T - o, z0, z1, mm); } else { const x = s === 'E' ? x1 - T : x0; block(g, x + o, x + T - o, p, q, z0, z1, mm); } };
  const holes = rm.doors.filter((d) => d[0] === s).map((d) => ({ at: d[1], w: d[2], k: d[3] || 'door' })).concat(rm.windows.filter((d) => d[0] === s).map((d) => ({ at: d[1], w: d[2], k: 'win' }))).sort((p, q) => p.at - q.at);
  let at = a; holes.forEach((h) => {
    const l = Math.max(a, h.at - h.w / 2), r = Math.min(z, h.at + h.w / 2); put(at, l, 0, WALL, m);
    if (h.k === 'win') { put(l, r, 0, .5, m); put(l, r, .5, WALL - .02, mat(0x9fd0e6, .75), .03); }
    else if (h.k !== 'open') put(l, r, 0, h.k === 'secret' ? WALL - .03 : .12, mat({ door: 0x7a4a26, baize: 0x2f6b3a, secret: 0x6fa8d8, chain: 0x333333 }[h.k] || 0x7a4a26, h.k === 'secret' ? .8 : 0), .02);
    at = r; }); put(at, z, 0, WALL, m);
}
const floors = {};
data.floors.forEach(([f]) => { floors[f] = new THREE.Group(); scene.add(floors[f]); });
const feet = (m) => Math.round(m * 3.28084);   // Marie, 28 Dec: American measurements
const pick = [], marks = [];
data.rooms.forEach((rm) => {
  const g = floors[rm.floor], [x0, y0, x1, y1] = rm.box, idea = rm.kind === 'idea', m = idea ? mat(0x6fa8d8, .35) : mat(rm.kind === 'glass' ? 0xdff0e4 : 0xf6eedb);
  const fl = block(g, x0, x1, y0, y1, -.12, 0, idea ? mat(KIND.idea, .6) : mat(KIND[rm.kind]), false); fl.userData = rm; if (rm.go) pick.push(fl);
  if (rm.kind === 'stairs') {                                   // treads, rising away from the way in
    const ns = y1 - y0 > x1 - x0 || rm.id.startsWith('stair'), n = 9; for (let k = 0; k < n; k++) { const h = .1 + k * .12;
      if (ns) { const s = (y1 - y0 - .3) / n; block(g, x0 + T, x1 - T, y1 - .15 - (k + 1) * s, y1 - .15 - k * s, 0, h, mat(THING.stair)); } }
  }
  ['N', 'S', 'E', 'W'].forEach((s) => wall(g, rm, s, m));
  rm.things.forEach((t) => block(g, t[0] - t[2] / 2, t[0] + t[2] / 2, t[1] - t[3] / 2, t[1] + t[3] / 2, .01, t[4], mat(THING[t[5]])));
  if (rm.name) { const e = document.createElement(rm.go ? 'a' : 'span'); e.className = 'hp-l hp-' + rm.kind; if (rm.go) e.href = rm.go;
    const small = { planned: 'to be built', members: 'members', soon: 'not open yet', secret: 'hidden', private: rm.id === 'mine' ? '' : 'private', idea: 'to be planned' }[rm.kind];
    e.innerHTML = '<b></b>' + (small ? '<i>' + small + '</i>' : '') + '<u>' + feet(x1 - x0) + ' × ' + feet(y1 - y0) + ' ft</u>'; e.firstChild.textContent = rm.name;
    labels.appendChild(e); marks.push({ e, rm, w: x1 - x0 }); }
});
const ground = block(scene, -24, 26, -22, 14, -.3, -.14, mat(0x2c2a22), false);
const street = document.createElement('span'); street.className = 'hp-l hp-street'; street.textContent = 'the street'; labels.appendChild(street);
/* ---------- the view ---------- */
let floor = Q.get('floor') || 'ground', stack = Q.has('stack'), az = +(Q.get('az') || 0), el = +(Q.get('el') || 52), zoom = +(Q.get('zoom') || 1), cx = 0, cy = 0, W = 1, H = 1, due = false;
const BOX = {}; data.floors.forEach(([f]) => { const r = data.rooms.filter((q) => q.floor === f).map((q) => q.box); BOX[f] = [Math.min(...r.map((b) => b[0])), Math.min(...r.map((b) => b[1])), Math.max(...r.map((b) => b[2])), Math.max(...r.map((b) => b[3]))]; });
function ask() { if (!due) { due = true; requestAnimationFrame(draw); } }
function level(f) { return stack ? (LV[f] - 1) * 14 : 0; }
function draw() {
  due = false; W = stage.clientWidth; H = stage.clientHeight; if (renderer.domElement.width !== Math.round(W * renderer.getPixelRatio()) || renderer.domElement.height !== Math.round(H * renderer.getPixelRatio())) renderer.setSize(W, H);
  Object.keys(floors).forEach((f) => { floors[f].visible = stack || f === floor; floors[f].position.y = level(f); });
  ground.visible = !stack && floor === 'ground'; street.hidden = stack || floor === 'attic' || floor === 'roof' || floor === 'upstairs';
  const b = stack ? [-17.2, -14, 20.5, 8] : BOX[floor], mid = new THREE.Vector3(-(b[0] + b[2]) / 2 + cx, stack ? 13 : 0, (b[1] + b[3]) / 2 + cy);
  const need = stack ? Math.max(44, 74 * W / H) : Math.max(b[2] - b[0] + 3, ((b[3] - b[1]) * Math.sin(el * Math.PI / 180) + 5) * W / H), w = need / zoom, h = w * H / W;
  cam.left = -w / 2; cam.right = w / 2; cam.top = h / 2; cam.bottom = -h / 2;
  const a = az * Math.PI / 180, e = el * Math.PI / 180; cam.position.set(mid.x + Math.sin(a) * Math.cos(e) * 60, mid.y + Math.sin(e) * 60, mid.z + Math.cos(a) * Math.cos(e) * 60); cam.lookAt(mid); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  sun.target.position.copy(mid); sun.target.updateMatrixWorld(); sun.position.set(mid.x - 18, mid.y + 34, mid.z + 14); renderer.shadowMap.needsUpdate = true;
  renderer.render(scene, cam);
  const px = W / w, v = new THREE.Vector3(), fs = Math.max(7.5, Math.min(21, px * (stack ? .74 : .72)));
  document.documentElement.classList.toggle('hp-far', px < 14);
  marks.forEach((m) => { const on = stack || m.rm.floor === floor; m.e.hidden = !on; if (!on) return; const q = m.rm.box; v.set(-(q[0] + q[2]) / 2, level(m.rm.floor) + .9, (q[1] + q[3]) / 2).project(cam);
    m.e.style.transform = `translate(-50%,-50%) translate(${((v.x + 1) / 2 * W).toFixed(1)}px,${((1 - v.y) / 2 * H).toFixed(1)}px)`; m.e.style.fontSize = fs + 'px'; m.e.style.maxWidth = Math.max(44, m.w * px * .92) + 'px'; });
  v.set(0, 0, floor === 'cellar' ? 9.4 : 8.6).project(cam); street.style.transform = `translate(-50%,-50%) translate(${((v.x + 1) / 2 * W).toFixed(1)}px,${((1 - v.y) / 2 * H).toFixed(1)}px)`;
  document.documentElement.dataset.drawn = floor;
}
/* ---------- fingers: one to turn, two to pinch and slide; a tap on a room goes there ---------- */
const P = new Map(); let pinch = 0, moved = 0;
stage.addEventListener('pointerdown', (e) => { P.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; pinch = 0; stage.setPointerCapture(e.pointerId); });
stage.addEventListener('pointermove', (e) => {
  const o = P.get(e.pointerId); if (!o) return; const dx = e.clientX - o[0], dy = e.clientY - o[1]; moved += Math.abs(dx) + Math.abs(dy); P.set(e.pointerId, [e.clientX, e.clientY]);
  if (P.size === 1 && !e.shiftKey) { az -= dx * .35; el = Math.max(20, Math.min(89.9, el + dy * .3)); }
  else { const [p, q] = [...P.values()], u = (cam.right - cam.left) / W / Math.max(1, P.size), a = az * Math.PI / 180; cx -= (dx * Math.cos(a) + dy * Math.sin(a)) * u; cy -= (dy * Math.cos(a) - dx * Math.sin(a)) * u;
    if (q) { const d = Math.hypot(p[0] - q[0], p[1] - q[1]); if (pinch) zoom = Math.max(.6, Math.min(6, zoom * d / pinch)); pinch = d; } }
  ask(); });
['pointerup', 'pointercancel'].forEach((n) => stage.addEventListener(n, (e) => { const one = P.size === 1; P.delete(e.pointerId); pinch = 0; if (n === 'pointercancel' || !one || moved > 10) return;
  const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(e.clientX / W * 2 - 1, 1 - (e.clientY - stage.getBoundingClientRect().top) / H * 2), cam); r.camera = cam;
  const hit = r.intersectObjects(pick.filter((m) => m.parent.visible))[0]; if (hit) location.href = hit.object.userData.go; }));
stage.addEventListener('wheel', (e) => { e.preventDefault(); zoom = Math.max(.6, Math.min(6, zoom * Math.exp(-e.deltaY * .0012))); ask(); }, { passive: false });
const bar = document.getElementById('hp-floors'), title = document.getElementById('hp-title');
data.floors.concat([['all', 'All floors']]).forEach(([f, n]) => { const b = document.createElement('button'); b.type = 'button'; b.textContent = n; b.dataset.floor = f; bar.appendChild(b);
  b.addEventListener('click', () => { stack = f === 'all'; if (!stack) floor = f; az = stack ? 24 : 0; el = stack ? 34 : 52; zoom = 1; cx = cy = 0; tell(); ask(); }); });
function tell() { const f = stack ? 'all' : floor; bar.querySelectorAll('button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.floor === f))); title.textContent = stack ? 'All floors, one above the other' : data.floors.find((q) => q[0] === floor)[1]; }
if (stack) { az = +(Q.get('az') || 24); el = +(Q.get('el') || 34); } if (Q.has('shot')) document.documentElement.classList.add('hp-shot');
tell(); addEventListener('resize', ask); draw(); window.__plan = { draw, data };

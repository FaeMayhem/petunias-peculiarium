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
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(66, 1, .05, 3000); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

/* ---------- the Boston hour sets the sky and the light ---------- */
const hour = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(new Date());
const force = new URLSearchParams(location.search).get('time');
const night = force ? force === 'night' : (hour < 7 || hour >= 17), dusk = !force && (hour === 16 || hour === 7);
const skyTop = night ? 0x0b1026 : dusk ? 0x3a3a6a : 0x86aacb, skyLow = night ? 0x1a2240 : dusk ? 0xd6936a : 0xcfdbe3;
scene.background = new THREE.Color(skyLow); scene.fog = new THREE.Fog(skyLow, 40, night ? 160 : 900);
const hemi = new THREE.HemisphereLight(skyTop, 0x3a3020, night ? .7 : 1.7); scene.add(hemi);
const sun = new THREE.DirectionalLight(night ? 0x9fb0d8 : 0xfff1dc, night ? .9 : 2.2); sun.position.set(60, 55, 80); scene.add(sun);
const lantern = new THREE.PointLight(0xffb060, 0, 26, 1.3); scene.add(lantern);   // after dark you carry the lantern from the gate, once you've picked it up

/* ---------- the ground: grass, a gentle rise toward Snow Hill Street, brick walks ---------- */
const tl = new THREE.TextureLoader(), here = f => new URL(f, import.meta.url).href;
function tex(u, rep, srgb = true) { const t = tl.load(here(u)); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
// The boundary, from the survey map: Snow Hill Street on the slant to the north, Charter Street east,
// Hull Street west, and area J running on south along Hull Street.
const W = 104 * .84, D = 154 * .84;
const EDGE = [[0, 30], [100, -3], [102, 62], [102, 112], [51, 112], [51, 152], [3, 152], [3, 52], [0, 52]].map(([x, z]) => [x * .84, z * .84]);
const hill = (x, z) => 4 * (1 - (z + x * .3) / (D + 30)) + .25 * Math.sin(x * .09) * Math.cos(z * .07);   // the hill falls away from Snow Hill toward Hull and Charter
// Area J, the lower ground along Hull Street toward Old North, lies a storey's drop below the rest, behind a retaining wall,
// with a short flight of steps down (Marie, 22 Dec).
const JZ = 112 * .84, JX = 51 * .84, DROP = 1.7, STEP_X = 20, STEP_W = 1.6, STEP_N = 9, STEP_D = .36;
const rise = (x, z) => hill(x, z) - (x < JX + .3 ? DROP * Math.max(0, Math.min(1, (z - JZ - .25) / .3)) : 0);
function walkY(x, z) {                                      // on the steps, you go down them a tread at a time
  if (Math.abs(x - STEP_X) < STEP_W / 2 + .2 && z > JZ - .1 && z < JZ + STEP_N * STEP_D) {
    const k = Math.max(0, Math.min(STEP_N, Math.floor((z - JZ) / STEP_D) + 1)); return hill(x, JZ) - DROP * k / STEP_N; }
  return rise(x, z);
}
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
  x0 *= .84; z0 *= .84; x1 *= .84; z1 *= .84;
  const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(2, Math.ceil(L / 2)), g = new THREE.PlaneGeometry(L, w, n, 1); g.rotateX(-Math.PI / 2);
  g.rotateY(-Math.atan2(z1 - z0, x1 - x0)); g.translate((x0 + x1) / 2, .06, (z0 + z1) / 2);
  const m = new THREE.Mesh(lay(g), brick.clone()); m.material.map = tex('brick_pavement_02-col.jpg', 1); m.material.map.repeat.set(L / 2, w / 2); m.userData.ground = true; scene.add(m);
}
// The brick walks, traced off the city's survey sheets (Part 1, Snow Hill side; Part 2, Hull and Charter side), in survey metres.
const PATHS = [[[3.8, 33.9], [93.8, 1.2]], [[2.2, 34.4], [2.2, 55.5]], [[0.2, 50.0], [92.3, 50.0]], [[42.0, 19.3], [42.0, 47.5]], [[93.3, 3.7], [89.8, 49.5]],
  [[4.0, 99.3], [3.5, 52.0]], [[5.0, 70.6], [33.0, 68.0]], [[6.0, 66.1], [31.7, 68.6]], [[45.3, 98.3], [44.8, 50.0]], [[5.0, 97.8], [45.3, 98.3]],
  [[45.3, 98.3], [83.5, 98.3]], [[46.3, 80.2], [83.5, 90.2]], [[86.0, 93.2], [82.5, 50.0]], [[71.4, 57.0], [87.5, 52.5]]];
for (const pl of PATHS) for (let i = 1; i < pl.length; i++) walk(pl[i - 1][0], pl[i - 1][1], pl[i][0], pl[i][1], 1.5);
for (const [cx, cz, r] of [[21.6 * .84, 51.5 * .84, 6.3], [65.1 * .84, 51.5 * .84, 6.3], [36.2 * .84, 68.6 * .84, 3.8]]) {     // the round beds with their brick rings (E, B, and the small one in F)
  const g = new THREE.RingGeometry(r - .65, r + .65, 64, 2); g.rotateX(-Math.PI / 2); g.translate(cx, .07, cz);
  const m = new THREE.Mesh(lay(g), brick); m.userData.ground = true; scene.add(m);
}
{ // the retaining wall along the top of area J, with the steps cut through it
  const brickWall = new THREE.MeshStandardMaterial({ color: 0x6e3e30, roughness: .92 }), granite2 = new THREE.MeshStandardMaterial({ color: 0x8c8984, roughness: .88 });
  const iron = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: .5, metalness: .6 });
  const runs = [[2.5, STEP_X - STEP_W / 2 - .3], [STEP_X + STEP_W / 2 + .3, JX]];
  for (const [x0, x1] of runs) {
    const L = x1 - x0, cx = (x0 + x1) / 2, top = hill(cx, JZ) + .25, h = DROP + .45;
    const wl = new THREE.Mesh(new THREE.BoxGeometry(L, h, .45), brickWall); wl.position.set(cx, top - h / 2, JZ + .2); scene.add(wl);
    const cope = new THREE.Mesh(new THREE.BoxGeometry(L, .1, .55), granite2); cope.position.set(cx, top + .05, JZ + .2); scene.add(cope);
    const n = Math.floor(L / .3), bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(.012, .012, .85, 6), iron, n), mm = new THREE.Matrix4();
    for (let k = 0; k < n; k++) { const x = x0 + L * (k + .5) / n; mm.makeTranslation(x, hill(x, JZ) + .25 + .5, JZ + .2); bars.setMatrixAt(k, mm); } scene.add(bars);
    const rail = new THREE.Mesh(new THREE.BoxGeometry(L, .04, .04), iron); rail.position.set(cx, top + .93, JZ + .2); scene.add(rail);
  }
  for (let k = 0; k < STEP_N; k++) {                              // granite steps, each one down a tread
    const y = hill(STEP_X, JZ) - DROP * (k + 1) / STEP_N, z = JZ + (k + .5) * STEP_D, h = y - (hill(STEP_X, JZ) - DROP) + .25;
    const st = new THREE.Mesh(new THREE.BoxGeometry(STEP_W, h, STEP_D + .02), granite2); st.position.set(STEP_X, y - h / 2 + .02, z); st.userData.ground = true; scene.add(st);
  }
  for (const sd of [-1, 1]) {                                     // cheek walls either side of the flight
    const g = new THREE.Mesh(new THREE.BoxGeometry(.3, DROP + .5, STEP_N * STEP_D), brickWall); g.position.set(STEP_X + sd * (STEP_W / 2 + .15), hill(STEP_X, JZ) - DROP / 2, JZ + STEP_N * STEP_D / 2); scene.add(g);
  }
}

/* ---------- the real Boston sky overhead (Marie: does the moon show here, as from the roof?) ----------
   PecSky (assets/sky.js) gives the moon's true height, bearing and phase for this minute; the stars are the same
   d3-celestial catalogue the house uses, turned by the local sidereal time. The ground's own axes: -z points NW
   (Snow Hill Street), +x points NE (Charter Street). */
const SKY = { group: new THREE.Group() }; scene.add(SKY.group);
function dirAz(alt, az, r) {                   // altitude, azimuth (degrees from north through east) to a world vector
  const a = alt * Math.PI / 180, z = az * Math.PI / 180, E = Math.sin(z) * Math.cos(a), N = Math.cos(z) * Math.cos(a), U = Math.sin(a);
  return new THREE.Vector3((E + N) * Math.SQRT1_2 * r, U * r, (E - N) * Math.SQRT1_2 * r);
}
function buildSky() {
  if (!window.PecSky) return;
  const S = PecSky.sky(), lat = 42.366 * Math.PI / 180, R = 1400;
  if (S.sun.alt > -6) return;                                   // stars and moon only once it's properly dark
  if (window.PEC_STARS) {
    const A = window.PEC_STARS, pos = [], col = [], c = new THREE.Color();
    for (let k = 0; k + 3 < A.length; k += 4) {
      const ra = A[k] / 100, dec = A[k + 1] / 100 * Math.PI / 180, mag = A[k + 2] / 100, H = (S.lst - ra) * Math.PI / 180;
      const sa = Math.sin(dec) * Math.sin(lat) + Math.cos(dec) * Math.cos(lat) * Math.cos(H), alt = Math.asin(sa);
      if (alt < .02) continue;
      const az = Math.atan2(-Math.sin(H) * Math.cos(dec), Math.sin(dec) * Math.cos(lat) - Math.cos(dec) * Math.sin(lat) * Math.cos(H));
      pos.push(...dirAz(alt * 180 / Math.PI, az * 180 / Math.PI, R).toArray());
      const b = Math.max(.25, Math.min(1, (4.6 - mag) / 4)); c.setRGB(b, b, b * (1.05 - (A[k + 3] / 100) * .15)); col.push(c.r, c.g, c.b);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    SKY.group.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true, fog: false, depthWrite: false })));
  }
  if (S.moon.alt > -1) {                                        // the moon at tonight's phase, lit from the sun's side
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const x = cv.getContext('2d');
    x.fillStyle = '#2a2c34'; x.beginPath(); x.arc(64, 64, 60, 0, 7); x.fill();
    const lit = S.moon.lit, waxing = S.moon.age < .5, k = 1 - 2 * lit;          // terminator: an ellipse of half-width k*r
    x.fillStyle = '#efe9d8'; x.beginPath(); x.arc(64, 64, 60, -Math.PI / 2, Math.PI / 2, !waxing);
    x.ellipse(64, 64, Math.abs(k) * 60, 60, 0, Math.PI / 2, -Math.PI / 2, (k > 0) === waxing); x.fill();
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    const m = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, fog: false, depthWrite: false, transparent: true }));
    m.position.copy(dirAz(S.moon.alt, S.moon.az, R)); m.scale.setScalar(R * .045); SKY.group.add(m);       // drawn about 2.5 degrees across, as the house draws it
    const glow = new THREE.PointLight(0xb8c4e0, .25 + lit * .5, 0, 0); glow.position.copy(m.position); scene.add(glow);
  }
}
if (night) { if (window.PecSky) buildSky(); else addEventListener('load', buildSky); }

/* ---------- beyond the fence: the North End round the hill ----------
   Brick row houses across Hull, Charter and Snow Hill streets (the Skinny House among them on Hull Street), the Old North
   steeple down Hull Street, and past Snow Hill the drop to the water with Charlestown and the Bunker Hill Monument beyond.
   Placed from the street plan by eye; heights are typical North End four- and five-storey brick. */
function facade(seed) {
  const cv = document.createElement('canvas'); cv.width = 128; cv.height = 256; const x = cv.getContext('2d'); let r = seed;
  const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
  const brick = ['#8a4632', '#7a3c2c', '#9a5a40', '#6e3a2e', '#a0684c'][seed % 5]; x.fillStyle = brick; x.fillRect(0, 0, 128, 256);
  for (let y = 0; y < 256; y += 3) { x.fillStyle = 'rgba(0,0,0,' + (.04 + rnd() * .05) + ')'; x.fillRect(0, y, 128, 1); }
  const lit = night ? .45 : 0;
  for (let fl = 0; fl < 5; fl++) for (let c = 0; c < 3; c++) {
    const wx = 14 + c * 40, wy = 16 + fl * 48; x.fillStyle = '#d8d0c0'; x.fillRect(wx - 3, wy + 32, 30, 4);   // sills
    x.fillStyle = rnd() < lit ? '#f3c77a' : '#2a3038'; x.fillRect(wx, wy, 24, 32); x.fillStyle = '#e8e2d6'; x.fillRect(wx + 11, wy, 2, 32); x.fillRect(wx, wy + 15, 24, 2);
  }
  x.fillStyle = '#3a2a22'; x.fillRect(0, 0, 128, 8);                                                                 // cornice
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const FACADES = [1, 2, 3, 4, 5, 6].map(k => new THREE.MeshStandardMaterial({ map: facade(k * 7919), roughness: .9 }));
const roofM = new THREE.MeshStandardMaterial({ color: 0x2e2a28, roughness: .9 });
function row(x0, z0, x1, z1, out, seed = 1) {                // a row of houses along a street edge, set back by `out` metres
  const L = Math.hypot(x1 - x0, z1 - z0), ux = (x1 - x0) / L, uz = (z1 - z0) / L, nx = uz * out / Math.abs(out), nz = -ux * out / Math.abs(out);
  let r = seed, u = 0;
  while (u < L) {
    r = (r * 16807) % 2147483647; const w = 5 + (r % 5), h = 12 + (r % 7) * 1.3, d = 12, cx = x0 + ux * (u + w / 2) + nx * (Math.abs(out) + d / 2), cz = z0 + uz * (u + w / 2) + nz * (Math.abs(out) + d / 2);
    const mats = FACADES[r % 6], b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [mats, mats, roofM, roofM, mats, mats]);
    b.position.set(cx, rise(Math.max(0, Math.min(W, cx)), Math.max(0, Math.min(D, cz))) - 3 + h / 2, cz); b.rotation.y = -Math.atan2(uz, ux); scene.add(b);
    u += w + .05;
  }
}
const E = EDGE;
row(E[0][0], E[0][1], E[1][0], E[1][1], 12, 11);           // across Snow Hill Street
row(E[1][0], E[1][1], E[2][0] + 1, E[3][1] + 30, 11, 23);   // across Charter Street
row(E[7][0], E[7][1] + 25, E[0][0], E[0][1], 11, 37);       // across Hull Street
row(E[5][0] + 30, E[5][1], E[6][0] - 12, E[6][1], 10, 41);       // beyond area J
{ // the Skinny House, 44 Hull Street: about ten feet wide at its narrowest, four storeys
  const sk = new THREE.Mesh(new THREE.BoxGeometry(3.1, 13, 9), FACADES[2]); sk.position.set(E[7][0] - 15.5, rise(0, 60) - 3 + 6.5, 62); scene.add(sk); }
{ // Old North's steeple, down Hull Street toward Salem Street: brick tower, white belfry stages and spire, about 58 m to the vane
  const g = new THREE.Group(), white = new THREE.MeshStandardMaterial({ color: 0xeeeae2, roughness: .7 });
  const M = (geo, mat, x, y, z = 0) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); return o; };
  g.add(M(new THREE.BoxGeometry(8, 26, 8), FACADES[0], 0, 13)); g.add(M(new THREE.BoxGeometry(6.5, 7, 6.5), white, 0, 29.5));
  g.add(M(new THREE.CylinderGeometry(2.6, 3.2, 7, 8), white, 0, 36.5)); g.add(M(new THREE.ConeGeometry(2.2, 18, 8), white, 0, 49));
  g.position.set(-14, -6, 205); scene.add(g); }
{ // past Snow Hill: the drop to the water, Charlestown low on the far side, the Bunker Hill Monument
  const water = new THREE.Mesh(new THREE.PlaneGeometry(4000, 1800), new THREE.MeshStandardMaterial({ color: night ? 0x0d1726 : 0x50677a, roughness: .25, metalness: .2 }));
  water.rotation.x = -Math.PI / 2; water.position.set(0, -14, -1100); scene.add(water);
  for (let i = 0; i < 70; i++) { const w = 10 + (i * 37 % 25), h = 6 + (i * 53 % 14), b = new THREE.Mesh(new THREE.BoxGeometry(w, h, 12), FACADES[i % 6]);
    b.position.set(-600 + i * 18 + (i * 29 % 7), -14 + h / 2, -720 - (i * 41 % 60)); scene.add(b); }
  const ob = new THREE.Mesh(new THREE.CylinderGeometry(1.4, 4.6, 67, 4, 1), new THREE.MeshStandardMaterial({ color: 0xb8b2a6, roughness: .8 }));
  ob.rotation.y = Math.PI / 4; ob.position.set(-260, 20, -980); scene.add(ob);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(1.4 * 1.42, 3, 4), ob.material); cap.rotation.y = Math.PI / 4; cap.position.set(-260, 55, -980); scene.add(cap);
}

/* ---------- trees: a handful of old shade trees, bare in winter by the Boston calendar ---------- */
const month = +new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', month: 'numeric' }).format(new Date());
const leafy = month >= 5 && month <= 10;
const bark = new THREE.MeshStandardMaterial({ color: 0x4a4038, roughness: .95 });
const leafM = new THREE.MeshStandardMaterial({ color: month === 10 ? 0xb8742c : month === 5 ? 0x7aa84a : 0x4f7a34, roughness: .9, flatShading: true });
function tree(x, z, h, seed) {
  const g = new THREE.Group(); let r = seed; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
  function limb(p, dir, len, rad, depth) {
    const end = p.clone().addScaledVector(dir, len), seg = new THREE.Mesh(new THREE.CylinderGeometry(rad * .7, rad, len, 6), bark);
    seg.position.copy(p).lerp(end, .5); seg.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); g.add(seg);
    if (depth === 0) { if (leafy) { const l = new THREE.Mesh(new THREE.IcosahedronGeometry(1.6 + rnd(), 0), leafM); l.position.copy(end); g.add(l); } return; }
    const n = depth > 2 ? 2 : 3;
    for (let i = 0; i < n; i++) { const d = dir.clone().add(new THREE.Vector3(rnd() - .5, rnd() * .5, rnd() - .5).multiplyScalar(1.3)).normalize(); limb(end, d, len * (.62 + rnd() * .15), rad * .62, depth - 1); }
  }
  limb(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 1, 0), h * .38, .35, 4);
  g.position.set(x, rise(x, z) - .1, z); scene.add(g);
}
[[12, 20], [30, 8], [55, 30], [76, 12], [80, 34], [14, 46], [58, 52], [30, 62], [70, 72], [22, 86], [60, 86], [12, 106], [32, 118]].forEach(([x, z], i) => tree(x, z, 13 + (i * 7 % 6), 17 + i * 131));

// the wall and iron railing round it all
const stoneWall = new THREE.MeshStandardMaterial({ color: 0x5a564e, roughness: .95 }), iron = new THREE.MeshStandardMaterial({ color: 0x15161a, roughness: .5, metalness: .6 });
// Two gates (Marie, 21 Dec): the way in, on the Charter Street side by the Mathers' tomb; and the Hull Street gate toward
// the Skinny House, whose lock jams, as the real one does all the time. Each is [wall stretch, where along it (0-1), width].
const GATES = [{ seg: 3, t: .845, w: 2.6, kind: 'in' }, { seg: 6, t: .78, w: 2.2, kind: 'hull' }];
const gateM = new THREE.MeshStandardMaterial({ color: 0x18191c, roughness: .45, metalness: .7 });
EDGE.forEach(([x0, z0], i) => {
  const [x1, z1] = EDGE[(i + 1) % EDGE.length], L = Math.hypot(x1 - x0, z1 - z0), a = -Math.atan2(z1 - z0, x1 - x0);
  const gaps = GATES.filter(g => g.seg === i).map(g => [g.t * L - g.w / 2, g.t * L + g.w / 2]).sort((p, q) => p[0] - q[0]);
  let from = 0; const runs = [];
  for (const [g0, g1] of gaps) { runs.push([from, g0]); from = g1; } runs.push([from, L]);
  for (const [u0, u1] of runs) {
    const len = u1 - u0; if (len < .05) continue;
    const pieces = Math.max(1, Math.ceil(len / 2.5));                    // short lengths, so the wall follows the ground down into J
    for (let q = 0; q < pieces; q++) {
      const v0 = u0 + len * q / pieces, v1 = u0 + len * (q + 1) / pieces, um = (v0 + v1) / 2, cx = x0 + (x1 - x0) * um / L, cz = z0 + (z1 - z0) * um / L;
      const wl = new THREE.Mesh(new THREE.BoxGeometry(v1 - v0 + .02, 1.4, .5), stoneWall); wl.position.set(cx, rise(cx, cz), cz); wl.rotation.y = a; scene.add(wl);
    }
    const n = Math.max(1, Math.floor(len / .25)), bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(.012, .012, 1.1, 6), iron, n), mm = new THREE.Matrix4();
    for (let k = 0; k < n; k++) { const t = (u0 + len * (k + .5) / n) / L, x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; mm.makeTranslation(x, rise(x, z) + 1.25, z); bars.setMatrixAt(k, mm); }
    scene.add(bars);
  }
  for (const g of GATES.filter(g => g.seg === i)) {                      // granite piers with caps, and two iron leaves
    const gx = x0 + (x1 - x0) * g.t, gz = z0 + (z1 - z0) * g.t, y = rise(gx, gz), grp = new THREE.Group();
    for (const sd of [-1, 1]) {
      const pier = new THREE.Mesh(new THREE.BoxGeometry(.55, 2.3, .55), stoneWall); pier.position.set(sd * (g.w / 2 + .27), 1.15, 0); grp.add(pier);
      const cap = new THREE.Mesh(new THREE.BoxGeometry(.7, .14, .7), stoneWall); cap.position.set(sd * (g.w / 2 + .27), 2.37, 0); grp.add(cap);
      const leaf = new THREE.Group(), lw = g.w / 2 - .04;
      for (let k = 0; k <= 9; k++) { const bar = new THREE.Mesh(new THREE.CylinderGeometry(.014, .014, 1.9, 6), gateM); bar.position.set((k / 9) * lw, 1.05, 0); leaf.add(bar);
        const tip = new THREE.Mesh(new THREE.ConeGeometry(.03, .1, 6), gateM); tip.position.set((k / 9) * lw, 2.04, 0); leaf.add(tip); }
      for (const h of [.25, 1.0, 1.85]) { const rail = new THREE.Mesh(new THREE.BoxGeometry(lw, .04, .04), gateM); rail.position.set(lw / 2, h, 0); leaf.add(rail); }
      leaf.position.x = sd * g.w / 2; leaf.scale.x = -sd; grp.add(leaf);
    }
    if (g.kind === 'hull') { const lock = new THREE.Mesh(new THREE.BoxGeometry(.12, .16, .08), new THREE.MeshStandardMaterial({ color: 0x8a6a2a, metalness: .8, roughness: .35 })); lock.position.set(0, 1.05, .05); grp.add(lock); }
    grp.position.set(gx, y - .05, gz); grp.rotation.y = a; grp.traverse(o => { o.userData.gate = g.kind; }); scene.add(grp);
    g.x = gx; g.z = gz;
  }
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
// Split the extruded stone so only its front face carries the carving: front cap, then back cap and edges.
(function frontFirst(g) {
  const pos = g.attributes.position, nor = g.attributes.normal, uv = g.attributes.uv, n = pos.count, cap = g.groups[0].count;
  const order = [[], [], []];
  for (let t = 0; t < n; t += 3) order[t < cap ? (nor.getZ(t) > 0 ? 0 : 1) : 2].push(t);
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), U = new Float32Array(n * 2); let k = 0;
  for (const list of order) for (const t of list) for (let j = 0; j < 3; j++, k++) {
    P.set([pos.getX(t + j), pos.getY(t + j), pos.getZ(t + j)], k * 3); N.set([nor.getX(t + j), nor.getY(t + j), nor.getZ(t + j)], k * 3); U.set([uv.getX(t + j), uv.getY(t + j)], k * 2); }
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2));
  g.clearGroups(); g.addGroup(0, order[0].length * 3, 0); g.addGroup(order[0].length * 3, (order[1].length + order[2].length) * 3, 1);
})(sg);

/* The carving on the face of each stone, drawn here in code, by period, as Boston's carvers cut them:
   the winged death's head (to about 1730), the winged soul's face (to about 1785), then the urn under a willow.
   The words themselves are on the card when you tap; on the stone, lines of lettering are suggested, not written. */
function carving(kind) {
  const W = 256, H = 386, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const x = cv.getContext('2d');
  const Y = v => H - (v + .25) / 1.51 * H, X = u => (u + .5) * W;                          // stone units to canvas
  x.fillStyle = '#c4c4c4'; x.fillRect(0, 0, W, H);
  x.strokeStyle = '#ffffff'; x.fillStyle = '#ffffff'; x.lineCap = 'round'; x.lineJoin = 'round';
  // the border, following the stone's tympanum and shoulders
  x.lineWidth = 2.5; x.beginPath(); x.moveTo(X(-.42), Y(-.05)); x.lineTo(X(-.42), Y(.9)); x.lineTo(X(-.24), Y(.9));
  x.arc(X(0), Y(1.0), .2 * W, Math.PI * .87, Math.PI * .13, false); x.lineTo(X(.42), Y(.9)); x.lineTo(X(.42), Y(-.05)); x.closePath(); x.stroke();
  const cx = X(0), cy = Y(1.0);
  if (kind === 'skull') {                                                                    // winged death's head in the tympanum
    x.lineWidth = 2.2; x.beginPath(); x.ellipse(cx, cy - 6, 20, 17, 0, 0, Math.PI * 2); x.stroke();
    x.beginPath(); x.arc(cx - 8, cy - 6, 5, 0, 7); x.arc(cx + 8, cy - 6, 5, 0, 7); x.fill();
    x.beginPath(); x.moveTo(cx, cy - 1); x.lineTo(cx - 3, cy + 5); x.lineTo(cx + 3, cy + 5); x.closePath(); x.fill();
    for (let i = -3; i <= 3; i++) { x.beginPath(); x.moveTo(cx + i * 4, cy + 8); x.lineTo(cx + i * 4, cy + 14); x.stroke(); }
    x.beginPath(); x.moveTo(cx - 14, cy + 11); x.lineTo(cx + 14, cy + 11); x.stroke();
    for (const sd of [-1, 1]) for (let f = 0; f < 5; f++) { x.beginPath(); x.moveTo(cx + sd * 20, cy - 4 + f * 3);
      x.quadraticCurveTo(cx + sd * (36 + f * 4), cy - 18 + f * 7, cx + sd * (52 + f * 2), cy - 14 + f * 9); x.stroke(); }
  } else if (kind === 'effigy') {                                                            // winged soul's face
    x.lineWidth = 2; x.beginPath(); x.ellipse(cx, cy - 4, 15, 18, 0, 0, Math.PI * 2); x.stroke();
    x.beginPath(); x.moveTo(cx - 10, cy - 8); x.quadraticCurveTo(cx - 6, cy - 12, cx - 2, cy - 8); x.moveTo(cx + 2, cy - 8); x.quadraticCurveTo(cx + 6, cy - 12, cx + 10, cy - 8); x.stroke();
    x.beginPath(); x.moveTo(cx, cy - 6); x.lineTo(cx, cy + 2); x.moveTo(cx - 5, cy + 7); x.quadraticCurveTo(cx, cy + 10, cx + 5, cy + 7); x.stroke();
    for (let i = -2; i <= 2; i++) { x.beginPath(); x.arc(cx + i * 6, cy - 22, 3, 0, 7); x.stroke(); }   // curls of hair
    for (const sd of [-1, 1]) { x.beginPath(); x.moveTo(cx + sd * 15, cy + 2);
      for (let f = 0; f < 4; f++) x.quadraticCurveTo(cx + sd * (28 + f * 8), cy - 20 + f * 4, cx + sd * (30 + f * 8), cy + 6 + f * 2); x.stroke(); }
  } else {                                                                                   // urn under a weeping willow
    x.lineWidth = 2; const ux = cx + 12, uy = cy + 18;
    x.beginPath(); x.moveTo(ux - 12, uy); x.quadraticCurveTo(ux - 16, uy - 18, ux - 6, uy - 24); x.lineTo(ux + 6, uy - 24); x.quadraticCurveTo(ux + 16, uy - 18, ux + 12, uy); x.closePath(); x.stroke();
    x.beginPath(); x.moveTo(ux - 8, uy - 28); x.lineTo(ux + 8, uy - 28); x.moveTo(ux - 9, uy + 4); x.lineTo(ux + 9, uy + 4); x.stroke();
    x.beginPath(); x.moveTo(cx - 24, uy + 6); x.quadraticCurveTo(cx - 22, cy - 10, cx - 12, cy - 28); x.stroke();              // the trunk
    for (let b = 0; b < 9; b++) { const bx = cx - 14 + b * 4, by = cy - 26 + Math.abs(b - 3) * 2; x.beginPath(); x.moveTo(bx, by);
      x.quadraticCurveTo(bx + 8, by - 4, bx + 10 + b, by + 30 + (b % 3) * 6); x.stroke(); }
  }
  // lines of lettering
  x.lineWidth = 2.4; let r = 11;
  for (let row = 0; row < 7; row++) { const y = Y(.72 - row * .1), w0 = row === 0 ? .26 : .3 - (row % 3) * .04; let u = -w0;
    while (u < w0) { r = (r * 16807) % 2147483647; const len = .015 + (r % 100) / 100 * .05; x.beginPath(); x.moveTo(X(u), y); x.lineTo(X(Math.min(w0, u + len)), y); x.stroke(); u += len + .02; } }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  t.repeat.set(1, 1 / 1.51); t.offset.set(.5, .25 / 1.51); return t;
}
const CARVED = {};
for (const k of ['skull', 'effigy', 'urn']) { const map = carving(k), bump = carving(k); bump.colorSpace = THREE.NoColorSpace;
  CARVED[k] = [new THREE.MeshStandardMaterial({ map, bumpMap: bump, bumpScale: -1.5, roughness: .82 }), slate]; }
const eraOf = (s, R) => s.year ? (s.year <= 1730 ? 'skull' : s.year <= 1785 ? 'effigy' : 'urn') : (R() < .6 ? 'skull' : 'effigy');

/* ---------- the monuments that have their own shape ----------
   Rough shapes and sizes from written descriptions (Atlas Obscura, NPS, the city, Whitmore), to be corrected from
   Marie's photographs in January. Each is a group facing +z before it is turned to its stone's angle. */
const M = (geo, mat, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); return o; };
const brickM = new THREE.MeshStandardMaterial({ color: 0x8a4a36, roughness: .92 }), mortarTop = new THREE.MeshStandardMaterial({ color: 0x46505a, roughness: .78 });
const granite = new THREE.MeshStandardMaterial({ color: 0x8e8b86, roughness: .9 }), marbleM = new THREE.MeshStandardMaterial({ color: 0xd2cec4, roughness: .7 });
const slateM = new THREE.MeshStandardMaterial({ color: 0x58606b, roughness: .82 });
function headstone(w, h, mat) { const o = new THREE.Mesh(sg, mat); o.scale.set(w, h, 1); return o; }
function tableTomb(L, Wd, H, top) {             // a low brick box with a slab laid over it, a little proud all round
  const g = new THREE.Group(); g.add(M(new THREE.BoxGeometry(L, H, Wd), brickM, 0, H / 2));
  g.add(M(new THREE.BoxGeometry(L + .12, .09, Wd + .12), top, 0, H + .045)); return g;
}
function pitted() {                              // Malcom's slate: chipped where the musket balls struck it
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d');
  x.fillStyle = '#58606b'; x.fillRect(0, 0, 256, 256); let r = 3;
  for (let i = 0; i < 26; i++) { r = (r * 16807) % 2147483647; const px = 40 + r % 176; r = (r * 16807) % 2147483647; const py = 30 + r % 180;
    const g = x.createRadialGradient(px, py, 1, px, py, 9); g.addColorStop(0, '#9aa0a6'); g.addColorStop(.6, '#6e757d'); g.addColorStop(1, 'rgba(88,96,107,0)');
    x.fillStyle = g; x.beginPath(); x.arc(px, py, 9, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: t, roughness: .85 });
}
const MONUMENT = {
  // the Mathers: a low brick table tomb near the Charter Street entrance, slate slab on top
  mather: () => { const g = tableTomb(2.3, 1.3, .7, mortarTop);
    g.add(M(new THREE.BoxGeometry(.9, .45, .04), slateM, 0, .38, .67)); return g; },
  // the other family tombs: brick tables with a slate or marble lid
  tomb: t => tableTomb(2.0, 1.1, .55, (t.year || 0) > 1800 ? marbleM : mortarTop),
  // the Mariners' (Seamen's) Tomb, 1851: a receiving tomb with a marble tablet on a granite base
  mariners: () => { const g = new THREE.Group();
    g.add(M(new THREE.BoxGeometry(1.5, .45, 1.0), granite, 0, .225));
    g.add(M(new THREE.BoxGeometry(1.1, 1.1, .3), marbleM, 0, 1.0, 0));
    g.add(M(new THREE.BoxGeometry(1.25, .14, .42), marbleM, 0, 1.62, 0)); return g; },
  // Capt. Daniel Malcom: a broad slate, splintered and pocked
  malcom: () => { const g = new THREE.Group(); g.add(headstone(.82, .95, pitted())); return g; },
  // Prince Hall: his small slate, with the Prince Hall Masons' 1895 granite monument beside it
  hall: () => { const g = new THREE.Group(); g.add(headstone(.5, .6, slateM));
    const mon = new THREE.Group(); mon.add(M(new THREE.BoxGeometry(1.2, .3, .55), granite, 0, .15));
    mon.add(M(new THREE.BoxGeometry(.95, 1.05, .32), granite, 0, .82)); mon.add(M(new THREE.CylinderGeometry(.475, .475, .32, 32), granite, 0, 1.345, 0));
    mon.children[2].rotation.x = Math.PI / 2; mon.position.set(1.3, 0, -.15); g.add(mon); return g; },
  // the Worthylakes, drowned 1718: one wide slate with three arched tops
  worthylake: () => { const g = new THREE.Group(); for (const dx of [-.55, 0, .55]) { const h = headstone(.5, dx ? .7 : .82, slateM); h.position.x = dx; g.add(h); } return g; },
};
let STONES = [], REG = [], SRC = '';

// The ground at its true size: the survey sheets came out about 1.2 times too big each way (the city gives 88,800 sq ft).
const K = .84;
let SPECIAL = [];
fetch(here('stones.json?v=6')).then(r => r.json()).then(d => {
  for (const s of d.stones) {                                                    // nobody is buried under a brick walk: step stones off them
    for (const pl of PATHS) for (let i = 1; i < pl.length; i++) {
      const [ax, az] = pl[i - 1], [bx, bz] = pl[i], dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz;
      const t = Math.max(0, Math.min(1, ((s.x - ax) * dx + (s.z - az) * dz) / L2)), px = ax + t * dx, pz = az + t * dz, d = Math.hypot(s.x - px, s.z - pz);
      if (d < 1.2) { const nx = d > .01 ? (s.x - px) / d : -dz / Math.sqrt(L2), nz = d > .01 ? (s.z - pz) / d : dx / Math.sqrt(L2); s.x = px + nx * 1.2; s.z = pz + nz * 1.2; }
    }
    s.x *= K; s.z *= K;
    // keep every stone clear of the boundary wall (0.9 m), pushed straight in from the nearest stretch of wall
    for (let i = 0; i < EDGE.length; i++) {
      const [ax, az] = EDGE[i], [bx, bz] = EDGE[(i + 1) % EDGE.length], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz);
      const t = Math.max(0, Math.min(1, ((s.x - ax) * dx + (s.z - az) * dz) / (L * L))), px = ax + t * dx, pz = az + t * dz;
      let nx = -dz / L, nz = dx / L; if (!window._inEdge(px + nx * .5, pz + nz * .5)) { nx = -nx; nz = -nz; }
      const d = (s.x - px) * nx + (s.z - pz) * nz;                          // signed: positive is inside
      if (d < .9 && Math.hypot(s.x - px, s.z - pz) < 3) { s.x += nx * (.9 - d); s.z += nz * (.9 - d); }
    }
  }
  const plain = s => !s.kind || s.kind === 'newman';
  STONES = d.stones.filter(plain); SPECIAL = d.stones.filter(s => !plain(s)); REG = d.register; SRC = d.source;
  let rnd = 7; const R = () => (rnd = (rnd * 16807) % 2147483647) / 2147483647;
  const groups = { skull: [], effigy: [], urn: [] }; for (const st of STONES) groups[eraOf(st, R)].push(st);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), c = new THREE.Color();
  for (const k in groups) {
    const list = groups[k], im = new THREE.InstancedMesh(sg, CARVED[k], list.length);
    list.forEach((s, i) => {
      const w = Math.min(.95, Math.max(.42, s.w)), h = w * (.95 + R() * .45);  // slates run about half a metre to a metre wide
      e.set((R() - .5) * .14, -s.rot, (R() - .5) * .12);                         // old stones lean, a little, every way
      q.setFromEuler(e); m.compose(new THREE.Vector3(s.x, rise(s.x, s.z) - .05, s.z), q, new THREE.Vector3(w, h, 1)); im.setMatrixAt(i, m);
      const marble = k === 'urn' && R() < .55;                                   // the later stones are often marble, the early ones slate
      c.set(marble ? 0xd6d2c8 : 0x5e6670).offsetHSL(0, 0, (R() - .5) * .08); im.setColorAt(i, c);
    });
    im.userData.stones = list; scene.add(im);
  }
  for (const t of SPECIAL) { const g = MONUMENT[t.kind](t); g.position.set(t.x, rise(t.x, t.z) - .03, t.z); g.rotation.y = -t.rot; g.traverse(o => { o.userData.tomb = t; }); scene.add(g); }
  document.documentElement.classList.add('ch-ready');
  say_(night ? (carrying ? 'You have the lantern. Keep it low.' : 'You’re in after hours, and nobody saw. Dark as a pocket, though: there’s a lantern hanging just inside the gate. The Mathers are the brick tomb on your left.') : 'Copp’s Hill. The brick tomb on your left is the Mathers. Mind where you step; most of them don’t mind, but some do.');
});

/* ---------- the lantern on its hook, just inside the gate (Marie, 21 Dec: "I can't see anything in Copp's Hill now that
   the sun's gone down"). After dark you take it and carry it; by day it hangs there unlit. ---------- */
let carrying = false; try { carrying = night && sessionStorage.getItem('pec-copps-lantern') === '1'; } catch (e) {}
const hook = new THREE.Group();
{ const tin = new THREE.MeshStandardMaterial({ color: 0x2a2622, roughness: .5, metalness: .7 }),
    glass = new THREE.MeshStandardMaterial({ color: 0xffd9a0, emissive: night ? 0xffa040 : 0x000000, emissiveIntensity: 1.4, roughness: .2, transparent: true, opacity: .85 });
  const post = new THREE.Mesh(new THREE.CylinderGeometry(.04, .05, 1.9, 8), tin); post.position.y = .95; hook.add(post);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(.4, .04, .04), tin); arm.position.set(.18, 1.85, 0); hook.add(arm);
  const lamp = new THREE.Group(); lamp.position.set(.34, 1.5, 0);
  lamp.add(Object.assign(new THREE.Mesh(new THREE.BoxGeometry(.2, .04, .2), tin), {}));
  const g = new THREE.Mesh(new THREE.CylinderGeometry(.08, .08, .22, 12), glass); g.position.y = .13; lamp.add(g);
  const cap = new THREE.Mesh(new THREE.ConeGeometry(.13, .12, 4), tin); cap.position.y = .3; cap.rotation.y = Math.PI / 4; lamp.add(cap);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.06, .012, 6, 16), tin); ring.position.y = .4; lamp.add(ring);
  if (night) { const glow = new THREE.PointLight(0xffa040, 4, 7, 1.6); glow.position.y = .13; lamp.add(glow); }
  hook.add(lamp); hook.userData.lamp = lamp;
  hook.traverse(o => { o.userData.lantern = true; });
  const gx = GATES[0].x + 1.6, gz = GATES[0].z - 3.4; hook.position.set(gx, rise(gx, gz) - .05, gz); scene.add(hook);
  if (carrying) lamp.visible = false;
}
function takeLantern() {
  if (!night) return say_('An old storm lantern on a hook, cold. You won’t need it till dark.');
  if (carrying) return;
  carrying = true; hook.userData.lamp.visible = false; try { sessionStorage.setItem('pec-copps-lantern', '1'); } catch (e) {}
  say_('You lift the lantern off its hook. The stones come up out of the dark to meet you.');
}

/* ---------- reading a stone ---------- */
function esc(t) { return String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function read(s) {
  const head = [s.code, s.n ? 'Whitmore No. ' + s.n : '', s.year].filter(Boolean).join(' · ');
  const words = s.text ? '<p class="ch-text">' + esc(s.text) + '</p>'
    : '<p class="ch-name">' + esc(s.name || 'A stone with no legible name') + '</p><p class="ch-none">' + (s.name ? 'Whitmore didn’t copy this one in 1878, or it was set up after him. The city’s list gives the name' + (s.name.includes(',') ? 's' : '') + (s.year ? ' and ' + s.year : '') + '.' : 'The city’s survey found the stone but could not read it.') + '</p>';
  card.innerHTML = '<button class="ch-x" aria-label="Close">×</button><p class="ch-no">' + esc(head || 'Not placed on the ground') + '</p>' + words + '<p class="ch-src">' + esc(SRC) + '</p>';
  const from = document.activeElement; card.hidden = false; const x = card.querySelector('.ch-x'); x.onclick = () => { card.hidden = true; if (from && from.isConnected && from.offsetWidth) from.focus({ preventScroll: true }); }; x.focus({ preventScroll: true });
}
let sayT = 0; function say_(t) { say.textContent = t; say.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => say.classList.remove('on'), 5000); }

/* ---------- finding a name ---------- */
const find = document.getElementById('ch-find'), q = document.getElementById('ch-q'), res = document.getElementById('ch-res');
document.getElementById('ch-search').onclick = () => { find.hidden = !find.hidden; if (!find.hidden) q.focus(); };
q.addEventListener('input', () => {
  const v = q.value.trim().toLowerCase(); if (v.length < 2) { res.innerHTML = ''; return; }
  const ALL = STONES.concat(SPECIAL), hits = ALL.map((s, i) => [s, i]).filter(([s]) => (s.name + ' ' + s.text + ' ' + s.code).toLowerCase().includes(v)).slice(0, 40)
    .concat(REG.filter(s => s.text.toLowerCase().includes(v)).slice(0, 20).map(s => [s, -1]));
  res.innerHTML = hits.map(([s, i]) => '<li><button data-i="' + i + '" data-n="' + s.n + '">' + esc(s.name || s.code || 'No. ' + s.n) + (s.year ? ' <span>' + s.year + '</span>' : '') + (i < 0 && !s.tomb ? ' <em>not found on the ground</em>' : '') + '</button></li>').join('') || '<li class="none">No stone with that in it.</li>';
  res.querySelectorAll('button').forEach(b => b.onclick = () => {
    const i = +b.dataset.i, s = i >= 0 ? STONES.concat(SPECIAL)[i] : REG.find(r => r.n === +b.dataset.n); find.hidden = true; read(s);
    if (i >= 0) { walkTo = new THREE.Vector3(s.x - Math.sin(-s.rot) * 1.6, 0, s.z + Math.cos(-s.rot) * 1.6); lookAt = s; }
  });
});

/* ---------- looking and walking (the room follows your finger, as in the house) ---------- */
let yaw = 0, pitch = .1, tYaw = 0, tPitch = .1, walkTo = null, lookAt = null;
cam.position.set(GATES[0].x, 0, GATES[0].z - 2.2); yaw = tYaw = .35;       // just in at the gate by the Mathers' tomb, looking up the hill
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let down = null;
stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() }; });
stage.addEventListener('pointermove', e => { if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = cam.fov / stage.clientHeight * Math.PI / 180; tYaw = down.yaw - dx * k; tPitch = Math.max(-1.1, Math.min(1.1, down.pitch - dy * k)); lookAt = null; });
stage.addEventListener('pointerup', e => { if (down && down.moved < 8 && performance.now() - down.t < 600) tap(e.clientX, e.clientY); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); cam.fov = Math.max(30, Math.min(100, cam.fov + e.deltaY * .03)); cam.updateProjectionMatrix(); }, { passive: false });
const turn = (h, t) => h + Math.round((t - h) / (2 * Math.PI)) * 2 * Math.PI;   // the short way round
const FOV0 = cam.fov;
if (window.StepBack) StepBack({ cam, min: 30, home: FOV0, max: 100, get: () => cam.fov, set: v => { cam.fov = v; cam.updateProjectionMatrix(); },
  move: (x, z) => { walkTo = lookAt = null; cam.position.x = Math.max(1.5, Math.min(W - 1.5, x)); cam.position.z = Math.max(1.5, Math.min(D - 1.5, z)); },
  reset: () => { walkTo = lookAt = null; cam.position.set(GATES[0].x, 0, GATES[0].z - 2.2); cam.fov = FOV0; cam.updateProjectionMatrix(); tYaw = turn(.35, tYaw); tPitch = .1; } });
// the arrow keys, the same as everywhere else in the house: left and right turn, up and down walk
addEventListener('keydown', e => { if (!/^Arrow/.test(e.key) || (e.target.closest && e.target.closest('input,select,textarea,[role=slider]'))) return; e.preventDefault(); lookAt = null;
  if (e.key === 'ArrowLeft') tYaw -= .12; else if (e.key === 'ArrowRight') tYaw += .12;
  else { const d = e.key === 'ArrowUp' ? 1.2 : -1.2, p = cam.position; walkTo = null; p.x = Math.max(1.5, Math.min(W - 1.5, p.x + Math.sin(tYaw) * d)); p.z = Math.max(1.5, Math.min(D - 1.5, p.z - Math.cos(tYaw) * d)); } });
function tap(cx, cy) {
  const r = stage.getBoundingClientRect(); ndc.set((cx - r.left) / r.width * 2 - 1, -((cy - r.top) / r.height) * 2 + 1); ray.setFromCamera(ndc, cam);
  const hit = ray.intersectObjects(scene.children, true)[0]; if (!hit) return;
  if (hit.object.userData.stones && hit.instanceId != null && !hit.object.userData.tomb) return read(hit.object.userData.stones[hit.instanceId]);
  if (hit.object.userData.gate === 'in') { location.href = '../index.html?room=gatel'; return; }
  if (hit.object.userData.gate === 'hull') return say_(['The latch jams. It always jams.', 'You rattle the Hull Street gate. The lock has opinions, and they are all no.', 'Stuck fast. Out the way you came, by the Mathers.'][Math.floor(Math.random() * 3)]);
  if (hit.object.userData.lantern) return takeLantern();
  if (hit.object.userData.tomb) return read(hit.object.userData.tomb);
  if (hit.object.userData.ground) walkTo = new THREE.Vector3(Math.max(1.5, Math.min(W - 1.5, hit.point.x)), 0, Math.max(1.5, Math.min(D - 1.5, hit.point.z)));
}
/* ---------- Boston's weather, live (Marie, 22 Dec): the same Open-Meteo feed the house uses (PecSky.wx, shared through
   sessionStorage). Cloud greys the sky and dims the sun; fog closes in; rain and snow fall, slanted by the real wind;
   snow lying in Boston lies on the grass here; a storm flashes. Test with ?wx=code,cloud%,snowcm,wind,winddir
   (for example ?wx=73,90,5,12,300 for snow). ---------- */
const TICK = [];
function applyWeather(c) {
  const kind = PecSky.kind(c), cloud = Math.max(0, Math.min(100, c.cloud_cover != null ? c.cloud_cover : 0)) / 100;
  const grey = new THREE.Color(night ? 0x14161c : 0x8f959c), k = Math.min(.85, cloud * .8);
  scene.background.lerp(grey, k); scene.fog.color.lerp(grey, k);
  sun.intensity *= 1 - .7 * cloud; hemi.intensity *= 1 - .25 * cloud;
  if (kind === 'fog') { scene.fog.near = 4; scene.fog.far = night ? 35 : 60; }
  else if (kind === 'rain' || kind === 'snow' || kind === 'storm') { scene.fog.far = Math.min(scene.fog.far, night ? 120 : 260); }
  if ((c.snow_depth || 0) > .005) {                               // snow on the ground: white grass, and the setts dusted over
    ground.material.map = null; ground.material.color.set(0xe6eaef); ground.material.roughness = .8; ground.material.needsUpdate = true;
    sm.material.color.set(0xc8ccd2);
  }
  if (kind === 'rain' || kind === 'storm' || kind === 'snow') {
    const snow = kind === 'snow', N = snow ? 2500 : 3500, B = 36, H = 24;
    const wind = Math.min(20, c.wind_speed_10m || 5), to = dirAz(0, (c.wind_direction_10m || 270) + 180, 1);   // the wind blows from its bearing
    const drift = new THREE.Vector3(to.x, 0, to.z).multiplyScalar(wind * (snow ? .12 : .05));
    const fall = snow ? 1.1 : 9, pos = new Float32Array(N * (snow ? 3 : 6));
    const seed = []; for (let i = 0; i < N; i++) seed.push([Math.random() * B - B / 2, Math.random() * H, Math.random() * B - B / 2]);
    let obj;
    if (snow) { obj = new THREE.Points(new THREE.BufferGeometry(), new THREE.PointsMaterial({ color: 0xffffff, size: .07, transparent: true, opacity: .9, depthWrite: false })); }
    else { obj = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: night ? 0x8a94a8 : 0xc8d0da, transparent: true, opacity: .45 })); }
    obj.geometry.setAttribute('position', new THREE.BufferAttribute(pos, 3)); obj.frustumCulled = false; scene.add(obj);
    const streak = drift.clone().multiplyScalar(.06).add(new THREE.Vector3(0, .55, 0));
    let t = 0;
    TICK.push(dt => {
      if (calm) dt = 0;
      t += dt; const p = cam.position;
      for (let i = 0; i < N; i++) {
        const sd = seed[i]; sd[1] -= fall * dt; sd[0] += drift.x * dt + (snow ? Math.sin(t * 1.3 + i) * .2 * dt : 0); sd[2] += drift.z * dt;
        if (sd[1] < -2) { sd[1] += H; sd[0] = Math.random() * B - B / 2; sd[2] = Math.random() * B - B / 2; }
        const x = p.x + ((sd[0] % B) + B * 1.5) % B - B / 2, z = p.z + ((sd[2] % B) + B * 1.5) % B - B / 2, y = p.y - 2 + sd[1];
        if (snow) pos.set([x, y, z], i * 3); else pos.set([x, y, z, x + streak.x, y + streak.y, z + streak.z], i * 6);
      }
      obj.geometry.attributes.position.needsUpdate = true;
    });
  }
  if (kind === 'storm' && !calm) {                                // lightning, now and then
    let next = 4 + Math.random() * 8, flash = 0; const base = hemi.intensity;
    TICK.push(dt => { next -= dt; if (next < 0) { flash = .25; next = 6 + Math.random() * 14; } flash = Math.max(0, flash - dt); hemi.intensity = base + (flash > 0 ? 3 * (flash > .15 || flash < .06 ? 1 : 0) : 0); });
  }
  const words = { snow: 'Snow coming down on the stones.', rain: 'Rain, and the slates going dark with it.', storm: 'A storm over the harbour. Keep away from the trees.', fog: 'Fog off the water. You won’t see the far wall.' }[kind];
  if (words) setTimeout(() => say_(words), 6500);
}
if (window.PecSky && PecSky.wx) PecSky.wx(applyWeather);

const clock = new THREE.Clock();
(function frame() {
  const dt = Math.min(clock.getDelta(), .05);
  for (const f of TICK) f(dt);
  if (walkTo) { const p = cam.position, d = new THREE.Vector3(walkTo.x - p.x, 0, walkTo.z - p.z), L = d.length(), step = calm ? L : Math.min(L, dt * 3.2);
    if (L < .05) walkTo = null; else { p.x += d.x / L * step; p.z += d.z / L * step; if (!lookAt && L > .5) tYaw = -Math.atan2(-d.x, -d.z); } }
  if (lookAt) { tYaw = -Math.atan2(-(lookAt.x - cam.position.x), -(lookAt.z - cam.position.z)); tPitch = .25; }
  if (window.CH && CH.plan) { renderer.render(scene, cam); return requestAnimationFrame(frame); }
  cam.position.y = walkY(cam.position.x, cam.position.z) + EYE;
  const ease = calm ? 1 : 1 - Math.pow(.001, dt); yaw += (tYaw - yaw) * ease; pitch += (tPitch - pitch) * ease;
  SKY.group.position.copy(cam.position); cam.rotation.set(-pitch, -yaw, 0); lantern.position.copy(cam.position).add(new THREE.Vector3(.3, -.4, 0)); lantern.intensity = carrying ? 30 : 0;
  renderer.render(scene, cam); requestAnimationFrame(frame);
})();
window.CH = { scene, rise, cam, STONES: () => STONES, SPECIAL: () => SPECIAL, tap, go(x, z) { cam.position.set(x, 0, z); walkTo = null; }, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; } };

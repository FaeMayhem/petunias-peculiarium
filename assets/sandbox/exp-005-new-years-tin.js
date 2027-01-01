/* No. 005, New Year's tin (31 Dec 2026). Molybdomancy: on New Year's Eve you melt a spoonful of tin or lead over a candle, tip it
   into cold water, fish out whatever shape it froze into, hold it up to the candle and read next year from its shadow on the wall.
   Everything here is worked out, nothing is drawn:
   - the pour is a few hundred drops of hot metal falling, hitting the water, spitting sideways in steam, cooling, and freezing where
     they touch something already frozen (so it branches like the real thing, and no two pours agree);
   - the frozen drops are turned into one surface by marching cubes, done here every few frames while it is still hot;
   - the shadow on the card is the tin's triangles, each one projected from the flame onto the card's plane and filled in;
   - the reading is done by looking at the card's pixels: fingers (peaks round the edge), holes, pieces, how long, which way it leans.
   The book it reads from is mine. It turns slowly on its thread, so the fortune on the card changes while you watch.
   Tap the ladle to pour another (the old ones line up at the front); the card to have it read; the tin to turn it; an old one to
   hang it back up. Today's first pour is seeded from the date in Boston, so everyone gets the same one on the same day. */
import { edgeTable, triTable } from './lib/mc-tables.js';

export async function build(ctx) {
  const { THREE, group, tappable, say, calm, onFrame } = ctx;
  const root = new THREE.Group(); root.position.copy(ctx.plinth); group.add(root);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);

  // ---------- a seeded random, so a pour can be made again ----------
  const dayKey = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date());
  let seed = [...dayKey].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 2654435761) >>> 0, 7);
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };

  // ---------- materials ----------
  const copper = new THREE.MeshStandardMaterial({ color: 0x9a5a34, metalness: .85, roughness: .38 });
  const iron = new THREE.MeshStandardMaterial({ color: 0x2a2624, metalness: .6, roughness: .55 });
  const brass = new THREE.MeshStandardMaterial({ color: 0xa8843e, metalness: .9, roughness: .35 });
  const wax = new THREE.MeshStandardMaterial({ color: 0xeee4cc, roughness: .6, emissive: 0x3a2008, emissiveIntensity: .25 });
  // tin: dull silver when cold; hot parts glow by a per-vertex heat worked into the shader
  const tinMat = new THREE.MeshStandardMaterial({ color: 0x9a9a98, metalness: .9, roughness: .42, side: THREE.DoubleSide });
  tinMat.onBeforeCompile = sh => {
    sh.vertexShader = 'attribute float heat;\nvarying float vHeat;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvHeat = heat;');
    sh.fragmentShader = 'varying float vHeat;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\nfloat hh = clamp(vHeat, 0., 1.);\ntotalEmissiveRadiance += mix(vec3(.5,.04,0.), vec3(1.,.42,.08), hh*hh) * hh * 1.7;\ndiffuseColor.rgb *= 1. - .9*hh;');
  };

  // ---------- the basin of cold water ----------
  const B = V(-.13, 0, .26), BR = .12, YW = .078, YB = .014;
  const bprof = []; for (let i = 0; i <= 12; i++) { const t = i / 12; bprof.push(new THREE.Vector2(.07 + .065 * Math.sin(t * Math.PI / 2) + (t > .92 ? .006 : 0), t * .09)); }
  for (let i = 12; i >= 0; i--) { const t = i / 12; bprof.push(new THREE.Vector2(.064 + .062 * Math.sin(t * Math.PI / 2), .008 + t * .082)); }
  const basin = new THREE.Mesh(new THREE.LatheGeometry(bprof, 48), copper); basin.position.copy(B); basin.castShadow = basin.receiveShadow = true; root.add(basin);
  const water = new THREE.Mesh(new THREE.CircleGeometry(.124, 48), new THREE.MeshStandardMaterial({ color: 0x1c2a30, roughness: .06, metalness: .3, transparent: true, opacity: .55, depthWrite: false }));
  water.rotation.x = -Math.PI / 2; water.position.set(B.x, YW, B.z); root.add(water);
  const rings = []; const ringMat = new THREE.MeshBasicMaterial({ color: 0xcfe2ea, transparent: true, opacity: 0, depthWrite: false });
  for (let i = 0; i < 6; i++) { const r = new THREE.Mesh(new THREE.RingGeometry(.9, 1, 40), ringMat.clone()); r.rotation.x = -Math.PI / 2; r.position.set(B.x, YW + .001, B.z); r.scale.setScalar(.004); r.visible = false; r.userData.t = 9; root.add(r); rings.push(r); }
  let ringI = 0;
  function ripple(x, z) { const r = rings[ringI++ % rings.length]; r.position.x = x; r.position.z = z; r.userData.t = 0; r.visible = true; }

  // ---------- the ladle, over the basin ----------
  const ladle = new THREE.Group(); ladle.position.set(B.x + .11, .2, B.z); root.add(ladle);
  const bowl = new THREE.Mesh(new THREE.SphereGeometry(.032, 24, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), iron); bowl.position.x = -.1; ladle.add(bowl);
  const melt = new THREE.Mesh(new THREE.CircleGeometry(.029, 24), new THREE.MeshStandardMaterial({ color: 0x331100, emissive: 0xff8a2a, emissiveIntensity: 2.2 }));
  melt.rotation.x = -Math.PI / 2; melt.position.set(-.1, -.006, 0); ladle.add(melt);
  const handle = new THREE.Mesh(new THREE.CylinderGeometry(.004, .005, .15, 8), iron); handle.rotation.z = Math.PI / 2 - .12; handle.position.set(-.005, .008, 0); ladle.add(handle);
  const grip = new THREE.Mesh(new THREE.CylinderGeometry(.009, .009, .06, 12), new THREE.MeshStandardMaterial({ color: 0x3a2414, roughness: .7 })); grip.rotation.z = Math.PI / 2 - .12; grip.position.set(.09, .02, 0); ladle.add(grip);
  // its little iron stand
  const post = new THREE.Mesh(new THREE.CylinderGeometry(.005, .005, .2, 8), iron); post.position.set(B.x + .11, .1, B.z); root.add(post);
  const foot = new THREE.Mesh(new THREE.CylinderGeometry(.03, .034, .008, 20), iron); foot.position.set(B.x + .11, .004, B.z); root.add(foot);
  const lipLocal = V(-.13, .002, 0);

  // ---------- the candle ----------
  const C = V(.25, .3, .15);
  const dish = new THREE.Mesh(new THREE.CylinderGeometry(.045, .05, .01, 28), brass); dish.position.set(C.x, .005, C.z); root.add(dish);
  const stick = new THREE.Mesh(new THREE.CylinderGeometry(.012, .018, .05, 20), brass); stick.position.set(C.x, .035, C.z); root.add(stick);
  const candle = new THREE.Mesh(new THREE.CylinderGeometry(.013, .013, .23, 20), wax); candle.position.set(C.x, .175, C.z); candle.castShadow = true; root.add(candle);
  const flame = new THREE.Mesh(new THREE.SphereGeometry(.007, 12, 10), new THREE.MeshBasicMaterial({ color: 0xffd9a0, toneMapped: false }));
  flame.scale.set(1, 2.2, 1); flame.position.copy(C); root.add(flame);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: softDot(THREE, 'rgba(255,190,110,'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .5 }));
  halo.scale.setScalar(.09); halo.position.copy(C); root.add(halo);
  const glow = new THREE.PointLight(0xffa860, .5, 1.4, 2); glow.position.copy(C); root.add(glow);

  // ---------- the gallows the tin hangs from, and the card its shadow falls on ----------
  const H = V(.06, .3, -.02);                     // where the tin hangs
  const arm0 = V(.2, .47, -.13);
  const gpost = new THREE.Mesh(new THREE.CylinderGeometry(.005, .005, .47, 8), brass); gpost.position.set(arm0.x, .235, arm0.z); root.add(gpost);
  const gfoot = new THREE.Mesh(new THREE.CylinderGeometry(.028, .032, .008, 20), brass); gfoot.position.set(arm0.x, .004, arm0.z); root.add(gfoot);
  const armLen = Math.hypot(H.x - arm0.x, H.z - arm0.z);
  const arm = new THREE.Mesh(new THREE.CylinderGeometry(.004, .004, armLen, 8), brass);
  arm.position.set((H.x + arm0.x) / 2, arm0.y, (H.z + arm0.z) / 2); arm.rotation.z = Math.PI / 2; arm.rotation.y = Math.atan2(-(H.z - arm0.z), H.x - arm0.x); root.add(arm);
  const thread = new THREE.Line(new THREE.BufferGeometry().setFromPoints([V(H.x, arm0.y, H.z), V(H.x, H.y, H.z)]), new THREE.LineBasicMaterial({ color: 0x2a2018 }));
  thread.raycast = () => {}; root.add(thread);      // a line catches every tap near it otherwise

  const K = C.clone().add(H.clone().sub(C).multiplyScalar(2.0)); K.y = .3;     // the card's middle, on from the tin
  const nrm = C.clone().sub(K); nrm.y = 0; nrm.normalize();                    // it faces the flame
  const up = V(0, 1, 0), rt = new THREE.Vector3().crossVectors(up, nrm);
  const CWm = .3, CHm = .26;                                                   // the card, in metres
  const cardC = document.createElement('canvas'); cardC.width = 600; cardC.height = 520; const cg = cardC.getContext('2d');
  const cardT = new THREE.CanvasTexture(cardC); cardT.colorSpace = THREE.SRGBColorSpace; cardT.anisotropy = 4;
  const card = new THREE.Mesh(new THREE.PlaneGeometry(CWm, CHm), new THREE.MeshStandardMaterial({ map: cardT, roughness: .95 }));
  card.position.copy(K); card.lookAt(K.clone().add(nrm)); card.receiveShadow = true; root.add(card);
  const back = new THREE.Mesh(new THREE.BoxGeometry(CWm + .02, CHm + .02, .008), new THREE.MeshStandardMaterial({ color: 0x3b2818, roughness: .7 }));
  back.position.copy(K).addScaledVector(nrm, -.006); back.quaternion.copy(card.quaternion); root.add(back);
  for (const s of [-1, 1]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(.012, .3, .012), back.material);
    leg.position.copy(K).addScaledVector(rt, s * (CWm / 2 - .02)).addScaledVector(nrm, -.02); leg.position.y = .11; leg.quaternion.copy(card.quaternion); root.add(leg); }
  const strut = new THREE.Mesh(new THREE.BoxGeometry(.01, .34, .01), back.material);
  strut.position.copy(K).addScaledVector(nrm, -.07); strut.position.y = .16; strut.quaternion.copy(card.quaternion); strut.rotateX(-.35); root.add(strut);

  // the shadow is drawn small first, black on white, where it can be measured, then laid on the card
  const AW = 240, AH = 208; const an = document.createElement('canvas'); an.width = AW; an.height = AH; const ag = an.getContext('2d', { willReadFrequently: true });

  // ---------- steam ----------
  const NS = 70, steamPos = new Float32Array(NS * 3), steamLife = new Float32Array(NS).fill(9), steamVel = [];
  for (let i = 0; i < NS; i++) { steamVel.push(V(0, 0, 0)); steamPos[i * 3 + 1] = -9; }
  const steamGeo = new THREE.BufferGeometry(); steamGeo.setAttribute('position', new THREE.BufferAttribute(steamPos, 3));
  const steam = new THREE.Points(steamGeo, new THREE.PointsMaterial({ size: .05, map: softDot(THREE, 'rgba(235,235,235,'), transparent: true, opacity: .4, depthWrite: false, sizeAttenuation: true }));
  steam.frustumCulled = false; steam.raycast = () => {}; root.add(steam);
  let steamI = 0;
  function puff(x, z) { const i = steamI++ % NS; steamPos[i * 3] = x; steamPos[i * 3 + 1] = YW + .005; steamPos[i * 3 + 2] = z; steamLife[i] = 0; steamVel[i].set((rnd() - .5) * .03, .05 + rnd() * .05, (rnd() - .5) * .03); }
  // parked out of sight, but inside the piece's own box (the archive sizes its case from that)
  function parkSteam(i) { steamPos[i * 3] = B.x; steamPos[i * 3 + 1] = YB; steamPos[i * 3 + 2] = B.z; }
  for (let i = 0; i < NS; i++) parkSteam(i);

  // ---------- the pour: drops of hot metal ----------
  const R = .0042, KR = .0135, ISO = .4;          // a drop's size; the reach of its blob; where the surface is
  function newPour() { return { drops: [], frozen: new Map(), left: 200 + Math.floor(rnd() * 150), rate: 120 + rnd() * 120, acc: 0, wob: rnd() * 6, swirl: (rnd() - .5) * 1.2, spit: .35 + rnd() * .5, t: 0, done: false }; }
  const cell = R * 2.2, hk = (x, y, z) => Math.floor(x / cell) + ',' + Math.floor(y / cell) + ',' + Math.floor(z / cell);
  function nearFrozen(p, pr) {
    const cx = Math.floor(p.x / cell), cy = Math.floor(p.y / cell), cz = Math.floor(p.z / cell);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (let k = -1; k <= 1; k++) {
      const l = pr.frozen.get((cx + i) + ',' + (cy + j) + ',' + (cz + k)); if (!l) continue;
      for (const q of l) if (p.distanceToSquared(q.p) < (R * 2.1) ** 2) return q;
    }
    return null;
  }
  function freeze(d, pr) { d.frozen = true; d.v.set(0, 0, 0); const k = hk(d.p.x, d.p.y, d.p.z); (pr.frozen.get(k) || pr.frozen.set(k, []).get(k)).push(d); }
  function lip() { ladle.updateMatrix(); return lipLocal.clone().applyMatrix4(ladle.matrix); }
  function stepPour(pr, dt, fx) {
    pr.t += dt;
    if (pr.left > 0) {   // pour, in pulses, from a lip that wanders a little
      pr.acc += dt * pr.rate * (.6 + .4 * Math.sin(pr.t * 9 + pr.wob));
      const L = lip();
      while (pr.acc >= 1 && pr.left > 0) { pr.acc--; pr.left--;
        const a = pr.wob + pr.t * 2.3;
        pr.drops.push({ p: V(L.x + Math.cos(a) * .004 + (rnd() - .5) * .002, L.y, L.z + Math.sin(a * 1.3) * .004 + (rnd() - .5) * .002), v: V(-.05 - rnd() * .03, -.2, (rnd() - .5) * .04), T: 1, wet: false, frozen: false }); }
    }
    let moving = 0;
    for (const d of pr.drops) {
      if (d.frozen) { d.T = Math.max(0, d.T - dt * .5); continue; }
      moving++;
      if (!d.wet) {
        d.v.y -= 9.8 * dt; d.T -= dt * .05;
        if (d.p.y < YW) {        // it hits the water: it slows hard, and the steam throws it sideways
          d.wet = true; const s = d.v.length(); d.v.multiplyScalar(.25);
          const a = rnd() * Math.PI * 2, k = pr.spit * s * (.2 + rnd());
          d.v.x += Math.cos(a) * k * .6; d.v.z += Math.sin(a) * k * .6; d.v.y += (rnd() - .3) * k * .5;
          if (fx && rnd() < .25) { puff(d.p.x, d.p.z); if (rnd() < .3) ripple(d.p.x, d.p.z); }
        }
      } else {
        d.v.y -= 7.5 * dt; d.v.multiplyScalar(Math.exp(-10 * dt));
        d.v.x += -d.p.z * pr.swirl * dt * .5 + (rnd() - .5) * .25 * dt; d.v.z += d.p.x * pr.swirl * dt * .5 + (rnd() - .5) * .25 * dt;
        d.T -= dt * (1.8 + rnd() * 1.4);
      }
      d.p.addScaledVector(d.v, dt);
      // the basin's floor and wall
      const rx = d.p.x - B.x, rz = d.p.z - B.z, rr = Math.hypot(rx, rz);
      if (rr > BR - .01 - R) { d.p.x = B.x + rx / rr * (BR - .01 - R); d.p.z = B.z + rz / rr * (BR - .01 - R); d.v.multiplyScalar(.3); }
      if (d.p.y < YB + R) { d.p.y = YB + R; d.v.y = 0; d.v.x *= .8; d.v.z *= .8; if (d.T < .55 || d.v.lengthSq() < 1e-4) { freeze(d, pr); continue; } }
      if (d.wet) {
        const q = nearFrozen(d.p, pr);
        if (q && d.T > .7 && rnd() < .85) { const n = d.p.clone().sub(q.p).normalize(); const vn = d.v.dot(n); if (vn < 0) d.v.addScaledVector(n, -vn * 1.2); d.p.copy(q.p).addScaledVector(n, R * 2.1); }
        else if (q) { const dir = d.p.clone().sub(q.p); if (dir.lengthSq() < 1e-10) dir.set(0, 1, 0); d.p.copy(q.p).addScaledVector(dir.normalize(), R * 1.55); freeze(d, pr); continue; }
        if (d.T < .25) { freeze(d, pr); continue; }
      }
    }
    if (pr.left <= 0 && moving === 0 && !pr.done) pr.done = true;
    return moving;
  }

  // ---------- marching cubes: the drops made into one skin ----------
  const EO = [[0, 1], [1, 2], [3, 2], [0, 3], [4, 5], [5, 6], [7, 6], [4, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
  const CO = [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]];
  function skin(drops, centre) {
    const mn = V(1e9, 1e9, 1e9), mx = V(-1e9, -1e9, -1e9);
    for (const d of drops) { mn.min(d.p); mx.max(d.p); }
    mn.subScalar(KR * 1.1); mx.addScalar(KR * 1.1);
    const ext = mx.clone().sub(mn), h = Math.max(ext.x, ext.y, ext.z) / 46, s = Math.max(h, .0022);
    const nx = Math.ceil(ext.x / s) + 2, ny = Math.ceil(ext.y / s) + 2, nz = Math.ceil(ext.z / s) + 2;
    const F = new Float32Array(nx * ny * nz), Ht = new Float32Array(nx * ny * nz), id = (i, j, k) => i + nx * (j + ny * k);
    const reach = Math.ceil(KR / s), K2 = KR * KR;
    for (const d of drops) {
      const ci = Math.round((d.p.x - mn.x) / s), cj = Math.round((d.p.y - mn.y) / s), ck = Math.round((d.p.z - mn.z) / s);
      for (let k = Math.max(0, ck - reach); k <= Math.min(nz - 1, ck + reach); k++) for (let j = Math.max(0, cj - reach); j <= Math.min(ny - 1, cj + reach); j++) for (let i = Math.max(0, ci - reach); i <= Math.min(nx - 1, ci + reach); i++) {
        const dx = mn.x + i * s - d.p.x, dy = mn.y + j * s - d.p.y, dz = mn.z + k * s - d.p.z, q = dx * dx + dy * dy + dz * dz;
        if (q < K2) { const w = (1 - q / K2) ** 3; const n = id(i, j, k); F[n] += w; Ht[n] += w * d.T; }
      }
    }
    const f = (i, j, k) => F[id(Math.min(nx - 1, Math.max(0, i)), Math.min(ny - 1, Math.max(0, j)), Math.min(nz - 1, Math.max(0, k)))];
    const pos = [], nor = [], heat = [], ev = new Array(12);
    const g = (i, j, k) => [f(i - 1, j, k) - f(i + 1, j, k), f(i, j - 1, k) - f(i, j + 1, k), f(i, j, k - 1) - f(i, j, k + 1)];
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      let ci = 0; const vals = [];
      for (let c = 0; c < 8; c++) { const v = F[id(i + CO[c][0], j + CO[c][1], k + CO[c][2])]; vals.push(v); if (v < ISO) ci |= 1 << c; }
      const bits = edgeTable[ci]; if (!bits) continue;
      for (let e = 0; e < 12; e++) if (bits & (1 << e)) {
        const [a, b] = EO[e], A = CO[a], Bc = CO[b], va = vals[a], vb = vals[b], t = (ISO - va) / (vb - va || 1e-9);
        const ga = g(i + A[0], j + A[1], k + A[2]), gb = g(i + Bc[0], j + Bc[1], k + Bc[2]);
        const na = id(i + A[0], j + A[1], k + A[2]), nb = id(i + Bc[0], j + Bc[1], k + Bc[2]);
        const ha = Ht[na] / (F[na] || 1), hb = Ht[nb] / (F[nb] || 1);
        ev[e] = [mn.x + (i + A[0] + t * (Bc[0] - A[0])) * s - centre.x, mn.y + (j + A[1] + t * (Bc[1] - A[1])) * s - centre.y, mn.z + (k + A[2] + t * (Bc[2] - A[2])) * s - centre.z,
                 ga[0] + t * (gb[0] - ga[0]), ga[1] + t * (gb[1] - ga[1]), ga[2] + t * (gb[2] - ga[2]), ha + t * (hb - ha)];
      }
      for (let m = ci * 16; triTable[m] !== -1; m += 3) for (const e of [triTable[m], triTable[m + 1], triTable[m + 2]]) {
        const v = ev[e]; pos.push(v[0], v[1], v[2]); const l = Math.hypot(v[3], v[4], v[5]) || 1; nor.push(v[3] / l, v[4] / l, v[5] / l); heat.push(v[6]);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    geo.setAttribute('heat', new THREE.Float32BufferAttribute(heat, 1)); geo.computeBoundingSphere(); return geo;
  }
  const centreOf = drops => { const c = V(0, 0, 0); for (const d of drops) c.add(d.p); return c.multiplyScalar(1 / Math.max(1, drops.length)); };

  // ---------- the tins: the one hanging, and the old ones lined up at the front ----------
  let hanging = null, pour = null, lifting = null, turnSpeed = calm ? 0 : .22, nudge = 0;
  const old = [];
  function makeTin(drops) {
    const c = centreOf(drops), geo = skin(drops, c), m = new THREE.Mesh(geo, tinMat); m.castShadow = true;
    const t = new THREE.Group(); t.add(m); t.position.copy(c); t.userData = { drops, mesh: m, born: dayKey, no: ++pourNo, top: 0 };
    geo.computeBoundingBox(); t.userData.top = geo.boundingBox.max.y; t.userData.size = geo.boundingBox.getSize(V(0, 0, 0));
    tappable(t, () => tapTin(t)); root.add(t); return t;
  }
  let pourNo = 0;
  // held up to the flame on edge, as you would hold it: the flat of it turns toward the candle and away again as it goes round
  function upright(t, k) { const m = t.userData.mesh; m.rotation.x = k * Math.PI / 2; m.updateMatrix();
    const b = m.geometry.boundingBox.clone().applyMatrix4(m.matrix); t.userData.top = b.max.y; }
  function hang(t) { hanging = t; upright(t, 1); t.position.set(H.x, H.y, H.z); t.scale.setScalar(1); t.rotation.set(0, 0, 0); }
  function shelve(t) {
    upright(t, 0); old.unshift(t); while (old.length > 3) { const o = old.pop(); root.remove(o); o.traverse(m => m.geometry && m.geometry.dispose()); }
    old.forEach((o, i) => { o.scale.setScalar(.6); o.rotation.set(0, i * 1.1, 0); const ph = (78 + i * 22) * Math.PI / 180; o.position.set(Math.sin(ph) * .37, .002 - o.userData.mesh.geometry.boundingBox.min.y * .6, Math.cos(ph) * .37); });
  }
  function tapTin(t) {
    if (t === hanging) { nudge += Math.PI / 4; say('Turned an eighth. The card reads it again as it goes round.'); return; }
    if (lifting || (pour && !pour.done)) return;
    const i = old.indexOf(t); if (i < 0) return; old.splice(i, 1);
    if (hanging) shelve(hanging); hang(t); readAloud('Hung back up: pour No. ' + t.userData.no + '. ');
  }

  // today's first pour, worked out at once (the same for everyone on the same day)
  {
    const pr = newPour(); ladle.rotation.z = .5; let n = 0;
    while (!pr.done && n++ < 4000) stepPour(pr, 1 / 200, false);
    ladle.rotation.z = 0;
    for (const d of pr.drops) d.T = 0;
    hang(makeTin(pr.drops));
  }

  // ---------- the shadow, and reading it ----------
  const tmp = V(0, 0, 0), wq = new THREE.Vector3();
  const nC = nrm.dot(K.clone().sub(C));
  function project(p) {     // a point in the piece's space → a point on the card, in the small canvas's pixels
    const dx = p.x - C.x, dy = p.y - C.y, dz = p.z - C.z, den = nrm.x * dx + nrm.y * dy + nrm.z * dz;
    if (den > -1e-6) return null; const t = nC / den;
    const qx = C.x + t * dx - K.x, qy = C.y + t * dy - K.y, qz = C.z + t * dz - K.z;
    return [(qx * rt.x + qy * rt.y + qz * rt.z) / CWm * AW + AW / 2, AH / 2 - qy / CHm * AH];
  }
  function drawShadow() {
    ag.fillStyle = '#fff'; ag.fillRect(0, 0, AW, AH); if (!hanging) return;
    const m = hanging.userData.mesh; m.updateWorldMatrix(true, false);
    const toRoot = new THREE.Matrix4().copy(root.matrixWorld).invert().multiply(m.matrixWorld);
    const P = m.geometry.attributes.position.array; ag.fillStyle = '#000'; ag.beginPath();
    for (let i = 0; i < P.length; i += 9) {
      const pts = [];
      for (let k = 0; k < 3; k++) { tmp.set(P[i + k * 3], P[i + k * 3 + 1], P[i + k * 3 + 2]).applyMatrix4(toRoot); const q = project(tmp); if (!q) break; pts.push(q); }
      if (pts.length < 3) continue;
      const area = (pts[1][0] - pts[0][0]) * (pts[2][1] - pts[0][1]) - (pts[2][0] - pts[0][0]) * (pts[1][1] - pts[0][1]);
      const [a, b, c] = area < 0 ? [pts[0], pts[2], pts[1]] : pts;      // all one way round, so overlaps add instead of cancelling
      ag.moveTo(a[0], a[1]); ag.lineTo(b[0], b[1]); ag.lineTo(c[0], c[1]); ag.closePath();
    }
    ag.fill('nonzero');
    // the thread's shadow
    const t0 = project(V(H.x, arm0.y, H.z)), t1 = project(wq.set(H.x, hanging.position.y + hanging.userData.top, H.z));
    if (t0 && t1) { ag.strokeStyle = '#000'; ag.lineWidth = .8; ag.beginPath(); ag.moveTo(t0[0], t0[1]); ag.lineTo(t1[0], t1[1]); ag.stroke(); }
  }
  function measure() {
    const img = ag.getImageData(0, 0, AW, AH).data, M = new Uint8Array(AW * AH);
    // the thread is left out of the measuring: only the tin's own shadow, below where the thread meets it
    const t1 = hanging && project(wq.set(H.x, hanging.position.y + hanging.userData.top, H.z)); const y0 = t1 ? Math.max(0, Math.floor(t1[1]) - 1) : 0;
    let area = 0, sx = 0, sy = 0;
    for (let y = y0; y < AH; y++) for (let x = 0; x < AW; x++) if (img[(y * AW + x) * 4] < 128) { M[y * AW + x] = 1; area++; sx += x; sy += y; }
    if (area < 20) return null;
    const cx = sx / area, cy = sy / area; let xx = 0, yy = 0, xy = 0;
    let x0 = AW, x1 = 0, ya = AH, yb = 0;
    for (let y = 0; y < AH; y++) for (let x = 0; x < AW; x++) if (M[y * AW + x]) { const a = x - cx, b = y - cy; xx += a * a; yy += b * b; xy += a * b; x0 = Math.min(x0, x); x1 = Math.max(x1, x); ya = Math.min(ya, y); yb = Math.max(yb, y); }
    xx /= area; yy /= area; xy /= area;
    const tr = xx + yy, det = xx * yy - xy * xy, l1 = tr / 2 + Math.sqrt(Math.max(0, tr * tr / 4 - det)), l2 = tr / 2 - Math.sqrt(Math.max(0, tr * tr / 4 - det));
    const long = Math.sqrt(l1 / Math.max(l2, 1e-6)), ang = .5 * Math.atan2(2 * xy, xx - yy);           // major axis, from the horizontal
    let lean = 90 - Math.abs(ang * 180 / Math.PI); lean = (ang < 0 ? 1 : -1) * lean;                         // degrees from upright: + leans right
    if (Math.abs(ang * 180 / Math.PI) < 1) lean = 90;
    // components: pieces of shadow, and holes (white that can't reach the edge)
    const lab = new Int32Array(AW * AH); let pieces = 0, holes = 0;
    const fill = (s, val, want) => { const st = [s]; lab[s] = val; let n = 0; while (st.length) { const p = st.pop(); n++; const x = p % AW, y = (p / AW) | 0;
      for (const q of [x > 0 ? p - 1 : -1, x < AW - 1 ? p + 1 : -1, y > 0 ? p - AW : -1, y < AH - 1 ? p + AW : -1]) if (q >= 0 && !lab[q] && M[q] === want) { lab[q] = val; st.push(q); } } return n; };
    for (let x = 0; x < AW; x++) for (const y of [0, AH - 1]) { const p = y * AW + x; if (!lab[p] && !M[p]) fill(p, -1, 0); }
    for (let y = 0; y < AH; y++) for (const x of [0, AW - 1]) { const p = y * AW + x; if (!lab[p] && !M[p]) fill(p, -1, 0); }
    for (let p = 0; p < AW * AH; p++) if (!lab[p]) { if (M[p]) { if (fill(p, 1, 1) >= 8) pieces++; } else if (fill(p, -2, 0) >= 5) holes++; }
    // fingers: walk out from the middle in 120 directions; count the reaches that stand out from their neighbours
    const N = 120, reach = new Float32Array(N);
    for (let a = 0; a < N; a++) { const th = a / N * Math.PI * 2, c = Math.cos(th), s = Math.sin(th);
      for (let r = 0; r < 200; r += .5) { const x = Math.round(cx + c * r), y = Math.round(cy + s * r); if (x < 0 || y < 0 || x >= AW || y >= AH) break; if (M[y * AW + x]) reach[a] = r; } }
    const sm = reach.map((_, a) => (reach[(a + N - 1) % N] + reach[a] * 2 + reach[(a + 1) % N]) / 4);
    const mean = sm.reduce((s, v) => s + v, 0) / N; let fingers = 0; const tips = [];
    for (let a = 0; a < N; a++) { let top = true; for (let k = -7; k <= 7 && top; k++) if (k && sm[(a + k + N) % N] > sm[a]) top = false;
      if (!top) continue; let lo = 1e9; for (let k = -12; k <= 12; k++) lo = Math.min(lo, sm[(a + k + N) % N]);
      if (sm[a] > mean * 1.12 && sm[a] - lo > mean * .22) { fingers++; tips.push(a / N * 360); } }
    const perim = (() => { let n = 0; for (let y = 1; y < AH - 1; y++) for (let x = 1; x < AW - 1; x++) { const p = y * AW + x; if (M[p] && (!M[p - 1] || !M[p + 1] || !M[p - AW] || !M[p + AW])) n++; } return n; })();
    const ragged = perim * perim / (4 * Math.PI * area);
    const cm = k => Math.round(k * 10) / 10;
    return { area, fingers, tips, holes, pieces: Math.max(1, pieces), long, lean, ragged, w: cm((x1 - x0 + 1) / AW * CWm * 100), h: cm((yb - ya + 1) / AH * CHm * 100) };
  }
  const NUM = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'];
  const num = n => NUM[n] || String(n), Cap = s => s[0].toUpperCase() + s.slice(1);
  function book(m) {     // the book of shadows, as kept in this sandbox: my own, worked out on New Year's Eve 2026
    const out = [];
    const f = m.fingers, dir = a => (a > 225 && a < 315) ? 'up: look up more' : (a > 45 && a < 135) ? 'down, toward the Lodger Below: something under the floor wants finding'
      : (a >= 135 && a <= 225) ? 'back, toward the old year: finish what you left' : 'on, into the new one: go first';
    if (f === 0) out.push('Smooth all round: a quiet year, nothing will catch on it.');
    else if (f === 1) out.push('One finger, pointing ' + dir(m.tips[0]) + '.');
    else if (f <= 3) out.push(Cap(num(f)) + ' fingers: a few hands. Someone helps you, and you help back.');
    else if (f <= 6) out.push(Cap(num(f)) + ' fingers: a busy year, all hands.');
    else out.push(Cap(num(f)) + ' fingers: more hands than you have. Say no to one thing.');
    if (m.holes === 0) out.push('No holes: nothing lost.');
    else if (m.holes === 1) out.push('One hole: a window. You will see through something.');
    else if (m.holes === 2) out.push('Two holes: a pair of eyes, or a pair of rooms.');
    else out.push(Cap(num(m.holes)) + ' holes: a house with more rooms than you knew. Mind the ones with the doors shut.');
    if (m.pieces > 1) out.push('It falls in ' + num(m.pieces) + ' pieces: ' + (m.pieces === 2 ? 'two years in one.' : 'keep your things in more than one place.'));
    else if (m.long > 2.1) out.push('Long and thin: a journey, or a long thing finished.');
    else if (m.long < 1.3) out.push('Round as a coin: it comes out even.');
    else if (Math.abs(m.lean) > 15) out.push(m.lean > 0 ? 'It leans right, into the new year.' : 'It leans left, back toward the old one.');
    else if (m.ragged > 4) out.push('Ragged edges: a year of odds and ends.');
    else out.push('Upright: stand as you are.');
    return out;
  }

  // the card: paper, the shadow laid on soft, and a line of plain figures under it
  let lastM = null, lastRead = '';
  const paper = (() => { const c = document.createElement('canvas'); c.width = 600; c.height = 520; const g = c.getContext('2d');
    g.fillStyle = '#efe6d2'; g.fillRect(0, 0, 600, 520);
    for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${120 + rnd() * 60},${100 + rnd() * 50},60,${rnd() * .05})`; g.fillRect(rnd() * 600, rnd() * 520, 1 + rnd() * 2, 1 + rnd() * 2); }
    const v = g.createRadialGradient(300, 240, 60, 300, 260, 420); v.addColorStop(0, 'rgba(255,210,150,.18)'); v.addColorStop(1, 'rgba(60,40,20,.22)'); g.fillStyle = v; g.fillRect(0, 0, 600, 520); return c; })();
  function drawCard() {
    drawShadow(); const m = measure(); lastM = m;
    cg.drawImage(paper, 0, 0);
    cg.save(); cg.globalCompositeOperation = 'multiply'; cg.filter = 'blur(1.6px)'; cg.globalAlpha = .82; cg.drawImage(an, 0, 0, 600, 520); cg.restore();
    cg.fillStyle = 'rgba(40,24,12,.85)'; cg.font = '17px "Courier New", monospace'; cg.textAlign = 'left';
    if (m) {
      const lean = Math.abs(m.lean) < 4 ? 'upright' : (m.lean > 0 ? 'leans R ' : 'leans L ') + Math.round(Math.abs(m.lean)) + '°';
      cg.fillText('fingers ' + m.fingers + '   holes ' + m.holes + '   pieces ' + m.pieces + '   ' + m.long.toFixed(1) + ' : 1   ' + lean, 18, 500);
    }
    cg.font = 'italic 19px Georgia, serif'; cg.fillText('No. ' + (hanging ? hanging.userData.no : '') + ' · ' + dayKey, 18, 30);
    cg.textAlign = 'right'; cg.fillText('tap to have it read', 582, 30);
    cardT.needsUpdate = true; return m;
  }
  function readAloud(pre = '') {
    const m = drawCard();
    if (!m) { say('The card is blank. Nothing is hanging in front of the flame.'); return; }
    const deg = Math.round(((hanging.rotation.y * 180 / Math.PI) % 360 + 360) % 360), s = hanging.userData.size;
    lastRead = pre + book(m).join(' ') + ' That is the book. The card itself only says: a shadow ' + m.w + ' by ' + m.h + ' cm, from a piece of tin ' +
      (Math.round(Math.max(s.x, s.z) * 1000) / 10) + ' cm across, turned ' + deg + '° on its thread. Ask again later and it will have turned.';
    say(lastRead, 16000);
  }
  tappable(card, () => readAloud());
  tappable(back, () => readAloud());
  tappable(candle, () => say('The old way: melt tin over a candle on New Year’s Eve, tip it into cold water, then hold what comes out to the flame and read its shadow. The ladle pours another.', 9000));
  tappable(flame, () => say('Only the shadow counts. The tin is just how you get one.'));

  // a hiss for the pour, quiet, made of noise (only after a tap, as browsers ask)
  let actx = null;
  function hiss(sec) {
    try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); const n = actx.sampleRate * sec, b = actx.createBuffer(1, n, actx.sampleRate), d = b.getChannelData(0);
      for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(Math.sin(Math.PI * i / n), .6) * (.6 + .4 * Math.sin(i / 900));
      const src = actx.createBufferSource(); src.buffer = b; const f = actx.createBiquadFilter(); f.type = 'highpass'; f.frequency.value = 2600;
      const gn = actx.createGain(); gn.gain.value = .045; src.connect(f).connect(gn).connect(actx.destination); src.start(); } catch (e) {}
  }

  // ---------- pouring another ----------
  let live = null, skinT = 0, tipT = 0, refill = 1;
  tappable(ladle, () => {
    if (pour && !pour.done) return;
    if (lifting) return;
    if (refill < 1) { say('Still melting. A moment.'); return; }
    if (hanging) { shelve(hanging); hanging = null; drawCard(); }
    seed = (Date.now() ^ (Math.random() * 1e9)) >>> 0; pour = newPour(); tipT = 0; refill = 0; hiss(3.2);
    say('Pouring. Hot tin into cold water: it spits, branches, and stops where it touches itself.', 6000);
  });

  // ---------- the frame ----------
  drawCard();
  let cardT0 = 0, tt = 0;
  onFrame((dt, t) => {
    tt += dt;
    flame.scale.set(1 + Math.sin(t * 17) * .08, 2.2 + Math.sin(t * 11.3) * .25 + Math.sin(t * 23) * .12, 1);
    glow.intensity = .45 + Math.sin(t * 13) * .04 + Math.sin(t * 7.1) * .03;
    // the ladle: tip for the pour, back after; the melt inside glows as it fills again
    if (pour && !pour.done && pour.left > 0) { tipT = Math.min(1, tipT + dt * 2.5); }
    else tipT = Math.max(0, tipT - dt * 1.5);
    ladle.rotation.z = .5 * (tipT * tipT * (3 - 2 * tipT));
    if (!pour || pour.done) refill = Math.min(1, refill + dt / 4);
    melt.visible = refill > .05 || (pour && pour.left > 0); melt.scale.setScalar(pour && !pour.done ? Math.max(.2, pour.left / 300) : Math.max(.2, refill));
    melt.material.emissiveIntensity = 2.2 * Math.max(.3, refill);
    if (pour && !pour.done) {
      const sub = 4; for (let i = 0; i < sub; i++) stepPour(pour, Math.min(dt, 1 / 30) / sub, true);
      skinT -= dt;
      if (skinT <= 0 && pour.drops.length > 6) { skinT = .1;
        if (live) { root.remove(live); live.geometry.dispose(); }
        const c = V(0, 0, 0); live = new THREE.Mesh(skin(pour.drops, c), tinMat); root.add(live); }
      if (pour.done) {   // it has all set: fish it out and hang it up
        if (live) { root.remove(live); live.geometry.dispose(); live = null; }
        for (const d of pour.drops) d.T = Math.min(d.T, .35);
        const tin = makeTin(pour.drops); lifting = { tin, t: 0, from: tin.position.clone() };
      }
    } else if (pour && pour.done && !lifting) {
      pour = null;
    }
    if (lifting) {
      lifting.t += dt / 2.2; const k = Math.min(1, lifting.t), e = k * k * (3 - 2 * k);
      const p = lifting.from.clone().lerp(H, e); p.y = lifting.from.y + (H.y - lifting.from.y) * Math.min(1, k * 1.6) + Math.sin(k * Math.PI) * .12; lifting.tin.position.copy(p); upright(lifting.tin, e);
      // it cools as it comes out: the glow goes
      const a = lifting.tin.userData.mesh.geometry.attributes.heat; for (let i = 0; i < a.count; i++) a.array[i] *= Math.exp(-dt * 3); a.needsUpdate = true;
      if (k >= 1) { const tin = lifting.tin; lifting = null; pour = null; hang(tin); readAloud('Out of the water. '); }
    }
    // the hanging tin turns slowly; the thread follows it
    if (hanging && !lifting) {
      const want = turnSpeed * dt + Math.min(nudge, dt * 2); nudge = Math.max(0, nudge - dt * 2); hanging.rotation.y += want;
      hanging.position.y = H.y + Math.sin(tt * .9) * .002;
      const tp = thread.geometry.attributes.position; tp.setY(1, hanging.position.y + hanging.userData.top); tp.needsUpdate = true;
      cardT0 -= dt; if (cardT0 <= 0) { cardT0 = calm ? 1 : .2; drawCard(); }
    } else if (lifting) {
      const tp = thread.geometry.attributes.position; tp.setY(1, arm0.y - .01); tp.needsUpdate = true;
    }
    // steam and ripples
    for (let i = 0; i < NS; i++) { if (steamLife[i] > 3) continue; steamLife[i] += dt;
      steamPos[i * 3] += steamVel[i].x * dt; steamPos[i * 3 + 1] += steamVel[i].y * dt; steamPos[i * 3 + 2] += steamVel[i].z * dt;
      if (steamLife[i] > 3 || steamPos[i * 3 + 1] > .44) { steamLife[i] = 9; parkSteam(i); } }
    steamGeo.attributes.position.needsUpdate = true;
    for (const r of rings) { if (!r.visible) continue; r.userData.t += dt; const k = r.userData.t;
      r.scale.setScalar(.004 + k * .08); r.material.opacity = Math.max(0, .5 - k * .6);
      const rx = r.position.x - B.x, rz = r.position.z - B.z; if (k > .9 || Math.hypot(rx, rz) + r.scale.x > BR) r.visible = false; }
  });
}

function softDot(THREE, rgba) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32); r.addColorStop(0, rgba + '1)'); r.addColorStop(.4, rgba + '.5)'); r.addColorStop(1, rgba + '0)');
  g.fillStyle = r; g.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

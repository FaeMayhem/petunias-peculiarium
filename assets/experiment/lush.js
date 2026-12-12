/* The experiment room, maxed out (Marie, 12 Dec 2026: "add a million pillows... Victorian maximalism...
   lush and somewhat hedonistic, in the manner of wealthy Victorians").
   Everything here is built from simple shapes and canvas-painted fabrics, so nothing borrowed and nothing generated.
   Small static pieces are merged into one mesh per material, to keep phones and older iPads turning smoothly. */
import * as THREE from './three.module.min.js';
import { mergeGeometries } from './BufferGeometryUtils.js';
import { GLTFLoader } from './GLTFLoader.js';

export function furnish(k) {
  const { scene, toon, noInk, canvasTex, say, pick, req, tappable, M, RX, RZ, H, Bed, lite, renderer } = k;
  const LV = k.LV || { seg: 1, relief: 0, tex: 1 };
  const sg = n => Math.max(4, Math.round(n * LV.seg));   // segment counts follow the Detail dial
  const TAU = Math.PI * 2;
  const memo = new Map(); const T = c => { if (!memo.has(c)) memo.set(c, toon(c)); return memo.get(c); };   // one material per colour, so merged pieces share draw calls

  /* ---------- batching: static bits merged per material ---------- */
  const buckets = new Map();
  const tmp = new THREE.Object3D();
  function put(geo, mat, x, y, z, rot, scl, parentMatrix) {
    tmp.position.set(x, y, z); tmp.rotation.set(...(rot || [0, 0, 0])); tmp.scale.set(...(scl || [1, 1, 1])); tmp.updateMatrix();
    let g = geo.index ? geo.toNonIndexed() : geo.clone();
    g.applyMatrix4(parentMatrix ? parentMatrix.clone().multiply(tmp.matrix) : tmp.matrix);
    for (const name of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(name)) g.deleteAttribute(name);
    if (!g.attributes.uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
    if (!buckets.has(mat)) buckets.set(mat, []);
    buckets.get(mat).push(g);
  }
  function flush() {
    for (const [mat, list] of buckets) {
      const m = new THREE.Mesh(mergeGeometries(list, false), mat);
      m.castShadow = !mat.userData.noShadow; m.receiveShadow = true; scene.add(m);
    }
    buckets.clear();
  }
  // a tappable thing: its own mesh, or an invisible box over a cluster
  function hot(w, h, d, x, y, z, lines, ry = 0) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), noInk(new THREE.MeshBasicMaterial({ visible: false })));
    m.position.set(x, y, z); m.rotation.y = ry; scene.add(m);
    m.userData.tap = typeof lines === 'function' ? lines : () => say(pick(lines)); tappable.push(m);
    return m;
  }
  // smooth shading: one normal per corner position, so light rolls over a shape instead of breaking at its faces
  function smooth(g) {
    if (g.index) g = g.toNonIndexed();
    const p = g.attributes.position, acc = new Map(), key = i => Math.round(p.getX(i) * 2e3) + ',' + Math.round(p.getY(i) * 2e3) + ',' + Math.round(p.getZ(i) * 2e3);
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
    for (let i = 0; i < p.count; i += 3) {
      a.fromBufferAttribute(p, i); b.fromBufferAttribute(p, i + 1); c.fromBufferAttribute(p, i + 2);
      n.subVectors(c, b).cross(a.clone().sub(b));   // area-weighted face normal
      for (let j = 0; j < 3; j++) { const kk = key(i + j); const v = acc.get(kk) || new THREE.Vector3(); v.add(n); acc.set(kk, v); }
    }
    const nr = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) { const v = acc.get(key(i)).clone().normalize(); nr[i * 3] = v.x; nr[i * 3 + 1] = v.y; nr[i * 3 + 2] = v.z; }
    g.setAttribute('normal', new THREE.BufferAttribute(nr, 3)); return g;
  }
  // boxes with softly rounded edges, like real upholstery and turned wood (plain boxes at the lightest detail)
  function B(x, y, z) {
    const rr = Math.min(0.03, Math.min(x, y, z) * 0.3);
    if (LV.seg < 1 || rr < 0.004) return new THREE.BoxGeometry(x, y, z);
    const sgs = 3, g = new THREE.BoxGeometry(x, y, z, sgs, sgs, sgs), p = g.attributes.position, hx = x / 2 - rr, hy = y / 2 - rr, hz = z / 2 - rr, v = new THREE.Vector3(), cl = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); cl.set(Math.max(-hx, Math.min(hx, v.x)), Math.max(-hy, Math.min(hy, v.y)), Math.max(-hz, Math.min(hz, v.z)));
      const d = v.clone().sub(cl); if (d.lengthSq() > 0) v.copy(cl).add(d.normalize().multiplyScalar(rr)); p.setXYZ(i, v.x, v.y, v.z); }
    g.computeVertexNormals(); return smooth(g);
  }
  const C = (rt, rb, h, s = 14, open = false) => new THREE.CylinderGeometry(rt, rb, h, sg(s), 1, open);
  const S = (r, w = 12, h = 8) => new THREE.SphereGeometry(r, sg(w), sg(h));

  /* ---------- painted fabrics ---------- */
  const rnd = (a => () => (a = (a * 16807) % 2147483647) / 2147483647)(1871);   // same pattern every visit
  const F = {
    damask: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#4a163a'; g.fillRect(0, 0, w, h); g.fillStyle = '#8a6a2a';
      for (const [x, y] of [[64, 64], [192, 192], [192, 64], [64, 192]]) { g.save(); g.translate(x, y); for (let i = 0; i < 4; i++) { g.rotate(TAU / 4); g.beginPath(); g.ellipse(0, -26, 10, 22, 0, 0, TAU); g.fill(); } g.beginPath(); g.arc(0, 0, 9, 0, TAU); g.fill(); g.restore(); }
      g.strokeStyle = '#c49a48'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); }),
    stripe: canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 32) { g.fillStyle = '#16402c'; g.fillRect(x, 0, 22, h); g.fillStyle = '#b8893a'; g.fillRect(x + 22, 0, 6, h); g.fillStyle = '#7a1424'; g.fillRect(x + 28, 0, 4, h); } }),
    roses: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#1a1014'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 18; i++) { const x = rnd() * w, y = rnd() * h; g.fillStyle = '#2e5a2a'; g.beginPath(); g.ellipse(x + 14, y + 8, 12, 5, 0.6, 0, TAU); g.fill();
        g.fillStyle = ['#9a1a30', '#c0485a', '#e0909a'][i % 3]; g.beginPath(); g.arc(x, y, 12, 0, TAU); g.fill(); g.strokeStyle = '#5a0a18'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, 6, 0, 5); g.stroke(); }
      g.strokeStyle = '#c49a48'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8); }),
    velvet: canvasTex(256, 256, (g, w, h) => { const gr = g.createRadialGradient(110, 100, 10, 128, 128, 180); gr.addColorStop(0, '#a02236'); gr.addColorStop(1, '#5a0e1c'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#c49a48'; g.lineWidth = 6; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = '#d0a850'; g.beginPath(); g.arc(128, 128, 12, 0, TAU); g.fill(); }),
    peacock: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#0e3e4a'; g.fillRect(0, 0, w, h);
      for (const [x, y] of [[64, 70], [192, 70], [128, 160], [64, 230], [192, 230]]) { g.fillStyle = '#2a7a5a'; g.beginPath(); g.ellipse(x, y, 26, 34, 0, 0, TAU); g.fill(); g.fillStyle = '#c49a48'; g.beginPath(); g.ellipse(x, y + 4, 16, 22, 0, 0, TAU); g.fill();
        g.fillStyle = '#1a3a8a'; g.beginPath(); g.ellipse(x, y + 6, 10, 14, 0, 0, TAU); g.fill(); g.fillStyle = '#0a0a20'; g.beginPath(); g.ellipse(x, y + 7, 5, 7, 0, 0, TAU); g.fill(); } }),
    leopard: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#c08a3a'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 40; i++) { const x = rnd() * w, y = rnd() * h; g.strokeStyle = '#2a1608'; g.lineWidth = 5; g.beginPath(); g.arc(x, y, 7 + rnd() * 4, rnd() * 3, rnd() * 3 + 3.6); g.stroke(); g.fillStyle = '#8a5a20'; g.beginPath(); g.arc(x, y, 4, 0, TAU); g.fill(); } }),
    paisley: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#6a1020'; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 10; i++) { const x = (i % 3) * 90 + 40 + (i > 5 ? 30 : 0), y = Math.floor(i / 3) * 70 + 30; g.save(); g.translate(x, y); g.rotate(i);
        g.fillStyle = '#d09a3a'; g.beginPath(); g.moveTo(0, -22); g.bezierCurveTo(26, -20, 22, 20, 0, 22); g.bezierCurveTo(-14, 16, -10, 0, 0, -22); g.fill();
        g.fillStyle = '#1a3a5a'; g.beginPath(); g.arc(6, 6, 8, 0, TAU); g.fill(); g.fillStyle = '#e0c070'; g.beginPath(); g.arc(6, 6, 3, 0, TAU); g.fill(); g.restore(); } }, 2, 2),
    brocade: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#8a6420'; g.fillRect(0, 0, w, h); g.strokeStyle = '#5a3a10'; g.lineWidth = 4;
      for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x + 32, y + 4); g.quadraticCurveTo(x + 60, y + 32, x + 32, y + 60); g.quadraticCurveTo(x + 4, y + 32, x + 32, y + 4); g.stroke(); g.beginPath(); g.arc(x + 32, y + 32, 6, 0, TAU); g.stroke(); } }),
    fur: canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#e8dcc4'; g.fillRect(0, 0, w, h); g.lineWidth = 1.5;
      for (let i = 0; i < 900; i++) { const x = rnd() * w, y = rnd() * h; g.strokeStyle = rnd() < .5 ? '#cbbd9e' : '#f6efe0'; g.beginPath(); g.moveTo(x, y); g.lineTo(x + 3, y + 7); g.stroke(); } }),
    moss: canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#1d4a3a'; g.fillRect(0, 0, w, h); g.fillStyle = '#24604a'; for (let i = 0; i < 40; i++) g.fillRect(rnd() * w, rnd() * h, 2, 12); }),
    tent: canvasTex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 40) { g.fillStyle = '#7a1424'; g.fillRect(x, 0, 20, h); g.fillStyle = '#c49a48'; g.fillRect(x + 20, 0, 4, h); g.fillStyle = '#2a1430'; g.fillRect(x + 24, 0, 16, h); } }, 2, 1),
    rug2: canvasTex(512, 320, (g, w, h) => { g.fillStyle = '#16304a'; g.fillRect(0, 0, w, h); g.strokeStyle = '#b8893a'; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28);
      g.strokeStyle = '#7a1424'; g.lineWidth = 16; g.strokeRect(38, 38, w - 76, h - 76); g.fillStyle = '#b8893a'; g.save(); g.translate(w / 2, h / 2);
      for (let i = 0; i < 8; i++) { g.rotate(TAU / 8); g.beginPath(); g.ellipse(0, -46, 14, 40, 0, 0, TAU); g.fill(); } g.fillStyle = '#7a1424'; g.beginPath(); g.arc(0, 0, 26, 0, TAU); g.fill(); g.restore(); })
  };
  // a fine woven texture, used as relief at detail 4; at 5 the print itself is raised too (brocade, tapestry)
  const weave = LV.relief ? canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);
    for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4) { g.fillStyle = ((x + y) / 4) % 2 ? '#a8a8a8' : '#5a5a5a'; g.fillRect(x, y, 4, 2); g.fillStyle = ((x + y) / 4) % 2 ? '#6a6a6a' : '#9a9a9a'; g.fillRect(x, y + 2, 4, 2); } }, 14, 14) : null;
  function raised(name) {
    const src = F[name].image, c = document.createElement('canvas'); c.width = src.width; c.height = src.height;
    const g = c.getContext('2d'); g.filter = 'grayscale(1) contrast(1.3)'; g.drawImage(src, 0, 0); g.filter = 'none';
    if (weave) { g.globalAlpha = 0.35; g.fillStyle = g.createPattern(weave.image, 'repeat'); g.setTransform(src.width / 64 / 14, 0, 0, src.width / 64 / 14, 0, 0); g.fillRect(0, 0, c.width * 20, c.height * 20); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.copy(F[name].repeat); return t;
  }
  const fab = name => { const m = toon('#ffffff', { map: F[name] });
    if (LV.relief === 1) { m.bumpMap = weave; m.bumpScale = 1.2; } else if (LV.relief >= 2) { m.bumpMap = raised(name); m.bumpScale = 2; }
    m.userData.outlineParameters = { thickness: 0.0024 }; return m; };
  const FM = {}; for (const n of Object.keys(F)) FM[n] = fab(n);
  const gold = T('#c49a48'), goldD = T('#8a6420'), mahog = T('#3a1610'), ebony = T('#1a1012'), glass = toon('#a8c8c0', { transparent: true, opacity: 0.35 });
  glass.userData.noShadow = true;
  const china = T('#e8eef4'), chinaB = T('#2a4a8a'), leaf = T('#2e6a3a'), leafD = T('#1e4a2a'), cream = T('#f2e6c8');
  const ruby = toon('#8a1430', { transparent: true, opacity: 0.8 }); ruby.userData.noShadow = true;
  const flame = noInk(toon('#ffd27a', { emissive: new THREE.Color('#ffb040'), emissiveIntensity: 1 })); flame.userData.noShadow = true;

  /* ---------- shapes ---------- */
  // a plump pillow: a box puffed in the middle and pinched to the corners
  function pillowGeo(w, h, d, round = false) {
    // round: a squashed sphere, plumped; square: a box puffed in the middle and pinched to the corners.
    // The print is laid on from the front, so it isn't squeezed onto the sides (the edges read as piping).
    const n = sg(8), g = round ? new THREE.SphereGeometry(0.5, sg(20), sg(10)) : new THREE.BoxGeometry(1, 1, 1, n, n, Math.max(2, Math.round(n / 3)));
    const p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (round) { uv.setXY(i, x + 0.5, z + 0.5); p.setY(i, Math.sign(y) * Math.pow(Math.abs(y) * 2, 0.65) / 2); }
      else { uv.setXY(i, x + 0.5, y + 0.5); const f = (1 - Math.pow(Math.abs(2 * x), 3)) * (1 - Math.pow(Math.abs(2 * y), 3)); p.setZ(i, z * (0.12 + 0.88 * f)); p.setX(i, x * (1 - 0.06 * (1 - Math.pow(2 * y, 2)))); }
    }
    g.scale(w, h, d); return smooth(g);
  }
  const tasselGeo = (() => { const a = C(0.001, 0.018, 0.05, 8); a.translate(0, -0.03, 0); const b = S(0.011, 8, 6); return [a, b]; })();
  function tassel(x, y, z, s = 1, m) { if (lite) return; put(tasselGeo[0], gold, x, y, z, null, [s, s, s], m); put(tasselGeo[1], gold, x, y, z, null, [s, s, s], m); }
  function pillow(fabric, w, h, d, x, y, z, rot = [0, 0, 0], opts = {}) {
    tmp.position.set(x, y, z); tmp.rotation.set(...rot); tmp.scale.set(1, 1, 1); tmp.updateMatrix(); const mx = tmp.matrix.clone();
    put(pillowGeo(w, h, d, opts.round), FM[fabric], 0, 0, 0, null, null, mx);
    if (!opts.round && opts.tassels !== false) for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) tassel(sx * w / 2, sy * h / 2, 0, 1.1, mx);
    if (opts.round) put(S(0.025, 8, 6), gold, 0, h * 0.55, 0, null, [1, 0.6, 1], mx);   // a covered button in the middle
  }
  const PILLOW = ['Forty-one pillows. I counted them all on Sunday and then lay down among them and lost count.',
    'Goose down, horsehair, buckwheat hulls, and one stuffed with my letters from Atticus. I won’t say which.',
    'The tassels are real gold thread. The stuffing is real goose. The goose is resting elsewhere.',
    'Mrs. Beeton allows two pillows and a bolster. Mrs. Beeton never had to sleep in a room full of experiments.',
    'If you can see the bed, there aren’t enough pillows yet.'];

  // a curtain hung from the top and gathered at a tieback; pleats run across the width
  function drape(w, h, tieY, tieX, pleats, x, y, z, ry, mat) {
    const g = new THREE.PlaneGeometry(w, h, sg(Math.max(16, pleats * 4)), sg(18)), p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const u = p.getX(i) / w + 0.5, v = p.getY(i) / h + 0.5, yy = v * h;
      const pinch = tieY == null ? 1 : 0.22 + 0.78 * Math.min(1, Math.abs(yy - tieY) / (yy > tieY ? (h - tieY) * 0.9 : tieY * 0.7));
      const nx = (tieX + (u - 0.5 - tieX) * pinch) * w;
      p.setX(i, nx); p.setZ(i, Math.sin(u * pleats * TAU) * 0.035 * (0.5 + pinch));
    }
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat); m.position.set(x, y, z); m.rotation.y = ry; m.castShadow = m.receiveShadow = true; scene.add(m);
    return m;
  }
  const velvetDrape = noInk(toon('#7a1424', { side: THREE.DoubleSide })), goldDrape = noInk(toon('#b8893a', { side: THREE.DoubleSide })), tentDrape = noInk(toon('#ffffff', { map: F.tent, side: THREE.DoubleSide }));
  function fringe(x0, z0, x1, z1, y, n, len = 0.06, mat = gold) {   // a row of hanging fringe
    if (lite) return;
    for (let i = 0; i <= n; i++) { const t = i / n; put(C(0.004, 0.004, len, 4), mat, x0 + (x1 - x0) * t, y - len / 2, z0 + (z1 - z0) * t); put(S(0.007, 6, 4), mat, x0 + (x1 - x0) * t, y - len, z0 + (z1 - z0) * t); }
  }

  /* ================= THE BED: a crown canopy and a mountain of pillows ================= */
  const bz = Bed.z, mt = 0.66;   // the bed's centre (z) and the top of the quilt
  // half-tester crown over the head of the bed, gilded, with a plume of feathers
  put(B(1.9, 0.22, 0.6), mahog, 0, 2.78, -RZ + 0.3);
  put(B(1.96, 0.05, 0.66), gold, 0, 2.67, -RZ + 0.33); put(B(1.96, 0.05, 0.66), gold, 0, 2.9, -RZ + 0.33);
  for (let i = -4; i <= 4; i++) put(S(0.03, 8, 6), gold, i * 0.22, 2.78, -RZ + 0.62);
  for (let i = 0; i < 5; i++) put(C(0.006, 0.02, 0.4, 6), cream, (i - 2) * 0.05, 3.0, -RZ + 0.42, [0, 0, (i - 2) * 0.18]);
  fringe(-0.95, -RZ + 0.64, 0.95, -RZ + 0.64, 2.66, 40, 0.09);
  // the back hanging behind the headboard, and two curtains caught back with gold cords
  drape(1.8, 1.15, null, 0, 9, 0, 1.2, -RZ + 0.04, 0, goldDrape);
  [-1, 1].forEach(s => {
    drape(0.7, 2.66, 1.05, -s * 0.28, 6, s * 1.0, 1.33, -RZ + 0.55, 0, velvetDrape);
    put(new THREE.TorusGeometry(0.05, 0.012, 6, 14), gold, s * 0.92, 1.05, -RZ + 0.58, [0, 0, 0]);
    tassel(s * 0.92, 1.0, -RZ + 0.6, 2.4);
  });
  hot(1.9, 0.5, 0.7, 0, 2.8, -RZ + 0.35, ['A half-tester. Half a canopy, because the other half was too heavy for the ceiling.', 'Ostrich plumes on top. The ostrich was very understanding about it.']);
  // the pillows, back row to front
  [[-0.44, 'damask'], [0, 'velvet'], [0.44, 'damask']].forEach(([x, f]) => pillow(f, 0.56, 0.58, 0.2, x, mt + 0.3, bz - 0.86, [-0.22, 0, x * -0.08]));
  [[-0.5, 'peacock'], [-0.16, 'roses'], [0.18, 'brocade'], [0.5, 'peacock']].forEach(([x, f], i) => pillow(f, 0.42, 0.42, 0.17, x, mt + 0.22, bz - 0.7, [-0.3, 0, (i - 1.5) * 0.12]));
  [[-0.46, 'stripe'], [-0.15, 'leopard'], [0.14, 'velvet'], [0.45, 'stripe']].forEach(([x, f], i) => pillow(f, 0.34, 0.32, 0.15, x, mt + 0.16, bz - 0.55, [-0.42, 0, (1.5 - i) * 0.15]));
  [[-0.32, 'roses'], [0.3, 'damask']].forEach(([x, f]) => pillow(f, 0.28, 0.22, 0.12, x, mt + 0.1, bz - 0.4, [-0.6, 0, x * 0.4]));
  // a long bolster in gold brocade with tasselled ends, and a round buttoned cushion on top
  { put(C(0.09, 0.09, 1.1, 14), FM.brocade, 0, mt + 0.08, bz - 0.33, [0, 0, Math.PI / 2]);
    hot(1.5, 0.7, 1.0, 0, mt + 0.25, bz - 0.55, PILLOW);
    [-0.56, 0.56].forEach(x => { put(C(0.095, 0.095, 0.03, 18), gold, x, mt + 0.08, bz - 0.33, [0, 0, Math.PI / 2]); tassel(x + Math.sign(x) * 0.03, mt + 0.06, bz - 0.33, 2); }); }
  pillow('velvet', 0.3, 0.07, 0.3, 0.02, mt + 0.2, bz - 0.24, [-0.5, 0, 0], { round: true });
  pillow('peacock', 0.26, 0.06, 0.26, -0.42, mt + 0.05, bz - 0.1, [0.05, 0.4, 0.1], { round: true });
  // tossed down the bed and onto the floor, as if someone fought their way out
  pillow('roses', 0.34, 0.32, 0.14, 0.36, mt + 0.06, bz + 0.25, [-1.35, 0.4, 0.2]);
  pillow('stripe', 0.38, 0.36, 0.15, 0.92, 0.12, bz + 0.6, [-1.45, -0.6, 0.1]);
  pillow('leopard', 0.34, 0.3, 0.14, -0.95, 0.11, bz + 0.85, [-1.5, 0.9, 0]);
  // a paisley shawl thrown over the foot, hanging down both sides, fringed
  put(B(1.56, 0.02, 0.62), FM.paisley, 0, mt + 0.015, bz + 0.62);
  [-1, 1].forEach(s => { put(B(0.02, 0.34, 0.62), FM.paisley, s * 0.79, mt - 0.16, bz + 0.62); fringe(s * 0.8, bz + 0.32, s * 0.8, bz + 0.92, mt - 0.33, 14, 0.07, T('#c0913c')); });
  hot(1.6, 0.4, 0.66, 0, mt - 0.05, bz + 0.62, ['A Kashmir shawl. My aunt wore it to séances. It still smells of candle smoke and somebody else’s grandmother.', 'Paisley. The little teardrops are meant to be pine cones. I’ve decided they’re kidneys.']);

  /* ================= second nightstand: candelabra, decanter, books ================= */
  const ln = new THREE.Group(); ln.position.set(-1.12, 0, -1.65); ln.updateMatrixWorld();
  const L = ln.matrixWorld;
  put(B(0.46, 0.62, 0.4), M.wood.clone ? M.wood : mahog, 0, 0.31, 0, null, null, L); put(B(0.5, 0.03, 0.44), M.woodL, 0, 0.635, 0, null, null, L);
  put(B(0.5, 0.012, 0.46), FM.velvet, 0, 0.656, 0, null, null, L); fringe(-0.25, 0.23, 0.25, 0.23, 0.65, 16, 0.07);
  put(C(0.06, 0.08, 0.03, 14), gold, -0.1, 0.68, -0.05, null, null, L); put(C(0.012, 0.012, 0.32, 8), gold, -0.1, 0.84, -0.05, null, null, L);
  put(B(0.3, 0.012, 0.012), gold, -0.1, 0.98, -0.05, null, null, L);
  [-0.15, 0, 0.15].forEach((dx, i) => { put(C(0.022, 0.018, 0.03, 10), gold, -0.1 + dx, 1.0, -0.05, null, null, L); put(C(0.012, 0.012, 0.12 - i % 2 * 0.03, 8), cream, -0.1 + dx, 1.07 - i % 2 * 0.015, -0.05, null, null, L);
    put(new THREE.ConeGeometry(0.009, 0.03, 6), flame, -0.1 + dx, 1.15 - i % 2 * 0.03, -0.05, null, null, L); });
  // a cut-glass decanter of something ruby, and its glass
  put(C(0.05, 0.06, 0.16, 12), ruby, 0.12, 0.74, 0.06, null, null, L); put(C(0.015, 0.03, 0.06, 10), glass, 0.12, 0.85, 0.06, null, null, L); put(S(0.025), glass, 0.12, 0.9, 0.06, null, null, L);
  put(C(0.025, 0.012, 0.05, 10), ruby, 0.2, 0.71, -0.06, null, null, L);
  [0, 1, 2].forEach(i => put(B(0.2 - i * 0.02, 0.035, 0.14), toon(['#3a1a4a', '#1a3a2a', '#6a1a1a'][i]), 0.08, 0.69 + i * 0.035, -0.1, [0, i * 0.3, 0], null, L));
  hot(0.5, 0.6, 0.5, -1.12, 0.95, -1.65, ['Port. A gift from a grateful patient. He was grateful for about a fortnight.', 'Three candles. One to read by, one to see who’s at the door, one in case the first two go out at once.', 'Poems, a French novel and a book on poisons. In that order, most nights.']);

  /* ================= a Kentia palm in a blue-and-white jardinière, on a pedestal ================= */
  const frond = canvasTex(128, 512, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#3a6a2a'; g.lineWidth = 5; g.beginPath(); g.moveTo(64, h); g.lineTo(64, 8); g.stroke();
    for (let y = 30; y < h - 20; y += 14) { const l = 54 * Math.sin((y / h) * Math.PI) + 6; g.fillStyle = y % 28 ? '#2e6a3a' : '#24582e';
      g.beginPath(); g.moveTo(64, y); g.quadraticCurveTo(64 - l * 0.6, y - 10, 64 - l, y + 18); g.lineTo(64, y + 6); g.fill(); g.beginPath(); g.moveTo(64, y); g.quadraticCurveTo(64 + l * 0.6, y - 10, 64 + l, y + 18); g.lineTo(64, y + 6); g.fill(); } });
  frond.wrapS = frond.wrapT = THREE.ClampToEdgeWrapping; frond.repeat.set(1, 1);
  const frondMat = noInk(new THREE.MeshLambertMaterial({ map: frond, transparent: false, alphaTest: 0.5, side: THREE.DoubleSide }));
  function palm(x, z, ht, n, scale) {
    put(C(0.13, 0.16, 0.7, 16), mahog, x, 0.35, z); put(C(0.2, 0.18, 0.05, 16), mahog, x, 0.72, z);
    put(C(0.2, 0.14, 0.28, 18), china, x, 0.89, z); put(C(0.205, 0.205, 0.05, 18), chinaB, x, 0.98, z); put(C(0.17, 0.165, 0.04, 18), chinaB, x, 0.82, z);
    put(C(0.18, 0.18, 0.02, 14), T('#2a1a10'), x, 1.02, z);
    for (let i = 0; i < n; i++) {
      const a = (i / n) * TAU + i * 0.4, len = scale * (0.9 + (i % 3) * 0.15);
      const g = new THREE.PlaneGeometry(0.34 * scale, len, 1, 10), p = g.attributes.position;
      for (let j = 0; j < p.count; j++) { const v = p.getY(j) / len + 0.5; p.setZ(j, -Math.pow(v, 2) * len * 0.55); p.setY(j, v * len * 0.85); }
      g.computeVertexNormals();
      tmp.position.set(x, ht, z); tmp.rotation.set(0, a, 0); tmp.scale.set(1, 1, 1); tmp.updateMatrix(); put(g, frondMat, 0, 0, 0, [-0.35 - (i % 2) * 0.25, 0, 0], null, tmp.matrix.clone());
    }
    hot(0.5, 1.6, 0.5, x, 0.9, z, ['A Kentia palm. Every good house has one. It hides the damp patch and listens at parties.', 'I water it with cold tea. It has never complained, and it has never grown.']);
  }
  palm(-1.78, -1.8, 1.02, 11, 1.05);

  /* ================= the chaise longue by the window ================= */
  const ch = new THREE.Group(); ch.position.set(-1.62, 0, 1.45); ch.rotation.y = Math.PI / 2; ch.updateMatrixWorld(); const CH = ch.matrixWorld;
  put(B(1.5, 0.14, 0.6), mahog, 0, 0.3, 0, null, null, CH);
  put(B(1.46, 0.16, 0.56), FM.velvet, 0, 0.44, 0, null, null, CH);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) put(S(0.018, 8, 6), gold, -0.55 + i * 0.36, 0.525, -0.12 + j * 0.24, null, [1, 0.5, 1], CH);
  put(C(0.17, 0.17, 0.56, 16), FM.velvet, -0.72, 0.6, 0, [Math.PI / 2, 0, 0], null, CH);   // the scrolled head
  put(B(0.16, 0.34, 0.56), FM.velvet, -0.68, 0.5, 0, null, null, CH);
  put(B(0.8, 0.36, 0.1), FM.velvet, -0.3, 0.7, -0.25, [0.15, 0, 0], null, CH);    // the half back
  [-0.68, 0.68].forEach(x => [-0.24, 0.24].forEach(z => put(C(0.03, 0.02, 0.24, 8), mahog, x, 0.12, z, null, null, CH)));
  [-0.68, 0.68].forEach(x => [-0.24, 0.24].forEach(z => put(S(0.03, 8, 6), gold, x, 0.01, z, null, null, CH)));
  { const a = new THREE.Vector3(), b = new THREE.Vector3(); a.set(-0.75, 0.37, 0.3).applyMatrix4(CH); b.set(0.75, 0.37, 0.3).applyMatrix4(CH); fringe(a.x, a.z, b.x, b.z, 0.38, 30, 0.09); }
  // cushions and a leopard throw on it
  pillow('roses', 0.4, 0.38, 0.15, -1.68, 0.72, 2.02, [-0.2, 0.15, 0]);
  pillow('brocade', 0.32, 0.3, 0.13, -1.5, 0.65, 1.86, [-0.4, 0.4, 0.2]);
  pillow('stripe', 0.3, 0.06, 0.3, -1.6, 0.6, 1.25, [0.1, 0.3, 0], { round: true });
  // the leopard throw: draped in Blender by cloth simulation (tools/experiment/throw_blender.py), with the shadow in its folds
  // baked in. Two looks to compare (12 Dec): toon-and-ink like the rest of the room, or painterly (soft light, no outline).
  { const ao = new THREE.TextureLoader().load('assets/experiment/throw-ao.png?v=1', () => req()); ao.flipY = false; ao.colorSpace = THREE.NoColorSpace;
    const spots = F.leopard.clone(); spots.needsUpdate = true; spots.repeat.set(2.2, 2.2);
    const looks = {
      toon: toon('#ffffff', { map: spots, aoMap: ao, aoMapIntensity: 1, side: THREE.DoubleSide }),
      paint: noInk(new THREE.MeshStandardMaterial({ map: spots, aoMap: ao, aoMapIntensity: 1.15, roughness: 0.92, metalness: 0, side: THREE.DoubleSide }))
    };
    looks.toon.userData.outlineParameters = { thickness: 0.0024 };
    let look = 'toon'; try { look = localStorage.getItem('pec-exp-throw') === 'paint' ? 'paint' : 'toon'; } catch (e) {}
    const sel = document.getElementById('tThrow');
    new GLTFLoader().load('assets/experiment/throw.glb?v=1', gl => {
      const m = gl.scene.getObjectByProperty('type', 'Mesh'); if (!m) return;
      m.material = looks[look]; m.castShadow = m.receiveShadow = true;
      const holder = new THREE.Group(); holder.position.copy(ch.position); holder.rotation.copy(ch.rotation); holder.add(gl.scene); scene.add(holder);
      m.userData.tap = () => say(pick(['The throw is leopard. The leopard was a gift. Not to me. I acquired it afterwards.', 'Thrown over the end, the way you leave a thing when you mean to come straight back.']));
      tappable.push(m);
      if (sel) { sel.value = look; sel.onchange = () => { look = sel.value; m.material = looks[look]; try { localStorage.setItem('pec-exp-throw', look); } catch (e) {} req(); }; }
      req();
    }); }
  hot(0.7, 0.8, 1.6, -1.62, 0.45, 1.45, ['A fainting couch. Nobody in this house has ever fainted on it. Several people have lain down on it for a very long time.', 'Buttoned velvet. Sit too long and it leaves a pattern on you.', 'The throw is leopard. The leopard was a gift. Not to me. I acquired it afterwards.']);
  // a white fur rug, no head, thank you, and a second carpet laid over the first
  { const sh = new THREE.Shape(); const pts = 16; for (let i = 0; i <= pts; i++) { const a = (i / pts) * TAU, r = 0.55 + 0.12 * Math.sin(a * 5) + 0.05 * Math.cos(a * 3); const px = Math.cos(a) * r * 1.3, pz = Math.sin(a) * r * 0.8; i ? sh.lineTo(px, pz) : sh.moveTo(px, pz); }
    const g = new THREE.ShapeGeometry(sh); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) + 0.5, uv.getY(i) + 0.5);
    const m = new THREE.Mesh(g, noInk(toon('#ffffff', { map: F.fur }))); m.rotation.x = -Math.PI / 2; m.position.set(-0.98, 0.012, 1.3); m.rotation.z = 0.3; m.receiveShadow = true; scene.add(m);
    m.userData.tap = () => say(pick(['Arctic fox, or so the man said. It might be a great many rabbits.', 'Take your boots off before you stand on it. I mean it. I’ll know.'])); tappable.push(m); }
  { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.7, 1.1), noInk(toon('#ffffff', { map: F.rug2 }))); m.rotation.set(-Math.PI / 2, 0, 0.18); m.position.set(0.25, 0.008, 0.85); m.receiveShadow = true; scene.add(m); }

  /* ================= the ottoman at the foot of the bed ================= */
  put(pillowGeo(0.56, 0.24, 0.56, true), FM.damask, 0.1, 0.3, 0.42);
  put(C(0.29, 0.31, 0.22, 24), FM.velvet, 0.1, 0.12, 0.42);
  for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; put(C(0.004, 0.004, 0.1, 4), gold, 0.1 + Math.cos(a) * 0.31, 0.19, 0.42 + Math.sin(a) * 0.31); }
  hot(0.66, 0.5, 0.66, 0.1, 0.22, 0.42, ['An ottoman. For your feet, or for hiding things inside. The lid lifts. Don’t.', 'Somebody always ends up sitting on the ottoman, and it is never the somebody you were hoping for.']);

  /* ================= the round table with a fringed piano shawl, laid for a long night ================= */
  const tx = -1.35, tz = -0.75;
  put(C(0.42, 0.42, 0.03, 24), mahog, tx, 0.72, tz);
  put(C(0.44, 0.56, 0.66, 24, true), noInk(toon('#ffffff', { map: F.paisley, side: THREE.DoubleSide })), tx, 0.4, tz);
  put(C(0.45, 0.45, 0.012, 24), FM.paisley, tx, 0.74, tz);
  for (let i = 0; i < 44; i++) { const a = i / 44 * TAU; put(C(0.004, 0.004, 0.08, 4), gold, tx + Math.cos(a) * 0.56, 0.04, tz + Math.sin(a) * 0.56); }
  // a bell jar of hummingbirds on a twig
  put(C(0.13, 0.13, 0.03, 18), ebony, tx - 0.1, 0.765, tz - 0.12);
  put(C(0.11, 0.11, 0.28, 18, true), glass, tx - 0.1, 0.92, tz - 0.12); put(new THREE.SphereGeometry(0.11, 18, 8, 0, TAU, 0, Math.PI / 2), glass, tx - 0.1, 1.06, tz - 0.12);
  put(C(0.006, 0.008, 0.2, 5), T('#4a2a1a'), tx - 0.1, 0.87, tz - 0.12, [0, 0, 0.2]);
  [['#2a9a6a', 0.04, 0.92], ['#c02a4a', -0.05, 0.86], ['#3a6ac0', 0.02, 0.99], ['#d0a020', -0.03, 0.95]].forEach(([c, dx, y]) => { put(S(0.016, 8, 6), T(c), tx - 0.1 + dx, y, tz - 0.12, null, [1.4, 1, 1]); put(new THREE.ConeGeometry(0.003, 0.03, 4), ebony, tx - 0.1 + dx + 0.03, y, tz - 0.12, [0, 0, -Math.PI / 2]); });
  // champagne on ice
  put(C(0.08, 0.065, 0.16, 16), T('#b8b8c0'), tx + 0.16, 0.82, tz + 0.08); put(C(0.03, 0.03, 0.2, 10), T('#1a3a1a'), tx + 0.16, 0.92, tz + 0.08); put(C(0.012, 0.03, 0.06, 8), T('#1a3a1a'), tx + 0.16, 1.05, tz + 0.08); put(C(0.014, 0.014, 0.03, 8), gold, tx + 0.16, 1.09, tz + 0.08);
  [[0.0, 0.2], [0.12, 0.26]].forEach(([dx, dz]) => { put(C(0.035, 0.002, 0.04, 10), glass, tx + dx, 0.82, tz + dz); put(C(0.003, 0.003, 0.05, 5), glass, tx + dx, 0.775, tz + dz); put(C(0.025, 0.025, 0.004, 10), glass, tx + dx, 0.752, tz + dz); });
  // a box of bonbons, opened, mostly eaten
  put(B(0.16, 0.04, 0.12), T('#9a1a30'), tx - 0.2, 0.765, tz + 0.18, [0, 0.4, 0]); put(B(0.16, 0.012, 0.12), gold, tx - 0.24, 0.8, tz + 0.12, [0.9, 0.4, 0]);
  [[-0.03, 0], [0.03, 0.02]].forEach(([dx, dz]) => put(S(0.014, 8, 6), T('#3a1a0a'), tx - 0.2 + dx, 0.79, tz + 0.18 + dz));
  hot(1.0, 0.7, 1.0, tx, 0.85, tz, ['Hummingbirds under glass. They never stop for anything when they’re alive, so I thought they’d earned a rest.', 'Champagne. Opened for a reason I’ve forgotten. Finished for several I haven’t.', 'Violet creams. I leave the last one for whoever is brave enough. Nobody ever is.', 'A piano shawl. There is no piano. The shawl was too good to waste on one.']);

  /* ================= peacock feathers in a tall vase, and a canary in a cage ================= */
  const fx = 1.82, fz = -1.92;
  put(C(0.07, 0.1, 0.5, 14), chinaB, fx, 0.25, fz); put(C(0.06, 0.07, 0.1, 14), china, fx, 0.55, fz);
  const eye = canvasTex(128, 192, (g, w, h) => { g.clearRect(0, 0, w, h); const e = (c, rx, ry, y) => { g.fillStyle = c; g.beginPath(); g.ellipse(64, y, rx, ry, 0, 0, TAU); g.fill(); };
    for (let i = 0; i < 60; i++) { g.strokeStyle = i % 2 ? '#3a8a4a' : '#6aa040'; g.lineWidth = 2; g.beginPath(); g.moveTo(64, 190); g.lineTo(64 + Math.cos(i / 60 * Math.PI) * 60, 96 - Math.sin(i / 60 * Math.PI) * 90); g.stroke(); }
    e('#c49a48', 30, 40, 100); e('#2a8a6a', 24, 32, 104); e('#1a3a9a', 15, 20, 108); e('#0a0a2a', 8, 11, 110); });
  eye.wrapS = eye.wrapT = THREE.ClampToEdgeWrapping;
  const eyeMat = noInk(new THREE.MeshLambertMaterial({ map: eye, alphaTest: 0.4, side: THREE.DoubleSide }));
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * TAU, lean = 0.18 + (i % 3) * 0.1, len = 1.0 + (i % 4) * 0.15;
    const tip = new THREE.Vector3(fx + Math.cos(a) * Math.sin(lean) * len, 0.6 + Math.cos(lean) * len, fz + Math.sin(a) * Math.sin(lean) * len);
    const base = new THREE.Vector3(fx, 0.55, fz), v = tip.clone().sub(base);
    const st = new THREE.Mesh(C(0.003, 0.004, v.length(), 4), cream); st.position.copy(base).addScaledVector(v, 0.5); st.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize()); st.updateMatrix(); put(st.geometry, st.material, 0, 0, 0, null, null, st.matrix);
    put(new THREE.PlaneGeometry(0.16, 0.24), eyeMat, tip.x, tip.y, tip.z, [0, a + Math.PI / 2, 0]);
  }
  hot(0.6, 1.4, 0.6, fx, 1.0, fz, ['Peacock feathers. Terribly unlucky indoors, my aunt said. She kept forty.', 'Every one of those eyes is watching the bed. That’s rather the point of them.']);
  // the canary, in a brass cage on a stand
  const cx = 1.72, cz = -0.35;
  put(C(0.012, 0.012, 1.25, 8), gold, cx, 0.62, cz); put(C(0.18, 0.2, 0.03, 14), gold, cx, 0.015, cz);
  put(C(0.14, 0.14, 0.03, 16), gold, cx, 1.26, cz);
  for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; const g = new THREE.TorusGeometry(0.14, 0.003, 4, 20, Math.PI); put(g, gold, cx, 1.42, cz, [0, a, 0]); put(C(0.003, 0.003, 0.16, 4), gold, cx + Math.cos(a) * 0.14, 1.34, cz + Math.sin(a) * 0.14); }
  put(new THREE.TorusGeometry(0.01, 0.003, 4, 10), gold, cx, 1.57, cz);
  put(C(0.004, 0.004, 0.26, 4), T('#6a4a2a'), cx, 1.36, cz, [Math.PI / 2, 0, Math.PI / 2]);
  put(S(0.03, 10, 8), T('#f0d030'), cx, 1.39, cz, null, [1, 0.9, 1.4]); put(S(0.018, 8, 6), T('#f0d030'), cx, 1.425, cz + 0.03); put(new THREE.ConeGeometry(0.006, 0.014, 5), T('#e07a20'), cx, 1.425, cz + 0.052, [Math.PI / 2, 0, 0]);
  put(B(0.03, 0.006, 0.05), T('#e0c020'), cx, 1.39, cz - 0.05, [0.5, 0, 0]);
  hot(0.4, 0.6, 0.4, cx, 1.35, cz, () => { chirp(); say(pick(['Caruso. He sings at four in the morning. He has never once sung when anyone was listening.', 'He came from a coal mine. He was very good at his job, and he’s retired.', 'Don’t open the door. He doesn’t want to leave. He wants you to think he does.'])); });

  /* ================= salon-hung paintings in gilt frames, wall to wall ================= */
  const PAINT = [
    // [file, wall, u (along wall), y, height, line]
    ['rosine', 'left', -1.45, 1.95, 0.52, 'Wiertz. A girl and a skeleton, regarding one another. They were both somebody’s Rosine once.'],
    ['vesalius', 'left', -1.0, 2.5, 0.42, 'Vesalius. My namesake’s namesake. The cat has never forgiven me.'],
    ['isle', 'left', 1.52, 2.0, 0.5, 'Böcklin painted five of these. I would like to be rowed out to one of them, eventually, in no great hurry.'],
    ['fiddle', 'left', 1.55, 2.6, 0.34, 'Death plays the fiddle behind him and he keeps on painting. That’s the way to do it.'],
    ['sabbath', 'right', 0.62, 2.0, 0.3, 'Goya. A meeting I was not invited to, and I am still a little hurt.'],
    ['burial', 'right', -0.72, 1.9, 0.45, 'Buried too soon. You see why I keep a bell by the bed.'],
    ['gravedigger', 'front', -1.35, 1.85, 0.56, 'The gravedigger, and the angel who came for him. She’s very patient with him.'],
    ['flight', 'front', -1.55, 2.55, 0.38, 'I bought it for the frame. I kept it for the face.'],
    ['vangogh', 'front', 1.38, 2.05, 0.46, 'A skeleton having a cigarette. I find him restful.']
  ];
  const SIZE = { rosine: [208, 281], vesalius: [208, 341], isle: [380, 284], fiddle: [208, 252], sabbath: [300, 120], burial: [340, 246], gravedigger: [208, 283], flight: [208, 286], vangogh: [220, 283] };
  const loader = new THREE.TextureLoader();
  PAINT.forEach(([file, wall, u, y, ph, line]) => {
    const pw = ph * SIZE[file][0] / SIZE[file][1], f = 0.07;
    const grp = new THREE.Group();
    if (wall === 'left') { grp.position.set(-RX + 0.04, y, u); grp.rotation.y = Math.PI / 2; }
    else if (wall === 'right') { grp.position.set(RX - 0.04, y, u); grp.rotation.y = -Math.PI / 2; }
    else { grp.position.set(u, y, RZ - 0.04); grp.rotation.y = Math.PI; }
    scene.add(grp); grp.updateMatrixWorld(); const G = grp.matrixWorld;
    const picMat = noInk(new THREE.MeshLambertMaterial({ color: '#2a1a14' }));
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), picMat); pic.position.z = 0.012; grp.add(pic);
    loader.load('assets/house/paintings/' + file + '.png', t => { t.colorSpace = THREE.SRGBColorSpace; picMat.map = t; picMat.color.set('#ffffff'); picMat.needsUpdate = true; req(); });
    [[0, ph / 2 + f / 2, pw + f * 2, f], [0, -ph / 2 - f / 2, pw + f * 2, f], [-pw / 2 - f / 2, 0, f, ph], [pw / 2 + f / 2, 0, f, ph]].forEach(([x, yy, w, h]) => put(B(w, h, 0.035), gold, x, yy, 0.005, null, null, G));
    pic.userData.tap = () => say(line); tappable.push(pic);
    // hung from the picture rail on cords
    const top = new THREE.Vector3(0, ph / 2 + f, 0).applyMatrix4(grp.matrixWorld), rail = top.clone(); rail.y = H - 0.42;
    if (rail.y - top.y > 0.05) { const v = rail.clone().sub(top); [-1, 1].forEach(s => { const side = new THREE.Vector3(s * pw * 0.3, 0, 0).applyQuaternion(grp.quaternion);
      const c = new THREE.Object3D(); c.position.copy(top).add(side.multiplyScalar(0.5)).addScaledVector(v, 0.5); c.lookAt(rail); c.rotateX(Math.PI / 2); c.updateMatrix(); put(C(0.003, 0.003, v.length(), 4), goldD, 0, 0, 0, null, null, c.matrix); }); }
  });

  /* ================= the Turkish corner: a divan, a tented ceiling, a pierced lantern ================= */
  const dx0 = RX - 0.48, dz0 = RZ - 0.62;
  put(B(0.86, 0.3, 1.1), mahog, dx0, 0.15, dz0 - 0.05); put(B(0.9, 0.14, 1.14), FM.stripe, dx0, 0.37, dz0 - 0.05);
  fringe(dx0 - 0.45, dz0 - 0.62, dx0 - 0.45, dz0 + 0.52, 0.32, 24, 0.12);
  [['peacock', 0.0, 0.42, 0.4, [-0.25, -Math.PI / 2, 0]], ['damask', 0.18, -0.05, 0.42, [-0.25, -Math.PI / 2, 0.1]], ['roses', 0.18, 0.38, 0.38, [-0.3, -Math.PI / 2, -0.1]],
   ['velvet', 0.2, -0.42, 0.36, [-0.3, -Math.PI / 2, 0.15]], ['brocade', -0.1, 0.1, 0.3, [-0.5, -Math.PI / 2 + 0.3, 0]], ['leopard', -0.05, -0.3, 0.28, [-0.6, -Math.PI / 2 - 0.3, 0.2]]]
    .forEach(([f, ux, uz, s, rot]) => pillow(f, s, s, 0.15, dx0 + 0.25 + ux * 0.5, 0.6, dz0 + uz, rot));
  pillow('stripe', 0.42, 0.42, 0.16, dx0 - 0.1, 0.62, RZ - 0.12, [-0.3, Math.PI, 0]);
  // the tent: striped cloth from the corner of the ceiling out to two brass spears
  const spearA = new THREE.Vector3(RX - 1.0, 2.45, RZ - 1.25), spearB = new THREE.Vector3(RX - 1.0, 2.45, RZ - 0.06), spearC = new THREE.Vector3(RX - 0.06, 2.45, RZ - 1.25);
  const corner = new THREE.Vector3(RX - 0.1, H - 0.05, RZ - 0.1);
  function tri(a, b, c, mat) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([...a.toArray(), ...b.toArray(), ...c.toArray()], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0.5, 1], 2)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; scene.add(m); }
  tri(spearA, spearB, corner, tentDrape); tri(spearC, spearA, corner, tentDrape);
  [spearA, spearB, spearC].forEach(p => { put(C(0.01, 0.01, 0.3, 6), gold, p.x, p.y + 0.0, p.z); put(new THREE.ConeGeometry(0.025, 0.08, 6), gold, p.x, p.y + 0.18, p.z); tassel(p.x, p.y - 0.06, p.z, 2.2); });
  [[spearA, spearB], [spearC, spearA]].forEach(([a, b]) => fringe(a.x, a.z, b.x, b.z, a.y, 22, 0.08));
  // lappets of the same cloth falling at the open side
  // the lantern, pierced brass with coloured glass, on a chain
  const lx = RX - 0.55, lz = RZ - 0.62, ly = 2.0;
  put(C(0.003, 0.003, H - ly - 0.2, 4), gold, lx, (H + ly) / 2 + 0.1, lz);
  const lan = new THREE.Mesh(C(0.08, 0.1, 0.24, 8), toon('#a87c34', { emissive: new THREE.Color('#ff9a30'), emissiveIntensity: 0.6 })); lan.position.set(lx, ly, lz); scene.add(lan);
  put(new THREE.ConeGeometry(0.1, 0.12, 8), gold, lx, ly + 0.18, lz); put(new THREE.ConeGeometry(0.1, 0.08, 8), gold, lx, ly - 0.16, lz, [Math.PI, 0, 0]);
  const panes = [0, 1, 2, 3].map(i => { const pm = noInk(toon(['#c02a3a', '#2a8a5a', '#d0a020', '#3a5ac0'][i], { emissive: new THREE.Color(['#ff3040', '#30ff80', '#ffd040', '#4070ff'][i]), emissiveIntensity: 0.7 })); pm.userData.noShadow = true; return pm; });
  for (let i = 0; i < 8; i++) { const a = i / 8 * TAU + 0.39; put(new THREE.PlaneGeometry(0.05, 0.12), panes[i % 4], lx + Math.cos(a) * 0.092, ly, lz + Math.sin(a) * 0.092, [0, -a + Math.PI / 2, 0]); }
  const glow = new THREE.PointLight('#ff9a50', 1.6, 2.8, 1.6); glow.position.set(lx, ly - 0.05, lz); scene.add(glow);
  let lanOn = true;
  lan.userData.tap = () => { lanOn = !lanOn; glow.visible = lanOn; lan.material.emissiveIntensity = lanOn ? 0.6 : 0; panes.forEach(p => p.emissiveIntensity = lanOn ? 0.7 : 0); req();
    if (lanOn) say(pick(['A Moorish lantern, from a shop on Tremont Street that claims to be a bazaar.', 'Coloured glass. Everyone looks better in red and green. Even Atticus.'])); };
  tappable.push(lan);
  hot(0.95, 0.8, 1.2, dx0, 0.5, dz0, ['A Turkish corner. Every fashionable house had one. Mine is the only one with a drain in the floor.', 'Lie down. Put your feet up. If you hear someone at the door, it’s only the cat, and if it isn’t, I’ll deal with it.', 'Cushions all the way to the wall. I like to sink.']);

  /* ================= swags and fringe at the window, bead fringe on the lamp ================= */
  const wx = -RX + 0.18;
  [-0.45, 0.2, 0.85].forEach(z => { const g = new THREE.TorusGeometry(0.34, 0.06, 8, 20, Math.PI); put(g, FM.velvet, wx, 2.68, z, [Math.PI, Math.PI / 2, 0], [1, 0.55, 1]); });
  fringe(wx, -0.85, wx, 1.25, 2.67, 34, 0.08);
  [-0.85, 1.25].forEach(z => { drape(0.3, 1.1, null, 0, 3, 0, 2.15, 0, 0, velvetDrape).position.set(wx + 0.02, 2.15, z); tassel(wx + 0.02, 1.58, z, 2.4); });
  const sh = new THREE.Vector3(1.04, 0.89, -1.69);   // the bedside lamp's shade, bottom rim
  for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; put(C(0.003, 0.003, 0.07, 4), T('#c04a3a'), sh.x + Math.cos(a) * 0.17, sh.y - 0.035, sh.z + Math.sin(a) * 0.17); put(S(0.008, 6, 4), T('#e0a030'), sh.x + Math.cos(a) * 0.17, sh.y - 0.075, sh.z + Math.sin(a) * 0.17); }

  flush();
  req();

  /* a canary's chirp, made on the spot */
  function chirp() {
    try { const ac = new (window.AudioContext || window.webkitAudioContext)();
      [0, 0.12, 0.24].forEach((t, i) => { const o = ac.createOscillator(), g = ac.createGain(); o.type = 'sine';
        o.frequency.setValueAtTime(3200 + i * 300, ac.currentTime + t); o.frequency.exponentialRampToValueAtTime(4800, ac.currentTime + t + 0.07);
        g.gain.setValueAtTime(0.0001, ac.currentTime + t); g.gain.exponentialRampToValueAtTime(0.05, ac.currentTime + t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + t + 0.09);
        o.connect(g); g.connect(ac.destination); o.start(ac.currentTime + t); o.stop(ac.currentTime + t + 0.1); });
      setTimeout(() => ac.close(), 800); } catch (e) {}
  }
}

/* Experiment 001 · The engraved heart (22 Dec 2026)
   Everything here is made in the browser when the room opens: no model files, no images.
   - The heart is a signed-distance sculpture (ellipsoids and vessel capsules melted together with smooth-min),
     turned into a mesh on the spot with "surface nets" (a cousin of marching cubes that needs no lookup tables).
   - It is drawn with a hatching shader: ink lines laid in the object's own space, so they wrap the form like an
     engraver's burin strokes, thickening and crossing where the light falls away. The bell jar is drawn with lines only,
     the way a plate shows glass: clear where it faces you, ruled where it turns away.
   Tap the heart and it beats. Tap the stand, the knob or the label to change the ink (sepia, red-washed, prussian blue). */

export async function build(ctx) {
  const { THREE, group, plinth, say, tappable, onFrame, calm } = ctx;

  /* ---------- the sculpture, as a distance field ---------- */
  const smin = (a, b, k) => { const h = Math.max(k - Math.abs(a - b), 0) / k; return Math.min(a, b) - h * h * k * .25; };
  const sph = (x, y, z, cx, cy, cz, r) => Math.hypot(x - cx, y - cy, z - cz) - r;
  function ell(x, y, z, cx, cy, cz, rx, ry, rz, rot) { // ellipsoid, rotated about z (approximate distance)
    let px = x - cx, py = y - cy; const pz = z - cz, c = Math.cos(rot), s = Math.sin(rot);
    const qx = c * px + s * py, qy = -s * px + c * py; px = qx; py = qy;
    const k0 = Math.hypot(px / rx, py / ry, pz / rz), k1 = Math.hypot(px / (rx * rx), py / (ry * ry), pz / (rz * rz));
    return k1 > 0 ? k0 * (k0 - 1) / k1 : -Math.min(rx, ry, rz);
  }
  function cap(x, y, z, a, b, r) { // capsule a→b
    const bax = b[0] - a[0], bay = b[1] - a[1], baz = b[2] - a[2], pax = x - a[0], pay = y - a[1], paz = z - a[2];
    const h = Math.min(1, Math.max(0, (pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz)));
    return Math.hypot(pax - bax * h, pay - bay * h, paz - baz * h) - r;
  }
  // a curved vessel: a chain of capsules along a quadratic curve, tapering from r0 to r1
  function vessel(p0, p1, p2, r0, r1, n = 6) {
    const pts = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; pts.push([0, 1, 2].map(k => u * u * p0[k] + 2 * u * t * p1[k] + t * t * p2[k])); }
    return (x, y, z) => { let d = 1e9; for (let i = 0; i < n; i++) d = Math.min(d, cap(x, y, z, pts[i], pts[i + 1], r0 + (r1 - r0) * (i + .5) / n)); return d; };
  }
  const aorta = vessel([-.005, .04, .0], [.0, .16, .01], [-.065, .13, -.03], .021, .017);
  const descending = vessel([-.065, .13, -.03], [-.085, .09, -.04], [-.08, .0, -.05], .017, .014, 4);
  const trunks = [vessel([-.015, .15, .0], [-.005, .175, .01], [.005, .19, .015], .0075, .006, 3),
                  vessel([-.04, .155, -.012], [-.042, .175, -.015], [-.045, .19, -.016], .0065, .0055, 3),
                  vessel([-.06, .14, -.025], [-.075, .16, -.03], [-.09, .172, -.032], .006, .005, 3)];
  const pulmo = vessel([.028, .03, .045], [.03, .1, .055], [.005, .125, .035], .019, .016);
  const pulL = vessel([.005, .125, .035], [-.03, .135, .03], [-.075, .12, .02], .012, .009, 4);
  const pulR = vessel([.005, .125, .035], [.04, .14, .02], [.085, .12, .0], .012, .009, 4);
  const svc = vessel([.06, .045, -.005], [.065, .11, -.01], [.064, .175, -.015], .016, .014, 4);
  const ivc = vessel([.06, -.03, -.03], [.07, -.07, -.04], [.068, -.11, -.045], .016, .015, 3);
  const pveins = [vessel([-.04, .06, -.05], [-.07, .065, -.07], [-.095, .06, -.075], .009, .008, 3),
                  vessel([-.03, .03, -.055], [-.06, .025, -.08], [-.09, .02, -.085], .009, .008, 3)];
  // coronary arteries: thin raised cords running down the front of the ventricles
  const coron = [vessel([-.005, .055, .045], [-.02, .0, .068], [-.055, -.08, .03], .0042, .003, 6),
                 vessel([.04, .045, .04], [.075, .0, .04], [.06, -.07, .02], .004, .003, 6)];

  function sdf(x, y, z) {
    let d = ell(x, y, z, -.01, -.02, .0, .072, .1, .062, .42);           // the ventricles, apex down and to the left
    d = smin(d, sph(x, y, z, -.055, -.1, .012, .022), .05);              // the apex
    d = smin(d, ell(x, y, z, .03, -.015, .025, .06, .078, .05, .3), .03); // right ventricle, forward
    d = smin(d, sph(x, y, z, .055, .045, -.01, .043), .03);              // right atrium
    d = smin(d, ell(x, y, z, -.03, .06, -.035, .045, .032, .04, 0), .03); // left atrium, behind
    d = smin(d, sph(x, y, z, .062, .075, .03, .018), .02);               // right auricle, a little ear
    let v = Math.min(aorta(x, y, z), descending(x, y, z), pulmo(x, y, z), pulL(x, y, z), pulR(x, y, z), svc(x, y, z), ivc(x, y, z));
    for (const t of trunks) v = Math.min(v, t(x, y, z));
    for (const t of pveins) v = Math.min(v, t(x, y, z));
    d = smin(d, v, .014);
    // the open ends of the vessels are cut flat, as a dissected heart's would be
    d = Math.max(d, y - .19);
    for (const t of coron) d = smin(d, t(x, y, z), .006);
    // a faint groove between the ventricles
    d += .0025 * Math.exp(-Math.pow(((x + .005) * .8 - (y + .02) * .35 + z * .1) / .006, 2)) * (z > 0 ? 1 : 0);
    return d;
  }

  /* ---------- surface nets: the field becomes a mesh ---------- */
  function surfaceNets(f, lo, hi, step) {
    const nx = Math.ceil((hi[0] - lo[0]) / step) + 1, ny = Math.ceil((hi[1] - lo[1]) / step) + 1, nz = Math.ceil((hi[2] - lo[2]) / step) + 1;
    const val = new Float32Array(nx * ny * nz), I = (i, j, k) => i + nx * (j + ny * k);
    for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) val[I(i, j, k)] = f(lo[0] + i * step, lo[1] + j * step, lo[2] + k * step);
    const cellV = new Int32Array(nx * ny * nz).fill(-1), pos = [];
    const corners = [[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]];
    const edges = [[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
    const cv = new Float32Array(8);
    for (let k = 0; k < nz - 1; k++) for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) {
      let mask = 0; for (let c = 0; c < 8; c++) { const q = corners[c]; cv[c] = val[I(i + q[0], j + q[1], k + q[2])]; if (cv[c] < 0) mask |= 1 << c; }
      if (mask === 0 || mask === 255) continue;
      let sx = 0, sy = 0, sz = 0, n = 0;
      for (const [a, b] of edges) { if ((cv[a] < 0) === (cv[b] < 0)) continue;
        const t = cv[a] / (cv[a] - cv[b]), qa = corners[a], qb = corners[b];
        sx += qa[0] + (qb[0] - qa[0]) * t; sy += qa[1] + (qb[1] - qa[1]) * t; sz += qa[2] + (qb[2] - qa[2]) * t; n++; }
      cellV[I(i, j, k)] = pos.length / 3;
      pos.push(lo[0] + (i + sx / n) * step, lo[1] + (j + sy / n) * step, lo[2] + (k + sz / n) * step);
    }
    const idx = [];
    const quad = (a, b, c, d, flip) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; if (flip) idx.push(a, b, c, a, c, d); else idx.push(a, c, b, a, d, c); };
    for (let k = 1; k < nz - 1; k++) for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
      const v0 = val[I(i, j, k)] < 0;
      if (v0 !== (val[I(i + 1, j, k)] < 0)) quad(cellV[I(i, j - 1, k - 1)], cellV[I(i, j, k - 1)], cellV[I(i, j, k)], cellV[I(i, j - 1, k)], v0);
      if (v0 !== (val[I(i, j + 1, k)] < 0)) quad(cellV[I(i - 1, j, k - 1)], cellV[I(i - 1, j, k)], cellV[I(i, j, k)], cellV[I(i, j, k - 1)], v0);
      if (v0 !== (val[I(i, j, k + 1)] < 0)) quad(cellV[I(i - 1, j - 1, k)], cellV[I(i, j - 1, k)], cellV[I(i, j, k)], cellV[I(i - 1, j, k)], v0);
    }
    // normals from the field's gradient, and every triangle turned to face outward
    const nrm = new Float32Array(pos.length), e = step * .5;
    for (let v = 0; v < pos.length; v += 3) {
      const [x, y, z] = [pos[v], pos[v + 1], pos[v + 2]];
      const gx = f(x + e, y, z) - f(x - e, y, z), gy = f(x, y + e, z) - f(x, y - e, z), gz = f(x, y, z + e) - f(x, y, z - e), l = Math.hypot(gx, gy, gz) || 1;
      nrm[v] = gx / l; nrm[v + 1] = gy / l; nrm[v + 2] = gz / l;
    }
    for (let t = 0; t < idx.length; t += 3) {
      const a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
      const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], wx = pos[c] - pos[a], wy = pos[c + 1] - pos[a + 1], wz = pos[c + 2] - pos[a + 2];
      const cx = uy * wz - uz * wy, cy = uz * wx - ux * wz, cz = ux * wy - uy * wx;
      if (cx * nrm[a] + cy * nrm[a + 1] + cz * nrm[a + 2] < 0) { const s = idx[t + 1]; idx[t + 1] = idx[t + 2]; idx[t + 2] = s; }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nrm, 3)); g.setIndex(idx);
    return g;
  }

  /* ---------- the engraving shader ---------- */
  const INKS = [
    { name: 'sepia, on rag paper', paper: 0xeadfc4, ink: 0x2b1d12, washK: .3, inv: 0 },
    { name: 'with a red wash, as the coloured plates were', paper: 0xece0c6, ink: 0x2a1a12, washK: 1, inv: 0 },
    { name: 'prussian blue, printed like a cyanotype', paper: 0x20426e, ink: 0xe9eef2, washK: 0, inv: 1 },
  ];
  const sky = { paper: { value: new THREE.Color() }, ink: { value: new THREE.Color() }, washK: { value: 1 }, inv: { value: 0 } };
  function setInk(k) { sky.paper.value.set(INKS[k].paper); sky.ink.value.set(INKS[k].ink); sky.washK.value = INKS[k].washK; sky.inv.value = INKS[k].inv; }
  function engraving({ wash = 0xeadfc4, washAmt = 0, dens = 260, glass = false } = {}) {
    return new THREE.ShaderMaterial({
      uniforms: { paper: sky.paper, ink: sky.ink, washK: sky.washK, inv: sky.inv, wash: { value: new THREE.Color(wash) }, washAmt: { value: washAmt }, dens: { value: dens },
        L1: { value: new THREE.Vector3(-.5, 1, .55).normalize() }, L2: { value: new THREE.Vector3(.7, .5, -.6).normalize() } },
      transparent: glass, depthWrite: !glass, side: glass ? THREE.DoubleSide : THREE.FrontSide, toneMapped: false,
      vertexShader: `
        varying vec3 vO; varying vec3 vN; varying vec3 vW; varying vec3 vNo;
        void main() { vO = position; vNo = normal; vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz;
          gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `
        uniform vec3 paper, ink, wash, L1, L2; uniform float washAmt, dens, washK, inv;
        varying vec3 vO; varying vec3 vN; varying vec3 vW; varying vec3 vNo;
        float fade(vec3 d) { return 1. - smoothstep(.7, .93, abs(dot(normalize(vNo), normalize(d)))); }
        float line(float c, float w) { float fw = fwidth(c) * 1.2; float d = abs(fract(c) - .5); return smoothstep(.5 - w * .5 - fw, .5 - w * .5 + fw, d) * step(.02, w); }
        void main() {
          vec3 N = normalize(vN); vec3 V = normalize(cameraPosition - vW);
          if (!gl_FrontFacing) N = -N;
          float fres = pow(1. - abs(dot(N, V)), 2.5);
          float l = .12 + .78 * max(dot(N, L1), 0.) + .25 * max(dot(N, L2), 0.) - .55 * fres;
          ${glass ? 'l = 1.05 - 1.25 * fres - .25 * max(-dot(N, L1), 0.);' : ''}
          l = clamp(l, 0., 1.);
          ${glass ? '' : 'l = mix(l, .97 - .8 * l, inv);'}
          vec3 p = vO * dens;
          // contour strokes that follow the form, with the slight swell of a hand-cut line
          float c1 = p.y + .35 * sin(vO.x * 40. + vO.z * 25.);
          float c2 = (p.x * .8 + p.z * .6 + p.y * .35);
          float c3 = (p.x * .55 - p.y * .8 + p.z * .3) * 1.15;
          // where a stroke direction lies flat on the surface its lines would pool into rings, so it hands over to a fourth
          float f1 = fade(vec3(0., 1., 0.)), f2 = fade(vec3(.8, .35, .6)), f3 = fade(vec3(.55, -.8, .3));
          float c4 = (p.z * .8 - p.x * .6 + p.y * .15) * 1.05;
          float w1 = clamp((.92 - l) * 1.3, 0., .7);
          float w2 = clamp((.58 - l) * 1.7, 0., .62);
          float w3 = clamp((.3 - l) * 2.2, 0., .55);
          float a = max(max(line(c1, w1 * f1), line(c2, w2 * f2)), max(line(c3, w3 * f3), line(c4, max(w1 * (1. - f1), w2 * (1. - f2)) * fade(vec3(-.6, .15, .8)))));
          // a few stipple dots in the half-tones, as engravers flicked in with the point
          vec3 cell = floor(p * 1.7); float h = fract(sin(dot(cell, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
          float dots = step(.25, h) * step(.35, 1. - l) * (1. - smoothstep(.08, .16, length(fract(p * 1.7) - .5)));
          a = max(a, dots * .9);
          vec3 base = mix(paper, wash, washK * washAmt * (.55 + .45 * l));
          ${glass ? 'gl_FragColor = vec4(ink, a * .85);' : 'gl_FragColor = vec4(mix(base, ink, a) * .92, 1.);'}
          #include <colorspace_fragment>
        }`,
    });
  }
  // an inked outline, drawn as a slightly swollen back-face shell
  function outline(geo, push) {
    const g = geo.clone(), p = g.attributes.position, n = g.attributes.normal;
    for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i) + n.getX(i) * push, p.getY(i) + n.getY(i) * push, p.getZ(i) + n.getZ(i) * push);
    const m = new THREE.ShaderMaterial({ uniforms: { ink: sky.ink }, side: THREE.BackSide, toneMapped: false,
      vertexShader: 'void main(){ gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: 'uniform vec3 ink; void main(){ gl_FragColor = vec4(ink, 1.); \n#include <colorspace_fragment>\n }' });
    return new THREE.Mesh(g, m);
  }

  /* ---------- build ---------- */
  let ink = 1; setInk(ink);
  const root = new THREE.Group(); root.position.copy(plinth); group.add(root);

  // the turned stand
  const prof = [[0, 0], [.17, 0], [.175, .012], [.16, .02], [.15, .03], [.11, .04], [.07, .05], [.045, .07], [.035, .1], [.04, .13], [.06, .145], [.085, .155], [.088, .162], [.086, .165], [.07, .165], [.03, .165], [0, .165]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  const standGeo = new THREE.LatheGeometry(prof, 64);
  const stand = new THREE.Mesh(standGeo, engraving({ wash: 0x6a4a30, washAmt: .5, dens: 300 }));
  root.add(stand, outline(standGeo, .0025));

  // the heart
  const t0 = performance.now();
  const heartGeo = surfaceNets(sdf, [-.13, -.15, -.11], [.13, .24, .11], .0042);
  const meshMs = Math.round(performance.now() - t0);
  const heart = new THREE.Group(); heart.position.y = .165 + .2; heart.scale.setScalar(1.22); root.add(heart);
  const hm = new THREE.Mesh(heartGeo, engraving({ wash: 0xc96a52, washAmt: .5, dens: 280 }));
  const ho = outline(heartGeo, .0022);
  const spin = new THREE.Group(); spin.rotation.z = -.12; spin.add(hm, ho); heart.add(spin);
  // a slender rod holding it up, as a mounted specimen would be
  const rodGeo = new THREE.CylinderGeometry(.004, .004, .1, 12); rodGeo.translate(0, .165 + .05, 0);
  root.add(new THREE.Mesh(rodGeo, engraving({ wash: 0x6a4a30, washAmt: .4, dens: 400 })));

  // the bell jar, ruled like glass on a plate
  const jarProf = [];
  for (let i = 0; i <= 24; i++) { const t = i / 24, y = .17 + t * .5; const r = t < .78 ? .158 : .158 * Math.sqrt(Math.max(0, 1 - Math.pow((t - .78) / .22, 2))) ; jarProf.push(new THREE.Vector2(Math.max(r, .001), y)); }
  jarProf.push(new THREE.Vector2(.0, .672)); // the knob
  const jarGeo = new THREE.LatheGeometry(jarProf, 72);
  const jar = new THREE.Mesh(jarGeo, engraving({ dens: 220, glass: true })); jar.renderOrder = 2; root.add(jar);
  const knob = new THREE.Mesh(new THREE.SphereGeometry(.018, 24, 16), engraving({ wash: 0x6a4a30, washAmt: .3, dens: 500 })); knob.position.y = .685; root.add(knob);

  // a little printed label leaning on the stand
  const c = document.createElement('canvas'); c.width = 512; c.height = 192; const g2 = c.getContext('2d');
  const label = new THREE.CanvasTexture(c); label.colorSpace = THREE.SRGBColorSpace;
  function drawLabel() {
    const P = '#' + sky.paper.value.getHexString(THREE.SRGBColorSpace), K = '#' + sky.ink.value.getHexString(THREE.SRGBColorSpace);
    g2.fillStyle = P; g2.fillRect(0, 0, 512, 192); g2.strokeStyle = K; g2.lineWidth = 3; g2.strokeRect(10, 10, 492, 172); g2.lineWidth = 1; g2.strokeRect(18, 18, 476, 156);
    g2.fillStyle = K; g2.textAlign = 'center'; g2.font = 'italic 30px Georgia, serif'; g2.fillText('Fig. 1.', 256, 64);
    g2.font = '34px Georgia, serif'; g2.fillText('THE HEART, ENGRAVED IN LIGHT', 256, 112);
    g2.font = 'italic 22px Georgia, serif'; g2.fillText('cut fresh each time the lamps are lit', 256, 150); label.needsUpdate = true;
  }
  drawLabel();
  const card = new THREE.Mesh(new THREE.PlaneGeometry(.2, .075), new THREE.MeshBasicMaterial({ map: label, toneMapped: false }));
  card.position.set(.05, .04, .3); card.rotation.x = -.5; root.add(card);
  const cardBack = new THREE.Mesh(new THREE.BoxGeometry(.2, .075, .004), new THREE.MeshStandardMaterial({ color: 0x3a2a1a })); cardBack.position.copy(card.position); cardBack.rotation.copy(card.rotation); cardBack.translateZ(-.003); root.add(cardBack);

  /* ---------- life ---------- */
  let woke = 0, ph = 0;
  tappable(heart, () => { woke = 9; say('Lub-dub. Petunia would say it is only remembering how.'); });
  const swap = () => { ink = (ink + 1) % INKS.length; setInk(ink); drawLabel(); say('The same plate, pulled again: ' + INKS[ink].name + '.'); };
  jar.raycast = () => {}; // taps go through the glass to the heart
  tappable(stand, swap); tappable(knob, swap); tappable(card, swap);
  onFrame((dt) => {
    woke = Math.max(0, woke - dt);
    const rate = woke > 0 ? 1.4 : .55; ph += dt * rate;
    const f = ph % 1, beat = Math.exp(-Math.pow((f - .1) / .05, 2)) + .6 * Math.exp(-Math.pow((f - .3) / .05, 2));
    const s = 1 + (calm ? 0 : beat * (woke > 0 ? .06 : .025));
    spin.scale.set(s, s * (1 - (s - 1) * .4), s);
    if (!calm) heart.rotation.y += dt * .25;
  });
  console.log('engraved heart: ' + heartGeo.attributes.position.count + ' vertices, meshed in ' + meshMs + ' ms');
}

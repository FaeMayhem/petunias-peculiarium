/* No. 006, Two pears (1 Jan 2027, put out at 7:19 p.m. Boston).
   One pear on a pewter plate, and the same pear put up in a jar of spirit the same evening, the way the house keeps things.
   The material of this piece is the clock. Nothing here is animated towards an end and there is no button to hurry it:
   every minute the pear on the plate is worked out again from how many hours have really passed since it was put out.
   - about the first day: it ripens, goes yellow with a blush, and softens where it sits on the plate and where it was knocked;
   - the second: brown spreads out from the two bruises, following a noise field, so it never spreads in a neat circle;
     it sinks and wrinkles where it has gone, juice comes out onto the plate, and the flies find it;
   - the third: cushions of mould, white at the edge and blue-green where they are older, come up in the oldest brown;
   - after that nobody is meant to be looking (the next piece is on the plinth), and it dries: it shrinks to a wrinkled husk,
     the mould goes grey, the juice dries to a ring, the flies leave. That is how it stays, in the archive, for good.
   The pear in the jar is worked out by the same code with the clock stopped at nought, and bleached a little, as spirit does.
   The flies flock (separation, alignment, cohesion, a pull to the pear, a push off the glass), land, sit a while and take off;
   they lift when you come close (Look closer) or tap them. How many there are depends on the hour.
   (For testing only, ?age=40 on the page pretends forty hours have gone.) */

export async function build(ctx) {
  const { THREE, group, tappable, say, calm, onFrame, cam } = ctx;
  const root = new THREE.Group(); root.position.copy(ctx.plinth); group.add(root);
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const smooth = (e0, e1, x) => { const t = clamp((x - e0) / (e1 - e0)); return t * t * (3 - 2 * t); };
  const mix = (a, b, t) => a + (b - a) * t;

  // ---------- the clock ----------
  const START = Date.UTC(2027, 0, 2, 0, 19);            // 1 Jan 2027, 7:19 p.m. in Boston
  const forced = (() => { try { const q = new URLSearchParams(location.search).get('age'); return q === null ? null : +q; } catch (e) { return null; } })();
  const hoursNow = () => forced !== null && isFinite(forced) ? Math.max(0, forced) : Math.max(0, (Date.now() - START) / 3.6e6);

  // ---------- a seeded random and a small 3D value noise ----------
  let seed = 20270101;
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let t = seed; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const hash = (x, y, z) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 2147483647); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
  function noise(x, y, z) {
    const xi = Math.floor(x), yi = Math.floor(y), zi = Math.floor(z), xf = x - xi, yf = y - yi, zf = z - zi;
    const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf), w = zf * zf * (3 - 2 * zf);
    const c = (a, b, d) => hash(xi + a, yi + b, zi + d);
    return mix(mix(mix(c(0, 0, 0), c(1, 0, 0), u), mix(c(0, 1, 0), c(1, 1, 0), u), v), mix(mix(c(0, 0, 1), c(1, 0, 1), u), mix(c(0, 1, 1), c(1, 1, 1), u), v), w);
  }
  const fbm = (x, y, z) => noise(x, y, z) * .55 + noise(x * 2.1, y * 2.1, z * 2.1) * .3 + noise(x * 4.3, y * 4.3, z * 4.3) * .15;

  // ---------- materials ----------
  const pewter = new THREE.MeshStandardMaterial({ color: 0x6c6a66, metalness: .75, roughness: .42 });
  const glass = new THREE.MeshPhysicalMaterial({ color: 0xdde8e4, metalness: 0, roughness: .06, transparent: true, opacity: .16, side: THREE.DoubleSide, depthWrite: false, clearcoat: 1 });
  const spirit = new THREE.MeshStandardMaterial({ color: 0xd8c98a, roughness: .1, transparent: true, opacity: .2, depthWrite: false });
  const cork = new THREE.MeshStandardMaterial({ color: 0x7a5a3a, roughness: .9 });
  const bladder = new THREE.MeshStandardMaterial({ color: 0xb59a6a, roughness: .7, side: THREE.DoubleSide });
  const thread = new THREE.MeshStandardMaterial({ color: 0x3a2e22, roughness: 1 });

  // ---------- the pear, as a lathe that is then bent, spotted and worked on per vertex ----------
  const PH = .122, prof = [];
  for (let i = 0; i <= 90; i++) {
    const t = i / 90, y = -.004 + t * (PH + .004);
    let r;
    if (y < .04) r = Math.sqrt(Math.max(0, .044 * .044 - (.04 - y) * (.04 - y)));
    else { const s = smooth(.04, .104, y); r = .044 - .027 * s + .004 * Math.sin(s * Math.PI) ; if (y > .1) r *= Math.sqrt(Math.max(0, 1 - ((y - .1) / (PH - .1)) ** 2)); }
    prof.push(new THREE.Vector2(i === 0 || i === 90 ? 0 : r, y + .004));
  }
  const SEG = 72, NP = prof.length;
  function pearGeometry() {
    const g = new THREE.LatheGeometry(prof, SEG), p = g.attributes.position;
    // an unsymmetrical fruit: a lean to one side, a lopsided bulb, a few lumps
    for (let i = 0; i < p.count; i++) {
      let x = p.getX(i), y = p.getY(i), z = p.getZ(i); const t = y / PH;
      const lump = 1 + .06 * (fbm(x * 40 + 3, y * 40, z * 40) - .5) + .03 * Math.sin(Math.atan2(z, x) + 1.2) * (1 - t);
      x *= lump; z *= lump; x += .008 * t * t; z -= .003 * t * t;
      p.setXYZ(i, x, y, z);
    }
    g.computeVertexNormals(); fixSeam(g);
    return g;
  }
  function fixSeam(g) {                        // the lathe's first and last columns are the same place; give them one normal
    const n = g.attributes.normal, a = new THREE.Vector3(), b = new THREE.Vector3();
    for (let j = 0; j < NP; j++) { const i0 = j, i1 = SEG * NP + j; a.fromBufferAttribute(n, i0); b.fromBufferAttribute(n, i1); a.add(b).normalize(); n.setXYZ(i0, a.x, a.y, a.z); n.setXYZ(i1, a.x, a.y, a.z); }
    n.needsUpdate = true;
  }

  // per-vertex facts that don't change: where it is, which way it faces, where in the rot's order it comes, how it wrinkles
  function survey(g) {
    const p = g.attributes.position, n = g.attributes.normal, N = p.count;
    const P0 = new Float32Array(N * 3), N0 = new Float32Array(N * 3), order = new Float32Array(N), wr = new Float32Array(N), blush = new Float32Array(N), speck = new Float32Array(N);
    const b1 = V(.002, .004, 0), b2 = V(.03, .045, .028), q = new THREE.Vector3();
    for (let i = 0; i < N; i++) {
      q.fromBufferAttribute(p, i); P0.set([q.x, q.y, q.z], i * 3); N0.set([n.getX(i), n.getY(i), n.getZ(i)], i * 3);
      const d = Math.min(q.distanceTo(b1) / .085, q.distanceTo(b2) / .06 + .08);
      order[i] = d * .68 + (fbm(q.x * 34 + 7, q.y * 34, q.z * 34) - .3) * .55;
      const rw = fbm(q.x * 70, q.y * 55 + 11, q.z * 70); wr[i] = 1 - Math.abs(rw * 2 - 1);        // ridged: creases
      blush[i] = smooth(-.2, .9, (q.x * .3 + q.z * .95) / (Math.hypot(q.x, q.z) + 1e-4)) * smooth(.01, .06, q.y) * (1 - smooth(.08, .11, q.y));
      speck[i] = noise(q.x * 260, q.y * 260, q.z * 260) > .82 ? 1 : 0;                           // lenticels, the little freckles
    }
    return { P0, N0, order, wr, blush, speck, N };
  }

  // the stages, from the hour
  function stage(h) {
    const a = clamp(h / 72), d = clamp((h - 72) / 168);          // a: the three days; d: the week after, drying
    return {
      a, d,
      ripe: smooth(0, .3, a),
      front: -.2 + 1.65 * smooth(.16, 1, a),                  // how far the brown has got along the order
      shrink: .1 * smooth(.45, 1, a) + .2 * smooth(0, 1, d),
      sag: .1 * smooth(.5, 1, a) + .12 * d,
      wrinkle: .003 * smooth(.5, 1, a) + .0042 * smooth(0, .8, d),
      mould: smooth(.55, .8, a), dry: d,
      flies: Math.round(smooth(.22, .85, a) * 7 * (1 - smooth(.15, .5, d))),
      juice: smooth(.4, .9, a), gloss: .42 + .2 * smooth(.3, 1, a) + .25 * d,
    };
  }

  const C = (hex) => new THREE.Color(hex);
  const COL = { green: C(0x8a9a3a), yellow: C(0xc9a238), blush: C(0x9a4422), brown: C(0x5a3416), dark: C(0x24160c), husk: C(0x2e2218), speck: C(0x6a5020), bleach: C(0xa89c74), bleachG: C(0x8e9468) };
  const tmp = new THREE.Color(), tmp2 = new THREE.Color();

  // work a pear to hour h (bleached for the jar)
  function work(g, S, h, bleached) {
    const st = stage(h), p = g.attributes.position;
    const col = g.attributes.color || g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(S.N * 3), 3)).attributes.color;
    S.brown = S.brown || new Float32Array(S.N);
    for (let i = 0; i < S.N; i++) {
      const x0 = S.P0[i * 3], y0 = S.P0[i * 3 + 1], z0 = S.P0[i * 3 + 2], nx = S.N0[i * 3], ny = S.N0[i * 3 + 1], nz = S.N0[i * 3 + 2];
      const o = S.order[i];
      const brown = smooth(st.front, st.front - .14, o), dark = smooth(st.front - .35, st.front - .65, o);
      S.brown[i] = st.front - o;
      const t = y0 / PH, spread = 1 + st.sag * .6 * (1 - t) * (1 - t);
      const k = 1 - st.shrink;
      const inward = .0026 * brown + .0034 * dark + st.wrinkle * S.wr[i] * (.35 + .65 * Math.max(brown, st.dry));
      const x = x0 * k * spread - nx * inward, z = z0 * k * spread - nz * inward, y = y0 * k * (1 - st.sag) - ny * inward * .6;
      p.setXYZ(i, x, Math.max(.0006, y), z);
      // colour
      if (bleached) { tmp.copy(COL.bleachG).lerp(COL.bleach, smooth(.02, .09, y0)); if (S.speck[i]) tmp.lerp(COL.speck, .12); }
      else {
        tmp.copy(COL.green).lerp(COL.yellow, st.ripe * (.75 + .25 * t));
        tmp.lerp(COL.blush, S.blush[i] * .55 * st.ripe);
        if (S.speck[i]) tmp.lerp(COL.speck, .5);
        tmp.lerp(COL.brown, brown * .92); tmp.lerp(COL.dark, dark * .9);
        tmp.lerp(COL.husk, st.dry * .85);
        tmp.multiplyScalar(1 - .35 * S.wr[i] * Math.max(st.dry, brown * st.a));       // dark in the creases
      }
      col.setXYZ(i, tmp.r, tmp.g, tmp.b);
    }
    p.needsUpdate = true; col.needsUpdate = true; g.computeVertexNormals(); fixSeam(g); g.computeBoundingSphere();
    return st;
  }

  // ---------- the plate ----------
  const plateP = []; for (const [r, y] of [[0, .004], [.09, .004], [.1, .006], [.125, .016], [.138, .019], [.142, .017], [.14, .014], [.124, .01], [.1, .002], [.09, 0], [0, 0]]) plateP.push(new THREE.Vector2(r, y));
  plateP.reverse();
  const plate = new THREE.Mesh(new THREE.LatheGeometry(plateP, 64), pewter); plate.position.set(-.13, 0, .1); plate.castShadow = plate.receiveShadow = true; root.add(plate);

  // the juice: a stain that spreads, then dries to a ring
  const jc = document.createElement('canvas'); jc.width = jc.height = 256; const jg = jc.getContext('2d');
  const juiceTex = new THREE.CanvasTexture(jc); juiceTex.colorSpace = THREE.SRGBColorSpace;
  const juice = new THREE.Mesh(new THREE.CircleGeometry(.09, 48), new THREE.MeshStandardMaterial({ map: juiceTex, transparent: true, roughness: .15, metalness: .1, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  juice.rotation.x = -Math.PI / 2; juice.position.set(0, .0046, 0); juice.raycast = () => {}; plate.add(juice);
  function drawJuice(st) {
    jg.clearRect(0, 0, 256, 256); const R = 30 + 92 * st.juice, wet = 1 - st.dry;
    if (st.juice <= 0) { juiceTex.needsUpdate = true; return; }
    jg.save(); jg.translate(128, 128);
    const path = new Path2D(); for (let i = 0; i <= 64; i++) { const a = i / 64 * Math.PI * 2, r = R * (.78 + .22 * fbm(Math.cos(a) * 2 + 5, Math.sin(a) * 2, 1)); i ? path.lineTo(Math.cos(a) * r, Math.sin(a) * r) : path.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
    path.closePath();
    const gr = jg.createRadialGradient(0, 0, R * .1, 0, 0, R); gr.addColorStop(0, `rgba(48,26,8,${.62 * wet + .12})`); gr.addColorStop(.8, `rgba(74,44,14,${.4 * wet + .06})`); gr.addColorStop(1, `rgba(74,44,14,${.25 * wet})`);
    jg.fillStyle = gr; jg.fill(path);
    jg.lineWidth = 5 + 6 * st.dry; jg.strokeStyle = `rgba(60,34,12,${.35 + .5 * st.dry})`; jg.stroke(path);       // the tide-line where it dries
    jg.restore(); juiceTex.needsUpdate = true;
  }

  // ---------- the pear on the plate ----------
  const pearMat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .45, metalness: 0 });
  const pg = pearGeometry(), pS = survey(pg);
  const pear = new THREE.Mesh(pg, pearMat); pear.position.set(0, .0045, 0); pear.rotation.y = .4; pear.castShadow = pear.receiveShadow = true; plate.add(pear);
  // its stalk
  const stalkCurve = new THREE.CatmullRomCurve3([V(0, 0, 0), V(.002, .012, 0), V(.008, .022, .002), V(.015, .028, .004)]);
  const stalkMat = new THREE.MeshStandardMaterial({ color: 0x5a4226, roughness: .8 });
  const stalk = new THREE.Mesh(new THREE.TubeGeometry(stalkCurve, 12, .0022, 6), stalkMat); stalk.castShadow = true; stalk.position.set(.008, PH - .002, -.003); pear.add(stalk);

  // the mould: small cushions, each with the moment in the rot when it comes up
  const MN = 700, mould = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), new THREE.MeshStandardMaterial({ roughness: 1, color: 0xffffff }), MN);
  mould.castShadow = false; mould.instanceMatrix.setUsage(THREE.DynamicDrawUsage); pear.add(mould);
  // colonies: a few centres in the early brown, each spreading out in a ring from where it started
  const centres = []; while (centres.length < 16) { const k = Math.floor(rnd() * pS.N); if (pS.order[k] < 1.0 && pS.P0[k * 3 + 1] > .01) centres.push(k); }
  const spots = [], cq = new THREE.Vector3(), kq = new THREE.Vector3();
  for (let i = 0; i < MN; i++) {
    const c = centres[i % centres.length], CR = .008 + (c % 7) * .0015; cq.fromArray(pS.P0, c * 3);
    let k, d, tries = 0; do { k = Math.floor(rnd() * pS.N); kq.fromArray(pS.P0, k * 3); d = kq.distanceTo(cq); tries++; } while (d > CR && tries < 4000);
    spots.push({ k, c, dc: Math.min(1, d / CR), r: .0011 + rnd() * .0018 });
  }
  const m4 = new THREE.Matrix4(), qn = new THREE.Quaternion(), up = V(0, 1, 0), nv = new THREE.Vector3(), pv = new THREE.Vector3(), sv = new THREE.Vector3();
  const mWhite = C(0xe8ece2), mBlue = C(0x4f7f70), mGrey = C(0x8a8a80);
  function placeMould(st) {
    const p = pg.attributes.position, n = pg.attributes.normal;
    for (let i = 0; i < MN; i++) {
      const s = spots[i], age = pS.brown[s.c] - .5 - s.dc * .3;            // the colony's age, less the time it takes to spread this far out
      const grow = st.mould * smooth(0, .12, age);
      if (grow <= .001) { m4.makeScale(0, 0, 0); mould.setMatrixAt(i, m4); continue; }
      pv.fromBufferAttribute(p, s.k); nv.fromBufferAttribute(n, s.k);
      qn.setFromUnitVectors(up, nv);
      const r = s.r * grow * (1 - .45 * st.dry);
      sv.set(r, r * (.55 - .3 * st.dry), r);
      m4.compose(pv.addScaledVector(nv, r * .2), qn, sv); mould.setMatrixAt(i, m4);
      tmp2.copy(mWhite).lerp(mBlue, smooth(.1, .3, age)).lerp(mGrey, st.dry * .8); mould.setColorAt(i, tmp2);
    }
    mould.instanceMatrix.needsUpdate = true; if (mould.instanceColor) mould.instanceColor.needsUpdate = true;
  }

  // ---------- the jar, with the same pear in spirit ----------
  const jar = new THREE.Group(); jar.position.set(.17, 0, -.1); root.add(jar);
  const JR = .07, JH = .21;
  const jp = []; for (const [r, y] of [[0, .002], [JR - .006, .002], [JR, .01], [JR, JH - .02], [JR - .01, JH - .008], [JR - .01, JH + .006], [JR - .004, JH + .012]]) jp.push(new THREE.Vector2(r, y));
  const jarGlass = new THREE.Mesh(new THREE.LatheGeometry(jp, 48), glass); jarGlass.renderOrder = 3; jar.add(jarGlass);
  const base = new THREE.Mesh(new THREE.CylinderGeometry(JR - .004, JR - .004, .004, 48), new THREE.MeshStandardMaterial({ color: 0xa8b8b0, transparent: true, opacity: .35, roughness: .1 })); base.position.y = .002; jar.add(base);
  const liq = new THREE.Mesh(new THREE.CylinderGeometry(JR - .004, JR - .004, JH - .05, 48), spirit); liq.position.y = .006 + (JH - .05) / 2; liq.renderOrder = 2; jar.add(liq);
  const meniscus = new THREE.Mesh(new THREE.CircleGeometry(JR - .004, 48), new THREE.MeshStandardMaterial({ color: 0xe8dca8, transparent: true, opacity: .28, roughness: .05, depthWrite: false })); meniscus.rotation.x = -Math.PI / 2; meniscus.position.y = .006 + JH - .05; jar.add(meniscus);
  const stop = new THREE.Mesh(new THREE.CylinderGeometry(JR - .008, JR - .012, .026, 40), cork); stop.position.y = JH; jar.add(stop);
  // bladder skin tied over the top with string, as old specimen jars were
  const capG = new THREE.SphereGeometry(JR - .002, 40, 10, 0, Math.PI * 2, 0, Math.PI * .5); const cp = capG.attributes.position;
  for (let i = 0; i < cp.count; i++) { const y = cp.getY(i); cp.setY(i, y * .22); const rr = Math.hypot(cp.getX(i), cp.getZ(i)); if (y < .012) { const a = Math.atan2(cp.getZ(i), cp.getX(i)), f = 1 + .06 * Math.sin(a * 9); cp.setX(i, cp.getX(i) * f); cp.setZ(i, cp.getZ(i) * f); cp.setY(i, cp.getY(i) - (.014 - y) * .9 * (rr > JR - .02 ? 1 : 0)); } }
  capG.computeVertexNormals();
  const cap = new THREE.Mesh(capG, bladder); cap.position.y = JH + .011; cap.castShadow = true; jar.add(cap);
  const tie = new THREE.Mesh(new THREE.TorusGeometry(JR - .006, .0016, 6, 60), thread); tie.rotation.x = Math.PI / 2; tie.position.y = JH + .0; jar.add(tie);
  // the pear inside, hung on a thread from the stopper, the liquid making it a little wider than it is
  const jg2 = pearGeometry(), jS = survey(jg2); work(jg2, jS, 0, true);
  const kept = new THREE.Mesh(jg2, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .35 }));
  kept.position.set(0, .04, 0); kept.rotation.y = .4; kept.scale.set(1.07, 1, 1.07); kept.renderOrder = 1; jar.add(kept);
  const kstalk = new THREE.Mesh(new THREE.TubeGeometry(stalkCurve, 12, .0022, 6), new THREE.MeshStandardMaterial({ color: 0xa89a78, roughness: .8 })); kstalk.position.set(.008, PH - .002, -.003); kept.add(kstalk);
  const hang = new THREE.Mesh(new THREE.CylinderGeometry(.0006, .0006, JH - .04 - PH - .03 + .01, 4), thread);
  hang.position.set(.016 * 1.07, .04 + PH + .028 + (JH - .04 - PH - .028) / 2, .004); jar.add(hang);

  // ---------- two cards ----------
  function card(w, h) {
    const c = document.createElement('canvas'); c.width = 512; c.height = Math.round(512 * h / w);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    const g = new THREE.Group();
    const face = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: t, roughness: .9 }));
    const back = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ color: 0xd8cfb8, roughness: .9 }));
    face.position.set(0, h / 2 * Math.cos(.25), h / 2 * Math.sin(.25) * .5); face.rotation.x = -.25;
    back.position.set(0, h / 2 * Math.cos(.25), -h / 2 * Math.sin(.25) * .5); back.rotation.set(.25, Math.PI, 0);
    face.castShadow = back.castShadow = true; g.add(face, back);
    return { g, c, t };
  }
  function write(cd, lines) {
    const g = cd.c.getContext('2d'), W = cd.c.width, H = cd.c.height;
    g.fillStyle = '#ece4cf'; g.fillRect(0, 0, W, H); g.strokeStyle = '#6a5a44'; g.lineWidth = 3; g.strokeRect(10, 10, W - 20, H - 20);
    g.fillStyle = '#2a2018'; g.textAlign = 'center';
    lines.forEach(([txt, size, style], i) => { g.font = `${style || ''} ${size}px Georgia, 'Times New Roman', serif`; g.fillText(txt, W / 2, 20 + H * (i + 1) / (lines.length + 1)); });
    cd.t.needsUpdate = true;
  }
  const plateCard = card(.15, .07); plateCard.g.position.set(-.12, 0, .3); plateCard.g.rotation.y = .12; root.add(plateCard.g);
  const jarCard = card(.12, .056); jarCard.g.position.set(.19, 0, .07); jarCard.g.rotation.y = -.15; root.add(jarCard.g);
  const ago = h => { const H = Math.floor(h), M = Math.floor((h - H) * 60); return H < 1 ? `${M} minute${M === 1 ? '' : 's'} ago` : `${H} hour${H === 1 ? '' : 's'}${H < 100 ? `, ${M} min.` : ''} ago`; };

  // ---------- the flies ----------
  const flyMat = new THREE.MeshStandardMaterial({ color: 0x12161a, metalness: .6, roughness: .35 });
  const eyeMat = new THREE.MeshStandardMaterial({ color: 0x5a1a10, roughness: .4 });
  const wingMat = new THREE.MeshStandardMaterial({ color: 0xc8ccd0, transparent: true, opacity: .35, roughness: .2, side: THREE.DoubleSide, depthWrite: false });
  const bodyG = new THREE.SphereGeometry(1, 10, 8), wingG = new THREE.PlaneGeometry(.0042, .0075).translate(0, -.0035, 0);
  const flies = [];
  const pearWorld = new THREE.Vector3(), camLocal = new THREE.Vector3();
  function makeFly() {
    const f = new THREE.Group();
    const body = new THREE.Mesh(bodyG, flyMat); body.scale.set(.0024, .0022, .0046); body.position.z = -.001;
    const head = new THREE.Mesh(bodyG, eyeMat); head.scale.setScalar(.0019); head.position.z = .0042;
    const wl = new THREE.Mesh(wingG, wingMat), wr = new THREE.Mesh(wingG, wingMat);
    wl.position.set(.0012, .0016, .0005); wr.position.set(-.0012, .0016, .0005); wl.rotation.x = wr.rotation.x = -Math.PI / 2;
    f.add(body, head, wl, wr); root.add(f);
    const fly = { f, wl, wr, pos: V(-.13 + (rnd() - .5) * .5, .12 + rnd() * .2, .1 + (rnd() - .5) * .4), vel: V(rnd() - .5, 0, rnd() - .5).multiplyScalar(.2),
      mode: 'fly', timer: 1 + rnd() * 4, spot: 0, leaving: false };
    f.position.copy(fly.pos); tappable(f, shoo); flies.push(fly); return fly;
  }
  let wary = 0, wasNear = false;
  function shoo() {
    wary = 3.5; for (const fl of flies) if (fl.mode === 'land') { fl.mode = 'fly'; fl.vel.set(rnd() - .5, .9, rnd() - .5).multiplyScalar(.35); fl.timer = 3 + rnd() * 3; }
    if (flies.length) say(['Shoo.', 'They go up, and come back down.', 'They were here first, in a way.'][Math.floor(rnd() * 3)], 2400);
  }

  // ---------- working it out from the hour ----------
  let st = null, lastH = -1;
  function update() {
    const h = hoursNow();
    if (Math.abs(h - lastH) < 1 / 60 && st) return;               // once a minute is plenty
    lastH = h; st = work(pg, pS, h, false);
    pearMat.roughness = st.gloss;
    stalkMat.color.setHex(0x5a4226).lerp(C(0x2a1e14), st.dry);
    stalk.rotation.z = -.35 * st.dry - .15 * st.a; stalk.position.set(.008 * (1 - st.shrink), (PH - .002) * (1 - st.shrink) * (1 - st.sag), -.003 * (1 - st.shrink));
    placeMould(st); drawJuice(st);
    while (flies.length < st.flies) makeFly();
    for (const fl of flies) fl.leaving = flies.indexOf(fl) >= st.flies;
    write(plateCard, [['Pear, on a plate.', 38, 'italic'], ['Put out 1 Jan 2027, 7.19 p.m.', 27], [ago(h) + '.', 27]]);
    write(jarCard, [['The same pear, in spirit.', 34, 'italic'], ['Put up the same evening.', 27], ['Unchanged.', 27]]);
  }
  update();

  // per-frame: the flies only
  const sep = new THREE.Vector3(), coh = new THREE.Vector3(), ali = new THREE.Vector3(), acc = new THREE.Vector3(), tgt = new THREE.Vector3(), tmpv = new THREE.Vector3();
  const PC = V(-.13, .06, .1);                                          // the pear, in the piece's space
  let t0 = performance.now() / 1000, minuteT = 0;
  onFrame(() => {
    const now = performance.now() / 1000, dt = Math.min(.05, now - t0); t0 = now;
    minuteT += dt; if (minuteT > 20) { minuteT = 0; update(); }
    if (!flies.length) return;
    // you, leaning in
    pear.getWorldPosition(pearWorld); camLocal.copy(cam.position);
    const sc = new THREE.Vector3().setFromMatrixScale(root.matrixWorld).x;        // in the archive the piece is small; so is "near"
    const isNear = camLocal.distanceTo(pearWorld) < 1.15 * sc; if (isNear && !wasNear) shoo(); wasNear = isNear;   // they lift as you come up, then get used to you
    wary -= dt;
    const slow = calm ? .45 : 1;
    const p = pg.attributes.position;
    for (let i = flies.length - 1; i >= 0; i--) {
      const fl = flies[i];
      // wings: a blur when flying, folded when sitting
      const w = fl.mode === 'fly' ? Math.sin(now * 90 + i) * .9 : .15;
      fl.wl.rotation.z = .35 + w; fl.wr.rotation.z = -.35 - w;
      if (fl.mode === 'land') {
        pv.fromBufferAttribute(p, fl.spot); pear.localToWorld(pv); root.worldToLocal(pv);
        fl.pos.lerp(pv, .2); fl.f.position.copy(fl.pos);
        fl.f.rotation.y += Math.sin(now * 1.3 + i) * .004;                      // turning on the spot now and then
        fl.timer -= dt; if (fl.timer < 0 || fl.leaving) { fl.mode = 'fly'; fl.vel.set(rnd() - .5, .8, rnd() - .5).multiplyScalar(.25); fl.timer = 2 + rnd() * 5; }
        continue;
      }
      // flocking
      sep.set(0, 0, 0); coh.set(0, 0, 0); ali.set(0, 0, 0); let nn = 0;
      for (const o of flies) { if (o === fl || o.mode !== 'fly') continue; const d = fl.pos.distanceTo(o.pos);
        if (d < .2) { coh.add(o.pos); ali.add(o.vel); nn++; } if (d < .045) sep.add(tmpv.copy(fl.pos).sub(o.pos).divideScalar(d * d + 1e-4)); }
      acc.set(0, 0, 0);
      if (nn) { acc.addScaledVector(coh.divideScalar(nn).sub(fl.pos), .6); acc.addScaledVector(ali.divideScalar(nn).sub(fl.vel), .5); }
      acc.addScaledVector(sep, .0025);
      // a lazy loop round the pear, tighter when it is worth landing; away and up when leaving
      tgt.copy(PC).add(tmpv.set(Math.cos(now * .7 + i * 2.1) * .12, .07 + .05 * Math.sin(now * 1.1 + i), Math.sin(now * .7 + i * 2.1) * .12));
      if (fl.leaving) tgt.set(fl.pos.x * 3, .6, fl.pos.z * 3);
      acc.addScaledVector(tmpv.copy(tgt).sub(fl.pos), wary > 0 ? .4 : 2.2);
      acc.add(tmpv.set(Math.sin(now * 7 + i * 5), Math.sin(now * 5.3 + i) * .6, Math.cos(now * 6.1 + i * 3)).multiplyScalar(.9));   // the jitter of a fly
      // keep off the jar, the plinth top and out of the room's way
      tmpv.set(fl.pos.x - .17, 0, fl.pos.z + .1); const dj = tmpv.length(); if (dj < .1 && fl.pos.y < .26) acc.addScaledVector(tmpv.normalize(), (.1 - dj) * 60);
      if (fl.pos.y < .03) acc.y += (.03 - fl.pos.y) * 80;
      fl.vel.addScaledVector(acc, dt * slow);
      const sp = fl.vel.length(), maxS = (wary > 0 ? .5 : .28) * slow; if (sp > maxS) fl.vel.multiplyScalar(maxS / sp);
      fl.pos.addScaledVector(fl.vel, dt);
      const rr = Math.hypot(fl.pos.x, fl.pos.z); if (rr > .44 && !fl.leaving) { fl.pos.x *= .44 / rr; fl.pos.z *= .44 / rr; }
      fl.pos.y = Math.min(fl.pos.y, .55);
      fl.f.position.copy(fl.pos); if (sp > .01) fl.f.lookAt(tmpv.copy(fl.pos).add(fl.vel).applyMatrix4(root.matrixWorld));
      // land?
      fl.timer -= dt;
      if (!fl.leaving && wary <= 0 && fl.timer < 0 && fl.pos.distanceTo(PC) < .16) {
        let k, tries = 0; do { k = Math.floor(rnd() * pS.N); tries++; } while (tries < 40 && (pS.N0[k * 3 + 1] < -.2 || pS.brown[k] < -.1));   // on top, and on the brown if there is any
        fl.spot = k; fl.mode = 'land'; fl.timer = 2 + rnd() * 7;
      }
      if (fl.leaving && (fl.pos.y > .5 || Math.hypot(fl.pos.x, fl.pos.z) > 1)) { root.remove(fl.f); flies.splice(i, 1); }
    }
  });

  // ---------- taps ----------
  function told(h) {
    if (h < 6) return 'Ripe tonight, still green at the shoulder. Nothing has happened to it yet. That is the piece, for now; it only goes at the speed of the clock.';
    if (h < 20) return 'Ripe. A soft place has started where it sits on the plate, and another where it was knocked.';
    if (h < 36) return 'Brown has come out from the two bruises and is going its own way, not in circles. The first flies found it.';
    if (h < 54) return 'Half gone. Sunk where it has gone, and weeping onto the plate. Something white is coming up in the oldest brown.';
    if (h < 72) return 'The mould has gone blue-green in the middle of each spot and stays white at the edge, where it is youngest. The flies don\'t mind.';
    if (h < 160) return 'By now the next piece should be on the plinth, and this one goes on without anyone. It is drying: shrinking, creasing, the juice down to a ring.';
    return 'A husk. This is what it will be from now on, in the archive, for good. The one in the jar is still the evening it was put up.';
  }
  const hrs = h => h < 1 ? 'not an hour yet' : `${Math.floor(h)} hour${Math.floor(h) === 1 ? '' : 's'}`;
  tappable(pear, () => { update(); say(told(lastH) + ` (${hrs(lastH)}.)`, 7000); });
  tappable(plate, () => { update(); say(told(lastH) + ` (${hrs(lastH)}.)`, 7000); });
  tappable(jar, () => say('The same pear, put up in spirit the same evening, bleached a little as they go. It will look like this in a hundred years, which is the whole point of a jar, and also what is wrong with one.', 7000));
  tappable(plateCard.g, () => say('Nothing here runs faster than the clock, and there is no button to hurry it. Come back tomorrow; it will have got on without you.', 6000));
  tappable(jarCard.g, () => say('Pyrus communis, in spirit. Label in the usual hand.', 3500));
}

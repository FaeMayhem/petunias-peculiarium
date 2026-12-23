/* Experiment 002 · The Wardian case (22 Dec 2026)
   A glazed fern case like the one in the glasshouse, planted with ferns that are grown here, in the browser, from rules:
   no model files and no images. Each frond is a chain of little rachis segments whose bend is worked out every frame,
   so a young frond starts as a tight crozier (a fiddlehead, coiled tip-inward with its upper face inside, the way real
   ferns unroll, "circinate vernation") and unrolls into an arching blade while its leaflets open out along it, the lower
   ones first. Hundreds of leaflets are drawn as one instanced mesh, re-posed every frame.
   Tap the soil to start a new fiddlehead. Tap a grown frond and it lets go a puff of spores from its undersides.
   Tap the brass plate for a time-lapse (and again to let it go back to real fern time). */

export async function build(ctx) {
  const { THREE, group, plinth, say, tappable, onFrame, calm } = ctx;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
  let seed = 20261222; const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };

  const root = new THREE.Group(); root.position.copy(plinth); group.add(root);

  /* ---------- the case: a mahogany tray, an iron-glazed house with a gabled roof ---------- */
  const CW = .62, CD = .4, BH = .1, WH = .3, RH = .15;
  const wood = new THREE.MeshStandardMaterial({ color: 0x24100a, roughness: .45, metalness: .05 });
  const ironM = new THREE.MeshStandardMaterial({ color: 0x1f2e26, roughness: .5, metalness: .6 });
  const brass = new THREE.MeshStandardMaterial({ color: 0xb8893a, roughness: .35, metalness: 1 });
  const box = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; root.add(o); return o; };
  box(CW + .05, .025, CD + .05, wood, 0, .0125, 0);                 // plinth moulding
  box(CW, BH - .025, CD, wood, 0, .025 + (BH - .025) / 2, 0);         // the tray
  box(CW + .02, .012, CD + .02, wood, 0, BH + .006, 0);               // the lip
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {               // little bun feet
    const f = new THREE.Mesh(new THREE.SphereGeometry(.022, 16, 10), wood); f.scale.y = .6; f.position.set(sx * (CW / 2 - .02), .004, sz * (CD / 2 - .02)); root.add(f);
  }
  // soil, a little mounded, with moss and pebbles
  const soilGeo = new THREE.PlaneGeometry(CW - .02, CD - .02, 30, 20); soilGeo.rotateX(-Math.PI / 2);
  { const p = soilGeo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, .012 * Math.cos(x * 4) * Math.cos(z * 6) + .004 * (rnd() - .5)); } soilGeo.computeVertexNormals(); }
  const soil = new THREE.Mesh(soilGeo, new THREE.MeshStandardMaterial({ color: 0x140d08, roughness: 1 }));
  soil.position.y = BH + .002; soil.receiveShadow = true; root.add(soil);
  const mossGeo = new THREE.IcosahedronGeometry(1, 1);
  const moss = new THREE.InstancedMesh(mossGeo, new THREE.MeshStandardMaterial({ roughness: 1 }), 900);
  { const m = new THREE.Matrix4(), q = new THREE.Quaternion(), c = new THREE.Color();
    for (let i = 0; i < 900; i++) { const x = (rnd() - .5) * (CW - .03), z = (rnd() - .5) * (CD - .03), r = .004 + rnd() * .007;
      m.compose(V(x, BH + .006 + .012 * Math.cos(x * 4) * Math.cos(z * 6), z), q.setFromEuler(new THREE.Euler(rnd(), rnd() * 6, rnd())), V(r, r * .5, r));
      moss.setMatrixAt(i, m); moss.setColorAt(i, c.setHSL(.2 + rnd() * .1, .4 + rnd() * .2, .012 + rnd() * .022)); } }
  moss.receiveShadow = true; root.add(moss);
  const pebM = new THREE.MeshStandardMaterial({ color: 0x3c3a36, roughness: .8 });
  for (let i = 0; i < 9; i++) { const p = new THREE.Mesh(new THREE.DodecahedronGeometry(.012 + rnd() * .012, 0), pebM); p.scale.y = .55; p.position.set((rnd() - .5) * .5, BH + .01, (rnd() - .5) * .3); p.rotation.set(rnd(), rnd(), rnd()); p.castShadow = true; root.add(p); }
  tappable(soil, hit => sprout(hit)); tappable(moss, hit => sprout(hit));

  // the glass: thin panes, faintly green, misted low down where the damp gathers
  const mist = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 256; const g = c.getContext('2d');
    const gr = g.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(.6, 'rgba(255,255,255,.04)'); gr.addColorStop(1, 'rgba(255,255,255,.6)');
    g.fillStyle = gr; g.fillRect(0, 0, 128, 256);
    for (let i = 0; i < 500; i++) { const y = 256 * (1 - .45 * Math.pow(Math.random(), 1.5)), r = .6 + Math.random() * 2.2; g.fillStyle = `rgba(255,255,255,${.25 + Math.random() * .5})`; g.beginPath(); g.arc(Math.random() * 128, y, r, 0, 7); g.fill(); }
    for (let i = 0; i < 7; i++) { const x = Math.random() * 128; g.strokeStyle = 'rgba(0,0,0,.5)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, 120 + Math.random() * 80); g.lineTo(x + Math.random() * 3 - 1.5, 256); g.stroke(); } // runs where drops slid
    const t = new THREE.CanvasTexture(c); return t; })();
  const glassM = new THREE.MeshPhysicalMaterial({ color: 0xd8ece0, roughness: .08, metalness: 0, transparent: true, opacity: .07, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: .5 });
  const mistM = new THREE.MeshBasicMaterial({ color: 0xdfeee6, alphaMap: mist, transparent: true, opacity: .28, depthWrite: false, side: THREE.DoubleSide });
  const panes = new THREE.Group(); root.add(panes);
  const pane = (w, h, x, y, z, ry, misted) => {
    for (const m of misted ? [glassM, mistM] : [glassM]) { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); o.position.set(x, y, z); o.rotation.y = ry; o.renderOrder = 3; o.raycast = () => {}; panes.add(o); }
  };
  const y0 = BH + .012, ym = y0 + WH / 2;
  pane(CW - .01, WH, 0, ym, CD / 2 - .005, 0, true); pane(CW - .01, WH, 0, ym, -CD / 2 + .005, 0, true);
  pane(CD - .01, WH, CW / 2 - .005, ym, 0, Math.PI / 2, true); pane(CD - .01, WH, -CW / 2 + .005, ym, 0, Math.PI / 2, true);
  // roof slopes and the gable triangles
  const slope = Math.hypot(CD / 2, RH), ang = Math.atan2(RH, CD / 2);
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.PlaneGeometry(CW - .01, slope), glassM); o.position.set(0, y0 + WH + RH / 2, s * CD / 4); o.rotation.x = s > 0 ? -(Math.PI / 2 - ang) : (Math.PI / 2 - ang); o.renderOrder = 3; o.raycast = () => {}; panes.add(o); }
  const triS = new THREE.Shape(); triS.moveTo(-CD / 2, 0); triS.lineTo(CD / 2, 0); triS.lineTo(0, RH); triS.closePath();
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.ShapeGeometry(triS), glassM); o.position.set(s * (CW / 2 - .005), y0 + WH, 0); o.rotation.y = Math.PI / 2; o.renderOrder = 3; o.raycast = () => {}; panes.add(o); }
  // glazing bars: iron, painted the dark green the Victorians liked
  const bar = (a, b, r = .0045) => { const d = b.clone().sub(a), o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, d.length(), 6), ironM);
    o.position.copy(a).add(b).multiplyScalar(.5); o.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); o.castShadow = true; root.add(o); };
  const X = CW / 2, Z = CD / 2, yT = y0 + WH, yR = yT + RH;
  for (const [x, z] of [[-X, -Z], [X, -Z], [X, Z], [-X, Z]]) bar(V(x, y0, z), V(x, yT, z), .006);
  for (const z of [-Z, Z]) { bar(V(-X, yT, z), V(X, yT, z)); bar(V(-X, y0 + .004, z), V(X, y0 + .004, z)); for (const x of [-X / 3, X / 3]) bar(V(x, y0, z), V(x, yT, z), .003); }
  for (const x of [-X, X]) { bar(V(x, yT, -Z), V(x, yT, Z)); bar(V(x, y0 + .004, -Z), V(x, y0 + .004, Z)); bar(V(x, yT, -Z), V(x, yR, 0)); bar(V(x, yT, Z), V(x, yR, 0)); bar(V(x, y0, 0), V(x, yT, 0), .003); }
  bar(V(-X, yR, 0), V(X, yR, 0), .006);
  for (const x of [-X / 3, X / 3]) for (const z of [-Z, Z]) bar(V(x, yT, z), V(x, yR, 0), .003);
  for (const x of [-X, X]) { const f = new THREE.Mesh(new THREE.SphereGeometry(.012, 14, 10), brass); f.position.set(x, yR + .012, 0); root.add(f);
    const sp = new THREE.Mesh(new THREE.ConeGeometry(.006, .03, 10), brass); sp.position.set(x, yR + .035, 0); root.add(sp); }
  // the brass plate on the tray: tap for the time-lapse
  const pc = document.createElement('canvas'); pc.width = 512; pc.height = 96; const pg = pc.getContext('2d');
  const plateTex = new THREE.CanvasTexture(pc); plateTex.colorSpace = THREE.SRGBColorSpace;
  function drawPlate(fast) {
    pg.fillStyle = '#b8893a'; pg.fillRect(0, 0, 512, 96); pg.strokeStyle = '#5a3a14'; pg.lineWidth = 4; pg.strokeRect(8, 8, 496, 80);
    pg.fillStyle = '#2a1a0c'; pg.textAlign = 'center'; pg.font = 'bold 34px Georgia, serif'; pg.fillText('FILICES', 256, 48);
    pg.font = 'italic 22px Georgia, serif'; pg.fillText(fast ? 'time-lapse: one hour a second' : 'the glasshouse, Pickman House', 256, 78); plateTex.needsUpdate = true;
  }
  drawPlate(false);
  const plateM = new THREE.Mesh(new THREE.PlaneGeometry(.2, .0375), new THREE.MeshStandardMaterial({ map: plateTex, metalness: .7, roughness: .35 }));
  plateM.position.set(0, .06, CD / 2 + .002); root.add(plateM);
  let fast = false;
  tappable(plateM, () => { fast = !fast; drawPlate(fast); say(fast ? 'Time-lapse. What takes a fern a fortnight, in a minute.' : 'Back to fern time. Which is slow, and Petunia says that is the point.'); });

  /* ---------- the leaflet (pinna): one lobed blade, made once, drawn hundreds of times ---------- */
  const pinnaGeo = (() => {
    const N = 36, pos = [], idx = [];
    for (let i = 0; i <= N; i++) {
      const t = i / N, lobe = .5 + .5 * Math.abs(Math.sin(t * Math.PI * 7.5)), w = .11 * Math.pow(1 - t, .7) * (.55 + .45 * lobe) * Math.min(1, t * 10 + .25);
      const droop = -.12 * t * t;
      pos.push(t, droop, 0, t, droop - .35 * w, w, t, droop - .35 * w, -w);
      if (i < N) { const a = i * 3, b = a + 3; idx.push(a, b, a + 1, b, b + 1, a + 1, a, a + 2, b, b, a + 2, b + 2); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
  })();
  const leafM = new THREE.MeshStandardMaterial({ roughness: .6, side: THREE.DoubleSide });
  const rachisGeo = new THREE.CylinderGeometry(.6, 1, 1, 6, 1); rachisGeo.translate(0, .5, 0);
  const rachisM = new THREE.MeshStandardMaterial({ roughness: .55 });

  /* ---------- the ferns: three crowns, each with fronds at different ages ---------- */
  const SEG = 44, MAXF = 26;
  const crowns = [ { x: -.13, z: -.03, n: 8, L: .31 }, { x: .13, z: .04, n: 7, L: .28 }, { x: .02, z: -.1, n: 5, L: .24 } ];
  const fronds = [];
  for (const c of crowns) for (let k = 0; k < c.n; k++) fronds.push(makeFrond(c, k / c.n * Math.PI * 2 + rnd() * .5, 1));
  // two young ones already on their way, so there's something unrolling when you arrive
  fronds[2].u = .15; fronds[9].u = .45;
  function makeFrond(c, az, u) {
    return { c, az, u, L: c.L * (.8 + rnd() * .35), tilt: 1.25 + rnd() * .2, arch: 1.4 + rnd() * .6, speed: 1 / (55 + rnd() * 25), hue: .25 + rnd() * .05, wither: 0, phase: rnd() * 6 };
  }
  const leaves = new THREE.InstancedMesh(pinnaGeo, leafM, MAXF * SEG * 2);
  const stems = new THREE.InstancedMesh(rachisGeo, rachisM, MAXF * SEG);
  for (const m of [leaves, stems]) { m.castShadow = true; m.receiveShadow = true; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); root.add(m); }
  leaves.setColorAt(0, new THREE.Color()); stems.setColorAt(0, new THREE.Color());
  // fixed bounds (the case's inside) so taps and shadows don't depend on recomputing them every frame
  for (const m of [leaves, stems]) { m.boundingSphere = new THREE.Sphere(V(0, BH + .2, 0), .42); m.geometry.boundingSphere = new THREE.Sphere(V(.5, 0, 0), 1.2); }

  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(1, 1, 1), col = new THREE.Color(), brown = new THREE.Color(0x3a2410), dead = new THREE.Color(0x4a3a20);
  const T = V(0, 0, 0), N = V(0, 0, 0), B = V(0, 0, 0), P = V(0, 0, 0), D = V(0, 0, 0), Y = V(0, 0, 0), Zv = V(0, 0, 0), basis = new THREE.Matrix4();
  const owner = [];   // leaf instance → frond index, for taps
  const sporeSpots = []; // per frond, a few world-ish points under its grown leaflets

  function pose(time) {
    let li = 0, si = 0;
    fronds.forEach((f, fi) => {
      const ue = f.u, grow = .55 + .45 * smooth(0, .7, ue);
      const len = f.L * grow * (1 - .35 * f.wither), ds = len / SEG, c = .14 + 1.0 * ue;
      const sway = calm ? 0 : .025 * Math.sin(time * .7 + f.phase);
      const ca = Math.cos(f.az), sa = Math.sin(f.az);
      let h = 0, y = 0, a = f.tilt + sway; const spots = [];
      for (let i = 0; i < SEG; i++) {
        const s = (i + .5) / SEG;
        // the mature arch bends outward and down; the crozier coils the other way, tip inward, tighter toward the tip
        const coil = smooth(c, c + .14, s) * 3.4 / SEG / Math.max(1.02 - s, .08);
        const bend = -(f.arch + .9 * f.wither) * (.4 + 1.3 * s) / SEG * smooth(0, .5, ue + .15);
        const a0 = a; a += coil + bend;
        const am = (a0 + a) / 2, th = Math.cos(am), tv = Math.sin(am);
        // plane of the frond: outward = (ca, 0, sa), up = y
        T.set(th * ca, tv, th * sa).normalize(); N.set(-tv * ca, th, -tv * sa).normalize(); B.crossVectors(T, N).normalize();
        P.set(f.c.x + h * ca, BH + .01 + y, f.c.z + h * sa);
        const open = 1 - smooth(c - .06, c + .08, s);
        // rachis segment
        const r = (.0034 - .0022 * s) * (.7 + .3 * grow) * (1 + .9 * (1 - open));
        Q.setFromUnitVectors(Y.set(0, 1, 0), T); M.compose(P, Q, S.set(r, ds * 1.08, r)); stems.setMatrixAt(si, M);
                col.setHSL(f.hue - .04, .45, .07).lerp(brown, 1 - open).lerp(dead, f.wither); stems.setColorAt(si++, col);
        // a pair of leaflets, from a fifth of the way up
        if (s > .18) {
          const prof = Math.pow(Math.sin(Math.PI * Math.min(1, (s - .18) / .84)), .6) * (1 - .25 * s);
          const plen = f.L * .34 * prof * (.1 + .9 * open) * (.5 + .5 * grow);
          const fold = (1 - open) * 1.15 + .4; // angle from sideways toward the tip
          for (const side of [-1, 1]) {
            D.copy(B).multiplyScalar(side * Math.cos(fold)).addScaledVector(T, Math.sin(fold)).addScaledVector(N, (1 - open) * .5 + .05 * open).normalize();
            Y.copy(N).addScaledVector(D, -N.dot(D)).normalize(); Zv.crossVectors(D, Y);
            basis.makeBasis(D, Y, Zv); Q.setFromRotationMatrix(basis);
            M.compose(P, Q, S.set(Math.max(plen, .0005), Math.max(plen, .0005), Math.max(plen, .0005) * (.6 + .4 * open)));
            leaves.setMatrixAt(li, M);
            const lit = .07 + .05 * open * (1 - .5 * s) + .015 * Math.sin(i * 1.7 + fi);
            col.setHSL(f.hue + .02 * side * s, .52, lit).lerp(brown, (1 - open) * .8).lerp(dead, f.wither);
            leaves.setColorAt(li, col); owner[li++] = fi;
            if (open > .9 && i % 9 === 0 && side > 0) spots.push(P.clone().addScaledVector(D, plen * .4));
          }
        }
        h += Math.cos(am) * ds; y += Math.sin(am) * ds;
      }
      sporeSpots[fi] = spots;
    });
    leaves.count = li; stems.count = si;
    leaves.instanceMatrix.needsUpdate = stems.instanceMatrix.needsUpdate = true;
    leaves.instanceColor.needsUpdate = stems.instanceColor.needsUpdate = true;
  }

  /* ---------- spores: a puff of brown dust from a grown frond's undersides ---------- */
  const SP = 500, sp = new Float32Array(SP * 3), sv = new Float32Array(SP * 3), sl = new Float32Array(SP); let spi = 0;
  const sporeGeo = new THREE.BufferGeometry(); sporeGeo.setAttribute('position', new THREE.BufferAttribute(sp, 3));
  for (let i = 0; i < SP; i++) sp[i * 3 + 1] = BH * .5; // parked out of sight inside the tray (not far below it, which would upset the archive's sizing)
  const dot = (() => { const c = document.createElement('canvas'); c.width = c.height = 32; const g = c.getContext('2d'); const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 32, 32); return new THREE.CanvasTexture(c); })();
  const spores = new THREE.Points(sporeGeo, new THREE.PointsMaterial({ color: 0x8f5a24, size: .016, map: dot, transparent: true, depthWrite: false, opacity: .9 }));
  spores.frustumCulled = false; spores.raycast = () => {}; root.add(spores);
  function puff(fi) {
    const spots = sporeSpots[fi]; if (!spots || !spots.length) return false;
    for (let k = 0; k < 140; k++) { const p = spots[(Math.random() * spots.length) | 0], i = spi++ % SP;
      sp[i * 3] = p.x + (Math.random() - .5) * .02; sp[i * 3 + 1] = p.y - .004; sp[i * 3 + 2] = p.z + (Math.random() - .5) * .02;
      sv[i * 3] = (Math.random() - .5) * .08; sv[i * 3 + 1] = .03 + Math.random() * .08; sv[i * 3 + 2] = (Math.random() - .5) * .08; sl[i] = 4 + Math.random() * 4; }
    return true;
  }
  const lines = ['Spores, from the brown dots under the leaflets. Each one could be a fern, if it lands somewhere damp enough and nobody is looking.',
    'A fern has no seeds and no flowers. The Victorians found that so strange they went mad for them.',
    'There is fern dust on your sleeve now. Petunia would not brush it off.'];
  let li0 = 0;
  tappable(leaves, hit => {
    const fi = owner[hit.instanceId]; if (fi == null) return;
    if (fronds[fi].u < .97) { say('Still unrolling. Give it time; a crozier is in no hurry.'); return; }
    if (calm) { say(lines[li0++ % lines.length]); return; }
    if (puff(fi)) say(lines[li0++ % lines.length]);
  });
  tappable(stems, hit => { const fi = Math.floor(hit.instanceId / SEG); if (fronds[fi] && fronds[fi].u < .97) say('A fiddlehead, coiled tip-inward with its leaflets folded inside. It unrolls from the bottom up.'); });

  /* ---------- planting: tap the soil, and a new crozier comes up in the nearest crown ---------- */
  let spr = 0;
  function sprout(hit) {
    const p = root.worldToLocal(hit.point.clone());
    let best = crowns[0], bd = 1e9; for (const c of crowns) { const d = Math.hypot(p.x - c.x, p.z - c.z); if (d < bd) { bd = d; best = c; } }
    const mine = fronds.filter(f => f.c === best);
    if (fronds.length < MAXF) fronds.push(makeFrond(best, Math.atan2(p.z - best.z, p.x - best.x) + (rnd() - .5) * .4, 0));
    else { const old = mine.filter(f => f.u >= 1 && !f.wither).sort((a, b) => a.phase - b.phase)[0]; if (old) old.wither = .001; }
    const n = fronds.filter(f => f.u < 1).length;
    say(['A fiddlehead, coming up. Watch it unroll.', 'Another one. They come up already coiled, like a watch spring.', n > 3 ? 'The case is crowded with croziers now. Ferns like company.' : 'Up it comes.'][spr++ % 3]);
    if (calm) for (const f of fronds) if (f.u < 1) f.u = 1;
  }

  /* ---------- life ---------- */
  let time = 0;
  onFrame(dt => {
    time += dt;
    const k = fast ? 9 : 1;
    for (let i = fronds.length - 1; i >= 0; i--) {
      const f = fronds[i];
      if (f.u < 1) f.u = calm ? 1 : Math.min(1, f.u + dt * f.speed * k);
      if (f.wither > 0) { f.wither += dt * (calm ? 10 : .35); if (f.wither >= 1) { Object.assign(f, makeFrond(f.c, f.az + (rnd() - .5) * .6, calm ? 1 : 0)); } }
    }
    // every so often in time-lapse, an old frond gives way to a new one, so the case keeps turning over
    if (fast && !calm && Math.random() < dt * .08) { const old = fronds.filter(f => f.u >= 1 && !f.wither); if (old.length) old[(Math.random() * old.length) | 0].wither = .001; }
    pose(time);
    let any = false;
    for (let i = 0; i < SP; i++) { if (sl[i] <= 0) continue; any = true; sl[i] -= dt;
      const drag = Math.exp(-1.6 * dt); sv[i * 3] = sv[i * 3] * drag + Math.sin(time * 1.3 + i) * .01 * dt; sv[i * 3 + 2] *= drag; sv[i * 3 + 1] = (sv[i * 3 + 1] + .012) * drag - .012;
      sp[i * 3] += sv[i * 3] * dt; sp[i * 3 + 1] = Math.max(BH + .012, sp[i * 3 + 1] + sv[i * 3 + 1] * dt); sp[i * 3 + 2] += sv[i * 3 + 2] * dt;
      if (sl[i] <= 0) { sp[i * 3] = sp[i * 3 + 2] = 0; sp[i * 3 + 1] = BH * .5; } }
    if (any) sporeGeo.attributes.position.needsUpdate = true;
  });
  pose(0);
  console.log('wardian ferns: ' + fronds.length + ' fronds, ' + leaves.count + ' leaflets');
}

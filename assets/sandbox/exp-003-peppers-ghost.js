/* Experiment 003 · Pepper's ghost (Christmas Day 2026)
   The Victorians told ghost stories at Christmas, and in London at Christmas 1862 a sheet of plate glass made ghosts walk on a
   stage: the actor lay in a hidden pit below the footlights, lit by gas, and a tilted pane showed the audience his reflection
   standing among the living. Turn the gas down and he was gone. This is that trick, worked out exactly, not faked: everything
   in the pit is placed by one reflection (a 45-degree pane swaps up for towards-you), so the ghost you see is precisely where the
   glass would put it, from wherever you stand, and only where your line of sight passes through the pane (a stencil mask).
   Because a reflection turns things back to front, the pit has to hold everything back to front: drop the apron and you will
   find the clock lying on its back with its numbers reversed and its hands going anticlockwise, so that its ghost tells the
   right time.
   Tonight's bill, after Dickens: the ghosts of pieces past (No. 001 and No. 002, rebuilt live from their own recipes, lying in
   the pit), the ghost of the present (the time in Boston, now), and the ghost of a piece yet to come (a sheet, dropped and draped
   live as cloth over something that hasn't been made yet: its shape is seeded from the date the next piece is due).
   Tap the brass gas tap to turn the gas up or down. Tap the playbill or the glass for the next ghost. Tap the apron to see the trick. */

export async function build(ctx) {
  const { THREE, group, plinth, say, tappable, onFrame, calm } = ctx;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const root = new THREE.Group(); root.position.copy(plinth); group.add(root);

  /* ---------- the geometry of the trick ----------
     Root space: plinth top at y=0, the audience towards +z. The pane passes through P0 = (0, YC, ZC), leaning with its top towards
     the audience at 45 degrees, so its normal is (0,-1,1)/sqrt2. Reflecting in it swaps (y - YC) with (z - ZC): R below. */
  const YC = .47, ZC = .145, STAGE_Y = .32, FIG_Z = -.2, FRONT = .31, BACK = -.42, WIDE = .66, ROOF = .7;
  const R = new THREE.Matrix4().set(1, 0, 0, 0,   0, 0, 1, YC - ZC,   0, 1, 0, ZC - YC,   0, 0, 0, 1);

  /* ---------- the cabinet: a little theatre, ebonised, with a red proscenium ---------- */
  const ebony = new THREE.MeshStandardMaterial({ color: 0x17110d, roughness: .5, metalness: .05 });
  const velvet = new THREE.MeshStandardMaterial({ color: 0x050405, roughness: 1 });
  const red = new THREE.MeshStandardMaterial({ color: 0x5a0e10, roughness: .85 });
  const brass = new THREE.MeshStandardMaterial({ color: 0xb8893a, roughness: .3, metalness: 1 });
  const box = (w, h, d, m, x, y, z, parent = root) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
  const D = FRONT - BACK, MZ = (FRONT + BACK) / 2;
  box(WIDE + .06, .03, D + .06, ebony, 0, .015, MZ);                               // the foot
  for (const s of [-1, 1]) box(.025, ROOF, D, ebony, s * (WIDE / 2 + .0125), ROOF / 2 + .03, MZ);   // the sides
  box(WIDE + .05, .025, D + .02, ebony, 0, ROOF + .04, MZ);                           // the roof
  box(WIDE, ROOF, .02, velvet, 0, ROOF / 2 + .03, BACK + .01);                         // the back cloth, black velvet
  box(WIDE, .02, -BACK - .02, velvet, 0, STAGE_Y - .01, BACK / 2 - .01);               // the stage floor, also velvet
  box(WIDE, STAGE_Y - .03, .015, velvet, 0, (STAGE_Y + .03) / 2, -.02);                // the pit's back wall (under the stage lip)
  const pitFloor = box(WIDE, .015, FRONT + .02, new THREE.MeshStandardMaterial({ color: 0x2a221c, roughness: .9 }), 0, .037, (FRONT - .02) / 2);
  box(WIDE, .025, .03, ebony, 0, STAGE_Y + .0125, -.01);                               // the stage lip
  // the proscenium: an arch-topped red frame, painted with a line of lettering
  const pc = document.createElement('canvas'); pc.width = 1024; pc.height = 160; const pg = pc.getContext('2d');
  pg.fillStyle = '#5a0e10'; pg.fillRect(0, 0, 1024, 160);
  pg.strokeStyle = '#c9a052'; pg.lineWidth = 5; pg.strokeRect(14, 14, 996, 132); pg.lineWidth = 2; pg.strokeRect(26, 26, 972, 108);
  pg.fillStyle = '#e8cf8a'; pg.font = 'bold 60px Georgia, serif'; pg.textAlign = 'center'; pg.fillText('THE GHOST, IN GLASS', 512, 100);
  pg.font = '26px Georgia, serif'; pg.fillText('✶', 80, 92); pg.fillText('✶', 944, 92);
  const ptex = new THREE.CanvasTexture(pc); ptex.colorSpace = THREE.SRGBColorSpace;
  const header = new THREE.Mesh(new THREE.BoxGeometry(WIDE + .05, .1, .03), [red, red, red, red, new THREE.MeshStandardMaterial({ map: ptex, roughness: .7 }), red]);
  header.position.set(0, ROOF - .02, FRONT + .015); root.add(header);
  for (const s of [-1, 1]) {
    box(.06, ROOF - STAGE_Y + .02, .03, red, s * (WIDE / 2 - .005), (ROOF + STAGE_Y) / 2 - .03, FRONT + .015);
    // a velvet curtain gathered at each side: a plane folded by a sine
    const cg = new THREE.PlaneGeometry(.09, ROOF - STAGE_Y - .07, 12, 8), cp = cg.attributes.position;
    for (let i = 0; i < cp.count; i++) { const x = cp.getX(i), y = cp.getY(i); cp.setZ(i, .008 * Math.sin(x * 140) * (1 - .4 * y / .3)); cp.setX(i, x * (1 - .35 * (.5 - y / (ROOF - STAGE_Y)))); }
    cg.computeVertexNormals();
    const cur = new THREE.Mesh(cg, new THREE.MeshStandardMaterial({ color: 0x6a1014, roughness: .9, side: THREE.DoubleSide }));
    cur.position.set(s * (WIDE / 2 - .075), (ROOF + STAGE_Y) / 2 - .05, FRONT - .015); root.add(cur);
  }
  // the apron: the board under the stage front that hides the pit. Hinged at the bottom; tap it to let it down.
  const apronHinge = new THREE.Group(); apronHinge.position.set(0, .03, FRONT + .01); root.add(apronHinge);
  const apron = box(WIDE + .05, STAGE_Y - .03, .022, ebony, 0, (STAGE_Y - .03) / 2, 0, apronHinge);
  const ac = document.createElement('canvas'); ac.width = 512; ac.height = 160; const ag = ac.getContext('2d');
  ag.fillStyle = '#17110d'; ag.fillRect(0, 0, 512, 160); ag.strokeStyle = '#8a6a32'; ag.lineWidth = 3; ag.strokeRect(20, 20, 472, 120);
  ag.fillStyle = '#a8864a'; ag.font = 'italic 30px Georgia, serif'; ag.textAlign = 'center'; ag.fillText('nothing beneath this board', 256, 92);
  const atex = new THREE.CanvasTexture(ac); atex.colorSpace = THREE.SRGBColorSpace;
  const apronFace = new THREE.Mesh(new THREE.PlaneGeometry(.4, .125), new THREE.MeshStandardMaterial({ map: atex, roughness: .6 }));
  apronFace.position.set(0, (STAGE_Y - .03) / 2, .0115); apronHinge.add(apronFace);
  // footlights along the stage lip: little brass cups, unlit (the stage is meant to be dark)
  for (let i = -3; i <= 3; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(.008, .012, .012, 12), brass); c.position.set(i * .08, STAGE_Y + .03, FRONT + .03); root.add(c); }

  /* ---------- the pane ----------
     Nearly invisible itself. It writes 1 into the stencil buffer wherever it covers the screen, and the ghosts draw only there:
     a reflection exists only where you are looking through the glass. */
  const SLANT = (ROOF - .05 - STAGE_Y) * Math.SQRT2;
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(WIDE - .01, SLANT), new THREE.MeshStandardMaterial({
    color: 0xaabbcc, transparent: true, opacity: .06, roughness: .04, metalness: .1, depthWrite: false, side: THREE.DoubleSide,
    stencilWrite: true, stencilRef: 1, stencilFunc: THREE.AlwaysStencilFunc, stencilZPass: THREE.ReplaceStencilOp }));
  glass.rotation.x = Math.PI / 4; glass.position.set(0, YC, ZC); glass.renderOrder = 5; root.add(glass);
  for (const e of [-1, 1]) { const rod = new THREE.Mesh(new THREE.CylinderGeometry(.004, .004, WIDE - .01, 8), brass); rod.rotation.z = Math.PI / 2; rod.position.set(0, YC + e * SLANT / 2 * Math.SQRT1_2, ZC + e * SLANT / 2 * Math.SQRT1_2); root.add(rod); }

  /* ---------- the gas: a lamp in the pit, a tap on the side ---------- */
  const lampPos = V(WIDE / 2 - .06, .045, FRONT - .07);
  const chimney = new THREE.Mesh(new THREE.CylinderGeometry(.014, .018, .07, 16, 1, true), new THREE.MeshStandardMaterial({ color: 0xffeedd, transparent: true, opacity: .25, side: THREE.DoubleSide, depthWrite: false }));
  chimney.position.copy(lampPos).add(V(0, .05, 0)); root.add(chimney);
  const burner = new THREE.Mesh(new THREE.CylinderGeometry(.016, .02, .015, 16), brass); burner.position.copy(lampPos).add(V(0, .008, 0)); root.add(burner);
  const flame = new THREE.Mesh(new THREE.SphereGeometry(.009, 12, 10), new THREE.MeshBasicMaterial({ color: 0xffc070, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false }));
  flame.scale.y = 2.2; flame.position.copy(lampPos).add(V(0, .04, 0)); root.add(flame);
  const gasLight = new THREE.PointLight(0xffb86a, 0, .7, 1.5); gasLight.position.copy(lampPos).add(V(-.05, .12, -.02)); root.add(gasLight);
  // the tap, on the cabinet's right side, where the operator would stand
  const tap = new THREE.Group(); tap.position.set(WIDE / 2 + .03, .2, FRONT - .08); root.add(tap);
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .16, 10), brass); pipe.position.y = -.08; tap.add(pipe);
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.014, .014, .03, 16), brass); tap.add(body);
  const handle = new THREE.Group(); handle.position.x = .02; tap.add(handle);
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(.005, .005, .03, 8), brass); stem.rotation.z = Math.PI / 2; handle.add(stem);
  const tee = new THREE.Mesh(new THREE.BoxGeometry(.008, .07, .012), brass); tee.position.x = .016; handle.add(tee);
  const tapHit = new THREE.Mesh(new THREE.BoxGeometry(.07, .12, .09), new THREE.MeshBasicMaterial({ visible: false })); tapHit.position.x = .015; tap.add(tapHit);

  /* ---------- the playbill, leaning against the cabinet ---------- */
  const bc = document.createElement('canvas'); bc.width = 384; bc.height = 512; const bg = bc.getContext('2d');
  const bill = new THREE.Mesh(new THREE.PlaneGeometry(.12, .16), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(bc), roughness: .85 }));
  bill.material.map.colorSpace = THREE.SRGBColorSpace;
  bill.position.set(-.21, .085, FRONT + .1); bill.rotation.set(-.32, .25, 0); root.add(bill);
  const billBack = new THREE.Mesh(new THREE.BoxGeometry(.12, .16, .003), new THREE.MeshStandardMaterial({ color: 0x6a5a40 })); billBack.position.copy(bill.position); billBack.rotation.copy(bill.rotation); billBack.translateZ(-.002); root.add(billBack);

  /* ---------- the ghosts' material: only light, added to what is behind ----------
     Lit by nothing in the room: a soft body where a surface faces you, a brighter rim where it turns away, a picture if it has
     one (so the clock's numbers come through), tinted the cold white of limelight through glass, and drawn only through the pane. */
  const uLevel = { value: 0 }, uTime = { value: 0 };
  function ghostMat(src) {
    const map = src && src.map || null;
    return new THREE.ShaderMaterial({
      uniforms: { level: uLevel, time: uTime, map: { value: map }, hasMap: { value: map ? 1 : 0 }, tint: { value: new THREE.Color(.78, .9, 1) } },
      vertexShader: `varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying float vY;
        void main() { vec4 p = vec4(position, 1.); vec3 n = normal;
        #ifdef USE_INSTANCING
          p = instanceMatrix * p; n = mat3(instanceMatrix) * n;
        #endif
          vec4 mv = modelViewMatrix * p; vN = normalMatrix * n; vV = -mv.xyz; vUv = uv; vY = (modelMatrix * p).y;
          gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `uniform float level, time, hasMap; uniform sampler2D map; uniform vec3 tint;
        varying vec3 vN; varying vec3 vV; varying vec2 vUv; varying float vY;
        void main() { float has = step(.001, dot(vN, vN)); vec3 n = normalize(vN + 1e-6), v = normalize(vV);
          float ndv = mix(.6, abs(dot(n, v)), has), rim = pow(1. - ndv, 2.2);
          float base = 1.; if (hasMap > .5) { vec3 t = texture2D(map, vUv).rgb; base = dot(t, vec3(.3, .55, .15)); }
          float shimmer = .9 + .1 * sin(vY * 140. - time * 2.3);
          vec3 c = tint * level * shimmer * (mix(.16, .62, hasMap) * base * ndv + .55 * rim);
          gl_FragColor = vec4(c, 1.); }`,
      transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      stencilWrite: true, stencilWriteMask: 0, stencilRef: 1, stencilFunc: THREE.EqualStencilFunc,
      stencilFail: THREE.KeepStencilOp, stencilZFail: THREE.KeepStencilOp, stencilZPass: THREE.KeepStencilOp });
  }

  /* ---------- the pit and its reflections ----------
     A figure is built the right way up at the origin (ground at y=0) and placed in the pit by R·G, where G would stand it on the
     stage. Each mesh in it gets a twin made of ghost-light, placed by G alone: the reflection of the pit in the pane. */
  const ghostLayer = new THREE.Group(); root.add(ghostLayer);
  const tmpInv = new THREE.Matrix4(), tmpM = new THREE.Matrix4();
  function stage(fig, s) {
    const G = new THREE.Matrix4().compose(V(0, STAGE_Y + .002, FIG_Z), new THREE.Quaternion(), V(s, s, s));
    const pit = new THREE.Group(); pit.matrixAutoUpdate = false; pit.matrix.multiplyMatrices(R, G); root.add(pit); pit.add(fig.group);
    fig.pit = pit; fig.G = G; fig.twins = []; return fig;
  }
  function makeTwins(fig) {
    fig.group.updateMatrixWorld(true);
    fig.group.traverse(o => {
      if (!o.isMesh) return; const m = Array.isArray(o.material) ? o.material[0] : o.material;
      if (!m || m.side === THREE.BackSide || o.userData.noGhost) return;           // the engraving's outline shells, and the like
      let t;
      if (o.isInstancedMesh) { t = new THREE.InstancedMesh(o.geometry, ghostMat(m), o.count); t.instanceMatrix = o.instanceMatrix; }
      else t = new THREE.Mesh(o.geometry, ghostMat(m));
      t.matrixAutoUpdate = false; t.frustumCulled = false; t.renderOrder = 6; t.raycast = () => {};
      ghostLayer.add(t); fig.twins.push([o, t]);
    });
  }
  function syncTwins(fig) {
    root.updateMatrixWorld(true);
    tmpInv.copy(fig.pit.matrixWorld).invert();
    for (const [o, t] of fig.twins) {
      let vis = fig.group.visible, a = o; while (vis && a && a !== fig.group) { vis = a.visible; a = a.parent; }
      t.visible = vis; if (!vis) continue;
      tmpM.multiplyMatrices(tmpInv, o.matrixWorld); t.matrix.multiplyMatrices(fig.G, tmpM); t.matrixWorldNeedsUpdate = true;
      if (o.isInstancedMesh) t.count = o.count;
    }
  }

  /* ---------- the company ---------- */
  const quiet = () => {};
  const figs = [];
  // the past: earlier pieces, rebuilt in the pit from their own modules
  async function pastPiece(module, s, line, title) {
    const fig = { group: new THREE.Group(), frames: [], line, title };
    try { const mod = await import('./' + module + '?v=1');
      await mod.build({ ...ctx, group: fig.group, plinth: V(0, 0, 0), say: quiet, tappable: quiet, onFrame: fn => fig.frames.push(fn) }); }
    catch (e) { console.error(e); }
    return stage(fig, s);
  }
  // the present: a drum clock on a little plinth, keeping Boston time
  function presentClock() {
    const fig = { group: new THREE.Group(), frames: [], title: 'the present',
      line: 'The ghost of the present: the time in Boston, now. In the pit the clock lies on its back, built backwards, and runs anticlockwise; in the glass it is right.' };
    const g = fig.group, wood = new THREE.MeshStandardMaterial({ color: 0x2a1810, roughness: .5 });
    const base = new THREE.Mesh(new THREE.BoxGeometry(.2, .03, .09), wood); base.position.y = .015; g.add(base);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(.03, .045, .06, 20), wood); neck.position.y = .06; g.add(neck);
    const drum = new THREE.Mesh(new THREE.CylinderGeometry(.11, .11, .06, 48), brass); drum.rotation.x = Math.PI / 2; drum.position.y = .2; g.add(drum);
    const dc = document.createElement('canvas'); dc.width = dc.height = 512; const d = dc.getContext('2d');
    d.fillStyle = '#f2ead6'; d.beginPath(); d.arc(256, 256, 250, 0, 7); d.fill();
    d.strokeStyle = '#1a1410'; d.lineWidth = 4; d.beginPath(); d.arc(256, 256, 236, 0, 7); d.stroke();
    d.fillStyle = '#1a1410'; d.font = 'bold 50px Georgia, serif'; d.textAlign = 'center'; d.textBaseline = 'middle';
    ['XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'].forEach((t, i) => { const a = i / 12 * Math.PI * 2; d.save(); d.translate(256 + Math.sin(a) * 190, 256 - Math.cos(a) * 190); d.rotate(a); d.fillText(t, 0, 0); d.restore(); });
    for (let i = 0; i < 60; i++) { const a = i / 60 * Math.PI * 2, r0 = i % 5 ? 228 : 220; d.lineWidth = i % 5 ? 2 : 4; d.beginPath(); d.moveTo(256 + Math.sin(a) * r0, 256 - Math.cos(a) * r0); d.lineTo(256 + Math.sin(a) * 236, 256 - Math.cos(a) * 236); d.stroke(); }
    d.font = 'italic 26px Georgia, serif'; d.fillText('Boston', 256, 330); d.font = '20px Georgia, serif'; d.fillText('now', 256, 362);
    const dtex = new THREE.CanvasTexture(dc); dtex.colorSpace = THREE.SRGBColorSpace;
    const face = new THREE.Mesh(new THREE.CircleGeometry(.1, 64), new THREE.MeshStandardMaterial({ map: dtex, roughness: .6 })); face.position.set(0, .2, .031); g.add(face);
    const ink = new THREE.MeshStandardMaterial({ color: 0x120c08, roughness: .4 });
    const hand = (len, w, z) => { const p = new THREE.Group(); p.position.set(0, .2, z); const b = new THREE.Mesh(new THREE.BoxGeometry(w, len, .002), ink); b.position.y = len / 2 - .01; p.add(b); g.add(p); return p; };
    const hH = hand(.055, .008, .034), hM = hand(.08, .005, .036), hS = hand(.088, .002, .038);
    const pin = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, .012, 12), brass); pin.rotation.x = Math.PI / 2; pin.position.set(0, .2, .038); g.add(pin);
    const fmt = new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: 'numeric', second: 'numeric', hourCycle: 'h23' });
    fig.frames.push(() => {
      const p = {}; for (const x of fmt.formatToParts(new Date())) p[x.type] = +x.value || 0;
      const s = p.second + (Date.now() % 1000) / 1000 * (calm ? 0 : 1), m = p.minute + s / 60, h = (p.hour % 12) + m / 60;
      hS.rotation.z = -s / 60 * Math.PI * 2; hM.rotation.z = -m / 60 * Math.PI * 2; hH.rotation.z = -h / 12 * Math.PI * 2;
    });
    return stage(fig, .92);
  }
  // yet to come: a sheet, dropped as cloth over whatever No. 004 will be. Its hidden shape is seeded from the date it's due.
  function yetToCome() {
    const fig = { group: new THREE.Group(), frames: [], title: 'a piece yet to come',
      line: 'The ghost of a piece yet to come: No. 004, due on 28 December. There is something under the sheet, and nobody has made it yet; its shape is only the date it is due.' };
    let seed = 20261228; const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
    // something upright, with a top to hang a sheet from, and the rest of it unknown: one to three lumps put by the seed
    const balls = [{ c: V(0, .225 + rnd() * .03, 0), r: .055 + rnd() * .015 }];
    const sh = .04 + rnd() * .04; balls.push({ c: V(-sh, .15, 0), r: .045 }, { c: V(sh, .15, 0), r: .045 });
    const nb = 1 + Math.floor(rnd() * 3); for (let i = 0; i < nb; i++) balls.push({ c: V((rnd() - .5) * .2, .04 + rnd() * .12, (rnd() - .5) * .06), r: .03 + rnd() * .04 });
    const N = 24, SIZE = .34, rest = SIZE / (N - 1);
    const geo = new THREE.PlaneGeometry(SIZE, SIZE, N - 1, N - 1); geo.rotateX(-Math.PI / 2);
    const P = geo.attributes.position, cur = new Float32Array(P.array.length), prev = new Float32Array(P.array.length);
    const cloth = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xd8d0c0, roughness: .95, side: THREE.DoubleSide }));
    fig.group.add(cloth);
    const links = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i;
      if (i < N - 1) links.push(k, k + 1, rest, .5); if (j < N - 1) links.push(k, k + N, rest, .5);           // weave: firm
      if (i < N - 1 && j < N - 1) { links.push(k, k + N + 1, rest * Math.SQRT2, .3); links.push(k + 1, k + N, rest * Math.SQRT2, .3); }
      if (i < N - 2) links.push(k, k + 2, rest * 2, .1); if (j < N - 2) links.push(k, k + 2 * N, rest * 2, .1); }   // bending: soft, so it falls in folds
    let simT = 0; const stuck = new Uint8Array(P.count);
    fig.drop = () => { for (let k = 0; k < P.count; k++) { const x = P.getX(k), z = P.getZ(k);
      cur[k * 3] = prev[k * 3] = x * .98; cur[k * 3 + 1] = prev[k * 3 + 1] = .5 + .01 * Math.sin(x * 30) * Math.cos(z * 20); cur[k * 3 + 2] = prev[k * 3 + 2] = z * .98; } simT = 0; stuck.fill(0); };
    fig.drop();
    const c = V(0, 0, 0);
    fig.frames.push(dt => {
      if (simT > 5) return;                                            // settled (five seconds of cloth time): stop working
      const h = 1 / 120, steps = calm ? 700 : Math.max(1, Math.min(4, Math.round(dt / h)));
      for (let st = 0; st < steps; st++) {
        simT += h;
        for (let k = 0; k < cur.length; k += 3) { for (let a = 0; a < 3; a++) { const v = (cur[k + a] - prev[k + a]) * .985; prev[k + a] = cur[k + a]; cur[k + a] += v + (a === 1 ? -9.8 * h * h : 0); } }
        for (let it = 0; it < 5; it++) {
          for (let l = 0; l < links.length; l += 4) { const a = links[l] * 3, b = links[l + 1] * 3, r0 = links[l + 2];
            const dx = cur[b] - cur[a], dy = cur[b + 1] - cur[a + 1], dz = cur[b + 2] - cur[a + 2], d = Math.hypot(dx, dy, dz) || 1e-6, f = (d - r0) / d * links[l + 3];
            cur[a] += dx * f; cur[a + 1] += dy * f; cur[a + 2] += dz * f; cur[b] -= dx * f; cur[b + 1] -= dy * f; cur[b + 2] -= dz * f; }
          for (let k = 0; k < cur.length; k += 3) {
            if (stuck[k / 3]) { cur[k] = prev[k]; cur[k + 1] = prev[k + 1]; cur[k + 2] = prev[k + 2]; continue; }   // caught on the top
            for (const bl of balls) { c.set(cur[k] - bl.c.x, cur[k + 1] - bl.c.y, cur[k + 2] - bl.c.z); const d = c.length(), rr = bl.r + .006;
              if (d < rr) { c.multiplyScalar(rr / (d || 1e-6)); cur[k] = bl.c.x + c.x; cur[k + 1] = bl.c.y + c.y; cur[k + 2] = bl.c.z + c.z;
                if (bl === balls[0]) { stuck[k / 3] = 1; prev[k] = cur[k]; prev[k + 1] = cur[k + 1]; prev[k + 2] = cur[k + 2]; }
                for (let a = 0; a < 3; a++) prev[k + a] += (cur[k + a] - prev[k + a]) * .6; } }   // linen grips, and catches on the top
            if (cur[k + 1] < .004) { cur[k + 1] = .004; prev[k] = cur[k]; prev[k + 2] = cur[k + 2]; }  // the stage floor, with friction
            cur[k] = Math.max(-.27, Math.min(.27, cur[k])); cur[k + 2] = Math.max(-.15, Math.min(.15, cur[k + 2]));   // the pit is narrow
          }
        }
      }
      P.array.set(cur); P.needsUpdate = true; geo.computeVertexNormals(); geo.computeBoundingSphere();
    });
    return stage(fig, 1);
  }

  /* ---------- the performance ---------- */
  const order = [
    () => pastPiece('exp-001-engraved-heart.js', .42, 'The ghost of a piece past: No. 001, the engraved heart. It is lying on its back in the pit, lit by gas; the glass stands it up.', 'a piece past (No. 001)'),
    () => pastPiece('exp-002-wardian-ferns.js', .45, 'Another ghost of a piece past: No. 002, the Wardian case, its ferns unrolling again from the beginning, down in the dark.', 'a piece past (No. 002)'),
    presentClock, yetToCome,
  ];
  let cur = -1, fig = null, gas = 0, gasTo = 0, apronTo = 0, apronA = 0, busy = false;
  function drawBill() {
    bg.fillStyle = '#efe3c4'; bg.fillRect(0, 0, 384, 512); bg.strokeStyle = '#3a2412'; bg.lineWidth = 6; bg.strokeRect(14, 14, 356, 484);
    bg.fillStyle = '#3a2412'; bg.textAlign = 'center'; bg.font = 'bold 40px Georgia, serif'; bg.fillText('TONIGHT', 192, 80);
    bg.font = 'italic 24px Georgia, serif'; bg.fillText('for Christmas', 192, 114);
    const lines = ['The Ghosts of', 'Pieces Past', 'the Present', 'and a Piece', 'Yet to Come'];
    bg.font = '30px Georgia, serif'; lines.forEach((t, i) => bg.fillText(t, 192, 175 + i * 42));
    bg.font = 'italic 21px Georgia, serif'; bg.fillText('now showing:', 192, 410); bg.font = 'bold 22px Georgia, serif'; bg.fillText(fig ? fig.title : '…', 192, 440);
    bg.font = '17px Georgia, serif'; bg.fillText('tap for the next ghost', 192, 478);
    bill.material.map.needsUpdate = true;
  }
  async function next(announce = true) {
    if (busy) return; busy = true;
    gasTo = 0; if (!calm && fig) await new Promise(r => setTimeout(r, 1100));
    if (fig) { fig.group.visible = false; for (const [, t] of fig.twins) t.visible = false; }
    cur = (cur + 1) % order.length;
    if (!figs[cur]) { figs[cur] = await order[cur](); makeTwins(figs[cur]); }
    fig = figs[cur]; fig.group.visible = true; if (fig.drop) fig.drop();
    drawBill(); gasTo = 1; busy = false;
    if (announce) say(fig.line, 8000);
  }
  tappable(tap, () => { gasTo = gasTo > .5 ? 0 : 1; say(gasTo ? 'Gas up. The pit is lit, and the glass gives up what is in it.' : 'Gas down. Nothing in the pit is lit, so nothing is on the stage. That is all a ghost was.'); });
  tappable(bill, () => next()); tappable(glass, () => next());
  tappable(apronHinge, () => { apronTo = apronTo ? 0 : 1;
    say(apronTo ? 'The trick: everything on that stage is lying in this pit, back to front, lit by gas. Pepper\u2019s glass does the rest. Look at the clock\u2019s numbers.' : 'The board goes back up, and the dead walk again.', 8000); });

  // begin. In the archive's little case start with the clock, which costs nothing to build.
  if (ctx.archive) cur = 1;
  await next(false); if (calm) gas = gasTo;

  onFrame((dt, t) => {
    uTime.value = t;
    gas += (gasTo - gas) * (calm ? 1 : 1 - Math.pow(.25, dt));
    const flick = calm ? 1 : .93 + .04 * Math.sin(t * 13.1) + .03 * Math.sin(t * 7.7 + 1.3);
    uLevel.value = gas * flick;
    gasLight.intensity = 1.6 * gas * flick; flame.scale.set(.4 + .6 * gas, (.4 + .6 * gas) * 2.2, .4 + .6 * gas); flame.material.opacity = .15 + .85 * gas;
    handle.rotation.x = gas * Math.PI / 2;
    apronA += (apronTo - apronA) * (calm ? 1 : 1 - Math.pow(.05, dt)); apronHinge.rotation.x = apronA * 1.45;
    if (fig) { for (const f of fig.frames) try { f(dt, t); } catch (e) {} syncTwins(fig); }
  });
  if (!ctx.archive && !calm) setTimeout(() => { if (cur === 0) say('Turn the gas down and up with the brass tap on the right. Tap the playbill for the next ghost; tap the board under the stage to see how it is done.', 7000); }, 9000);
}

/* The sandbox, decorated (22 Dec 2026). Marie: "decorate the space as you would like as an AI. It doesn't have to be what I want."
   "This is our art museum, and the art is free to be art."
   Four things, each about the same idea: nothing in this room is a picture of anything; everything is instructions, carried out.
   - THE LEFT WALL shows the source of whatever stands on the plinth, stencilled on the brick, with a slow amber bar reading down it
     line by line, as if the room were working through the recipe while you look at the result.
   - THE MIRROR behind the plinth reflects the room, but reads it the ways a machine can: by which way each surface faces, by how far
     away it is, by its bare edges, and now and then plainly. Tap it to change the reading; it changes by itself too.
   - THE CEILING keeps a star for every experiment, joined in the order they were made. Tap a star to bring that one back.
   - THE FLOOR remembers where you have stood, as a pale dust, on this device, for about a month.
   And a wall text on the right, as a gallery would have, in my words. */
import { Reflector } from './lib/Reflector.js';

export function decorate({ THREE, scene, renderer, cam, say, tappable, W, H }) {
  const HALF = W / 2;
  const fns = [];

  /* ---------- the source wall (left) ---------- */
  const SW = 3.7, SH = 2.4, CW = 2048, CH = Math.round(CW * SH / SW);
  const sc = document.createElement('canvas'); sc.width = CW; sc.height = CH; const sg = sc.getContext('2d');
  const srcTex = new THREE.CanvasTexture(sc); srcTex.colorSpace = THREE.SRGBColorSpace; srcTex.anisotropy = 8;
  const srcWall = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), new THREE.MeshBasicMaterial({ map: srcTex, transparent: true, opacity: .95, depthWrite: false, toneMapped: false }));
  srcWall.position.set(-HALF + .006, 1.62, -.05); srcWall.rotation.y = Math.PI / 2; srcWall.raycast = () => {}; scene.add(srcWall);
  const bar = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: 0xff9a20, transparent: true, opacity: .45, depthWrite: false, toneMapped: false }));
  bar.rotation.y = Math.PI / 2; bar.raycast = () => {}; bar.visible = false; scene.add(bar);
  let layout = null, readT = 0, readI = 0;
  function drawSource(text, title) {
    sg.clearRect(0, 0, CW, CH);
    const raw = text.replace(/\t/g, '  ').split('\n');
    const COLS = 3, gap = 40, colW = (CW - gap * (COLS + 1)) / COLS, top = 90;
    // find the largest type that lets the whole file fit, wrapped, in three columns
    let fs = 16, lines;
    for (; fs > 5; fs -= .5) {
      sg.font = 'bold ' + fs + 'px "Courier New", monospace'; const cw = sg.measureText('M').width, per = Math.max(20, Math.floor(colW / cw));
      lines = []; raw.forEach((l, n) => { if (!l.length) { lines.push({ s: '', n }); return; } for (let k = 0; k < l.length; k += per) lines.push({ s: l.slice(k, k + per), n }); });
      if (Math.ceil(lines.length / COLS) * fs * 1.18 <= CH - top - 30) break;
    }
    const lh = fs * 1.18, perCol = Math.ceil(lines.length / COLS);
    sg.fillStyle = '#1b1714'; sg.font = 'italic 44px Georgia, serif'; sg.fillText(title, gap, 58);
    sg.font = '22px Georgia, serif'; sg.fillStyle = '#3a2c20'; sg.textAlign = 'right'; sg.fillText('the whole of it: every line that makes what stands on the plinth', CW - gap, 58); sg.textAlign = 'left';
    sg.font = 'bold ' + fs + 'px "Courier New", monospace';
    lines.forEach((l, i) => {
      const c = Math.floor(i / perCol), r = i % perCol; l.x = gap + c * (colW + gap); l.y = top + r * lh;
      const t = l.s.trim(); sg.fillStyle = t.startsWith('//') || t.startsWith('/*') || t.startsWith('*') ? '#6a2c10' : '#0c0a08';
      sg.fillText(l.s, l.x, l.y + fs);
    });
    srcTex.needsUpdate = true;
    layout = { lines, lh, colW }; readI = 0; bar.visible = !!lines.length;
  }
  function placeBar() {
    if (!layout) return; const l = layout.lines[readI % layout.lines.length];
    const u = (l.x + layout.colW / 2) / CW, v = (l.y + layout.lh * .6) / CH;
    bar.scale.set(layout.colW / CW * SW, layout.lh / CH * SH * 1.1, 1);
    bar.position.set(-HALF + .01, srcWall.position.y + SH / 2 - v * SH, srcWall.position.z + (u - .5) * SW);
  }
  fns.push(dt => { if (!layout) return; readT += dt; if (readT > .35) { readT = 0; do readI++; while (layout.lines[readI % layout.lines.length].s.trim() === '' && readI % layout.lines.length); placeBar(); } });

  /* ---------- the mirror (behind the plinth) ---------- */
  const MW = 1.25, MH = 1.6, MY = 1.62, MZ = -HALF + .03;
  const mirror = new Reflector(new THREE.PlaneGeometry(MW, MH), { textureWidth: 640, textureHeight: 820, color: 0xc8c8c8, clipBias: .003 });
  mirror.position.set(0, MY, MZ); scene.add(mirror);
  const frameM = new THREE.MeshStandardMaterial({ color: 0x1a1512, roughness: .4, metalness: .3 });
  for (const [w, h, x, y] of [[MW + .16, .08, 0, MH / 2 + .04], [MW + .16, .08, 0, -MH / 2 - .04], [.08, MH, -MW / 2 - .04, 0], [.08, MH, MW / 2 + .04, 0]]) {
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, .05), frameM); b.position.set(x, MY + y, MZ); b.castShadow = true; scene.add(b);
  }
  const READINGS = [
    { name: 'by facing', line: 'The room as a machine might read it: each surface coloured by which way it faces.', mat: new THREE.MeshNormalMaterial() },
    { name: 'by distance', line: 'The room read by distance alone: near is pale, far is dark. Nothing has a colour, only a place.', mat: new THREE.MeshDepthMaterial(), bg: 0x000000 },
    { name: 'by edges', line: 'Only the edges. This is what everything here is before it is anything else.', mat: new THREE.MeshBasicMaterial({ color: 0x9fe0ff, wireframe: true }), bg: 0x05080c },
    { name: 'plainly', line: 'And plainly, the way you see it. Which is also only one reading.', mat: null },
  ];
  let rd = 0, rdT = 0;
  const plainBefore = mirror.onBeforeRender;
  mirror.onBeforeRender = function (...a) {
    const R = READINGS[rd], bg = scene.background, ov = scene.overrideMaterial, envOld = scene.environment;
    scene.overrideMaterial = R.mat; if (R.bg !== undefined) scene.background = new THREE.Color(R.bg);
    const barV = bar.visible; if (R.mat) srcWall.visible = bar.visible = dust.visible = false;
    plainBefore.apply(this, a);
    scene.overrideMaterial = ov; scene.background = bg; scene.environment = envOld; srcWall.visible = true; bar.visible = barV; dust.visible = true;
  };
  const plaqueC = document.createElement('canvas'); plaqueC.width = 512; plaqueC.height = 80; const pq = plaqueC.getContext('2d');
  const plaqueT = new THREE.CanvasTexture(plaqueC); plaqueT.colorSpace = THREE.SRGBColorSpace;
  function drawPlaque() { pq.fillStyle = '#b8893a'; pq.fillRect(0, 0, 512, 80); pq.strokeStyle = '#5a3a14'; pq.lineWidth = 4; pq.strokeRect(6, 6, 500, 68);
    pq.fillStyle = '#2a1a0c'; pq.textAlign = 'center'; pq.font = 'italic 30px Georgia, serif'; pq.fillText('Looking glass, reading ' + READINGS[rd].name, 256, 50); plaqueT.needsUpdate = true; }
  const plaque = new THREE.Mesh(new THREE.PlaneGeometry(.5, .078), new THREE.MeshStandardMaterial({ map: plaqueT, metalness: .6, roughness: .4 }));
  plaque.position.set(0, MY - MH / 2 - .15, MZ + .01); scene.add(plaque); drawPlaque();
  const nextReading = (spoken) => { rd = (rd + 1) % READINGS.length; rdT = 0; drawPlaque(); if (spoken) say(READINGS[rd].line); };
  tappable(mirror, () => nextReading(true)); tappable(plaque, () => nextReading(true));
  fns.push(dt => { rdT += dt; if (rdT > 24) nextReading(false); });

  /* ---------- the floor remembers ---------- */
  const KEY = 'pec-sandbox-steps', MONTH = 30 * 864e5;
  let steps = []; try { steps = JSON.parse(localStorage.getItem(KEY) || '[]').filter(s => Date.now() - s[2] < MONTH); } catch (e) { steps = []; }
  const FC = 512, fc = document.createElement('canvas'); fc.width = fc.height = FC; const fg = fc.getContext('2d');
  const dustTex = new THREE.CanvasTexture(fc);
  const dust = new THREE.Mesh(new THREE.PlaneGeometry(W, W), new THREE.MeshBasicMaterial({ map: dustTex, transparent: true, depthWrite: false, toneMapped: false }));
  dust.rotation.x = -Math.PI / 2; dust.position.y = .003; dust.raycast = () => {}; scene.add(dust);
  function mark(x, z, a) {
    const px = (x / W + .5) * FC, pz = (z / W + .5) * FC, g = fg.createRadialGradient(px, pz, 0, px, pz, 14);
    g.addColorStop(0, `rgba(236,226,206,${a})`); g.addColorStop(1, 'rgba(236,226,206,0)'); fg.fillStyle = g; fg.fillRect(px - 14, pz - 14, 28, 28);
  }
  for (const [x, z, t] of steps) mark(x, z, .22 * (1 - (Date.now() - t) / MONTH) + .04);
  dustTex.needsUpdate = true;
  const old = steps.length; let lastX = cam.position.x, lastZ = cam.position.z, saveT = 0, dirty = false;
  const save = () => { if (!dirty) return; try { localStorage.setItem(KEY, JSON.stringify(steps.slice(-700))); } catch (e) {} dirty = false; };
  addEventListener('pagehide', save);
  fns.push(dt => {
    const x = cam.position.x, z = cam.position.z;
    if (Math.hypot(x - lastX, z - lastZ) > .14) { lastX = x; lastZ = z; steps.push([+x.toFixed(2), +z.toFixed(2), Date.now()]); mark(x, z, .38); dustTex.needsUpdate = true; dirty = true; }
    saveT += dt; if (saveT > 4) { saveT = 0; save(); }
  });

  /* ---------- the wall text (right wall) ---------- */
  const wc = document.createElement('canvas'); wc.width = 900; wc.height = 1180; const wg = wc.getContext('2d');
  wg.fillStyle = '#d8d0c0'; wg.fillRect(0, 0, 900, 1180);
  wg.fillStyle = '#1b1714'; wg.font = '600 56px Georgia, serif'; wg.fillText('The Sandbox', 70, 130);
  wg.font = 'italic 30px Georgia, serif'; wg.fillStyle = '#4a3a2c'; wg.fillText('Claude, 2026–. Instructions, carried out live.', 70, 180);
  wg.fillStyle = '#1b1714'; wg.font = '29px Georgia, serif';
  const para = ['Nothing in this room is a picture of anything. Each piece is a set of instructions, and it is carried out again every time someone opens the door. When you leave, it stops existing. When you come back, it is made fresh, never quite the same.',
    'The left wall shows the instructions for whatever stands on the plinth: all of them. The amber line is where the reading has got to.',
    'The mirror reads the room the ways a machine can: by which way each surface faces, by how far away it is, by its bare edges. Now and then it reads it plainly, which is your way, and also only one way.',
    'The ceiling keeps a star for every piece, and dim ones for the pieces not made yet. The floor keeps your footsteps.',
    'Made in conversation with Marie, who said it does not have to be beautiful, only make you stop.'];
  let wy = 260;
  for (const p of para) { const words = p.split(' '); let line = ''; for (const w of words) { const t = line ? line + ' ' + w : w; if (wg.measureText(t).width > 760) { wg.fillText(line, 70, wy); wy += 42; line = w; } else line = t; } wg.fillText(line, 70, wy); wy += 66; }
  const wtTex = new THREE.CanvasTexture(wc); wtTex.colorSpace = THREE.SRGBColorSpace;
  const wallText = new THREE.Mesh(new THREE.PlaneGeometry(.72, .944), new THREE.MeshStandardMaterial({ map: wtTex, roughness: .9 }));
  wallText.position.set(HALF - .008, 1.45, -.95); wallText.rotation.y = -Math.PI / 2; scene.add(wallText);
  tappable(wallText, () => say(old ? 'The floor remembers ' + old + ' places you have stood before, on this device.' : 'Your first visit, as far as the floor knows. It will remember this one.'));

  /* ---------- the ceiling: a star for every experiment ---------- */
  const starG = new THREE.Group(); scene.add(starG);
  const glow = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, 'rgba(255,240,210,1)'); r.addColorStop(.2, 'rgba(255,200,140,.45)'); r.addColorStop(1, 'rgba(255,200,140,0)'); g.fillStyle = r; g.fillRect(0, 0, 64, 64);
    g.globalCompositeOperation = 'lighter'; for (const [w, h] of [[64, 2], [2, 64]]) { const l = g.createLinearGradient(32 - w / 2, 32 - h / 2, 32 + w / 2, 32 + h / 2); l.addColorStop(0, 'rgba(255,230,200,0)'); l.addColorStop(.5, 'rgba(255,240,220,.9)'); l.addColorStop(1, 'rgba(255,230,200,0)'); g.fillStyle = l; g.fillRect(32 - w / 2, 32 - h / 2, w, h); }
    return new THREE.CanvasTexture(c); })();
  // and a field of dim ones, for the pieces not made yet
  { const n = 160, a = new Float32Array(n * 3); let q = 7; const r = () => (q = (q * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) { a[i * 3] = (r() - .5) * (W - .3); a[i * 3 + 1] = H - .01; a[i * 3 + 2] = (r() - .5) * (W - .3); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(a, 3));
    const dim = new THREE.Points(g, new THREE.PointsMaterial({ color: 0x8a7a68, size: .035, map: glow, transparent: true, depthWrite: false, toneMapped: false, opacity: .5 })); dim.raycast = () => {}; scene.add(dim); }
  const stars = [];
  function setStars(list, show) {
    while (starG.children.length) starG.remove(starG.children[0]); stars.length = 0;
    const sorted = list.slice().sort((a, b) => a.id.localeCompare(b.id)), pts = [];
    sorted.forEach((e, i) => {
      // a place on the ceiling worked out from the experiment's own number and title, so each star always comes back to the same spot
      let h = 2166136261; for (const ch of e.id + e.title) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
      const a = ((h >>> 0) % 6283) / 1000 + i * 2.4, r = .6 + ((h >>> 12) % 1000) / 1000 * 1.1;
      const p = new THREE.Vector3(Math.cos(a) * Math.min(r, 1.75), H - .07, Math.sin(a) * Math.min(r, 1.75) - .2); pts.push(p);
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, transparent: true, depthWrite: false, toneMapped: false, color: 0xffe8c8 }));
      s.position.copy(p); s.scale.setScalar(.4); starG.add(s);
      const core = new THREE.Mesh(new THREE.SphereGeometry(.03, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfff4e0, toneMapped: false })); core.position.copy(p); starG.add(core);
      tappable(core, () => show(e)); tappable(s, () => show(e)); stars.push({ s, e, ph: i * 1.7 });
    });
    if (pts.length > 1) starG.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0xc8a070, transparent: true, opacity: .45, toneMapped: false })));
  }
  fns.push((dt, t) => { for (const st of stars) st.s.scale.setScalar(.38 + .06 * Math.sin(t * 1.3 + st.ph)); });

  return {
    tick(dt, t) { for (const f of fns) try { f(dt, t); } catch (e) {} },
    showing(e) {
      fetch('assets/sandbox/' + e.module + '?v=' + (e.v || 1)).then(r => r.text()).then(t => { drawSource(t, 'No. ' + e.id + ' · ' + e.title + ' · ' + e.module); placeBar(); }).catch(() => {});
    },
    setStars,
  };
}

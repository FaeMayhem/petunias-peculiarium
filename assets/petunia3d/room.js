/* Petunia in the round (27 Dec 2026): the first real-time 3D Petunia, in a private room of her own.
   Marie: "I do eventually want something animated... put it in one of the private rooms for experiments."
   What is here: her fitted head with her baked skin, a lighter hair made for phones (strand centre lines from the render,
   drawn as ribbons over a solid pad), eyes that look at you, a blink, a breath, and a head that turns to follow. She wears
   the dust sheet until she has clothes. Made by tools/petunia_glb.py; her skin then smoothed below the nose by tools/petunia_skin_smooth.py.
   Nothing runs when nobody is here: she is only drawn while she moves, and after two minutes untouched she shuts her eyes
   and the page stops drawing until the next touch. */
import * as THREE from '../vendor/three/three.module.min.js';
import { GLTFLoader } from '../vendor/three/GLTFLoader.js';

const $ = id => document.getElementById(id);
const D = 'assets/petunia3d/', V = '?v=6';
let curator = false; try { curator = localStorage.getItem('pec-curator') === '1'; } catch (e) {}
if (!curator) {
  $('p3-wait').innerHTML = 'This room is Petunia’s own, and she isn’t receiving.<br><a href="index.html">Back to the house</a>';
} else main().catch(e => { $('p3-wait').textContent = 'She wouldn’t come down. ' + String(e && e.message || e).slice(0, 160); });

async function main() {
  const q = new URLSearchParams(location.search), coarse = matchMedia('(pointer: coarse)').matches;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const share = Math.max(0.1, Math.min(1, +q.get('hair') || (coarse ? 0.6 : 1)));       // how much of her hair to draw: ?hair=0.3 to 1
  const stage = $('p3-stage');
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); renderer.setSize(innerWidth, innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.05;
  stage.appendChild(renderer.domElement);
  let lost = false;
  renderer.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; say('The lamps went out. Close the page and come back; she’ll wear less hair. (Add ?hair=0.3 to the address.)'); });
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#171012');
  const camera = new THREE.PerspectiveCamera(32, innerWidth / innerHeight, 0.08, 30);

  /* ---------- the workroom: a turned stand on bare boards, a lamp, a window's cool light ---------- */
  scene.add(new THREE.HemisphereLight('#e9e2d8', '#4a3026', 0.9));
  const key = new THREE.DirectionalLight('#ffe2c2', 2.6); key.position.set(-1.6, 2.6, 2.4); scene.add(key);
  const fill = new THREE.DirectionalLight('#cfd6f2', 0.55); fill.position.set(2.4, 1.5, 1.2); scene.add(fill);
  const rim = new THREE.DirectionalLight('#ffd9b0', 1.5); rim.position.set(0.6, 2.4, -2.6); scene.add(rim);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(3.2, 48), new THREE.MeshStandardMaterial({ color: '#2b1c17', roughness: 0.9 })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
  const stand = new THREE.Mesh(new THREE.CylinderGeometry(0.46, 0.5, 0.05, 40), new THREE.MeshStandardMaterial({ color: '#4a2c1c', roughness: 0.55 })); stand.position.y = 0.025; scene.add(stand);
  const she = new THREE.Group(); she.position.y = 0.05; scene.add(she);             // all of her, standing on the stand

  const [info, gltf, hairBuf, skin] = await Promise.all([
    fetch(D + 'petunia.json' + V).then(r => r.json()),
    new GLTFLoader().loadAsync(D + 'head.glb' + V),
    fetch(D + 'hair.bin' + V).then(r => r.arrayBuffer()),
    new THREE.TextureLoader().loadAsync(D + 'skin.webp' + V)]);
  // 2 Jan 2027: she is dressed (tools/petunia_dressed.py): her body, the burgundy tour gown and a skeleton. ?sheet=1 brings the dust sheet back
  const dressed = q.get('sheet') ? null : await Promise.all([fetch(D + 'dressed/dressed.json' + V).then(r => r.json()), new GLTFLoader().loadAsync(D + 'dressed/gown.glb' + V)]).catch(() => null);
  skin.flipY = false; skin.colorSpace = THREE.SRGBColorSpace; skin.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());

  /* ---------- putting her together: what turns with her head, and what stays with her shoulders ---------- */
  const pivot = new THREE.Vector3(...info.pivot), skull = new THREE.Vector3(...info.skull);
  const headG = new THREE.Group(); headG.position.copy(pivot); she.add(headG);
  const inHead = new THREE.Group(); inHead.position.copy(pivot).negate(); headG.add(inHead);
  const body = new THREE.Group(); she.add(body);
  const M = {
    skin: new THREE.MeshStandardMaterial({ map: skin, roughness: 0.6, emissive: new THREE.Color('#5a1a12'), emissiveIntensity: 0.05 }),
    sheet: new THREE.MeshStandardMaterial({ color: '#d8cfbd', roughness: 0.95, side: THREE.DoubleSide }),
    ribbon: new THREE.MeshStandardMaterial({ color: '#0d0a0c', roughness: 0.42, side: THREE.DoubleSide }),
    pad: new THREE.MeshStandardMaterial({ color: '#a63c16', roughness: 0.8 }),
    hair: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, side: THREE.DoubleSide, alphaTest: 0.38, alphaToCoverage: true })
  };
  // each ribbon is a lock of hair, not a blade: a strip of fine streaks with gaps between them and ragged ends. The left edge
  // of the picture is solid, for the tubes (brows, lashes, ringlets)
  { const cv = document.createElement('canvas'); cv.width = 256; cv.height = 512; const g = cv.getContext('2d'); let a = 7;
    const r = () => (a = (a * 16807) % 2147483647) / 2147483647;
    g.clearRect(0, 0, 256, 512); g.fillStyle = '#fff'; g.fillRect(0, 0, 12, 512);
    for (let i = 0; i < 150; i++) { const x = 16 + r() * 240, w = 1.6 + r() * 3.4, y0 = r() < 0.75 ? 0 : r() * 120, y1 = 512 - (r() < 0.5 ? r() * 40 : r() * 200), v = Math.round(170 + r() * 85);
      g.strokeStyle = `rgba(${v},${v},${v},${0.8 + r() * 0.2})`; g.lineWidth = w; g.lineCap = 'round'; g.beginPath(); g.moveTo(x, y0); g.bezierCurveTo(x + (r() - 0.5) * 5, y0 + (y1 - y0) * 0.33, x + (r() - 0.5) * 5, y0 + (y1 - y0) * 0.66, x + (r() - 0.5) * 3, y1); g.stroke(); }
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 4; M.hair.map = t; }
  const tappable = []; let tris = 0;
  gltf.scene.updateMatrixWorld(true);
  const parts = []; gltf.scene.traverse(o => { if (o.isMesh) parts.push(o); });
  for (const o of parts) {
    const name = (o.name + ' ' + (o.parent ? o.parent.name : '')).toLowerCase(), g = o.geometry.clone(); g.applyMatrix4(o.matrixWorld);
    const kind = name.includes('head') ? 'skin' : name.includes('sheet') ? 'sheet' : name.includes('ribbon') ? 'ribbon' : 'pad';
    if (dressed && (kind === 'sheet' || kind === 'ribbon')) continue;
    const m = new THREE.Mesh(g, M[kind]); (kind === 'skin' || kind === 'pad' ? inHead : body).add(m);
    if (kind === 'skin' || kind === 'sheet') tappable.push(m);
    tris += (g.index ? g.index.count : g.attributes.position.count) / 3;
  }

  /* ---------- her clothes: every garment its own piece on one skeleton. The cloth is matte crepe with a fine weave; the shade
     between the layers came baked in the points' colours, since nothing here casts a shadow ---------- */
  let rig = null;
  if (dressed) {
    const [dj, dg] = dressed, cnv = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t; };
    let a = 11; const r = () => (a = (a * 16807) % 2147483647) / 2147483647;
    const weave = cnv(128, 128, (g, w, h) => { g.fillStyle = '#808080'; g.fillRect(0, 0, w, h);                 // crepe: threads both ways and a fine pebble
      for (let y = 0; y < h; y += 4) for (let x = 0; x < w; x += 4) { const up = ((x + y) / 4) % 2 ? 1 : -1, v = 128 + up * 34 + (r() - 0.5) * 70; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x, y, 4, 4); } });
    weave.repeat.set(70, 70);
    const lace = cnv(256, 256, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.strokeStyle = '#fff'; g.fillStyle = '#fff'; g.lineWidth = 2.2;   // a net with small flowers: white is thread
      for (let y = 0; y <= h; y += 16) for (let x = 0; x <= w; x += 16) { g.beginPath(); g.arc(x + ((y / 16) % 2 ? 8 : 0), y, 8, 0, 6.3); g.stroke(); }
      for (const [cx, cy] of [[64, 64], [192, 192], [192, 64], [64, 192]]) { for (let k = 0; k < 6; k++) { g.beginPath(); g.ellipse(cx + Math.cos(k * 1.047) * 15, cy + Math.sin(k * 1.047) * 15, 11, 6, k * 1.047, 0, 6.3); g.fill(); } g.fillStyle = '#000'; g.beginPath(); g.arc(cx, cy, 5, 0, 6.3); g.fill(); g.fillStyle = '#fff'; }
      g.fillRect(0, 0, w, 7); });
    lace.repeat.set(16, 16);
    const crepe = (hex, sheen = 0.5) => new THREE.MeshPhysicalMaterial({ color: hex, roughness: 0.86, sheen, sheenRoughness: 0.55, sheenColor: new THREE.Color(hex).lerp(new THREE.Color('#ffd8d0'), 0.35), bumpMap: weave, bumpScale: 0.6, vertexColors: true, side: THREE.DoubleSide });
    const C = dj.cloth, lid = info.eyes.L.lid, G = {
      crepe: crepe(C.crepe), tier: crepe(C.tier), copper: crepe(C.copper), rose: crepe(C.rose), blackcrepe: crepe('#1b1718', 0.35), petticoat: crepe('#171415', 0.15),
      lace: new THREE.MeshStandardMaterial({ color: '#141012', roughness: 0.8, alphaMap: lace, alphaTest: 0.45, side: THREE.DoubleSide, vertexColors: true }),
      jet: new THREE.MeshPhysicalMaterial({ color: '#0c0809', roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.1 }),
      leather: new THREE.MeshStandardMaterial({ color: '#141112', roughness: 0.45, vertexColors: true }),
      skin: new THREE.MeshStandardMaterial({ color: new THREE.Color(`rgb(${Math.min(255, lid[0] + 18)},${Math.min(255, lid[1] + 16)},${Math.min(255, lid[2] + 14)})`), roughness: 0.6, vertexColors: true, emissive: new THREE.Color('#5a1a12'), emissiveIntensity: 0.05 }) };
    dg.scene.traverse(o => { if (o.isBone && !rig) rig = o.parent; if (!o.isMesh) return;
      const mn = (o.material && o.material.name || '').replace(/^x_/, ''); o.material = G[mn] || G.crepe; o.userData.garment = o.name; o.frustumCulled = false;
      const n = o.geometry.index ? o.geometry.index.count / 3 : o.geometry.attributes.position.count / 3; tris += n;
      if (/cuirass|skirt|tier/.test(o.name)) tappable.push(o); });
    body.add(dg.scene); she.userData.gown = dg.scene;
  }

  /* ---------- her hair: ribbons and thin tubes built here from centre lines, so the download stays small ---------- */
  const rnd = (a => () => (a = (a * 16807) % 2147483647) / 2147483647)(1871);
  let strandsDrawn = 0;
  {
    const lo = info.hair.lo, span = info.hair.hi.map((h, i) => h - lo[i]);
    const _lo = new THREE.Vector3(...lo), _span = new THREE.Vector3(...span);
    const pos = [], nor = [], col = [], idx = [], uvs = [];
    const p = new THREE.Vector3(), t = new THREE.Vector3(), rad = new THREE.Vector3(), side = new THREE.Vector3(), up = new THREE.Vector3(), c = new THREE.Color(), prev = new THREE.Vector3(1, 0, 0);
    for (const k of info.hair.kinds) {
      const counts = new Uint8Array(hairBuf, k.counts, k.strands), raw = new Int16Array(hairBuf, k.at, k.points * 3);
      const keep = k.draw === 'ribbon' ? share : 1, wide = k.width * (k.draw === 'ribbon' ? 1 / Math.sqrt(keep) : 1) / 2, cols = k.colors.map(h => new THREE.Color(h));
      let at = 0;
      for (let s = 0; s < k.strands; s++) {
        const n = counts[s], a0 = at; at += n;
        if (keep < 1 && rnd() > keep) continue;
        strandsDrawn++;
        c.copy(cols[Math.floor(rnd() * cols.length)]).multiplyScalar(0.86 + rnd() * 0.28);
        const P = i => p.set(raw[(a0 + i) * 3] + 32768, raw[(a0 + i) * 3 + 1] + 32768, raw[(a0 + i) * 3 + 2] + 32768).multiplyScalar(1 / 65535).multiply(_span).add(_lo);
        const base = pos.length / 3, ring = k.draw === 'ribbon' ? 2 : 3, u0 = 0.07 + rnd() * 0.5;
        for (let i = 0; i < n; i++) {
          const a = P(Math.max(0, i - 1)).clone(), b = P(Math.min(n - 1, i + 1)).clone(); t.subVectors(b, a).normalize(); P(i);
          rad.subVectors(p, skull).normalize(); side.crossVectors(t, rad);
          if (side.lengthSq() < 0.02) side.copy(prev).addScaledVector(t, -prev.dot(t)); side.normalize(); prev.copy(side);
          up.crossVectors(side, t).normalize(); if (up.dot(rad) < 0) up.negate();
          const f = i / (n - 1), w = wide * (f < 0.12 ? 0.6 + f / 0.3 : f > 0.75 && ring === 3 ? 1 - (f - 0.75) * 2.6 : 1), shade = 0.7 + 0.3 * Math.min(1, i / 2.5);
          if (ring === 2) {
            for (const sg of [-1, 1]) { uvs.push(u0 + (sg + 1) * 0.2, 1 - f); pos.push(p.x + side.x * w * sg, p.y + side.y * w * sg, p.z + side.z * w * sg); nor.push(up.x + side.x * sg * 0.35, up.y + side.y * sg * 0.35, up.z + side.z * sg * 0.35); col.push(c.r * shade, c.g * shade, c.b * shade); }
          } else for (let j = 0; j < 3; j++) { uvs.push(0.02, 0.5); const an = j * 2.094 + 0.5, cx = Math.cos(an), sy = Math.sin(an), nx = side.x * cx + up.x * sy, ny = side.y * cx + up.y * sy, nz = side.z * cx + up.z * sy;
            pos.push(p.x + nx * w, p.y + ny * w, p.z + nz * w); nor.push(nx, ny, nz); col.push(c.r * shade, c.g * shade, c.b * shade); }
          if (i) { const q0 = base + (i - 1) * ring, q1 = base + i * ring;
            for (let j = 0; j < (ring === 2 ? 1 : 3); j++) { const j2 = (j + 1) % ring; idx.push(q0 + j, q0 + j2, q1 + j, q0 + j2, q1 + j2, q1 + j); } }
        }
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    g.setIndex(idx); g.normalizeNormals(); tris += idx.length / 3;
    inHead.add(new THREE.Mesh(g, M.hair));
  }

  /* ---------- her eyes: each a ball with its iris painted round the front pole, a lid that comes down, a pink corner ---------- */
  const eyes = [];
  {
    const lin = v => Math.round(255 * Math.pow(Math.max(0, v), 1 / 2.2)), ir = info.iris.map(lin);
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 1024; const g = cv.getContext('2d'), H = cv.height, W = cv.width;
    const whites = g.createLinearGradient(0, 0, 0, H); whites.addColorStop(0, '#efe8e2'); whites.addColorStop(0.3, '#e6d9d2'); whites.addColorStop(0.5, '#c99a94'); whites.addColorStop(1, '#a86a66');
    g.fillStyle = whites; g.fillRect(0, 0, W, H);
    const iris = H * 0.134, pupil = H * 0.046;      // 5.9 mm of iris on her 14.7 mm eyeball                                   // down from the front pole: pupil, iris, then the white
    const body_ = g.createLinearGradient(0, 0, 0, iris);
    const rgb = (k, a = 1) => `rgba(${Math.round(ir[0] * k)},${Math.round(ir[1] * k)},${Math.round(ir[2] * k)},${a})`;
    body_.addColorStop(0, rgb(1.15)); body_.addColorStop(pupil / iris, rgb(1.5)); body_.addColorStop(0.62, rgb(1.12)); body_.addColorStop(0.86, rgb(0.72)); body_.addColorStop(0.95, rgb(0.3)); body_.addColorStop(1, 'rgba(60,50,52,0.9)');
    g.fillStyle = body_; g.fillRect(0, 0, W, iris);
    for (let i = 0; i < 260; i++) { const x = rnd() * W, a = pupil + rnd() * (iris - pupil) * 0.3, b = a + (iris * 0.9 - a) * (0.4 + rnd() * 0.6); g.strokeStyle = rnd() < 0.5 ? rgb(1.9, 0.22) : rgb(0.5, 0.2); g.lineWidth = 0.8 + rnd() * 1.6; g.beginPath(); g.moveTo(x, a); g.lineTo(x + (rnd() - 0.5) * 3, b); g.stroke(); }
    const soft = g.createLinearGradient(0, iris - 10, 0, iris + 14); soft.addColorStop(0, 'rgba(40,34,38,0)'); soft.addColorStop(0.45, 'rgba(40,34,38,0.75)'); soft.addColorStop(1, 'rgba(230,217,210,0)');
    g.fillStyle = soft; g.fillRect(0, iris - 10, W, 24);                         // the dark rim round the iris
    const pg = g.createLinearGradient(0, 0, 0, pupil + 6); pg.addColorStop(0, '#050404'); pg.addColorStop(pupil / (pupil + 6), '#050404'); pg.addColorStop(1, 'rgba(5,4,4,0)');
    g.fillStyle = pg; g.fillRect(0, 0, W, pupil + 6);
    const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    const eyeMat = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.1 });
    for (const sd of ['L', 'R']) {
      const e = info.eyes[sd], G = new THREE.Group(); G.position.set(...e.c); inHead.add(G);
      const ball = new THREE.SphereGeometry(e.r, 36, 28); ball.rotateX(Math.PI / 2); const eye = new THREE.Mesh(ball, eyeMat); G.add(eye);
      const lidG = new THREE.SphereGeometry(e.r * 1.03, 24, 12, 0, Math.PI * 2, 0, 1.12); lidG.rotateX(Math.PI / 2);
      const lid = new THREE.Mesh(lidG, new THREE.MeshStandardMaterial({ color: new THREE.Color(`rgb(${e.lid[0]},${e.lid[1]},${e.lid[2]})`), roughness: 0.6 })); lid.rotation.x = -1.5; G.add(lid);
      const car = new THREE.Mesh(new THREE.SphereGeometry(0.0028, 10, 8), new THREE.MeshStandardMaterial({ color: '#c98a80', roughness: 0.4 })); car.position.set(...e.caruncle); car.scale.set(0.95, 1.1, 1); inHead.add(car);
      eyes.push({ eye, lid, side: sd === 'L' ? -1 : 1 }); tris += 36 * 28 * 2 + 24 * 12 * 2;
    }
  }
  $('p3-wait').remove();

  /* ---------- walking round her ---------- */
  let az = 0.35, el = 0.06, dist = 3.3, wantDist = 3.3;
  const ptrs = new Map(); let moved = 0, pinch0 = 0, lastTouch = performance.now();
  const lookY = () => { const k = Math.min(1, Math.max(0, (dist - 0.8) / 2.2)), s = k * k * (3 - 2 * k); return 1.585 + (0.98 - 1.585) * s; };
  function place() { const y = lookY(); camera.position.set(Math.sin(az) * Math.cos(el) * dist, y + Math.sin(el) * dist, Math.cos(az) * Math.cos(el) * dist); camera.lookAt(0, y, 0); }
  const touch = () => { lastTouch = performance.now(); wake(); };
  stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; if (ptrs.size === 2) pinch0 = spread(); touch(); });
  stage.addEventListener('pointermove', e => { const a = ptrs.get(e.pointerId); if (!a) return; const dx = e.clientX - a[0], dy = e.clientY - a[1]; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 2) { const s = spread(); if (pinch0) zoom(pinch0 / s); pinch0 = s; return; }
    moved += Math.abs(dx) + Math.abs(dy); az -= dx * 0.006; el = Math.min(0.9, Math.max(-0.25, el + dy * 0.004)); touch(); req(); });
  const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch0 = 0; if (moved < 8 && !ptrs.size) tap(e.clientX, e.clientY); };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', e => ptrs.delete(e.pointerId));
  stage.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.1 : 0.91); touch(); }, { passive: false });
  addEventListener('keydown', e => { const k = { ArrowLeft: [0.12, 1], ArrowRight: [-0.12, 1], ArrowUp: [0, 0.9], ArrowDown: [0, 1.11] }[e.key]; if (!k) return; e.preventDefault(); az += k[0]; zoom(k[1]); touch(); });
  function spread() { const v = [...ptrs.values()]; return Math.hypot(v[0][0] - v[1][0], v[0][1] - v[1][1]) || 1; }
  function zoom(f) { wantDist = dist = Math.min(4.6, Math.max(0.42, dist * f)); views(); req(); }
  function views() { $('p3-face').setAttribute('aria-pressed', dist < 1.1); $('p3-all').setAttribute('aria-pressed', dist > 2.6); }
  $('p3-face').onclick = () => { wantDist = 0.78; el = 0.02; touch(); }; $('p3-all').onclick = () => { wantDist = 3.3; el = 0.06; touch(); };
  addEventListener('resize', () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); req(); });
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  const LINES = ['There you are. Walk round, if you must. I’d do the same.', 'Yes, they move. They’re eyes. Yours do it too.', 'I’m told this is what I look like from behind. I had no idea. Nobody does.',
    ...(dressed ? [] : ['Don’t tug the sheet. What’s under it is between me and my dressmaker.']), 'I blink because I choose to. Remember that.', 'Closer, if you like. I’ve nothing to hide above the collar.'];
  let lastLine = -1;
  function tap(x, y) { ndc.set(x / innerWidth * 2 - 1, -(y / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera); if (!ray.intersectObjects(tappable, false).length) return;
    let i; do { i = Math.floor(Math.random() * LINES.length); } while (i === lastLine); lastLine = i; say(LINES[i]); blinkAt = 0; }
  let sayT = 0; function say(s) { const el_ = $('p3-say'); el_.textContent = s; el_.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => el_.classList.remove('on'), 4600); }

  /* ---------- what she does: turns to you, looks at you, blinks, breathes; then rests ---------- */
  const REST_MS = 120000;
  let awake = !calm, raf = 0, last = 0, clock = 0, headYaw = 0, headPitch = 0, eyeYaw = 0, eyePitch = 0, blinkAt = 1.5, blink = 0, dart = [0, 0], dartAt = 2.5, dartFor = 0, shut = 0, frames = 0, fpsT = 0, fps = 0;
  function wake() { if (calm || lost) return; if (!awake) { awake = true; last = 0; } if (!raf) raf = requestAnimationFrame(frame); }
  function req() { if (!raf && !lost) raf = requestAnimationFrame(frame); }
  const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), ease = (dt, rate) => 1 - Math.exp(-dt * rate);
  function frame(t) {
    raf = 0; const dt = last ? Math.min(0.08, (t - last) / 1000) : 0.016; last = t; clock += dt;
    const resting = !calm && performance.now() - lastTouch > REST_MS;
    if (Math.abs(wantDist - dist) > 0.004) { dist += (wantDist - dist) * ease(dt, 5); views(); }
    place();
    if (!calm) {
      // where you are, from where she stands: she turns her head most of the way and her eyes do the rest
      const to = wrap(az), up_ = Math.atan2(camera.position.y - 1.585, Math.hypot(camera.position.x, camera.position.z));
      const behind = Math.abs(to) > 2.2, wantYaw = resting ? 0 : behind ? Math.sign(to) * 0.5 : Math.max(-0.62, Math.min(0.62, to * 0.72)), wantPitch = resting ? 0.05 : Math.max(-0.12, Math.min(0.18, -up_ * 0.4));
      headYaw += (wantYaw - headYaw) * ease(dt, 2.4); headPitch += (wantPitch - headPitch) * ease(dt, 2.4);
      dartAt -= dt; if (dartAt < 0) { if (dartFor > 0) { dart = [0, 0]; dartFor = 0; dartAt = 1.8 + Math.random() * 3.5; } else { dart = [(Math.random() - 0.5) * 0.3, (Math.random() - 0.5) * 0.12]; dartFor = 1; dartAt = 0.25 + Math.random() * 0.6; } }
      const ey = behind || resting ? 0 : Math.max(-0.4, Math.min(0.4, to - headYaw)) + dart[0], ep = resting ? 0.1 : Math.max(-0.22, Math.min(0.2, -up_ - headPitch)) + dart[1];
      eyeYaw += (ey - eyeYaw) * ease(dt, 14); eyePitch += (ep - eyePitch) * ease(dt, 14);
      const breath = Math.sin(clock * 1.5);
      headG.rotation.set(headPitch + breath * 0.006, headYaw, Math.sin(clock * 0.37) * 0.012, 'YXZ'); headG.position.y = pivot.y + breath * 0.0022;
      body.scale.set(1 + breath * 0.004, 1 + breath * 0.0016, 1 + breath * 0.007);
      blinkAt -= dt; if (blinkAt < 0) { blink = 0.0001; blinkAt = 2.2 + Math.random() * 4.2; if (Math.random() < 0.15) blinkAt = 0.35; }
      if (blink > 0 && !window.__p3hold) { blink += dt; if (blink > 0.26) blink = 0; }
      const down = blink > 0 ? (blink < 0.07 ? blink / 0.07 : blink < 0.11 ? 1 : 1 - (blink - 0.11) / 0.15) : 0;
      shut += ((resting ? 1 : 0) - shut) * ease(dt, 1.6);
      const lidAt = Math.max(down, shut);
      for (const e of eyes) { e.eye.rotation.set(eyePitch, eyeYaw + (behind || resting ? 0 : e.side * Math.min(0.06, 0.0125 / Math.max(0.3, dist))), 0, 'YXZ'); e.lid.rotation.x = -1.5 + 1.5 * lidAt - (1 - lidAt) * eyePitch * 0.5; }
      if (resting && shut > 0.985 && Math.abs(headYaw) < 0.01) awake = false;     // asleep: stop drawing until somebody touches the page
    }
    renderer.render(scene, camera);
    frames++; if (t - fpsT > 1000) { fps = Math.round(frames * 1000 / (t - fpsT)); frames = 0; fpsT = t; if (numbers) $('p3-num').textContent = `${strandsDrawn} strands (${Math.round(share * 100)}% of the sweep)\n${Math.round(tris / 1000)} thousand triangles\n${fps} frames a second${awake ? '' : ' (resting)'}`; }
    if (awake && !document.hidden && !lost) raf = requestAnimationFrame(frame);
  }
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { last = 0; wake(); } });
  let numbers = q.has('numbers'); const nb = $('p3-nb'); const showN = () => { $('p3-num').classList.toggle('on', numbers); nb.setAttribute('aria-pressed', numbers); if (numbers) $('p3-num').textContent = `${strandsDrawn} strands\n${Math.round(tris / 1000)} thousand triangles`; }; showN();
  nb.onclick = () => { numbers = !numbers; showN(); touch(); };
  place(); views(); req(); if (!calm) wake();
  setTimeout(() => say('There you are. Walk round, if you must.'), 900);
  window.__p3 = { blink: () => { blink = 0.08; blinkAt = 9; lastTouch = performance.now(); wake(); }, hold: v => { blink = v ? 0.09 : 0; }, set: (a, e, d) => { az = a; el = e; wantDist = dist = d; lastTouch = performance.now(); wake(); req(); }, rest: () => { lastTouch = -1e9; wake(); }, state: () => ({ awake, shut, headYaw, fps, tris, strandsDrawn, dressed: !!dressed }), gown: () => she.userData.gown, bones: () => { const b = {}; if (she.userData.gown) she.userData.gown.traverse(o => { if (o.isBone) b[o.name] = o; }); return b; }, draw: () => req() };
}

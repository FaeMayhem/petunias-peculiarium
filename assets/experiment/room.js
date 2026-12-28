/* The front parlor (26 Dec 2026; it was the experiment room from 11 Dec): the visiting parlor, in real-time 3D. Marie: it
   keeps on as a room for trying things in (the fire here is drawn live).
   Was: the experiment room, Petunia's test bench for real-time 3D.
   three.js r170, kept in this folder so older iPads don't need import maps.
   Renders only when something changes, like the walk-in. */
import * as THREE from './three.module.min.js';
import { GLTFLoader } from './GLTFLoader.js';
import { OutlineEffect } from './OutlineEffect.js';
import { furnish } from './lush.js?v=12';

const $ = id => document.getElementById(id);
// Open to anyone who wanders in (Marie, 11 Dec). Testers and Petunia also get the test bench and a note to Marie.
let curator = false, tester = false;
try {
  curator = localStorage.getItem('pec-curator') === '1';
  const info = JSON.parse(localStorage.getItem('pec-member-info') || 'null');
  tester = !!(info && info.tester) || localStorage.getItem('pec-member-backstage') === '1';
} catch (e) {}
const from = /[?&]from=private/.test(location.search) && curator ? 'private' : /[?&]from=wing/.test(location.search) ? 'wing' : 'hall';   // its door is in the front hall now (26 Dec)
const backTo = 'index.html?room=' + from;
// if anything goes wrong, say so on screen (with the error, for Marie's screenshots) instead of hanging on "Lighting the lamps" (12 Dec)
function card(msg, detail) {
  if (document.querySelector('.lost')) return;
  const w = $('wait'); if (w) w.remove();
  const d = document.createElement('div'); d.className = 'lost';
  d.style.cssText = 'position:fixed;inset:0;z-index:20;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:24px;background:#120d10;color:#eadfc8;text-align:center;font:italic 18px/1.4 "IM Fell English",Georgia,serif';
  d.innerHTML = '<p style="margin:0;max-width:22rem"></p><span style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center"><button type="button" data-a="again">Light them again</button><button type="button" data-a="pics">See it as pictures</button><a class="btn" href="' + backTo + '">&larr; Back</a></span>' +
    (detail ? '<p style="margin:0;max-width:22rem;font:12px/1.4 monospace;opacity:.6;word-break:break-word"></p>' : '');
  d.querySelector('p').textContent = msg; if (detail) d.querySelectorAll('p')[1].textContent = detail;
  d.querySelector('[data-a=again]').onclick = () => location.reload();
  d.querySelector('[data-a=pics]').onclick = () => { $('pics').classList.add('on'); $('pics').style.zIndex = 30; };
  document.body.appendChild(d);
}
addEventListener('error', e => { if ($('wait')) card('Something in the room has jammed. Send Marie a picture of this, would you?', String(e.message || e.error || e).slice(0, 200)); });
addEventListener('unhandledrejection', e => { if ($('wait')) card('Something in the room has jammed. Send Marie a picture of this, would you?', String(e.reason && e.reason.message || e.reason).slice(0, 200)); });
try { main(); } catch (e) {
  try { localStorage.setItem('pec-exp-detail', '1'); } catch (er) {}
  card(/WebGL|context/i.test(String(e && e.message)) ? 'The lamps won’t light on this phone just now. Close the browser completely, open it again, and try once more.' : 'Something in the room has jammed. Send Marie a picture of this, would you?', String(e && e.message || e).slice(0, 200));
}

function main() {
  const RX = 2.2, RZ = 2.2, H = 3.1;
  const view = $('view');
  // THE DETAIL DIAL (Marie, 12 Dec: "keep pushing levels of refinement until I find the breakpoint that phones can't handle").
  // 1 lightest ... 5 lavish. Remembered on the device. If the room drops out, the next visit comes back one level lower.
  const small = matchMedia('(pointer: coarse)').matches;
  let detail = small ? (navigator.deviceMemory && navigator.deviceMemory <= 4 ? 2 : 3) : 4;
  try { const v = +localStorage.getItem('pec-exp-detail'); if (v >= 1 && v <= 5) detail = v; else if (localStorage.getItem('pec-exp-lite') === '1') detail = 2; } catch (e) {}
  const q = new URLSearchParams(location.search); if (q.get('lite') === '1') detail = 1; if (+q.get('detail') >= 1 && +q.get('detail') <= 5) detail = +q.get('detail');
  const LV = [null,
    { px: 1, shadow: 0, soft: false, ink: false, tex: 1, seg: 0.6, relief: 0, aniso: 1 },
    { px: 1, shadow: 512, soft: false, ink: true, tex: 1, seg: 1, relief: 0, aniso: 2 },
    { px: 1.25, shadow: 1024, soft: false, ink: true, tex: 2, seg: 1.3, relief: 0, aniso: 4 },
    { px: 1.5, shadow: 1024, soft: true, ink: true, tex: 3, seg: 1.7, relief: 1, aniso: 8 },
    { px: 2, shadow: 2048, soft: true, ink: true, tex: 4, seg: 2.2, relief: 2, aniso: 16 }][detail];
  const lite = detail === 1;
  const renderer = new THREE.WebGLRenderer({ antialias: detail > 1, powerPreference: 'low-power' });
  let sharp = LV.px;
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, sharp));
  renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = LV.shadow > 0;
  renderer.domElement.addEventListener('webglcontextlost', e => {
    e.preventDefault(); const lower = Math.max(1, detail - 1); try { localStorage.setItem('pec-exp-detail', String(lower)); } catch (er) {}
    card('The lamps have gone out at detail ' + detail + '. Too many cushions for one parlor, I expect. It will come back at detail ' + lower + '.');
  });
  renderer.shadowMap.type = LV.soft ? THREE.PCFSoftShadowMap : THREE.PCFShadowMap;
  view.appendChild(renderer.domElement);
  const ink = new OutlineEffect(renderer, { defaultThickness: 0.0035, defaultColor: [0.05, 0.015, 0.035], defaultAlpha: 1 });
  let useInk = LV.ink;

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#120d10');
  const camera = new THREE.PerspectiveCamera(62, innerWidth / innerHeight, 0.05, 30);

  /* ---------- toon materials ---------- */
  // shading ramp: four bands with soft edges between them, so curves roll instead of breaking into stripes (12 Dec)
  const steps = new Uint8Array(32);
  for (let i = 0; i < 32; i++) { const x = i / 31, band = [62, 112, 170, 228, 255], f = x * 3.999, b = Math.floor(f), t = f - b, e = Math.min(1, Math.max(0, (t - 0.72) / 0.28));
    steps[i] = Math.round(band[b] + (band[b + 1] - band[b]) * e * e * (3 - 2 * e)); }
  const grad = new THREE.DataTexture(steps, 32, 1, THREE.RedFormat);
  grad.minFilter = grad.magFilter = THREE.LinearFilter; grad.needsUpdate = true;
  const toon = (color, extra = {}) => new THREE.MeshToonMaterial({ color, gradientMap: grad, ...extra });
  const noInk = m => { m.userData.outlineParameters = { visible: false }; return m; };

  function canvasTex(w, h, draw, rx = 1, ry = 1) {
    const k = LV.tex, c = document.createElement('canvas'); c.width = w * k; c.height = h * k;
    const g = c.getContext('2d'); g.scale(k, k); g.imageSmoothingQuality = 'high'; draw(g, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = Math.min(LV.aniso, renderer.capabilities.getMaxAnisotropy());
    return t;
  }
  const paper = canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#3d2434'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#4b2d40'; for (let x = 0; x < w; x += 64) g.fillRect(x + 28, 0, 8, h);
    g.fillStyle = '#5c3b4e';
    [[32, 64], [96, 192], [160, 64], [224, 192]].forEach(([x, y]) => {   // small moths in the stripe gaps
      g.beginPath(); g.ellipse(x - 9, y - 3, 10, 6, -0.5, 0, 7); g.ellipse(x + 9, y - 3, 10, 6, 0.5, 0, 7); g.fill();
      g.beginPath(); g.ellipse(x - 6, y + 6, 6, 4, 0.6, 0, 7); g.ellipse(x + 6, y + 6, 6, 4, -0.6, 0, 7); g.fill();
      g.fillStyle = '#2e1a26'; g.fillRect(x - 1.5, y - 7, 3, 16);
      g.strokeStyle = '#2e1a26'; g.lineWidth = 1; g.beginPath(); g.moveTo(x - 1, y - 7); g.lineTo(x - 5, y - 13); g.moveTo(x + 1, y - 7); g.lineTo(x + 5, y - 13); g.stroke();
      g.fillStyle = '#5c3b4e';
    });
  }, 6, 2.2);
  const planks = canvasTex(512, 512, (g, w, h) => {
    for (let i = 0; i < 8; i++) {
      g.fillStyle = ['#4a2c1c', '#52321f', '#47291a', '#56351f'][i % 4]; g.fillRect(0, i * 64, w, 64);
      g.fillStyle = '#2a170e'; g.fillRect(0, i * 64, w, 3);
      g.fillRect(((i * 197) % 440) + 30, i * 64, 3, 64);
      g.fillStyle = '#ffffff0d'; for (let k = 0; k < 6; k++) g.fillRect(0, i * 64 + 10 + k * 9, w, 1);
    }
  }, 3, 3);
  const rugTex = canvasTex(512, 320, (g, w, h) => {
    g.fillStyle = '#5a1a28'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#c0913c'; g.lineWidth = 8; g.strokeRect(18, 18, w - 36, h - 36);
    g.strokeStyle = '#2a0e16'; g.lineWidth = 14; g.strokeRect(40, 40, w - 80, h - 80);
    g.fillStyle = '#7a2a3a';
    for (let x = 80; x < w - 60; x += 64) for (let y = 80; y < h - 60; y += 64) { g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillRect(-12, -12, 24, 24); g.restore(); }
  });
  const skyTex = canvasTex(256, 360, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#0b1030'); gr.addColorStop(1, '#2a2a4a');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = '#fff'; for (let i = 0; i < 60; i++) { const s = Math.random() < .15 ? 2 : 1; g.fillRect(Math.random() * w, Math.random() * h * .7, s, s); }
    g.fillStyle = '#f4ecd0'; g.beginPath(); g.arc(178, 74, 22, 0, 7); g.fill();
    g.fillStyle = '#0d1232'; g.beginPath(); g.arc(188, 68, 20, 0, 7); g.fill();
    g.fillStyle = '#101018';   // rooftops and a steeple
    g.beginPath(); g.moveTo(0, h); g.lineTo(0, 290); g.lineTo(50, 290); g.lineTo(50, 270); g.lineTo(110, 270); g.lineTo(130, 200); g.lineTo(150, 270); g.lineTo(200, 270); g.lineTo(200, 300); g.lineTo(w, 300); g.lineTo(w, h); g.fill();
  });

  const M = {
    paper: noInk(toon('#ffffff', { map: paper })), floor: noInk(toon('#ffffff', { map: planks })), ceil: noInk(toon('#d8cbb0')),
    wain: toon('#2f1b13'), wood: toon('#3a2117'), woodL: toon('#5a3424'), iron: toon('#2a2a30'), brass: toon('#a87c34'),
    porcelain: toon('#efe9dc'), cloth: toon('#6a4a30'), curtain: toon('#5a1824'), plaster: toon('#e6dccb'),
    rug: noInk(toon('#ffffff', { map: rugTex })), sky: noInk(new THREE.MeshBasicMaterial({ map: skyTex })),
    shade: toon('#e0b070', { emissive: new THREE.Color('#ffb050'), emissiveIntensity: 0.8 }),
    bulb: toon('#fff2c0', { emissive: new THREE.Color('#ffe2a0'), emissiveIntensity: 1 }),
    transom: noInk(new THREE.MeshBasicMaterial({ color: '#6a5030' }))
  };

  const tappable = [];
  function add(geo, mat, x, y, z, opts = {}) {
    const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z);
    if (opts.rot) m.rotation.set(...opts.rot);
    m.castShadow = opts.cast !== false; m.receiveShadow = true;
    (opts.parent || scene).add(m);
    if (opts.tap) { m.userData.tap = opts.tap; tappable.push(m); }
    return m;
  }
  const B = (x, y, z) => new THREE.BoxGeometry(x, y, z);
  const C = (rt, rb, h, s = 16) => new THREE.CylinderGeometry(rt, rb, h, s);

  /* ---------- the shell: walls, wainscot, floor, ceiling ---------- */
  const wallGeo = new THREE.PlaneGeometry(RX * 2, H);
  [[0, -RZ, 0], [0, RZ, Math.PI], [-RX, 0, Math.PI / 2], [RX, 0, -Math.PI / 2]].forEach(([x, z, r]) => {
    const w = add(wallGeo, M.paper, x, H / 2, z, { rot: [0, r, 0], cast: false });
  });
  add(new THREE.PlaneGeometry(RX * 2, RZ * 2), M.floor, 0, 0, 0, { rot: [-Math.PI / 2, 0, 0], cast: false });
  add(new THREE.PlaneGeometry(RX * 2, RZ * 2), M.ceil, 0, H, 0, { rot: [Math.PI / 2, 0, 0], cast: false });
  function wainscot(x0, x1, along, fixed, side) {   // a run of panelling, chair rail and skirting along one wall
    const len = x1 - x0, mid = (x0 + x1) / 2;
    const pos = (u, y, d) => along === 'x' ? [u, y, fixed + side * d] : [fixed + side * d, y, u];
    const dims = (l, h, d) => along === 'x' ? B(l, h, d) : B(d, h, l);
    add(dims(len, 0.95, 0.03), M.wain, ...pos(mid, 0.475, 0.015));
    add(dims(len, 0.06, 0.07), M.wood, ...pos(mid, 0.96, 0.035));
    add(dims(len, 0.16, 0.05), M.wood, ...pos(mid, 0.08, 0.025));
    add(dims(len, 0.05, 0.05), M.wood, ...pos(mid, H - 0.42, 0.025));   // picture rail
    for (let u = x0 + 0.1; u + 0.5 <= x1 - 0.05; u += 0.62) add(dims(0.5, 0.55, 0.012), M.woodL, ...pos(u + 0.25, 0.52, 0.036));
  }
  wainscot(-RX, RX, 'x', -RZ, 1);
  wainscot(-RX, -0.62, 'x', RZ, -1); wainscot(0.62, RX, 'x', RZ, -1);
  wainscot(-RZ, -0.55, 'z', -RX, 1); wainscot(0.95, RZ, 'z', -RX, 1);
  wainscot(-RZ, 0.1, 'z', RX, -1); wainscot(1.25, RZ, 'z', RX, -1);
  wainscot(-0.55, 0.95, 'z', -RX, 1);   // under the window (rail sits below the sill)

  /* ---------- the rug before the hearth ---------- */
  add(new THREE.PlaneGeometry(2.4, 1.5), M.rug, 0, 0.004, -0.2, { rot: [-Math.PI / 2, 0, Math.PI / 2], cast: false });

  /* ---------- a painting over the bed, hung from the picture rail ---------- */
  new THREE.TextureLoader().load('assets/house/paintings/nightmare.png', t => {
    t.colorSpace = THREE.SRGBColorSpace;
    const pz = -RZ + 0.035, py = 2.02, pw = 0.62, ph = 0.51, px = -1.5;
    add(new THREE.PlaneGeometry(pw, ph), noInk(new THREE.MeshLambertMaterial({ map: t })), px, py, pz + 0.012, { cast: false,
      tap: () => say(pick(['The Nightmare. Fuseli, 1781. Callers ask why it hangs in the parlor. It keeps the visits short.', 'The little fellow on her chest is an incubus. He came with the frame.'])) });
    [[0, py + ph / 2 + 0.04, pw + 0.16, 0.08], [0, py - ph / 2 - 0.04, pw + 0.16, 0.08], [-pw / 2 - 0.04, py, 0.08, ph], [pw / 2 + 0.04, py, 0.08, ph]]
      .forEach(([x, y, w, h]) => add(B(w, h, 0.05), M.brass, px + x, y, pz));
    [-1, 1].forEach(sd => wire(new THREE.Vector3(px + sd * 0.2, py + ph / 2 + 0.08, pz + 0.005), new THREE.Vector3(px + sd * 0.05, H - 0.42, pz + 0.01)));
    mirrorDirty = true;
    req();
  });

  /* ---------- the window, with Boston asleep outside ---------- */
  const wx = -RX + 0.01;
  add(new THREE.PlaneGeometry(1.0, 1.45), M.sky, wx + 0.005, 1.75, 0.2, { rot: [0, Math.PI / 2, 0], cast: false,
    tap: () => say(pick(['Boston, asleep. Mostly.', 'The steeple clock is four minutes fast. It has been since 1871.'])) });
  [[0, 2.5, 1.12, 0.08], [0, 1.0, 1.12, 0.1], [0, 1.75, 0.04, 1.45]].forEach(([dz, y, l, h]) => add(B(0.08, h, l), M.wood, wx + 0.03, y, 0.2 + dz));
  [-0.53, 0.53].forEach(dz => add(B(0.08, 1.6, 0.07), M.wood, wx + 0.03, 1.75, 0.2 + dz));
  add(B(0.06, 0.03, 1.0), M.wood, wx + 0.03, 1.75, 0.2);
  add(B(0.16, 0.04, 1.25), M.wood, wx + 0.08, 0.99, 0.2);   // sill
  [-0.78, 0.78].forEach(dz => add(B(0.1, 2.3, 0.42), M.curtain, wx + 0.1, 1.55, 0.2 + dz, { tap: () => say('Velvet. Moth-eaten on the inside, where nobody looks.') }));
  add(B(0.14, 0.22, 2.1), M.wood, wx + 0.1, 2.78, 0.2);    // pelmet

  /* ---------- the door, with a transom over it ---------- */
  const dz = RZ - 0.02;
  add(B(0.95, 2.1, 0.05), M.wood, 0, 1.05, dz, { tap: () => { say(from === 'private' ? 'Back to my rooms.' : from === 'wing' ? 'Back down the corridor.' : 'Back to the hall.'); setTimeout(() => { location.href = backTo; }, 900); } });
  [[-0.2, 1.55], [0.2, 1.55], [-0.2, 0.55], [0.2, 0.55]].forEach(([x, y]) => add(B(0.32, 0.72, 0.02), M.woodL, x, y, dz - 0.035));
  add(new THREE.SphereGeometry(0.035, 12, 8), M.brass, 0.38, 1.0, dz - 0.07);
  [[-0.53, 1.25, 0.1, 2.5], [0.53, 1.25, 0.1, 2.5], [0, 2.52, 1.16, 0.08], [0, 2.12, 1.16, 0.06]].forEach(([x, y, w, h]) => add(B(w, h, 0.07), M.wood, x, y, dz - 0.03));
  add(new THREE.PlaneGeometry(0.95, 0.32), M.transom, 0, 2.32, dz - 0.005, { rot: [0, Math.PI, 0], cast: false,
    tap: () => say('The transom. Open in summer, so the heat can get out. Shut in winter, so the cat can’t get in.') });
  add(B(0.02, 0.32, 0.02), M.wood, 0, 2.32, dz - 0.02);
  const plate = canvasTex(256, 64, (g, w, h) => {
    g.fillStyle = '#c0913c'; g.fillRect(0, 0, w, h); g.strokeStyle = '#6a4a1a'; g.lineWidth = 6; g.strokeRect(4, 4, w - 8, h - 8);
    g.fillStyle = '#2a1608'; g.font = '28px "IM Fell English", Georgia, serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('FRONT PARLOR', w / 2, h / 2 + 2);
  });
  add(B(0.36, 0.09, 0.01), toon('#ffffff', { map: plate }), 0, 1.72, dz - 0.07, { rot: [0, Math.PI, 0] });

  /* ---------- steam radiator, from the furnace in the cellar ---------- */
  const rad = new THREE.Group(); rad.position.set(RX - 0.2, 0, 0.65); scene.add(rad);
  for (let i = 0; i < 13; i++) {
    add(B(0.16, 0.62, 0.045), M.iron, 0, 0.47, -0.36 + i * 0.06, { parent: rad });
    add(new THREE.SphereGeometry(0.025, 8, 6), M.iron, 0, 0.79, -0.36 + i * 0.06, { parent: rad, cast: false });
  }
  add(B(0.12, 0.05, 0.82), M.iron, 0, 0.2, 0, { parent: rad });
  [-0.38, 0.38].forEach(z => add(B(0.14, 0.16, 0.05), M.iron, 0, 0.1, z, { parent: rad }));
  add(C(0.022, 0.022, 0.25), M.iron, 0, 0.12, 0.47, { parent: rad });
  add(new THREE.TorusGeometry(0.045, 0.01, 6, 16), M.brass, 0, 0.27, 0.47, { parent: rad, rot: [Math.PI / 2, 0, 0] });
  add(B(0.2, 0.7, 0.9), noInk(new THREE.MeshBasicMaterial({ visible: false })), 0, 0.45, 0, { parent: rad, cast: false,
    tap: () => { knock(); say(pick(['Steam, up from the furnace in the cellar. It knocks at night. That’s the pipes. Mostly.', 'Warm as toast. Don’t put your gloves on it; they come off smelling of Atticus.'])); } });

  /* ---------- the light switch beside the gas tap, and the wiring ---------- */
  const sw = new THREE.Group(); sw.position.set(RX - 0.012, 1.35, 1.5); scene.add(sw);
  add(B(0.012, 0.15, 0.09), M.brass, 0, 0, 0, { parent: sw, cast: false });
  add(C(0.012, 0.012, 0.02, 10), M.porcelain, -0.012, 0.03, 0, { parent: sw, rot: [0, 0, Math.PI / 2], cast: false });
  add(C(0.012, 0.012, 0.02, 10), M.iron, -0.012, -0.03, 0, { parent: sw, rot: [0, 0, Math.PI / 2], cast: false });
  add(B(0.06, 0.2, 0.14), noInk(new THREE.MeshBasicMaterial({ visible: false })), -0.03, 0, 0, { parent: sw, cast: false,
    tap: () => { click(); setCeiling(!ceilingOn); if (!ceilingOn) say('Push-button switch. Top for on, bottom for off. I keep the gas tap beside it, in case electricity turns out to be a fad.'); } });
  const gas = new THREE.Group(); gas.position.set(RX - 0.01, 1.35, 1.72); scene.add(gas);
  add(C(0.012, 0.012, 0.09, 10), M.brass, -0.045, 0, 0, { parent: gas, rot: [0, 0, Math.PI / 2] });
  add(B(0.012, 0.07, 0.012), M.brass, -0.08, 0.02, 0, { parent: gas, rot: [0, 0, 0.6] });
  add(B(0.1, 0.12, 0.1), noInk(new THREE.MeshBasicMaterial({ visible: false })), -0.05, 0, 0, { parent: gas, cast: false,
    tap: () => say('The old gas tap. Turned off at the meter. I think.') });
  // cloth-covered wire on porcelain knobs: up the wall from the switch, across the ceiling to the gasolier
  function wire(a, b) { const v = new THREE.Vector3().subVectors(b, a), m = add(C(0.006, 0.006, v.length(), 6), M.cloth, 0, 0, 0, { cast: false });
    m.position.copy(a).addScaledVector(v, 0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.clone().normalize()); }
  const p0 = new THREE.Vector3(RX - 0.03, 1.43, 1.5), p1 = new THREE.Vector3(RX - 0.03, H - 0.03, 1.5), p2 = new THREE.Vector3(0, H - 0.03, 1.5), p3 = new THREE.Vector3(0, H - 0.03, 0.15);
  wire(p0, p1); wire(p1, p2); wire(p2, p3);
  [[p0, p1, 4], [p1, p2, 4], [p2, p3, 3]].forEach(([a, b, n]) => { for (let i = 1; i < n; i++) { const p = a.clone().lerp(b, i / n);
    add(C(0.018, 0.018, 0.03, 10), M.porcelain, p.x, p.y, p.z, { cast: false, rot: a.y === b.y ? [0, 0, 0] : [0, 0, Math.PI / 2] }); } });

  /* ---------- the gasolier, converted to electric bulbs ---------- */
  const gz = 0.15, gy = H - 0.9;
  add(C(0.22, 0.24, 0.04, 24), M.plaster, 0, H - 0.02, gz, { cast: false });
  add(C(0.012, 0.012, 0.75, 8), M.brass, 0, H - 0.4, gz, { cast: false });
  add(new THREE.SphereGeometry(0.06, 14, 10), M.brass, 0, gy, gz, { cast: false });
  const bulbs = [];
  for (let i = 0; i < 3; i++) {
    const a = i * Math.PI * 2 / 3, x = Math.cos(a) * 0.28, z = gz + Math.sin(a) * 0.28;
    const arm = add(C(0.01, 0.01, 0.28, 6), M.brass, x / 2, gy, z - (z - gz) / 2, { cast: false });
    arm.rotation.set(0, -a, Math.PI / 2);
    add(C(0.014, 0.014, 0.1, 6), M.brass, x, gy + 0.05, z, { cast: false });
    add(C(0.06, 0.03, 0.09, 12, 1), toon('#f0e4c8', { transparent: true, opacity: 0.85 }), x, gy + 0.15, z, { cast: false });
    bulbs.push(add(new THREE.SphereGeometry(0.026, 10, 8), M.bulb, x, gy + 0.12, z, { cast: false, tap: () => { click(); setCeiling(!ceilingOn); } }));
  }
  const ceilingLight = new THREE.SpotLight('#ffe0b0', 14, 7, 1.15, 0.6, 1.2);
  ceilingLight.position.set(0, gy + 0.05, gz); ceilingLight.target.position.set(0, 0, -0.4);
  ceilingLight.castShadow = LV.shadow > 0; ceilingLight.shadow.mapSize.set(LV.shadow || 512, LV.shadow || 512); if (LV.soft) ceilingLight.shadow.radius = 3; ceilingLight.shadow.bias = -0.0015; ceilingLight.shadow.camera.near = 0.3;
  scene.add(ceilingLight, ceilingLight.target);
  let ceilingOn = true;
  function setCeiling(on) {
    ceilingOn = on; ceilingLight.visible = on;
    M.bulb.emissiveIntensity = on ? 1 : 0; M.bulb.color.set(on ? '#fff2c0' : '#8a8070'); mirrorDirty = true; req();
  }

  /* ---------- the lamp table by the settee (it was the nightstand), lamp, potions ---------- */
  const Lamp = { x: 1.32, z: 0.2 };
  const ns = new THREE.Group(); ns.position.set(Lamp.x, 0, Lamp.z); scene.add(ns);
  add(B(0.46, 0.62, 0.4), M.wood, 0, 0.31, 0, { parent: ns });
  add(B(0.5, 0.03, 0.44), M.woodL, 0, 0.635, 0, { parent: ns });
  add(B(0.36, 0.14, 0.01), M.woodL, 0, 0.48, 0.205, { parent: ns });
  add(new THREE.SphereGeometry(0.015, 8, 6), M.brass, 0, 0.48, 0.215, { parent: ns });
  add(C(0.07, 0.09, 0.03, 16), M.brass, -0.08, 0.665, -0.04, { parent: ns });
  add(C(0.015, 0.015, 0.3, 8), M.brass, -0.08, 0.82, -0.04, { parent: ns });
  const shade = add(C(0.08, 0.17, 0.18, 20, 1), M.shade, -0.08, 0.98, -0.04, { parent: ns, tap: () => { click(); setLamp(!lampOn); } });
  shade.material.side = THREE.DoubleSide;
  const lamp = new THREE.PointLight('#ffb862', 2.2, 4.5, 1.2);
  lamp.position.set(Lamp.x - 0.08, 0.95, Lamp.z - 0.04); scene.add(lamp);
  let lampOn = true;
  function setLamp(on) { lampOn = on; lamp.visible = on; M.shade.emissiveIntensity = on ? 0.8 : 0; mirrorDirty = true; req(); }
  [['#3aa05a', 0.1, 0.11], ['#4060c0', 0.16, 0.0], ['#b02838', 0.04, -0.12]].forEach(([c, x, z], i) => {
    const mat = toon(c, { emissive: new THREE.Color(c), emissiveIntensity: 0.45 });
    add(C(0.022, 0.026, 0.09 + i * 0.02, 12), mat, x, 0.69 + i * 0.01, z, { parent: ns });
    add(new THREE.SphereGeometry(0.014, 8, 6), M.wood, x, 0.745 + i * 0.02, z, { parent: ns, cast: false });
  });
  add(B(0.3, 0.25, 0.3), noInk(new THREE.MeshBasicMaterial({ visible: false })), 0.1, 0.75, 0, { parent: ns, cast: false,
    tap: () => say(pick(['Even in the parlor. Especially in the parlor.', 'Green to wake, blue to sleep, red for the days I can’t decide.', 'Don’t uncork the green one. It remembers being opened.'])) });

  /* ---------- light: moonlight through the window, and a little ambient ---------- */
  scene.add(new THREE.AmbientLight('#8a88b8', 0.8));
  const hallGlow = new THREE.PointLight('#ffc080', 0.9, 3.2, 1.5); hallGlow.position.set(0, 2.2, RZ - 0.4); scene.add(hallGlow);   // the hall lamp, through the transom
  const moon = new THREE.DirectionalLight('#9aa8e0', 0.6); moon.position.set(-3, 2.6, 0.4); scene.add(moon);

  /* ---------- what moves: the fire (20 frames a second, only while the page is in view and someone has been here lately) ---------- */
  const ticks = [], mirrors = [], frames = []; let mirrorDirty = false, lastTouch = performance.now(), fireGoing = true, tickTimer = 0, lastTick = 0;
  const IDLE_MS = 180000;   // (Marie: nothing left running when nobody's there) three minutes untouched and the fire banks itself
  function tickLoop() {
    clearInterval(tickTimer);
    tickTimer = setInterval(() => {
      if (document.hidden || !fireGoing) return;
      const now = performance.now(), dt = Math.min(0.1, (now - (lastTick || now)) / 1000); lastTick = now;
      if (now - lastTouch > IDLE_MS) { if (bank) bank(); return; }
      let any = false; ticks.forEach(f => { if (f(dt) !== false) any = true; }); if (any) req();
    }, 50);
  }
  let bank = null, relight = null, autoBanked = false, relitAt = -1e9;
  ['pointerdown', 'keydown', 'wheel'].forEach(ev => addEventListener(ev, () => { lastTouch = performance.now(); if (autoBanked) { autoBanked = false; if (relight) relight(); relitAt = lastTouch; } }, { passive: true }));

  /* ---------- looking about ---------- */
  let mode = 'stand', yaw = -0.18, pitch = -0.2, orbit = 0.55, tilt = 0.42, dist = 3.0, fov = 62;
  const EYE0 = new THREE.Vector3(-0.7, 1.58, 1.85), eye = EYE0.clone(), target = new THREE.Vector3(0, 0.7, -0.5);
  function place() {
    camera.fov = fov; camera.updateProjectionMatrix();
    if (mode === 'stand') {
      camera.position.copy(eye);
      camera.lookAt(eye.x - Math.sin(yaw) * Math.cos(pitch), eye.y + Math.sin(pitch), eye.z - Math.cos(yaw) * Math.cos(pitch));
    } else {
      const p = new THREE.Vector3(target.x + Math.sin(orbit) * Math.cos(tilt) * dist, target.y + Math.sin(tilt) * dist, target.z + Math.cos(orbit) * Math.cos(tilt) * dist);
      p.x = THREE.MathUtils.clamp(p.x, -RX + 0.15, RX - 0.15); p.z = THREE.MathUtils.clamp(p.z, -RZ + 0.15, RZ - 0.15); p.y = THREE.MathUtils.clamp(p.y, 0.3, 2.3);   // no higher than a tall person on a chair: people were ending up at the ceiling (Marie, 24 Dec)
      camera.position.copy(p); camera.lookAt(target);
    }
  }
  function setMode(m) { if (m !== mode) { if (m === 'walk') { fovStand = fov; setWalk(walkZ); } else fov = fovStand; } mode = m; $('mStand').setAttribute('aria-pressed', m === 'stand'); $('mWalk').setAttribute('aria-pressed', m === 'walk'); req(); }
  $('mStand').onclick = () => setMode('stand');
  $('mWalk').onclick = () => setMode('walk');

  const ptrs = new Map(); let down = null, moved = 0, pinch0 = 0;
  view.addEventListener('pointerdown', e => { view.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]); if (ptrs.size === 1) { down = [e.clientX, e.clientY]; moved = 0; } else { down = null; pinch0 = spread(); } });
  view.addEventListener('pointermove', e => {
    const p = ptrs.get(e.pointerId); if (!p) return;
    const dx = e.clientX - p[0], dy = e.clientY - p[1]; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
    if (ptrs.size === 2) { const s = spread(); if (pinch0) zoom(pinch0 / s); pinch0 = s; return; }
    moved += Math.abs(dx) + Math.abs(dy);
    const k = 0.0055 * (fov / 62);
    if (mode === 'stand') { yaw += dx * k; pitch = THREE.MathUtils.clamp(pitch + dy * k, -0.9, 0.7); }
    else { orbit -= dx * k * 1.4; tilt = THREE.MathUtils.clamp(tilt + dy * k, 0.05, 0.8); }
    req();
  });
  const up = e => {
    ptrs.delete(e.pointerId);
    if (down && moved < 8 && ptrs.size === 0) hit(e.clientX, e.clientY);
    if (ptrs.size < 2) pinch0 = 0; down = null;
  };
  view.addEventListener('pointerup', up); view.addEventListener('pointercancel', up);
  view.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.08 : 0.93); }, { passive: false });
  function spread() { const v = [...ptrs.values()]; return Math.hypot(v[0][0] - v[1][0], v[0][1] - v[1][1]) || 1; }
  function zoom(f) {
    if (mode === 'stand') fov = THREE.MathUtils.clamp(fov * f, 30, 100);
    else setWalk(walkAt() * f);
    req();
  }
  // walking round: closer in is a shorter reach, and once the walls stop you the view widens instead. 1 is as it starts
  let walkZ = 1; const walkAt = () => walkZ;
  function setWalk(v) { walkZ = THREE.MathUtils.clamp(v, 0.53, 1.6); dist = 3.0 * Math.min(walkZ, 1.2); fov = 62 * Math.max(1, walkZ); }
  let fovStand = 62;
  if (window.StepBack) StepBack({ cam: camera, min: 0.5, home: 1, max: 1.6,
    get: () => mode === 'stand' ? fov / 62 : walkZ,
    set: v => { if (mode === 'stand') fov = 62 * v; else setWalk(v); req(); },
    move: (x, z) => { walk = null; if (mode === 'stand') { eye.x = THREE.MathUtils.clamp(x, -RX + 0.3, RX - 0.3); eye.z = THREE.MathUtils.clamp(z, -RZ + 0.3, RZ - 0.2); req(); } },
    reset: () => { walk = null; eye.copy(EYE0); yaw = -0.18; pitch = -0.2; orbit = 0.55; tilt = 0.42; setWalk(1); fovStand = 62; req(); } });
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  function hit(x, y) {
    ndc.set(x / innerWidth * 2 - 1, -(y / innerHeight) * 2 + 1); ray.setFromCamera(ndc, camera);
    const h = ray.intersectObjects(tappable, false)[0], f = ray.ray.intersectPlane(FLOOR, spot);
    if (h && !(f && f.distanceTo(ray.ray.origin) < h.distance - 0.02)) { h.object.userData.tap(); return; }
    if (f && mode === 'stand' && Math.abs(f.x) < RX && Math.abs(f.z) < RZ) goTo(f.x, f.z);
  }
  /* ---------- walking (27 Dec, Marie: "I can't move forward in front of the couch"): tap the floor to go there, or step with the
     two buttons or the up and down arrows. She goes round the furniture; the picture is only redrawn while she walks. ---------- */
  const GN = 45, GS = RX * 2 / GN; let gridFree = null, walk = null;
  const cell = v => Math.max(0, Math.min(GN - 1, Math.floor((v + RX) / GS))), mid = i => -RX + (i + 0.5) * GS;
  function free() {
    if (gridFree) return gridFree;
    const g = new Uint8Array(GN * GN);
    for (let j = 0; j < GN; j++) for (let i = 0; i < GN; i++) { const x = mid(i), z = mid(j);
      g[j * GN + i] = Math.abs(x) < RX - 0.25 && Math.abs(z) < RZ - 0.25 && !(K.solid || []).some(c => Math.hypot(x - c[0], z - c[1]) < c[2] + 0.07) && !(K.solidBox || []).some(b => x > b[0] && x < b[2] && z > b[1] && z < b[3]) ? 1 : 0; }
    // only what can be reached on foot from the door
    const seen = new Uint8Array(GN * GN), q = [near(g, EYE0.x, EYE0.z)]; seen[q[0]] = 1;
    while (q.length) { const c = q.pop(), i = c % GN, j = (c - i) / GN; [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(([a, b]) => { const u = i + a, v = j + b, n = v * GN + u; if (u >= 0 && v >= 0 && u < GN && v < GN && g[n] && !seen[n]) { seen[n] = 1; q.push(n); } }); }
    return gridFree = seen;
  }
  function near(g, x, z) { let best = -1, bd = 1e9; for (let n = 0; n < g.length; n++) if (g[n]) { const d = Math.hypot(mid(n % GN) - x, mid(Math.floor(n / GN)) - z); if (d < bd) { bd = d; best = n; } } return best; }
  function route(x, z) {
    const g = free(), a = near(g, eye.x, eye.z), b = near(g, x, z), from = new Int32Array(GN * GN).fill(-1), cost = new Float32Array(GN * GN).fill(1e9), open = [a]; cost[a] = 0;
    while (open.length) { let k = 0; for (let i = 1; i < open.length; i++) if (cost[open[i]] < cost[open[k]]) k = i; const c = open.splice(k, 1)[0]; if (c === b) break; const i = c % GN, j = (c - i) / GN;
      for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { if (!u && !v) continue; const ii = i + u, jj = j + v, n = jj * GN + ii; if (ii < 0 || jj < 0 || ii >= GN || jj >= GN || !g[n] || !g[j * GN + ii] || !g[jj * GN + i]) continue;
        const d = cost[c] + Math.hypot(u, v); if (d < cost[n] - 1e-4) { cost[n] = d; from[n] = c; open.push(n); } } }
    const p = []; for (let c = b; c !== -1 && c !== a; c = from[c]) p.unshift([mid(c % GN), mid(Math.floor(c / GN))]); return p;
  }
  function goTo(x, z) {
    if (mode !== 'stand') setMode('stand');
    const p = route(x, z); if (!p.length) return false;
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { eye.x = p[p.length - 1][0]; eye.z = p[p.length - 1][1]; walk = null; req(); return true; }
    walk = { p, t: 0 }; req(); return true;
  }
  function strideOn(t) {      // called from each drawn frame while she walks
    if (!walk) return; const dt = walk.t ? Math.min(0.06, (t - walk.t) / 1000) : 0.016; walk.t = t; let left = 1.5 * dt;
    while (walk.p.length && left > 0) { const [x, z] = walk.p[0], d = Math.hypot(x - eye.x, z - eye.z); if (d <= left) { eye.x = x; eye.z = z; left -= d; walk.p.shift(); } else { eye.x += (x - eye.x) / d * left; eye.z += (z - eye.z) / d * left; left = 0; } }
    if (walk.p.length) req(); else walk = null;
  }
  function step(dir) {        // forward, or back: the first place to stand at least a pace that way, round whatever is in between
    if (mode !== 'stand') setMode('stand');
    const g = free(), dx = -Math.sin(yaw) * dir, dz = -Math.cos(yaw) * dir;
    for (let d = 0.5; d < 4; d += 0.1) { const x = eye.x + dx * d, z = eye.z + dz * d; if (Math.abs(x) > RX || Math.abs(z) > RZ) break; if (g[cell(z) * GN + cell(x)]) { goTo(x, z); return; } }
    let best = null, bs = 0.12;      // nothing straight that way: the free spot that gains the most ground
    for (let n = 0; n < g.length; n++) if (g[n]) { const x = mid(n % GN) - eye.x, z = mid(Math.floor(n / GN)) - eye.z, f = x * dx + z * dz, sd = Math.abs(x * dz - z * dx), v = f - 0.6 * sd; if (v > bs) { bs = v; best = n; } }
    if (best !== null) goTo(mid(best % GN), mid(Math.floor(best / GN))); else say('That’s as far as the furniture allows.');
  }
  $('bFwd').onclick = () => step(1); $('bBack').onclick = () => step(-1);
  const FLOOR = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0), spot = new THREE.Vector3();
  addEventListener('keydown', e => {
    if (e.target.closest && e.target.closest('input,select,textarea,[role=slider]')) return;
    if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); step(e.key === 'ArrowUp' ? 1 : -1); return; }
    const s = 0.06; if (e.key === 'ArrowLeft') { mode === 'stand' ? yaw += s : orbit -= s; req(); } else if (e.key === 'ArrowRight') { mode === 'stand' ? yaw -= s : orbit += s; req(); }
  });

  /* ---------- rendering only when needed, and the readout ---------- */
  let pending = false, stamps = [], costs = [];
  function req() { if (!pending) { pending = true; requestAnimationFrame(frame); } }
  function frame(t) {
    pending = false; strideOn(t); place();
    for (const f of frames) f(camera);
    if (mirrorDirty && mirrors.length) { mirrorDirty = false; try { mirrors.forEach(f => f()); } catch (e) { mirrors.length = 0; } }
    const t0 = performance.now();
    useInk ? ink.render(scene, camera) : renderer.render(scene, camera);
    costs.push(performance.now() - t0); stamps.push(t);
    while (stamps.length && t - stamps[0] > 1000) { stamps.shift(); costs.shift(); }
    if (stamps.length > 10) {
      const avg = costs.reduce((a, b) => a + b, 0) / costs.length;
      $('read').textContent = `Detail ${detail} of 5. While turning: ${stamps.length} frames a second, ${avg.toFixed(1)} ms each to draw. Screen ${renderer.domElement.width}×${renderer.domElement.height}.`;
    }
  }
  addEventListener('resize', () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; req(); });

  /* ---------- test settings, the Blender pictures, Petunia's lines ---------- */
  $('bTest').onclick = () => { const on = $('test').classList.toggle('on'); $('bTest').setAttribute('aria-expanded', on); };
  $('tInk').onchange = e => { useInk = e.target.checked; req(); };
  $('tShadow').checked = LV.shadow > 0; $('tInk').checked = useInk;
  if (![...$('tSharp').options].some(o => +o.value === sharp)) $('tSharp').add(new Option(String(sharp), String(sharp))); $('tSharp').value = String(sharp);
  $('tDetail').value = String(detail);
  $('tDetail').onchange = e => { try { localStorage.setItem('pec-exp-detail', e.target.value); } catch (er) {} location.reload(); };
  $('tShadow').onchange = e => { renderer.shadowMap.enabled = e.target.checked; ceilingLight.castShadow = e.target.checked; renderer.shadowMap.needsUpdate = true; scene.traverse(o => { if (o.material) o.material.needsUpdate = true; }); req(); };
  $('tSharp').onchange = e => { sharp = +e.target.value; renderer.setPixelRatio(Math.min(devicePixelRatio || 1, sharp)); renderer.setSize(innerWidth, innerHeight); req(); };
  /* ---------- who sees what ---------- */
  $('keys').hidden = !curator; const back = $('back'); back.href = backTo; back.innerHTML = from === 'private' ? '&larr; My rooms' : from === 'wing' ? '&larr; The corridor' : '&larr; The hall';
  // the note to Marie is for every visitor now (16 Dec, Marie: if something misbehaves in here, tell her)
  if (!(curator || tester)) { $('bPics').hidden = true; $('bTest').hidden = true; }
  if (curator && !tester) $('bNote').hidden = true;

  /* ---------- the testers' note to Marie (posted like a letter through the slot; she reads it backstage) ---------- */
  $('bNote').onclick = () => $('note').classList.toggle('on');
  $('noteX').onclick = () => $('note').classList.remove('on');
  $('noteF').onsubmit = e => {
    e.preventDefault();
    const msg = $('noteMsg').value.trim(), err = $('noteErr');
    if (msg.length < 2) { err.textContent = 'Write something first, dear.'; return; }
    const dev = `[Front parlor] ${innerWidth}×${innerHeight} @${devicePixelRatio}x · ${$('read').textContent} · ink ${useInk ? 'on' : 'off'}, shadows ${ceilingLight.castShadow ? 'on' : 'off'}, sharpness ${sharp} · ${navigator.userAgent.slice(0, 160)}`;
    err.textContent = 'Posting…';
    fetch('data/notes.json', { cache: 'no-store' }).then(r => r.json()).then(c => String(c.api_url || '').replace(/\/$/, ''))
      .then(api => fetch(api + '/letter', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ vid: '', name: $('noteName').value, message: (msg + '\n\n' + dev).slice(0, 1000), trail: {}, website: '' }) }))
      .then(r => r.json().then(j => ({ ok: r.ok && j.ok, j })))
      .then(res => { if (!res.ok) { err.textContent = (res.j && res.j.error) || 'The post is stuck. Try again in a moment.'; return; }
        err.textContent = ''; $('noteF').innerHTML = '<p class="hand">Posted. Marie will read it and put it right. Thank you.</p>'; })
      .catch(() => { err.textContent = 'The post is stuck. Try again in a moment.'; });
  };

  $('bPics').onclick = () => $('pics').classList.add('on');
  $('picsX').onclick = () => $('pics').classList.remove('on');

  let sayT = 0;
  function say(s) { const el = $('say'); el.textContent = s; el.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => el.classList.remove('on'), 4200); }
  const last = {};
  function pick(list) { let i; do { i = Math.floor(Math.random() * list.length); } while (list.length > 1 && i === last[list[0]]); last[list[0]] = i; return list[i]; }
  let ac = null;
  function tone(f, d, type, vol, f2) {
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); const o = ac.createOscillator(), g = ac.createGain();
      o.type = type; o.frequency.setValueAtTime(f, ac.currentTime); if (f2) o.frequency.exponentialRampToValueAtTime(f2, ac.currentTime + d);
      g.gain.setValueAtTime(vol, ac.currentTime); g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + d);
      o.connect(g); g.connect(ac.destination); o.start(); o.stop(ac.currentTime + d); } catch (e) {}
  }
  function click() { tone(1800, 0.04, 'square', 0.04); }
  // the parlor organ: a held chord on reedy waves, a little out of tune with itself
  function organ() { [[196, 0], [246.9, 0.03], [293.7, 0.06], [392.4, 0.09]].forEach(([f, d]) => setTimeout(() => { tone(f, 1.6, 'sawtooth', 0.018); tone(f * 1.004, 1.6, 'square', 0.008); }, d * 1000)); }
  function knock() { [0, 260, 420].forEach(ms => setTimeout(() => tone(70, 0.12, 'square', 0.05, 50), ms)); }

  /* ---------- Victorian maximalism: pillows, canopy, chaise, palms, paintings, the Turkish corner (12 Dec) ---------- */
  const K = { scene, toon, noInk, canvasTex, say: (...a) => say(...a), pick: (...a) => pick(...a), req: () => req(), tappable, M, RX, RZ, H, Bed: { z: -1.07 }, lite, LV, renderer, Lamp, ticks, mirrors, frames,
    fire: on => { fireGoing = on; lastTick = 0; mirrorDirty = true; }, organ: () => organ() };
  try { furnish(K); } catch (e) { console.error(e); }   // if the furnishings fail, the plain room still stands
  K.justLit = () => performance.now() - relitAt < 1200;
  bank = () => { autoBanked = true; if (K.bankFire) K.bankFire(); }; relight = () => { if (K.lightFire) K.lightFire(); };
  tickLoop();
  setTimeout(() => { mirrorDirty = true; req(); }, 1500);   // once the paintings are in, let the glass look at the room
  { const w = $('wait'); if (w) w.remove(); }
  if (!sessionStorage.getItem('pec-exp-hi')) { sessionStorage.setItem('pec-exp-hi', '1');
    setTimeout(() => say(curator ? 'The front parlor. The fire’s new. Tell me if it looks like fire.' : 'The front parlor. Sit down, you’re expected. Well. You’re here, which comes to the same thing.'), 600);
    if (tester && !curator) setTimeout(() => $('note').classList.add('on'), 5200); }

  req();
}

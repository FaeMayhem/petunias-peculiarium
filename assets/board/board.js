/* The board (22 Dec 2026, Marie): "a strange room that is in the house but not part of it", through the back of the wardrobe in
   Petunia's rooms. Black, no walls, no floor past the rug. In the middle a big rolling whiteboard with every thread in the world on
   it, card by card, sorted under headings, with red string running between connected cards out into the air (a 3D Notion board, a
   nod to the monster board in Cabin in the Woods). To one side, Marie's own corner: an oak desk with a hutch, a filing cabinet, a
   Tiffany lamp, a rug, a brass heater, and a laptop, because it is her workspace.
   The lore is locked (assets/board/lore.lock.json, AES-GCM, key from a word by PBKDF2). The word is never in the code; once typed,
   the key stays on that phone. */
import * as THREE from '../vendor/three/three.module.min.js';
import { RoomEnvironment } from '../vendor/three/RoomEnvironment.js';

const EYE = 1.55;
const stage = document.getElementById('r3-stage'), bubble = document.getElementById('r3-say');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1;
stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x000000); scene.fog = new THREE.Fog(0x000000, 7, 16);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .12;
const cam = new THREE.PerspectiveCamera(62, 1, .02, 60); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

let sayT = 0;
function say(html, ms = 9000) { bubble.innerHTML = html; bubble.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => bubble.classList.remove('on'), ms); }
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function tappable(obj, fn) { obj.traverse(o => { o.userData.tap = fn; }); }
function canvasTex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]); t.anisotropy = 8; return t;
}
const M = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .6, ...o });
function box(w, h, d, mat, x, y, z, parent) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); (parent || scene).add(m); return m; }
function cyl(rt, rb, h, mat, x, y, z, parent, seg = 24) { const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat); m.position.set(x, y, z); (parent || scene).add(m); return m; }
function lathe(pts, mat, x, y, z, parent, seg = 32) { const m = new THREE.Mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg), mat); m.position.set(x, y, z); (parent || scene).add(m); return m; }

/* ---------- materials ---------- */
const oakT = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#6b4424'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 140; i++) { const y = Math.random() * h; g.strokeStyle = `rgba(${30 + Math.random() * 30},${15 + Math.random() * 15},5,${.12 + Math.random() * .2})`; g.lineWidth = 1 + Math.random() * 3;
    g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * .02 + i) * 4 + (Math.random() - .5) * 2); g.stroke(); }
  for (let i = 0; i < 30; i++) { g.fillStyle = 'rgba(200,150,90,.05)'; g.fillRect(Math.random() * w, Math.random() * h, 40 + Math.random() * 80, 2); } });
const oak = M(0xffffff, { map: oakT, roughness: .45 }), oakDark = M(0x9a7a5a, { map: oakT, roughness: .5 });
const brass = M(0xc8a050, { metalness: .9, roughness: .3 }), bronze = M(0x5a4228, { metalness: .8, roughness: .45 }), iron = M(0x222222, { metalness: .6, roughness: .5 });

/* ---------- the void: a pool of light on nothing, a few motes ---------- */
const pool = new THREE.Mesh(new THREE.CircleGeometry(7, 64), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false,
  map: canvasTex(512, 512, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); r.addColorStop(0, 'rgba(60,52,44,.9)'); r.addColorStop(.45, 'rgba(25,22,19,.6)'); r.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }) }));
pool.rotation.x = -Math.PI / 2; pool.position.set(0, 0, -.6); pool.userData.floor = true; scene.add(pool);
const floorHit = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), new THREE.MeshBasicMaterial({ visible: false })); floorHit.rotation.x = -Math.PI / 2; floorHit.position.z = -.6; floorHit.userData.floor = true; scene.add(floorHit);
const motes = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: 900 }, (_, i) => i % 3 === 1 ? Math.random() * 4 : (Math.random() - .5) * 14), 3)),
  new THREE.PointsMaterial({ color: 0x9a8c78, size: .012, transparent: true, opacity: .45 }));
scene.add(motes);
scene.add(new THREE.HemisphereLight(0x8a8478, 0x0a0806, .35));

/* ---------- the whiteboard on its rolling stand ---------- */
const BW = 7.6, BH = 2.7, BY = .55, BZ = -3.2;   // board width, height, bottom edge, plane
const board = new THREE.Group(); board.position.set(0, 0, BZ); scene.add(board);
const white = canvasTex(1024, 512, (g, w, h) => { g.fillStyle = '#eeeee8'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 60; i++) { g.strokeStyle = `rgba(60,70,90,${Math.random() * .05})`; g.lineWidth = 6 + Math.random() * 20; g.beginPath(); const x = Math.random() * w, y = Math.random() * h; g.moveTo(x, y); g.bezierCurveTo(x + 60, y - 20, x + 120, y + 30, x + 200, y); g.stroke(); } });
const face = new THREE.Mesh(new THREE.PlaneGeometry(BW, BH), M(0xffffff, { map: white, roughness: .18, metalness: .05 })); face.position.set(0, BY + BH / 2, 0); board.add(face);
const alu = M(0xb8b8b4, { metalness: .85, roughness: .35 });
for (const [w, h, x, y] of [[BW + .08, .05, 0, BY + BH + .02], [BW + .08, .05, 0, BY - .02], [.05, BH + .08, -BW / 2 - .02, BY + BH / 2], [.05, BH + .08, BW / 2 + .02, BY + BH / 2]]) box(w, h, .04, alu, x, y, 0, board);
box(BW * .9, .03, .1, alu, 0, BY - .06, .05, board);   // the pen tray
[[0xb01818, -2.2], [0x1a3a9a, -2.0], [0x111111, -1.8], [0x1a7a2a, -1.6]].forEach(([c, x]) => { const p = cyl(.012, .012, .13, M(c), x, BY - .03, .06, board); p.rotation.z = Math.PI / 2; });
box(.12, .04, .06, M(0x333344), 1.6, BY - .025, .06, board);   // an eraser
for (const x of [-BW / 2 + .3, BW / 2 - .3]) { box(.05, BY + .02, .05, alu, x, BY / 2, -.02, board);
  const ft = box(.05, .04, .9, alu, x, .06, -.02, board); for (const z of [-.42, .38]) cyl(.035, .035, .04, iron, x, .03, z, board).rotation.z = Math.PI / 2; }

/* ---------- the corner where Marie works ---------- */
const desk = new THREE.Group(); desk.position.set(-3.6, 0, .1); desk.rotation.y = Math.PI / 3.2; scene.add(desk);
// the rug: a worn Persian in oxblood and indigo
const rugT = canvasTex(512, 768, (g, w, h) => { g.fillStyle = '#5a1a18'; g.fillRect(0, 0, w, h);
  g.strokeStyle = '#1e2440'; g.lineWidth = 34; g.strokeRect(30, 30, w - 60, h - 60); g.strokeStyle = '#c09a5a'; g.lineWidth = 4; g.strokeRect(56, 56, w - 112, h - 112); g.strokeRect(14, 14, w - 28, h - 28);
  for (let y = 70; y < h - 60; y += 22) for (const x of [30, w - 30]) { g.fillStyle = y % 44 ? '#c09a5a' : '#7a2a24'; g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); }
  g.save(); g.translate(w / 2, h / 2); g.fillStyle = '#1e2440'; g.beginPath(); g.ellipse(0, 0, 110, 190, 0, 0, 7); g.fill(); g.fillStyle = '#c09a5a';
  for (let i = 0; i < 16; i++) { g.rotate(Math.PI / 8); g.beginPath(); g.ellipse(0, 70, 12, 34, 0, 0, 7); g.fill(); } g.fillStyle = '#7a2a24'; g.beginPath(); g.arc(0, 0, 40, 0, 7); g.fill(); g.restore();
  for (const [x, y] of [[90, 90], [w - 90, 90], [90, h - 90], [w - 90, h - 90]]) { g.fillStyle = '#1e2440'; g.beginPath(); g.moveTo(x, y - 40); g.lineTo(x + 40, y); g.lineTo(x, y + 40); g.lineTo(x - 40, y); g.fill(); }
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? '0,0,0' : '255,230,200'},${Math.random() * .08})`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); } });
const rug = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.4), M(0xffffff, { map: rugT, roughness: 1 })); rug.rotation.x = -Math.PI / 2; rug.rotation.z = Math.PI / 2; rug.position.set(.2, .006, .5); rug.userData.floor = true; desk.add(rug);

// the desk: a pedestal desk with a hutch of pigeonholes and small drawers
const D = new THREE.Group(); D.position.set(0, 0, -.2); desk.add(D);
box(1.55, .045, .78, oak, 0, .76, 0, D);
for (const x of [-.56, .56]) { box(.4, .72, .7, oak, x, .37, 0, D);
  for (let i = 0; i < 3; i++) { box(.36, .2, .01, oakDark, x, .16 + i * .225, .355, D); box(.08, .015, .02, brass, x, .2 + i * .225, .365, D); } }
box(.7, .12, .01, oakDark, 0, .68, .355, D); box(.1, .015, .02, brass, 0, .68, .365, D);
box(1.55, .9, .04, oak, 0, 1.23, -.37, D);               // the hutch back
box(1.55, .04, .32, oak, 0, 1.68, -.22, D);              // its top, with a cornice
box(1.62, .05, .36, oakDark, 0, 1.72, -.21, D);
for (const x of [-.765, .765]) box(.03, .9, .32, oak, x, 1.23, -.22, D);
for (let c = 0; c < 6; c++) for (let r = 0; r < 2; r++) {   // pigeonholes, with letters and folded papers in some
  const x = -.62 + c * .248, y = 1.42 + r * .2; box(.01, .18, .28, oak, x + .124, y, -.22, D); box(.248, .01, .28, oak, x, y - .095, -.22, D);
  if ((c + r) % 3 !== 1) box(.16, .1 + ((c * 7 + r) % 3) * .02, .2, M([0xe8dcc0, 0xd8c8a0, 0xf0e8d8][(c + r) % 3], { roughness: .9 }), x, y - .05, -.2, D); }
for (let c = 0; c < 4; c++) { box(.36, .14, .01, oakDark, -.56 + c * .373, 1.04, -.06, D); cyl(.012, .012, .02, brass, -.56 + c * .373, 1.04, -.05, D).rotation.x = Math.PI / 2; }
box(1.55, .02, .3, oak, 0, .97, -.22, D);
// the chair: an oak banker's chair on a swivel
const ch = new THREE.Group(); ch.position.set(0, 0, .62); ch.rotation.y = Math.PI + .25; desk.add(ch);
cyl(.24, .24, .05, oak, 0, .48, 0, ch, 32); cyl(.03, .03, .3, iron, 0, .3, 0, ch);
for (let i = 0; i < 4; i++) { const leg = box(.04, .03, .32, iron, Math.sin(i * Math.PI / 2) * .14, .1, Math.cos(i * Math.PI / 2) * .14, ch); leg.rotation.y = i * Math.PI / 2; leg.rotation.x = .3; }
const back = new THREE.Mesh(new THREE.TorusGeometry(.23, .03, 8, 24, Math.PI), oak); back.position.set(0, .72, 0); back.rotation.x = Math.PI / 2; back.rotation.z = Math.PI; ch.add(back);
for (let i = 0; i < 7; i++) { const a = Math.PI * (i + .5) / 7; cyl(.012, .012, .24, oak, Math.cos(a) * .23, .6, -Math.sin(a) * .23, ch); }
// a knitted throw over the chair back, in moss green
const throwT = canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#4a5a34'; g.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 8) for (let x = 0; x < w; x += 8) { g.fillStyle = (x + y) % 16 ? 'rgba(0,0,0,.18)' : 'rgba(255,255,255,.06)'; g.beginPath(); g.ellipse(x + 4, y + 4, 3, 4, .5, 0, 7); g.fill(); } }, [3, 3]);
const thr = new THREE.Mesh(new THREE.CylinderGeometry(.25, .27, .36, 24, 1, true, Math.PI * .1, Math.PI * .8), M(0xffffff, { map: throwT, roughness: 1, side: THREE.DoubleSide })); thr.position.set(0, .62, 0); thr.rotation.y = Math.PI / 2; ch.add(thr);

// on the desk: the Tiffany lamp, the laptop, a mug of tea, books, a notebook and pencil
const lamp = new THREE.Group(); lamp.position.set(-.5, .78, -.05); D.add(lamp);
lathe([[0, 0], [.11, 0], [.1, .02], [.05, .04], [.02, .08], [.015, .4], [.025, .42], [.012, .45], [0, .46]], bronze, 0, 0, 0, lamp);
const glassT = canvasTex(512, 128, (g, w, h) => { g.fillStyle = '#1a1208'; g.fillRect(0, 0, w, h);
  const cols = ['#c8781a', '#e0a030', '#7a9a30', '#3a6a2a', '#a83a1a', '#d8b860', '#4a7a5a'];
  for (let y = 0; y < h; y += 16) for (let x = (y / 16 % 2) * 12; x < w; x += 24) { g.fillStyle = cols[(x * 7 + y * 3) % 7]; g.fillRect(x + 1.5, y + 1.5, 21, 13); }
  g.fillStyle = '#1a1208'; for (let x = 0; x < w; x += 64) { g.beginPath(); g.ellipse(x + 32, 40, 14, 22, 0, 0, 7); g.fill(); g.fillStyle = '#b02a1a'; g.beginPath(); g.ellipse(x + 32, 40, 11, 18, 0, 0, 7); g.fill(); g.fillStyle = '#1a1208'; } });
const shade = new THREE.Mesh(new THREE.SphereGeometry(.24, 40, 16, 0, Math.PI * 2, 0, Math.PI * .42),
  new THREE.MeshStandardMaterial({ map: glassT, emissiveMap: glassT, emissive: 0xffb060, emissiveIntensity: 1.1, roughness: .3, side: THREE.DoubleSide }));
shade.position.y = .32; lamp.add(shade);
const lampLight = new THREE.PointLight(0xffb870, 7, 6, 1.5); lampLight.position.set(0, .34, 0); lamp.add(lampLight);
const lampDown = new THREE.SpotLight(0xffd09a, 14, 3, 1.1, .6, 1.4); lampDown.position.set(0, .36, 0); lampDown.target.position.set(.3, -.4, .2); lamp.add(lampDown, lampDown.target);
let lampOn = true; tappable(lamp, () => { lampOn = !lampOn; lampLight.visible = lampDown.visible = lampOn; shade.material.emissiveIntensity = lampOn ? 1.1 : .02; click(); });

const lap = new THREE.Group(); lap.position.set(.12, .785, .08); lap.rotation.y = -.1; D.add(lap);
const alum = M(0x8a8c90, { metalness: .8, roughness: .35 });
box(.33, .015, .23, alum, 0, 0, 0, lap); box(.29, .002, .1, M(0x1a1a1c), 0, .009, -.04, lap); box(.1, .002, .06, M(0x2a2a2c), 0, .009, .07, lap);
const screenT = canvasTex(640, 400, (g, w, h) => { g.fillStyle = '#fbfaf7'; g.fillRect(0, 0, w, h); g.fillStyle = '#efece6'; g.fillRect(0, 0, 150, h);
  g.fillStyle = '#9a9690'; g.font = '13px sans-serif'; ['Lore map', 'The board', 'Celandine', 'Tunnels', 'Wardrobe', 'Season 2', 'Ideas inbox'].forEach((t, i) => g.fillText(t, 18, 40 + i * 26));
  g.fillStyle = '#26221e'; g.font = 'bold 28px Georgia'; g.fillText('Brainstorm: Pickman House', 180, 56);
  g.fillStyle = '#6a645c'; g.font = '17px Georgia'; ['What wore Celandine’s body?', 'Who owns the Archway Street office?', 'Where was Petunia’s childhood home?', 'Contracts, bodies, places.', 'Footprints in the clearing.'].forEach((t, i) => g.fillText('·  ' + t, 190, 110 + i * 36));
  g.fillStyle = '#26221e'; g.fillRect(190 + 9 * 21, 274, 2, 22); });
const scr = new THREE.Group(); scr.position.set(0, .008, -.115); scr.rotation.x = -.28; lap.add(scr);
box(.33, .22, .008, alum, 0, .11, 0, scr);
const glow = new THREE.Mesh(new THREE.PlaneGeometry(.3, .19), new THREE.MeshBasicMaterial({ map: screenT })); glow.position.set(0, .11, .0045); scr.add(glow);
const screenLight = new THREE.PointLight(0xd8e4ff, .6, 1.2, 2); screenLight.position.set(0, .12, .12); scr.add(screenLight);
tappable(lap, () => say('<b>The laptop</b>Your page is open where you left it. The cursor’s still blinking after “Footprints in the clearing.”<small>Petunia would say it’s an Analytical Engine with ideas above its station.</small>'));

const mug = new THREE.Group(); mug.position.set(.52, .785, .1); D.add(mug);
lathe([[0, 0], [.04, 0], [.042, .09], [.038, .09], [.036, .005], [0, .005]], M(0x2a4a5a, { roughness: .3 }), 0, 0, 0, mug);
const tea = cyl(.036, .036, .002, M(0x6a3a14, { roughness: .1 }), 0, .075, 0, mug); const hdl = new THREE.Mesh(new THREE.TorusGeometry(.025, .007, 8, 16, Math.PI), M(0x2a4a5a)); hdl.position.set(.043, .045, 0); hdl.rotation.z = -Math.PI / 2; mug.add(hdl);
const steam = []; for (let i = 0; i < 3; i++) { const s = new THREE.Mesh(new THREE.PlaneGeometry(.05, .14), new THREE.MeshBasicMaterial({ transparent: true, opacity: .14, depthWrite: false, side: THREE.DoubleSide,
  map: canvasTex(32, 96, (g, w, h) => { const r = g.createLinearGradient(0, 0, w, 0); r.addColorStop(0, 'rgba(255,255,255,0)'); r.addColorStop(.5, 'rgba(255,255,255,1)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); }) }));
  s.position.set(0, .16, 0); mug.add(s); steam.push(s); }
tappable(mug, () => say('Tea. Still hot. Nobody here boils a kettle, and it is always still hot.'));
const bookCols = [0x5a1a18, 0x1e2a4a, 0x2a4a2a, 0x4a3a1a];
for (let i = 0; i < 4; i++) { const b = box(.22, .04, .16, M(bookCols[i], { roughness: .7 }), .6, .8 + i * .04, -.17, D); b.rotation.y = (i - 1.5) * .12; box(.21, .035, .005, M(0xe8dcc0, { roughness: 1 }), .6, .8 + i * .04, -.09, D).rotation.y = b.rotation.y; }
const nb = box(.2, .012, .26, M(0x2a1a10, { roughness: .8 }), -.15, .788, .18, D); nb.rotation.y = .3;
const pen = cyl(.004, .004, .16, M(0xc0a020), -.05, .798, .2, D); pen.rotation.z = Math.PI / 2; pen.rotation.y = .4;

// the filing cabinet: four drawers, brass pulls and card holders
const fc = new THREE.Group(); fc.position.set(1.15, 0, -.35); desk.add(fc);
box(.5, 1.32, .62, oak, 0, .66, 0, fc); box(.54, .04, .66, oakDark, 0, 1.34, 0, fc);
const LABELS = ['People', 'Places', 'Threads', 'Unfiled'];
LABELS.forEach((t, i) => { const y = 1.12 - i * .3; box(.44, .26, .01, oakDark, 0, y, .315, fc);
  const lt = canvasTex(128, 48, (g, w, h) => { g.fillStyle = '#efe6cf'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a1a10'; g.font = 'italic 26px Georgia'; g.textAlign = 'center'; g.fillText(t, w / 2, 33); });
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(.09, .034), new THREE.MeshStandardMaterial({ map: lt })); lab.position.set(0, y + .06, .322); fc.add(lab);
  box(.1, .045, .006, brass, 0, y + .06, .32, fc); const pull = box(.1, .02, .03, brass, 0, y - .03, .33, fc); });
tappable(fc, () => say('<b>The filing cabinet</b>People, Places, Threads, Unfiled. The bottom drawer is the fullest. It always is.'));
// a plant on the cabinet, because even a void wants something green
lathe([[0, 0], [.08, 0], [.1, .14], [.105, .15], [0, .15]], M(0x8a4a2a, { roughness: .9 }), 0, 1.36, 0, fc);
for (let i = 0; i < 9; i++) { const lf = new THREE.Mesh(new THREE.SphereGeometry(.05, 8, 6), M(0x2a5a2a, { roughness: .7 })); lf.scale.set(.5, 1.6, .2); lf.position.set(Math.sin(i * 2.4) * .06, 1.58 + (i % 3) * .03, Math.cos(i * 2.4) * .06); lf.rotation.set(Math.cos(i) * .5, i * 2.4, Math.sin(i * 2.4) * .6); fc.add(lf); }

// the heater: a small brass parlour stove for the feet, with a red glow behind its grille
const ht = new THREE.Group(); ht.position.set(-.95, 0, .85); desk.add(ht);
for (let i = 0; i < 3; i++) { const a = i * Math.PI * 2 / 3; const lg = cyl(.012, .006, .14, brass, Math.cos(a) * .12, .07, Math.sin(a) * .12, ht, 8); lg.rotation.z = Math.cos(a) * .3; lg.rotation.x = -Math.sin(a) * .3; }
lathe([[0, 0], [.15, 0], [.16, .02], [.14, .04], [.14, .4], [.155, .42], [.13, .46], [.07, .52], [.03, .55], [.035, .58], [0, .6]], brass, 0, .13, 0, ht, 40);
const ember = new THREE.Mesh(new THREE.CylinderGeometry(.142, .142, .22, 32, 1, true, -.9, 1.8), new THREE.MeshStandardMaterial({ color: 0x220800, emissive: 0xff4a10, emissiveIntensity: 1.6,
  map: canvasTex(128, 128, (g, w, h) => { g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; for (let x = 6; x < w; x += 14) g.fillRect(x, 8, 7, h - 16); }), side: THREE.DoubleSide }));
ember.material.emissiveMap = ember.material.map; ember.position.y = .33; ht.add(ember);
const heatLight = new THREE.PointLight(0xff6a20, 3, 2.4, 1.6); heatLight.position.set(0, .35, .3); ht.add(heatLight);
tappable(ht, () => { hum(); say('The heater ticks as it warms. There is nothing here to be cold in, and it’s warm all the same.'); });

/* ---------- the lights on the board, hung from nothing ---------- */
for (const x of [-2.6, 0, 2.6]) { const s = new THREE.SpotLight(0xfff4e4, 22, 8, .62, .55, 1.2); s.position.set(x, 4.3, BZ + 2.2); s.target.position.set(x, 1.8, BZ); scene.add(s, s.target);
  const sh = lathe([[0, 0], [.13, 0], [.06, .16], [.02, .2], [0, .2]], M(0x1a1a1a, { metalness: .6, roughness: .4, side: THREE.DoubleSide }), x, 4.3, BZ + 2.2); sh.lookAt(x, 1.8, BZ); sh.rotateX(-Math.PI / 2);
  const cord = cyl(.004, .004, 4, M(0x111111), x, 6.4, BZ + 2.2); }

/* ---------- sound: a click, a low warm hum, string plucks ---------- */
let ac = null; function A() { try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); } catch (e) {} return ac; }
function tone(f, dur, type = 'sine', vol = .03) { const a = A(); if (!a) return; const o = a.createOscillator(), g = a.createGain(); o.type = type; o.frequency.value = f; g.gain.setValueAtTime(vol, a.currentTime); g.gain.exponentialRampToValueAtTime(.0001, a.currentTime + dur); o.connect(g).connect(a.destination); o.start(); o.stop(a.currentTime + dur); }
function click() { tone(2400, .04, 'square', .02); }
function hum() { tone(55, 2.5, 'sine', .04); tone(110, 2, 'sine', .015); }

/* ---------- the board's contents (after the word) ---------- */
const CAT_COL = { people: '#f7e98a', family: '#f2b8c6', places: '#b8dcf2', time: '#f7c89a', gothic: '#d4c4ee', myth: '#c4ecc0', show: '#f4f0e4', open: '#ffd0d0' };
const cards = new Map(); let strings = [], magnet = null, lore = null;
function cardTex(k) { return canvasTex(256, 172, (g, w, h) => { g.fillStyle = CAT_COL[k.cat] || '#fff'; g.fillRect(0, 0, w, h);
  g.fillStyle = 'rgba(0,0,0,.06)'; g.fillRect(0, h - 6, w, 6);
  g.fillStyle = '#1c1a16'; g.font = 'bold 22px Georgia'; let y = 30; for (const ln of wrap(g, k.t, w - 20)) { g.fillText(ln, 10, y); y += 24; if (y > 80) break; }
  g.font = '15px Georgia'; g.fillStyle = '#3a3630'; for (const ln of wrap(g, k.x, w - 20)) { if (y > h - 10) break; g.fillText(ln, 10, y); y += 18; } }); }
function wrap(g, t, w) { const out = []; let ln = ''; for (const word of String(t).split(' ')) { const tr = ln ? ln + ' ' + word : word; if (g.measureText(tr).width > w && ln) { out.push(ln); ln = word; } else ln = tr; } if (ln) out.push(ln); return out; }
function header(t, x) { const tex = canvasTex(256, 56, (g, w, h) => { g.fillStyle = 'rgba(240,226,180,.92)'; g.fillRect(0, 6, w, h - 12); g.fillStyle = '#1c1a16'; g.font = 'italic bold 26px Georgia'; g.textAlign = 'center'; g.fillText(t, w / 2, 37); });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(.86, .19), new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: .8 })); m.position.set(x, BY + BH - .14, .004); m.rotation.z = (Math.random() - .5) * .04; board.add(m); }
function lay(j) {
  lore = j; const cats = j.cats, colW = BW / cats.length, CW = .43, maxRows = Math.max(...cats.map(c => Math.ceil(j.cards.filter(k => k.cat === c.id).length / 2))), RH = Math.min(.42, (BH - .4) / maxRows), CH = RH - .045;
  // the banner, in label-maker tape: black with raised white letters
  const bt = canvasTex(512, 48, (g, w, h) => { g.fillStyle = '#111'; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f4f0'; g.font = 'bold 28px monospace'; g.textAlign = 'center'; g.fillText('WHAT LIVES IN THE HOUSE', w / 2, 34); });
  const ban = new THREE.Mesh(new THREE.PlaneGeometry(1.5, .14), new THREE.MeshStandardMaterial({ map: bt, roughness: .3 })); ban.position.set(0, BY + BH + .13, .02); board.add(ban);
  cats.forEach((c, ci) => { const x0 = -BW / 2 + colW * ci + colW / 2; header(c.t, x0);
    const list = j.cards.filter(k => k.cat === c.id);
    list.forEach((k, i) => { const sub = list.length > 5 ? 2 : 1, col = i % sub, row = Math.floor(i / sub);
      const x = sub === 1 ? x0 : x0 + (col - .5) * (CW + .02), y = BY + BH - .26 - RH / 2 - row * RH;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(CW, CH), new THREE.MeshStandardMaterial({ map: cardTex(k), roughness: .85 }));
      m.position.set(x, y, .006 + Math.random() * .002); m.rotation.z = (Math.random() - .5) * .05; board.add(m);
      const pin = new THREE.Mesh(new THREE.SphereGeometry(.014, 10, 8), M(0xc01818, { roughness: .3 })); pin.position.set(0, CH / 2 - .025, .012); m.add(pin);
      cards.set(k.id, { k, m }); tappable(m, () => pickCard(k.id)); }); });
  // red string between connected cards, bowing out of the board into the air
  const seen = new Set(), red = new THREE.MeshStandardMaterial({ color: 0xb01010, roughness: .7, transparent: true, opacity: .4 });
  for (const { k } of cards.values()) for (const t of k.ln) { const key = [k.id, t].sort().join('|'); if (seen.has(key) || !cards.has(t)) continue; seen.add(key);
    const a = cards.get(k.id).m.position, b = cards.get(t).m.position, d = a.distanceTo(b), pa = a.clone().setY(a.y + .07), pb = b.clone().setY(b.y + .07);
    const mid = pa.clone().lerp(pb, .5); mid.z += .12 + d * .16;
    const curve = new THREE.QuadraticBezierCurve3(pa.clone().setZ(.02), mid, pb.clone().setZ(.02));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 40, .0028, 5), red.clone()); board.add(tube); strings.push({ a: k.id, b: t, tube }); }
  // a round magnet, the Cabin in the Woods way: whichever card you last tapped is the one in play
  magnet = new THREE.Mesh(new THREE.CylinderGeometry(.035, .035, .02, 24), M(0x1a1a1a, { metalness: .4, roughness: .3 })); magnet.rotation.x = Math.PI / 2; magnet.visible = false; board.add(magnet);
  let last = ''; try { last = localStorage.getItem('pec-board-last') || ''; } catch (e) {} if (cards.has(last)) placeMagnet(last);
}
function placeMagnet(id) { const c = cards.get(id); if (!c) return; magnet.visible = true; magnet.position.set(c.m.position.x + .17, c.m.position.y + .07, .02); }
function pickCard(id) {
  const c = cards.get(id); if (!c) return; tone(196, .5, 'triangle', .02); placeMagnet(id); try { localStorage.setItem('pec-board-last', id); } catch (e) {}
  const linked = new Set(); for (const s of strings) { const on = s.a === id || s.b === id; s.tube.material.opacity = on ? 1 : .07; s.tube.material.emissive = new THREE.Color(on ? 0x500000 : 0); if (on) linked.add(s.a === id ? s.b : s.a); }
  for (const [kid, o] of cards) o.m.material.opacity = 1;
  const cat = lore.cats.find(x => x.id === c.k.cat);
  say('<b>' + esc(c.k.t) + '</b>' + esc(c.k.x) + (linked.size ? '<small>String to: ' + [...linked].map(l => esc(cards.get(l).k.t)).join(' · ') + '</small>' : '') + '<small>' + esc(cat ? cat.t : '') + '</small>', 14000);
}

/* ---------- the lock ---------- */
const lockEl = document.querySelector('.bd-lock'), b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
async function tryKey(raw, box) { const k = await crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['decrypt']);
  return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(box.iv) }, k, b64(box.ct)))); }
async function derive(word, box) { const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(word.trim().toLowerCase()), 'PBKDF2', false, ['deriveBits']);
  return new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: b64(box.salt), iterations: box.it }, base, 256)); }
async function openBoard() {
  const box = await (await fetch('assets/board/lore.lock.json?v=' + Date.now())).json();
  let saved = null; try { saved = localStorage.getItem('pec-board-key'); } catch (e) {}
  if (saved) try { return done(await tryKey(b64(saved), box)); } catch (e) {}
  lockEl.hidden = false; const f = lockEl.querySelector('form'), inp = f.querySelector('input'), err = f.querySelector('.bd-err'); inp.focus();
  f.addEventListener('submit', async ev => { ev.preventDefault(); err.hidden = true;
    try { const raw = await derive(inp.value, box), j = await tryKey(raw, box); try { localStorage.setItem('pec-board-key', btoa(String.fromCharCode(...raw))); } catch (e) {} lockEl.hidden = true; done(j); }
    catch (e) { err.hidden = false; inp.select(); } });
}
function done(j) { lay(j); hum(); say('Your corner’s as you left it. Tap a card to follow its string. Tap the lamp to put it out.'); }

/* ---------- looking, walking, zooming ---------- */
let yaw = .35, pitch = -.06, tYaw = .35, tPitch = -.06, walkTo = null, down = null, fov = 62, tFov = 62;
cam.position.set(-1.2, EYE, 1.6);
const ray = new THREE.Raycaster(), v2 = new THREE.Vector2(), pts = new Map(); let pinch0 = null;
stage.addEventListener('pointerdown', e => { A(); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); stage.setPointerCapture(e.pointerId);
  if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch0 = { d: Math.hypot(a.x - b.x, a.y - b.y), fov: tFov }; down = null; return; }
  down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() }; });
stage.addEventListener('pointermove', e => { if (pts.has(e.pointerId)) pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (pinch0 && pts.size >= 2) { const [a, b] = [...pts.values()]; tFov = THREE.MathUtils.clamp(pinch0.fov * pinch0.d / Math.max(20, Math.hypot(a.x - b.x, a.y - b.y)), 12, 100); return; }
  if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = tFov / 62; tYaw = down.yaw + dx * .005 * k; tPitch = THREE.MathUtils.clamp(down.pitch + dy * .004 * k, -1.1, 1.1); });
function lift(e) { pts.delete(e.pointerId); if (pts.size < 2) pinch0 = null; }
stage.addEventListener('pointerup', e => { lift(e); if (down && down.moved < 8 && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY); down = null; });
stage.addEventListener('pointercancel', e => { lift(e); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); tFov = THREE.MathUtils.clamp(tFov * Math.exp(e.deltaY * .0012), 12, 100); }, { passive: false });
const turn = (h, t) => h + Math.round((t - h) / (2 * Math.PI)) * 2 * Math.PI;   // the short way round
if (window.StepBack) StepBack({ cam, min: 12, home: 62, max: 100, get: () => tFov, set: v => { tFov = v; },
  move: (x, z) => { walkTo = null; cam.position.set(THREE.MathUtils.clamp(x, -4.5, 4.5), EYE, THREE.MathUtils.clamp(z, BZ + 1, 3)); },
  reset: () => { walkTo = new THREE.Vector3(-1.2, EYE, 1.6); tFov = 62; tYaw = turn(.35, tYaw); tPitch = -.06; } });
function tapAt(cx, cy) {
  const r = stage.getBoundingClientRect(); v2.set((cx - r.left) / r.width * 2 - 1, -(cy - r.top) / r.height * 2 + 1); ray.setFromCamera(v2, cam);
  const hit = ray.intersectObjects(scene.children, true).find(h => h.object.visible !== false && !(h.object.isPoints)); if (!hit) return;
  let o = hit.object; while (o && !o.userData.tap) o = o.parent;
  if (o && o.userData.tap) { o.userData.tap(hit); return; }
  if (hit.object.userData.floor) walkTo = new THREE.Vector3(THREE.MathUtils.clamp(hit.point.x, -4.5, 4.5), EYE, THREE.MathUtils.clamp(hit.point.z, BZ + 1, 3));
}
let last = performance.now();
function frame(now) {
  const dt = Math.min(.1, (now - last) / 1000); last = now; const t = now / 1000;
  yaw += (tYaw - yaw) * .2; pitch += (tPitch - pitch) * .2; cam.rotation.set(pitch, yaw, 0);
  fov += (tFov - fov) * (calm ? 1 : .15); if (Math.abs(cam.fov - fov) > .01) { cam.fov = fov; cam.updateProjectionMatrix(); }
  if (walkTo) { cam.position.lerp(walkTo, calm ? 1 : 1 - Math.pow(.02, dt)); if (cam.position.distanceTo(walkTo) < .01) walkTo = null; }
  if (!calm) { motes.rotation.y = t * .01; heatLight.intensity = 2.7 + Math.sin(t * 3.1) * .2 + Math.sin(t * 7.3) * .1;
    steam.forEach((s, i) => { const p = (t * .25 + i / 3) % 1; s.position.y = .1 + p * .14; s.material.opacity = .16 * Math.sin(p * Math.PI); s.rotation.y = i * 1.1 + t * .3; }); }
  renderer.render(scene, cam); requestAnimationFrame(frame);
}
document.documentElement.classList.add('r3-ready');
requestAnimationFrame(frame);
openBoard().catch(err => { console.error(err); say('The board won’t come into focus. Try again in a moment.'); });
window.BD = { scene, cam, cards, pickCard, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; }, go(x, z) { cam.position.set(x, EYE, z); walkTo = null; }, fov(f) { tFov = fov = f; cam.fov = f; cam.updateProjectionMatrix(); } };

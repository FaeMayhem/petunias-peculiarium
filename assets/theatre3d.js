/* The Theatre (27 Dec 2026, Marie: "a small home screening room with one wall intended to be the screen. The wall on one side should
   have film reels kept in it. There should obviously be a booth or a table at the back with the projector. And on the fourth wall,
   perhaps there should be a table of snacks … a little popcorn machine, an old-fashioned one."). A phantasmagoria.
   Real 3D like Marie's room: the furniture is modelled (tools/props_theatre.py, PEC_GLB=1), the screen is a live picture from
   the Internet Archive (public-domain reels only, data/reels.json), the projector's beam flickers with the film. */
import * as THREE from './vendor/three/three.module.min.js';
import { GLTFLoader } from './vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/three/meshopt_decoder.module.js';
import { RoomEnvironment } from './vendor/three/RoomEnvironment.js';

const M = 'assets/3d/', V = '?v=1';
const W = 4.4, D = 4.2, H = 2.9, HX = W / 2, HZ = D / 2, EYE = 1.5;   // metres; the screen is on the front wall (-z)
const stage = document.getElementById('r3-stage'), bubble = document.getElementById('r3-say');
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---------- renderer, scene, camera ---------- */
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0a0608);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .25;
const cam = new THREE.PerspectiveCamera(70, 1, .02, 40); cam.position.set(0, EYE, .75); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.updateProjectionMatrix(); }
addEventListener('resize', size); size();

/* ---------- the shell: dark red walls with a dado, a plaster ceiling, a carpet ---------- */
function canvasTex(w, h, draw, repeat) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
  return t;
}
const wallTex = canvasTex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#3a1016'; g.fillRect(0, 0, w, h);                                        // oxblood paper above the dado
  for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(0,0,0,${Math.random() * .12})`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2); }
  g.strokeStyle = 'rgba(190,140,60,.16)'; g.lineWidth = 2;                                  // a faint fleur pattern
  for (let y = 40; y < h; y += 120) for (let x = (y / 120 % 2) * 60; x < w; x += 120) { g.beginPath(); g.moveTo(x, y - 18); g.quadraticCurveTo(x + 14, y, x, y + 18); g.quadraticCurveTo(x - 14, y, x, y - 18); g.stroke(); }
}, [2.2, 1]);
const dadoTex = canvasTex(1024, 256, (g, w, h) => {
  g.fillStyle = '#2a1a10'; g.fillRect(0, 0, w, h);
  for (let x = 0; x < w; x += 128) { g.fillStyle = '#1d110a'; g.fillRect(x + 8, 20, 112, h - 40); g.strokeStyle = '#4a3018'; g.lineWidth = 3; g.strokeRect(x + 14, 26, 100, h - 52); }
  for (let i = 0; i < 400; i++) { g.strokeStyle = `rgba(0,0,0,${Math.random() * .2})`; g.beginPath(); const x = Math.random() * w; g.moveTo(x, 0); g.lineTo(x + 4, h); g.stroke(); }
}, [2.2, 1]);
const carpetTex = canvasTex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#4a1418'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 20000; i++) { g.fillStyle = `rgba(${Math.random() < .5 ? 20 : 120},${Math.random() < .5 ? 10 : 70},${30},${Math.random() * .18})`; g.fillRect(Math.random() * w, Math.random() * h, 3, 3); }
  g.strokeStyle = 'rgba(200,160,70,.35)'; g.lineWidth = 6; g.strokeRect(60, 60, w - 120, h - 120); g.lineWidth = 2; g.strokeRect(90, 90, w - 180, h - 180);
  for (let y = 160; y < h - 120; y += 140) for (let x = 160; x < w - 120; x += 140) { g.beginPath(); g.arc(x, y, 22, 0, Math.PI * 2); g.stroke(); }
}, [1, 1]);
const wallMat = new THREE.MeshStandardMaterial({ map: wallTex, roughness: .95 }), dadoMat = new THREE.MeshStandardMaterial({ map: dadoTex, roughness: .5 });
const DADO = .95;
function wall(face, x, z, ry, len) {
  const g = new THREE.Group();
  const up = new THREE.Mesh(new THREE.PlaneGeometry(len, H - DADO), wallMat); up.position.y = DADO + (H - DADO) / 2; g.add(up);
  const lo = new THREE.Mesh(new THREE.PlaneGeometry(len, DADO), dadoMat); lo.position.y = DADO / 2; g.add(lo);
  const rail = new THREE.Mesh(new THREE.BoxGeometry(len, .05, .04), new THREE.MeshStandardMaterial({ color: 0x5a3a1a, roughness: .5 })); rail.position.set(0, DADO, .02); g.add(rail);
  const crown = new THREE.Mesh(new THREE.BoxGeometry(len, .08, .06), new THREE.MeshStandardMaterial({ color: 0x3a2412, roughness: .6 })); crown.position.set(0, H - .04, .03); g.add(crown);
  g.position.set(x, 0, z); g.rotation.y = ry; g.userData.face = face; g.traverse(o => { o.userData.face = face; }); scene.add(g); return g;
}
wall('front', 0, -HZ, 0, W); wall('back', 0, HZ, Math.PI, W); wall('left', -HX, 0, Math.PI / 2, D); wall('right', HX, 0, -Math.PI / 2, D);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ map: carpetTex, roughness: 1 }));
floor.rotation.x = -Math.PI / 2; floor.userData.floor = true; scene.add(floor);
const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), new THREE.MeshStandardMaterial({ color: 0x1c1512, roughness: 1 })); ceil.rotation.x = Math.PI / 2; ceil.position.y = H; scene.add(ceil);

/* ---------- light: two sconces turned low, the projector's beam, the popcorn lamp ---------- */
scene.add(new THREE.HemisphereLight(0x6a5050, 0x1a0c08, .35));
const sconces = [];
for (const [x, z] of [[-HX + .02, -.6], [HX - .02, -.6], [-HX + .02, 1.2], [HX - .02, 1.2]]) {
  const l = new THREE.PointLight(0xffb070, 2.2, 5, 1.8); l.position.set(x + (x < 0 ? .12 : -.12), 1.9, z); scene.add(l); sconces.push(l);
  const cup = new THREE.Mesh(new THREE.SphereGeometry(.09, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0xc89040, metalness: .8, roughness: .35, side: THREE.DoubleSide }));
  cup.position.set(x + (x < 0 ? .07 : -.07), 1.98, z); scene.add(cup);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(.12, .02, .02), new THREE.MeshStandardMaterial({ color: 0xc89040, metalness: .8, roughness: .35 })); arm.position.set(x + (x < 0 ? .04 : -.04), 1.86, z); scene.add(arm);
  const flame = new THREE.Mesh(new THREE.SphereGeometry(.025, 10, 8), new THREE.MeshBasicMaterial({ color: 0xffd090 })); flame.position.set(x + (x < 0 ? .06 : -.06), 1.92, z); scene.add(flame);
}

/* ---------- the screen on the front wall, with a frame, a valance and curtains ---------- */
const SW = 2.3, SH = SW * 3 / 4, SY = 1.55, SZ = -HZ + .06;
const screenCanvas = document.createElement('canvas'); screenCanvas.width = 640; screenCanvas.height = 480;
const sg = screenCanvas.getContext('2d');
function idleScreen(text) {
  sg.fillStyle = '#d9d3c4'; sg.fillRect(0, 0, 640, 480);
  for (let i = 0; i < 3000; i++) { sg.fillStyle = `rgba(0,0,0,${Math.random() * .06})`; sg.fillRect(Math.random() * 640, Math.random() * 480, 2, 2); }
  sg.fillStyle = '#2a1a10'; sg.font = 'italic 34px Georgia'; sg.textAlign = 'center';
  (text || 'THE THEATRE\n\na phantasmagoria\n\ntap the reel case').split('\n').forEach((l, i) => sg.fillText(l, 320, 170 + i * 40));
  screenTex.needsUpdate = true;
}
const screenTex = new THREE.CanvasTexture(screenCanvas); screenTex.colorSpace = THREE.SRGBColorSpace;
const screenMat = new THREE.MeshBasicMaterial({ map: screenTex, color: 0x5a5550 });   // dim until the projector runs
const screen = new THREE.Mesh(new THREE.PlaneGeometry(SW, SH), screenMat); screen.position.set(0, SY, SZ); screen.userData.screen = true; scene.add(screen);
idleScreen();
const frameMat = new THREE.MeshStandardMaterial({ color: 0x3a2412, roughness: .5 });
for (const [w, h, x, y] of [[SW + .16, .08, 0, SY + SH / 2 + .04], [SW + .16, .08, 0, SY - SH / 2 - .04], [.08, SH + .16, -SW / 2 - .04, SY], [.08, SH + .16, SW / 2 + .04, SY]]) {
  const f = new THREE.Mesh(new THREE.BoxGeometry(w, h, .06), frameMat); f.position.set(x, y, SZ - .01); scene.add(f);
}
const velvet = new THREE.MeshStandardMaterial({ color: 0x5a0e18, roughness: .9 });
for (const sx of [-1, 1]) {   // gathered curtains either side, in folds
  for (let k = 0; k < 6; k++) {
    const fold = new THREE.Mesh(new THREE.CylinderGeometry(.06, .07, SH + .5, 10), velvet);
    fold.position.set(sx * (SW / 2 + .16 + k * .08), SY, SZ + .02 + (k % 2) * .05); scene.add(fold);
  }
}
const valance = new THREE.Mesh(new THREE.BoxGeometry(SW + 1.3, .32, .14), velvet); valance.position.set(0, SY + SH / 2 + .28, SZ + .05); scene.add(valance);
for (let k = 0; k < 14; k++) { const t = new THREE.Mesh(new THREE.ConeGeometry(.03, .1, 8), new THREE.MeshStandardMaterial({ color: 0xc8a040, roughness: .4 })); t.position.set(-SW / 2 - .6 + k * (SW + 1.2) / 13, SY + SH / 2 + .08, SZ + .09); t.rotation.x = Math.PI; scene.add(t); }
// the sign above the valance
const signTex = canvasTex(1024, 160, (g, w, h) => { g.fillStyle = 'rgba(0,0,0,0)'; g.clearRect(0, 0, w, h); g.fillStyle = '#d8b86a'; g.font = 'italic 86px Georgia'; g.textAlign = 'center'; g.fillText('a phantasmagoria', w / 2, 112); });
const sign = new THREE.Mesh(new THREE.PlaneGeometry(2.2, .34), new THREE.MeshBasicMaterial({ map: signTex, transparent: true })); sign.position.set(0, SY + SH / 2 + .62, SZ + .01); scene.add(sign);

/* ---------- the projector's beam ---------- */
const beamMat = new THREE.MeshBasicMaterial({ color: 0xfff2d0, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
const beam = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 24, 1, true), beamMat); scene.add(beam);
const projLight = new THREE.SpotLight(0xfff0d0, 0, 9, .34, .6, 1); projLight.position.set(0, 1.25, HZ - .7); projLight.target = screen; scene.add(projLight);
const projGlow = new THREE.PointLight(0xffe0b0, 0, 2, 2); projGlow.position.set(0, 1.3, HZ - .7); scene.add(projGlow);
function aimBeam(from) {
  const to = new THREE.Vector3(0, SY, SZ), len = from.distanceTo(to);
  beam.scale.set(SW / 2 * .95, len, SH / 2 * .95); beam.position.copy(from).lerp(to, .5);
  beam.lookAt(to); beam.rotateX(Math.PI / 2);
}

/* ---------- things you can tap ---------- */
/* every thing you can tap is also a button for a keyboard or a screen reader, seen only when it has the focus; reaching it turns you to face it (as in the house) */
const things = document.createElement('nav'); things.className = 'th-things'; things.setAttribute('aria-label', 'Things in the room'); document.getElementById('r3-stage').after(things);
function tappable(obj, fn, label) { obj.traverse(o => { o.userData.tap = fn; });
  const b = document.createElement('button'); b.type = 'button'; b.textContent = label; b.addEventListener('click', () => fn());
  b.addEventListener('focus', () => { const c = new THREE.Box3().setFromObject(obj).getCenter(new THREE.Vector3()).sub(cam.position); const y = Math.atan2(c.x, -c.z); tYaw = y + Math.round((yaw - y) / (2 * Math.PI)) * 2 * Math.PI; tPitch = THREE.MathUtils.clamp(-Math.atan2(c.y, Math.hypot(c.x, c.z)), -1.2, 1.2); });
  things.append(b); }
let sayT = 0;
function say(t) { bubble.textContent = t; bubble.classList.add('on'); clearTimeout(sayT); sayT = setTimeout(() => bubble.classList.remove('on'), 5200); }
const pick = (k, l) => { let i = 0; try { i = +sessionStorage.getItem('th-' + k) || 0; sessionStorage.setItem('th-' + k, i + 1); } catch (e) {} return l[i % l.length]; };

/* ---------- the models ---------- */
const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
const cache = {};
function load(name) { return cache[name] || (cache[name] = loader.loadAsync(M + name + '.glb' + V).then(g => { g.scene.traverse(o => { if (o.isMesh) [].concat(o.material).forEach(m => { if (m.normalMap) { m.normalMap = null; m.needsUpdate = true; } }); }); return g.scene; })); }
function bounds(o) { return new THREE.Box3().setFromObject(o); }
async function place(name, x, y, z, ry = 0, opt = {}) {
  const src = await load(name), o = src.clone(true); o.rotation.y = ry; if (opt.scale) o.scale.setScalar(opt.scale);
  scene.add(o); o.updateMatrixWorld(true);
  const b = bounds(o), c = b.getCenter(new THREE.Vector3()); o.position.set(x - c.x, y - b.min.y, z - c.z);
  if (opt.against) { o.updateMatrixWorld(true); const b2 = bounds(o);
    if (opt.against === 'front') o.position.z += (-HZ + .02) - b2.min.z; if (opt.against === 'back') o.position.z += (HZ - .02) - b2.max.z;
    if (opt.against === 'left') o.position.x += (-HX + .02) - b2.min.x; if (opt.against === 'right') o.position.x += (HX - .02) - b2.max.x; }
  o.updateMatrixWorld(true); return o;
}

/* ---------- the reels ---------- */
let reels = [], reelOf = null, playing = null, video = null, vtex = null, lamp = false, fallback = null;
fetch('data/reels.json?v=' + Date.now(), { cache: 'no-store' }).then(r => r.json()).then(j => { reels = j.reels || []; }).catch(() => {});
async function mp4For(id) {
  const m = await (await fetch('https://archive.org/metadata/' + id)).json();
  const f = (m.files || []).filter(x => /\.(mp4|m4v)$/i.test(x.name)).map(x => ({ n: x.name, s: +x.size || 0, h: /h\.?264/i.test(x.format || '') }));
  f.sort((a, b) => (b.h - a.h) || (a.s - b.s));   // the h.264 transfer, smallest first: it has to stream into a browser
  const best = f.find(x => x.h) || f[0]; if (!best) return null;
  return 'https://archive.org/download/' + id + '/' + encodeURIComponent(best.n).replace(/%2F/g, '/');
}
function stopFilm() {
  if (video) { try { video.pause(); } catch (e) {} video.src = ''; video.load(); video = null; }
  if (fallback) { fallback.remove(); fallback = null; }
  playing = null; lamp = false; screenMat.map = screenTex; screenMat.color.set(0x5a5550); screenMat.needsUpdate = true; idleScreen();
  document.body.classList.remove('th-rolling'); updateCard();
}
async function playReel(r) {
  stopFilm(); playing = r; lamp = true; document.body.classList.add('th-rolling');
  idleScreen('reel ' + (reels.indexOf(r) + 1) + '\n\n' + r.title.toUpperCase() + '\n\nthreading…'); updateCard();
  clack();
  let url = null; try { url = await mp4For(r.id); } catch (e) {}
  if (!url || playing !== r) { if (playing === r) { say('That can is empty. The Archive has mislaid the reel. Try another.'); stopFilm(); } return; }
  video = document.createElement('video'); video.crossOrigin = 'anonymous'; video.playsInline = true; video.preload = 'auto'; video.src = url;
  vtex = new THREE.VideoTexture(video); vtex.colorSpace = THREE.SRGBColorSpace;
  video.addEventListener('playing', () => { if (playing !== r) return; screenMat.map = vtex; screenMat.color.set(0xffffff); screenMat.needsUpdate = true; say(r.title + ' (' + r.year + '). ' + r.note); }, { once: true });
  video.addEventListener('ended', () => { if (playing === r) { say('The end. The reel flaps round twice and stops.'); stopFilm(); } });
  video.addEventListener('error', () => {   // a browser that will not paint a cross-site video onto the screen gets it in a plain frame instead
    if (playing !== r) return;
    fallback = document.createElement('div'); fallback.className = 'th-fallback';
    fallback.innerHTML = '<video controls autoplay playsinline src="' + url + '"></video><button type="button">Back to the room</button>';
    fallback.querySelector('button').addEventListener('click', stopFilm); document.body.appendChild(fallback);
  });
  try { await video.play(); } catch (e) { say('Tap the screen to start the reel.'); }
}
const card = document.getElementById('th-card'), cardList = document.getElementById('th-list'), cardNow = document.getElementById('th-now');
let cameFrom = null;   // what had the focus when the case was opened: it goes back there
function openCard() {
  if (!card.classList.contains('on')) cameFrom = document.activeElement;
  cardList.innerHTML = reels.map((r, i) => '<li><button type="button" data-i="' + i + '"' + (playing === r ? ' class="on"' : '') + '><b>' + r.title + '</b> <span>' + r.year + ' · ' + r.from + '</span><em>' + r.note + '</em></button></li>').join('');
  cardList.querySelectorAll('button').forEach(b => b.addEventListener('click', () => { playReel(reels[+b.dataset.i]); card.classList.remove('on'); }));
  updateCard(); card.classList.add('on'); card.scrollTop = 0; const first = cardList.querySelector('button'); if (first) first.focus({ preventScroll: true });
}
function updateCard() { cardNow.textContent = playing ? 'Now showing: ' + playing.title + ' (' + playing.year + ')' : 'Nothing threaded.'; cardList.querySelectorAll('button').forEach(b => b.classList.toggle('on', reels[+b.dataset.i] === playing)); }
document.getElementById('th-close').addEventListener('click', () => { card.classList.remove('on'); if (cameFrom && cameFrom.isConnected) cameFrom.focus({ preventScroll: true }); });
document.getElementById('th-stop').addEventListener('click', () => { stopFilm(); card.classList.remove('on'); say('The lamp goes out. The reel ticks as it cools.'); });
document.getElementById('th-roku').addEventListener('click', () => { say('On a Roku, the same reels play through Roku Link: Vault, then search the title.'); });

let actx = null;
function clack() {   // the projector's clatter: a short run of ticks, made here
  try { actx = actx || new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return; }
  const t0 = actx.currentTime, buf = actx.createBuffer(1, actx.sampleRate * 1.6, actx.sampleRate), d = buf.getChannelData(0);
  for (let p = 0; p < 38; p++) { const at = Math.floor(p / 24 * actx.sampleRate); for (let j = 0; j < 160 && at + j < d.length; j++) d[at + j] += (Math.random() * 2 - 1) * .35 * Math.exp(-j / 30); }
  const src = actx.createBufferSource(), f = actx.createBiquadFilter(), g = actx.createGain();
  src.buffer = buf; f.type = 'bandpass'; f.frequency.value = 1800; g.gain.value = .5; src.connect(f).connect(g).connect(actx.destination); src.start(t0);
}

/* ---------- furnish ---------- */
(async () => {
  const rc = await place('reelcase', -HX + .3, 0, -.3, Math.PI / 2, { against: 'left' });
  tappable(rc, openCard, 'The reel case: choose a film');
  const pj = await place('projector', 0, 0, HZ - .55, 0, { against: 'back', scale: 1.25 });
  const pb = bounds(pj); projLight.position.set(0, pb.max.y - .22, pb.min.z + .35); projGlow.position.copy(projLight.position); aimBeam(projLight.position.clone().add(new THREE.Vector3(0, 0, -.3)));
  tappable(pj, () => { if (playing) { say(pick('pj', ['The lamp house is hot enough to cook on. Don’t.', 'Thirty-five millimetres of somebody’s nightmare, going past at sixteen a second.'])); if (video && video.paused) video.play(); } else openCard(); }, 'The projector');
  const pc = await place('popcorn', HX - .5, 0, -.5, -Math.PI / 2, { against: 'right' });
  tappable(pc, () => say(pick('pop', ['Popcorn. Five cents in 1912, and the machine was the price of a horse. Take a bag.', 'The kettle sticks. Everything in this house sticks.', 'My grandmother said the smell was the only honest thing about the pictures.'])), 'The popcorn machine');
  const st = await place('snacktable', HX - .5, 0, .7, -Math.PI / 2, { against: 'right' });
  tappable(st, () => say(pick('snack', ['Humbugs and port. The port is older than the films.', 'Take a humbug. They outlast everything, including teeth.'])), 'Humbugs and port');
  const c1 = await place('theatrechair', -.5, 0, .35, Math.PI), c2 = await place('theatrechair', .5, 0, .35, Math.PI);
  const sit = (x) => () => { walkTo = new THREE.Vector3(x, EYE - .35, .55); tYaw = 0; tPitch = .06; say(pick('sit', ['Velvet. Mind the springs.', 'The best seat is whichever one the cat isn’t in.'])); };
  tappable(c1, sit(-.5), 'The left-hand seat'); tappable(c2, sit(.5), 'The right-hand seat');
  tappable(screen, () => { if (!playing) return openCard(); if (video) { if (video.paused) { video.play(); say('…and on.'); } else { video.pause(); say('Held. The frame burns a little if you leave it.'); } } }, 'The screen');
  document.documentElement.classList.add('r3-ready');
})();

/* ---------- looking and walking (as Marie's room) ---------- */
let yaw = 0, pitch = .05, tYaw = 0, tPitch = .05, fov = 70, walkTo = null;
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
const ptrs = new Map(); let down = null, pinch0 = 0, fov0 = fov;
stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptrs.size === 1) down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch, moved: 0, t: performance.now() };
  if (ptrs.size === 2) { const [p, q] = [...ptrs.values()]; pinch0 = Math.hypot(p[0] - q[0], p[1] - q[1]); fov0 = fov; down = null; } });
stage.addEventListener('pointermove', e => { if (!ptrs.has(e.pointerId)) return; ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptrs.size === 2) { const [p, q] = [...ptrs.values()]; fov = THREE.MathUtils.clamp(fov0 * pinch0 / Math.max(20, Math.hypot(p[0] - q[0], p[1] - q[1])), 30, 105); return; }
  if (!down) return; const dx = e.clientX - down.x, dy = e.clientY - down.y; down.moved = Math.max(down.moved, Math.hypot(dx, dy));
  const k = cam.fov / stage.clientHeight * Math.PI / 180; tYaw = down.yaw - dx * k; tPitch = THREE.MathUtils.clamp(down.pitch - dy * k, -1.2, 1.2); });
function up(e) { ptrs.delete(e.pointerId); if (down && down.moved < 8 && performance.now() - down.t < 600) tapAt(e.clientX, e.clientY); down = null; }
stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', e => { ptrs.delete(e.pointerId); down = null; });
stage.addEventListener('wheel', e => { e.preventDefault(); fov = THREE.MathUtils.clamp(fov + e.deltaY * .03, 30, 105); }, { passive: false });
if (window.StepBack) StepBack({ cam, min: 30, home: 70, max: 105, get: () => fov, set: v => { fov = v; },
  move: (x, z) => { walkTo = null; cam.position.set(THREE.MathUtils.clamp(x, -HX + .3, HX - .3), EYE, THREE.MathUtils.clamp(z, -HZ + .3, HZ - .3)); },
  reset: () => { walkTo = new THREE.Vector3(0, EYE, .75); fov = 70; tYaw = 0; tPitch = .05; } });
// the arrow keys, the same as everywhere else in the house: left and right turn, up and down walk
addEventListener('keydown', e => { if (!/^Arrow/.test(e.key) || (e.target.closest && e.target.closest('input,select,textarea,[role=slider]')) || card.classList.contains('on')) return; e.preventDefault();
  if (e.key === 'ArrowLeft') tYaw -= .12; else if (e.key === 'ArrowRight') tYaw += .12;
  else { const d = e.key === 'ArrowUp' ? .5 : -.5, at = walkTo || cam.position; walkTo = new THREE.Vector3(THREE.MathUtils.clamp(at.x + Math.sin(tYaw) * d, -HX + .3, HX - .3), EYE, THREE.MathUtils.clamp(at.z - Math.cos(tYaw) * d, -HZ + .3, HZ - .3)); } });
function tapAt(cx, cy) {
  const r = stage.getBoundingClientRect(); ndc.set((cx - r.left) / r.width * 2 - 1, -((cy - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(ndc, cam); const hit = ray.intersectObjects(scene.children, true).find(h => h.object !== beam); if (!hit) return;
  if (hit.object.userData.floor) { walkTo = new THREE.Vector3(THREE.MathUtils.clamp(hit.point.x, -HX + .3, HX - .3), EYE, THREE.MathUtils.clamp(hit.point.z, -HZ + .3, HZ - .3)); return; }
  if (hit.object.userData.tap) hit.object.userData.tap(hit);
}

const clock = new THREE.Clock();
function frame() {
  const dt = Math.min(clock.getDelta(), .05), ease = calm ? 1 : 1 - Math.pow(.0005, dt);
  if (walkTo) { cam.position.lerp(walkTo, calm ? 1 : 1 - Math.pow(.02, dt)); if (cam.position.distanceTo(walkTo) < .01) walkTo = null; }
  cam.fov += (fov - cam.fov) * ease; cam.updateProjectionMatrix();
  yaw += (tYaw - yaw) * ease; pitch += (tPitch - pitch) * ease; cam.rotation.set(-pitch, -yaw, 0);
  const on = lamp ? (calm ? 1 : .86 + .14 * Math.sin(performance.now() / 41) * Math.sin(performance.now() / 97)) : 0;
  beamMat.opacity = .09 * on; projLight.intensity = 14 * on; projGlow.intensity = 1.6 * on;
  sconces.forEach(l => { l.intensity = (lamp ? .7 : 2.2) * (calm ? 1 : .96 + .04 * Math.sin(performance.now() / 300 + l.position.z)); });
  if (vtex && video && !video.paused) vtex.needsUpdate = true;
  renderer.render(scene, cam); requestAnimationFrame(frame);
}
frame();
window.R3 = { scene, cam, bounds, playReel, stopFilm, openCard, reels: () => reels, look(y, p) { tYaw = yaw = y; tPitch = pitch = p; }, go(x, z) { cam.position.set(x, EYE, z); walkTo = null; } };

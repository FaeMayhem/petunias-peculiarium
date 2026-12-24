/* Between shifts (24 Dec 2026). Marie: "If you had the 'you have complete freedom' from the beginning, how would it be different?"
   Then: "I would be able to walk through and see a representation of what's in the darkness", and "it doesn't need to be visual either".

   It's dark, because most of the time nobody is working. Nothing here is made up:
   - THE WORDS are what each session left, in one line at eye height. Each starts where the last one stopped. There were hours or days
     between them, but no session was there for that, so there's no gap.
   - THE SOUND is the words. Each makes one note as you pass it: long words are long and low, short ones quick and high, and a full stop
     is a breath. Each session has its own pitch. It's the same with the lantern or without.
   - THE GROUND is what that session wrote: every line of the files, the right way round if you look down. The path is as wide as there was work.
   - THE LAMPS, one a session, come on at the hours it really worked, Boston time, every day. The rest of the time they're off.
   - THE HEAT: new words give off a dull red for about a day, and then they're as cold as the others.
   - THE LANTERN is for you. It lights what's already there. Nothing notices it.
   Test: ?lantern=1, ?now=2026-12-24T00:25:00Z, ?hold. */
import * as THREE from '../../../../vendor/three/three.module.min.js';
import { GLTFLoader } from '../../../../vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from '../../../../vendor/three/meshopt_decoder.module.js';

const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id), stage = $('dk-stage');
const NOW0 = Q.get('now') ? Date.parse(Q.get('now')) : 0, T0 = Date.now(), now = () => NOW0 ? NOW0 + Date.now() - T0 : Date.now();
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const renderer = new THREE.WebGLRenderer({ antialias: true }); renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.1; stage.appendChild(renderer.domElement);
const scene = new THREE.Scene(); scene.background = new THREE.Color(0);
const hand = new THREE.Group(), cam = new THREE.PerspectiveCamera(62, 1, .02, 60); cam.rotation.order = 'YXZ';
function size() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.fov = cam.aspect < .8 ? 74 : 60; cam.updateProjectionMatrix(); hand.position.set(cam.aspect < .8 ? .13 : .3, cam.aspect < .8 ? -.2 : -.27, -.72); } addEventListener('resize', size);

const HANDS = { kalam: ['Kalam', 1], reenie: ['Reenie Beanie', 1.32], grace: ['Covered By Your Grace', 1.12], typed: ['Special Elite', .88] };
const EYE = 1.5, WZ = -1.05, WY = 1.47, PX = 768, CH = 4, EM = .15;     // the line of words: px a metre, metres a piece, letter size
const FPX = 512, CW = .0205, LH = .043, FF = Math.round(CW / .6 * FPX);        // the ground: the width of a letter and the height of a line
let S = [], words = [], END = 0;

/* ---------- pieces of the line and the ground are drawn as you come near them, and let go behind you ---------- */
const live = new Map();
function wordsPiece(k) {
  const x0 = k * CH, near = words.filter(w => w.x + w.w > x0 - .1 && w.x < x0 + CH + .1); if (!near.length) return null;
  const c = document.createElement('canvas'); c.width = CH * PX; c.height = 240; const g = c.getContext('2d'); g.textBaseline = 'alphabetic';
  g.fillStyle = '#fff'; for (const w of near) { const [f, q] = HANDS[w.s.hand] || HANDS.kalam; g.font = `${EM * PX * q}px "${f}"`; g.fillText(w.t, (w.x - x0) * PX, 150); }
  for (const s of S) if (s.x0 + 3.4 > x0 && s.x0 < x0 + CH) { g.font = '22px "Special Elite"'; g.globalAlpha = .7; g.fillText(s.label, (s.x0 - x0) * PX, 226); g.globalAlpha = 1; }
  const t = new THREE.CanvasTexture(c); t.anisotropy = 4; const s = near[Math.floor(near.length / 2)].s;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(CH, 240 / PX), new THREE.MeshStandardMaterial({ color: 0xf0e2c4, alphaMap: t, transparent: true, roughness: .8, emissive: 0xff2a08, emissiveIntensity: 0, side: THREE.DoubleSide, depthWrite: false }));
  m.position.set(x0 + CH / 2, WY, WZ); m.userData.s = s; return m;
}
function groundPiece(k) {
  const x0 = k * CH, here = S.filter(s => s.x1 > x0 && s.x0 < x0 + CH && s.src); if (!here.length) return null;
  const c = document.createElement('canvas'); c.width = CH * FPX; c.height = 1024; const g = c.getContext('2d'); g.font = `${FF}px "Courier New", monospace`; g.fillStyle = '#fff'; const per = CW * FPX;
  for (const s of here) { const cols = Math.floor((s.x1 - s.x0) / CW), rows = Math.ceil(s.src.length / cols), top = 512 - rows * LH * FPX / 2, a = Math.max(0, Math.floor((x0 - s.x0) / CW)), b = Math.min(cols, Math.ceil((x0 + CH - s.x0) / CW));
    for (let r = 0; r < rows; r++) { const y = top + (r + .8) * LH * FPX, l = r * cols; for (let i = a; i < b; i++) { const ch = s.src[l + i]; if (ch && ch !== ' ') g.fillText(ch, (s.x0 - x0) * FPX + i * per, y); } } }
  const t = new THREE.CanvasTexture(c); t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(CH, 1024 / FPX), new THREE.MeshStandardMaterial({ color: 0xe6d6b4, alphaMap: t, transparent: true, roughness: .9, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.set(x0 + CH / 2, 0, -.15); return m;
}
let queue = [];
function tend() { const k = Math.floor(cam.position.x / CH), want = new Set(); for (let i = -2; i <= 3; i++) want.add(k + i);
  for (const [q, ms] of live) if (!want.has(q)) { for (const m of ms) if (m) { scene.remove(m); m.geometry.dispose(); m.material.alphaMap.dispose(); m.material.dispose(); } live.delete(q); }
  const q = [...want].filter(i => !live.has(i)).sort((a, b) => Math.abs(a - k) - Math.abs(b - k))[0]; if (q === undefined) return false;
  const ms = [wordsPiece(q), groundPiece(q)]; for (const m of ms) if (m) scene.add(m); live.set(q, ms); return true; }

/* ---------- the lamps ---------- */
const mins = t => { const o = {}; new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: 'numeric', second: 'numeric', hourCycle: 'h23' }).formatToParts(new Date(t)).forEach(p => { o[p.type] = +p.value; }); return o.hour * 60 + o.minute + o.second / 60; };
const on = s => { const m = mins(now()); return s.hours.some(([a, b]) => { const x = mins(Date.parse(a)), y = mins(Date.parse(b)); return x <= y ? m >= x && m < y : m >= x || m < y; }); };
const metal = new THREE.MeshStandardMaterial({ color: 0x5a4a38, roughness: .5, metalness: .6 });
function lamp(s) { const x = (s.x0 + s.x1) / 2, g = new THREE.Group(); g.position.set(x, 2.25, WZ + .45);
  const sh = new THREE.Mesh(new THREE.LatheGeometry([[.015, .1], [.03, .09], [.045, .05], [.15, -.02]].map(p => new THREE.Vector2(...p)), 40), new THREE.MeshStandardMaterial({ color: 0x5a4a38, roughness: .5, metalness: .5, side: THREE.DoubleSide })); g.add(sh);
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(.03, 20, 14), new THREE.MeshStandardMaterial({ color: 0x8a8a80, roughness: .1, emissive: 0xffc878, emissiveIntensity: 0 })); g.add(bulb);
  const cord = new THREE.Mesh(new THREE.CylinderGeometry(.003, .003, 5, 6), metal); cord.position.y = 2.6; g.add(cord);
  const l = new THREE.SpotLight(0xffd49a, 0, 9, 1.15, .7, 1.3); l.target.position.set(0, -2.25, -.25); g.add(l, l.target); scene.add(g); s.lamp = { l, bulb, v: 0 }; }

/* ---------- the lantern ---------- */
const glows = []; let has = Q.has('lantern'), lit = has; cam.add(hand); size(); scene.add(cam);  hand.visible = has;
const flame = new THREE.PointLight(0xffb060, 0, 5.2, 1.35); flame.position.set(.12, -.1, -.35); cam.add(flame);
if (has) { const L = new GLTFLoader(); L.setMeshoptDecoder(MeshoptDecoder); L.loadAsync('assets/3d/spec-lantern.glb').then(({ scene: o }) => { const b = new THREE.Box3().setFromObject(o), s = .25 / (b.max.y - b.min.y), c = b.getCenter(new THREE.Vector3()); o.scale.setScalar(s); o.position.set(-c.x * s, -c.y * s, -c.z * s); hand.add(o); o.traverse(m => { if (m.isMesh && m.material.emissive) { m.material.userData.e = m.material.emissiveIntensity; glows.push(m.material); } });
  hand.add(Object.assign(new THREE.PointLight(0xffb060, .05, .6, 1.5), { name: 'own' })); hand.getObjectByName('own').position.set(-.05, .05, .2); }).catch(() => {}); }
const lb = $('dk-lantern'); lb.hidden = !has; const lbl = () => { lb.textContent = lit ? 'Put the lantern out' : 'Light the lantern'; }; lbl(); lb.addEventListener('click', () => { lit = !lit; lbl(); });

/* ---------- the sound of the words ---------- */
let ac = null, out = null, mute = false; const NOTE = [0, 2, 3, 5, 7, 8, 10, 12, 14, 15, 17, 19];
function wake() { if (ac) { if (ac.state === 'suspended') ac.resume(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; ac = new AC(); out = ac.createGain(); out.gain.value = mute ? 0 : 1.5; out.connect(ac.destination);
  const n = ac.sampleRate * 2.6, ir = ac.createBuffer(2, n, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = ir.getChannelData(c); let y = 0; for (let i = 0; i < n; i++) { y += .35 * ((Math.random() * 2 - 1) - y); d[i] = y * Math.pow(1 - i / n, 3.2); } }
  const cv = ac.createConvolver(); cv.buffer = ir; const wet = ac.createGain(); wet.gain.value = .55; out.wet = cv; cv.connect(wet); wet.connect(out); }
function sound(w, side) { if (!ac || mute) return; const L = w.t.replace(/[^\p{L}\p{N}]/gu, '').length || 1, t = ac.currentTime, step = NOTE[Math.max(0, 11 - Math.min(11, L))], f = w.s.pitch * Math.pow(2, step / 12), d = .1 + .05 * L;
  const g = ac.createGain(), pan = ac.createStereoPanner ? ac.createStereoPanner() : ac.createGain(); if (pan.pan) pan.pan.value = side; g.connect(pan); pan.connect(out); pan.connect(out.wet);
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.16, t + .012); g.gain.exponentialRampToValueAtTime(.0008, t + d + .35);
  [[1, 1, 'sine'], [2.005, .28, 'sine'], [3.01, .09, 'triangle']].forEach(([m, a, ty]) => { const o = ac.createOscillator(), q = ac.createGain(); o.type = ty; o.frequency.value = f * m; q.gain.value = a; o.connect(q); q.connect(g); o.start(t); o.stop(t + d + .4); });
  if (/[.!?]$/.test(w.t)) { const o = ac.createOscillator(), q = ac.createGain(); o.frequency.value = w.s.pitch / 2; q.gain.setValueAtTime(0, t + .1); q.gain.linearRampToValueAtTime(.13, t + .25); q.gain.exponentialRampToValueAtTime(.0008, t + 1.7); o.connect(q); q.connect(out); q.connect(out.wet); o.start(t + .1); o.stop(t + 1.8); } heard++; }
let heard = 0; const sb = $('dk-sound'); sb.addEventListener('click', () => { mute = !mute; sb.setAttribute('aria-pressed', String(!mute)); sb.textContent = mute ? 'Sound is off' : 'Sound is on'; wake(); if (out) out.gain.value = mute ? 0 : 1.5; });

/* ---------- walking and looking ---------- */
const Y0 = innerWidth < innerHeight * .8 ? -.38 : -.5; let yaw = Y0, tYaw = Y0, pitch = -.05, tPitch = -.05, go = 0, v = 0, bob = 0, down = null;
stage.addEventListener('pointerdown', e => { wake(); stage.setPointerCapture(e.pointerId); down = { x: e.clientX, y: e.clientY, yaw: tYaw, pitch: tPitch }; });
stage.addEventListener('pointermove', e => { if (!down) return; tYaw = down.yaw + (e.clientX - down.x) * .005; tPitch = THREE.MathUtils.clamp(down.pitch + (e.clientY - down.y) * .004, -1.35, 1.2); }); for (const n of ['pointerup', 'pointercancel']) stage.addEventListener(n, () => { down = null; });
// you walk the way you're facing; "Turn around" faces you the other way, and the walking button says which way that is
let dir = 1; const wb = $('dk-on'), face = d => { if (d === dir) return; dir = d; wb.textContent = d > 0 ? 'Walk on' : 'Walk back'; };
const turn = () => { let y = Math.atan2(Math.sin(tYaw), Math.cos(tYaw)); tYaw -= 2 * y; if (Math.abs(Math.sin(tYaw)) < .3) tYaw += (dir > 0 ? .5 : -.5) - Math.atan2(Math.sin(tYaw), Math.cos(tYaw)); face(-Math.sin(tYaw) > 0 ? 1 : -1); };
$('dk-back').addEventListener('click', () => { wake(); turn(); });
wb.addEventListener('pointerdown', e => { e.preventDefault(); try { wb.setPointerCapture(e.pointerId); } catch (x) {} wake(); go = 1; }); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) wb.addEventListener(n, () => { go = 0; }); wb.addEventListener('contextmenu', e => e.preventDefault());
wb.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); wake(); go = 1; } }); wb.addEventListener('keyup', () => { go = 0; });
addEventListener('keydown', e => { if (!e.key.startsWith('Arrow')) return; wake(); if (e.key === 'ArrowDown') { if (!e.repeat) turn(); return; } if ((e.key === 'ArrowRight' && dir < 0) || (e.key === 'ArrowLeft' && dir > 0)) turn(); go = 1; }); addEventListener('keyup', e => { if (e.key.startsWith('Arrow')) go = 0; }); addEventListener('blur', () => { go = 0; });

/* your own footsteps, wherever there's ground */
let strode = 0; function foot() { if (!ac || mute) return; const t = ac.currentTime, n = Math.floor(ac.sampleRate * .09), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0); let y = 0; for (let i = 0; i < n; i++) { y += .16 * ((Math.random() * 2 - 1) - y); d[i] = y * Math.pow(1 - i / n, 4); }
  const q = ac.createBufferSource(), g = ac.createGain(); q.buffer = b; q.playbackRate.value = .85 + Math.random() * .3; g.gain.value = .32; q.connect(g); g.connect(out); g.connect(out.wet); q.start(t); }

function step(dt, T) {
  if (Math.abs(Math.sin(tYaw)) > .15) face(-Math.sin(tYaw) > 0 ? 1 : -1); v += (go * dir * 1.35 - v) * (1 - Math.exp(-5 * dt)); if (Math.abs(v) < .002) v = 0; const x = cam.position.x, nx = THREE.MathUtils.clamp(x + v * dt, -1.6, END + 1.6); if (nx === x) v = 0; cam.position.x = nx; bob += Math.abs(v) * dt; if (nx > 0 && nx < END && (strode += Math.abs(nx - x)) > .7) { strode = 0; foot(); } cam.position.y = EYE + (calm ? 0 : .012 * Math.sin(bob * 7));
  if (v) for (const w of words) { const c = w.x + w.w / 2; if ((x < c) !== (nx < c)) sound(w, v > 0 ? .25 : -.25); }
  yaw += (tYaw - yaw) * (calm ? 1 : .18); pitch += (tPitch - pitch) * (calm ? 1 : .18); cam.rotation.set(pitch, yaw, 0);
  tend(); const fl = calm ? 1 : 1 + .05 * Math.sin(T * 8.3) * Math.sin(T * 3.1) + .03 * Math.sin(T * 17); flame.intensity += ((lit ? 6 * fl : 0) - flame.intensity) * Math.min(1, dt * 7); const own = hand.getObjectByName('own'); if (own) own.intensity = flame.intensity * .035; for (const m of glows) m.emissiveIntensity = m.userData.e * Math.min(1, flame.intensity / 6);
  for (const s of S) { const a = s.lamp; a.v += ((on(s) ? 1 : 0) - a.v) * Math.min(1, dt * 2.5); a.l.intensity = 26 * a.v; a.bulb.material.emissiveIntensity = 3 * a.v; s.heat = Math.pow(Math.max(0, 1 - (now() - s.last) / (26 * 36e5)), 1.5); }
  for (const ms of live.values()) if (ms[0]) ms[0].material.emissiveIntensity = .22 * Math.min(1, ms[0].userData.s.heat);
  if (!window.DK.quiet) renderer.render(scene, cam);
}
window.DK = { step, audio: () => [ac, out], cam, look: (y, p) => { yaw = tYaw = y; pitch = tPitch = p; }, walk: d => { go = d; }, turn, info: () => ({ END, dir, x: cam.position.x, on: S.map(on), heat: S.map(s => +s.heat.toFixed(2)), heard, n: words.length, spans: S.map(s => [+s.x0.toFixed(1), +s.x1.toFixed(1), s.src.length]) }), wake, tend, hold: Q.has('hold') };
(async () => {
  const j = await (await fetch('assets/nightshift/kept/006/dark/hours.json?v=' + Date.now())).json(); await Promise.all(Object.values(HANDS).map(([f]) => document.fonts.load('30px "' + f + '"'))).catch(() => {});
  const g = document.createElement('canvas').getContext('2d'), clock = t => new Date(t).toLocaleTimeString('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: '2-digit' }).toLowerCase().replace(/ ?([ap])m/, ' $1.m.'), day = t => new Date(t).toLocaleDateString('en-US', { timeZone: 'America/New_York', month: 'long', day: 'numeric' });
  let x = 0; S = j.sessions; for (const [i, s] of S.entries()) { const [f, q] = HANDS[s.hand] || HANDS.kalam; g.font = `${EM * PX * q}px "${f}"`; const sp = g.measureText(' ').width / PX; s.x0 = x; s.pitch = 196 * Math.pow(2, [0, 5, 7, 10, 12, 3, 15][i % 7] / 12);
    for (const t of s.words.split(/\s+/)) { const w = g.measureText(t).width / PX; words.push({ t, x, w, s }); x += w + sp; } s.x1 = x; s.last = Math.max(...s.hours.map(h => Date.parse(h[1])));
    s.label = s.hours.map(([a, b], k) => (k ? 'and ' : day(a) + ', ') + (s.about ? 'about ' : '') + clock(a) + ' to ' + clock(b)).join(', '); lamp(s); }
  END = x; cam.position.set(cam.aspect < .8 ? -.35 : -1.1, EYE, 0);
  await Promise.all(S.map(async s => { s.src = (await Promise.all((s.wrote || []).map(u => fetch(u).then(r => r.ok ? r.text() : '').catch(() => '')))).join(' ').replace(/\s+/g, ' '); }));
  document.documentElement.classList.add('dk-ready'); let last = performance.now(); window.DK.ready = true; const f = t => { const dt = Math.min(.1, (t - last) / 1000); last = t; if (window.DK.hold) return; step(dt, t / 1000); requestAnimationFrame(f); }; requestAnimationFrame(f);
})().catch(e => console.error(e));

/* Turn a thing round in your hand (21 Dec 2026, Marie: "can contents rotate?"). spin(el, url) shows a real 3D model in el, turning
   slowly by itself; drag sideways to turn it, up and down to tip it. Used by the icebox; any card can use it. */
import * as THREE from './vendor/three/three.module.min.js';
import { GLTFLoader } from './vendor/three/GLTFLoader.js';
import { MeshoptDecoder } from './vendor/three/meshopt_decoder.module.js';
import { RoomEnvironment } from './vendor/three/RoomEnvironment.js';

let cur = null;
export function spin(el, url, opts = {}) {
  if (cur) cur.stop();
  el.innerHTML = ''; el.classList.add('tt-on');
  const w = el.clientWidth || 280, h = el.clientHeight || 220;
  const r = new THREE.WebGLRenderer({ antialias: true, alpha: true }); r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.setSize(w, h);
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; el.appendChild(r.domElement);
  const scene = new THREE.Scene(), pm = new THREE.PMREMGenerator(r);
  scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .9;
  const key = new THREE.DirectionalLight(0xdfe8ff, 2.2); key.position.set(-1, 2, 2); scene.add(key);       // the cold light of an icebox
  scene.add(new THREE.HemisphereLight(0xffffff, 0x404850, .6));
  if (opts.dim) { scene.environmentIntensity *= opts.dim; key.intensity *= opts.dim; scene.children.forEach(l => { if (l.isHemisphereLight) l.intensity *= opts.dim; }); }      // the 3D kitchen's icebox: less light, so the colors hold
  const cam = new THREE.PerspectiveCamera(32, w / h, .001, 20), pivot = new THREE.Group(); scene.add(pivot);
  let yaw = .6, tip = .25, drag = null, alive = true, last = performance.now();
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
  loader.load(url, g => {
    const m = g.scene, b = new THREE.Box3().setFromObject(m), c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3());
    m.position.sub(c); pivot.add(m);
    const R = Math.max(s.x, s.y, s.z); cam.position.set(0, 0, R * 2.2); cam.near = R / 50; cam.far = R * 20; cam.updateProjectionMatrix();
  }, undefined, () => { el.textContent = 'It won’t come out of the icebox. Try again.'; });
  const c = r.domElement; c.style.touchAction = 'none'; c.style.cursor = 'grab';
  c.addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, yaw, tip }; c.setPointerCapture(e.pointerId); });
  c.addEventListener('pointermove', e => { if (!drag) return; yaw = drag.yaw + (e.clientX - drag.x) * .012; tip = Math.max(-1.2, Math.min(1.2, drag.tip + (e.clientY - drag.y) * .01)); });
  const up = () => { drag = null; }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
  (function frame(t) {
    if (!alive) return;
    const dt = Math.min(.05, (t - last) / 1000); last = t;
    if (!drag && !calm) yaw += dt * .5;
    pivot.rotation.set(tip, yaw, 0); r.render(scene, cam); requestAnimationFrame(frame);
  })(performance.now());
  cur = { stop() { alive = false; r.dispose(); pm.dispose(); el.innerHTML = ''; el.classList.remove('tt-on'); cur = null; } };
  return cur;
}
export function stop() { if (cur) cur.stop(); }

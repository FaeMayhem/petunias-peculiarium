/* A spare bell rope, coiled and hung up the way ringers leave them (24 Dec 2026). */
import { ropes } from '../bells/rope.js';
export async function build({ THREE, group, tappable, say, floorY }) {
  const T = 7, P = []; for (let i = 0; i <= T * 24; i++) { const a = i / 24 * 2 * Math.PI, k = Math.floor(i / 24), w = .062 + .009 * Math.sin(k * 2.3 + 1), h = .235 + .02 * Math.sin(k * 1.7); P.push(new THREE.Vector3(w * Math.sin(a) * (1.15 - .4 * Math.cos(a)), .004 - h + h * Math.cos(a), .004 * (k - T / 2) + .006 * Math.sin(a * .5 + k))); }
  const m = new THREE.MeshStandardMaterial({ color: 0xcdb68a, roughness: .95 }), coil = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), T * 60, .0075, 7), m); coil.castShadow = coil.receiveShadow = true; group.add(coil);
  const W = []; for (let i = 0; i <= 60; i++) { const a = i / 12 * 2 * Math.PI; W.push(new THREE.Vector3(.036 * Math.cos(a), -.10 - i * .0011, .026 * Math.sin(a))); } const wrap = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(W), 140, .0075, 7), m); wrap.castShadow = true; group.add(wrap);
  const top = -floorY, r = ropes(THREE, [{ x: .03, z: .035, b: 3, color: 0xb23a2c }], { rest: top - .82, ceil: top - .12, tail: .34 }); r.group.position.y = floorY; r.set(0, 0); group.add(r.group);
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.26, 1.4, .12), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.set(0, -.65, .02); group.add(grab);
  tappable(grab, () => say('A spare bell rope. The woolly part’s called a sally, and it’s so you can catch it.'));
}

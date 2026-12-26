/* A bell rope through the ceiling in the corner, going up and down with nobody on it (24 Dec 2026). It's the treble, the smallest of twelve,
   and it's really in time with the rest of them: they're through there, in assets/nightshift/kept/011/night-shift-bells.html. It's silent in here. */
import { pull } from '../bells/peal.js';
import { ropes, COLOURS } from '../bells/rope.js';
export async function build({ THREE, group, wood, say, tappable, onFrame, now, size, calm }) {
  const H = size[1], X = -1.76, Z = -1.5, r = ropes(THREE, [{ x: X, z: Z, b: 1, color: COLOURS[0] }], { rest: 1.2, rise: .98, ceil: H, tail: 1.35 }); group.add(r.group);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(.045, .016, 14, 32), wood(0x9a6a3e)); ring.rotation.x = Math.PI / 2; ring.position.set(X, H - .012, Z); group.add(ring);
  const hole = new THREE.Mesh(new THREE.CircleGeometry(.045, 24), new THREE.MeshBasicMaterial({ color: 0x050403 })); hole.rotation.x = Math.PI / 2; hole.position.set(X, H - .006, Z); group.add(hole);
  const grab = new THREE.Mesh(new THREE.CylinderGeometry(.13, .13, H, 8), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.set(X, H / 2, Z); group.add(grab);
  tappable(grab, () => { say('There are eleven more through here.', 2400); setTimeout(() => { location.href = 'assets/nightshift/kept/011/night-shift-bells.html'; }, 900); });
  onFrame(() => r.set(0, calm ? 0 : pull(now(), 1)));
}

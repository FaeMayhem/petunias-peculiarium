/* The second move on the table: a shop bell on a bent wire, with its tongue hanging where the marble goes by.
   It takes the marble on from the foot of the gutter, and gives it back to the table a little way past the bell. */
export async function build({ THREE, group, wood, tappable, onFrame, run, marble, from, calm }) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), BX = .31, BZ = .066, g = new THREE.Group(); group.add(g);
  const brass = new THREE.MeshStandardMaterial({ color: 0xc9983e, metalness: 1, roughness: .24, side: THREE.DoubleSide }), iron = new THREE.MeshStandardMaterial({ color: 0x2c2a2a, metalness: .7, roughness: .45 });
  const add = (geo, m, x, y, z, to = g) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; to.add(o); return o; };
  add(new THREE.CylinderGeometry(.036, .040, .022, 40), wood(0x6a3f24), BX, .011, BZ - .095); add(new THREE.CylinderGeometry(.009, .012, .010, 24), brass, BX, .027, BZ - .095);
  add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([V(BX, .02, BZ - .095), V(BX, .10, BZ - .100), V(BX, .165, BZ - .075), V(BX, .185, BZ - .035), V(BX, .172, BZ - .004), V(BX, .158, BZ + .003), V(BX, .150, BZ - .003), V(BX, .154, BZ - .010)]), 70, .0024, 10), iron, 0, 0, 0);
  // the bell swings from the wire; the tongue swings from inside the bell
  const bell = new THREE.Group(); bell.position.set(BX, .149, BZ); g.add(bell);
  const prof = [[.002, -.006], [.012, -.008], [.019, -.016], [.0215, -.030], [.024, -.044], [.031, -.056], [.037, -.062], [.0355, -.0635], [.029, -.057], [.022, -.044], [.0195, -.030], [.017, -.018], [.002, -.010]].map(p => new THREE.Vector2(...p));
  add(new THREE.LatheGeometry(prof, 56), brass, 0, 0, 0, bell); const lp = add(new THREE.TorusGeometry(.0055, .0016, 10, 24), brass, 0, -.001, 0, bell); lp.rotation.y = Math.PI / 2;
  const tongue = new THREE.Group(); tongue.position.y = -.012; bell.add(tongue); add(new THREE.CylinderGeometry(.0011, .0011, .108, 8), iron, 0, -.054, 0, tongue); add(new THREE.SphereGeometry(.0068, 24, 16), brass, 0, -.050, 0, tongue);
  add(new THREE.CylinderGeometry(.0052, .0062, .016, 20), new THREE.MeshStandardMaterial({ color: 0x8c1f1c, roughness: .5 }), 0, -.113, 0, tongue);
  // the sound: a small brass bell, quietly
  let ac = null; const wake = () => { if (!ac) { const AC = window.AudioContext || window.webkitAudioContext; if (AC) ac = new AC(); } else if (ac.state === 'suspended') ac.resume(); }; addEventListener('pointerup', wake); addEventListener('keydown', wake);
  function ding(a) { if (!ac || ac.state !== 'running') return; const t = ac.currentTime; [[1, 1, 2.6], [2.02, .42, 1.7], [2.74, .34, 1.2], [4.1, .16, .7], [5.43, .08, .4]].forEach(([m, v, d]) => { const o = ac.createOscillator(), q = ac.createGain(); o.frequency.value = 1174 * m; q.gain.setValueAtTime(0, t); q.gain.linearRampToValueAtTime(.055 * v * a, t + .004); q.gain.exponentialRampToValueAtTime(.00004, t + d); o.connect(q); q.connect(ac.destination); o.start(t); o.stop(t + d + .05); }); }
  let a = 0, w = 0, b = 0, u = 0, last = -1, hit = 9; onFrame(dt => { const x = marble.position.x, near = marble.position.y > 0 && Math.abs(marble.position.z - BZ) < .05; hit += dt;
    if (near && last < BX - .012 && x >= BX - .012 && x < BX + .3) { w = 11; hit = 0; ding(1); } last = x;
    for (let n = Math.ceil(dt / .005), h = dt / n; n--;) { w += (-240 * a - 2.4 * w) * h; a += w * h; if (Math.abs(a - b) > .42) { const s = Math.sign(a - b); a = b + s * .42; if (w * s > 1.2) { u += w * .10; if (hit > .12) { ding(Math.min(.6, Math.abs(w) / 14)); hit = 0; } } w *= -.45; } u += (-150 * b - 1.7 * u) * h; b += u * h; }
    bell.rotation.z = calm ? 0 : b; tongue.rotation.z = calm ? 0 : a - b; });
  tappable(g, () => { wake(); w = 9; ding(.8); hit = 0; });
  const f = from || [.13, .0155, .085], R = .013; return { path: [[f[0] + .06, R, f[2] - .004], [BX - .06, R, BZ + .008], [BX, R, BZ], [BX + .05, R, BZ - .003], [BX + .09, R, BZ - .004]] };
}

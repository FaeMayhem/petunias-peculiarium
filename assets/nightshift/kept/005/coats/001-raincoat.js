/* The first coat: an oilskin and a sou'wester (cut and hung as cloth in tools/props_nightshift.py).
   ctx.weather is Boston's, live. Rain: it drips on the floor. Snow: it has some on its shoulders, and that melts and drips too. */
export async function build({ THREE, group, load, weather, onFrame, say, tappable, floorY, calm }) {
  const coat = await load('assets/nightshift/kept/005/models/coat-001.glb');
  coat.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; if (m.material.name === 'oilskin') { m.material.roughness = .42; m.material.color.setRGB(.62, .33, .02); } } });
  group.add(coat);
  let words = 'Bone dry. It isn’t raining in Boston.';
  tappable(coat, () => say('A yellow raincoat. ' + words));
  const w = await weather; if (!w) { words = 'Dry, as far as it knows. It can’t reach the weather.'; return; } if (!w.wet) return;
  words = w.snow ? 'It’s snowing in Boston, and it’s melting off the hem.' : 'It’s raining in Boston, and it’s dripping on the lino.';
  coat.traverse(m => { if (m.isMesh && m.material.name === 'oilskin') m.material.roughness = .16; });
  // the puddle
  const pud = new THREE.Mesh(new THREE.CircleGeometry(.24, 48), new THREE.MeshStandardMaterial({ color: 0x1a1614, roughness: .03, transparent: true, opacity: .42, depthWrite: false }));
  { const p = pud.geometry.attributes.position; for (let i = 1; i < p.count; i++) { const a = Math.atan2(p.getY(i), p.getX(i)), k = 1 + .16 * Math.sin(3 * a + 1) + .09 * Math.sin(5 * a); p.setXY(i, p.getX(i) * k, p.getY(i) * k * .62); } }
  pud.rotation.x = -Math.PI / 2; pud.position.set(.02, floorY + .004, .1); pud.raycast = () => {}; group.add(pud);
  if (calm) return;
  const N = 5, drops = [];
  for (let i = 0; i < N; i++) {
    const d = new THREE.Mesh(new THREE.SphereGeometry(.0055, 10, 8), new THREE.MeshStandardMaterial({ color: 0xcfe0ea, roughness: .05, metalness: .2 })); d.raycast = () => {};
    const r = new THREE.Mesh(new THREE.RingGeometry(.9, 1, 40), new THREE.MeshBasicMaterial({ color: 0xe8f2f6, transparent: true, opacity: 0, depthWrite: false })); r.rotation.x = -Math.PI / 2; r.raycast = () => {};
    group.add(d, r); drops.push({ d, r, wait: i * .7 + Math.random(), t: 0, ring: 1 }); d.visible = false;
  }
  const HEM = -1.12, start = o => { o.d.visible = true; o.t = 0; o.d.position.set((Math.random() - .5) * .34, HEM, .03 + Math.random() * .12); };
  onFrame(dt => { for (const o of drops) {
    if (o.d.visible) { o.t += dt; const swell = Math.min(1, o.t / .8); o.d.scale.setScalar(.3 + .7 * swell);
      if (o.t > .8) { const f = o.t - .8; o.d.position.y = HEM - 4.9 * f * f; o.d.scale.y = 1.5; if (o.d.position.y < floorY + .006) { o.d.visible = false; o.ring = 0; o.r.position.set(o.d.position.x, floorY + .007, o.d.position.z); o.wait = .4 + Math.random() * (w.snow ? 5 : 2.4); } } }
    else if ((o.wait -= dt) < 0) start(o);
    if (o.ring < 1) { o.ring = Math.min(1, o.ring + dt * 1.8); o.r.scale.setScalar(.01 + .07 * o.ring); o.r.material.opacity = .5 * (1 - o.ring); }
  } });
}

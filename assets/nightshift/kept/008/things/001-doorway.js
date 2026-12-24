/* A dark doorway on the wall behind you as you come in, and a lantern on a nail beside it (24 Dec 2026).
   It opens on assets/nightshift/kept/008/night-shift-dark.html. Take the lantern first if you want to see; leave it if you'd rather not. */
export async function build({ THREE, group, load, say, tappable, onFrame, calm, size }) {
  const Z = size[2] / 2, X = .95, trim = new THREE.MeshStandardMaterial({ color: 0x3c5546, roughness: .45 });
  const g = new THREE.Group(); g.position.set(X, 0, Z - .012); g.rotation.y = Math.PI; group.add(g);
  const hole = new THREE.Mesh(new THREE.PlaneGeometry(.88, 2.07), new THREE.MeshBasicMaterial({ color: 0x000000 })); hole.position.set(0, 1.035, .045); g.add(hole);
  for (const [w, h, x, y] of [[.09, 2.11, -.475, 1.055], [.09, 2.11, .475, 1.055], [1.04, .1, 0, 2.11]]) { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, .075), trim); b.position.set(x, y, .03); b.castShadow = b.receiveShadow = true; g.add(b); }
  let got = false;
  const enter = () => { say(got ? 'Mind how you go.' : 'It’s dark in there.', 2000); setTimeout(() => { location.href = 'assets/nightshift/kept/008/night-shift-dark.html' + (got ? '?lantern=1' : ''); }, 700); }; tappable(hole, enter);
  const nail = new THREE.Group(); nail.position.set(.72, 1.18, .1); g.add(nail);
  const l = await load('assets/3d/spec-lantern.glb'), b = new THREE.Box3().setFromObject(l), s = .34 / (b.max.y - b.min.y), c = b.getCenter(new THREE.Vector3());
  l.scale.setScalar(s); l.position.set(-c.x * s, -b.min.y * s, -c.z * s); l.traverse(m => { if (m.isMesh) m.castShadow = false; }); nail.add(l);
  const flame = new THREE.PointLight(0xffa04a, .7, 2.4, 1.6); flame.position.set(0, .15, .12); nail.add(flame);
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.40, .66, .24), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.y = .18; nail.add(grab);
  const take = () => { got = !got; l.visible = got ? false : true; say(got ? 'You’ve got the lantern. Tap the nail to hang it back up.' : 'Back on its nail.'); const b = document.getElementById('ns-lantern'); if (b) b.textContent = got ? 'Hang it back up' : 'Take the lantern'; return got; }; tappable(nail, take);
  window.NS.dark = { take, enter };
  onFrame((dt, t) => { flame.intensity = got ? 0 : calm ? .7 : .7 + .07 * Math.sin(t * 9) * Math.sin(t * 3.7); });
}

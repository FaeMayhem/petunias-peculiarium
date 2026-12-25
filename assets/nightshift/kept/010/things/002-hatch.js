/* A ladder up the wall by the cupboard, and a hatch at the top of it (24 Dec 2026). It opens on assets/nightshift/kept/010/night-shift-roof.html.
   What you see through the hatch is the sky straight over Boston at this minute, worked out the same way as it is up there. */
export async function build({ THREE, group, wood, say, tappable, onFrame, now, size }) {
  const H = size[1], X0 = 1.18, X1 = 1.88, Z0 = .06, Z1 = .76, CX = (X0 + X1) / 2, CZ = (Z0 + Z1) / 2, UP = .34, trim = new THREE.MeshStandardMaterial({ color: 0x3c5546, roughness: .45, side: THREE.DoubleSide });
  const g = new THREE.Group(); group.add(g); const box = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b); return b; };
  for (const [w, d, x, z] of [[.03, .76, X0 - .015, CZ], [.03, .76, X1 + .015, CZ], [.70, .03, CX, Z0 - .015], [.70, .03, CX, Z1 + .015]]) box(w, UP + .04, d, x, H + UP / 2 - .02, z, trim);
  for (const [w, d, x, z] of [[.06, .82, X0 - .03, CZ], [.06, .82, X1 + .03, CZ], [.82, .06, CX, Z0 - .03], [.82, .06, CX, Z1 + .03]]) box(w, .022, d, x, H - .011, z, trim);
  // the ladder, screwed to the wall
  const wm = wood(0xa87444), LX = 1.86; for (const z of [CZ - .2, CZ + .2]) { box(.05, H + UP, .03, LX, (H + UP) / 2, z, wm); for (const y of [.5, 1.5, 2.4]) box(.12, .03, .02, 1.94, y, z, trim); }
  for (let y = .28; y < H + UP; y += .29) { const r = new THREE.Mesh(new THREE.CylinderGeometry(.015, .015, .4, 14), wm); r.rotation.x = Math.PI / 2; r.position.set(LX, y, CZ); r.castShadow = r.receiveShadow = true; g.add(r); }
  // what's up there
  const lat = 42.36 * Math.PI / 180, t = now(), days = t / 864e5 - 10957.5, lst = ((280.4606 + 360.9856473 * days - 71.06) % 360) * Math.PI / 180;
  const L = (280.46 + .9856474 * days) * Math.PI / 180, an = (357.528 + .9856003 * days) * Math.PI / 180, lam = L + (1.915 * Math.sin(an) + .02 * Math.sin(2 * an)) * Math.PI / 180, ra = Math.atan2(.9175 * Math.sin(lam), Math.cos(lam)), dc = Math.asin(.3978 * Math.sin(lam));
  const high = (a, d) => Math.sin(lat) * Math.sin(d) + Math.cos(lat) * Math.cos(d) * Math.cos(lst - a), alt = Math.asin(high(ra, dc)) * 180 / Math.PI, day = THREE.MathUtils.smoothstep(alt, -8, 10), DY = 6;
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(0x0a1022).lerp(new THREE.Color(0x4a86c8), day), toneMapped: false })); sky.position.set(CX, H + UP + DY + .1, CZ); g.add(sky);
  if (day < .6) fetch('assets/nightshift/kept/010/roof/sky.json?v=1').then(r => r.json()).then(j => { const P = [], C = []; for (const [a0, d0, mag] of j.stars) { if (mag > 5.5) continue; const a = a0 * Math.PI / 180, d = d0 * Math.PI / 180, u = high(a, d); if (u < .3) continue; const e = -Math.cos(d) * Math.sin(lst - a), n = Math.cos(lat) * Math.sin(d) - Math.sin(lat) * Math.cos(d) * Math.cos(lst - a); P.push(CX + e / u * DY, H + UP + DY, CZ - n / u * DY); const b = Math.min(1, .25 + (5.6 - mag) * .2) * (1 - day / .6); C.push(b, b, b); }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); q.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); const p = new THREE.Points(q, new THREE.PointsMaterial({ size: 2.6, sizeAttenuation: false, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false })); p.raycast = () => {}; g.add(p); }).catch(() => {});
  const l = new THREE.PointLight(new THREE.Color(0x8fa8e8).lerp(new THREE.Color(0xdcebff), day), .5 + 1.6 * day, 3, 1.4); l.position.set(CX - .1, H + .05, CZ); g.add(l);
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.2, H, .5), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.set(LX - .02, H / 2, CZ); g.add(grab);
  tappable(g, () => { say('Up you go.', 2000); setTimeout(() => { location.href = 'assets/nightshift/kept/010/night-shift-roof.html'; }, 700); });
}

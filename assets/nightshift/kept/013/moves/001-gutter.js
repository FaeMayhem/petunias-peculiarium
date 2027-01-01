/* The first move on the table: two cotton reels, and a wooden gutter that lets the marble down onto the tabletop.
   Returns the line the marble's centre follows, in table coordinates (metres; 0,0,0 is the middle of the tabletop). */
export async function build({ THREE, group, wood, say, tappable, run }) {
  const R = .013, V = (x, y, z) => new THREE.Vector3(x, y, z);
  const line = new THREE.CatmullRomCurve3([V(-.47, .235, -.17), V(-.36, .205, -.20), V(-.22, .152, -.17), V(-.12, .102, -.06), V(-.05, .060, .04), V(.05, .026, .09), V(.13, .0155, .085)], false, 'centripetal');
  // the gutter: a half-round trough swept along that line
  const NS = 90, prof = []; for (let i = 0; i <= 14; i++) { const a = Math.PI + Math.PI * i / 14; prof.push([Math.cos(a) * .0165, Math.sin(a) * .0165 + .0035]); }
  for (let i = 14; i >= 0; i--) { const a = Math.PI + Math.PI * i / 14; prof.push([Math.cos(a) * .0215, Math.max(Math.sin(a) * .0205, -.0165) + .0035]); }
  prof.push(prof[0]);
  const pos = [], uv = [], idx = [], M = prof.length, up = V(0, 1, 0);
  for (let s = 0; s <= NS; s++) { const t = s / NS, p = line.getPointAt(t), T = line.getTangentAt(t), S = V().crossVectors(T, up).normalize(), U = V().crossVectors(S, T).normalize();
    prof.forEach(([a, b], k) => { const q = p.clone().addScaledVector(S, a).addScaledVector(U, b); q.y = Math.max(q.y, .0006); pos.push(q.x, q.y, q.z); uv.push(t * 1.1, k / M * .12); }); }
  for (let s = 0; s < NS; s++) for (let k = 0; k < M - 1; k++) { const a = s * M + k, b = a + M; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  for (const s of [0, NS]) for (let k = 0; k < 14; k++) { const a = s * M + k, c = s * M + (29 - k); s ? idx.push(a, a + 1, c, a + 1, c - 1, c) : idx.push(a, c, a + 1, a + 1, c, c - 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const gm = wood(0xc09060); gm.side = THREE.DoubleSide; const gut = new THREE.Mesh(g, gm); gut.castShadow = gut.receiveShadow = true;
  const parts = new THREE.Group(); parts.add(gut);
  // the reels: turned beech, wound with what thread was left on them
  function reel(x, y, z, h, r, col) {
    const o = new THREE.Group(), f = .16 * h;
    const pts = [[.001, 0], [r, 0], [r, f * .5], [r * .62, f * 1.25], [r * .55, f * 1.4], [r * .55, h - f * 1.4], [r * .62, h - f * 1.25], [r, h - f * .5], [r, h], [.001, h]].map(q => new THREE.Vector2(...q));
    const w = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), wood(0xe0b888)); o.add(w);
    const tp = []; for (let i = 0; i <= 60; i++) { const t = i / 60; tp.push(new THREE.Vector2(r * (.80 + .05 * Math.sin(t * Math.PI)) + .0007 * Math.abs(Math.sin(t * Math.PI * 30)), f * 1.1 + t * (h - f * 2.2))); }
    o.add(new THREE.Mesh(new THREE.LatheGeometry(tp, 40), new THREE.MeshStandardMaterial({ color: col, roughness: .75 })));
    o.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); o.position.set(x, y, z); parts.add(o); return o;
  }
  const a = line.getPointAt(.07), b = line.getPointAt(.44), under = p => p.y - .018;
  reel(a.x, 0, a.z, under(a) * .56, .036, 0x8c1f1c); reel(a.x, under(a) * .56, a.z, under(a) * .44, .031, 0x1f4a63);
  reel(b.x, 0, b.z, under(b), .029, 0xc98a1c);
  // a loose end of the red thread, trailing across the table and over the edge
  const th = new THREE.CatmullRomCurve3([V(a.x - .02, .05, a.z + .03), V(a.x + .0, .006, a.z + .09), V(a.x + .09, .0024, a.z + .17), V(a.x + .03, .0024, a.z + .28), V(a.x + .11, .0024, a.z + .40), V(a.x + .15, .0024, .349), V(a.x + .155, -.03, .354), V(a.x + .165, -.17, .355)]);
  const thm = new THREE.Mesh(new THREE.TubeGeometry(th, 90, .0013, 6), new THREE.MeshStandardMaterial({ color: 0x8c1f1c, roughness: .8 })); thm.castShadow = true; parts.add(thm);
  group.add(parts); tappable(parts, () => run());
  const path = []; for (let i = 2; i <= 60; i++) { const p = line.getPointAt(i / 60); path.push([p.x, p.y, p.z]); }
  return { path };
}

/* A string bag with a lettuce in it (24 Dec 2026). */
export async function build({ THREE, group, tappable, say }) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(431), CY = -.40, A = .098, B = .105, C = .068, cz = .004;
  const put = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; group.add(o); return o; };
  const leafM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .5, side: THREE.DoubleSide });
  // the leaves are wrapped round one another, and frill at the edge
  for (let k = 0; k < 19; k++) { const inner = k / 18, R = .96 - .60 * inner, az = k * 2.39996, NU = 34, NV = 48, P = [], K = [], I = [], ph = rnd() * 9, tone = .8 + .25 * rnd(), top = .75 + .55 * inner + .2 * rnd();
    for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) { const u = i / NU, v = j / NV * 2 - 1, e = Math.min(1, Math.pow(Math.abs(v), 4) + Math.pow(u, 7)), w = .22 + .85 * Math.pow(Math.sin(Math.min(1, u * 1.05) * Math.PI * .60), 1.4), th = -1.5 + u * (1.5 + top) - .10 * v * v * u, a = az + v * w;
      const fr = e * (.13 * Math.sin(v * 21 + u * 19 + ph) + .08 * Math.sin(v * 43 - u * 31 + ph * 2)), blister = .022 * Math.sin(v * 15 + ph) * Math.sin(u * 24 + v * 6), vein = Math.pow(Math.max(0, Math.cos((Math.abs(v) * 2.2 - u * 2.6) * 9)), 14) * (1 - Math.abs(v)), rib = Math.exp(-v * v * 110) * (1 - u * .75), r = R * (1 + fr * .8 + blister + .035 * rib + .10 * Math.pow(u, 6) * (1 - inner)), up = fr * .35 + e * .05;
      P.push(A * r * Math.cos(th) * Math.cos(a), CY + B * (r * Math.sin(th) + up) + .012, cz + C * r * Math.cos(th) * Math.sin(a)); const pale = Math.min(1, rib * 1.1 + vein * .45 + .6 * inner * (1 - .5 * e) + .5 * Math.pow(1 - u, 2)), c = new THREE.Color(0x3c7a1e).lerp(new THREE.Color(0x7fb040), e * .6 + .3 * (blister / .022 + 1) / 2).lerp(new THREE.Color(0xe2e8b4), pale * .85).multiplyScalar(tone); K.push(c.r, c.g, c.b); }
    for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const p = i * (NV + 1) + j, q = p + NV + 1; I.push(p, q, p + 1, p + 1, q, q + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); g.computeVertexNormals(); put(g, leafM); }
  // the bag: knotted string, gathered at the bottom and pulled up to two handles
  const string = new THREE.MeshStandardMaterial({ color: 0xd8c69c, roughness: .95 }), M = 15;
  const skinAt = (u, a) => { const th = -Math.PI / 2 + u * 2.55, r = u < .82 ? 1.11 : 1.11 - .15 * Math.pow((u - .82) / .18, 2); return V(A * r * Math.cos(th) * Math.cos(a), CY + B * r * Math.sin(th) + (u > .75 ? (u - .75) * .12 : 0), cz + C * r * Math.cos(th) * Math.sin(a)); };
  for (let k = 0; k < M; k++) for (const s of [-1, 1]) { const p = []; for (let i = 0; i <= 26; i++) { const u = i / 26; p.push(skinAt(u, (k / M) * 2 * Math.PI + s * u * 2.5)); } put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 46, .00115, 5), string); }
  const rim = []; for (let i = 0; i <= 40; i++) rim.push(skinAt(1, i / 40 * 2 * Math.PI)); put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(rim), 80, .003, 8), string);
  for (const s of [-1, 1]) { const l = skinAt(1, s > 0 ? .5 : -.5), r = skinAt(1, s > 0 ? Math.PI - .5 : Math.PI + .5); put(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([l, V(l.x * .72, -.20, l.z * .8), V(.010, -.03, s * .004), V(0, .002, s * .004), V(-.010, -.03, s * .004), V(r.x * .72, -.20, r.z * .8), r]), 90, .0026, 7), string); }
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.24, .54, .15), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.y = -.26; group.add(grab);
  tappable(grab, () => say('A lettuce. It’s for the snail. The snail would rather have my note.'));
}

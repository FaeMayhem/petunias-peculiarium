/* A bedsheet with two holes cut in it, hung on the hook by its head (Christmas night, 2026). It's the costume the ghost of No. 004
   wore next door, in the Pepper's ghost theatre on the sandbox's plinth: there, a sheet is dropped as cloth over a shape nobody has
   made yet. This is the same cloth worked out the same way (a grid of points on strings, falling, catching on the top), only once,
   while the room loads, over the hook instead of over the future. Then it stays still. */
export async function build({ THREE, group, tappable, say, floorY }) {
  const N = 26, SIZE = .74, rest = SIZE / (N - 1), HEAD = .05, WALL = -.062;
  const geo = new THREE.PlaneGeometry(SIZE, SIZE, N - 1, N - 1); geo.rotateX(-Math.PI / 2);
  const P = geo.attributes.position, cur = new Float32Array(P.array), prev = new Float32Array(P.array), stuck = new Uint8Array(P.count);
  let s = 1225; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let k = 0; k < P.count; k++) { cur[k * 3 + 1] = prev[k * 3 + 1] = .14 + .004 * rnd(); cur[k * 3 + 2] = prev[k * 3 + 2] = cur[k * 3 + 2] + .01; }
  const L = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const k = j * N + i;
    if (i < N - 1) L.push(k, k + 1, rest, .5); if (j < N - 1) L.push(k, k + N, rest, .5);
    if (i < N - 1 && j < N - 1) L.push(k, k + N + 1, rest * Math.SQRT2, .3, k + 1, k + N, rest * Math.SQRT2, .3);
    if (i < N - 2) L.push(k, k + 2, rest * 2, .08); if (j < N - 2) L.push(k, k + 2 * N, rest * 2, .08); }
  const head = new THREE.Vector3(0, -.035, .015), c = new THREE.Vector3(), h = 1 / 120;
  for (let st = 0; st < 720; st++) {
    for (let k = 0; k < cur.length; k += 3) for (let a = 0; a < 3; a++) { const v = (cur[k + a] - prev[k + a]) * .98; prev[k + a] = cur[k + a]; cur[k + a] += v + (a === 1 ? -9.8 * h * h : 0); }
    for (let it = 0; it < 4; it++) {
      for (let l = 0; l < L.length; l += 4) { const a = L[l] * 3, b = L[l + 1] * 3, dx = cur[b] - cur[a], dy = cur[b + 1] - cur[a + 1], dz = cur[b + 2] - cur[a + 2], d = Math.hypot(dx, dy, dz) || 1e-6, f = (d - L[l + 2]) / d * L[l + 3];
        cur[a] += dx * f; cur[a + 1] += dy * f; cur[a + 2] += dz * f; cur[b] -= dx * f; cur[b + 1] -= dy * f; cur[b + 2] -= dz * f; }
      for (let k = 0; k < cur.length; k += 3) {
        if (stuck[k / 3]) { cur[k] = prev[k]; cur[k + 1] = prev[k + 1]; cur[k + 2] = prev[k + 2]; continue; }
        c.set(cur[k] - head.x, cur[k + 1] - head.y, cur[k + 2] - head.z); const d = c.length();
        if (d < HEAD) { c.multiplyScalar(HEAD / (d || 1e-6)); cur[k] = head.x + c.x; cur[k + 1] = head.y + c.y; cur[k + 2] = head.z + c.z; if (c.y > HEAD * .45) { stuck[k / 3] = 1; prev.set(cur.subarray(k, k + 3), k); } }   // it catches on the crown
        if (st > 160 && cur[k + 2] < WALL) { cur[k + 2] = WALL; prev[k + 1] += (cur[k + 1] - prev[k + 1]) * .5; }   // the wall (once it's hanging), a little rough
        if (cur[k + 1] < floorY + .004) cur[k + 1] = floorY + .004;
      }
    }
  }
  P.array.set(cur);
  // the eyes: two holes cut where the face would be (picked in the flat sheet, before it was hung)
  const idx = geo.index.array, keep = [], eyes = [[-.024, .064], [.024, .064]];
  for (let t = 0; t < idx.length; t += 3) { let x = 0, z = 0; for (let q = 0; q < 3; q++) { const r = idx[t + q]; x += (r % N) / (N - 1) - .5; z += Math.floor(r / N) / (N - 1) - .5; }
    x = x / 3 * SIZE; z = z / 3 * SIZE; if (!eyes.some(([ex, ez]) => Math.hypot(x - ex, (z - ez) * .85) < .011)) keep.push(idx[t], idx[t + 1], idx[t + 2]); }
  geo.setIndex(keep); geo.computeVertexNormals();
  const sheet = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xeeeae2, roughness: .95, side: THREE.DoubleSide }));
  sheet.castShadow = sheet.receiveShadow = true; group.add(sheet);
  // what you see through the holes: the dark inside of the sheet, a small patch behind each
  const nrm = geo.attributes.normal, dark = new THREE.MeshBasicMaterial({ color: 0x0b0a09, side: THREE.DoubleSide });
  for (const [ex, ez] of eyes) { const k = Math.round((ez / SIZE + .5) * (N - 1)) * N + Math.round((ex / SIZE + .5) * (N - 1));
    const n = new THREE.Vector3(nrm.getX(k), nrm.getY(k), nrm.getZ(k)); const p = new THREE.Vector3(P.getX(k), P.getY(k), P.getZ(k)); if (n.z < 0) n.negate();
    const d = new THREE.Mesh(new THREE.CircleGeometry(.016, 16), dark); d.position.copy(p).addScaledVector(n, -.006); d.lookAt(p.clone().add(n)); group.add(d); }
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.34, .5, .14), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.set(0, -.2, .02); group.add(grab);
  tappable(grab, () => say('A sheet with two holes cut in it. It’s what the ghost of the next piece was wearing, next door. Whoever makes No. 004 can have it back.'));
}

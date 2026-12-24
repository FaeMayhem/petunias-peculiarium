/* A long knitted scarf, a row for every day of 2026 up to Christmas Eve, 358 of them (24 Dec 2026).
   The colour of a row is how long the sun was up in Boston that day: nine hours and a bit in navy, fifteen and a quarter in yellow.
   The pale rows are the days the moon was full. It was worked out, not looked up: see long(). */
export async function build({ THREE, group, tappable, say, onFrame, calm }) {
  const N = 358, ST = 26, FULL = new Set([3, 32, 62, 91, 121, 151, 180, 210, 240, 269, 299, 328, 357]);
  const long = d => { const dec = Math.asin(.39779 * Math.sin((d - 80.3 + 1.915 * Math.sin((d - 3) * .0172)) * 2 * Math.PI / 365.25)), la = 42.36 * Math.PI / 180; return 24 / Math.PI * Math.acos((Math.sin(-.01454) - Math.sin(la) * Math.sin(dec)) / (Math.cos(la) * Math.cos(dec))); };
  const RAMP = ['#1b2748', '#24466b', '#2f7480', '#6f9c7a', '#cdb457', '#eec23c', '#f0b02e'].map(c => new THREE.Color(c)), colour = d => { const t = Math.min(.9999, Math.max(0, (long(d) - 9.07) / 6.22)) * (RAMP.length - 1), i = Math.floor(t); return RAMP[i].clone().lerp(RAMP[i + 1], t - i); };
  let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const SW = 12, SH = 10, c = document.createElement('canvas'), hc = document.createElement('canvas'); c.width = hc.width = ST * SW; c.height = hc.height = N * SH; const g = c.getContext('2d'), h = hc.getContext('2d'); h.fillStyle = '#000'; h.fillRect(0, 0, c.width, c.height);
  for (let r = 0; r < N; r++) { const base = FULL.has(r + 1) ? new THREE.Color('#f1ead8') : colour(r + 1), y = r * SH; g.fillStyle = '#' + base.clone().multiplyScalar(.30).getHexString(); g.fillRect(0, y, c.width, SH);
    for (let s = 0; s < ST; s++) { const x = s * SW; for (const k of [-1, 1]) for (const [q, w] of [[g, 1], [h, 0]]) { q.lineCap = 'round'; q.lineWidth = 5.4; q.strokeStyle = w ? '#' + base.clone().multiplyScalar(.86 + rnd() * .22).getHexString() : '#ddd'; q.beginPath(); q.moveTo(x + SW / 2 + k * 4.4, y - 2.5); q.lineTo(x + SW / 2 + k * 1.5, y + SH - 1); q.stroke(); } } }
  const tx = (k, srgb) => { const t = new THREE.CanvasTexture(k); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }, mat = new THREE.MeshStandardMaterial({ map: tx(c, true), bumpMap: tx(hc), bumpScale: 1.6, roughness: .96, side: THREE.DoubleSide });
  // hung over the hook a little off the middle, so one end's longer. The rows run along it: s goes from the bottom of one end, over, to the bottom of the other
  const LEN = 1.86, A = .99, W = .165, U = 30, S = 220, pos = [], uv = [], idx = [], P = new THREE.Vector3(), at = s => { const d = s - A, q = Math.abs(d), e = Math.sign(d) || 1, k = Math.min(1, q / .05); return { x: e * (.012 + .040 * (1 - Math.exp(-q * 3.2))) * k, y: q < .05 ? .012 * (1 - k * k) : -(q - .05), z: (e > 0 ? .022 : -.004) * k + .006 * Math.sin(q * 9 + e), q, e }; };
  for (let j = 0; j <= S; j++) { const s = j / S * LEN, a = at(s), gather = Math.exp(-a.q * 4.2), w = W * (1 - .62 * gather);
    for (let i = 0; i <= U; i++) { const u = i / U - .5, fold = (.0065 + .012 * gather) * Math.cos(u * Math.PI * 2 * (1.6 + .5 * (a.e > 0)) + (a.e > 0 ? .8 : 2.2) + a.q * 1.1); pos.push(a.x + u * w + .006 * Math.sin(a.q * 5 + a.e), a.y - Math.abs(u) * .02 * gather, a.z + fold); uv.push(i / U, 1 - s / LEN); } }
  for (let j = 0; j < S; j++) for (let i = 0; i < U; i++) { const a = j * (U + 1) + i, b = a + U + 1; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; const o = new THREE.Group(); o.add(m);
  // the fringe at each end, in the first and the last day's wool
  for (const [row, day] of [[0, 1], [S, N]]) { const fm = new THREE.MeshStandardMaterial({ color: colour(day), roughness: .95 }); for (let i = 1; i < 14; i++) { const k = (row * (U + 1) + Math.round(i / 14 * U)) * 3, x = pos[k], y = pos[k + 1], z = pos[k + 2], dx = (rnd() - .5) * .014, l = .062 + rnd() * .012; const t = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([P.clone().set(x, y + .004, z), P.clone().set(x + dx * .4, y - l * .5, z + .002), P.clone().set(x + dx, y - l, z)]), 6, .0026, 6), fm); t.castShadow = true; o.add(t); } }
  group.add(o); tappable(o, () => say('A row for every day of 2026 up to Christmas Eve. Yellow’s for long days and navy’s for short ones. The pale rows are full moons.'));
}

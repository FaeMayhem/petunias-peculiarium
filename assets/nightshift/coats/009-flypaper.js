/* A strip of flypaper (1 Jan 2027, New Year's night). The sticky amber ribbon they hung from kitchen ceilings, pulled down out of
   its little card tube. Next door, No. 006 is a pear left on a plate to rot by the clock, and the flies come to it as it goes.
   This catches them. It reads the same clock as the pear (hours since 7.19 p.m. Boston, 1 Jan 2027), so the flies stuck to it
   are however many have come and gone by now: none tonight, a few tomorrow, a lot by Monday, and then no more, because
   after that the pear has dried and there is nothing to come for. Nothing is saved; each fly has its place on the strip from
   a seed, so the same one is always in the same place. */
export async function build({ THREE, group, tappable, say, onFrame, calm, now }) {
  const START = Date.UTC(2027, 0, 2, 0, 19);
  const hours = () => Math.max(0, ((now ? now() : Date.now()) - START) / 3.6e6);
  // how many have been caught by hour h: they start on the second day, come fastest on the third, stop once it's dry
  const caught = h => Math.round(34 * Math.min(1, Math.max(0, (h - 18) / 96)) ** 1.4);

  const LEN = .5, WID = .036;
  // the card tube it came out of, hung on the hook by its loop
  const tubeMat = new THREE.MeshStandardMaterial({ color: 0xb8382a, roughness: .8 });
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(.014, .014, .07, 20), tubeMat); tube.position.set(0, -.05, .03); tube.castShadow = true; group.add(tube);
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(.0145, .0145, .012, 20), new THREE.MeshStandardMaterial({ color: 0x2a2420, roughness: .6 })); lid.position.set(0, -.019, .03); group.add(lid);
  const loop = new THREE.Mesh(new THREE.TorusGeometry(.01, .0012, 6, 20), new THREE.MeshStandardMaterial({ color: 0x3a2e24, roughness: 1 })); loop.position.set(0, -.006, .03); group.add(loop);
  // the printed band round the tube
  const c = document.createElement('canvas'); c.width = 256; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = '#b8382a'; g.fillRect(0, 0, 256, 64); g.fillStyle = '#f0e2c0'; g.fillRect(0, 18, 256, 28);
  g.fillStyle = '#2a1a12'; g.font = 'bold 17px Georgia, serif'; g.textAlign = 'center'; g.fillText('CATCH ’EM ALIVE', 128, 38);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(.0143, .0143, .03, 24, 1, true), new THREE.MeshStandardMaterial({ map: Object.assign(new THREE.CanvasTexture(c), { colorSpace: THREE.SRGBColorSpace }), roughness: .8 }));
  band.position.copy(tube.position); group.add(band);

  // the ribbon: a long strip with a slow twist in it, as they always have
  const SEG = 60, geo = new THREE.PlaneGeometry(WID, LEN, 1, SEG); geo.translate(0, -LEN / 2, 0);
  const base = geo.attributes.position.array.slice();
  const stripMat = new THREE.MeshStandardMaterial({ color: 0xc88a1c, roughness: .18, metalness: .05, transparent: true, opacity: .92, side: THREE.DoubleSide, emissive: 0x3a1c00, emissiveIntensity: .25 });
  const strip = new THREE.Mesh(geo, stripMat); strip.position.set(0, -.085, .03); strip.castShadow = true; group.add(strip);
  const twistAt = (y, t) => (-y / LEN) * 3.4 + Math.sin(t * .4) * .25 * (-y / LEN);
  function bend(t) {
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const x = base[i * 3], y = base[i * 3 + 1], a = twistAt(y, t); p.setXYZ(i, x * Math.cos(a), y, x * Math.sin(a)); }
    p.needsUpdate = true; geo.computeVertexNormals();
  }
  bend(0);

  // the flies, each with its place from a seed
  let seed = 9; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const spots = []; for (let i = 0; i < 40; i++) spots.push({ y: -.02 - rnd() * (LEN - .04), x: (rnd() - .5) * WID * .8, side: rnd() < .5 ? 1 : -1, r: rnd() * 6.28, wing: rnd() });
  const flyMat = new THREE.MeshStandardMaterial({ color: 0x14181c, metalness: .5, roughness: .4 });
  const wingMat = new THREE.MeshStandardMaterial({ color: 0xc8ccd0, transparent: true, opacity: .4, side: THREE.DoubleSide, depthWrite: false });
  const bodyG = new THREE.SphereGeometry(1, 8, 6), wingG = new THREE.PlaneGeometry(.0045, .008).translate(0, -.004, 0);
  const flies = new THREE.Group(); strip.add(flies);
  let shown = -1;
  function place(n, t) {
    if (n !== shown) {
      flies.clear(); shown = n;
      for (let i = 0; i < n; i++) {
        const s = spots[i], f = new THREE.Group();
        const b = new THREE.Mesh(bodyG, flyMat); b.scale.set(.0026, .0046, .0022); f.add(b);
        for (const k of [1, -1]) { const w = new THREE.Mesh(wingG, wingMat); w.position.set(k * .0014, .001, .002); w.rotation.z = k * (.3 + s.wing * .9); f.add(w); }
        f.userData.s = s; flies.add(f);
      }
    }
    for (const f of flies.children) {                              // stuck where they landed, on whichever face, turning with the strip
      const s = f.userData.s, a = twistAt(s.y, t);
      f.position.set(s.x * Math.cos(a) - s.side * .0022 * Math.sin(a), s.y, s.x * Math.sin(a) + s.side * .0022 * Math.cos(a));
      f.rotation.set(0, -a + (s.side > 0 ? 0 : Math.PI), s.r);
    }
  }
  place(caught(hours()), 0);
  let T = 0, minute = 0;
  onFrame(dt => { T += calm ? dt * .3 : dt; minute += dt; bend(T); place(minute > 30 ? (minute = 0, caught(hours())) : shown, T); });

  tappable(group, () => {
    const n = caught(hours());
    say(n === 0 ? 'Flypaper, pulled down out of its tube. Nothing on it yet; the pear next door was only put out tonight. It goes by the same clock, so it will.'
      : n < 34 ? `Flypaper. ${n} so far, off the pear next door. It goes by the same clock, so the count is whatever it is by now.`
      : 'Flypaper, full. The pear next door has dried up, so nothing comes any more, and this is how it stays.');
  });
}

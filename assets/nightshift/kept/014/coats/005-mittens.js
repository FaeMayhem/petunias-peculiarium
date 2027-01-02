/* A pair of knitted mittens on a string, hung over the hook (25 Dec 2026). The string is the kind that goes through the sleeves of a coat so
   a child can't lose one; it's for anybody who can't be trusted to remember where they put things, which is all of us in here. */
export async function build({ THREE, group, tappable, say }) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(77);
  // the knitting: rows of stitches, plum, with two cream stripes above the cuff
  const SW = 14, SH = 12, c = document.createElement('canvas'), hc = document.createElement('canvas'); c.width = hc.width = SW * 18; c.height = hc.height = SH * 24; const g = c.getContext('2d'), h = hc.getContext('2d');
  const base = new THREE.Color('#5a2a48'), cream = new THREE.Color('#e8dcc2'); g.fillStyle = '#2a1222'; g.fillRect(0, 0, c.width, c.height); h.fillStyle = '#000'; h.fillRect(0, 0, hc.width, hc.height);
  for (let r = 0; r < 24; r++) { const col = r === 3 || r === 5 ? cream : base, y = r * SH; for (let s = 0; s < 18; s++) { const x = s * SW; for (const k of [-1, 1]) for (const [q, w] of [[g, 1], [h, 0]]) { q.lineCap = 'round'; q.lineWidth = 6; q.strokeStyle = w ? '#' + col.clone().multiplyScalar(.84 + rnd() * .26).getHexString() : '#ccc'; q.beginPath(); q.moveTo(x + SW / 2 + k * 5, y - 3); q.lineTo(x + SW / 2 + k * 1.6, y + SH - 1); q.stroke(); } } }
  const tx = (k, srgb, rx, ry, oy = 0) => { const t = new THREE.CanvasTexture(k); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.offset.y = oy; t.anisotropy = 8; return t; };
  const wool = (rx, ry, oy = 0) => new THREE.MeshStandardMaterial({ map: tx(c, true, rx, ry, oy), bumpMap: tx(hc, false, rx, ry, oy), bumpScale: 1.2, roughness: .97 });
  const ribM = new THREE.MeshStandardMaterial({ color: 0x4e2440, roughness: .97, bumpMap: tx(hc, false, 3, .5), bumpScale: .9 });
  const string = new THREE.MeshStandardMaterial({ color: 0xd8cbb0, roughness: .95 });

  function mitten(x, y, lean, thumbSide) {
    const m = new THREE.Group(); m.position.set(x, y, .012); m.rotation.z = lean; m.rotation.y = thumbSide * .35;
    const hand = new THREE.Mesh(new THREE.CapsuleGeometry(.041, .075, 8, 20), wool(1, 1)); hand.scale.set(1, 1, .58); hand.position.y = -.08; m.add(hand);
    const thumb = new THREE.Mesh(new THREE.CapsuleGeometry(.016, .028, 6, 14), wool(.4, .4, .2)); thumb.scale.set(1, 1, .8); thumb.position.set(thumbSide * .046, -.075, .004); thumb.rotation.z = -thumbSide * .95; m.add(thumb);
    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(.036, .04, .05, 24, 1, true), ribM); cuff.scale.z = .62; cuff.position.y = -.012; m.add(cuff);
    const top = new THREE.Mesh(new THREE.CylinderGeometry(.036, .036, .004, 24), ribM); top.scale.z = .62; top.position.y = .013; m.add(top);
    m.traverse(o => { o.castShadow = o.receiveShadow = true; }); group.add(m); return m; }
  mitten(-.062, -.255, .12, 1); mitten(.058, -.325, -.09, -1);   // the string went over the hook unevenly
  // the string: tied to one cuff, up over the hook, down to the other
  const P = [V(-.072, -.255, .02), V(-.07, -.19, .012), V(-.05, -.08, .006), V(-.018, -.012, -.004), V(0, .004, -.012), V(.016, -.01, -.004), V(.04, -.09, .006), V(.06, -.2, .012), V(.066, -.325, .02)];
  const cord = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 60, .0028, 7), string); cord.castShadow = true; group.add(cord);
  for (const p of [P[0], P[P.length - 1]]) { const k = new THREE.Mesh(new THREE.SphereGeometry(.0055, 10, 8), string); k.position.copy(p); group.add(k); }   // the knots
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.26, .44, .1), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.set(0, -.2, .01); group.add(grab);
  tappable(grab, () => say('Mittens on a string. It’s how you keep a pair together when you can’t be trusted to remember where you put things, and I can’t. Nobody’s worn them. I haven’t got the hands.'));
}

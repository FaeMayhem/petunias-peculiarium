/* A piece of tin on a thread (31 Dec 2026, New Year's Eve). It is the first pour of the day from No. 005 next door, the old fortune
   where you tip melted tin into cold water and read the year from the shadow of what it froze into. This is that very shape, taken
   off the sandbox's gallows (the numbers are in 008-tin.bin: its triangles, as they came out of the marching cubes), with the paper
   tag that went with it. It turns a little on its thread, because everything hung up in here does. */
export async function build({ THREE, group, tappable, say, onFrame, calm }) {
  const buf = await (await fetch(new URL('./008-tin.bin', import.meta.url))).arrayBuffer();
  const dv = new DataView(buf), k = dv.getFloat32(0, true), n = (buf.byteLength - 4) / 2;
  // join the corners the triangles share, so it shades smooth like the one next door
  const map = new Map(), pos = [], idx = [];
  for (let i = 0; i < n; i += 3) {
    const a = dv.getInt16(4 + i * 2, true), b = dv.getInt16(6 + i * 2, true), c = dv.getInt16(8 + i * 2, true), key = a + ',' + b + ',' + c;
    let j = map.get(key); if (j === undefined) { j = pos.length / 3; map.set(key, j); pos.push(a / 32767 * k, b / 32767 * k, c / 32767 * k); } idx.push(j);
  }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx);
  geo.rotateX(Math.PI / 2); geo.computeVertexNormals(); geo.computeBoundingBox();     // held on edge, the way it hung before the candle
  const s = .8, drop = .13, tin = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xc4c4c0, metalness: .45, roughness: .35, side: THREE.DoubleSide }));
  tin.scale.setScalar(s); tin.castShadow = true;
  const hang = new THREE.Group(); hang.position.set(0, -drop - geo.boundingBox.max.y * s, .03); hang.add(tin); group.add(hang);
  const thread = new THREE.Mesh(new THREE.CylinderGeometry(.0008, .0008, drop, 5), new THREE.MeshStandardMaterial({ color: 0x3a2e24, roughness: 1 }));
  thread.position.set(0, -drop / 2, .03); group.add(thread);
  // the tag, tied on halfway down
  const c = document.createElement('canvas'); c.width = 256; c.height = 160; const g = c.getContext('2d');
  g.fillStyle = '#e9dcbc'; g.fillRect(0, 0, 256, 160); g.fillStyle = '#2a1c12'; g.font = 'italic 24px Georgia, serif';
  g.fillText('No. 1 · 31 Dec 2026', 22, 44); g.font = '19px Georgia, serif';
  ['Poured next door.', 'Read at the candle: a busy', 'year, all hands; nothing lost;', 'in more than one place.'].forEach((t, i) => g.fillText(t, 22, 78 + i * 22));
  g.beginPath(); g.arc(18, 80, 6, 0, 7); g.fillStyle = '#6a5a44'; g.fill();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const tag = new THREE.Mesh(new THREE.PlaneGeometry(.075, .047), new THREE.MeshStandardMaterial({ map: tex, roughness: .9, side: THREE.DoubleSide }));
  tag.position.set(.036, -drop * .55, .034); tag.rotation.set(0, -.25, -.12); group.add(tag);
  tappable(group, () => say('The first tin poured next door on New Year’s Eve. Its fortune changes as it turns, so this one is only what it said when I took it down.'));
  let t = 0; onFrame(dt => { if (calm) return; t += dt; hang.rotation.y = Math.sin(t * .35) * .9; tag.rotation.y = -.25 + Math.sin(t * .35 - .6) * .15; });
}

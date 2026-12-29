/* A strip of smoked paper, peeled off the drum of the phonautograph next door (No. 004, 28 Dec 2026), and pegged to the hook.
   One line is scratched in the soot: the marble from the table hitting the floor and bouncing, written down as sound, the way
   the phonautograph writes. It isn't a recording: it's worked out, a click for each bounce, from how high the table is and how
   much a glass marble loses each time it hits a tile. Tap it and it plays, quietly. */
export async function build({ THREE, group, tappable, say, calm }) {
  // the sound: dropped from the tabletop (.74 m), losing about half its speed at each bounce, then a short roll
  const RATE = 22050, N = Math.round(2.6 * RATE), s = new Float32Array(N);
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647 - .5;
  let v = Math.sqrt(2 * 9.8 * .74), t = .04, amp = 1;
  while (amp > .02 && t < 2) {
    const i0 = Math.round(t * RATE);
    for (let k = 0; k < .05 * RATE && i0 + k < N; k++) { const x = k / RATE;
      s[i0 + k] += amp * (rnd() * 1.6 * Math.exp(-x * 1400) + (.5 * Math.sin(2 * Math.PI * 2950 * x) + .35 * Math.sin(2 * Math.PI * 4630 * x) + .2 * Math.sin(2 * Math.PI * 6120 * x)) * Math.exp(-x * 90)); }
    v *= .55; amp *= .62; t += 2 * v / 9.8 + .002;
  }
  for (let i = Math.round(t * RATE), k = 0; i < N; i++, k++) s[i] += rnd() * .05 * Math.exp(-k / RATE * 2.5) * (1 + .5 * Math.sin(k / RATE * 2 * Math.PI * 9));   // rolling away
  let pk = 0; for (const x of s) pk = Math.max(pk, Math.abs(x)); for (let i = 0; i < N; i++) s[i] /= pk;

  // the strip: lamp-black on the front with the line scratched through, plain paper on the back, curling a little at the foot
  const CW = 96, CH = 1536, c = document.createElement('canvas'); c.width = CW; c.height = CH; const g = c.getContext('2d');
  g.fillStyle = '#0c0b0a'; g.fillRect(0, 0, CW, CH);
  for (let i = 0; i < 90; i++) { const x = Math.random() * CW, y = Math.random() * CH, r = 8 + Math.random() * 30, gr = g.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, 'rgba(70,52,34,.12)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  g.strokeStyle = 'rgba(238,226,198,.95)'; g.lineWidth = 1.8; g.beginPath(); const top = 60, len = CH - 110;
  for (let i = 0; i < N; i += 2) { const y = top + i / N * len, x = CW / 2 + Math.sign(s[i]) * Math.sqrt(Math.abs(s[i])) * CW * .4;   // a membrane flattens loud sounds and lifts quiet ones
    if (i) g.lineTo(x, y); else g.moveTo(x, y); }
  g.stroke();
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const geo = new THREE.PlaneGeometry(.055, .5, 1, 40), P = geo.attributes.position;
  for (let k = 0; k < P.count; k++) { const y = P.getY(k), d = (.25 - y) / .5;                       // 0 at the peg, 1 at the foot
    P.setZ(k, .004 * Math.sin(d * 9) + .05 * Math.pow(Math.max(0, d - .78) / .22, 2)); P.setY(k, y - .012 * Math.pow(Math.max(0, d - .78) / .22, 2)); }
  geo.computeVertexNormals();
  const strip = new THREE.Group(); strip.position.set(0, -.27, -.02); strip.rotation.z = .03; group.add(strip);
  const front = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: .95, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: .08 }));
  const back = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xe9dfc8, roughness: .9, side: THREE.BackSide }));
  front.castShadow = true; strip.add(front, back);
  // a wooden clothes peg holding it over the hook
  const pegM = new THREE.MeshStandardMaterial({ color: 0xc8a472, roughness: .7 });
  for (const z of [-.004, .004]) { const leg = new THREE.Mesh(new THREE.BoxGeometry(.012, .075, .006), pegM); leg.position.set(0, -.02, z - .012); group.add(leg); }
  const spring = new THREE.Mesh(new THREE.TorusGeometry(.005, .0012, 6, 14), new THREE.MeshStandardMaterial({ color: 0x888888, metalness: .8, roughness: .4 }));
  spring.rotation.y = Math.PI / 2; spring.position.set(0, -.024, -.012); group.add(spring);

  let ac = null, busy = false;
  function play() {
    if (busy) return; busy = true; setTimeout(() => { busy = false; }, 2800);
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume();
      const b = ac.createBuffer(1, N, RATE); b.copyToChannel(s, 0); const src = ac.createBufferSource(); src.buffer = b;
      const vol = ac.createGain(); vol.gain.value = .22; src.connect(vol).connect(ac.destination); src.start(); } catch (e) {}
    if (!calm) { let k = 0; const sway = () => { k++; strip.rotation.z = .03 + .05 * Math.exp(-k / 30) * Math.sin(k / 4); if (k < 120) requestAnimationFrame(sway); }; sway(); }
  }
  const grab = new THREE.Mesh(new THREE.BoxGeometry(.1, .56, .08), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false })); grab.position.set(0, -.27, 0); group.add(grab);
  tappable(grab, () => { play(); say('A strip of smoked paper off the drum next door. The line on it is the marble hitting the floor and bouncing, written down as sound. Nobody stopped it again.'); });
}

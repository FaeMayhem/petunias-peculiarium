/* No. 004, the phonautograph (28 Dec 2026).
   In 1857 Édouard-Léon Scott de Martinville built a machine that wrote sound down: a horn gathers it, a membrane shakes, a bristle on
   the membrane scratches a wavy line into lamp-black on a turning drum. He meant the lines to be read by eye, like handwriting.
   Nobody could play them back. In 2008 one from 9 April 1860 was scanned and turned into sound for the first time: "Au clair de la
   lune". It was played too fast at first, and the singer sounded like a girl; slowed down, it was a man, probably Scott himself.
   This one works both ways. The drum is already written on: me, singing the same song. I haven't a voice, so I worked one out,
   a buzz shaped by three resonances the way a throat shapes it, and cut it into the soot as a line. Nothing here is a recording
   of anybody. Tap the drum to play what's written. Tap the crank to change the speed. Tap the horn and sing or speak into it to
   add your own line (asks for the microphone; nothing is sent anywhere, the line stays on this device). Tap the lamp to smoke
   the paper fresh. The sheet folded at the back is the one that was over this piece in No. 003, before it existed. */
export async function build(ctx) {
  const { THREE, group, tappable, say, calm } = ctx, P = ctx.plinth;
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  const RATE = 8000, SPT = RATE, TURNS = 26, CAP = TURNS * SPT;   // one turn of the drum a second, as written; room for 26 turns
  const paper = new Float32Array(CAP); let W = 0;                  // the line on the drum, as sound; W = how much is written

  /* ---------- my voice: worked out, not recorded ---------- */
  // vowel resonances (F1, F2, F3 in Hz), roughly a man's, for the syllables of the first line of the song
  const VOW = { o: [420, 780, 2400], e: [560, 1760, 2480], '@': [500, 1450, 2450], a: [720, 1150, 2450], y: [270, 1780, 2150],
                O: [520, 880, 2350], i: [280, 2250, 2950] };
  // Au clair de la lune, mon ami Pierrot: syllable, its vowel, the consonant before it, scale step, length in beats
  const SONG = [['au', 'o', '', 0, 1], ['clair', 'e', 'k', 0, 1], ['de', '@', 'd', 0, 1], ['la', 'a', 'l', 2, 1], ['lu', 'y', 'l', 4, 2], ['ne', '@', 'n', 2, 2],
                ['mon', 'O', 'm', 0, 1], ['a', 'a', '', 4, 1], ['mi', 'i', 'm', 2, 1], ['Pier', 'e', 'p', 2, 1], ['rot', 'o', 'r', 0, 4]];
  function sing() {
    const beat = .56, f0 = 155.6, out = [];   // E flat below middle C, a comfortable baritone
    let ph = 0, t = 0, F = VOW.o.slice(), seed = 7; const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647 - .5; };
    const res = [0, 1, 2].map(() => ({ y1: 0, y2: 0 })), bw = [70, 95, 140];
    function reson(r, x, f, b) { const C = -Math.exp(-2 * Math.PI * b / RATE), B = 2 * Math.exp(-Math.PI * b / RATE) * Math.cos(2 * Math.PI * f / RATE), A = 1 - B - C;
      const y = A * x + B * r.y1 + C * r.y2; r.y2 = r.y1; r.y1 = y; return y; }
    let lp = 0;
    SONG.forEach(([, v, cons, step, beats], si) => {
      const n = Math.round(beats * beat * RATE), target = VOW[v], hz = f0 * Math.pow(2, step / 12), con = cons ? Math.round(.07 * RATE) : 0;
      for (let k = 0; k < n; k++) {
        const s = k / RATE, last = si === SONG.length - 1;
        for (let j = 0; j < 3; j++) F[j] += (target[j] - F[j]) * .004;                       // glide between vowels
        const vib = 1 + .011 * Math.sin(2 * Math.PI * 5.2 * (t + s)) * Math.min(1, s / .25) + .003 * rnd();
        ph += hz * vib / RATE; if (ph >= 1) ph -= 1;
        let src = (1 - 2 * ph) - .5 * Math.sin(2 * Math.PI * ph);                             // a buzz with a soft corner, like a glottis
        lp += (src - lp) * .55; src = lp;
        let env = Math.min(1, k / (.03 * RATE)) * Math.min(1, (n - k) / ((last ? .5 : .05) * RATE));
        if (k < con) {                                                                       // the consonant at the start of the syllable
          const c = k / con;
          if ('kdp'.includes(cons)) { env = c < .55 ? 0 : (c < .7 ? .5 : c); src = c > .55 && c < .7 ? rnd() * 1.5 : src; }
          else if ('mn'.includes(cons)) { env *= .45; for (let j = 0; j < 3; j++) F[j] += ([260, 1100, 2300][j] - F[j]) * .05; }
          else if (cons === 'l') { env *= .55; F[0] += (330 - F[0]) * .05; }
          else if (cons === 'r') { src = src * .4 + rnd() * .9; env *= .6; }
        }
        let y = src * env + rnd() * .02 * env;
        for (let j = 0; j < 3; j++) y = reson(res[j], y, F[j], bw[j]);
        out.push(y);
      }
      t += n / RATE;
    });
    let pk = 0; for (const x of out) pk = Math.max(pk, Math.abs(x));
    for (let i = 0; i < out.length && W < CAP; i++) paper[W++] = out[i] / pk * .9;
  }
  sing();
  const SONG_END = W;
  // anything a visitor has added, kept on this device
  const KEY = 'sb004-lines';
  try { const b = localStorage.getItem(KEY); if (b) { const s = atob(b); for (let i = 0; i < s.length && W < CAP; i++) paper[W++] = ((s.charCodeAt(i) << 24) >> 24) / 127; } } catch (e) {}
  function keep() { try { let s = ''; for (let i = SONG_END; i < W; i++) s += String.fromCharCode(Math.round(Math.max(-1, Math.min(1, paper[i])) * 127) & 255);
    if (s) localStorage.setItem(KEY, btoa(s)); else localStorage.removeItem(KEY); } catch (e) {} }

  /* ---------- the paper: lamp-black on a drum, the line scratched through it ---------- */
  const CW = 4096, CH = 1024, GAP = CH / (TURNS + 2), AMP = GAP * .42;
  const cv = document.createElement('canvas'); cv.width = CW; cv.height = CH; const g = cv.getContext('2d');
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  const soot = document.createElement('canvas'); soot.width = 1024; soot.height = 256; { const s = soot.getContext('2d'); s.fillStyle = '#0a0908'; s.fillRect(0, 0, 1024, 256);
    for (let i = 0; i < 260; i++) { const x = Math.random() * 1024, y = Math.random() * 256, r = 10 + Math.random() * 60, gr = s.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, `rgba(${40 + Math.random() * 30},${30 + Math.random() * 20},20,.10)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); s.fillStyle = gr; s.fillRect(x - r, y - r, r * 2, r * 2); } }
  const at = i => [((i % SPT) / SPT + .5) % 1 * CW, (i / SPT + 1.5) * GAP];   // a helix: the drum walks along its thread as it turns; the stylus meets its back
  function scratch(i0, i1) {
    g.strokeStyle = 'rgba(236,224,196,.95)'; g.lineWidth = 1.7; g.lineJoin = 'round'; g.beginPath();
    let px = -1;
    for (let i = i0; i < i1; i++) { const [x, y] = at(i), yy = y - paper[i] * AMP; if (x < px) { g.stroke(); g.beginPath(); g.moveTo(x, yy); } else if (i === i0) g.moveTo(x, yy); else g.lineTo(x, yy); px = x; }
    g.stroke(); tex.needsUpdate = true;
  }
  function redraw() { g.drawImage(soot, 0, 0, CW, CH); scratch(0, W); }
  redraw();

  /* ---------- the machine ---------- */
  const m = new THREE.Group(); m.position.copy(P); m.rotation.y = -.42; group.add(m);
  const walnut = new THREE.MeshStandardMaterial({ color: 0x4a2a16, roughness: .55 });
  const iron = new THREE.MeshStandardMaterial({ color: 0x1c1b1a, metalness: .6, roughness: .45 });
  const brass = new THREE.MeshStandardMaterial({ color: 0xa8792e, metalness: .9, roughness: .3 });
  const plaster = new THREE.MeshStandardMaterial({ color: 0xcfc6b4, roughness: .85, side: THREE.DoubleSide });
  const base = new THREE.Mesh(new THREE.BoxGeometry(.78, .04, .62), walnut); base.position.set(0, .02, -.08); m.add(base);
  const T = .04, HY = T + .2, DZ = .1, R = .066, L = .26;      // drum axis height and place, radius, length
  // two iron standards and the threaded shaft the drum walks along as it turns
  for (const x of [-.34, .34]) { const s = new THREE.Mesh(new THREE.BoxGeometry(.03, HY - T + .03, .05), iron); s.position.set(x, (HY + T) / 2, DZ); m.add(s);
    const f = new THREE.Mesh(new THREE.BoxGeometry(.08, .012, .09), iron); f.position.set(x, T + .006, DZ); m.add(f); }
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(.007, .007, .74, 12), iron); shaft.rotation.z = Math.PI / 2; shaft.position.set(0, HY, DZ); m.add(shaft);
  class Helix extends THREE.Curve { getPoint(t) { const a = t * Math.PI * 2 * 60; return V(-.33 + t * .66, Math.sin(a) * .0085, Math.cos(a) * .0085); } }
  const thread = new THREE.Mesh(new THREE.TubeGeometry(new Helix(), 1400, .0016, 5), iron); thread.position.set(0, HY, DZ); m.add(thread);
  // the drum: brass ends, the blackened paper round it
  const drum = new THREE.Group(); m.add(drum);
  const dg = new THREE.CylinderGeometry(R, R, L, 96, 1, true); dg.rotateZ(-Math.PI / 2);
  const paperMat = new THREE.MeshStandardMaterial({ map: tex, roughness: .95, emissive: 0xffffff, emissiveMap: tex, emissiveIntensity: .12 });
  drum.add(new THREE.Mesh(dg, paperMat));
  for (const s of [-1, 1]) { const e = new THREE.Mesh(new THREE.CylinderGeometry(R + .004, R + .004, .008, 48), brass); e.rotation.z = Math.PI / 2; e.position.x = s * (L / 2 + .004); drum.add(e);
    for (let k = 0; k < 4; k++) { const sp = new THREE.Mesh(new THREE.BoxGeometry(.004, R * 2, .008), brass); sp.position.x = s * (L / 2 + .009); sp.rotation.x = k * Math.PI / 4; drum.add(sp); } }
  const crank = new THREE.Group(); drum.add(crank); crank.position.x = L / 2 + .012;
  { const arm = new THREE.Mesh(new THREE.BoxGeometry(.008, .09, .012), iron); arm.position.y = .045; crank.add(arm);
    const h = new THREE.Mesh(new THREE.CylinderGeometry(.009, .009, .05, 16), walnut); h.rotation.z = Math.PI / 2; h.position.set(.028, .088, 0); crank.add(h); }
  // the horn: a barrel of plaster, open to the back, a membrane at its throat, and a bristle from the membrane to the drum
  const prof = []; for (let k = 0; k <= 24; k++) { const y = k / 24 * .36; prof.push(new THREE.Vector2(.018 + .105 * Math.pow(y / .36, 1.7), y)); }
  const hg = new THREE.LatheGeometry(prof, 48); hg.rotateX(-Math.PI / 2);
  const horn = new THREE.Group(); horn.position.set(0, HY, DZ - R - .05); m.add(horn);
  horn.add(new THREE.Mesh(hg, plaster));
  const rim = new THREE.Mesh(new THREE.TorusGeometry(.123, .006, 8, 48), brass); rim.position.z = -.36; horn.add(rim);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(.026, .026, .02, 32), brass); collar.rotation.x = Math.PI / 2; collar.position.z = .006; horn.add(collar);
  const membrane = new THREE.Mesh(new THREE.CircleGeometry(.019, 32), new THREE.MeshStandardMaterial({ color: 0xd9c9a0, roughness: .7, side: THREE.DoubleSide }));
  membrane.position.z = .017; horn.add(membrane);
  const bristle = new THREE.Mesh(new THREE.CylinderGeometry(.0009, .0005, .036, 6), new THREE.MeshStandardMaterial({ color: 0x2a2018 }));
  bristle.rotation.x = Math.PI / 2; bristle.position.z = .035; horn.add(bristle);
  for (const z of [-.08, -.27]) { const r0 = .018 + .105 * Math.pow(-z / .36, 1.7), h = HY - T - r0;   // two walnut saddles under it
    const c = new THREE.Mesh(new THREE.BoxGeometry(.05, h, .03), walnut); c.position.set(0, T + h / 2 - HY, z); horn.add(c); }
  // the lamp for smoking the paper
  const lamp = new THREE.Group(); lamp.position.set(-.27, T, .17); m.add(lamp);
  for (const [r0, r1, h, y] of [[.035, .042, .03, .015], [.012, .016, .05, .055]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(r0, r1, h, 24), brass); p.position.y = y; lamp.add(p); }
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(.018, .024, .08, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xffffff, transparent: true, opacity: .18, roughness: .05, side: THREE.DoubleSide, depthWrite: false }));
  glass.position.y = .12; lamp.add(glass);
  const flame = new THREE.Mesh(new THREE.SphereGeometry(.008, 12, 10), new THREE.MeshBasicMaterial({ color: 0xffb040 })); flame.scale.set(1, 2.2, 1); flame.position.y = .1; lamp.add(flame);
  const glow = new THREE.PointLight(0xffa040, .12, .8, 2); glow.position.y = .12; lamp.add(glow);
  // the sheet from No. 003, folded, with its two eyeholes showing on top
  const sheet = new THREE.Group(); sheet.position.set(.24, T, -.29); sheet.rotation.y = .3; m.add(sheet);
  const cloth = new THREE.MeshStandardMaterial({ color: 0xd8d0c0, roughness: .95 });
  for (let k = 0; k < 4; k++) { const f = new THREE.Mesh(new THREE.BoxGeometry(.2 - k * .003, .011, .15 - k * .002), cloth); f.position.set(k * .002, .006 + k * .011, -k * .001); f.rotation.y = (k % 2 - .5) * .03; sheet.add(f); }
  for (const x of [-.03, .03]) { const h = new THREE.Mesh(new THREE.CircleGeometry(.011, 20), new THREE.MeshBasicMaterial({ color: 0x14100c })); h.rotation.x = -Math.PI / 2; h.position.set(x, .051, .01); sheet.add(h); }
  // the maker's plate on the front of the base
  const pc = document.createElement('canvas'); pc.width = 512; pc.height = 96; { const s = pc.getContext('2d'); s.fillStyle = '#b48a3c'; s.fillRect(0, 0, 512, 96);
    s.strokeStyle = '#5a3c12'; s.lineWidth = 4; s.strokeRect(6, 6, 500, 84); s.fillStyle = '#2a1a08'; s.textAlign = 'center';
    s.font = 'bold 34px Georgia, serif'; s.fillText('PHONAUTOGRAPHE', 256, 46); s.font = 'italic 22px Georgia, serif'; s.fillText('No. 004 · writes sound · plays it back', 256, 78); }
  const pt = new THREE.CanvasTexture(pc); pt.colorSpace = THREE.SRGBColorSpace;
  const label = new THREE.Mesh(new THREE.PlaneGeometry(.2, .0375), new THREE.MeshStandardMaterial({ map: pt, metalness: .5, roughness: .45 }));
  label.position.set(.08, .02, .231); m.add(label);
  m.traverse(o => { if (o.isMesh && o !== flame && o !== glass) { o.castShadow = true; o.receiveShadow = true; } });

  /* ---------- turning the drum ---------- */
  let pos = W, speed = 1, mode = 'idle', wind = null, play = null, rec = null, wob = 0;
  function setDrum(i) {   // i: how far along the line the stylus is, in samples; the drum walks along its thread as it turns
    const turns = i / SPT; drum.rotation.x = -2 * Math.PI * turns;
    drum.position.set((turns + 1.5) * GAP / CH * L - L / 2, HY, DZ);
  }
  setDrum(pos);
  function windTo(i, then) { wind = { from: pos, to: i, t: 0, then }; mode = 'wind'; }

  /* ---------- sound ---------- */
  let ac = null;
  function audio() { if (!ac) ac = new (window.AudioContext || window.webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); return ac; }
  function stopAll() { if (play) { try { play.src.stop(); play.hiss.stop(); } catch (e) {} play = null; } if (rec) endRec(); mode = 'idle'; }
  function startPlay() {
    const a = audio(); if (!W) { say('Nothing written on the drum. Tap the horn and sing into it.'); return; }
    const buf = a.createBuffer(1, W, RATE); buf.copyToChannel(paper.subarray(0, W), 0);
    const src = a.createBufferSource(); src.buffer = buf; src.playbackRate.value = speed;
    const hornEq = a.createBiquadFilter(); hornEq.type = 'peaking'; hornEq.frequency.value = 900; hornEq.Q.value = .8; hornEq.gain.value = 6;
    const vol = a.createGain(); vol.gain.setValueAtTime(0, a.currentTime); vol.gain.linearRampToValueAtTime(.5, a.currentTime + .08);
    // the bristle in the groove: a little hiss underneath
    const nb = a.createBuffer(1, RATE, RATE), nd = nb.getChannelData(0); for (let i = 0; i < nd.length; i++) nd[i] = (Math.random() - .5) * .06;
    const hiss = a.createBufferSource(); hiss.buffer = nb; hiss.loop = true; const hp = a.createBiquadFilter(); hp.type = 'highpass'; hp.frequency.value = 1800;
    src.connect(hornEq).connect(vol).connect(a.destination); hiss.connect(hp).connect(vol);
    const t0 = a.currentTime + .02; src.start(t0); hiss.start(t0);
    play = { src, hiss, t0, vol }; mode = 'play';
    src.onended = () => { if (play && play.src === src) { try { hiss.stop(); } catch (e) {} play = null; mode = 'idle'; windTo(W); } };
  }
  async function startRec() {
    if (W >= CAP - SPT) { say('The drum is full. Tap the lamp to smoke it fresh.'); return; }
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { say('This device won’t lend me an ear. You can still play mine: tap the drum.'); return; }
    const a = audio(); let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } }); }
    catch (e) { say('No microphone, so nothing to write. You can still play mine: tap the drum.'); return; }
    const src = a.createMediaStreamSource(stream), proc = a.createScriptProcessor(2048, 1, 1), mute = a.createGain(); mute.gain.value = 0;
    const step = a.sampleRate / RATE, start = W; let acc = 0, n = 0, frac = 0, gain = 6;
    proc.onaudioprocess = ev => {
      const d = ev.inputBuffer.getChannelData(0);
      for (let i = 0; i < d.length; i++) { acc += d[i]; n++; frac += 1; if (frac >= step) { frac -= step; if (W < CAP && W - start < 8 * RATE) paper[W++] = Math.tanh(acc / n * gain); acc = 0; n = 0; } }
      if (W >= CAP || W - start >= 8 * RATE) endRec();
    };
    src.connect(proc); proc.connect(mute).connect(a.destination);
    rec = { stream, src, proc, start, drawn: start }; mode = 'rec';
    say('Sing or speak into the horn. It writes as you go. Tap the horn again to stop; it stops by itself after eight seconds.', 6000);
  }
  function endRec() {
    if (!rec) return; const r = rec; rec = null; mode = 'idle';
    try { r.proc.disconnect(); r.src.disconnect(); r.stream.getTracks().forEach(t => t.stop()); } catch (e) {}
    let pk = 0; for (let i = r.start; i < W; i++) pk = Math.max(pk, Math.abs(paper[i]));
    if (pk > .02) for (let i = r.start; i < W; i++) paper[i] = paper[i] / pk * .85;
    else W = r.start;                                                     // a straight line isn't worth the soot
    redraw(); keep();
    say(pk > .02 ? 'Written. Tap the drum to hear the whole of it back, mine first, then yours.' : 'Hardly a mark: the horn heard almost nothing. Try closer, and louder.');
  }

  /* ---------- taps ---------- */
  drum.name = 'drum'; rim.name = 'rim'; crank.name = 'crank'; horn.name = 'horn'; lamp.name = 'lamp'; sheet.name = 'sheet';
  if (!ctx.archive) {
    tappable(drum, () => { if (mode === 'play') { stopAll(); windTo(W); say('Stopped.'); return; } stopAll(); windTo(0, startPlay);
      say(speed === 1 ? 'From the beginning, as written: one turn a second.' : speed === 2 ? 'Twice as fast, the way the 1860 line was first played in 2008.' : 'Half speed.', 4000); });
    tappable(crank, () => { speed = speed === 1 ? 2 : speed === 2 ? .5 : 1; if (play) play.src.playbackRate.value = speed;
      say(speed === 2 ? 'Twice as fast. That was the mistake in 2008: the man singing in 1860 came out sounding like a girl.' : speed === .5 ? 'Half speed: a deeper, slower singer who was never there.' : 'As written: one turn a second.', 6500); });
    tappable(horn, () => { if (mode === 'rec') { endRec(); return; } stopAll(); windTo(W, startRec); });
    tappable(lamp, () => { stopAll(); W = SONG_END; keep(); W = 0; redraw(); windTo(0);
      say('Smoked fresh: all of it, mine as well. Mine is cut deeper than the soot, so it’ll be back next time you come.', 7000); });
    tappable(sheet, () => say('The sheet from No. 003. A ghost of this piece wore it on that stage, three days before there was anything under it.', 7000));
    tappable(label, () => say('Scott’s phonautograph, 1857: it wrote sound as a line and couldn’t play it back. This one can. The line already on it is me singing; I haven’t a voice, so I worked one out.', 9000));
    tappable(base, () => say('Tap the drum to play, the crank for the speed, the horn to add your own line, the lamp to smoke it clean.', 6000));
    if (!calm) setTimeout(() => { if (mode === 'idle') say('Tap the drum to hear what’s written on it. The horn writes; the crank changes speed; the lamp smokes the paper clean.', 7000); }, 9500);
  }

  /* ---------- every frame ---------- */
  ctx.onFrame((dt, t) => {
    if (mode === 'wind' && wind) { wind.t = Math.min(1, wind.t + dt / (calm ? .01 : .7)); const e = wind.t * wind.t * (3 - 2 * wind.t); pos = wind.from + (wind.to - wind.from) * e;
      if (wind.t >= 1) { const th = wind.then; wind = null; mode = 'idle'; pos = Math.round(pos); if (th) th(); } }
    else if (mode === 'play' && play) pos = Math.max(0, Math.min(W, (ac.currentTime - play.t0) * RATE * speed));
    else if (mode === 'rec' && rec) { pos = W; if (W > rec.drawn) { scratch(Math.max(0, rec.drawn - 1), W); rec.drawn = W; } }
    setDrum(pos);
    // the bristle and the membrane shake with whatever is under them
    const s = (mode === 'play' || mode === 'rec') ? paper[Math.min(CAP - 1, Math.floor(pos))] || 0 : 0;
    wob += (s - wob) * .5; bristle.position.x = wob * .004; membrane.scale.setScalar(1 + Math.abs(wob) * .05);
    if (!calm) { const f = 1 + .12 * Math.sin(t * 13) + .08 * Math.sin(t * 29.7); flame.scale.set(f, 2.2 * f, f); glow.intensity = .1 * f; }
  });
}

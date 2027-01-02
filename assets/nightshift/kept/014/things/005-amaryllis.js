/* An amaryllis in a pot on the cupboard, by the kettle (25 Dec 2026). Planted on Christmas Day. Everything it does, it does from the clock,
   the way the bells and the snail do, so nobody has to water it and nobody has to remember how far it had got: a fortnight of nothing, then a
   stalk, then four red flowers in about seven weeks, then the leaves for the rest of the year, then it rests, then it goes again.
   Nothing is saved. Test with ?now=2027-02-12T20:00:00Z (in flower) or ?now=2027-07-01T12:00:00Z (all leaves). NS.plant.state() says where it is. */
export const PLANTED = Date.parse('2026-12-25T05:00:00Z'), DAY = 864e5, YEAR = 365;   // midnight, Christmas morning, Boston

const smooth = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
/* where it is, d days after planting: every number is 0 to 1 */
export function state(ms) {
  const days = (ms - PLANTED) / DAY, year = Math.max(0, Math.floor(days / YEAR)), d = days < 0 ? -1 : days - year * YEAR;
  const rise = smooth(8, 34, d), scapeLife = 1 - smooth(62, 88, d), swell = smooth(22, 42, d), blush = smooth(32, 44, d);
  const flowers = [0, 1, 2, 3].map(k => ({ open: smooth(42 + 2.5 * k, 47 + 2.5 * k, d), fade: smooth(58 + 2 * k, 68 + 2 * k, d) }));
  const leaves = [0, 1, 2, 3, 4, 5].map(j => { const e = 16 + 8 * j; return { len: smooth(e, e + 75, d) * (1 - smooth(288, 312, d) * .92), yellow: smooth(262, 296, d) }; });
  return { days, year, d, rise, scapeLife, swell, blush, flowers, leaves, bare: d < 8 || d > 312 };
}

export async function build({ THREE, group, tappable, say, now, onFrame, log }) {
  const V = (x, y, z) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c), rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(2025);
  const canvas = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
  const put = (geo, m, parent = group) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
  group.position.set(1.9, .865, -.47);   // on the worktop, against the wall, between the kettle and the mug

  /* ---------- the pot, the saucer, the soil, the bulb ---------- */
  const clay = new THREE.MeshStandardMaterial({ roughness: .92, map: canvas(256, 256, (g, w, h) => { g.fillStyle = '#b4633c'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 900; i++) { g.fillStyle = `rgba(${rnd() < .5 ? '232,190,150' : '120,60,36'},${rnd() * .18})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 1 + rnd() * 6, 1 + rnd() * 3, rnd() * 3, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(236,228,210,.28)'; for (let y = 0; y < h; y += 2) { const k = .5 + .5 * Math.sin(y * .09) * Math.sin(y * .031); if (y < h * .35) g.fillRect(0, y, w * k, 1); } }) });   // lime bloom near the rim
  const pot = [[.047, 0], [.050, .004], [.062, .105], [.063, .112], [.070, .118], [.070, .132], [.064, .133], [.058, .128], [.057, .105], [.046, .012], [.03, .012]].map(p => new THREE.Vector2(...p));
  put(new THREE.LatheGeometry(pot, 40), clay).position.y = .009;
  put(new THREE.LatheGeometry([[0, 0], [.072, 0], [.076, .004], [.078, .013], [.074, .014], [.07, .005], [0, .005]].map(p => new THREE.Vector2(...p)), 40), clay);
  const soil = put(new THREE.CircleGeometry(.057, 40), new THREE.MeshStandardMaterial({ roughness: 1, map: canvas(256, 256, (g, w, h) => { g.fillStyle = '#2e2117'; g.fillRect(0, 0, w, h); for (let i = 0; i < 1600; i++) { g.fillStyle = `rgba(${rnd() < .6 ? '70,52,36' : '150,132,108'},${rnd() * .5})`; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 1 + rnd() * 4, 1 + rnd() * 3, rnd() * 3, 0, 7); g.fill(); } }) }));
  soil.rotation.x = -Math.PI / 2; soil.position.y = .112; soil.castShadow = false;
  const skin = new THREE.MeshStandardMaterial({ roughness: .8, map: canvas(256, 128, (g, w, h) => { g.fillStyle = '#9a6a3c'; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 2) { g.fillStyle = `rgba(${rnd() < .5 ? '60,34,16' : '214,172,120'},${rnd() * .3})`; g.fillRect(x, 0, 1 + rnd() * 2, h); } for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(50,28,12,${.2 + rnd() * .3})`; g.lineWidth = 1; g.beginPath(); const x = rnd() * w; g.moveTo(x, rnd() * h); g.lineTo(x + (rnd() - .5) * 8, rnd() * h); g.stroke(); } }) });
  const bulb = put(new THREE.SphereGeometry(.034, 28, 20), skin); bulb.scale.set(1, .86, 1); bulb.position.y = .118;
  const neck = put(new THREE.CylinderGeometry(.012, .019, .034, 20), skin); neck.position.y = .158;
  const NECK = V(0, .174, 0);

  /* ---------- the label ---------- */
  { const tag = put(new THREE.BoxGeometry(.026, .1, .0012), new THREE.MeshStandardMaterial({ roughness: .6, map: canvas(128, 512, (g, w, h) => { g.fillStyle = '#f1efe6'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2420'; g.textAlign = 'center';
      g.save(); g.translate(w / 2, 40); g.rotate(Math.PI / 2); g.font = '34px "Special Elite"'; g.fillText('Amaryllis', 150, 12); g.font = '26px "Special Elite"'; g.fillText('planted Christmas Day 2026', 150, 46); g.restore(); }) }));
    tag.position.set(-.035, .13, .035); tag.rotation.set(.18, .9, -.25); }

  /* ---------- helpers for growing things ---------- */
  const live = new THREE.Group(); group.add(live);
  const plant = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide });
  function sheet(NU, NV, at) {   // a surface from at(u, v) -> { p, c }
    const P = [], K = [], I = []; for (let i = 0; i <= NU; i++) for (let j = 0; j <= NV; j++) { const { p, c } = at(i / NU, j / NV); P.push(p.x, p.y, p.z); K.push(c.r, c.g, c.b); }
    for (let i = 0; i < NU; i++) for (let j = 0; j < NV; j++) { const p = i * (NV + 1) + j, q = p + NV + 1; I.push(p, q, p + 1, p + 1, q, q + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); g.computeVertexNormals(); return g; }
  /* a curve as a list of points, with a frame at each: t along, n and b across */
  function frames(pts) { const out = []; for (let i = 0; i < pts.length; i++) { const t = pts[Math.min(pts.length - 1, i + 1)].clone().sub(pts[Math.max(0, i - 1)]).normalize(), up = Math.abs(t.y) > .9 ? V(1, 0, 0) : V(0, 1, 0), n = up.clone().cross(t).normalize(), b = t.clone().cross(n); out.push({ p: pts[i], t, n, b }); } return out; }
  const along = (fr, u) => { const x = u * (fr.length - 1), i = Math.min(fr.length - 2, Math.floor(x)), k = x - i, mix = q => fr[i][q].clone().lerp(fr[i + 1][q], k); return { p: mix('p'), n: mix('n').normalize(), b: mix('b').normalize(), t: mix('t').normalize() }; };
  const LEAN = V(-.95, 0, .3).normalize();   // towards the lamp, which is out in the room

  /* ---------- what it looks like, for the state it's in ---------- */
  let shown = null;
  function grow(st) {
    while (live.children.length) { const o = live.children.pop(); o.geometry.dispose(); }
    const H = .47 * st.rise * (.12 + .88 * st.scapeLife) * (st.d < 0 ? 0 : 1);
    // the flower stalk, leaning out towards the light, and going yellow when it's done
    if (H > .01) { const pts = []; for (let i = 0; i <= 24; i++) { const u = i / 24; pts.push(NECK.clone().addScaledVector(LEAN, .22 * H * u * u).add(V(0, H * u, 0))); }
      const fr = frames(pts), dead = 1 - st.scapeLife, c0 = C(0x6d3a2c).lerp(C(0x5c8d3c), .6).lerp(C(0xb89a4c), dead), c1 = C(0x5f9b40).lerp(C(0xc2a35a), dead);
      live.add(put(sheet(24, 14, (u, v) => { const f = along(fr, u), r = (.011 - .004 * u) * (1 - .3 * dead), a = v * 2 * Math.PI; return { p: f.p.clone().addScaledVector(f.n, r * Math.cos(a)).addScaledVector(f.b, r * Math.sin(a)), c: c0.clone().lerp(c1, u) }; }), plant));
      const top = fr[fr.length - 1], tip = top.p.clone(), dir = top.t.clone();
      // four flowers in a ring at the top, each on its own short stalk: buds first, then open, then over
      st.flowers.forEach((f, k) => { if (f.fade >= 1 || st.swell < .02) return; const a = k * Math.PI / 2 + .6, side = V(Math.cos(a), 0, Math.sin(a)), tilt = (.75 - .25 * f.open) + 1.0 * f.fade * f.fade;   // up at first, out when open, down when over
        const out = side.clone().multiplyScalar(Math.sin(tilt)).add(V(0, Math.cos(tilt), 0)).normalize(), ped = .012 + .04 * st.swell, base = tip.clone().addScaledVector(out, ped), L = (.028 + .028 * st.swell) * (1 - .2 * f.fade) + .055 * f.open;
        const n = out.clone().cross(V(0, 1, 0)).normalize(), b = out.clone().cross(n), red = C(0xb41a10).lerp(C(0x7a4a3a), f.fade), throat = C(0xe9ecc8).lerp(C(0xb9a58a), f.fade), green = C(0x5f9b40).lerp(C(0x8a7a40), f.fade), bud = C(0x8b3b2e), pale = C(0xf3dcd2).lerp(C(0x9a7a6a), f.fade);
        const pf = frames([tip.clone(), tip.clone().addScaledVector(out, ped * .5).addScaledVector(V(0, 1, 0), .004), base.clone()]);   // the pedicel
        live.add(put(sheet(6, 10, (u, v) => { const q = along(pf, u), r = .0045 - .001 * u, g = v * 2 * Math.PI; return { p: q.p.clone().addScaledVector(q.n, r * Math.cos(g)).addScaledVector(q.b, r * Math.sin(g)), c: green }; }), plant));
        live.add(put(sheet(28, 30, (u, v) => { const ang = v * 2 * Math.PI, lobe = 1 - .22 * Math.pow(Math.max(0, -Math.cos(6 * ang)), 3) * smooth(.55, 1, u) * f.open, bR = .014 * st.swell * Math.sin(Math.PI * Math.pow(u, .85)) * (.6 + .4 * st.swell), oR = (.007 + .068 * Math.pow(smooth(.12, 1, u), 2.1)) * lobe;
          const r = bR + (oR - bR) * f.open, back = .016 * f.open * Math.pow(smooth(.7, 1, u), 2), p = base.clone().addScaledVector(out, L * u - back).addScaledVector(n, r * Math.cos(ang)).addScaledVector(b, r * Math.sin(ang));
          const stripe = Math.pow(Math.max(0, Math.cos(6 * ang)), 6), c = green.clone().lerp(bud, st.blush * (1 - f.open)).lerp(throat.clone().lerp(red, smooth(.3, .7, u)).lerp(pale, stripe * .3 * smooth(.45, 1, u)), f.open); return { p, c }; }), plant));
        // six stamens and a style, once it's open
        if (f.open > .5) { for (let s = 0; s < 7; s++) { const ang = s / 6 * 2 * Math.PI, pts = []; for (let i = 0; i <= 8; i++) { const u = i / 8, w = s === 6 ? 0 : .004 + .022 * u, sag = .014 * u * u; pts.push(base.clone().addScaledVector(out, .03 + .075 * u).addScaledVector(n, w * Math.cos(ang)).addScaledVector(b, w * Math.sin(ang) - sag)); }
            const fr2 = frames(pts); live.add(put(sheet(8, 6, (u, v) => { const q = along(fr2, u), r = .0011, g = v * 2 * Math.PI; return { p: q.p.clone().addScaledVector(q.n, r * Math.cos(g)).addScaledVector(q.b, r * Math.sin(g)), c: pale }; }), plant));
            const tipP = pts[8], yel = C(s === 6 ? 0xd9c8a0 : 0xd8b23a).lerp(C(0x6a5a40), f.fade); live.add(put(sheet(6, 8, (u, v) => { const g = v * 2 * Math.PI, rr = .0026 * Math.sin(Math.PI * u); return { p: tipP.clone().addScaledVector(out, .007 * u).addScaledVector(n, rr * Math.cos(g)).addScaledVector(b, rr * Math.sin(g)), c: yel }; }), plant)); } } }); }
    // the leaves: straps out of the neck, arching over as they get long, yellow in the autumn
    st.leaves.forEach((lf, j) => { if (lf.len < .01) return; const len = (.36 + .05 * (j % 3)) * lf.len, az = j * 1.9 + .4, side = V(Math.cos(az), 0, Math.sin(az)), pts = [], p = NECK.clone().add(side.clone().multiplyScalar(.012)); let tilt = .22 + .1 * (j % 2);
      for (let i = 0; i <= 20; i++) { const u = i / 20; pts.push(p.clone()); tilt = .22 + (1.25 * Math.pow(u, 1.5)) * Math.min(1.2, len / .36); p.addScaledVector(side, Math.sin(tilt) * len / 20).add(V(0, Math.cos(tilt) * len / 20, 0)); }
      const fr = frames(pts), g0 = C(0x2f6b2a).lerp(C(0xc9b24a), lf.yellow).lerp(C(0x8a6a34), Math.pow(lf.yellow, 3)), g1 = C(0x4f9440).lerp(C(0xd9c25a), lf.yellow), rib = C(0xa9c98a).lerp(C(0xe0d28a), lf.yellow), w0 = .025 * Math.min(1, lf.len * 1.6);
      const wide = V(0, 1, 0).cross(side).normalize();
      live.add(put(sheet(20, 6, (u, v) => { const f = along(fr, u), x = v * 2 - 1, w = w0 * Math.sqrt(Math.max(0, 1 - Math.pow(Math.max(0, (u - .78) / .22), 2))) * (1 - .25 * u), up = wide.clone().cross(f.t).normalize(); if (up.y < 0) up.negate();
        const q = f.p.clone().addScaledVector(wide, x * w).addScaledVector(up, .006 * (1 - x * x) * w / .025 - .02 * lf.yellow * u * u); return { p: q, c: g0.clone().lerp(g1, Math.abs(x)).lerp(rib, Math.pow(1 - Math.abs(x), 8) * .7) }; }), plant)); });
    shown = st;
  }
  const same = (a, b) => a && b && Math.abs(a.rise - b.rise) + Math.abs(a.scapeLife - b.scapeLife) + Math.abs(a.swell - b.swell) + Math.abs(a.blush - b.blush) + a.flowers.reduce((s, f, k) => s + Math.abs(f.open - b.flowers[k].open) + Math.abs(f.fade - b.flowers[k].fade), 0) + a.leaves.reduce((s, l, k) => s + Math.abs(l.len - b.leaves[k].len) + Math.abs(l.yellow - b.leaves[k].yellow), 0) < .004;
  let st = state(now()); grow(st); let tick = 0;
  onFrame(dt => { if ((tick += dt) < 60) return; tick = 0; const s = state(now()); if (!same(s, shown)) grow(s); st = s; });   // it looks again once a minute, and only grows if there's anything to see

  /* ---------- what it says ---------- */
  const words = () => { const d = st.d, wk = n => n === 1 ? 'a week' : 'about ' + n + ' weeks', open = st.flowers.filter(f => f.open > .5 && f.fade < .9).length;
    if (d < 0) return 'An amaryllis. Well, it will be. The bulb goes in on Christmas Day.';
    const yr = st.year ? ' It’s been through this ' + (st.year === 1 ? 'once' : st.year + ' times') + ' already.' : '';
    if (d < 8) return 'An amaryllis, planted on Christmas Day. Nothing to see yet. It takes a fortnight to think about it.' + yr;
    if (d < 34) return 'An amaryllis, planted on Christmas Day. The stalk’s coming up, and it’ll flower in ' + wk(Math.max(1, Math.round((45 - d) / 7))) + '.' + yr;
    if (d < 42) return 'An amaryllis. Four buds, and they’re going red. It won’t be long now.' + yr;
    if (d < 60) return 'An amaryllis. ' + (open === 4 ? 'All four flowers are out.' : open === 1 ? 'The first flower’s open.' : open + ' flowers are open.') + ' They last about a fortnight.' + yr;
    if (d < 88) return 'An amaryllis. The flowers are over for this year. The leaves stay, to feed the bulb for next time.' + yr;
    if (d < 262) return 'An amaryllis. It flowered in ' + (st.year ? 'February' : 'February 2027') + '. The leaves are doing the work now, for next Christmas.' + yr;
    if (d < 312) return 'An amaryllis. The leaves are going over. It’s not dying, it’s going to sleep till December.' + yr;
    return 'An amaryllis, resting. It starts again at Christmas.' + yr; };
  tappable(group, () => say(words()));
  window.NS.plant = { state: () => st, grow: ms => { st = state(ms); grow(st); }, words };
}

// Flat pictures of the rooms next to the stairs, for the stairwell to hang where their walls are: node tools/house_cards.js
// Each wall, floor or ceiling is photographed from the middle of its own room, square on, so the picture fits the wall exactly. Writes assets/stairs-baked/card-*.webp and cards.json.
// The hall and the landing are taken as Petunia keeps them of an evening (PEC_HOURT to change). Run it again when either room's look changes.
const T = require('../tests/lib/house'), fs = require('fs'), path = require('path'), { execSync } = require('child_process');
const OY = 5.35, L = 3.95, PX = 640, dest = path.join(__dirname, '..', 'assets', 'stairs-baked');
const ROOMS = { hall: { W: 3.8, D: 9, H: 3.7, move: (p) => [p[0], p[1] + OY, p[2]], faces: ['n', 'e', 'w', 'ceil', 'floor'], over: [0.02, -2.7] },      // over: the hall's ceiling stops here, where the upper flight comes through it (x from, y to)
  land: { W: 4.6, D: 4.6, H: 3.3, move: (p) => [p[0], p[1] - 2.2 + OY, p[2] + L], faces: ['n', 'e', 'w', 's', 'ceil', 'floor'], gap: [0.02, 1.6], well: [0.02, 1.6, -2.3, -0.9] } };
function face(r, f) {                      // the quad (bottom left, bottom right, top right, top left, as seen), where the eye looks, which way is up, how wide and tall, how far
  const { W, D, H } = r, w = W / 2, d = D / 2;
  if (f === 'n') return { q: [[-w, d, 0], [w, d, 0], [w, d, H], [-w, d, H]], to: [0, 1, 0], up: [0, 0, 1], a: W, b: H, far: d };
  if (f === 'e') return { q: [[w, d, 0], [w, -d, 0], [w, -d, H], [w, d, H]], to: [1, 0, 0], up: [0, 0, 1], a: D, b: H, far: w };
  if (f === 'w') return { q: [[-w, -d, 0], [-w, d, 0], [-w, d, H], [-w, -d, H]], to: [-1, 0, 0], up: [0, 0, 1], a: D, b: H, far: w };
  if (f === 's') return { q: [[w, -d, 0], [-w, -d, 0], [-w, -d, H], [w, -d, H]], to: [0, -1, 0], up: [0, 0, 1], a: W, b: H, far: d };
  if (f === 'floor') return { q: [[-w, -d, 0], [w, -d, 0], [w, d, 0], [-w, d, 0]], to: [0, 0, -1], up: [0, 1, 0], a: W, b: D, far: H / 2 };
  return { q: [[w, -d, H], [-w, -d, H], [-w, d, H], [w, d, H]], to: [0, 0, 1], up: [0, 1, 0], a: W, b: D, far: H / 2 };
}
(async () => {
  const house = await T.open(), v = await T.visitor(house, 'desktop', { 'pec-curator': '1' }, { viewport: { width: 800, height: 800 }, deviceScaleFactor: 1 }), p = v.page, cards = [];
  for (const [id, r] of Object.entries(ROOMS)) {
    await p.goto('/lab/house.html?still=1&room=' + id + '&hourt=' + (process.env.PEC_HOURT || '2026-12-28T21:00') + '&skyt=' + (process.env.PEC_HOURT || '2026-12-28T21:00')); await p.waitForFunction((x) => window.__pb && window.__pb.current && window.__pb.current() === x, id, { timeout: 90000 }); await p.waitForTimeout(1500);
    for (const f of r.faces) {
      const F = face(r, f), hpx = PX, wpx = Math.max(64, Math.min(2048, Math.round(PX * F.a / F.b)));
      const url = await p.evaluate(({ F, H, wpx, hpx }) => { const P = window.__pb, cam = P.camera.clone(), Y = (q) => [q[0], q[2], -q[1]], e = Y([0, 0, H / 2]), t = Y(F.to), u = Y(F.up);
        cam.fov = 2 * Math.atan(F.b / 2 / F.far) * 180 / Math.PI; cam.aspect = F.a / F.b; cam.near = 0.05; cam.far = 60; cam.position.set(...e); cam.up.set(...u); cam.lookAt(e[0] + t[0], e[1] + t[1], e[2] + t[2]); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
        const R = P.renderer, cv = R.domElement, was = [cv.clientWidth, cv.clientHeight]; R.setSize(wpx, hpx, false); R.render(P.scene, cam); const s = cv.toDataURL('image/png'); R.setSize(was[0], was[1], false); P.draw(); return s; }, { F, H: r.H, wpx, hpx });
      const name = `card-${id}-${f}`, png = `/tmp/${name}.png`; fs.writeFileSync(png, Buffer.from(url.split(',')[1], 'base64'));
      execSync(`python3 -c "from PIL import Image; Image.open('${png}').convert('RGB').save('${path.join(dest, name + '.webp')}', quality=78, method=6)"`);
      const quad = (q, z) => q.map((c) => r.move([c[0], c[1], c[2] + (z || 0)]).map((n) => +n.toFixed(3)));
      if (f === 'floor' && r.well) {                                       // the landing's floor, with the well left open
        const [a, b, c, d] = r.well, w = r.W / 2, dd = r.D / 2, piece = (x0, x1, y0, y1) => cards.push({ img: name + '.webp', quad: quad([[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]]), uv: [(x0 + w) / r.W, (y0 + dd) / r.D, (x1 + w) / r.W, (y1 + dd) / r.D].map((n) => +n.toFixed(4)) });
        piece(-w, a, -dd, dd); piece(b, w, -dd, dd); piece(a, b, d, dd);
      } else if (f === 's') {                                              // the landing's own stair wall, either side of the opening, just clear of the stairwell's woodwork
        const w = r.W / 2, y = -r.D / 2 + 0.12, piece = (x0, x1) => cards.push({ img: name + '.webp', quad: quad([[x1, y, 0], [x0, y, 0], [x0, y, r.H], [x1, y, r.H]]), uv: [(w - x1) / r.W, 0, (w - x0) / r.W, 1].map((n) => +n.toFixed(4)) });
        piece(-w, r.gap[0]); piece(r.gap[1], w);
      } else if (f === 'ceil' && r.over) {
        const [a, b] = r.over, w = r.W / 2, d = r.D / 2, piece = (x0, x1, y0, y1) => cards.push({ img: name + '.webp', quad: quad([[x1, y0, r.H], [x0, y0, r.H], [x0, y1, r.H], [x1, y1, r.H]]), uv: [(w - x1) / r.W, (y0 + d) / r.D, (w - x0) / r.W, (y1 + d) / r.D].map((n) => +n.toFixed(4)) });
        piece(-w, a, -d, d); piece(a, w, b, d);
      } else cards.push({ img: name + '.webp', quad: quad(F.q) });
      console.log(name, wpx + 'x' + hpx);
    }
  }
  fs.writeFileSync(path.join(dest, 'cards.json'), JSON.stringify(cards)); console.log('errors', JSON.stringify(v.seen.errors)); await v.close(); await house.close();
})().catch((e) => { console.error('FAILED', e); process.exit(1); });

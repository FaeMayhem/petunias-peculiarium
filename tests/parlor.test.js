/* The front parlor in real 3D (lab/parlor-baked.html): what you can tap, walking about, the lamps, the door, and the flames. 28 Dec 2026. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house, v, p; const PAGE = '/lab/parlor-baked.html?still=1';
const open = async (q = '') => { await p.goto(PAGE + q); await p.waitForFunction(() => window.__pb, null, { timeout: 120000 }); };
before(async () => { house = await T.open(); v = await T.visitor(house, 'phone', { 'pec-curator': '1' }); p = v.page; }); after(async () => { await v.close(); await house.close(); });

test('everything tappable can be reached by a finger from somewhere you can stand, and answers', async () => {
  await open();
  const missed = await p.evaluate(() => {
    const P = window.__pb, V = P.camera.position.constructor, left = new Set(P.boxes.map((b) => b.k)), spots = []; const GI = 54;
    P.grid.forEach((g, n) => { if (g && n % 7 === 0) spots.push([-2.7 + (n % GI + 0.5) * 0.1, -2.5 + (Math.floor(n / GI) + 0.5) * 0.1]); });
    for (const [x, z] of spots) for (const b of P.boxes) { if (!left.has(b.k)) continue; const c = b.box.getCenter(new V()), d = c.clone().sub(new V(x, 1.5, z));
      P.stand(x, -z, 1.5, Math.atan2(-d.x, -d.z), Math.max(-1.1, Math.min(1.1, Math.atan2(d.y, Math.hypot(d.x, d.z))))); const s = c.project((P.under(0, 0), P.camera)), o = P.under((s.x + 1) / 2 * innerWidth, (1 - s.y) / 2 * innerHeight); if (o && o.k === b.k) left.delete(b.k); }
    return [...left]; });
  assert.deepEqual(missed, []);
  const dumb = await p.evaluate(() => Object.keys(window.__pb.SAY).filter((k) => k !== 'parlordoor').filter((k) => { document.getElementById('pb-say').textContent = ''; window.__pb.use(k); const t = document.getElementById('pb-say').textContent; return t.length < 10 || /\u2014|undefined/.test(t); }));
  assert.deepEqual(dumb, []); assert.deepEqual(v.seen.errors, []);
});
test('tapping the floor walks there, round the furniture, and Straight puts you back at the door', async () => {
  await open();
  const r = await p.evaluate(async () => { const P = window.__pb, on = () => { const [x, z] = P.state().at, n = Math.floor((z + 2.5) / 0.1) * 54 + Math.floor((x + 2.7) / 0.1); return P.grid[n] || P.grid[n - 1] || P.grid[n + 1] || P.grid[n - 54] || P.grid[n + 54]; };
    const from = P.state().at; P.goTo(-1.9, -0.1); let off = 0; while (P.walking()) { await new Promise((k) => setTimeout(k, 60)); if (!on()) off++; } const to = P.state().at; document.querySelector('.pbar [data-b="straighten"]').click(); return { from, to, off, back: P.state().at }; });
  assert.ok(Math.hypot(r.to[0] - r.from[0], r.to[1] - r.from[1]) > 1.5, JSON.stringify(r)); assert.equal(r.off, 0); assert.deepEqual(r.back, r.from);
});
test('each lamp switches from its button, and from the lamp itself', async () => {
  await open();
  for (const [s, id] of [['gas', 'gasolier'], ['lamp', 'lamp'], ['sconce', 'sconce'], ['fire', 'fire']]) {
    const r = await p.evaluate(([s, id]) => { const P = window.__pb, b = document.getElementById('pb-' + s), a = [P.on[s]]; b.click(); a.push(P.on[s], b.getAttribute('aria-pressed')); P.use(id); a.push(P.on[s], b.getAttribute('aria-pressed')); return a; }, [s, id]);
    assert.deepEqual(r, [true, false, 'false', true, 'true'], s); }
});
test('a keyboard reaches everything, and the door leads to the hall', async () => {
  await open(); const names = await p.locator('#pb-list button').allTextContents(); assert.ok(names.length >= 20, names.length); assert.ok(names.includes('The door to the hall'));
  await p.getByRole('button', { name: 'The parlor organ' }).focus(); await p.keyboard.press('Enter'); await p.waitForFunction(() => document.querySelector('#pb-say.on'));
  await p.getByRole('button', { name: 'The door to the hall' }).focus(); await p.keyboard.press('Enter'); await p.waitForURL(/index\.html\?room=hall/, { timeout: 30000 });
});
test('if the drawn flames don’t show, painted ones take over', async () => {
  await open('&failflame=1'); const f = await p.evaluate(() => window.__pb.flameSaw); assert.equal(f.length, 2); assert.match(f[1], /^painted/); assert.ok(parseFloat(f[1].split(' ')[1]) > 2, f[1]);
  await open(); assert.match((await p.evaluate(() => window.__pb.flameSaw)).join(), /^drawn [0-9.]+%$/); assert.deepEqual(v.seen.errors, []);
});

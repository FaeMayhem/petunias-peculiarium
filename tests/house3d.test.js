/* The one-house page in real 3D (lab/house.html, assets/house3d/): who may come in, what you can tap, walking about, the lamps and what they remember, Petunia's
   hours, through the door and back, and the pictures for a device that can't do 3D. 28 Dec 2026. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const T = require('./lib/house'), { ROOT } = require('./lib/server');
let house, her, p; const PAGE = '/lab/house.html?still=1', NIGHT = '&hourt=2026-12-28T21:00', HOUSE = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/house3d/house.json'), 'utf8'));
const ready = (pg, room) => pg.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), room, { timeout: 180000 });
const open = async (room = 'parlor', q = NIGHT) => { await p.goto(PAGE + '&room=' + room + q); await ready(p, room); };
before(async () => { house = await T.open(); her = await T.visitor(house, 'phone', { 'pec-curator': '1' }); p = her.page; }); after(async () => { await her.close(); await house.close(); });

for (const room of Object.keys(HOUSE.rooms)) test(`${room}: everything tappable can be reached by a finger from somewhere you can stand, and answers`, async () => {
  await open(room);
  const missed = await p.evaluate(() => {
    const P = window.__pb, V = P.camera.position.constructor, left = new Set(P.boxes().map((b) => b.k)), spots = []; const S = P.size(), GI = Math.round(S[0] / 0.1);
    P.grid().forEach((g, n) => { if (g && n % 7 === 0) spots.push([-S[0] / 2 + (n % GI + 0.5) * 0.1, -S[1] / 2 + (Math.floor(n / GI) + 0.5) * 0.1]); });
    for (const [x, z] of spots) for (const b of P.boxes()) { if (!left.has(b.k)) continue; for (const [u, w] of [[0, 0], [0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]]) { const e = b.box.getSize(new V()), c = b.box.getCenter(new V()).add(new V(e.x * u, e.y * w, e.z * u)), d = c.clone().sub(new V(x, 1.5, z));
      P.stand(x, -z, 1.5, Math.atan2(-d.x, -d.z), Math.max(-1.1, Math.min(1.1, Math.atan2(d.y, Math.hypot(d.x, d.z))))); const s = c.project((P.under(0, 0), P.camera)), o = P.under((s.x + 1) / 2 * innerWidth, (1 - s.y) / 2 * innerHeight); if (o && o.k === b.k) { left.delete(b.k); break; } } }
    return [...left]; });
  assert.deepEqual(missed, []);
  const doors = Object.keys(HOUSE.rooms[room].doors).filter((k) => !HOUSE.rooms[room].doors[k].locked).concat(['plate', 'book', 'cupboard']);   // the last three ask the Society's shelf, or lead away: they have a test of their own
  const dumb = await p.evaluate((doors) => { const P = window.__pb, ids = [...new Set(P.boxes().map((b) => b.id))].filter((k) => !doors.includes(k)); return ids.filter((k) => { document.getElementById('pb-say').textContent = ''; P.use(k); const c = document.querySelector('.pb-card'), t = document.getElementById('pb-say').textContent + (c ? c.textContent : ''); if (c) c.remove(); return t.length < 10 || /\u2014|undefined/.test(t); }); }, doors);
  assert.deepEqual(dumb, []); assert.deepEqual(await p.evaluate(() => Object.keys(window.__pb.SAY()).filter((k) => !window.__pb.boxes().some((b) => b.id === k))), [], 'a line with nothing to tap'); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('tapping the floor walks there, round the furniture, and Straight puts you back at the door', async () => {
  await open();
  const r = await p.evaluate(async () => { const P = window.__pb, S = P.size(), GI = Math.round(S[0] / 0.1), on = () => { const [x, z] = P.state().at, n = Math.floor((z + S[1] / 2) / 0.1) * GI + Math.floor((x + S[0] / 2) / 0.1), g = P.grid(); return g[n] || g[n - 1] || g[n + 1] || g[n - GI] || g[n + GI]; };
    const from = P.state().at; P.goTo(1.6, -0.15); let off = 0; while (P.walking()) { await new Promise((k) => setTimeout(k, 60)); if (!on()) off++; } const to = P.state().at; document.querySelector('.pbar [data-b="straighten"]').click(); return { from, to, off, back: P.state().at }; });
  assert.ok(Math.hypot(r.to[0] - r.from[0], r.to[1] - r.from[1]) > 1.2, JSON.stringify(r)); assert.equal(r.off, 0); assert.deepEqual(r.back, r.from);
});
test('each lamp switches from the panel and from the lamp itself, gas slides, and the visitor’s own choice is remembered', async () => {
  await open(); await p.evaluate(() => localStorage.removeItem('pec-lights3-parlor')); await open();
  for (const [s, id] of [['gas', 'gasolier'], ['lamp', 'lamp'], ['sconce', 'sconce'], ['fire', 'fire']]) {
    const r = await p.evaluate(([s, id]) => { const P = window.__pb, b = document.querySelector('#pb-lamp-' + s + ' button'), a = [P.on()[s]]; b.click(); a.push(P.on()[s], b.getAttribute('aria-pressed')); P.use(id); a.push(P.on()[s], b.getAttribute('aria-pressed')); return a; }, [s, id]);
    assert.deepEqual(r, [1, 0, 'false', 1, 'true'], s); }
  await p.evaluate(() => { const i = document.querySelector('#pb-lamp-gas input'); i.value = 30; i.dispatchEvent(new Event('input')); window.__pb.set('lamp', 0); });
  await open(); assert.deepEqual(await p.evaluate(() => { const o = window.__pb.on(); return [o.gas, o.lamp, o.fire]; }), [0.3, 0, 1], 'kept over a reload');
  await open('parlor', '&hourt=2026-12-29T21:00'); assert.deepEqual(await p.evaluate(() => { const o = window.__pb.on(); return [o.gas, o.lamp]; }), [1, 1], 'until Petunia next does her rounds');
});
test('a tap goes to the thing you see, not to a big empty box in front of it, and each instrument has its own sound', async () => {
  await open('music');
  const got = await p.evaluate(() => { const P = window.__pb, V = P.camera.position.constructor, out = {}; for (const k of ['violin', 'horn', 'banjo', 'concertina', 'saw', 'ocarina', 'cello', 'por-an', 'harp']) {      // from just inside the door, a finger all over each one
      const b = P.boxes().find((b) => b.k === k).box, c = b.getCenter(new V()), d = c.clone().sub(new V(-0.1, 1.5, 1.6)), z = b.getSize(new V()), hits = {}; P.stand(-0.1, -1.6, 1.5, Math.atan2(-d.x, -d.z), Math.atan2(d.y, Math.hypot(d.x, d.z)));
      for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) { P.under(0, 0); const s = c.clone().add(new V(k === 'harp' ? i * z.x / 8 : 0, j * z.y / 8, k === 'harp' ? 0 : i * z.z / 8)).project(P.camera), o = P.under((s.x + 1) / 2 * innerWidth, (1 - s.y) / 2 * innerHeight); if (o) hits[o.k] = (hits[o.k] || 0) + 1; } out[k] = hits; } return out; });
  for (const k in got) { assert.ok(got[k][k] >= 8, k + ' ' + JSON.stringify(got[k])); if (k !== 'harp') assert.ok((got[k].harp || 0) * 3 < got[k][k], k + ' ' + JSON.stringify(got[k])); }
  const heard = await p.evaluate(() => { const M = window.PeculiariumMusic, log = []; ['pluck', 'voice', 'noise'].forEach((n) => { M[n] = (...a) => log.push([n, Math.round(n === 'voice' ? a[1] : a[0])].join(' ')); }); const r = {}; for (const k of ['harp', 'violin', 'flute', 'horn', 'concertina', 'banjo', 'saw', 'cello']) { log.length = 0; window.__pb.use(k); r[k] = log.join(); } return r; });
  assert.equal(new Set(Object.values(heard)).size, 8, JSON.stringify(heard)); assert.equal(fs.existsSync(path.join(ROOT, 'assets/audio/theme-soft.mp3')), true);
});
test('Petunia’s hours: lit in the evening, out a room at a time before sunrise, dark while she sleeps, and the hall and study never quite', async () => {
  await open(); const h = await p.evaluate(() => ['2026-12-28T21:00', '2026-12-29T02:00', '2026-12-29T06:50', '2026-12-29T09:00', '2026-12-29T14:00'].map((t) => { const a = window.PecHours.at(new Date(t + ':00-05:00')); return [a.phase, a.rooms.parlor, a.rooms.music, a.rooms.hall, a.rooms.study, a.rooms.attic]; }));
  assert.deepEqual(h.map((x) => x[0]), ['evening', 'night', 'dimming', 'asleep', 'afternoon']); assert.deepEqual([h[0][1], h[1][1], h[3][1]], [1, 1, 0]); assert.equal(h[2][2], 0, 'the music room goes first');
  h.forEach((x) => { assert.ok(x[3] >= 0.18 && x[4] >= 0.3 && x[5] === 0, JSON.stringify(x)); });
  await p.evaluate(() => localStorage.removeItem('pec-lights3-parlor')); await open('parlor', '&hourt=2026-12-29T09:00&skyt=2026-12-29T03:00'); assert.match(await p.locator('#pb-say').textContent(), /dark/i); assert.ok(await p.evaluate(() => document.getElementById('pb-lampsbtn').classList.contains('dark')));
});
test('through the door to the hall and back, again and again, and nothing piles up', async () => {
  await open(); const held = () => p.evaluate(() => window.__pb.state().held), a = [];
  for (let i = 0; i < 3; i++) { await p.evaluate(() => window.__pb.use('parlordoor')); await ready(p, 'hall'); const h = await held(); await p.evaluate(() => window.__pb.use('parlordoor')); await ready(p, 'parlor'); a.push([h, await held()]); }
  assert.deepEqual(a[2], a[0]); assert.match(p.url(), /room=parlor/); assert.deepEqual(her.seen.errors, []);
});
test('a keyboard reaches everything', async () => {
  await open(); const names = await p.locator('#pb-list button').allTextContents(); assert.ok(names.length >= 28, String(names.length)); for (const n of ['The door to the hall', 'Caruso, the canary', 'The cosy corner', 'Van Gogh’s smoking skeleton']) assert.ok(names.includes(n), n);
  await p.getByRole('button', { name: 'Caruso' }).focus(); await p.keyboard.press('Enter'); await p.waitForFunction(() => document.querySelector('#pb-say.on'));
});
test('if the drawn flames don’t show, painted ones take over', async () => {
  await open('parlor', NIGHT + '&failflame=1'); const f = await p.evaluate(() => window.__pb.flameSaw()); assert.equal(f.length, 2); assert.match(f[1], /^painted/); assert.ok(parseFloat(f[1].split(' ')[1]) > 2, f[1]);
  await open(); assert.match((await p.evaluate(() => window.__pb.flameSaw())).join(), /^drawn [0-9.]+%$/);
});

test('the hall’s own things: the rules, the book, the cups, the plate, the cellar’s lock, and the dining room that isn’t ready', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-housekey': '1', 'pec-specimens': { splinter: 5, dime: 6 } }), q = v.page; const said = async (id) => { await q.evaluate((k) => { document.getElementById('pb-say').textContent = ''; window.__pb.use(k); }, id); await q.waitForFunction(() => document.getElementById('pb-say').textContent.length > 10); return q.locator('#pb-say').textContent(); };
  try {
    await q.addInitScript(() => { window.__pbOpen = true; }); await v.ctx.route(/society\/shelf/, (r) => r.fulfill({ json: { ok: true, cups: [{ id: 1, label: 'M. A.', pattern: 'roses', rank: 3 }] }, headers: { 'access-control-allow-origin': '*' } }));
    await q.goto(PAGE + '&room=hall' + NIGHT); await ready(q, 'hall');
    await q.evaluate(() => window.__pb.use('rules')); const mine = await q.locator('.pb-card li').allTextContents(); await q.keyboard.press('Escape'); assert.equal(await q.locator('.pb-card').count(), 0);
    const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8').match(/var RULES = \[([\s\S]*?)\];/)[1]; assert.deepEqual(mine, eval('[' + src + ']'), 'the same rules as the picture hall');
    await q.evaluate(() => window.__pb.use('book')); await q.locator('.pb-card').waitFor(); assert.match(await q.locator('.pb-card').textContent(), /M\. A\./); await q.locator('.pb-card .x').click();
    assert.match(await said('plate'), /Members only/); assert.match(await said('cellar'), /You have 2\./); assert.ok((await said('cupboard')).length > 20); assert.ok(HOUSE.rooms.hall.doors.diningdoor.locked.includes(await said('diningdoor'))); assert.equal(await q.evaluate(() => window.__pb.current()), 'hall');
    await q.evaluate(() => localStorage.setItem('pec-specimens', JSON.stringify({ a: 1, b: 1, c: 1, d: 1, e: 1 }))); await q.evaluate(() => window.__pb.use('cellar')); await q.waitForURL(/index\.html\?room=lab/); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

/* visitors */
const HOLDER = { 'pec-housekey': '1', 'pec-house-turned': '1', 'pec-games': { signed: true, house: false, works: false }, 'pec-specimens': { splinter: 5 } };
const picture = (pg, room) => pg.waitForFunction((r) => window.PeculiariumRooms && window.PeculiariumRooms.current() === r, room, { timeout: 40000 });
test('a visitor walks from the picture hall into the parlor and back out to the picture hall, and keeps what they had', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try {
    await q.goto('/index.html?room=hall'); await picture(q, 'hall'); await q.locator('.rm-hot[aria-label="The front parlor door"]').first().evaluate((b) => b.click()); await q.waitForURL(/lab\/house\.html\?.*room=parlor/); await ready(q, 'parlor');
    assert.equal(await q.locator('.pbar-n').textContent(), 'The front parlor'); await q.evaluate(() => window.__pb.use('parlordoor')); await q.waitForURL(/index\.html\?room=hall/, { timeout: 40000 }); await picture(q, 'hall');
    assert.deepEqual(await T.saved(q, 'pec-specimens'), HOLDER['pec-specimens']); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('rooms not open yet send a visitor to their picture room', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try { for (const [id, r] of Object.entries(HOUSE.rooms)) if (!r.open) { await q.goto('/lab/house.html?room=' + id); await q.waitForURL(new RegExp('index\\.html\\?room=' + r.page), { timeout: 20000 }); } } finally { await v.close(); }
});
test('the old parlors’ addresses still arrive at the new one, and nothing in the site points at them', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try { for (const u of ['/experiment.html', '/experiment.html?from=wing', '/lab/parlor-baked.html']) { await q.goto(u, { waitUntil: 'commit' }); await q.waitForURL(/lab\/house\.html\?room=parlor/); } } finally { await v.close(); }
  const files = []; (function walk(d) { for (const f of fs.readdirSync(path.join(ROOT, d), { withFileTypes: true })) { if (/^(node_modules|\.git|tools|tests|docs)$/.test(f.name)) continue; const n = path.join(d, f.name); if (f.isDirectory()) walk(n); else if (/\.(html|js|json|css)$/.test(f.name)) files.push(n); } })('');
  assert.deepEqual(files.filter((f) => /experiment\.html|assets\/experiment|parlor-baked\.html|parlorbaked/.test(fs.readFileSync(path.join(ROOT, f), 'utf8').replace(/<!--[\s\S]*?-->/g, ''))), []);
});
test('a device that can’t do 3D gets pictures of the parlor, with every line and the way out', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try {
    await q.addInitScript(() => { const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k) { return /webgl/.test(k) ? null : g.apply(this, arguments); }; });
    await q.goto('/lab/house.html?room=parlor'); await q.locator('#pb-flat img').waitFor(); const views = q.locator('.pb-views button'); assert.equal(await views.count(), HOUSE.rooms.parlor.flat.length);
    for (let i = 0; i < await views.count(); i++) { await views.nth(i).click(); await q.waitForFunction(() => { const m = document.querySelector('#pb-flat img'); return m.complete && m.naturalWidth > 600; }); }
    const n = await q.locator('.pb-things button:not(.door)').count(); assert.ok(n >= 28, String(n)); for (let i = 0; i < n; i++) { await q.locator('.pb-things button:not(.door)').nth(i).evaluate((b) => { document.getElementById('pb-say').textContent = ''; b.click(); }); assert.ok((await q.locator('#pb-say').textContent()).length > 10, String(i)); }
    assert.ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)); assert.deepEqual(v.seen.errors, []); await q.locator('.pb-things .door').click(); await q.waitForURL(/index\.html\?room=hall/);
  } finally { await v.close(); }
});
test('if the 3D gives out part way, the pictures take over', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try { await q.goto(PAGE); await ready(q, 'parlor'); await q.evaluate(() => window.__pb.renderer.getContext().getExtension('WEBGL_lose_context').loseContext()); await q.locator('#pb-flat img').waitFor(); assert.match(await q.locator('#pb-say').textContent(), /pictures/); } finally { await v.close(); }
});
test('Petunia stands under her dust sheet in her own rooms, and answers', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({ 'pec-curator': '1' }, HOLDER)), q = v.page;
  try { await q.goto('/index.html?room=private'); await picture(q, 'private'); const b = q.locator('.rm-hot[aria-label="Petunia, under a dust sheet"]'); await b.waitFor({ state: 'attached' }); await q.waitForFunction(() => { const i = document.querySelector('.rm-sheeted img'); return i && i.naturalWidth > 0; });
    const was = await q.locator('.rm-sheeted img').getAttribute('src'); await b.evaluate((e) => e.click()); await q.waitForTimeout(300); assert.notEqual(await q.locator('.rm-sheeted img').getAttribute('src'), was); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []); } finally { await v.close(); }
});

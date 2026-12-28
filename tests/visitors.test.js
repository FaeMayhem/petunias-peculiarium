// The visitor log: rooms are counted, in the pictures and in 3D, never from Marie's own devices; backstage shows visitors before letters.
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const wire = async (p, got) => {
  await p.route('**/data/notes.json*', (r) => r.fulfill({ json: { api_url: 'https://board.test', notes: [] } }));
  await p.route('https://board.test/**', (r) => { got.push([r.request().url(), r.request().postData()]); r.fulfill({ json: { ok: true }, headers: { 'access-control-allow-origin': '*' } }); });
  await p.addInitScript(() => { window.__sent = []; navigator.sendBeacon = (u, b) => { b.text().then((t) => window.__sent.push(JSON.parse(t))); return true; }; });
};
const leave = async (p) => { await p.evaluate(() => window.dispatchEvent(new Event('pagehide'))); await p.waitForTimeout(200); return p.evaluate(() => window.__sent); };
test('a visitor’s rooms are counted, in the house and on the 3D page', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-housekey': '1' }), p = v.page; try { await wire(p, []);
    await p.goto('/index.html?room=kitchen'); await p.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'kitchen', null, { timeout: 40000 }); await p.waitForFunction(() => window.PeculiariumTraces.api());
    const a = await leave(p); assert.equal(a[0].taps['room: the kitchen'], 1); assert.equal(a[0].entered, true);
    await p.evaluate(() => window.PeculiariumRooms.go('parlor')); await p.waitForFunction(() => window.PeculiariumRooms.current() === 'parlor', null, { timeout: 20000 }); const b = await leave(p); assert.equal(b[1].taps['room: the seance parlor'], 1);
    await p.goto('/lab/house.html?room=parlor'); await p.waitForFunction(() => document.getElementById('pb-wait').hidden && window.PeculiariumTraces.api(), null, { timeout: 60000 }); const c = await leave(p); assert.equal(c[0].taps['room: the front parlor'], 1); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const w = await T.visitor(house, 'phone', { 'pec-curator': '1' }), q = w.page; try { await wire(q, []); await q.goto('/index.html?room=kitchen'); await q.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'kitchen', null, { timeout: 40000 }); assert.deepEqual(await leave(q), []); } finally { await w.close(); }
});
test('backstage shows the count, the rooms and who came, before the letters', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1', 'pec-curator-key': 'k' }), p = v.page; try {
    await wire(p, []); await p.route('https://board.test/tidy', (r) => r.fulfill({ headers: { 'access-control-allow-origin': '*' }, json: { ok: true, sample: 2, days: [{ day: '2026-12-28', visits: 2, people: 2, entered: 1, avg_seconds: 90 }], taps: { 'room: the kitchen': 2, key: 1 }, walls: {}, lastTaps: { 'room: the kitchen': 1 },
      recent: [{ who: 'Cassidy', device: 'phone', seconds: 120, entered: 1, taps: '{"room: the kitchen":2,"key":1}', created_at: '2026-12-28 20:00:00' }, { who: '', device: 'desktop', seconds: 9, entered: 0, taps: '{}', created_at: '2026-12-28 19:00:00' }], letters: [{ id: 1, status: 'new', message: 'Hello', name: '', trail: '{}', created_at: '2026-12-28 20:00:00' }] } }));
    await p.goto('/backstage-7q2x.html'); await p.locator('.bs-jump a', { hasText: 'Visitors' }).click(); const box = p.locator('#house-ledger'); await box.locator('.ledger-total').waitFor({ timeout: 15000 });
    const t = await box.innerText(); assert.match(t, /2 visits\. 1 of them/); assert.match(t, /Cassidy.*\n?.*Went to: the kitchen/); assert.ok(t.indexOf('Rooms people went into') < t.indexOf('Letters through the slot')); assert.deepEqual(v.seen.errors, []);
    await p.locator('#house-ledger').screenshot({ path: '/tmp/visitors.png' });
  } finally { await v.close(); }
});

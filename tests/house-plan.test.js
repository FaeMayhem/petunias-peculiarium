// The key ring, the backstage plan, the catalogue and the 3D plan all describe one house (Marie, 28 Dec 2026: "all matching access points
// like keys to doors and map and schematics all match the current layout").
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const T = require('./lib/house'), root = path.join(__dirname, '..'), read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const plan = JSON.parse(read('assets/house-plan/plan.json')), svg = read('backstage-7q2x.html').match(/<svg class="house-map"[\s\S]*?<\/svg>/)[0];
const onSvg = [...svg.matchAll(/href="([^"]+)"/g)].map((m) => m[1]), id = (h) => h === './' ? 'study' : /house\.html\?room=parlor/.test(h) ? 'frontparlor' : (h.match(/^\.\/\?room=([a-z0-9-]+)/) || [])[1] || h;
const rooms = read('assets/rooms.js'), keys = [...rooms.slice(rooms.indexOf('var KEYS = ['), rooms.indexOf("']];", rooms.indexOf('var KEYS = ['))).matchAll(/\['([a-z0-9]+)', '/g)].map((m) => m[1]);
const LAB = { copps: 'lab/copps-hill.html', theatre: 'lab/theatre.html', room3d: 'lab/marie-room-3d.html', sandbox: 'lab/sandbox.html', archive: 'lab/archive.html', board: 'lab/board.html', petunia3d: 'lab/petunia-3d.html' };
test('every key opens a room on the backstage plan, and no room is on the plan twice', () => {
  const at = onSvg.map(id); assert.ok(keys.length > 30, 'keys: ' + keys.length); assert.equal(new Set(at).size, at.length, 'twice: ' + at.filter((r, i) => at.indexOf(r) !== i));
  assert.deepEqual(keys.filter((k) => !['plan', 'hall3d', 'music3d'].includes(k) && !at.includes(LAB[k] || k) && !at.includes('peek-' + k)), [], 'keys to nowhere on the plan');
  assert.deepEqual(at.filter((r) => r !== 'study' && !keys.includes(r.replace(/^peek-/, '')) && !Object.values(LAB).includes(r)), [], 'rooms with no key');
});
test('every room in the catalogue is on the plan', () => {
  const at = onSvg.map(id), cat = [...read('data/catalogue.json').matchAll(/"id": ?"room-([a-z0-9]+)"/g)].map((m) => m[1]); assert.ok(cat.length > 25); assert.deepEqual(cat.filter((r) => !at.includes(LAB[r] || r)), []);
});
test('in the 3D plan no two rooms on a floor stand in the same place, and every doorway is in its own wall', () => {
  plan.rooms.forEach((a, i) => { plan.rooms.slice(i + 1).forEach((b) => { if (a.floor !== b.floor) return; const x = Math.min(a.box[2], b.box[2]) - Math.max(a.box[0], b.box[0]), y = Math.min(a.box[3], b.box[3]) - Math.max(a.box[1], b.box[1]); assert.ok(x < .01 || y < .01, a.id + ' overlaps ' + b.id); });
    a.doors.concat(a.windows).forEach((d) => { const [p, q] = 'NS'.includes(d[0]) ? [a.box[0], a.box[2]] : [a.box[1], a.box[3]]; assert.ok(d[1] >= p && d[1] <= q, a.id + ' ' + d); }); });
  const at = onSvg.map(id); assert.deepEqual(plan.rooms.filter((r) => r.go && !at.includes(id(r.go))).map((r) => r.id), []);
});
let house; before(async () => { house = await T.open(); }); after(() => house.close());
for (const size of ['phone', 'laptop']) test(`the 3D plan opens for Marie, changes floor, and turns visitors away (${size})`, async () => {
  const v = await T.visitor(house, size, { 'pec-curator': '1' }), p = v.page;
  try {
    await p.goto('/lab/house-plan.html'); await p.waitForSelector('html[data-drawn="ground"]', { timeout: 40000 }); assert.ok(await p.locator('.hp-l', { hasText: 'The hall' }).isVisible());
    await p.locator('#hp-floors button[data-floor="cellar"]').click(); await p.waitForSelector('html[data-drawn="cellar"]'); assert.ok(await p.locator('.hp-l', { hasText: 'The laboratory' }).isVisible()); assert.equal(await p.locator('.hp-l', { hasText: 'The hall' }).isVisible(), false);
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const w = await T.visitor(house, size, {}); try { await w.page.goto('/lab/house-plan.html'); await w.page.waitForURL((u) => !/house-plan/.test(String(u)), { timeout: 20000 }); } finally { await w.close(); }
});

test('Marie has the keys to Max’s and Cassidy’s rooms, from the ring and at their doors; a visitor without them only gets a knock', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1', 'pec-games': { signed: true, house: false, works: false } }), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('hall')); await p.waitForFunction(() => window.PeculiariumRooms.current() === 'hall');
    for (const [id, name] of [['max', 'Max'], ['cassidy', 'Cassidy']]) {
      await p.locator('.pbar [data-b="keys"]').click(); await p.locator(`.rm-key[data-room="${id}"]`).click(); await p.waitForFunction(() => window.PeculiariumSociety.inRoom(), null, { timeout: 20000 }); await p.getByText('Peeking: ' + name).first().waitFor({ timeout: 10000 });
    }
    await p.goto('/index.html?room=wing'); await p.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'wing', null, { timeout: 30000 });
    await p.getByRole('button', { name: 'A lodger’s door: Max' }).first().evaluate((b) => b.click()); await p.waitForFunction(() => window.PeculiariumSociety.inRoom(), null, { timeout: 20000 }); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const w = await T.visitor(house, 'phone', { 'pec-housekey': '1' }), q = w.page;
  try { await q.goto('/index.html?room=wing'); await q.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'wing', null, { timeout: 30000 }); assert.equal(await q.getByRole('button', { name: 'A lodger’s door: Max' }).count(), 0); await q.evaluate(() => window.PeculiariumRooms.current()); assert.equal(await q.evaluate(() => window.PeculiariumSociety.inRoom()), false); } finally { await w.close(); }
});

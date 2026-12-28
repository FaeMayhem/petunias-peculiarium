/* The 3D rooms are pages of their own. Their way out leads back into the house, not to the front page (Marie, 27 Dec 2026). */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const T = require('./lib/house'), { ROOT } = require('./lib/server');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const inside = (p, room) => p.waitForFunction((r) => document.body.classList.contains('in-house') && (r === 'study' ? !(window.PeculiariumRooms.current()) : window.PeculiariumRooms.current() === r), room, { timeout: 25000 });

test('no 3D room’s way out goes to the bare front page', () => {
  for (const f of ['experiment.html', 'lab/parlor-baked.html', 'lab/petunia-3d.html', 'lab/theatre.html', 'lab/marie-room-3d.html', 'lab/board.html', 'lab/copps-hill.html'])
    assert.doesNotMatch(fs.readFileSync(path.join(ROOT, f), 'utf8'), /href="(\.\.\/)?index\.html"/, f);
});
test('back to the hall puts you in the hall, and My keys opens the ring', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }), p = v.page;
  try { await p.goto('/index.html?room=hall'); await inside(p, 'hall'); assert.equal(await p.locator('.rm-keyring').count(), 0);
    await p.goto('/index.html?room=hall&keys=1'); await inside(p, 'hall'); await p.locator('.rm-keyring').waitFor(); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});
test('back to the study puts you in the study, visitors too, and nobody else gets the keys', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-housekey': '1' }), p = v.page;
  try { await p.goto('/index.html?room=study'); await inside(p, 'study'); await p.goto('/index.html?room=hall&keys=1'); await inside(p, 'hall'); await p.waitForTimeout(2000); assert.equal(await p.locator('.rm-keyring').count(), 0); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});

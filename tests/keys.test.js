/* The keys that waited (27 Dec): the night padlock on Copp's Hill, and the Season One case in the attic. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const inRoom = (p, r) => p.waitForFunction((x) => window.PeculiariumRooms.current() === x && document.querySelectorAll('.h-glayer .h-gwall').length === 4 && !document.querySelector('.rm-fade'), r, { timeout: 20000 });
const go = async (p, r) => { await p.evaluate((x) => window.PeculiariumRooms.go(x), r); await inRoom(p, r); await p.waitForTimeout(400); };
const VISITOR = { 'pec-housekey': '1', 'pec-games': { signed: true, house: false, works: false } };
const NIGHT = new Date('2026-12-28T03:00:00Z'), DAY = new Date('2026-12-28T16:00:00Z');   // 10 p.m. and 11 a.m. in Boston

test('Copp’s Hill: open by day, chained at night for a visitor without the key; open at night for Marie', async () => {
  const label = (p) => p.locator('.h-glayer button[aria-label^="The gates of the burying ground"]').getAttribute('aria-label');
  const v = await T.visitor(house, 'phone', VISITOR), p = v.page;
  try {
    await p.clock.setFixedTime(DAY); await T.enter(p); await go(p, 'gatel'); assert.match(await label(p), /open$/);
    await p.locator('.pbar [data-b="out"]').click(); await p.clock.setFixedTime(NIGHT); await go(p, 'gatel'); assert.match(await label(p), /chained for the night$/);
    await p.evaluate(() => document.querySelector('.h-glayer button[aria-label^="The gates of the burying ground"]').click()); await p.waitForTimeout(600);
    assert.equal(await p.evaluate(() => window.PeculiariumRooms.current()), 'gatel', 'a visitor should still be outside the gates');
    assert.ok(!(await p.locator('.rm-frame iframe[src*="copps"]').count()), 'the ground should not have opened');
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const m = await T.visitor(house, 'phone', Object.assign({}, VISITOR, { 'pec-curator': '1' })), q = m.page;
  try { await q.clock.setFixedTime(NIGHT); await T.enter(q); await go(q, 'gatel'); assert.match(await label(q), /open$/); assert.deepEqual(m.seen.errors, []); } finally { await m.close(); }
});
test('the Season One case: locked for a visitor, and for the key it opens on what they have of the season so far', async () => {
  const v = await T.visitor(house, 'phone', VISITOR), p = v.page;
  try {
    await T.enter(p); await go(p, 'attic');
    await p.evaluate(() => document.querySelector('.h-glayer button[aria-label^="A glass case, locked"]').click());
    await p.waitForFunction(() => /somewhere clever/.test((document.querySelector('.h-note') || {}).textContent || '')); assert.equal(await p.locator('.rm-frame').count(), 0);
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const m = await T.visitor(house, 'phone', Object.assign({}, VISITOR, { 'pec-curator': '1', 'pec-specimens': { teeth: 1, dime: 2 } })), q = m.page;
  try {
    await T.enter(q); await go(q, 'attic');
    await q.evaluate(() => document.querySelector('.h-glayer button[aria-label^="A glass case, locked"]').click());
    await q.getByText('Your key fits').waitFor(); assert.match(await q.locator('.rm-frame').innerText(), /The ten specimens:\s*2 of 10/);
    assert.deepEqual(m.seen.errors, []);
  } finally { await m.close(); }
});

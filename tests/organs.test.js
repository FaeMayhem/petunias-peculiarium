/* The Works, out in the house: from its episode's Sunday an organ waits in a jar in one room, for people who chose The Works, until it is
   taken down to the laboratory (27 Dec 2026). */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const WORKS = { 'pec-housekey': '1', 'pec-curator': '1', 'pec-games': { signed: true, house: false, works: true } };
const inRoom = (p, r) => p.waitForFunction((x) => window.PeculiariumRooms.current() === x && document.querySelectorAll('.h-glayer .h-gwall').length === 4 && !document.querySelector('.rm-fade'), r, { timeout: 20000 });
const go = async (p, r) => { await p.evaluate((x) => window.PeculiariumRooms.go(x), r); await inRoom(p, r); await p.waitForTimeout(400); };
const jars = (p) => p.locator('.h-glayer button[aria-label^="A jar"]').evaluateAll((b) => b.map((x) => x.getAttribute('aria-label')));

test('after its episode the jar stands in its room; tap it and it is in the laboratory, and gone from the room', async () => {
  const v = await T.visitor(house, 'phone', WORKS), p = v.page;
  try {
    await p.clock.setFixedTime(new Date('2026-12-28T20:00:00Z'));   // Eps 6 and 7 are out, Ep 10 is not
    await T.enter(p);
    await go(p, 'gater'); assert.deepEqual(await jars(p), ['A jar on the crates, labelled: the liver (disputed)']);
    await p.locator('.h-glayer button[aria-label^="A jar"]').click();
    assert.deepEqual(Object.keys(await T.saved(p, 'pec-organs')), ['liver']); assert.equal(await p.locator('.h-glayer button[aria-label^="A jar"]').count(), 0);
    await p.waitForFunction(() => /^The liver\./.test((document.querySelector('.h-note') || {}).textContent || ''));
    await go(p, 'library'); assert.deepEqual(await jars(p), ['A jar on the bar cart: a pair of eyes']);   // the brain's day hasn't come
    await go(p, 'parlor'); assert.deepEqual(await jars(p), []);   // the tongue comes with Episode 10
    await go(p, 'lab');
    assert.equal(await p.locator('.rm-jar.got .rm-organ[src*="organ-liver"]').count(), 1, 'the liver should be in its shelf jar');
    await p.evaluate(() => document.querySelector('.h-glayer button[aria-label="A specimen jar labelled Eyes"]').click());
    await p.waitForFunction(() => /came with Episode 7/.test((document.querySelector('.h-note') || {}).textContent || ''));
    await go(p, 'gater'); assert.deepEqual(await jars(p), [], 'a taken jar should not come back');
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('before the episode, and without The Works, there is no jar', async () => {
  const early = await T.visitor(house, 'phone', WORKS), p = early.page;
  try {
    await p.clock.setFixedTime(new Date('2026-12-12T20:00:00Z')); await T.enter(p);
    await go(p, 'gater'); assert.deepEqual(await jars(p), []); assert.deepEqual(early.seen.errors, []);
  } finally { await early.close(); }
  const off = await T.visitor(house, 'phone', Object.assign({}, WORKS, { 'pec-games': { signed: true, house: true, works: false } })), q = off.page;
  try {
    await q.clock.setFixedTime(new Date('2027-04-01T20:00:00Z')); await T.enter(q);
    for (const r of ['gater', 'library', 'kitchen']) { await go(q, r); assert.deepEqual(await jars(q), [], r); }
    assert.deepEqual(off.seen.errors, []);
  } finally { await off.close(); }
});
test('every organ on the schedule has a place, every place is a real face, and the ledger names the hint once the jar is out', async () => {
  const v = await T.visitor(house, 'phone', WORKS), p = v.page;
  try {
    await p.clock.setFixedTime(new Date('2027-04-01T20:00:00Z')); await T.enter(p);
    const rooms = ['gater', 'library', 'parlor', 'kitchen', 'attic', 'wing', 'music', 'map', 'tunnels', 'glass'], seen = [];
    for (const r of rooms) { await go(p, r); seen.push(...await jars(p)); }
    const works = await p.evaluate(() => window.PeculiariumSubject.works.map((w) => w.organ));
    assert.equal(seen.length, works.length, 'one jar for each organ on the schedule: ' + seen.join('; '));
    await p.goto('/ledger.html'); await p.locator('#subject').waitFor();
    const lines = await p.locator('#subject .subj-list li').allInnerTexts();
    assert.ok(lines.some((l) => /Episode 6.*Somewhere in the house.*salvage/.test(l)), lines.join(' | '));
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

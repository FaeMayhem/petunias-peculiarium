/* Finding things: a find is saved, and the ledger shows it. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const TEN = ['cabinet-key', 'splinter', 'notebook', 'spiders', 'lantern', 'orange-oil', 'teeth', 'broom', 'dime', 'spectacles'];
const some = (n) => Object.fromEntries(TEN.slice(0, n).map((id) => [id, 1765000000000]));

for (const size of Object.keys(T.SIZES)) {
  test(`all ten keyholes are where they should be; each find is saved and the ledger fills (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page;
    try {
      await p.goto('/ledger.html'); assert.match(await p.locator('#ledger-progress').innerText(), /^0 of 10/); assert.match(await p.locator('#rank-badge').innerText(), /visitor/i);
      const where = await p.evaluate(() => window.PeculiariumCurios.specimens.map((s) => [s.id, s.page, s.label]));
      assert.deepEqual(where.map((w) => w[0]).sort(), TEN.slice().sort());
      for (const [id, page, label] of where) {
        await p.goto('/' + page); await p.locator('.keyhole:not(.visiting)').click();
        assert.match(await p.locator('.specimen-card .sc-label').innerText(), new RegExp(label.slice(0, 8), 'i'));
        assert.ok((await T.saved(p, 'pec-specimens'))[id], id + ' was not saved');
        await p.locator('.sc-close').click();
      }
      await p.goto('/ledger.html');
      assert.match(await p.locator('#ledger-progress').innerText(), /^10 of 10/); assert.equal(await p.locator('#ledger .jar.got').count(), 10); assert.ok(await p.locator('#ledger-prize').isVisible());
      assert.match(await p.locator('#rank-badge').innerText(), /dresser/i, 'three jars a week go toward rank'); assert.match(await p.locator('#rank-games').innerText(), /7 more finds are waiting/); assert.match(await p.locator('#collector-mark').innerText(), /Yours is Curator/); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
  test(`the find that comes with an episode is saved and shown in the ledger (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page, day = '?scene-day=2027-01-03';   // the day the first one arrives
    try {
      await p.goto('/index.html' + day); await p.locator('.st-weekly').first().click(); await p.locator('.specimen-card .wk-art').waitFor();
      assert.ok((await T.saved(p, 'pec-weekly')).salts); await p.locator('.sc-close').click();
      await p.goto('/ledger.html' + day); assert.match(await p.locator('#weekly .jar.got').first().innerText(), /green bottle/i); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
}
test('someone who already has finds sees the right rank, and nothing they had is changed', async () => {
  for (const [n, name, next] of [[0, 'A Visitor', '3 marks to Dresser'], [2, 'A Visitor', '1 mark to Dresser'], [3, 'A Dresser', '3 marks to House Pupil'], [6, 'A House Pupil', '5 marks to Demonstrator of Anatomy'], [10, 'A House Pupil', '1 mark to Demonstrator of Anatomy']]) {
    const v = await T.visitor(house, 'phone', { 'pec-specimens': some(n) });
    try {
      await v.page.clock.setFixedTime(new Date('2027-01-20T17:00:00Z')); await v.page.goto('/ledger.html'); const b = v.page.locator('#rank-badge');
      assert.equal(await b.locator('strong').textContent(), name); assert.equal(await b.locator('.rb-next').textContent(), next); assert.match(await v.page.locator('#rank-games').innerText(), new RegExp(`${n} of 10 specimens`));
      assert.deepEqual(await T.saved(v.page, 'pec-specimens'), some(n));
    } finally { await v.close(); }
  }
});
test('finds made in two open tabs are both kept', async () => {
  const v = await T.visitor(house, 'phone'), a = v.page, b = await v.ctx.newPage();
  try {
    await a.goto('/episodes/ep01-forty-feet-down.html'); await b.goto('/episodes/ep02-lady-in-black.html');
    await a.locator('.keyhole').click(); await b.locator('.keyhole').click();
    assert.deepEqual(Object.keys(await T.saved(a, 'pec-specimens')).sort(), ['lantern', 'splinter']);
  } finally { await v.close(); }
});
test('an episode’s find stays apart from the body game, and tapping it again changes nothing', async () => {
  const had = { splinter: 111 }, organs = { heart: 5 };
  const v = await T.visitor(house, 'phone', { 'pec-specimens': had, 'pec-organs': organs, 'pec-games': { signed: true, house: false, works: true } }), p = v.page;
  try {
    await p.goto('/index.html?scene-day=2027-01-03'); const b = p.locator('.st-weekly').first(); await b.click(); const first = await T.saved(p, 'pec-weekly');
    assert.deepEqual(Object.keys(first), ['salts']); await p.locator('.sc-close').click(); await b.click(); assert.deepEqual(await T.saved(p, 'pec-weekly'), first);
    assert.deepEqual(await T.saved(p, 'pec-specimens'), had); assert.deepEqual(await T.saved(p, 'pec-organs'), organs);
    assert.equal(await p.evaluate(() => window.PeculiariumSubject.total()), 2, 'the episode’s find is not a piece of the Subject'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('a visiting specimen is saved under its month, and the ledger lists it with the ones from before', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-visitors': { '2026-12': 'A silver dime, warm to the touch' } }), p = v.page;
  try {
    await p.clock.setFixedTime(new Date('2027-01-05T17:00:00Z')); await p.goto('/episodes/ep02-lady-in-black.html'); await p.locator('.keyhole.visiting').click(); await p.locator('.visiting-card').waitFor();
    const now = await T.saved(p, 'pec-visitors'); assert.deepEqual(Object.keys(now), ['2026-12', '2027-01']); assert.equal(now['2026-12'], 'A silver dime, warm to the touch');
    await p.goto('/ledger.html'); assert.equal(await p.locator('#visitors li:not(.visitor-riddle)').count(), 2); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('an organ collected for The Works fills its place once, and leaves the episode finds alone', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-games': { signed: true, house: false, works: true }, 'pec-weekly': { salts: 9 } }), p = v.page;
  try {
    await p.goto('/ledger.html'); await p.locator('#subject').waitFor();
    assert.deepEqual(await p.evaluate(() => { const S = window.PeculiariumSubject; return [S.collectOrgan('heart'), S.collectOrgan('heart'), S.total()]; }), [true, false, 1]);
    assert.deepEqual(Object.keys(await T.saved(p, 'pec-organs')), ['heart']); assert.deepEqual(await T.saved(p, 'pec-weekly'), { salts: 9 });
  } finally { await v.close(); }
});
test('the ledger has one line for each game someone plays, and doesn’t mention the others; only Marie sees the ladder', async () => {
  const lines = async (games, more) => {
    const v = await T.visitor(house, 'phone', { 'pec-specimens': some(5), 'pec-weekly': { salts: 1 }, 'pec-games': games, ...more }), p = v.page;
    try { await p.goto('/ledger.html'); const t = await p.locator('#rank-games li b').allInnerTexts(); assert.deepEqual(v.seen.errors, []); return [t, await p.locator('.rb-mine').count()]; } finally { await v.close(); }
  };
  assert.deepEqual(await lines({ signed: true, house: false, works: false }), [['The Jar Hunt', 'From the episodes'], 0]);
  assert.deepEqual(await lines({ signed: true, house: true, works: true }), [['The Jar Hunt', 'From the episodes', 'The Works', 'Keeping House'], 0]);
  assert.equal((await lines({ signed: true }, { 'pec-curator': '1' }))[1], 1);
});
test('a calling card brings its jars, adds them to what is here, and the rank follows', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-specimens': { splinter: 111 }, 'pec-games': { signed: true } }), p = v.page;
  try {
    await p.route(/workers\.dev\/society\/restore/, (r) => r.fulfill({ json: { ok: true, token: 't', member: { name: 'C.', jars: { splinter: 1, dime: 1, teeth: 1 } } }, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' } }));
    await p.goto('/ledger.html'); await p.locator('#carry-words').fill('lantern thistle wren'); await p.locator('#carry form button').click();
    await p.waitForFunction(() => /came with it/.test(document.querySelector('.carry-status').textContent)); assert.match(await p.locator('.carry-status').textContent(), /2 jars came with it/);
    assert.match(await p.locator('#rank-badge').innerText(), /Dresser/); const f = await T.saved(p, 'pec-specimens'); assert.equal(f.splinter, 111); assert.equal(Object.keys(f).length, 3);
  } finally { await v.close(); }
});
test('a teacup’s gilding and a pinned note still go by the ten specimens alone', async () => {
  const v = await T.visitor(house, 'desktop', { 'pec-specimens': some(6), 'pec-weekly': { salts: 1 } }), p = v.page; let sent = null;
  try {
    await p.route(/workers\.dev/, (r) => { if (r.request().method() === 'POST') sent = r.request().postDataJSON(); return r.fulfill({ json: { ok: false, error: 'test' }, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' } }); });
    await p.goto('/noticeboard.html#pin'); await p.locator('[name=message]').fill('Hello'); await p.locator('[name=name]').first().fill('Ann'); await p.waitForTimeout(3500); await p.locator('form button[type=submit]').first().click(); await p.waitForTimeout(800);
    assert.equal(sent && sent.name, 'Ann \u27672');
  } finally { await v.close(); }
});

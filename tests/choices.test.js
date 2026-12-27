/* What a visitor chooses is kept: the tenancy agreement, the gaming table, the two Settings panels; and Marie's "View as visitor". */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());

for (const size of Object.keys(T.SIZES)) {
  test(`the tenancy agreement keeps what was ticked, and asks only once (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page;
    try {
      await T.enter(p); await p.locator('.pg-card input[name="works"]').check(); await p.locator('.pg-card [data-a="sign"]').click();
      const want = { signed: true, house: false, works: true };
      assert.deepEqual(await T.saved(p, 'pec-games'), want);
      await T.enter(p); await p.waitForTimeout(3000);   // it asks 2.2 seconds after you come in
      assert.equal(await p.locator('.pg-card').count(), 0, 'it asked again'); assert.deepEqual(await T.saved(p, 'pec-games'), want);
      assert.equal(await p.evaluate(() => window.PeculiariumGames.on('works')), true); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
  test(`“Just look around for now” leaves both games off (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page;
    try { await T.enter(p); await p.locator('.pg-card [data-a="later"]').click(); assert.deepEqual(await T.saved(p, 'pec-games'), { signed: true, house: false, works: false, later: true }); } finally { await v.close(); }
  });
  test(`the gaming table keeps its ticks, at the table and inside a book (${size})`, async () => {
    const v = await T.visitor(house, size, { 'pec-games': { signed: true, house: false, works: false, later: true } }), p = v.page;
    const settled = () => p.waitForFunction(() => document.querySelectorAll('.pg-wrap').length === 1);   // the old card fades out as the new one comes in
    try {
      await T.enter(p); await p.waitForTimeout(500);
      await p.evaluate(() => document.querySelector('.h-gtable').click());
      await p.locator('.pg-card [data-t="house"]').check(); assert.deepEqual(await T.saved(p, 'pec-games'), { signed: true, house: true, works: false });
      await p.locator('.pg-book[data-g="works"]').click(); await settled(); await p.locator('.pg-toggle input').check(); assert.deepEqual(await T.saved(p, 'pec-games'), { signed: true, house: true, works: true });
      await p.locator('.pg-card [data-a="back"]').click(); await settled(); await p.locator('.pg-card [data-t="house"]').uncheck();
      await p.goto('/ledger.html'); const line = p.locator('#pg-ledger'); await line.waitFor();
      assert.match(await line.innerText(), /The Jar Hunt and The Works/); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
}

test('the house’s Settings and the Aa panel don’t undo each other', async () => {
  const v = await T.visitor(house, 'desktop', { 'pec-games': { signed: true }, 'pec-house-turned': '1' }, { reducedMotion: 'no-preference' }), p = v.page;
  try {
    await T.enter(p); await p.waitForTimeout(1500);
    await p.locator('.h-gear').click(); await p.locator('.h-gearpanel [data-k="calm"]').check(); await p.locator('.h-gearpanel .hg-done').click();
    await p.locator('.h-out').click(); await p.waitForFunction(() => !document.body.classList.contains('in-house'));
    await p.locator('.access-btn').click(); assert.equal(await p.locator('.access-toggle[data-opt="calm"]').getAttribute('aria-pressed'), 'true', 'the Aa panel should show what the house was told');
    await p.locator('.access-toggle[data-opt="big"]').click();
    assert.deepEqual(await T.saved(p, 'pec-access'), { calm: true, big: true });
    assert.equal(await p.evaluate(() => document.documentElement.classList.contains('calm')), true);
  } finally { await v.close(); }
});
test('a device set to reduce motion shows “Calm motion” ticked in the house, and it can be turned off', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-games': { signed: true } }), p = v.page;
  try {
    await T.enter(p); await p.waitForTimeout(500); await p.locator('.h-gear').click(); const calm = p.locator('.h-gearpanel [data-k="calm"]');
    assert.equal(await calm.isChecked(), true); await calm.uncheck(); assert.deepEqual(await T.saved(p, 'pec-access'), { calm: false });
  } finally { await v.close(); }
});
test('“View as visitor”, even pressed twice, gives Marie all her things back', async () => {
  const hers = { 'pec-curator': '1', 'pec-curator-key': 'a-key', 'pec-specimens': { splinter: 5 }, 'pec-games': { signed: true, house: true, works: true } };
  const v = await T.visitor(house, 'desktop', hers), p = v.page, press = async () => { await p.goto('/backstage-7q2x.html'); await p.waitForFunction(() => window.PeculiariumGames); await p.locator('#bs-visitor').click(); await p.locator('#pg-preview').waitFor(); };
  try {
    await press(); assert.equal(await T.saved(p, 'pec-curator'), null, 'a visitor has none of her things');
    await press(); await p.locator('#pg-preview [data-a="back"]').click(); await p.waitForURL(/backstage/); await p.waitForFunction(() => window.PeculiariumGames);
    assert.equal(await p.evaluate(() => localStorage.getItem('pec-curator-key')), 'a-key'); assert.deepEqual(await T.saved(p, 'pec-specimens'), { splinter: 5 }); assert.deepEqual(await T.saved(p, 'pec-games'), hers['pec-games']);
    assert.equal(await p.evaluate(() => localStorage.getItem('pecpreview-on')), null);
  } finally { await v.close(); }
});
test('settings saved before today still apply, on every kind of page, and changing one leaves the rest', async () => {
  const v = await T.visitor(house, 'desktop', { 'pec-access': { big: true, contrast: false, calm: false }, 'pec-clock-off': '1', 'pec-air': '0.3', 'pec-games': { signed: true, house: true, works: false }, 'pec-house-turned': '1' }, { reducedMotion: 'no-preference' }), p = v.page;
  const big = () => p.evaluate(() => [document.documentElement.classList.contains('big'), document.documentElement.classList.contains('calm')]);
  try {
    for (const page of ['/petunia.html', '/credits.html', '/experiment.html']) { await p.goto(page); assert.deepEqual(await big(), [true, false], page); }
    await T.enter(p); await p.waitForTimeout(500); assert.match(await p.locator('.h-hush').first().innerText(), /off/);
    await p.locator('.h-gear').click(); assert.equal(await p.locator('.h-gearpanel output').innerText(), '30%'); assert.equal(await p.locator('.h-gearpanel [data-k="clock"]').isChecked(), false);
    await p.locator('.h-gearpanel [data-k="clock"]').check(); await p.locator('.h-gearpanel [data-k="air"]').fill('60');
    assert.equal(await p.evaluate(() => localStorage.getItem('pec-clock-off')), '0'); assert.equal(await p.evaluate(() => localStorage.getItem('pec-air')), '0.6');
    assert.deepEqual(await T.saved(p, 'pec-access'), { big: true, contrast: false, calm: false }); assert.deepEqual(await T.saved(p, 'pec-games'), { signed: true, house: true, works: false }); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the front parlor, which doesn’t load the keep yet, still saves reading options in the same place', async () => {
  const v = await T.visitor(house, 'desktop', { 'pec-access': { big: true } }, { reducedMotion: 'no-preference' }), p = v.page;
  try { await p.goto('/experiment.html'); await p.locator('.access-btn').waitFor({ state: 'attached' }); await p.evaluate(() => { document.querySelector('.access-btn').click(); document.querySelector('.access-toggle[data-opt="contrast"]').click(); });
    assert.deepEqual(await T.saved(p, 'pec-access'), { big: true, contrast: true }); } finally { await v.close(); }
});

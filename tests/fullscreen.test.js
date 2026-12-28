/* Full screen in the house and the 3D rooms (Marie, 27 Dec 2026): assets/fullscreen.js */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const full = (p) => p.evaluate(() => !!document.fullscreenElement), until = (p, on) => p.waitForFunction((on) => !!document.fullscreenElement === on, on, { timeout: 8000 });
const HERS = { 'pec-curator': '1', 'pec-housekey': '1', 'pec-house-turned': '1' };
const F = '.pbar [data-b="full"]';

test('in the house: a button that goes full screen and back, and nothing on the front page', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try { await p.goto('/index.html'); await p.waitForTimeout(800); assert.equal(await p.locator('.pbar').count(), 0);
    await T.enter(p); const b = p.locator(F); await b.waitFor(); await p.waitForTimeout(700); assert.equal(await b.getAttribute('aria-label'), 'Full screen');
    await b.click(); await until(p, true); await p.waitForTimeout(700); assert.equal(await b.getAttribute('aria-label'), 'Leave full screen'); await b.click(); await until(p, false); await p.waitForTimeout(800);
    assert.equal(await p.evaluate(() => sessionStorage.getItem('pec-full')), null); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});
test('going to another room keeps full screen from the first tap, unless it was turned off', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try { await p.goto('/lab/theatre.html', { waitUntil: 'domcontentloaded' }); await p.locator(F).click(); await until(p, true);
    await p.goto('/lab/petunia-3d.html', { waitUntil: 'domcontentloaded' }); await p.locator(F).waitFor(); assert.equal(await full(p), false); await p.mouse.click(195, 300); await until(p, true);
    await p.locator(F).click(); await until(p, false); await p.mouse.click(195, 300); await p.waitForTimeout(500); assert.equal(await full(p), false); } finally { await v.close(); }
});

/* Full screen in the house and the 3D rooms (Marie, 27 Dec 2026): assets/fullscreen.js */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const full = (p) => p.evaluate(() => !!document.fullscreenElement), until = (p, on) => p.waitForFunction((on) => !!document.fullscreenElement === on, on, { timeout: 8000 });
const HERS = { 'pec-curator': '1', 'pec-housekey': '1', 'pec-house-turned': '1' };
const covered = (p) => p.evaluate(() => { const b = document.querySelector('.pec-full'), r = b.getBoundingClientRect(), out = [];
  if (!b.contains(document.elementFromPoint(r.x + 22, r.y + 22))) out.push('under something');
  document.querySelectorAll('a,button,[role=slider]').forEach((o) => { if (o === b || !o.offsetWidth) return; const q = o.getBoundingClientRect(); if (o.closest('.h-face, .h-glayer, .h-prop, .study') || getComputedStyle(o).visibility === 'hidden') return; if (q.x < r.right && q.right > r.x && q.y < r.bottom && q.bottom > r.y) out.push(o.id || o.className); }); return out; });

test('in the house: a button that goes full screen and back, and nothing on the front page', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try { await p.goto('/index.html'); await p.waitForTimeout(800); assert.equal(await p.locator('.pec-full').isVisible(), false);
    await T.enter(p); const b = p.locator('.pec-full'); await b.waitFor(); assert.deepEqual(await covered(p), []); assert.equal(await b.getAttribute('aria-label'), 'Full screen');
    await b.click(); await until(p, true); assert.equal(await b.getAttribute('aria-label'), 'Leave full screen'); await b.click(); await until(p, false); await p.waitForTimeout(800);
    assert.equal(await p.evaluate(() => sessionStorage.getItem('pec-full')), null); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});
for (const page of ['experiment.html', 'lab/theatre.html', 'lab/copps-hill.html', 'lab/marie-room-3d.html', 'lab/parlor-baked.html', 'lab/petunia-3d.html'])
  test('the button is there and clear of everything else: ' + page, async () => {
    const v = await T.visitor(house, 'phone', HERS), p = v.page;
    try { await p.goto('/' + page, { waitUntil: 'domcontentloaded' }); await p.locator('.pec-full').waitFor(); await p.waitForTimeout(2500); assert.deepEqual(await covered(p), []); } finally { await v.close(); }
  });
test('going to another room keeps full screen from the first tap, unless it was turned off', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try { await p.goto('/lab/theatre.html', { waitUntil: 'domcontentloaded' }); await p.locator('.pec-full').click(); await until(p, true);
    await p.goto('/lab/petunia-3d.html', { waitUntil: 'domcontentloaded' }); await p.locator('.pec-full').waitFor(); assert.equal(await full(p), false); await p.locator('.t').first().click(); await until(p, true);
    await p.locator('.pec-full').click(); await until(p, false); await p.locator('.t').first().click(); await p.waitForTimeout(500); assert.equal(await full(p), false); } finally { await v.close(); }
});

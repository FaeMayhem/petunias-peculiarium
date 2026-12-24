/* Taps every single thing in every room, once, on a phone-sized window, and listens for errors. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const KNOWN = [/rooms\.js.*HTMLButtonElement/, 'parlor: A crystal ball on a small table'];   // its own test is in house.test.js

test('everything in every room can be tapped without an error', async (t) => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1', 'pec-games': { signed: true, house: true, works: true } }), p = v.page;
  try {
    await T.enter(p);
    // taps that would leave for another page are answered with "nothing here, stay where you are"
    await v.ctx.route((u) => u.origin === house.site.url, (r) => (r.request().isNavigationRequest() && r.request().frame() === p.mainFrame() ? r.fulfill({ status: 204 }) : r.fallback()));
    const go = async (r) => { await p.evaluate((x) => window.PeculiariumRooms.go(x), r); await p.waitForFunction((x) => window.PeculiariumRooms.current() === x && document.querySelectorAll('.h-glayer .h-gwall').length === 4 && !document.querySelector('.rm-fade'), r, { timeout: 20000 }); };
    await go('hall'); await p.locator('.rm-keys').click();
    const rooms = (await p.locator('.rm-key').evaluateAll((k) => k.map((b) => b.dataset.room))).filter((r) => !['copps', 'mine', 'experiment', 'room3d', 'sandbox', 'archive', 'board'].includes(r));
    await p.locator('.rm-frame .rm-x').click();
    for (const r of rooms) await t.test(r, async () => {
      await go(r); await p.waitForTimeout(300);
      const n = await p.locator('.h-glayer button').count(), wrong = [];
      for (let i = 0; i < n; i++) {
        const e = v.seen.errors.length;
        const label = await p.evaluate((x) => { const b = document.querySelectorAll('.h-glayer button')[x]; if (!b) return ''; b.click(); return b.getAttribute('aria-label') || b.className; }, i);
        await p.waitForTimeout(90);
        v.seen.errors.slice(e).forEach((x) => { const at = r + ': ' + label; if (!(at === KNOWN[1] && KNOWN[0].test(x))) wrong.push(at + ' → ' + x); });
        const away = await p.evaluate((x) => {   // put back whatever it opened
          document.querySelectorAll('.rm-frame .rm-x, .pg-x, .sc-close').forEach((b) => b.click());
          return !!document.querySelector('.rm-fade, .soc-landing') || window.PeculiariumRooms.current() !== x;
        }, r);
        if (away) { await p.waitForFunction(() => !document.querySelector('.rm-fade')); await go(r); }
      }
      assert.deepEqual(wrong, []);
    });
  } finally { await v.close(); }
});

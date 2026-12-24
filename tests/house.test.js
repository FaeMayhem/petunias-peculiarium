/* The house: in through the brass key, out of the study by its door, into every room and back, and out again. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const SIGNED = { signed: true, house: false, works: false };
const room = (page) => page.evaluate(() => window.PeculiariumRooms.current());
const inRoom = (page, r) => page.waitForFunction((x) => window.PeculiariumRooms.current() === x && document.querySelectorAll('.h-glayer .h-gwall').length === 4 && !document.querySelector('.rm-fade'), r, { timeout: 20000 });
// not doors on the ring but pages of their own (tests/pages.test.js opens those), or Marie's own guest room, which needs her cup
const ELSEWHERE = ['copps', 'mine', 'experiment', 'room3d', 'sandbox', 'archive', 'board'];

for (const size of Object.keys(T.SIZES)) {
  test(`a new visitor takes the key, goes through the study door to the hall, and steps out again (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page;
    try {
      await T.enter(p);
      await p.locator('.pg-card [data-a="later"]').click(); await p.locator('.pg-wrap').waitFor({ state: 'detached' });
      await p.locator('.h-turn-r').click(); await p.locator('.h-turn-r').click();   // turn round to the door
      await p.waitForFunction(() => window.PeculiariumHouse.ui.facing() === 'back'); await p.waitForTimeout(800);
      const door = { click: async () => { const b = await p.locator('.h-door').boundingBox(); await p.mouse.click(b.x + b.width / 2, b.y + b.height * .75); } }, ring = p.locator('.h-keyring');
      await door.click(); assert.equal(await room(p), null, 'the door should be locked until the key is taken');
      await ring.click(); assert.equal(await p.evaluate(() => localStorage.getItem('pec-housekey')), '1');
      await door.click(); await inRoom(p, 'hall');
      await p.locator('.rm-study').click(); assert.equal(await room(p), null);
      await p.locator('.h-out').click(); await p.waitForFunction(() => !document.body.classList.contains('in-house'));
      assert.ok(await p.locator('header.site .study .st-key').isVisible(), 'the study is back on the front page');
      assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });

  test(`every room on the key ring opens and can be left (${size})`, async (t) => {
    const v = await T.visitor(house, size, { 'pec-curator': '1', 'pec-games': SIGNED }), p = v.page;
    try {
      await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('hall')); await inRoom(p, 'hall');
      await p.locator('.rm-keys').click();
      const rooms = (await p.locator('.rm-key').evaluateAll((k) => k.map((b) => b.dataset.room))).filter((r) => !ELSEWHERE.includes(r));
      await p.locator('.rm-frame .rm-x').click();
      assert.ok(rooms.length >= 24, 'rooms on the ring: ' + rooms.length);
      for (const r of rooms) await t.test(r, async () => {
        const e = v.seen.errors.length, m = v.seen.missing.length;
        if (await room(p) !== r) { await p.locator('.rm-keys').click(); await p.locator(`.rm-key[data-room="${r}"]`).click(); }
        await inRoom(p, r); await p.waitForTimeout(350);
        const at = await p.evaluate(async () => {
          const imgs = [...document.querySelectorAll('.h-glayer img')].filter((i) => i.getAttribute('src')); await Promise.all(imgs.map((i) => i.decode().catch(() => {})));
          return { taps: document.querySelectorAll('.h-glayer button').length, broken: imgs.filter((i) => !i.naturalWidth).map((i) => i.src), unnamed: [...document.querySelectorAll('.h-glayer button')].filter((b) => !b.getAttribute('aria-label') && !b.textContent.trim()).length };
        });
        assert.ok(at.taps > 0, 'nothing to tap'); assert.deepEqual(at.broken, [], 'pictures that did not load'); assert.equal(at.unnamed, 0, 'buttons a screen reader could not name');
        await p.locator('.rm-study').click(); assert.equal(await room(p), null, 'still in the room');
        assert.deepEqual(v.seen.errors.slice(e), []); assert.deepEqual(v.seen.missing.slice(m), []);
        await p.evaluate(() => window.PeculiariumRooms.go('hall')); await inRoom(p, 'hall');   // back to where the keys are
      });
    } finally { await v.close(); }
  });

  test(`the browser’s back button leaves the house from inside a room (${size})`, async () => {
    const v = await T.visitor(house, size, { 'pec-housekey': '1', 'pec-games': SIGNED }), p = v.page;
    try {
      await T.enter(p); await p.waitForTimeout(400); await p.evaluate(() => window.PeculiariumRooms.go('kitchen')); await inRoom(p, 'kitchen');
      await p.goBack(); await p.waitForFunction(() => !document.body.classList.contains('in-house'));
      await T.enter(p, false); assert.equal(await room(p), null, 'coming back in starts in the study');
    } finally { await v.close(); }
  });
}

/* Known bugs in assets/rooms.js, waiting for whoever has that file claimed (docs/bugs-found.md). They are expected to fail for
   now, and don't fail the run. Once one is fixed, take its { todo } off so it stays fixed. */
test('rooms that aren’t open to visitors yet stay shut when their address is typed in', { todo: 'rooms.js, ?room= only checks two rooms' }, async () => {
  for (const r of ['astro', 'beyond', 'celkitchen', 'society', 'lab']) {
    const v = await T.visitor(house, 'desktop', { 'pec-housekey': '1', 'pec-games': SIGNED });
    try { await v.page.goto('/?room=' + r); await v.page.locator('.house.open').waitFor(); await v.page.waitForTimeout(2200); assert.equal(await room(v.page), null, r + ' opened'); } finally { await v.close(); }
  }
});
test('the crystal ball in the séance parlor answers', { todo: 'rooms.js, it looks for a ball that is no longer there' }, async () => {
  const v = await T.visitor(house, 'desktop', { 'pec-housekey': '1', 'pec-games': SIGNED }), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('parlor')); await inRoom(p, 'parlor');
    await p.evaluate(() => document.querySelector('[aria-label="A crystal ball on a small table"]').click()); await p.waitForTimeout(1500);
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

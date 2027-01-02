/* The house: in through the brass key, out of the study by its door, into every room and back, and out again. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const SIGNED = { signed: true, house: false, works: false };
const room = (page) => page.evaluate(() => window.PeculiariumRooms.current());
const inRoom = (page, r) => page.waitForFunction((x) => window.PeculiariumRooms.current() === x && document.querySelectorAll('.h-glayer .h-gwall').length === 4 && !document.querySelector('.rm-fade'), r, { timeout: 20000 });
// not doors on the ring but pages of their own (tests/pages.test.js opens those), or Marie's own guest room, which needs her cup
const OUTTO = new Function('return ' + require('fs').readFileSync(require('path').join(__dirname, '../assets/rooms.js'), 'utf8').match(/var OUTTO = (\{[\s\S]*?\});\n/)[1])();      // where Out leads from each room
const ELSEWHERE = ['copps', 'mine', 'frontparlor', 'pantry', 'dining', 'room3d', 'sandbox', 'archive', 'petunia3d', 'theatre', 'board', 'plan', 'max', 'cassidy'];

for (const size of Object.keys(T.SIZES)) {
  test(`a new visitor takes the key, goes through the study door to the landing, and steps out again (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page;
    try {
      await T.enter(p);
      await p.locator('.pg-card [data-a="later"]').click(); await p.locator('.pg-wrap').waitFor({ state: 'detached' });
      await p.locator('.pbar [data-b="right"]').click(); await p.locator('.pbar [data-b="right"]').click();   // turn round to the door
      await p.waitForFunction(() => window.PeculiariumHouse.ui.facing() === 'back'); await p.waitForTimeout(800);
      const door = { click: async () => { const b = await p.locator('.h-door').boundingBox(); await p.mouse.click(b.x + b.width / 2, b.y + b.height * .62); } }, ring = p.locator('.h-keyring');
      await door.click(); assert.equal(await room(p), null, 'the door should be locked until the key is taken');
      await ring.click(); assert.equal(await p.evaluate(() => localStorage.getItem('pec-housekey')), '1');
      await door.click(); await inRoom(p, 'land');
      await p.locator('.pbar [data-b="out"]').click(); assert.equal(await room(p), null);
      await p.locator('.pbar [data-b="out"]').click(); await p.waitForFunction(() => !document.body.classList.contains('in-house'));
      assert.ok(await p.locator('header.site .study .st-key').isVisible(), 'the study is back on the front page');
      assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });

  test(`every room on the key ring opens and can be left (${size})`, async (t) => {
    const v = await T.visitor(house, size, { 'pec-curator': '1', 'pec-games': SIGNED }), p = v.page;
    try {
      await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('hall')); await inRoom(p, 'hall');
      await p.locator('.pbar [data-b="keys"]').click();
      const rooms = (await p.locator('.rm-key').evaluateAll((k) => k.map((b) => b.dataset.room))).filter((r) => !ELSEWHERE.includes(r));
      await p.locator('.rm-frame .rm-x').click();
      assert.ok(rooms.length >= 24, 'rooms on the ring: ' + rooms.length);
      for (const r of rooms) await t.test(r, async () => {
        const e = v.seen.errors.length, m = v.seen.missing.length;
        if (await room(p) !== r) { await p.locator('.pbar [data-b="keys"]').click(); await p.locator(`.rm-key[data-room="${r}"]`).click(); }
        await inRoom(p, r); await p.waitForTimeout(350);
        const at = await p.evaluate(async () => {
          const imgs = [...document.querySelectorAll('.h-glayer img')].filter((i) => i.getAttribute('src')); await Promise.all(imgs.map((i) => i.decode().catch(() => {})));
          return { taps: document.querySelectorAll('.h-glayer button').length, broken: imgs.filter((i) => !i.naturalWidth).map((i) => i.src), unnamed: [...document.querySelectorAll('.h-glayer button')].filter((b) => !b.getAttribute('aria-label') && !b.textContent.trim()).length };
        });
        assert.ok(at.taps > 0, 'nothing to tap'); assert.deepEqual(at.broken, [], 'pictures that did not load'); assert.equal(at.unnamed, 0, 'buttons a screen reader could not name');
        await p.locator('.pbar [data-b="out"]').click(); if (OUTTO[r]) await inRoom(p, OUTTO[r]); else assert.equal(await room(p), null, 'the landing leads to the study');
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

/* Rooms that aren't released: shut to visitors by every way in, open to beta testers with a note. A tester is a Society member Marie ticked. */
const KEYED = { 'pec-housekey': '1', 'pec-games': SIGNED };
const member = (more) => Object.assign({ 'pec-member': 'test-token', 'pec-member-info': Object.assign({ id: 1, name: 'T.', shown: 'initials', pattern: 'willow', room: {}, jars: {}, rank: 0, painted: true }, more) }, KEYED);
const NOT_YET = ['penelope', 'occult', 'astro', 'beyond', 'refuge1871', 'street1871', 'refuge'].concat(new Intl.DateTimeFormat('en-CA', { timeZone: 'America/New_York' }).format(new Date()) < '2027-01-10' ? ['tunnels'] : []);
async function byAddress(keep, r) {
  const v = await T.visitor(house, 'phone', keep);
  try {
    await v.page.goto('/?room=' + r); await v.page.locator('.house.open').waitFor(); await v.page.waitForFunction((x) => (window.PeculiariumRooms.current() === x) || document.querySelector('.h-note.on'), r); await v.page.waitForTimeout(1200);
    return { room: await room(v.page), note: await v.page.locator('.rm-beta').count(), card: await v.page.locator('.rm-paper').count(), errors: v.seen.errors };
  } finally { await v.close(); }
}
test('rooms that aren’t open yet stay shut to visitors when their address is typed in', async () => {
  for (const r of NOT_YET.concat('private', 'society', 'lab')) assert.equal((await byAddress(KEYED, r)).room, null, r + ' opened');
  assert.equal((await byAddress(KEYED, 'library')).room, 'library', 'an ordinary room should still open');
});
test('a Society member who isn’t a tester doesn’t get in either', async () => {
  for (const r of NOT_YET) assert.equal((await byAddress(member({ tester: false }), r)).room, null, r + ' opened');
  assert.equal((await byAddress(member({ tester: false }), 'society')).room, 'society');
});
test('a beta tester gets in, and is told the room isn’t released', async () => {
  for (const r of NOT_YET) assert.deepEqual(await byAddress(member({ tester: true }), r), { room: r, note: 1, card: 1, errors: [] });
  assert.equal((await byAddress(member({ tester: true }), 'private')).room, null, 'Petunia’s rooms are hers alone');
  assert.deepEqual(await byAddress(member({ tester: true }), 'library'), { room: 'library', note: 0, card: 0, errors: [] });
});
test('the locked doors themselves: shut for a visitor, open for a tester', async () => {
  for (const [who, keep] of [['visitor', KEYED], ['tester', member({ tester: true })]]) for (const [from, label, to] of [['parlor', 'A door marked ASTROLOGY', 'astro'], ['land', 'A red door marked PENELOPE', 'penelope'], ['library', 'A glass case, chained', 'occult']]) {
    const v = await T.visitor(house, 'phone', keep), p = v.page;
    try {
      await T.enter(p); await p.evaluate((r) => window.PeculiariumRooms.go(r), from); await inRoom(p, from);
      await p.evaluate((l) => document.querySelector(`[aria-label^="${l}"]`).click(), label); await p.waitForTimeout(1500);
      assert.equal(await room(p), who === 'tester' ? to : from, `${who} at ${to}`);
    } finally { await v.close(); }
  }
});
test('a tester is shown the note once, can read it again from the tag, and the way out of the 1871 kitchen is signed', async () => {
  const v = await T.visitor(house, 'phone', member({ tester: true })), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('celkitchen')); await inRoom(p, 'celkitchen'); await p.waitForTimeout(1200); assert.equal(await p.locator('.rm-paper').count(), 0, 'the kitchen is open to everyone (Marie, 30 Dec): no note');
    // 24 Dec (Marie): the kitchen's door now opens on the 1871 street, which leads on to the refuge office and back to the snow
    const out = p.locator('.rm-exit[data-exit="Out to the street"]'); assert.equal(await out.count(), 1);
    await out.evaluate((b) => b.click()); await inRoom(p, 'street1871'); await p.locator('.rm-ok').click(); await p.locator('.rm-paper').waitFor({ state: 'detached' });
    await p.evaluate(() => window.PeculiariumRooms.go('celkitchen')); await inRoom(p, 'celkitchen'); await p.evaluate(() => window.PeculiariumRooms.go('street1871')); await inRoom(p, 'street1871'); await p.waitForTimeout(1200); assert.equal(await p.locator('.rm-paper').count(), 0, 'the note came up twice');
    await T.more(p, 'Not released yet'); assert.match(await p.locator('.rm-paper').innerText(), /beta testers/); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the 1871 round is signed at every way out: street, office, and back to the clearing', async () => {
  const v = await T.visitor(house, 'phone', member({ tester: true })), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('street1871')); await inRoom(p, 'street1871'); await p.locator('.rm-ok').click();
    for (const w of ['Down to the office', 'In to Celandine’s']) assert.ok(await p.locator(`.rm-exit[data-exit="${w}"]`).count() >= 1, w);
    await p.locator('.rm-exit[data-exit="Down to the office"]').first().evaluate((b) => b.click()); await inRoom(p, 'refuge1871'); await p.locator('.rm-ok').click();
    for (const w of ['Up to the street', 'Back to the clearing']) assert.ok(await p.locator(`.rm-exit[data-exit="${w}"]`).count() >= 1, w);
    await p.locator('.rm-exit[data-exit="Back to the clearing"]').first().evaluate((b) => b.click()); await inRoom(p, 'beyond');
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the key ring in the study drawer opens the keys on Marie’s devices, and stays put for anyone else', async () => {
  for (const [who, keep] of [['marie', Object.assign({ 'pec-curator': '1' }, KEYED)], ['visitor', KEYED]]) {
    const v = await T.visitor(house, 'phone', keep), p = v.page;
    try {
      await T.enter(p); await p.evaluate(() => document.querySelector('.st-drawer').click()); await p.locator('.soc-keyring').waitFor();
      await p.locator('.soc-keyring').evaluate((b) => b.click()); await p.waitForTimeout(900);
      if (who === 'marie') {
        await p.locator('.rm-keyring').waitFor(); await p.locator('.rm-key[data-room="library"]').evaluate((b) => b.click()); await inRoom(p, 'library');
      } else assert.equal(await p.locator('.rm-keyring').count(), 0, 'a visitor lifted the keys');
      assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  }
});
test('the glasshouse lantern can be borrowed, which lights the tunnel walk', async () => {
  const v = await T.visitor(house, 'phone', KEYED), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('glass')); await inRoom(p, 'glass');
    const tapIt = () => p.evaluate(() => document.querySelector('[aria-label^="A lantern hanging from the roof"]').click());
    await tapIt(); assert.equal(await p.evaluate(() => localStorage.getItem('pec-lantern')), null, 'the first tap only tells you about it');
    await tapIt(); assert.equal(await p.evaluate(() => localStorage.getItem('pec-lantern')), '1');
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the crystal ball in the séance parlor answers', async () => {
  const v = await T.visitor(house, 'phone', KEYED), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => window.PeculiariumRooms.go('parlor')); await inRoom(p, 'parlor');
    await p.locator('.pbar [data-b="right"]').click(); await p.waitForFunction(() => window.PeculiariumHouse.ui.facing() === 'right');
    await p.waitForFunction(() => /^The parlor/.test((document.querySelector('.h-note') || {}).textContent || ''));   // the room's own first line comes a moment after you do, and on a slow run it came after the ball's
    const balls = p.locator('[aria-label="A crystal ball on a small table"]'); assert.equal(await balls.count(), 2);
    for (const i of [0, 1]) { await balls.nth(i).evaluate((b) => b.click()); assert.match(await p.locator('.h-note').innerText(), /look into the glass… “.+”/); }
    assert.ok((await p.locator('.rm-ballans').innerText()).length > 3); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('stepping out while a door is opening leaves you out: next time starts in the study', async () => {
  const v = await T.visitor(house, 'phone', KEYED), p = v.page;
  try {
    await T.enter(p); await p.waitForTimeout(500); await p.evaluate(() => { window.PeculiariumRooms.go('kitchen'); window.PeculiariumHouse.leave(); });
    await p.waitForFunction(() => !document.body.classList.contains('in-house')); await p.waitForTimeout(600); assert.equal(await room(p), null);
  } finally { await v.close(); }
});
test('the card catalogue doesn’t send visitors to the tunnels or Penelope’s room before they open', async () => {
  for (const [keep, n] of [[KEYED, 0], [member({ tester: true }), 1]]) {
    const v = await T.visitor(house, 'desktop', keep), p = v.page;
    try { await p.goto('/catalogue.html'); await p.locator('.cc-card[data-id="room-penelope"]').click(); assert.equal(await p.locator('.cc-big a.go').count(), n); } finally { await v.close(); }
  }
});

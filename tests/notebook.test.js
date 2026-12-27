/* The lodger's notebook: what you have, what is still out there, and the rules, from any page and any room. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const TEN = ['cabinet-key', 'splinter', 'notebook', 'spiders', 'lantern', 'orange-oil', 'teeth', 'broom', 'dime', 'spectacles'], some = (n) => Object.fromEntries(TEN.slice(0, n).map((id) => [id, 1]));
const page = (p) => p.locator('.nb-page').innerText(), turn = (p, t) => p.locator(`.nb-tabs [data-tab="${t}"]`).click();
const apart = (a, b) => a.x + a.width <= b.x || b.x + b.width <= a.x || a.y + a.height <= b.y || b.y + b.height <= a.y;

for (const size of Object.keys(T.SIZES)) {
  test(`it opens on an ordinary page, with what is found and what is not (${size})`, async () => {
    const v = await T.visitor(house, size, { 'pec-specimens': some(3), 'pec-weekly': { salts: 1 }, 'pec-visitors': { '2026-12': 'A silver dime, warm to the touch' }, 'pec-games': { signed: true } }), p = v.page;
    try {
      await p.clock.setFixedTime(new Date('2027-01-12T17:00:00Z')); await p.goto('/episodes/ep02-lady-in-black.html'); await p.locator('.nb-btn').click();
      await p.waitForFunction(() => /green bottle/i.test(document.querySelector('.nb-page').textContent));
      const have = await page(p); assert.match(have, /3 of 10 specimens, and 1 visiting specimen/); assert.match(have, /splinter of Pickwick/i); assert.doesNotMatch(have, /The Works|Keeping House/);
      await turn(p, 'want'); const want = await page(p); assert.equal((want.match(/Somewhere (in|on)/g) || []).length, 7); assert.match(want, /A white shape passed the sentry/); assert.doesNotMatch(want, /sentry's lantern/i, 'the answer is not given away');
      assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)); await p.keyboard.press('Escape'); assert.equal(await p.locator('.nb-wrap').count(), 0); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
  test(`it is there in every room, covers no other button, and closing it leaves you where you were (${size})`, async () => {
    const v = await T.visitor(house, size, { 'pec-curator': '1', 'pec-games': { signed: true, house: true, works: false }, 'pec-house-turned': '1' }), p = v.page;
    try {
      await T.enter(p); await p.waitForTimeout(700);
      for (const room of [null, 'kitchen', 'library']) {
        if (room) { await p.evaluate((r) => window.PeculiariumRooms.go(r), room); await p.waitForFunction((r) => window.PeculiariumRooms.current() === r && !document.querySelector('.rm-fade'), room); }
        const b = await p.locator('.nb-btn').boundingBox();
        for (const other of ['.h-out', '.h-gear', '.h-hush:not(.h-gear)', '.kh-inhouse']) { const o = await p.locator(other).first().boundingBox(); assert.ok(!o || apart(b, o), 'on top of ' + other); }
        const way = await p.evaluate(() => window.PeculiariumHouse.ui.facing()); await p.locator('.nb-btn').click(); await p.locator('.nb-page').waitFor();
        await p.keyboard.press('ArrowRight'); await p.locator('.nb-x').click(); await p.waitForTimeout(300);
        assert.equal(await p.evaluate(() => window.PeculiariumRooms.current()), room); assert.equal(await p.evaluate(() => window.PeculiariumHouse.ui.facing()), way, 'the room turned');
      }
      assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
}
test('on pages it stays clear of the other corner buttons', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-specimens': some(4) }), p = v.page;
  try { for (const u of ['/petunia.html', '/noticeboard.html', '/music.html', '/ledger.html', '/index.html']) { await p.goto(u); await p.locator('.nb-btn').waitFor(); await p.waitForTimeout(400); const b = await p.locator('.nb-btn').boundingBox();
    for (const o of ['.access-btn', '.bell-btn', '.room-tone']) { const x = await p.locator(o).count() ? await p.locator(o).first().boundingBox() : null; assert.ok(!x || apart(b, x), u + ' on top of ' + o); } } } finally { await v.close(); }
});
test('the rules are the gaming table’s own, for the games you play, and you can change games from there', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-games': { signed: true, house: false, works: true } }), p = v.page;
  try {
    await p.goto('/petunia.html'); await p.locator('.nb-btn').click(); await turn(p, 'rules');
    assert.deepEqual(await p.locator('.nb-go[data-rules] b').allInnerTexts(), ['The Jar Hunt', 'The Works']); await p.locator('.nb-go[data-rules="works"]').click();
    const said = (await page(p)).replace(/\s+/g, ' '), book = await p.evaluate(() => window.PeculiariumGames.books.find((g) => g.id === 'works').book); book.forEach((b) => assert.ok(said.includes(b[1].replace(/\s+/g, ' ')), b[0]));
    await p.locator('.nb-go[data-rules=""]').click(); await p.locator('.nb-go[data-table]').click(); await p.locator('.pg-card [data-t="house"]').check(); assert.deepEqual(await T.saved(p, 'pec-games'), { signed: true, house: true, works: true });
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('The Works shows its pieces only to those who joined', async () => {
  for (const works of [true, false]) {
    const v = await T.visitor(house, 'phone', { 'pec-specimens': some(2), 'pec-organs': { heart: 1 }, 'pec-games': { signed: true, house: false, works } }), p = v.page;
    try { await p.goto('/petunia.html'); await p.locator('.nb-btn').click(); const have = await page(p); await turn(p, 'want'); const both = have + (await page(p)); if (works) { assert.match(have, /3 of 23 pieces/); assert.match(have, /The heart/); assert.match(both, /8 bones/); } else assert.doesNotMatch(both, /Works|bone|organ|heart/i); } finally { await v.close(); }
  }
});
test('a new visitor starts at the hints; before 3 January it says what comes next; nothing is saved', async () => {
  const v = await T.visitor(house, 'phone'), p = v.page;
  try {
    await p.clock.setFixedTime(new Date('2026-12-28T17:00:00Z')); await p.goto('/petunia.html'); const before = await p.evaluate(() => Object.keys(localStorage).sort()); await p.locator('.nb-btn').click();
    await p.waitForFunction(() => /arrives with Episode 9/.test(document.querySelector('.nb-page').textContent)); const t = await page(p); assert.match(t, /January 3/); assert.doesNotMatch(t, /green|salts|White Crow/i); assert.equal((t.match(/Somewhere (in|on)/g) || []).length, 10);
    await turn(p, 'have'); assert.match(await page(p), /Nothing yet/); assert.deepEqual(await p.evaluate(() => Object.keys(localStorage).sort()), before); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('it works by keyboard, keeps the focus inside, and gives it back', async () => {
  const v = await T.visitor(house, 'desktop', { 'pec-specimens': some(2) }), p = v.page;
  try {
    await p.goto('/petunia.html'); await p.locator('.nb-btn').focus(); await p.keyboard.press('Enter'); await p.keyboard.press('ArrowRight'); assert.equal(await p.locator('.nb-tabs [aria-selected="true"]').innerText(), 'To find');
    for (let i = 0; i < 30; i++) { await p.keyboard.press('Tab'); assert.ok(await p.evaluate(() => !!document.activeElement.closest('.nb-wrap')), 'the focus left the book'); }
    await p.keyboard.press('Escape'); assert.ok(await p.evaluate(() => document.activeElement.classList.contains('nb-btn')));
  } finally { await v.close(); }
});
test('the keys lie in the hollow at the back, one for each rank, and an unearned one doesn’t say what it opens', async () => {
  for (const [n, held] of [[0, 0], [3, 1], [6, 2]]) {
    const v = await T.visitor(house, 'phone', { 'pec-specimens': some(n), 'pec-games': { signed: true } }), p = v.page;
    try {
      await p.goto('/petunia.html'); await p.locator('.nb-btn').click(); await turn(p, 'keys'); assert.equal(await p.locator('.nb-hollow .yes').count(), held); assert.equal(await p.locator('.nb-hollow li').count(), 5);
      const t = await page(p); if (held < 2) assert.doesNotMatch(t, /Penelope/); assert.doesNotMatch(t, /Season One|chained case/); assert.match(t, /Mad Scientist/); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  }
});
test('a key opens its door, and only its own; without it the door stays as it was', async () => {
  const go = async (n, room) => {
    const v = await T.visitor(house, 'desktop', { 'pec-specimens': some(n), 'pec-housekey': '1', 'pec-games': { signed: true, house: false, works: false }, 'pec-house-turned': '1' }), p = v.page;
    try { await T.enter(p); await p.evaluate((r) => window.PeculiariumRooms.go(r), room); await p.waitForTimeout(1500); const at = await p.evaluate(() => window.PeculiariumRooms.current()); if (at) assert.equal(await p.locator('.rm-beta').count(), 0, 'a lodger with a key isn’t told the room is unreleased'); assert.deepEqual(v.seen.errors, []); return at; } finally { await v.close(); }
  };
  assert.equal(await go(2, 'lab'), null); assert.equal(await go(3, 'lab'), 'lab'); assert.equal(await go(5, 'penelope'), null); assert.equal(await go(6, 'penelope'), 'penelope');
  for (const shut of ['occult', 'astro', 'beyond', 'private', 'society']) assert.equal(await go(10, shut), null, shut);
});
for (const u of ['/experiment.html', '/lab/copps-hill.html', '/lab/marie-room-3d.html', '/lab/board.html', '/lab/theatre.html']) test(`the notebook comes along to ${u}, and nothing else of the ordinary pages does`, async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1', 'pec-specimens': some(4), 'pec-games': { signed: true } }), p = v.page;
  try {
    await p.goto(u); await p.locator('.nb-btn').waitFor(); const b = await p.locator('.nb-btn').boundingBox();
    await p.waitForTimeout(1500); for (const o of await p.locator('body > .bar button, body > .bar a, .steps button, .stepb, .ch-bar button, .ch-out, .r3-bar button, .r3-bar a, .r3-out').all()) { const x = await o.boundingBox(); assert.ok(!x || apart(b, x), 'on top of ' + await o.innerText()); }
    await p.locator('.nb-btn').click(); assert.match(await page(p), /4 of 10 specimens/); await turn(p, 'keys'); assert.equal(await p.locator('.nb-hollow .yes').count(), 1); await p.locator('.nb-x').click();
    assert.equal(await p.locator('.bell-btn, .companion, .margin-note, .keyhole').count(), 0); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

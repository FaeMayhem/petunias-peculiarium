/* One way to move, look, tap, close and leave, in every room (31 Dec 2026): assets/bar.js, assets/house.js and the 3D pages */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const KEPT = { 'pec-housekey': '1', 'pec-house-turned': '1', 'pec-table-seen': '1', 'pec-games': { signed: true, house: false, works: false } };
const go = async (p, r) => { await p.evaluate((r) => window.PeculiariumRooms.go(r), r); await p.waitForFunction((r) => window.PeculiariumRooms.current() === r && !document.querySelector('.rm-fade'), r); await p.waitForTimeout(700); };
const facing = (p) => p.evaluate(() => window.PeculiariumHouse.ui.facing()), here = (p) => p.evaluate(() => window.PeculiariumRooms.current());

test('Escape shuts what is open first, and only then goes Out, to the room next door', async () => {
  const v = await T.visitor(house, 'desktop', KEPT), p = v.page;
  try {
    await T.enter(p); await go(p, 'glass');
    await p.evaluate(() => window.PeculiariumHouse.ui.closer('assets/house/seascape-calm.png', 'A painting', 'The sea.')); await p.locator('.h-closer.on').waitFor(); await p.waitForTimeout(150);
    assert.ok(await p.evaluate(() => document.activeElement.classList.contains('h-x')), 'a keyboard is taken to the cross'); assert.equal(await p.locator('.h-closer').getAttribute('role'), 'dialog'); assert.doesNotMatch(await p.locator('.h-closer').innerText(), /tap/i);
    await p.keyboard.press('Escape'); await p.locator('.h-closer').waitFor({ state: 'detached' }); assert.equal(await here(p), 'glass', 'the picture shut and nothing else');
    await p.locator('.pbar [data-b="more"]').click(); await p.keyboard.press('Escape'); assert.equal(await p.locator('.pbar-s').isVisible(), false); assert.equal(await here(p), 'glass');
    await p.locator('.pbar [data-b="notebook"]').click(); await p.locator('.nb-book').waitFor(); await p.keyboard.press('Escape'); assert.equal(await p.locator('.nb-book').count(), 0); assert.equal(await here(p), 'glass');
    await p.keyboard.press('Escape'); await p.waitForFunction(() => window.PeculiariumRooms.current() === 'kitchen' && !document.querySelector('.rm-fade')); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('a card takes the keyboard in, keeps it there, and gives it back to the thing it came from', async () => {
  const v = await T.visitor(house, 'desktop', KEPT), p = v.page;
  try {
    await T.enter(p); await go(p, 'kitchen'); const thing = p.locator('.h-glayer button[aria-label*="cebox"]').first(); await thing.focus(); await p.keyboard.press('Enter'); await p.locator('.rm-frame.on').waitFor(); await p.waitForTimeout(200);
    const inside = () => p.evaluate(() => document.querySelector('.rm-frame').contains(document.activeElement)); assert.ok(await inside()); assert.equal(await p.locator('.rm-frame').getAttribute('role'), 'dialog'); assert.ok(await p.locator('.rm-frame').getAttribute('aria-label'));
    for (let i = 0; i < 30; i++) { await p.keyboard.press('Tab'); assert.ok(await inside(), 'Tab ' + i); }
    await p.keyboard.press('Escape'); assert.equal(await p.locator('.rm-frame').count(), 0); await p.waitForTimeout(100); assert.match(await p.evaluate(() => document.activeElement.getAttribute('aria-label') || ''), /cebox/); assert.equal(await here(p), 'kitchen'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the room turns to face whatever the Tab key reaches, on every wall, and never slides', async () => {
  const v = await T.visitor(house, 'desktop', KEPT), p = v.page;
  try {
    await T.enter(p); await go(p, 'kitchen'); await p.keyboard.press('Tab');
    for (const f of ['right', 'back', 'left', 'front']) {
      const b = p.locator(`.h-${f} .h-glayer button`).first(); await b.focus(); await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Tab'); // the turn is eased frame by frame, so a busy machine takes longer over it: wait for it to arrive
      let r; for (let i = 0; i < 100; i++) { r = await b.boundingBox(); if (await facing(p) === f && r && r.x + r.width > 0 && r.x < 1366 && r.y + r.height > 0 && r.y < 768) break; await p.waitForTimeout(200); }
      assert.equal(await facing(p), f); assert.ok(r.x + r.width > 0 && r.x < 1366 && r.y + r.height > 0 && r.y < 768, f + ' can be seen');
      assert.deepEqual(await p.evaluate(() => { const h = document.querySelector('.house'); return [h.scrollTop, h.scrollLeft]; }), [0, 0]);
    }
  } finally { await v.close(); }
});
test('turning is on the bar, in the house and on the 3D pages alike, and no arrow floats over a room', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({ 'pec-curator': '1' }, KEPT)), p = v.page, at = () => p.evaluate(() => [...document.querySelectorAll('.pbar-t')].filter((b) => b.offsetWidth).map((b) => { const r = b.getBoundingClientRect(); return [b.getAttribute('aria-label'), Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)]; }));
  try {
    await T.enter(p); await go(p, 'street'); const first = await at(); assert.deepEqual(first.map((b) => b[0]), ['Turn left', 'Turn right']); first.forEach((b) => assert.ok(b[3] >= 44 && b[4] >= 44)); assert.equal(await p.locator('.h-turn-r').isVisible(), false);
    await p.locator('.pbar-t[data-b="right"]').click(); await p.waitForFunction(() => window.PeculiariumHouse.ui.facing() === 'right'); await p.locator('.pbar-t[data-b="left"]').click(); await p.waitForFunction(() => window.PeculiariumHouse.ui.facing() === 'front');
    await p.goto('/lab/theatre.html', { waitUntil: 'domcontentloaded' }); await p.waitForFunction(() => window.R3 && document.documentElement.classList.contains('r3-ready'), null, { timeout: 60000 }); await p.waitForTimeout(700); assert.deepEqual(await at(), first);
    const yaw = () => p.evaluate(() => window.R3.cam.rotation.y), was = await yaw(); await p.locator('.pbar-t[data-b="right"]').click(); await p.waitForTimeout(1500); assert.ok(Math.abs(was - await yaw() - Math.PI / 2) < .1, 'a quarter turn'); assert.deepEqual(v.seen.errors, []);
    await p.goto('/lab/petunia-3d.html', { waitUntil: 'domcontentloaded' }); await p.locator('.pbar').waitFor(); await p.waitForTimeout(700); assert.deepEqual(await at(), [], 'not offered where nothing would turn');
  } finally { await v.close(); }
});
test('everything in the Theatre can be reached by keyboard, and Escape shuts the reel case before it leaves', async () => {
  const v = await T.visitor(house, 'desktop', KEPT), p = v.page;
  try {
    await p.goto('/lab/theatre.html', { waitUntil: 'domcontentloaded' }); await p.waitForFunction(() => window.R3 && document.documentElement.classList.contains('r3-ready'), null, { timeout: 60000 });
    const names = await p.locator('.th-things button').allTextContents(); assert.equal(names.length, 7); names.forEach((n) => assert.ok(n && n !== 'undefined'));
    await p.locator('.th-things button').first().focus(); await p.keyboard.press('Enter'); await p.locator('#th-card.on').waitFor(); assert.ok(await p.evaluate(() => document.getElementById('th-list').contains(document.activeElement)));
    await p.keyboard.press('Escape'); assert.equal(await p.locator('#th-card').isVisible(), false); assert.match(p.url(), /theatre/); assert.match(await p.evaluate(() => document.activeElement.textContent), /reel case/);
    await p.keyboard.press('Escape'); await p.waitForURL(/index\.html\?room=study/, { timeout: 30000 }); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('a tap on bare wall beside a small thing counts as the thing; a tap well away from it does not', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({ 'pec-rm-seen-out': '1' }, KEPT)), p = v.page;
  try {
    await T.enter(p); await go(p, 'out');
    const spot = await p.evaluate(() => { for (const b of document.querySelectorAll('.h-front .h-glayer button')) { const r = b.getBoundingClientRect(); for (const [x, y] of [[r.left - 12, r.top + r.height / 2], [r.right + 12, r.top + r.height / 2], [r.left + r.width / 2, r.top - 12], [r.left + r.width / 2, r.bottom + 12]]) { if (x < 4 || x > innerWidth - 4 || y < 4 || y > innerHeight - 160) continue; const e = document.elementFromPoint(x, y); if (e && e.closest('.h-front') && !e.closest('button')) { window.__b = b; b.addEventListener('click', () => { window.__hit = (window.__hit || 0) + 1; }); return [x, y]; } } } return null; });
    assert.ok(spot, 'somewhere to try'); await p.touchscreen.tap(...spot); await p.waitForTimeout(200); assert.equal(await p.evaluate(() => window.__hit), 1);
    await p.waitForFunction(() => !document.querySelector('.rm-fade')); await go(p, 'out');   // it may have been the gate
    await p.locator('.pbar-t[data-b="right"]').click(); await p.locator('.pbar-t[data-b="right"]').click(); await p.waitForTimeout(1500);   // round to the front door: the knocker is 16 by 20 on a phone
    const k = await p.locator('.h-back button[aria-label="The knocker"]').boundingBox(); await p.evaluate(() => document.querySelector('.h-back button[aria-label="The knocker"]').addEventListener('click', () => { window.__knock = 1; }, true));
    await p.touchscreen.tap(k.x + k.width / 2, k.y + k.height + 8); await p.waitForTimeout(200); assert.equal(await p.evaluate(() => window.__knock), 1); await p.locator('.pbar-t[data-b="left"]').click(); await p.locator('.pbar-t[data-b="left"]').click(); await p.waitForTimeout(1500);
    const bare = await p.evaluate(() => { document.querySelector('.h-note').classList.remove('on'); const rs = [...document.querySelectorAll('.h-front button')].map((b) => b.getBoundingClientRect()); for (let y = 60; y < innerHeight - 170; y += 15) for (let x = 40; x < innerWidth - 40; x += 15) { const e = document.elementFromPoint(x, y); if (e && e.closest('.h-front') && !e.closest('button') && rs.every((r) => Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom)) > 40)) return [x, y]; } return null; });
    if (bare) { await p.touchscreen.tap(...bare); await p.waitForTimeout(300); assert.equal(await p.locator('.h-note.on').count(), 0); }
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('one thing at a time catches the light when you stand still, never a vial or a way out, three at most', async () => {
  const v = await T.visitor(house, 'desktop', Object.assign({ 'pec-rm-seen-kitchen': '1' }, KEPT)), p = v.page;
  try {
    await T.enter(p); await p.evaluate(() => { window.__g = []; let most = 0; window.addEventListener('pec-gleam', (e) => window.__g.push(e.detail)); setInterval(() => { most = Math.max(most, document.querySelectorAll('.h-gleam').length); window.__most = most; }, 100); });
    await go(p, 'kitchen'); await p.waitForTimeout(5000); assert.equal((await p.evaluate(() => window.__g)).length, 0, 'not at once');
    await p.waitForFunction(() => window.__g.length > 0, null, { timeout: 20000 }); await p.waitForTimeout(3200); assert.equal(await p.locator('.h-gleam').count(), 0, 'and lets it go'); assert.equal(await p.evaluate(() => window.__most), 1); assert.doesNotMatch((await p.evaluate(() => window.__g))[0], /vial/i);
  } finally { await v.close(); }
});
test('a new lodger is asked to look at one thing at a time: the gaming table, then the key', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-house-turned': '1', 'pec-games': { signed: true } }), p = v.page, asking = () => p.evaluate(() => [...document.querySelectorAll('.h-glint')].map((b) => /gtable/.test(b.className) ? 'table' : /keyring/.test(b.className) ? 'key' : b.className));
  try { await T.enter(p); assert.deepEqual(await asking(), ['table']); await p.locator('.h-gtable').evaluate((b) => b.click()); assert.deepEqual(await asking(), ['key']); } finally { await v.close(); }
});
test('Petunia’s lines use the width of a phone', async () => {
  const v = await T.visitor(house, 'phone', KEPT), p = v.page;
  try { await T.enter(p); await go(p, 'out'); await p.evaluate(() => window.PeculiariumHouse.ui.say('Fresh air. Don’t get used to it. That’s us behind you: Pickman House, rooms to let. The path goes out to the street, if you want to stretch your legs.')); await p.waitForTimeout(500); const r = await p.locator('.h-note').boundingBox(), bar = await p.locator('.pbar-t').first().boundingBox();
    assert.ok(r.width > 390 * .8 && r.x >= 0 && r.x + r.width <= 390, 'width ' + r.width); assert.ok(r.y + r.height <= bar.y, 'clear of the turning buttons'); } finally { await v.close(); }
});
test('the same in a room of the 3D house: a quarter turn from the bar, the closer keys, Escape for the card first and then next door', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({ 'pec-curator': '1' }, KEPT, { 'pec-old-rooms': '' })), p = v.page, ready = (r) => p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), r, { timeout: 90000 });
  try {
    await p.goto('/lab/house.html?room=map&still=1'); await ready('map'); await p.waitForTimeout(700); assert.equal(await p.locator('.pbar-t:visible').count(), 2);
    const shot = async () => (await p.screenshot({ clip: { x: 0, y: 0, width: 390, height: 600 } })).toString('base64'), was = await shot(); await p.locator('.pbar-t[data-b="right"]').click(); await p.waitForTimeout(900); assert.notEqual(await shot(), was, 'it turned');
    await p.evaluate(() => window.__pb.use('plan')); await p.locator('.pb-card').waitFor(); await p.keyboard.press('Escape'); assert.equal(await p.locator('.pb-card').count(), 0); assert.equal(await p.evaluate(() => window.__pb.current()), 'map');
    await p.locator('.pbar [data-b="more"]').click(); await p.keyboard.press('Escape'); assert.equal(await p.locator('.pbar-s').isVisible(), false); await p.evaluate(() => document.activeElement.blur()); await p.keyboard.press('Escape'); await ready('hall'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

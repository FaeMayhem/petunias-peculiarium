/* One bar, the same in every room (Marie, 27 Dec 2026): assets/bar.js */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const HERS = { 'pec-curator': '1', 'pec-housekey': '1', 'pec-house-turned': '1', 'pec-games': { signed: true, house: false, works: false } }, SAME = ['out', 'notebook', 'keys', 'closer', 'straighten', 'farther', 'full', 'more'];
const PAGES = ['lab/house.html', 'lab/theatre.html', 'lab/copps-hill.html', 'lab/board.html', 'lab/marie-room-3d.html', 'lab/petunia-3d.html'];
const look = (p) => p.evaluate(() => { const r = (e) => { const b = e.getBoundingClientRect(); return [b.x, b.y, b.width, b.height].map(Math.round); };
  return { at: [...document.querySelectorAll('.pbar-b button')].filter((b) => b.offsetWidth).map((b) => [b.dataset.b, ...r(b)]), name: document.querySelector('.pbar-n').textContent, wide: document.documentElement.scrollWidth <= innerWidth + 1,
    old: [...document.querySelectorAll('.h-out,.h-hush,.nb-btn,.pec-full,.stepb,.steps,.r3-bar,.r3-out,.ch-bar,.ch-out,.pb-bar,.p3-bar,.soc-gbar,body > .bar')].filter((e) => e.offsetWidth).map((e) => e.className) }; });
const go = async (p, r) => { await p.evaluate((r) => window.PeculiariumRooms.go(r), r); await p.waitForFunction((r) => window.PeculiariumRooms.current() === r && !document.querySelector('.rm-fade'), r); await p.waitForTimeout(700); };

for (const size of Object.keys(T.SIZES)) test(`the same buttons in the same places, in the study, the rooms and every 3D page, and none of the old ones (${size})`, async () => {
  const v = await T.visitor(house, size, HERS), p = v.page;
  try {
    await T.enter(p); await p.locator('.pbar').waitFor(); await p.waitForTimeout(700); const first = await look(p); assert.deepEqual(first.at.map((b) => b[0]), SAME); assert.equal(first.name, 'Petunia’s study'); assert.deepEqual(first.old, []);
    first.at.forEach((b) => assert.ok(b[3] >= 44 && b[4] >= 44, b[0] + ' is too small to press'));
    for (const r of ['hall', 'kitchen', 'glass']) { await go(p, r); const l = await look(p); assert.deepEqual(l.at, first.at, r); assert.deepEqual(l.old, []); assert.ok(l.name && l.name !== first.name); }
    for (const u of PAGES) { await p.goto('/' + u, { waitUntil: 'domcontentloaded' }); await p.locator('.pbar').waitFor(); await p.waitForTimeout(1500); const l = await look(p); assert.deepEqual(l.at, first.at, u); assert.deepEqual(l.old, [], u); assert.ok(l.wide && l.name, u); }
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('each button does its job in the house', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page, b = (n) => p.locator(`.pbar [data-b="${n}"]`), scale = () => p.evaluate(() => document.querySelector('.h-world').style.transform + document.querySelector('.h-cube').style.transform + document.querySelector('.house').style.cssText);
  try {
    await T.enter(p); await go(p, 'kitchen'); const was = await scale(); await b('closer').click(); await p.waitForTimeout(900); assert.notEqual(await scale(), was); await b('straighten').click(); for (let k = 0; k < 40 && await scale() !== was; k++) await p.waitForTimeout(250); assert.equal(await scale(), was);
    await b('keys').click(); await p.locator('.rm-keyring').waitFor(); await p.locator('.rm-key.here').click();
    await b('more').click(); assert.equal(await b('more').getAttribute('aria-expanded'), 'true'); await p.locator('.pbar-s').getByRole('button', { name: 'Settings' }).click(); assert.equal(await p.locator('.h-gearpanel').isVisible(), true); await p.locator('.hg-done').click();
    for (const r of ['hall', 'land']) { await b('out').click(); await p.waitForFunction((r) => window.PeculiariumRooms.current() === r && !document.querySelector('.rm-fade'), r); await p.waitForTimeout(700); } await b('out').click(); await p.waitForFunction(() => !window.PeculiariumRooms.current()); await p.waitForTimeout(700); await b('out').click(); await p.waitForFunction(() => !document.body.classList.contains('in-house')); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('on a 3D page Out leads into the house, Keys finds the ring, and More holds what is that room’s own', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try {
    await p.goto('/lab/petunia-3d.html', { waitUntil: 'domcontentloaded' }); await p.locator('.pbar [data-b="more"]').click(); assert.deepEqual(await p.locator('.pbar-s button').allInnerTexts(), ['Her face', 'All of her', 'Numbers']);
    await p.locator('.pbar [data-b="keys"]').click(); await p.locator('.rm-keyring').waitFor({ timeout: 25000 });
    await p.goto('/lab/copps-hill.html', { waitUntil: 'domcontentloaded' }); await p.locator('.pbar [data-b="out"]').click(); await p.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'gatel', null, { timeout: 25000 });
  } finally { await v.close(); }
});
test('a visitor’s Keys open their own notebook at the keys, and never Marie’s ring', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-housekey': '1', 'pec-house-turned': '1', 'pec-games': { signed: true } }), p = v.page;
  try { await T.enter(p); await p.locator('.pbar [data-b="keys"]').click(); await p.locator('.nb-hollow').waitFor(); assert.equal(await p.locator('.rm-keyring').count(), 0); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});

test('Out leads to the room next door, never to the study from everywhere, and always ends at the study', () => {
  const fs = require('fs'), path = require('path'), { ROOT } = require('./lib/server'), src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8'), get = (n) => new Function('return ' + src.match(new RegExp('var ' + n + ' = (\\{[\\s\\S]*?\\});\\n'))[1])();
  const TO = get('OUTTO'), SAY = get('OUTSAY'), NAMES = get('NAMES'), H = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/house3d/house.json'), 'utf8')).rooms;
  for (const r of Object.keys(NAMES)) { let at = r, n = 0; while (at !== 'land') { assert.ok(TO[at], at + ' has a way out'); assert.ok(SAY[TO[at]], TO[at]); at = TO[at]; assert.ok(++n < 9, r + ' goes round in a ring'); } }
  for (const [k, r] of Object.entries(H)) { const d = r.doors[r.out], to = d.to || d.page, D3 = (n) => n === 'parlor' ? 'seance' : n; assert.equal(to, k === 'parlor' ? 'hall' : k === 'land' ? 'study' : D3(TO[k === 'seance' ? 'parlor' : k]), k); }   // the picture house calls the séance parlor "parlor"
});
test('Out in the 3D rooms walks you next door', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-old-rooms': '', 'pec-housekey': '1', 'pec-house-turned': '1' }), p = v.page, ready = (r) => p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), r, { timeout: 90000 });
  try { await p.goto('/lab/house.html?room=map'); await ready('map'); for (const r of ['hall', 'land']) { await p.locator('.pbar [data-b="out"]').click(); await ready(r); } await p.locator('.pbar [data-b="out"]').click(); await p.waitForURL(/index\.html\?room=study/, { timeout: 40000 }); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});
test('Marie’s keys open in place in a 3D room, and a key walks her there; stepping out of the study is the landing, with no door in the way', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({}, HERS, { 'pec-old-rooms': '', 'pec-member': { id: 1, token: 'x' }, 'pec-member-info': { id: 1, name: 'Marie', painted: true } })), p = v.page, ready = (r) => p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), r, { timeout: 90000 });
  try {
    await T.enter(p); await p.locator('.pbar [data-b="keys"]').click(); await p.locator('.rm-keyring').waitFor({ timeout: 3000 }); await p.locator('.rm-frame .rm-x').click();
    await p.locator('.h-door').evaluate((b) => b.click()); await p.waitForTimeout(200); assert.equal(await p.locator('.soc-landing').count(), 0, 'nobody’s name on a door'); await ready('land');
    const was = p.url(); await p.locator('.pbar [data-b="keys"]').click(); const ring = p.locator('.pb-card .ring button'); assert.ok(await ring.count() > 30); assert.equal(await p.locator('.pb-card .ring button.here').textContent(), 'The landing'); assert.equal(p.url(), was, 'no new page');
    assert.ok(await p.evaluate(() => { const d = document.querySelector('.pb-card > div'); return d.scrollWidth <= d.clientWidth + 1; })); await p.screenshot({ path: process.env.SHOT || '/tmp/ring.png' });
    await ring.filter({ hasText: 'The music room' }).click(); await ready('music'); await p.locator('.pbar [data-b="keys"]').click(); await ring.filter({ hasText: 'The pantry' }).click(); await ready('pantry'); await p.locator('.pbar [data-b="keys"]').click(); await ring.filter({ hasText: 'The glasshouse' }).click(); await ready('glass'); await p.locator('.pbar [data-b="keys"]').click(); await ring.filter({ hasText: 'The roof' }).click(); await p.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'roof', null, { timeout: 40000 });
    assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});

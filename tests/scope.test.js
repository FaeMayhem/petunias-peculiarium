/* The brass microscope on the study desk (assets/scope.js): when it is there, what it will take, and what it shows. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house; before(async () => { house = await T.open(); }); after(() => house.close());
const turn = (p, n) => p.locator('.sp-wheel input').evaluate((e, v) => { e.value = v; e.dispatchEvent(new Event('input')); }, n);
const sharp = (p) => p.locator('.sp-eye').getAttribute('data-sharp');

test('there is no microscope before Episode 9', async () => {
  const v = await T.visitor(house, 'phone');
  try { await v.page.goto('/index.html?scene-day=2027-01-02'); await v.page.locator('.study .st-radio').waitFor(); assert.equal(await v.page.locator('.st-scope').count(), 0); } finally { await v.close(); }
});
for (const size of Object.keys(T.SIZES)) {
  test(`before the slide is found its place is empty; both other slides come sharp on the wheel (${size})`, async () => {
    const v = await T.visitor(house, size), p = v.page;
    try {
      await p.goto('/index.html?scene-day=2027-01-03'); await p.locator('.st-scope').click(); await p.locator('.scope-wrap').waitFor();
      assert.equal(await p.locator('.sp-slip[data-s]').count(), 2); await p.locator('.sp-slip.gone').click(); assert.match(await p.locator('.sp-say').innerText(), /third that belongs here/);
      assert.equal(await sharp(p), '0'); await turn(p, 620); assert.equal(await sharp(p), '1'); assert.match(await p.locator('.sp-say').innerText(), /count the marks. About five/);
      await p.locator('.sp-slip[data-s=horse]').click(); assert.equal(await sharp(p), '0', 'every slide wants the wheel again'); await turn(p, 440); assert.match(await p.locator('.sp-say').innerText(), /Duke/);
      const r = await p.evaluate(() => { const e = document.querySelector('.scope-wrap'), b = document.querySelector('.sp-shut').getBoundingClientRect(); return { wide: e.scrollWidth <= innerWidth, seen: b.bottom <= innerHeight }; });
      assert.ok(r.wide, 'nothing runs off the side'); assert.ok(r.seen, 'the way out is on the screen');
      await p.keyboard.press('Escape'); assert.equal(await p.locator('.scope-wrap').count(), 0); assert.ok(await p.evaluate(() => document.activeElement.classList.contains('st-scope')), 'back where you were');
      assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
    } finally { await v.close(); }
  });
}
test('the slide goes from the drawer to the microscope, and from then on it lives in the tray', async () => {
  const v = await T.visitor(house, 'phone'), p = v.page;
  try {
    await p.goto('/index.html?scene-day=2027-01-03'); await p.locator('.st-wktag').click(); await p.locator('.soc-item.wk-in').click(); await p.locator('.sc-scope').click();
    await p.locator('.scope-wrap').waitFor(); assert.equal(await p.locator('.specimen-card-wrap').count(), 0); assert.equal(await p.locator('.sp-slip[aria-pressed=true]').getAttribute('data-s'), 'alley');
    await turn(p, 550); assert.match(await p.locator('.sp-say').innerText(), /Bigger than the horse’s and smaller than the man’s[\s\S]*1\/3200/); await p.locator('.sp-shut').click();
    await p.reload(); await p.locator('.st-scope').click(); assert.equal(await p.locator('.sp-slip.gone').count(), 0); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the glass slides about under a finger, and no further than its edge; the scale stays still', async () => {
  const v = await T.visitor(house, 'desktop'), p = v.page;
  try {
    await p.goto('/index.html?scene-day=2027-01-03'); await p.locator('.st-scope').click(); const at = () => p.locator('.sp-blood').evaluate((e) => e.style.transform), a = await at();
    const b = await p.locator('.sp-eye').boundingBox(), x = b.x + b.width / 2, y = b.y + b.height / 2; await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + 60, y + 30); const moved = await at(); assert.notEqual(moved, a);
    await p.mouse.move(x + 5000, y); const edge = await at(); await p.mouse.move(x + 9000, y); assert.equal(await at(), edge); await p.mouse.up(); assert.equal(await p.locator('.sp-rule').evaluate((e) => e.style.transform), '');
  } finally { await v.close(); }
});
test('it works in the walk-in study too', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-housekey': '1' }), p = v.page;
  try {
    await T.enter(p, '/index.html?scene-day=2027-01-03'); await p.evaluate(() => document.querySelector('.st-scope').click()); await p.locator('.scope-wrap').waitFor();
    assert.ok(await p.evaluate(() => { const r = document.querySelector('.sp-shut').getBoundingClientRect(); return !!document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2).closest('.scope-wrap'); }), 'nothing of the house lies over it'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

/* The shared keep (assets/keep.js) by itself: finds, rank and settings, starting from what visitors' browsers already hold. */
'use strict';
const { test } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path'), vm = require('vm');
const SRC = fs.readFileSync(path.join(__dirname, '..', 'assets', 'keep.js'), 'utf8');
const TEN = ['cabinet-key', 'splinter', 'notebook', 'spiders', 'lantern', 'orange-oil', 'teeth', 'broom', 'dime', 'spectacles'];

// a pretend browser: `store` is what is already saved; two keeps given the same store are two open tabs
function drawer(start) {
  const m = new Map(Object.entries(start || {}).map(([k, v]) => [k, typeof v === 'string' ? v : JSON.stringify(v)]));
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => { m.set(k, String(v)); }, removeItem: (k) => { m.delete(k); }, dump: () => Object.fromEntries(m), json: (k) => JSON.parse(m.get(k)) };
}
function keep(store, opts) {
  const window = {}; if (!opts || opts.list !== false) window.PeculiariumCurios = { specimens: TEN.map((id) => ({ id })) };
  vm.runInNewContext(SRC, { window, localStorage: store });
  return window.PeculiariumKeep;
}
const plain = (o) => JSON.parse(JSON.stringify(o));

test('everything a returning visitor already has is read, and only looking changes nothing', () => {
  const old = { 'pec-specimens': { splinter: 1765000000000, dime: 1765100000000, teeth: 1 }, 'pec-weekly': { salts: 1767500000000 }, 'pec-organs': { heart: 5 },
    'pec-games': { signed: true, '': true, house: false, works: true }, 'pec-access': { big: true, calm: false }, 'pec-clock-off': '1', 'pec-air': '0.3', 'pec-kitchen': { range: 1 } };
  const s = drawer(old), before = s.dump(), K = keep(s);
  assert.equal(K.finds.count('specimens'), 3); assert.ok(K.finds.has('weekly', 'salts')); assert.ok(K.finds.has('organs', 'heart')); assert.equal(K.finds.has('specimens', 'broom'), false);
  assert.deepEqual(plain(K.rank()), { level: 1, name: 'Apprentice', n: 3, total: 10, next: 'Anatomist', more: 3 });
  assert.equal(K.settings.get('big'), true); assert.equal(K.settings.get('calm'), false); assert.equal(K.settings.get('contrast'), null);
  assert.equal(K.settings.get('clock'), false); assert.equal(K.settings.get('air'), 0.3); assert.equal(K.settings.get('works'), true); assert.equal(K.settings.get('house'), false);
  assert.deepEqual(s.dump(), before);
});
test('a new visitor starts with nothing, and nothing is written for them', () => {
  const s = drawer(), K = keep(s);
  assert.equal(K.finds.count('specimens'), 0); assert.equal(K.rank().name, 'Visitor'); assert.equal(K.settings.get('air'), null); assert.equal(K.settings.get('clock'), null);
  assert.deepEqual(s.dump(), {});
});
test('a find is added once and keeps the day it was first found', () => {
  const s = drawer({ 'pec-specimens': { splinter: 111 } }), K = keep(s);
  assert.equal(K.finds.add('specimens', 'splinter', 999), false); assert.equal(K.finds.add('specimens', 'dime', 222), true);
  assert.deepEqual(s.json('pec-specimens'), { splinter: 111, dime: 222 });
});
test('two open tabs cannot lose each other’s finds or settings', () => {
  const s = drawer(), a = keep(s), b = keep(s);
  a.finds.add('specimens', 'splinter'); b.finds.add('specimens', 'lantern'); a.settings.set('calm', true); b.settings.set('big', true);
  assert.deepEqual(Object.keys(s.json('pec-specimens')).sort(), ['lantern', 'splinter']);
  assert.deepEqual(s.json('pec-access'), { calm: true, big: true });
});
test('jars brought by a calling card are added, never taken away', () => {
  const s = drawer({ 'pec-specimens': { splinter: 111 } }), K = keep(s);
  assert.deepEqual(plain(K.finds.merge('specimens', { splinter: 5, teeth: 1, broom: 0 })), ['teeth']);
  assert.deepEqual(s.json('pec-specimens'), { splinter: 111, teeth: 1 });
  assert.deepEqual(plain(K.finds.merge('specimens', null)), []);
});
test('rank changes at three, six and the whole collection, which also earns the wax seal', () => {
  const s = drawer(), K = keep(s), names = [];
  TEN.forEach((id) => { K.finds.add('specimens', id); names.push(K.rank().name); });
  assert.deepEqual(names, ['Visitor', 'Visitor', 'Apprentice', 'Apprentice', 'Apprentice', 'Anatomist', 'Anatomist', 'Anatomist', 'Anatomist', 'Curator']);
  assert.equal(s.getItem('pec-collector'), '1'); assert.equal(s.getItem('pec-earned'), '1'); assert.equal(K.rank().next, null);
});
test('something saved that is not on the list is kept but does not count toward rank', () => {
  const s = drawer({ 'pec-specimens': { splinter: 1, dime: 1, 'old-thing': 1 } }), K = keep(s);
  assert.equal(K.rank().n, 2); K.finds.add('specimens', 'teeth'); assert.ok(s.json('pec-specimens')['old-thing']);
});
test('a damaged save is set aside, not written over and lost', () => {
  const s = drawer({ 'pec-specimens': '{"splinter":17' }), K = keep(s);
  assert.equal(K.finds.count('specimens'), 0); K.finds.add('specimens', 'dime', 5);
  assert.equal(s.getItem('pec-rescue-specimens'), '{"splinter":17'); assert.deepEqual(s.json('pec-specimens'), { dime: 5 });
});
test('settings are written the way the rest of the site reads them', () => {
  const s = drawer({ 'pec-games': { signed: true, house: false, works: false, later: true } }), K = keep(s), heard = [];
  const stop = K.on((w) => heard.push(w));
  K.settings.set('clock', false); K.settings.set('air', 7); K.settings.set('works', true); stop(); K.settings.set('clock', true);
  assert.equal(s.getItem('pec-clock-off'), '0'); assert.equal(s.getItem('pec-air'), '1'); assert.deepEqual(s.json('pec-games'), { signed: true, house: false, works: true });
  assert.deepEqual(plain(heard), [{ setting: 'clock', value: false }, { setting: 'air', value: 1 }, { setting: 'works', value: true }]);
});
test('with storage switched off, finds still last until the page closes', () => {
  const no = () => { throw new Error('blocked'); }, K = keep({ getItem: no, setItem: no, removeItem: no });
  assert.equal(K.finds.add('specimens', 'dime'), true); assert.equal(K.finds.count('specimens'), 1); K.settings.set('calm', true); assert.equal(K.settings.get('calm'), true);
});
test('a misspelt kind or setting is refused instead of quietly saved somewhere new', () => {
  const K = keep(drawer()); assert.throws(() => K.finds.add('specimen', 'dime')); assert.throws(() => K.settings.set('colour', 1));
});

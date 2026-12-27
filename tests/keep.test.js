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
// opts.now is what the clock says, e.g. '2027-01-10T12:00:00Z'
function keep(store, opts) {
  const window = {}, at = opts && opts.now ? Date.parse(opts.now) : null, RealDate = Date;
  const Clock = at === null ? RealDate : class extends RealDate { constructor(...a) { super(...(a.length ? a : [at])); } static now() { return at; } }; if (!opts || opts.list !== false) window.PeculiariumCurios = { specimens: TEN.map((id) => ({ id })) };
  vm.runInNewContext(SRC, { window, localStorage: store, Date: Clock });
  return window.PeculiariumKeep;
}
const plain = (o) => JSON.parse(JSON.stringify(o));

test('everything a returning visitor already has is read, and only looking changes nothing', () => {
  const old = { 'pec-specimens': { splinter: 1765000000000, dime: 1765100000000, teeth: 1 }, 'pec-weekly': { salts: 1767500000000 }, 'pec-organs': { heart: 5 },
    'pec-games': { signed: true, '': true, house: false, works: true }, 'pec-access': { big: true, calm: false }, 'pec-clock-off': '1', 'pec-air': '0.3', 'pec-kitchen': { range: 1 } };
  const s = drawer(old), before = s.dump(), K = keep(s);
  assert.equal(K.finds.count('specimens'), 3); assert.ok(K.finds.has('weekly', 'salts')); assert.ok(K.finds.has('organs', 'heart')); assert.equal(K.finds.has('specimens', 'broom'), false);
  assert.deepEqual(plain(K.collector()), { level: 1, n: 3, total: 10 });
  assert.equal(K.rank().marks, 5, 'three jars, one episode find, one organ');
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
test('a teacup’s gilding changes at three, six and the whole collection, which also earns the wax seal', () => {
  const s = drawer(), K = keep(s), names = [];
  TEN.forEach((id) => { K.finds.add('specimens', id); names.push(K.collector().level); });
  assert.deepEqual(names, [0, 0, 1, 1, 1, 2, 2, 2, 2, 3]);
  assert.equal(s.getItem('pec-collector'), '1'); assert.equal(s.getItem('pec-earned'), '1');
});
test('something saved that is not on the list is kept but does not count', () => {
  const s = drawer({ 'pec-specimens': { splinter: 1, dime: 1, 'old-thing': 1 } }), K = keep(s);
  assert.equal(K.collector().n, 2); assert.equal(K.rank().marks, 2); K.finds.add('specimens', 'teeth'); assert.ok(s.json('pec-specimens')['old-thing']);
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

/* ---------- the one rank ---------- */
const long = (n) => Object.fromEntries(TEN.slice(0, n).map((id) => [id, 1])), on = (day) => Date.parse(day + 'T17:00:00Z');
const weekly = (from, n) => Object.fromEntries(Array.from({ length: n }, (_, i) => ['ep' + i, on(from) + i * 7 * 864e5]));
test('the ranks are the ones Marie confirmed, in her order', () => { assert.deepEqual(plain(keep(drawer()).ladder()).map((r) => r.name + ' ' + r.marks), ['Visitor 0', 'Dresser 3', 'House Pupil 6', 'Resurrectionist 11', 'Demonstrator of Anatomy 16', 'Mad Scientist 22']); });
test('the ladder has one top, goes up, and every rung has its own name', () => {
  const L = plain(keep(drawer()).ladder()); assert.equal(L[0].marks, 0); assert.equal(new Set(L.map((r) => r.name)).size, L.length);
  for (let i = 1; i < L.length; i++) assert.ok(L[i].marks > L[i - 1].marks);
  assert.equal(L[L.length - 1].from, '2027-04-11', 'the season ends on 11 April');
});
test('each rung is reached at its own number of marks, and the ledger can say what is left', () => {
  const L = plain(keep(drawer()).ladder()), late = { now: '2027-12-01T17:00:00Z' };
  L.forEach((r, i) => {
    if (!r.marks) return;
    const many = (n) => drawer({ 'pec-weekly': Object.fromEntries(Array.from({ length: n }, (_, k) => ['w' + k, 1])) });
    const just = keep(many(r.marks), late).rank(), short = keep(many(r.marks - 1), late).rank();
    assert.equal(just.name, r.name); assert.equal(short.name, L[i - 1].name); assert.equal(short.next, r.name); assert.equal(short.more, 1);
  });
});
test('a listener who finds each episode’s thing and explores a little is a Mad Scientist on the day of the finale, not before', () => {
  const had = { 'pec-specimens': long(7), 'pec-weekly': weekly('2027-01-03', 15) }, upTo = (now) => ({ ...had, 'pec-weekly': Object.fromEntries(Object.entries(had['pec-weekly']).filter((e) => e[1] <= Date.parse(now))) });
  const at = (now) => keep(drawer(upTo(now)), { now }).rank();
  assert.equal(at('2027-02-14T18:00:00Z').level < 5, true, '14 February is not the end'); assert.equal(at('2027-04-04T18:00:00Z').name, 'Demonstrator of Anatomy'); assert.equal(at('2027-04-11T18:00:00Z').name, 'Mad Scientist');
});
test('someone who plays everything waits for the finale too, and is told so', () => {
  const s = () => drawer({ 'pec-specimens': long(10), 'pec-weekly': weekly('2027-01-03', 11), 'pec-organs': weekly('2027-01-03', 11) });
  const before = keep(s(), { now: '2027-04-10T20:00:00Z' }).rank(), after = keep(s(), { now: '2027-04-11T05:00:00Z' }).rank();
  assert.equal(before.name, 'Demonstrator of Anatomy'); assert.equal(before.more, 0); assert.equal(before.opens, '2027-04-11'); assert.equal(after.name, 'Mad Scientist'); assert.equal(after.next, null);
});
test('each game adds only so many marks a week; the rest wait and go in by themselves', () => {
  const s = drawer({ 'pec-specimens': Object.fromEntries(TEN.map((id) => [id, on('2027-01-05')])) }), marks = (day) => plain(keep(s, { now: day + 'T17:00:00Z' }).rank());
  assert.deepEqual(['2027-01-05', '2027-01-09', '2027-01-10', '2027-01-17', '2027-01-24', '2027-06-01'].map((d) => [marks(d).marks, marks(d).waiting]), [[3, 7], [3, 7], [6, 4], [9, 1], [10, 0], [10, 0]]);
});
test('one game’s limit does not hold back another', () => {
  const d = on('2027-01-05'), r = keep(drawer({ 'pec-specimens': { splinter: d, dime: d, teeth: d, broom: d }, 'pec-weekly': { salts: d }, 'pec-organs': { heart: d, liver: d } }), { now: '2027-01-05T18:00:00Z' }).rank();
  assert.deepEqual(plain(r.games.map((g) => [g.id, g.marks, g.waiting])), [['jars', 3, 1], ['episodes', 1, 0], ['works', 1, 1]]); assert.equal(r.marks, 5);
});
test('rank never goes down: not by staying away, not by leaving a game, not by finding more', () => {
  const s = drawer({ 'pec-specimens': { splinter: on('2026-12-20'), dime: on('2027-01-05') }, 'pec-organs': { heart: on('2026-12-22') }, 'pec-games': { signed: true, works: true, house: true } });
  let last = 0; for (let day = Date.parse('2027-01-06T17:00:00Z'); day < Date.parse('2029-01-01'); day += 9 * 864e5) { const m = keep(s, { now: new Date(day).toISOString() }).rank().marks; assert.ok(m >= last); last = m; }
  const K = keep(s, { now: '2029-01-01T17:00:00Z' }), had = K.rank().marks; K.settings.set('works', false); K.settings.set('house', false); assert.equal(K.rank().marks, had);
  TEN.forEach((id) => { const was = K.rank().marks; K.finds.add('specimens', id); assert.ok(K.rank().marks >= was); });
});
test('jars from a calling card, and finds with no date, count at once; a clock set wrong loses nothing', () => {
  const s = drawer(), K = keep(s, { now: '2027-01-05T17:00:00Z' });
  assert.equal(K.finds.fromCard({ splinter: 1, dime: 1, teeth: 1, broom: 1, lantern: 0, 'not-ours': 1 }).length, 4); assert.equal(K.rank().marks, 4); assert.deepEqual(Object.keys(s.json('pec-specimens')).sort(), ['broom', 'dime', 'splinter', 'teeth']);
  assert.equal(keep(drawer({ 'pec-specimens': { splinter: on('2031-01-01') } }), { now: '2027-01-05T17:00:00Z' }).rank().marks, 1);
});
test('visiting specimens count toward the Jar Hunt, in the month they came', () => {
  const r = keep(drawer({ 'pec-visitors': { '2026-12': 'A silver dime', '2027-01': 'A frozen mitten' } }), { now: '2027-01-05T17:00:00Z' }).rank(); assert.equal(r.marks, 2); assert.equal(r.games[0].found, 2);
});
test('looking at the rank writes nothing', () => { const s = drawer({ 'pec-specimens': long(4) }), b = s.dump(); const K = keep(s); K.rank(); K.collector(); K.ladder(); assert.deepEqual(s.dump(), b); });

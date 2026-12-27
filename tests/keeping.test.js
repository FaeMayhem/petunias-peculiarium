/* Keeping House, phase 2: Petunia and Atticus go about the house by their needs, on Boston time, in Marie's view only. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path'), vm = require('vm');
const T = require('./lib/house'), { ROOT } = require('./lib/server');
const window = {}; vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'assets/keeping.js'), 'utf8'), { window });
const K = window.PeculiariumKeeping, plain = (o) => JSON.parse(JSON.stringify(o));
const DAYS = Array.from({ length: 40 }, (_, i) => new Date(Date.parse('2026-12-28') + i * 3 * 864e5).toISOString().slice(0, 10));
const at = (day, minute) => K.at({ day, minute }), hour = (h, m) => ((h + 20) % 24) * 60 + (m || 0);   // minutes after four in the morning
const every = (step, fn) => DAYS.forEach((d) => { for (let m = 0; m < 1440; m += step) fn(at(d, m), d, m); });

test('Boston’s clock decides, in winter and in summer, and the night belongs to the day before', () => {
  assert.deepEqual(plain(K.boston(new Date('2027-01-10T01:30:00Z'))), { day: '2027-01-09', minute: hour(20, 30) });
  assert.deepEqual(plain(K.boston(new Date('2027-07-10T07:59:00Z'))), { day: '2027-07-09', minute: 1439 });
  assert.deepEqual(plain(K.boston(new Date('2027-07-10T08:00:00Z'))), { day: '2027-07-10', minute: 0 });
  assert.equal(at('2027-01-09', hour(20, 30)).clock, '8:30 p.m.'); assert.equal(at('2027-01-09', hour(0, 5)).clock, '12:05 a.m.');
});
test('the same minute always gives the same answer, however long nobody looked', () => { for (const d of DAYS.slice(0, 5)) assert.deepEqual(plain(at(d, 900)), plain(at(d, 900))); });
test('every thing they use is really in that room, and every door they use is a real one', () => {
  const cards = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/catalogue.json'), 'utf8')).cards, by = Object.fromEntries(cards.map((c) => [c.id, c]));
  K.things.filter((t) => t.thing).forEach((t) => assert.ok(by['room-' + t.room].things.some((id) => by[id].title.startsWith(t.thing)), t.id + ': nothing called “' + t.thing + '” in ' + t.room));
  K.things.filter((t) => !t.thing).forEach((t) => assert.ok(['desk', 'petunia'].includes(t.id), t.id));   // the study isn't in the catalogue's rooms
  K.doors.filter((d) => d[0] !== 'study').forEach(([a, b]) => assert.ok(by['room-' + a].ways.includes(b) || by['room-' + b].ways.includes(a), a + ' to ' + b));
});
test('every need can be met by something, and nothing offers a need nobody has', () => {
  for (const who of ['petunia', 'atticus']) {
    const met = new Set(); K.things.forEach((t) => t[who] && Object.keys(t[who].gives).forEach((n) => { assert.ok(n in K.needs[who], n); met.add(n); }));
    Object.keys(K.needs[who]).forEach((n) => assert.ok(met.has(n) || n === 'company', who + ' has nothing for ' + n));
  }
});
test('they walk: never more than one door a minute, through doors that exist', () => {
  const next = (a, b) => a === b || K.doors.some((d) => (d[0] === a && d[1] === b) || (d[1] === a && d[0] === b));
  for (const d of DAYS.slice(0, 4)) { let was = at(d, 0); for (let m = 1; m < 1440; m++) { const now = at(d, m); for (const w of ['petunia', 'atticus']) assert.ok(next(was[w].room, now[w].room), `${d} ${now.clock}: ${w} went from ${was[w].room} to ${now[w].room}`); was = now; } }
});
test('they go to what answers their lowest need', () => {
  let checked = 0;
  for (const d of DAYS.slice(0, 6)) { let was = at(d, 0); for (let m = 1; m < 1440; m++) { const now = at(d, m);
    if (!was.petunia.to && now.petunia.to && now.petunia.to !== 'private') {   // she has just made up her mind
      const n = now.petunia.lowest; assert.ok(K.things.some((t) => t.room === now.petunia.to && t.petunia && t.petunia.gives[n]), `${d} ${now.clock}: she wants ${n} and goes to ${now.petunia.to}`); checked++;
    } was = now; } }
  assert.ok(checked > 40, 'only ' + checked);
});
test('using a thing raises the need it is for, and nobody ever runs out', () => {
  every(20, (s) => ['petunia', 'atticus'].forEach((w) => Object.values(s[w].needs).forEach((v) => assert.ok(v >= 0 && v <= 100))));
  const d = DAYS[0]; let m = 0; while (at(d, m).petunia.use !== 'shelves') m++; assert.ok(at(d, m + 10).petunia.needs.curiosity > at(d, m).petunia.needs.curiosity);
});
test('Atticus lives underground: his day begins and ends there, he comes over most days, and mostly after dark', () => {
  let came = 0, dark = 0, light = 0;
  DAYS.forEach((d) => { assert.equal(at(d, 0).atticus.room, 'tunnels'); assert.equal(at(d, 1439).atticus.room, 'tunnels'); let any = false;
    for (let m = 0; m < 1440; m += 15) { const s = at(d, m); if (s.atticus.over) { any = true; const h = (m / 60 + 4) % 24; if (h >= 17 || h < 4) dark++; else light++; } } if (any) came++; });
  assert.ok(came >= DAYS.length * .6 && came < DAYS.length, came + ' days of ' + DAYS.length); assert.ok(dark > light);
});
test('Petunia lives in the house: she never goes to the tunnels, and ends the night in her rooms', () => { every(15, (s) => assert.notEqual(s.petunia.room, 'tunnels')); DAYS.forEach((d) => { assert.equal(at(d, 1439).petunia.room, 'private'); assert.equal(at(d, 0).petunia.room, 'private'); }); });
test('nobody shares the bathroom, and he never goes into her rooms', () => every(5, (s, d) => { assert.notEqual(s.atticus.room, 'private'); assert.ok(!(s.petunia.room === 'bath' && s.atticus.room === 'bath'), d + ' ' + s.clock); }));
test('company comes from Petunia being in the same room', () => {
  let met = 0; every(10, (s) => { if (s.atticus.use === 'petunia' && s.atticus.room === s.petunia.room) met++; }); assert.ok(met > 100, 'they meet: ' + met);
});
test('the notes keep to what is true of them: she isn’t a ghost, he comes over and never comes home, and there are no numbers', () => {
  const seen = new Set(); every(10, (s) => { seen.add(s.petunia.note); seen.add(s.atticus.note); });
  seen.forEach((n) => { assert.doesNotMatch(n, /ghost|spirit|haunt|coming home|comes home|housemate|\d|undefined|—|in the (roof|landing)/i, n); assert.match(n, /^(Petunia is|Atticus (is|has come over))/); });
  assert.ok([...seen].some((n) => /has come over/.test(n)));
});

let house; before(async () => { house = await T.open(); }); after(() => house.close());
const HERS = { 'pec-curator': '1', 'pec-games': { signed: true, house: true, works: false }, 'pec-house-turned': '1' }, EVENING = new Date('2026-12-29T00:05:00Z');
for (const size of Object.keys(T.SIZES)) {
  test(`backstage says who is where, on the house plan and in words, and can look at another time (${size})`, async () => {
    const v = await T.visitor(house, size, HERS), p = v.page;
    try {
      await p.clock.setFixedTime(EVENING); await p.goto('/backstage-7q2x.html'); await p.locator('#keeping-house .kh-say p').first().waitFor();
      const want = K.at(EVENING), said = async () => p.locator('#keeping-house .kh-say p').allInnerTexts();
      assert.deepEqual(await said(), [want.petunia.note, want.atticus.note]); assert.deepEqual(await p.locator('.house-map .hm-who text').allTextContents(), ['Petunia', 'Atticus']);
      await p.locator('#keeping-house input').fill('0'); assert.match((await said())[1], /own place, underground/); assert.equal(await p.locator('#keeping-house output').innerText(), '4:00 a.m.');
      await p.locator('#keeping-house .kh-now').click(); assert.deepEqual(await said(), [want.petunia.note, want.atticus.note]);
      assert.ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'wider than the screen'); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
  test(`in the house the note is there for Marie, clear of “Step out”, and goes when Keeping House is off (${size})`, async () => {
    const v = await T.visitor(house, size, HERS), p = v.page;
    try {
      await T.enter(p); const n = p.locator('.kh-inhouse'); await n.waitFor(); assert.match(await n.innerText(), /Petunia/); assert.match(await n.innerText(), /Atticus/);
      const a = await n.boundingBox(); for (const other of ['.h-out', '.h-gear']) { const b = await p.locator(other).first().boundingBox(); assert.ok(a.y >= b.y + b.height || a.x >= b.x + b.width || a.x + a.width <= b.x || a.y + a.height <= b.y, 'on top of ' + other); }
      await p.evaluate(() => { window.PeculiariumKeep.settings.set('house', false); document.dispatchEvent(new CustomEvent('pec-games')); }); await n.waitFor({ state: 'detached' }); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
}
test('a visitor who has joined Keeping House sees nothing of it yet, and never downloads it', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-games': { signed: true, house: true, works: false }, 'pec-member-backstage': '1' }), p = v.page, asked = []; p.on('request', (r) => asked.push(r.url()));
  try {
    await T.enter(p); await p.waitForTimeout(2500); assert.equal(await p.locator('.kh-inhouse').count(), 0); await p.goto('/backstage-7q2x.html'); await p.waitForTimeout(900);
    assert.equal(await p.locator('#keeping-house').isVisible(), false); assert.equal(asked.filter((u) => /keeping\.js/.test(u)).length, 0); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('watching the neighbours saves nothing', async () => {
  const v = await T.visitor(house, 'desktop', HERS), p = v.page;
  try { await p.goto('/backstage-7q2x.html'); await p.locator('#keeping-house .kh-say p').first().waitFor(); await p.locator('#keeping-house input').fill('700');
    assert.deepEqual(await p.evaluate(() => Object.keys(localStorage).filter((k) => /keeping|neighbour/i.test(k))), []); assert.deepEqual(await T.saved(p, 'pec-games'), HERS['pec-games']); } finally { await v.close(); }
});

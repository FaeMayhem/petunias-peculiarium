/* Keeping House, phase 2: Petunia and Atticus go about the house by their needs, on Boston time, in Marie's view only. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path'), vm = require('vm');
const T = require('./lib/house'), { ROOT } = require('./lib/server');
const window = {}; vm.runInNewContext(fs.readFileSync(path.join(ROOT, 'assets/keeping.js'), 'utf8'), { window });
const K = window.PeculiariumKeeping, plain = (o) => JSON.parse(JSON.stringify(o));
const DAYS = Array.from({ length: 40 }, (_, i) => new Date(Date.parse('2026-12-28') + i * 3 * 864e5).toISOString().slice(0, 10));
const at = (day, minute) => K.at({ day, minute }), hour = (h, m) => ((h + 20) % 24) * 60 + (m || 0);   // minutes after four in the morning
const inSpell = (d, m) => { const s = K.spellOf(d); return s && m >= s.from && m < s.to; };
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
    if (!was.petunia.to && now.petunia.to && now.petunia.to !== 'private' && !inSpell(d, m) && !inSpell(d, m - 1)) {   // she has just made up her mind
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
test('Petunia lives in the house: she never goes to the tunnels, and ends the night in her rooms', () => { every(15, (s) => assert.notEqual(s.petunia.room, 'tunnels')); DAYS.forEach((d) => { if (!inSpell(d, 1439)) assert.equal(at(d, 1439).petunia.room, 'private'); if (!inSpell(d, 0)) assert.equal(at(d, 0).petunia.room, 'private'); }); });
test('nobody shares the bathroom, and he never goes into her rooms', () => every(5, (s, d) => { assert.notEqual(s.atticus.room, 'private'); assert.ok(!(s.petunia.room === 'bath' && s.atticus.room === 'bath'), d + ' ' + s.clock); }));
test('company comes from Petunia being in the same room', () => {
  let met = 0; every(10, (s) => { if (s.atticus.use === 'petunia' && s.atticus.room === s.petunia.room) met++; }); assert.ok(met > 100, 'they meet: ' + met);
});
test('the notes keep to what is true of them: she isn’t a ghost, he comes over and never comes home, and there are no numbers', () => {
  const seen = new Set(); every(10, (s) => { seen.add(s.petunia.note.replace(/since \d+:\d\d [ap]\.m\./, 'since then')); seen.add(s.atticus.note); });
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
      assert.ok(await p.evaluate(() => Math.max(innerWidth, document.documentElement.scrollWidth) <= screen.width + 1), 'wider than the screen'); assert.deepEqual(v.seen.errors, []);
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
test('a visitor who has joined Keeping House sees the neighbours in the house (opened 27 Dec); the backstage panel stays Marie’s; one who hasn’t joined downloads nothing', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-games': { signed: true, house: true, works: false }, 'pec-member-backstage': '1' }), p = v.page, asked = []; p.on('request', (r) => asked.push(r.url()));
  try {
    await T.enter(p); await p.locator('.kh-inhouse').waitFor(); assert.match(await p.locator('.kh-inhouse').innerText(), /Petunia is|Atticus/); await p.goto('/backstage-7q2x.html'); await p.waitForTimeout(900);
    assert.equal(await p.locator('#keeping-house').isVisible(), false); assert.ok(asked.some((u) => /keeping\.js/.test(u))); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const w = await T.visitor(house, 'phone', { 'pec-games': { signed: true, house: false, works: false } }), q = w.page, got = []; q.on('request', (r) => got.push(r.url()));
  try {
    await T.enter(q); await q.waitForTimeout(2500); assert.equal(await q.locator('.kh-inhouse').count(), 0); assert.equal(got.filter((u) => /keeping\.js/.test(u)).length, 0); assert.deepEqual(w.seen.errors, []);
  } finally { await w.close(); }
});
test('watching the neighbours on an ordinary day saves nothing', async () => {
  const v = await T.visitor(house, 'desktop', HERS), p = v.page;
  try { await p.goto('/backstage-7q2x.html'); await p.locator('#keeping-house .kh-say p').first().waitFor(); await p.locator('#keeping-house input').fill('700');
    assert.deepEqual(await p.evaluate(() => Object.keys(localStorage).filter((k) => /keeping|neighbour/i.test(k))), []); assert.deepEqual(await T.saved(p, 'pec-games'), HERS['pec-games']); } finally { await v.close(); }
});

/* ---------- phase 3, step 1: a question takes hold of her, for days ---------- */
const plus = (d, n) => new Date(Date.parse(d) + n * 864e5).toISOString().slice(0, 10), ALL = Array.from({ length: 210 }, (_, i) => plus('2026-12-28', i));
const BEGIN = ALL.find((d) => K.spellOf(d)), START = K.spellOf(BEGIN), LAST = plus(BEGIN, 5), END = K.spellOf(LAST).to;
test('once a fortnight, for six days: she gets worse by the day and never by the minute', () => {
  const by = {}; ALL.forEach((d) => { const s = K.spellOf(d); if (s) (by[s.begin] = by[s.begin] || []).push([s.n, s.stage]); });
  assert.equal(Object.keys(by).length, 15); Object.values(by).forEach((x) => assert.deepEqual(plain(x), [[0, 0], [1, 0], [2, 1], [3, 1], [4, 2], [5, 2]]));
  for (let n = 1; n < 5; n++) for (const m of [0, 400, 1000, 1439]) { const s = at(plus(BEGIN, n), m); assert.equal(s.spell.stage, [0, 0, 1, 1, 2][n]); assert.equal(s.petunia.room, START.thing.room); assert.equal(s.atticus.over, false); assert.match(s.petunia.note, /since \w+day\./); }
  assert.equal(at(BEGIN, START.start - 5).spell, null); assert.match(at(BEGIN, START.start + 20).petunia.note, /since \d+:\d\d [ap]\.m\. She/);
});
test('on the sixth evening Atticus comes, she goes to the kitchen and then to bed, and the next day is an ordinary one', () => {
  assert.equal(at(LAST, END - 1).spell.stage, 2); const s = at(LAST, END + 12); assert.equal(s.spell, null); assert.equal(s.petunia.room, 'kitchen'); assert.equal(s.atticus.room, 'kitchen');
  assert.equal(at(LAST, END + 100).petunia.room, 'private'); assert.equal(at(LAST, 1439).atticus.room, 'tunnels'); assert.equal(at(plus(LAST, 1), 600).spell, null);
});
test('the words keep the rules, and Vesalius gives up last', () => {
  assert.match(K.cat[1], /supper/); assert.match(K.cat[2], /stopped asking/); [...K.looks, ...K.cat, ...Object.values(K.notes)].forEach((x) => assert.doesNotMatch(x, /ghost|spirit|haunt|come home|\d|—/i, x));
});
const boston = (day, minute) => new Date(Date.parse(day + 'T09:00:00Z') + minute * 6e4);   // winter: four in the morning is nine, Greenwich
const kept = (p) => p.evaluate(() => JSON.parse(localStorage.getItem('pec-keeping') || 'null')), said = (p) => p.locator('#keeping-house .kh-say').innerText();
const reopen = async (p) => { await p.goto('/backstage-7q2x.html'); await p.locator('#keeping-house .kh-say p').first().waitFor(); return said(p); };
for (const [stage, day, look, note] of [[1, 3, /wants his supper/, /she’d eaten/], [2, 4, /stopped asking\./, /speaking tube/]])
  test(`see her at stage ${stage} and come back when it is over: Atticus has left the note for that, and the notebook keeps it`, async () => {
    const v = await T.visitor(house, 'phone', HERS), p = v.page;
    try {
      await p.clock.install({ time: boston(plus(BEGIN, day), 700) }); await T.enter(p); await p.locator('.kh-inhouse').waitFor(); await p.clock.runFor(4000); assert.match(await p.locator('.kh-inhouse').innerText(), look);
      assert.deepEqual((await kept(p)).seen, { begin: BEGIN, stage }); await p.clock.fastForward(36e5); await p.clock.runFor(2000); assert.match(await p.locator('.kh-inhouse').innerText(), look);   // an hour changes nothing
      await p.clock.setFixedTime(boston(plus(LAST, 2), 700)); assert.match(await reopen(p), note); assert.equal((await kept(p)).seen, undefined);
      await p.goto('/ledger.html'); await p.locator('.nb-btn').click(); await p.getByRole('tab', { name: 'Found' }).click(); await p.getByText('A note from Atticus').waitFor(); assert.match(await p.locator('.nb-book').innerText(), note);
      await p.clock.setFixedTime(boston(plus(LAST, 5), 700)); assert.doesNotMatch(await reopen(p), note); assert.ok((await kept(p)).notes); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  });
test('see her only absorbed, or not at all, and nothing is left for you to feel bad about', async () => {
  const v = await T.visitor(house, 'phone', { ...HERS, 'pec-keeping': { seen: { begin: BEGIN, stage: 0 } } }), p = v.page;
  try { await p.clock.setFixedTime(boston(plus(LAST, 1), 600)); assert.doesNotMatch(await reopen(p), /left a note/); assert.deepEqual(await kept(p), {}); } finally { await v.close(); }
});
test('backstage, Marie can start one, skip ahead, and send for Atticus', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try {
    await p.clock.setFixedTime(EVENING); await reopen(p); assert.match(await p.locator('.kh-next').innerText(), /next begins on \w+day/); await p.locator('.kh-take').click(); assert.match(await said(p), /writes round him/);
    await p.locator('.kh-far').selectOption('1'); assert.match(await said(p), /wants his supper/); await p.locator('.kh-far').selectOption('2'); assert.match(await said(p), /stopped asking/);
    await p.locator('.kh-go').click(); assert.match(await said(p), /speaking tube/); assert.doesNotMatch(await said(p), /Vesalius/);
    assert.ok(await p.evaluate(() => Math.max(innerWidth, document.documentElement.scrollWidth) <= screen.width + 1)); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the page about it is in the rule book on Marie’s devices, and nowhere for a visitor', async () => {
  for (const [who, store, want] of [['Marie', HERS, true], ['a visitor', { 'pec-games': HERS['pec-games'] }, true]]) {   // open to everyone since 27 Dec
    const v = await T.visitor(house, 'phone', store), p = v.page;
    try { await p.goto('/ledger.html'); await p.waitForFunction(() => window.PeculiariumGames); const has = await p.evaluate(() => window.PeculiariumGames.pages(window.PeculiariumGames.books.find((b) => b.id === 'house')).some((x) => /takes hold/.test(x[0]))); assert.equal(has, want, who); } finally { await v.close(); }
  }
});

/* ---------- step 2: bringing her back (27 Dec) ---------- */
const inRoom = (p, r) => p.waitForFunction((x) => window.PeculiariumRooms.current() === x && document.querySelectorAll('.h-glayer .h-gwall').length === 4 && !document.querySelector('.rm-fade'), r, { timeout: 20000 });
const go = async (p, r) => { await p.evaluate((x) => window.PeculiariumRooms.go(x), r); await inRoom(p, r); await p.waitForTimeout(500); };
const note = (p) => p.locator('.h-note').innerText();
test('what brings her back changes by the day, is the same for everyone, and the words keep the rules', () => {
  const kinds = new Set(); for (let n = 0; n < 6; n++) { const d = plus(BEGIN, n); assert.equal(K.coaxOf(BEGIN, d), K.coaxOf(BEGIN, d)); kinds.add(K.spellOf(d).coax); }
  assert.ok(kinds.size >= 2, [...kinds].join()); K.questions.forEach((q) => assert.ok(q.page && q.page.length > 40, q.what));
  const words = [].concat(...Object.values(K.coax).map((c) => Object.values(c)), Object.values(K.tube), K.back, ...K.signs, K.questions.map((q) => q.page));
  words.forEach((x) => assert.doesNotMatch(x, /ghost|spirit|haunt|come home|—/i, x)); K.signs.forEach((s) => s.forEach((x) => assert.doesNotMatch(x, /\d/, x)));
});
test('in her room: the wrong sideways thing does nothing, the right one brings her back, and her page is in the notebook', async () => {
  const day = plus(BEGIN, 2), S = K.spellOf(day), room = S.thing.room, right = S.coax, wrong = right === 'potion' ? 'lamp' : 'potion';
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try {
    await p.clock.setFixedTime(boston(day, 700)); await T.enter(p); await go(p, room);
    const sign = (k) => k === 'potion' ? p.locator('.h-glayer button[aria-label^="Her potion bottle"]') : p.locator('.h-glayer button[aria-label*="lamp" i]').first();
    assert.equal(await sign('potion').count(), 1, 'her bottle should be in the room');
    await p.evaluate(() => window.PeculiariumKeeping.coax('nonsense')); assert.equal((await kept(p) || {}).over, undefined);
    assert.match(await p.evaluate((k) => window.PeculiariumKeeping.coax(k), wrong), /goes on$|reach the ink\.$/); assert.equal((await kept(p) || {}).over, undefined, 'the wrong thing should change nothing');
    if (right === 'cat') { await go(p, 'kitchen'); await p.evaluate(() => document.querySelector('.h-glayer button[aria-label^="Vesalius’s dish"]').click()); await p.waitForFunction(() => /by the cuff/.test((document.querySelector('.h-note') || {}).textContent || '')); }
    else { await p.evaluate((k) => document.querySelector(k === 'potion' ? '.h-glayer button[aria-label^="Her potion bottle"]' : '.h-glayer button[aria-label*="lamp" i]').click(), right); await p.waitForFunction(() => /appears to be Wednesday/.test((document.querySelector('.h-note') || {}).textContent || '')); }
    const k = await kept(p); assert.equal(k.over.begin, BEGIN); assert.equal(k.eased, 1); assert.equal(k.seen, undefined); assert.deepEqual(Object.keys(k.pages), [S.q.what]);
    assert.equal(await p.evaluate(() => window.PeculiariumKeeping.coax('lamp')), null, 'it is over');
    if (right !== 'cat') { await go(p, room); assert.equal(await sign('potion').count(), 0, 'the bottle should have gone with her'); }
    await p.goto('/ledger.html'); await p.locator('.nb-btn').click(); await p.getByRole('tab', { name: 'Found' }).click(); await p.getByText('A page of Petunia’s notes').waitFor();
    assert.match(await p.locator('.nb-book').innerText(), new RegExp(S.q.page.slice(0, 20).replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the cat: fed by hand he does nothing today; after midnight he has given up; far gone, he isn’t asking', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try {
    await p.clock.setFixedTime(boston(plus(BEGIN, 1), 700)); await T.enter(p); await go(p, 'kitchen');
    const dish = { click: () => p.evaluate(() => document.querySelector('.h-glayer button[aria-label^="Vesalius’s dish"]').click()) }; await dish.click(); await p.waitForFunction(() => /^Empty\. He knows/.test((document.querySelector('.h-note') || {}).textContent || ''));
    const first = await note(p); await dish.click(); await p.waitForFunction(() => /warm range/.test((document.querySelector('.h-note') || {}).textContent || ''));   // the second tap fills it yourself
    assert.equal((await kept(p)).spoilt, plus(BEGIN, 1)); assert.match(await p.evaluate(() => window.PeculiariumKeeping.dish(false)), /warm range/);
    if (/by the cuff/.test(first)) assert.ok((await kept(p)).over); else assert.equal((await kept(p) || {}).over, undefined);
    await p.clock.setFixedTime(boston(plus(BEGIN, 3), 1300)); assert.match(await p.evaluate(() => window.PeculiariumKeeping.dish(false)), /given up for tonight/);   // 1:40 a.m.
    await p.clock.setFixedTime(boston(plus(BEGIN, 4), 700)); assert.match(await p.evaluate(() => window.PeculiariumKeeping.dish(false)), /Use the tube/);
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the speaking tube: Atticus won’t come for nothing, but comes when she’s fraying, leaves his hat, and then his note', async () => {
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try {
    await p.clock.setFixedTime(boston(plus(BEGIN, 1), 700)); await T.enter(p); await go(p, 'hall');
    const tube = { click: () => p.evaluate(() => document.querySelector('.h-glayer button[aria-label^="A speaking tube"]').click()) }; await tube.click(); await p.waitForFunction(() => /leave her be/.test((document.querySelector('.h-note') || {}).textContent || ''));
    assert.equal((await kept(p) || {}).over, undefined);
    await p.clock.setFixedTime(boston(plus(BEGIN, 3), 700)); await p.locator('.rm-study').click(); await go(p, 'hall'); await p.locator('.kh-inhouse').waitFor(); await p.waitForTimeout(2000);
    await tube.click(); await p.waitForFunction(() => /cellar door/.test((document.querySelector('.h-note') || {}).textContent || ''));
    const k = await kept(p); assert.equal(k.over.begin, BEGIN); assert.equal(k.hat, plus(BEGIN, 3)); assert.equal(k.eased, undefined);
    await p.clock.setFixedTime(boston(plus(BEGIN, 3), 760)); assert.match(await reopen(p), /she’d eaten/); assert.match(await said(p), /hat is on the hall stand/);
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('at her desk in the study, her bottle is on the desk and the study’s lamp can be trimmed; nowhere else', async () => {
  const day = ALL.find((d) => { const s = K.spellOf(d); return s && s.n === 1 && s.thing.room === 'study'; }), S = K.spellOf(day);
  const v = await T.visitor(house, 'phone', HERS), p = v.page;
  try {
    await p.clock.setFixedTime(boston(day, 700)); await p.goto('/'); await p.locator('.study .kh-bottle').waitFor();
    await T.enter(p, false); await p.waitForTimeout(1600); assert.equal(await p.locator('.study .kh-bottle').count(), 1, 'the bottle should still be on the desk inside');
    const r = await p.evaluate((k) => window.PeculiariumKeeping.coax(k), S.coax === 'potion' ? 'lamp' : 'potion'); assert.doesNotMatch(r, /Wednesday/);
    if (S.coax === 'potion') await p.evaluate(() => document.querySelector('.study .kh-bottle').click());
    else if (S.coax === 'lamp') await p.evaluate(() => window.PeculiariumKeeping.coax('lamp'));
    else await p.evaluate(() => window.PeculiariumKeeping.dish(false));
    assert.ok((await kept(p)).over); await p.waitForTimeout(1800); assert.equal(await p.locator('.study .kh-bottle').count(), 0, 'gone with her');
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  const w = await T.visitor(house, 'phone', HERS), q = w.page;   // an ordinary day: no bottle
  try { await q.clock.setFixedTime(boston(plus(BEGIN, 8), 700)); await q.goto('/'); await q.waitForTimeout(1800); assert.equal(await q.locator('.study .kh-bottle').count(), 0); assert.deepEqual(w.seen.errors, []); } finally { await w.close(); }
});

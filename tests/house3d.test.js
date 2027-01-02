/* The one-house page in real 3D (lab/house.html, assets/house3d/): who may come in, what you can tap, walking about, the lamps and what they remember, Petunia's
   hours, through the door and back, and the pictures for a device that can't do 3D. 28 Dec 2026. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), fs = require('fs'), path = require('path');
const T = require('./lib/house'), { ROOT } = require('./lib/server');
let house, her, p; const PAGE = '/lab/house.html?still=1', NIGHT = '&hourt=2026-12-28T21:00&skyt=2026-12-28T21:00', HOUSE = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/house3d/house.json'), 'utf8'));
const ready = (pg, room) => pg.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), room, { timeout: 180000 });
const open = async (room = 'parlor', q = NIGHT) => { await p.goto(PAGE + '&room=' + room + q); await ready(p, room); };
before(async () => { house = await T.open(); her = await T.visitor(house, 'phone', { 'pec-curator': '1' }); p = her.page; }); after(async () => { await her.close(); await house.close(); });

for (const room of Object.keys(HOUSE.rooms)) test(`${room}: everything tappable can be reached by a finger from somewhere you can stand, and answers`, async () => {
  await open(room);
  const steps = ((c) => c ? c.path.slice(1).flatMap((q, i) => [0, 0.25, 0.5, 0.75, 1].map((t) => c.path[i].map((v, j) => v + (q[j] - v) * t))) : null)(JSON.parse(fs.readFileSync(path.join(ROOT, HOUSE.rooms[room].dir, 'room.json'), 'utf8')).climb);      // a stair is stood on along its own line, at every height
  const missed = await p.evaluate((steps) => {
    const P = window.__pb, V = P.camera.position.constructor, left = new Set(P.boxes().map((b) => b.k)), spots = []; const S = P.size(), GI = Math.round(S[0] / 0.1);
    P.grid().forEach((g, n) => { if (g && n % 7 === 0) spots.push([-S[0] / 2 + (n % GI + 0.5) * 0.1, -S[1] / 2 + (Math.floor(n / GI) + 0.5) * 0.1]); }); if (steps) { spots.length = 0; steps.forEach((q) => spots.push([q[0], -q[1], q[2]])); }
    for (const [x, z, up = 0] of spots) for (const b of P.boxes()) { if (!left.has(b.k)) continue; for (const [u, w] of [[0, 0], [0.3, 0], [-0.3, 0], [0, 0.3], [0, -0.3]]) { const e = b.box.getSize(new V()), c = b.box.getCenter(new V()).add(new V(e.x * u, e.y * w, e.z * u)), d = c.clone().sub(new V(x, 1.5 + up, z));
      P.stand(x, -z, 1.5 + up, Math.atan2(-d.x, -d.z), Math.max(-1.1, Math.min(1.1, Math.atan2(d.y, Math.hypot(d.x, d.z))))); const s = c.project((P.under(0, 0), P.camera)), o = P.under((s.x + 1) / 2 * innerWidth, (1 - s.y) / 2 * innerHeight); if (o && o.k === b.k) { left.delete(b.k); break; } } }
    return [...left]; }, steps);
  assert.deepEqual(missed, []);
  // (Celandine signs her lines "— C.", in the picture house too: the one long dash allowed)
  const doors = Object.keys(HOUSE.rooms[room].doors).filter((k) => !HOUSE.rooms[room].doors[k].locked).concat(['plate', 'press', 'book', 'cupboard', 'case', 'roll'], room === 'wing' ? ['door-left-0', 'door-left-1'] : room === 'bath' ? ['jug', 'wc'] : room === 'kitchen' ? ['taphot', 'tapcold', 'glasspanes', 'pantryplate'] : room === 'pantry' ? ['diningplate'] : []);   // (the jug is already pouring when the washstand was tapped a moment before; one pull of the chain in six answers a few seconds late)   // (Max's and Cassidy's doors open for the curator) the four before ask the Society's shelf, or lead away: they have tests of their own
  const dumb = await p.evaluate((doors) => { const P = window.__pb, ids = [...new Set(P.boxes().map((b) => b.id))].filter((k) => !doors.includes(k)); return ids.filter((k) => { document.getElementById('pb-say').textContent = ''; P.use(k); const c = document.querySelector('.pb-card,.pg-wrap'), t = (document.getElementById('pb-say').textContent + (c ? c.textContent : '')).replace(/\u2014 C\./g, 'C.'); if (c) c.remove(); return t.length < 8 || /\u2014|undefined/.test(t); }); }, doors);
  assert.deepEqual(dumb, []); assert.deepEqual(await p.evaluate(() => Object.keys(window.__pb.SAY()).filter((k) => !window.__pb.boxes().some((b) => b.id === k))), [], 'a line with nothing to tap'); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('tapping the floor walks there, round the furniture, and Straight puts you back at the door', async () => {
  await open();
  const r = await p.evaluate(async () => { const P = window.__pb, S = P.size(), GI = Math.round(S[0] / 0.1), on = () => { const [x, z] = P.state().at, n = Math.floor((z + S[1] / 2) / 0.1) * GI + Math.floor((x + S[0] / 2) / 0.1), g = P.grid(); return g[n] || g[n - 1] || g[n + 1] || g[n - GI] || g[n + GI]; };
    const from = P.state().at; P.goTo(1.6, -0.15); let off = 0; while (P.walking()) { await new Promise((k) => setTimeout(k, 60)); if (!on()) off++; } const to = P.state().at; document.querySelector('.pbar [data-b="straighten"]').click(); return { from, to, off, back: P.state().at }; });
  assert.ok(Math.hypot(r.to[0] - r.from[0], r.to[1] - r.from[1]) > 1.2, JSON.stringify(r)); assert.equal(r.off, 0); assert.deepEqual(r.back, r.from);
});
test('each lamp switches from the panel and from the lamp itself, gas slides, and the visitor’s own choice is remembered', async () => {
  await open(); await p.evaluate(() => localStorage.removeItem('pec-lights3-parlor')); await open();
  for (const [s, id] of [['gas', 'gasolier'], ['lamp', 'lamp'], ['sconce', 'sconce'], ['fire', 'fire']]) {
    const r = await p.evaluate(([s, id]) => { const P = window.__pb, b = document.querySelector('#pb-lamp-' + s + ' button'), a = [P.on()[s]]; b.click(); a.push(P.on()[s], b.getAttribute('aria-pressed')); P.use(id); a.push(P.on()[s], b.getAttribute('aria-pressed')); return a; }, [s, id]);
    assert.deepEqual(r, [1, 0, 'false', 1, 'true'], s); }
  await p.evaluate(() => { const i = document.querySelector('#pb-lamp-gas input'); i.value = 30; i.dispatchEvent(new Event('input')); window.__pb.set('lamp', 0); });
  await open(); assert.deepEqual(await p.evaluate(() => { const o = window.__pb.on(); return [o.gas, o.lamp, o.fire]; }), [0.3, 0, 1], 'kept over a reload');
  await open('parlor', '&hourt=2026-12-29T21:00'); assert.deepEqual(await p.evaluate(() => { const o = window.__pb.on(); return [o.gas, o.lamp]; }), [1, 1], 'until Petunia next does her rounds');
});
test('a tap goes to the thing you see, not to a big empty box in front of it, and each instrument has its own sound', async () => {
  await open('music');
  const got = await p.evaluate(() => { const P = window.__pb, V = P.camera.position.constructor, out = {}; for (const k of ['violin', 'horn', 'banjo', 'concertina', 'saw', 'ocarina', 'cello', 'por-an', 'harp']) {      // from just inside the door, a finger all over each one
      const b = P.boxes().find((b) => b.k === k).box, c = b.getCenter(new V()), d = c.clone().sub(new V(-0.1, 1.5, 1.6)), z = b.getSize(new V()), hits = {}; P.stand(-0.1, -1.6, 1.5, Math.atan2(-d.x, -d.z), Math.atan2(d.y, Math.hypot(d.x, d.z)));
      for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) { P.under(0, 0); const s = c.clone().add(new V(k === 'harp' ? i * z.x / 8 : 0, j * z.y / 8, k === 'harp' ? 0 : i * z.z / 8)).project(P.camera), o = P.under((s.x + 1) / 2 * innerWidth, (1 - s.y) / 2 * innerHeight); if (o) hits[o.k] = (hits[o.k] || 0) + 1; } out[k] = hits; } return out; });
  for (const k in got) { assert.ok(got[k][k] >= 8, k + ' ' + JSON.stringify(got[k])); if (k !== 'harp') assert.ok((got[k].harp || 0) * 3 < got[k][k], k + ' ' + JSON.stringify(got[k])); }
  const heard = await p.evaluate(() => { const M = window.PeculiariumMusic, log = []; ['pluck', 'voice', 'noise'].forEach((n) => { M[n] = (...a) => log.push([n, Math.round(n === 'voice' ? a[1] : a[0])].join(' ')); }); const r = {}; for (const k of ['harp', 'violin', 'flute', 'horn', 'concertina', 'banjo', 'saw', 'cello']) { log.length = 0; window.__pb.use(k); r[k] = log.join(); } return r; });
  assert.equal(new Set(Object.values(heard)).size, 8, JSON.stringify(heard)); assert.equal(fs.existsSync(path.join(ROOT, 'assets/audio/theme-soft.mp3')), true);
});
test('Petunia’s hours: lit in the evening, out a room at a time before sunrise, dark while she sleeps, and the hall and study never quite', async () => {
  await open(); const h = await p.evaluate(() => ['2026-12-28T21:00', '2026-12-29T02:00', '2026-12-29T06:50', '2026-12-29T09:00', '2026-12-29T14:00'].map((t) => { const a = window.PecHours.at(new Date(t + ':00-05:00')); return [a.phase, a.rooms.parlor, a.rooms.music, a.rooms.hall, a.rooms.study, a.rooms.attic]; }));
  assert.deepEqual(h.map((x) => x[0]), ['evening', 'night', 'dimming', 'asleep', 'afternoon']); assert.deepEqual([h[0][1], h[1][1], h[3][1]], [1, 1, 0]); assert.equal(h[2][2], 0, 'the music room goes first');
  h.forEach((x) => { assert.ok(x[3] >= 0.18 && x[4] >= 0.3 && x[5] === 0, JSON.stringify(x)); });
  await p.evaluate(() => localStorage.removeItem('pec-lights3-parlor')); await open('parlor', '&hourt=2026-12-29T09:00&skyt=2026-12-29T03:00'); assert.match(await p.locator('#pb-say').textContent(), /dark/i); assert.ok(await p.evaluate(() => document.getElementById('pb-lampsbtn').classList.contains('dark')));
});
test('through the door to the hall and back, again and again, and nothing piles up', async () => {
  await open(); const held = () => p.evaluate(() => window.__pb.state().held), a = [];
  for (let i = 0; i < 3; i++) { await p.evaluate(() => window.__pb.use('parlordoor')); await ready(p, 'hall'); const h = await held(); await p.evaluate(() => window.__pb.use('parlordoor')); await ready(p, 'parlor'); a.push([h, await held()]); }
  assert.deepEqual(a[2], a[0]); assert.match(p.url(), /room=parlor/); assert.deepEqual(her.seen.errors, []);
});
test('the library’s sun: a patch where the real sun puts it, shadowed by the window’s bars, moving with the hour, gone under cloud and at night, and let go on leaving', async () => {
  const NOON = '&hourt=2026-12-29T12:00&skyt=2026-12-29T12:00', at = (...q) => p.evaluate((q) => window.__pb.sunAt(...q), q), sun = () => p.evaluate(() => window.__pb.state().sun);
  assert.ok(HOUSE.rooms.library.sun && HOUSE.rooms.library.sun.tops, 'the library has its sun in house.json'); for (const g of ['shell', 'things']) assert.ok(fs.existsSync(path.join(ROOT, 'assets/library-baked/lm-' + g + '-sun.webp')), 'the bounce map for ' + g);
  await open('library', NOON + '&wx=0,0'); let s = await sun(); assert.ok(s.k > 0.5 && s.open === 1 && s.bounce > 10, JSON.stringify(s));                     // a clear winter noon: 24 degrees up, straight in at the south window
  assert.equal(await at(0.3, -1.8, 0.005), 1, 'the boards ten feet in from the window are in the sun'); { const row = await p.evaluate(() => { let t = ''; for (let y = -2.3; y < -1.1; y += 0.01) t += window.__pb.sunAt(0.3, y, 0.02); return t; }); assert.match(row, /1{8,}0{2,7}1{8,}/, 'the upright glazing bar’s shadow down the middle of the patch: ' + row); }
  assert.equal(await at(0, -2.6, 0.005), 0, 'beside the patch'); assert.equal(await at(1, 0.5, 0.03), 0, 'the carpet by the table is not in it at noon');
  const held = () => p.evaluate(() => window.__pb.state().held.textures), round = async () => { await p.evaluate(() => window.__pb.enter('hall', 'libdoors')); await ready(p, 'hall'); const h = await p.evaluate(() => window.__pb.state().sun); await p.evaluate(() => window.__pb.enter('library', 'doors')); await ready(p, 'library'); return h; };
  assert.equal(await round(), null, 'the hall has no sun of its own'); const once = await held(); await round(); await round(); assert.equal(await held(), once, 'the sun’s picture is let go with the room, however often you come back');
  await open('library', NOON + '&wx=0,0&sunat=20,152'); assert.equal(await at(1, 0.5, 0.03), 1, 'at ten the patch has moved onto the carpet by the table'); assert.equal(await at(0, -1.8, 0.005), 0);
  await open('library', NOON + '&wx=2,50'); const half = await sun(); assert.ok(half.k > 0.1 && half.k < s.k * 0.5, 'half cloud dims it: ' + JSON.stringify(half));
  await open('library', NOON + '&wx=3,100'); s = await sun(); assert.equal(s.k, 0, 'overcast: no patch'); assert.equal(await at(0, -1.8, 0.005), null);
  await open('library', NOON + '&wx=63,60'); assert.equal((await sun()).k, 0, 'rain: no patch');
  await open('library', NIGHT + '&wx=0,0'); assert.equal((await sun()).k, 0, 'night');
  await open('library', NOON + '&wx=0,0&fail=2'); assert.equal(await p.evaluate(() => window.__pb.way()), 2); assert.ok((await sun()).k > 0.5, 'the simpler drawing has the sun too');
  await open('parlor', NOON + '&wx=0,0'); assert.equal(await sun(), null, 'the parlor is as it was'); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('a keyboard reaches everything', async () => {
  await open(); const names = await p.locator('#pb-list button').allTextContents(); assert.ok(names.length >= 28, String(names.length)); for (const n of ['The door to the hall', 'Caruso, the canary', 'The cosy corner', 'Van Gogh’s smoking skeleton']) assert.ok(names.includes(n), n);
  await p.getByRole('button', { name: 'Caruso' }).focus(); await p.keyboard.press('Enter'); await p.waitForFunction(() => document.querySelector('#pb-say.on'));
});
test('if the drawn flames don’t show, painted ones take over', async () => {
  await open('parlor', NIGHT + '&failflame=1'); const f = await p.evaluate(() => window.__pb.flameSaw()); assert.equal(f.length, 2); assert.match(f[1], /^painted/); assert.ok(parseFloat(f[1].split(' ')[1]) > 2, f[1]);
  await open(); assert.match((await p.evaluate(() => window.__pb.flameSaw())).join(), /^drawn [0-9.]+%$/);
});

test('the hall’s own things: the rules, the book, the cups, the plate, the cellar’s lock', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-housekey': '1', 'pec-specimens': { splinter: 5, dime: 6 } }), q = v.page; const said = async (id) => { await q.evaluate((k) => { document.getElementById('pb-say').textContent = ''; window.__pb.use(k); }, id); await q.waitForFunction(() => document.getElementById('pb-say').textContent.length > 10); return q.locator('#pb-say').textContent(); };
  try {
    await q.addInitScript(() => { window.__pbOpen = true; }); await v.ctx.route(/society\/shelf/, (r) => r.fulfill({ json: { ok: true, cups: [{ id: 1, label: 'M. A.', pattern: 'roses', rank: 3 }] }, headers: { 'access-control-allow-origin': '*' } }));
    await q.goto(PAGE + '&room=hall' + NIGHT); await ready(q, 'hall');
    await q.evaluate(() => window.__pb.use('rules')); const mine = await q.locator('.pb-card li').allTextContents(); await q.keyboard.press('Escape'); assert.equal(await q.locator('.pb-card').count(), 0);
    const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8').match(/var RULES = \[([\s\S]*?)\];/)[1]; assert.deepEqual(mine, eval('[' + src + ']'), 'the same rules as the picture hall');
    await q.evaluate(() => window.__pb.use('book')); await q.locator('.pb-card').waitFor(); assert.match(await q.locator('.pb-card').textContent(), /M\. A\./); await q.locator('.pb-card .x').click();
    assert.match(await said('plate'), /Members only/); await q.evaluate(() => { document.getElementById('pb-say').textContent = ''; window.__pb.use('press'); }); await q.waitForFunction(() => /Members only/.test(document.getElementById('pb-say').textContent)); assert.equal(await q.evaluate(() => window.__pb.current()), 'hall', 'the button lets nobody in who isn’t a member'); assert.match(await said('cellar'), /You have 2\./); assert.ok((await said('cupboard')).length > 20); assert.equal(await q.evaluate(() => window.__pb.current()), 'hall');
    await q.evaluate(() => localStorage.setItem('pec-specimens', JSON.stringify({ a: 1, b: 1, c: 1, d: 1, e: 1 }))); await q.evaluate(() => window.__pb.use('cellar')); await q.waitForURL(/index\.html\?room=lab/); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});

/* the library and the map room, and the things that come with the calendar */
const inRooms = (name) => { const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8'), i = src.indexOf('var ' + name + ' = '); let k = i + name.length + 7, d = 0, q = ''; const from = k; for (;; k++) { const c = src[k]; if (q) { if (c === '\\') k++; else if (c === q) q = ''; } else if (c === "'" || c === '"') q = c; else if ('[{'.includes(c)) d++; else if (']}'.includes(c) && !--d) return new Function('svgs', 'return ' + src.slice(from, k + 1))(() => ''); } };
const inHouse = (name) => { const m = fs.readFileSync(path.join(ROOT, 'assets/house3d/house.js'), 'utf8').match(new RegExp('^const ' + name + ' = ([\\s\\S]*?[\\]}]);$', 'm')); return new Function('return ' + m[1])(); };
test('the calendar’s things say the same in both houses: pins, souvenirs, the Works’ jars, the bar cart, the plan chest', () => {
  assert.deepEqual(inHouse('PINS'), inRooms('PINS').map((p) => [p[0], p[3], p[4]])); assert.deepEqual(inHouse('SOUVENIRS'), inRooms('SOUV').map((s) => [s[0], s[1], s[3]])); assert.deepEqual(inHouse('BAR'), inRooms('BAR')); for (const n of ['MIRROR', 'MDEF', 'MPET']) assert.deepEqual(inHouse(n), inRooms(n), n); assert.deepEqual(inHouse('MAPS'), inRooms('MAPS')); assert.deepEqual(inHouse('SEEDS'), inRooms('SEEDS'));
  const O = inRooms('ORGANS'), here = Object.keys(O).filter((k) => ['library', 'map', 'music', 'wing', 'attic', 'parlor', 'kitchen', 'glass', 'tunnels'].includes(O[k][0])), D3 = (n) => n === 'parlor' ? 'seance' : n; assert.deepEqual(inHouse('JARS'), Object.fromEntries(here.map((k) => [k, [O[k][3], O[k][4]]]))); here.filter((k) => O[k][0] !== 'tunnels').forEach((k) => assert.ok(HOUSE.rooms[D3(O[k][0])].spots[k], 'nowhere to stand the ' + k));
  const R = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/map-baked/room.json'), 'utf8')); inHouse('PINS').forEach((p) => assert.ok(R.pins[p[1]], 'no place on the great chart for ' + p[1])); inHouse('SOUVENIRS').forEach((s, i) => assert.ok(fs.existsSync(path.join(ROOT, 'assets/rooms/souv-' + i + '.png')), s[1]));
});
test('pins and souvenirs come out on their story’s day, stand on the shelves, and answer', async () => {
  const count = async (day) => { await open('map', NIGHT + '&today=' + day); return p.evaluate(() => [window.__pb.boxes().filter((b) => /^pin-/.test(b.k)).length, window.__pb.boxes().filter((b) => /^souv-/.test(b.k)).length]); };
  assert.deepEqual(await count('2026-10-31'), [0, 0]); assert.deepEqual(await count('2026-11-01'), [4, 4]); assert.deepEqual(await count('2026-12-28'), [9, 10]); assert.deepEqual(await count('2027-01-03'), [10, 11]);
  const r = await p.evaluate(() => { const S = window.__pb.boxes().filter((b) => /^souv-/.test(b.k)).map((b) => b.box), hit = S.some((a, i) => S.some((b, j) => j > i && a.min.y < b.max.y && b.min.y < a.max.y && a.min.z < b.max.z - 0.005 && b.min.z < a.max.z - 0.005)); window.__pb.use('souv-8'); return [hit, document.getElementById('pb-say').textContent]; });
  assert.equal(r[0], false, 'two souvenirs in one place'); assert.match(r[1], /American House/); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('the Works’ jar stands on the bar cart; tap it and it goes down to the laboratory, and only for people playing', async () => {
  const jars = (q) => q.evaluate(() => window.__pb.boxes().filter((b) => /^jar-/.test(b.k)).map((b) => b.k)), day = '2026-12-28T20:00:00Z';
  for (const works of [true, false]) { const v = await T.visitor(house, 'phone', { 'pec-housekey': '1', 'pec-curator': '1', 'pec-games': { signed: true, house: false, works } }), q = v.page;
    try { await q.clock.setFixedTime(new Date(day)); await q.goto(PAGE + '&room=library'); await ready(q, 'library'); assert.deepEqual(await jars(q), works ? ['jar-eyes'] : []);
      if (works) { await q.evaluate(() => window.__pb.use('jar-eyes')); assert.match(await q.locator('#pb-say').textContent(), /^A pair of eyes/); assert.deepEqual(Object.keys(await T.saved(q, 'pec-organs')), ['eyes']); assert.deepEqual(await jars(q), []); assert.equal(await q.locator('#pb-list button[data-k="jar-eyes"]').count(), 0); }
      assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []); } finally { await v.close(); } }
});
test('the library: the shelves open, the cart pours, the chained case and the séance parlor lead on, the dungeon stays shut', async () => {
  await open('library'); await p.waitForFunction(() => window.PeculiariumGames && window.PeculiariumShelves);
  await p.evaluate(() => window.__pb.use('shelves')); await p.locator('.pg-wrap').waitFor(); await p.evaluate(() => window.PeculiariumGames.close());
  await p.evaluate(() => window.__pb.use('barcart')); assert.equal(await p.locator('.pb-card .pick button').count(), 10); await p.locator('.pb-card .pick button').first().click(); await p.locator('.pg-wrap .pv-bottle').waitFor(); await p.evaluate(() => window.PeculiariumGames.close());
  await p.evaluate(() => window.__pb.use('dungeon')); assert.ok(HOUSE.rooms.library.doors.dungeon.locked.includes(await p.locator('#pb-say').textContent())); assert.equal(await p.evaluate(() => window.__pb.current()), 'library');
  // her typewriter stands in front of the chair, the book beside it, and it answers
  { const t = await p.evaluate(() => { return window.__pb.boxes().some((b) => b.id === 'typewriter'); }); assert.ok(t, 'the typewriter can be tapped'); await p.evaluate(() => { document.getElementById('pb-say').textContent = ''; window.__pb.use('typewriter'); }); assert.ok((await p.locator('#pb-say').textContent()).length > 12); }
  // no pile of books in the way: from just inside the double doors you can walk to every door and to the shelf that is one
  const blocked = await p.evaluate(() => { const P = window.__pb, S = P.size(), GI = Math.round(S[0] / 0.1), g = P.grid(), at = (x, z) => Math.floor((z + S[1] / 2) / 0.1) * GI + Math.floor((x + S[0] / 2) / 0.1), seen = new Set([at(0.75, 2.45)]), todo = [...seen]; while (todo.length) { const n = todo.pop(); for (const m of [n - 1, n + 1, n - GI, n + GI]) if (g[m] && !seen.has(m)) { seen.add(m); todo.push(m); } }
    return Object.entries({ doors: [0.7, 2.6], swing: [-1.75, 2.3], dungeon: [1.9, -0.62], case: [-1.75, -1.25], table: [-0.2, 0.85], window: [-1.75, 0.9] }).filter(([, [x, z]]) => ![...seen].some((n) => Math.hypot((n % GI + 0.5) * 0.1 - S[0] / 2 - x, (Math.floor(n / GI) + 0.5) * 0.1 - S[1] / 2 - z) < 0.3)).map(([k]) => k); }); assert.deepEqual(blocked, []);
  for (const [door, room, back] of [['case', 'occult', 'door'], ['swing', 'seance', null]]) { await open('library'); await p.evaluate((d) => window.__pb.use(d), door); await ready(p, room); const b = back && HOUSE.rooms[room].doors[back] ? back : Object.keys(HOUSE.rooms[room].doors).find((k) => HOUSE.rooms[room].doors[k].to === 'library'); await p.evaluate((d) => window.__pb.use(d), b); await ready(p, 'library'); }
  await open('seance'); await p.evaluate(() => window.__pb.use('astro')); await ready(p, 'astro'); await p.evaluate(() => window.__pb.use('door')); await ready(p, 'seance'); assert.deepEqual(her.seen.errors, []);
});
test('the map room: the plan chest’s drawers open their maps, and the doors lead to the hall and back', async () => {
  await open('map'); await p.evaluate(() => window.__pb.use('plan')); assert.equal(await p.locator('.pb-card .pick button').count(), inRooms('MAPS').filter((m) => !m[4] || m[4] <= '2026-12-28').length); await p.locator('.pb-card .pick button').nth(6).click(); await p.waitForFunction(() => { const i = document.querySelector('.pb-card img.pic'); return i && i.complete && i.naturalWidth > 200; }); assert.match(await p.locator('.pb-card a.go').getAttribute('href'), /ep07/); await p.keyboard.press('Escape');
  for (const [room, door, back] of [['map', 'door', 'mapdoor'], ['library', 'doors', 'libdoors']]) { await open(room); await p.evaluate((d) => window.__pb.use(d), door); await ready(p, 'hall'); await p.evaluate((d) => window.__pb.use(d), back); await ready(p, room); }
  assert.deepEqual(her.seen.errors, []);
});

/* upstairs: the landing, the bathroom and the Lodger Wing */
test('the landing’s and the bathroom’s sun: in at the west windows late in the day, not in the morning, and the frosted pane keeps it out', async () => {
  const sun = () => p.evaluate(() => window.__pb.state().sun), lit = (x0, x1, y0, y1, z) => p.evaluate(([x0, x1, y0, y1, z]) => { let n = 0; for (let x = x0; x < x1; x += 0.05) for (let y = y0; y < y1; y += 0.05) n += window.__pb.sunAt(x, y, z) || 0; return n; }, [x0, x1, y0, y1, z]);
  for (const room of ['land', 'bath']) {
    assert.ok(HOUSE.rooms[room].sun && HOUSE.rooms[room].sun.tops, room); await open(room, '&hourt=2026-06-21T17:00&skyt=2026-06-21T17:00&wx=0,0'); const s = await sun(); assert.ok(s.k > 0.4 && s.open > 0.5, room + ' ' + JSON.stringify(s)); assert.ok(await lit(-2.1, 2.1, -2.1, 2.1, 0.02) + await lit(-2.1, 2.1, -2.1, 2.1, 0.8) > 5, room + ': a patch on the floor or the furniture');
    await open(room, '&hourt=2026-06-21T09:00&skyt=2026-06-21T09:00&wx=0,0'); assert.equal((await sun()).k, 0, room + ' in the morning'); await open(room, NIGHT + '&wx=0,0'); assert.equal((await sun()).k, 0, room + ' at night'); }
  assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('the bathroom works: the geyser, a hot bath, writing in the steam, the plug, the jug, the jar, and whatever comes up the pipes', async () => {
  const say = () => p.evaluate(() => document.getElementById('pb-say').textContent), use = (k) => p.evaluate((k) => window.__pb.use(k), k), kept = (k = 'pec-bath') => T.saved(p, k), mesh = (k) => p.evaluate((k) => { const q = window.__pb.prop(k); return !!(q && q.mesh.visible); }, k);
  await open('bath'); await p.evaluate(() => ['pec-bath', 'pec-plumbing', 'pec-moths'].forEach((k) => localStorage.removeItem(k))); await open('bath'); assert.equal(await mesh('pool'), false);
  await use('geyser'); assert.equal((await kept()).gey, true); assert.equal(await p.evaluate(() => window.__pb.on().geyser), 1);
  await use('specimen'); assert.equal((await kept()).jar, 'out'); await use('tub'); await p.waitForFunction(() => (JSON.parse(localStorage.getItem('pec-bath')) || {}).tub === 'full'); assert.equal((await kept()).hot, true); assert.ok(await mesh('pool') && await mesh('fog') && await mesh('puff0'));
  await open('bath'); assert.ok(await mesh('pool') && await mesh('fog'), 'as you left it'); assert.equal(await p.evaluate(() => window.__pb.on().geyser), 1);
  await use('mirror'); await p.locator('.pb-card input').fill('hello'); await p.locator('.pb-card input').press('Enter'); assert.equal(await p.locator('.pb-card').count(), 0);
  await use('tub'); await p.waitForFunction(() => !(JSON.parse(localStorage.getItem('pec-bath')) || {}).tub); await use('washstand'); await p.waitForFunction(() => (JSON.parse(localStorage.getItem('pec-bath')) || {}).basin === 1); assert.equal(await mesh('bowl'), true);
  for (const [guest, after] of [['tentacle', 'lid'], ['snake', null], ['spiders', null]]) { await open('bath', NIGHT + '&plumb=' + guest); await use(guest); if (after) await use(after); await p.waitForFunction((g) => ((JSON.parse(localStorage.getItem('pec-plumbing')) || {})[g] || 0) === 1, guest); assert.equal(await p.evaluate((g) => window.__pb.boxes().some((b) => b.k === g), guest), false); }
  assert.ok((await say()).length); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('the lodgers’ doors carry names, the linen cupboard opens, and the way goes hall, landing, bathroom, wing and back', async () => {
  await open('wing'); const names = await p.evaluate(() => window.__pb.boxes().filter((b) => /^door-/.test(b.k)).map((b) => window.__pb.SAY()[b.id][0])); assert.equal(names.length, 4); assert.ok(names.includes('A lodger’s door: Max') && names.includes('A lodger’s door: Cassidy'), names.join()); 
  await open('hall'); for (const [door, to] of [['stairs', 'land'], ['bath', 'bath'], ['door', 'land'], ['arch', 'wing'], ['arch', 'land'], ['stairs', 'hall']]) { await p.evaluate((d) => window.__pb.use(d), door); await ready(p, to); }
  await open('land'); await p.evaluate(() => window.__pb.use('linen')); assert.match(await p.locator('.pb-card').textContent(), /false teeth/); await p.locator('.pb-card .pick button').click(); assert.match(await p.locator('.pb-card').textContent(), /solid/); await p.keyboard.press('Escape');
  await p.evaluate(() => window.__pb.use('study')); await p.waitForURL(/index\.html\?room=study/); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});

/* visitors */
const HOLDER = { 'pec-old-rooms': '', 'pec-housekey': '1', 'pec-house-turned': '1', 'pec-games': { signed: true, house: false, works: false }, 'pec-specimens': { splinter: 5 } };
const MEMBER = (tester) => Object.assign({}, HOLDER, { 'pec-member': 'tok', 'pec-member-info': { id: 6, name: 'Max', pattern: 'moths', painted: true, tester } });
const LET = { stairs: { 'pec-curator': '1' }, society: MEMBER(false), penelope: MEMBER(true), astro: MEMBER(true), occult: MEMBER(true), refuge: MEMBER(true), refuge1871: MEMBER(true) };                                  // a room with a list: someone who is on it
const picture = (pg, room) => pg.waitForFunction((r) => window.PeculiariumRooms && window.PeculiariumRooms.current() === r, room, { timeout: 40000 });
const at3d = async (q, room) => { await q.waitForURL(new RegExp('lab/house\\.html\\?.*room=' + room), { timeout: 40000 }); await ready(q, room); };
test('the doors of the house open onto the 3D rooms for a visitor with the house key, and lead on to the picture rooms and back', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try {
    await q.goto('/index.html?room=hall', { waitUntil: 'commit' }); await at3d(q, 'hall'); await q.evaluate(() => window.__pb.use('parlordoor')); await q.waitForFunction(() => window.__pb.current() === 'parlor' && !window.__pb.busy(), null, { timeout: 60000 });
    assert.equal(await q.locator('.pbar-n').textContent(), 'The front parlor'); await q.evaluate(() => window.__pb.use('parlordoor')); await q.waitForFunction(() => window.__pb.current() === 'hall' && !window.__pb.busy(), null, { timeout: 60000 });
    await q.evaluate(() => window.__pb.use('baize')); await ready(q, 'kitchen'); await q.evaluate(() => window.__pb.use('glassdoor')); await ready(q, 'glass'); assert.ok(HOUSE.rooms.glass.doors.gardendoor.locked); await q.evaluate(() => window.__pb.use('gardendoor')); assert.equal(await q.evaluate(() => window.__pb.current()), 'glass');
    await q.evaluate(() => window.__pb.use('kitchendoor')); await ready(q, 'kitchen'); await q.evaluate(() => window.__pb.use('baize')); await ready(q, 'hall'); const s = await q.evaluate(() => window.__pb.state().at); assert.ok(s[1] > 2, 'just inside the baize door: ' + s);
    assert.deepEqual(await T.saved(q, 'pec-specimens'), HOLDER['pec-specimens']); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('every room open in 3D is one the old house sends people to, each comes in by its doors, and without the house key nobody gets past the study', async () => {
  const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8'), get = (n) => new Function('return ' + src.match(new RegExp('var ' + n + ' = (\\{.*?\\});\\n'))[1])(), IN = get('IN3D'), FROM = get('FROM3D');
  const D3 = (n) => n === 'parlor' ? 'seance' : n;   // the picture house calls the séance parlor "parlor"
  assert.deepEqual(Object.keys(IN).map(D3).sort(), Object.keys(HOUSE.rooms).filter((k) => HOUSE.rooms[k].open && k !== 'parlor').sort());
  for (const r in FROM) for (const k of Object.values(FROM[r])) assert.ok(HOUSE.rooms[D3(r)].arrive[k], r + ' from ' + k);
  const v = await T.visitor(house, 'phone', { 'pec-old-rooms': '' }), q = v.page;
  try { await q.goto('/lab/house.html?room=library'); await q.waitForURL(/index\.html\?room=library/, { timeout: 20000 }); await q.waitForTimeout(4000); assert.match(q.url(), /index\.html/); assert.equal(await q.evaluate(() => window.PeculiariumRooms.current()), null); } finally { await v.close(); }
});
test('the chained case and the astrology room stay shut to a visitor with the house key, by the door and by the address; the séance parlor is open to them', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try {
    await q.goto(PAGE + '&room=library' + NIGHT); await ready(q, 'library'); await q.evaluate(() => window.__pb.use('case')); await q.waitForTimeout(2500); assert.equal(await q.evaluate(() => window.__pb.current()), 'library'); assert.ok((await q.locator('#pb-say').textContent()).length > 12);
    await q.evaluate(() => window.__pb.use('swing')); await ready(q, 'seance'); await q.evaluate(() => window.__pb.use('astro')); await q.waitForTimeout(2500); assert.equal(await q.evaluate(() => window.__pb.current()), 'seance');
    for (const r of ['astro', 'occult', 'refuge', 'refuge1871']) { await q.goto(PAGE + '&room=' + r + NIGHT); await q.waitForURL((u) => /room=hall/.test(u.search) && !/house\.html/.test(u.pathname), { timeout: 20000 }); }
  } finally { await v.close(); }
});
test('the astrology room’s sun comes in at the east window: across the floor on a June morning, on the north wall on a winter one, never held up by the roofs outside the other window, and gone by noon', async () => {
  const at = (...q) => p.evaluate((q) => window.__pb.sunAt(...q), q), sun = () => p.evaluate(() => window.__pb.state().sun), day = (t) => '&hourt=' + t + '&skyt=' + t + '&wx=0,0';   // the places below agree with rays cast in Blender from the saved scene (30 Dec)
  assert.ok(HOUSE.rooms.astro.sun.tops); await open('astro', day('2026-06-21T07:30') + '&sunat=23.4,81'); const lit = await p.evaluate(() => { let n = 0; for (let x = -2.1; x < 2.1; x += 0.15) for (let y = -2.1; y < 2.1; y += 0.15) if (window.__pb.sunAt(x, y, 0.006)) n++; return n; }); assert.ok(lit > 30 && lit < 70, 'spots of floor in the sun: ' + lit);
  await open('astro', day('2026-12-29T09:45') + '&sunat=18.8,148'); assert.equal(await at(1.35, 2.14, 1.4), 1, 'the paper right of the north window'); assert.equal(await at(1.35, 2.14, 1.25), 0, 'the glazing bar’s shadow'); assert.equal(await at(0, 0, 0.006), 0);
  await open('astro', day('2026-12-29T13:30')); assert.ok((await sun()).k < 0.01, 'the sun has gone round to the south-west'); assert.deepEqual(her.seen.errors, []);
});
test('a visitor sees Occupied, not Vacant and not a name, on Max’s and Cassidy’s doors; a lodger sees their own', async () => {
  const cards = (q) => q.evaluate(() => [...document.querySelectorAll('#pb-list button')].filter((b) => /^door-/.test(b.dataset.k)).map((b) => b.textContent)), v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try { await q.goto('/lab/house.html?room=wing'); await ready(q, 'wing'); const c = await cards(q); assert.equal(c.filter((t) => t === 'A lodger’s door, occupied').length, 2, c.join()); assert.ok(!/Max|Cassidy/.test(await q.locator('#pb-list').textContent())); } finally { await v.close(); }
  const w = await T.visitor(house, 'phone', Object.assign({}, HOLDER, { 'pec-member': { id: 3, token: 'x' }, 'pec-member-info': { id: 3, name: 'Max', painted: true } })), o = w.page;
  try { await o.goto('/lab/house.html?room=wing'); await ready(o, 'wing'); const c = await cards(o); assert.equal(c.filter((t) => t === 'Your door').length, 1, c.join()); assert.equal(c.filter((t) => t === 'A lodger’s door, occupied').length, 1, 'Cassidy’s only: ' + c.join()); } finally { await w.close(); }
});
test('names on the Lodger Wing doors: only of those who said yes; initials stay Occupied; Marie reads them all', async () => {
  const shelf = { ok: true, cups: [{ id: 1, label: 'M. A.' }, { id: 5, label: 'Cassidy' }, { id: 6, label: 'M.' }] }, all = { ok: true, members: [{ id: 6, name: 'Max', painted: 1, status: 'live' }, { id: 5, name: 'Cassidy', painted: 1, status: 'live' }, { id: 1, name: 'Marie', painted: 1, status: 'live' }] };
  const look = async (keep) => { const v = await T.visitor(house, 'phone', Object.assign({}, HOLDER, keep)), q = v.page, cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' };
    await v.ctx.route(/workers\.dev/, (r) => r.fulfill({ json: /shelf/.test(r.request().url()) ? shelf : /tidy/.test(r.request().url()) ? all : { ok: false }, headers: cors }));
    try { await q.goto('/lab/house.html?room=wing'); await ready(q, 'wing'); await q.waitForTimeout(1200); return await q.evaluate(() => [...document.querySelectorAll('#pb-list button')].filter((b) => /^door-/.test(b.dataset.k)).map((b) => b.textContent).sort()); } finally { await v.close(); } };
  const c = await look({}); assert.equal(c.filter((t) => t === 'A lodger’s door: Cassidy').length, 1, c.join()); assert.equal(c.filter((t) => t === 'A lodger’s door, occupied').length, 3, c.join()); assert.ok(!/Max|M\./.test(c.join()), c.join());
  const m = await look({ 'pec-curator': '1', 'pec-curator-key': 'member:x', 'pec-member': 'x', 'pec-member-info': { id: 1, name: 'Marie', painted: true } }); assert.deepEqual(m.filter((t) => !/^An empty/.test(t)), ['A lodger’s door: Cassidy', 'A lodger’s door: Max', 'Your door'], m.join());
});
test('a lodger is asked once whether their name goes on their door, can say yes or no, and can change it later; their jars are kept', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({}, HOLDER, { 'pec-member': 'tok', 'pec-member-info': { id: 6, name: 'Max', shown: 'initials', pattern: 'moths', painted: true, room: {}, jars: { splinter: 1 } } })), q = v.page, sent = [];
  await v.ctx.route(/workers\.dev/, (r) => { const u = r.request().url(), b = r.request().postDataJSON && r.request().method() === 'POST' ? r.request().postDataJSON() : {}; let me = { id: 6, name: 'Max', shown: 'initials', pattern: 'moths', painted: true, room: {}, jars: { splinter: 1 } }; if (/save/.test(u) && r.request().method() === 'POST') { if ('shown' in b) sent.push(b); me = Object.assign(me, { shown: b.shown || 'initials' }); }
    r.fulfill({ json: /save|me$/.test(u) ? { ok: true, member: me } : { ok: false }, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' } }); });
  try { await q.goto('/index.html?room=mine'); const ask = q.locator('.soc-doorask'); await ask.waitFor({ timeout: 40000 }); assert.match(await ask.textContent(), /Occupied/); await q.screenshot({ path: '/tmp/ask.png' }); await ask.locator('.soc-door-yes').click(); await ask.waitFor({ state: 'detached' });
    assert.equal(sent.length, 1, JSON.stringify(sent)); assert.equal(sent[0].shown, 'name'); assert.equal(sent[0].public_name, 'Max'); assert.ok(sent[0].jars.splinter); assert.equal(await T.saved(q, 'pec-door-asked'), 1);
    await q.evaluate(() => document.querySelector('.soc-g-change').click()); await q.locator('.soc-doorset input[value=no]').check(); await q.waitForTimeout(500); assert.equal(sent.length, 2); assert.equal(sent[1].shown, 'initials'); assert.equal(sent[1].public_name, ''); assert.ok(sent[1].jars.splinter);
    await q.screenshot({ path: '/tmp/ask2.png' }); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});
test('Keeping House’s note comes along into the 3D rooms, for those who ticked it', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({}, HOLDER, { 'pec-games': { signed: true, house: true, works: false } })), q = v.page;
  try { await q.goto('/lab/house.html?room=hall'); await ready(q, 'hall'); await q.locator('.kh-inhouse p').first().waitFor({ timeout: 15000 }); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});
test('the old parlors’ addresses still arrive at the new one, and nothing in the site points at them', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try { for (const u of ['/experiment.html', '/experiment.html?from=wing', '/lab/parlor-baked.html']) { await q.goto(u, { waitUntil: 'commit' }); await q.waitForURL(/lab\/house\.html\?room=parlor/); } } finally { await v.close(); }
  const files = []; (function walk(d) { for (const f of fs.readdirSync(path.join(ROOT, d), { withFileTypes: true })) { if (/^(node_modules|\.git|tools|tests|docs)$/.test(f.name)) continue; const n = path.join(d, f.name); if (f.isDirectory()) walk(n); else if (/\.(html|js|json|css)$/.test(f.name)) files.push(n); } })('');
  assert.deepEqual(files.filter((f) => /experiment\.html|assets\/experiment|parlor-baked\.html|parlorbaked/.test(fs.readFileSync(path.join(ROOT, f), 'utf8').replace(/<!--[\s\S]*?-->/g, ''))), []);
});
for (const room of Object.keys(HOUSE.rooms)) test('a device that can’t do 3D gets pictures of ' + room + ', with every line and the way out', async () => {
  const v = await T.visitor(house, 'phone', LET[room] || HOLDER), q = v.page;
  try {
    await q.addInitScript(() => { const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k) { return /webgl/.test(k) ? null : g.apply(this, arguments); }; });
    await q.goto('/lab/house.html?room=' + room); await q.locator('#pb-flat img').waitFor(); const views = q.locator('.pb-views button'); assert.equal(await views.count(), HOUSE.rooms[room].flat.length);
    for (let i = 0; i < await views.count(); i++) { await views.nth(i).click(); await q.waitForFunction(() => { const m = document.querySelector('#pb-flat img'); return m.complete && m.naturalWidth > 600; }); }
    const n = await q.locator('.pb-things button:not(.door)').count(); assert.ok(n >= (room === 'parlor' ? 28 : room === 'stairs' ? 3 : 6), String(n)); const quiet = []; for (let i = 0; i < n; i++) { await q.locator('.pb-things button:not(.door)').nth(i).evaluate((b) => { document.getElementById('pb-say').textContent = ''; b.click(); }); if (!((await q.locator('#pb-say').textContent()).length > 7 || await q.locator('.pb-card, .shelf-card, [role=dialog]').count())) quiet.push(await q.locator('.pb-things button:not(.door)').nth(i).textContent()); await q.evaluate(() => { const x = document.querySelector('.pb-card .x'); if (x) x.click(); }); } assert.deepEqual(quiet, [], 'things that say nothing');
    assert.ok(await q.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1)); assert.deepEqual(v.seen.errors, []); const D = Object.values(HOUSE.rooms[room].doors), e = D.find((d) => d.to) || D[0], d = e.else && !LET[room] ? { ...e.else } : e; await q.locator('.pb-things .door', { hasText: d.label }).first().evaluate((b) => b.click()); await q.waitForURL(new RegExp(d.to ? 'lab/house\\.html\\?room=' + d.to : 'index\\.html\\?room=' + d.page)); if (d.to) await q.locator('#pb-flat img').waitFor();
  } finally { await v.close(); }
});
test('the Society room is for members and Penelope’s for testers, by every way in; everyone else is turned away, and nobody goes round in circles', async () => {
  assert.equal(HOUSE.rooms.society.open, 'society'); assert.equal(HOUSE.rooms.penelope.open, 'penelope'); assert.equal(HOUSE.rooms.attic.open, true);
  for (const [who, keep, may] of [['a visitor', HOLDER, []], ['a member', MEMBER(false), ['society']], ['a tester', MEMBER(true), ['society', 'penelope']]]) for (const room of ['society', 'penelope']) for (const at of ['/lab/house.html?room=', '/index.html?room=']) {
    const v = await T.visitor(house, 'phone', keep), q = v.page, hops = []; q.on('framenavigated', (f) => { if (f === q.mainFrame()) hops.push(f.url()); });
    try {
      await q.goto(at + room, { waitUntil: 'commit' }); if (may.includes(room)) { await at3d(q, room); if (room === 'penelope') { await q.locator('.pb-card').waitFor(); assert.match(await q.locator('.pb-card').textContent(), /beta tester/); } }
      else { await q.waitForTimeout(9000); assert.ok(await q.evaluate((r) => !(window.__pb && window.__pb.current && window.__pb.current() === r) && !(window.PeculiariumRooms && window.PeculiariumRooms.current() === r), room), who + ' got into ' + room + ' by ' + at); }
      assert.ok(hops.length <= 4, who + ': ' + hops.join(' > ')); assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  }
});
test('the plate in the hall and the red door on the landing walk a member and a tester through, and back out again', async () => {
  const v = await T.visitor(house, 'phone', MEMBER(true)), q = v.page, by = async (k, to) => { await q.evaluate((k) => { const x = document.querySelector('.pb-card .x'); if (x) x.click(); window.__pb.use(k); }, k); await q.waitForFunction((r) => window.__pb.current() === r && !window.__pb.busy(), to, { timeout: 90000 }); };
  try {
    await q.goto(PAGE + '&room=hall' + NIGHT); await ready(q, 'hall'); await by('plate', 'society'); assert.equal((await q.evaluate(() => window.__pb.on())).candle, 1, 'the candles are always lit before anyone arrives');
    await q.evaluate(() => { document.getElementById('pb-say').textContent = ''; window.__pb.use('ppdoor'); }); assert.match(await q.locator('#pb-say').textContent(), /Only Petunia/); await by('door', 'hall');
    // the lantern on the side of the cabinet: a finger on its glass button, from where you stand as you come in
    assert.equal(await q.evaluate(() => { const P = window.__pb, V = P.camera.position.constructor; P.stand(0.9, 2.4, 1.5, -2.7, 0); P.under(0, 0); const b = P.boxes().find((b) => b.id === 'press').box.getCenter(new V()).project(P.camera); return P.under((b.x + 1) / 2 * innerWidth, (1 - b.y) / 2 * innerHeight); }).then((o) => (o && (o.id || o.k)) || o), 'press'); await by('press', 'society'); await by('door', 'hall'); await by('stairs', 'land'); await by('penny', 'penelope');
    await q.evaluate(() => { const x = document.querySelector('.pb-card .x'); if (x) x.click(); window.__pb.use('casewall'); }); const now = await q.evaluate(() => window.PecPenelope.now()[3]); assert.ok((await q.locator('.pb-card').textContent()).includes(now)); await by('door', 'land'); await by('ladder', 'attic'); await by('hatchdown', 'land');
    assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('Penelope’s sun: in at her south window at noon, across the boards, and gone at night and under cloud', async () => {
  const v = await T.visitor(house, 'phone', { ...MEMBER(true), 'pec-beta-told-penelope': '1' }), q = v.page, go = async (w) => { await q.goto(PAGE + '&room=penelope' + w); await ready(q, 'penelope'); return q.evaluate(() => { let n = 0; for (let x = -2.2; x < 2.2; x += 0.05) for (let y = -1.6; y < 1.6; y += 0.05) n += (window.__pb.sunAt(x, y, 0.02) || 0) + (window.__pb.sunAt(x, y, 0.55) || 0); return { ...window.__pb.state().sun, n }; }); };
  try {
    assert.ok(HOUSE.rooms.penelope.sun && HOUSE.rooms.penelope.sun.tops); for (const r of ['society', 'attic']) assert.equal(HOUSE.rooms[r].sun, undefined, r + ' has no window for it');
    const noon = await go('&hourt=2026-12-29T12:00&skyt=2026-12-29T12:00&wx=0,0'); assert.ok(noon.k > 0.4 && noon.n > 5, JSON.stringify(noon)); assert.equal((await go('&hourt=2026-12-29T12:00&skyt=2026-12-29T12:00&wx=3,100')).k, 0, 'overcast'); assert.equal((await go(NIGHT + '&wx=0,0')).k, 0, 'night');
    assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('the three rooms say what their picture rooms say', () => {
  const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8'), mine = fs.readFileSync(path.join(ROOT, 'assets/house3d/house.js'), 'utf8'), body = (n) => { const i = src.indexOf('\n  function ' + n + '(L) {'), j = src.indexOf('\n  }\n', i); return src.slice(i, j); };
  for (const [room, allowed] of [['society', ['The roll. The ink’s still wet.']], ['attic', []], ['penelope', []]]) { const lines = [...body(room).matchAll(/(?:say\(|pick\('[^']*', \[)((?:'(?:[^'\\]|\\.)*'(?:, )?)+)/g)].flatMap((m) => [...m[1].matchAll(/'((?:[^'\\]|\\.)*)'/g)].map((x) => x[1])).filter((l) => l.length > 12); assert.ok(lines.length > 12, room + ' ' + lines.length); assert.deepEqual(lines.filter((l) => !mine.includes(l) && !allowed.includes(l)), [], room); }
});
test('the office under Archway Street, 1871 and today: her lamp is lit when you come in, the light down the tunnel has no switch, and the words are the picture rooms’', async () => {
  await p.evaluate(() => ['refuge1871', 'refuge'].forEach((r) => localStorage.removeItem('pec-lights3-' + r)));      // (an earlier test's choice of lamps)
  await open('refuge1871'); assert.equal(await p.evaluate(() => window.__pb.state().on.lamp), 1); await p.evaluate(() => window.__pb.use('lamp')); assert.equal(await p.evaluate(() => window.__pb.state().on.lamp), 0); await p.evaluate(() => window.__pb.use('lamp'));
  await open('refuge'); const on = await p.evaluate(() => window.__pb.state().on); assert.deepEqual([on.lamp, on.stove, on.far, on.wall], [1, 1, 1, 0]); assert.equal(await p.locator('#pb-lamp-far').count(), 0); assert.equal(await p.locator('#pb-lamp-wall').count(), 1);
  await p.evaluate(() => window.__pb.use('bulb')); assert.equal(await p.evaluate(() => window.__pb.state().on.wall), 1); await p.evaluate(() => window.__pb.use('stove')); assert.equal(await p.evaluate(() => window.__pb.state().on.stove), 0);
  const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8'), mine = fs.readFileSync(path.join(ROOT, 'assets/house3d/house.js'), 'utf8'), i = src.indexOf('\n  function refugeCommon('), j = src.indexOf('\n  function street1871(', i), said = [...src.slice(i, j).matchAll(/'((?:[^'\\]|\\.)*)'/g)].map((m) => m[1]).filter((l) => l.length > 24 && /[.?]$/.test(l));
  assert.ok(said.length > 24, 'lines found: ' + said.length); assert.deepEqual(said.filter((l) => !mine.includes(l)), []); assert.deepEqual(her.seen.errors, []);
});
test('the way through 1871: the clearing’s door into the office, up the steps to the street, and back; today’s office opens onto the hall', async () => {
  const v = await T.visitor(house, 'phone', { ...HOLDER, 'pec-curator': '1' }), q = v.page, go = (r) => q.evaluate((r) => window.PeculiariumRooms.go(r), r);
  try {
    await q.goto(PAGE + '&room=refuge1871' + NIGHT); await ready(q, 'refuge1871'); await q.evaluate(() => window.__pb.use('steps')); await q.waitForURL(/index\.html\?room=street1871/, { timeout: 40000 });
    await q.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'street1871', null, { timeout: 60000 }); await go('refuge1871'); await q.waitForURL(/house\.html\?room=refuge1871&from=steps/, { timeout: 40000 }); await ready(q, 'refuge1871');
    await q.evaluate(() => window.__pb.use('wayback')); await q.waitForURL(/index\.html\?room=beyond/, { timeout: 40000 }); await q.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'beyond', null, { timeout: 60000 }); await go('refuge1871'); await q.waitForURL(/house\.html\?room=refuge1871&from=wayback/, { timeout: 40000 });
    await q.goto(PAGE + '&room=refuge' + NIGHT); await ready(q, 'refuge'); await q.evaluate(() => window.__pb.use('wayback')); await ready(q, 'hall'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('Celandine’s kitchen is open to a visitor with the house key: no note, and its door leads to the hall, because the 1871 street is still shut to them', async () => {
  for (const extra of ['', '&flat=1']) {
    const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
    try {
      await q.goto('/index.html?room=celkitchen', { waitUntil: 'commit' }); await at3d(q, 'celkitchen'); await q.waitForTimeout(800); assert.equal(await q.locator('.pb-card').filter({ hasText: 'Not released' }).count(), 0);
      if (!extra) { await q.evaluate(() => window.__pb.use('door')); await ready(q, 'hall'); const s = await q.evaluate(() => window.__pb.state().at); assert.ok(s[1] > 2, 'just inside the baize door: ' + s); }
      else { await q.goto(PAGE + '&room=celkitchen' + extra); const b = q.locator('button.door'); await b.waitFor({ timeout: 20000 }); assert.equal(await b.textContent(), 'The door to the hall'); await b.click(); await q.waitForURL(/house\.html\?room=hall&from=baize/, { timeout: 40000 }); }
      assert.deepEqual(v.seen.errors, []);
    } finally { await v.close(); }
  }
});
test('Celandine’s kitchen, 1871: her fire, lamp and candles are lit when you come in, every picture-room line is there, and the door leads to the 1871 street and back', async () => {
  await p.evaluate(() => localStorage.removeItem('pec-lights3-celkitchen')); await open('celkitchen'); assert.deepEqual(await p.evaluate(() => { const o = window.__pb.state().on; return [o.fire, o.lamp, o.candle]; }), [1, 1, 1]);
  for (const s of ['fire', 'lamp', 'candle']) { await p.evaluate((s) => window.__pb.use(s), s); assert.equal(await p.evaluate((s) => window.__pb.state().on[s], s), 0, s); await p.evaluate((s) => window.__pb.use(s), s); assert.equal(await p.evaluate((s) => window.__pb.state().on[s], s), 1, s); }
  const src = fs.readFileSync(path.join(ROOT, 'assets/rooms.js'), 'utf8'), mine = fs.readFileSync(path.join(ROOT, 'assets/house3d/house.js'), 'utf8'), i = src.indexOf('\n  function celkitchen(L) {'), said = [...src.slice(i, src.indexOf('\n  }\n', i)).matchAll(/'((?:[^'\\]|\\.)*)'/g)].map((m) => m[1]).filter((l) => l.length > 24 && /[.?”]$/.test(l));
  assert.ok(said.length > 28, 'lines found: ' + said.length); assert.deepEqual(said.filter((l) => !mine.includes(l)), []); assert.deepEqual(her.seen.errors, []);
  const v = await T.visitor(house, 'phone', { ...HOLDER, 'pec-curator': '1' }), q = v.page;
  try {
    await q.goto(PAGE + '&room=celkitchen' + NIGHT); await ready(q, 'celkitchen'); await q.evaluate(() => window.__pb.use('door')); await q.waitForURL(/index\.html\?room=street1871/, { timeout: 40000 }); await q.waitForFunction(() => window.PeculiariumRooms && window.PeculiariumRooms.current() === 'street1871', null, { timeout: 60000 });
    await q.evaluate(() => window.PeculiariumRooms.go('celkitchen', 'door')); await q.waitForURL(/house\.html\?room=celkitchen&from=door/, { timeout: 40000 }); await ready(q, 'celkitchen'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the morning sun in Celandine’s kitchen: on the floor by the dresser in June, on the sink wall in winter, never through the hearth, and gone by the afternoon', async () => {
  const day = (t) => '&hourt=' + t + '&skyt=' + t + '&wx=0,0', sun = () => p.evaluate(() => window.__pb.state().sun), at = (x, y, z) => p.evaluate((q) => window.__pb.sunAt(...q), [x, y, z]), lit = () => p.evaluate(() => { let n = 0; for (let x = -2.3; x < 2.3; x += 0.15) for (let y = -2.3; y < 1.7; y += 0.15) if (window.__pb.sunAt(x, y, 0.006)) n++; return n; });
  assert.ok(HOUSE.rooms.celkitchen.sun.tops); await open('celkitchen', day('2026-06-21T07:30') + '&sunat=23.4,81'); const june = await lit(); assert.ok(june > 15 && june < 90, 'spots of floor in the sun in June: ' + june);
  await open('celkitchen', day('2026-12-29T09:30') + '&sunat=17.3,144'); const wall = await p.evaluate(() => { let n = 0; for (let x = -2.3; x < -0.4; x += 0.1) for (let z = 1; z < 2; z += 0.1) if (window.__pb.sunAt(x, -2.38, z)) n++; return n; }); assert.ok(wall > 4, 'spots of the sink wall in the sun: ' + wall); assert.equal(await at(1.7, 1.0, 0.006), 0);
  await open('celkitchen', day('2026-12-29T13:30')); assert.ok((await sun()).k < 0.01, 'the sun has gone round to the south-west'); assert.deepEqual(her.seen.errors, []);
});
/* Petunia's kitchen and its pantry (31 Dec 2026) */
const KQ = (t, x = '&lodger=none') => '&hourt=' + t + '&skyt=' + t + x, said = (q = p) => q.locator('#pb-say').textContent(), use = (k, q = p) => q.evaluate((k) => window.__pb.use(k), k);
test('Petunia’s kitchen says what the picture kitchen says, and everything on its table and worktops has a line and a place', () => {
  const K = inHouse('KITCHEN'), S = inRooms('SPREAD'), took = inRooms('TAKE'), R = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/kitchen-baked/room.json'), 'utf8')), P = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/pantry-baked/room.json'), 'utf8'));
  assert.deepEqual(Object.keys(K.spread).filter((k) => !/2$/.test(k)), Object.keys(S), 'the picture kitchen’s spreads'); assert.deepEqual(Object.keys(K.spread).filter((k) => /2$/.test(k)), ['morning2', 'midday2', 'afternoon2', 'evening2', 'night2'], 'and the weird Victorian ones, in 3D only'); for (const k in K.spread) assert.ok(R.loose['spread-' + k], k); for (const k in S) { assert.equal(K.spread[k][0], S[k]); assert.equal(K.spread[k][1], took[k]); assert.ok(R.loose['spread-' + k], k); }
  assert.deepEqual(K.dw, inRooms('DW')); assert.deepEqual(K.bells, inRooms('BELLS')); assert.deepEqual(K.dwdown, inRooms('DW_DOWN')); assert.equal(K.bells.length, 9);
  for (const a in K.sets) { assert.equal(K.sets[a].length, a === 'slate' ? 5 : 3, a); K.sets[a].forEach((s, i) => { assert.ok((a === 'slate' ? P : R).loose[a + '-' + i], a + '-' + i); assert.ok(s[0].length > 5 && s[1].length > 20); }); }
  assert.equal(K.ice.length, 3); K.ice.forEach((set, n) => { assert.ok(fs.existsSync(path.join(ROOT, `assets/rooms/icebox-electric-${n}.webp`))); assert.ok(set.length > 8); set.forEach(([k, b]) => { assert.ok(K.things[k], k); assert.ok(fs.existsSync(path.join(ROOT, `assets/3d/ice-${k}.glb`)), k); assert.ok(b[0] >= 0 && b[2] <= 900 && b[1] >= 0 && b[3] <= 1300 && b[2] > b[0], k + ' ' + b); }); assert.ok(set.some(([k]) => k === 'heart'), 'the heart is always in: the sampler says so'); });
  K.baskets.forEach(([w, h, m], n) => { assert.ok(K.things['basket' + n]); [`assets/rooms/icebox-left-basket${n}.webp`, `assets/3d/ice-basket${n}.glb`].forEach((f) => assert.ok(fs.existsSync(path.join(ROOT, f)), f)); assert.ok(450 - m > 118 && 450 - m + w < 782, 'the basket hangs inside the box'); }); assert.ok(Object.keys(K.left).length % K.baskets.length);
  assert.ok(Object.keys(K.left).length % 3, 'leftovers and sets don’t come round together'); Object.entries(K.left).forEach(([k, [w, h, m]]) => { assert.ok(K.things[k], k); [`assets/rooms/icebox-left-${k}.webp`, `assets/3d/ice-${k}.glb`].forEach((f) => assert.ok(fs.existsSync(path.join(ROOT, f)), f)); assert.ok(270 - m >= 118 && h < 190, k + ' fits under the freezing box'); K.ice.forEach((set) => set.forEach(([o, b]) => assert.ok(b[1] > 465 || b[3] < 300 || b[0] >= 270 - m + w - 14, k + ' stands clear of ' + o))); });
  assert.ok(!/\bpump\b/i.test(JSON.stringify(K)), 'the pump is gone');
});
test('Celandine’s ice cupboard opens: two sets of 1871 things, each with its words, its place and a model to turn', async () => {
  const C = inHouse('CUP'); assert.equal(C.sets.length, 2);
  C.sets.forEach((set, n) => { assert.ok(fs.existsSync(path.join(ROOT, `assets/rooms/icecup-${n}.webp`))); assert.ok(set.length >= 7 && set.some(([k]) => k === 'ice')); set.forEach(([k, b]) => { assert.ok(C.things[k], k); assert.ok(fs.existsSync(path.join(ROOT, `assets/3d/ice-${k}.glb`)), k); assert.ok(b[0] >= 0 && b[2] <= 900 && b[1] >= 0 && b[3] <= 1300 && b[2] > b[0], k + ' ' + b); }); });
  assert.ok(!/[—]/.test(JSON.stringify(C)), 'no long dashes');
  for (const n of [0, 1]) { await open('celkitchen', KQ('2027-01-02T12:00', '&lodger=none&ice=' + n)); await use('icebox'); await p.waitForSelector('.pb-ice img'); const at = await p.evaluate(() => [document.querySelector('.pb-ice img').src, document.querySelectorAll('.pb-ice button').length]); assert.ok(at[0].includes('icecup-' + n)); assert.equal(at[1], C.sets[n].length); await p.locator('.pb-ice button').first().click(); await p.waitForSelector('.pb-ice-hand canvas', { timeout: 20000 }); assert.ok((await p.locator('.pb-card').textContent()).includes(C.things[C.sets[n][0][0]][0])); }
});
test('what is on the kitchen table goes by the hour, the worktops by the day, and the icebox twice a week', async () => {
  const seen = async (t) => { await open('kitchen', KQ(t)); return p.evaluate(() => ['spread', 'hoosier', 'tea', 'drain'].map((a) => window.__pb.shown(a))); };
  const m = await seen('2026-12-31T08:00'), e = await seen('2026-12-31T20:00'), next = await seen('2027-01-01T08:00'), sat = await seen('2027-01-02T19:00');
  assert.match(m[0], /^spread-morning/); assert.match(e[0], /^spread-evening/); assert.equal(sat[0], 'spread-saturday'); assert.equal(m[0], 'spread-morning2', 'a Victorian day'); assert.notEqual(m[0], next[0]); assert.deepEqual(m.slice(1), e.slice(1)); for (const i of [1, 2, 3]) assert.notEqual(m[i], next[i]);
  const ice = async (t) => { await open('kitchen', KQ(t)); await use('icebox'); const s = (await p.locator('.pb-ice img').evaluateAll((L) => L.map((x) => x.getAttribute('src')))).join(' '); assert.equal(s.split(' ').length, 3, 'the box, its leftovers, its vegetables'); await p.keyboard.press('Escape'); return s; };
  const a = await ice('2026-12-28T12:00'), b = await ice('2026-12-30T12:00'), c = await ice('2026-12-31T12:00'), d = await ice('2027-01-04T12:00'); assert.equal(a, b); assert.notEqual(b, c); assert.notEqual(c, d);
  await open('kitchen', KQ('2026-12-31T12:00')); await use('icebox'); await p.locator('.pb-ice img').first().waitFor(); await p.locator('.pb-ice button[aria-label*="heart" i]').click(); assert.match(await p.locator('.pb-card').textContent(), /heart/i); await p.locator('.pb-ice-hand canvas').waitFor({ timeout: 20000 }); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('the kitchen’s cookbooks: Celandine’s, Petunia’s and the new ones, with the anatomy book among them, on a shelf you can tap', async () => {
  await open('kitchen', KQ('2026-12-31T12:00') + '&at=table'); await use('cookbooks'); await p.locator('.ps-book').first().waitFor({ timeout: 20000 }); const titles = await p.locator('.ps-book b').allTextContents();
  assert.ok(titles.length >= 20); for (const w of [/Culpeper/, /Glasse/, /Beeton/, /Farmer/, /Gray, Anatomy/, /16\d\d/, /17\d\d/, /18\d\d/, /19\d\d/]) assert.ok(titles.some((x) => w.test(x)), String(w));
  assert.equal(await p.locator('.ps-book a[href*="hathitrust"]').count(), 1); await p.locator('.ps-book', { hasText: 'Beeton' }).click(); assert.match(await p.locator('.ps-book.on').textContent(), /feet in the crust.*Gutenberg/s);
  assert.deepEqual(her.seen.errors, []);
});
test('the kitchen works: the range and the cat, the kettle, two taps and the plug, the heater, the dumbwaiter, the bells', async () => {
  await p.evaluate(() => ['pec-kitchen', 'pec-lights3-kitchen'].forEach((k) => localStorage.removeItem(k))); await open('kitchen', KQ('2026-12-31T19:00')); const shown = (a) => p.evaluate((a) => window.__pb.shown(a), a);
  assert.equal(await shown('cat'), 'cat-up'); await use('kettle'); assert.match(await said(), /Cold|Nothing boils/); await use('range'); assert.equal(await shown('cat'), 'cat-down'); await use('kettle'); assert.match(await said(), /On to boil/); await use('range'); assert.equal(await shown('cat'), 'cat-up'); await use('cat'); assert.equal(await shown('cat'), 'cat-down');
  await use('tapcold'); await p.waitForFunction(() => JSON.parse(localStorage.getItem('pec-kitchen') || '{}').sink === 1, null, { timeout: 15000 }); await use('taphot'); assert.match(await said(), /full|floor/i); await use('sink'); await p.waitForFunction(() => !JSON.parse(localStorage.getItem('pec-kitchen')).sink);
  await use('geyser'); assert.equal(await p.evaluate(() => !!JSON.parse(localStorage.getItem('pec-kitchen')).gey), true); await use('bell8'); assert.ok((await said()).length > 20);
  await use('dumbwaiter'); assert.equal(await p.locator('.pb-card ul button').count(), 7); await p.keyboard.press('Escape'); assert.deepEqual(her.seen.errors, []);
});
test('the tentacle can be fed: every table has three things it will eat, all of them have a picture and words, and three meals earn the rent', async () => {
  const src = fs.readFileSync(path.join(ROOT, 'assets/house3d/house.js'), 'utf8'), at = src.indexOf('const KITCHEN = {'), K = new Function(src.slice(at, src.indexOf('\n};', at) + 3) + '; return KITCHEN;')(), T_ = K.tidbits, py = fs.readFileSync(path.join(ROOT, 'tools/props_tidbits.py'), 'utf8'), names = [...py.slice(py.indexOf('ALL = dict('), py.indexOf('NAMES = list')).matchAll(/(\w+)=/g)].map((m) => m[1]);
  assert.deepEqual(names, T_.sheet, 'the sheet of pictures is in the same order as the tool that draws it'); assert.deepEqual(Object.keys(T_.of).sort(), Object.keys(K.spread).sort(), 'every table');
  for (const [k, L] of Object.entries(T_.of)) { assert.ok(L.filter((id) => T_.say[id][1]).length >= 3, k + ' has three things it will take'); for (const id of L) { assert.ok(T_.sheet.includes(id)); assert.ok(T_.say[id][2].length > 10); } } for (const id of Object.keys(T_.rent)) assert.ok(T_.sheet.includes(id));
  const v = await T.visitor(house, 'phone', { ...HOLDER }), q = v.page;
  try {
    await q.goto(PAGE + '&room=kitchen' + KQ('2026-12-31T20:30', '&lodger=drain')); await ready(q, 'kitchen'); await q.waitForFunction(() => window.__pb.boxes().some((b) => b.k === 'drainarm'), null, { timeout: 20000 });
    let n = 0; for (const what of ['jellied eel', 'pigeon', 'forcemeat', 'pie']) { await q.waitForFunction((n) => { if (document.querySelector('.pb-card')) return true; window.__pb.use('drainarm'); return !!document.querySelector('.pb-card'); }, n, { timeout: 20000, polling: 300 }); await q.locator('.pb-card .pick button', { hasText: what }).click(); if (what !== 'jellied eel') n++; await q.waitForFunction((n) => (JSON.parse(localStorage.getItem('pec-kitchen') || '{}').fed || 0) === n, n, { timeout: 20000 }); }
    await q.waitForFunction(() => window.__pb.boxes().some((b) => b.k === 'rent'), null, { timeout: 20000 }); assert.deepEqual(await q.evaluate(() => JSON.parse(localStorage.getItem('pec-rent'))), ['spoon']); await q.waitForFunction(() => !window.__pb.boxes().some((b) => b.k === 'drainarm'), null, { timeout: 20000 }); 
    // the spoon stays where it was left till somebody picks it up, this visit or the next; then it is in the dresser
    assert.equal(await q.evaluate(() => JSON.parse(localStorage.getItem('pec-kitchen')).lying), 'spoon'); await q.goto(PAGE + '&room=kitchen' + KQ('2026-12-31T20:30')); await ready(q, 'kitchen'); await q.evaluate(() => window.__pb.use('dresser')); assert.equal(await q.locator('.pb-card').count(), 0, 'nothing in the drawer yet: she talks about the china');
    await q.evaluate(() => window.__pb.use('rent')); assert.match(await q.locator('#pb-say').textContent(), /Straight into the drawer/); await q.waitForFunction(() => !window.__pb.boxes().some((b) => b.k === 'rent'), null, { timeout: 20000 }); await q.evaluate(() => window.__pb.use('dresser')); assert.match(await q.locator('.pb-card').textContent(), /teaspoon/); await q.keyboard.press('Escape'); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('the tentacle chooses a cookbook: real books off her shelf, held open at a page, with a link to read it; then it goes back', async () => {
  const src = fs.readFileSync(path.join(ROOT, 'assets/house3d/house.js'), 'utf8'), at = src.indexOf('const KITCHEN = {'), K = new Function(src.slice(at, src.indexOf('\n};', at) + 3) + '; return KITCHEN;')(), shelves = fs.readFileSync(path.join(ROOT, 'assets/shelves.js'), 'utf8');
  for (const [book, page, url, words] of K.tidbits.books) { assert.ok(shelves.includes(JSON.stringify(book) + ': ["url", "' + url + '"]'), book + ' is on the shelf, with the same link'); assert.ok(page && words); }
  const v = await T.visitor(house, 'phone', { ...HOLDER }), q = v.page, card = () => q.waitForFunction(() => { if (document.querySelector('.pb-card')) return true; window.__pb.use('drainarm'); return !!document.querySelector('.pb-card'); }, null, { timeout: 20000, polling: 300 });
  try {
    await q.goto(PAGE + '&room=kitchen' + KQ('2026-12-31T20:30', '&lodger=drain&page=5')); await ready(q, 'kitchen'); await q.waitForFunction(() => window.__pb.boxes().some((b) => b.k === 'drainarm'), null, { timeout: 20000 }); await card(); await q.locator('.pb-card .pick button', { hasText: 'Ask what it would like' }).click();
    await q.waitForFunction(() => /request/.test((document.querySelector('.pb-card') || {}).textContent || ''), null, { timeout: 20000 }); assert.match(await q.locator('.pb-card').textContent(), /Collared Eel.*Beeton/s); assert.equal(await q.locator('.pb-card a.go').getAttribute('href'), 'https://www.gutenberg.org/ebooks/10136'); await q.locator('.pb-card .pick button').click(); await q.waitForTimeout(600);
    await card(); assert.match(await q.locator('.pb-card').textContent(), /Something for the Lodger/); assert.equal(await q.locator('.pb-card .pick button', { hasText: 'Ask what it would like' }).count(), 0, 'once a visit'); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('something comes up the kitchen’s floor drain now and then, and goes back down when you tap it; a hand off the table goes to the Lodger', async () => {
  const v = await T.visitor(house, 'phone', { ...HOLDER, 'pec-kitchen': { sink: 1 } }, { reducedMotion: 'no-preference' }), q = v.page, has = (k) => q.evaluate((k) => window.__pb.boxes().some((b) => b.k === k), k);
  try {
    await q.goto(PAGE + '&room=kitchen' + KQ('2026-12-31T19:00', '&lodger=drain')); await ready(q, 'kitchen'); await q.waitForFunction(() => window.__pb.boxes().some((b) => b.k === 'drainarm'), null, { timeout: 20000 }); await use('drainarm', q); await q.locator('.pb-card .pick button', { hasText: 'Nothing' }).click(); await q.waitForFunction(() => !window.__pb.boxes().some((b) => b.k === 'drainarm'), null, { timeout: 20000 });
    await q.goto(PAGE + '&room=kitchen' + KQ('2026-12-31T19:00', '&lodger=sink')); await ready(q, 'kitchen'); await use('sink', q); await q.waitForFunction(() => (JSON.parse(localStorage.getItem('pec-lodger-took') || '[]')).length === 1); assert.equal(await has('drainarm'), false); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the way through: hall, baize door, kitchen, pantry and back; the pantry’s other door leads to the dining room, and that to the hall; the back door leads to the yard', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try {
    await q.goto('/index.html?room=kitchen', { waitUntil: 'commit' }); await at3d(q, 'kitchen'); await use('pantryplate', q); await ready(q, 'pantry'); await use('diningdoor', q); await ready(q, 'dining'); await use('gong', q); await use('door', q); await ready(q, 'hall'); await use('diningdoor', q); await ready(q, 'dining'); await use('pantrydoor', q); await ready(q, 'pantry');
    await use('kitchendoor', q); await ready(q, 'kitchen'); assert.ok((await q.evaluate(() => window.__pb.state().at))[0] > 1, 'just inside the pantry’s door'); await use('backdoor', q); await q.waitForURL(/index\.html\?room=out/, { timeout: 40000 }); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('the morning sun in Petunia’s kitchen: in at the east window, across the table or the floor in the morning, gone by the afternoon', async () => {
  const day = (t) => KQ(t) + '&wx=0,0', sun = () => p.evaluate(() => window.__pb.state().sun), lit = (z) => p.evaluate((z) => { let n = 0; for (let x = -2.5; x < 2.5; x += 0.1) for (let y = -2.5; y < 2.5; y += 0.1) if (window.__pb.sunAt(x, y, z)) n++; return n; }, z);
  assert.ok(HOUSE.rooms.kitchen.sun.tops); await open('kitchen', day('2026-06-21T07:30') + '&sunat=23.4,81'); const june = [await lit(0.006), await lit(0.87)]; assert.ok(june[0] + june[1] > 20, 'June: ' + june);
  await open('kitchen', day('2026-12-29T13:30')); assert.ok((await sun()).k < 0.01, 'round to the south-west'); assert.deepEqual(her.seen.errors, []);
});
test('if the 3D gives out part way, the pictures take over', async () => {
  const v = await T.visitor(house, 'phone', HOLDER), q = v.page;
  try { await q.goto(PAGE); await ready(q, 'parlor'); await q.evaluate(() => window.__pb.renderer.getContext().getExtension('WEBGL_lose_context').loseContext()); await q.locator('#pb-flat img').waitFor(); assert.match(await q.locator('#pb-say').textContent(), /pictures/); } finally { await v.close(); }
});
test('Petunia stands under her dust sheet in her own rooms, and answers', async () => {
  const v = await T.visitor(house, 'phone', Object.assign({ 'pec-curator': '1' }, HOLDER)), q = v.page;
  try { await q.goto('/index.html?room=private'); await picture(q, 'private'); const b = q.locator('.rm-hot[aria-label="Petunia, under a dust sheet"]'); await b.waitFor({ state: 'attached' }); await q.waitForFunction(() => { const i = document.querySelector('.rm-sheeted img'); return i && i.naturalWidth > 0; });
    const was = await q.locator('.rm-sheeted img').getAttribute('src'); await b.evaluate((e) => e.click()); await q.waitForTimeout(300); assert.notEqual(await q.locator('.rm-sheeted img').getAttribute('src'), was); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []); } finally { await v.close(); }
});

test('the glasshouse: watering, seeds that come up, the lantern for the tunnels, the great arm, and what the old one kept', async () => {
  const day = Math.floor(Date.now() / 864e5), v = await T.visitor(house, 'phone', { ...HOLDER, 'pec-glass': { f: day, sown: [[3, day - 5]] } }), q = v.page, say = () => q.locator('#pb-say').textContent(), use = (k) => q.evaluate((k) => window.__pb.use(k), k);
  try {
    await q.goto('/index.html?room=glass', { waitUntil: 'commit' }); await at3d(q, 'glass'); await use('can'); assert.equal((await T.saved(q, 'pec-glass')).w, day); await use('can'); assert.match(await say(), /plenty/); await use('bonemeal'); assert.match(await say(), /Fed already/);
    await use('tray'); assert.match(await say(), /foxglove/); await use('cabinet'); assert.equal(await q.locator('.pb-card .pick button').count(), inRooms('SEEDS').length); assert.match(await q.locator('.pb-card').textContent(), /Foxglove \(up and growing\)/);
    await q.locator('.pb-card .pick button').first().click(); await q.locator('.pb-card .pick button').first().click(); assert.deepEqual((await T.saved(q, 'pec-glass')).sown, [[3, day - 5], [0, day]]); assert.match(await say(), /when the mandrake comes up/);
    await use('lantern'); assert.equal(await q.evaluate(() => localStorage.getItem('pec-lantern')), null, 'the first tap only tells you about it'); await use('lantern'); assert.equal(await q.evaluate(() => localStorage.getItem('pec-lantern')), '1');
    for (const k of ['arm', 'tentacle', 'mandrake', 'ferns', 'vent', 'foxglove']) { await q.evaluate(() => { document.getElementById('pb-say').textContent = ''; }); await use(k); assert.ok((await say()).length > 10, k); }
    assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('the glasshouse sun comes in through the glass and the roof, past the house’s own walls; the garden follows the year', async () => {
  const at = (t, x = '') => '&hourt=' + t + '&skyt=' + t + '&wx=0,0' + x, lit = () => p.evaluate(() => { let n = 0; for (let x = -1.2; x < 1.9; x += 0.1) for (let y = -1.4; y < 1.3; y += 0.1) n += window.__pb.sunAt(x, y, 0.02) === 1 ? 1 : 0; return n; }), sun = () => p.evaluate(() => window.__pb.state().sun);
  assert.ok(HOUSE.rooms.glass.sun.all && HOUSE.rooms.glass.sun.tops); await open('glass', at('2026-06-21T14:00')); const june = await lit(); assert.ok(june > 60, 'June, early afternoon: ' + june); await open('glass', at('2026-06-21T07:30')); assert.ok(await lit() < june / 2, 'the kitchen wing keeps the early sun out');
  await open('glass', at('2026-12-29T12:30')); assert.ok((await sun()).k > 0.3); await open('glass', at('2026-12-29T21:00')); assert.equal((await sun()).k, 0);
  for (const s of ['bare', 'spring', 'summer', 'autumn', 'snow']) { await open('glass', at('2026-12-29T12:30', '&season=' + s)); await p.waitForFunction(() => window.__pb.garden() >= 7, null, { timeout: 20000 }); }
  await open('kitchen'); assert.equal(await p.evaluate(() => window.__pb.garden()), 0); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('the dining room: laid for ten, the gong, Lord Byron, the lamps, and a door at each end', async () => {
  await open('dining', NIGHT); const use = (k) => p.evaluate((k) => { document.getElementById('pb-say').textContent = ''; window.__pb.use(k); }, k), say = () => p.locator('#pb-say').textContent();
  for (const k of ['gong', 'peacock', 'places', 'headchair', 'epergne', 'sideboard', 'palm', 'window']) { await use(k); assert.ok((await say()).length > 10, k); }
  const on = () => p.evaluate(() => window.__pb.state().on.gas), was = await on(); await use('gasolier'); assert.notEqual(await on(), was); assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});

/* ---------- the walked stairs, and the windows that open (2 Jan 2027) ---------- */
const climb = (pg) => pg.evaluate(() => window.__pb.climb()), resting = (pg, where) => pg.waitForFunction((w) => { const c = window.__pb && window.__pb.climb(); return c && !c.moving && c.at === w && !window.__pb.busy(); }, where, { timeout: 60000 });
test('the stairs, climbed: hall, half-landing, landing, and down again, with the eye rising on the treads and never a dark; turning round on the half-landing goes back', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), q = v.page;
  try {
    await q.goto('/lab/house.html?stairs=1&room=hall' + NIGHT); await ready(q, 'hall'); await q.evaluate(() => { window.__dark = 0; new MutationObserver(() => { if (document.getElementById('pb-dark').classList.contains('on')) window.__dark++; }).observe(document.getElementById('pb-dark'), { attributes: true }); window.__pb.use('stairs'); });
    await ready(q, 'stairs'); await q.waitForFunction(() => window.__pb.climb().moving, null, { timeout: 20000 }); const ys = []; for (let i = 0; i < 6; i++) { ys.push((await climb(q)).y); await q.waitForTimeout(250); } assert.ok(ys.every((y, i) => !i || y >= ys[i - 1] - 0.05) && ys[5] > ys[0], 'it climbs: ' + ys);
    await resting(q, 'half'); const half = await climb(q); assert.ok(Math.abs(half.y - 3.5) < 0.05, 'eye five feet over the half-landing: ' + half.y); assert.equal((await q.evaluate(() => window.__pb.state())).running, false);
    await q.evaluate(() => window.__pb.go(-1)); await ready(q, 'hall'); await q.evaluate(() => window.__pb.use('stairs')); await ready(q, 'stairs'); await resting(q, 'half');      // backwards from the upper flight is down to the hall
    await q.evaluate(() => window.__pb.go(1)); await ready(q, 'land'); await q.evaluate(() => window.__pb.use('stairs')); await ready(q, 'stairs'); await resting(q, 'half'); await q.evaluate(() => window.__pb.go(1)); await ready(q, 'hall');
    assert.equal(await q.evaluate(() => window.__dark), 0, 'the dissolve, not the dark'); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('the stairs from a keyboard or a screen reader: a flight at a time, each button says where it leads, and calm motion goes at once', async () => {
  await open('stairs', NIGHT + '&stairs=1'); const at = (k) => p.evaluate((k) => { const b = document.querySelector('#pb-list [data-k=' + k + ']'); return b && b.textContent; }, k), press = (k) => p.evaluate((k) => document.querySelector('#pb-list [data-k=' + k + ']').click(), k), told = () => p.locator('#pb-list [role=status]').textContent();
  assert.equal(await at('climbup'), 'Up to the half-landing'); assert.equal(await at('climbdown'), 'Down to the hall'); assert.match(await told(), /foot of the stairs/);
  await press('climbup'); await resting(p, 'half'); assert.equal(await at('climbup'), 'Up to the landing'); assert.match(await told(), /half-landing/); for (const k of ['window', 'cap', 'sconce', 'foot', 'top']) assert.ok(await at(k), k);
  await press('climbup'); await ready(p, 'land'); assert.deepEqual(her.seen.errors, []);
});
test('the stairs are lit as the hall is, and stay shut to visitors; without ?stairs=1 the hall still leads straight to the landing', async () => {
  await open('stairs', '&hourt=2026-12-29T09:00&skyt=2026-12-29T09:00'); const [a, h] = await p.evaluate(() => [window.__pb.on().gas, window.__pb.hours().rooms]); assert.equal(h.stairs, h.hall); assert.equal(a, h.hall); assert.ok(a > 0);
  assert.ok(!HOUSE.rooms.stairs.open); const v = await T.visitor(house, 'phone', { 'pec-housekey': '1' }), q = v.page;
  try { await q.goto('/lab/house.html?still=1&stairs=1&room=hall' + NIGHT); await ready(q, 'hall'); await q.evaluate(() => window.__pb.use('stairs')); await ready(q, 'land'); } finally { await v.close(); }
});
const WINDY = Object.keys(HOUSE.rooms).filter((k) => HOUSE.rooms[k].wind);
test('every window that opens: the sash and the curtains are found in the room, it opens and shuts on a tap, and her old words about it are still there', async () => {
  for (const room of WINDY) {
    await open(room, NIGHT + '&wx=0,0,0,20,' + HOUSE.rooms[room].wind.heading); const w = await p.evaluate(() => window.__pb.wind()); assert.ok(w.sash > 0, room + ': no sash'); assert.equal(w.curtains, (HOUSE.rooms[room].wind.curtains || []).length, room); assert.deepEqual(w.things.filter(([, n]) => !n), [], room);
    await p.evaluate(() => window.__pb.use('window')); assert.equal((await p.evaluate(() => window.__pb.wind())).open, 1, room); await p.evaluate(() => window.__pb.use('window')); assert.equal((await p.evaluate(() => window.__pb.wind())).open, 0, room);
    const old = await p.evaluate(() => { const S = window.__pb.SAY().windowview; document.getElementById('pb-say').textContent = ''; window.__pb.use('windowview'); return [S[1], document.getElementById('pb-say').textContent]; }); assert.ok(typeof old[0] === 'string' || old[0].some((t) => old[1].includes(t)), room + ': ' + old[1]);
  }
  assert.deepEqual(her.seen.errors, []);
});
test('the wind moves the curtains only when the window is open, and in view, and blowing; harder the harder it blows; and rain runs on the glass, shut or open', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), q = v.page, go = async (wx, extra = '') => { await q.goto('/lab/house.html?room=parlor&hourt=2026-12-29T13:00&skyt=2026-12-29T13:00&wx=' + wx + extra); await ready(q, 'parlor'); await q.evaluate(() => { const w = [2.6, -0.1, 1.6], a = [0.3, -0.1, 1.5]; window.__pb.stand(...a, Math.atan2(-(w[0] - a[0]), 0), 0); }); }, W = () => q.evaluate(() => window.__pb.wind());
  try {
    await go('0,0,0,30,0'); await q.waitForTimeout(700); assert.equal((await W()).clock, 0, 'shut: nothing runs'); await q.evaluate(() => window.__pb.windSet(true)); await q.waitForFunction(() => window.__pb.wind().clock > 0.3, null, { timeout: 30000 }); const stiff = (await W()).air.amp;
    await q.evaluate(() => window.__pb.stand(-1.5, -0.1, 1.5, Math.PI / 2, 0)); await q.waitForTimeout(700); const c0 = (await W()).clock; await q.waitForTimeout(900); assert.ok(Math.abs((await W()).clock - c0) < 0.02, 'looking away stops it');
    await go('0,0,0,5,0', '&window=open'); const light = (await W()).air.amp; await go('0,0,0,30,180', '&window=open'); const lee = (await W()).air.amp; assert.ok(light < stiff / 4 && lee < stiff / 3, [light, lee, stiff].join());
    await go('65,100,0,3,0'); await q.waitForFunction(() => { const w = window.__pb.wind(); return w.sheet === 'rain' && w.glass >= 0; }, null, { timeout: 30000 }); assert.equal((await W()).open, 0); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('the library’s and the landing’s windows: only the sash’s own bars go up (the cushions stay put), the book’s leaves riffle in a stiff wind and lie flat again when it is shut, the chain and the pictures knock, and the sun’s patch has the raised sash in it', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), q = v.page, W = () => q.evaluate(() => window.__pb.wind());
  try {
    for (const [room, at] of [['library', [-0.4, -1.3, 1.5, 1.571, 0]], ['land', [0.9, 0.2, 1.5, 1.571, 0]]]) {
      const w = HOUSE.rooms[room].wind; await q.goto('/lab/house.html?room=' + room + '&hourt=2026-12-29T13:00&skyt=2026-12-29T13:00&sunat=35,' + w.heading + '&wx=0,0,0,42,' + w.heading); await ready(q, room); await q.evaluate((a) => window.__pb.stand(...a), at);
      const shut = await W(); assert.equal(shut.sash, 1, room + ': something besides the sash would go up with it'); assert.equal(shut.sunSash, 0, room); assert.ok(shut.leafs.length === 3 && shut.leafs.every((x) => !x), room);
      await q.evaluate(() => window.__pb.windSet(true)); await q.waitForFunction(() => { const x = window.__pb.wind(); return x.open === 1 && x.leafs.some((l) => l > 0.3) && x.knocks > 0; }, null, { timeout: 60000 }); assert.ok((await W()).sunSash > 0.8, room + ': the patch on the floor has the sash still down');
      await q.evaluate(() => window.__pb.windSet(false)); await q.waitForFunction(() => window.__pb.wind().open === 0, null, { timeout: 30000 }); await q.waitForTimeout(400); assert.equal((await W()).sunSash, 0, room);
    }
    assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
});
test('lightning: a near strike draws a forked bolt for half a second and takes it away, a far one only lights the sky, no two are alike, and none for a visitor who wants less motion', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), q = v.page, W = () => q.evaluate(() => window.__pb.wind());
  try {
    await q.goto('/lab/house.html?room=library&hourt=2026-12-29T22:30&skyt=2026-12-29T22:30&wx=3,100,0,5,180'); await ready(q, 'library'); await q.evaluate(() => window.__pb.stand(-0.4, -1.3, 1.5, 1.571, 0.1)); await q.waitForTimeout(700);
    const one = await q.evaluate(() => { window.__pb.strike(0.9); return window.__pb.wind().bolt; }); assert.ok(one && one[2] >= 2, 'no forks'); await q.waitForTimeout(1500); assert.equal((await W()).bolt, null, 'it stayed in the sky');
    const two = await q.evaluate(() => { window.__pb.strike(0.9); return window.__pb.wind().bolt; }); assert.notDeepEqual(one, two); await q.waitForTimeout(1500); await q.evaluate(() => window.__pb.strike(0.2)); const w = await W(); assert.equal(w.bolts, 2); assert.equal(w.struck, 3);
    await q.evaluate(() => window.__pb.stand(0, 0, 1.5, -1.571, 0)); await q.waitForTimeout(700); await q.evaluate(() => window.__pb.strike(0.9)); assert.equal((await W()).bolts, 2, 'nobody is looking out'); assert.deepEqual(v.seen.errors, []);
  } finally { await v.close(); }
  await open('library', NIGHT + '&wx=95,100,0,5,180'); assert.equal(await p.evaluate(() => { window.__pb.strike(0.9); return window.__pb.wind().bolts; }), 0);
});
test('the window’s weather is heard from real recordings: drops lead in rain, still air is silent, gusts then the howl as the wind rises, and every recording is there and credited', async () => {
  const C = JSON.parse(fs.readFileSync(path.join(ROOT, 'assets/house3d/weather/clips.json'), 'utf8')), credits = fs.readFileSync(path.join(ROOT, 'credits.html'), 'utf8'); for (const k in C) { assert.ok(fs.statSync(path.join(ROOT, 'assets/house3d/weather', k + '.mp3')).size > 20000, k); assert.ok(credits.includes('/sounds/' + C[k].from + '/'), 'not credited: ' + k); }
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), q = v.page, hear = async (wx) => { await q.goto('/lab/house.html?room=parlor&hourt=2026-12-29T13:00&skyt=2026-12-29T13:00&wx=' + wx); await ready(q, 'parlor'); await q.mouse.click(5, 300); await q.evaluate(() => window.__pb.windSet(true)); await q.waitForFunction(() => window.__pb.wind().open === 1, null, { timeout: 30000 }); await q.waitForTimeout(2500); return q.evaluate(() => window.__pb.wind().loud); };
  try {
    const rain = await hear('65,100,0,3,0'), still = await hear('0,0,0,4,0'), stiff = await hear('0,0,0,20,0'), gale = await hear('3,100,0,45,0');
    assert.ok(rain.sill > 3 * rain.street && !rain.gust && !rain.howl, JSON.stringify(rain)); assert.ok(Object.values(still).every((x) => x < 0.0004), JSON.stringify(still)); assert.ok(stiff.gust > 0 && !stiff.howl, JSON.stringify(stiff)); assert.ok(gale.howl > 0 && gale.gust > stiff.gust, JSON.stringify(gale)); assert.deepEqual(v.seen.errors, []); assert.deepEqual(v.seen.missing, []);
  } finally { await v.close(); }
});
test('rain and storm are heard through the shut window from the first tap anywhere, much quieter than open, and a severe storm gets through more', async () => {
  const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), q = v.page, shut = async (wx) => { await q.goto('/lab/house.html?room=parlor&hourt=2026-12-29T13:00&skyt=2026-12-29T13:00&wx=' + wx); await ready(q, 'parlor'); await q.touchscreen.tap(206, 330); await q.waitForFunction(() => Object.values(window.__pb.wind().loud || {}).some((x) => x > 0.0004), null, { timeout: 15000 }); const s = await q.evaluate(() => [window.__pb.wind().open, window.__pb.wind().loud]); assert.equal(s[0], 0); return Object.values(s[1]).reduce((a, b) => a + b, 0); };
  try { const rain = await shut('63,100,0,5,0'); await q.evaluate(() => window.__pb.windSet(true)); await q.waitForFunction(() => window.__pb.wind().open === 1); await q.waitForTimeout(1500); const open = Object.values(await q.evaluate(() => window.__pb.wind().loud)).reduce((a, b) => a + b, 0), storm = await shut('95,100,0,42,0'); assert.ok(rain < open / 5, [rain, open].join()); assert.ok(storm > rain * 3, [rain, storm].join()); assert.deepEqual(v.seen.errors, []); } finally { await v.close(); }
});

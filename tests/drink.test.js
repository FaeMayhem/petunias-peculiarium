/* A clear drink (assets/house3d/house.js, drinkBody and nearShot, 29 Dec 2026): the sherry in the parlor and the bottles on the library's bar cart are seen through,
   by way of a small all-round picture taken from where they stand. That picture costs six small drawings of the room, so it must be taken only when the light has
   changed AND a drink is in view, never per frame, and never for a visitor who doesn't look that way. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict');
const T = require('./lib/house');
let house, her, p; const PAGE = '/lab/house.html?still=1', NIGHT = '&hourt=2026-12-28T21:00';
const open = async (room) => { await p.goto(PAGE + '&room=' + room + NIGHT); await p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), room, { timeout: 180000 }); };
const drawn = () => p.evaluate(() => new Promise((ok) => { window.__pb.draw(); requestAnimationFrame(() => requestAnimationFrame(() => ok(window.__pbDrink()))); }));
const face = (key, turn) => p.evaluate(([key, turn]) => { const P = window.__pb, V = P.camera.position.constructor, c = P.boxes().find((b) => b.k === key).box.getCenter(new V()), dir = Math.abs(c.z) > Math.abs(c.x) ? new V(0, 0, -Math.sign(c.z)) : new V(-Math.sign(c.x), 0, 0);
  const e = c.clone().add(dir.multiplyScalar(0.7)); e.y = c.y + 0.2; const d = c.clone().sub(e); P.stand(e.x, -e.z, e.y, Math.atan2(-d.x, -d.z) + turn, Math.atan2(d.y, Math.hypot(d.x, d.z))); }, [key, turn || 0]);
before(async () => { house = await T.open(); her = await T.visitor(house, 'phone', { 'pec-curator': '1' }); p = her.page; }); after(async () => { await her.close(); await house.close(); });

test('the parlor’s sherry: its picture of the room is taken when you first look at it, again only when the light changes, and not while you look away', async () => {
  await open('parlor'); await face('decanter', Math.PI);                                  // back turned to the pier table
  let s = await drawn(); assert.equal(s.pools, 1, 'the decanter and both glasses are one piece of sherry'); assert.equal(s.shots, 0, 'nothing taken while no drink is in view'); assert.equal(s.due, true);
  await face('decanter'); s = await drawn(); assert.deepEqual([s.shots, s.due, s.on], [1, false, 1], 'taken on first sight');
  s = await drawn(); s = await drawn(); assert.equal(s.shots, 1, 'not taken again for a frame with the same light');
  await p.evaluate(() => window.__pb.set('gas', 0)); s = await drawn(); assert.equal(s.shots, 2, 'taken again when a lamp is turned down');
  await face('decanter', Math.PI); await p.evaluate(() => window.__pb.set('gas', 1)); s = await drawn(); assert.deepEqual([s.shots, s.due], [2, true], 'and it waits while you look away');
  assert.deepEqual(her.seen.errors, []); assert.deepEqual(her.seen.missing, []);
});
test('the library’s bar cart: every bottle with a drink in it is drawn the same clear way, from its own paint', async () => {
  await open('library'); await face('amontillado'); const s = await drawn();
  assert.ok(s.pools >= 7, 'the cart’s drinks: ' + s.pools); assert.deepEqual([s.shots, s.on], [1, 1]); assert.deepEqual(her.seen.errors, []);
});

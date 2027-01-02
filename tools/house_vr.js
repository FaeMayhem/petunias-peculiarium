/* A simulated headset for the house's VR (assets/house3d/vr.js): an Oculus Quest 1 made of software (the `iwer` package, Meta's own emulator),
   put into headless Chrome before the page loads. It goes into VR in a room, points, pulls triggers, and saves pictures of what both eyes see.
   Needs: npm install (playwright) and npm install --no-save iwer. Use: node tools/house_vr.js [out folder] [room]
   It proves the logic. It can't tell how fast a real Quest draws the room, or whether the Quest's browser behaves as the emulator does. */
'use strict';
const fs = require('fs'), path = require('path'), { chromium } = require('playwright'), { serve } = require('../tests/lib/server');
const OUT = process.argv[2] || '/home/claude/scratch/vr', ROOM = process.argv[3] || 'parlor', IWER = fs.readFileSync(require.resolve('iwer/build/iwer.min.js'), 'utf8');
const boot = `${IWER}; (() => { const d = new IWER.XRDevice(IWER.oculusQuest1); d.installRuntime({ forceInstall: true }); d.position.set(0, 1.1, 0); d.controllers.right.position.set(0.2, 0.85, -0.3); d.controllers.left.position.set(-0.2, 0.85, -0.3); window.__xrd = d; })();`;
async function simulated(opts = {}) {
  const site = await serve(), real = process.env.CHROME || '/usr/bin/google-chrome';
  const browser = await chromium.launch({ executablePath: fs.existsSync(real) ? real : undefined, args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--mute-audio', '--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1'] });
  const ctx = await browser.newContext({ baseURL: site.url, viewport: { width: 1280, height: 720 }, timezoneId: 'America/New_York', reducedMotion: opts.calm ? 'reduce' : 'no-preference' });
  await ctx.route(u => u.origin !== site.url && /^https?:$/.test(u.protocol), r => r.abort());
  if (!opts.noDevice) await ctx.addInitScript(boot);
  const page = await ctx.newPage(), errors = []; page.on('pageerror', e => errors.push(String(e.stack || e).split('\n').slice(0, 3).join(' | '))); page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|net::ERR_/.test(m.text())) errors.push('console: ' + m.text()); });
  const open = async (room, extra = '') => { await page.goto(`/lab/house.html?room=${room}&vr=1&hourt=2026-12-28T20:00&skyt=2026-12-28T20:00${extra}`); await page.waitForFunction(id => window.__pb && window.__pb.current && window.__pb.current() === id && !window.__pb.busy(), room, { timeout: 90000 }); };
  /* point a hand from where it is at a spot in the room (the page's own metres: x, up, z) and pull its trigger */
  const point = (hand, at) => page.evaluate(([hand, at]) => { const d = window.__xrd, c = d.controllers[hand], h = window.__pbvr.head(), cam = window.__pb.camera, T = cam.parent, V3 = cam.position.constructor, M4 = cam.matrixWorld.constructor, Q = cam.quaternion.constructor; T.updateMatrixWorld(true);
    const dev = [d.position.x - h.x, d.position.y - h.y, d.position.z - h.z], p = new V3(at[0], at[1], at[2]).applyMatrix4(new M4().copy(T.matrixWorld).invert()), o = new V3(c.position.x - dev[0], c.position.y - dev[1], c.position.z - dev[2]);
    const k = new Q().setFromRotationMatrix(new M4().lookAt(o, p, new V3(0, 1, 0))); c.quaternion.set(k.x, k.y, k.z, k.w); }, [hand, at]);
  const pull = async hand => { const n = await page.evaluate(() => window.__pbvr.state.pulls); await page.waitForTimeout(1200); await page.evaluate(h => window.__xrd.controllers[h].updateButtonValue('trigger', 1), hand);
    await page.waitForFunction(n => window.__pbvr.state.pulls > n, n, { timeout: 15000 }).catch(() => console.log('  (the pull was not felt)')); await page.evaluate(h => window.__xrd.controllers[h].updateButtonValue('trigger', 0), hand); await page.waitForTimeout(1200); };
  /* both eyes, as the headset's own picture holds them, caught the moment a frame has been drawn (a screenshot of the page can be a frame behind, or empty) */
  const shot = async name => { fs.mkdirSync(OUT, { recursive: true }); const on = await page.evaluate(() => window.__pbvr && window.__pbvr.state.on);
    if (!on) { await page.waitForTimeout(400); await page.screenshot({ path: path.join(OUT, name + '.png') }); return; }
    const url = await page.evaluate(() => new Promise(done => { let n = 0; window.__pbvr.after = () => { if (++n < 2) return; window.__pbvr.after = null; done(window.__pb.renderer.domElement.toDataURL('image/jpeg', 0.85)); }; }));
    fs.writeFileSync(path.join(OUT, name + '.jpg'), Buffer.from(url.split(',')[1], 'base64')); };
  return { page, errors, open, point, pull, shot, close: async () => { await browser.close(); await site.close(); } };
}
module.exports = { simulated };
if (require.main === module) (async () => {
  const S = await simulated(), { page } = S, log = (k, v) => console.log(k + ':', typeof v === 'string' ? v : JSON.stringify(v));
  try {
    await S.open(ROOM); await page.locator('#pb-vr').waitFor({ timeout: 15000 }); log('button', await page.locator('#pb-vr').textContent());
    await page.locator('#pb-vr').click(); await page.waitForFunction(() => window.__pbvr.state.on && window.__pbvr.head().got, null, { timeout: 20000 }); await page.waitForTimeout(1500);
    log('in', await page.evaluate(() => ({ s: window.__pbvr.state, head: window.__pbvr.head(), at: window.__pb.state().at, eyes: window.__pbvr.eyes().length, way: window.__pb.way(), bg: !!window.__pb.scene.background }))); await S.shot('1-in');
    // the floor, two metres on
    const st = await page.evaluate(() => { const h = window.__pbvr.head(), wy = h.vyaw + h.yaw; return { at: window.__pb.state().at, to: [h.world[0] - Math.sin(wy) * 2, 0, h.world[2] - Math.cos(wy) * 2] }; });
    await S.point('right', st.to); await S.pull('right'); await page.waitForFunction(() => window.__pbvr.state.hops > 0 && !window.__pbvr.walking(), null, { timeout: 40000 }).catch(() => {}); log('walked', await page.evaluate(() => ({ from: null, at: window.__pb.state().at, hops: window.__pbvr.state.hops, walking: window.__pbvr.walking(), head: window.__pbvr.head().world.map(v => +v.toFixed(2)) }))); log('from', st.at); await S.shot('2-walked');
    // a thing: the first tap box with lines that isn't a door
    const thing = await page.evaluate(() => { const r = window.__pb, doors = Object.keys((r.boxes().find(() => 0), {})), b = r.boxes().filter(o => Array.isArray(r.SAY()[o.id][1])).map(o => ({ id: o.id, c: o.box.getCenter(new window.__pb.camera.position.constructor()).toArray(), d: o.box.distanceToPoint(new window.__pb.camera.position.constructor(...window.__pbvr.head().world)) })).sort((a, b) => a.d - b.d); return b[1] || b[0]; });
    await S.point('left', thing.c); await S.pull('left'); await page.waitForTimeout(700); log('tapped ' + thing.id, await page.evaluate(() => ({ said: window.__pbvr.state.said, card: window.__pbvr.card().visible, scale: window.__pbvr.card().scale.toArray().map(v => +v.toFixed(2)) }))); await S.shot('3-card');
    // the belt: words bigger, turn left
    const bt = i => page.evaluate(i => { const m = window.__pbvr.belt(); m.updateMatrixWorld(true); const u = (8 + (i % 4) * 254 + 123) / 1024 - 0.5, v = 0.5 - (8 + Math.floor(i / 4) * 150 + 71) / 352, g = m.geometry.parameters; return m.localToWorld(new m.position.constructor(u * g.width, v * g.height, 0)).toArray(); }, i);
    await S.point('right', await bt(2)); await S.pull('right'); await page.waitForTimeout(500); log('bigger', await page.evaluate(() => ({ card: window.__pbvr.keep().card, scale: window.__pbvr.card().scale.toArray().map(v => +v.toFixed(2)) }))); await S.shot('4-bigger');
    const y0 = await page.evaluate(() => window.__pbvr.head().vyaw); await S.point('left', await bt(0)); await S.pull('left'); await page.waitForTimeout(500); log('turned (degrees)', await page.evaluate(y => Math.round((window.__pbvr.head().vyaw - y) * 180 / Math.PI), y0)); await S.shot('5-turned');
    // the door
    const door = await page.evaluate(() => { const r = window.__pb, o = r.boxes().find(o => typeof r.SAY()[o.id][1] === 'function' && /door/.test(o.id)); return o && { id: o.id, c: o.box.getCenter(new r.camera.position.constructor()).toArray() }; });
    if (door) { await S.point('right', door.c); await S.pull('right'); await page.waitForFunction(id => window.__pb.current() && window.__pb.current() !== id && !window.__pb.busy(), ROOM, { timeout: 60000 }).catch(() => {}); await page.waitForTimeout(1500); log('through ' + door.id, await page.evaluate(() => ({ room: window.__pb.current(), on: window.__pbvr.state.on, at: window.__pb.state().at, eyes: window.__pbvr.eyes().length }))); await S.shot('6-next-room'); }
    log('fps (software drawing, not a headset)', await page.evaluate(() => window.__pbvr.state.fps));
    await page.evaluate(() => window.__pbvr.stop()); await page.waitForTimeout(800); log('out', await page.evaluate(() => ({ on: window.__pbvr.state.on, parent: !!window.__pb.camera.parent, bg: !!window.__pb.scene.background, raf: window.requestAnimationFrame === window.__raf0 || String(window.requestAnimationFrame).includes('native'), button: document.getElementById('pb-vr').textContent }))); await S.shot('7-out');
  } catch (e) { console.log('FAILED:', e.message.split('\n')[0]); await S.shot('failed').catch(() => {}); }
  log('errors', S.errors); await S.close();
})();

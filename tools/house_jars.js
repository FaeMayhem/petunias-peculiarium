// a look at the things that come and go: the Works' jars, wherever the 3D house puts them. node tools/house_jars.js out.png   (every organ is treated as waiting, whatever the date)
const T = require('../tests/lib/house'), { execSync } = require('child_process');
const V = [['library', 0.9, -0.5, 1.35, -1.35, -0.4], ['library', -1.2, 0.9, 1.6, 1.4, 0.45], ['map', 0.7, -1.0, 1.45, -2.45, -0.35], ['music', 0.3, 0.6, 1.5, 0, -0.05]];
(async () => {
  const h = await T.open(), v = await T.visitor(h, 'desktop', { 'pec-curator': '1', 'pec-games': { signed: true, house: false, works: true } }, { viewport: { width: 640, height: 520 } }), p = v.page; let i = 0;
  await p.clock.setFixedTime(new Date('2027-04-12T01:00:00Z'));
  for (const [room, ...w] of V) { await p.goto('/lab/house.html?still=1&room=' + room); await p.waitForFunction((r) => window.__pb && window.__pb.current() === r, room, { timeout: 120000 }); await p.addStyleTag({ content: '.pbar,.say,.pb-bar{display:none!important}' }); await p.evaluate((w) => window.__pb.stand(...w), w); await p.clock.runFor(1500); await p.evaluate(() => new Promise((r) => { window.__pb.renderer.render(window.__pb.scene, window.__pb.camera); r(); })); await p.screenshot({ path: `/tmp/j${i++}.png`, timeout: 120000 }); console.log(room, await p.evaluate(() => window.__pb.boxes().filter((b) => /^jar/.test(b.k)).map((b) => b.k))); }
  console.log(JSON.stringify(v.seen.errors)); await v.close(); await h.close();
  execSync(`python3 -c "
from PIL import Image
o=Image.new('RGB',(1280,1040))
for k in range(4): o.paste(Image.open('/tmp/j%d.png'%k).convert('RGB'),((k%2)*640,k//2*520))
o.save('${process.argv[2]}')"`);
})().catch((e) => { console.error('FAILED', e); process.exit(1); });

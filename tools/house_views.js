// a sheet of views of any room on the one-house page: node tools/house_views.js out.png <room> "x,y,z,yaw,pitch;..." ["&hourt=2026-12-28T21:00&skyt=..."] [WIDTHxHEIGHT] [desktop]
// x, y, z in the room's own metres (as in its script); yaw 0 looks along +y, positive to the left. One picture is saved full size; several go on a sheet.
const T = require('../tests/lib/house'), { execSync } = require('child_process');
(async () => {
  const [, , out, room, vs, qs = '&hourt=2026-12-28T21:00', size = '640x480'] = process.argv, [width, height] = size.split('x').map(Number);
  const house = await T.open(), v = await T.visitor(house, 'desktop', { 'pec-curator': '1' }, { viewport: { width, height } }), p = v.page; p.on('console', (m) => { if (/house3d|error/i.test(m.type() + m.text())) console.log(m.text().slice(0, 400)); });
  await p.goto('/lab/house.html?still=1&room=' + room + qs); await p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r, room, { timeout: 60000 });
  await p.addStyleTag({ content: '.pbar,.say,.pb-bar{display:none!important}' }); console.log(JSON.stringify(await p.evaluate(() => [window.__pb.seen(), window.__pb.flameSaw(), window.__pb.state()])));
  if (process.env.PEC_ON) await p.evaluate((l) => l.split(',').forEach((x) => { const [k, v] = x.split(':'); window.__pb.set(k, +v); }), process.env.PEC_ON);      // PEC_ON="gas:1,lamp:0": the lamps as you want them
  let i = 0; for (const w of vs.split(';')) { await p.evaluate((w) => window.__pb.stand(...w), w.split(',').map(Number)); await p.waitForTimeout(900); await p.screenshot({ path: `/tmp/hv${i++}.png`, timeout: 120000 }); }
  console.log('errors', JSON.stringify(v.seen.errors), 'missing', JSON.stringify(v.seen.missing)); await v.close(); await house.close(); const c = Math.min(2, i);
  execSync(`python3 -c "
from PIL import Image
n=${i};c=${c};o=Image.new('RGB',(${width}*c,${height}*((n+c-1)//c)))
for k in range(n): o.paste(Image.open('/tmp/hv%d.png'%k).convert('RGB'),((k%c)*${width},k//c*${height}))
o.save('${out}')"`);
})().catch((e) => { console.error('FAILED', e); process.exit(1); });

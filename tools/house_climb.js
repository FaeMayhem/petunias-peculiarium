// The walked stairs, tried in the real page: node tools/house_climb.js out.jpg [up|down] ["&hourt=..."]   Pictures every so often from the hall's stairs to the landing (or back), on a phone-shaped window, with motion on.
const T = require('../tests/lib/house'), { execSync } = require('child_process');
(async () => {
  const [, , out, way = 'up', qs = '&hourt=2026-12-28T21:00&skyt=2026-12-28T21:00'] = process.argv, from = way === 'up' ? 'hall' : 'land', to = way === 'up' ? 'land' : 'hall';
  const house = await T.open(), v = await T.visitor(house, 'phone', { 'pec-curator': '1' }, { reducedMotion: 'no-preference' }), p = v.page; p.on('console', (m) => { if (/error/i.test(m.type())) console.log(m.text().slice(0, 300)); });
  await p.goto('/lab/house.html?stairs=1&room=' + from + qs); await p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r, from, { timeout: 90000 });
  await p.addStyleTag({ content: '.say{display:none!important}' }); let n = 0; const log = [];
  const shot = async (why) => { await p.screenshot({ path: `/tmp/cl${n++}.png` }); log.push(why + ' ' + JSON.stringify(await p.evaluate(() => [window.__pb.current(), window.__pb.climb(), window.__pb.busy()]))); };
  await shot('start'); await p.evaluate(() => window.__pb.use('stairs'));
  for (let i = 0; i < 60 && n < 16; i++) {
    await p.waitForTimeout(900); const s = await p.evaluate(() => ({ room: window.__pb.current(), c: window.__pb.climb(), busy: window.__pb.busy() }));
    if (s.room === to && !s.busy) { await p.waitForTimeout(1200); await shot('arrived'); break; }
    if (i % 2 === 0) await shot('t' + i);
    if (s.room === 'stairs' && s.c && !s.c.moving && !s.busy) { await shot('rest'); await p.evaluate(() => window.__pb.go(1)); }
  }
  console.log(log.join('\n')); console.log('errors', JSON.stringify(v.seen.errors), 'missing', JSON.stringify(v.seen.missing)); await v.close(); await house.close();
  execSync(`python3 -c "
from PIL import Image
n=${n};ims=[Image.open('/tmp/cl%d.png'%k).convert('RGB').resize((260,563)) for k in range(n)];c=8;o=Image.new('RGB',(260*min(c,n),563*((n+c-1)//c)))
for k,im in enumerate(ims): o.paste(im,((k%c)*260,(k//c)*563))
o.save('${out}',quality=84)"`);
})().catch((e) => { console.error('FAILED', e); process.exit(1); });

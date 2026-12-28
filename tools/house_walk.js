// a walk through the one-house page: parlor, through the door to the hall, and back; a picture of each, and what the chip holds
const T = require('../tests/lib/house');
(async () => {
  const house = await T.open(); const v = await T.visitor(house, 'phone', { 'pec-curator': '1' }); const p = v.page;
  const q = process.argv[2] || '';
  await p.goto('/lab/house.html?still=1' + q); await p.waitForFunction(() => window.__pb && window.__pb.current(), null, { timeout: 180000 });
  const st = async (tag) => { const s = await p.evaluate(() => { const s = window.__pb.state(); return { room: s.room, on: s.on, at: s.at, held: s.held, day: s.day, seen: window.__pb.seen(), flames: window.__pb.flameSaw() }; }); console.log(tag, JSON.stringify(s)); };
  await st('parlor'); await p.waitForTimeout(800); await p.screenshot({ path: '/tmp/w0.png' });
  await p.evaluate(() => window.__pb.use('parlordoor')); await p.waitForFunction(() => window.__pb.current() === 'hall' && !window.__pb.busy(), null, { timeout: 180000 });
  await st('hall'); await p.waitForTimeout(800); await p.screenshot({ path: '/tmp/w1.png' });
  await p.evaluate(() => { const P = window.__pb; P.stand(0.4, -0.5, 1.5, Math.PI * 0.55, 0); }); await p.waitForTimeout(600); await p.screenshot({ path: '/tmp/w2.png' });
  await p.evaluate(() => window.__pb.use('parlordoor')); await p.waitForFunction(() => window.__pb.current() === 'parlor' && !window.__pb.busy(), null, { timeout: 180000 });
  await st('parlor again'); await p.waitForTimeout(800); await p.screenshot({ path: '/tmp/w3.png' });
  console.log('errors', JSON.stringify(v.seen.errors), 'missing', JSON.stringify(v.seen.missing));
  await v.close(); await house.close();
  require('child_process').execSync(`python3 -c "
from PIL import Image
o=Image.new('RGB',(390*4,844))
for k in range(4): o.paste(Image.open('/tmp/w%d.png'%k).convert('RGB').resize((390,844)),(k*390,0))
o.save('/tmp/house-walk.png')"`);
})().catch(e => { console.error('FAILED', e); process.exit(1); });

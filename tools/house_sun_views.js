// the sun in a room at several times, on one sheet: node tools/house_sun_views.js out.png <room> "x,y,z,yaw,pitch;..." "2026-12-29T10:00,2026-06-21T13:00,..." ["&wx=0,0"] [WIDTHxHEIGHT]
// One row for each time (Boston's clock), one picture for each view; the time and what the page says of the sun are written on the row. &wx=code,cloud% sets the weather (0,0 clear; 3,100 overcast; 63,100 rain).
const T = require('../tests/lib/house'), { execSync } = require('child_process'), fs = require('fs');
(async () => {
  const [, , out, room, vs, times, extra = '&wx=0,0', size = '640x448'] = process.argv, [width, height] = size.split('x').map(Number), views = vs.split(';'), rows = [];
  const house = await T.open(), v = await T.visitor(house, 'desktop', { 'pec-curator': '1' }, { viewport: { width, height } }), p = v.page; p.on('console', (m) => { if (/house3d|error/i.test(m.type() + m.text())) console.log(m.text().slice(0, 400)); });
  let n = 0; for (const t of times.split(',')) {
    await p.goto('/lab/house.html?still=1&room=' + room + '&skyt=' + t + '&hourt=' + t + extra); await p.waitForFunction((r) => window.__pb && window.__pb.current && window.__pb.current() === r && !window.__pb.busy(), room, { timeout: 120000 });
    await p.addStyleTag({ content: '.pbar,.say,.pb-bar{display:none!important}' }); const s = await p.evaluate(() => window.__pb.state()); rows.push(t.replace('T', ' ') + '  ' + (s.sun ? `sun ${s.sun.alt} deg up, strength ${s.sun.k}, open ${s.sun.open == null ? '-' : s.sun.open}` : 'no sun here') + `  cloud ${s.day.cloud}`); console.log(rows[rows.length - 1]);
    for (const w of views) { await p.evaluate((w) => window.__pb.stand(...w), w.split(',').map(Number)); await p.waitForTimeout(700); await p.screenshot({ path: `/tmp/sv${n++}.png`, timeout: 120000 }); }
  }
  console.log('errors', JSON.stringify(v.seen.errors), 'missing', JSON.stringify(v.seen.missing)); await v.close(); await house.close(); fs.writeFileSync('/tmp/sv-rows.json', JSON.stringify(rows));
  execSync(`python3 -c "
import json
from PIL import Image, ImageDraw
rows=json.load(open('/tmp/sv-rows.json')); c=${views.length}; W,H=${width},${height}; o=Image.new('RGB',(W*c,(H+22)*len(rows)),(20,16,14)); d=ImageDraw.Draw(o)
for r,t in enumerate(rows):
    d.text((6,r*(H+22)+5),t,fill=(235,225,205))
    for k in range(c): o.paste(Image.open('/tmp/sv%d.png'%(r*c+k)).convert('RGB'),(k*W,r*(H+22)+22))
o.save('${out}')"`);
})().catch((e) => { console.error('FAILED', e); process.exit(1); });

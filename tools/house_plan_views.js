// Pictures of the house plan, floor by floor: node tools/house_plan_views.js <outdir>
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), out = process.argv[2] || '.', TYPE = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
const s = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPE[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
s.listen(0, async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox'] });
  for (const [n, q, w, h] of [['1-below', 'floor=cellar', 1000, 900], ['2-ground-floor', 'floor=ground&az=8&el=48', 1150, 720], ['3-upstairs', 'floor=upstairs&az=8&el=48', 1150, 600], ['4-attic-and-tower', 'floor=attic', 1000, 560], ['5-roof', 'floor=roof', 800, 700], ['6-all-floors', 'stack=1', 1050, 1500]]) {
    const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2 }); await c.addInitScript(() => localStorage.setItem('pec-curator', '1')); const p = await c.newPage(); p.on('pageerror', (e) => console.log(n, String(e)));
    await p.goto(`http://localhost:${s.address().port}/lab/house-plan.html?shot=1&${q}`); await p.waitForSelector('html[data-drawn]', { timeout: 60000 }); await p.screenshot({ path: path.join(out, `house-${n}.png`) }); await c.close();
  }
  await b.close(); s.close();
});

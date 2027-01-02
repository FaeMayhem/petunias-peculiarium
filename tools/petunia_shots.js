/* Pictures of the real-time Petunia page, for Marie to look at (2 Jan 2027): node tools/petunia_shots.js [out folder] [query]
   Opens lab/petunia-3d.html in the tests' own headless Chrome as the curator and photographs her from several sides. */
'use strict';
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), { serve } = require('../tests/lib/server');
const OUT = process.argv[2] || '/home/claude/scratch/shots', Q = process.argv[3] || '';
const VIEWS = process.env.VIEWS ? JSON.parse(process.env.VIEWS) : { front: [0, 0.04, 3.9], tq: [0.7, 0.06, 3.9], side: [1.57, 0.05, 3.9], back: [3.14, 0.06, 3.9], tqb: [2.4, 0.08, 3.9], upper: [0.35, 0.02, 1.7], cuff: [1.0, 0.1, 1.5] };
(async () => {
  const site = await serve(), real = '/usr/bin/google-chrome';
  const browser = await chromium.launch({ executablePath: fs.existsSync(real) ? real : undefined, args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--no-proxy-server'] });
  const ctx = await browser.newContext({ baseURL: site.url, viewport: { width: 620, height: 1000 }, deviceScaleFactor: 1, reducedMotion: 'reduce' });
  await ctx.addInitScript(() => { try { localStorage.setItem('pec-curator', '1'); } catch (e) {} });
  await ctx.route(u => u.origin !== site.url, r => r.abort());
  const page = await ctx.newPage(); page.on('pageerror', e => console.log('PAGE ERROR', e.message)); page.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  await page.goto('lab/petunia-3d.html' + (Q ? '?' + Q : '')); await page.waitForFunction(() => window.__p3, null, { timeout: 120000 });
  await page.addStyleTag({ content: '.p3-bar, #p3-say, #p3-num, #pec-nb, [data-pec-fs], .pec-bar { display: none !important; }' });
  if (process.env.POSE) await page.evaluate(p => { const b = window.__p3.bones(); for (const [k, r] of Object.entries(JSON.parse(p))) { const o = b[k] || b[k.replace(/\./g, '')]; if (o) { o.rotation.x += r[0]; o.rotation.y += r[1]; o.rotation.z += r[2]; } } }, process.env.POSE);
  console.log(JSON.stringify(await page.evaluate(() => window.__p3.state())));
  for (const [n, v] of Object.entries(VIEWS)) { await page.evaluate(v => window.__p3.set(v[0], v[1], v[2]), v); await page.waitForTimeout(700); await page.screenshot({ path: path.join(OUT, n + '.png') }); }
  await browser.close(); await site.close();
})();

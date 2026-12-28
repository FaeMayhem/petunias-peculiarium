// contact sheet of the page from several places, in one browser: views.mjs out.png "x,y,z,yaw,pitch;..." [query] [jsBeforeEach]
import { chromium } from 'playwright'; import { execSync } from 'child_process';
const [,, out, vs, qs='', js=''] = process.argv;
const b = await chromium.launch({ args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 640, height: 480 } });
p.on('console', m => { if (m.type()==='error' && !/TUNNEL/.test(m.text())) console.log(m.text().slice(0,500)); }); p.on('pageerror', e => console.log('PAGEERR', e.message));
await p.addInitScript(() => localStorage.setItem('pec-curator','1')); await p.goto('http://localhost:8123/lab/parlor-baked.html?still=1&' + qs); await p.waitForFunction(() => window.__pb, null, { timeout: 180000 });
await p.addStyleTag({ content: '.pbar,.say{display:none!important}' }); console.log(JSON.stringify(await p.evaluate(() => [__pb.seen, __pb.flameSaw, __pb.state()])));
let i = 0; for (const v of vs.split(';')) { await p.evaluate(([v, js]) => { if (js) eval(js); __pb.stand(...v.split(',').map(Number)); }, [v, js]); await p.waitForTimeout(900); await p.screenshot({ path: `/tmp/v${i++}.png`, timeout: 120000 }); }
await b.close(); const c = Math.min(3, i);
execSync(`python3 -c "
from PIL import Image
n=${i};c=${c};o=Image.new('RGB',(640*c,480*((n+c-1)//c)))
for k in range(n): o.paste(Image.open('/tmp/v%d.png'%k).convert('RGB'),((k%c)*640,k//c*480))
o.save('${out}')"`);

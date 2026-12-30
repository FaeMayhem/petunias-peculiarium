/* Shared helpers for the tests: open Chrome on a phone-sized or a desktop-sized window, listen for errors, walk into the house.
   Nothing leaves this computer. Every outside address is answered here instead, so a test never counts as a visit,
   never reaches the notice board or the Society, and never depends on the weather. */
'use strict';
const fs = require('fs'), { chromium } = require('playwright'), { serve } = require('./server');

const SIZES = {
  phone: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true },
  desktop: { viewport: { width: 1366, height: 768 } }
};
const WEATHER = { current: { temperature_2m: 5, weather_code: 3, wind_speed_10m: 8, wind_direction_10m: 270, cloud_cover: 60, snow_depth: 0, precipitation: 0, is_day: 1 } };

async function open() {
  const site = await serve();
  const real = process.env.CHROME || '/usr/bin/google-chrome';
  const browser = await chromium.launch({
    executablePath: fs.existsSync(real) ? real : undefined,
    args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required', '--mute-audio', '--no-proxy-server',
      '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1']   // belt and braces: Chrome itself can't look up any outside address
  });
  return { site, browser, close: async () => { await browser.close(); await site.close(); } };
}

/* A fresh visitor. `keep` is what their browser already remembers, e.g. { 'pec-housekey': '1' }. Written once, before the
   first page, so a later reload shows what the site itself saved. */
async function visitor(house, size, keep, opts) {
  const ctx = await house.browser.newContext(Object.assign({ baseURL: house.site.url, timezoneId: 'America/New_York', locale: 'en-US', reducedMotion: 'reduce' }, SIZES[size], opts || {}));
  const seen = { errors: [], missing: [], outside: [] };
  // the rooms rebuilt in 3D open on their own page for everybody (rooms.js, IN3D). Tests of the picture rooms' own code ask for those rooms unless they say { 'pec-old-rooms': '' }
  if (!(keep && 'pec-old-rooms' in keep)) await ctx.addInitScript(() => { try { localStorage.setItem('pec-old-rooms', '1'); } catch (e) {} });
  await ctx.route((u) => u.origin !== house.site.url && /^https?:$/.test(u.protocol), (route) => {
    const u = route.request().url(); seen.outside.push(route.request().method() + ' ' + u);
    const cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' };
    if (/api\.open-meteo\.com/.test(u)) return route.fulfill({ json: WEATHER, headers: cors });
    if (/workers\.dev/.test(u)) return route.fulfill({ json: { ok: false, error: 'test' }, headers: cors });
    if (/fonts\.googleapis\.com/.test(u)) return route.fulfill({ contentType: 'text/css', body: '' });
    if (route.request().resourceType() === 'document') return route.fulfill({ contentType: 'text/html', body: '' });
    return route.abort();
  });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => seen.errors.push(String(e && e.stack || e).split('\n').slice(0, 3).join(' | ')));
  page.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|net::ERR_/.test(m.text())) seen.errors.push('console: ' + m.text()); });
  // Penelope's six reports are Marie's to record: until then the wireless shows the script, and the file it looked for isn't there
  page.on('response', (r) => { if (r.status() >= 400 && r.url().startsWith(house.site.url) && !/audio\/penelope\/report-[1-6]\.mp3/.test(r.url())) seen.missing.push(r.status() + ' ' + r.url().slice(house.site.url.length)); });
  if (keep) {
    await page.goto('/assets/img/favicon.png');
    await page.evaluate((k) => { for (const n in k) localStorage.setItem(n, typeof k[n] === 'string' ? k[n] : JSON.stringify(k[n])); }, keep);
  }
  return { ctx, page, seen, close: () => ctx.close() };
}
const saved = (page, key) => page.evaluate((k) => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return localStorage.getItem(k); } }, key);

/* Through the brass key on the front page, the way a visitor goes in. */
async function enter(page, address) {
  if (address !== false) await page.goto(address || '/');
  const key = page.locator('.st-key'); await key.waitFor();
  await key.click();
  await page.locator('.house.open').waitFor();
  await page.waitForFunction(() => window.PeculiariumHouse.ui && window.PeculiariumRooms && window.PeculiariumGames && window.PeculiariumSociety);
}
/* A button under More on the bar (assets/bar.js), by its words. */
async function more(page, words) { await page.locator('.pbar [data-b="more"]').click(); await page.locator('.pbar-s').getByRole('button', { name: words }).click(); }
module.exports = { more, SIZES, open, visitor, saved, enter };

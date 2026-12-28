/* Every page of the site opens, on a phone and on a desktop, with no script errors and nothing of its own missing.
   The list comes from the repo itself, so a new page is covered the day it is added. */
'use strict';
const { test, before, after } = require('node:test'), assert = require('node:assert/strict'), { execFileSync } = require('child_process');
const T = require('./lib/house'), { ROOT } = require('./lib/server');
const SKIP = ['episodes/_template.html'];   // the blank form a new episode page is copied from; nothing under tools/ is a page visitors see
const pages = execFileSync('git', ['ls-files', '--cached', '--others', '--exclude-standard', '*.html'], { cwd: ROOT, encoding: 'utf8' }).trim().split('\n').filter((p) => !SKIP.includes(p) && !p.startsWith('tools/'));

let house; before(async () => { house = await T.open(); }); after(() => house.close());
for (const size of Object.keys(T.SIZES)) for (const p of pages) {
  test(`${p} (${size})`, async () => {
    const v = await T.visitor(house, size);
    try {
      const r = await v.page.goto('/' + p, { waitUntil: 'load', timeout: 60000 });
      assert.equal(r.status(), 200);
      await v.page.waitForTimeout(900);   // the scripts that load other scripts
      assert.ok((await v.page.evaluate(() => document.body.innerText.trim().length + document.querySelectorAll('canvas, img, video').length)) > 0, 'the page is blank');
      assert.deepEqual(v.seen.errors, [], 'script errors'); assert.deepEqual(v.seen.missing, [], 'files the page asked for that are not there');
    } finally { await v.close(); }
  });
}

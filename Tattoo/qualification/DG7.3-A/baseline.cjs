// Serve only the approved page inputs, directly from the peeled Git object.
const { chromium } = require('playwright');
const { execFileSync } = require('node:child_process');
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const commit = '3380e8488afb0b0e20b1ec14084727963eaf89c1';
const { works, allowed, types } = require('./public-files.cjs');
const server = http.createServer((req, res) => {
  const file = req.url.slice(1);
  if (!allowed.has(file)) { res.writeHead(404).end(); return; }
  const body = execFileSync('git', ['show', `${commit}:Tattoo/${file}`], {cwd:__dirname, maxBuffer:32*1024**2});
  res.writeHead(200, {'Content-Type': types[file.split('.').pop()]}).end(body);
});

async function main() {
  const out = path.join(__dirname, process.argv[2] || 'baseline');
  assert.equal(path.dirname(out), __dirname);
  fs.mkdirSync(out); // Refuse to replace reference evidence.
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  const origin = `http://127.0.0.1:${server.address().port}`;
  const browser = await chromium.launch({executablePath: `${process.env.PREFIX}/bin/chromium-browser`,
    args:['--no-sandbox','--disable-dev-shm-usage']});
  try {
    const errors = [];
    for (const width of [390, 1440]) {
      const page = await browser.newPage({viewport:{width,height:width === 390 ? 844 : 900},
        deviceScaleFactor:1, reducedMotion:'no-preference', locale:'en-US', timezoneId:'UTC'});
      await page.route('**/*', route => new URL(route.request().url()).origin === origin
        ? route.continue() : route.abort());
      page.on('console', msg => { if (msg.type() === 'error') errors.push('console error'); });
      page.on('pageerror', () => errors.push('page error'));
      page.on('requestfailed', () => errors.push('failed request'));
      page.on('response', res => { if (res.status() >= 400) errors.push(`HTTP ${res.status()}`); });
      for (const name of ['index','gallery']) {
        await page.goto(`${origin}/${name}.html`);
        await page.waitForFunction(() => !document.documentElement.classList.contains('smoke-loading'));
        await page.evaluate(async () => {
          await document.fonts.ready;
          await Promise.all([...document.images].filter(i => i.getAttribute('src')).map(i => {
            i.loading = 'eager';
            return i.decode();
          }));
        });
        const visible = await page.locator('a.work:visible').evaluateAll(links => links.map(l => l.getAttribute('href')));
        assert.deepEqual(visible, name === 'gallery' ? works : [0,1,2,4,5].slice(0,width === 390 ? 4 : 5).map(i => works[i]));
        await page.screenshot({path:path.join(out,`${name}-${width}.png`),fullPage:true,animations:'disabled'});
      }
      await page.locator('a.work').first().click();
      await page.locator('dialog[open] img').evaluate(i => i.decode());
      await page.screenshot({path:path.join(out,`lightbox-${width}.png`),animations:'disabled'});
      await page.keyboard.press('Escape');
      assert.equal(await page.locator('dialog[open]').count(),0);
      await page.close();
    }
    assert.deepEqual(errors, []);
    console.log(`${browser.version()}: six reference captures; visible orders verified; no page/console/network errors`);
  } finally { await browser.close(); }
}
main().catch(e => {console.error(e); process.exitCode = 1;}).finally(() => server.close());

// все семь окон и контур одним заходом. node tools/qa/windows.js <папка> <ru|en> <WxH> [dpr]
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [out, lang, size, dpr] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
(async () => { const br = await chromium.launch(), [w, h] = size.split('x').map(Number), mob = w < 700, jobs = ['hero','maturity','mapping','playbook','deploy','support','pricing','tk'];
  await Promise.all(Array.from({ length: 4 }, async () => { while (jobs.length) { const id = jobs.shift(), cx = await br.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +dpr || 1.5, isMobile: mob, hasTouch: mob }), pg = await cx.newPage(); pg.on('pageerror', e => console.log('ERR', id, e.message));
    await pg.goto('http://127.0.0.1:8765/?lang=' + lang + '#' + (id === 'tk' ? 'pricing' : id), { waitUntil: 'domcontentloaded' }); await pg.waitForTimeout(1700);
    const sel = id === 'tk' ? '#pricing [data-tk-open]' : '#' + id + ' [data-more]:visible'; await (mob ? pg.tap(sel) : pg.click(sel)); await pg.waitForTimeout(id === 'deploy' ? 1700 : id === 'hero' ? 4200 : 5600);
    await pg.screenshot({ path: path.join(out, `${id}-${lang}-${size}.png`) }); await cx.close(); } })); await br.close(); })();

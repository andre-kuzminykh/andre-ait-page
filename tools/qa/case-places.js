// снимки страницы кейса нового вида (FR-SITE351) по местам: node tools/qa/case-places.js <папка> <путь> <WxH> <dpr> <места…>
// место — номер шага сцены (0, 1, 2…) или селектор: .hero .ask .num .two .end .rel .fin
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [out, url, size, dpr, ...at] = process.argv.slice(2), [w, h] = size.split('x').map(Number); fs.mkdirSync(out, { recursive: true });
(async () => {
  const br = await chromium.launch(), q = at.map((a, i) => [a, i]);
  await Promise.all(Array.from({ length: 3 }, async () => {
    while (q.length) {
      const [a, i] = q.shift(), cx = await br.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +dpr, isMobile: w < 700, hasTouch: w < 700 }), pg = await cx.newPage();
      pg.on('pageerror', e => console.log('ОШИБКА', a, e.message));
      await pg.goto('http://127.0.0.1:8765/' + url, { waitUntil: 'load' }); await pg.waitForTimeout(700);
      await pg.evaluate(a => {
        const R = document.querySelector('#run').getBoundingClientRect(), N = document.querySelectorAll('.sx li').length;
        if (/^\d/.test(a)) scrollTo(0, R.top + scrollY + (R.height - innerHeight) * (+a + 0.5) / N);
        else { const r = document.querySelector(a).getBoundingClientRect(); scrollTo(0, a === '.hero' ? 0 : r.top + scrollY - Math.max(0, (innerHeight - r.height) / 2)); }
      }, a);
      await pg.waitForTimeout(a === '.num' ? 3400 : 2100);
      const wide = await pg.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth); if (wide > 0) console.log('ШИРЕ ОКНА на', wide, a);
      await pg.screenshot({ path: path.join(out, String(i).padStart(2, '0') + '.png') }); await cx.close();
    }
  }));
  await br.close();
})();

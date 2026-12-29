// страница кейса, прокрутка по шагам: node tools/qa/case-scroll.js <папка> <путь> <WxH> <dpr> <шаг в долях экрана> [макс]
const { chromium } = require('playwright'); const fs = require('fs');
const [out, url, size, dpr, step, max] = process.argv.slice(2), [w, h] = size.split('x').map(Number); fs.mkdirSync(out, { recursive: true });
(async () => { const br = await chromium.launch(); const cx = await br.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: +dpr, isMobile: w < 700, hasTouch: w < 700 }), pg = await cx.newPage(); pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto('http://127.0.0.1:8765/' + url, { waitUntil: 'load' }); await pg.waitForTimeout(2500); const H = await pg.evaluate(() => document.documentElement.scrollHeight); console.log('высота', H, 'экранов', (H / h).toFixed(1));
  let n = 0; for (let y = 0; y <= H - h + 1 && n < (+max || 40); y += h * step) { await pg.evaluate(y => window.scrollTo(0, y), y); await pg.waitForTimeout(900); await pg.screenshot({ path: `${out}/s${String(n).padStart(2, '0')}.png` }); n++; } console.log('кадров', n); await br.close(); })();

// несколько видео сразу: node tools/qa/record.js задание.json — [{out, lang, wh, from, to:[…], wait, gap}], по два одновременно
const { chromium } = require('playwright'); const fs = require('fs');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
async function one(b, j) {
  const [W, H] = j.wh.split('x').map(Number), ph = W < 800;
  const cx = await b.newContext({ viewport: { width: W, height: H }, hasTouch: ph, isMobile: ph, recordVideo: { dir: j.out + '.d', size: { width: W, height: H } } });
  const t0 = Date.now(), pg = await cx.newPage(), err = []; pg.on('pageerror', e => err.push(e.message));
  await pg.goto('http://127.0.0.1:8765/?lang=' + j.lang + '#' + j.from); await pg.waitForTimeout(j.wait || 4500); const marks = [];
  for (const to of j.to) {
    marks.push(to + '@' + ((Date.now() - t0) / 1000).toFixed(2));
    await pg.evaluate(id => { const a = document.querySelector('[data-go="' + id + '"],[href="#' + id + '"]'); if (a) a.click(); else window.dispatchEvent(new KeyboardEvent('keydown', { key: id === 'back' ? 'ArrowUp' : 'ArrowDown', bubbles: true })); }, to);
    await pg.waitForTimeout(j.gap || 2200);
  }
  const v = pg.video(); await cx.close(); fs.renameSync(await v.path(), j.out); console.log(j.out, marks.join(' '), err.length ? 'ОШИБКИ ' + err.slice(0, 4) : '');
}
(async () => { const b = await chromium.launch(); const q = jobs.slice(); await Promise.all([0, 1].map(async () => { while (q.length) await one(b, q.shift()); })); await b.close(); })();

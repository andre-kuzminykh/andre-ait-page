/* несколько видео сразу, по два одновременно: node tools/qa/record.js задание.json — [{out, lang, wh, from, to: […], wait, gap}]
     переходы:       {"out": "/tmp/п.webm", "lang": "ru", "wh": "390x664", "from": "maturity", "to": ["mapping", "playbook", "deploy"], "gap": 2700}
     окно, книга:    {"out": "/tmp/к.webm", "lang": "ru", "wh": "390x664", "from": "playbook", "to": ["win:playbook"], "gap": 17000}
   Печатает, на какой секунде что началось: начало обрезать — ffmpeg -ss 4.8 -i п.webm -c:v libx264 -crf 22 -pix_fmt yuv420p п.mp4 */
const { chromium } = require('playwright'); const fs = require('fs');
const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
async function one(b, j) {
  const [W, H] = j.wh.split('x').map(Number), ph = W < 800;
  const cx = await b.newContext({ viewport: { width: W, height: H }, hasTouch: ph, isMobile: ph, recordVideo: { dir: j.out + '.d', size: { width: W, height: H } } });
  const t0 = Date.now(), pg = await cx.newPage(), err = []; pg.on('pageerror', e => err.push(e.message));
  await pg.goto('http://127.0.0.1:8765/?lang=' + j.lang + '#' + j.from); await pg.waitForTimeout(j.wait || 4500); const marks = [];
  for (const to of j.to) {
    marks.push(to + '@' + ((Date.now() - t0) / 1000).toFixed(2));
    if (to.startsWith('win:')) { await pg.locator(`#${to.slice(4)} [data-more]:visible, #${to.slice(4)} [data-tk-open]:visible`).first()[ph ? 'tap' : 'click'](); await pg.waitForTimeout(j.gap || 2200); continue; }
    await pg.evaluate(id => { const a = document.querySelector('[data-go="' + id + '"],[href="#' + id + '"]'); if (a) a.click(); else window.dispatchEvent(new KeyboardEvent('keydown', { key: id === 'back' ? 'ArrowUp' : 'ArrowDown', bubbles: true })); }, to);
    await pg.waitForTimeout(j.gap || 2200);
  }
  const v = pg.video(); await cx.close(); fs.renameSync(await v.path(), j.out); console.log(j.out, marks.join(' '), err.length ? 'ОШИБКИ ' + err.slice(0, 4) : '');
}
(async () => { const b = await chromium.launch(); const q = jobs.slice(); await Promise.all([0, 1].map(async () => { while (q.length) await one(b, q.shift()); })); await b.close(); })();

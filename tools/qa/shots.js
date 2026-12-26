// Снимки экранов для владельца: компьютер 1440×900 и телефон 390×844 рядом, deviceScaleFactor 2, один лист на экран.
//
//   python3 -m http.server 8765 --bind 127.0.0.1      — сайт из корня репозитория, в фоне
//   node tools/qa/shots.js /tmp/shots                 — все десять экранов по-русски
//   node tools/qa/shots.js /tmp/shots en hero pricing 'faq@[data-i18n="fq.q6"]'
//
//   node tools/qa/shots.js /tmp/shots ru win:maturity win:deploy:1.5     — окна «Узнать больше» (FR-SITE338); число — на сколько окон прокрутить
//
// «экран@селектор» — перед снимком нажать: так видно выбранный размер компании или раскрытый ответ. Нажимает настоящей мышью или
// пальцем: программный click() оставлял на снимке рамку фокуса, которой у человека нет.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const BASE = process.env.BASE || 'http://127.0.0.1:8765';
const [out = '/tmp/shots', lang = 'ru', ...pick] = process.argv.slice(2);
const ALL = ['hero', 'maturity', 'mapping', 'playbook', 'deploy', 'support', 'cases', 'pricing@#emp-s label:has(input[value="100"])', 'faq@[data-i18n="fq.q6"]', 'start'];

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;
  const br = await chromium.launch(proxy ? { proxy: { server: proxy, bypass: 'localhost,127.0.0.1' } } : {});
  const shot = async (item, mob) => {
    const [name, ...sel] = item.split('@'), win = name.startsWith('win:'), [slide, down] = win ? name.slice(4).split(':') : [name];
    const click = win ? `#${slide} [data-more]:visible` : sel.join('@');
    const cx = await br.newContext({ viewport: mob ? { width: 390, height: 844 } : { width: 1440, height: 900 }, deviceScaleFactor: 2, isMobile: mob, hasTouch: mob, ignoreHTTPSErrors: true });
    const pg = await cx.newPage(); pg.on('pageerror', e => console.log(slide, 'ОШИБКА НА СТРАНИЦЕ', e.message));
    await pg.goto(BASE + '/?lang=' + lang + '#' + slide, { waitUntil: 'domcontentloaded' });
    await pg.waitForTimeout(4200);   // заголовок допечатан, сцена на середине цикла
    if (click) { await (mob ? pg.tap(click) : pg.click(click)); await pg.waitForTimeout(900); if (!mob) await pg.mouse.move(5, 895); await pg.waitForTimeout(300); }
    if (win) {   // рисунок окна дорисовывается: «рентген» и шкала индекса идут около пяти секунд
      if (down) await pg.evaluate(k => { const s = document.querySelector('#lm-s'); s.scrollTo({ top: k * s.clientHeight, behavior: 'smooth' }); }, +down);
      await pg.waitForTimeout(down ? 2200 : 4800);
    }
    const buf = await pg.screenshot(); await cx.close(); return 'data:image/png;base64,' + buf.toString('base64');
  };
  const jobs = (pick.length ? pick : ALL).map((item, i) => [item, i]);
  await Promise.all(Array.from({ length: 2 }, async () => {
    while (jobs.length) {
      const [item, i] = jobs.shift(), pair = await Promise.all([shot(item, false), shot(item, true)]);
      const pg = await br.newPage({ viewport: { width: 1583, height: 774 }, deviceScaleFactor: 2 });
      await pg.setContent('<body style="margin:0;padding:12px;background:#26262c;display:flex;gap:12px;box-sizing:border-box">' + pair.map(s => '<img style="height:750px" src="' + s + '">').join(''));
      await pg.waitForFunction(() => [...document.images].every(x => x.complete && x.naturalWidth));
      const f = path.join(out, String(i + 1).padStart(2, '0') + '-' + item.split('@')[0].replace(/:/g, '-') + '-' + lang + '.jpg');
      await pg.screenshot({ path: f, type: 'jpeg', quality: 88 }); await pg.close(); console.log(f);
    }
  }));
  await br.close();
})().catch(e => { console.error(e); process.exit(1); });

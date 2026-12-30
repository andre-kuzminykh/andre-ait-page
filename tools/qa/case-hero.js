/* Титул страницы кейса: заголовок, лид и кнопка целиком на первом экране, снимок не меньше 60 px. Шаги проверяет case-fit.js, титул — этот файл:
   снимок на телефоне отдаёт место тексту (FR-SITE351), и длинный заголовок мог бы вытолкнуть кнопку за край.

     python3 -m http.server 8765                                                    # из корня репозитория
     node tools/qa/case-hero.js 1/3 & node tools/qa/case-hero.js 2/3 & node tools/qa/case-hero.js 3/3 & wait    # все 2000 страниц, четыре размера
     node tools/qa/case-hero.js m09-01 lg06-01                                      # свои кейсы
     node tools/qa/case-hero.js 1/3 390x664 360x560                                 # свои размеры */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const args = process.argv.slice(2), part = args.find(a => /^\d+\/\d+$/.test(a)), own = args.filter(a => /^[a-z]+\d+-\d+$/.test(a));
const sizes = args.filter(a => /^\d+x\d+$/.test(a)), SIZES = sizes.length ? sizes : ['390x664', '360x560', '844x390', '1440x900'];
const ROOT = path.join(__dirname, '..', '..', 'cases'), [k, n] = (part || '1/1').split('/').map(Number);
const ids = own.length ? own : fs.readdirSync(ROOT).filter(d => /^[a-z]+\d+-\d+$/.test(d)).sort().filter((_, i) => i % n === k - 1);

(async () => {
  const b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 664 }, reducedMotion: 'reduce' }), p = await c.newPage(), R = {};
  await p.route('**/*.{jpg,mp4,webp}', r => r.abort());   // нужны размеры рамок, а не сами картинки
  for (const id of ids) for (const l of ['ru', 'en']) {
    await p.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + '/cases/' + (l === 'ru' ? 'ru/' : '') + id + '/', { waitUntil: 'domcontentloaded' });
    await p.evaluate(() => document.fonts.ready);
    for (const s of SIZES) {
      const [w, h] = s.split('x').map(Number); await p.setViewportSize({ width: w, height: h });
      const g = await p.evaluate(() => { const q = x => document.querySelector(x).getBoundingClientRect(); return { low: Math.round(q('.hero .btn').bottom - innerHeight), img: Math.round(q('.hero-i').height) }; });
      const r = R[s] = R[s] || { n: 0, low: [], img: [1e9], worst: -1e9 };
      r.n++; if (g.low > -4) r.low.push(id + ' ' + l + ' ' + g.low); r.worst = Math.max(r.worst, g.low); if (g.img < r.img[0]) r.img = [g.img, id + ' ' + l];
    }
  }
  await b.close(); let bad = 0;
  for (const s in R) { bad += R[s].low.length + (R[s].img[0] < 60 ? 1 : 0); console.log(s, 'страниц', R[s].n + ', кнопка ниже экрана:', R[s].low.length + ', ближайшая к краю —', -R[s].worst, 'px, самый низкий снимок —', R[s].img[0], 'px (' + R[s].img[1] + ')', R[s].low.slice(0, 6).join(', ')); }
  console.log(bad ? 'ЗАМЕЧАНИЙ ' + bad : 'ТИТУЛЫ ПОМЕЩАЮТСЯ'); process.exit(bad ? 1 : 0);
})();

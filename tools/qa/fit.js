// Замер экранов «Цены» и FAQ на всех размерах, RU и EN: рамка цен целиком на экране, ни надпись кнопки, ни слова в рамке не под кружком с
// лицом, высота рамки не скачет от размера компании; каждый из восьми ответов FAQ раскрывается без прокрутки (NFR-SITE117, FR-SITE329, FR-SITE331).
//
//   python3 -m http.server 8765 --bind 127.0.0.1      — сайт из корня репозитория, в фоне
//   node tools/qa/fit.js pricing & node tools/qa/fit.js faq; wait    — по полминуты каждый; без слова — оба подряд
//
// Печатает строку на каждый размер; плохое — словами ПРОБЛЕМА, код выхода 1.
const { chromium } = require('playwright');
const BASE = process.env.BASE || 'http://127.0.0.1:8765';
const WHAT = process.argv[2] ? [process.argv[2]] : ['pricing', 'faq'];
const SIZES = [[320, 568, 1], [360, 640, 1], [375, 667, 1], [390, 664, 1], [390, 844, 1], [430, 932, 1], [820, 1180, 1], [844, 390, 1],
  [1024, 600, 0], [1024, 768, 0], [1180, 820, 0], [1280, 720, 0], [1280, 800, 0], [1366, 768, 0], [1440, 900, 0], [1920, 1080, 0], [2560, 1440, 0]];

const pricing = async () => {
  const wait = ms => new Promise(r => setTimeout(r, ms)), box = e => e.getBoundingClientRect(), bad = [], hs = [], prices = [];
  const card = document.querySelector('.pb-card'), go = document.querySelector('#pb-go'), head = document.querySelector('#head');
  // от круга (не от его рамки) до ближайшей точки прямоугольника
  const gap = b => { const c = box(head), r = c.width / 2, x = c.left + r, y = c.top + r;
    return Math.hypot(Math.max(b.left, Math.min(x, b.right)) - x, Math.max(b.top, Math.min(y, b.bottom)) - y) - r; };
  for (const inp of document.querySelectorAll('#emp-s input')) {
    inp.click(); await wait(420);
    const c = box(card); hs.push(Math.round(c.height * 10) / 10); prices.push(document.querySelector('#pb-num').textContent);
    if (innerHeight > 400 && (c.top < 0 || c.bottom > innerHeight + 1)) bad.push('рамка за краем экрана при ' + inp.value);
    // край кнопки может зайти под кружок (владелец 30.12: «это ок если заходит под кружок», FR-SITE368), надпись и стрелка — нет
    if (gap(box(go)) < -12) bad.push('кнопка под кружком при ' + inp.value);
    for (const e of go.children) { const g = document.createRange(); g.selectNodeContents(e); if ([box(e), ...g.getClientRects()].some(r => r.width && gap(r) < 4)) bad.push('надпись кнопки под кружком при ' + inp.value); }
    if (innerHeight > 400) for (const e of card.querySelectorAll('.pb-p, .pb-t b, .pb-t > span, .pb-i li, .emp, .pb-tk')) {
      const g = document.createRange(); g.selectNodeContents(e);
      if ([...g.getClientRects()].some(r => r.width && gap(r) < 4)) { bad.push('под кружком «' + e.textContent.trim().slice(0, 24) + '»'); break; }
      if ([...g.getClientRects()].some(r => r.width && r.right > c.right - 6)) { bad.push('за краем рамки «' + e.textContent.trim().slice(0, 24) + '»'); break; }
    }
    const over = [...card.querySelectorAll('*')].filter(e => e.clientWidth && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline');
    if (over.length) bad.push('не помещается: ' + (over[0].className || over[0].id));
  }
  if (Math.max(...hs) - Math.min(...hs) > 1) bad.push('высота рамки скачет: ' + hs.join(' / '));
  if (document.documentElement.scrollWidth > innerWidth) bad.push('страница шире экрана');
  return { bad, note: 'рамка ' + hs[0] + ' px, цены ' + prices.join(' · ') };
};

const faq = async () => {
  const frame = document.querySelector('#faq .frame'), bad = [], lines = [];
  for (const [i, d] of [...document.querySelectorAll('#faq-qa details')].entries()) {
    d.querySelector('summary').click(); await new Promise(r => setTimeout(r, 420));
    const p = d.querySelector('p'), g = document.createRange(); g.selectNodeContents(p);
    lines.push(new Set([...g.getClientRects()].map(x => Math.round(x.top / 4))).size);
    const s = frame.scrollHeight - frame.clientHeight;
    if (s > 1 && innerHeight > 400) bad.push('ответ ' + (i + 1) + ' листается на ' + s + ' px');
  }
  return { bad, note: 'строк в ответах ' + lines.join(',') };
};

(async () => {
  const proxy = process.env.HTTPS_PROXY || process.env.https_proxy;   // шрифты Google в облачной сессии — через прокси, сайт — мимо
  const br = await chromium.launch(proxy ? { proxy: { server: proxy, bypass: 'localhost,127.0.0.1' } } : {});
  const jobs = [], out = [];
  for (const what of WHAT) for (const s of SIZES) for (const lang of ['ru', 'en']) jobs.push([what, s, lang]);
  await Promise.all(Array.from({ length: 5 }, async () => {
    while (jobs.length) {
      const [what, [w, h, mob], lang] = jobs.shift();
      const cx = await br.newContext({ viewport: { width: w, height: h }, isMobile: !!mob, hasTouch: !!mob, ignoreHTTPSErrors: true });
      const pg = await cx.newPage(), errs = [];
      pg.on('pageerror', e => errs.push('ошибка на странице: ' + e.message));
      await pg.goto(BASE + '/?lang=' + lang + '#' + what, { waitUntil: 'domcontentloaded' }); await pg.waitForTimeout(1700);
      const r = await pg.evaluate(what === 'faq' ? faq : pricing);
      out.push([what, w, h, lang, r.bad.concat(errs), r.note]); await cx.close();
    }
  }));
  await br.close();
  out.sort((a, b) => (a[0] > b[0] ? 1 : a[0] < b[0] ? -1 : a[1] - b[1] || a[2] - b[2] || (a[3] > b[3] ? -1 : 1)));
  for (const [what, w, h, lang, bad, note] of out) console.log(what, w + '×' + h, lang, bad.length ? 'ПРОБЛЕМА: ' + bad.join('; ') : 'ок', '—', note);
  const n = out.filter(o => o[4].length).length;
  console.log(n ? 'ПРОБЛЕМ: ' + n + ' из ' + out.length : 'ВСЁ ПОМЕЩАЕТСЯ: ' + out.length + ' замеров'); process.exit(n ? 1 : 0);
})().catch(e => { console.error(e); process.exit(2); });

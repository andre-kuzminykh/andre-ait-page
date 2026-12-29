// страница кейса нового вида (FR-SITE351, FR-SITE352): помещается ли каждый шаг сцены и все блоки, на двух языках
// node tools/qa/case-fit.js <id …|all|story|часть/из> [WxH …] ; сайт — python3 -m http.server 8765 из корня. Пусто в ответе — всё помещается
//   один id — 16 размеров (секунды две); несколько — четыре; без id — все страницы нового вида, минут семь: лучше частями, 1/4 … 4/4 разом
//   BASE и ROOT — другой адрес и папка сайта (посмотреть сборку до того, как она легла в репозиторий)
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), BASE = process.env.BASE || 'http://127.0.0.1:8765';
const args = process.argv.slice(2), only = args.filter(a => /^\d+x\d+$/.test(a)), part = args.map(a => a.match(/^(\d+)\/(\d+)$/)).find(Boolean), root = process.env.ROOT || path.join(__dirname, '../..');
let ids = args.filter(a => /^[a-z]+\d+-\d+$/.test(a));
if (!ids.length) ids = fs.readdirSync(path.join(root, 'cases')).filter(d => /^[a-z]+\d+-\d+$/.test(d) && fs.readFileSync(path.join(root, 'cases', d, 'index.html'), 'utf8').includes('/cases/story/page.js')).sort();
if (part) ids = ids.filter((_, i) => i % part[2] === part[1] - 1);
const ALL = ['1440x900', '1280x720', '1366x768', '1024x768', '1920x1080', '2560x1440', '980x669', '800x600', '768x1024', '820x1180', '390x844', '412x915', '375x667', '360x640', '320x568', '844x390'];
const SIZES = (only.length ? only : ids.length === 1 ? ALL : ['1440x900', '1024x768', '390x844', '360x640']).map(s => s.split('x').map(Number));

/* в странице: всё, что не помещается, на одном размере */
const measure = async () => {
  const $ = (s) => document.querySelector(s), W = innerWidth, H = innerHeight, res = [], frame = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  const R = (e) => e.getBoundingClientRect(), hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
  /* место самих букв, а не строки-блока: блок тянется во всю колонку */
  const ink = (e) => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); };
  /* у крупной цифры место шрифта выше и ниже самой цифры — его не считаем */
  const cut = (r) => ({ left: r.left, right: r.right, top: r.top + r.height * 0.18, bottom: r.bottom - r.height * 0.18 });
  scrollTo(0, 0); await frame();
  if (document.documentElement.scrollWidth > W) res.push('шире окна на ' + (document.documentElement.scrollWidth - W));
  const b = R($('.hero .btn')); if (b.bottom > H - 4) res.push('титул: кнопка ниже первого экрана на ' + Math.round(b.bottom - H));
  if (R($('.hero-t')).top < R($('#hdr')).bottom - 2) res.push('титул: текст под шапкой');
  if (R($('.hero-i')).height < 90) res.push('титул: снимок ' + Math.round(R($('.hero-i')).height) + ' px');
  document.querySelectorAll('h1 .l,.ask p,.nl,.n1,.n2,.df p,.end .ln,.nu,.fin h2,.fin p,.strip-h h2').forEach(e => { const r = ink(e); if (r.right > W - 6 || r.left < 6) res.push('за краем: ' + e.textContent.slice(0, 40)); });
  { const a = ink($('.n1')), c = R($('.dots')); if (hit(a, c)) res.push('часы на точках'); }
  const run = R($('#run')), N = document.querySelectorAll('.sx li').length;
  scrollTo(0, run.top + scrollY + 4); await frame();
  for (let i = 0; i < N; i++) {
    $('#run').dispatchEvent(new CustomEvent('step', { detail: i }));
    const li = $('.sx li.on'), t = [...li.children].map(ink), wk = R($('.wk')), up = R($('#up')), ct = $('.ct'), c = [cut(ink(ct.children[0])), ink(ct.children[1])].filter(r => r.width), at = 'шаг ' + i + ': ';
    const low = Math.max(...t.map(r => r.bottom), ...c.map(r => r.bottom)); if (low > H - 6) res.push(at + 'ниже экрана на ' + Math.round(low - H + 6));
    if (R(li).top < wk.bottom + 14) res.push(at + 'текст на полосе');
    if (t.some(r => r.right > W - 6)) res.push(at + 'текст за краем');
    if (t.some(r => c.some(x => hit(r, x)))) res.push(at + 'число на тексте');
    if ($('#up').classList.contains('on') && t.some(r => hit(r, up))) res.push(at + 'текст под кнопкой «наверх»');
    if (c.some(r => r.right > W - 6 || r.left < 4)) res.push(at + 'число за краем');
    /* подписи времени под полосой: число на них не лежит, друг на друга они не наезжают и за край не выходят */
    const cap = [...document.querySelectorAll('.wk-g b')].filter(x => !x.classList.contains('no') && getComputedStyle(x.closest('.wk-g')).opacity !== '0').map(ink);
    if (cap.some(r => c.some(x => hit(r, x)))) res.push(at + 'число на подписях времени');
    if (cap.some((r, j) => r.left < 2 || r.right > W - 2 || cap.some((x, m) => m > j && hit(r, x)))) res.push(at + 'подписи времени');
    document.querySelectorAll('.b').forEach(x => { const m = x.querySelector('em'), ic = x.querySelector('i'); if (getComputedStyle(m).display === 'none' || getComputedStyle(m).opacity === '0' || getComputedStyle(x.parentNode).opacity === '0') return; const y = ink(m), z = R(x);
      if (y.right > z.right - 3 || y.top < R(ic).bottom - 1) res.push(at + 'имя в бруске: ' + m.textContent); });
    document.querySelectorAll('.lp.on span').forEach(x => { if (getComputedStyle(x.parentNode).opacity === '0') return; const y = ink(x), p = ink($($('#run').classList.contains('is-a') ? '.pa' : '.pb')); if (y.left < 4 || y.right > W - 4 || hit(y, p)) res.push(at + 'подпись возврата'); });
  }
  /* одно и то же на нескольких шагах — одной строкой */
  const g = {}; res.forEach(x => { const m = x.match(/^шаг (\d+): (.*)$/); if (m) (g[m[2]] = g[m[2]] || new Set()).add(m[1]); else g[x] = g[x] || new Set(); });
  return Object.entries(g).map(([k, v]) => k + (v.size ? ' — шаги ' + [...v].join(', ') : ''));
};

(async () => {
  const br = await chromium.launch(), q = ids.flatMap(id => ['ru', 'en'].map(l => [id, l])); let bad = 0, n = 0;
  await Promise.all(Array.from({ length: part ? 1 : 4 }, async () => {
    /* телефон и компьютер — два окна на всю работу: шрифт и стили уже в памяти, на странице меняется только размер */
    const open = async (mob) => (await br.newContext({ viewport: { width: 1440, height: 900 }, isMobile: mob, hasTouch: mob, reducedMotion: 'reduce' })).newPage();   // без движения: шаг встаёт сразу
    const pages = [await open(false), await open(true)]; let who = '';
    pages.forEach(p => p.on('pageerror', e => { bad++; console.log(who, 'ОШИБКА', e.message); }));
    while (q.length) {
      const [id, l] = q.shift(); who = id + ' ' + l;
      for (const mob of [0, 1]) {
        const sz = SIZES.filter(([w]) => (w < 700) == mob), pg = pages[mob]; if (!sz.length) continue;
        await pg.setViewportSize({ width: sz[0][0], height: sz[0][1] });
        await pg.goto(`${BASE}/cases/${l === 'ru' ? 'ru/' : ''}${id}/`, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready);
        for (const [w, h] of sz) {
          await pg.setViewportSize({ width: w, height: h });
          (await pg.evaluate(measure)).forEach(x => { bad++; console.log(id, l, w + 'x' + h, x); }); n++;
        }
      }
    }
  }));
  await br.close(); console.log(`проверено ${n}, замечаний ${bad}`); process.exit(bad ? 1 : 0);
})();

// air.js — воздух на экранах главной на телефоне (FR-SITE368; владелец 30.12: «слишком прилепает друг к другу все»).
// Экран — столбик частей сверху вниз; меряем просветы между ними по нарисованному (буквы, значки, рамки), а не по рамкам строк.
//   node tools/qa/air.js [ru|en|all] [WxH …]     сайт — http://127.0.0.1:8765 (или PORT=…), экраны — IDS=mapping,pricing
// Печатает столбик каждого экрана и в конце — где тесно: между частями меньше 10 px, между кнопками шапки меньше 12, между соседними словами
// вкладок меньше 9 (компактная строка), слова под кружком, цены — меньше 17 px вокруг рамки.
const { chromium } = require('playwright');
const SIZES = ['390x664', '360x560', '375x548', '375x635', '390x620', '360x640', '393x659', '412x785', '430x739', '390x844'];
const ALL = 'hero,maturity,mapping,playbook,deploy,private,cases,pricing,faq,start';

/* в браузере: части экрана S сверху вниз [имя, верх, низ] и что закрыл кружок */
function column(id) {
  const S = document.getElementById(id), k = (window.__cv || {}).k || 1, out = [], under = [];
  const R = e => e.getBoundingClientRect();
  const shown = e => { if (!e || (e.closest('details:not([open])') && !e.closest('summary'))) return false; for (let p = e; p && p !== document.body; p = p.parentElement) { const s = getComputedStyle(p); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < 0.2) return false; } return R(e).width > 1; };
  const lines = e => { const o = [], w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const n = w.currentNode; if (!n.data.trim() || !shown(n.parentElement)) continue; const g = document.createRange(); g.selectNodeContents(n);
    const c = getComputedStyle(n.parentElement), fs = parseFloat(c.fontSize) * k * (R(n.parentElement).height / (n.parentElement.offsetHeight * k || 1) || 1), up = c.textTransform === 'uppercase' || !/[a-zа-яё]/.test(n.data);
    for (const q of g.getClientRects()) { if (q.width < 2) continue; const base = q.top + q.height * (1.02 / 1.32); o.push({ t: base - 0.73 * fs, b: base + (up ? 0 : 0.2 * fs), l: q.left, r: q.right }); } } return o; };
  const ink = L => [Math.min(...L.map(q => q.t)), Math.max(...L.map(q => q.b))];
  const text = (n, e) => { if (!shown(e)) return; const L = lines(e); if (L.length) out.push([n, ...ink(L)]); };
  const box = (n, e) => { if (shown(e)) out.push([n, R(e).top, R(e).bottom]); };
  const q = s => S.querySelector(s);
  const head = document.querySelector('#head'), bub = document.documentElement.classList.contains('has-bubble'), H = R(head), ring = { x: H.left + H.width / 2, y: H.top + H.height / 2, r: H.width / 2 + 5 * k };
  box('шапка', document.querySelector('.hdr .cta'));
  if (id === 'hero') box('плашка', document.querySelector('.speaker'));
  if (id === 'start') box('плашка', document.querySelector('.speaker'));
  text('надзаголовок', q('.kicker')); text('заголовок', q('h1, h2'));
  const pk = q('.pbx-pick');
  let tab = 99;
  if (shown(pk)) { const B = [...pk.children], T = B.map(b => lines(b)[0]); T.forEach((t, i) => { if (i % 5) tab = Math.min(tab, (t.l - T[i - 1].r) / k); }); out.push(['вкладки', Math.min(...B.map(b => R(b.querySelector('i')).top)), Math.max(...B.map(b => ink(lines(b))[1]))]); }
  const st = q('.pbx-stage');
  if (shown(st)) { const L = lines(st).map(t => [t.t, t.b]); st.querySelectorAll('*').forEach(e => { if (!shown(e) || (e.closest('svg') && e.tagName !== 'path')) return; const s = getComputedStyle(e), z = R(e); if (e.tagName !== 'path' && s.borderTopWidth === '0px' && s.backgroundImage === 'none' && !/fa-/.test(e.className)) return; if (z.height > 2) L.push([z.top, z.bottom]); });
    if (L.length) out.push(['сцена', Math.min(...L.map(a => a[0])), Math.max(...L.map(a => a[1]))]); }
  text('подпись', q('.pbx-cap'));
  if (id === 'maturity') {
    text('уровень', q('.lvnow'));
    const T = [...S.querySelectorAll('#radar .rl')].map(R); out.push(['радар', Math.min(...T.map(t => t.top + t.height * 0.2)), Math.max(...T.map(t => t.bottom - t.height * 0.2))]);
    box('шкала', q('.lvbar')); text('подпись', q('.rd-cap'));
  }
  if (id === 'cases') { const M = [...S.querySelectorAll('.mc')].map(R).filter(z => z.right > 0 && z.left < innerWidth); out.push(['ленты', Math.min(...M.map(z => z.top)), Math.max(...M.map(z => z.bottom))]); }
  box('рамка', q('.pb-card')); box('вопросы', q('.fq-r .qa:not(.qa-m)'));
  const a = [...S.querySelectorAll('.cta-v a, .cta-v button, .cs-v form, .hero-b .btn, .btn.cta-s')].find(shown);
  if (id === 'start') text('строка', q('.hero-sub, .lede, .free, p:not(.kicker)'));
  box('кнопка', a);
  if (id === 'hero') text('ссылка', q('.hero-b .link'));
  if (id === 'start') { box('соцсети', q('.soc')); text('подвал', q('.legal')); }
  /* что под кружком: только слова — рамке и краю кнопки под него заходить можно (владелец 30.12: «это ок если заходит под кружок») */
  if (bub && id !== 'hero' && id !== 'start') {
    out.push(['кружок', H.top - 5 * k, H.bottom + 5 * k]);
    lines(S).forEach(t => { const cx = Math.max(t.l, Math.min(t.r, ring.x)), cy = Math.max(t.t, Math.min(t.b, ring.y)), d = Math.hypot(cx - ring.x, cy - ring.y); if (d < ring.r - 1) under.push(Math.round(ring.r - d)); });
  }
  return { parts: out.map(p => [p[0], p[1] / k, p[2] / k]).sort((x, y) => x[1] - y[1]), H: innerHeight / k, under, tab };
}

/* в браузере: просветы между соседями в шапке (логотип, лупа, язык, меню, кнопка) */
function header() {
  const k = (window.__cv || {}).k || 1, q = s => document.querySelector(s), R = e => e.getBoundingClientRect(), g = e => { const x = document.createRange(); x.selectNodeContents(e); return R(x); };
  const A = [R(q('.logo img')), R(q('.hdr-q i') || q('.hdr-q')), g(q('.lang-b')), R(q('.burger')), R(q('.hdr .cta'))];
  return A.slice(1).map((r, i) => (r.left - A[i].right) / k);
}

async function run(lang, size, ids, port) {
  const [w, h] = size.split('x').map(Number), b = await chromium.launch(), res = [];
  const c = await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true, reducedMotion: 'reduce', locale: lang === 'ru' ? 'ru-RU' : 'en-US' }), p = await c.newPage();
  await p.goto('http://127.0.0.1:' + port + '/?lang=' + lang); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
  for (const id of ids) {
    await p.evaluate(i => { location.hash = '#' + i; }, id);
    await p.waitForFunction(i => document.getElementById(i).classList.contains('on') && (/^(hero|start)$/.test(i) || document.querySelector('#head.bubble')), id); await p.waitForTimeout(/^(hero|start)$/.test(id) ? 1300 : 550);
    res.push([id, await p.evaluate(column, id)]);
  }
  res.header = await p.evaluate(header); await b.close(); return res;
}
module.exports = { run, column, SIZES, ALL };

if (require.main === module) (async () => {
  const A = process.argv.slice(2), lang = /^(ru|en|all)$/.test(A[0]) ? A.shift() : 'all', sizes = A.length ? A : SIZES, ids = (process.env.IDS || ALL).split(','), port = process.env.PORT || 8765, bad = [];
  let n = 0;
  for (const s of sizes) for (const l of lang === 'all' ? ['ru', 'en'] : [lang]) { const res = await run(l, s, ids, port);
    if (Math.min(...res.header) < 12) bad.push(`${s} ${l} шапка: ${res.header.map(x => x.toFixed(1)).join(' ')} px`);
    for (const [id, r] of res) {
    n++; if (r.tab < 9) bad.push(`${s} ${l} ${id}: между словами вкладок ${r.tab.toFixed(1)} px`);
    let line = '', pb = null, pn = '';
    for (const [n, t, z] of r.parts) {
      const g = pb == null ? null : t - pb;
      line += (g == null ? '' : ' ←' + g.toFixed(0) + '→ ') + n + ' ' + (z - t).toFixed(0);
      if (g != null && g < (n === 'рамка' || pn === 'рамка' ? 17 : 10) && n !== 'кружок' && pn !== 'кружок') bad.push(`${s} ${l} ${id}: ${pn} → ${n} ${g.toFixed(1)} px`);
      if (pb == null || z > pb) { pb = z; pn = n; }
    }
    if (r.under.length) bad.push(`${s} ${l} ${id}: слова под кружком на ${Math.max(...r.under)} px`);
    console.log(s.padEnd(8), l, id.padEnd(9), line, ' низ', (r.H - pb).toFixed(0));
  } }
  console.log('экранов ' + n + ', ' + (bad.length ? 'тесно ' + bad.length + '\n' + bad.join('\n') : 'тесно 0'));
})();

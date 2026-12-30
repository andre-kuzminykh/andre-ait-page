// Всё ли стоит по середине (FR-SITE365; владелец 29.12, снимок шапки: «по середине все — че неровно то»): значок — в середине своего кружка,
// надпись — в середине кнопки, соседи в шапке — одной высоты. Меряется нарисованное, а не рамки: рамки и раньше были ровными, а браузер
// округлял базовую линию строки, и значок с надписью стояли на 1 px выше. Все экраны и окна главной, меню, письмо, поиск, страница кейса,
// оглавление, «Обо мне», лендинг, политика.
//
//   node tools/qa/centered.js [адрес, по умолчанию http://127.0.0.1:8765] [390x844 1440x900 …]   печатает всё, что сдвинуто больше чем на 0,6 px
//   … --quick   только шапка, первый экран, окно, письмо, поиск и кейс — для тестов;   --tol=0.3   строже, чем 0,6 px
const { chromium } = require('playwright'), zlib = require('zlib');
const ARG = process.argv.slice(2), QUICK = ARG.includes('--quick'), URL0 = ARG.find(a => a.startsWith('http')) || 'http://127.0.0.1:8765', SIZES = ARG.filter(a => /^\d+x\d+$/.test(a)).map(s => s.split('x').map(Number)), TOL = +(ARG.find(a => a.startsWith('--tol=')) || '--tol=0.6').slice(6), S = 3;

/* PNG без зависимостей: 8 бит, RGB или RGBA, без чересстрочности — таким его отдаёт Chromium */
function png(buf) {
  let p = 8, w, h, c, idat = [];
  while (p < buf.length) { const n = buf.readUInt32BE(p), t = buf.toString('latin1', p + 4, p + 8), d = buf.subarray(p + 8, p + 8 + n);
    if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); c = d[9] === 6 ? 4 : 3; } else if (t === 'IDAT') idat.push(d); p += 12 + n; }
  const r = zlib.inflateSync(Buffer.concat(idat)), L = w * c, o = Buffer.alloc(L * h);
  for (let y = 0; y < h; y++) { const f = r[y * (L + 1)];
    for (let x = 0; x < L; x++) { const v = r[y * (L + 1) + 1 + x], a = x >= c ? o[y * L + x - c] : 0, b = y ? o[(y - 1) * L + x] : 0, q = x >= c && y ? o[(y - 1) * L + x - c] : 0;
      let e = 0; if (f === 1) e = a; else if (f === 2) e = b; else if (f === 3) e = (a + b) >> 1; else if (f === 4) { const z = a + b - q, i = Math.abs(z - a), j = Math.abs(z - b), k = Math.abs(z - q); e = i <= j && i <= k ? a : j <= k ? b : q; }
      o[y * L + x] = (v + e) & 255; } }
  return { w, h, at: (x, y) => { const i = y * L + x * c; return [o[i], o[i + 1], o[i + 2]]; } };
}
/* границы рисунка в участке: всё, что отличается от фона (самый частый цвет участка) не меньше чем на половину самого сильного отличия */
function ink(im, x0, y0, x1, y1) {
  x0 = Math.max(0, Math.round(x0)); y0 = Math.max(0, Math.round(y0)); x1 = Math.min(im.w, Math.round(x1)); y1 = Math.min(im.h, Math.round(y1));
  const m = new Map(), D = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const k = im.at(x, y).map(v => v >> 3).join(); m.set(k, (m.get(k) || 0) + 1); }
  let bg = null, n = 0, all = 0; for (const [k, v] of m) { all += v; if (v > n) { n = v; bg = k; } } if (!bg || n / all < 0.3) return null;
  bg = bg.split(',').map(v => v * 8 + 4); let mx = 0; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) mx = Math.max(mx, D(im.at(x, y), bg)); if (mx < 90) return null;
  let a = 1e9, b = -1, c = 1e9, d = -1; for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) if (D(im.at(x, y), bg) > mx / 2) { a = Math.min(a, x); b = Math.max(b, x + 1); c = Math.min(c, y); d = Math.max(d, y + 1); }
  return { x: (a + b) / 2, y: (c + d) / 2, top: c, bot: d, y0, y1 };
}
/* что мерить: кнопки и кружки со значком; у надписи — одна прописная буква без хвостов: «Й» торчит вверх, «Ц» и «Д» вниз, а у строчных середина
   рисунка вообще зависит от букв. Значок над подписью (функции на телефоне) — стопка: меряется целиком, и считается среднее по ряду одинаковых
   кнопок, у каждого значка своя высота. Большие кнопки с рисунком (шаги методологии) и ручка «Рентгена», которая едет, — не про это */
const FIND = () => { const W = innerWidth, H = innerHeight, out = [];
  const vis = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); if (r.width < 14 || r.height < 14 || r.left < 0 || r.top < 0 || r.right > W || r.bottom > H || s.visibility !== 'visible') return null;
    for (let p = e; p; p = p.parentElement) if (+getComputedStyle(p).opacity < 0.95) return null; const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return t && (e.contains(t) || t.contains(e)) ? r : null; };
  document.querySelectorAll('button, a.btn, .btn, [role="button"], .tkx-n, .lm i, .up, .arw').forEach(e => {
    const round = parseFloat(getComputedStyle(e).borderTopLeftRadius) > 5; if (e.tagName === 'I') { e = e.parentElement; const q = e.getBoundingClientRect(); if (Math.abs(q.width - q.height) > 1 || q.width > 120 || e.childNodes.length > 2) return; }
    const r = vis(e); if (!r || r.height > 64 && Math.abs(r.width - r.height) > 2 || e.matches('.xr-k, .mt button') || out.some(o => o.x === r.x && o.y === r.y && o.w === r.width)) return; const parts = [];
    e.querySelectorAll('i, svg').forEach(i => { const q = i.getBoundingClientRect(); if (q.width > 4 && getComputedStyle(i).display !== 'none') parts.push({ k: 'значок', x: q.x, w: q.width, y: q.y, h: q.height }); });
    const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { if (!n.textContent.trim()) continue; const g = document.createRange(); g.selectNodeContents(n); const q = g.getClientRects(), up = getComputedStyle(n.parentElement).textTransform === 'uppercase';
      if (q.length !== 1 || !up && /[a-zа-яё]/.test(n.textContent)) continue; const at = n.textContent.search(/[AEFHIKLMNPRTXАВЕИКМНПРТХ]/i); if (at < 0) continue;
      g.setStart(n, at); g.setEnd(n, at + 1); const c = g.getBoundingClientRect(); parts.push({ k: 'надпись «' + n.textContent.trim().slice(0, 22) + '»', x: c.x, w: c.width, y: c.y, h: c.height }); }
    const lines = new Set(parts.map(p => Math.round((p.y + p.h / 2) / 9))); if (!parts.length || lines.size > 1 && parts.length > 2 && getComputedStyle(e).flexDirection !== 'column' || !round && parts.length === 1 && parts[0].k !== 'значок') return;
    out.push({ n: e.id ? '#' + e.id : (e.className && e.className.baseVal === undefined ? '.' + String(e.className).trim().split(/\s+/).join('.') : e.tagName), x: r.x, y: r.y, w: r.width, h: r.height, solo: parts.length === 1 && parts[0].k === 'значок' && Math.abs(r.width - r.height) < 2, parts: getComputedStyle(e).flexDirection === 'column' && parts.length > 1 ? [{ k: 'стопка', x: r.x + 4, w: r.width - 8 }] : parts }); });
  return out; };
(async () => {
  const b = await chromium.launch(), seen = new Map(); let n = 0;
  async function look(p, where) {
    const l0 = await p.evaluate(FIND); if (!l0.length) return; const im = png(await p.screenshot()), l1 = await p.evaluate(FIND), rows = {};
    /* что едет, пока делается снимок (карточка в окне уезжает после «Отправил»), не меряем: рамка и рисунок — из разных кадров */
    const near = (a, b) => Math.abs(a.x - b.x) + Math.abs(a.y - b.y) + Math.abs(a.w - b.w) < 0.3, list = l0.filter(c => l1.some(o => o.n === c.n && near(o, c) && o.parts.length === c.parts.length && o.parts.every((q, i) => near(q, c.parts[i]))));
    for (const c of list) for (const q of c.parts) { const m = Math.min(5, c.h * 0.12), i = ink(im, (q.x - (q.k === 'значок' ? 1 : 0)) * S, (c.y + m) * S, (q.x + q.w + (q.k === 'значок' ? 1 : 0)) * S, (c.y + c.h - m) * S); if (!i || i.top <= i.y0 + 1 || i.bot >= i.y1 - 1) continue; n++;
      const dy = i.y / S - c.y - c.h / 2, dx = c.solo ? i.x / S - c.x - c.w / 2 : 0;
      if (q.k === 'стопка') { const r = rows[c.w.toFixed() + '×' + c.h.toFixed()] = rows[c.w.toFixed() + '×' + c.h.toFixed()] || []; r.push(dy); continue; }
      if (Math.abs(dy) > TOL || Math.abs(dx) > TOL) { const k = [c.n, q.k.replace(/«.*»/, ''), (Math.round(dy * 2) / 2), (Math.round(dx * 2) / 2)].join('|'); if (!seen.has(k)) seen.set(k, { where: [], t: `${c.n} ${Math.round(c.w)}×${Math.round(c.h * 10) / 10} — ${q.k}: по высоте ${dy.toFixed(2)}${c.solo ? ', по ширине ' + dx.toFixed(2) : ''}` }); seen.get(k).where.push(where); } }
    for (const [k, v] of Object.entries(rows)) { const dy = v.reduce((a, b) => a + b) / v.length; if (Math.abs(dy) > TOL) seen.set(k + where, { where: [where], t: `ряд из ${v.length} кнопок ${k} — значок с подписью: по высоте в среднем ${dy.toFixed(2)}` }); } }
  for (const [w, h] of SIZES.length ? SIZES : [[390, 844], [390, 664], [375, 548], [412, 915], [1440, 900], [1280, 800]]) { const ph = w < 800, c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: S, isMobile: ph, hasTouch: ph }), p = await c.newPage(), go = async u => { await p.goto(URL0 + u, { waitUntil: 'load' }); await p.addStyleTag({ content: '.fx{display:none!important}.head video,.head img{visibility:hidden!important}' }); await p.waitForTimeout(1500); };
    for (const l of ['ru', 'en']) { const at = s => `${w} ${l} ${s}`;
      await go('/?lang=' + l); await look(p, at('hero')); if (ph) { await p.evaluate(() => document.querySelector('#burger').click()); await p.waitForTimeout(500); await look(p, at('меню')); await p.keyboard.press('Escape'); }
      for (const s of QUICK ? ['hero', 'deploy'] : ['hero', 'maturity', 'mapping', 'playbook', 'deploy', 'private', 'cases', 'pricing', 'faq', 'start']) { await go('/?lang=' + l + '#' + s); await look(p, at(s));
        const more = await p.evaluate(() => { const e = [...document.querySelectorAll('.slide.on [data-more], .slide.on [data-tk-open]')].find(x => x.offsetWidth); if (e) e.click(); return !!e; });
        if (more) { await p.waitForTimeout(3200); await look(p, at('окно ' + s)); await p.keyboard.press('Escape'); await p.waitForTimeout(500); } }
      await go('/?lang=' + l); await p.evaluate(() => document.querySelector('#mw-l').click()); await p.waitForTimeout(700); await look(p, at('письмо')); await p.keyboard.press('Escape'); await p.evaluate(() => document.querySelector('#hdr-q').click()); await p.waitForTimeout(900); await look(p, at('поиск'));
      const r = l === 'ru' ? 'ru/' : ''; await go('/cases/' + r + 'm09-01/'); await look(p, at('кейс')); if (QUICK) continue; await p.evaluate(() => scrollTo(0, document.body.scrollHeight)); await p.waitForTimeout(900); await look(p, at('конец кейса'));
      await p.evaluate(() => { const e = document.querySelector('.rel'); if (e) e.scrollIntoView({ block: 'center' }); }); await p.waitForTimeout(900); await look(p, at('похожие'));
      for (const u of ['/cases/' + r, '/about/' + r, '/ai-strategy/' + r, '/privacy/' + r]) { await go(u); await look(p, at(u)); } }
    await c.close(); }
  await b.close(); for (const v of seen.values()) console.log(v.t + '   [' + v.where.slice(0, 3).join('; ') + (v.where.length > 3 ? ` и ещё ${v.where.length - 3}` : '') + ']');
  console.log(`промерено ${n}, неровно ${seen.size}`); process.exit(seen.size ? 1 : 0);
})();

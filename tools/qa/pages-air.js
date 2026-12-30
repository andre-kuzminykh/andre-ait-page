/* Воздух на телефоне у «Обо мне» и лендинга ИИ-стратегии (FR-SITE368): имя не заходит под плашку с голосом, ссылка или кнопка не касается
   карточки под ней, последняя карточка не уходит за низ экрана. У главной своя проверка — air.js.

     python3 -m http.server 8765                       # из корня репозитория
     node tools/qa/pages-air.js                        # пять размеров, обе страницы, оба языка
     node tools/qa/pages-air.js 390x664 360x560        # свои размеры;  ALL=1 — напечатать все просветы, PORT=… — другой адрес */
const { chromium } = require('playwright');
const SIZES = process.argv.slice(2).length ? process.argv.slice(2) : ['390x664', '360x560', '375x548', '412x785', '390x844'];
const PAGES = ['/about/', '/about/ru/', '/ai-strategy/', '/ai-strategy/ru/'], MIN = 10;

(async () => {
  const b = await chromium.launch(), jobs = SIZES.flatMap(s => PAGES.map(u => [s, u]));
  let n = 0, bad = 0;
  const one = async ([sz, u]) => {
    const [w, h] = sz.split('x').map(Number), c = await b.newContext({ viewport: { width: w, height: h }, isMobile: true, hasTouch: true, reducedMotion: 'reduce' }), p = await c.newPage();
    await p.goto('http://127.0.0.1:' + (process.env.PORT || 8765) + u); await p.waitForTimeout(700);
    for (const id of await p.$$eval('.slide', a => a.map(e => e.id))) {
      if (id === 'cases' || id === 'pricing') continue;   // они — с главной, их меряет air.js
      await p.evaluate(id => { location.hash = '#' + id; }, id); await p.waitForTimeout(800);
      const r = await p.evaluate(id => {
        const S = document.getElementById(id), R = e => e.getBoundingClientRect(), vis = a => [...a].filter(e => R(e).height), out = {};
        if (S.classList.contains('scene')) {
          const h1 = S.querySelector('.h1'), last = vis(S.querySelector('.hero-txt').children).pop();
          out['плашка → заголовок'] = Math.round(R(h1).top + parseFloat(getComputedStyle(h1).fontSize) * 0.2 - R(document.querySelector('.speaker')).bottom);
          out['до низа экрана'] = Math.round(innerHeight - R(last).bottom);
          return out;
        }
        const sp = S.querySelector('.split'); if (!sp) return out;
        const v = S.querySelector('.vis'), last = vis(sp.children[0].children).pop(), a = last.querySelector('a') || last;
        out['текст → рисунок'] = Math.round(R(v.classList.contains('vis-fill') ? v.firstElementChild : v.querySelector('.lvnow') || v).top - R(a).bottom);
        const card = vis(v.querySelectorAll('li, .ag-c, .pm-lane')).pop(); if (card) out['до низа экрана'] = Math.round(innerHeight - R(card).bottom);
        return out;
      }, id);
      const low = Object.values(r).some(x => x < MIN); n++; if (low) bad++;
      if (low || process.env.ALL) console.log(sz, u, id, Object.entries(r).map(([k, x]) => k + ' ' + x).join(', '));
    }
    await c.close();
  };
  await Promise.all([0, 1, 2, 3].map(async () => { while (jobs.length) await one(jobs.shift()); }));
  await b.close();
  console.log('экранов ' + n + ', тесно ' + bad);
})();

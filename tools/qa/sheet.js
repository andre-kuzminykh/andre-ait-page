/* Лист для владельца: экраны одной страницы рядом, одной картинкой; с прежней версией рядом — «Было» и «Стало». Снимки 2×, движения нет,
   поэтому один и тот же экран снимается одинаково.

     python3 -m http.server 8765                                                    # из корня репозитория
     node tools/qa/sheet.js лист.png 390x664 ru                                     # все десять экранов главной
     node tools/qa/sheet.js лист.png 1440x900 en hero,deploy,pricing                # выбранные
     node tools/qa/sheet.js лист.png 1440x900,390x664 ru hero,pricing,start         # компьютер сверху, телефон снизу
     node tools/qa/sheet.js окна.png 390x664 ru win:hero,win:playbook,win:private   # окна этих экранов
     node tools/qa/sheet.js лист.png 390x664 ru hero,cv-now,cv-end /about/ru/       # экраны другой страницы

   «Было — стало»: прежнее состояние — рядом, отдельной рабочей копией и своим сервером, его порт — в WAS:

     git worktree add ../ait-was <SHA> && (cd ../ait-was && python3 -m http.server 8767 &)
     WAS=8767 node tools/qa/sheet.js было-стало.png 390x664 ru maturity,private,pricing,start
     git worktree remove ../ait-was                                                 # потом убрать */
const { chromium } = require('playwright');
const [out, size, lang = 'ru', pick = '', path = '/'] = process.argv.slice(2), PORT = process.env.PORT || 8765;
if (!out || !/^\d+x\d+(,\d+x\d+)*$/.test(size || '')) { console.log('node tools/qa/sheet.js <файл.png> <ШxВ[,ШxВ]> [ru|en] [экран,win:экран…] [страница]'); process.exit(1); }
const sizes = size.split(',').map(s => s.split('x').map(Number)), hand = (w, h) => w < 1000 || h < 500, G = 18, W = 1760;

(async () => {
  const b = await chromium.launch();
  const row = async (port, w, h) => {
    const touch = hand(w, h), c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: touch, hasTouch: touch, reducedMotion: 'reduce', locale: lang === 'ru' ? 'ru-RU' : 'en-US' });
    const p = await c.newPage(), shots = [];
    await p.goto('http://127.0.0.1:' + port + path + (path === '/' ? '?lang=' + lang : '')); await p.waitForTimeout(1200);
    const all = await p.$$eval('.slide', a => a.map(e => e.id));
    for (const s of pick ? pick.split(',') : all) {
      const win = s.startsWith('win:'), id = win ? s.slice(4) : s;
      if (!all.includes(id)) { console.log('нет экрана', id, '— есть:', all.join(', ')); continue; }
      await p.evaluate(x => { location.hash = '#' + x; }, id); await p.waitForTimeout(1500);
      if (win) { await p.evaluate(x => { const e = [...document.querySelectorAll(`#${x} [data-more], #${x} [data-tk-open]`)].find(e => e.offsetWidth); if (e) { e.click(); document.activeElement.blur(); } else console.log('нет окна'); }, id); await p.waitForTimeout(1500); }
      shots.push('data:image/png;base64,' + (await p.screenshot()).toString('base64'));
      if (win) { await p.keyboard.press('Escape'); await p.waitForTimeout(500); }
    }
    await c.close(); return shots;
  };
  const rows = async port => { const r = []; for (const [w, h] of sizes) r.push(await row(port, w, h)); return r; };
  const was = process.env.WAS ? await rows(process.env.WAS) : null, now = await rows(PORT);
  /* один размер — снимки крупно, по пять телефонов или три компьютера в ряд; несколько — ряды одной ширины, телефоны все в один ряд */
  const line = (a, i) => { const [w, h] = sizes[i], touch = hand(w, h), one = sizes.length < 2, n = Math.min(a.length, one ? was ? a.length : touch ? 5 : 3 : touch ? 10 : 3);
    const sw = one ? touch ? Math.min(340, Math.round(500 * w / h)) : 560 : (W - G * (n - 1)) / n;
    return `<div class=r style="grid-template-columns:repeat(${n},${sw}px)">${a.map(u => `<img class=${touch ? 't' : 'c'} src="${u}">`).join('')}</div>`; }, block = r => r.map(line).join('');
  const c = await b.newContext({ viewport: { width: 1800, height: 1200 }, deviceScaleFactor: 2 }), p = await c.newPage();
  await p.goto('http://127.0.0.1:' + PORT + '/404-sheet').catch(() => {});   // тот же адрес — чтобы шрифт сайта загрузился
  await p.setContent(`<link rel=stylesheet href="/cases/story/page.css"><style>html,body{margin:0;background:#17171b}#q{display:grid;gap:20px;padding:34px;width:max-content;color:#fff;font-family:"JetBrains Mono",monospace}
    h2{margin:0;font-size:26px;line-height:1.3;font-weight:700}.o{color:#ff8a33}.n{color:#a071ff;margin-top:12px}.r{display:grid;gap:${G}px}img{display:block;box-sizing:border-box;width:100%;border:1px solid #33333c;border-radius:12px}.t{border-radius:${sizes.length > 1 ? 14 : 22}px}</style>
    <div id=q>${was ? '<h2 class=o>Было</h2>' + block(was) + '<h2 class=n>Стало</h2>' : ''}${block(now)}</div>`, { waitUntil: 'load' });
  await p.waitForFunction(() => [...document.images].every(x => x.complete && x.naturalWidth)); await p.waitForTimeout(400);
  await (await p.$('#q')).screenshot({ path: out }); await b.close();
  console.log(out, now.map(r => r.length).join(' + ') + ' экр.');
})();

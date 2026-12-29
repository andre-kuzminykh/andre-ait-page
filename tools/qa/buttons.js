// где и какого размера кнопки и заголовки у каждого экрана: node tools/qa/buttons.js <ru|en> <WxH …>
const { chromium } = require('playwright');
const [lang, ...sizes] = process.argv.slice(2);
(async () => { const br = await chromium.launch(); await Promise.all(sizes.map(async sz => { const [w, h] = sz.split('x').map(Number), cx = await br.newContext({ viewport: { width: w, height: h }, reducedMotion: 'reduce' }), pg = await cx.newPage(); pg.on('pageerror', e => console.log('ERR', e.message));
  await pg.goto(`http://127.0.0.1:8765/${process.env.PAGE || ''}?lang=${lang}`, { waitUntil: 'load' }); await pg.waitForTimeout(700); const out = [sz];
  const ids = await pg.evaluate(() => Array.from(document.querySelectorAll('.slide')).map(s => s.id));
  for (const id of ids) { await pg.evaluate(id => { location.hash = '#' + id; const a = document.querySelector('[data-go="' + id + '"]'); if (a) a.click(); }, id); await pg.waitForTimeout(500);
    out.push(await pg.evaluate(id => { const s = document.getElementById(id), c = window.__cv || { k: 1, x: 0, y: 0 }, R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map((v, i) => Math.round((i < 2 ? v - (i ? c.y : c.x) : v) / c.k)); };
      const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).visibility !== 'hidden' && !e.closest('[hidden]') && getComputedStyle(e).display !== 'none'; };
      const b = Array.from(s.querySelectorAll('.btn,.t-go,.cs-q')).filter(vis).map(e => e.textContent.trim().slice(0, 14) + ' ' + JSON.stringify(R(e))), t = s.querySelector('.h1,.h2'); return id.padEnd(9) + (s.classList.contains('on') ? '' : '!off ') + ' T' + JSON.stringify(R(t)) + '  ' + b.join(' | '); }, id)); }
  console.log(out.join('\n')); await cx.close(); })); await br.close(); })();

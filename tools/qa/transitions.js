// все переходы между экранами: node tools/qa/transitions.js <ru|en> <WxH> [страниц]; холст появился и убран, классов не осталось, ошибок нет, время кадра
const { chromium } = require('playwright');
const [lang, wh, np] = process.argv.slice(2), [W, H] = wh.split('x').map(Number);
const IDS = ['hero', 'maturity', 'mapping', 'playbook', 'deploy', 'private', 'cases', 'pricing', 'faq', 'start'], PATH = /^(mapping|playbook|deploy|private)$/;
(async () => {
  const b = await chromium.launch(), ph = W < 800, q = [], bad = [], ms = [];
  for (const a of IDS) for (const c of IDS) if (a !== c) q.push([a, c]);
  await Promise.all(Array.from({ length: +(np || 3) }, async () => {
    const cx = await b.newContext({ viewport: { width: W, height: H }, hasTouch: ph, isMobile: ph }), pg = await cx.newPage(); let err = [];
    pg.on('pageerror', e => err.push(e.message));
    await pg.addInitScript(() => { const r = window.requestAnimationFrame; window.__t = []; window.requestAnimationFrame = f => r.call(window, t => { const fx = !!document.querySelector('canvas.fx'), s = performance.now(); f(t); if (fx) window.__t.push(performance.now() - s); }); });
    while (q.length) {
      const [a, c] = q.shift(); err = [];
      await pg.goto('about:blank'); await pg.goto('http://127.0.0.1:8765/?lang=' + lang + '#' + a); await pg.waitForTimeout(PATH.test(a) ? 2600 : a === 'hero' ? 3000 : 900);
      const r = await pg.evaluate(async ([a, c, D]) => {
        const S = document.querySelectorAll('section.slide'), W = ms => new Promise(r => setTimeout(r, ms)); window.__t = [];
        const go = document.querySelector('[data-go="' + c + '"]');
        if (go) go.click(); else window.dispatchEvent(new KeyboardEvent('keydown', { key: c === 'start' ? 'End' : 'Home' }));
        await W(330); const cv = document.querySelector('canvas.fx'); let ink = 0;
        if (cv) { const x = cv.getContext('2d'), d = x.getImageData(0, 0, cv.width, cv.height).data; for (let i = 3; i < d.length; i += 40) if (d[i] > 20) ink++; }
        await W(1650);
        return { cv: !!cv, ink, left: document.querySelectorAll('canvas.fx,.fx-o,.fx-i,.fx-a').length, on: [...S].filter(s => s.classList.contains('on')).map(s => s.id).join(), t: window.__t.slice() };
      }, [a, c]);
      const path = PATH.test(a) && PATH.test(c); r.t.forEach(t => ms.push(t));
      if (r.on !== c || err.length || r.left || (path ? r.cv : (!r.cv || r.ink < 20))) bad.push(a + '→' + c + ' ' + JSON.stringify({ ...r, t: r.t.length }) + ' ' + err.join('; '));
    }
    await cx.close();
  }));
  ms.sort((x, y) => x - y); console.log(lang, wh, 'пар 90; плохих', bad.length, '; кадр JS, мс: медиана', ms[ms.length >> 1].toFixed(1), '95% —', ms[Math.floor(ms.length * 0.95)].toFixed(1), 'макс', ms[ms.length - 1].toFixed(1)); bad.forEach(x => console.log('  ✗', x));
  await b.close();
})();

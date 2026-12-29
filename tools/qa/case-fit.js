// страница кейса нового вида (FR-SITE351): помещается ли каждый шаг сцены и все блоки — 16 размеров, два языка, около минуты
// node tools/qa/case-fit.js <id кейса> [WxH …] ; сайт — python3 -m http.server 8765 из корня. Пусто в ответе — всё помещается
const { chromium } = require('playwright');
const [id, ...only] = process.argv.slice(2);
const SIZES = only.length ? only : ['1440x900', '1280x720', '1366x768', '1024x768', '1920x1080', '2560x1440', '980x669', '800x600', '768x1024', '820x1180', '390x844', '412x915', '375x667', '360x640', '320x568', '844x390'];
(async () => {
  const br = await chromium.launch(), q = SIZES.flatMap(s => ['ru', 'en'].map(l => [s, l])); let bad = 0, n = 0;
  await Promise.all(Array.from({ length: 4 }, async () => {
    while (q.length) {
      const [s, l] = q.shift(), [w, h] = s.split('x').map(Number);
      // без движения: состояние шага — сразу, мерить можно без пауз
      const cx = await br.newContext({ viewport: { width: w, height: h }, isMobile: w < 700, hasTouch: w < 900, reducedMotion: 'reduce' }), pg = await cx.newPage(), say = (...a) => { bad++; console.log(l, s, ...a); };
      pg.on('pageerror', e => say('ОШИБКА', e.message));
      await pg.goto(`http://127.0.0.1:8765/cases/${l === 'ru' ? 'ru/' : ''}${id}/`, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready);
      const out = await pg.evaluate(async () => {
        const $ = (s) => document.querySelector(s), W = innerWidth, H = innerHeight, res = [], f = () => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
        const R = (e) => e.getBoundingClientRect(), hit = (a, b) => a.left < b.right - 1 && b.left < a.right - 1 && a.top < b.bottom - 1 && b.top < a.bottom - 1;
        /* место самих букв, а не строки-блока: блок тянется во всю колонку */
        const ink = (e) => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); };
        /* у крупной цифры место шрифта выше и ниже самой цифры — его не считаем */
        const cut = (r) => ({ left: r.left, right: r.right, top: r.top + r.height * 0.18, bottom: r.bottom - r.height * 0.18 });
        if (document.documentElement.scrollWidth > W) res.push('шире окна на ' + (document.documentElement.scrollWidth - W));
        const b = R($('.hero .btn')); if (b.bottom > H - 4) res.push('титул: кнопка ниже первого экрана на ' + Math.round(b.bottom - H));
        if (R($('.hero-t')).top < R($('#hdr')).bottom - 2) res.push('титул: текст под шапкой');
        document.querySelectorAll('h1 .l,.ask p,.nl,.n1,.n2,.end .ln,.nu,.fin h2,.fin p,.strip-h h2').forEach(e => { const r = ink(e); if (r.right > W - 6 || r.left < 6) res.push('за краем: ' + e.textContent.slice(0, 40)); });
        const run = R($('#run')), N = document.querySelectorAll('.sx li').length, top = run.top + scrollY;
        for (let i = 0; i < N; i++) {
          scrollTo(0, top + (run.height - H) * (i + 0.5) / N); await f();
          const li = $('.sx li.on'), t = [...li.children].map(ink), wk = R($('.wk')), up = R($('#up')), ct = $('.ct'), c = [cut(ink(ct.children[0])), ink(ct.children[1])], at = 'шаг ' + i + ': ';
          const low = Math.max(...t.map(r => r.bottom), c[1].bottom); if (low > H - 6) res.push(at + 'ниже экрана на ' + Math.round(low - H + 6));
          if (R(li).top < wk.bottom + 14) res.push(at + 'текст на полосе');
          if (t.some(r => c.some(x => hit(r, x)))) res.push(at + 'число на тексте');
          if ($('#up').classList.contains('on') && t.some(r => hit(r, up))) res.push(at + 'текст под кнопкой «наверх»');
          if (c.some(r => r.right > W - 6)) res.push(at + 'число за краем');
          document.querySelectorAll('.b').forEach(x => { const m = x.querySelector('em'), ic = x.querySelector('i'); if (getComputedStyle(m).display === 'none' || getComputedStyle(m).opacity === '0' || getComputedStyle(x).opacity === '0') return; const y = ink(m), z = R(x);
            if (y.right > z.right - 3 || y.top < R(ic).bottom - 1) res.push(at + 'имя в бруске: ' + m.textContent); });
          document.querySelectorAll('.lp.on span').forEach(x => { const y = ink(x), p = ink(document.querySelector(document.querySelector('#run').classList.contains('is-a') ? '.pa' : '.pb')); if (y.left < 4 || y.right > W - 4 || getComputedStyle(x.parentNode).opacity !== '0' && hit(y, p)) res.push(at + 'подпись возврата'); });
        }
        /* одно и то же на нескольких шагах — одной строкой */
        const g = {}; res.forEach(x => { const m = x.match(/^шаг (\d+): (.*)$/); if (m) (g[m[2]] = g[m[2]] || new Set()).add(m[1]); else g[x] = g[x] || new Set(); });
        return Object.entries(g).map(([k, v]) => k + (v.size ? ' — шаги ' + [...v].join(', ') : ''));
      });
      n++; out.forEach(x => say(x)); await cx.close();
    }
  }));
  await br.close(); console.log(`проверено ${n}, замечаний ${bad}`); process.exit(bad ? 1 : 0);
})();

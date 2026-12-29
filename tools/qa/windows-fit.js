// все окна и контур на всех размерах: без прокрутки, без наездов, без выхода за лист. node tools/qa/windows-fit.js [размеры…]
const { chromium } = require('playwright');
const Z = process.argv.slice(2).length ? process.argv.slice(2) : ['1440x900','1366x768','1366x650','1280x720','1024x768','1024x600','820x1180','1920x1080','2560x1440','390x844','390x664','360x640','320x568','430x932','844x390'];
const W = ['hero','maturity','mapping','playbook','deploy','support','pricing'];
(async () => {
  const br = await chromium.launch(), jobs = []; for (const z of Z) for (const l of ['ru','en']) jobs.push([z, l]); let n = 0;
  await Promise.all(Array.from({ length: 4 }, async () => { while (jobs.length) {
    const [z, l] = jobs.shift(), [w, h] = z.split('x').map(Number), mob = Math.min(w, h) < 700 && (w < 700 || h < 500);
    const cx = await br.newContext({ viewport: { width: w, height: h }, isMobile: mob, hasTouch: mob, reducedMotion: 'reduce' }), pg = await cx.newPage(); pg.on('pageerror', e => console.log('ERR', z, l, e.message));
    await pg.goto('http://127.0.0.1:8765/?lang=' + l, { waitUntil: 'domcontentloaded' }); await pg.waitForTimeout(900);
    const chk = (root, sc, sel) => pg.evaluate(([root, sc, sel]) => {
      const o = [], S = document.querySelector(sc), s = S.getBoundingClientRect(), D = S.scrollHeight - S.clientHeight; if (D > 1) o.push('прокрутка ' + D);
      if (S.scrollWidth > S.clientWidth + 1) o.push('шире ' + (S.scrollWidth - S.clientWidth));
      const p = document.querySelector(root), T = []; const tw = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
      while (tw.nextNode()) { const t = tw.currentNode; if (!t.data.trim()) continue; const e = t.parentElement, cs = getComputedStyle(e); if (cs.visibility === 'hidden' || e.closest('.gh, [hidden], .bk-f, .xr-t, .lm-nx') || (e.closest('.bk.one-p') && e.closest('.bk-m[data-m=t]'))) continue; if (e.closest('small') && !e.closest('.on')) continue; if (e.closest('.nc') && e.closest('.nc').dataset.k !== '0') continue;
        const r = document.createRange(); r.selectNodeContents(t); for (const q of r.getClientRects()) if (q.width > 1 && q.height > 1) T.push([t.data.trim().slice(0, 22), q]); }
      T.forEach(([t, q]) => { if (q.right > s.right - 6 || q.left < s.left + 6) o.push('край «' + t + '» ' + Math.round(Math.max(q.right - s.right, s.left - q.left))); });
      for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) { const a = T[i][1], b = T[j][1], ix = Math.min(a.right, b.right) - Math.max(a.left, b.left), iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); if (ix > 2 && iy > Math.min(a.height, b.height) * 0.45 && T[i][0] !== T[j][0]) o.push('наезд «' + T[i][0] + '» / «' + T[j][0] + '»'); }
      const go = p.querySelector('.btn').getBoundingClientRect(); if (go.bottom > s.bottom - 6 && D <= 1) o.push('кнопка ниже листа ' + Math.round(go.bottom - s.bottom));
      const x = document.querySelector(sel).getBoundingClientRect(); T.forEach(([t, q]) => { if (Math.min(q.right, x.right) - Math.max(q.left, x.left) > 1 && Math.min(q.bottom, x.bottom) - Math.max(q.top, x.top) > 1 && !/^\s*$/.test(t)) { const e = document.elementFromPoint(x.left + x.width / 2, x.top + x.height / 2); if (e && !e.closest('.btn')) o.push('под крестиком «' + t + '»'); } });
      const B = e => e && e.getBoundingClientRect(), I = B(p.querySelector('.nt-i')), C = p.querySelectorAll('.nc:not(.gh)'); if (I && I.height) C.forEach(c => { if (+getComputedStyle(c).opacity > 0 && B(c).bottom > I.top - 4) o.push('значки под карточкой ' + Math.round(B(c).bottom - I.top)); });
      p.querySelectorAll('.bk-t button, .pc-u, .pc-n, .szs span, .lt-t button, .dq-a button, .lm-h .l, .btn span, .nc-h > span:last-child, .bk-t:not(:has(button))').forEach(e => { const r = document.createRange(); r.selectNodeContents(e); const k = new Set([...r.getClientRects()].filter(q => q.width > 1).map(q => Math.round(q.bottom / 6))); const lh = parseFloat(getComputedStyle(e).fontSize) * 1.9; if (r.getBoundingClientRect().height > lh) o.push('в две строки «' + e.textContent.trim().slice(0, 20) + '»'); });
      p.querySelectorAll('.pc-n').forEach(e => { if (parseFloat(getComputedStyle(e).fontSize) < (e.closest('.req') ? 26 : 44)) o.push('цена мелкая ' + getComputedStyle(e).fontSize); });
      p.querySelectorAll('.lm-o, .tkx-o').forEach(e => { const k = [...e.children].map(B).filter(r => r.height), t = Math.min(...k.map(r => r.top)), b = Math.max(...k.map(r => r.bottom)), q = B(e); if (t < q.top - 1 || b > q.bottom + 1) o.push('вещь выше места ' + Math.round(q.top - t) + '/' + Math.round(b - q.bottom)); });
      return [...new Set(o)].slice(0, 6); }, [root, sc, sel]);
    for (const id of W) {
      await pg.evaluate(id => { location.hash = id; }, id); await pg.waitForTimeout(420); await pg.evaluate(id => document.querySelector('#' + id + ' [data-more]').click(), id); await pg.waitForTimeout(260);
      const P = '#lm .lm-p[data-lm="' + id + '"]'; let b = await chk(P, '#lm-s', '#lm-x'); n++; if (b.length) console.log(z, l, id, '—', b.join('; '));
      if (id === 'maturity') for (let q = 0; q < 7; q++) { await pg.click('#lm .dq-a button:nth-child(' + (q % 3 + 1) + ')'); await pg.waitForTimeout(60); b = await chk(P, '#lm-s', '#lm-x'); n++; if (b.length) console.log(z, l, id, 'вопрос', q + 2, '—', b.join('; ')); }
      if (id === 'pricing') { for (const v of ['100', '249', '250']) for (const k of ['2', '5']) { await pg.evaluate(([v, k]) => { document.querySelector('#lm input[name="lm-emp"][value="' + v + '"]').click(); document.querySelector('#lm input[name="lm-pk"][value="' + k + '"]').click(); }, [v, k]); await pg.waitForTimeout(40); b = await chk(P, '#lm-s', '#lm-x'); n++; if (b.length) console.log(z, l, id, v, k, '—', b.join('; ')); } }
      if (id === 'deploy') for (let k = 1; k < 10; k++) { await pg.evaluate(k => document.querySelectorAll('#lm .nt-i button')[k].click(), k); await pg.waitForTimeout(30); b = await chk(P, '#lm-s', '#lm-x'); n++; if (b.length) console.log(z, l, id, 'карточка', k, '—', b.join('; ')); }
      if (id === 'support') for (let k = 1; k < 3; k++) { await pg.evaluate(k => document.querySelectorAll('#lm .lt-t button')[k].click(), k); await pg.waitForTimeout(60); b = await chk(P, '#lm-s', '#lm-x'); n++; if (b.length) console.log(z, l, id, 'письмо', k, '—', b.join('; ')); }
      await pg.keyboard.press('Escape'); await pg.waitForTimeout(140);
    }
    await pg.evaluate(() => document.querySelector('#pricing [data-tk-open]').click()); await pg.waitForTimeout(250); const c = await chk('#tkx .tkx-p', '#tkx .tkx-s', '#tkx-x'); n++; if (c.length) console.log(z, l, 'контур —', c.join('; '));
    await cx.close(); } })); await br.close(); console.log('проверено состояний:', n);
})();

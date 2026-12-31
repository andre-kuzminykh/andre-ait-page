// Прогон персон по локальному сайту — чем мерили «оценки персон» 13–15.12 (HANDOFF-SITE.md): десять экранов, цены для своего числа
// сотрудников, окно закрытого контура, FAQ, поиск кейсов лупой, страница кейса, форма «Написать», кнопка первого экрана, меню.
// Ретранслятор форм подменён ответом {ok:true} — владельцу в Telegram и на почту ничего не уходит (FR-SITE283).
//
// Запуск: сайт — `python3 -m http.server 8765 --bind 127.0.0.1` из корня репозитория, затем
//   node tools/personas/walk.js olga igor dmitry sarah lena mark anna
// Каждого — и с компьютера, и с телефона: дописать устройство, node tools/personas/walk.js olga:web olga:mobile …
// (владелец 29.12: «пройти симулированными пользователями по вебу, по мобиле, чтобы все прошли, оставили свой фидбэк»).
// Порядок обхода и анкета отзыва — HANDOFF-SITE.md, раздел 0.4.
// Скриншоты и log.json (тексты экранов, ответы FAQ, выдача поиска, ошибки консоли) — в $OUT/<персона>/ (по умолчанию /tmp/personas).
// Значки — со своего домена (FR-SITE326), отдельный пакет Font Awesome больше не нужен.
// Оценку ставит агент, читая скриншоты и log.json глазами персоны, — скрипт её не считает.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const OUT = process.env.OUT || '/tmp/personas';
const BASE = process.env.BASE || 'http://127.0.0.1:8765';
const sleep = ms => new Promise(r => setTimeout(r, ms));

const PERSONAS = {
  olga: { // владелица сети клиник, телефон
    ctx: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1, locale: 'ru-RU',
      userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Mobile/15E148 Safari/604.1' },
    mobile: true, query: 'стоматология запись пациентов', msg: 'Здравствуйте! У меня 3 стоматологии, администраторы тонут в звонках. Можно ли это автоматизировать?', contact: '@olga_test', emp: 25,
  },
  igor: { // операционный директор дистрибуции, ноутбук
    ctx: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, locale: 'ru-RU' },
    mobile: false, query: 'склад остатки закупки', msg: 'Дистрибуция, 250 человек. Интересует закупки и склад. Какие сроки и кто внедряет?', contact: 'igor@example.com', emp: 250,
  },
  dmitry: { // IT-директор торговой сети на 800 человек, ноутбук 1280×800: данные — только в своём контуре
    ctx: { viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, locale: 'ru-RU' },
    mobile: false, query: 'обработка заявок служба поддержки', msg: 'Торговая сеть, 800 человек. Интересует под ключ в нашем контуре: сроки, состав команды, кто отвечает за данные.', contact: 'dmitry@example.com', emp: 800,
  },
  sarah: { // фаундер агентства, США, большой монитор
    ctx: { viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1, locale: 'en-US' },
    mobile: false, query: 'client reporting for marketing agency', msg: 'Hi, we are a 40-person marketing agency. Interested in automating client reporting.', contact: 'sarah@example.com', emp: 40,
  },
  lena: { // соло-эксперт, работает одна, телефон: ступень «Соло»
    ctx: { viewport: { width: 375, height: 667 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1, locale: 'ru-RU' },
    mobile: true, query: 'контент-план посты', msg: 'Я одна: веду клиентов, посты и бухгалтерию. Что из этого можно отдать ИИ?', contact: '@lena_test', emp: 1,
  },
  mark: { // фаундер сервиса в Лондоне, 12 человек, телефон, английский
    ctx: { viewport: { width: 412, height: 915 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1, locale: 'en-GB' },
    mobile: true, query: 'customer support replies', msg: 'Hi, 12-person SaaS in London. Support and onboarding eat all our time. What would we start with?', contact: 'mark@example.com', emp: 12,
  },
  anna: { // финансовый директор производственной компании в ЕС, 120 человек, ноутбук, английский
    ctx: { viewport: { width: 1366, height: 768 }, deviceScaleFactor: 1, locale: 'en-IE' },
    mobile: false, query: 'monthly management report', msg: 'We are 120 people in the EU. Interested in reporting and invoices. Where does our data live?', contact: 'anna@example.com', emp: 120,
  },
};

async function swipe(page, cdp, up) {
  const x = 195, y0 = up ? 600 : 300, y1 = up ? 250 : 650;
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y: y0 }] });
  for (let i = 1; i <= 6; i++) await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x, y: y0 + (y1 - y0) * i / 6 }] });
  await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
}

async function textOf(page) {
  return page.evaluate(() => {
    const s = document.querySelector('.slide.on'); if (!s) return null;
    const pick = sel => Array.from(s.querySelectorAll(sel)).map(e => e.innerText.trim()).filter(Boolean);
    const vis = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
    return { id: s.id, kicker: pick('.kick, .eyebrow, .ov-t, .pre'), h: pick('.h1, .h2'), sub: pick('.sub, .lead, p').slice(0, 6),
      ctas: Array.from(document.querySelectorAll('.cta-s, .cta-v, .btn')).filter(vis).map(b => b.innerText.trim()).filter(Boolean).slice(0, 6),
      overflowX: document.documentElement.scrollWidth > document.documentElement.clientWidth };
  });
}

/* та же персона на другом устройстве: телефон 390×844 или ноутбук 1440×900; язык остаётся её */
function on(P, dev) {
  if (!dev || P.mobile === (dev === 'mobile')) return P;
  const locale = P.ctx.locale;
  return dev === 'mobile' ? { ...P, mobile: true, ctx: { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1, locale } }
    : { ...P, mobile: false, ctx: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1, locale } };
}

async function run(arg) {
  const [who, dev] = arg.split(':'), name = arg.replace(':', '-'), P = on(PERSONAS[who], dev);
  const dir = path.join(OUT, name); fs.mkdirSync(dir, { recursive: true });
  const log = { name, console: [], pageErrors: [], failed: [], external: new Set(), steps: [], bytes: 0 };
  const browser = await chromium.launch();
  const ctx = await browser.newContext(P.ctx);
  await ctx.route(/contact-relay\..*workers\.dev/, route => {
    log.steps.push({ relay: route.request().method() + ' ' + route.request().url(), body: route.request().postData() });
    return route.fulfill({ status: 200, contentType: 'application/json', body: '{"ok":true}', headers: { 'access-control-allow-origin': '*' } });
  });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') log.console.push(m.type() + ': ' + m.text().slice(0, 200)); });
  page.on('pageerror', e => log.pageErrors.push(String(e).slice(0, 300)));
  page.on('requestfailed', r => log.failed.push(r.url().slice(0, 160) + ' — ' + (r.failure() && r.failure().errorText)));
  page.on('response', async r => { try { const u = new URL(r.url()); if (u.hostname !== '127.0.0.1') log.external.add(u.hostname); const h = await r.headerValue('content-length'); if (h) log.bytes += +h; } catch (e) {} });
  const cdp = P.mobile ? await ctx.newCDPSession(page) : null;

  const t0 = Date.now();
  await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
  const tDcl = Date.now() - t0;
  await page.waitForLoadState('load').catch(() => {});
  const tLoad = Date.now() - t0;
  await sleep(3500);
  const lcp = await page.evaluate(() => new Promise(res => { let v = 0; try { new PerformanceObserver(l => { for (const e of l.getEntries()) v = e.startTime; }).observe({ type: 'largest-contentful-paint', buffered: true }); } catch (e) {} setTimeout(() => res(Math.round(v)), 300); }));
  log.timing = { dcl: tDcl, load: tLoad, lcp };
  log.lang = await page.evaluate(() => document.documentElement.lang);

  // десять экранов
  const n = await page.evaluate(() => document.querySelectorAll('.slide').length);
  for (let i = 0; i < n; i++) {
    if (i > 0) {
      if (P.mobile) await swipe(page, cdp, true);
      else { await page.mouse.move(P.ctx.viewport.width / 2, P.ctx.viewport.height / 2); await page.mouse.wheel(0, 120); }
      await sleep(3200); // печатная машинка заголовка + анимации сцены
    }
    const tx = await textOf(page);
    log.steps.push({ screen: i + 1, ...tx });
    await page.screenshot({ path: path.join(dir, String(i + 1).padStart(2, '0') + '-' + (tx && tx.id) + '.png') });
  }

  // цены: вернуться на экран цен, выбрать своё число сотрудников
  await page.goto(BASE + '/?v=' + Date.now() + '#pricing', { waitUntil: 'load' }); await sleep(3000);
  const onPricing = await page.evaluate(() => document.querySelector('.slide.on') && document.querySelector('.slide.on').id);
  if (onPricing === 'pricing') {
    // размер компании — ступени (FR-SITE347): первая, в которую помещается персона, иначе «250+»
    const sizes = await page.$$eval('#emp-s [data-v]', els => els.map(e => +e.dataset.v));
    const size = sizes.find(v => P.emp <= v) || sizes[sizes.length - 1];
    log.pricingFree = await page.evaluate(() => document.querySelector('.pb-card').innerText.replace(/\n+/g, ' | '));
    await page.click('#emp-b'); await sleep(400); await page.click('#emp-s [data-v="' + size + '"]'); await sleep(800);
    log.pricing = await page.evaluate(() => document.querySelector('#pricing').innerText.replace(/\n+/g, ' | ').slice(0, 1500));
    await page.screenshot({ path: path.join(dir, '20-pricing-emp.png') });
    // куда ведёт кнопка покупки
    log.pricingLinks = await page.evaluate(() => Array.from(document.querySelectorAll('#pricing a')).map(a => a.innerText.trim() + ' -> ' + a.href).slice(0, 8));
  } else log.steps.push({ warn: 'pricing not reached, on ' + onPricing });

  // закрытый контур: строка в рамке цен → окно (FR-SITE315)
  await page.goto(BASE + '/?v=' + Date.now() + '#pricing', { waitUntil: 'load' }); await sleep(3000);
  const tkb = await page.$('.slide.on [data-tk-open]');
  log.tkLine = tkb ? await tkb.evaluate(e => e.innerText.trim()) : null;
  if (tkb) { await tkb.click(); await sleep(2000); /* рамка контура дорисовывается за 1,1 с: на снимке раньше она «обрезана» */ log.turnkeyWin = await page.evaluate(() => document.querySelector('#tkx').innerText.replace(/\n+/g, ' | ').slice(0, 1500));
    await page.screenshot({ path: path.join(dir, '16-contour-window.png') }); await page.keyboard.press('Escape'); await sleep(600);
    log.afterTkEsc = await page.evaluate(() => document.querySelector('.slide.on') && document.querySelector('.slide.on').id); }
  // FAQ: все ответы
  await page.goto(BASE + '/?v=' + Date.now() + '#faq', { waitUntil: 'load' }); await sleep(2800);
  log.faq = await page.evaluate(() => Array.from(document.querySelectorAll('#faq-qa details')).map(d => d.querySelector('summary').innerText.trim() + ' — ' + d.querySelector('p').textContent.trim()));
  await page.evaluate(() => { document.querySelectorAll('#faq-qa details')[5].open = true; }); await sleep(500);
  await page.screenshot({ path: path.join(dir, '17-faq-price.png') });
  // первый экран: печать и подзаголовок
  await page.goto(BASE + '/', { waitUntil: 'load' }); await sleep(3500);
  log.heroText = await page.evaluate(() => document.querySelector('#hero').innerText.replace(/\n+/g, ' | ').slice(0, 800));
  // окна «Узнать больше» (FR-SITE338): открыть настоящей кнопкой блока, пролистать, записать заголовок и куда ведёт кнопка, закрыть
  log.windows = [];
  for (const id of await page.evaluate(() => Array.from(document.querySelectorAll('.slide')).filter(s => s.querySelector('[data-more="' + s.id + '"]') && document.querySelector('.lm-p[data-lm="' + s.id + '"]')).map(s => s.id))) {
    await page.goto('about:blank'); await page.goto(BASE + '/#' + id, { waitUntil: 'load' }); await sleep(1800);
    await page.click(`#${id} [data-more]:visible`); await sleep(id === 'mapping' ? 5200 : 2600);
    await page.screenshot({ path: path.join(dir, `22-win-${id}.png`) });
    const w = await page.evaluate(async () => { const p = document.querySelector('.lm-p:not([hidden])'), s = document.querySelector('#lm-s'), a = p.querySelector('.lm-b a');
      s.scrollTop = 1e6; await new Promise(r => setTimeout(r, 900));
      return { h: p.querySelector('.lm-h').innerText.replace(/\s+/g, ' '), text: p.innerText.replace(/\n+/g, ' | ').slice(0, 1600), go: a.innerText.trim() + ' -> ' + a.href, wide: s.scrollWidth > s.clientWidth }; });
    // книга сама переворачивается на «Как будет»: на компьютере — к шестой секунде, на телефоне — чуть раньше. Снимали на четвёртой, и четверо
    // читателей из семи 29.12 решили, что в плейбуке есть только «Как есть»
    if (id === 'playbook') await sleep(P.mobile ? 3600 : 5700);
    await page.screenshot({ path: path.join(dir, `22-win-${id}-end.png`) });
    await page.keyboard.press('Escape'); await sleep(450);
    w.closed = await page.evaluate(() => document.querySelector('#lm').hidden); log.windows.push({ id, ...w });
  }

  // поиск кейсов лупой
  await page.click('#hdr-q');
  await sleep(1500);
  await page.screenshot({ path: path.join(dir, '21-search-empty.png') });
  await page.fill('#cx-in', P.query);
  await sleep(2500);
  log.searchCount = await page.evaluate(() => document.querySelector('#cx-n') && document.querySelector('#cx-n').innerText);
  log.searchTop = await page.evaluate(() => Array.from(document.querySelectorAll('#cx-list a, #cx-list .cx-c, #cx-list [href]')).slice(0, 8).map(a => (a.innerText || '').trim().replace(/\n/g, ' ') + ' -> ' + (a.getAttribute('href') || '')));
  await page.screenshot({ path: path.join(dir, '22-search-results.png') });

  // открыть первый кейс
  const first = await page.$('#cx-list a[href]');
  if (first) {
    const href = await first.getAttribute('href');
    log.caseHref = href;
    await Promise.all([page.waitForLoadState('domcontentloaded').catch(() => {}), first.click()]);
    await sleep(3500);
    log.caseUrl = page.url();
    await page.screenshot({ path: path.join(dir, '23-case-top.png') });
    log.caseHeight = await page.evaluate(() => document.documentElement.scrollHeight);
    // страница кейса нового вида (FR-SITE351) — по местам: вопрос, каждый шаг процесса, часы людей, вывод, похожие, предложение
    const N = await page.evaluate(() => document.querySelectorAll('.sx li').length);
    log.caseSteps = N;
    for (const at of ['.ask', ...Array.from({ length: N }, (_, k) => k), '.num', '.end', '.rel', '.fin']) {
      await page.evaluate(a => {
        const R = document.querySelector('#run').getBoundingClientRect(), n = document.querySelectorAll('.sx li').length;
        if (typeof a === 'number') return scrollTo(0, R.top + scrollY + (R.height - innerHeight) * (a + .5) / n);
        const r = document.querySelector(a).getBoundingClientRect(); scrollTo(0, r.top + scrollY - Math.max(0, (innerHeight - r.height) / 2));
      }, at);
      await sleep(at === '.num' ? 3000 : 1300);
      await page.screenshot({ path: path.join(dir, '24-case-' + (typeof at === 'number' ? 'step' + String(at + 1).padStart(2, '0') : at.slice(1)) + '.png') });
    }
    log.caseText = await page.evaluate(() => document.body.innerText.replace(/\n{2,}/g, '\n').slice(0, 5000));
    log.caseOverflow = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth);
    await page.goBack().catch(() => {}); await sleep(2500);
    log.backUrl = page.url();
    await page.screenshot({ path: path.join(dir, '26-after-back.png') });
  }

  // «Написать» — конверт
  await page.goto(BASE + '/', { waitUntil: 'load' }); await sleep(2500);
  const mwBtn = await page.$('#mw-l, .mw-b, #mw > button, [aria-controls="mw-c"]');
  log.mwBtn = mwBtn ? await mwBtn.evaluate(e => e.outerHTML.slice(0, 200)) : null;
  if (mwBtn && await mwBtn.isVisible()) {
    await mwBtn.click(); await sleep(800);
    await page.fill('#mw-contact', P.contact); await page.fill('#mw-text', P.msg);
    await page.screenshot({ path: path.join(dir, '27-write-filled.png') });
    await page.click('#mw-send'); await sleep(1800);
    log.mwAfter = await page.evaluate(() => document.querySelector('#mw-c').innerText.replace(/\n+/g, ' | ').slice(0, 400));
    await page.screenshot({ path: path.join(dir, '28-write-sent.png') });
  }

  // кнопка «Начать ИИ-трансформацию» с первого экрана — куда ведёт
  await page.goto(BASE + '/', { waitUntil: 'load' }); await sleep(2500);
  log.ctaHero = await page.evaluate(() => Array.from(document.querySelectorAll('.slide.on a.btn, .slide.on button.btn, .cta-s a, .cta-v a, .cta-s button, .cta-v button')).filter(b => b.getBoundingClientRect().width > 0).map(b => b.innerText.trim() + ' -> ' + (b.href || b.getAttribute('data-go') || b.id || 'button')));
  const cta = await page.$('.slide.on a.btn:visible');   // рядом — «Узнать больше», это <button>
  if (cta) {
    const [popup] = await Promise.all([page.waitForEvent('popup', { timeout: 2500 }).catch(() => null), cta.click()]);
    await sleep(1500);
    log.ctaResult = popup ? 'popup ' + popup.url() : page.url();
    await page.screenshot({ path: path.join(dir, '29-cta-click.png') });
    if (popup) await popup.close();
  }

  // меню
  await page.goto(BASE + '/', { waitUntil: 'load' }); await sleep(2000);
  await page.click('#burger').catch(() => {}); await sleep(900);
  log.menu = await page.evaluate(() => document.querySelector('#menu') && document.querySelector('#menu').innerText.replace(/\n+/g, ' | ').slice(0, 800));
  await page.screenshot({ path: path.join(dir, '30-menu.png') });

  log.external = Array.from(log.external);
  fs.writeFileSync(path.join(dir, 'log.json'), JSON.stringify(log, null, 1));
  await browser.close();
  console.log(name, 'done', log.timing, 'errors:', log.pageErrors.length, 'console:', log.console.length);
}

(async () => { for (const p of (process.argv.length > 2 ? process.argv.slice(2) : Object.keys(PERSONAS))) await run(p); })().catch(e => { console.error(e); process.exit(1); });

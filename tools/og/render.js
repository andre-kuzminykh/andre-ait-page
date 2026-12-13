// Превью ссылки главной (FR-SITE307): tools/og/home-en.html → assets/og/home-en.jpg, 1200×630. Запуск из корня: node tools/og/render.js
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const root = path.resolve(__dirname, '..', '..');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.join(root, 'tools', 'og', 'home-en.html'));
  await p.evaluate(() => document.fonts.ready);
  if (!await p.evaluate(() => document.fonts.check('800 58px "JetBrains Mono"'))) throw new Error('JetBrains Mono не загрузился — превью было бы другим шрифтом');
  await p.screenshot({ path: path.join(root, 'assets', 'og', 'home-en.jpg'), type: 'jpeg', quality: 88 });
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });

// FR-SITE288: что посчитал движок рилса для схемы кейса — тайминг (шаги, перестройка, итоги), итоги на экране и процесс
// для веб-схемы телефона (window.__MODEL). Как scrolly/extract.js в andre-ai-cases, но пачкой: один браузер на все кейсы.
//   node tools/case_flow_extract.js < [{"key": "m09-01:ru", "file": "/abs/reel.html"}, …]  → JSON {key: {…}} в stdout
// Вызывает tools/build_case_flows.py; нужен Node с Playwright (Chromium уже стоит в окружении).
const { chromium } = require('playwright');
let raw = '';
process.stdin.on('data', (c) => { raw += c; });
process.stdin.on('end', async () => {
  const list = JSON.parse(raw), out = {};
  const b = await chromium.launch();
  try {
    const p = await b.newPage({ viewport: { width: 540, height: 960 } });
    for (const it of list) {
      await p.goto('file://' + it.file);
      out[it.key] = await p.evaluate(async () => {
        await window.ANIM.ready;
        const A = window.ANIM, T = A.T;
        A.renderAt(T.cues.outro - 0.3);   // итоги видны целиком — их текст берём с экрана
        const q = (m, s) => (m.querySelector(s) || {}).textContent || '';
        const mets = [...document.querySelectorAll('.metric')].map((m) => ({ old: q(m, '.m-old .v'), now: q(m, '.m-to') || q(m, '.m-now'),
          caps: [...m.querySelectorAll('.m-cap span')].map((s) => s.textContent) }));
        const pick = {};
        for (const k of ['stepsA', 'stepsB', 'grey', 'rs0', 'ov1', 'ov2', 'human', 'humanAt', 'totalsTobe', 'totalsAt', 'outro']) pick[k] = T[k];
        return { T: pick, end: T.end, mets, model: window.__MODEL, warn: (T.warn || []).slice() };
      });
    }
  } finally {
    await b.close();
  }
  process.stdout.write(JSON.stringify(out));
});

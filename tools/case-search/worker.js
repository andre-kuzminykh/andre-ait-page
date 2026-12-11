/* Семантический поиск кейсов andre.technology (FR-SITE295): этот Cloudflare Worker превращает запрос посетителя в вектор
   моделью bge-m3 (Workers AI) и больше ничего не делает. Векторы 1000 кейсов лежат на самом сайте (assets/cases/vec-*.i8,
   собирает tools/build_case_search.py той же моделью), сравнивает их браузер (assets/cases/sem.js) — поэтому воркер не знает
   ни кейсов, ни сайта, и его не нужно передеплоивать, когда кейсы меняются.
   Ключей и секретов нет: модель вызывается через привязку AI (Settings → Bindings → Workers AI, имя AI).
   Воркер упал, лимит Workers AI на сутки кончился, сеть не пускает — сайт ищет по словам и фразам, как раньше (FR-SITE295). */

const MODEL = '@cf/baai/bge-m3';
const DIM = 1024;
const MAX = 200; // знаков запроса: длиннее поисковая строка не бывает, а лишние токены — лишние нейроны
const ORIGINS = ['https://andre.technology', 'https://www.andre.technology', 'https://partners.andre.technology'];

function allowed(origin, env) {
  const list = env.ALLOWED_ORIGINS ? env.ALLOWED_ORIGINS.split(',').map((s) => s.trim()).filter(Boolean) : ORIGINS;
  // локальная проверка — любой порт localhost
  return list.includes(origin) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin);
}

function reply(body, status, origin, extra) {
  const h = {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': origin || 'https://andre.technology',
    'Access-Control-Allow-Methods': 'GET, OPTIONS',
    'Access-Control-Max-Age': '86400',
    Vary: 'Origin',
    ...extra,
  };
  return new Response(typeof body === 'string' ? body : JSON.stringify(body), { status, headers: h });
}

/* запрос — как его видит модель: регистр и лишние пробелы не важны, поэтому и кэш по ним один */
function clean(q) {
  return String(q || '').replace(/\s+/g, ' ').trim().toLowerCase().slice(0, MAX);
}

export default {
  async fetch(req, env, ctx) {
    const url = new URL(req.url);
    const origin = req.headers.get('Origin') || '';
    const ok = !origin || allowed(origin, env);
    const allow = ok && origin ? origin : '';
    if (req.method === 'OPTIONS') return reply('', ok ? 204 : 403, allow);
    if (url.pathname === '/' || url.pathname === '/health') return reply({ ok: true, model: MODEL, ai: !!env.AI }, 200, allow);
    if (url.pathname !== '/embed' || req.method !== 'GET') return reply({ error: 'not-found' }, 404, allow);
    if (!ok) return reply({ error: 'origin' }, 403, '');
    const q = clean(url.searchParams.get('q'));
    if (!q) return reply({ error: 'empty' }, 400, allow);
    if (!env.AI) return reply({ error: 'no-ai' }, 503, allow);

    // один и тот же запрос — из кэша Cloudflare, без нейронов (на *.workers.dev кэш может не работать — тогда просто считаем)
    const key = new Request('https://case-search.cache/embed?q=' + encodeURIComponent(q));
    const cache = typeof caches !== 'undefined' ? caches.default : null;
    if (cache) {
      try {
        const hit = await cache.match(key);
        if (hit) return reply(await hit.text(), 200, allow, { 'Cache-Control': 'public, max-age=604800', 'X-Cache': 'hit' });
      } catch (e) { /* кэш недоступен — считаем заново */ }
    }
    let out;
    try {
      out = await env.AI.run(MODEL, { text: [q] });
    } catch (e) {
      // чаще всего — кончился бесплатный лимит нейронов на сутки; сайт сам перейдёт на поиск по словам
      console.log('ai error', String(e && e.message || e).slice(0, 300));
      return reply({ error: 'ai' }, 503, allow);
    }
    const v = (out && (out.data || out.response) || [])[0];
    if (!Array.isArray(v) || v.length !== DIM) return reply({ error: 'shape' }, 502, allow);
    // браузер считает косинус, поэтому вектор — единичной длины; 5 знаков после запятой хватает с запасом (векторы кейсов — int8)
    let n = 0;
    for (const x of v) n += x * x;
    n = Math.sqrt(n) || 1;
    const body = JSON.stringify({ model: MODEL, v: v.map((x) => Math.round((x / n) * 1e5) / 1e5) });
    if (cache) {
      try {
        ctx.waitUntil(cache.put(key, new Response(body, { headers: { 'Cache-Control': 'public, max-age=604800' } })));
      } catch (e) { /* не страшно */ }
    }
    return reply(body, 200, allow, { 'Cache-Control': 'public, max-age=604800' });
  },
};

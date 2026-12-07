/**
 * Ретранслятор сообщений andre.technology и neuronium.ai — Cloudflare Worker.
 *
 * Владелец 30.11: «надо, чтобы сообщения отправлялись — мне в Telegram и на почту». Сайты статические (GitHub Pages), токен бота
 * в браузер класть нельзя — поэтому сообщение идёт сюда, а отсюда:
 *   • в Telegram — бот (TG_BOT_TOKEN) пишет в чат владельца (TG_CHAT_ID);
 *   • на почту — через Resend (RESEND_API_KEY, MAIL_TO, MAIL_FROM), если ключ задан.
 * С 07.12 (FR-SITE283, владелец: «меняем сервис отправки» — FormSubmit с ноября отвечает 521) это единственный канал andre.technology:
 * сюда идут «Написать», заявка 251+, конверт и заявки сайта партнёров.
 *
 * Маршруты:
 *   POST /message  {site?, kind? | type?, contact | email, subject? | _subject?, message?, page?, lang?, website?, …поля заявки}
 *                  → 200 {ok, telegram, email, why?}; ни Telegram, ни почта не взяли — 502. why — причина по каждому пути, если он
 *                  не сработал. Заявки без текста (251+, консультант, партнёр): сообщение собирается из их полей
 *   GET  /site?url=https://example.com → 200 {ok, title, description, text} — заголовок, описание и первые заголовки страницы:
 *        по ним сайт подбирает кейсы под бизнес посетителя (поиск кейсов на andre.technology)
 *
 * Переменные (Workers → Settings → Variables and Secrets): TG_BOT_TOKEN (secret), TG_CHAT_ID, RESEND_API_KEY (secret — почта),
 * необязательно MAIL_TO (по умолчанию admin@andre.technology), MAIL_FROM, ALLOWED_ORIGINS (через запятую; по умолчанию — домены
 * сайтов и localhost).
 * Развёртывание — tools/contact-relay/README.md.
 */

const DEFAULT_ORIGINS = [
  'https://andre.technology', 'https://www.andre.technology', 'https://partners.andre.technology',
  'https://neuronium.ai', 'https://www.neuronium.ai',
]
const MAX = { contact: 200, subject: 200, message: 4000, page: 500, site: 60, kind: 40 }
/* служебные поля — у них свои строки в сообщении; поля с «_» — служебные поля прежнего FormSubmit (_subject — тема) */
const META = new Set(['site', 'kind', 'type', 'contact', 'email', 'subject', 'message', 'page', 'lang', 'website', 'submitted_at'])

function allowedOrigin(req, env) {
  const origin = req.headers.get('Origin') || ''
  const list = (env.ALLOWED_ORIGINS ? env.ALLOWED_ORIGINS.split(',').map((s) => s.trim()) : DEFAULT_ORIGINS)
  if (list.includes(origin) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin)) return origin
  return ''
}

function cors(origin) {
  return origin ? { 'Access-Control-Allow-Origin': origin, 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' } : {}
}

function json(body, status, origin) {
  return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', ...cors(origin) } })
}

/* значение переменной без пробелов и переводов строки по краям: их легко вставить вместе с токеном, и тогда Telegram отвечает
   401/404, хотя токен верный (развёртывание 07.12) */
const val = (v) => String(v == null ? '' : v).trim()
const clip = (v, n) => String(v == null ? '' : v).replace(/\u0000/g, '').trim().slice(0, n)
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

/* поля заявки строками «поле: значение» — имя, компания, что интересует, ставка, опыт… (FR-SITE283) */
function details(b) {
  const out = []
  for (const [k, v] of Object.entries(b || {})) {
    if (k.startsWith('_') || META.has(k) || v == null || typeof v === 'object') continue
    const s = clip(v, 500)
    if (s && s !== '—') out.push(`${k}: ${s}`)
  }
  return out.join('\n')
}

/* итог отправки — 'ok' или короткая причина: 'no-config' / 'no-key' (переменные не заданы), 'http-<код>' (ответ Telegram или Resend —
   что значит какой код, в README), 'error' (сеть). Причина — в ответе (why) и, с текстом ответа сервиса, в Workers Logs; токена и
   ключа нет ни там, ни там (развёртывание 07.12: по «telegram: false» без причины не понять, что поправить) */
async function why(service, r) {
  if (r.ok) return 'ok'
  const t = await r.text().catch(() => '')
  console.log(service, r.status, t.slice(0, 300))
  return 'http-' + r.status
}

async function toTelegram(env, m) {
  const token = val(env.TG_BOT_TOKEN).replace(/^bot(?=\d)/i, ''), chat = val(env.TG_CHAT_ID)
  if (!token || !chat) return 'no-config'
  const who = /@/.test(m.contact) && !/^@/.test(m.contact) ? m.contact : m.contact.replace(/^@?/, '@')
  const lines = [
    `<b>${esc(m.site || 'site')}</b> · ${esc(m.kind || 'message')}${m.lang ? ' · ' + esc(m.lang) : ''}`,
    `<b>От:</b> ${esc(who)}`,
    m.subject ? `<b>Тема:</b> ${esc(m.subject)}` : '',
    '',
    esc(m.message),
    m.page ? `\n<i>${esc(m.page)}</i>` : '',
  ].filter((x, i) => x !== '' || i === 3)
  const r = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: chat, text: lines.join('\n'), parse_mode: 'HTML', disable_web_page_preview: true }),
  })
  return why('telegram', r)
}

/* почта (владелец 07.12: «но мне будут только в тг тогда отправлять, а не на почту?») — через Resend, если задан RESEND_API_KEY.
   По умолчанию — на admin@andre.technology с onboarding@resend.dev: так Resend шлёт без подтверждения домена (только на адрес, с
   которым зарегистрирован аккаунт — поэтому регистрироваться с admin@andre.technology). Подтвердите домен — задайте MAIL_FROM */
async function toEmail(env, m) {
  const key = val(env.RESEND_API_KEY)
  if (!key) return 'no-key'
  const replyTo = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(m.contact) ? m.contact : undefined
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({
      from: env.MAIL_FROM || 'Andre AI <onboarding@resend.dev>',
      to: (env.MAIL_TO || 'admin@andre.technology').split(',').map((s) => s.trim()),
      subject: `${m.site || 'site'}: ${m.subject || 'сообщение'} — ${m.contact}`,
      text: `${m.message}\n\nОт: ${m.contact}\n${m.page || ''}`,
      ...(replyTo ? { reply_to: replyTo } : {}),
    }),
  })
  return why('email', r)
}

async function message(req, env, origin) {
  let b
  try { b = await req.json() } catch { return json({ ok: false, error: 'bad json' }, 400, origin) }
  if (!b || typeof b !== 'object' || Array.isArray(b)) return json({ ok: false, error: 'bad json' }, 400, origin)
  if (b.website || b._honey) return json({ ok: true }, 200, origin) // ловушка для ботов: отвечаем «ок», ничего не шлём
  const text = clip(b.message, MAX.message), extra = details(b)
  const m = {
    site: clip(b.site || new URL(origin).host, MAX.site), kind: clip(b.kind || b.type || (text ? 'message' : 'request'), MAX.kind),
    contact: clip(b.contact || b.email, MAX.contact), subject: clip(b.subject || b._subject, MAX.subject),
    message: clip([text, extra].filter(Boolean).join('\n\n'), MAX.message), page: clip(b.page, MAX.page), lang: clip(b.lang, 5),
  }
  if (!m.contact || !m.message) return json({ ok: false, error: 'contact and message are required' }, 400, origin)
  const [tg, mail] = await Promise.all([toTelegram(env, m).catch(() => 'error'), toEmail(env, m).catch(() => 'error')])
  const telegram = tg === 'ok', email = mail === 'ok'
  return json({ ok: telegram || email, telegram, email, ...(telegram && email ? {} : { why: { telegram: tg, email: mail } }) },
    telegram || email ? 200 : 502, origin)
}

/* чтение сайта посетителя: только http(s), без адресов внутренних сетей и портов; до 600 КБ и 6 секунд */
function safeUrl(raw) {
  let u
  try { u = new URL(/^https?:\/\//i.test(raw) ? raw : 'https://' + raw) } catch { return null }
  if (!/^https?:$/.test(u.protocol) || u.port || u.username || u.password) return null
  const h = u.hostname.toLowerCase()
  if (!/\./.test(h) || /^(\d+\.){3}\d+$/.test(h) || h.includes(':') || /(^|\.)(localhost|local|internal|lan|home|corp)$/.test(h)) return null
  return u
}

function textOf(re, s) { const m = re.exec(s); return m ? m[1].replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/\s+/g, ' ').trim() : '' }

async function site(req, env, origin) {
  const u = safeUrl(new URL(req.url).searchParams.get('url') || '')
  if (!u) return json({ ok: false, error: 'bad url' }, 400, origin)
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 6000)
  try {
    const r = await fetch(u.toString(), { redirect: 'follow', signal: ctl.signal, headers: { 'User-Agent': 'Mozilla/5.0 (compatible; SiteReader/1.0)', Accept: 'text/html' }, cf: { cacheTtl: 3600 } })
    if (!r.ok || !/text\/html/i.test(r.headers.get('Content-Type') || '')) return json({ ok: false, error: 'not html' }, 422, origin)
    const reader = r.body.getReader(), dec = new TextDecoder(); let s = ''
    while (s.length < 600000) { const { done, value } = await reader.read(); if (done) break; s += dec.decode(value, { stream: true }) }
    try { reader.cancel() } catch {}
    const title = textOf(/<title[^>]*>([\s\S]*?)<\/title>/i, s).slice(0, 200)
    const description = (textOf(/<meta[^>]+name=["']description["'][^>]*content=["']([^"']*)["']/i, s) || textOf(/<meta[^>]+property=["']og:description["'][^>]*content=["']([^"']*)["']/i, s)).slice(0, 400)
    const heads = []; const re = /<h[1-3][^>]*>([\s\S]*?)<\/h[1-3]>/gi; let m
    while ((m = re.exec(s)) && heads.length < 12) { const t = m[1].replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); if (t) heads.push(t.slice(0, 120)) }
    return json({ ok: true, title, description, text: heads.join(' · ').slice(0, 1200) }, 200, origin)
  } catch {
    return json({ ok: false, error: 'unreachable' }, 502, origin)
  } finally { clearTimeout(timer) }
}

export default {
  async fetch(req, env) {
    const origin = allowedOrigin(req, env)
    const path = new URL(req.url).pathname.replace(/\/+$/, '')
    if (req.method === 'OPTIONS') return new Response(null, { status: origin ? 204 : 403, headers: cors(origin) })
    if (!origin) return json({ ok: false, error: 'origin not allowed' }, 403, '')
    if (req.method === 'POST' && path === '/message') return message(req, env, origin)
    if (req.method === 'GET' && path === '/site') return site(req, env, origin)
    return json({ ok: false, error: 'not found' }, 404, origin)
  },
}

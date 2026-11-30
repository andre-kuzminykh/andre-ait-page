# Ретранслятор сообщений: Telegram + почта

Конверт «Написать» справа внизу на andre.technology (и «Write to us» на neuronium.ai) отправляет сообщение сразу двумя путями:

1. **Почта** — FormSubmit на `admin@andre.technology`. Работает уже сейчас, без настройки.
2. **Telegram** — через этот ретранслятор (`worker.js`, Cloudflare Worker): бот пишет вам в личку. Токен бота хранится в Cloudflare,
   а не на сайте — сайты статические, токен в браузере любой мог бы украсть.

Пока ретранслятор не развёрнут, сообщения приходят только на почту. Он же читает сайт посетителя для подбора кейсов
(«вставьте адрес сайта» на слайде «Кейсы»); без него кейсы подбираются по словам из адреса и выбранной сфере.

## Развернуть (10 минут, бесплатный тариф Cloudflare)

1. **Бот.** В Telegram откройте @BotFather → `/newbot` → получите токен вида `123456:ABC…`. (Можно взять токен уже
   существующего бота, например @andre_ai_bot.) Напишите своему боту любое сообщение.
2. **Ваш chat id.** Откройте в браузере `https://api.telegram.org/bot<ТОКЕН>/getUpdates` — в ответе `"chat":{"id":123456789,…}`.
   Это число — `TG_CHAT_ID`.
3. **Worker.** dash.cloudflare.com → Workers & Pages → Create → Create Worker → имя `contact-relay` → Deploy →
   Edit code → вставьте содержимое `worker.js` → Deploy.
4. **Переменные.** Worker → Settings → Variables and Secrets:
   - `TG_BOT_TOKEN` — тип Secret, токен из шага 1;
   - `TG_CHAT_ID` — число из шага 2;
   - по желанию `RESEND_API_KEY` (Secret), `MAIL_TO=admin@andre.technology`, `MAIL_FROM=Site <noreply@andre.technology>` —
     тогда и почта пойдёт отсюда (домен нужно подтвердить в resend.com); без них почту шлёт FormSubmit с самого сайта.
5. **Адрес.** Скопируйте адрес воркера (`https://contact-relay.<ваш-аккаунт>.workers.dev`) и впишите его:
   - andre.technology: `index.html` → `var RELAY = '…';` (и пересоберите страницы, собранные из неё: `python3 tools/build_pages.py`);
   - neuronium.ai: переменная репозитория `RELAY_URL` (Settings → Secrets and variables → Actions → Variables) — следующая
     сборка подставит её в `VITE_RELAY_URL`.
6. Проверка: `curl -X POST <адрес>/message -H 'Origin: https://andre.technology' -H 'Content-Type: application/json' -d '{"site":"test","contact":"@me","message":"проверка"}'`
   → в Telegram приходит «test · проверка».

## Что проверяет ретранслятор

- Принимает запросы только со страниц сайтов (`Origin`: andre.technology, partners.andre.technology, neuronium.ai, localhost);
  список можно задать в `ALLOWED_ORIGINS`.
- Поле-ловушка `website` (его заполняют только боты) — сообщение не отправляется, ответ «ок».
- Длины полей ограничены (сообщение — 4000 знаков).
- `/site` открывает только `http(s)` без порта, логина и IP-адресов, читает до 600 КБ за 6 секунд и отдаёт только заголовок,
  описание и заголовки h1–h3.

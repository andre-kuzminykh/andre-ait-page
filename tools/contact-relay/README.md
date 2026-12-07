# Ретранслятор сообщений: Telegram + почта

Все формы andre.technology — конверт «Написать», заявка 251+, конверт и заявки сайта партнёров — отправляют сюда
(`worker.js`, Cloudflare Worker), а отсюда:

1. **Telegram** — бот пишет вам в личку (`TG_BOT_TOKEN`, `TG_CHAT_ID`).
2. **Почта** — через Resend на `admin@andre.technology`, если задан ключ `RESEND_API_KEY`.

Токен бота и ключ почты хранятся в Cloudflare, а не на сайте: сайт статический и репозиторий открыт — токен в браузере или в
коде любой мог бы украсть. С 07.12 FormSubmit не используется: с ноября он отвечает 521 (владелец: «меняем сервис отправки»,
FR-SITE283). Пока ретранслятор не развёрнут и его адрес не вписан, формы честно пишут «Не отправилось» и предлагают письмо
(FR-SITE282).

## Развернуть (10–15 минут, бесплатные тарифы Cloudflare и Resend)

1. **Бот.** В Telegram: @BotFather → `/newbot` → токен вида `123456:ABC…` (можно взять уже существующего бота). Напишите своему
   боту любое сообщение — иначе он не сможет писать вам.
2. **Ваш chat id.** Откройте в браузере `https://api.telegram.org/bot<ТОКЕН>/getUpdates` — в ответе `"chat":{"id":123456789,…}`.
3. **Worker.** dash.cloudflare.com (регистрация бесплатная) → Workers & Pages → Create → Create Worker → имя `contact-relay` →
   Deploy → Edit code → удалите пример, вставьте целиком содержимое `worker.js` → Deploy.
4. **Переменные.** Worker → Settings → Variables and Secrets → Add:
   - `TG_BOT_TOKEN` — тип **Secret**, токен из шага 1;
   - `TG_CHAT_ID` — тип Text, число из шага 2;
   - `RESEND_API_KEY` — тип **Secret**, ключ почты (шаг 5).
   Необязательно: `MAIL_TO` (по умолчанию `admin@andre.technology`, можно несколько через запятую), `MAIL_FROM`, `ALLOWED_ORIGINS`.
5. **Почта.** resend.com → зарегистрируйтесь **с адресом admin@andre.technology** → API Keys → Create API Key (права Sending
   access) → ключ `re_…` — в `RESEND_API_KEY`. Подтверждать домен не нужно: без него Resend шлёт с `onboarding@resend.dev`, но
   только на адрес, с которым зарегистрирован аккаунт. Захотите письма от `…@andre.technology` или на другой адрес — подтвердите
   домен в Resend (записи DNS у регистратора) и задайте `MAIL_FROM`, например `Andre AI <noreply@andre.technology>`.
6. **Адрес.** Скопируйте адрес воркера (`https://contact-relay.<ваш-аккаунт>.workers.dev`) и впишите его одинаково:
   - `index.html` → `var RELAY = '…';` и пересоберите страницы, собранные из неё: `python3 tools/build_pages.py`;
   - `partners/mail.js` и `partners/partners.js` → `var RELAY = '…';`, затем `python3 tools/build_partners.py`;
   - neuronium.ai: переменная репозитория `RELAY_URL` (Settings → Secrets and variables → Actions → Variables).
7. **Проверка:**
   `curl -X POST <адрес>/message -H 'Origin: https://andre.technology' -H 'Content-Type: application/json' -d '{"site":"test","contact":"@me","message":"проверка"}'`
   → ответ `{"ok":true,"telegram":true,"email":true}`, в Telegram и на почту приходит «test · проверка».
   Если путь не сработал, в ответе есть `why` — причина для каждого пути, например
   `"why":{"telegram":"http-403","email":"no-key"}`. Полный ответ Telegram и Resend — в логах воркера (Worker → Logs); токена
   и ключа там нет.

   | `why` | Что значит и что сделать |
   |---|---|
   | `no-config` | не заданы `TG_BOT_TOKEN` или `TG_CHAT_ID`, или после добавления не нажали Deploy |
   | `no-key` | не задан `RESEND_API_KEY`: письма не уходят, Telegram работает |
   | `http-401` / `http-404` | Telegram: токен неверный или вставлен не целиком — скопируйте заново у @BotFather |
   | `http-400` | Telegram: чата с таким chat id нет — проверьте число из шага 2 |
   | `http-403` | Telegram: бот не может вам писать — откройте бота и нажмите Start; chat id должен быть вашим, а не числом из начала токена (это id самого бота). Resend: ключ неверный или письмо не на адрес, с которым зарегистрирован аккаунт |
   | `http-422` | Resend: неверный `MAIL_FROM` или `MAIL_TO` |
   | `error` | Telegram или Resend не ответили — повторите позже |

   Пробелы и перевод строки, вставленные вместе с токеном, ключом или chat id, ретранслятор отбрасывает сам.

## Что проверяет ретранслятор

- Принимает запросы только со страниц сайтов (`Origin`: andre.technology, partners.andre.technology, neuronium.ai, localhost);
  список можно задать в `ALLOWED_ORIGINS`.
- Поле-ловушка `website` / `_honey` (его заполняют только боты) — сообщение не отправляется, ответ «ок».
- Заявки без текста (251+, консультант, партнёр) — сообщение собирается из их полей: «name: …», «company: …» и т. д.
- Длины полей ограничены (сообщение — 4000 знаков). Не ушло ни в Telegram, ни на почту — ответ 502 и `ok: false`: сайт покажет
  «Не отправилось», а не «Отправлено». Причина — в `why` (таблица выше).
- `/site` открывает только `http(s)` без порта, логина и IP-адресов, читает до 600 КБ за 6 секунд и отдаёт только заголовок,
  описание и заголовки h1–h3.

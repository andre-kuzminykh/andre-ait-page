# -*- coding: utf-8 -*-
"""Собирает юридические страницы сайта на двух языках (FR-SITE96).

    python3 tools/build_legal.py   # пишет privacy/, privacy/ru/, terms/, terms/ru/

Ссылки «Политика конфиденциальности» и «Условия использования» в подвале
главной вели в никуда (#). Теперь у каждой своя страница: короткая, читаемая,
в фирменных цветах и шрифте главной. Язык страницы запоминается в ait_lang —
тот же ключ, что у главной, биографии и курса.

Тексты — здесь же, в LEGAL. Правишь текст — пересобираешь страницы этим
скриптом и прогоняешь tests/test_site.py.
"""
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://andre.technology"
UPDATED = {"en": "November 2, 2026", "ru": "2 ноября 2026"}
# Кипр — владелец 14.12: «кипр у нас» (FR-SITE319). Политика изменилась 07.12: формы — через Cloudflare Workers в Telegram и Resend вместо FormSubmit (FR-SITE283); 14.12 — обе страницы:
# данные компании и безопасность в политике, подписка, оплата и файлы в условиях (FR-SITE318; владелец 14.12: «Все остальное для
# службы безопасности должно быть в Privacy Policy Terms of Usage»). Тоже 14.12: серверы — Google Cloud в Бельгии (владелец:
# «это там в Бельгии сервера», FR-SITE321); бесплатны диагностика и первый процесс (FR-SITE322); возврат денег (владелец:
# «возврат денег надо, как и везде… за потраченные токены только взять, а остальное вернуть», FR-SITE323). Основа возврата —
# Директива ЕС 2011/83/EU (на Кипре — закон 133(I)/2013): 14 дней на отказ от дистанционного договора; за услугу, начатую
# по просьбе потребителя, — соразмерная плата (ст. 14(3)); возврат тем же способом оплаты за 14 дней без комиссий. Удержать
# только израсходованные токены по цене поставщика — не больше соразмерной платы; для компаний условия договорные.
# «14 дней» в разделе возврата — с неразрывным пробелом: на телефоне «14» оставалось в конце строки (снимки 15.12).
# 15.12: значки — со своего домена, cdnjs больше не получает запросы посетителей (FR-SITE326) — дата политики 15.12.
# 23.12: ИИ-трансформация — один платёж, ежемесячная подписка — только на Нейроний (FR-SITE333; владелец: «мы именно
# ИИ-трансформацию продаём… и месячная подписка уже на Нейроний будет только»). Условия покрывают и то и другое: сайт Нейрония
# ссылается на эту же страницу. Возврат за 14 дней — одинаковый для обеих оплат. 29.12 (FR-SITE343): цена подписки — по объёму
# работы ИИ-сотрудников, как в ценах; дата условий — 29.12.
UPDATED_BY_KIND = {"privacy": {"en": "December 15, 2026", "ru": "15 декабря 2026"},
                   "terms": {"en": "December 29, 2026", "ru": "29 декабря 2026"}}
EMAIL = "admin@andre.technology"
LOGO = "/assets/ait-logo.png"  # свой файл, не сторонний хостинг (FR-SITE11, ред. 13.12)

PATHS = {
    "privacy": {"en": "/privacy/", "ru": "/privacy/ru/"},
    "terms": {"en": "/terms/", "ru": "/terms/ru/"},
}

UI = {
    "en": {"home": "Home", "updated": "Last updated", "contact": "Contact", "other": "Terms of Use",
           "other_p": "Privacy Policy", "copy": "2026 © Andre AI Technologies LTD"},
    "ru": {"home": "На главную", "updated": "Обновлено", "contact": "Связаться", "other": "Условия использования",
           "other_p": "Политика конфиденциальности", "copy": "2026 © Andre AI Technologies LTD"},
}

MAIL = '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL)

# Тексты. Каждый раздел — заголовок и абзацы/списки (строки, начинающиеся с «- », — пункты списка).
LEGAL = {
    "privacy": {
        "en": {
            "title": "Privacy Policy",
            "lead": "This policy explains what personal data Andre AI Technologies LTD (“we”, “us”) collects on andre.technology, "
                    "why we collect it and what rights you have.",
            "sections": [
                ("Who we are", [
                    "Andre AI Technologies LTD, a company registered in Cyprus (EU), operates the website andre.technology and is the controller "
                    "of the personal data described here. We process personal data under the EU General Data Protection Regulation (GDPR). "
                    "Questions about this policy or your data: " + MAIL + ".",
                ]),
                ("What we collect", [
                    "- Data you send us through forms on the site: your name, email, Telegram handle or other contact, your message, "
                    "the package and company size you picked, and the email you leave to subscribe to news.",
                    "- Technical data that is processed automatically when the page loads: IP address, browser and device type, "
                    "requested pages and time. It is handled by our hosting and content delivery providers (see below).",
                    "- Settings stored only in your browser (localStorage): the chosen language and, if the network failed, "
                    "a form you sent that is waiting to be delivered. These never leave your device unless you send the form.",
                ]),
                ("What we do not collect", [
                    "The site sets no cookies, runs no analytics or advertising trackers and does not build profiles of visitors.",
                ]),
                ("Why we use it", [
                    "- To answer your request and arrange an AI diagnostic, strategy session, consultation or other service you asked about "
                    "(steps taken at your request before a contract).",
                    "- To send our newsletter if you subscribed (your consent; you can unsubscribe at any time).",
                    "- To keep the site secure and working (our legitimate interest).",
                ]),
                ("Who processes it for us", [
                    "- Cloudflare Workers receives form submissions and passes them to us via Telegram and, through Resend, by email.",
                    "- GitHub Pages hosts the site with its icons; Google Fonts delivers fonts.",
                    "- Our email provider stores the messages we receive.",
                    "- For Andre AI (strategy.andre.technology): Google Cloud hosts our servers, OpenAI and Anthropic provide the AI models, "
                    "Stripe takes card payments.",
                    "We do not sell personal data and share it only with these providers, or when the law requires it. "
                    "Some providers, including OpenAI, Anthropic and Stripe, process data outside the EU, including in the United States; "
                    "such transfers are protected by the EU standard contractual clauses or other GDPR safeguards.",
                ]),
                ("Company data and security", [
                    "This section is for your security team: how we handle company data when you work with AI employees in Andre AI "
                    "(strategy.andre.technology).",
                    "- <b>Storage.</b> Company data — processes, interview answers, the playbook, AI employee settings — is kept in our database on "
                    "Google Cloud servers in Belgium (EU). Connections are HTTPS only.",
                    "- <b>Access keys.</b> Passwords, tokens and keys to your systems are stored in protected form and are not shown in the interface.",
                    "- <b>AI models.</b> For interviews and AI employees to work, the parts of the data they need are sent to AI model providers — "
                    "OpenAI and Anthropic — through their APIs. We do not train models on your data, and under these providers’ terms data "
                    "sent through the API is not used to train their models either.",
                    "- <b>Private deployment.</b> If your data can’t leave your company, AI employees work in a private deployment: open models run "
                    "in your infrastructure or in a dedicated environment of an agreed cloud, and company data is not sent to external "
                    "model providers.",
                    "- <b>Who sees the data.</b> Our team’s access to client data is limited to what is needed for the work and support. "
                    "The consultant running your project sees company materials while the project is open; access ends when it closes. "
                    "Inside your company you assign the roles.",
                    "- <b>Retention.</b> The AI call log and usage records are kept for 180 days and then deleted automatically; interview voice "
                    "recordings — for no longer than 180 days. On request to " + MAIL + " we delete the account and company materials, "
                    "except records the law requires us to keep.",
                    "- <b>Payments.</b> Card payments go through Stripe’s payment page: card details are seen by Stripe only, we do not store them.",
                    "- <b>Documents.</b> We sign an NDA and a data processing agreement (DPA) on request.",
                    "No system is perfectly secure; if a breach affects your data, we will notify you and the data protection authorities "
                    "as the law requires.",
                ], "security"),
                ("Our other services", [
                    "The AI diagnostic (maturity.andre.technology), Neuronium (neuronium.ai) and our Telegram bot are separate services "
                    "with their own terms. Links to social networks lead to sites governed by their own policies.",
                ]),
                ("How long we keep it", [
                    "Requests and correspondence — as long as needed to handle them and for up to 3 years afterwards for our records. "
                    "Newsletter email — until you unsubscribe. Server logs of our providers — according to their retention rules.",
                ]),
                ("Your rights", [
                    "You may request access to your data, its correction or deletion, restriction of or objection to processing, "
                    "and a copy in a portable format; you may withdraw consent at any time. Write to " + MAIL + " — we answer within 30 days. "
                    "You also have the right to complain to a data protection authority — in Cyprus, the Commissioner for Personal Data "
                    "Protection — or to the authority of your country.",
                ]),
                ("Children", [
                    "The site is intended for businesses and is not directed at children under 16. We do not knowingly collect their data.",
                ]),
                ("Changes", [
                    "We may update this policy; the date of the latest version is shown at the top of the page.",
                ]),
            ],
        },
        "ru": {
            "title": "Политика конфиденциальности",
            "lead": "Здесь написано, какие персональные данные Andre AI Technologies LTD («мы») собирает на сайте andre.technology, "
                    "зачем и какие у вас есть права.",
            "sections": [
                ("Кто мы", [
                    "Andre AI Technologies LTD — компания, зарегистрированная на Кипре (ЕС), владелец сайта andre.technology и оператор "
                    "описанных здесь персональных данных. Персональные данные мы обрабатываем по Общему регламенту ЕС о защите данных (GDPR). "
                    "Вопросы о политике и ваших данных: " + MAIL + ".",
                ]),
                ("Что мы собираем", [
                    "- Данные, которые вы отправляете через формы на сайте: имя, email, ник в Telegram или другой контакт, текст сообщения, "
                    "выбранный пакет и размер компании, а также email для подписки на новости.",
                    "- Технические данные, которые обрабатываются автоматически при загрузке страницы: IP-адрес, тип браузера и устройства, "
                    "открытые страницы и время. Их обрабатывают наши хостинг и сети доставки контента (см. ниже).",
                    "- Настройки, которые хранятся только в вашем браузере (localStorage): выбранный язык и — если пропала сеть — "
                    "отправленная форма, которая ждёт доставки. Они не покидают ваше устройство, пока вы сами не отправите форму.",
                ]),
                ("Чего мы не собираем", [
                    "Сайт не ставит cookie, не подключает аналитику и рекламные трекеры и не составляет профили посетителей.",
                ]),
                ("Зачем мы их используем", [
                    "- Чтобы ответить на ваш запрос и организовать ИИ-диагностику, стратегию, консультацию или другую услугу, о которой вы спросили "
                    "(действия по вашему запросу до заключения договора).",
                    "- Чтобы присылать новости, если вы подписались (ваше согласие; отписаться можно в любой момент).",
                    "- Чтобы сайт работал и был защищён (наш законный интерес).",
                ]),
                ("Кто обрабатывает данные по нашему поручению", [
                    "- Cloudflare Workers принимает отправленные формы и передаёт их нам в Telegram и через Resend — на почту.",
                    "- GitHub Pages размещает сайт вместе со значками; Google Fonts отдаёт шрифты.",
                    "- Наш почтовый сервис хранит полученные письма.",
                    "- Для Andre AI (strategy.andre.technology): Google Cloud — наши серверы, OpenAI и Anthropic — ИИ-модели, "
                    "Stripe — оплата картой.",
                    "Мы не продаём персональные данные и передаём их только этим сервисам или по требованию закона. "
                    "Часть сервисов, в том числе OpenAI, Anthropic и Stripe, обрабатывает данные за пределами ЕС, в том числе в США; "
                    "такая передача защищена стандартными договорными условиями ЕС или другими гарантиями GDPR.",
                ]),
                ("Данные компании и безопасность", [
                    "Этот раздел — для вашей службы безопасности: как мы обращаемся с данными компании, когда вы работаете "
                    "с ИИ-сотрудниками в Andre AI (strategy.andre.technology).",
                    "- <b>Хранение.</b> Данные компании — процессы, ответы интервью, плейбук, настройки ИИ-сотрудников — хранятся в нашей базе "
                    "на серверах Google Cloud в Бельгии (ЕС). Соединение — только по HTTPS.",
                    "- <b>Ключи доступа.</b> Пароли, токены и ключи от ваших систем хранятся в защищённом виде и не показываются в интерфейсе.",
                    "- <b>ИИ-модели.</b> Чтобы работали интервью и ИИ-сотрудники, нужные части данных передаются поставщикам ИИ-моделей — "
                    "OpenAI и Anthropic — через их API. Мы не обучаем модели на ваших данных, а по условиям этих поставщиков данные, "
                    "переданные через API, не используются и для обучения их моделей.",
                    "- <b>Закрытый контур.</b> Если данные не должны покидать компанию, ИИ-сотрудники работают в закрытом контуре: открытые модели "
                    "разворачиваются в вашей инфраструктуре или в выделенной среде согласованного облака, и данные компании внешним "
                    "поставщикам моделей не передаются.",
                    "- <b>Кто видит данные.</b> Доступ нашей команды к данным клиентов ограничен тем, что нужно для работы и поддержки. "
                    "Консультант, который ведёт ваш проект, видит материалы компании, пока проект открыт; после закрытия доступ прекращается. "
                    "Внутри компании роли расставляете вы.",
                    "- <b>Сроки.</b> Журнал вызовов ИИ и записи об использовании хранятся 180 дней и затем удаляются автоматически, голосовые "
                    "записи интервью — не дольше 180 дней. По запросу на " + MAIL + " удаляем аккаунт и материалы компании, кроме записей, "
                    "которые закон обязывает хранить.",
                    "- <b>Оплата.</b> Оплата картой проходит на странице Stripe: данные карты видит только Stripe, мы их не храним.",
                    "- <b>Документы.</b> NDA и договор об обработке данных (DPA) подписываем по запросу.",
                    "Полностью защищённых систем не бывает; если утечка затронет ваши данные, мы сообщим вам и органам по защите данных, "
                    "как требует закон.",
                ], "security"),
                ("Наши другие сервисы", [
                    "ИИ-диагностика (maturity.andre.technology), Нейроний (neuronium.ai) и наш Telegram-бот — отдельные сервисы "
                    "со своими условиями. Ссылки на соцсети ведут на сайты с их собственными политиками.",
                ]),
                ("Сколько мы храним данные", [
                    "Запросы и переписку — сколько нужно для ответа и до 3 лет после него для нашего учёта. "
                    "Email для новостей — пока вы не отпишетесь. Журналы серверов наших подрядчиков — по их правилам хранения.",
                ]),
                ("Ваши права", [
                    "Вы можете запросить доступ к своим данным, их исправление или удаление, ограничение обработки или возразить против неё, "
                    "получить копию в переносимом формате и в любой момент отозвать согласие. Напишите на " + MAIL + " — ответим в течение 30 дней. "
                    "Вы также вправе пожаловаться в орган по защите персональных данных — на Кипре это Уполномоченный по защите персональных "
                    "данных (Commissioner for Personal Data Protection) — или в орган вашей страны.",
                ]),
                ("Дети", [
                    "Сайт предназначен для бизнеса и не рассчитан на детей младше 16 лет. Мы сознательно не собираем их данные.",
                ]),
                ("Изменения", [
                    "Мы можем обновлять эту политику; дата последней редакции указана в начале страницы.",
                ]),
            ],
        },
    },
    "terms": {
        "en": {
            "title": "Terms of Use",
            "lead": "These terms govern your use of andre.technology, operated by Andre AI Technologies LTD. "
                    "By using the site you agree to them.",
            "sections": [
                ("About the site", [
                    "The site describes our services: AI transformation of your business — the AI maturity assessment, process mapping, the "
                    "playbook and AI employees for your processes — as well as Neuronium, private deployment and consulting. It is provided "
                    "for information and to let you contact us.",
                ]),
                ("Prices and services", [
                    "Prices on the site are indicative and may change. A service is provided only under a separate agreement, offer "
                    "or invoice, which sets its exact scope, price and terms; it prevails over the site. The free AI diagnostic and first process are "
                    "offered as long as we offer them and may be changed or discontinued.",
                ]),
                ("Payment", [
                    "- <b>AI transformation</b> is a one-time payment; its price depends on your company’s headcount. Nothing renews.",
                    "- <b>Neuronium</b> (neuronium.ai), where your AI employees work, is a separate monthly subscription; its price depends on how much they work. You can turn off "
                    "auto-renewal at any time: the subscription runs to the end of the paid month, and no further charges are made.",
                    "- Payment is by card through Stripe, in US dollars or euros; an invoice is available on request.",
                ]),
                ("Refunds", [
                    "- <b>14\u00a0days.</b> If AI transformation or Neuronium isn’t right for you, write to us within 14\u00a0days of your first "
                    "payment and we’ll refund it. We keep only the cost of the AI models your company has already used (tokens), at their providers’ prices, "
                    "and send you the breakdown. This is available once per company.",
                    "- <b>How.</b> Write to " + MAIL + " from the email address on your order. We refund to the same card "
                    "within 14\u00a0days, with no fees.",
                    "- <b>After 14\u00a0days.</b> The one-time payment and months already paid are not refunded; you can cancel Neuronium, and the "
                    "subscription won’t renew.",
                    "- <b>If we fall short.</b> If the service was down through our fault or we didn’t deliver what was agreed, we refund "
                    "a proportionate part of the fee — after 14\u00a0days too.",
                    "- <b>Private deployment.</b> Governed by its agreement; unless it says otherwise, we refund the deployment fee in full "
                    "before work starts, and after that minus the work done and the servers already paid for on your behalf.",
                    "- <b>Consumers.</b> If you buy as an individual, these rules don’t limit your statutory rights, including the right "
                    "to withdraw from a distance contract within 14\u00a0days. A message in any form is enough.",
                ], "refund"),
                ("Your data and files", [
                    "Your company data and results — the playbook and the AI employee files (build guide, PDF and the repository in your "
                    "own GitHub) — belong to you and stay with you, with or without a Neuronium subscription. How we protect company data is "
                    "described in the <a href=\"/privacy/#security\">Privacy Policy</a>.",
                ]),
                ("No professional advice", [
                    "Materials on the site, including case examples, are general information and not legal, financial or investment advice. "
                    "Results described in cases depend on each company and are not guaranteed.",
                ]),
                ("Intellectual property", [
                    "Texts, videos, images, logos, designs and code of the site belong to Andre AI Technologies LTD or its licensors. "
                    "You may view and share links to the site; any other copying or use requires our written permission.",
                ]),
                ("Acceptable use", [
                    "Do not attempt to break or overload the site, send spam or malicious content through its forms, "
                    "or use it in breach of the law.",
                ]),
                ("Third-party services and links", [
                    "The site links to our separate services and to third-party websites and social networks. They have their own terms, "
                    "and we are not responsible for third-party content.",
                ]),
                ("Liability", [
                    "The site is provided “as is”. To the extent permitted by law, we are not liable for indirect losses or for losses "
                    "caused by interruptions, errors or the use of information from the site.",
                ]),
                ("Personal data", [
                    "How we handle personal data is described in the <a href=\"/privacy/\">Privacy Policy</a>.",
                ]),
                ("Changes and governing law", [
                    "We may update these terms; the date of the latest version is shown at the top of the page. Andre AI Technologies LTD "
                    "is registered in Cyprus; the terms are governed by the law of the Republic of Cyprus, unless mandatory consumer law of "
                    "your country provides otherwise.",
                ]),
            ],
        },
        "ru": {
            "title": "Условия использования",
            "lead": "Эти условия регулируют использование сайта andre.technology, которым управляет Andre AI Technologies LTD. "
                    "Пользуясь сайтом, вы с ними соглашаетесь.",
            "sections": [
                ("О сайте", [
                    "Сайт рассказывает о наших услугах — ИИ-трансформации бизнеса: ИИ-диагностике, систематизации процессов, плейбуке "
                    "и ИИ-сотрудниках под ваши процессы, — а также о Нейронии, закрытом контуре и консалтинге. Он носит информационный "
                    "характер и помогает связаться с нами.",
                ]),
                ("Цены и услуги", [
                    "Цены на сайте ориентировочные и могут меняться. Услуга оказывается только по отдельному договору, оферте или счёту — "
                    "в них указаны точный объём, цена и условия, и они имеют приоритет над сайтом. Бесплатные ИИ-диагностика и первый "
                    "процесс доступны, пока мы их предлагаем, и могут быть изменены или прекращены.",
                ]),
                ("Оплата", [
                    "- <b>ИИ-трансформация</b> — один платёж, цена зависит от числа сотрудников компании. Автопродления нет.",
                    "- <b>Нейроний</b> (neuronium.ai), где работают ваши ИИ-сотрудники, — отдельная ежемесячная подписка, её цена зависит от объёма их работы. Автопродление "
                    "можно отключить в любой момент: подписка работает до конца оплаченного месяца, дальше списаний нет.",
                    "- Оплата — картой через Stripe, в долларах или евро; по запросу — по счёту.",
                ]),
                ("Возврат денег", [
                    "- <b>14\u00a0дней.</b> Если ИИ-трансформация или Нейроний не подошли, напишите нам в течение 14\u00a0дней после первой "
                    "оплаты — вернём деньги. "
                    "Удержим только стоимость ИИ-моделей, которые ваша компания уже израсходовала (токены), по ценам их поставщиков, "
                    "и пришлём расшифровку. Так можно один раз для компании.",
                    "- <b>Как вернуть.</b> Напишите на " + MAIL + " с адреса, на который оформлен заказ. Деньги вернём на ту же "
                    "карту в течение 14\u00a0дней, без комиссий.",
                    "- <b>После 14\u00a0дней.</b> Разовый платёж и уже оплаченные месяцы не возвращаются; подписку на Нейроний можно отменить, и она "
                    "не продлится.",
                    "- <b>Если подвели мы.</b> Если сервис не работал по нашей вине или мы не сделали оговорённое, вернём соразмерную "
                    "часть платы — и после 14\u00a0дней.",
                    "- <b>Закрытый контур.</b> По его договору; если в нём не сказано иное, плату за внедрение вернём полностью, пока мы "
                    "не начали работу, а после — за вычетом сделанной работы и серверов, уже оплаченных за вас.",
                    "- <b>Потребителям.</b> Если вы покупаете как частное лицо, эти правила не ограничивают ваших прав по закону, в том "
                    "числе права отказаться от договора, заключённого дистанционно, в течение 14\u00a0дней. Достаточно написать в свободной форме.",
                ], "refund"),
                ("Ваши данные и файлы", [
                    "Данные компании и результаты — плейбук и файлы ИИ-сотрудников (книга сборки, PDF и репозиторий в вашем GitHub) — "
                    "принадлежат вам и остаются у вас, есть у вас подписка на Нейроний или нет. Как мы защищаем данные компании — "
                    "в <a href=\"/privacy/ru/#security\">Политике конфиденциальности</a>.",
                ]),
                ("Не профессиональная консультация", [
                    "Материалы сайта, включая примеры кейсов, — общая информация, а не юридическая, финансовая или инвестиционная консультация. "
                    "Результаты из кейсов зависят от конкретной компании и не гарантируются.",
                ]),
                ("Интеллектуальная собственность", [
                    "Тексты, видео, изображения, логотипы, дизайн и код сайта принадлежат Andre AI Technologies LTD или её лицензиарам. "
                    "Сайт можно смотреть и делиться ссылками на него; иное копирование и использование — только с нашего письменного согласия.",
                ]),
                ("Допустимое использование", [
                    "Нельзя пытаться взломать или перегрузить сайт, отправлять через формы спам или вредоносное содержимое "
                    "и использовать сайт с нарушением закона.",
                ]),
                ("Сторонние сервисы и ссылки", [
                    "Сайт ведёт на наши отдельные сервисы, на сторонние сайты и в соцсети. У них свои условия, "
                    "и мы не отвечаем за содержимое сторонних ресурсов.",
                ]),
                ("Ответственность", [
                    "Сайт предоставляется «как есть». В пределах, допустимых законом, мы не отвечаем за косвенные убытки и за убытки "
                    "из-за перебоев, ошибок или использования информации с сайта.",
                ]),
                ("Персональные данные", [
                    "Как мы обращаемся с персональными данными, описано в <a href=\"/privacy/ru/\">Политике конфиденциальности</a>.",
                ]),
                ("Изменения и применимое право", [
                    "Мы можем обновлять эти условия; дата последней редакции указана в начале страницы. Andre AI Technologies LTD "
                    "зарегистрирована на Кипре; к условиям применяется право Республики Кипр, если обязательные нормы о защите прав потребителей "
                    "вашей страны не предусматривают иного.",
                ]),
            ],
        },
    },
}

CSS = """
  :root { --bg: #050505; --tx: #E5E7EB; --tx2: #cbd5e1; --tx3: #94a3b8; --line: rgba(255,255,255,0.12); --p: #8854F3; --p2: #a071ff; --o: #F97316; --o2: #ff8a33; }
  *, *::before, *::after { box-sizing: border-box; }
  html { background: var(--bg); color-scheme: dark; -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
  body { margin: 0; background: var(--bg); color: var(--tx); font: 15px/1.7 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; -webkit-font-smoothing: antialiased; }
  a { color: var(--p2); text-decoration: none; } a:hover { color: #fff; }
  ::selection { background: var(--p); color: #fff; }
  .hdr { position: sticky; top: 0; z-index: 5; display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.9rem clamp(16px, 4vw, 48px);
    background: rgba(5,5,5,0.82); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); border-bottom: 1px solid var(--line); }
  .logo img { display: block; width: 2.6rem; height: 2.6rem; object-fit: contain; }
  .hdr-r { display: flex; align-items: center; gap: 1.2rem; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; }
  .hdr-r a { color: var(--tx3); } .hdr-r a:hover, .hdr-r a.on { color: #fff; }
  .lang-switch { display: flex; gap: 0.35rem; align-items: center; } .lang-switch span { color: rgba(255,255,255,0.25); }
  main { max-width: 46rem; margin: 0 auto; padding: clamp(2rem, 7vw, 4.5rem) clamp(16px, 4vw, 24px) 3rem; }
  h1 { margin: 0 0 0.6rem; font-size: clamp(26px, 5vw, 40px); line-height: 1.15; font-weight: 800; text-transform: uppercase; letter-spacing: -0.01em;
    background: linear-gradient(100deg, #ff8a33 0%, #a071ff 80%); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .upd { margin: 0 0 1.8rem; font-size: 12px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--tx3); }
  .lead { margin: 0 0 2.2rem; font-size: 16px; color: var(--tx2); }
  h2 { margin: 2.2rem 0 0.7rem; font-size: 15px; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase; color: #fff; }
  h2[id] { scroll-margin-top: 5.5rem; }
  li b { color: #fff; font-weight: 700; }
  h2::before { content: ''; display: inline-block; width: 0.55rem; height: 0.55rem; margin-right: 0.7rem; border-radius: 50%; background: linear-gradient(135deg, var(--p), var(--o)); vertical-align: 0.08em; }
  p, li { color: var(--tx2); } p { margin: 0 0 0.8rem; }
  ul { margin: 0 0 0.8rem; padding-left: 1.2rem; } li { margin: 0 0 0.45rem; } li::marker { color: var(--o2); }
  .foot { max-width: 46rem; margin: 0 auto; padding: 1.6rem clamp(16px, 4vw, 24px) 2.6rem; border-top: 1px solid var(--line); display: flex; flex-wrap: wrap; gap: 0.6rem 1.6rem;
    font-size: 11.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx3); }
  .foot a { color: var(--tx3); } .foot a:hover { color: #fff; }
"""

PAGE = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#050505">
<meta name="color-scheme" content="dark">
<title>{title} | Andre AI Technologies</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}{path}">
<link rel="alternate" hreflang="en" href="{site}{path_en}">
<link rel="alternate" hreflang="ru" href="{site}{path_ru}">
<meta name="robots" content="index, follow">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700;800&display=swap" rel="stylesheet">
<!-- FR-SITE96: юридическая страница; собрана tools/build_legal.py — правки текста там, не здесь -->
<style>{css}</style>
</head>
<body>
<header class="hdr">
  <a class="logo" href="{home}" aria-label="Andre AI Technologies"><img src="{logo}" alt="AIT" width="42" height="42"></a>
  <nav class="hdr-r">
    <a href="{home}">{ui_home}</a>
    <span class="lang-switch"><a class="lang-opt{en_on}" data-lang="en" href="{path_en}">EN</a><span>|</span><a class="lang-opt{ru_on}" data-lang="ru" href="{path_ru}">RU</a></span>
  </nav>
</header>
<main>
  <h1>{title}</h1>
  <p class="upd">{ui_updated}: {updated}</p>
  <p class="lead">{lead}</p>
{body}
</main>
<footer class="foot">
  <span>{copy}</span>
  <a href="{other_href}">{other}</a>
  <a href="mailto:{email}">{email}</a>
</footer>
<script>
  /* язык страницы запоминается для главной, биографии и курса — общий ключ ait_lang */
  try {{ localStorage.setItem('ait_lang', '{lang}'); }} catch (e) {{}}
</script>
</body>
</html>
"""


def _section(title, items, anchor=None):
    """Раздел: заголовок, абзацы и списки. anchor — id заголовка, на него ссылаются извне (FR-SITE318: FAQ «Это безопасно?» и условия
    ведут на «Данные компании и безопасность» — /privacy/#security)."""
    out = ["  <h2%s>%s</h2>" % (' id="%s"' % anchor if anchor else "", html.escape(title))]
    ul = []
    for it in items:
        if it.startswith("- "):
            ul.append("    <li>%s</li>" % it[2:])
            continue
        if ul:
            out.append("  <ul>\n" + "\n".join(ul) + "\n  </ul>"); ul = []
        out.append("  <p>%s</p>" % it)
    if ul:
        out.append("  <ul>\n" + "\n".join(ul) + "\n  </ul>")
    return "\n".join(out)


def build():
    written = []
    for kind, langs in LEGAL.items():
        other = "terms" if kind == "privacy" else "privacy"
        for lang, doc in langs.items():
            ui = UI[lang]
            page = PAGE.format(
                lang=lang, title=html.escape(doc["title"]), desc=html.escape(doc["lead"]), site=SITE,
                path=PATHS[kind][lang], path_en=PATHS[kind]["en"], path_ru=PATHS[kind]["ru"],
                css=CSS, home="/?lang=%s" % lang, logo=LOGO, ui_home=ui["home"],
                en_on=" active" if lang == "en" else "", ru_on=" active" if lang == "ru" else "",
                ui_updated=ui["updated"], updated=UPDATED_BY_KIND.get(kind, UPDATED)[lang], lead=doc["lead"],
                body="\n".join(_section(*sec) for sec in doc["sections"]),
                copy=ui["copy"], other_href=PATHS[other][lang], other=ui["other"] if kind == "privacy" else ui["other_p"],
                email=EMAIL)
            rel = PATHS[kind][lang].strip("/") + "/index.html"
            path = os.path.join(ROOT, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(page)
            written.append(rel)
    return written


if __name__ == "__main__":
    for rel in build():
        print("written", rel)

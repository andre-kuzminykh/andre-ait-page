# Тексты роликов — на ревью

Два ролика: главный (andre.technology, играет на всех экранах и сворачивается в кружок) и «С чего начать с ИИ»
(andre.technology/ai-strategy/). Оба квадратные (1:1), говорящая голова, как сейчас.

Как читать: спокойно, в камеру, как коллеге. Одна строка таблицы — одна фраза субтитра. После записи пришлите файлы —
субтитры (`CUES` в `index.html`, `cues` в `tools/build_pages.py`) нарезаются по звуку, тексты ниже — их основа.

Куда положить файлы: главный — `assets/Andre_AIT_video_compressed.mp4` (EN) и `assets/Andre_AIT_video_compressed_ru.mp4` (RU);
«С чего начать» — `assets/strategy_en.mp4` и `assets/strategy_ru.mp4`. Имена можно оставить — тогда ничего в коде менять не нужно.

---

## 1. Главный ролик сайта — ~50 секунд

Порядок фраз повторяет порядок экранов (ред. 01.12): диагностика → ИИ-плейбук → ИИ ОС → ИИ-автоматизация → цены → начать.

| # | Русский | English |
|---|---|---|
| 1 | Привет, я Андре AI — ИИ-консультант. | Hi, I’m Andre AI — an AI consultant. |
| 2 | Я масштабирую бизнес без роста штата. | I scale businesses without growing headcount. |
| 3 | Рутину забирают ИИ-агенты, а люди решают и проверяют. | AI agents take the routine; people decide and review. |
| 4 | Начинаем с бесплатной ИИ-диагностики: тридцать минут, тридцать пять вопросов. | We start with a free AI assessment: thirty minutes, thirty-five questions. |
| 5 | Вы видите, готов ли ваш бизнес к ИИ-трансформации. | You see whether your business is ready for AI transformation. |
| 6 | Потом вы просто рассказываете, как работаете, | Then you simply tell me how you work, |
| 7 | и получаете персональный ИИ-плейбук: процессы «как есть» и «как будет» | and get your personal AI Playbook: your processes as they are and as they will be |
| 8 | и файлы для сборки ИИ-агентов. | and files to build your AI agents. |
| 9 | Собрать агентов можно самим — в ИИ ОС, как конструктор. | You can assemble the agents yourself — in AI OS, like a construction kit. |
| 10 | Или позвать ИИ-консультанта: он настроит автоматизацию по вашей карте процессов. | Or bring in an AI consultant to set up automation from your process map. |
| 11 | Так появляются новые рабочие места — для команды и для клиентов. | That’s how new workplaces appear — for your team and for your clients. |
| 12 | Цены — на сайте, первый процесс — бесплатно. | Prices are on the site, and your first process is free. |
| 13 | Начните ИИ-трансформацию с бесплатной диагностики. | Start your AI transformation with the free assessment. |

Что убрано по сравнению с нынешним роликом: «также известный как Датаист», личный ИИ-ассистент, обучение людей, медиа —
на главной теперь только путь клиента. Это можно оставить для «Обо мне».

---

## 2. «С чего начать с ИИ» (/ai-strategy/) — ~60 секунд

Шесть шагов — те же, что на страницах лендинга.

| # | Русский | English |
|---|---|---|
| 1 | С чего начать с ИИ? | Where should you start with AI? |
| 2 | Не с выбора нейросети, а с того, как на самом деле работает ваш бизнес. | Not with picking a model — with how your business actually works. |
| 3 | Сначала — бесплатная диагностика: за тридцать минут вы увидите, где вы сейчас. | First, a free assessment: in thirty minutes you see where you stand. |
| 4 | Потом просто расскажите мне голосом, как вы работаете: | Then just tell me, out loud, how you work: |
| 5 | откуда приходят клиенты, кто что делает, где всё застревает. | where clients come from, who does what, where things get stuck. |
| 6 | Я соберу ваш бизнес в процессы | I turn your business into processes |
| 7 | и покажу, какие шаги заберут ИИ-агенты, а где останется человек. | and show which steps AI agents take over and where a person stays. |
| 8 | Дальше — план: что разрабатывать и в каком порядке. | Next comes the plan: what to build and in what order. |
| 9 | На каждого агента — ТЗ: входы, выходы, системы и роль человека. | Every agent gets a spec: inputs, outputs, systems and the human’s role. |
| 10 | С этим планом настраивайте сами — в Нейронии или в любом инструменте. | With that plan, set it up yourself — in Neuronium or any tool. |
| 11 | Или позовите ИИ-консультанта: он настроит автоматизацию по вашей карте. | Or bring in an AI consultant to set up automation from your map. |
| 12 | Начните с бесплатной диагностики. | Start with the free assessment. |
| 13 | Через тридцать минут вы будете знать, с чего начать. | In thirty minutes you’ll know where to start. |

---

## 3. По желанию — короткие ролики на каждый экран (8–12 секунд)

Движок уже умеет играть свой ролик на каждом экране (в `index.html` — `HEADS[id].src` и `cues`). Если захотите записать:

| Экран | Русский | English |
|---|---|---|
| Диагностика | Тридцать пять вопросов о бизнесе — и через тридцать минут вы знаете свой уровень ИИ-зрелости. Бесплатно. | Thirty-five questions about your business, and in thirty minutes you know your AI maturity level. Free. |
| Стратегия | Расскажите, как работаете, — я покажу процессы «как есть» и «как будет» и напишу ТЗ на ИИ-агентов. | Tell me how you work — I’ll show your processes as-is and to-be and write the specs for your AI agents. |
| Платформа | В Нейронии стратегия начинает работать: ИИ-сотрудники ведут процессы, люди решают. | In Neuronium the strategy starts working: AI employees run the processes, people decide. |
| Внедрение | Внедряйте сами — или позовите сертифицированного консультанта: он запустит всё вместе с командой. | Implement it yourself — or bring in a certified consultant to launch it with your team. |
| Кейсы | Напишите свою задачу или вставьте адрес сайта — покажу, как её решают ИИ-агенты. | Type your task or paste your website — I’ll show how AI agents solve it. |
| Цены | Укажите, сколько у вас сотрудников, — цена посчитается сразу. Первый процесс — бесплатно. | Enter your headcount and the price updates right away. Your first process is free. |
| Финал | Масштабируйте бизнес без роста штата. Начните с бесплатной диагностики. | Scale your business without growing headcount. Start with the free assessment. |

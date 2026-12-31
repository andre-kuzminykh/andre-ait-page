# Тексты роликов — на ревью

Два ролика: главный (andre.technology, играет на всех экранах и сворачивается в кружок) и «С чего начать с ИИ»
(andre.technology/ai-strategy/). Оба квадратные (1:1), говорящая голова, как сейчас.

С 04.12 на главной у каждого экрана свой ролик — части нового сценария (раздел 4); главный ролик (раздел 1) остаётся на «Обо мне».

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
| 4 | Начинаем с бесплатной ИИ-диагностики: тридцать пять вопросов о вашем бизнесе. | We start with a free AI assessment: thirty-five questions about your business. |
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
| 3 | Сначала — бесплатная диагностика: она покажет, где вы сейчас. | First, a free assessment: it shows where you stand. |
| 4 | Потом просто расскажите мне голосом, как вы работаете: | Then just tell me, out loud, how you work: |
| 5 | откуда приходят клиенты, кто что делает, где всё застревает. | where clients come from, who does what, where things get stuck. |
| 6 | Я соберу ваш бизнес в процессы | I turn your business into processes |
| 7 | и покажу, какие шаги заберут ИИ-агенты, а где останется человек. | and show which steps AI agents take over and where a person stays. |
| 8 | Дальше — план: что разрабатывать и в каком порядке. | Next comes the plan: what to build and in what order. |
| 9 | На каждого агента — ТЗ: входы, выходы, системы и роль человека. | Every agent gets a spec: inputs, outputs, systems and the human’s role. |
| 10 | С этим планом настраивайте сами — в Нейронии или в любом инструменте. | With that plan, set it up yourself — in Neuronium or any tool. |
| 11 | Или позовите ИИ-консультанта: он настроит автоматизацию по вашей карте. | Or bring in an AI consultant to set up automation from your map. |
| 12 | Начните с бесплатной диагностики. | Start with the free assessment. |
| 13 | После неё вы будете знать, с чего начать. | After it, you’ll know where to start. |

---

## 3. По желанию — короткие ролики на каждый экран (8–12 секунд)

Записаны 04.12 по новому сценарию — см. раздел 4 (этот раздел — прежний набросок).

Движок уже умеет играть свой ролик на каждом экране (в `index.html` — `HEADS[id].src` и `cues`). Если захотите записать:

| Экран | Русский | English |
|---|---|---|
| Диагностика | Тридцать пять вопросов о бизнесе — и вы знаете свой уровень ИИ-зрелости. Бесплатно. | Thirty-five questions about your business, and you know your AI maturity level. Free. |
| Стратегия | Расскажите, как работаете, — я покажу процессы «как есть» и «как будет» и напишу ТЗ на ИИ-агентов. | Tell me how you work — I’ll show your processes as-is and to-be and write the specs for your AI agents. |
| Платформа | В Нейронии стратегия начинает работать: ИИ-сотрудники ведут процессы, люди решают. | In Neuronium the strategy starts working: AI employees run the processes, people decide. |
| Внедрение | Внедряйте сами — или позовите сертифицированного консультанта: он запустит всё вместе с командой. | Implement it yourself — or bring in a certified consultant to launch it with your team. |
| Кейсы | Напишите свою задачу или вставьте адрес сайта — покажу, как её решают ИИ-агенты. | Type your task or paste your website — I’ll show how AI agents solve it. |
| Цены | Укажите, сколько у вас сотрудников, — цена посчитается сразу. Первый процесс — бесплатно. | Enter your headcount and the price updates right away. Your first process is free. |
| Финал | Масштабируйте бизнес без роста штата. Начните с бесплатной диагностики. | Scale your business without growing headcount. Start with the free assessment. |

---

## 4. Ролики по экранам главной — записаны 04.12, нарезаны (FR-SITE190, NFR-SITE115)

Владелец 04.12: «добавил новые видосы — en1, en2 и en3 + ru; мне надо нарезать эти видосы на каждый блок; я скинул тайминги, чтобы
нарезать на блоки». Сценарий — 10 частей, по одной на экран главной (FR-SITE184). Записи: `assets/ru.mp4` (весь сценарий),
`assets/en1.mp4` (части 1–4), `assets/en2.mp4` (5–8), `assets/en3.mp4` (9–10); расшифровки по словам — `assets/heads/ru.srt`,
`assets/heads/en.srt` (английская — со склейки трёх файлов). Ролики экранов — `assets/heads/<ru|en>/NN-<экран>.mp4`.

Текст ниже — как записано (по расшифровке; субтитры на сайте идут по нему же, а не по сценарию). Разрез — середина паузы между частями,
в секундах файла записи.

| # | Экран | Русский (как записано) | English (as recorded) | Разрез RU · EN |
|---|---|---|---|---|
| 1 | Знакомство (`hero`) | Привет, я Андрей. Я помогаю компаниям расти без найма сотрудников. Сегодня часть работы можно делегировать AI-сотрудникам. Они берут на себя рутину, а люди становятся их менеджерами. Расскажу, как это сделать. | Hi, I'm Andre. I help companies grow without hiring more employees. Today, you can delegate part of your team's workload to AI employees. They handle the routine work and your team manages them. Let me show you how. | `ru.mp4` 0,00–13,72 · `en1.mp4` 0,00–12,52 |
| 2 | Диагностика (`maturity`) | Начните с бесплатной AI-диагностики бизнеса. Ответьте на 35 вопросов, чтобы понять, насколько ваша компания готова к AI-трансформации. Я подскажу, что может помешать внедрению и с чего стоит начать. | Start with a free AI maturity assessment for your business. Answer 35 questions to find out how ready your company is for AI transformation. I'll show you what might stand in the way and where to start. | `ru.mp4` 13,72–26,69 · `en1.mp4` 12,52–23,83 |
| 3 | Систематизация (`mapping`) | Систематизация бизнеса начинается с интервью. Вы делитесь ссылкой с коллегами, и каждый из вас своими словами рассказывает, как устроена его работа. Я задаю уточняющие вопросы, и в итоге вы получаете карту бизнес-процессов, своего рода рентген вашего бизнеса. | To organize your business processes, I start by interviewing your team. You share a link with your colleagues and each of you describes in your own words how you work. I ask follow-up questions and use your answers to create a process map, a kind of x-ray of your business. | `ru.mp4` 26,69–43,20 · `en1.mp4` 23,83–38,23 |
| 4 | Автоматизация (`playbook`) | По карте процессов я определяю, какие задачи можно передать AI-сотрудникам, а где решение остаётся за человеком. Вы получаете пошаговый план автоматизации, в котором указано, каких AI-сотрудников подключить. | That process map helps me identify which tasks you can delegate to AI employees and which decisions should stay with your team. You get a step-by-step automation plan that shows you which AI employees to bring on board. | `ru.mp4` 43,20–56,10 · `en1.mp4` 38,23–конец |
| 5 | Внедрение (`deploy`) | По инструкции подключаете AI-сотрудников к своим рабочим системам. | Follow the instructions to connect your AI employees to the systems you already use. | `ru.mp4` 57,85–61,81 · `en2.mp4` 1,55–5,98 (без первых слов, FR-SITE340; вторая фраза, «…обратиться к моим коллегам», не звучит нигде — FR-SITE373) |
| 6 | Закрытый контур (`private`) | После запуска я помогаю вашей команде адаптироваться к работе с AI-сотрудниками. | After launch, I help your team get comfortable working with AI employees. | `ru.mp4` 65,40–70,24 · `en2.mp4` 8,67–12,80 (FR-SITE373) |
| — | Сопровождение — на сайте нет с 29.12 | …и подсказываю, как обучать агентов на ваших данных… (отрезок записи не используется) | I also show you how to train the agents on your own data… (not used) | `ru.mp4` 70,24–75,50 · `en2.mp4` 12,80–17,72 |
| 7 | Результаты (`cases`) | Не знаете, с чего начать? Я больше 12 лет помогаю компаниям внедрять AI. За это время я собрал сотни кейсов о том, как AI решает конкретные бизнес-задачи. Возможно, вашу задачу я уже решал. | Not sure where to start? I've spent more than 12 years helping companies put AI to work. Along the way, I've collected hundreds of case studies showing how AI solves specific business problems. I may have already solved yours. | `ru.mp4` 75,50–88,85 · `en2.mp4` 17,72–30,35 |
| 8 | Стоимость (`pricing`) | Диагностика и разбор первого процесса бесплатна. В подписку входят систематизация вашего бизнеса, разработка инструкций по подключению AI-сотрудников и моя поддержка после запуска. Стоимость зависит от числа сотрудников в вашей компании. | The assessment and the review of your first business process are both free. Your subscription includes a map of your processes, a setup guide for connecting AI employees to your systems, and my support after launch. Pricing depends on the number of employees in your company. | `ru.mp4` 88,85–92,60 + 100,56–103,99 · `en2.mp4` 30,35–34,46 + 41,88–45,00 (без «В подписку входят…», FR-SITE332) |
| 9 | Вопросы (`faq`) | Можете ли вы сами составить план автоматизации? Для этого вам понадобятся специалисты, которые опросят сотрудников, соберут их ответы в единую картину и на её основе составят план AI-трансформации. Я профессионально веду весь процесс. | Can you put together an automation plan yourself? You'll need specialists to interview your employees, piece together how the company works, and use what they learn to build your AI transformation plan. I manage that entire process. | `ru.mp4` 103,99–118,52 · `en3.mp4` 0,00–12,54 (без «…до готового плана и поддержки», FR-SITE348) |
| 10 | Финал (`start`) | Ваш бизнес может расти без роста штата. Начните с бесплатной AI-диагностики и разбора одного процесса. Добро пожаловать в новую экономику. Экономику, в которой люди и AI работают вместе. | Your business can grow without hiring more employees. Start with a free AI maturity assessment and a review of your first business process. Welcome to the new economy, an economy where people and AI work together. | `ru.mp4` 121,45–конец · `en3.mp4` 15,82–конец |

Отличия записи от сайта, которые решает владелец:
- «Стоимость»: в записи «в подписку входят…» / “your subscription includes…”, а на сайте — один платёж
  (FR-SITE329, FR-SITE370). Перезаписывать не нужно: с 23.12 ролик собран из двух кусков той же записи без этой фразы (FR-SITE332).
- «Внедрение»: в записи «вы выбираете платформу и…» / “you choose a platform and…”, а на сайте о платформе не говорится
  вовсе (FR-SITE339, FR-SITE372).
  Перезаписывать не нужно: с 26.12 ролик начинается сразу с «по инструкции подключаете…» (FR-SITE340).
- «Сопровождение»: работа разовая, экрана «Поддержка» нет (FR-SITE348). Перезаписывать не нужно: из
  «Вопросов» убран конец про поддержку. Захочет владелец отдельный ролик контура — 8–12 секунд: «Нужен закрытый контур — установим всё у вас: и систему, и
  модель. Данные не выходят за пределы компании, а ключи остаются у вас».
- «Обратитесь к моим коллегам»: владелец 31.12 — «это типа всё равно всё я делаю». Фразы на сайте нет, у «Закрытого контура» — «После запуска я
  помогаю вашей команде…» (FR-SITE373).
- Речь местами отличается от сценария (например, «Привет, я Андрей», «AI-сотрудники»): субтитры — по записи, тексты экранов — по сайту.

Как перерезать (нужен ffmpeg): поправить таблицу разрезов `CUTS` в `tools/cut_heads.py` и запустить `python3 tools/cut_heads.py` — режет
20 роликов и пишет субтитры в `index.html` (участок `/* heads:start */ … /* heads:end */`). Новая запись того же текста — заменить файл в
`assets/`, пересчитать паузы (`ffmpeg -i assets/ru.mp4 -af silencedetect=n=-38dB:d=0.12 -f null -`) и поправить `CUTS`; новая
расшифровка — заменить `assets/heads/*.srt` и запустить `python3 tools/cut_heads.py --cues`. Проверка без ffmpeg (её же делает
`tests/test_site.py`): `python3 tools/cut_heads.py --check`.

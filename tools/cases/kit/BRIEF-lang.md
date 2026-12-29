# Вычитка 1000 кейсов на естественность, русский и английский (FR-SITE354)

Владелец 29.12: «1000 из них все проверил на естественность языка, на все остальное». Проверка на каждую фразу: так сказал бы человек этой
профессии коллеге? Нет — переписать короче и проще. Да — не трогать. Пример готового подсегмента — `md17` (`langkit.py show md17`).

## Как это видит читатель

Шаги идут по одному, крупно: слева число, справа — кто, заголовок шага, под ним текст. В `langkit.py show` то же самое:

```
O1  [3 минуты] Оператор | Ответить на типовой вопрос
    Большинство вопросов повторялись: где запись вебинара… Оператор отвечал по памяти, около 3 минут на каждый.
```

Исполнитель, заголовок и число уже перед глазами. Текст говорит то, чего на экране нет: **как именно делали, что мешало, что изменилось**.

| Было | Стало |
|---|---|
| Наставник \| Поставить зачёт — «Зачёт наставник ставил на платформе. После незачёта исправленная работа снова вставала в конец очереди…» | «После незачёта исправленная работа вставала в конец очереди, и студент ждал ещё три дня.» |
| Оператор \| Ответить на типовой вопрос, [3 минуты] — «…Оператор отвечал по памяти, около 3 минут на каждый.» | «Где запись вебинара, почему не открылась домашка, как оплатить следующий месяц. На всё отвечал по памяти.» |
| Менеджер \| Договориться об отсрочке — «Об отсрочке договаривались в личной переписке, которую никто не видел, — около 300 разговоров в месяц по 20 минут.» | «Договаривался в личной переписке, которую никто не видел. Около 300 разговоров в месяц по 20 минут.» |
| Оператор \| Решить жалобу или возврат — «Решает жалобы, возвраты и конфликты с родителями, не выясняя заново, что случилось, — 9 минут на случай вместо 12.» | «Уже знает, что случилось, и решает за 9 минут вместо 12.» |
| Mentor \| Write the review — “Reviews were written by hand, repeating the same remarks to dozens of students — another 15 minutes per submission.” | “Typed the same remarks to dozens of students. Another 15 minutes per submission.” |
| Operator \| Ask who the student is — “The student was looked up in the CRM and on the platform by name and email. If not found, the operator asked again…” | Support rep \| Find the student — “Searched the CRM and the platform by name and email. No match meant asking, and the reply came half an hour later.” |
| Lawyer \| Pursue a bad debt — “Handles only bad debts — a third as many, now that late payments are down to 4%.” | “Has a third as many now that late payments are down to 4%.” |

## Что править

1. **Пересказ заголовка** (⚑ повтор имени шага) и **исполнитель внутри текста** (⚑) — убрать, начать с дела: «Искал в CRM…», «Пересылал тем, кто
   просил…», “Checked…”, “Gets a list and calls…”. После правки фраза должна читаться сама, без загадок: читатель видит заголовок над ней.
2. **Число, которое стоит рядом крупно** (⚑) — в тексте не повторять. Объём из строк company и volume — тоже. Масштаб, которого на экране нет
   («около 300 разговоров в месяц по 20 минут»), можно оставить отдельной короткой фразой, если он что-то объясняет.
3. **Хвосты через тире, два тире, запятая с тире** (⚑) — две фразы вместо одной. Не заканчивать каждый текст числом: приём приедается.
4. **Заголовок шага** — глагол и предмет, до 26 знаков (жёстко — 30), как говорят: «Созвониться с отстающим», а не «Созвониться из группы риска».
   Один и тот же шаг «было» и «стало» называется одинаково. Делает шаг тот, кто подписан: не «Эксперт | Ждать проверки эксперта».
5. **Канцелярит и реклама**: осуществлял, производилась, в рамках, оперативно, в автоматическом режиме, автоматически, позволяет, эффективно.
6. **Живая речь профессии**: у бухгалтера — «провести», у прораба — «принять», у продавца — «отложить». Мужской род прошедшего времени — для
   «Менеджер», «Врач»; «Владелица», «Заведующая», «Уборщица», «Служба безопасности» — женский: «Проверяла…».
7. Длина: до 150 знаков по-русски, до 165 по-английски; лучше — одна-две короткие фразы. Одно слово дважды в фразе — заменить.
8. `end` (вывод), `nu` (нюанс: 2 фразы, до 220 / 240 знаков), `loop`, `alt`, `company`, `volume` — тоже читать. Вывод — ровно две части:
   «Ответы и доступы — агентам. Жалобы — оператору.» / “Answers and access — to the agents. Complaints — to the support rep.”; на английской
   странице он сам станет “Answers and access go to the agents. Complaints stay with the support rep.” — проверьте, что так звучит.
9. `title`, `hook`, `question`: по-русски — только если звучит неестественно или есть ошибка; по-английски кальку переписывать смело.

## Английский — американский, живой, не перевод

- Не калька русской фразы, а то, что сказал бы местный: “people were late” вместо “lateness was observed”, “worked out” вместо “carried out the
  calculation”, “on the fence” вместо “the hesitant”, “signs off” вместо “approves the release”. Сокращения (don’t, couldn’t) — да.
- “personally”, “manually”, “in a timely manner”, “perform”, “conduct”, “carry out”, “ensure” — почти всегда лишнее: “by hand” или ничего.
- Фразу можно начинать с “After…”: прежняя проверка это запрещала по ошибке, и тексты её обходили (“Once…”, “At the end of…”).
- **agent — только ИИ-агент.** Риелтор — realtor, оператор — rep, представитель — representative.
- **Должности** — как в США, одной строкой `role` на весь кейс. Кальки, которые встречаются чаще всего:

| Калька | По-человечески (по смыслу кейса) |
|---|---|
| Administrator (стойка: салон, клиника, студия) | Receptionist; старший — Front desk manager |
| Sales manager, Manager (менеджер по продажам, ведёт клиентов) | Sales rep, Account manager, Coordinator; управляющий — General manager |
| Operator (поддержка, колл-центр) | Support rep, Call center rep |
| Shop manager · Salesperson · Storekeeper | Store manager · Sales associate · Warehouse clerk, Stock clerk, Parts clerk |
| Head · Production head · Service head · Sales head · Shop head | Director · Production manager · Service manager · Head of sales · Shop floor manager |
| Technologist | Process engineer, Production engineer, Food technologist |
| Logistician · Economist · Setter · Measurer | Logistics coordinator · Cost analyst · Setup technician · Measuring tech |
| Methodologist · Curator (на курсе) | Curriculum lead, Instructional designer, Program coordinator · Student advisor |
| Chief doctor, Chief physician · Zootechnician | Medical director · Herd manager |
| Targeting specialist · SMM specialist · PM | Paid social specialist · Social media manager · Project manager |
| Merchandiser (товаровед) · HR officer | Inventory specialist, Buyer · HR specialist |
| Blogger · Security service | Influencer, Creator · Security team |

## Чего не менять

- Факты: числа, часы, сроки, кто какой шаг делает, порядок шагов. Новых фактов и чисел не придумывать — только то, что уже есть в этом кейсе.
- Без названий сервисов и привязки к России, деньги — в долларах (`BRIEF-neutral.md`). Кавычки «ёлочки» и “лапки”, апостроф ’, тире — «—».
- Имя агента (`agents`) — только если оно звучит дико: «Агент внесения в систему» → «Агент записи в CRM».

## Порядок — подсегмент за подсегментом

1. `python3 tools/cases/kit/langkit.py show <подсегмент>` — прочитать все десять кейсов целиком, на двух языках.
2. Правки — в `tools/cases/kit/work/<подсегмент>/edits.txt`, строка на правку, новый текст целиком:

```
md17-02 role en Operator => Support rep
md17-02 O2.n en Find the student
md17-02 O2.t en Searched the CRM and the platform by name and email. No match meant asking, and the reply came half an hour later.
md17-02 O1.t ru Где запись вебинара, почему не открылась домашка, как оплатить следующий месяц. На всё отвечал по памяти.
```

3. `python3 tools/cases/kit/langkit.py apply tools/cases/kit/work/<подсегмент>/edits.txt` — внесёт всё или ничего и сам проверит; ошибка — поправить
   файл и повторить. Дальнейшие правки — отдельным файлом (`edits2.txt`), иначе «текст тот же».
4. `langkit.py left <подсегмент>` — где ⚑ ещё осталась. Прочитать **вслух, глазами покупателя**: что режет — `edits2.txt`. ⚑ — подсказка, а не
   ошибка: хороший текст с ⚑ не трогать.
5. Строка в журнал `lang-review.md`: `<подсегмент>: OK, правок N` и, если есть, что решить владельцу (ошибка в числах, странная логика шага).

Собирает и проверяет ведущий, раз в несколько подсегментов: `build_cases.py --stamp`, `build_cases.py`, `build_case_flows.py --stamp`,
`build_case_search.py --keep` (слова в заголовках поменялись, модель для векторов из облачной сессии не скачать), `build_case_pages.py`, затем все
`--check`, `test_cases` и `node tools/qa/case-fit.js 1/4` … `4/4` разом.

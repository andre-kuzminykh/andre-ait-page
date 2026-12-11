# Перевод кейсов RU → EN (FR-SITE286)

1000 сценариев ИИ-трансформации живут по-русски в репозитории andre-ai-cases
(`facts/scenarios/<подсегмент>.json`, ветка `claude/gracious-ptolemy-n6q6gj`, клон — рядом с этим репозиторием).
Английский — `tools/cases/en/<подсегмент>.json`: та же структура, переведены только поля, которые показывает сайт.
Так перевели все 1000 кейсов 07.12; этими же правилами переводить новые и изменённые сценарии.

## Когда переводить

`python3 tools/build_cases.py --check` называет кейсы без перевода (`no translation`) и устаревшие
(`stale translation` — русский текст поменялся после перевода; у каждого перевода в поле `ru` — отпечаток русского текста).

## Как

1. Перевести подсегмент (или только устаревшие кейсы в нём) в `tools/cases/en/<код>.json` по правилам ниже. Писать файл
   скриптом (`json.dump(doc, f, ensure_ascii=False, indent=1)`), а не руками — чтобы JSON был валидным. Поле `ru` не трогать.
2. `python3 tools/cases/check_en.py <код>` — исправить каждый ERROR; каждое warn посмотреть (бывает ложная тревога:
   «двое» → «two», «до 18» → «to 6 p.m.»).
3. `python3 tools/build_cases.py --stamp` — поставить отпечатки русского текста, собрать индексы, ленты главной и страницы кейсов.
4. `python3 tools/build_cases.py --check` и тесты (AGENTS.md, «Перед пушем»).

## Формат

```json
{"code": "m09", "sub": {"name": "...", "examples": "...", "ru": "…"}, "items": [
 {"id": "m09-01", "company": "...", "title": "...", "question": "...", "volume": "...", "as_is": "...", "to_be": "...",
  "human": "...", "agents": ["...", "..."], "systems": "...", "kpi": "...", "before": "...", "after": "...", "hook": "...", "ru": "…"}
]}
```
Те же ключи в том же порядке, те же id в том же порядке, все тексты — по-английски.

## Стиль

- US English, простой конкретный деловой язык, короткие предложения: текст читают владельцы бизнеса на сайте консультанта.
  Переводить точно: не добавлять, не терять и не смягчать факты, числа, шаги и системы. Без маркетинговой воды.
- `title` начинается с «How to …» (или «How …»), числа сохраняются: «Как сократить неявки на приём на 40%» →
  "How to cut appointment no-shows by 40%". Не длиннее 82 знаков, лучше ≤ 60. Кратность — «2x» («cut … 2x», «2.5x less often»)
  или словом, если так короче и яснее: «twice», «fourfold», «every fifth» (проверка понимает и их).
- `question` — вопрос владельца, кончается «?», ≤ 145 знаков. `hook` — две короткие фразы «было → стало» с числом, ≤ 185 знаков
  (лимиты — как в `tools/cases/kit/BRIEF-num.md`; поменялись там — поменяйте и в `check_en.py`).
- `company` — строка профиля: «Стоматология на 3 кресла, 9 сотрудников, спальный район» → "Dental practice with 3 chairs,
  9 staff, residential area".
- `agents`: «Агент …» → "… agent", с заглавной только первое слово: «Агент приёма документов» → "Document intake agent".
  Столько же агентов, в том же порядке.
- **«agent» на этом сайте — только ИИ-агент.** Люди колл-центра и поддержки — "operators" (не "agents").
- `kpi` — название метрики: «Доля неявок» → "No-show rate".
- `before` / `after`: одна единица с обеих сторон, ≤ 32 знаков, числа те же: ч → h, мин → min, сек → s,
  дн. → days, раб. дн. → business days, нед. → weeks, мес. → months, шт. → pcs, чел. → people, раз → times; «12%» → "12%".
- Числа: десятичная точка («1,5» → "1.5"), разряды — запятой («2 500» → "2,500»); «тыс.» → k, «млн» → M, «млрд» → B
  («≈6 тыс. заявок в месяц» → "≈6k applications a month"). «≈», «до», «от» — по смыслу ("up to", "from").
  Деньги — в рублях, знак впереди: «350 тыс. ₽» → "₽350k", «1,2 млн ₽» → "₽1.2M", «900 ₽» → "₽900".
- Российские системы и сервисы — латиницей, это настоящие инструменты этих бизнесов: Яндекс Таблицы → Yandex Sheets,
  Яндекс Диск → Yandex Disk, Яндекс Карты → Yandex Maps, Яндекс Еда → Yandex Eats, Яндекс Метрика → Yandex Metrica,
  Яндекс Директ → Yandex Direct, Яндекс Трекер → Yandex Tracker, 1С → 1C, 1С:ЗУП → 1C:Payroll, 1С:УТ → 1C:Trade Management,
  1С:УНФ → 1C:Small Business, Битрикс24 → Bitrix24, Авито → Avito, Авито Работа → Avito Jobs, ВКонтакте → VK, 2ГИС → 2GIS,
  ЦИАН → CIAN, Контур.Диадок → Kontur.Diadoc, СБИС → SBIS, МойСклад → MoySklad, ЮKassa → YooKassa, «Мой налог» → My Tax,
  ЕИС → EIS (public procurement portal), Госуслуги → Gosuslugi (public services portal), Честный знак → Chestny ZNAK
  (product labeling), ЕГАИС → EGAIS, Меркурий → Mercury (vet certification), Т-Банк → T-Bank, Сбер → Sber.
  Латинские названия (Telegram, WhatsApp, Excel, amoCRM, YCLIENTS, iiko, Wildberries, Ozon, hh.ru) — как есть.
  Общие слова: почта → email, телефония → telephony, ЭДО → e-document exchange (EDI), МИС → medical information system,
  интернет-банк → online banking, СБП → Faster Payments (SBP).
- Законы, реестры и ведомства — что это, ссылка коротко: «по 115-ФЗ» → "under the AML law (115-FZ)" в первый раз, дальше
  "115-FZ"; 152-ФЗ → "the personal-data law (152-FZ)"; 44-ФЗ / 223-ФЗ → "public procurement law (44-FZ / 223-FZ)";
  ФНС → the Tax Service; ЕГРЮЛ → the company register (EGRUL); ЦБ → the Bank of Russia; ООО → LLC; ИП → sole proprietor;
  самозанятый → self-employed; НДС → VAT; УСН → simplified tax regime; ТТН → waybill; КП → commercial proposal / quote.
- Ни одной кириллической буквы в переводе. Кавычки — “…”, апостроф — ’ или '.
- `sub.name` — название вида бизнеса, `sub.examples` — список видов через запятую, по-английски.

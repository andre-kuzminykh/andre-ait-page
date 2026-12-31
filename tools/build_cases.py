#!/usr/bin/env python3
"""Кейсы главной andre.technology — 1000 сценариев ИИ-трансформации (FR-SITE286; владелец 07.12: заменить кейсы Нейрония
этими сценариями и перевести их на английский).

Источник — репозиторий andre-ai-cases (ветка claude/gracious-ptolemy-n6q6gj, рядом с этим репозиторием):
  facts/scenarios/<код>.json — 100 подсегментов бизнеса × 10 сценариев, по-русски (схема — facts/SCENARIO-GUIDE.md);
  facts/segments.py — сегменты (соло, микро, малый, средний, крупный) и подсегменты (SEGMENTS, SUB_ROWS);
  facts/scenarios.py — функции компании (FUNCS).
  git clone -b claude/gracious-ptolemy-n6q6gj https://github.com/andre-kuzminykh/andre-ai-cases ../andre-ai-cases
Цифры для сайта — tools/cases/num/<код>.json (FR-SITE294): {id: {поле: русский текст}} поверх сценария — заголовок, вопрос, объём,
тексты, метрика «было → стало», хук; английский к ним — в переводах ниже.
Английский — tools/cases/en/<код>.json: те же сценарии, переведены только поля, которые показывает сайт. У каждого перевода —
отпечаток русского текста («ru»): поменяли сценарий в andre-ai-cases — --check покажет, какие переводы устарели; их переводят
заново и ставят отпечатки: python3 tools/build_cases.py --stamp. Сценарий без перевода в английский индекс не попадает.

Пишет:
  assets/cases/ru.json, assets/cases/en.json —
    {"v": 2, "segs": [[сегмент, название, люди, значок]], "funcs": [[функция, коротко, полностью, значок]],
     "subs": {подсегмент: [название, примеры бизнеса]},
     "cases": [[id, функция, заголовок, вопрос, компания, масштаб, как сейчас, как с агентами, что у человека, [агенты], системы,
                метрика, было, стало, лучше (↓ или ↑), хук]]}
    Подсегмент — id до «-», сегмент — подсегмент без цифр. Порядок кейсов — вперемешку: первый сценарий каждого подсегмента,
    второй и т. д., сегменты чередуются, — без запроса список начинается с разных бизнесов.
  index.html — ленты задач на слайде «Кейсы» между <!-- cases:mq:start --> и <!-- cases:mq:end -->, английские тексты лент —
    между /* cases:mq-en:start */ и /* cases:mq-en:end */; карточка ленты ведёт на страницу своего кейса.
  cases/, sitemap.xml, robots.txt — страницы кейсов для поисковиков (FR-SITE287): в конце сборки tools/build_case_pages.py.

Запуск: python3 tools/build_cases.py [--src ../andre-ai-cases/facts]
Проверка: python3 tools/build_cases.py --check (ничего не пишет; падает, если индекс, ленты или переводы разошлись с базой).
Компании в сценариях — собирательные профили, цифры — оценка; подписи об этом на сайте нет (владелец 13.12, FR-SITE305).
"""
import argparse, ast, hashlib, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_case_pages  # noqa: E402 — страницы кейсов для поисковиков (FR-SITE287)
import case_layers  # noqa: E402 — один писатель слоёв за раз (FR-SITE354)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN_DIR = os.path.join(ROOT, 'tools', 'cases', 'en')
NUM_DIR = os.path.join(ROOT, 'tools', 'cases', 'num')
# названия и примеры подсегментов без сервисов и российских аббревиатур (FR-SITE302): {код: [название, примеры]} поверх segments.py
SUBS_FIX = os.path.join(ROOT, 'tools', 'cases', 'subs.json')
# поля сценария, в которых сайт правит цифры (FR-SITE294): заголовок, вопрос, объём, тексты, метрика и хук;
# FR-SITE301 (ошибки в сценариях): ещё «бизнес», системы и агенты — агенты списком, как в сценарии; FR-SITE357: направление
# показателя (better) — когда меняется сам показатель: «доля ответов за час ↑» стала «время ответа ↓»
NUM_KEYS = ('title', 'question', 'volume', 'as_is', 'to_be', 'human', 'kpi', 'before', 'after', 'hook',
            'company', 'systems', 'agents', 'better')
SEGS = ['s', 'm', 'sm', 'md', 'lg']
SEG_TXT = {
    'ru': {'s': ('Соло', '1 человек'), 'm': ('Микро', '2–15 человек'), 'sm': ('Малый', '16–100 человек'),
           'md': ('Средний', '101–250 человек'), 'lg': ('Крупный', 'больше 250 человек')},
    'en': {'s': ('Solo', '1 person'), 'm': ('Micro', '2–15 people'), 'sm': ('Small', '16–100 people'),
           'md': ('Medium', '101–250 people'), 'lg': ('Large', '250+ people')},
}
SEG_ICON = {'s': 'fa-user', 'm': 'fa-user-group', 'sm': 'fa-users', 'md': 'fa-building', 'lg': 'fa-city'}
# коротко — для кнопок фильтра, полностью — в карточке кейса (полные русские названия — FUNCS из andre-ai-cases)
FUNC_TXT = {
    'sales': ('Продажи', 'Sales', 'Sales'), 'mkt': ('Маркетинг', 'Marketing', 'Marketing and content'),
    'service': ('Сервис', 'Service', 'Customer service'), 'ops': ('Основная работа', 'Operations', 'Core operations and production'),
    'logi': ('Логистика', 'Logistics', 'Logistics and field work'), 'supply': ('Закупки и склад', 'Supply', 'Purchasing and warehouse'),
    'fin': ('Финансы', 'Finance', 'Finance and accounting'), 'hr': ('Персонал', 'People', 'People and training'),
    'mgmt': ('Управление', 'Management', 'Management and analytics'), 'legal': ('Право', 'Legal', 'Documents, legal and compliance'),
    'quality': ('Качество', 'Quality', 'Quality and safety'), 'it': ('IT', 'IT', 'IT and data'),
}
FUNC_ICON = {'sales': 'fa-handshake', 'mkt': 'fa-bullhorn', 'service': 'fa-headset', 'ops': 'fa-gears', 'logi': 'fa-truck',
             'supply': 'fa-boxes-stacked', 'fin': 'fa-coins', 'hr': 'fa-user-plus', 'mgmt': 'fa-sitemap', 'legal': 'fa-scale-balanced',
             'quality': 'fa-clipboard-check', 'it': 'fa-server'}
# поля сценария, которые показывает сайт (и переводятся): порядок — как в индексе
TEXT = ['title', 'question', 'company', 'volume', 'as_is', 'to_be', 'human', 'agents', 'systems', 'kpi', 'before', 'after']
EN_KEYS = ['id', 'company', 'title', 'question', 'volume', 'as_is', 'to_be', 'human', 'agents', 'systems', 'kpi', 'before', 'after', 'hook']
MQ_START, MQ_END = '<!-- cases:mq:start -->', '<!-- cases:mq:end -->'
EN_START, EN_END = '/* cases:mq-en:start */', '/* cases:mq-en:end */'
CYR = re.compile('[А-Яа-яЁё]')

# FR-SITE298: WhatsApp в кейсах — на Telegram (владелец 11.12: «вотсап на тг»; в России WhatsApp блокируют с конца 2025 года, а
# в сценариях он стоял рабочим каналом у 351 кейса). Сценарии andre-ai-cases не трогаем — меняем при сборке; свои слои сайта
# (переводы, схемы, цифры, нюансы) уже без WhatsApp. «WhatsApp и Telegram» — один Telegram; «Telegram-канал» не склеиваем.
WA = r'[Ww]hats[Aa]pp'
CONJ = r'(?:и|или|and|or)'
# пара соседей: «WhatsApp и Telegram», «Telegram, WhatsApp», «WhatsApp/Telegram»; запятая перед парой — союз остаётся:
# «VK, WhatsApp и Telegram» → «VK и Telegram»
TG_PAIR = re.compile(r'(?P<c>,\s*)?(?:%s\s*(?:,|/|&|\s(?P<a>%s))\s*Telegram\b(?!-)|\bTelegram\s*(?:,|/|&|\s(?P<b>%s))\s*%s)'
                     % (WA, CONJ, CONJ, WA))
# не соседи: «Telegram, ВКонтакте или Telegram» → «Telegram или ВКонтакте»
TG_LIST = re.compile(r'\bTelegram((?:,\s*[^,.;:!?—()«»"]{1,30}?)+?)(?:,\s*|\s+(%s)\s+)Telegram\b(?!-)' % CONJ)


# после замены канал и чат оказались одним Telegram — сказать по-человечески (m20-02, s16-04, s07-01)
TG_FIX = [('VK, Telegram-канала и Telegram', 'VK и Telegram'), ('VK, a Telegram channel and Telegram', 'VK and Telegram'),
          ('VK, Telegram-канал, Telegram', 'VK, Telegram'), ('VK, Telegram channel, Telegram', 'VK, Telegram'),
          ('Агент записи в Telegram отвечает в Telegram сразу', 'Агент записи в Telegram отвечает сразу'),
          ('The Telegram booking agent replies in Telegram at once', 'The Telegram booking agent replies at once')]


def _pair(m):
    conj = m.group('a') or m.group('b')
    return (' %s Telegram' % conj if conj else ', Telegram') if m.group('c') else 'Telegram'


def _list(m):
    items = [x.strip() for x in m.group(1).split(',') if x.strip()]
    conj = m.group(2)
    if not conj:
        return ', '.join(['Telegram'] + items)
    return 'Telegram %s %s' % (conj, items[0]) if len(items) == 1 else 'Telegram, %s %s %s' % (', '.join(items[:-1]), conj, items[-1])


def no_whatsapp(s, listed=False):
    """Строка, список или словарь строк — без WhatsApp: пара с Telegram сливается в Telegram, одиночный WhatsApp → Telegram.
    listed — перечень через запятую (системы кейса): «Авито, Telegram, VK, WhatsApp» → «Авито, Telegram, VK», без повтора."""
    if isinstance(s, list):
        return [no_whatsapp(x, listed) for x in s]
    if isinstance(s, dict):
        return {k: no_whatsapp(v, listed) for k, v in s.items()}
    if not isinstance(s, str) or not re.search(WA, s):
        return s
    t = TG_LIST.sub(_list, re.sub(WA, 'Telegram', TG_PAIR.sub(_pair, s)))
    for a, b in TG_FIX:
        t = t.replace(a, b)
    if listed:
        seen, items = set(), []
        for x in (x.strip() for x in t.split(',')):
            if x.lower() not in seen:
                seen.add(x.lower())
                items.append(x)
        t = ', '.join(items)
    return t


def apply_tg(data):
    """FR-SITE298: поля, которые показывает сайт, — без WhatsApp (после цифр сайта: правки tools/cases/num тоже)."""
    for items in data.values():
        for s in items:
            for k in EN_KEYS[1:]:
                if k in s:
                    s[k] = no_whatsapp(s[k], k == 'systems')


# FR-SITE294: кратность метрики кейса «было → стало» — для проверки, что цифры яркие и сходятся с заголовком. Сроки сводятся к минутам,
# деньги — к рублям («4 ч → 10 мин» — ×24, «140 тыс. ₽ → 30 тыс. ₽» — ×4,7)
METRIC_UNITS = [
    (r'(?:мин|min)', 1), (r'(?:раб\.?\s*дн|рабоч\w*\s+дн|business\s+days?|working\s+days?)', 8 * 60), (r'(?:ч\b|час|h\b|hours?)', 60),
    (r'(?:дн|день|сут|days?\b|d\b)', 24 * 60), (r'(?:нед|weeks?)', 7 * 24 * 60), (r'(?:мес|months?)', 30 * 24 * 60),
    (r'(?:млрд|bn\b|billion)', 1e9), (r'(?:млн|mln|\bm\b|million)', 1e6), (r'(?:тыс|k\b|thousand)', 1e3), (r'(?:сек|sec|\bs\b)', 1 / 60)]


def metric_qty(x):
    """Число из русской строки метрики («1,5 ч», «12 500 ₽», «20%») в базовых единицах; нет числа — None."""
    m = re.search(r'\d[\d\s\u00a0\u202f]*(?:[.,]\d+)?', x)
    if not m:
        return None
    try:
        v = float(re.sub(r'[\s\u00a0\u202f]', '', m.group(0)).replace(',', '.'))
    except ValueError:
        return None
    rest = x[m.start():]
    return v * next((k for rx, k in METRIC_UNITS if re.search(rx, rest, re.I)), 1)


def metric_gain(before, after, better):
    """Во сколько раз лучше: «↓» — было / стало, «↑» — стало / было."""
    b, a = metric_qty(before), metric_qty(after)
    if not b or not a:
        return None
    return b / a if better == '↓' else a / b


def literals(path, names):
    """Списки-константы из модуля andre-ai-cases — без импорта (segments.py тянет openpyxl)."""
    out = {}
    for n in ast.parse(open(path, encoding='utf-8').read()).body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and getattr(n.targets[0], 'id', None) in names:
            out[n.targets[0].id] = ast.literal_eval(n.value)
    return out


def fingerprint(obj):
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:10]


def ru_print(s):
    return fingerprint({k: s[k] for k in EN_KEYS[1:]})


def load(src):
    subs = {r[0]: (r[1], r[2]) for r in literals(os.path.join(src, 'segments.py'), {'SUB_ROWS'})['SUB_ROWS']}
    if os.path.exists(SUBS_FIX):
        for code, pair in json.load(open(SUBS_FIX, encoding='utf-8')).items():
            if code not in subs or len(pair) != 2:
                sys.exit('✗ tools/cases/subs.json: %s — нет такого подсегмента или не [название, примеры]' % code)
            subs[code] = tuple(pair)
    funcs = literals(os.path.join(src, 'scenarios.py'), {'FUNCS'})['FUNCS']
    data = {}
    d = os.path.join(src, 'scenarios')
    for f in sorted(os.listdir(d)):
        if f.endswith('.json'):
            data[f[:-5]] = json.load(open(os.path.join(d, f), encoding='utf-8'))
    apply_num(data)
    apply_tg(data)
    return subs, funcs, data


def apply_num(data):
    """Цифры кейсов сайта (FR-SITE294; владелец 11.12: «пройдись по всем цифрам на всех кейсах… реалистично, но чтобы выглядело
    прям вау»): tools/cases/num/<код>.json — {id: {поле: русский текст}} поверх сценариев andre-ai-cases (их базу правят другие
    сессии — её не трогаем). Английский — в переводах tools/cases/en, отпечатки — по уже поправленному русскому.
    Тем же слоем сайт правит ошибки в самих сценариях (FR-SITE301; владелец 11.12: «правь ошибки»)."""
    if not os.path.isdir(NUM_DIR):
        return
    for f in sorted(os.listdir(NUM_DIR)):
        # правки только загруженных подсегментов (сборка грузит все; проверка одного подсегмента — только его)
        if not f.endswith('.json') or f[:-5] not in data:
            continue
        by = {s['id']: s for s in data[f[:-5]]}
        for cid, fix in json.load(open(os.path.join(NUM_DIR, f), encoding='utf-8')).items():
            if cid not in by:
                sys.exit('✗ tools/cases/num/%s: нет сценария %s' % (f, cid))
            ok = lambda k, v: (isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v)  # noqa: E731
                               if k == 'agents' else v in ('↑', '↓') if k == 'better' else isinstance(v, str) and v.strip())
            bad = sorted(set(fix) - set(NUM_KEYS)) + [k for k, v in fix.items() if not ok(k, v)]
            if bad:
                sys.exit('✗ tools/cases/num/%s: %s — поля %s (можно только %s, непустой текст; агенты — список)'
                         % (f, cid, bad, ', '.join(NUM_KEYS)))
            by[cid].update(fix)


def load_en():
    en = {}
    if os.path.isdir(EN_DIR):
        for f in sorted(os.listdir(EN_DIR)):
            if f.endswith('.json'):
                en[f[:-5]] = json.load(open(os.path.join(EN_DIR, f), encoding='utf-8'))
    return en


def order(data):
    """Вперемешку: k-й сценарий каждого подсегмента, подсегменты — s01, m01, sm01, md01, lg01, s02, …"""
    codes = sorted(data, key=lambda c: (int(re.sub(r'\D', '', c)), SEGS.index(re.sub(r'\d', '', c))))
    out, k = [], 0
    while True:
        row = [data[c][k] for c in codes if len(data[c]) > k]
        if not row:
            return out
        out += row
        k += 1


def en_check(subs, data, en):
    """Переводы: есть ли, свежие ли (отпечаток русского текста), без кириллицы."""
    missing, stale, bad = [], [], []
    for code, items in sorted(data.items()):
        t = en.get(code)
        if not t:
            missing.append(code)
            continue
        sub = t.get('sub') or {}
        if sub.get('ru') != fingerprint(list(subs[code])):
            stale.append(code + ' (sub)')
        by = {x.get('id'): x for x in t.get('items') or []}
        for s in items:
            x = by.get(s['id'])
            if not x:
                missing.append(s['id'])
            elif x.get('ru') != ru_print(s):
                stale.append(s['id'])
            elif any(CYR.search(v) for k in EN_KEYS[1:] for v in (x[k] if isinstance(x[k], list) else [x[k]])):
                bad.append(s['id'])
    return missing, stale, bad


def index(subs, funcs, data, en, lang):
    li = 0 if lang == 'ru' else 1
    fc = {}
    for items in data.values():
        for s in items:
            fc[s['func']] = fc.get(s['func'], 0) + 1
    out = {
        'v': 2,
        'segs': [[g, SEG_TXT[lang][g][0], SEG_TXT[lang][g][1], SEG_ICON[g]] for g in SEGS],
        'funcs': [[f, FUNC_TXT[f][li], funcs[f] if lang == 'ru' else FUNC_TXT[f][2], FUNC_ICON[f]]
                  for f in sorted(fc, key=lambda f: (-fc[f], f))],
        'subs': {}, 'cases': [],
    }
    for code in sorted(data):
        if lang == 'ru':
            out['subs'][code] = list(subs[code])
        elif code in en:
            out['subs'][code] = [en[code]['sub']['name'], en[code]['sub']['examples']]
    tr = {x['id']: x for t in en.values() for x in t.get('items') or []}
    for s in order(data):
        x = s if lang == 'ru' else tr.get(s['id'])
        if x is None:
            continue
        out['cases'].append([s['id'], s['func']] + [x[k] for k in TEXT] + [s['better'], x['hook']])
    return out


# единица при числе: «за 1 день», “in 3 days” — вместе на строке (31.12: на телефоне 390 px стояло “an A/B test in 1” / “day instead of 5”)
UNIT = re.compile(r'(\d) (?=(?:дн[яей]|день|час|минут|недел|месяц|раза?\b|days?\b|hours?\b|minutes?\b|weeks?\b|months?\b|times\b|visits\b))')


def unit(t):
    return UNIT.sub('\\1\u00a0', t)


def whole(t):
    """Слово через дефис в карточке ленты не рвётся по дефису («пилот ИИ-» / «автоматизации»), число не отрывается от единицы (unit).
    Предел тот же, что у заголовка страницы кейса: слово длиннее строки карточки переносится, иначе вылезло бы за край."""
    return unit(re.sub(r'[\w/]+(?:-\w+)+', lambda m: m.group(0) if len(m.group(0)) > build_case_pages.NW_MAX else '<span class="nw">%s</span>' % m.group(0), t))


def marquee(data, en):
    """Ленты задач на слайде «Кейсы» (FR-SITE169, FR-SITE286): две бегущие строки, 13 и 12 карточек — заголовок сценария
    («Как … на N»; до 58 знаков по-русски и 60 по-английски, не влезает — шрифт карточки чуть меньше, fitOne) на его снимке, как
    карточка кейса в поиске (FR-SITE374); снимок — data-src: его грузит mqLoad, когда до «Кейсов» два экрана.
    Пять кругов по пяти сегментам: в каждом круге — от соло до крупного, функции не повторяются, пока есть неиспользованные.
    На ленте — задачи, понятные любому владельцу: продажи, сервис, маркетинг, работа, деньги, люди, склад, логистика, управление;
    узкие (право, качество, IT — «публикации на Федресурсе», «молоко с антибиотиками») находятся поиском."""
    tr = {x['id']: x for t in en.values() for x in t.get('items') or []}
    pool = [s for s in order(data) if len(s['title']) <= 58 and s['id'] in tr and len(tr[s['id']]['title']) <= 60
            and s['func'] not in ('legal', 'quality', 'it')]
    picks, used_f, used_sub = [], {}, set()
    for _ in range(5):
        for g in SEGS:
            cand = [s for s in pool if re.sub(r'\d', '', s['id'].split('-')[0]) == g and s['id'].split('-')[0] not in used_sub]
            if not cand:
                continue
            s = min(cand, key=lambda s: used_f.get(s['func'], 0))
            picks.append(s)
            used_f[s['func']] = used_f.get(s['func'], 0) + 1
            used_sub.add(s['id'].split('-')[0])
    half = (len(picks) + 1) // 2
    rows, mq_en = [], []
    for r, part in enumerate((picks[:half], picks[half:])):
        cards = []
        for s in part:
            k = picks.index(s) + 1
            # ссылка — на страницу кейса (FR-SITE287): поисковик идёт по ней с главной; нажатие на главной открывает кейс в оверлее
            cards.append('          <a class="mc" href="/cases/ru/%s/" data-href-ru="/cases/ru/%s/" data-href-en="/cases/%s/" data-case="%s">'
                         '<img data-src="/assets/cases/thumb/%s.jpg" alt="" width="640" height="360" decoding="async">'
                         '<span data-i18n="mq.%d">%s</span><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>'
                         % (s['id'], s['id'], s['id'], s['id'], s['id'], k, whole(html.escape(s['title'], quote=False))))
            mq_en.append("'mq.%d': %s" % (k, json.dumps(whole(tr[s['id']]['title']), ensure_ascii=False)))
        rows.append('        <div class="mq-row%s"><div class="mq-track">\n%s\n        </div></div>' % (' rev' if r else '', '\n'.join(cards)))
    return '\n' + '\n'.join(rows) + '\n', '\n  var MQ_EN = { ' + ', '.join(mq_en) + ' };\n  '


def stamp(subs, data):
    """Отпечатки русского текста в переводах — после того как переводы сверены с текущими сценариями."""
    with case_layers.locked():
        for code, items in sorted(data.items()):
            p = os.path.join(EN_DIR, code + '.json')
            if not os.path.exists(p):
                continue
            t = json.load(open(p, encoding='utf-8'))
            t['sub']['ru'] = fingerprint(list(subs[code]))
            by = {s['id']: s for s in items}
            for x in t['items']:
                if x['id'] in by:
                    x['ru'] = ru_print(by[x['id']])
            write_en(p, t)


def write_en(p, t):
    # по сценарию на строку — так перевод удобно сравнивать в диффе
    lines = ['{"code": %s, "sub": %s, "items": [' % (json.dumps(t['code']), json.dumps(t['sub'], ensure_ascii=False))]
    lines.append(',\n'.join(' ' + json.dumps(x, ensure_ascii=False) for x in t['items']))
    lines.append(']}\n')
    case_layers.write(p, '\n'.join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=os.path.join(ROOT, '..', 'andre-ai-cases', 'facts'))
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--stamp', action='store_true', help='записать отпечатки русского текста в переводы tools/cases/en')
    a = ap.parse_args()
    if not os.path.isdir(os.path.join(a.src, 'scenarios')):
        sys.exit('✗ no scenarios in %s (clone andre-ai-cases, branch claude/gracious-ptolemy-n6q6gj, next to this repo)' % a.src)
    subs, funcs, data = load(a.src)
    if a.stamp:
        stamp(subs, data)
    en = load_en()
    missing, stale, bad = en_check(subs, data, en)
    os.makedirs(os.path.join(ROOT, 'assets', 'cases'), exist_ok=True)
    problems = []
    for lang in ('ru', 'en'):
        body = json.dumps(index(subs, funcs, data, en, lang), ensure_ascii=False, separators=(',', ':'))
        path = os.path.join(ROOT, 'assets', 'cases', lang + '.json')
        if a.check:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != body:
                problems.append(path)
        else:
            open(path, 'w', encoding='utf-8').write(body)
    page = os.path.join(ROOT, 'index.html')
    s = open(page, encoding='utf-8').read()
    mq, mq_en = marquee(data, en)
    a1, b1 = s.index(MQ_START) + len(MQ_START), s.index(MQ_END)
    a2, b2 = s.index(EN_START) + len(EN_START), s.index(EN_END)
    new = s[:a1] + mq + s[b1:a2] + mq_en + s[b2:]
    n = sum(len(v) for v in data.values())
    tr = 'EN: %d missing, %d stale, %d with Cyrillic' % (len(missing), len(stale), len(bad))
    if a.check:
        if new != s:
            problems.append(page)
        for name, xs in (('no translation', missing), ('stale translation (retranslate, then --stamp)', stale), ('Cyrillic in translation', bad)):
            if xs:
                problems.append('%s: %s' % (name, ', '.join(xs[:12]) + (' …' if len(xs) > 12 else '')))
        if not problems:
            # страницы кейсов сверяются с индексом, который только что совпал с базой
            pp, _ = build_case_pages.build(check=True)
            problems += ['case pages: ' + ', '.join(pp[:6]) + (' …' if len(pp) > 6 else '')] if pp else []
        if problems:
            sys.exit('✗ out of date (run python3 tools/build_cases.py): ' + '; '.join(problems))
        print('CASES OK — %d scenarios, %d subsegments, %s, case pages in sync' % (n, len(data), tr))
        return
    open(page, 'w', encoding='utf-8').write(new)
    _, pages = build_case_pages.build()
    print('✓ %d scenarios → assets/cases/{ru,en}.json, task marquee in index.html, %d case pages, sitemap.xml; %s' % (n, pages, tr))


if __name__ == '__main__':
    main()

"""Расчёты страницы кейса, новый вид (FR-SITE351…353): время шагов → место на полосе, счётчик, подписи времени, цифра результата, точки.

Образец md18-02 — пять рабочих дней, шаги по порядку, срок сократился в пять раз. Остальные кейсы другие: минуты и месяцы, шаги «вне времени»,
«если случай спорный», «одновременно», срок не сократился вовсе (главное там — не время). Здесь — что показать в каждом таком случае.
Страницу из этого собирает tools/build_case_pages.py (story_page), вид — page.css, движение — page.js.
"""
import math
import re

DAY = {'day': 480, 'hour': 1440, 'work': 10 ** 9}    # минут в дне: в кейсах «в днях» день рабочий (8 часов), «в часах» — сутки; работу
                                     # людей днями не меряем: «100 часов», а не «4,2 дня» (FR-SITE362)
PILL = 1.6                           # меньше этой доли полосы (в %) брусок шага не виден — короткие шаги подтягиваются до неё
TXT = {
    'ru': {'dot': ',', 'sep': '\u00a0', 'off': 'вместо', 'day': 'День', 'h': 'ч', 'm': 'мин', 's': 'с',
           'sec': ['секунда', 'секунды', 'секунд'], 'min': ['минута', 'минуты', 'минут'], 'hour': ['час', 'часа', 'часов'],
           'day_': ['день', 'дня', 'дней']},
    'en': {'dot': '.', 'sep': ',', 'off': 'instead of', 'day': 'Day', 'h': 'h', 'm': 'min', 's': 's',
           'sec': ['second', 'seconds', 'seconds'], 'min': ['minute', 'minutes', 'minutes'], 'hour': ['hour', 'hours', 'hours'],
           'day_': ['day', 'days', 'days']},
}


def word(lang, x, forms):
    """Слово при числе: «1 день», «2,5 дня», «5 дней»; “1 day”, “2.5 days”."""
    if lang == 'en':
        return forms[0] if x == 1 else forms[1]
    if x != int(x):
        return forms[1]
    x = int(x)
    return forms[0] if x % 10 == 1 and x % 100 != 11 else forms[1] if 2 <= x % 10 <= 4 and not 12 <= x % 100 <= 14 else forms[2]


def num(lang, x):
    """Число для глаз: «2,5», «12 000»; “2.5”, “12,000”."""
    s = str(int(x)) if x == int(x) else ('%.1f' % x)
    a, _, b = s.partition('.')
    return re.sub(r'\B(?=(\d{3})+$)', TXT[lang]['sep'], a) + (TXT[lang]['dot'] + b if b else '')


def clock(lang, m, unit, total=1e9, fine=False):
    """Сколько прошло, в минутах → число, слово и единица счётчика: до минуты — секунды, до часа — минуты, до дня — часы, дальше — дни.
    Весь процесс короче двух часов — только минуты: после «58 минут» — «68», а не «1,1 часа». В кейсах «в часах» день — сутки, и часы
    держатся до трёх суток: «48 часов» точнее, чем «2 дня». fine — с десятыми и у больших чисел («30,5 дня»)."""
    T, D = TXT[lang], DAY[unit]
    lim = D if unit == 'day' else 3 * D
    r = lambda x: round(x, 1) if fine or x < 10 or abs(x * 2 - round(x * 2)) < .04 else round(x)  # noqa: E731  «2,4 часа», «10,5 дня», но «14 дней»
    if 0 < m < 1:
        x, k, u = max(1, round(m * 60)), 'sec', 1 / 60
    elif round(m) < (121 if total <= 120 else 60):
        x, k, u = (round(m, 1) if 0 < m < 3 else round(m)), 'min', 1
    elif r(m / 60) * 60 < lim:
        x, k, u = r(m / 60), 'hour', 60
    else:
        x, k, u = r(m / D), 'day_', D
    return {'n': num(lang, x), 'w': word(lang, x, T[k]), 'v': round(m, 3), 'u': u}


def run(lang, ts, unit, total, end=None):
    """Крупные числа одной полосы, по порядку шагов. Назад они не идут: после «14 часов» «13,9 часа» читается как ошибка. Соседи, которые
    округлились одинаково, хотя время прошло, показаны с десятыми оба («13,6» и «13,9»), а перед сроком из цифры результата (end) число не
    больше него: «30 дней» и «30 дней», а не «30,2 дня» и «30 дней». Часы ещё не пошли — «0 дней», а не «0 минут» перед днями (FR-SITE352)."""
    form = lambda x: next((k for k in TXT[lang].values() if isinstance(k, list) and x['w'] in k), x['w'])  # noqa: E731
    first = next((clock(lang, t, unit, total) for t in ts if t), None)

    def put(t, fine=False):
        if end and t >= total * .999:
            return dict(clock(lang, t, unit, total), **end)
        if not t and first:
            return {'n': '0', 'w': word(lang, 0, form(first)), 'v': 0, 'u': first['u']}
        return clock(lang, t, unit, total or 1e9, fine)

    xs = [put(t) for t in ts]
    more = lambda a, b, eq=0: form(a) == form(b) and value(a['n']) - value(b['n']) > -1e-9 * eq  # noqa: E731
    for i in range(1, len(xs)):
        if ts[i] > ts[i - 1] and more(xs[i - 1], xs[i], 1):
            xs[i - 1], xs[i] = put(ts[i - 1], True), put(ts[i], True)
    for i in range(len(xs) - 2, -1, -1):
        if ts[i] <= ts[i + 1] and more(xs[i], xs[i + 1]):
            xs[i] = put(ts[i])
            if more(xs[i], xs[i + 1]):
                xs[i] = dict(xs[i], n=xs[i + 1]['n'], w=xs[i + 1]['w'])
    return xs


# ── цифра результата: «5 раб. дн.» → «1 раб. дн.», «$1 100» → «$250», «20 заявок» → «34 заявки» ──────────────────────────
# слово: формы при числе и после «вместо» («вместо 1 часа», «вместо 2 часов»)
KP = {
    'ru': {'мин': (['минута', 'минуты', 'минут'], 'минуты', 1), 'ч': (['час', 'часа', 'часов'], 'часа', 60),
           'дн': (['день', 'дня', 'дней'], 'дня', 'd'), 'раб. дн': (['рабочий день', 'рабочих дня', 'рабочих дней'], 'рабочего дня', 'w'),
           'нед': (['неделя', 'недели', 'недель'], 'недели', 'dw'), 'раб. нед': (['рабочая неделя', 'рабочие недели', 'рабочих недель'], 'рабочей недели', 'ww'),
           'мес': (['месяц', 'месяца', 'месяцев'], 'месяца', 'mo')},
    'en': {'min': (['minute', 'minutes', 'minutes'], 'minute', 1), 'h': (['hour', 'hours', 'hours'], 'hour', 60),
           'day': (['day', 'days', 'days'], 'day', 'd'), 'business day': (['business day', 'business days', 'business days'], 'business day', 'w'),
           'week': (['week', 'weeks', 'weeks'], 'week', 'dw'), 'business week': (['business week', 'business weeks', 'business weeks'], 'business week', 'ww'),
           'month': (['month', 'months', 'months'], 'month', 'mo')},
}
KP['ru'].update({'день': KP['ru']['дн'], 'дня': KP['ru']['дн'], 'дней': KP['ru']['дн']})
KP['en'].update({k + 's': v for k, v in list(KP['en'].items()) if len(k) > 3 or k == 'day'})
KPI = re.compile(r'^(\$?\d[\d.,\s]*(?:%|k|M)?(?:\s?(?:тыс\.|млн))?)\s*(.*)$')


def split(lang, s):
    """«34 заявки» → ('34', 'заявки'), «$100 тыс.» → ('$100 тыс.', ''), «2 раб. дн.» → ('2', 'раб. дн')."""
    n, w = KPI.match(s.strip()).groups()
    return n.strip().replace(' ', '\u00a0'), w.strip().rstrip('.') if w.strip().rstrip('.') in KP[lang] else w.strip()


def value(n):
    """Число из записи: «1,5» → 1.5, «1,200» → 1200 (по-английски запятая делит тысячи)."""
    s = re.sub(r'[^\d.,]', '', n)
    s = re.sub(r',(?=\d{3}(?:\D|$))', '', s) if re.search(r',\d{3}(?!\d)', s) else s
    return float(s.replace(',', '.'))


def kpi(lang, was, now):
    """Цифра результата крупно и слово под ней: ('2', 'минуты вместо 2 часов'), ('30%', 'вместо 20%'), ('34', 'заявки вместо 20')."""
    (a, wa), (b, wb) = split(lang, was), split(lang, now)
    ta, tb = KP[lang].get(wa), KP[lang].get(wb)
    if ta and tb:
        va, vb = value(a), value(b)
        one = va == 1 or va != int(va) or (lang == 'ru' and va % 10 == 1 and va % 100 != 11)
        # «вместо 21 часа», «вместо 1,5 часа», но «вместо 2 часов»; по-английски — обычное слово при числе
        wa = (ta[1] if one else ta[0][2]) if lang == 'ru' else word(lang, va, ta[0])
        return b, '%s %s %s%s' % (word(lang, vb, tb[0]), TXT[lang]['off'], a, '' if ta is tb else '\u00a0' + wa)
    return b, ('%s ' % wb if wb else '') + '%s %s' % (TXT[lang]['off'], a)


def nominal(lang, s):
    """Срок из цифры результата словами счётчика: «5 раб. дн.» → 5 дней (дни в кейсе и так рабочие), «12 нед.» → 12 недель."""
    n, w = split(lang, s)
    k = KP[lang][w][0] if 'раб' not in w and 'business' not in w else KP[lang][w.replace('раб. ', '').replace('business ', '')][0]
    return {'n': n, 'w': word(lang, value(n), k)}


def minutes(lang, s, unit):
    """Во сколько минут кейса может переводиться срок из цифры результата: «2 дн.» — рабочие или календарные; не срок — None."""
    n, w = split(lang, s)
    k = KP[lang].get(w)
    if not k:
        return None
    v, D, k = value(n), DAY[unit], k[2]
    f = {1: [1], 60: [60] if unit == 'hour' else [60, 20], 'd': [D] if unit == 'day' else [480, 540, 600, 720, D],
         'w': [480] if unit == 'day' else [480, 540], 'dw': [5 * D, 7 * D] if unit == 'day' else [2400, 7 * D],
         'ww': [5 * 480], 'mo': [20 * D, 21 * D, 22 * D, 30 * D] if unit == 'day' else [20 * 480, 30 * D]}[k]
    return [v * x for x in f]


# ── шаги на полосе ───────────────────────────────────────────────────────────────────────────────────────────────────────
def spent(s, key):
    """Время шага в минутах кейса или None: «вне времени» (сама работа, которую процесс не ускоряет) и «если случай спорный»."""
    v = s.get(key)
    return None if not v or v[0] is None else v[0]


def rows(steps):
    """Шаги, которые идут одновременно, — в одном ряду."""
    out = []
    for i, s in enumerate(steps):
        if i and (s.get('par') or s.get('alt')):
            out[-1].append(i)
        else:
            out.append([i])
    return out


class Lane:
    """Полоса «как было» или «как стало»: у каждого шага — место и ширина. Короткий шаг подтянут до видимой ширины, поэтому время кладётся на
    полосу по отрезкам (at), а сетка времени — той же функцией: шаг стоит у своего дня. Шаг без времени — капсула (pill) постоянной ширины."""

    def __init__(self, steps, key, unit, scale, to=None):
        self.steps, self.time = steps, scale
        k = DAY[unit] if unit == 'day' else 60
        t = [spent(s, key) for s in steps]
        if to:          # срок из цифры результата и сумма шагов расходятся на доли — ведём по цифре: она стоит в заголовке
            k *= to / (k * sum(max(t[i] or 0 for i in r) for r in rows(steps)))
        self.t = [None if x is None else x * k for x in t]
        self.bars, self.end = [None] * len(steps), []
        if not scale:   # время — не главное: шаги равными клетками
            n = len(steps)
            self.total, self.pills = 0, 0
            for i in range(n):
                self.bars[i] = dict(x=100 * i / n, w=100 / n, q=0, l=0, L=1, pill=False)
            return
        rs = rows(steps)
        T = [max([self.t[i] or 0 for i in r]) for r in rs]
        self.total = sum(T)
        long = [x for r, x in zip(rs, T) if any(self.t[i] is not None for i in r)]
        w, fix = [100 * x / self.total for x in long], set()
        while True:     # короткие — до видимой ширины, остальным — что осталось, в той же пропорции
            small = {i for i, x in enumerate(w) if x < PILL - 1e-9}
            if small <= fix:
                break
            fix |= small
            rest = sum(x for i, x in enumerate(long) if i not in fix)
            w = [PILL if i in fix else (100 - PILL * len(fix)) * x / rest for i, x in enumerate(long)]
        self.knots, x, m, q, j, shown = [(0.0, 0.0, 0)], 0.0, 0.0, 0, 0, 0.0
        for r, tt in zip(rs, T):
            on = [i for i in r if self.t[i] is not None]
            for i in r:     # капсула — в том порядке, в каком шаги идут в рассказе: до первого шага со временем или после
                if self.t[i] is None and (not on or i < on[0]):
                    self.bars[i] = dict(x=x, w=0, q=q, l=0, L=1, pill=True)
                    q += 1
            if on:
                for l, i in enumerate(on):
                    self.bars[i] = dict(x=x, w=w[j] * (self.t[i] / tt if tt else 1), q=q, l=l, L=len(on), pill=False)
                    self.bars[i]['w'] = max(self.bars[i]['w'], PILL)
                x, m, j = x + w[j], m + tt, j + 1
                self.knots.append((m, x, q))
            for i in r:
                if self.bars[i] is None:
                    self.bars[i] = dict(x=x, w=0, q=q, l=0, L=1, pill=True)
                    q += 1
        self.pills = q
        at = 0.0
        for r, tt in zip(rs, T):    # сколько прошло к концу шага: у одновременных часы назад не идут
            for i in r:
                shown = max(shown, at + (self.t[i] or 0))
                self.end.append(shown)
            at += tt

    def at(self, m):
        """Время → место на полосе: доля (в %) и сколько капсул уже левее."""
        for (m0, x0, _), (m1, x1, q) in zip(self.knots, self.knots[1:]):
            if m <= m1 + 1e-6:
                return x0 + (x1 - x0) * ((m - m0) / (m1 - m0) if m1 > m0 else 1), q
        return 100.0, self.pills


def ruler(lang, lane, unit):
    """Сетка времени: [(доля, капсул слева, подпись, вид)]. До десяти дней — дни по именам («День 1» — подпись внутри дня); дольше и короче —
    сколько прошло: «10 дней», «20 мин» — у своей черты, слева от неё."""
    T, D, m = TXT[lang], DAY[unit], lane.total
    out = [lane.at(0) + ('', '')]
    if m > (D if unit == 'day' else 3 * D) * 1.001 and m <= 10.5 * D:
        n = math.ceil(m / D - 1e-6)
        out = [lane.at(i * D) + ('%s %d' % (T['day'], i + 1), 'd') for i in range(n)]
    else:
        if m > 10 * D:
            st = next(s for s in (5, 10, 20, 50, 100, 200) if m / (s * D) <= 6.5) * D
            lab = lambda v: '%s %s' % (num(lang, v / D), word(lang, v / D, T['day_']))  # noqa: E731
        elif m < 2:
            st = next(s for s in (5, 10, 15, 20) if m * 60 / s <= 8.5) / 60
            lab = lambda v: '%d %s' % (round(v * 60), T['s'])  # noqa: E731
        elif m <= 120:
            st = next(s for s in (.5, 1, 2, 5, 10, 15, 20) if m / s <= 8.5)
            lab = lambda v: '%s %s' % (num(lang, v), T['m'])  # noqa: E731
        else:
            st = next(s for s in ((30, 60, 120, 240, 300, 600, 1200, 3000, 6000, 12000, 30000) if unit == 'work' else (30, 60, 120, 180, 240, 360, 720, 1440)) if m / s <= 8.5)
            lab = lambda v: '%s %s' % (num(lang, v / 60), T['h'])  # noqa: E731
        for i in range(1, int(m / st + 1e-6) + 1):
            out.append(lane.at(i * st) + (lab(i * st), 'e'))
    if out[-1][0] < 99.9:
        out.append(lane.at(m) + ('', ''))
    return out


# часы и дни «в месяц», «за сезон» — это объём, а не срок процесса: «120 ч простоя в месяц»
PER = {'ru': re.compile(r'\b(?:в|за) (?:месяц|год|недел[юи]|сезон|кампанию|сутки|день|смену|квартал)\b'),
       'en': re.compile(r'\b(?:per|a|an|each|every) (?:month|year|week|season|campaign|day|shift|quarter)\b|\b(?:monthly|annual|yearly|weekly|daily)\b', re.I)}


# показатель — работа людей, а не срок: «Часы на отчёт одному клиенту: 16 ч → 3 ч», «Время юриста на договор»
def labor(steps, key):
    """Те же шаги, но мера — часы людей в месяц вместо прошедшего времени (FR-SITE362). «Одновременно» здесь ни при чём: часы двух людей
    складываются. Без числа остаются шаги, которые в эти часы не входят: работа, которую процесс не меняет (ns), «если случай спорный»
    и чужая работа (off): «время мастера на рапорт» не считает диспетчера."""
    out = []
    for s in steps:
        s = dict(s, par=0)
        v = s.pop(key, None)
        out.append(dict(s, **{key: [v[1], v[1]]}) if v and not any(s.get(k) for k in ('alt', 'ns', 'off')) else s)
    return out


def worked(flow, was, now):
    """Цифра результата — часы работы на одну штуку, а в данных записано, сколько таких штук в месяц (per): (было, стало) в минутах, иначе
    None. Персона-финдиректор 29.12: «“ready in 3” hours, and the clock stops at 4.8» — заголовок говорил о работе, а часы — о том, сколько
    прошло (FR-SITE362)."""
    return tuple(minutes('ru', x, 'hour')[0] for x in (was, now)) if flow.get('per') else None


def each(flow):
    """Сколько минут людей уходит на одну штуку, «было» и «стало», — по часам в месяц и числу штук. Обязано сойтись с цифрой результата:
    читатель умножает её на объём и сверяет с часами под точками."""
    return [60 * sum(s[k][1] for s in labor(flow[part], k) if s.get(k)) / flow['per'] for part, k in (('ops', 'a'), ('tobe', 'b'))]


# срок самого процесса — такой обязан встретиться на часах; «время юриста на договор» — работа внутри него, часы идут дальше
SPAN = re.compile(r'^(?:Средн\w+ )?(?:срок|время (?:от|до|между|ответа|выдачи|реакции)|за сколько|задержка|ожидание)\b', re.I)


def plan(flow, name, was, now, lang='ru'):
    """Что показывать: scale — шаги в масштабе времени или равными клетками; same — (было, стало) в минутах, если срок процесса и есть цифра
    результата; work — цифра результата — часы работы, тогда и полоса, и счётчик ведут часы людей (worked). Равными — когда срок не сократился, времени у шагов почти нет или срок из цифры результата не сходится с шагами: там
    сравнивать полосы по длине было бы неправдой. Решает русская строка кейса — у английской страницы вид тот же."""
    u, w = flow['unit'], worked(flow, was, now)
    if w:
        return {'scale': True, 'same': w, 'work': True}
    A, B = Lane(flow['ops'], 'a', u, True), Lane(flow['tobe'], 'b', u, True)
    ok = sum(1 for t in A.t if t) >= 3 and sum(1 for t in B.t if t) >= 2 and B.total <= .85 * A.total
    a, b = (None, None) if PER[lang].search(name) else (minutes(lang, was, u), minutes(lang, now, u))
    if not (ok and a and b):
        return {'scale': ok, 'same': None}
    near = lambda t, xs: min(xs, key=lambda x: abs(x - t))  # noqa: E731
    x, y = near(A.total, a), near(B.total, b)
    if abs(A.total - x) <= .25 * x and abs(B.total - y) <= .25 * y:
        return {'scale': True, 'same': (x, y)}
    # срок из цифры — часть процесса («первый ответ», «работа юриста»): она не может быть длиннее самого процесса
    on = lambda xs, lane, tol: any(abs(v - t) <= tol * v for v in xs for t in lane.end)  # noqa: E731
    ok = min(a) <= 1.1 * A.total and min(b) <= 1.1 * B.total
    return {'scale': ok and (not SPAN.search(name) or on(a, A, .2) and on(b, B, .35)), 'same': None}


# ── часы людей и стоимость труда в месяц ─────────────────────────────────────────────────────────────────────────────────
def hours(lang, h):
    """Часы для глаз: «102», «35,5», «1 305»; “1,305”. Половинка видна, остальные доли — нет; меньше часа — с десятыми."""
    a = math.floor(h)
    return num(lang, math.floor(h * 10 + .5) / 10 if 0 < h < 1 else a + .5 if abs(h - a - .5) < .15 else math.floor(h + .5))


# крупное число у шага — сколько прошло с начала процесса, а не сколько занял шаг: без «с начала» «Перенести приём — 20,2 часа» читали как
# длительность шага и как ошибку в расчётах (персоны 29.12, FR-SITE360)
SINCE = {'ru': '%s с\u00a0начала', 'en': '%s\u00a0in'}
EFFORT = {'ru': '%s работы людей с\u00a0начала', 'en': '%s of\u00a0human work so\u00a0far'}    # то же, но счётчик ведёт часы людей (FR-SITE362)
WORK = {'ru': '%s работы людей в месяц', 'en': '%s of\u00a0human work a month'}


def work(lang, h):
    """Счётчик кейса с равными клетками: сколько часов людей в месяц ушло к этому шагу (FR-SITE355)."""
    n = hours(lang, h)
    v = value(n)
    return {'n': n, 'w': WORK[lang] % word(lang, v, TXT[lang]['hour']), 'v': v, 'u': 1, 'h': 1}


def money(lang, v):
    """Деньги целиком: «$62 125», “$62,125”."""
    return '$' + num(lang, math.floor(v + .5))


# ── точки: часы людей ────────────────────────────────────────────────────────────────────────────────────────────────────
def dots(old, now):
    """Сколько часов в одной точке, сколько точек было и осталось, сколько их в ряду (поле — примерно 2,5 : 1)."""
    k = next(k for k in (1, 10, 100, 1000) if old / k <= 1200)
    n, left = math.ceil(old / k - 1e-9), max(1, math.ceil(now / k - 1e-9))
    cols = n if n <= 6 else 35 if n == 490 else max(5, round(math.sqrt(n * 2.5)))
    return {'k': k, 'n': n, 'left': min(left, n), 'cols': cols, 'rows': math.ceil(n / cols)}


# ── вывод: «Жалобы — оператору» и “Complaints stay with the operator” ───────────────────────────────────────────────────────
EN_PRE = re.compile(r' (?:of|for|with|on|in|to|from|by|at|about|over|under|after|before|per|without|between|against|behind|until|beyond|than|when|if|as) ')
EN_SG = set('access analysis analytics class diagnosis fitness mass news status process progress business'.split())
EN_PL = set('hesitant undecided people staff children'.split())
EN_NOUN = set('pricing booking shipping billing training closing meeting landing staffing marketing engineering parking mailing cleaning '
              'grooming testing landing hiring scoring listing milking hauling pre-filing'.split())


def many(a):
    """“Reminders and replies” go, “Treatment plan” goes, “Finding cover” goes."""
    h = EN_PRE.split(a)[0]
    if re.search(r' and |, | & ', h):
        return True
    w, one = h.lower().split(), re.match(r'(?:What|Whether|How|When|Who|Which|Where|If)\b', a)
    if one or ' or ' in h or (w[0].endswith('ing') and w[0] not in EN_NOUN):
        return False
    return w[-1] in EN_PL or (w[-1].endswith('s') and w[-1] not in EN_SG)


def ending(lang, k, a, b):
    """Строка вывода: (начало, кому). По-русски — «Напоминания — агенту», тире ставит страница; по-английски такое тире — калька, там глагол:
    “Reminders go to the agent”, “The treatment plan stays with the doctor”."""
    if lang == 'ru' or not b.startswith('to '):
        return a, b
    return a + ((' go' if many(a) else ' goes') if k == 0 else (' stay' if many(a) else ' stays')), b if k == 0 else 'with' + b[2:]


# ── «Агент качества событий: Агент качества событий сверяет…» → «Сверяет…» ─────────────────────────────────────────────────
RU_V = re.compile(r'(?:[лт]|ла|ло|ли|лся|лась|лось|лись|ет|ёт|ит|ют|ут|ат|ят|ется|ётся|ится|ются|утся|атся|ятся)$')
RU_OK = set('вручную сам сама сами не ещё сразу каждый каждую каждое раз теперь уже просто заново только тоже по-прежнему ежедневно лишь снова '
            'всё все один одна дважды обычно иногда редко часто наугад заранее автоматически выборочно вечером утром днём ночью отдельно вёз '
            'круглосуточно вежливо коротко лично бережно вечерами чаще параллельно несколько почти прямо'.split())
RU_PRE = set('по в во за с со из до после к у на при для через без перед от каждые каждой неделю тем'.split())
RU_NO = set('ответ отчёт чат сайт лист счёт акт аудит кредит лимит клиент пациент объект проект продукт документ момент эксперт агент аккаунт '
            'консультант ассистент кабинет билет бюджет пакет совет сюжет предмет макет комитет факультет или отдел отдела специалист'.split())
EN_OK = set('still now also then only just always manually personally never no usually already simply sometimes rarely often '
            'wrote kept sent made took went spent saw found did gave got read set put built held led met paid ran sat sold told thought chose drew '
            'knew left lost brought bought caught taught dealt drove flew forgot heard hid hit let rang rode showed spoke stood stuck '
            'swept threw understood woke won wore cut drives came dug split shot reread rewrote broke said hung laid felt first'.split())
EN_NO = set('is was has errors items teams'.split())


def acts(lang, w, whole=True):
    """Слово после имени — действие («проверял», «вручную», checks)? Тогда имя перед ним можно убрать."""
    w = w.rstrip(',:')
    if lang == 'ru':
        return bool(w in RU_OK or (whole and w in RU_PRE) or (RU_V.search(w) and w not in RU_NO))
    return bool(w not in EN_NO and (w in EN_OK or re.search(r'(?:[^s]s|ed|ly)$', w)))


SUB = {'ru': re.compile(r'^(?:Если|Когда|Как только|Пока|После того как|Перед тем как|Прежде чем|Чтобы)\b[^,:;—.]*, $'),
       'en': re.compile(r'^(?:If|When|As soon as|Once|While|After|Before|Until|In|On|At|From|Through|By|For|Over|During|Within|With|Based|Following|'
                        r'The day|A day|A week|A month|One|Two|Three|Four|Five|Six|Seven|Ten|\d+|Every|Each|To)\b[^,:;—.]*, $')}
JOIN = set('и а но что чтобы как когда пока если где который которую которые то либо или and but that if when while where which so as or'.split())


def drop_who(lang, who, text, ai=False):
    """Имя исполнителя уже стоит строкой выше: в тексте шага оно лишнее. Убираем, только если дальше идёт действие: «Аналитик вручную
    проверял…» → «Вручную проверял…», но «Менеджер и юрист…», «Агент, который…», «Отдел продаж…» остаются как есть. У ИИ-агента — ещё имя
    в середине: «Каждую неделю агент сверки сверяет…» → «Каждую неделю сверяет…», “Every week it checks…”. Местоимение в начале не
    трогаем: в вычитанных текстах «она», “they” — это заявка или отзывы, а не исполнитель (“They came by messenger” становилось
    “Came by messenger” — будто пришёл менеджер), FR-SITE354. Одного слова из имени мало, нужно главное («агент», “agent”): у Schedule agent
    из “The schedule needs a second look” выходило “Needs a second look”, FR-SITE357."""
    ws = text.split(' ')
    i = 1 if lang == 'en' and ws[0] in ('The', 'A', 'An') else 0
    if ai and (ws[:2] in (['Тот', 'же'], ['Этот', 'же']) or ws[:2] == ['The', 'same']):
        i = 2
    own = re.findall(r"[\w'’/-]+", who.lower())
    mine = lambda w: w in own or (lang == 'en' and own and w == own[-1] + 's')  # noqa: E731  who — analyst, в тексте — analysts
    j = i
    while j < len(ws) and mine(ws[j].lower()):
        j += 1
    head = {own[-1], own[-1] + 's'} if lang == 'en' and own else set(own[:2] if own and re.search(r'(?:[ыио]й|[ая]я)$', own[0]) else own[:1])
    if i < j < len(ws) and head & {w.lower() for w in ws[i:j]} and acts(lang, ws[j], j - i == len(own)):
        return ws[j][0].upper() + ws[j][1:] + ''.join(' ' + w for w in ws[j + 1:])
    if ai:
        # имя агента в середине: перед ним — «когда» или «что» без своего глагола либо «Если клиент молчит,»
        one = r'(?:%s)' % '|'.join(re.escape(x) for x in own)
        m = re.search(r' ((?:тот же |этот же )?агент(?: %s)*) (?=(\S+))' % one if lang == 'ru' else r' (the (?:same )?(?:%s )*agent) (?=(\S+))' % one, text)
        if m and acts(lang, m.group(2), len(m.group(1).split()) >= len(own)):
            pre = text[:m.start() + 1]
            if (SUB[lang].match(pre) or (not re.search(r'[,:;—.]', pre) and len(pre.split()) <= 8)) and pre.split()[-1].lower() not in JOIN:
                return pre + ('it ' if lang == 'en' else '') + text[m.end():]
    return text

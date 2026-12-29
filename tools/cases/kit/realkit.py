#!/usr/bin/env python3
"""Кейсы: реалистично, без местного, инструменты — общими словами (FR-SITE357, BRIEF-real.md). Владелец 29.12: «проверь что все кейсы реалистично
там все и ничего про русское, обобщены инструменты».
  python3 tools/cases/kit/realkit.py show <подсегмент|кейс> …  — кейс целиком по-русски, с расчётом (минуты людей на штуку, сколько людям осталось) и находками
  python3 tools/cases/kit/realkit.py scan [подсегмент …]       — только находки; без аргументов — весь каталог; число с причиной в real-ok.json — не находка
Правки — теми же инструментами: тексты и числа — langkit.py apply (новое число — «!» у адреса), время, часы и порядок шагов — timekit.py apply.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..', '..')), os.path.abspath(os.path.join(HERE, '..', 'story'))]
import build_case_flows as BF  # noqa: E402
import build_cases as B  # noqa: E402
import neukit as NE  # noqa: E402
import story as SY  # noqa: E402

HOUR = (12, 160)        # час работы, $: от кассира до инвестиционного комитета (FR-SITE358)
LEFT = (.08, .60)       # людям после ИИ: меньше 8 % часов — чудо, больше 60 % — ИИ ничего не изменил
PER = {'месяц': 1, 'день': 22, 'сутки': 30, 'неделю': 4.3, 'год': 1 / 12, 'квартал': 1 / 3, 'смену': 26, 'сезон': 1 / 4}
VOL = re.compile(r'(\d[\d\s\u00a0]*(?:,\d+)?)\s*(тыс\.?|млн)?\s+([а-яё][а-яё-]*).*?\b(?:в|за)\s+(месяц|день|сутки|неделю|год|квартал|смену|сезон)\b')
STAFF = re.compile(r'(\d[\d\s\u00a0]*(?:,\d+)?)\s*(тыс\.)?\s*(?:сотрудник|человек)')
# «6 юристов», «2 патентных поверенных и 3 помощника»: в маленькой фирме людей считают по ролям
CREW = re.compile(r'(?<![\d–-])(\d{1,2}(?:[–-]\d{1,2})?)\s+(?:[а-яё-]+(?:ых|их|ый|ий)\s+)?(?:бухгалтер|юрист|адвокат|консультант|аналитик|инженер|дизайнер|декларант|поверенн|помощник|оценщик|аудитор|'
                  r'риелтор|эксперт|специалист|исследовател|писател|редактор|менеджер|мастер|администратор|продав[ец]|врач|тренер|педагог|преподавател|монтажник|техник|механик|курьер|водител|повар|'
                  r'бариста|флорист|программист|разработчик|рекрутер|диспетчер|проектировщик|сметчик|переводчик|фотограф|монтаж[её]р|автор|сотрудник)')


LABOR = re.compile(r'(?:Затраты|Расходы) на (?:разбор|поддержку|контакт-центр)')
# число, которое похоже на ошибку, но верно: {кейс: почему}. Причину, которая больше не нужна, ловит тест
OK = os.path.join(HERE, 'real-ok.json')


def reasons():
    return json.load(open(OK, encoding='utf-8'))


def num(a, k):
    return float(re.sub(r'[\s\u00a0]', '', a).replace(',', '.')) * {'тыс': 1e3, 'млн': 1e6}.get((k or '').rstrip('.'), 1)


def mins(x):
    return '%d с' % round(x * 60) if x < 1 else '%d мин' % round(x) if x < 90 else '%s ч' % str(round(x / 60, 1)).rstrip('0').rstrip('.').replace('.', ',')


def numbers(c, f):
    """(строка расчёта, находки): объём × минуты = часы людей; сколько им осталось; сколько это стоит; показатель — в пределах жизни."""
    (h0, m0), (h1, m1) = BF.totals(f)
    m0, m1 = m0 / BF.RATE_RUB, m1 / BF.RATE_RUB
    line, bad = 'людей %s → %s ч в месяц (осталось %d%%), труд %s → %s' % (
        SY.hours('ru', h0), SY.hours('ru', h1), round(100 * h1 / h0), SY.money('ru', m0), SY.money('ru', m1)), []
    m = VOL.search(c[5])
    if m:
        n = num(m.group(1), m.group(2)) * PER[m.group(4)]
        line += '; на штуку (%s, ≈%d в месяц) — %s → %s' % (m.group(3), n, mins(h0 * 60 / n), mins(h1 * 60 / n))
        if h0 * 60 / n < .5:
            bad.append('людей меньше полминуты на штуку: объём и часы расходятся?')
    if not LEFT[0] <= h1 / h0 <= LEFT[1]:
        bad.append('людям осталось %d%% часов' % round(100 * h1 / h0))
    m, crew = STAFF.search(c[4]), sum(float(re.split('[–-]', x)[-1]) for x in CREW.findall(c[4]))
    if m and h0 > .45 * 160 * num(m.group(1), m.group(2)):
        bad.append('на один процесс уходило %d%% времени всей компании' % round(h0 / (1.6 * num(m.group(1), m.group(2)))))
    elif not m and crew and re.match(r's?m\d', c[0]) and h0 > .6 * 160 * crew:
        bad.append('на один процесс уходило %d%% времени всех, кто назван (%d чел.)' % (round(h0 / (1.6 * crew)), crew))
    elif not m and not crew and c[0][0] == 's' and c[0][1] != 'm' and h0 > 110:
        bad.append('один человек тратил на это %d ч из 160' % round(h0))
    for s in f['tobe']:
        if s['x'] == 'human' and s.get('b') and not s['b'][1] and not s.get('alt') and s['w'][0] not in ('Клиент', 'Пациент', 'Покупатель', 'Гость'):
            bad.append('«%s» — человек, а часов 0' % s['n'][0])
    for w, r in sorted({(s['w'][0], s['r'] / BF.RATE_RUB) for s in f['ops'] + f['tobe'] if s['x'] == 'human' and s.get('r')}):
        if not HOUR[0] <= r <= HOUR[1]:
            bad.append('час «%s» — $%g' % (w, r))
    # показатель — сам труд («Затраты на поддержку продавцов в год»): меньше, чем стоят часы людей по шагам, он быть не может (FR-SITE358)
    if LABOR.match(c[11]) and '$' in c[12]:
        for t, m in ((c[12], m0), (c[13], m1)):
            a = re.search(r'\$([\d\s\u00a0]+(?:,\d+)?)\s*(тыс|млн)?', t)
            if num(a.group(1), a.group(2)) < m * (12 if c[11].endswith('в год') else 1):
                bad.append('показатель «%s» меньше самого труда: %s в месяц' % (t, SY.money('ru', m)))
    g, v = B.metric_gain(c[12], c[13], c[14]), c[13].replace('\u00a0', ' ')
    if re.match(r'0(?:%|$| )', v) or re.match(r'100 ?%', v):
        bad.append('показатель «%s» — так не бывает' % v)
    if '%' in v and c[14] == '↓' and g and g > 6.5:
        bad.append('доля упала в %.1f раза' % g)
    if '%' in v and c[14] == '↑' and g and g > 2.4:
        bad.append('доля выросла в %.1f раза' % g)
    return line, bad


def found(s, e, f, nu):
    """Местное, сокращения, названия: {(язык, что → чем): [адреса]} и английские строки, где они стоят."""
    out, en = {}, {}
    for addr, ru, en_ in NE.slots(s, e, f, nu):
        for lang, t in (('ru', ru), ('en', en_)):
            for h in NE.hits(t, lang):
                out.setdefault((lang, h), []).append(addr)
                if lang == 'en':
                    en[addr] = t
    return out, en


def show(cid, s, e, f, nu, c):
    line, bad = numbers(c, f)
    out, en = found(s, e, f, nu)
    print('\n═══ %s | %s\nКто: %s | Объём: %s\nПоказатель: %s: %s → %s\nРасчёт: %s' % (cid, f['title'][0], c[4], c[5], c[11], c[12], c[13], line))
    print('Вопрос: %s\nХук: %s\nas_is: %s\nto_be: %s\nhuman: %s\nagents: %s\nsystems: %s' % (c[3], c[15], c[6], c[7], c[8], ' · '.join(c[9]), c[10]))
    P = SY.plan(f, *c[11:14])
    for part, k, L in (('ops', 'a', 'O'), ('tobe', 'b', 'T')):
        w = P.get('work')   # цифра результата — часы работы: крупно у шага — часы людей на одну штуку (FR-SITE362)
        lane = SY.Lane(SY.labor(f[part], k), k, 'work', True, P['same'][k == 'b']) if w else SY.Lane(f[part], k, f['unit'], P['scale'])
        big = iter(SY.run('ru', [t for x, t in zip(f[part], lane.end) if not x.get('alt')], 'work' if w else f['unit'], lane.total) if P['scale'] else ())
        for i, x in enumerate(f[part]):
            q = next(big) if P['scale'] and not x.get('alt') else None
            own = SY.clock('ru', x[k][0] * (SY.DAY['day'] if f['unit'] == 'day' else 60), f['unit'], 0) if x.get(k) else None
            at = '«%s»' % x['alt'][0] if x.get('alt') else '%s %s %s, %s ч' % ('людей' if w else 'прошло', q['n'], q['w'], x[k][1]) if q and x.get(k) and not x.get('off') else '%s %s, %s ч' % (own['n'], own['w'], x[k][1]) if own else 'без времени'
            print(' %s%d [%s%s] %s — %s: %s' % (L, i, at, ', одновременно' if x.get('par') else '', x['w'][0], x['n'][0], x['t'][0]))
    print('end: %s%s' % (f['end'][0], '\nnu (T%d): %s' % (nu['tobe'], nu['ru']) if nu else ''))
    for b in bad:
        print('⚑ число: %s%s' % (b, ' — объяснено: ' + reasons()[cid] if cid in reasons() else ''))
    for (lang, h), at in out.items():
        print('⚑ %s: %s  (%s)' % (lang, h, ', '.join(at)))
    for a, t in en.items():
        print('   en %s: %s' % (a, t))


def main(argv):
    if not argv or argv[0] not in ('show', 'scan') or argv[0] == 'show' and len(argv) < 2:
        raise SystemExit(__doc__)
    subs, funcs, data, en = NE.load()
    idx, flows, n, k, ok, told = NE.fresh_index(subs, funcs, data, en), BF.load_flows(), 0, 0, reasons(), 0
    for a in argv[1:] or sorted(data):
        sub = a.split('-')[0]
        ei, N = {x['id']: x for x in en[sub]['items']}, NE.jread('nuance', sub, {})
        for s in data[sub]:
            cid = s['id']
            if a not in (sub, cid):
                continue
            if argv[0] == 'show':
                show(cid, s, ei[cid], flows[cid], N.get(cid), idx['ru'][cid])
                continue
            bad, (out, _) = numbers(idx['ru'][cid], flows[cid])[1], found(s, ei[cid], flows[cid], N.get(cid))
            if cid in ok:
                bad, told = [], told + len(bad)
            n, k = n + len(bad), k + sum(map(len, out.values()))
            for x in bad + ['%s: %s (%s)' % (l, h, ', '.join(at)) for (l, h), at in out.items()]:
                print(cid, x)
    if argv[0] == 'scan':
        print('чисел под вопросом: %d (объяснено в real-ok.json: %d), местного и сокращений: %d' % (n, told, k))


if __name__ == '__main__':
    main(sys.argv[1:])

#!/usr/bin/env python3
"""Помощник правки цифр кейсов andre.technology (FR-SITE294).
  python3 numkit.py init <подсегмент>   — рабочая папка work/<подсегмент>/: flow.json (копия схем) и num.json ({} — правки сценария)
  python3 numkit.py show <подсегмент>   — 10 кейсов: русский сценарий, английские строки, схема по шагам, итоги и кратность
  python3 numkit.py lint <подсегмент>   — проверка work/<подсегмент>/: структура, схема (правила сборки), цифры (кратность, заголовок)
  python3 numkit.py merge <подсегмент>  — (только для ведущего) переложить рабочие файлы в репозиторий
"""
import json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
# сценарии — andre-ai-cases рядом с репозиторием (как у tools/build_cases.py); другое место — CASES_SRC=<…>/facts
SRC = os.environ.get('CASES_SRC') or os.path.join(os.path.dirname(ROOT), 'andre-ai-cases', 'facts')
# рабочие папки агентов — не в репозитории: NUMKIT_WORK=<папка>, по умолчанию tools/cases/kit/work (в .gitignore)
WORK = os.environ.get('NUMKIT_WORK') or os.path.join(HERE, 'work')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_case_flows as BF  # noqa: E402
import build_cases as BC  # noqa: E402

KEYS = list(BC.NUM_KEYS)
POS = {'title': 2, 'question': 3, 'volume': 5, 'as_is': 6, 'to_be': 7, 'human': 8, 'kpi': 11, 'before': 12, 'after': 13, 'hook': 15}
CYR = re.compile('[А-Яа-яЁё]')


def wdir(sub):
    return os.path.join(WORK, sub)


def scen(sub):
    """Сценарии подсегмента с уже принятыми правками (tools/cases/num)."""
    data = {sub: json.load(open(os.path.join(SRC, 'scenarios', sub + '.json'), encoding='utf-8'))}
    BC.apply_num(data)
    return data[sub]


def en_items(sub):
    return {x['id']: x for x in json.load(open(os.path.join(ROOT, 'tools', 'cases', 'en', sub + '.json'), encoding='utf-8'))['items']}


def num(x):
    m = re.search(r'\d[\d\s  ]*(?:[.,]\d+)?', x)
    if not m:
        return None
    try:
        return float(re.sub(r'[\s  ]', '', m.group(0)).replace(',', '.'))
    except ValueError:
        return None


UNITS = [  # множитель к базовой единице: сроки — в минутах, деньги — в рублях
    (r'(?:мин|min)', 1), (r'(?:раб\.?\s*дн|рабоч\w*\s+дн|business\s+days?|working\s+days?)', 8 * 60), (r'(?:ч\b|час|h\b|hours?)', 60),
    (r'(?:дн|день|сут|days?\b|d\b)', 24 * 60), (r'(?:нед|weeks?)', 7 * 24 * 60), (r'(?:мес|months?)', 30 * 24 * 60),
    (r'(?:млрд|bn\b|billion)', 1e9), (r'(?:млн|mln|\bm\b|million)', 1e6), (r'(?:тыс|k\b|thousand)', 1e3), (r'(?:сек|sec|\bs\b)', 1 / 60)]


def qty(x):
    v = num(x)
    if v is None:
        return None
    rest = x[re.search(r'\d', x).start():]
    for rx, k in UNITS:
        if re.search(rx, rest, re.I):
            return v * k
    return v


def gain(before, after, better):
    b, a = qty(before), qty(after)
    if not b or not a:
        return None
    return b / a if better == '↓' else a / b


def init(sub):
    d = wdir(sub)
    os.makedirs(d, exist_ok=True)
    fp = os.path.join(d, 'flow.json')
    if not os.path.exists(fp):
        shutil.copy(os.path.join(ROOT, 'tools', 'cases', 'flow', sub + '.json'), fp)
    np_ = os.path.join(d, 'num.json')
    if not os.path.exists(np_):
        open(np_, 'w', encoding='utf-8').write('{}\n')
    print('рабочие файлы:', fp, np_)


def show(sub):
    flows = json.load(open(os.path.join(wdir(sub), 'flow.json'), encoding='utf-8')) if os.path.exists(os.path.join(wdir(sub), 'flow.json')) \
        else json.load(open(os.path.join(ROOT, 'tools', 'cases', 'flow', sub + '.json'), encoding='utf-8'))
    en = en_items(sub)
    for s in scen(sub):
        cid, e, f = s['id'], en[s['id']], flows[s['id']]
        print('=' * 110)
        print('ID %s   компания: %s   |   %s' % (cid, s['company'], e['company']))
        print('  process  ', s['process'])
        for k in KEYS:
            print('  %-8s RU %s' % (k, s[k]))
            print('  %-8s EN %s' % ('', e[k]))
        print('  better   ', s['better'], '  agents RU', json.dumps(s['agents'], ensure_ascii=False), ' EN', json.dumps(e['agents'], ensure_ascii=False))
        print('  systems  ', s['systems'])
        g = gain(s['before'], s['after'], s['better'])
        (h0, m0), (h1, m1) = BF.totals(f)
        print('  ИТОГИ СЕЙЧАС: метрика ×%s | часы людей в месяц %g → %g (×%.1f) | труд ₽%s → ₽%s' %
              ('%.2f' % g if g else '?', h0, h1, h0 / h1 if h1 else 99, format(round(m0), ','), format(round(m1), ',')))
        print('  FLOW unit=%s title=%s kc=%s' % (f['unit'], json.dumps(f['title'], ensure_ascii=False), json.dumps(f['kc'], ensure_ascii=False)))
        for L, key in (('ops', 'a'), ('tobe', 'b')):
            for j, st in enumerate(f[L]):
                extra = ''.join(' %s=%s' % (k, json.dumps(st[k], ensure_ascii=False)) for k in ('from', 'loop', 'alt', 'par', 'ns') if k in st)
                print('   %s[%d] s%d %-5s r=%-5s %s=%-14s %s | %s%s' % (L, j, st['s'], st['x'], st.get('r'), key, json.dumps(st.get(key)),
                                                               st['n'][0], st['w'][0], extra))
                print('        t RU: %s' % st['t'][0])
                print('        t EN: %s' % st['t'][1])
        print('  end', json.dumps(f['end'], ensure_ascii=False))


def patched_index(sub, numfix):
    idx = BF.load_index()
    for cid, fx in numfix.items():
        for li, lang in ((0, 'ru'), (1, 'en')):
            row = list(idx[lang][cid])
            for k, v in fx[lang].items():
                row[POS[k]] = v
            idx[lang][cid] = row
    return idx


TITLE_X = re.compile(r'в\s+(\d+(?:[.,]\d+)?)\s+раз')
TITLE_X_EN = re.compile(r'(\d+(?:\.\d+)?)\s*(?:x\b|×|times)', re.I)


def lint(sub):
    d = wdir(sub)
    bad, warn = [], []
    try:
        numfix = json.load(open(os.path.join(d, 'num.json'), encoding='utf-8'))
        flows = json.load(open(os.path.join(d, 'flow.json'), encoding='utf-8'))
    except Exception as ex:  # noqa: BLE001
        print('✗ JSON не читается: %r' % ex)
        return False
    sc = {s['id']: s for s in scen(sub)}
    for cid, fx in numfix.items():
        if cid not in sc:
            bad.append('num.json: нет кейса %s в подсегменте' % cid)
            continue
        if set(fx) != {'ru', 'en'}:
            bad.append('num.json %s: ключи — ровно "ru" и "en"' % cid)
            continue
        if set(fx['ru']) != set(fx['en']):
            bad.append('num.json %s: у ru и en разные поля: %s / %s' % (cid, sorted(fx['ru']), sorted(fx['en'])))
        for li in ('ru', 'en'):
            for k, v in fx[li].items():
                if k not in KEYS:
                    bad.append('num.json %s.%s: поле %s нельзя (можно %s)' % (cid, li, k, ', '.join(KEYS)))
                elif not isinstance(v, str) or not v.strip():
                    bad.append('num.json %s.%s.%s: пустой текст' % (cid, li, k))
                elif li == 'en' and CYR.search(v):
                    bad.append('num.json %s.en.%s: кириллица в английском' % (cid, k))
                elif li == 'ru' and k not in ('before', 'after') and not CYR.search(v):
                    bad.append('num.json %s.ru.%s: русский текст без кириллицы?' % (cid, k))
                elif li == 'ru' and v == sc[cid][k]:
                    warn.append('num.json %s.ru.%s: совпадает с текущим — уберите поле' % (cid, k))
    if bad:
        print('\n'.join('✗ ' + b for b in bad))
        return False
    idx = patched_index(sub, numfix)
    # схема: правила сборки и вёрстки — как у flowkit lint, по индексу с правками
    import flowkit as FK
    FK.idx = idx
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        FK.lint(sub, path=os.path.join(d, 'flow.json'), want=list(sc))
    for line in buf.getvalue().splitlines():
        if line.startswith('✗') and 'сценарий поменялся' not in line:
            bad.append('схема: ' + line[2:])
    # цифры
    for cid, f in flows.items():
        ru, en = idx['ru'][cid], idx['en'][cid]
        g = gain(ru[12], ru[13], ru[14])
        (h0, m0), (h1, m1) = BF.totals(f)
        hr = h0 / h1 if h1 else 99
        if g is None:
            bad.append('%s: метрика «%s → %s» — нет числа' % (cid, ru[12], ru[13]))
        elif ru[14] == '↓' and g < 2.5:
            bad.append('%s: метрика %s → %s — всего ×%.1f; нужно сильнее (обычно ×4…×10, по срокам ответа — больше), но правдоподобно' % (cid, ru[12], ru[13], g))
        elif ru[14] == '↑' and g < 1.3:
            bad.append('%s: метрика %s → %s — всего +%d%%; нужно сильнее (обычно +50…120%% относительно), но правдоподобно' % (cid, ru[12], ru[13], round((g - 1) * 100)))
        elif (ru[14] == '↓' and g < 4) or (ru[14] == '↑' and g < 1.5):
            warn.append('%s: метрика %s → %s (×%.2f) — можно ярче?' % (cid, ru[12], ru[13], g))
        if hr < 2:
            bad.append('%s: часы людей %g → %g — всего ×%.1f; агенты должны забирать больше (обычно ×3…×8)' % (cid, h0, h1, hr))
        elif hr < 3:
            warn.append('%s: часы людей %g → %g (×%.1f) — можно ярче?' % (cid, h0, h1, hr))
        # длины — как в SCENARIO-GUIDE andre-ai-cases (обложка и карточки рассчитаны на них)
        for li, row, lim in ((0, ru, (72, 150, 125)), (1, en, (82, 185, 145))):
            for col, nm, mx in ((2, 'title', lim[0]), (15, 'hook', lim[1]), (3, 'question', lim[2])):
                if len(row[col]) > mx:
                    bad.append('%s: %s[%s] — %d знаков, можно ≤ %d: «%s»' % (cid, nm, 'ru en'.split()[li], len(row[col]), mx, row[col]))
        # заголовок: «в N раз» — не больше кратности метрики
        for li, row, rx in ((0, ru, TITLE_X), (1, en, TITLE_X_EN)):
            m = rx.search(row[2])
            if m and g:
                n = float(m.group(1).replace(',', '.'))
                if n > g * 1.08 or n < g * 0.6:
                    bad.append('%s: заголовок[%s] «%s» — «%s» не сходится с метрикой %s → %s (×%.2f)' % (cid, 'ru en'.split()[li], row[2], m.group(0), row[12], row[13], g))
        print('  %s  метрика %s → %s (×%s) | люди %g → %g ч (×%.1f) | труд ₽%s → ₽%s | «%s»' % (
            cid, ru[12], ru[13], '%.2f' % g if g else '?', h0, h1, hr, format(round(m0), ','), format(round(m1), ','), ru[2]))
    if warn:
        print('\n'.join('· ' + w for w in warn))
    print('\n'.join('✗ ' + b for b in bad) if bad else 'OK %s — %d кейсов, правок сценария: %d' % (sub, len(flows), len(numfix)))
    return not bad


def merge(sub):
    d = wdir(sub)
    numfix = json.load(open(os.path.join(d, 'num.json'), encoding='utf-8'))
    shutil.copy(os.path.join(d, 'flow.json'), os.path.join(ROOT, 'tools', 'cases', 'flow', sub + '.json'))
    nd = os.path.join(ROOT, 'tools', 'cases', 'num')
    os.makedirs(nd, exist_ok=True)
    np_ = os.path.join(nd, sub + '.json')
    cur = json.load(open(np_, encoding='utf-8')) if os.path.exists(np_) else {}
    for cid, fx in numfix.items():
        cur.setdefault(cid, {}).update(fx['ru'])
    order = [s['id'] for s in json.load(open(os.path.join(SRC, 'scenarios', sub + '.json'), encoding='utf-8'))]
    cur = {cid: cur[cid] for cid in order if cid in cur}
    open(np_, 'w', encoding='utf-8').write(json.dumps(cur, ensure_ascii=False, indent=2) + '\n')
    ep = os.path.join(ROOT, 'tools', 'cases', 'en', sub + '.json')
    t = json.load(open(ep, encoding='utf-8'))
    for x in t['items']:
        if x['id'] in numfix:
            x.update(numfix[x['id']]['en'])
    BC.write_en(ep, t)
    print('merged', sub, len(numfix))


if __name__ == '__main__':
    cmd, sub = sys.argv[1], sys.argv[2]
    {'init': init, 'show': show, 'merge': merge}.get(cmd, lambda s: sys.exit(0 if lint(s) else 1))(sub)

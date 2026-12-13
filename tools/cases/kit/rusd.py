#!/usr/bin/env python3
"""Суммы в русских текстах кейсов — тоже в долларах (FR-SITE304; владелец 13.12: «я нацелен на доллары даже на русском языке»).
Курс и округление — как у английского (usd.py: USD_RUB из tools/build_case_flows.py, две значащие цифры), поэтому суммы
русского и английского текста совпадают. Формат по-русски: $45, $1 800, $13 тыс., $1,9 млн, $1,3 млрд.
  python3 rusd.py           — показать замены, строки, где рубли остались, и поля, где суммы не сходятся с английским
  python3 rusd.py --write   — записать: поля сценария — в tools/cases/num, схемы (русская половина строк) — в flow, нюансы — в nuance
Прогнать ещё раз безопасно — долларов он не трогает.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LAYER = os.path.join(ROOT, 'tools', 'cases')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
sys.path.insert(0, HERE)
import build_cases as B  # noqa: E402
from build_case_flows import USD_RUB  # noqa: E402
import usd as U  # noqa: E402

SP = '[   ]'
NB = ' '
NUM = r'\d{1,3}(?:%s\d{3})+(?:,\d+)?|\d+(?:,\d+)?' % SP
UNIT = r'тыс\.?|тысяч[аи]?|млн|миллион(?:ов|а)?|млрд|миллиард(?:ов|а)?'
CUR = r'₽|руб(?:л(?:ей|я|ь|ях|ям|ями))?\.?(?![а-яё])'
MUL = {'т': 1e3, 'м': 1e6, 'мл': 1e6}


def mul(u):
    if not u:
        return 1
    u = u.lower()
    return 1e9 if u.startswith(('млрд', 'миллиард')) else 1e6 if u.startswith(('млн', 'миллион')) else 1e3


def val(x):
    return float(re.sub(SP, '', x).replace(',', '.'))


def ru_amount(usd, scale=None):
    v = U.sig2(usd)
    scale = scale or ('B' if v >= 1e9 else 'M' if v >= 1e6 else 'k' if v >= 1e4 else '')
    sh = lambda x: U.short(x).replace('.', ',')  # noqa: E731
    if scale == 'B':
        return sh(v / 1e9), NB + 'млрд'
    if scale == 'M':
        return sh(v / 1e6), NB + 'млн'
    if scale == 'k':
        return sh(v / 1e3), NB + 'тыс.'
    if v >= 100:
        return format(int(round(v)), ',').replace(',', NB), ''
    return sh(v), ''


def money(a, b=None):
    if b is None:
        n, u = ru_amount(a)
        return '$' + n + u
    top = U.sig2(max(a, b))
    scale = 'B' if top >= 1e9 else 'M' if top >= 1e6 else 'k' if top >= 1e4 else ''
    na, _ = ru_amount(a, scale or None)
    nb, u = ru_amount(b, scale or None)
    return '$%s–%s%s' % (na, nb, u)


# «с 9 до 14 тысяч рублей», «от 2 до 3 млн ₽»: у первого числа нет единицы — она общая
FROMTO = re.compile(r'(?P<p>\b(?:с|со|от)\s)(?P<a>%s)(?:%s(?P<au>%s))?(?P<m>\s(?:до)\s)(?P<b>%s)%s?(?P<bu>%s)?%s?(?P<c>%s)'
                    % (NUM, SP, UNIT, NUM, SP, UNIT, SP, CUR))
# «12 500 ₽», «1,9 млн ₽», «135 тысяч рублей», «20–30 тыс. ₽»
AMT = re.compile(r'(?P<a>%s)(?:%s?[–-]%s?(?P<b>%s))?%s?(?P<u>%s)?%s?(?P<c>%s)' % (NUM, SP, SP, NUM, SP, UNIT, SP, CUR))
# «150 млн ₽ в год вместо 60», «12 500 ₽ вместо 40 000»: у второй суммы нет единицы и знака — они те же, что у первой
INSTEAD = re.compile(r'(?P<x>(?:%s)%s?(?P<u>%s)?%s?(?P<c>%s))(?P<mid>[^.;:!?₽\d]{0,40}?\bвместо\s)(?P<a>%s)(?![\d,]|%s?(?:%s|%s|%%|ч\b|час|дн|мин|раз|шт|чел))'
                     % (NUM, SP, UNIT, SP, CUR, NUM, SP, UNIT, CUR))
BARE = re.compile(r'(?<![\\d$,])(?P<a>%s)%s(?P<u>%s)(?![а-яё])' % (NUM, SP, UNIT))
LEFT = re.compile(r'₽|\bруб(?:л|\.)|рубл', re.I)


def convert(t):
    def fromto(m):
        bu = m.group('bu')
        au = m.group('au') or bu
        a = val(m.group('a')) * mul(au) / USD_RUB
        b = val(m.group('b')) * mul(bu) / USD_RUB
        return m.group('p') + money(a) + m.group('m') + money(b)

    def amt(m):
        u = m.group('u')
        a = val(m.group('a')) * mul(u) / USD_RUB
        b = val(m.group('b')) * mul(u) / USD_RUB if m.group('b') else None
        return money(a, b)

    def instead(m):
        return m.group('x') + m.group('mid') + m.group('a') + ((NB + m.group('u')) if m.group('u') else '') + NB + '₽'
    t = INSTEAD.sub(instead, t)
    t = FROMTO.sub(fromto, t)
    t = AMT.sub(amt, t)
    return t.replace('тыс..', 'тыс.')


DOLLAR_RU = re.compile('\\$(\\d{1,3}(?:\u00a0\\d{3})*(?:,\\d+)?)(?:\u00a0(тыс\\.|млн|млрд))?')
DOLLAR_EN = re.compile(r'\$(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(k|M|B)?')


def dollars_ru(t):
    return sorted(round(float(n.replace(' ', '').replace(',', '.')) * {'тыс.': 1e3, 'млн': 1e6, 'млрд': 1e9}.get(u, 1))
                  for n, u in DOLLAR_RU.findall(t))


def dollars_en(t):
    return sorted(round(float(n.replace(',', '')) * {'k': 1e3, 'M': 1e6, 'B': 1e9}.get(u, 1)) for n, u in DOLLAR_EN.findall(t))


def main(write):
    changes, left, diff = [], [], []
    data = {}
    src = os.environ.get('CASES_SRC') or os.path.join(ROOT, '..', 'andre-ai-cases', 'facts')
    _, _, data = B.load(src)
    en = {x['id']: x for t in B.load_en().values() for x in t['items']}

    def fix(where, t, et=None):
        n = convert(t)
        if et is not None and '$' in et and dollars_ru(n) != dollars_en(et):
            # суммы без знака («потери — 6 млн», «400 тысяч в месяц»): рубли подразумеваются; берём, только если тогда
            # суммы сходятся с английским (там их перевели руками)
            m = BARE.sub(lambda x: money(val(x.group('a')) * mul(x.group('u')) / USD_RUB), n).replace('тыс..', 'тыс.')
            if dollars_ru(m) == dollars_en(et):
                n = m
        if n != t:
            changes.append((where, t, n))
        if LEFT.search(n):
            left.append((where, n))
        if et is not None and ('$' in n or '$' in et) and dollars_ru(n) != dollars_en(et):
            diff.append((where, n, et))
        return n
    keys = [k for k in B.NUM_KEYS if k not in ('agents',)]
    for code in sorted(data):
        p = os.path.join(LAYER, 'num', code + '.json')
        num = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
        for s in data[code]:
            e = en.get(s['id'], {})
            for k in keys:
                v = s.get(k)
                if not isinstance(v, str):
                    continue
                ev = e.get(k)
                n = fix('%s %s' % (s['id'], k), v, ev if isinstance(ev, str) else None)
                if n != v:
                    num.setdefault(s['id'], {})[k] = n
        if write and num:
            open(p, 'w', encoding='utf-8').write(json.dumps(num, ensure_ascii=False, indent=2) + '\n')
    for kind in ('flow', 'nuance'):
        for fn in sorted(os.listdir(os.path.join(LAYER, kind))):
            if not fn.endswith('.json'):
                continue
            p = os.path.join(LAYER, kind, fn)
            d = json.load(open(p, encoding='utf-8'))
            for cid, f in d.items():
                if kind == 'nuance':
                    f['ru'] = fix('%s nu' % cid, f['ru'], f['en'])
                    continue

                def walk(o, path):
                    if isinstance(o, list) and len(o) == 2 and all(isinstance(z, str) for z in o):
                        o[0] = fix('%s %s' % (cid, path), o[0], o[1])
                    elif isinstance(o, list):
                        for i, z in enumerate(o):
                            walk(z, '%s%d' % (path, i))
                    elif isinstance(o, dict):
                        for k, z in o.items():
                            walk(z, '%s.%s' % (path, k) if path else k)
                walk(f, '')
            if write:
                open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    verbose = '-v' in sys.argv
    if verbose:
        for where, a, b in changes:
            print('%s\n  - %s\n  + %s' % (where, a, b))
    for where, t in left:
        print('! рубли остались: %s — %s' % (where, t))
    for where, r, e in diff:
        print('≠ суммы не сходятся с английским: %s\n    ru: %s\n    en: %s' % (where, r, e))
    print('замен: %d строк; осталось с рублями: %d; не сходится с английским: %d%s'
          % (len(changes), len(left), len(diff), '' if write else ' (не записано: --write)'))


if __name__ == '__main__':
    main('--write' in sys.argv[1:])

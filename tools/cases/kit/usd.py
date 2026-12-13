#!/usr/bin/env python3
"""Суммы в английских текстах кейсов — в долларах (FR-SITE302; владелец 12.12: «EN — в долларах»). Русский — тоже в долларах, rusd.py (FR-SITE303).
Курс — USD_RUB из tools/build_case_flows.py (тот же делит суммы английских схем). Числа округлены по-человечески: $310, $1,800,
$13k, $1.3M — английский текст пересказывает русский, а не считает до рубля.
  python3 usd.py           — показать замены и строки, где рубли остались (их — руками)
  python3 usd.py --write   — записать в tools/cases/en, flow (английская половина строк) и nuance
Новые английские тексты пишутся сразу в долларах (tools/cases/TRANSLATE.md); прогнать ещё раз безопасно — долларов он не трогает.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
LAYER = os.path.join(ROOT, 'tools', 'cases')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_cases as B  # noqa: E402
from build_case_flows import USD_RUB  # noqa: E402

NUM = r'\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?'
UNIT = r'k|K|M|B|bn|mn|thousand|million|billion'
MUL = {'k': 1e3, 'K': 1e3, 'thousand': 1e3, 'M': 1e6, 'mn': 1e6, 'million': 1e6, 'B': 1e9, 'bn': 1e9, 'billion': 1e9}
# ₽140k, ₽1.2M, ₽25–150k, ₽2M–3M, ₽12,500, ₽5 thousand
SIGN = re.compile(r'₽\s?(?P<a>%s)(?:\s?(?P<au>%s)\b)?(?:\s?[–-]\s?₽?(?P<b>%s)(?:\s?(?P<bu>%s)\b)?)?' % (NUM, UNIT, NUM, UNIT))
# 80,000 rubles, 140 thousand rubles, 1.5 million roubles, 20–30 thousand rubles
WORD = re.compile(r'(?P<a>%s)(?:\s?[–-]\s?(?P<b>%s))?\s(?:(?P<bu>thousand|million|billion)\s)?(?:rubles|roubles|ruble|rouble)\b' % (NUM, NUM))
LEFT = re.compile(r'₽|\brubles?\b|\broubles?\b|\bRUB\b')


def val(x):
    return float(x.replace(',', ''))


def sig2(x):
    """Две значащие цифры."""
    if x <= 0:
        return 0
    from math import floor, log10
    d = 1 - int(floor(log10(x)))
    return round(x, d)


def short(x):
    s = ('%.1f' % x) if x < 10 else '%d' % round(x)
    return s[:-2] if s.endswith('.0') else s


def fmt(usd, scale=None):
    """Сумма в долларах числом без знака; scale — общий для диапазона (k, M, B)."""
    v = sig2(usd)
    scale = scale or ('B' if v >= 1e9 else 'M' if v >= 1e6 else 'k' if v >= 1e4 else '')
    if scale == 'B':
        return short(v / 1e9), 'B'
    if scale == 'M':
        return short(v / 1e6), 'M'
    if scale == 'k':
        return short(v / 1e3), 'k'
    if v >= 100:
        return format(int(round(v)), ','), ''
    return short(v), ''


def money(a, b=None):
    """$X или $X–Y (по одному масштабу на диапазон)."""
    if b is None:
        n, u = fmt(a)
        return '$' + n + u
    top = sig2(max(a, b))
    scale = 'B' if top >= 1e9 else 'M' if top >= 1e6 else 'k' if top >= 1e4 else ''
    na, _ = fmt(a, scale or None)
    nb, u = fmt(b, scale or None)
    return '$%s–%s%s' % (na, nb, u)


def convert(t):
    def sign(m):
        au, bu = m.group('au'), m.group('bu')
        if m.group('b') and not au:
            au = bu
        a = val(m.group('a')) * MUL.get(au, 1) / USD_RUB
        b = val(m.group('b')) * MUL.get(bu or au, 1) / USD_RUB if m.group('b') else None
        return money(a, b)

    def word(m):
        k = MUL.get(m.group('bu'), 1)
        a = val(m.group('a')) * k / USD_RUB
        b = val(m.group('b')) * k / USD_RUB if m.group('b') else None
        return money(a, b)
    return WORD.sub(word, SIGN.sub(sign, t))


def main(write):
    changes, left = [], []

    def fix(where, t):
        n = convert(t)
        if n != t:
            changes.append((where, t, n))
        if LEFT.search(n):
            left.append((where, n))
        return n
    for fn in sorted(os.listdir(os.path.join(LAYER, 'en'))):
        p = os.path.join(LAYER, 'en', fn)
        t = json.load(open(p, encoding='utf-8'))
        for x in t['items']:
            for k in B.EN_KEYS[1:]:
                v = x[k]
                x[k] = [fix('%s %s' % (x['id'], k), s) for s in v] if isinstance(v, list) else fix('%s %s' % (x['id'], k), v)
        if write:
            B.write_en(p, t)
    for kind in ('flow', 'nuance'):
        for fn in sorted(os.listdir(os.path.join(LAYER, kind))):
            if not fn.endswith('.json'):
                continue
            p = os.path.join(LAYER, kind, fn)
            d = json.load(open(p, encoding='utf-8'))
            for cid, f in d.items():
                if kind == 'nuance':
                    f['en'] = fix('%s nu' % cid, f['en'])
                    continue

                def walk(o, path):
                    if isinstance(o, list) and len(o) == 2 and all(isinstance(z, str) for z in o):
                        o[1] = fix('%s %s' % (cid, path), o[1])
                    elif isinstance(o, list):
                        for i, z in enumerate(o):
                            walk(z, '%s%d' % (path, i))
                    elif isinstance(o, dict):
                        for k, z in o.items():
                            walk(z, '%s.%s' % (path, k) if path else k)
                walk(f, '')
            if write:
                open(p, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    for where, a, b in changes:
        print('%s\n  - %s\n  + %s' % (where, a, b))
    for where, t in left:
        print('! рубли остались: %s — %s' % (where, t))
    print('замен: %d строк; осталось с рублями: %d%s' % (len(changes), len(left), '' if write else ' (не записано: --write)'))


if __name__ == '__main__':
    main('--write' in sys.argv[1:])

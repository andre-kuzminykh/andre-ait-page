#!/usr/bin/env python3
"""Проверка английских переводов кейсов против русского текста (FR-SITE286; правила перевода — tools/cases/TRANSLATE.md).

    python3 tools/cases/check_en.py m09 m10      # проверить подсегменты
    python3 tools/cases/check_en.py all          # все 100

Русский текст — из andre-ai-cases (../andre-ai-cases/facts, как у tools/build_cases.py), перевод — tools/cases/en/<код>.json.
ERROR — исправить обязательно: нет поля, кириллица, порядок id, число агентов, длина, заголовок не «How …», вопрос без «?»,
число из «было / стало / заголовка» пропало. warn — посмотреть: число в тексте могло потеряться, но бывает и ложная тревога
(«двое» → «two», «₽3 000» → «₽3,000» в длинном тексте). После правки перевода — python3 tools/build_cases.py --stamp.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_cases  # noqa: E402

OUT = os.path.join(HERE, 'en')
KEYS = build_cases.EN_KEYS
MAX = {'title': 80, 'before': 32, 'after': 32, 'hook': 180, 'question': 140, 'kpi': 80, 'company': 120, 'volume': 80}
CYR = re.compile('[А-Яа-яЁё]')


def nums(s, en):
    s = s.replace(' ', ' ').replace(' ', ' ')
    if en:
        s = re.sub(r'(?<=\d),(?=\d{3}\b)', '', s)  # 4,000 -> 4000
    else:
        s = re.sub(r'(?<=\d) (?=\d{3}\b)', '', s)  # 4 000 -> 4000
        s = re.sub(r'(?<=\d),(?=\d)', '.', s)
    out = set()
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*(k|K|M|B|тыс\.?|млн|млрд)?', s):
        v, u = float(m.group(1)), (m.group(2) or '').lower().rstrip('.')
        mul = {'k': 1e3, 'тыс': 1e3, 'm': 1e6, 'млн': 1e6, 'b': 1e9, 'млрд': 1e9}.get(u, 1)
        out.add(round(v, 3))
        out.add(round(v * mul, 3))
    return out


def check(code, subs, data):
    errs, warns = [], []
    p = os.path.join(OUT, code + '.json')
    if not os.path.exists(p):
        return ['missing ' + p], []
    try:
        tr = json.load(open(p, encoding='utf-8'))
    except Exception as e:
        return ['bad json: %s' % e], []
    if tr.get('code') != code:
        errs.append('code mismatch')
    sub = tr.get('sub') or {}
    for k in ('name', 'examples'):
        if not isinstance(sub.get(k), str) or not sub[k].strip():
            errs.append('sub.%s empty' % k)
        elif CYR.search(sub[k]):
            errs.append('sub.%s has Cyrillic: %s' % (k, sub[k]))
    a, b = data[code], tr.get('items') or []
    if [x['id'] for x in a] != [x.get('id') for x in b]:
        errs.append('ids differ / wrong order: %s' % [x.get('id') for x in b])
        return errs, warns
    for r, t in zip(a, b):
        i = r['id']
        if [k for k in t if k != 'ru'] != KEYS:  # «ru» — отпечаток русского текста, его ставит build_cases.py --stamp
            errs.append('%s keys %s' % (i, list(t.keys())))
            continue
        if not isinstance(t['agents'], list) or len(t['agents']) != len(r['agents']):
            errs.append('%s agents count %s vs %s' % (i, len(t['agents']) if isinstance(t['agents'], list) else '?', len(r['agents'])))
        for k in KEYS[1:]:
            for v in (t[k] if k == 'agents' else [t[k]]):
                if not isinstance(v, str) or not v.strip():
                    errs.append('%s %s empty' % (i, k))
                elif CYR.search(v):
                    errs.append('%s %s has Cyrillic: %s' % (i, k, v))
                elif k in MAX and len(v) > MAX[k]:
                    errs.append('%s %s too long (%d > %d): %s' % (i, k, len(v), MAX[k], v))
        if isinstance(t['title'], str) and not t['title'].startswith('How '):
            errs.append('%s title must start with "How ": %s' % (i, t['title']))
        if isinstance(t['question'], str) and not t['question'].rstrip().endswith('?'):
            errs.append('%s question must end with "?"' % i)
        for k in ('title', 'volume', 'before', 'after', 'hook', 'company', 'as_is', 'to_be'):
            if not isinstance(t[k], str):
                continue
            en = nums(t[k], True)
            lost = []
            ru = re.sub(r'(?<=\d)[   ](?=\d{3}\b)', '', r[k])  # «2 500 ₽» — одно число, не 2 и 500
            for m in re.finditer(r'\d+(?:[.,]\d+)?', ru):
                n = float(m.group(0).replace(',', '.'))
                tail = ru[m.end():m.end() + 6].strip().lower()
                mul = 1e3 if tail.startswith('тыс') else 1e6 if tail.startswith('млн') else 1e9 if tail.startswith('млрд') else 1
                if round(n, 3) not in en and round(n * mul, 3) not in en:
                    lost.append(m.group(0))
            if lost:
                (errs if k in ('before', 'after', 'title') else warns).append('%s %s: number(s) %s not found in EN: %s' % (i, k, lost, t[k]))
    return errs, warns


def main():
    src = os.path.join(ROOT, '..', 'andre-ai-cases', 'facts')
    if not os.path.isdir(os.path.join(src, 'scenarios')):
        sys.exit('✗ no scenarios in %s (clone andre-ai-cases, branch claude/gracious-ptolemy-n6q6gj, next to this repo)' % src)
    subs, _, data = build_cases.load(src)
    codes = sys.argv[1:]
    if not codes or codes == ['all']:
        codes = sorted(data)
    bad = 0
    for c in codes:
        e, w = check(c, subs, data)
        bad += len(e)
        print('%s: %d errors, %d warnings' % (c, len(e), len(w)))
        for x in e:
            print('  ERROR', x)
        for x in w:
            print('  warn ', x)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

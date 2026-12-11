#!/usr/bin/env python3
"""Фразы поиска кейсов (FR-SITE295).
  python3 qkit.py show <подсегмент>  — 10 кейсов: заголовок, вопрос, компания, как было, как стало, метрика (RU и EN)
  python3 qkit.py lint <подсегмент>  — проверка tools/cases/q/<подсегмент>.json
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
CYR = re.compile('[А-Яа-яЁё]')


def idx():
    return {lang: {c[0]: c for c in json.load(open(os.path.join(ROOT, 'assets', 'cases', lang + '.json'), encoding='utf-8'))['cases']}
            for lang in ('ru', 'en')}


def ids(sub, I):
    return sorted(c for c in I['ru'] if c.split('-')[0] == sub)


def show(sub):
    I = idx()
    for cid in ids(sub, I):
        print('=' * 100)
        print(cid)
        for lang in ('ru', 'en'):
            c = I[lang][cid]
            print(' [%s] title:   %s' % (lang, c[2]))
            print('      question: %s' % c[3])
            print('      company:  %s' % c[4])
            print('      as_is:    %s' % c[6])
            print('      to_be:    %s' % c[7])
            print('      kpi:      %s' % c[11])


def lint(sub):
    I = idx()
    p = os.path.join(ROOT, 'tools', 'cases', 'q', sub + '.json')
    bad = []
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception as ex:  # noqa: BLE001
        print('✗ %s: %r' % (p, ex)); return False
    want = ids(sub, I)
    if list(d) != want:
        bad.append('ключи — ровно %s по порядку' % want)
    for cid, x in d.items():
        if set(x) != {'ru', 'en'}:
            bad.append('%s: ключи "ru" и "en"' % cid); continue
        for lang in ('ru', 'en'):
            ph = x[lang]
            if not isinstance(ph, list) or not 10 <= len(ph) <= 14:
                bad.append('%s.%s: 10–14 фраз' % (cid, lang)); continue
            low = [p.lower().strip() for p in ph]
            if len(set(low)) != len(low):
                bad.append('%s.%s: повторы' % (cid, lang))
            for p_ in ph:
                n = len(p_.split())
                if not isinstance(p_, str) or not 2 <= n <= 8 or len(p_) > 70:
                    bad.append('%s.%s: «%s» — 2–8 слов, до 70 знаков' % (cid, lang, p_))
                if re.search(r'\d', p_):
                    bad.append('%s.%s: «%s» — без цифр' % (cid, lang, p_))
                if lang == 'en' and CYR.search(p_):
                    bad.append('%s.en: «%s» — кириллица' % (cid, p_))
                if lang == 'ru' and not CYR.search(p_):
                    bad.append('%s.ru: «%s» — не по-русски' % (cid, p_))
                if p_.strip().lower() == I[lang][cid][2].lower():
                    bad.append('%s.%s: фраза = заголовок' % (cid, lang))
    print('\n'.join('✗ ' + b for b in bad) if bad else 'OK %s — %d кейсов' % (sub, len(d)))
    return not bad


if __name__ == '__main__':
    cmd, sub = sys.argv[1], sys.argv[2]
    show(sub) if cmd == 'show' else sys.exit(0 if lint(sub) else 1)

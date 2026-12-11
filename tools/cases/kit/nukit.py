#!/usr/bin/env python3
"""Нюансы кейсов (FR-SITE297): одна-две фразы у одного шага «Стало» — чего агент тут не видит или почему шаг остаётся человеку.
  python3 nukit.py show <подсегмент>      — 10 кейсов: бизнес, вопрос, как было / стало, что остаётся людям, шаги «Стало» с номерами
  python3 nukit.py lint [<подсегмент> …]  — проверка tools/cases/nuance/<подсегмент>.json (без аргументов — все файлы)
  python3 nukit.py stats                  — покрытие, шаги людей и агентов, частые начала фраз (однообразие)
Правила — BRIEF-nuance.md рядом. Те же проверки гоняет tests/test_cases.py (test_case_nuances_data).
"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
NU = os.path.join(ROOT, 'tools', 'cases', 'nuance')
FLOW = os.path.join(ROOT, 'tools', 'cases', 'flow')
CYR = re.compile('[А-Яа-яЁё]')
SENT = re.compile(r'(?<=[.!?…])\s+')   # как sentences() в build_case_pages.py
NU_RU, NU_EN = 220, 240
# общие слова вместо нюанса и канцелярит (владелец 11.12 о первом варианте: «странные слова и речь неестественная»)
BANNED = re.compile(r'может ошибаться|человек проверяет|ИИ не заменит|не заменит человека|является|являются|осуществля|в рамках|'
                    r'посредством|в целях|на предмет|в части |по факту|негатив|факт обращения|вывод из оборота|'
                    r'can make mistakes|a human checks|human in the loop|it is important|leverage|utiliz|seamless', re.I)
NUM = re.compile(r'\d+(?:[.,]\d+)?')
# одна связка на весь подсегмент — шаблон (см. problems()); фраза, начатая с неё
SO_RU = re.compile(r'(?:^|[.!?…][»”"’]?\s+)(Поэтому)')   # и после кавычки: «…сами». Поэтому
SO_EN = re.compile(r'(?:^|[.!?…][»”"’]?\s+)(So|That’s why|That\'s why)\b')
SO_MAX = 3


def idx():
    out = {}
    for lang in ('ru', 'en'):
        d = json.load(open(os.path.join(ROOT, 'assets', 'cases', lang + '.json'), encoding='utf-8'))
        out[lang] = {c[0]: c for c in d['cases']}
        if lang == 'ru':
            out['subs'] = d['subs']
    return out


def flows():
    out = {}
    for name in sorted(os.listdir(FLOW)):
        if name.endswith('.json'):
            out.update({k: v for k, v in json.load(open(os.path.join(FLOW, name), encoding='utf-8')).items() if isinstance(v, dict)})
    return out


def nuances(subs=None):
    out = {}
    for name in sorted(os.listdir(NU)) if os.path.isdir(NU) else []:
        if name.endswith('.json') and (not subs or name[:-5] in subs):
            out[name[:-5]] = json.load(open(os.path.join(NU, name), encoding='utf-8'))
    return out


def stems(t):
    return {w[:5] for w in re.findall(r'[а-яё]{5,}', t.lower())}


def sub_of(cid):
    return cid.split('-')[0]


def show(sub):
    I, F = idx(), flows()
    name, desc = I['subs'].get(sub, ['?', '?'])
    have = nuances([sub]).get(sub, {})
    print('%s — %s (%s)' % (sub, name, desc))
    for cid in sorted(c for c in I['ru'] if sub_of(c) == sub):
        c, f = I['ru'][cid], F.get(cid)
        print('=' * 110)
        print('%s  %s' % (cid, c[2]))
        print('  бизнес:   %s · %s' % (c[4], c[5]))
        print('  вопрос:   %s' % c[3])
        print('  было:     %s' % c[6])
        print('  стало:    %s' % c[7])
        print('  людям:    %s' % c[8])
        print('  системы:  %s' % c[10])
        if not f:
            print('  (нет схемы — нюанс не нужен)')
            continue
        print('  шаги «Стало» (номер — поле tobe):')
        for j, s in enumerate(f['tobe']):
            alt = ' [если: %s]' % s['alt'][0] if s.get('alt') else ''
            print('   %d %-5s %s — %s%s: %s' % (j, 'ЧЕЛ' if s['x'] == 'human' else 'агент', s['n'][0], s['w'][0], alt, s['t'][0]))
        if cid in have:
            x = have[cid]
            print('  нюанс сейчас (шаг %s «%s»):\n    ru: %s\n    en: %s' % (x.get('tobe'), x.get('n'), x.get('ru'), x.get('en')))


def problems(subs=None, full=True):
    """Список проблем по файлам подсегментов subs (None — все). full: у каждого кейса подсегмента со схемой есть нюанс."""
    I, F, N = idx(), flows(), nuances(subs)
    bad, seen = [], {}
    every = nuances()   # повторы текста ищем по всем файлам
    for s, d in every.items():
        for cid, x in d.items():
            if isinstance(x, dict) and isinstance(x.get('ru'), str):
                seen.setdefault(x['ru'], []).append(cid)
    for sub, d in sorted(N.items()):
        if full:
            miss = sorted(c for c in F if sub_of(c) == sub and c not in d)
            if miss:
                bad.append('%s: нет нюанса у %s' % (sub, ', '.join(miss)))
        for cid, x in sorted(d.items()):
            w = cid
            if sub_of(cid) != sub or cid not in F:
                bad.append('%s: не кейс этого подсегмента со схемой' % w)
                continue
            if not isinstance(x, dict) or set(x) != {'tobe', 'n', 'ru', 'en'}:
                bad.append('%s: поля должны быть ровно tobe, n, ru, en' % w)
                continue
            f, j, ru, en = F[cid], x['tobe'], x['ru'], x['en']
            if not isinstance(j, int) or not 0 <= j < len(f['tobe']):
                bad.append('%s: tobe=%r — нет такого шага' % (w, j))
                continue
            if f['tobe'][j]['n'][0] != x['n']:
                bad.append('%s: n=%r, а шаг %d в схеме — %r' % (w, x['n'], j, f['tobe'][j]['n'][0]))
            if not ru or len(ru) > NU_RU:
                bad.append('%s: ru %d знаков (до %d)' % (w, len(ru), NU_RU))
            if not en or len(en) > NU_EN:
                bad.append('%s: en %d знаков (до %d)' % (w, len(en), NU_EN))
            for lang, t in (('ru', ru), ('en', en)):
                if len([p for p in SENT.split(t.strip()) if p]) > 2:
                    bad.append('%s: %s — больше двух фраз' % (w, lang))
                m = BANNED.search(t)
                if m:
                    bad.append('%s: %s — «%s»: общие слова или канцелярит' % (w, lang, m.group(0)))
            if not CYR.search(ru) or CYR.search(en):
                bad.append('%s: ru — по-русски, en — без кириллицы' % w)
            own = json.dumps([f, I['ru'][cid], I['en'][cid]], ensure_ascii=False)
            for lang, t in (('ru', ru), ('en', en)):
                for n in NUM.findall(t):
                    if n not in own:
                        bad.append('%s: %s — цифры %s нет в кейсе (цифры только из кейса)' % (w, lang, n))
            if not stems(ru) & stems(own):
                bad.append('%s: ни одного слова из кейса — нюанс подходит куда угодно' % w)
            if re.search(r'\b(he|she|himself|herself)\b', en, re.I):
                bad.append('%s: en — о ролях без he/she: they, the doctor, the manager' % w)
            if len(seen.get(ru, [])) > 1:
                bad.append('%s: тот же текст, что у %s' % (w, ', '.join(c for c in seen[ru] if c != cid)))
        # «…, поэтому решает X» после проверки стояло у 286 нюансов из 1000, в lg20 — у семи из десяти: соседние кейсы
        # читаются по одному шаблону. Не больше трёх на подсегмент, остальные — другим ходом.
        for lang, rx, word in (('ru', SO_RU, 'Поэтому'), ('en', SO_EN, 'So / That’s why')):
            so = sorted(c for c, x in d.items() if isinstance(x, dict) and isinstance(x.get(lang), str) and rx.search(x[lang]))
            if len(so) > SO_MAX:
                bad.append('%s: %s — «%s» в начале фразы у %d нюансов (%s), до %d на подсегмент'
                           % (sub, lang, word, len(so), ', '.join(so), SO_MAX))
    return bad


def lint(subs):
    bad = problems(subs or None)
    for b in bad:
        print('✗', b)
    print('OK' if not bad else '\n%d проблем' % len(bad))
    return not bad


def stats():
    F, N = flows(), nuances()
    allnu = {cid: x for d in N.values() for cid, x in d.items()}
    hum = sum(1 for cid, x in allnu.items() if cid in F and F[cid]['tobe'][x['tobe']]['x'] == 'human')
    print('нюансов %d из %d кейсов со схемой; у шага человека — %d, у шага агента — %d' % (len(allnu), len(F), hum, len(allnu) - hum))
    start = collections.Counter(' '.join(x['ru'].split()[:2]).lower().strip('«»,:') for x in allnu.values())
    print('частые начала фраз:', ', '.join('«%s» ×%d' % kv for kv in start.most_common(12)))
    ln = sorted(len(x['ru']) for x in allnu.values())
    if ln:
        print('длина ru: медиана %d, макс %d' % (ln[len(ln) // 2], ln[-1]))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['show'] and len(a) == 2:
        show(a[1])
    elif a[:1] == ['lint']:
        sys.exit(0 if lint(a[1:]) else 1)
    elif a[:1] == ['stats']:
        stats()
    else:
        sys.exit(__doc__)

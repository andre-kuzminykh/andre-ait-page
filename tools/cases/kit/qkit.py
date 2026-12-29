#!/usr/bin/env python3
"""Фразы поиска кейсов (FR-SITE295).
  python3 qkit.py show <подсегмент>  — 10 кейсов: заголовок, вопрос, компания, как было, как стало, метрика (RU и EN)
  python3 qkit.py lint <подсегмент>  — проверка tools/cases/q/<подсегмент>.json
  python3 qkit.py scan <подсегмент…|all> — фразы с названиями сервисов и местными словами (FR-SITE357), рядом — чем заменить
  python3 qkit.py apply <файл>       — правки: строка «<кейс> <ru|en> прежняя фраза => новая фраза»; негодная строка не даст записать ничего
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
import case_layers as CL   # noqa: E402 — фразы правят несколько помощников сразу: замок и подмена файла те же, что у слоёв
import neukit as NE   # noqa: E402 — один список названий и местных слов на весь каталог
CYR = re.compile('[А-Яа-яЁё]')
Q = os.path.join(ROOT, 'tools', 'cases', 'q')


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


def trouble(lang, p_):
    """Что не так с одной фразой."""
    bad = []
    n = len(p_.split())
    if not 2 <= n <= 8 or len(p_) > 70:
        bad.append('2–8 слов, до 70 знаков')
    if re.search(r'\d', p_):
        bad.append('без цифр')
    if bool(CYR.search(p_)) != (lang == 'ru'):
        bad.append('не по-русски' if lang == 'ru' else 'кириллица')
    # Кейсы — без названий сервисов и местных слов (FR-SITE302, FR-SITE357), фразы лежат в открытом файле — правило то же.
    bad += NE.hits(p_, lang)
    return bad


def subs(args):
    have = sorted(f[:-5] for f in os.listdir(Q) if f.endswith('.json'))
    return have if args == ['all'] else [x for x in have if x in args]


def scan(args):
    n = 0
    for sub in subs(args):
        for cid, x in json.load(open(os.path.join(Q, sub + '.json'), encoding='utf-8')).items():
            for lang in ('ru', 'en'):
                for p_ in x[lang]:
                    h = NE.hits(p_, lang)
                    if h:
                        n += 1
                        print('%s %s %s   ⚑ %s' % (cid, lang, p_, '; '.join(h)))
    print('фраз с названиями и местными словами: %d' % n)


LINE = re.compile(r'^([a-z]+\d+-\d+)\s+(ru|en)\s+(.+?)\s+=>\s+(.+)$')


def apply(path):
    eds, bad = {}, []
    for n, line in enumerate(sys.stdin if path == '-' else open(path, encoding='utf-8'), 1):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        m = LINE.match(line)
        if not m:
            bad.append('строка %d не разобрана: %s' % (n, line[:90]))
            continue
        cid, lang, old, new = m.groups()
        bad += ['%s %s «%s»: %s' % (cid, lang, new, x) for x in trouble(lang, new)]
        eds.setdefault(cid.split('-')[0], []).append((cid, lang, old, new))
    with CL.locked():
        out = {}
        for sub, xs in eds.items():
            p = os.path.join(Q, sub + '.json')
            d = out[p] = json.load(open(p, encoding='utf-8'))
            for cid, lang, old, new in xs:
                ph = d.get(cid, {}).get(lang, [])
                if old not in ph:
                    bad.append('%s %s: нет фразы «%s»' % (cid, lang, old))
                elif new.lower() in (q.lower() for q in ph if q != old):
                    bad.append('%s %s: такая фраза уже есть «%s»' % (cid, lang, new))
                else:
                    ph[ph.index(old)] = new
        if bad:
            print('\n'.join('✗ ' + b for b in bad) + '\nНИЧЕГО НЕ ЗАПИСАНО: исправьте и запустите снова')
            return False
        for p, d in out.items():
            CL.write(p, json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    print('записано фраз: %d (%s)' % (sum(map(len, eds.values())), ', '.join(sorted(eds))))
    return True


def lint(sub):
    I = idx()
    p = os.path.join(Q, sub + '.json')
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
                if not isinstance(p_, str):
                    bad.append('%s.%s: «%s» — не строка' % (cid, lang, p_)); continue
                bad += ['%s.%s: «%s» — %s' % (cid, lang, p_, x) for x in trouble(lang, p_)]
                if p_.strip().lower() == I[lang][cid][2].lower():
                    bad.append('%s.%s: фраза = заголовок' % (cid, lang))
    print('\n'.join('✗ ' + b for b in bad) if bad else 'OK %s — %d кейсов' % (sub, len(d)))
    return not bad


if __name__ == '__main__':
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'show':
        show(args[0])
    elif cmd == 'scan':
        scan(args)
    elif cmd == 'apply':
        sys.exit(0 if apply(args[0]) else 1)
    else:
        sys.exit(0 if all([lint(x) for x in subs(args)]) else 1)

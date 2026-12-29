#!/usr/bin/env python3
"""Вычитка кейсов на естественность (BRIEF-lang.md; владелец 29.12: «1000 из них все проверил на естественность языка»): тексты так, как их
видит читатель новой страницы, — только то, что на ней стоит, по порядку, русский и английский рядом.
  python3 langkit.py show <подсегмент> …      — что прочитать и поправить
  python3 langkit.py apply <файл правок> …    — проверить правки и внести в слои сайта (через neukit): всё или ничего
  python3 langkit.py left <подсегмент> …      — только строки, где ⚑ ещё осталась
  python3 langkit.py sample <сколько> [зерно] — случайные кейсы со всего каталога: послушать, как звучит
  python3 langkit.py stats [подсегмент …]     — сколько строк с зацепками осталось
Правка — строка файла: «<кейс> <адрес> <ru|en> <новый текст целиком>», например «md17-02 O3.t ru Доступ и записи раздавал вручную.»
Агент — по имени: «md17-02 agents ru Агент внесения в систему => Агент записи в CRM», имя сменится и во всех текстах кейса.
Должность по-английски — разом во всём кейсе: «md17-07 role en Methodologist => Curriculum lead» (и множественное число, и a/an).
Правки применяются сверху вниз: сначала role и agents, потом тексты — уже с новым именем.
Число, которого в кейсе ещё нет, — со знаком «!» у адреса (правка фактов, BRIEF-real.md): «md17-02 volume! ru ≈300 заявок в месяц»; показатель —
before! и after! на обоих языках, вместе с заголовком, хуком и шагами, где он назван.
В квадратных скобках у шага — число, которое стоит рядом с текстом крупно: [3 минуты] — сам шаг, [прошло 2 дня] — от начала процесса.
⚑ — зацепка: на что посмотреть, а не ошибка. ⚑ и адрес в правку не пишутся.
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..')))
sys.path.insert(1, os.path.dirname(HERE))
import build_case_flows as BF  # noqa: E402
import build_case_pages as P  # noqa: E402
import case_layers  # noqa: E402
import check_en  # noqa: E402
import neukit as NE  # noqa: E402

LONG = {'ru': 150, 'en': 165}     # знаков: больше пяти строк на телефоне
NAME = {'ru': 26, 'en': 28}
NAME_MAX = 30                     # больше не пропустит build_case_flows
TAIL = {'ru': re.compile(r' — (?:около|ещё|это|примерно|до|по|почти|всего|порядка|больше|не меньше|в среднем|от) ?[\d$]?[^.]{0,45}\.$'),
        'en': re.compile(r' — (?:about|around|another|up to|some|roughly|almost|at least|nearly|over|more than|on average|that’s|\d|\$)[^.]{0,55}\.$')}


STOP = set('и в во на с со по за из к ко о об от до для не или у при через вместе все всё это a an the of to in on at for and or with by from up out it its their'.split())


def stems(t):
    return [w[:5] for w in re.findall(r'[a-zа-яё0-9]+', t.lower()) if w not in STOP and len(w) > 2]


FEM = re.compile(r'(?:ая|ица|сестра|няня)(?: |$)|^(?:Служба|Бригада|Команда|Группа|Комиссия|Няня|Хостес|Уборщица|Смена)')


# кальки должностей: в США так не говорят (таблица — BRIEF-lang.md); «System administrator», «Machine operator» и «Head of sales» — говорят
CALQUE = re.compile(r'^(?:(?:Methodologist|Technologist|Logistician|Economist|Setter|Measurer|Zootechnician|Storekeeper|Salesperson|Shop manager|Curator'
                    r'|Blogger|Targeting specialist|Chief doctor|Chief physician)\b|(?:Head|Administrator|Operator|Support operator)$)')


def clocks(lang, cid):
    """Что стоит крупно у каждого шага — из собранной страницы: {'O1': 'прошло 2 дня'} (правки слов времени не меняют). В кейсе с равными
    клетками — часы людей в месяц нарастающим итогом (FR-SITE355): срока самого шага на странице нет, он — в тексте."""
    p = os.path.join(P.ROOT, 'cases', *(['ru'] if lang == 'ru' else []), cid, 'index.html')
    d = json.loads(re.search(r'<script id="data" type="application/json">(.*?)</script>', open(p, encoding='utf-8').read(), re.S).group(1))
    st, out, k = d['st'], {}, RESULT[cid]
    for i, x in enumerate(st):
        if i != k and 'n' in x:
            a = '%s %s' % (x['n'], x['w'])
            out['O%d' % i if i < k else 'T%d' % (i - k - 1)] = ('всего ' if lang == 'ru' else 'total ') + a if x.get('h') else '%s %s' % ('прошло' if lang == 'ru' else 'elapsed', a)
    return out


RESULT = {cid: len(f['ops']) for cid, f in BF.load_flows().items()}     # место экрана с результатом среди шагов


def again(clock, t):
    """В тексте тот же срок, что стоит рядом крупно: «3 минуты» и «около 3 минут на вопрос»."""
    m = re.match(r'(?:прошло |elapsed )?([\d.,\u00a0]+) ([a-zа-я]{2,4})', clock or '')
    return bool(m and m.group(1) != '0' and re.search(r'(?<![\d.,])%s[ \u00a0-](?:раб\S* |business )?%s' % (re.escape(m.group(1)), m.group(2)[:3]), t))


def flags(lang, addr, t, who='', name='', clock=''):
    out = []
    if addr.endswith('.t'):
        if again(clock, t):
            out.append('срок уже стоит рядом крупно')
        n, body = stems(name), stems(t)
        if len(n) > 1 and sum(x in body for x in n) >= max(2, len(n) * .66):
            out.append('повтор имени шага')
        w, body = stems(who), stems(re.sub(r'\bphotos?\b', '', t))     # «photos» у фотографа — не исполнитель
        if w and all(x in body for x in w) and not who.lower().startswith(('агент', 'клиент', 'client')):
            out.append('исполнитель в тексте')
        if lang == 'ru' and FEM.search(who) and re.match(r'[А-ЯЁ][а-яё]+(?:л|лся)\b', t):
            out.append('род: «%s» — она' % who)
        if len(t) > LONG[lang]:
            out.append('длинно %d' % len(t))
        if TAIL[lang].search(t):
            out.append('хвост через тире')
        if re.search(r', — ', t):
            out.append('запятая и тире')
        if t.count(' — ') > 1:
            out.append('два тире')
    if addr.endswith('.n') and len(t) > NAME[lang]:
        out.append('имя %d' % len(t))
    return '   ⚑ ' + ', '.join(out) if out else ''


def lines(lang, c, f, nu):
    """(адрес, текст) — ровно то, что стоит на странице, сверху вниз."""
    li = 0 if lang == 'ru' else 1
    yield 'title', f['title'][li]
    yield 'hook', c[15]
    yield 'question', c[3]
    yield 'company', c[4]
    yield 'volume', c[5]
    for L, k in (('O', 'ops'), ('T', 'tobe')):
        if L == 'T':
            yield 'kpi', '%s: %s → %s' % (c[11], c[12], c[13])
        for i, s in enumerate(f[k]):
            yield '%s%d.w' % (L, i), s['w'][li]
            yield '%s%d.n' % (L, i), s['n'][li]
            yield '%s%d.t' % (L, i), P.SY.drop_who(lang, s['w'][li], s['t'][li], L == 'T' and s['x'] == 'ai')
            for x in ('loop', 'alt'):
                if isinstance(s.get(x), list):
                    yield '%s%d.%s' % (L, i, x), s[x][li]
    yield 'end', f['end'][li]
    if nu:
        yield 'nu', nu[lang]


def left(cid, idx, flows, nu):
    """Что ещё с ⚑: кейс, адрес, язык, кто и заголовок шага, текст."""
    for lang in ('ru', 'en'):
        who, name, big = '', '', clocks(lang, cid)
        for addr, t in lines(lang, idx[lang][cid], flows[cid], nu.get(cid)):
            who, name = t if addr.endswith('.w') else who, t if addr.endswith('.n') else name
            fl = flags(lang, addr, t, who, name, big.get(addr[:-2]))
            if fl:
                print('%s %s %s  %s | %s [%s]: %s%s' % (cid, addr, lang, who, name, big.get(addr[:-2], '—'), t if addr.endswith('.t') else '', fl))


def dump(cid, idx, flows, nu):
    print('\n═══ %s' % cid)
    for lang in ('ru', 'en'):
        print('── %s' % lang)
        who = name = ''
        big = clocks(lang, cid)
        for addr, t in lines(lang, idx[lang][cid], flows[cid], nu.get(cid)):
            if addr.endswith('.w'):
                who = t
                continue
            if addr.endswith('.n'):
                name = t
            fl = flags(lang, addr, t, who, name, big.get(addr[:-2]))
            if addr.endswith('.n'):
                print('%-3s [%s] %s | %s%s' % (addr[:-2], big.get(addr[:-2], '—'), who, t, fl))
            elif addr.endswith('.t'):
                print('    %s%s' % (t, fl))
            else:
                print('%s: %s%s' % (addr, t, fl))


NUM = re.compile(r'\d+(?:[.,\s\u00a0]\d{3})*(?:[.,]\d+)?')
LINE = re.compile(r'^([a-z]+\d+-\d+)\s+([A-Za-z_]+\d*(?:\.[a-z]+)?!?)\s+(ru|en)\s+(.+)$')


def nums(t):
    """Числа текста без разделителей тысяч: «1 200», «1,200» → 1200; «1,5» и «1.5» — одно и то же."""
    out = set()
    for x in NUM.findall(t):
        x = re.sub(r'[\s\u00a0]', '', x)
        x = re.sub(r'[.,](?=\d{3}(?!\d))', '', x)
        out.add(x.replace(',', '.'))
    return out


def check(ed, was, known, free=False):
    """Что не так с правкой: язык, новые числа, длина, знаки. Числа — только те, что уже есть в этом кейсе; free — новое число вписано нарочно."""
    cid, addr, lang, t = ed
    out = []
    if lang == 'en' and re.search('[А-Яа-яЁё]', t):
        out.append('кириллица в английском')
    if '⚑' in t or '⟦' in t or '  ' in t or ' - ' in t or '"' in t or "'" in t.replace("’", ''):
        out.append('знаки: тире — «—», кавычки «ёлочки» / “лапки”, апостроф ’, без ⚑ и двойных пробелов')
    new = nums(t) - known
    if new and not free:
        out.append('чисел %s в кейсе нет' % ', '.join(sorted(new)))
    if addr.endswith('.t') and not re.search(r'[.?!…»”]$', t):
        out.append('текст шага — с точкой в конце')
    if addr.endswith('.n') and (t.endswith('.') or len(t) > NAME_MAX):
        out.append('имя шага — без точки и не длиннее %d знаков (сейчас %d)' % (NAME_MAX, len(t)))
    if addr == 'end':
        out += BF.end_trouble(0 if lang == 'ru' else 1, t)
    if addr == 'kpi' and '→' in t:
        out.append('kpi — только название показателя: числа правятся в before и after')
    if addr in ('agents', 'role') and len(t.split(' => ')) != 2:
        out.append('%s — «старое имя => новое имя»' % addr)
    if addr == 'role' and lang != 'en':
        out.append('role — только для английского: по-русски должность склоняется, правьте O1.w и тексты')
    if addr.endswith('.t') and len(t) > LONG[lang] + 15:
        out.append('длинно: %d знаков' % len(t))
    if t == was:
        out.append('текст тот же')
    return out


def rename(text, old, new):
    """Должность в английском тексте: Methodologist, methodologists, a methodologist → с новым именем, числом и артиклем."""
    def one(m):
        art, w, s = m.group(1), m.group(2), m.group(3)
        n = new if w[0].isupper() else (new if new[:2].isupper() else new[0].lower() + new[1:])
        if art:
            a = 'an' if n[0].lower() in 'aeiou' or re.match(r'(?:HR|SMM|MR|SEO|FP)\b', n) else 'a'
            art = (a.capitalize() if art[0].isupper() else a) + ' '
        return (art or '') + n + s
    return re.sub(r'(?<![\w’-])(?:([Aa]n?) )?(%s|%s)(s?)(?![\w-])' % (re.escape(old), re.escape(old[0].lower() + old[1:])), one, text)


def role(sub, cid, old, new):
    """Одно имя должности — во всех английских текстах кейса: шаги, вывод, нюанс, заголовок и тексты сценария."""
    ent, F, N = NE.jread('en', sub), NE.jread('flow', sub), NE.jread('nuance', sub, {})
    f, e, n = F[cid], next(x for x in ent['items'] if x['id'] == cid), 0
    pairs = [f['title'], f['kc'], f['end']] + f['stages'] + [o[k] for o in f['ops'] + f['tobe'] for k in ('n', 'w', 't', 'alt', 'loop') if isinstance(o.get(k), list)]
    ai = {o['w'][1] for o in f['tobe'] if o['x'] == 'ai'}     # «Methodologist report agent» — имя агента, его меняет agents
    for q in pairs:
        t = q[1] if q[1] in ai else rename(q[1], old, new)
        n, q[1] = n + (t != q[1]), t
    for k in NE.SCEN:
        t = rename(e[k], old, new)
        n, e[k] = n + (t != e[k]), t
    if cid in N:
        t = rename(N[cid]['en'], old, new)
        n, N[cid]['en'] = n + (t != N[cid]['en']), t
    if not n:
        print('✗ %s role: «%s» в кейсе нет' % (cid, old))
        return False
    for kind, d in (('flow', F), ('nuance', N)):
        if d:
            case_layers.write(os.path.join(NE.LAYER, kind, sub + '.json'), json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    NE.B.write_en(os.path.join(NE.LAYER, 'en', sub + '.json'), ent)
    print('· %s: %s → %s, строк %d' % (cid, old, new, n))
    return True


def role_trouble(cid, f, texts, old, new, now):
    """Должность — часть другой («Manager» и «Account manager»): общая замена испортит обе. now — должности с учётом замен выше по файлу."""
    has = now.setdefault(cid, {o['w'][1] for o in f['ops'] + f['tobe'] if o['x'] != 'ai'})
    longer = sorted(w for w in has if w != old and re.search(r'(?<![\w-])%s(?![\w-])' % re.escape(old), w, re.I))
    if longer:
        return ['%s role: «%s» — часть должности «%s»: сначала переименуйте её или правьте тексты по одному' % (cid, old, '», «'.join(longer))]
    if old not in has and not any(re.search(r'(?<![\w-])%s' % re.escape(old), t, re.I) for t in texts):
        return ['%s role: «%s» в кейсе нет' % (cid, old)]
    now[cid] = {new if w == old else w for w in has}
    return []


def fresh():
    """Тексты прямо из слоёв: собранный индекс (assets/cases) обновит сборка, а правки уже внесены."""
    return NE.fresh_index(*NE.load()), BF.load_flows(), P.nuances()


def apply(paths):
    """Правки из файлов → слои сайта. Каждый подсегмент — целиком или никак, потом — проверка neukit."""
    idx, flows, nu = fresh()
    edits, bad = {}, []
    for path in paths:
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            m = LINE.match(line)
            if not m:
                bad.append('%s:%d не разобрал: %s' % (os.path.basename(path), n, line[:90]))
                continue
            edits.setdefault(m.group(1).split('-')[0], []).append(m.groups())
    seen, roles = set(), {}
    for sub, eds in edits.items():
        for ed in eds:
            cid, addr, lang, t = ed
            free, addr = addr.endswith('!'), addr.rstrip('!')
            if cid not in flows:
                bad.append('%s: нет такого кейса' % cid)
                continue
            if (cid, addr, lang) in seen and addr not in ('agents', 'role'):
                bad.append('%s %s %s: правка дважды' % (cid, addr, lang))
            seen.add((cid, addr, lang))
            now = {a: x for l in ('ru', 'en') for a, x in ((l + ' ' + a, x) for a, x in lines(l, idx[l][cid], flows[cid], nu.get(cid)))}
            known = set().union(*(nums(x) for x in now.values()), *(nums(str(x)) for x in idx['ru'][cid] + idx['en'][cid]))
            bad += ['%s %s %s: %s — «%s»' % (cid, addr, lang, x, t[:80]) for x in check((cid, addr, lang, t), now.get(lang + ' ' + addr), known, free)]
            if addr == 'role' and t.count(' => ') == 1:
                bad += role_trouble(cid, flows[cid], [str(x) for x in idx['en'][cid]] + [x for a, x in now.items() if a.startswith('en ')], *t.split(' => '), roles)
    edits = {sub: [(c, a.rstrip('!'), l, t) for c, a, l, t in eds] for sub, eds in edits.items()}
    if bad:
        print('\n'.join('✗ ' + x for x in bad))
        print('НИЧЕГО НЕ ЗАПИСАНО: исправьте и запустите снова')
        return False
    ok = True
    for sub, eds in edits.items():
        os.makedirs(os.path.join(NE.WORK, sub), exist_ok=True)
        p = os.path.join(NE.WORK, sub, 'lang.json')
        out = []
        for cid, addr, lang, t in eds:
            if addr == 'role':
                ok = role(sub, cid, *t.split(' => ')) and ok
        for cid, addr, lang, t in eds:
            if addr == 'role':
                continue
            if addr == 'title':     # заголовок — со « / » между строками; в сценарии — без него
                out += [[cid, 'title', lang, '*', t.replace(' / ', ' ')], [cid, 'ftitle', lang, '*', t]]
            elif addr == 'agents':
                out.append([cid, addr, lang] + t.split(' => '))
            else:
                out.append([cid, addr, lang, '*', t])
        json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
        ok = (not out or NE.apply(sub, p)) and ok
    subs, _, data, _ = NE.load()
    for sub in sorted(edits):    # перевод против сценария: число из русского заголовка есть и в английском, хук не длиннее строки
        errs = check_en.check(sub, subs, data)[0]
        print('\n'.join('✗ ' + x for x in errs) or 'перевод %s сверен' % sub)
        ok = ok and not errs
    return NE.lint(sorted(edits)) and ok


def main(argv):
    if not argv:
        return print(__doc__)
    if argv[0] == 'apply':
        with case_layers.locked():
            ok = apply(argv[1:])
        return sys.exit(0 if ok else 1)
    idx, flows, nu = fresh()
    if argv[0] in ('show', 'left'):
        for sub in argv[1:]:
            for cid in sorted(c for c in flows if c.split('-')[0] == sub or c == sub):
                (dump if argv[0] == 'show' else left)(cid, idx, flows, nu)
    elif argv[0] == 'sample':
        rnd = random.Random(int(argv[2]) if len(argv) > 2 else 1)
        for cid in rnd.sample(sorted(flows), int(argv[1])):
            dump(cid, idx, flows, nu)
    elif argv[0] == 'stats':
        n = {}
        for cid in flows:
            if len(argv) > 1 and cid.split('-')[0] not in argv[1:]:
                continue
            for lang in ('ru', 'en'):
                who = name = ''
                big = clocks(lang, cid)
                for addr, t in lines(lang, idx[lang][cid], flows[cid], nu.get(cid)):
                    who, name = t if addr.endswith('.w') else who, t if addr.endswith('.n') else name
                    for x in re.sub(r' \d+', '', flags(lang, addr, t, who, name, big.get(addr[:-2])))[5:].split(', '):
                        if x:
                            n[(x, lang)] = n.get((x, lang), 0) + 1
        for k in sorted(n):
            print('%-20s %s %5d' % (k[0], k[1], n[k]))


if __name__ == '__main__':
    main(sys.argv[1:])

#!/usr/bin/env python3
"""Время шагов кейса: посмотреть полосу и свести её с тем, что обещают заголовок, хук и тексты (FR-SITE352, FR-SITE354).

Посетитель видит у шага крупно «прошло 25 часов», а в заголовке — «за час». Прав сценарий: заголовок, показатель, хук. Полосу подгоняем под него.

  python3 tools/cases/kit/timekit.py show <кейс> …       — показатель, хук, шаги с числом, которое стоит крупно, и их текстами
  python3 tools/cases/kit/timekit.py apply <файл> …      — внести правки (слой tools/cases/flow, под замком) и показать, что вышло

Правка — строка файла: «<кейс> <шаг> <что> <значение>»; шаг — как в show: O0…O9 — «было», T0…T9 — «стало».
  m01-01 O3 par 1                       — шаг идёт одновременно с предыдущим (его время к сроку не прибавляется, если он короче); 0 — снять
  m16-08 T3 time 40 мин                 — сколько длится сам шаг: «40 мин», «3 ч», «1,5 дн» (рабочий день — 8 часов)
  lg17-02 T4 alt Спорный рейс? | Is the flight disputed?   — шаг бывает не всегда: вместо времени — вопрос, часы людей не считаются; - — снять
  s04-02 T5 move 3                      — переставить шаг на место 3 (номера — до перестановки; нюанс переезжает сам)
  m03-06 O0 ns 1                        — у шага нет ни своего времени, ни часов людей (сама поездка, спектакль); 0 — снять (тогда нужны time и hours)
  m16-06 T0 time 0 мин                  — решают заранее: к сроку не прибавляется, часы людей считаются; у первого шага крупно — значок исполнителя
  s05-05 T3 hours 12                    — часы людей в месяц на шаге: из них точки и «N часов вместо M». Трогать, только если ошибка — в них
  s01-06 * per 5                        — цифра результата — часы работы на одну штуку, штук в месяц — 5: полоса и счётчик ведут часы людей
                                          (FR-SITE362); «в неделю» — 4,33, «в месяц» — 1; 0 — снять
  s05-03 O3 off 1                       — часы шага не входят в цифру результата (при per): «проверить сочинение» — не «разобрать с учеником»
Тексты и заголовки здесь не меняются — для них langkit.py apply. Правки идут сверху вниз; не прошла хоть одна — в кейс не попадёт ни одна.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'cases', 'story')]
import build_case_flows as BF  # noqa: E402
import case_layers  # noqa: E402
import story as SY  # noqa: E402

FLOW, NU = (os.path.join(ROOT, 'tools', 'cases', d) for d in ('flow', 'nuance'))


def rows():
    return {L: {c[0]: c for c in json.load(open(os.path.join(ROOT, 'assets', 'cases', L + '.json'), encoding='utf-8'))['cases']} for L in ('ru', 'en')}


def layer(folder, cid):
    p = os.path.join(folder, cid.split('-')[0] + '.json')
    return p, json.load(open(p, encoding='utf-8'))


def show(cid, f, c, texts=True):
    P = SY.plan(f, *c[11:14])
    print('\n═══ %s | %s\n%s: %s → %s | крупно — %s' % (cid, c[2], c[11], c[12], c[13], 'часы людей на одну штуку, штук в месяц — %s' % f['per'] if P.get('work')
                                                      else 'сколько прошло' if P['scale'] else 'часы людей в месяц'))
    if P['same'] and not P.get('work'):
        print('Срок на полосе и есть показатель: последний шаг показан как в заголовке.')
    if texts:
        print('Вопрос: %s\nХук: %s\nБыло: %s\nСтало: %s' % (c[3], c[15], c[6], c[7]))
    for part, k in (('ops', 'a'), ('tobe', 'b')):
        w = P.get('work')
        lane = SY.Lane(SY.labor(f[part], k), k, 'work', True, P['same'][k == 'b']) if w else SY.Lane(f[part], k, f['unit'], P['scale'])
        ts = [t for s, t in zip(f[part], lane.end) if not s.get('alt')]
        big = iter(SY.run('ru', ts, 'work' if w else f['unit'], lane.total))
        print('  БЫЛО' if k == 'a' else '  СТАЛО')
        for i, s in enumerate(f[part]):
            x = next(big) if P['scale'] and not s.get('alt') else None      # равные клетки — без времени на полосе
            n = '«%s»' % s['alt'][0] if s.get('alt') else 'не в счёт' if s.get('off') else '%s %s %s' % ('людей' if w else 'прошло', x['n'], x['w']) if P['scale'] and not s.get('ns') else 'без времени' if s.get('ns') else 'по порядку'
            own = SY.clock('ru', s[k][0] * (SY.DAY['day'] if f['unit'] == 'day' else 60), f['unit'], 0) if s.get(k) else None
            print('   %s%d %s%s%s | %s | %s%s' % ('OT'[k == 'b'], i, n, ', сам шаг %s %s, людей %s ч' % (own['n'], own['w'], s[k][1]) if own else '',
                  ', одновременно с предыдущим' if s.get('par') else '', s['w'][0], s['n'][0], ': ' + s['t'][0] if texts else ''))
    if texts:
        print('Вывод:', f['end'][0])


def change(cid, f, nu, ref, what, val):
    if what == 'per':
        assert ref == '*', 'per — у всего кейса: «s01-06 * per 5»'
        f.pop('per', None)
        if val != '0':
            f['per'] = float(val.replace(',', '.')) if re.search('[.,]', val) else int(val)
        return
    part, k, i = ('ops', 'a', int(ref[1:])) if ref[0] == 'O' else ('tobe', 'b', int(ref[1:]))
    s = f[part][i]
    # рядом с предыдущим шагом стоят только шаги его же этапа, и «если случай спорный» — не одновременный (test_all_cases_have_flows)
    beside = val == '1' if what == 'par' else val != '-' if what == 'alt' else False
    if beside:
        assert i and not s.get('alt' if what == 'par' else 'par'), 'первый шаг рядом ни с кем не стоит; par и alt вместе не бывают'
        s['s'] = f[part][i - 1]['s']
    if what == 'par':
        s.pop('par', None)
        if beside:
            s['par'] = 1
    elif what == 'time':
        m = re.fullmatch(r'(\d+(?:[.,]\d+)?)\s*(мин|ч|дн)', val)
        assert m, 'время — «40 мин», «3 ч», «1,5 дн»'
        u = f['unit']
        t = float(m.group(1).replace(',', '.')) * {'мин': 1, 'ч': 60, 'дн': SY.DAY[u]}[m.group(2)] / (SY.DAY[u] if u == 'day' else 60)
        s[k] = [round(t, 4), (s.get(k) or [0, 0])[1]]
        s.pop('ns', None)
    elif what == 'hours':
        s[k] = [(s.get(k) or [0, 0])[0], float(val.replace(',', '.')) if re.search('[.,]', val) else int(val)]
    elif what == 'ns':
        s.pop('ns', None)
        if val == '1':
            assert not (s.get(k) or [0, 0])[1], 'на шаге есть часы людей — они пропали бы из итога: вместо ns — time 0 мин'
            s.pop(k, None)
            s['ns'] = 1
    elif what == 'off':
        s.pop('off', None)
        if val == '1':
            s['off'] = 1
    elif what == 'alt':
        s.pop('alt', None)
        if beside:
            pair = [x.strip() for x in val.split('|')]
            assert len(pair) == 2 and all(x.endswith('?') for x in pair), 'вопрос по-русски | вопрос по-английски, оба с «?»'
            s['alt'] = pair
    elif what == 'move':
        j, xs = int(val), f[part]
        assert 0 <= j < len(xs) and j != i
        order = list(range(len(xs)))
        order.insert(j, order.pop(i))
        f[part] = [xs[o] for o in order]
        f[part][j]['s'] = f[part][j - 1 if j else 1]['s']
        if part == 'tobe' and cid in nu:
            nu[cid]['tobe'] = order.index(nu[cid]['tobe'])
        if part == 'ops':
            for t in f['tobe']:
                if t.get('from'):
                    t['from'] = sorted(order.index(o) for o in t['from'])
    else:
        raise AssertionError('что: par, time, hours, ns, off, alt, move, per')


def main(a):
    if len(a) < 2 or a[0] not in ('show', 'apply'):
        raise SystemExit(__doc__)
    if a[0] == 'show':
        ix, fl = rows(), BF.load_flows()
        for cid in a[1:]:
            show(cid, fl[cid], ix['ru'][cid])
        return
    todo, bad = {}, 0
    for p in a[1:]:
        for ln in open(p, encoding='utf-8'):
            if ln.strip() and not ln.startswith('#'):
                cid, ref, what, val = ln.strip().split(None, 3)
                todo.setdefault(cid, []).append((ref, what, val))
    with case_layers.locked():
        ix = rows()
        for cid, es in todo.items():
            (pf, F), (pn, N) = layer(FLOW, cid), layer(NU, cid)
            was = json.dumps(BF.problems_of(cid, F[cid], ix))
            try:
                for e in es:
                    change(cid, F[cid], N, *e)
                new = [x for x in BF.problems_of(cid, F[cid], ix) if json.dumps(x)[1:-1] not in was]
                assert not new, '; '.join(new)
            except (AssertionError, IndexError, KeyError, ValueError) as ex:
                bad += 1
                print('✗ %s: %s' % (cid, ex or type(ex).__name__))
                continue
            case_layers.write(pf, json.dumps(F, ensure_ascii=False, indent=2) + '\n')
            case_layers.write(pn, json.dumps(N, ensure_ascii=False, indent=2) + '\n')
            show(cid, F[cid], ix['ru'][cid], False)
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main(sys.argv[1:])

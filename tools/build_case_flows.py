#!/usr/bin/env python3
"""Пошаговые данные кейсов «было → стало» — по ним собирается страница кейса (FR-SITE288, FR-SITE292; вид — FR-SITE351…353).

В сценариях каталога таких данных нет — их пишут сюда, у всех 1000 сценариев, по файлу на подсегмент:

  tools/cases/flow/<подсегмент>.json — {id: данные}; строки — парами [по-русски, по-английски]:
    ru      — отпечаток русского текста сценария (как у переводов tools/cases/en): сценарий поменяли — шаги устарели;
    unit    — единица срока шага: "hour" или "day" (день у "day" — рабочий, 8 часов);
    title   — заголовок титула «строка 1 / строка 2» (вторая — фиолетовым); вместе — заголовок кейса слово в слово;
    kc      — короткая подпись метрики сценария (до 20 знаков);
    per     — только если цифра результата — часы работы на одну штуку («Часы на отчёт одному клиенту: 16 ч → 3 ч»): сколько таких штук
              в месяц (клиентов, заявок, недель — 4,33). Тогда полоса и счётчик ведут часы людей, а не сколько прошло (FR-SITE362);
    stages  — этапы процесса;
    ops     — шаги «Было»: s — этап, n — название (до 30 знаков), w — кто делает, x — "ai", если шаг можно отдать ИИ, иначе "human",
              r — ставка, ₽/ч (на странице — RATE_RUB ₽ за $1), a — [срок шага, часы людей в месяц], t — абзац статьи про этот шаг; loop — подпись возврата, par — шаг
              идёт одновременно с предыдущим, alt — только в спорном случае («Мерчант спорит?»), ns — вне времени,
              off — часы не входят в цифру результата (при per);
    tobe    — шаги «Стало»: from — какие шаги «Было» продолжает (нет — новый шаг, два — слияние), x — "ai" / "human" / "system",
              b — [срок, часы людей в месяц], остальное — как у ops;
    end     — вывод кейса: «… — агенту. … — человеку.».
  Цифры — оценка для такого бизнеса, как и у сценария: часы людей и стоимость труда — в месяц, срок — у одного обращения.

До 29.12 по этим данным рисовал схему движок рилса из andre-ai-cases (cases/scrolly, FR-SITE288…299); новой странице он не нужен:
места шагов, часы и деньги считает tools/cases/story/story.py. Прежний вид — в истории git до FR-SITE353.

Запуск: python3 tools/build_case_flows.py --check   (данные целы, отпечатки сходятся)
        python3 tools/build_case_flows.py --stamp   (шаги сверены с поправленным сценарием — поставить отпечаток)"""
import argparse, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'tools'), os.path.join(ROOT, 'tools', 'cases', 'story')]
import case_layers  # noqa: E402 — один писатель слоёв за раз (FR-SITE354)
import story as SY  # noqa: E402 — расчёты страницы кейса

FLOW_DIR = os.path.join(ROOT, 'tools', 'cases', 'flow')
CYR = re.compile('[А-Яа-яЁё]')
AGENT_RU, AGENT_EN = re.compile(r'агент(у|ам)$'), re.compile(r'to the agents?$')
END_MAX = 40   # строка вывода не переносится (FR-SITE288): длиннее — кегль на узком телефоне слишком мелкий
LANGS = ('ru', 'en')
# деньги — в долларах на обоих языках (FR-SITE302 — английский, владелец 12.12: «EN — в долларах»; FR-SITE304 — и русский, владелец 13.12:
# «я нацелен на доллары даже на русском языке»). По этому курсу переведены суммы в текстах (usd.py и rusd.py)
USD_RUB = 80
# а труд — нет: ставки шагов (r) записаны в рублях по зарплатам одной страны, и по курсу 80 администратор стоил $5 в час, юрист — $19. В Берлине
# и Нью-Йорке в это не верят, а кейс — «ничего про русское» (владелец 29.12, FR-SITE358). 25 ₽ ставки — $1: администратор $16, бухгалтер $28,
# юрист $60, директор $100–120 — столько за час такой работы и платят там, где считают в долларах
RATE_RUB = 25


def fingerprint(obj):
    """Как у переводов (tools/build_cases.py): sha1 от JSON русских полей сценария."""
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:10]


def ru_print(c):
    """Отпечаток русского сценария по строке индекса assets/cases/ru.json — тот же, что ru_print(сценарий) в build_cases."""
    keys = ['company', 'title', 'question', 'volume', 'as_is', 'to_be', 'human', 'agents', 'systems', 'kpi', 'before', 'after', 'hook']
    vals = [c[4], c[2], c[3], c[5], c[6], c[7], c[8], c[9], c[10], c[11], c[12], c[13], c[15]]
    return fingerprint(dict(zip(keys, vals)))


def load_flows():
    out = {}
    if os.path.isdir(FLOW_DIR):
        for f in sorted(os.listdir(FLOW_DIR)):
            if f.endswith('.json'):
                for cid, x in json.load(open(os.path.join(FLOW_DIR, f), encoding='utf-8')).items():
                    out[cid] = x
    return out


def load_index():
    return {lang: {c[0]: c for c in json.load(open(os.path.join(ROOT, 'assets', 'cases', lang + '.json'), encoding='utf-8'))['cases']}
            for lang in LANGS}


def problems_of(cid, f, idx):
    """Данные шагов целы: заголовок совпадает с кейсом, шаги ссылаются куда надо, английский без кириллицы, сценарий не менялся."""
    bad = []
    ru, en = idx['ru'].get(cid), idx['en'].get(cid)
    if not ru or not en:
        return ['%s: нет кейса в индексе' % cid]
    if f.get('ru') != ru_print(ru):
        bad.append('%s: сценарий поменялся — проверьте шаги и поставьте отпечаток (--stamp)' % cid)
    for li, c in ((0, ru), (1, en)):
        if f['title'][li].replace(' / ', ' ') != c[2] or f['title'][li].count(' / ') != 1:
            bad.append('%s: title[%d] — не заголовок кейса «%s»' % (cid, li, c[2]))
    if any(len(k) > 20 for k in f['kc']):
        bad.append('%s: kc длиннее 20 знаков' % cid)
    if f.get('unit') not in ('hour', 'day'):
        bad.append('%s: unit — hour или day' % cid)
    ops, tobe, ns = f['ops'], f['tobe'], len(f['stages'])
    seen = set()
    for L, steps in (('ops', ops), ('tobe', tobe)):
        prev = 0
        for j, s in enumerate(steps):
            if not 0 <= s['s'] < ns or s['s'] < prev:
                bad.append('%s: %s[%d] — этап' % (cid, L, j))
            prev = s['s']
            if s['x'] not in (('human', 'ai') if L == 'ops' else ('human', 'ai', 'system')):
                bad.append('%s: %s[%d] — x' % (cid, L, j))
            if any(len(n) > 30 for n in s['n']):
                bad.append('%s: %s[%d] — название длиннее 30 знаков' % (cid, L, j))
            num = s.get('a' if L == 'ops' else 'b')
            if not s.get('alt') and not s.get('ns') and (not isinstance(num, list) or len(num) != 2 or min(num) < 0):
                bad.append('%s: %s[%d] — нужны [срок, часы]' % (cid, L, j))
            if L == 'tobe':
                # шаг ИИ делает агент сценария — тем же именем, что в списке агентов кейса (на странице они рядом)
                if s['x'] == 'ai' and any(s['w'][li] not in c[9] for li, c in ((0, ru), (1, en))):
                    bad.append('%s: tobe[%d] — исполнитель не из агентов сценария: %s' % (cid, j, ' / '.join(s['w'])))
                for i in s.get('from') or []:
                    if not 0 <= i < len(ops) or i in seen:
                        bad.append('%s: tobe[%d] — from %d' % (cid, j, i))
                    seen.add(i)
    if f.get('per'):    # цифра результата — часы работы на одну штуку: часы людей в месяц ÷ число штук обязаны её дать (FR-SITE362)
        for x, y, was in zip(SY.each(f), SY.worked(f, ru[12], ru[13]), (ru[12], ru[13])):
            if abs(x - y) > .1 * y:
                bad.append('%s: на одну штуку выходит %.3g мин работы людей, а в цифре результата — %s' % (cid, x, was))
    elif any(s.get('off') for s in ops + tobe):
        bad.append('%s: off — только вместе с per' % cid)
    strings = [f['title'], f['kc'], f['end']] + f['stages']
    for s in ops + tobe:
        strings += [s['n'], s['w'], s['t']] + [s[k] for k in ('alt', 'loop', 'at', 'bt') if s.get(k)]
    for pair in strings:
        if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) and x for x in pair)):
            bad.append('%s: строка не парой [ru, en]: %r' % (cid, pair))
        elif CYR.search(pair[1]):
            bad.append('%s: кириллица в английском: %s' % (cid, pair[1][:40]))
    return bad + ['%s: end[%d] — %s' % (cid, li, x) for li in (0, 1) for x in end_trouble(li, f['end'][li])]


def end_trouble(li, t):
    """Вывод — финал страницы в две строки (владелец 09.12): верхняя — что берёт агент, нижняя — что остаётся человеку."""
    agent = (AGENT_RU, AGENT_EN)[li]
    ss = [x.rstrip('.').split(' — ') for x in re.split(r'(?<=[.!?…])\s+', t.strip())]
    if len(ss) != 2 or any(len(x) != 2 or not all(x) for x in ss) or not agent.match(ss[0][1]) or agent.match(ss[1][1]):
        return ['две фразы: «… — агенту. … — врачу.» / «… — to the agent. … — to the doctor.»']
    n = max(len(x[0]) + 3 + len(x[1]) for x in ss)
    if n > END_MAX:
        return ['строка вывода длиннее %d знаков (сейчас %d): на телефоне 320 px вывод станет совсем мелким (40 знаков — уже 12 px)' % (END_MAX, n)]
    return []


def totals(f):
    """Часы людей и стоимость труда в месяц (₽), «было» и «стало»; шаги вне времени и «в спорном случае» не считаются."""
    def tot(steps, key):
        h = sum(s[key][1] for s in steps if not s.get('alt') and not s.get('ns'))
        rub = sum(s[key][1] * s['r'] for s in steps if not s.get('alt') and not s.get('ns'))
        return h, rub
    return tot(f['ops'], 'a'), tot(f['tobe'], 'b')


def stamp(idx):
    """Отпечатки русского текста в данных схем — после того как схемы сверены с текущими сценариями."""
    with case_layers.locked():
        for fn in sorted(os.listdir(FLOW_DIR)):
            if not fn.endswith('.json'):
                continue
            p = os.path.join(FLOW_DIR, fn)
            d = json.load(open(p, encoding='utf-8'))
            for cid, f in d.items():
                f['ru'] = ru_print(idx['ru'][cid])
            case_layers.write(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')


def ready(idx=None):
    """Кейсы, у которых данные шагов целы, — {id: данные}, и список того, что не так: страницу по таким данным не собираем."""
    idx, ok, bad = idx or load_index(), {}, []
    for cid, f in sorted(load_flows().items()):
        p = problems_of(cid, f, idx)
        bad += p
        if not p:
            ok[cid] = f
    return ok, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--stamp', action='store_true')
    a = ap.parse_args()
    if a.stamp:
        stamp(load_index())
        print('✓ отпечатки сценариев в tools/cases/flow/*.json')
        return
    ok, bad = ready()
    if bad:
        sys.exit('✗ case flows: ' + '\n  '.join(bad[:20]))
    print('CASE FLOWS OK — %d cases with steps' % len(ok))


if __name__ == '__main__':
    main()

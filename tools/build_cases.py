#!/usr/bin/env python3
"""Кейсы главной andre.technology из базы сценариев Нейрония (владелец 30.11: «в кейсах нужен поиск — чтобы он свой кейс мог вбить
и найти, как его можно решить, а мы до хера кейсов сделаем»; «можно вбить свой лендинг — подкинуть, какие кейсы мы ему можем закрыть»).

Источник — репозиторий nr-page (neuronium.ai): src/data/content/features/<отдел>.json и src/data/content/cases/<отдел>.json —
100 ИИ-сотрудников и по 10 сценариев на каждого, на русском и английском (схема — nr-page/docs/CONTENT-GUIDE.md). Здесь из них
собирается компактный индекс для поиска на сайте и ленты кейсов на слайде «Кейсы»:

  assets/cases/ru.json, assets/cases/en.json —
    {"v": 1, "depts": [[id, название, значок]], "emp": {n: [символ, название, путь страницы на neuronium.ai, отдел]},
     "ind": {сфера: название}, "top": [id …], "cases": [[id, n, сфера, размер, заголовок, кто, проблема, [3 шага], итог, запрос, [теги]]]}
  index.html — ленты задач на слайде «Кейсы» между <!-- cases:mq:start --> и <!-- cases:mq:end -->, английские тексты лент — между
    /* cases:mq-en:start */ и /* cases:mq-en:end */.

Запуск: python3 tools/build_cases.py [--src ../nr-page/src/data/content]
Проверка: python3 tools/build_cases.py --check (ничего не пишет; падает, если индекс или ленты разошлись с базой).
"""
import argparse, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPTS = ['management', 'hr', 'marketing', 'smm', 'sales', 'support', 'analytics', 'design', 'development', 'engineering']
DEPT_NAMES = {
    'ru': ['Менеджмент', 'HR', 'Маркетинг', 'SMM', 'Продажи', 'Поддержка', 'Аналитика', 'Дизайн', 'Разработка', 'Инжиниринг'],
    'en': ['Management', 'HR', 'Marketing', 'SMM', 'Sales', 'Support', 'Analytics', 'Design', 'Development', 'Engineering'],
}
DEPT_ICON = {'management': 'fa-sitemap', 'hr': 'fa-user-plus', 'marketing': 'fa-bullhorn', 'smm': 'fa-hashtag', 'sales': 'fa-handshake',
             'support': 'fa-headset', 'analytics': 'fa-chart-line', 'design': 'fa-pen-nib', 'development': 'fa-code', 'engineering': 'fa-server'}
INDUSTRIES = {
    'saas': ('SaaS и IT-продукты', 'SaaS and software'), 'ecommerce': ('Интернет-магазины', 'E-commerce'), 'retail': ('Розница', 'Retail'),
    'agency': ('Агентства', 'Agencies'), 'consulting': ('Консалтинг и услуги', 'Consulting and services'), 'finance': ('Финансы и бухгалтерия', 'Finance and accounting'),
    'healthcare': ('Медицина и клиники', 'Healthcare and clinics'), 'education': ('Образование', 'Education'), 'manufacturing': ('Производство', 'Manufacturing'),
    'logistics': ('Логистика', 'Logistics'), 'realestate': ('Недвижимость и стройка', 'Real estate and construction'),
    'hospitality': ('Рестораны и гостиницы', 'Restaurants and hotels'), 'legal': ('Юристы', 'Legal'), 'media': ('Медиа и блогеры', 'Media and creators'),
    'recruiting': ('Рекрутинг', 'Recruiting'), 'services': ('Салоны, фитнес, сервис', 'Salons, fitness, local services'),
}
MQ_START, MQ_END = '<!-- cases:mq:start -->', '<!-- cases:mq:end -->'
EN_START, EN_END = '/* cases:mq-en:start */', '/* cases:mq-en:end */'


def slug(name):
    """Адрес страницы ИИ-сотрудника на neuronium.ai — как id функции в реестре продукта (nr/registry/modules.json): kebab-case имени."""
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def load(src):
    feats, cases = {}, []
    for d in DEPTS:
        ff, cf = os.path.join(src, 'features', d + '.json'), os.path.join(src, 'cases', d + '.json')
        if not os.path.exists(ff) or not os.path.exists(cf):
            continue
        for f in json.load(open(ff, encoding='utf-8')):
            feats[f['n']] = dict(f, dept=d)
        for c in json.load(open(cf, encoding='utf-8')):
            cases.append(c)
    return feats, cases


def emp_path(f):
    # у «Управления знаниями» своя страница; у остальных — /ai-employees/<id>/
    return '/knowledge-management/' if f['n'] == 1 else '/ai-employees/%s/' % slug(f['en']['name'])


def index(feats, cases, lang):
    li = 0 if lang == 'ru' else 1
    present = [d for d in DEPTS if any(f['dept'] == d for f in feats.values())]
    out = {
        'v': 1,
        'depts': [[d, DEPT_NAMES[lang][DEPTS.index(d)], DEPT_ICON[d]] for d in present],
        'emp': {str(n): [f['symbol'], f[lang]['name'], emp_path(f), f['dept']] for n, f in sorted(feats.items())},
        'ind': {k: v[li] for k, v in INDUSTRIES.items()},
        'top': top(feats, cases),
        'cases': [[c['id'], c['n'], c['industry'], c['size'], c[lang]['title'], c[lang]['who'], c[lang]['problem'], c[lang]['steps'],
                   c[lang]['outcome'], c[lang]['ask'], c[lang]['tags']] for c in cases if c['n'] in feats],
    }
    return out


def top(feats, cases):
    """Подборка без запроса: по три кейса на отдел — разные ИИ-сотрудники и разные сферы, вперемешку по отделам."""
    per = {}
    for c in cases:
        if c['n'] not in feats:
            continue
        d = feats[c['n']]['dept']
        per.setdefault(d, [])
        used_n, used_i = {x['n'] for x in per[d]}, {x['industry'] for x in per[d]}
        if len(per[d]) < 3 and c['n'] not in used_n and c['industry'] not in used_i:
            per[d].append(c)
    rounds = []
    for k in range(3):
        for d in DEPTS:
            if d in per and len(per[d]) > k:
                rounds.append(per[d][k]['id'])
    return rounds


def marquee(feats, cases):
    """Ленты задач на слайде «Кейсы» (владелец 02.12, вечер: «как было до этого — в 2 ряда, по 2 строки, карточка с иконкой белой без
    фона, их можно нажимать, и они идут — куча таких, и нет тайтла никакого»): две бегущие строки по 15 карточек — задача так, как её
    сказал бы человек (заголовок кейса, до 58 знаков по-русски и 60 по-английски; не влезает — шрифт карточки чуть меньше, fitOne, чтобы влезла в две строки), значок отдела; без подписи
    отдела. По три задачи на отдел — разные ИИ-сотрудники и сферы, вперемешку. Нажатие открывает кейс (решение и итог).
    Английский — в MQ_EN (mq.N)."""
    per = {}
    for c in cases:
        if c['n'] not in feats or len(c['ru']['title']) > 58 or len(c['en']['title']) > 60:
            continue
        d = feats[c['n']]['dept']
        got = per.setdefault(d, [])
        if len(got) < 3 and c['n'] not in {x['n'] for x in got} and c['industry'] not in {x['industry'] for x in got}:
            got.append(c)
    picks = [per[d][k] for k in range(3) for d in DEPTS if d in per and len(per[d]) > k]
    half = (len(picks) + 1) // 2
    rows, en = [], []
    for r, part in enumerate((picks[:half], picks[half:])):
        cards = []
        for c in part:
            k = picks.index(c) + 1
            cards.append('          <a class="mc" href="#cases" data-case="%s"><i class="fa-solid %s" aria-hidden="true"></i><span data-i18n="mq.%d">%s</span></a>'
                         % (c['id'], DEPT_ICON[feats[c['n']]['dept']], k, html.escape(c['ru']['title'], quote=False)))
            en.append("'mq.%d': %s" % (k, json.dumps(c['en']['title'], ensure_ascii=False)))
        rows.append('        <div class="mq-row%s"><div class="mq-track">\n%s\n        </div></div>' % (' rev' if r else '', '\n'.join(cards)))
    return '\n' + '\n'.join(rows) + '\n', '\n  var MQ_EN = { ' + ', '.join(en) + ' };\n  '


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=os.path.join(ROOT, '..', 'nr-page', 'src', 'data', 'content'))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    feats, cases = load(a.src)
    if not feats:
        sys.exit('✗ no content in %s' % a.src)
    os.makedirs(os.path.join(ROOT, 'assets', 'cases'), exist_ok=True)
    problems = []
    for lang in ('ru', 'en'):
        data = json.dumps(index(feats, cases, lang), ensure_ascii=False, separators=(',', ':'))
        path = os.path.join(ROOT, 'assets', 'cases', lang + '.json')
        if a.check:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != data:
                problems.append(path)
        else:
            open(path, 'w', encoding='utf-8').write(data)
    page = os.path.join(ROOT, 'index.html')
    s = open(page, encoding='utf-8').read()
    mq, en = marquee(feats, cases)
    a1, b1 = s.index(MQ_START) + len(MQ_START), s.index(MQ_END)
    a2, b2 = s.index(EN_START) + len(EN_START), s.index(EN_END)
    new = s[:a1] + mq + s[b1:a2] + en + s[b2:]
    if a.check:
        if new != s:
            problems.append(page)
        if problems:
            sys.exit('✗ out of date (run python3 tools/build_cases.py): ' + ', '.join(problems))
        print('CASES OK — %d AI employees, %d cases' % (len(feats), len(cases)))
        return
    open(page, 'w', encoding='utf-8').write(new)
    print('✓ %d AI employees, %d cases → assets/cases/{ru,en}.json, task marquee in index.html' % (len(feats), len(cases)))


if __name__ == '__main__':
    main()

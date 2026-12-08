#!/usr/bin/env python3
"""Страницы кейсов для поисковиков (FR-SITE287; владелец 07.12: «как сделать, чтобы эти все кейсы индексировались»).

Кейсы на главной живут в оверлее и подгружаются скриптом из assets/cases/{ru,en}.json, поэтому поисковик видит одну главную,
а не 1000 сценариев. Здесь у каждого сценария — своя статическая страница на двух языках: весь текст кейса в HTML, свой <title>,
описание, canonical, hreflang, разметка schema.org; у каждого языка — оглавление со ссылками на все кейсы; на весь сайт — карта
sitemap.xml и robots.txt со ссылкой на неё.

    python3 tools/build_case_pages.py           # пишет cases/, sitemap.xml, robots.txt
    python3 tools/build_case_pages.py --check   # ничего не пишет; падает, если страницы разошлись с assets/cases/*.json

Источник — assets/cases/{ru,en}.json (их собирает tools/build_cases.py из andre-ai-cases и в конце вызывает этот скрипт), так что
страницы пересобираются и без репозитория сценариев. Адреса — как у биографии и юридических страниц: английский в корне раздела,
русский — в ru/:
  /cases/                 /cases/ru/                 — оглавление: сегмент → вид бизнеса → значок и заголовок кейса;
  /cases/<id>/            /cases/ru/<id>/            — кейс (id — m09-03: вид бизнеса m09, сценарий 03).
Страницы руками не правятся: тексты кейсов — в andre-ai-cases и tools/cases/en, подписи и вёрстка — здесь.
"""
import argparse, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://andre.technology'
EMAIL = 'admin@andre.technology'
LOGO = 'https://i.ibb.co/gn7SmgY/866f2500-dd81-4d09-8c0f-2b55c25a3464-removalai-preview.png'
OG = SITE + '/assets/og/andre-ai-technologies.png'
DIAG = {'ru': 'https://maturity.andre.technology/?lang=ru', 'en': 'https://maturity.andre.technology/'}
CASE_ID = re.compile(r'^(?:s|m|sm|md|lg)\d{2}-\d{2}$')
# карта сайта: собранные страницы, у которых свой адрес и canonical на себя; главная — одна (у неё язык в ?lang=)
PAGES = ['/', '/about/', '/about/ru/', '/ai-strategy/', '/ai-strategy/ru/', '/privacy/', '/privacy/ru/', '/terms/', '/terms/ru/']

UI = {
    'ru': {
        'home': 'На главную', 'cases': 'Кейсы', 'crumb_home': 'Главная',
        'title': '{t} — кейс ИИ-трансформации | Andre AI',
        'hub_title': '1000 кейсов ИИ-трансформации для бизнеса | Andre AI Technologies',
        'hub_h1': '1000 кейсов ИИ-трансформации',
        'hub_lead': 'Как бизнес передаёт рутину ИИ-агентам и растёт без роста штата: 100 видов бизнеса — от одного человека до '
                    'крупных компаний, по 10 сценариев на каждый. Компании — собирательные примеры, цифры — оценка для такого бизнеса.',
        'ph': 'Опишите вашу задачу', 'search': 'Поиск кейсов',
        'none': 'Такого кейса пока нет — напишите Андрею, разберём вашу задачу.', 'write': 'Написать',
        'how': 'Как это делают ИИ-агенты', 'hum': 'Что остаётся человеку', 'was': 'Как было', 'sys': 'Системы',
        'note': 'Типовой сценарий: компания — собирательный пример, цифры — оценка для такого бизнеса. Функция —',
        'cta': 'Начать с бесплатной диагностики', 'talk': 'Обсудить такой процесс',
        'rel': 'Ещё для этого бизнеса', 'all': 'Все 1000 кейсов',
        'copy': '2026 © Andre AI Technologies LTD', 'privacy': 'Политика конфиденциальности', 'terms': 'Условия использования',
    },
    'en': {
        'home': 'Home', 'cases': 'Cases', 'crumb_home': 'Home',
        'title': '{t} — AI transformation case | Andre AI',
        'hub_title': '1,000 AI transformation cases for business | Andre AI Technologies',
        'hub_h1': '1,000 AI transformation cases',
        'hub_lead': 'How businesses hand routine work to AI agents and grow without growing headcount: 100 kinds of business — from '
                    'one-person to large companies, 10 scenarios each. The companies are composite examples, the numbers are '
                    'estimates for this kind of business.',
        'ph': 'Describe your task', 'search': 'Search cases',
        'none': 'No such case yet — message Andre and we’ll work through your task.', 'write': 'Write',
        'how': 'How AI agents do it', 'hum': 'What stays with people', 'was': 'How it was', 'sys': 'Systems',
        'note': 'A typical scenario: the company is a composite example, the numbers are estimates for this kind of business. Function:',
        'cta': 'Start with the free assessment', 'talk': 'Discuss this process',
        'rel': 'More for this business', 'all': 'All 1,000 cases',
        'copy': '2026 © Andre AI Technologies LTD', 'privacy': 'Privacy Policy', 'terms': 'Terms of Use',
    },
}


def hub(lang):
    return '/cases/ru/' if lang == 'ru' else '/cases/'


def path(lang, cid):
    return hub(lang) + cid + '/'


def legal(lang, kind):
    return '/%s/%s' % (kind, 'ru/' if lang == 'ru' else '')


def home(lang):
    return '/?lang=' + lang


def e(s):
    return html.escape(s, quote=True)


def ld(obj):
    # «</» внутри JSON закрыл бы <script>
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


HEAD = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#050505">
<meta name="color-scheme" content="dark">
<!-- FR-SITE287: собрано tools/build_case_pages.py из assets/cases/{lang}.json — правьте их, не этот файл -->
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}{path}">
<link rel="alternate" hreflang="en" href="{site}{path_en}">
<link rel="alternate" hreflang="ru" href="{site}{path_ru}">
<link rel="alternate" hreflang="x-default" href="{site}{path_en}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{site}{path}">
<meta property="og:site_name" content="Andre AI Technologies">
<meta property="og:locale" content="{locale}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css" media="print" onload="this.media='all';this.onload=null">
<noscript><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.2/css/all.min.css"></noscript>
<link rel="stylesheet" href="/cases/cases.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<header class="hdr">
  <a class="logo" href="{home}" aria-label="Andre AI Technologies"><img src="{logo}" alt="AIT" width="42" height="42"></a>
  <nav class="hdr-r">
    <a href="{hub}"{hub_on}>{ui_cases}</a>
    <a href="{home}">{ui_home}</a>
    <span class="lang-switch"><a class="{en_on}" data-lang="en" href="{path_en}" hreflang="en">EN</a><span>|</span><a class="{ru_on}" data-lang="ru" href="{path_ru}" hreflang="ru">RU</a></span>
  </nav>
</header>
"""

FOOT = """<footer class="foot">
  <span>{copy}</span>
  <a href="{privacy_href}">{privacy}</a>
  <a href="{terms_href}">{terms}</a>
  <a href="mailto:{email}">{email}</a>
</footer>
<script>
  /* язык страницы запоминается для главной, биографии и курса — общий ключ ait_lang (как у юридических страниц, FR-SITE96) */
  try {{ localStorage.setItem('ait_lang', '{lang}'); }} catch (e) {{}}
</script>{script}
</body>
</html>
"""

# поиск по оглавлению: каждое слово запроса — начало слова в заголовке или в названии и примерах вида бизнеса
SEARCH_JS = """
<script>
(function () {
  var inp = document.getElementById('cq'), none = document.getElementById('cnone'), subs = [].slice.call(document.querySelectorAll('.cs-sub')),
      segs = [].slice.call(document.querySelectorAll('.cs-seg'));
  function norm(s) { return (s || '').toLowerCase().replace(/ё/g, 'е').replace(/[^0-9a-zа-я%]+/g, ' ').trim(); }
  subs.forEach(function (s) { s._k = ' ' + norm(s.getAttribute('data-k')); [].forEach.call(s.querySelectorAll('li'), function (li) { li._t = ' ' + norm(li.textContent); }); });
  function run() {
    var ws = norm(inp.value).split(' ').filter(function (w) { return w.length > 1; }), any = false;
    /* окончание не мешает: «стоматологии» находит «стоматология» — сравниваем начало слова без последних букв */
    ws = ws.map(function (w) { return ' ' + (w.length > 5 ? w.slice(0, w.length - 2) : w); });
    subs.forEach(function (s) {
      var n = 0;
      [].forEach.call(s.querySelectorAll('li'), function (li) {
        var ok = ws.every(function (w) { return li._t.indexOf(w) >= 0 || s._k.indexOf(w) >= 0; });
        li.hidden = !ok; if (ok) n++;
      });
      s.hidden = !n; if (n) any = true;
    });
    segs.forEach(function (g) { g.hidden = !g.querySelector('.cs-sub:not([hidden])'); });
    none.hidden = any;
  }
  var t = 0;
  inp.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 90); });
  document.getElementById('cform').addEventListener('submit', function (ev) { ev.preventDefault(); run(); });
})();
</script>"""

CSS = """/* FR-SITE287: страницы кейсов и оглавление; собрано tools/build_case_pages.py — правьте там, не здесь.
   Цвета, шрифт, шапка и подвал — как у юридических страниц (FR-SITE96), карточка кейса — как кейс в оверлее главной (FR-SITE286). */
:root { --bg: #050505; --tx: #E5E7EB; --tx2: #cbd5e1; --tx3: #94a3b8; --line: rgba(255,255,255,0.12); --p: #8854F3; --p2: #a071ff; --o: #F97316; --o2: #ff8a33; }
*, *::before, *::after { box-sizing: border-box; }
html { background: var(--bg); color-scheme: dark; -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--tx); font: 15px/1.7 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; -webkit-font-smoothing: antialiased; }
a { color: var(--p2); text-decoration: none; } a:hover { color: #fff; }
::selection { background: var(--p); color: #fff; }
[hidden] { display: none !important; }
.hdr { position: sticky; top: 0; z-index: 5; display: flex; align-items: center; justify-content: space-between; gap: 1rem; padding: 0.9rem clamp(16px, 4vw, 48px);
  background: rgba(5,5,5,0.82); -webkit-backdrop-filter: blur(14px); backdrop-filter: blur(14px); border-bottom: 1px solid var(--line); }
.logo img { display: block; width: 2.6rem; height: 2.6rem; object-fit: contain; }
.hdr-r { display: flex; align-items: center; gap: clamp(0.8rem, 3vw, 1.4rem); font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; }
.hdr-r a { color: var(--tx3); } .hdr-r a:hover, .hdr-r a.on { color: #fff; }
.lang-switch { display: flex; gap: 0.35rem; align-items: center; } .lang-switch span { color: rgba(255,255,255,0.25); }
main { max-width: 46rem; margin: 0 auto; padding: clamp(1.6rem, 6vw, 3.6rem) clamp(16px, 4vw, 24px) 3rem; }
.crumbs { margin: 0 0 1.4rem; font-size: 11px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx3); }
.crumbs a { color: var(--tx3); } .crumbs a:hover { color: #fff; } .crumbs span { margin: 0 0.45rem; color: rgba(255,255,255,0.25); }
h1 { margin: 0.5rem 0 0.7rem; font-size: clamp(24px, 4.6vw, 34px); line-height: 1.2; font-weight: 800; color: #fff; text-wrap: balance; }
.who { margin: 0; font-size: 12px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--tx3); }
.co { margin: 0; font-size: 14px; line-height: 1.55; color: var(--tx2); }
.kpi { display: flex; flex-direction: column; gap: 0.35rem; margin: 1.1rem 0 0.2rem; padding: 0.9rem 1.1rem; border-radius: 14px; border: 1px solid var(--line); background: rgba(255,255,255,0.035); }
.kl { font-size: 11px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx3); }
.vv { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.2rem 0.7rem; font-size: clamp(20px, 3.6vw, 26px); font-weight: 800; color: #fff; }
.vv s { font-weight: 600; color: var(--tx3); text-decoration-color: rgba(148,163,184,0.6); }
.vv i { font-size: 0.75em; color: var(--tx3); }
.vv em { font-style: normal; color: var(--o2); }
h2 { margin: 1.8rem 0 0.7rem; font-size: 11px; font-weight: 500; letter-spacing: 0.16em; text-transform: uppercase; color: var(--p2); }
.out { margin: 0; padding: 1rem 1.1rem; border-radius: 14px; border-left: 2px solid var(--o2); background: rgba(249,115,22,0.07); font-size: 15px; line-height: 1.6; color: #fff; }
.ag { list-style: none; margin: 0.7rem 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 0.45rem; }
.ag li { display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.45rem 0.8rem; border-radius: 999px; border: 1px solid rgba(136,84,243,0.45); background: rgba(136,84,243,0.12); font-size: 13px; line-height: 1.3; color: #fff; }
.ag i { color: var(--p2); font-size: 12px; }
.sys { margin: 0.7rem 0 0; font-size: 13px; line-height: 1.6; color: var(--tx3); }
.prob { margin: 0 0 1rem; font-size: 16px; line-height: 1.65; color: var(--tx2); }
.qq { margin: 0 0 0.6rem; font-size: 16px; line-height: 1.55; font-weight: 600; color: #fff; }
.note { margin: 0.4rem 0 0; font-size: 12px; line-height: 1.6; color: var(--tx3); }
.act { display: flex; flex-wrap: wrap; align-items: center; gap: 0.8rem 1.4rem; margin-top: 1.8rem; }
.btn { display: inline-flex; align-items: center; gap: 0.6rem; padding: 0.85rem 1.4rem; border-radius: 999px; background: #fff; color: #050505; font-size: 13px; font-weight: 700;
  transition: background-color 0.2s, box-shadow 0.2s; }
.btn:hover { color: #050505; box-shadow: 0 0 0 3px rgba(160,113,255,0.45); }
.link { display: inline-flex; align-items: center; gap: 0.5rem; font-size: 12px; color: var(--tx2); }
.list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr); gap: 0.5rem; }
.list a { display: flex; align-items: center; gap: 0.9rem; padding: 0.85rem 1.1rem; border-radius: 16px; border: 1px solid var(--line);
  background: linear-gradient(160deg, rgba(255,255,255,0.05), rgba(255,255,255,0.012)); color: #fff; font-size: 14px; line-height: 1.4; transition: border-color 0.2s; }
.list a:hover { border-color: rgba(160,113,255,0.6); }
.list i { flex: 0 0 auto; width: 1.3rem; text-align: center; font-size: 16px; color: #fff; }
.more { display: inline-flex; align-items: center; gap: 0.5rem; margin-top: 1.4rem; font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; }
.hub-h1 { margin: 0 0 0.8rem; font-size: clamp(26px, 5vw, 40px); line-height: 1.15; text-transform: uppercase; letter-spacing: -0.01em;
  background: linear-gradient(100deg, #ff8a33 0%, #a071ff 80%); -webkit-background-clip: text; background-clip: text; color: transparent; }
.lead { margin: 0 0 1.6rem; font-size: 15px; color: var(--tx2); }
.cform { position: sticky; top: 4.6rem; z-index: 4; margin: 0 0 1.4rem; padding: 0.4rem 0; background: var(--bg); }
.cform input { width: 100%; padding: 0.9rem 1.1rem 0.9rem 2.8rem; border-radius: 999px; border: 1px solid var(--line); background: rgba(255,255,255,0.04) no-repeat 1.1rem 50% / 1rem
  url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2.4'%3E%3Ccircle cx='10.5' cy='10.5' r='7'/%3E%3Cpath d='m16 16 5 5'/%3E%3C/svg%3E");
  color: #fff; font: 15px 'JetBrains Mono', ui-monospace, monospace; outline: none; }
.cform input:focus { border-color: rgba(160,113,255,0.7); }
.cs-seg > h2 { margin: 2.4rem 0 0.2rem; font-size: 13px; color: #fff; font-weight: 800; }
.cs-sub h3 { margin: 1.4rem 0 0.2rem; font-size: 15px; line-height: 1.4; color: #fff; }
.cs-sub .ex { margin: 0 0 0.7rem; font-size: 12px; line-height: 1.55; color: var(--tx3); }
.cnone { color: var(--tx2); } .cnone a { margin-left: 0.4rem; }
.foot { max-width: 46rem; margin: 0 auto; padding: 1.6rem clamp(16px, 4vw, 24px) 2.6rem; border-top: 1px solid var(--line); display: flex; flex-wrap: wrap; gap: 0.6rem 1.6rem;
  font-size: 11.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx3); }
.foot a { color: var(--tx3); } .foot a:hover { color: #fff; }
@media (prefers-reduced-motion: reduce) { .btn, .list a { transition: none; } }
"""


def load():
    out = {}
    for lang in ('ru', 'en'):
        d = json.load(open(os.path.join(ROOT, 'assets', 'cases', lang + '.json'), encoding='utf-8'))
        d['fnBy'] = {f[0]: f for f in d['funcs']}
        d['segBy'] = {g[0]: g for g in d['segs']}
        d['byId'] = {c[0]: c for c in d['cases']}
        out[lang] = d
    return out


def sub_of(cid):
    return cid.split('-')[0]


def seg_of(cid):
    return re.sub(r'\d', '', sub_of(cid))


def head(lang, title, desc, p_en, p_ru, og_type, ld_obj, hub_on=False, og_title=None):
    ui = UI[lang]
    return HEAD.format(
        lang=lang, title=e(title), desc=e(desc), site=SITE, path=p_ru if lang == 'ru' else p_en, path_en=p_en, path_ru=p_ru,
        og_type=og_type, locale='ru_RU' if lang == 'ru' else 'en_US', og_title=e(og_title or title), og=OG, ld=ld(ld_obj),
        home=home(lang), logo=LOGO, hub=hub(lang), hub_on=' class="on"' if hub_on else '', ui_cases=ui['cases'], ui_home=ui['home'],
        en_on='on' if lang == 'en' else '', ru_on='on' if lang == 'ru' else '')


def foot(lang, script=''):
    ui = UI[lang]
    return FOOT.format(copy=ui['copy'], privacy_href=legal(lang, 'privacy'), privacy=ui['privacy'], terms_href=legal(lang, 'terms'),
                       terms=ui['terms'], email=EMAIL, lang=lang, script=script)


def card(lang, d, c):
    return ('    <li><a href="%s"><i class="fa-solid %s" aria-hidden="true"></i><span>%s</span></a></li>'
            % (path(lang, c[0]), d['fnBy'][c[1]][3], e(c[2])))


def crumbs_ld(lang, items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        dict({'@type': 'ListItem', 'position': i + 1, 'name': n}, **({'item': SITE + u} if u else {})) for i, (n, u) in enumerate(items)]}


def case_page(lang, d, c):
    ui, cid = UI[lang], c[0]
    f, g, sb = d['fnBy'][c[1]], d['segBy'][seg_of(cid)], d['subs'][sub_of(cid)]
    url = SITE + path(lang, cid)
    graph = {'@context': 'https://schema.org', '@graph': [
        crumbs_ld(lang, [('Andre AI Technologies', '/'), (ui['cases'], hub(lang)), (sb[0], hub(lang) + '#' + sub_of(cid)), (c[2], None)]),
        {'@type': 'Article', 'headline': c[2], 'description': c[15], 'inLanguage': lang, 'url': url, 'mainEntityOfPage': url,
         'image': OG, 'articleSection': sb[0],
         'author': {'@type': 'Person', 'name': 'Andre Kuzminykh', 'url': SITE + '/about/' + ('ru/' if lang == 'ru' else '')},
         'publisher': {'@type': 'Organization', 'name': 'Andre AI Technologies', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'}}},
    ]}
    rel = [x for x in d['cases'] if sub_of(x[0]) == sub_of(cid) and x[0] != cid]
    rel.sort(key=lambda x: x[0])
    body = [
        '<main class="case">',
        '  <nav class="crumbs" aria-label="breadcrumbs"><a href="%s">%s</a><span>/</span><a href="%s">%s</a><span>/</span><a href="%s#%s">%s</a></nav>'
        % (home(lang), ui['crumb_home'], hub(lang), ui['cases'], hub(lang), sub_of(cid), e(sb[0])),
        '  <p class="who">%s · %s · %s</p>' % (e(g[1]), e(g[2]), e(sb[0])),
        '  <h1>%s</h1>' % e(c[2]),
        '  <p class="co">%s · %s</p>' % (e(c[4]), e(c[5])),
        '  <div class="kpi"><span class="kl">%s</span><div class="vv"><s>%s</s><i class="fa-solid fa-arrow-right" aria-hidden="true"></i><em>%s</em></div></div>'
        % (e(c[11]), e(c[12]), e(c[13])),
        '  <h2>%s</h2>' % ui['how'],
        '  <p class="out">%s</p>' % e(c[7]),
        '  <ul class="ag">\n%s\n  </ul>' % '\n'.join('    <li><i class="fa-solid fa-robot" aria-hidden="true"></i><span>%s</span></li>' % e(a) for a in c[9]),
        '  <p class="sys">%s: %s</p>' % (ui['sys'], e(c[10])),
        '  <h2>%s</h2>' % ui['hum'],
        '  <p class="prob">%s</p>' % e(c[8]),
        '  <h2>%s</h2>' % ui['was'],
        '  <p class="qq">%s</p>' % e(c[3]),
        '  <p class="prob">%s</p>' % e(c[6]),
        '  <p class="note">%s %s.</p>' % (e(ui['note']), e(f[2])),
        '  <div class="act"><a class="btn" href="%s"><span>%s</span><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>'
        '<a class="link" href="/?lang=%s&amp;ask=%s#cases"><span>%s</span><i class="fa-regular fa-paper-plane" aria-hidden="true"></i></a></div>'
        % (DIAG[lang], ui['cta'], lang, cid, ui['talk']),
    ]
    if rel:
        body += ['  <h2>%s</h2>' % ui['rel'], '  <ul class="list">', '\n'.join(card(lang, d, x) for x in rel), '  </ul>']
    body += ['  <a class="more" href="%s">%s <i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>' % (hub(lang), ui['all']), '</main>']
    return (head(lang, ui['title'].format(t=c[2]), c[15], path('en', cid), path('ru', cid), 'article', graph, og_title=c[2])
            + '\n'.join(body) + '\n' + foot(lang))


def hub_page(lang, d):
    ui = UI[lang]
    graph = {'@context': 'https://schema.org', '@graph': [
        crumbs_ld(lang, [('Andre AI Technologies', '/'), (ui['cases'], None)]),
        {'@type': 'CollectionPage', 'name': ui['hub_h1'], 'description': ui['hub_lead'], 'inLanguage': lang, 'url': SITE + hub(lang)},
    ]}
    by_sub = {}
    for c in d['cases']:
        by_sub.setdefault(sub_of(c[0]), []).append(c)
    body = [
        '<main class="hub">',
        '  <h1 class="hub-h1">%s</h1>' % ui['hub_h1'],
        '  <p class="lead">%s</p>' % e(ui['hub_lead']),
        '  <form class="cform" id="cform" role="search"><input id="cq" type="search" autocomplete="off" enterkeyhint="search" placeholder="%s" aria-label="%s"></form>'
        % (e(ui['ph']), e(ui['search'])),
        '  <p class="cnone" id="cnone" hidden>%s<a href="/?lang=%s&amp;ask=1#cases">%s</a></p>' % (e(ui['none']), lang, ui['write']),
    ]
    for g in d['segs']:
        codes = sorted(k for k in by_sub if seg_of(k + '-') == g[0])
        if not codes:
            continue
        body.append('  <section class="cs-seg" id="seg-%s">' % g[0])
        body.append('  <h2>%s · %s</h2>' % (e(g[1]), e(g[2])))
        for code in codes:
            name, ex = d['subs'][code]
            body.append('  <section class="cs-sub" id="%s" data-k="%s">' % (code, e(name + ' ' + ex)))
            body.append('  <h3>%s</h3>' % e(name))
            body.append('  <p class="ex">%s</p>' % e(ex))
            body.append('  <ul class="list">\n%s\n  </ul>' % '\n'.join(card(lang, d, c) for c in sorted(by_sub[code], key=lambda c: c[0])))
            body.append('  </section>')
        body.append('  </section>')
    body.append('</main>')
    return head(lang, ui['hub_title'], ui['hub_lead'], hub('en'), hub('ru'), 'website', graph, hub_on=True) + '\n'.join(body) + '\n' + foot(lang, SEARCH_JS)


def sitemap(data):
    urls = PAGES + [hub('en'), hub('ru')]
    for c in data['en']['cases']:
        urls.append(path('en', c[0]))
    for c in data['ru']['cases']:
        urls.append(path('ru', c[0]))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + ''.join('  <url><loc>%s%s</loc></url>\n' % (SITE, u) for u in urls) + '</urlset>\n')


ROBOTS = """# FR-SITE287: the site is open to search engines; sources and notes for developers are not pages
User-agent: *
Disallow: /build/
Disallow: /tools/
Disallow: /tests/
Disallow: /*.md$

Sitemap: %s/sitemap.xml
""" % SITE


def outputs():
    data = load()
    out = {'cases/cases.css': CSS, 'sitemap.xml': sitemap(data), 'robots.txt': ROBOTS}
    for lang, d in data.items():
        out[hub(lang).strip('/') + '/index.html'] = hub_page(lang, d)
        for c in d['cases']:
            out[path(lang, c[0]).strip('/') + '/index.html'] = case_page(lang, d, c)
    return out


def stale(out):
    """Папки кейсов, которых больше нет в индексе (сценарий удалили или переименовали)."""
    gone = []
    for base in ('cases', os.path.join('cases', 'ru')):
        full = os.path.join(ROOT, base)
        if not os.path.isdir(full):
            continue
        for name in sorted(os.listdir(full)):
            rel = os.path.join(base, name, 'index.html').replace(os.sep, '/')
            if CASE_ID.match(name) and rel not in out:
                gone.append(os.path.join(base, name))
    return gone


def build(check=False):
    """Пишет страницы (или, с check, только сравнивает); возвращает список расхождений и число страниц кейсов."""
    out = outputs()
    problems = []
    for rel, text in sorted(out.items()):
        p = os.path.join(ROOT, rel)
        cur = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if cur == text:
            continue
        if check:
            problems.append(rel)
        else:
            os.makedirs(os.path.dirname(p) or ROOT, exist_ok=True)
            open(p, 'w', encoding='utf-8').write(text)
    for rel in stale(out):
        if check:
            problems.append(rel + ' (stale)')
        else:
            shutil.rmtree(os.path.join(ROOT, rel))
    n = sum(1 for k in out if k.count('/') >= 2 and CASE_ID.match(k.split('/')[-2]))
    return problems, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    problems, n = build(a.check)
    if a.check:
        if problems:
            sys.exit('✗ case pages out of date (run python3 tools/build_case_pages.py): %s'
                     % ', '.join(problems[:12]) + (' …' if len(problems) > 12 else ''))
        print('CASE PAGES OK — %d case pages, 2 hubs, sitemap.xml, robots.txt' % n)
        return
    print('✓ %d case pages → cases/, hubs, sitemap.xml, robots.txt' % n)


if __name__ == '__main__':
    main()

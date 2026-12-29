#!/usr/bin/env python3
"""Страницы кейсов для поисковиков (FR-SITE287; владелец 07.12: «как сделать, чтобы эти все кейсы индексировались»).

Кейсы на главной живут в оверлее и подгружаются скриптом из assets/cases/{ru,en}.json, поэтому поисковик видит одну главную,
а не 1000 сценариев. Здесь у каждого сценария — своя статическая страница на двух языках: весь текст кейса в HTML, свой <title>,
описание, canonical, hreflang, разметка schema.org; у каждого языка — оглавление со ссылками на все кейсы; на весь сайт — карта
sitemap.xml и robots.txt со ссылкой на неё.

Страница минимальная (владелец 08.12 о хлебных крошках «Home / Cases / …»: «вот это не надо и всё остальное подобное не надо — это
нейрослоп — надо минималистично, и чтобы на каждой странице с кейсами можно было листать другие кейсы, в том числе похожие сначала,
в конце до оффера, горизонтально, и поиск сверху оставь по кейсам»): шапка — логотип и EN | RU; сверху — поиск по кейсам; кейс; в конце
перед кнопками — лента других кейсов вбок, сначала похожие (similar). Без крошек, строки «размер · люди · бизнес», подписей капсом,
ссылок в шапке и подвала.

    python3 tools/build_case_pages.py           # пишет cases/, sitemap.xml, robots.txt
    python3 tools/build_case_pages.py --check   # ничего не пишет; падает, если страницы разошлись с assets/cases/*.json

Источник — assets/cases/{ru,en}.json (их собирает tools/build_cases.py из andre-ai-cases и в конце вызывает этот скрипт), так что
страницы пересобираются и без репозитория сценариев. Адреса — как у биографии и юридических страниц: английский в корне раздела,
русский — в ru/:
  /cases/                 /cases/ru/                 — оглавление: вид бизнеса → значок и заголовок кейса; поиск (?q= — с запросом);
  /cases/<id>/            /cases/ru/<id>/            — кейс (id — m09-03: вид бизнеса m09, сценарий 03);
  /cases/search.json      /cases/ru/search.json      — маленький индекс для поиска со страницы кейса;
  /cases/cases.css, /cases/cases.js                  — общие стили и скрипт (поиск, стрелки ленты).
Страницы руками не правятся: тексты кейсов — в andre-ai-cases и tools/cases/en, подписи и вёрстка — здесь.

Кейс со схемой (FR-SITE288; владелец 09.12 о шаблоне andre-ai-cases reels/scrolly: «у всех должно быть так и может чуть получше выровнено»)
— страница-скроллителлинг: титул (заголовок «строка 1 / строка 2», хук, четыре итога «было → стало»), статья слева, справа — схема движка
рилса, которая проигрывается по блокам статьи, в конце — экран-оффер и лента похожих; поиск — в шапке. Пошаговые данные схем и посчитанное
движком — tools/cases/flow (их пишет tools/build_case_flows.py), стили и скрипт страницы — tools/cases/scrolly/page.{css,js} (копируются в
cases/scrolly/ рядом с движком reel.html и веб-схемой diagram.{js,css}). Кейс без данных схемы — прежняя страница.
"""
import argparse, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_case_flows as BF  # noqa: E402  схемы кейсов (FR-SITE288)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'cases', 'story'))
import story as SY  # noqa: E402  расчёты новой страницы кейса (FR-SITE352)

SITE = 'https://andre.technology'
LOGO = '/assets/ait-logo.png'   # значки и логотип — со своего домена: cdnjs и сторонний хостинг картинок в части сетей не открываются (FR-SITE11, FR-SITE326)
OG = SITE + '/assets/og/home-en.jpg'   # превью главной (FR-SITE307)
IMG_DIR = os.path.join(ROOT, 'assets', 'cases', 'img')   # картинки сценариев (FR-SITE289) — tools/build_case_images.py
THUMB_DIR = os.path.join(ROOT, 'assets', 'cases', 'thumb')   # их миниатюры для карточек (FR-SITE290)
DIAG = {'ru': 'https://maturity.andre.technology/?lang=ru', 'en': 'https://maturity.andre.technology/'}
# «Начать ИИ-трансформацию» и кнопка шапки — во вход стратегии, как на главной (FR-SITE306; владелец 13.12: «в стратегию пока веди»):
# с pkg продукт ведёт гостя во вход стратегии, а не в тест зрелости (FR-SITE140); pkg=interview — с бесплатного первого процесса,
# как обещает конец кейса, а не с окна оплаты (FR-SITE330)
ENTRY = {l: 'https://strategy.andre.technology/?pkg=interview&lang=' + l for l in ('ru', 'en')}
CASE_ID = re.compile(r'^(?:s|m|sm|md|lg)\d{2}-\d{2}$')
SEGS = ['s', 'm', 'sm', 'md', 'lg']
STRIP = 24  # кейсов в ленте «Похожие кейсы»: весь этот бизнес (9), дальше — та же задача у бизнеса близкого размера
# карта сайта: собранные страницы, у которых свой адрес и canonical на себя; главная — одна (у неё язык в ?lang=)
PAGES = ['/', '/about/', '/about/ru/', '/ai-strategy/', '/ai-strategy/ru/', '/privacy/', '/privacy/ru/', '/terms/', '/terms/ru/']

UI = {
    'ru': {
        'title': '{t} — кейс ИИ-трансформации | Andre AI',
        'hub_title': '1000 кейсов ИИ-трансформации для бизнеса | Andre AI Technologies',
        'hub_h1': '1000 кейсов ИИ-трансформации',
        'hub_desc': 'Как бизнес передаёт рутину ИИ-агентам и растёт без роста штата: 100 видов бизнеса — от одного человека до '
                    'крупных компаний, по 10 сценариев на каждый.',
        'ph': 'Опишите вашу задачу', 'search': 'Поиск кейсов', 'close': 'Закрыть поиск',
        'none': 'Такого кейса пока нет — напишите Андрею, разберём вашу задачу.', 'write': 'Написать Андрею',
        'how': 'Как это делают ИИ-агенты', 'hum': 'Что остаётся человеку', 'was': 'Как было', 'sys': 'Системы',
        'cta': 'Начать с бесплатной диагностики', 'talk': 'Обсудить такой процесс',
        'rel': 'Похожие кейсы', 'prev': 'Назад', 'next': 'Дальше',
        # страница-скроллителлинг (FR-SITE288)
        # кнопка шапки — как на главной (FR-SITE263): «ИИ-трансформация»; дефис обычный — неразрывного «‑» нет в JetBrains Mono,
        # он рисовался чужим шрифтом и надпись была неровной (владелец 11.12, FR-SITE300); перенос и так запрещён (.btn nowrap)
        'kicker': 'Кейс', 'read': 'Читать кейс', 'go': 'Начать ИИ-трансформацию', 'diag': 'ИИ-трансформация', 'up': 'Наверх', 'lang': 'Язык',
        'scheme': 'Схема процесса', 'frame': 'Схема процесса «было → стало»', 'was2': 'Как было', 'now': 'Как стало',
        'people': 'Что остаётся людям', 'total': 'Итог', 'agents': 'ИИ-агенты', 'nu': 'Нюанс',
        'overview': 'Итого в месяц — {h} работы людей и {m} стоимости труда. {k} — {v}.',
        'totals': '{k}: {a} → {b}. Людям нужно {h1} в месяц вместо {h0}, стоимость труда — {m1} вместо {m0}. ИИ-агенты делают {n} шагов.',
        # финал кейса — как главная (FR-SITE316; ред. 23.12 — FR-SITE328): «без роста штата», бесплатное начало и план ИИ-трансформации (ред. FR-SITE343)
        # бесплатны диагностика и первый процесс — как в ценах и на последнем экране главной (FR-SITE322; владелец 14.12: «бесплатный
        # первый процесс… должен быть написан, да, везде, где можно»)
        # перед тире — неразрывный пробел: на компьютере строка начиналась с «— ИИ-сотрудники…» (снимки 15.12)
        'offer': 'Масштабируйте бизнес без роста штата. Диагностика и первый процесс\u00a0— бесплатно, дальше\u00a0— план ИИ-трансформации под вашу компанию.',
        'by': '2026 &copy; Andre AI Technologies',
    },
    'en': {
        'title': '{t} — AI transformation case | Andre AI',
        'hub_title': '1,000 AI transformation cases for business | Andre AI Technologies',
        'hub_h1': '1,000 AI transformation cases',
        'hub_desc': 'How businesses hand routine work to AI agents and grow without growing headcount: 100 kinds of business — from '
                    'one-person to large companies, 10 scenarios each.',
        'ph': 'Describe your task', 'search': 'Search cases', 'close': 'Close search',
        'none': 'No such case yet — message Andre and we’ll work through your task.', 'write': 'Message Andre',
        'how': 'How AI agents do it', 'hum': 'What stays with people', 'was': 'How it was', 'sys': 'Systems',
        'cta': 'Start with the free assessment', 'talk': 'Discuss this process',
        'rel': 'Similar cases', 'prev': 'Back', 'next': 'Next',
        'kicker': 'Case', 'read': 'Read the case', 'go': 'Start AI transformation', 'diag': 'AI Transformation', 'up': 'Top', 'lang': 'Language',
        'scheme': 'Process diagram', 'frame': 'Process diagram: before → after', 'was2': 'How it was', 'now': 'How it works now',
        'people': 'What stays with people', 'total': 'Result', 'agents': 'AI agents', 'nu': 'The catch',
        'overview': 'In total — {h} of people’s work and {m} of labour a month. {k}: {v}.',
        'totals': '{k}: {a} → {b}. People need {h1} a month instead of {h0}, labour costs {m1} instead of {m0}. AI agents do {n} steps.',
        'offer': 'Scale your business, not your headcount. The assessment and your first process are free\u00a0— then an AI transformation plan built around your company.',
        'by': '2026 &copy; Andre AI Technologies',
    },
}


def hub(lang):
    return '/cases/ru/' if lang == 'ru' else '/cases/'


def path(lang, cid):
    return hub(lang) + cid + '/'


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
<meta property="og:image" content="{og}">{og_dim}
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/fa/css/all.min.css" media="print" onload="this.media='all';this.onload=null">
<noscript><link rel="stylesheet" href="/assets/fa/css/all.min.css"></noscript>
{css}
<script type="application/ld+json">{ld}</script>
</head>
<body>
"""
CSS_LINK = '<link rel="stylesheet" href="/cases/cases.css">'
# шапка: поиск по кейсам — всегда справа вверху, язык — списком (владелец 10.12: «Ru/En поле со списком», «поиск всегда справа
# вверху», FR-SITE291); как у страницы-скроллителлинга, только без кнопки — эта страница минимальная (владелец 08.12)
HDR = """<header class="hdr">
  <a class="logo" href="{home}" aria-label="Andre AI Technologies"><img src="{logo}" alt="AIT" width="42" height="42"></a>
  <div class="hdr-r">
    {qbtn}
    <div class="lang" id="lang"><button type="button" class="lang-b" id="lang-b" aria-haspopup="true" aria-expanded="false" aria-label="{lang_label}"><span>{cur}</span>{caret}</button><div class="lang-m" id="lang-m" hidden>{langs}</div></div>
  </div>
</header>
"""

# поиск (владелец 11.12, скрин строки «Опишите вашу задачу» в шапке кейса: «так не должно быть, просто иконка поиска и нажимаешь»;
# «когда поиск нажимаешь из статьи — в статью можно вернуться: уйти из поиска по крестику — и ты в статье»; «по два в ряд, а не три,
# и сам элемент поиска огромный — посмотри размеры в меню»): в шапке — одна лупа (без скрипта — ссылка на оглавление); нажал — окно
# поиска на весь экран, как на главной: строка размером с элементы шапки, найденное — по две карточки в ряд, крестик — назад на
# страницу, туда же, где был
ICON_Q = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round">'
          '<circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg>')
# FR-SITE299: переключатель «Было / Стало» над схемой телефона — значки человека и робота, как в кадре схемы на ноутбуке
# (тот же рисунок, что у карточек схемы). Показывает, что сейчас на схеме; не кнопка — главы статьи и так подписаны
TG_HUMAN = '<circle cx="12" cy="7.2" r="4.4"/><path d="M3.6 21.4c0-4.9 3.8-8 8.4-8s8.4 3.1 8.4 8c0 .6-.4.9-.9.9H4.5c-.5 0-.9-.3-.9-.9z"/>'
TG_AI = ('<rect x="11" y="1.6" width="2" height="4" rx="1"/><circle cx="12" cy="2.4" r="1.6"/><path fill-rule="evenodd" d="M6.6 6.4h10.8c1.9 0 '
         '3.4 1.5 3.4 3.4v7.6c0 1.9-1.5 3.4-3.4 3.4H6.6c-1.9 0-3.4-1.5-3.4-3.4V9.8c0-1.9 1.5-3.4 3.4-3.4zm2.6 5.1a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 '
         '0-3.4zm5.6 0a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4zM9 17.2h6v1.4H9z"/><rect x="0.6" y="11" width="1.8" height="5" rx=".9"/>'
         '<rect x="21.6" y="11" width="1.8" height="5" rx=".9"/>')
TOGGLE = ('<div class="tg" aria-hidden="true"><i class="tk"></i><span class="ts tsh"><svg viewBox="0 0 24 24">%s</svg></span>'
          '<span class="ts tsa"><svg viewBox="0 0 24 24">%s</svg></span></div>' % (TG_HUMAN, TG_AI))
ICON_X = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">'
          '<path d="M6 6l12 12M18 6 6 18"/></svg>')
QBTN = ('<a class="cq-b" id="cq-b" href="{hub}" role="button" aria-haspopup="dialog" aria-controls="cso" aria-label="{label}">'
        + ICON_Q + '</a>')
FORM = ('<form class="cform" id="cform" role="search" action="{hub}">' + ICON_Q + '<input id="cq" name="q" type="search" '
        'autocomplete="off" enterkeyhint="search" placeholder="{ph}" aria-label="{label}"><button type="button" class="cso-x" id="cso-x" '
        'aria-label="{close}">' + ICON_X + '</button></form>')
# «Такого кейса пока нет — напишите Андрею» — по центру, кнопка «Написать Андрею» — под текстом (владелец 11.12: «по середине надо»)
NONE = """<p class="cnone" id="cnone" hidden>{none} <a href="/?lang={lang}&amp;ask=1#cases">{write}</a></p>"""
OVERLAY = ('<div class="cso" id="cso" hidden role="dialog" aria-modal="true" aria-label="{label}"><div class="cso-in">\n'
           '  <div class="cso-top">' + FORM + '</div>\n  ' + NONE + '\n  <ul class="cres list" id="cres" hidden></ul>\n</div></div>\n')

TAIL = """<script src="/cases/cases.js" defer></script>
<script>
  /* язык страницы запоминается для главной, биографии и курса — общий ключ ait_lang (как у юридических страниц, FR-SITE96) */
  try {{ localStorage.setItem('ait_lang', '{lang}'); }} catch (e) {{}}
</script>
</body>
</html>
"""

# поиск: окно на весь экран по лупе в шапке (FR-SITE296); каждое слово запроса — начало слова в заголовке (весит больше), в компании,
# в названии и примерах вида бизнеса или во фразах людей; по смыслу — FR-SITE295 (индекс — search.json, грузится при открытии поиска).
JS = """/* FR-SITE287: поиск по кейсам и стрелки ленты «Похожие кейсы»; собрано tools/build_case_pages.py — правьте там, не здесь */
(function () {
  var L = document.documentElement.lang === 'ru' ? 'ru' : 'en', base = L === 'ru' ? '/cases/ru/' : '/cases/';
  function norm(s) { return (s || '').toLowerCase().replace(/ё/g, 'е').replace(/[^0-9a-zа-я%]+/g, ' ').trim(); }
  /* окончание не мешает: «стоматологии» находит «стоматология» — сравниваем начало слова без последних букв */
  function words(q) { return norm(q).split(' ').filter(function (w) { return w.length > 1; })
    .map(function (w) { return ' ' + (w.length > 5 ? w.slice(0, w.length - 2) : w); }); }
  /* стрелки ленты — для мыши; пальцем и тачпадом лента листается сама */
  [].forEach.call(document.querySelectorAll('.strip'), function (s) {
    var row = s.querySelector('.row');
    [].forEach.call(s.querySelectorAll('[data-d]'), function (b) {
      b.addEventListener('click', function () { row.scrollBy({ left: +b.getAttribute('data-d') * row.clientWidth * 0.8, behavior: 'smooth' }); });
    });
    /* с клавиатуры — стрелками влево-вправо по карточке (владелец 09.12: «листать влево-вправо свайпом… клавишами тоже») */
    row.addEventListener('keydown', function (ev) {
      var d = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0, li = row.querySelector('li');
      if (!d || !li) return;
      ev.preventDefault();
      row.scrollBy({ left: d * (li.offsetWidth + parseFloat(getComputedStyle(row).columnGap || 0)), behavior: 'smooth' });
    });
  });
  /* язык — список у кнопки, как на главной (владелец 10.12: «Ru/En поле со списком»); у скроллителлинга — в его page.js */
  var lb = document.getElementById('lang-b'), lm = document.getElementById('lang-m');
  if (lb && lm && !document.querySelector('main.sc')) {
    var open = function (o) { lm.hidden = !o; lb.setAttribute('aria-expanded', String(o)); };
    lb.addEventListener('click', function (ev) { ev.stopPropagation(); open(lm.hidden); });
    lm.querySelector('button').addEventListener('click', function () { open(false); });
    document.addEventListener('click', function (ev) { if (!lm.hidden && !ev.target.closest('#lang')) open(false); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') open(false); });
  }
  var inp = document.getElementById('cq'), none = document.getElementById('cnone'), res = document.getElementById('cres'),
    ov = document.getElementById('cso'), qb = document.getElementById('cq-b'), qx = document.getElementById('cso-x');
  if (!inp || !ov) return;
  /* поиск по смыслу и фразы людей к кейсам (FR-SITE295) — общий с главной код /assets/cases/sem.js, грузится при первом вводе;
     не загрузился или воркер не ответил — ищем по словам, как раньше */
  var semP = null, ph = null;
  var sem = function () {
    return semP || (semP = new Promise(function (ok, no) {
      if (window.caseSem) return ok(window.caseSem);
      var s = document.createElement('script'); s.src = '/assets/cases/sem.js'; s.async = true;
      s.onload = function () { if (window.caseSem) ok(window.caseSem); else no(new Error('sem')); };
      s.onerror = function () { no(new Error('sem')); };
      document.head.appendChild(s);
    }).catch(function (e) { semP = null; throw e; }));
  };
  var phrases = function () {
    return sem().then(function (S) { return S.phrases(L); }).then(function (p) { ph = p; return p; }, function () { return ph || {}; });
  };
  /* по смыслу — через четверть секунды тишины; done(порядок id) — только если запрос всё тот же */
  var deep = function (q, ids, lex, done) {
    clearTimeout(deep.t);
    if (q.length < 3) return;
    deep.t = setTimeout(function () {
      sem().then(function (S) {
        return S.scores(L, q).then(function (sc) { if (inp.value.trim() === q) done(S.blend(ids, lex, sc)); });
      }).catch(function () {});
    }, 250);
  };
  /* найденное — карточками (картинка сценария и заголовок, FR-SITE290), индекс — search.json, грузится при открытии поиска */
  var idx = null, wait = null, t = 0;
  var load = function () {
    if (!wait) wait = Promise.all([fetch(base + 'search.json').then(function (r) { return r.json(); }), phrases()]).then(function (r) {
      var d = r[0], p = r[1] || {};
      idx = d.c.map(function (x) { return { x: x, t: ' ' + norm(x[2]), k: ' ' + norm(x[3] + ' ' + d.subs[x[0].split('-')[0]]), q: ' ' + norm(p[x[0]] || '') }; });
    }, function (e) { wait = null; throw e; });
    return wait;
  };
  /* все кейсы, порциями по 24: листаешь окно поиска — следующая порция подгружается сама, без «Показать ещё» и без потолка
     (владелец 11.12: «не надо "показать еще" при листании - просто пагинация листай»). Метку в конце списка ловим в окне поиска —
     прокручивается оно. Нет IntersectionObserver — весь список сразу */
  var list = [], shown = 0, io = null, tail = document.createElement('li');
  tail.className = 'tail'; tail.setAttribute('aria-hidden', 'true');
  var card = function (h) {
    var li = document.createElement('li'), a = document.createElement('a');
    a.href = base + h[2][0] + '/'; a.innerHTML = '<img src="/assets/cases/thumb/' + h[2][0] + '.jpg" alt="" width="640" height="360" loading="lazy" decoding="async"><span></span>';
    a.lastChild.textContent = h[2][2]; li.appendChild(a); return li;
  };
  var more = function () {
    var n = Math.min(list.length, shown + 24);
    for (; shown < n; shown++) res.insertBefore(card(list[shown]), tail.parentNode === res ? tail : null);
    if (shown >= list.length) { if (tail.parentNode) { if (io) io.unobserve(tail); tail.remove(); } return; }
    if (!('IntersectionObserver' in window)) return more();
    if (!io) io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) more(); },
      { root: ov, rootMargin: '0px 0px 600px 0px' });
    res.appendChild(tail);
    /* заново следим — иначе метка, оставшаяся в зоне после порции, второго сигнала не даст */
    io.unobserve(tail); io.observe(tail);
  };
  var hide = function () { if (io) io.disconnect(); res.innerHTML = ''; list = []; shown = 0; res.hidden = true; none.hidden = true; };
  var put = function (hits) {
    if (io) io.disconnect();
    res.innerHTML = ''; list = hits; shown = 0; more();
    res.hidden = !hits.length; none.hidden = !!hits.length;
  };
  /* каждое слово запроса — начало слова в заголовке (весит больше), в компании, виде бизнеса или во фразах людей */
  var run = function () {
    var ws = words(inp.value), q = inp.value.trim();
    if (!ws.length) return hide();
    load().then(function () {
      if (inp.value.trim() !== q) return;
      var hits = [], lex = {}, byId = {};
      idx.forEach(function (o, i) {
        var s = 0;
        byId[o.x[0]] = o.x;
        for (var j = 0; j < ws.length; j++) { if (o.t.indexOf(ws[j]) >= 0) s += 2; else if (o.k.indexOf(ws[j]) >= 0 || o.q.indexOf(ws[j]) >= 0) s += 1; else return; }
        hits.push([s, i, o.x]); lex[o.x[0]] = s;
      });
      hits.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
      put(hits);
      deep(q, idx.map(function (o) { return o.x[0]; }), lex, function (order) {
        put(order.map(function (id, i) { return [0, i, byId[id]]; }));
      });
    }, function () { inp.form.submit(); });
  };
  /* окно поиска: лупа открывает, крестик и Esc закрывают — страница под окном не двигается, после закрытия ты там же, где был */
  var openS = function (q) {
    ov.hidden = false; document.documentElement.classList.add('cso-on');
    if (q) inp.value = q;
    load().catch(function () {});
    try { inp.focus({ preventScroll: true }); } catch (e) { inp.focus(); }
    if (inp.value.trim()) run();
  };
  var closeS = function () {
    ov.hidden = true; document.documentElement.classList.remove('cso-on');
    clearTimeout(t); clearTimeout(deep.t); inp.value = ''; hide(); inp.blur();
    if (qb) try { qb.focus({ preventScroll: true }); } catch (e) {}
  };
  if (qb) qb.addEventListener('click', function (ev) { ev.preventDefault(); openS(''); });
  qx.addEventListener('click', closeS);
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !ov.hidden) closeS(); });
  inp.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 90); });
  inp.form.addEventListener('submit', function (ev) { ev.preventDefault(); run(); inp.blur(); });
  /* пришли с запросом (?q= — форма без скрипта, ссылки) — сразу окно поиска с найденным */
  var q0 = /[?&]q=([^&#]*)/.exec(location.search);
  if (q0) { try { q0 = decodeURIComponent(q0[1].replace(/\\+/g, ' ')).trim(); } catch (e) { q0 = ''; } if (q0) openS(q0); }
})();
"""

# окно поиска (FR-SITE296) — одно на все страницы кейсов: в cases.css его вставляет сборка, в tools/cases/scrolly/page.css он лежит
# слово в слово (проверяет tests/test_cases.py)
SO_CSS = """/* поиск (FR-SITE296; владелец 11.12: «просто иконка поиска и нажимаешь»; «по два в ряд, а не три, и сам элемент поиска огромный —
   посмотри размеры в меню»; «из статьи уйти из поиска по крестику — и ты в статье»): в шапке — лупа без кружка; нажал — окно на весь
   экран, как на главной: строка — как элементы шапки (44 px, текст 14 px), найденное — по две карточки в ряд (телефон — по одной),
   «Такого кейса пока нет» — по центру, кнопка под текстом; крестик и Esc — назад на страницу, туда же, где был */
.cq-b{display:grid;place-items:center;flex:0 0 auto;width:40px;height:40px;margin:0;padding:0;border:0;border-radius:999px;background:none;color:#fff;cursor:pointer;transition:color .2s}
.cq-b svg{width:17px;height:17px}
@media (hover:hover){.cq-b:hover{color:#b794ff}}
html.cso-on,html.cso-on body{overflow:hidden}
.cso{position:fixed;inset:0;z-index:100;overflow-y:auto;overscroll-behavior:contain;background:rgba(5,5,7,.97);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);animation:csoIn .28s ease}
@keyframes csoIn{from{opacity:0}}
.cso-in{width:min(100%,860px);margin:0 auto;padding:calc(env(safe-area-inset-top,0px) + 1rem) clamp(14px,4vw,32px) 4rem}
.cso-top{position:sticky;top:0;z-index:2;padding:.4rem 0 .9rem;background:linear-gradient(rgba(5,5,7,.98) 80%,rgba(5,5,7,0))}
.cso .cform{display:flex;align-items:center;gap:.6rem;width:auto;height:44px;margin:0;padding:0 .3rem 0 1.05rem;border-radius:999px;border:1px solid rgba(255,255,255,.18);background:#100d18;transition:border-color .2s}
.cso .cform:focus-within{border-color:rgba(255,255,255,.5)}
.cso .cform>svg{flex:none;width:14px;height:14px;color:#94a3b8}
.cso .cform input{display:block;flex:1;min-width:0;width:auto;height:100%;margin:0;padding:0;border:0;border-radius:0;outline:none;background:none;color:#fff;font:14px 'JetBrains Mono',ui-monospace,monospace;-webkit-appearance:none;appearance:none}
.cso .cform input::placeholder{color:#94a3b8;opacity:1}
.cso .cform input::-webkit-search-cancel-button{-webkit-appearance:none;appearance:none}
.cso-x{display:grid;place-items:center;flex:none;width:34px;height:34px;padding:0;border:0;border-radius:50%;background:rgba(255,255,255,.08);color:#fff;cursor:pointer}
.cso-x svg{width:14px;height:14px}
@media (hover:hover){.cso-x:hover{background:rgba(255,255,255,.16)}}
.cso .cres{position:static;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem;width:auto;max-height:none;overflow:visible;margin:0;padding:0;list-style:none;border:0;border-radius:0;background:none;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none}
.cso .cres .tail{grid-column:1/-1;height:1px}
.cso .cnone{position:static;width:auto;max-width:30rem;margin:2.2rem auto 0;padding:0;border:0;border-radius:0;background:none;box-shadow:none;-webkit-backdrop-filter:none;backdrop-filter:none;text-align:center;color:#94a3b8;font-size:14px;line-height:1.6}
.cso .cnone a{display:flex;align-items:center;justify-content:center;width:max-content;max-width:100%;height:44px;margin:1rem auto 0;padding:0 1.4rem;border-radius:999px;background:#fff;color:#050505;font:600 12px/1 'JetBrains Mono',ui-monospace,monospace;letter-spacing:.1em;text-transform:uppercase}
@media (hover:hover){.cso .cnone a:hover{background:#e9e3ff;color:#050505}}
@media (max-width:600px){.cso .cres{grid-template-columns:minmax(0,1fr)}.cso .cform input{font-size:16px}}
"""

CSS = """/* FR-SITE287: страницы кейсов и оглавление; собрано tools/build_case_pages.py — правьте там, не здесь.
   Минимально (владелец 08.12: крошки и всё подобное — «нейрослоп»): шапка — логотип и язык, сверху поиск, кейс, лента похожих, кнопки.
   Цвета и шрифт — как у главной; карточка кейса — как кейс в оверлее главной (FR-SITE286). */
:root { --bg: #050505; --tx: #E5E7EB; --tx2: #cbd5e1; --tx3: #94a3b8; --line: rgba(255,255,255,0.12); --line2: rgba(255,255,255,0.18); --p: #8854F3; --p2: #a071ff; --o: #F97316; --o2: #ff8a33; }
*, *::before, *::after { box-sizing: border-box; }
html { background: var(--bg); color-scheme: dark; -webkit-text-size-adjust: 100%; text-size-adjust: 100%; }
body { margin: 0; background: var(--bg); color: var(--tx); font: 15px/1.7 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; -webkit-font-smoothing: antialiased; }
a { color: var(--p2); text-decoration: none; } a:hover { color: #fff; }
::selection { background: var(--p); color: #fff; }
[hidden] { display: none !important; }
/* шапка — липкая: поиск всегда справа вверху, язык — списком (владелец 10.12, FR-SITE291) */
.hdr { position: sticky; top: 0; z-index: 20; display: flex; align-items: center; justify-content: space-between; gap: 1rem; height: 66px;
  padding: 0 clamp(16px, 4vw, 48px); background: linear-gradient(var(--bg) 80%, rgba(5,5,5,0)); }
.logo img { display: block; width: 2.6rem; height: 2.6rem; object-fit: contain; }
.hdr-r { display: flex; align-items: center; gap: 0.9rem; }
.lang { position: relative; display: flex; align-items: center; }
.lang-b { display: inline-flex; align-items: center; gap: 0.4rem; height: 2.4rem; padding: 0 0.7rem; border: 0; border-radius: 999px; background: none; cursor: pointer;
  font: 600 12px/1 'JetBrains Mono', ui-monospace, monospace; letter-spacing: 0.1em; color: #fff; transition: background 0.2s; }
.lang-b svg { width: 9px; height: 9px; color: var(--tx3); transition: transform 0.25s ease; }
.lang-b[aria-expanded="true"] svg { transform: rotate(180deg); }
.lang-b:hover { background: rgba(255,255,255,0.07); }
.lang-m { position: absolute; z-index: 5; top: calc(100% + 0.4rem); left: 50%; min-width: 4.6rem; padding: 0.3rem; border-radius: 14px; border: 1px solid var(--line2);
  background: rgba(12,12,17,0.96); -webkit-backdrop-filter: blur(16px); backdrop-filter: blur(16px); box-shadow: 0 18px 40px rgba(0,0,0,0.5);
  display: flex; flex-direction: column; gap: 0.15rem; transform: translateX(-50%); }
.lang-m a, .lang-m button { display: block; background: none; border: 0; padding: 0.55rem 0.8rem; border-radius: 10px; cursor: pointer; text-align: center;
  font: 600 12px/1 'JetBrains Mono', ui-monospace, monospace; letter-spacing: 0.1em; color: var(--tx3); }
.lang-m .on { color: #fff; background: rgba(255,255,255,0.08); }
.lang-m a:hover, .lang-m button:hover { color: #fff; }
main { max-width: 46rem; margin: 0 auto; padding: clamp(0.6rem, 3vw, 1.6rem) clamp(16px, 4vw, 24px) 4rem; }
@media (max-width: 600px) {
  .hdr { height: 60px; }
  .logo img { width: 2.4rem; height: 2.4rem; }
  .hdr-r { gap: 0.3rem; }
}
/*SO-CSS*/
h1 { margin: 0 0 0.6rem; font-size: clamp(24px, 4.6vw, 34px); line-height: 1.2; font-weight: 800; color: #fff; text-wrap: balance; }
/* FR-SITE289: картинка сценария — над заголовком, во всю колонку (человек справа, слева тёмное место) */
.cov { margin: 0 0 1.3rem; aspect-ratio: 16 / 9; border-radius: 20px; overflow: hidden; border: 1px solid var(--line); background: #0b0b10; }
.cov img { display: block; width: 100%; height: 100%; object-fit: cover; }
.co { margin: 0; font-size: 14px; line-height: 1.55; color: var(--tx3); }
.kpi { display: flex; flex-direction: column; gap: 0.3rem; margin: 1.2rem 0 0.2rem; padding: 0.9rem 1.1rem; border-radius: 14px; border: 1px solid var(--line); background: rgba(255,255,255,0.035); }
.kl { font-size: 13px; line-height: 1.45; color: var(--tx3); }
.vv { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.2rem 0.7rem; font-size: clamp(20px, 3.6vw, 26px); font-weight: 800; color: #fff; }
.vv s { font-weight: 600; color: var(--tx3); text-decoration-color: rgba(148,163,184,0.6); }
.vv i { font-size: 0.75em; color: var(--tx3); }
.vv em { font-style: normal; color: var(--o2); }
h2 { margin: 2rem 0 0.6rem; font-size: 16px; line-height: 1.4; font-weight: 700; color: #fff; }
.out { margin: 0; padding: 1rem 1.1rem; border-radius: 14px; border-left: 2px solid var(--o2); background: rgba(249,115,22,0.07); font-size: 15px; line-height: 1.6; color: #fff; }
.ag { list-style: none; margin: 0.7rem 0 0; padding: 0; display: flex; flex-wrap: wrap; gap: 0.45rem; }
.ag li { display: inline-flex; align-items: center; gap: 0.5rem; padding: 0.45rem 0.8rem; border-radius: 999px; border: 1px solid rgba(136,84,243,0.45); background: rgba(136,84,243,0.12); font-size: 13px; line-height: 1.3; color: #fff; }
.ag i { color: var(--p2); font-size: 12px; }
.sys { margin: 0.7rem 0 0; font-size: 13px; line-height: 1.6; color: var(--tx3); }
.prob { margin: 0 0 1rem; font-size: 16px; line-height: 1.65; color: var(--tx2); }
.qq { margin: 0 0 0.6rem; font-size: 16px; line-height: 1.55; font-weight: 600; color: #fff; }
.list, .row { list-style: none; margin: 0; padding: 0; }
.list .tail { grid-column: 1 / -1; height: 1px; } /* метка конца списка: подошла к экрану — догружаются следующие кейсы */
/* карточка кейса — картинка сценария и заголовок, без описаний (владелец 10.12: «карточки с картинками… только тайтлы и картинка»,
   FR-SITE290): заголовок — внизу поверх картинки, над затемнением, как заголовок на титуле кейса */
.list { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 17rem), 1fr)); gap: 0.7rem; }
.list a, .row a { position: relative; isolation: isolate; display: flex; align-items: flex-end; gap: 0.9rem; aspect-ratio: 16 / 9; overflow: hidden;
  padding: 0.85rem 1rem; border-radius: 16px; border: 1px solid var(--line); background: #0b0b10; color: #fff;
  font-size: 14px; line-height: 1.38; font-weight: 700; transition: border-color 0.2s; }
.list a::after, .row a::after { content: ""; position: absolute; inset: 0; z-index: -1;
  background: linear-gradient(0deg, rgba(5,5,7,0.96) 0%, rgba(5,5,7,0.74) 38%, rgba(5,5,7,0) 76%); }
.list img, .row img { position: absolute; inset: 0; z-index: -2; width: 100%; height: 100%; object-fit: cover; object-position: 70% 30%; transition: transform 0.6s ease; }
.list span, .row span { text-wrap: balance; text-shadow: 0 1px 8px rgba(0,0,0,0.7); }
/* стрелка — карточку можно нажать (владелец 10.12: «стрелка должна быть, что можно нажать, минималистичная»): справа внизу,
   на строке заголовка; при наведении чуть сдвигается вперёд */
.list a, .row a { padding-right: 2.7rem; }
.list a::before, .row a::before { content: ""; position: absolute; right: 0.95rem; bottom: 1rem; width: 15px; height: 15px;
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='none' stroke='%23fff' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M2.5 8h11M9 3.5 13.5 8 9 12.5'/%3E%3C/svg%3E") center / contain no-repeat; opacity: 0.85; transition: transform 0.2s, opacity 0.2s; }
.list a:hover, .row a:hover { border-color: rgba(160,113,255,0.6); }
.list a:hover img, .row a:hover img { transform: scale(1.04); }
.list a:hover::before, .row a:hover::before { transform: translateX(3px); opacity: 1; }
.list i, .row i { flex: 0 0 auto; width: 1.3rem; text-align: center; font-size: 16px; color: #fff; }
.strip { margin-top: 2.6rem; }
.strip-h { display: flex; align-items: center; justify-content: space-between; gap: 1rem; }
.strip-h h2 { margin: 0 0 0.8rem; }
.arr { display: none; gap: 0.4rem; margin-bottom: 0.8rem; }
@media (hover: hover) and (pointer: fine) { .arr { display: flex; } }
.arr button { width: 2.2rem; height: 2.2rem; border-radius: 50%; border: 1px solid var(--line); background: none; color: var(--tx2); cursor: pointer; font-size: 12px; }
.arr button:hover { border-color: rgba(160,113,255,0.6); color: #fff; }
/* лента листается вбок; на телефоне — до краёв экрана */
.row { display: flex; gap: 0.6rem; overflow-x: auto; scroll-snap-type: x mandatory; overscroll-behavior-x: contain; scrollbar-width: none;
  margin: 0 calc(-1 * clamp(16px, 4vw, 24px)); padding: 0 clamp(16px, 4vw, 24px) 0.2rem; scroll-padding: 0 clamp(16px, 4vw, 24px); }
.row::-webkit-scrollbar { display: none; }
.row li { flex: 0 0 min(18rem, 78vw); scroll-snap-align: start; display: flex; }
.row a { flex: 1 1 auto; }
.act { display: flex; flex-wrap: wrap; align-items: center; gap: 0.8rem 1.4rem; margin-top: 2.4rem; }
.btn { display: inline-flex; align-items: center; gap: 0.6rem; padding: 0.85rem 1.4rem; border-radius: 999px; background: #fff; color: #050505; font-size: 13px; font-weight: 700;
  transition: background-color 0.2s, box-shadow 0.2s; }
.btn:hover { color: #050505; box-shadow: 0 0 0 3px rgba(160,113,255,0.45); }
.link { display: inline-flex; align-items: center; gap: 0.5rem; font-size: 12px; color: var(--tx2); }
/* оглавление — шире: карточки с картинками в три колонки */
main.hub { max-width: 64rem; }
.hub h1 { margin-bottom: 1rem; }
.cs-sub h2 { margin: 1.8rem 0 0.6rem; font-size: 15px; }
@media (prefers-reduced-motion: reduce) { .btn, .list a, .row a, .list img, .row img { transition: none; } }
"""


def load():
    out = {}
    for lang in ('ru', 'en'):
        d = json.load(open(os.path.join(ROOT, 'assets', 'cases', lang + '.json'), encoding='utf-8'))
        d['fnBy'] = {f[0]: f for f in d['funcs']}
        out[lang] = d
    ROW_RU.update({c[0]: c for c in out['ru']['cases']})
    return out


ROW_RU = {}     # русские строки кейсов: вид страницы (FR-SITE352) у обоих языков один, решает его русская


def sub_of(cid):
    return cid.split('-')[0]


def seg_of(cid):
    return re.sub(r'\d', '', sub_of(cid))


def similar(d, c, n=STRIP):
    """Похожие сначала: весь этот вид бизнеса, дальше — та же функция у бизнеса того же размера, потом соседних размеров;
    при равенстве — порядок индекса (вперемешку по видам бизнеса). Тот же порядок — у ленты в оверлее главной (cxSimilar)."""
    si = SEGS.index(seg_of(c[0]))

    def tier(x):
        if sub_of(x[0]) == sub_of(c[0]):
            return 0
        if x[1] == c[1]:
            return 1 + abs(SEGS.index(seg_of(x[0])) - si)
        return 9
    ranked = sorted(((tier(x), i, x) for i, x in enumerate(d['cases']) if x[0] != c[0]), key=lambda t: (t[0], t[1]))
    return [x for _, _, x in ranked[:n]]


def case_img(cid):
    """Картинка сценария (FR-SITE289): путь на сайте или None, если её ещё нет."""
    return '/assets/cases/img/%s.jpg' % cid if os.path.exists(os.path.join(IMG_DIR, cid + '.jpg')) else None


def case_thumb(cid):
    """Миниатюра картинки сценария для карточки (FR-SITE290): путь на сайте или None."""
    return '/assets/cases/thumb/%s.jpg' % cid if os.path.exists(os.path.join(THUMB_DIR, cid + '.jpg')) else None


def cover_img(cid, cls='cov'):
    """Титул кейса: картинка сценария (человек справа, слева тёмное место под заголовок) — сразу, без ленивой загрузки."""
    img = case_img(cid)
    return ('<div class="%s" aria-hidden="true"><img src="%s" alt="" width="1600" height="900" fetchpriority="high" decoding="async"></div>'
            % (cls, img)) if img else ''


def head(lang, title, desc, p_en, p_ru, og_type, ld_obj, og_title=None, css=CSS_LINK, hdr=True, img=None):
    # превью ссылки на кейс (мессенджеры, соцсети) — его картинка, 1600 × 900; у остальных страниц — общая картинка сайта
    out = HEAD.format(
        lang=lang, title=e(title), desc=e(desc), site=SITE, path=p_ru if lang == 'ru' else p_en, path_en=p_en, path_ru=p_ru,
        og_type=og_type, locale='ru_RU' if lang == 'ru' else 'en_US', og_title=e(og_title or title), og=SITE + img if img else OG,
        og_dim='\n<meta property="og:image:width" content="1600">\n<meta property="og:image:height" content="900">\n'
               '<meta name="twitter:image" content="%s">' % (SITE + img) if img else '', ld=ld(ld_obj), css=css)
    cur = '<button type="button" class="on" aria-current="true">%s</button>' % lang.upper()
    langs = (cur + '<a href="%s" hreflang="ru" lang="ru">RU</a>' % p_ru) if lang == 'en' else ('<a href="%s" hreflang="en" lang="en">EN</a>' % p_en + cur)
    return out + (HDR.format(home=home(lang), logo=LOGO, qbtn=search_btn(lang), lang_label=UI[lang]['lang'], cur=lang.upper(), caret=CARET,
                             langs=langs) + search_overlay(lang) if hdr else '')


def search_btn(lang):
    return QBTN.format(hub=hub(lang), label=e(UI[lang]['search']))


def search_overlay(lang):
    ui = UI[lang]
    return OVERLAY.format(hub=hub(lang), ph=e(ui['ph']), label=e(ui['search']), close=e(ui['close']), none=e(ui['none']), lang=lang,
                          write=ui['write'])


def card(lang, d, c):
    """Карточка кейса — картинка сценария и заголовок, без описаний (владелец 10.12: «карточки с картинками… без описаний, только
    тайтлы и картинка», FR-SITE290); картинка грузится, когда карточка подъезжает к экрану. Нет картинки — значок функции, как раньше."""
    t = case_thumb(c[0])
    pic = ('<img src="%s" alt="" width="640" height="360" loading="lazy" decoding="async">' % t if t
           else '<i class="fa-solid %s" aria-hidden="true"></i>' % d['fnBy'][c[1]][3])
    return '    <li><a href="%s">%s<span>%s</span></a></li>' % (path(lang, c[0]), pic, e(c[2]))


def crumbs_ld(items):
    return {'@type': 'BreadcrumbList', 'itemListElement': [
        dict({'@type': 'ListItem', 'position': i + 1, 'name': n}, **({'item': SITE + u} if u else {})) for i, (n, u) in enumerate(items)]}


def case_graph(lang, d, c):
    ui, cid = UI[lang], c[0]
    url = SITE + path(lang, cid)
    # крошки — только в разметке для поисковика (вид в выдаче), на странице их нет
    return {'@context': 'https://schema.org', '@graph': [
        crumbs_ld([('Andre AI Technologies', '/'), (ui['hub_h1'], hub(lang)), (c[2], None)]),
        {'@type': 'Article', 'headline': c[2], 'description': c[15], 'inLanguage': lang, 'url': url, 'mainEntityOfPage': url,
         'image': SITE + case_img(cid) if case_img(cid) else OG, 'articleSection': d['subs'][sub_of(cid)][0],
         'author': {'@type': 'Person', 'name': 'Andre Kuzminykh', 'url': SITE + '/about/' + ('ru/' if lang == 'ru' else '')},
         'publisher': {'@type': 'Organization', 'name': 'Andre AI Technologies', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'}}},
    ]}


def strip(lang, d, c, ind='  '):
    ui = UI[lang]
    return [
        ind + '<section class="strip">',
        ind + '<div class="strip-h"><h2>%s</h2><span class="arr"><button type="button" data-d="-1" aria-label="%s"><i class="fa-solid fa-arrow-left" aria-hidden="true"></i></button>'
        '<button type="button" data-d="1" aria-label="%s"><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></button></span></div>'
        % (ui['rel'], ui['prev'], ui['next']),
        ind + '<ul class="row" tabindex="0" aria-label="%s">\n%s\n%s</ul>' % (e(ui['rel']), '\n'.join(card(lang, d, x) for x in similar(d, c)), ind),
        ind + '</section>',
    ]


def case_page(lang, d, c, sc=None):
    if sc:   # все 1000 — в новом виде (FR-SITE353); прежний, scrolly_page, убирает следующий коммит вместе с движком
        return story_page(lang, d, c, sc)
    ui, cid = UI[lang], c[0]
    graph = case_graph(lang, d, c)
    body = [
        '<main class="case">',
        '  <article id="case">',
        '  ' + cover_img(cid),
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
    ] + strip(lang, d, c) + [
        '  <div class="act"><a class="btn" href="%s"><span>%s</span><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>'
        '<a class="link" href="/?lang=%s&amp;ask=%s#cases"><span>%s</span><i class="fa-regular fa-paper-plane" aria-hidden="true"></i></a></div>'
        % (DIAG[lang], ui['cta'], lang, cid, ui['talk']),
        '  </article>',
        '</main>',
    ]
    return (head(lang, ui['title'].format(t=c[2]), c[15], path('en', cid), path('ru', cid), 'article', graph, og_title=c[2], img=case_img(cid))
            + '\n'.join(x for x in body if x.strip()) + '\n' + TAIL.format(lang=lang))


# ── страница-скроллителлинг (FR-SITE288): шаблон andre-ai-cases reels/scrolly/page.html v1; схема — cases/scrolly (tools/build_case_flows.py) ──
SC_HEAD = """<script>document.documentElement.className += " js top";</script>
<link rel="stylesheet" href="/cases/scrolly/diagram.css">
<link rel="stylesheet" href="/cases/scrolly/page.css">"""
ARROW = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" '
         'stroke-linejoin="round" d="M4.5 12h14M13 6.2 18.8 12 13 17.8"/></svg>')
DOWN = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
        'stroke-linejoin="round" d="M12 4.5v14M6.2 13 12 18.8 17.8 13"/></svg>')
UP = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
      'stroke-linejoin="round" d="M12 19.5v-14M6.2 11 12 5.2 17.8 11"/></svg>')
CARET = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" '
         'stroke-linejoin="round" d="M5 9l7 7 7-7"/></svg>')
SENT = re.compile(r'(?<=[.!?…])\s+')


def sentences(t):
    return [x for x in SENT.split(t.strip()) if x]


def accent(t):
    """Заголовок как на главной: «AI»/«ИИ» — фиолетовым; слово через дефис не рвётся по дефису на узком экране."""
    h = re.sub(r'(?<![\w-])(AI|ИИ)(?!\w)', r'<span class="pv">\1</span>', e(t))
    # FR-SITE292: не рвётся, только пока влезает в строку: кегль заголовка на телефоне — ширина / 13, а знак JetBrains Mono — 0,6 кегля,
    # в строку встаёт 21 знак. Длиннее («inquiry-to-sales-office-visit», 29) — переносится по дефису, иначе вылезал за экран
    def nw(m):
        w = m.group(1)
        return w if len(re.sub(r'<[^>]+>', '', w)) > NW_MAX else '<span class="nw">%s</span>' % w
    return re.sub(r'((?:<span class="pv">\w+</span>|\w+)(?:-\w+)+)', nw, h)


NW_MAX = 21


def punch_html(t):
    """Вывод кейса на финальном экране — всегда две строки, без точек: верхняя — что берёт агент (после тире — оранжевым), нижняя — что
    остаётся человеку (фиолетовым); владелец 09.12: «это две строчки всегда и всегда верхняя что-то кому-то и нижняя человеку». Строка не
    переносится: кегль считает CSS по самой длинной (--n знаков моноширинного шрифта). Форму вывода проверяет build_case_flows."""
    out, n = [], 0
    for k, x in enumerate(sentences(t)):
        x = x[:-1] if x.endswith('.') and not x.endswith('..') else x
        a, dash, b = x.partition(' — ')
        n = max(n, len(x))
        cl = 'go' if k == 0 else 'pv'
        # тире — с неразрывным пробелом перед ним: строка не начинается с «—»
        out.append('<span class="ln">%s\u00a0— <em class="%s">%s</em></span>' % (e(a), cl, e(b)) if dash
                   else '<span class="ln"><em class="%s">%s</em></span>' % (cl, e(x)))
    return ''.join(out), n


def offer_html(t):
    ss = sentences(t)
    first = ss[0][:-1] if ss[0].endswith('.') else ss[0]
    return '<p class="of-t">%s</p><p class="of-s">%s</p>' % (accent(first), accent(' '.join(ss[1:])))


def anchor_time(a, T, freeze):
    """@якорь статьи → время схемы, с (как anchor() в scrolly/build.py)."""
    k, _, n = a.partition(':')
    a0 = next((x for x in T['stepsA'] if x is not None), 0.0)
    at = {'start': max(0.0, min(1.7, a0 - 1.2)), 'overview': T['ov1'], 'switch': T['grey'], 'human': T['human'],
          'totals': T['totalsTobe'], 'ops': T['stepsA'][int(n)] if k == 'ops' else None,
          'tobe': T['stepsB'][int(n)] if k == 'tobe' else None}[k]
    return None if at is None else min(at, freeze)


NU_DIR = os.path.join(ROOT, 'tools', 'cases', 'nuance')
_NU = []


def nuances():
    """Нюансы кейсов (FR-SITE297): tools/cases/nuance/<подсегмент>.json — {id: {tobe: шаг «Стало», n: его имя, ru, en}}."""
    if not _NU:
        got = {}
        for name in sorted(os.listdir(NU_DIR)) if os.path.isdir(NU_DIR) else []:
            if name.endswith('.json'):
                got.update(json.load(open(os.path.join(NU_DIR, name), encoding='utf-8')))
        _NU.append(got)
    return _NU[0]


def nu_html(lang, nu):
    """«Нюанс» у шага «Стало»: чего агент тут не видит или почему шаг остаётся человеку. Владелец 11.12: «чтобы было что сказать
    интересного о нюансах, но не много» — одна-две фразы; реальные истории компаний («Так уже было») — «не надо». Без подписи
    «Нюанс · шаг» (владелец 11.12: «не пишется "Нюанс" и нет "согласовать с врачом" — просто фиолетово-оранжевая линия рядом»):
    слово «Нюанс» — только для экранного диктора."""
    return '<aside class="nu" aria-label="%s"><p>%s</p></aside>' % (UI[lang]['nu'], e(nu[lang]))


_THOU = re.compile(r'(?<![\d.,\u00a0])\d{4,}(?![\d])')
_DOTS = re.compile(r'(?<!\.)\.\.(?!\.)')


def thou(s, lang):
    """FR-SITE320: тысячи — как у денег рядом («$62 125» / «$62,125»): «14 200 ч», «3,550 h». Движок рилса и сценарии пишут часы
    слитно, а прогон персонами 14.12 спотыкался о «14200 ч» рядом с «$62 125» на одной строке."""
    sep = '\u00a0' if lang == 'ru' else ','
    return _THOU.sub(lambda mo: re.sub(r'\B(?=(\d{3})+$)', sep, mo.group(0)), s or '')


def fmt_mets(mets, lang):
    return [dict(m, old=thou(m['old'], lang), now=thou(m['now'], lang)) for m in mets]


def sentence(s):
    """FR-SITE320: цифра сценария со своей точкой («2 дн.») перед точкой шаблона давала «2 дн..»; многоточие не трогаем."""
    return _DOTS.sub('.', s)


def sc_blocks(lang, c, x):
    """Статья кейса блоками @якорь → [(якорь, [(вид, html)])]: вступление (кто, вопрос, как было), шаги «Было», общий план, «Как стало»
    (что делают агенты, их имена, системы), шаги «Стало» (у одного — нюанс, FR-SITE297), что остаётся людям, итог. Тексты шагов — из
    данных схемы, остальное — сценарий."""
    ui, li, f, m = UI[lang], 0 if lang == 'ru' else 1, x['flow'], fmt_mets(x['mets'], lang)
    k0, k1 = thou(c[12], lang), thou(c[13], lang)
    nu = nuances().get(c[0])
    P = lambda t: ('p', e(t))  # noqa: E731
    out = [('start', [('co', '%s · %s' % (e(c[4]), e(c[5]))), ('q', e(c[3])), P(c[6])])]
    for i, s in enumerate(f['ops']):
        out.append(('ops:%d' % i, ([('h', ui['was2'])] if i == 0 else []) + [P(s['t'][li])]))
    out.append(('overview', [P(sentence(ui['overview'].format(h=m[1]['old'], m=m[2]['old'], k=c[11], v=k0)))]))
    out.append(('switch', [('h', ui['now']), P(c[7]),
                           ('ag', ''.join('<li>%s</li>' % e(a) for a in c[9])), ('sys', '%s: %s' % (ui['sys'], e(c[10])))]))
    for j, s in enumerate(f['tobe']):
        out.append(('tobe:%d' % j, [P(s['t'][li])] + ([('nu', nu_html(lang, nu))] if nu and nu['tobe'] == j else [])))
    out.append(('human', [('h', ui['people']), P(c[8])]))
    out.append(('totals', [('h', ui['total']),
                           P(sentence(ui['totals'].format(k=c[11], a=k0, b=k1, h0=m[1]['old'], h1=m[1]['now'], m0=m[2]['old'], m1=m[2]['now'],
                                                          n=m[3]['now'])))]))
    return out


def sc_html(items):
    tag = {'h': '<h2>%s</h2>', 'q': '<p class="q">%s</p>', 'p': '<p>%s</p>', 'co': '<p class="co">%s</p>', 'ag': '<ul class="ag">%s</ul>',
           'sys': '<p class="sys">%s</p>', 'nu': '%s'}
    return ''.join(tag[k] % v for k, v in items)


KN_MAX = 9   # длиннее — число карточки на телефоне 390 px шире самой карточки (FR-SITE342)


def kpis_html(mets):
    """Итоги на титуле: было (зачёркнуто) → стало, подпись; число докручивает page.js. Длинному числу («1 business day», «10 тыс.
    коробок») — --n знаков: кегль по ширине карточки (FR-SITE342); с запасом на «было» — оно видно, пока число докручивается."""
    out = []
    for k, m in enumerate(mets):
        cap = m['caps'][1] or m['caps'][0]
        old = '<s class="ko">%s</s>' % e(m['old']) if m['old'] else '<s class="ko" aria-hidden="true"></s>'
        n = max(len(m['old']), len(m['now']))
        fit = ' style="--n:%d"' % n if n > KN_MAX else ''
        out.append('<div class="kpi" style="--i:%d">%s<b class="kn"%s>%s</b><span class="kc">%s</span></div>' % (k, old, fit, e(m['now']), e(cap)))
    return ''.join(out)


def scrolly_page(lang, d, c, x):
    ui, cid = UI[lang], c[0]
    x = dict(x, mets=fmt_mets(x['mets'], lang))   # титул, «Итог» схемы и статья — одними цифрами (FR-SITE320)
    T, f = x['T'], x['flow']
    freeze = round(T['outro'] - 0.05, 3)   # дальше в ролике финальная карточка — на схеме её нет
    blocks = []
    for a, items in sc_blocks(lang, c, x):
        t0 = anchor_time(a, T, freeze)
        # шаг без своего места в ролике (или раньше прошлого блока) — абзацем к прошлому блоку: схема идёт только вперёд
        if blocks and (t0 is None or t0 < blocks[-1][1]):
            blocks[-1][2].extend(items)
            continue
        blocks.append([a, t0 or 0.0, list(items)])
    spans = [[freeze, freeze] if a == 'start' else [round(t0, 3), round(nb[1] if nb else freeze, 3)]
             for (a, t0, _), nb in zip(blocks, blocks[1:] + [None])]
    D = {'poster': freeze, 'steps': spans, 'lead': sum(1 for b in blocks if b[0] == 'start'),
         's0': round(min([b[1] for b in blocks if b[0] == 'start'] or [0.0]), 3)}

    def state(a):
        k, _, n = a.partition(':')
        if k == 'totals':   # «Итог» — один абзац про все цифры: на веб-схеме все строки итога сразу (diagram.js, строка за последней)
            return {'k': k, 'n': len(x['mets'])}
        return {'k': 'hero', 'n': -1} if k == 'start' else {'k': k, 'n': int(n)} if n else {'k': k, 'n': -1}
    model = dict(BF.kpi_model(x['model']), mets=x['mets'], states=[state(b[0]) for b in blocks])
    for s in (model.get('A') or []) + (model.get('B') or []):   # часы у шагов схемы — тоже с тысячами (FR-SITE320)
        if s.get('chips'):
            s['chips'] = [[a, thou(b, lang)] for a, b in s['chips']]
    t1, _, t2 = f['title'][0 if lang == 'ru' else 1].partition(' / ')
    punch, pn = punch_html(f['end'][0 if lang == 'ru' else 1])
    other = path('ru' if lang == 'en' else 'en', cid)
    langs = ('<a href="%s" hreflang="ru" lang="ru">RU</a>' % other, '<button type="button" class="on" aria-current="true">EN</button>') if lang == 'en' else \
        ('<a href="%s" hreflang="en" lang="en">EN</a>' % other, '<button type="button" class="on" aria-current="true">RU</button>')
    J = lambda v: ld(v)  # noqa: E731
    body = [
        '<div class="grain" aria-hidden="true"></div>',
        '<header class="hdr" id="hdr">',
        '  <div class="hdr-in">',
        '    <a class="logo" href="%s" aria-label="Andre AI Technologies"><img src="%s" alt="AIT" width="44" height="44"></a>' % (home(lang), LOGO),
        '    <div class="hdr-r">',
        '      ' + search_btn(lang),
        '      <div class="lang" id="lang">',
        '        <button type="button" class="lang-b" id="lang-b" aria-haspopup="true" aria-expanded="false" aria-label="%s"><span>%s</span>%s</button>'
        % (ui['lang'], lang.upper(), CARET),
        '        <div class="lang-m" id="lang-m" hidden>%s%s</div>' % langs,
        '      </div>',
        '      <a class="btn cta" href="%s">%s%s</a>' % (e(ENTRY[lang]), ui['diag'], ARROW),
        '    </div>',
        '  </div>',
        '</header>',
        search_overlay(lang).rstrip('\n'),
        '<main class="sc">',
        '<div class="wrap">',
        '<section class="intro%s" id="top" aria-labelledby="h1">' % (' im' if case_img(cid) else ''),
        # титул — картинка сценария (владелец 10.12: «картинки будут на первом тайтле», схема — только когда начинаешь листать)
        '  ' + cover_img(cid),
        '  <div class="in-c">',
        '    <p class="kicker rise" style="--d:0">%s</p>' % ui['kicker'],
        '    <h1 class="h1 rise" id="h1" style="--d:1"><span class="l">%s</span> <span class="l go">%s</span></h1>' % (accent(t1), accent(t2)),
        '    <p class="lead rise" style="--d:2">%s</p>' % ' '.join('<span class="s">%s</span>' % e(t) for t in sentences(c[15])),
        '    <div class="kpis">%s</div>' % kpis_html(x['mets']),
        '    <div class="actions rise" style="--d:7">',
        '      <a class="btn" href="%s">%s%s</a>' % (e(ENTRY[lang]), ui['go'], ARROW),
        '      <a class="link more" href="#story">%s%s</a>' % (ui['read'], DOWN),
        '    </div>',
        '  </div>',
        '</section>',
        '  <article class="txt" id="story">',
    ] + ['<section class="step" data-a="%s">%s</section>' % (a, sc_html(items)) for a, _, items in blocks] + [
        '    <div class="tail"></div>',
        '  </article>',
        '  <aside class="pl" aria-label="%s">' % ui['scheme'],
        '    <div class="frame"><iframe id="reel" data-src="/cases/scrolly/reel.html" scrolling="no" title="%s"></iframe></div>' % e(ui['frame']),
        '    ' + TOGGLE,
        '    <div class="panel"></div>',
        '  </aside>',
        '</div>',
        # «Похожие кейсы» — в конце до оффера (владелец 08.12), финал — последний экран, как в шаблоне
        '<div class="rel">',
    ] + strip(lang, d, c) + [
        '</div>',
        '<section class="offer" id="offer" aria-labelledby="of-h">',
        '  <h2 class="of-h of-r" id="of-h" style="--d:0;--n:%d">%s</h2>' % (pn, punch),
        '  <div class="of-cw of-r" style="--d:1"><div class="of-card">',
        '    ' + offer_html(ui['offer']),
        '    <a class="btn" href="%s">%s%s</a>' % (e(ENTRY[lang]), ui['go'], ARROW),
        '  </div></div>',
        '  <p class="by of-r" style="--d:2">%s</p>' % ui['by'],
        '</section>',
        '</main>',
        '<button class="up" id="up" type="button" aria-label="%s">%s<span>%s</span></button>' % (ui['up'], UP, ui['up']),
        '<div class="progress" aria-hidden="true"><i></i><b></b></div>',
        '<script id="data" type="application/json">%s</script>' % J(D),
        '<script id="model" type="application/json">%s</script>' % J(model),
        '<script id="case-js" type="application/json">%s</script>' % J(x['js']),
        '<script src="/cases/scrolly/diagram.js"></script>',
        '<script src="/cases/scrolly/page.js"></script>',
    ]
    img = case_img(cid)
    pre = '\n<link rel="preload" as="image" href="%s" fetchpriority="high">' % img if img else ''
    return (head(lang, ui['title'].format(t=c[2]), c[15], path('en', cid), path('ru', cid), 'article', case_graph(lang, d, c),
                 og_title=c[2], css=SC_HEAD + pre, hdr=False, img=img)
            + '\n'.join(x for x in body if x.strip()) + '\n' + TAIL.format(lang=lang))


# FR-SITE351: новый вид страницы кейса. Образец — md18-02; владелец 29.12: «мне кейсы вот так вот нравятся в таком формате. Давай так это
# сделаем», «сначала десять разных — покажи мне, потом остальные». Десять — по одному на каждый непохожий случай (FR-SITE352): минуты,
# недели, доля, деньги, «30 дней → 42 минуты», срок не сократился, мало часов, обычный, счёт штук, система и шаги одновременно
STORY = ('md18-02', 'sm07-01', 'lg09-01', 'm09-01', 'lg03-10', 'lg11-04', 'm08-02', 's03-09', 'lg05-01', 'm16-10', 'lg06-01')
ST_SRC = os.path.join(ROOT, 'tools', 'cases', 'story')
ST_TXT = {
    'ru': {'turn': '%d из %d шагов делают ИИ-агенты', 'was': '%s работы людей в месяц вместо\u00a0%s', 'mon': 'труд в месяц вместо\u00a0%s',
           'dot1': '1 точка — %s часов', 'faster': re.compile(r'^(?:за|в|через|с) (?:\d|час\b|полчаса|сутки|минуту|день\b|один|полтора).*(?:быстрее|вместо|\bдо\b)|^за \S+ \S+$')},
    'en': {'turn': 'AI agents do %d of %d steps', 'was': '%s of people’s work a month instead of\u00a0%s', 'mon': 'labor a month instead of\u00a0%s',
           'dot1': '1 dot = %s hours', 'faster': re.compile(r'^(?:in|within|from) (?:\d|an? |half|one|under).*(?:instead|\bto\b)|^\d[\d.]*(?:x| times) faster$')},
}
ST_IC = {'ai': 'fa-robot', 'system': 'fa-gears'}
HOOK = re.compile(r'(?<=[.!?…»”])\s+(?=[A-ZА-ЯЁ«“$\d])')   # фразы хука; «$500 тыс. в год» — не конец фразы


def st_text(t):
    """Строки рвутся по смыслу: число — со своим словом («за 1 / день» нет), тире — не в начале строки, предлог и «не» — не в конце,
    короткие слова с дефисом целы («что- / то», «A/B- / теста» нет)."""
    t = re.sub(r'(\d) (?=[^\W\d])', '\\1\u00a0', e(t)).replace(' — ', '\u00a0— ')
    t = re.sub(r'(?<![\w-])((?:[вскоуиа]|во|со|ко|об|на|не|ни|но|по|за|от|до|из)) (?=[^\W_])', '\\1\u00a0', t, flags=re.I)
    return re.sub(r'(?<![\w&/-])([\w/]+(?:-\w+)+)', lambda m: '<span class="nw">%s</span>' % m[1] if len(m[1]) <= 16 else m[1], t)


def story_face(cid):
    """Сдвиг снимка в рамке титула, %: лицо целиком и с запасом у края (tools/cases/face.json — середина и ширина лица, доли кадра 16 : 9).
    Рамка на компьютере — около 0,86 : 1, от кадра видна половина; пока лицо и так внутри, снимок стоит, как у образца, — видны и вещи слева."""
    x, _, w = FACE[cid]
    return round(max(52, (16 / 9 * (x + w / 2) - .93 * .86) / (16 / 9 - .86) * 100), 1)


FACE = json.load(open(os.path.join(ROOT, 'tools', 'cases', 'face.json'), encoding='utf-8'))


def story_page(lang, d, c, x):
    """Страница кейса, новый вид (FR-SITE351…353): снимок, вопрос, процесс в масштабе времени, часы людей точками, вывод, похожие,
    предложение. Тексты и цифры — те же данные, что у прежней страницы: сценарий и tools/cases/flow; расчёты — tools/cases/story/story.py."""
    ui, cid, li, f = UI[lang], c[0], 0 if lang == 'ru' else 1, x['flow']
    T, Y, m = ST_TXT[lang], SY.TXT[lang], fmt_mets(x['mets'], lang)
    ops, tobe, u = f['ops'], f['tobe'], f['unit']
    P = SY.plan(f, *ROW_RU[cid][11:14])
    A = SY.Lane(ops, 'a', u, P['scale'], P['same'] and P['same'][0])
    B = SY.Lane(tobe, 'b', u, P['scale'], P['same'] and P['same'][1])
    tx = st_text
    kind = lambda s, b: s['x'] if b and s['x'] in ST_IC else ''  # noqa: E731  «как было» всё делают люди
    ic = lambda k: ST_IC.get(k, 'fa-user')  # noqa: E731
    cl = lambda *k: ' class="%s"' % ' '.join(x for x in k if x) if any(k) else ''  # noqa: E731

    def place(b):
        return '--x:%.3f;--w:%.3f%s%s' % (b['x'], b['w'], ';--q:%d' % b['q'] if b['q'] else '', ';--l:%d;--L:%d' % (b['l'], b['L']) if b['L'] > 1 else '')

    def bars(steps, lane, b):
        out = ''.join('<li%s style="%s"><span><i class="fa-solid %s"></i><em>%s</em></span></li>'
                      % (cl('b', kind(s, b), 'p' if g['pill'] else ''), place(g), ic(kind(s, b)), e(s['n'][li])) for s, g in zip(steps, lane.bars))
        return '<ol class="wk-%s"%s>%s</ol>' % ('b' if b else 'a', ' style="--P:%d"' % lane.pills if lane.pills else '', out)

    def loops(steps, lane, b, k0):
        return ''.join('<div class="lp%s" data-s="%d" style="%s;--c:%.1f%s"><i></i><span>%s</span></div>' % (
            ' lb' if b else '', k0 + i, place(g), g['x'] + g['w'] / 2, ';--P:%d' % lane.pills if lane.pills else '', e(s['loop'][li]))
            for i, (s, g) in enumerate(zip(steps, lane.bars)) if s.get('loop'))

    def grid(lane, b):
        if not P['scale']:
            return ''
        return '<div class="wk-g g%s"%s>%s</div>' % ('b' if b else 'a', ' style="--P:%d"' % lane.pills if lane.pills else '', ''.join(
            '<span%s style="--x:%.3f%s">%s</span>' % (cl(k), at, ';--q:%d' % q if q else '', '<b>%s</b>' % t if t else '')
            for at, q, t, k in SY.ruler(lang, lane, u)))

    def step(s, b):
        k = kind(s, b)
        return ('<li%s><p class="who"><i class="fa-solid %s" aria-hidden="true"></i>%s</p><h3>%s</h3><p class="t">%s</p></li>'
                % (cl(k), ic(k), e(s['w'][li]), tx(s['n'][li]), tx(SY.drop_who(lang, s['w'][li], s['t'][li]))))

    def clock(steps, lane, b, end):
        """Что стоит крупно у каждого шага: сколько прошло; «Спорный случай?» — если шаг только для таких случаев. В кейсе с равными
        клетками — сколько занял сам шаг, а у шага без времени — кто его делает."""
        out, zero = [], next((SY.clock(lang, t, u, lane.total) for t in (lane.end if P['scale'] else ()) if t), None)
        for i, s in enumerate(steps):
            t = lane.end[i] if P['scale'] else lane.t[i]
            if s.get('alt'):
                out.append({'q': s['alt'][li]})
            elif t is None:
                out.append({'i': ic(kind(s, b)), 'c': kind(s, b)})
            elif end and t >= lane.total * .999:
                out.append(dict(SY.clock(lang, t, u, lane.total), **end))
            elif not t and zero:        # часы ещё не пошли: «0 дней», а не «0 минут» перед днями
                out.append({'n': '0', 'w': SY.word(lang, 0, next(k for k in SY.TXT[lang].values() if zero['w'] in k and isinstance(k, list))), 'v': 0, 'u': zero['u']})
            else:
                x = SY.clock(lang, t, u, lane.total or 1e9)
                if P['scale'] and out and x['n'] == out[-1].get('n') and t > lane.end[i - 1]:
                    x = SY.clock(lang, t, u, lane.total, True)      # шаг прошёл, а «30 дней» стоит — показать десятые: «30,5 дня»
                out.append(x)
        return out

    was, now = (SY.nominal(lang, c[k]) if P['same'] else None for k in (12, 13))
    t1, _, t2 = f['title'][li].partition(' / ')
    hook = HOOK.split(c[15])
    kn, kw = SY.kpi(lang, c[12], c[13])
    if P['same'] and T['faster'].search(t2):    # «за 1 день вместо 5» уже сказано заголовком
        big, h3 = dict(SY.clock(lang, B.total, u, B.total), **now), t2[0].upper() + t2[1:]
    else:
        big, h3 = {'n': kn, 'w': kw, 'k': 1}, c[11]
    st = clock(ops, A, False, was) + [big] + clock(tobe, B, True, now)
    turn = '<li class="ai"><p class="who"><i class="fa-solid fa-robot" aria-hidden="true"></i>%s</p><h3>%s</h3><p class="t">%s</p></li>' % (
        tx(T['turn'] % (sum(s['x'] == 'ai' for s in tobe), len(tobe))), tx(h3), tx(' '.join(hook[1:]) or c[7]))
    ho, hn = (SY.split(lang, m[1][k])[0] for k in ('old', 'now'))
    vo, vn = SY.value(ho), SY.value(hn)
    dt = SY.dots(vo, vn)
    D = {'st': st, 'h': [vo, vn], 'hn': hn, 'n': dt['n'], 'left': dt['left'], 'cols': dt['cols'], 'dot': Y['dot'], 'sep': Y['sep']}
    if not P['scale']:
        D['each'] = 1   # равные клетки: число — сколько занял сам шаг, а не сколько прошло
    punch, pn = punch_html(f['end'][li])
    # цвет людей и ИИ — как на главной: агентам — фиолетовым, человеку — оранжевым (у прежней страницы наоборот)
    punch = punch.replace('class="go"', 'class="@"').replace('class="pv"', 'class="go"').replace('class="@"', 'class="pv"')
    punch = punch.replace('\u00a0— <em', '<span class="da">\u00a0— </span><em')   # на телефоне вторая половина — своей строкой, без тире на конце
    nu = nuances().get(cid)
    ss = sentences(ui['offer'])
    other = path('ru' if lang == 'en' else 'en', cid)
    img = case_img(cid)
    first = '<b>%s</b><span>%s</span>' % (st[0]['n'], st[0]['w']) if 'n' in st[0] else '<b><i class="fa-solid %s"></i></b><span></span>' % st[0]['i']
    body = [
        '<main class="st">',
        '<section class="hero" id="top" aria-labelledby="h1"><div class="in">',
        '  <div class="hero-t">',
        '    <h1 class="h1 r" id="h1"><span class="l">%s</span> <span class="l pv">%s</span></h1>' % (tx(t1), tx(t2)),
        '    <p class="lead r" style="--d:1">%s</p>' % tx(c[15]),
        '    <p class="r" style="--d:2;margin:0"><a class="btn big" href="%s">%s%s</a></p>' % (e(ENTRY[lang]), ui['go'], ARROW),
        '  </div>',
        '  <figure class="hero-i r"><img src="%s" alt="" width="1600" height="900" style="--op:%s%%" fetchpriority="high" decoding="async"></figure>' % (img, story_face(cid)),
        '</div></section>',
        '<section class="ask"><div class="in"><p class="ask-q r">%s</p><p class="ask-c r" style="--d:1">%s <span class="v">%s</span></p></div></section>' % (tx(c[3]), tx(c[4]), tx(c[5])),
        '<section class="run is-a" id="run" style="--n:%d"><div class="pin"><div class="in">' % len(st),
        '  <div class="ph"><h2 class="pa">%s</h2><h2 class="pb">%s</h2></div>' % (ui['was2'], ui['now']),
        '  <div class="wk" style="--r:%.4f" aria-hidden="true">' % (B.total / A.total if P['scale'] else 1),
        '    ' + grid(A, False) + grid(B, True),
        '    ' + bars(ops, A, False) + bars(tobe, B, True) + loops(ops, A, False, 0) + loops(tobe, B, True, len(ops) + 1),
        '  </div>',
        '  <div class="tx">',
        '    <p class="ct" aria-hidden="true">%s</p>' % first,
        '    <ol class="sx">%s</ol>' % ''.join([step(s, False) for s in ops] + [turn] + [step(s, True) for s in tobe]),
        '  </div>',
        '</div></div></section>',
        '<section class="in num">',
        '  <div><p class="n1" style="--len:%d">%s</p><p class="nl">%s</p></div>' % (
            max(len(ho), len(hn)), hn, tx(T['was'] % (SY.word(lang, vn, Y['hour']), ho))),
        '  <div class="df" style="--cols:%d;--rows:%d"><canvas class="dots" aria-hidden="true"></canvas>%s</div>' % (
            dt['cols'], dt['rows'], '<p>%s</p>' % T['dot1'] % SY.num(lang, dt['k']) if dt['k'] > 1 else ''),
        '  <div class="mo"><p class="n2">%s</p><p class="nl">%s</p></div>' % (e(m[2]['now']), T['mon'] % e(m[2]['old']).replace(' ', '\u00a0')),
        '</section>',
        '<section class="end"><div class="in"><h2 class="r" style="--n:%d">%s</h2>' % (pn, punch),
        ('  <p class="nu r" style="--d:1">%s</p>' % tx(nu[lang])) if nu else '',
        '</div></section>',
        '<div class="rel">',
    ] + strip(lang, d, c) + [
        '</div>',
        '<section class="fin in" id="offer"><h2 class="r">%s</h2><p class="r" style="--d:1">%s</p>' % (e(ss[0].rstrip('.')), tx(' '.join(ss[1:]))),
        '  <a class="btn big r" style="--d:2" href="%s">%s%s</a>' % (e(ENTRY[lang]), ui['go'], ARROW),
        '  <p class="by">%s</p>' % ui['by'],
        '</section>',
        '</main>',
        '<button class="up" id="up" type="button" aria-label="%s">%s<span>%s</span></button>' % (ui['up'], UP, ui['up']),
        '<div class="progress" aria-hidden="true"><i></i><b></b></div>',
        '<script id="data" type="application/json">%s</script>' % ld(D),
        '<script src="/cases/story/page.js"></script>',
    ]
    hdr = ['<div class="grain" aria-hidden="true"></div>'] + story_hdr(lang, other) + [search_overlay(lang).rstrip('\n')]
    pre = '\n<link rel="preload" as="image" href="%s" fetchpriority="high">' % img
    css = '<script>document.documentElement.className += " js";</script>\n<link rel="stylesheet" href="/cases/story/page.css">' + pre
    return (head(lang, ui['title'].format(t=c[2]), c[15], path('en', cid), path('ru', cid), 'article', case_graph(lang, d, c),
                 og_title=c[2], css=css, hdr=False, img=img)
            + '\n'.join(x for x in hdr + body if x.strip()) + '\n' + TAIL.format(lang=lang))


def story_hdr(lang, other):
    """Шапка — та же, что у страницы-скроллителлинга."""
    ui = UI[lang]
    cur = '<button type="button" class="on" aria-current="true">%s</button>' % lang.upper()
    langs = '<a href="%s" hreflang="ru" lang="ru">RU</a>%s' % (other, cur) if lang == 'en' else '<a href="%s" hreflang="en" lang="en">EN</a>%s' % (other, cur)
    return ['<header class="hdr" id="hdr"><div class="hdr-in">',
            '  <a class="logo" href="%s" aria-label="Andre AI Technologies"><img src="%s" alt="AIT" width="44" height="44"></a>' % (home(lang), LOGO),
            '  <div class="hdr-r">' + search_btn(lang),
            '    <div class="lang" id="lang"><button type="button" class="lang-b" id="lang-b" aria-haspopup="true" aria-expanded="false" aria-label="%s"><span>%s</span>%s</button>'
            % (ui['lang'], lang.upper(), CARET),
            '      <div class="lang-m" id="lang-m" hidden>%s</div></div>' % langs,
            '    <a class="btn cta" href="%s">%s%s</a></div>' % (e(ENTRY[lang]), ui['diag'], ARROW),
            '</div></header>']


def story_css():
    """Стили нового вида: общее начало прежних (цвета, кнопки, шапка, поиск) и лента со стрелкой «наверх» — из tools/cases/scrolly/page.css,
    чтобы шапка и карточки не разошлись, — и свои из tools/cases/story/page.css."""
    b = open(os.path.join(SC_SRC, 'page.css'), encoding='utf-8').read()

    def cut(a, z):
        i = b.index(a)
        return b[i:b.index(z, i)]
    return ('/* собрано tools/build_case_pages.py (story_css) — правьте tools/cases/story/page.css и tools/cases/scrolly/page.css */\n'
            + cut(':root{', '/* ── титул кейса') + cut('/* лента «Похожие кейсы»', '/* ── телефон и планшет стоя')
            + open(os.path.join(ST_SRC, 'page.css'), encoding='utf-8').read())


def hub_page(lang, d):
    ui = UI[lang]
    graph = {'@context': 'https://schema.org', '@graph': [
        crumbs_ld([('Andre AI Technologies', '/'), (ui['hub_h1'], None)]),
        {'@type': 'CollectionPage', 'name': ui['hub_h1'], 'description': ui['hub_desc'], 'inLanguage': lang, 'url': SITE + hub(lang)},
    ]}
    by_sub = {}
    for c in d['cases']:
        by_sub.setdefault(sub_of(c[0]), []).append(c)
    body = ['<main class="hub">', '  <h1>%s</h1>' % ui['hub_h1']]
    for code in sorted(by_sub, key=lambda k: (SEGS.index(seg_of(k + '-')), k)):
        name, ex = d['subs'][code]
        body.append('  <section class="cs-sub" id="%s" data-k="%s">' % (code, e(name + ' ' + ex)))
        body.append('  <h2>%s</h2>' % e(name))
        body.append('  <ul class="list">\n%s\n  </ul>' % '\n'.join(card(lang, d, c) for c in sorted(by_sub[code], key=lambda c: c[0])))
        body.append('  </section>')
    body.append('</main>')
    return head(lang, ui['hub_title'], ui['hub_desc'], hub('en'), hub('ru'), 'website', graph) + '\n'.join(body) + '\n' + TAIL.format(lang=lang)


def search_index(d):
    """Индекс поиска со страницы кейса: вид бизнеса (название и примеры) и кейсы — id, значок, заголовок, компания."""
    return json.dumps({'subs': {k: v[0] + ' ' + v[1] for k, v in d['subs'].items()},
                       'c': [[c[0], d['fnBy'][c[1]][3], c[2], c[4]] for c in d['cases']]}, ensure_ascii=False, separators=(',', ':'))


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


SC_SRC = os.path.join(ROOT, 'tools', 'cases', 'scrolly')


def outputs():
    data = load()
    out = {'cases/cases.css': CSS.replace('/*SO-CSS*/\n', SO_CSS), 'cases/cases.js': JS, 'sitemap.xml': sitemap(data), 'robots.txt': ROBOTS}
    # кейсы со схемой (FR-SITE288) — страница-скроллителлинг; у остальных, пока нет пошаговых данных, — прежняя страница
    ready, _ = BF.scrolly_cases({lang: {c[0]: c for c in d['cases']} for lang, d in data.items()})
    for name in ('page.css', 'page.js'):
        out['cases/scrolly/' + name] = open(os.path.join(SC_SRC, name), encoding='utf-8').read()
    out['cases/story/page.css'] = story_css()
    out['cases/story/page.js'] = open(os.path.join(ST_SRC, 'page.js'), encoding='utf-8').read()
    for lang, d in data.items():
        out[hub(lang).strip('/') + '/index.html'] = hub_page(lang, d)
        out[hub(lang).strip('/') + '/search.json'] = search_index(d)
        for c in d['cases']:
            out[path(lang, c[0]).strip('/') + '/index.html'] = case_page(lang, d, c, (ready.get(c[0]) or {}).get(lang))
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
        print('CASE PAGES OK — %d case pages, 2 hubs, search index, sitemap.xml, robots.txt' % n)
        return
    print('✓ %d case pages → cases/, hubs, search index, sitemap.xml, robots.txt' % n)


if __name__ == '__main__':
    main()

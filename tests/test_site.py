# -*- coding: utf-8 -*-
"""Тесты главной andre.technology (index.html) — лендинг-слайды (FR-SITE95..97).

Без зависимостей — запускается и как `python3 tests/test_site.py`, и через pytest.

Прежняя главная (FR-SITE1..12, 17..26, 89..94 в части index.html) заменена
целиком; её тесты остались в истории git и возвращаются вместе с откатом
(точка отката — в AGENTS.md, чекпоинт pr93).

FR-SITE95 — главная: одиннадцать слайдов, холст фиксированной ширины, ИИ-мозг
            из графа, переходы видео ↔ кружок ↔ полоса ↔ «Andre AI».
FR-SITE96 — политика конфиденциальности и условия использования: свои страницы
            на двух языках (tools/build_legal.py), подвал ведёт на них.
FR-SITE97 — соцсети в подвале: у русской и английской версии свои аккаунты.
FR-SITE98 — телефон: заголовки и анимации по центру и по середине экрана.
FR-SITE99 — подвал: иконки почти под меню, «ANDRE AI» с формой — по центру.
FR-SITE100 — составные слова с «ИИ-» — обычный дефис и запрет переноса, без
            неразрывного дефиса U+2011 (его нет в JetBrains Mono).
FR-SITE101 — цены: ползунок «сколько сотрудников», три пакета (ред. 26.11 — по
            FR-SITE113…118).
FR-SITE113…119, NFR-SITE103…105 — цены 26.11: только доллары; «Месяц | Год −17%» над
            ползунком, в «Год» зачёркнутая прежняя цена; группы 1–10 / 11–100 / 101–249 /
            250+ и пакеты ценовой политики; цена меняется на ходу, «≈ $X на сотрудника»;
            без «Начать бесплатно — 1 процесс», под каждым пакетом «Первый процесс —
            бесплатно»; 250+ — «По запросу» и заявка. В браузере (RU и EN, компьютер и
            телефон, ползунок через границы групп, ошибки консоли, высота кнопок) это
            проверяет tools/pricing_check.py.
FR-SITE151 — «ИИ-внедрение» с консультантом (FAQ, пакет, описания), цены без центов, у каждого пакета своя кнопка,
            на телефоне аватар не закрывает карточки цен.
FR-SITE149 (ред. NFR-SITE103) — подгонка цены детерминированная и с уменьшением движения: у того, что
            она ужимает и меряет, нет переходов; цена всегда внутри карточки (в браузере —
            tools/pricing_check.py --fit и test_render_price_fit_is_deterministic_and_inside_the_card).
FR-SITE152…156, NFR-SITE114…119 — цены v4 (владелец 29.11): одно место правды partners/program.json (копию и суммы
            вписывает tools/build_partners.py); ИИ-интервью €10, экспертная проверка от €4,90 за процесс с таблицей
            уровней поверх карточки, Нейроний $100 в месяц, стартовый пакет с Lead €159, «по смете» — заявка; у каждой
            позиции своя кнопка в продукт; FAQ о цене и внедрении — по уровням. В браузере — tools/pricing_check.py.
FR-SITE140…142 — вход с сайта в продукт: до 250 сотрудников кнопка пакета — ссылка на
            strategy.andre.technology/?pkg=…&emp=…&period=…&lang=… (та же вкладка), промокод и
            партнёр из ссылки партнёра идут дальше; у 250+ — прежняя заявка. В браузере
            (test_render_*: Playwright и Chromium, нет их — пропуск) — стенд tools/entry_check.py.
"""
import os
import re
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)


def _read(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _html():
    return _read("index.html")


def _tag(html, pattern):
    """Первый открывающий тег <a …>, внутри которого есть pattern."""
    for m in re.finditer(r"<a\s[^>]*>", html):
        if pattern in m.group(0):
            return m.group(0)
    return None


def _attr(tag, name):
    m = re.search(r'\b%s="([^"]*)"' % re.escape(name), tag)
    return m and m.group(1)


# ── FR-SITE95: устройство главной ──────────────────────────────────────────

SLIDES = ["hero", "change", "maturity", "strategy", "neuronium", "training",
          "cases", "pricing", "faq", "start", "footer"]


def test_slides_in_order():
    ids = re.findall(r'<section class="slide[^"]*" id="([a-z]+)"', _html())
    assert ids == SLIDES, ids


def test_no_dead_links():
    """Владелец: «ты всё заполни» — на проде ни одной ссылки в никуда."""
    html = _html()
    assert 'href="#"' not in html, "осталась ссылка-заглушка href=\"#\""
    assert not re.search(r"<a\s[^>]*\bdata-todo\b", html), "осталась ссылка с пометкой data-todo"
    assert "заглушк" not in html.lower(), "в разметке остались пометки про заглушки"


def test_diagnostic_buttons_lead_to_maturity_in_the_visitor_language():
    """Первый шаг воронки — бесплатная ИИ-диагностика; русская версия ведёт в
    продукт на русском (FR-SITE85/86)."""
    html = _html()
    tags = [m.group(0) for m in re.finditer(r"<a\s[^>]*maturity\.andre\.technology[^>]*>", html)]
    assert len(tags) >= 4, "кнопки диагностики: шапка, первый слайд, зрелость, финал"
    for t in tags:
        assert _attr(t, "data-href-en") == "https://maturity.andre.technology/", t
        assert _attr(t, "data-href-ru") == "https://maturity.andre.technology/?lang=ru", t


def test_strategy_and_landing_links_follow_the_language():
    html = _html()
    st = _tag(html, 'data-href-en="https://strategy.andre.technology/"')
    assert st and _attr(st, "data-href-ru") == "https://strategy.andre.technology/?lang=ru"
    land = _tag(html, 'data-href-en="https://andre.technology/ai-strategy/"')
    assert land and _attr(land, "data-href-ru") == "https://andre.technology/ai-strategy/ru/"
    about = _tag(html, 'data-href-en="https://andre.technology/about/"')
    assert about and _attr(about, "data-href-ru") == "https://andre.technology/about/ru/"
    assert "querySelectorAll('[data-href-ru]')" in html or "$$('[data-href-ru]')" in html, \
        "ссылки переставляются вместе с языком"


def test_ai_brain_link_goes_to_neuronium():
    """Владелец: «где переход в ИИ-брейн — там neuronium.ai»."""
    html = _html()
    m = re.search(r'<a class="link" href="([^"]+)"><span data-i18n="s5\.link">', html)
    assert m and m.group(1) == "https://neuronium.ai/", m and m.group(1)
    assert "'s5.link': 'Discover AI Brain'" in html


def test_language_switch_and_shared_key():
    html = _html()
    assert 'data-lang="en"' in html and 'data-lang="ru"' in html
    assert "localStorage.getItem('ait_lang')" in html, "язык общий с биографией и курсом — ключ ait_lang"
    assert "[?&]lang=(ru|en)" in html, "адрес ?lang= выбирает язык"


def test_head_metadata_is_complete():
    """Набор иконок, превью для соцсетей и разметка организации — как на
    прежней главной (курс сверяет свои фавиконы с главной)."""
    html = _html()
    head = html.split("</head>")[0]
    assert '<link rel="canonical" href="https://andre.technology/">' in head
    icons = re.findall(r'<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>', head)
    assert len(icons) >= 7, icons
    for rel in re.findall(r'href="/((?:favicon|apple-touch|site\.web)[^"]*)"', head):
        assert os.path.exists(os.path.join(_ROOT, rel)), "нет файла " + rel
    for prop in ("og:title", "og:description", "og:image", "og:image:width", "og:image:height", "og:url"):
        assert 'property="%s"' % prop in head, prop
    for name in ("twitter:card", "twitter:title", "twitter:image"):
        assert 'name="%s"' % name in head, name
    assert os.path.exists(os.path.join(_ROOT, "assets/og/andre-ai-technologies.png"))
    assert '"@type": "Organization"' in head and '"legalName": "Andre AI Technologies LTD"' in head
    for alt in ('hreflang="ru"', 'hreflang="en"', 'hreflang="x-default"'):
        assert alt in head, alt


def test_video_and_poster_are_served_from_the_site():
    """Ролик и постер — с корня сайта: живые и на проде, и в локальном превью."""
    html = _html()
    for rel in ("assets/Andre_AIT_video_compressed.mp4", "assets/Andre_AIT_video_compressed_ru.mp4", "andre_ai.jpg"):
        assert "'/%s'" % rel in html or '"/%s"' % rel in html, rel
        assert os.path.exists(os.path.join(_ROOT, rel)), "нет файла " + rel
    assert "https://andre.technology/assets/Andre_AIT" not in html


def test_fixed_canvas_and_single_column_for_small_square_windows():
    """Холст: телефон — 390, компьютер — 1180…1280; небольшое почти квадратное
    окно (браузер на пол-экрана) получает одну колонку, а не ужатый до ~0,6
    компьютерный холст («всё сильно мелко»)."""
    html = _html()
    assert "m = w / h < 0.9 || (w / h <= 1 && w < 900)" in html
    assert "Math.max(1180, Math.min(1280," in html


def test_typewriter_caret_takes_no_room():
    """«Когда текст допечатался, его подбивает вправо»: каретка не занимает
    места в строке и не даёт переноса посреди слова."""
    html = _html()
    rule = re.search(r"\.tw-car \{[^}]*\}", html).group(0)
    assert "display: inline;" in rule and "padding-left: 0.1em;" in rule and "margin-right: -0.1em;" in rule, rule
    assert "inline-block" not in rule


def test_brain_route_runs_strictly_along_graph_edges():
    """Владелец: «двигалось именно по выстроенным связям». Каждая нога пути —
    цепочка СОСЕДНИХ точек графа; после ТЗ две ветки идут параллельно и
    сходятся в «Коде»."""
    html = _html()
    nums = lambda s: [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]
    verts = re.search(r"var BRV = \[(.*?)\],\n", html, re.S).group(1)
    edges = nums(re.search(r"BRE = \[([^\]]*)\]", html).group(1))
    n_v = len(re.findall(r"\[[^\[\]]+\]", verts))
    assert 30 <= n_v <= 60, "мозг из небольшого числа точек: %d" % n_v
    E = set()
    for i in range(0, len(edges), 2):
        a, b = int(edges[i]), int(edges[i + 1])
        E.add((a, b)); E.add((b, a))
    legs = re.findall(r"\[(\d+), (\d+), \[([\d, ]+)\]\]", re.search(r"var BRL = \[(.*?)\];", html, re.S).group(1))
    assert len(legs) == 7, legs
    nodes = [int(v) for v in re.findall(r"\[(\d+), \d\]", re.search(r"var BRN = \[(.*?)\];", html).group(1))]
    into = {}
    for fr, to, path in legs:
        pts = [int(x) for x in path.split(",")]
        assert pts[0] == nodes[int(fr)] and pts[-1] == nodes[int(to)], (fr, to, pts)
        for a, b in zip(pts, pts[1:]):
            assert (a, b) in E, "нога %s→%s идёт не по связи %d-%d" % (fr, to, a, b)
        into[int(to)] = into.get(int(to), 0) + 1
    outs = {}
    for fr, _to, _p in legs:
        outs[int(fr)] = outs.get(int(fr), 0) + 1
    assert max(outs.values()) == 2 and max(into.values()) == 2, "одна развилка и одно слияние"


def test_brain_icons_names_and_loop():
    html = _html()
    assert html.count("'os.n") >= 7 and "data-i18n=\"os.n' + ai + '\"" in html, "имена артефактов"
    assert "BRI = ['\\uf0e0', '\\uf0ae', '\\uf1c0', '\\uf15c', '\\uf5ae', '\\uf121', '\\uf135']" in html, "значки артефактов"
    assert "c = c % B.CL" in html, "сценарий мозга зациклен"
    assert "os.ro1" not in html, "имён ролей в мозге больше нет"


def test_final_strip_slides_to_the_wordmark():
    """Финал: видео → полоса → полоса едет к середине и раскрывается в «Andre AI»
    (без растяжки на всю ширину); обратно — наоборот."""
    html = _html()
    assert "x0 = lerp(S.x, wline.x, kb), x1 = lerp(S.x + S.w, wline.x + wline.w, kb);" in html
    assert "SW(), kb)" not in html, "полоса больше не растягивается на всю ширину экрана"


def test_case_cards_are_the_same_size_and_two_lines_at_most():
    html = _html()
    assert ".mc { width: clamp(18.5rem, 23.5cqw, 20rem); height:" in html
    assert "-webkit-line-clamp: 2;" in html
    ru = re.findall(r'<span data-i18n="c\d">([^<]+)</span>', html)
    assert len(ru) == 9 and all(t.startswith("ИИ-агент ") for t in ru), ru
    en = re.findall(r"'c\d': '([^']+)'", html)
    assert len(en) == 9 and all(t.startswith("AI agent ") for t in en), en


def test_custom_price_does_not_grow_the_cards():
    """«Почему когда Custom выбираю, увеличиваются блоки»: колонки не растут от
    содержимого. NFR-SITE103 (ред. 29.11, NFR-SITE116): строка цены не переносится и
    держит высоту крупного числа (--nf), строка под ценой держит место; длинную цену
    ужимает скрипт по ширине карточки; таблица уровней раскрывается поверх карточки
    проверки — карточка от неё не растёт."""
    html = _html()
    assert ".tiers { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));" in html
    assert "grid-template-rows: subgrid; grid-template-columns: minmax(0, 1fr);" in html, \
        "колонка карточки не шире самой карточки"
    assert (".t-pr .pr-row { display: flex; align-items: flex-start; flex-wrap: nowrap; white-space: nowrap; "
            "min-height: var(--nf); }") in html
    assert ".t-pr .num { font-size: var(--nf);" in html
    assert ".t-pr .t-add { margin: 0.7rem 0 0; min-height: 1.4em;" in html
    assert ".t-inc { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: minmax(0, 1fr);" in html
    assert "function fitPrices()" in html and "shrink(r, $('.num', r), 0.55);" in html
    assert "$$('#pkgs .t-add').forEach(function (a) { shrink(a, a, 0.7); });" in html
    assert ".lv-panel { position: absolute; inset: 0; z-index: 3;" in html, "таблица уровней — поверх карточки"
    assert ".tier.lv-on > :not(.lv-panel) { opacity: 0; }" in html, "не visibility: её переход в 1 мс сорвал бы возврат фокуса"
    assert ("$$(':scope > :not(.lv-panel)', lvPanel.parentNode).forEach(function (el) { if (open) el.setAttribute('inert', ''); "
            "else el.removeAttribute('inert'); });") in html, "под таблицей содержимое карточки неактивно"
    for gone in ("t-was", "t-emp", "t-next", "num.txt"):
        assert gone not in html, gone


# ── FR-SITE152…156 (владелец 29.11): цены v4 — три позиции, стартовый пакет с Lead, «по смете» ──

POSITIONS = ["interview", "review", "neuronium", "starter"]
# FR-SITE155: позиция → пакет продукта в контракте входа (Andre AI, §1)
HOME_PKG = {"interview": "strategy", "review": "transformation", "neuronium": "platform", "starter": "transformation"}


def _program():
    from tools import build_partners as BP
    return BP, BP.load_program()


def _pricing():
    html = _html()
    return html[html.index('<section class="slide" id="pricing"'):html.index('<section class="slide" id="faq"')]


def _card(key):
    sec = _pricing()
    a = sec.index('data-pkg="%s"' % key)
    return sec[a:sec.index("</article>", a)]


def _calc_js():
    """Код цен главной: данные (PROGRAM … PKG) и отрисовка (renderPrices … «по смете»)."""
    html = _html()
    a = html[html.index("/* Цены v4 (FR-SITE152"):html.index("var DIMS = {")]
    b = html[html.index("/* ---------- цены v4 (FR-SITE152…156) ---------- */"):html.index("/* ---------- заявки и рассылка")]
    return a + b


def test_v4_has_three_positions_and_the_starter_pack():
    """FR-SITE153 (владелец 29.11): ИИ-интервью и подготовка 10 процессов — €10 разово; экспертная проверка — от €4,90 за
    процесс по уровню консультанта; Нейроний на 10 процессов — $100 в месяц; стартовый пакет с Lead — €159 разово. Цены от
    размера компании не зависят: ползунка, периода, групп размеров и «По запросу» нет; крупная цена — из program.json."""
    BP, prog = _program()
    html, sec = _html(), _pricing()
    # координатор 29.11: три карточки; стартовый пакет с Lead — строкой внутри «Консультант внедряет» («Рекомендуем», €159, кнопка)
    assert re.findall(r'<article class="tier([^"]*)" data-pkg="(\w+)"', sec) == [("", "interview"), ("", "review"), ("", "neuronium")]
    assert '<em class="t-st-badge" data-i18n="rec">Рекомендуем</em><b data-i18n="p4.s">Стартовый пакет с Lead</b>' in _card("review")
    assert 'data-pick="starter"><span data-i18n="s8.go.starter">Стартовый пакет — <span data-pv="starter.price">€159</span></span>' in _card("review")
    assert sec.index('<h3 class="pr-need st d1" data-i18n="s8.need">') < sec.index('id="pkgs"') < sec.index('class="wf-row') < sec.index('class="pr-quote')
    for key, path, per in (("interview", "interview.price", '<span class="per" data-i18n="s8.once">разово</span>'),
                           ("review", "review.from", '<span class="per" data-i18n="s8.per.p">за процесс</span>'),
                           ("neuronium", "team.tiers.e10.price", '<span class="per" data-i18n="s8.per.m">в месяц</span>')):
        tv = ' data-tv="price"' if key == "neuronium" else ""
        row = '<b class="num" data-pv="%s"%s>%s</b>%s' % (path, tv, BP.big_money(BP.resolve(prog, path), "ru"), per)
        assert row in _card(key), (key, row)
    for key in ("review", "neuronium"):    # ред. 3: у Нейрония — «от» (работа моделей включена, не хватит — докупка)
        assert '<span class="pre" data-i18n="s8.from">от</span><b class="num" data-pv="' in _card(key), key
    got = [BP.money(BP.resolve(prog, p), "ru") for p in ("interview.price", "review.from", "team.tiers.e10.price", "starter.price")]
    assert got == ["€10", "€4,90", "$99", "€159"], got
    # FR-SITE167 (владелец 29.11, ред. 2–5): три позиции в любом сочетании — названия
    for key, i18n, ru, en in (("interview", "p5.s", "ИИ-стратегия с Andre AI", "AI strategy with Andre AI"),
                              ("review", "p5.r", "Консультант внедряет", "A consultant implements it"),
                              ("neuronium", "p5.n", "Нейроний Workforce", "Neuronium Workforce")):
        assert '<p class="t-name" data-i18n="%s">%s</p>' % (i18n, ru) in _card(key) and "'%s': '%s'" % (i18n, en) in html, key
    assert 'data-i18n="s8.need">Что вам нужно? Любое сочетание<' in sec and "'s8.need': 'What do you need? Any combination'" in html
    for gone in ('id="emp-n"', 'id="period"', 'id="bands"', 'data-period=', "Сотрудников", "−17%", "По запросу", "On request",
                 "Team size", "на сотрудника", "per employee", "var BANDS", "YEAR_PAID", "BOOT", "pkgPrice", "perEmp",
                 "Сколько у вас сотрудников", "How many employees"):     # ред. 4: ступень — рабочие силы, не сотрудники компании
        assert gone not in html, gone
    assert not re.search(r"(?i)токен|token", html), "ред. 5: слова «токены» на сайте нет — работа моделей включена в рабочие силы"
    assert 'data-i18n="s8.gift">ИИ-диагностика и первый процесс — бесплатно<' in sec
    assert "'s8.gift': 'AI assessment and your first process are free'" in html
    assert 'data-i18n="s8.first">Первый процесс из 10 — бесплатно<' in _card("interview"), "первый процесс входит в первый блок из 10"
    assert "'s8.first': 'First process of 10 — free'" in html


def test_pricing_money_format_follows_the_owner_table():
    """NFR-SITE114: деньги — в центах из program.json; «€10», «€159», «$100» — без лишних центов, «€4,90» — с центами;
    в таблице уровней «за 10» — с центами, как у владельца («€49,00»); по-английски «€4.90», «€1,620». Те же правила у
    сборщика (tools/build_partners.py) и у скрипта страницы (money, bigMoney)."""
    BP, prog = _program()
    js = _calc_js()
    assert BP.money({"eur": 1000}, "ru") == "€10" and BP.money({"eur": 15900}, "en") == "€159"
    assert BP.money({"eur": 490}, "ru") == "€4,90" and BP.money({"eur": 490}, "en") == "€4.90"
    assert BP.money({"eur": 4900}, "ru", True) == "€49,00" and BP.money({"eur": 4900}, "en", True) == "€49.00"
    assert BP.money({"eur": 162000}, "ru") == "€1\u00a0620" and BP.money({"usd": 240000}, "en") == "$2,400"
    assert BP.big_money({"eur": 490}, "ru") == '<span class="cur">€</span>4<small>,90</small>'
    for line in ("var SIGN = { eur: '€', usd: '$' };",
                 "return { s: SIGN[cur], d: String(d), r: r, dec: L === 'en' ? '.' : ',', sep: L === 'en' ? ',' : '\\u00a0' }; }",
                 "return q.s + q.d.replace(/\\B(?=(\\d{3})+(?!\\d))/g, q.sep) + (q.r || always ? q.dec + (q.r < 10 ? '0' : '') + q.r : ''); }",
                 "var h = big ? bigMoney(o, state.lang) : money(o, state.lang, el.hasAttribute('data-c'));"):
        assert line in js, line
    sec = _pricing()
    for lv in prog["levels"]:
        row = '<tr><th scope="row">%s</th><td data-pv="levels.%s.client">%s</td><td data-pv="levels.%s.client10" data-c>%s</td></tr>' % (
            lv["name"], lv["id"], BP.money(lv["client"], "ru"), lv["id"], BP.money(lv["client10"], "ru", True))
        assert row in sec, row
    assert "₽" not in _html()


def test_levels_table_opens_over_the_review_card():
    """FR-SITE154, NFR-SITE117: у экспертной проверки — «от €4,90 за процесс» и «Цены по уровням»: кнопка с aria-expanded
    раскрывает таблицу восьми уровней поверх карточки (role=region с заголовком), крестик «Свернуть» и Esc сворачивают,
    фокус — в таблицу и обратно на кнопку."""
    card = _card("review")
    assert '<button type="button" class="lv-open" aria-expanded="false" aria-controls="lv-panel">' in card
    assert '<div class="lv-panel" id="lv-panel" role="region" aria-labelledby="lv-h" hidden>' in card
    assert 'data-i18n="s8.lv.h">Цены по уровням</p>' in card and "'s8.lv.h': 'Prices by level'" in _html()
    assert '<button type="button" class="lv-x" data-lv-close aria-label="Свернуть цены по уровням" data-i18n-aria="lv">' in card
    assert "lv: 'Свернуть цены по уровням'" in _html() and "lv: 'Collapse prices by level'" in _html()
    assert re.findall(r'<tr><th scope="row">([^<]+)</th>', card) == ["Junior", "Junior+", "Middle", "Middle+", "Senior", "Lead", "Head", "Chief"]
    js = _calc_js()
    for line in ("lvBtn.setAttribute('aria-expanded', open ? 'true' : 'false');",
                 "lvPanel.hidden = !open; lvPanel.parentNode.classList.toggle('lv-on', open);",
                 "if (open && focus) { try { $('.lv-x', lvPanel).focus({ preventScroll: true }); } catch (e) {} }",
                 "else if (!open && was && focus) { try { lvBtn.focus({ preventScroll: true }); } catch (e) {} }",
                 "if (e.key === 'Escape' || e.key === 'Esc') { e.preventDefault(); e.stopPropagation(); levels(false, true); }"):
        assert line in js, line
    assert 'data-i18n="s8.lv.note">Цена — пропорционально числу процессов. 10 процессов — около часа работы консультанта.</p>' in card


def test_each_position_has_its_own_button_into_the_product():
    """FR-SITE155 (ред. FR-SITE140): у каждой позиции своя кнопка с ценой — «Начать интервью — €10», «Заказать проверку — от
    €4,90», «Подключить Нейроний — $100/мес», «Стартовый пакет — €159»; кнопка — ссылка в продукт по контракту входа (тот же
    адрес, что у прежних кнопок пакетов, без размера команды и периода): пакет продукта по смыслу позиции и язык страницы;
    промокод и партнёр из ссылки партнёра — как прежде (FR-SITE141)."""
    BP, prog = _program()
    sec, js, html = _pricing(), _calc_js(), _html()
    labels = re.findall(r'<a class="t-go(?: t-go2)?" href="([^"]+)" data-pick="(\w+)"><span data-i18n="s8\.go\.(\w+)">(.*?)</span><i', sec)
    assert [(p, k) for _h, p, k, _t in labels] == [(k, k) for k in ("interview", "review", "starter", "neuronium")]   # стартовый — в карточке проверки
    want = {"interview": "Начать интервью — €10", "review": "Заказать проверку — от €4,90", "neuronium": "Подключить Нейроний — от $99/мес",
            "starter": "Стартовый пакет — €159"}
    for href, key, _k, text in labels:
        assert href == "https://strategy.andre.technology/?pkg=%s&amp;employees=10&amp;lang=ru" % HOME_PKG[key], (key, href)
        assert re.sub(r"<[^>]+>", "", text) == want[key], (key, text)
    for en in ("'s8.go.interview': 'Start the interview — <span data-pv=\"interview.price\">€10</span>'",
               "'s8.go.review': 'Order a review — from <span data-pv=\"review.from\">€4.90</span>'",
               "'s8.go.neuronium': 'Connect Neuronium — from <span data-pv=\"team.tiers.e10.price\" data-tv=\"price\">$99</span>/mo'",
               "'s8.go.starter': 'Starter pack — <span data-pv=\"starter.price\">€159</span>'"):
        assert en in html, en
    assert "var PKG = { interview: 'strategy', review: 'transformation', neuronium: 'platform', starter: 'transformation' };" in js
    assert ("function entryUrl(key) { return PRODUCT + '?pkg=' + (V4 ? PKG4 : PKG)[key] + '&employees=' + tierOf(EMP).employees + '&lang=' + "
            "state.lang + REF; }") in js   # FR-SITE163, FR-SITE168
    assert "$$('#pkgs .t-go').forEach(function (a) { a.setAttribute('href', entryUrl(a.getAttribute('data-pick'))); });" in js
    assert "var PRODUCT = 'https://strategy.andre.technology/';" in js and '<button class="t-go"' not in sec and "target=" not in sec
    from tools import entry_check as E
    assert E.HOME_PKG == HOME_PKG and E.home_expected("review", "en", E.PROMO_REF) == \
        "https://strategy.andre.technology/?pkg=transformation&employees=10&lang=en&promo=NIKA10&partner=nika-vetrova"
    assert E.home_expected("review", "en", E.PROMO_REF, v4=True, employees=300) == \
        "https://strategy.andre.technology/?pkg=review&employees=300&lang=en&promo=NIKA10&partner=nika-vetrova"


def test_quote_opens_the_lead_form():
    """FR-SITE155: «Буткемп и сложные работы — по смете» — ссылка «Запросить смету» открывает прежнюю заявку (FormSubmit) с
    источником «Pricing: quote (bootcamp, custom work)»; её адрес — письмо с той же темой (для Ctrl/Cmd-клика)."""
    sec, js, html = _pricing(), _calc_js(), _html()
    assert '<span data-i18n="s8.quote">Буткемп и сложные работы — по смете</span>' in sec
    assert '<a class="link" href="mailto:admin@andre.technology?subject=Pricing%3A%20quote" data-quote aria-haspopup="dialog">' in sec
    assert "var QUOTE_SOURCE = 'Pricing: quote (bootcamp, custom work)';" in js
    assert "e.preventDefault(); openLead(QUOTE_SOURCE, 'quote'); });" in js
    assert "$('#pricing [data-quote]').setAttribute('href', 'mailto:admin@andre.technology?subject=' + encodeURIComponent(QUOTE_SOURCE));" in js
    assert "quote: ['Смета', 'Оставьте контакт — пришлю смету: буткемп, интеграции, встречи, пилот.']" in html
    assert "var LEAD_ENDPOINT = 'https://formsubmit.co/ajax/admin@andre.technology';" in html


def test_partner_promo_is_read_before_the_address_is_rewritten():
    """FR-SITE141: промокод и партнёр (ссылка партнёра andre.technology/?promo=…&partner=…)
    берутся из адреса при разборе скрипта — до первого показа слайда, который переписывает адрес
    на ?lang=… (syncUrl остаётся прежним); только латиница, цифры, «_» и «-», до 64 знаков; та же
    выборка — на лендинге ИИ-стратегии."""
    html, land = _html(), _read("assets/strategy.js")
    assert html.index("var REF = (function () {") < html.index("go(start, true);")
    assert "history.replaceState(null, '', location.pathname + '?lang=' + state.lang + (state.i > 0 ? '#' + ORDER[state.i] : ''));" in html
    for line in ("['promo', 'partner'].forEach(function (k) {",
                 "var m = new RegExp('[?&]' + k + '=([^&#]*)').exec(location.search), v = '';",
                 "if (m) { try { v = decodeURIComponent(m[1].replace(/\\+/g, ' ')); } catch (e) {} }",
                 "if (/^[A-Za-z0-9_-]{1,64}$/.test(v)) out += '&' + k + '=' + encodeURIComponent(v);"):
        assert line in html and line in land, line


def test_lead_form_payload_is_unchanged():
    """FR-SITE142, FR-SITE155: заявка «по смете» — прежняя: тот же канал FormSubmit и те же поля, промокода в ней нет."""
    html = _html()
    assert ("var payload = { name: (ln.value || '').trim() || '—', email: em, interested_in: state.lead, page: location.href, "
            "submitted_at: new Date().toISOString(), _subject: 'New lead — andre.technology', _template: 'table', _captcha: 'false' };") in html


def test_spec_lists_the_entry_requirements_and_their_tests():
    """Трассировка FR-SITE140…148, NFR-SITE111…113: у каждого — раздел в спеке, каждый названный
    там тест есть в своём файле (test_site, test_strategy, test_partners)."""
    spec = _read("SPEC-SITE.md")
    sec = spec[spec.index("## Вход с сайта в продукт и партнёры через продукт"):]
    for n in range(140, 149):
        assert "### FR-SITE%d — " % n in sec, "нет FR-SITE%d" % n
    for n in range(111, 114):
        assert "### NFR-SITE%d — " % n in sec, "нет NFR-SITE%d" % n
    for mod in ("test_site", "test_strategy", "test_partners"):
        src = _read("tests/%s.py" % mod)
        named = set(re.findall(r"%s\.(test_\w+)" % mod, sec))
        assert named, mod
        missing = sorted(t for t in named if "\ndef %s(" % t not in src)
        assert not missing, (mod, missing)


def test_spec_lists_the_v4_requirements_and_their_tests():
    """Трассировка FR-SITE152…172, NFR-SITE114…125: у каждого — раздел в спеке, каждый названный там тест есть в своём файле."""
    spec = _read("SPEC-SITE.md")
    sec = spec[spec.index("## Цены v4 и руководство партнёров"):]
    for n in range(152, 173):
        assert "### FR-SITE%d — " % n in sec, "нет FR-SITE%d" % n
    for n in range(114, 126):
        assert "### NFR-SITE%d — " % n in sec, "нет NFR-SITE%d" % n
    for mod in ("test_site", "test_partners", "test_strategy"):
        src = _read("tests/%s.py" % mod)
        named = set(re.findall(r"%s\.(test_\w+)" % mod, sec))
        assert named, mod
        missing = sorted(t for t in named if "\ndef %s(" % t not in src)
        assert not missing, (mod, missing)


def test_price_fit_has_no_transitions_to_wait_for():
    """FR-SITE149 (ред. NFR-SITE103): подгонка цены меняет кегль и в том же кадре меряет ширину. При
    prefers-reduced-motion общее правило сайта даёт каждому элементу переход в 1 мс (transition-property
    по умолчанию all) — смена кегля шла переходом, замер видел прежнюю раскладку, подгонки чередовали
    «влезло» и «вылезло». Поэтому у ужимаемого и меряемого переходов нет, а общее правило — прежнее."""
    html = _html()
    rule = "#pkgs .t-pr, #pkgs .t-pr *, #pkgs .t-c, #pkgs .t-c *, #pricing .frame > .inner { transition: none !important; }"
    assert rule in html
    assert ("*, *::before, *::after { animation-duration: 0.001s !important; animation-iteration-count: 1 !important; "
            "transition-duration: 0.001s !important; transition-delay: 0s !important; }") in html, "общее правило не трогаем"
    js = _calc_js()
    for line in ("$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });",
                 "$$('#pkgs .t-add').forEach(function (a) { shrink(a, a, 0.7); });",
                 "$$('#pkgs .t-inc button').forEach(function (b) { var c = $('.t-c', b); if (c) shrink(b, c, 0.7); });",
                 "inn.style.zoom = ''; fitPrices();"):
        assert line in js, "ужимаются ровно те элементы, у которых нет переходов: " + line
    assert "document.fonts.ready.then(function () { placeLang(); mobLayout(); buildRoad(); fitPricing(); });" in html
    assert "document.fonts.addEventListener('loadingdone', function () { placeLang(); mobLayout(); buildRoad(); fitPricing(); });" in html
    spec = _read("SPEC-SITE.md")
    sec = spec[spec.index("### FR-SITE149 — "):]
    sec = sec[:sec.index("\n## ")]
    named = set(re.findall(r"test_site\.(test_\w+)", sec))
    assert len(named) >= 2 and all("\ndef %s(" % t in _read("tests/test_site.py") for t in named), named


def test_position_button_label_fits_inside_its_padding():
    """FR-SITE161 (координатор 29.11, снимок main-ru-1440x900: «Подключить Нейроний — $100/мес →» прижат к левому краю, отступа нет):
    надпись кнопки позиции — внутри отступов кнопки; длинная («Заказать проверку — от €4,90», «Подключить Нейроний — $100/мес»,
    английские) ужимается тем же расчётом, что цена (не меньше 0,7 кегля), а мерится по содержимому: у центрированной надписи
    переполнение уходит в обе стороны, и scrollWidth видел только половину; у ужимаемой надписи нет переходов (FR-SITE149). В Chromium —
    tools/pricing_check.py (goOut) и test_render_price_fit_is_deterministic_and_inside_the_card (1440, 1280, 1024, 390; RU и EN)."""
    html, js = _html(), _calc_js()
    assert "function shrinkGo(a) {" in js and "$$('#pkgs .t-go').forEach(shrinkGo);" in js
    assert ("w = Math.max(label.offsetWidth, label.scrollWidth), over = w + (icon && icon !== label ? icon.offsetWidth + (parseFloat(cs.columnGap) || 0) : 0) - room;") in js
    assert "var fs = parseFloat(getComputedStyle(label).fontSize), f = Math.max(fs * 0.7, fs * (w - over - 1) / w);" in js
    assert "if (f < minFont()) { label.style.fontSize = minFont() + 'px'; a.classList.add('fit-wrap'); return; }" in js, "не мельче 12,6 px — перенос"
    assert "if (over <= 1) return;" in js, "ширины округлены до пикселя — перебор в 1 px не ужимаем"
    assert "#pkgs .t-go > span, #pkgs .t-go > span * { transition: none !important; }" in html
    from tools import pricing_check as PRC
    assert "goOut:" in PRC.MAIN and "spill: spill.concat(go)" in PRC.FIT


def test_pricing_slide_never_scrolls_inside():
    """FR-SITE95, NFR-SITE103/116: внутри слайдов прокрутки нет — на коротком окне содержимое ужимается целиком; на телефоне
    кнопки позиций, «Цены по уровням», «Свернуть» и «Запросить смету» — не ниже 44 px."""
    html = _html()
    assert "function fitPricing()" in html
    assert "inn.style.zoom = (z * room / now * 0.995).toFixed(4);" in html
    assert "buildRoad(); fitPricing(); });" in html, "после загрузки шрифта"
    assert "placeLang(); fitPricing(); if (ORDER[state.i] === 'pricing')" in html, "при смене размера окна"
    assert ".tier .t-go { min-height: 44px; }" in html
    assert ".lv-x { top: 0.3rem; right: 0.3rem; width: 44px; height: 44px; }" in html and ".t-inc .lv-open { min-height: 44px; }" in html
    assert ".pr-quote .link { display: inline-flex; align-items: center; min-height: 44px;" in html
    assert "@container stage (max-width:1023px) { .tiers .tier.starter { order: -1; } }" in html, "на телефоне первым — стартовый пакет"


def test_faq_prices_follow_v4():
    """FR-SITE156 (ред. FR-SITE114/151): ответы FAQ о цене не спорят с позициями: стратегия — ИИ-интервью и подготовка 10
    процессов за €10 разово, не по размеру компании; платформа — $100 за оплаченный месяц, стартовый пакет €159; внедрение —
    по уровню консультанта от €4,90 (Junior) до €18,90 (Chief) за процесс, 10 процессов — около часа, платят за принятый
    результат, срок — неделя. Без «$7,14», «$50 в час», «до 120 процессов» и сетки по размеру; суммы — из program.json."""
    html = _html()
    for gone in ("$7,14", "$7.14", "$50 в час", "$50/hour", "до 120 процессов", "Up to 120", "≤120", "$29", "2 900", "$2,500",
                 "до 10 сотрудников", "up to 10 employees", "101–249", "250+", "в зависимости от размера компании",
                 "depending on company size", "как за 10 месяцев", "A year costs 10 months"):
        assert gone not in html, gone
    assert ('<p data-i18n="fa.s5">ИИ-интервью и подготовка 10 процессов — <span data-pv="interview.price">€10</span> разово, '
            'цена не зависит от размера компании. ИИ-диагностика и первый процесс — бесплатно: первый процесс входит в первый блок из 10.</p>') in html
    # FR-SITE167 (ред. 4–5): Нейроний Workforce — помесячно по рабочим силам, «от», работа моделей включена, не хватит — докупка; без «токенов»
    assert ('<p data-i18n="fa.o6">Нейроний Workforce — помесячно по рабочим силам: сколько сотрудников на полный день заменяют ваши ИИ-агенты, '
            'как лошадиные силы, только человеческие. От <span data-pv="team.tiers.e1.price">$19</span> за 1, от '
            '<span data-pv="team.tiers.e10.price">$99</span> за 10, от <span data-pv="team.tiers.e1000.price">$9\u00a0999</span> за 1000 — около '
            '<span data-pv="team.topup.price">$10</span> за рабочую силу; работа моделей включена, не хватит — докупите рабочие силы по '
            '<span data-pv="team.topup.price">$10</span>. Больше 1000 — по договору. Стартовый пакет с Lead — '
            '<span data-pv="starter.price">€159</span> разово: интервью и базовая проверка 10 процессов, подписка — отдельно.</p>') in html
    assert ('<p data-i18n="fa.t4">По уровню консультанта: от <span data-pv="levels.junior.client">€4,90</span> за процесс у Junior до '
            '<span data-pv="levels.chief.client">€18,90</span> у Chief. 10 процессов — около часа работы консультанта. Платите только '
            'за принятый результат, срок — неделя.</p>') in html
    assert ("'fa.t4': 'By consultant level: from <span data-pv=\"levels.junior.client\">€4.90</span> per process with a Junior to "
            "<span data-pv=\"levels.chief.client\">€18.90</span> with a Chief.") in html
    assert "'fa.s5': 'The AI interview and 10 prepared processes — <span data-pv=\"interview.price\">€10</span> one-time" in html
    assert ("'fa.o6': 'Neuronium Workforce is paid monthly by workforce — how many full-time employees’ worth of work your AI agents do, like "
            "horsepower, only human: from <span data-pv=\"team.tiers.e1.price\">$19</span> for 1") in html


def test_v4_prices_come_only_from_the_program():
    """NFR-SITE119: в слайде цен и ответах FAQ о цене каждая сумма — элемент data-pv с путём в partners/program.json (руками
    чисел нет), копия program.json на странице совпадает с файлом, а сборщик ничего не меняет (`tools/build_partners.py
    --check`)."""
    import json
    BP, prog = _program()
    html = _html()
    inline = re.search(r'<script type="application/json" id="program-data">(.*?)</script>', html, re.S).group(1)
    assert json.loads(inline.replace("<\\/", "</")) == prog
    assert BP.render_main(html, prog) == html, "главная устарела: python3 tools/build_partners.py"
    faq = html[html.index('<section class="slide" id="faq"'):html.index('<section class="slide scene" id="start"')]
    en = html[html.index("  var EN = {"):html.index("\n  };", html.index("  var EN = {"))]
    for part in (_pricing(), faq, en):
        bare = BP.PV_RE.sub("", part)
        assert not re.search(r"[€$]\s?\d", bare), re.findall(r".{30}[€$]\s?\d.{10}", bare)[:3]
    for path in set(re.findall(r'data-pv=\\?"([a-z0-9_.\-]+)', html)):
        assert BP._money_ok(BP.resolve(prog, path)), path


def test_home_and_the_landing_left_the_size_grid():
    """FR-SITE152 (ред. FR-SITE119, NFR-SITE105), FR-SITE162: главная и лендинг ИИ-стратегии считают по program.json — сетки по
    размеру компании (группы, буткемп по ставке, «год = 10 месяцев», пакеты по размеру) нет ни на одной странице и ни в одном
    сборщике; позиции и карта позиция → пакет продукта — одни у главной и у лендинга."""
    from tools import build_strategy as B
    html = _html()
    assert "{ id: '1–10', hi: 10" not in html and "BANDS" not in html
    for gone in ("BANDS", "BOOTCAMP_CENTS", "BOOTCAMP_HOURS", "YEAR_PAID", "PACKAGES", "band_of", "package_price", "per_employee"):
        assert not hasattr(B, gone), gone
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        page = _read(rel)
        for gone in ('id="calc-n"', "data-period", "calc-bands", "250+"):
            assert gone not in page, (rel, gone)
    assert list(B.POSITIONS) == POSITIONS and B.PKG_V3 == HOME_PKG


def test_footer_antropolis_mark_is_centred_over_the_socials():
    html = _html()
    assert ".foot .f-hg { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);" in html
    assert ".foot .f-hg .antro { justify-self: start; white-space: nowrap; gap: 0.55rem; margin: 0 0 0 -0.675rem; }" in html


def test_no_cookie_banner():
    """FR-SITE88: сайт не ставит cookie — баннера нет; язык живёт в localStorage."""
    html = _html()
    assert "document.cookie" not in html and "cookie-banner" not in html



def test_phone_titles_and_animations_are_centred():
    """FR-SITE98. Владелец: «по середине пусть тайтлы и анимации будут всё же на
    мобиле … по центру, по середине». На телефоне заголовки — по центру ширины;
    пара «заголовок + анимация» — ровно по середине экрана под шапкой
    («тут не по середине, а к верху» — потолок по кружку снят)."""
    html = _html()
    css = re.search(r"@container stage \(max-width:767px\) \{\n    \.split > :first-child, \.pr-h > div:first-child, \.faq > \.st \{ text-align: center; \}(.*?)\n  \}", html, re.S)
    assert css, "правило центровки заголовков на телефоне"
    assert ".split .kicker, .split .actions, .pr-h .kicker, .faq .kicker { justify-content: center; }" in css.group(1)
    assert "bub = $('#bubble-probe'), bt = (bub ? rr(bub).top : lim) - 12" in html
    assert "sh = Math.floor((lim - t0 - bh) / 2)" in html, "ровно по середине экрана под шапкой"
    assert "bt - t0 - bh" not in html, "потолок «не ниже кружка» прижимал высокие рисунки к верху"
    assert "if (sh > 0) { sp.style.marginTop = sh + 'px';" in html
    assert "sp.style.marginTop = ''" in html, "сдвиг сбрасывается при каждом пересчёте"


def test_phone_cases_title_is_centred_too():
    """FR-SITE98 ред. 2: «следующий блок тоже — тайтл влево уехал». У «Кейсов»
    обёртка заголовка — flex: её блок ужимался по тексту и стоял слева."""
    assert ".cases-h { justify-content: center; } .cases-h > div { width: 100%; }" in _html()


def test_footer_icons_under_menu_and_wordmark_with_form_centred():
    """FR-SITE99. Владелец: «в последнем блоке иконки ещё выше поднять — почти
    под меню, но с отступом; по центру — Andre AI, строку подписки чуть выше».
    Верх подвала — сразу под шапкой; по середине экрана — пара «ANDRE AI + форма»."""
    html = _html()
    assert ".foot .f-top { justify-content: flex-start !important; padding-top: clamp(0.45rem, 1.4cqh, 0.95rem); }" in html
    assert ".foot { --fgap: clamp(0.55rem, 1.5cqh, 0.95rem); --fx: calc((2.5rem + var(--fgap)) / 2); }" in html
    assert ".foot .f-mid, .foot .f-bot .news { position: relative; top: calc((var(--hdr) + clamp(0.4rem, 2cqh, 1.4rem) - 2rem) / -2 - var(--fx)); }" in html
    assert ".foot .f-bot .news { margin-top: var(--fgap) !important;" in html

# ── FR-SITE96: политика и условия ──────────────────────────────────────────

LEGAL = {"privacy": ("/privacy/", "/privacy/ru/"), "terms": ("/terms/", "/terms/ru/")}


def test_footer_links_to_legal_pages_in_the_visitor_language():
    html = _html()
    for key, (en, ru) in LEGAL.items():
        t = _tag(html, 'data-href-en="%s"' % en)
        assert t and _attr(t, "data-href-ru") == ru and _attr(t, "href") == ru, (key, t)
        assert os.path.exists(os.path.join(_ROOT, en.strip("/"), "index.html"))
        assert os.path.exists(os.path.join(_ROOT, ru.strip("/"), "index.html"))


def test_legal_pages_are_built_from_the_generator():
    """Страницы собирает tools/build_legal.py; сборка воспроизводит файлы в git
    байт в байт — правка текста только через генератор."""
    from tools import build_legal
    before = {}
    for en, ru in LEGAL.values():
        for p in (en, ru):
            rel = p.strip("/") + "/index.html"
            before[rel] = _read(rel)
    build_legal.build()
    for rel, txt in before.items():
        assert _read(rel) == txt, rel + ": файл в git расходится с генератором"


def test_legal_pages_content():
    for kind, (en, ru) in LEGAL.items():
        for path, lang in ((en, "en"), (ru, "ru")):
            html = _read(path.strip("/") + "/index.html")
            assert '<html lang="%s">' % lang in html
            assert '<link rel="canonical" href="https://andre.technology%s">' % path in html
            assert "admin@andre.technology" in html and "Andre AI Technologies LTD" in html
            assert "localStorage.setItem('ait_lang', '%s')" % lang in html
            assert 'href="#"' not in html
    assert "no cookies" in _read("privacy/index.html") and "не ставит cookie" in _read("privacy/ru/index.html"), \
        "политика совпадает с FR-SITE88: cookie нет"


# ── FR-SITE97: соцсети по языку ─────────────────────────────────────────────

SOCIAL = {
    "YouTube": ("https://www.youtube.com/@andre_dataist", "https://www.youtube.com/@andre.dataist"),
    "Instagram": ("https://www.instagram.com/andre_dataist", "https://www.instagram.com/andre.dataist"),
    "TikTok": ("https://www.tiktok.com/@andre_dataist", "https://www.tiktok.com/@andre.dataist"),
}


def test_socials_follow_the_language():
    html = _html()
    for label, (ru, en) in SOCIAL.items():
        t = _tag(html, 'aria-label="%s"' % label)
        assert t, label
        assert _attr(t, "data-href-ru") == ru and _attr(t, "data-href-en") == en and _attr(t, "href") == ru, t
    x = _tag(html, 'aria-label="X"')
    assert _attr(x, "href") == "https://x.com/andre_dataist" and 'data-only="en"' in x
    tg = _tag(html, 'aria-label="Telegram"')
    assert _attr(tg, "href") == "https://t.me/andre_dataist" and 'data-only="ru"' in tg
    assert '<i class="fa-solid fa-paper-plane"></i></a>' in html[html.index('aria-label="Telegram"'):][:200], \
        "Telegram в подвале — простой самолётик"
    assert _attr(_tag(html, 'aria-label="LinkedIn"'), "href") == "https://www.linkedin.com/in/andre-kuzminykh/"



def test_compound_words_use_a_glyph_the_font_has():
    """FR-SITE100: «ИИ_Старатегия» вместо «ИИ-стратегия» (владелец 2026-11-02).
    Заголовки набраны JetBrains Mono, а в нём нет неразрывного дефиса U+2011
    (`&#8209;`) — браузер дорисовывал знак из чужого шрифта, и на части
    устройств он выглядел подчёркиванием. Теперь дефис обычный, а от
    переноса слово держит класс `.nw` (white-space: nowrap)."""
    html = _read("index.html")
    assert "&#8209;" not in html and "\u2011" not in html
    assert ".nw { white-space: nowrap; }" in html
    for word in ("ИИ-экономику", "ИИ-диагностики", "ИИ-компании", "ИИ-операционная",
                 "ИИ-стратегии", "ИИ-трансформации", "ИИ-трансформацию"):
        assert re.search(r'class="[^"]*\bnw\b[^"]*">' + word, html), word


# ── в браузере: вход в продукт (FR-SITE140…142) ───────────────────────────
# Playwright и Chromium (/opt/pw-browsers/chromium или CHROMIUM_PATH); нет их — проверки пропускаются, а не валят прогон.

class Skip(Exception):
    pass


_B = {}


def _skip(msg):
    """Под pytest — его пропуск; при запуске файлом — Skip, его ловит блок запуска внизу."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        import pytest
        pytest.skip(msg)
    raise Skip(msg)


def _stand():
    """Стенд tools/entry_check.py: сервер сайта и Chromium без выхода наружу — один на файл."""
    if "stand" in _B:
        return _B["E"], _B["stand"]
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    from tools import entry_check as E
    if not os.path.exists(E.PC.CHROMIUM):
        _skip("нет Chromium: " + E.PC.CHROMIUM)
    st = E.Stand(E.PC.playwright())     # Playwright — один на процесс (tools/partners_check.py), браузер — свой
    _B.update(E=E, stand=st)
    import atexit
    atexit.register(st.close)
    return E, st


def test_render_package_buttons_lead_into_the_product():
    """FR-SITE140, FR-SITE155 в Chromium: компьютер и телефон, RU и EN — кнопка каждой позиции — ссылка на вход в продукт с
    пакетом по смыслу позиции и языком страницы, надпись — с ценой из program.json; EN | RU меняет язык и в адресе, и суммы."""
    E, st = _stand()
    BP, prog = _program()
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            ctx, pg = st.page(size, lang, touch=size == E.PHONE)
            E.open_home(pg, st.base, lang)
            got = E.home_links(pg)
            for key in POSITIONS:
                assert got[key] == (E.home_expected(key, lang), None, "A"), (size, lang, key, got[key])
            cards = E.home_cards(pg)
            for key, path in (("interview", "interview.price"), ("review", "review.from"), ("neuronium", "team.tiers.e10.price"), ("starter", "starter.price")):
                m = BP.money(BP.resolve(prog, path), lang)
                assert m in cards[key]["price"] and m in cards[key]["go"], (size, lang, key, cards[key])
            other = "en" if lang == "ru" else "ru"
            pg.click('.lang [data-lang="%s"]' % other)
            assert E.home_links(pg)["neuronium"][0] == E.home_expected("neuronium", other)
            assert BP.money(prog["review"]["from"], other) in E.home_cards(pg)["review"]["price"]
            assert not [x for x in pg.errors if "Failed to load resource" not in x], pg.errors
            ctx.close()


def test_render_partner_link_promo_reaches_the_product():
    """FR-SITE141 в Chromium: главная, открытая по ссылке партнёра (?promo=NIKA10&partner=…), несёт
    их в продукт — и после того как переписала адрес на ?lang=…, и после перехода по слайдам;
    посторонние значения отбрасываются; нажатие — переход в продукт в той же вкладке."""
    E, st = _stand()
    for lang in ("ru", "en"):
        ctx, pg = st.page(lang=lang)
        E.open_home(pg, st.base, lang, E.PROMO_QS)
        assert "promo=" not in pg.url and "lang=" + lang in pg.url, "главная переписала адрес — промокод взят до этого"
        got = E.home_links(pg)
        assert all(got[k][0] == E.home_expected(k, lang, E.PROMO_REF) for k in POSITIONS), got
        pg.evaluate("location.hash = '#faq'")
        pg.wait_for_function("document.querySelector('#faq').classList.contains('on')")
        pg.evaluate("location.hash = '#pricing'")
        pg.wait_for_function("document.querySelector('#pricing').classList.contains('on')")
        pg.click('#pkgs .t-go[data-pick="neuronium"]')
        pg.wait_for_url(E.PRODUCT + "**")
        assert pg.url == E.home_expected("neuronium", lang, E.PROMO_REF) and len(ctx.pages) == 1, pg.url
        ctx.close()
    for qs, ref in (("promo=%3Cb%3Ex%3C%2Fb%3E&partner=nika-vetrova", "&partner=nika-vetrova"),
                    ("promo=NIKA10&partner=" + "a" * 65, "&promo=NIKA10"),
                    ("promo=NIKA%2010&partner=", ""), ("utm_source=newsletter", "")):
        ctx, pg = st.page()
        E.open_home(pg, st.base, "ru", qs)
        assert E.home_links(pg)["interview"][0] == E.home_expected("interview", "ru", ref), qs
        ctx.close()


def test_workforce_card_chips_and_tier_prices():
    """FR-SITE166, FR-SITE167 (владелец 29.11, ред. 3–5): карточка «Нейроний Workforce» — «от» и цена ступени по умолчанию (10 → $99),
    «≈ $9,90 за рабочую силу», «Работа моделей включена», «Сколько рабочих сил вам нужно?» с чипами 1 · 3 · 10 · 30 · 100 · 300 · 1000 (нажат
    10) и «больше 1000» — заявка «Связаться», подсказка про лошадиные силы, под кнопкой — докупка по $10; скрипт меняет цену и адреса по чипу."""
    BP, prog = _program()
    card, js, html = _pricing(), _calc_js(), _html()   # строка рабочих сил — под карточками
    chips = re.findall(r'<button type="button" class="chip" data-emp="(\d+)" aria-pressed="(true|false)">(\d+)</button>', card)
    assert [(int(e), pr, int(t)) for e, pr, t in chips] == \
        [(x["employees"], "true" if x["employees"] == prog["team"]["default_employees"] else "false", x["employees"]) for x in prog["team"]["tiers"]]
    assert ('<a class="chip chip-more" href="mailto:admin@andre.technology?subject=Pricing%3A%20Neuronium%20Workforce%20over%201000" data-more '
            'aria-haspopup="dialog"><span data-i18n="s8.wf.more">больше <span data-tv="max">1000</span></span></a>') in card
    for ru in ('data-i18n="s8.wf.q">Сколько рабочих сил вам нужно?<',
               'data-i18n="s8.wf.hint">1 рабочая сила — работа одного сотрудника на полный день<',
               '<span data-i18n="s8.inc">Работа моделей включена</span>', '<span data-pv="team.tiers.e10.per_unit" data-tv="pu">$9,90</span> за рабочую силу',
               'data-i18n="s8.topup">Не хватит — докупите по <span data-pv="team.topup.price" data-tv="topup">$10</span><'):
        assert ru in card, ru
    for en in ("'s8.wf.q': 'How much workforce do you need?'", "'s8.inc': 'Model work included'",
               "'s8.wf.hint': '1 workforce unit is the work of one full-time employee'",
               "'s8.pu': '≈ <span data-pv=\"team.tiers.e10.per_unit\" data-tv=\"pu\">$9.90</span> per workforce unit'"):
        assert en in html, en
    for line in ("function perUnit(t) { return { usd: t.pu !== null && t.pu !== undefined ? t.pu : Math.floor((2 * t.price.usd + t.employees) / (2 * t.employees)) }; }",
                 "if (TEAM.topup) val.topup = { usd: TEAM.topup };",
                 "if (b) { e.stopPropagation(); EMP = +b.getAttribute('data-emp'); EMP_PICKED = true; renderPrices(); return; }",
                 "e.preventDefault(); e.stopPropagation(); openLead(moreSource(), 'team');",
                 "function moreSource() { return 'Pricing: Neuronium Workforce over ' + lastTier(); }",
                 "fillPrices(); fillTier();"):
        assert line in js, line
    assert "team: ['Больше рабочих сил', 'Оставьте контакт — подберём условия Нейрония под ваш объём.']" in html
    # координатор 29.11: подсказка и докупка — в значке «i» у вопроса (наведение, фокус, нажатие; на телефоне — нажатие), не строкой
    tip = re.search(r'<button type="button" class="wf-i" aria-expanded="false" aria-controls="wf-tip"[^>]*>i</button>'
                    r'<div class="wf-tip" id="wf-tip" role="tooltip">(.*?)</div>', card, re.S)
    assert tip and 'data-i18n="s8.wf.hint"' in tip.group(1) and 'data-i18n="s8.topup"' in tip.group(1)
    assert "wf-line2" not in html and ".wf-qbox:hover .wf-tip, .wf-qbox:focus-within .wf-tip, .wf-tip.open { display: block; }" in html
    assert "wfTip.classList.toggle('open', on); wfI.setAttribute('aria-expanded', on ? 'true' : 'false');" in html
    # координатор 29.11: середина карточки Нейрония — два пункта в стиле соседних карточек
    neu = card[card.index('data-pkg="neuronium"'):]
    neu = neu[:neu.index('</article>')] if '</article>' in neu else neu
    assert re.findall(r'<span data-i18n="(s8\.n\.\d)">([^<]+)</span><span class="t-c" data-i18n="(s8\.c\.\w+)">([^<]+)</span>', neu)[:2] == \
        [("s8.n.2", "ИИ-агенты", "s8.c.agents", "работают за людей"), ("s8.n.3", "Знания компании", "s8.c.know", "в одном месте")]
    assert "'s8.c.agents': 'work for people', 's8.c.know': 'in one place'," in html


def test_home_reads_the_product_catalog():
    """FR-SITE163, NFR-SITE121: главная спрашивает каталог цен продукта — GET /api/pricing/catalog по CORS, без кук, не дольше 4 с.
    Каталог v4 (`v: 4` по договорённости; сервер продукта в 73b9ff3 писал `version: 4` — понимаем оба) — кнопки позиций шлют пакеты v4: интервью →
    interview, проверка → review, Нейроний → platform, стартовый пакет → starter; нет ответа, сбой, не JSON, прежний каталог — прежние
    пакеты. Адрес продукта — одна строка; подменить его может только скрипт страницы (window.AIT_API), не адрес страницы."""
    js = _calc_js()
    from tools import build_strategy as B
    for line in ("var PKG4 = { interview: 'interview', review: 'review', neuronium: 'platform', starter: 'starter' }, V4 = false;",
                 "function catalogV4(j) { return !!j && typeof j === 'object' && (Number(j.v) === 4 || Number(j.version) === 4); }",
                 "var PRODUCT_API = (typeof window.AIT_API === 'string' && /^https?:\\/\\/[^\\s\"'<>]+$/.test(window.AIT_API) ? window.AIT_API : 'https://strategy.andre.technology').replace(/\\/+$/, '');",
                 "var opt = { method: 'GET', mode: 'cors', credentials: 'omit', headers: { 'Accept': 'application/json' } };",
                 "fetch(PRODUCT_API + '/api/pricing/catalog', opt)",
                 ".then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })",
                 "clearTimeout(tm); if (!catalogV4(j)) return;",
                 "if (t) { TEAM = t; if (!EMP_PICKED || !findTier(EMP)) EMP = TEAM.def; renderChips(); }",
                 "tm = setTimeout(function () { if (ctl) ctl.abort(); }, 4000);",
                 "    b.addEventListener('keydown', keepKey);\n  });\n  readCatalog();"):
        assert line in js, line
    assert B.PKG_V4 == {"interview": "interview", "review": "review", "neuronium": "platform", "starter": "starter"}
    assert B.PRODUCT_API == "https://strategy.andre.technology"
    body = js[js.index("var PRODUCT_API"):js.index("var QUOTE_SOURCE")]
    assert "location.search" not in body and "location.hash" not in body, "адрес продукта — не из адреса страницы"


def test_render_home_follows_the_product_catalog():
    """FR-SITE163, NFR-SITE121 в Chromium: каталог цен продукта (заглушка tools/api_stub.py) в каждом виде — v4 (`v: 4` и `version: 4`):
    кнопки позиций главной шлют пакеты v4, промокод партнёра — как прежде, после EN | RU — тоже v4 на другом языке; прежний каталог, нет
    каталога (404), сбой, не JSON, закрытый CORS — прежние пакеты (FR-SITE155), суммы на кнопках прежние."""
    E, st = _stand()
    BP, prog = _program()
    import api_stub as ST
    for mode in ("v4", "v4_team", "v4_badteam", "v4_product", "v3", "off", "error", "badjson", "nocors"):
        v4 = mode.startswith("v4")
        st.stub.reset("empty", "ok", mode)
        for lang in ("ru", "en"):
            ctx, pg = st.page(lang=lang, api=True)
            ctx.add_cookies([{"name": "sid", "value": "secret", "url": st.stub.url}])
            E.open_home(pg, st.base, lang, E.PROMO_QS)
            E.wait_catalog(pg, st.stub, v4)
            got = E.home_links(pg)
            emp = ST.ALT_TEAM["default_employees"] if mode == "v4_team" else None     # FR-SITE169: ступени продукта — своя ступень по умолчанию
            for key in POSITIONS:
                assert got[key] == (E.home_expected(key, lang, E.PROMO_REF, v4, emp), None, "A"), (mode, lang, key, got[key])
            chips = pg.evaluate("[...document.querySelectorAll('#team-chips [data-emp]')].map(b => +b.dataset.emp)")
            assert chips == ([5, 20, 50] if mode == "v4_team" else [x["employees"] for x in prog["team"]["tiers"]]), (mode, chips)
            want = BP.money({"usd": 19900 if mode == "v4_team" else 9900}, lang)     # цена ступени по умолчанию: своя у ступеней продукта
            assert want in E.home_cards(pg)["neuronium"]["go"], (mode, want)
            if v4 and lang == "ru":
                pg.click('.lang [data-lang="en"]')
                assert E.home_links(pg)["starter"][0] == E.home_expected("starter", "en", E.PROMO_REF, True, emp), mode
                if mode == "v4_team":   # FR-SITE169: цена за рабочую силу и докупка — из каталога продукта (per_employee_cents, addon)
                    foot = pg.evaluate("document.querySelector('#pricing .wf-top').innerText")
                    add = pg.evaluate("document.querySelector('#pkgs .tier[data-pkg=neuronium] .t-add').innerText")
                    assert "$12" in foot and "$9.95" in add, (foot, add)
            if mode != "nocors":   # закрытый CORS браузер сам пишет в консоль — это и есть сбой, который страница переживает
                assert not [x for x in pg.errors if "Failed to load resource" not in x], (mode, pg.errors)
            ctx.close()
        asked = list(st.stub.catalogs)    # у заглушки на столе есть кука — каталог спрашивают без неё (NFR-SITE121)
        assert asked and all(p == "/api/pricing/catalog" and c is None for p, o, c in asked), (mode, asked)


def test_render_workforce_chips_change_price_and_links():
    """FR-SITE166, FR-SITE168 в Chromium: RU и EN, компьютер и телефон — чип ступени меняет цену «от», «≈ за рабочую силу» и надпись кнопки
    Нейрония и адреса всех кнопок (employees=N; промокод партнёра — как прежде); «больше 1000» открывает заявку «Связаться» с источником
    «Pricing: Neuronium Workforce over 1000»; на телефоне чипы — не ниже 44 px."""
    E, st = _stand()
    BP, prog = _program()
    probe = ("(() => { const c = document.querySelector('#pkgs .tier[data-pkg=neuronium]'), t = e => e.innerText.replace(/\\s+/g, ' ').trim();"
             " return [t(c.querySelector('.pr-row')), t(c.querySelector('.t-add')), t(c.querySelector('.t-go')),"
             " Math.min(...[...document.querySelectorAll('#team-chips .chip, #pricing .wf-step')].map(b => b.getBoundingClientRect().height)) /"
             " (parseFloat(document.querySelector('#pricing .frame > .inner').style.zoom) || 1)]; })()")   # 44 px вёрстки; ужатый слайд — целиком
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            ctx, pg = st.page(size, lang, touch=size == E.PHONE)
            E.open_home(pg, st.base, lang, E.PROMO_QS)
            for x in prog["team"]["tiers"]:
                pg.evaluate("document.querySelector('#team-chips [data-emp=\"%d\"]').click()" % x["employees"])
                got = E.home_links(pg)
                for key in POSITIONS:
                    assert got[key][0] == E.home_expected(key, lang, E.PROMO_REF, employees=x["employees"]), (size, lang, x["id"], key, got[key])
                price, add, go, chip = pg.evaluate(probe)
                m, u = BP.money(x["price"], lang).replace("\u00a0", " "), BP.money(x["per_unit"], lang).replace("\u00a0", " ")
                bare = lambda v: re.sub(r"[\s,]", "", v)  # noqa: E731 — у крупной цены разряды — узким промежутком
                assert bare(m) in bare(price) and m in go and u in add, (size, lang, x["id"], price, add, go)
                if size == E.PHONE:
                    assert chip >= 43.5, (lang, chip)
            pg.evaluate("document.querySelector('#team-chips [data-more]').click()")
            pg.wait_for_selector("#lead:not([hidden])")
            pg.fill("#lead-name", "Big Co")
            pg.fill("#lead-email", "big@example.com")
            pg.evaluate("document.querySelector('#lead-form').requestSubmit()")
            pg.wait_for_selector("#lead-done:not([hidden])")
            assert pg.leads[-1]["interested_in"] == "Pricing: Neuronium Workforce over 1000", pg.leads[-1]
            assert not [x for x in pg.errors if "Failed to load resource" not in x], pg.errors
            ctx.close()


def test_workforce_steps_control():
    """FR-SITE166 (ред. 3, владелец 29.11, ред. 7): под чипами — −/+ и крупное число: рабочие силы — только из списка шагов (program.json,
    каталог продукта — team.steps), −/+ — к соседнему шагу, на краях неактивны; цена шага — функцией partners/workforce.js; Пробел и Enter на
    −/+ слайды не листают. Поля «другое число» нет."""
    card, js, html = _pricing(), _calc_js(), _html()   # строка рабочих сил — под карточками
    assert ('<div class="wf-nav"><button type="button" class="wf-step" data-step="-1" aria-label="Меньше рабочих сил" data-i18n-aria="wfm">−</button>'
            '<b id="wf-n" aria-live="polite">10</b><button type="button" class="wf-step" data-step="1" aria-label="Больше рабочих сил" '
            'data-i18n-aria="wfp">+</button></div>') in card
    assert 'id="wf-n" type="number"' not in html and "другое число" not in html and "wfm: 'Less workforce'" in html
    for line in ("if (W && TEAM.steps.indexOf(n) >= 0) {",
                 "EMP = st[Math.min(Math.max(i + dir, 0), st.length - 1)]; EMP_PICKED = true; renderPrices();",
                 "b.disabled = +b.getAttribute('data-step') < 0 ? i <= 0 : i >= TEAM.steps.length - 1;",
                 "if (!steps || !steps.length) steps = out.map(function (x) { return x.employees; });"):
        assert line in js, line
    assert html.index('<script id="workforce-fn">') < html.index('<script type="application/json" id="program-data">') < html.index("\n<script>\n", html.index("program-data"))


def test_render_workforce_steps():
    """FR-SITE166 (ред. 3), FR-SITE168, FR-SITE169 в Chromium: главная и лендинг, RU и EN — от 10 «+» → 20 ($199), «+» → 30 ($299), «−» → 20,
    «−» → 10, «−» → 9 ($92, «≈ $10,22 за рабочую силу»), адреса — employees=9; на 1 и на 1000 соседней ступени нет — кнопка неактивна;
    каталог продукта со своими шагами (team.steps) — ходят по ним."""
    E, st = _stand()
    pages = (("главная", E.open_home, "#pkgs .tier[data-pkg=neuronium]", ".pr-row", ".t-add", lambda pg: {k: v[0] for k, v in E.home_links(pg).items()}),
             ("лендинг", E.open_landing, "#calc .pk[data-pkg=neuronium]", ".pk-price", ".pk-next", E.landing_links))
    for name, opener, card, price_sel, add_sel, links in pages:
        for lang in ("ru", "en"):
            ctx, pg = st.page(lang=lang)
            opener(pg, st.base, lang)
            text = lambda sel: pg.evaluate("document.querySelector('%s %s').innerText" % (card, sel)).replace("\u00a0", " ")  # noqa: E731
            num = lambda: pg.evaluate("document.querySelector('#wf-n').textContent")  # noqa: E731
            for step, want, price in ((1, "20", "$199"), (1, "30", "$299"), (-1, "20", "$199"), (-1, "10", "$99"), (-1, "9", "$92")):
                pg.evaluate("document.querySelector('.wf-step[data-step=\"%d\"]').click()" % step)
                assert num() == want and price in text(price_sel), (name, lang, want, text(price_sel))
            assert ("$10,22" if lang == "ru" else "$10.22") in text(add_sel), (name, lang, text(add_sel))
            assert all("employees=9&" in href for href in links(pg).values()), (name, lang, links(pg))
            pg.evaluate("document.querySelector('#team-chips [data-emp=\"1\"]').click()")
            assert pg.evaluate("document.querySelector('.wf-step[data-step=\"-1\"]').disabled") is True
            pg.evaluate("document.querySelector('#team-chips [data-emp=\"1000\"]').click()")
            assert pg.evaluate("document.querySelector('.wf-step[data-step=\"1\"]').disabled") is True and "$9" in text(price_sel)
            assert not [x for x in pg.errors if "Failed to load resource" not in x], pg.errors
            ctx.close()
    st.stub.reset("empty", "ok", "v4_team")
    ctx, pg = st.page(lang="ru", api=True)
    E.open_home(pg, st.base, "ru")
    E.wait_catalog(pg, st.stub, True)
    pg.evaluate("document.querySelector('.wf-step[data-step=\"1\"]').click()")
    assert pg.evaluate("document.querySelector('#wf-n').textContent") == "30", "шаги каталога: 20 → 30"
    ctx.close()


def test_render_quote_keeps_the_lead_form():
    """FR-SITE155, FR-SITE142 в Chromium: «Запросить смету» открывает прежнюю заявку и в продукт не уводит; FormSubmit получает
    прежние поля с источником «Pricing: quote (bootcamp, custom work)» (без промокода); адрес ссылки — письмо с той же темой."""
    E, st = _stand()
    from tools import build_strategy as B
    for lang in ("ru", "en"):
        ctx, pg = st.page(lang=lang)
        E.open_home(pg, st.base, lang, E.PROMO_QS)
        q = pg.evaluate("(a => [a.getAttribute('href'), a.getAttribute('aria-haspopup'), a.innerText.trim()])(document.querySelector('#pricing [data-quote]'))")
        assert q[:2] == ["mailto:admin@andre.technology?subject=" + B.mail_quote(E.QUOTE_SOURCE), "dialog"], q
        assert q[2].lower() == ("запросить смету" if lang == "ru" else "request an estimate"), q
        pg.click("#pricing [data-quote]")
        pg.wait_for_selector("#lead:not([hidden])")
        assert pg.url.startswith(st.base), "в продукт не ушли"
        pg.fill("#lead-name", "Big Co")
        pg.fill("#lead-email", "big@example.com")
        pg.evaluate("document.querySelector('#lead-form').requestSubmit()")
        pg.wait_for_selector("#lead-done:not([hidden])")
        lead = pg.leads[-1]
        assert sorted(lead) == sorted(["name", "email", "interested_in", "page", "submitted_at", "_subject", "_template", "_captcha"]), lead
        assert lead["interested_in"] == E.QUOTE_SOURCE and lead["_subject"] == "New lead — andre.technology" and lead["name"] == "Big Co"
        assert len(pg.leads) == 1
        ctx.close()


def test_render_levels_table_opens_over_the_card():
    """FR-SITE154, NFR-SITE116/117 в Chromium (tools/pricing_check.py: levels_check): компьютер и телефон, RU и EN — «Цены по
    уровням» раскрывает таблицу восьми уровней поверх карточки: суммы из program.json на языке страницы, всё помещается в
    карточку, карточки не меняют размер, фокус — на «Свернуть», Esc сворачивает и возвращает фокус; на телефоне — 44 px."""
    E, st = _stand()
    from tools import pricing_check as PRC
    problems = []
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            ctx, pg = st.page(size, lang, touch=size == E.PHONE)
            E.open_home(pg, st.base, lang)
            problems += ["%dx%d %s: %s" % (size[0], size[1], lang, p) for p in PRC.levels_check(pg, lang, size[0] < PRC.PHONE_W)]
            ctx.close()
    assert not problems, "\n".join(problems[:12])


def test_render_price_fit_is_deterministic_and_inside_the_card():
    """FR-SITE149 в Chromium (tools/pricing_check.py: fit_page): 1440, 1280, 1024 и 390, RU и EN — после
    загрузки шрифтов, на каждой границе групп 1/5/10/11/50/100/101/150/249 в «Месяц» и «Год» и после
    смены языка цена, продление, «было» и строки чека не выходят за карточку, слайд не листается, а
    повторная подгонка (как при смене размера окна) даёт тот же результат. С уменьшением движения — на
    всех размерах (до правки здесь чередовалось «влезло» / «вылезло»), без него — на компьютере и телефоне."""
    E, st = _stand()
    from tools import pricing_check as PRC
    runs = [(size, lang, True) for size in PRC.FIT_SIZES for lang in ("ru", "en")] + [((1440, 900), "ru", False), ((390, 844), "en", False)]
    problems = []
    for size, lang, reduced in runs:
        ctx, pg = st.page(size, lang, touch=size[0] < 600, reduced=reduced)
        problems += ["%dx%d %s %s: %s" % (size[0], size[1], lang, "reduce" if reduced else "motion", p) for p in PRC.fit_page(pg, st.base, lang)]
        ctx.close()
    assert not problems, "\n".join(problems[:12])


def test_implementation_with_consultant_texts():
    """FR-SITE151 (владелец 29.11; ред. FR-SITE156): «ИИ-внедрение» — клиент проходит интервью, получает схемы, зовёт
    консультанта; он проверяет схемы, загружает в Нейроний, запускает и передаёт работающими; 10 процессов ≈ час; платят за
    принятый результат; срок — неделя. Цена — по уровню консультанта (без «$7,14», «$50 в час» и «до 120 процессов»)."""
    html = open(os.path.join(_ROOT, "index.html"), encoding="utf-8").read()
    for gone in ("три месяца с консультантом", "12 встреч", "12 one-hour", "Три месяца с консультантом", "Чему научится команда",
                 "Можно ли учиться самостоятельно", "with a mentor", "$7,14", "$50 в час", "до 120 процессов", "≤120 proc."):
        assert gone not in html, gone
    for now in ("Позвать консультанта", "Срок — одна неделя.", "Только за принятый результат.", "The deadline is one week.",
                "Only for the accepted result.", "Что делает консультант?", "What does the consultant do?",
                "Внедряем <span class=\"go\">ИИ</span>", "10 процессов — около часа работы консультанта.",
                "Платите только за принятый результат, срок — неделя."):
        assert now in html, now
    assert '<span data-i18n="sv.t">ИИ-внедрение</span><span class="t-c" data-i18n="s8.c.nr">в Нейронии</span>' in _card("review")


def test_prices_are_whole_dollars_and_packages_have_own_buttons():
    """FR-SITE151 (ред. 29.11, FR-SITE155, NFR-SITE114): у каждой позиции своя кнопка, называется по-разному и несёт цену;
    целые суммы — без центов («€10», «€159», «$100»), центы — только где они есть у владельца («€4,90»)."""
    sec = _pricing()
    labels = [re.sub(r"<[^>]+>", "", t) for t in re.findall(r'<span data-i18n="s8\.go\.\w+">(.*?)</span><i', sec)]
    assert len(set(labels)) == 4 and all(re.search(r"[€$]\d", t) for t in labels), labels
    assert not re.search(r"[€$]\d+,00\b", re.sub(r'<table class="lv-t">.*?</table>', "", sec, flags=re.S)), "лишние центы вне таблицы уровней"
    assert "Math.floor(c / 100), r = c % 100" in _calc_js()


def test_avatar_is_collapsed_over_pricing_on_phone():
    """FR-SITE151: на телефоне, пока на экране цены, круг с аватаром свёрнут и не закрывает карточки; «Написать» остаётся."""
    html = open(os.path.join(_ROOT, "index.html"), encoding="utf-8").read()
    assert "classList.toggle('on-pricing', id === 'pricing')" in html
    assert re.search(r"@media \(max-width: 767px\) \{ html\.on-pricing #head, html\.on-pricing #ring, html\.on-pricing #tip, html\.on-pricing #bcap \{ opacity: 0 !important;", html)
    assert "on-pricing .msg-btn" not in html


def test_render_phone_avatar_does_not_cover_price_cards():
    """FR-SITE151 в Chromium (390×844, RU и EN): на слайде цен аватар прозрачен, на других слайдах виден; в карточках цен нет
    лишних центов («€10», не «€10,00»), а у проверки — «€4,90» / «€4.90»."""
    E, st = _stand()
    for lang in ("ru", "en"):
        ctx, pg = st.page((390, 844), lang, touch=True)
        pg.goto(st.base + "/index.html?lang=" + lang + "#pricing")
        pg.wait_for_function("document.querySelector('#pricing').classList.contains('on')")
        pg.wait_for_timeout(600)
        assert pg.evaluate("getComputedStyle(document.querySelector('#head')).opacity") == "0"
        assert pg.evaluate("getComputedStyle(document.querySelector('#msg-btn')).opacity") == "1"
        txt = pg.inner_text('#pkgs')
        assert not re.search(r"[.,]00\b", txt) and ("€4,90" if lang == "ru" else "€4.90") in txt, txt
        pg.evaluate("location.hash = '#faq'")
        pg.wait_for_function("document.querySelector('#faq').classList.contains('on')")
        pg.wait_for_timeout(600)
        assert pg.evaluate("getComputedStyle(document.querySelector('#head')).opacity") == "1"
        ctx.close()


def test_implementation_not_training():
    """FR-SITE150 (владелец 29.11: «на сайте и везде не „ИИ-обучение“, а „ИИ-внедрение“»): пакет, меню, вкладка
    вопросов, подвал, описания для поиска и английские строки называют услугу внедрением; «ИИ-обучение»,
    «AI Training», «team training» на главной не осталось; цены и разметка прежние."""
    html = open(os.path.join(_ROOT, "index.html"), encoding="utf-8").read()
    for gone in ("ИИ-обучение", "AI Training", "team training", "Team training", "Обучение ИИ",
                 'data-i18n="nav.training">Обучение<', "3 месяца обучения команды"):
        assert gone not in html, gone
    for now in ('data-i18n="sv.t">ИИ-внедрение', 'data-i18n="nav.training">Внедрение<', 'data-i18n="f.l5">ИИ-внедрение<',
                "'sv.t': 'AI Implementation'", "'nav.training': 'Implementation'", "'f.l5': 'AI Implementation'",
                'data-i18n="fq.t4">Сколько стоит внедрение?', "ИИ-внедрение с консультантом за неделю"):
        assert now in html, now
    assert html.count('data-go="training"') >= 3            # якорь раздела прежний — ссылки не ломаются


if __name__ == "__main__":
    n = skipped = 0
    for name, fn in sorted(globals().items(), key=lambda kv: (kv[0].startswith("test_render"), kv[0])):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
            except Skip as e:
                skipped += 1
                print("skip", name + ":", e)
                continue
            print("ok  ", name)
            n += 1
    print("\nВсе тесты сайта пройдены:", n, "(пропущено: %d)" % skipped if skipped else "")

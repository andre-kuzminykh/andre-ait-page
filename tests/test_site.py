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
    """«Почему когда Custom выбираю, увеличиваются блоки»: колонки не растут от содержимого. NFR-SITE103 (ред. 9): карточка цены и
    дополнение — две колонки (1,25 : 1), дополнение заходит под карточку; строка цены не переносится и держит высоту крупного числа (--nf);
    длинную цену ($9 999) ужимает скрипт по ширине карточки."""
    html = _html()
    assert ".plan-row { display: grid; grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); align-items: center; }" in html
    assert (".t-pr .pr-row { display: flex; align-items: flex-start; flex-wrap: nowrap; white-space: nowrap; "
            "min-height: var(--nf); }") in html
    assert ".t-pr .num { font-size: var(--nf);" in html
    assert "function fitPrices()" in html and "shrink(r, $('.num', r), 0.55);" in html
    for gone in ("t-was", "t-emp", "t-next", "num.txt", "lv-panel", "t-inc"):
        assert gone not in html, gone


# ── FR-SITE173…176 (владелец 29.11, ред. 9): ползунок «Сотрудников в компании», одна цена и дополнение «Внедрение экспертом» ──

POSITIONS = ["plan"]
# FR-SITE155 (ред. 9): «Начать бесплатно» → подписка «Andre AI + Нейроний» (platform) в контракте входа (Andre AI, §1) — в любом каталоге
HOME_PKG = {"plan": "platform"}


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
    """Код цен главной: данные (PROGRAM … PKG) и отрисовка (renderPrices … ползунок и поле числа)."""
    html = _html()
    a = html[html.index("/* Цены v4 (FR-SITE152"):html.index("var DIMS = {")]
    b = html[html.index("/* ---------- цены v4 (FR-SITE152…156) ---------- */"):html.index("/* ---------- заявки и рассылка")]
    return a + b


def test_one_price_and_the_expert_addon():
    """FR-SITE174 (владелец 29.11, ред. 9: «будет одна цена и "+ за внедрение человеком экспертом" … красиво вылетает и там своя цена …
    это типа информативно»): заголовок «ИИ-сотрудники для вашей компании» и «Начните бесплатно. Платите, когда процессы заработали.»; одна
    карточка «Andre AI + Нейроний» — цена в месяц по ползунку, три строки, кнопка «Начать бесплатно» (градиент #8854F3 → #F97316).
    Ред. 9.1 (владелец по снимку: «ползунок … должен быть там, где начать бесплатно», «чтобы плюс типа было, что оплата за трансформацию»,
    «не за 7 дней, а за неделю»): «Сотрудников в компании», поле числа, «больше 1000» и ползунок — внутри карточки над ценой; строки — про
    то, что Andre AI создаёт ИИ-сотрудников; под кнопкой мелко — «Диагностика и первый процесс — бесплатно». FR-SITE175: из-под карточки
    выезжает дополнение «+ оплата за трансформацию · Внедрение экспертом · от $5 за ИИ-сотрудника» (лица экспертов, за неделю, платите за
    принятый результат, «Добавите после старта — одной галочкой») — только информация, без кнопки. FR-SITE173: с блока убрано всё прочее."""
    BP, prog = _program()
    html, sec = _html(), _pricing()
    assert ('<h2 class="h2" data-i18n="s8.h"><span class="l"><span class="nw">ИИ-сотрудники</span></span><span class="l"><span class="pv">для вашей '
            'компании</span></span></h2>') in sec
    assert "'s8.h': '<span class=\"l\">AI employees</span><span class=\"l\"><span class=\"pv\">for your company</span></span>'," in html
    assert '<p class="pr-sub" data-i18n="s8.sub">Начните бесплатно. Платите, когда процессы заработали.</p>' in sec
    assert "'s8.sub': 'Start free. Pay once your processes work.'," in html
    assert re.findall(r'<article class="tier" data-pkg="(\w+)">', sec) == ["plan"]
    card = _card("plan")
    assert '<p class="t-name" data-i18n="s8.p.plan">Andre AI + Нейроний</p>' in card and "'s8.p.plan': 'Andre AI + Neuronium'" in html
    price = '<b class="num" data-pv="team.tiers.e10.price" data-tv="price">%s</b><span class="per" data-i18n="s8.per.m">в месяц</span>' % (
        BP.big_money(BP.resolve(prog, "team.tiers.e10.price"), "ru"))
    assert price in card
    assert [re.sub(r"<[^>]+>", "", x) for x in re.findall(r'<li data-i18n="s8\.plan\.\d">(.*?)</li>', card)] == [
        "Andre AI разбирает ваши процессы и создаёт ИИ-сотрудников", "Нейроний: ИИ-сотрудники работают в ваших процессах", "Andre AI ведёт вас по шагам"]
    assert ("'s8.plan.1': 'Andre AI maps your processes and creates AI employees', 's8.plan.2': 'Neuronium: AI employees work in your processes', "
            "'s8.plan.3': 'Andre AI guides you step by step',") in html
    assert '<span data-i18n="s8.go.plan">Начать бесплатно</span></a>' in card and "'s8.go.plan': 'Start for free'," in html
    # ред. 9.1: ползунок и поле — внутри карточки над ценой; бесплатная строка — под кнопкой
    assert card.index('<p class="t-name"') < card.index('<div class="emp">') < card.index('id="emp-n"') < card.index('id="emp-r"') < \
        card.index('<div class="t-pr">') < card.index('<ul class="t-li">') < card.index('class="t-go"') < card.index('class="pr-free"')
    assert '<p class="pr-free" data-i18n="s8.free">Диагностика и первый процесс — бесплатно</p>' in card
    assert "'s8.free': 'Diagnostics and the first process are free'," in html
    assert 'class="emp st d1"' not in sec, "отдельной строки ползунка над блоком нет"
    assert '<span class="nw">ИИ-сотрудников</span>' in card, "«ИИ-сотрудников» не рвётся на дефисе"
    assert "background: linear-gradient(90deg, #8854F3, #F97316); color: #fff;" in html
    ad = sec[sec.index('<aside class="addon"'):sec.index("</aside>")]
    for ru in ('data-i18n="s8.ad.k">+ оплата за трансформацию<', 'data-i18n="s8.ad.h">Внедрение экспертом<',
               '<b data-pv="levels.junior.client">%s</b> <span class="addon-per" data-i18n="s8.ad.per">за <span class="nw">ИИ-сотрудника</span></span>' % BP.money(prog["levels"][0]["client"], "ru"),
               '<p class="addon-av" aria-hidden="true"><span>МС</span><span>АК</span><span>ИП</span></p>',
               'data-i18n="s8.ad.1">Сертифицированный эксперт проверит схемы и запустит <span class="nw">ИИ-сотрудников</span> в Нейронии за неделю.<',
               'data-i18n="s8.ad.2">Платите за принятый результат.<', 'data-i18n="s8.ad.note">Добавите после старта — одной галочкой.<'):
        assert ru in ad, ru
    assert BP.money(prog["levels"][0]["client"], "ru") == "$5", "ред. 9: внедрение — от $5 за ИИ-сотрудника (Junior)"
    assert "<a " not in ad and "<button" not in ad, "дополнение — только информация, без кнопки"
    for en in ("'s8.ad.k': '+ pay for the transformation'", "'s8.ad.h': 'Implementation by an expert'", "'s8.ad.per': 'per AI employee'",
               "'s8.ad.1': 'A certified expert checks the maps and launches your AI employees in Neuronium within a week.'",
               "'s8.ad.2': 'Pay for accepted results.'", "'s8.ad.note': 'Add it after you start — one tick.'"):
        assert en in html, en
    assert "7 дней" not in html and "7 days" not in html, "ред. 9.1: «за неделю», не «за 7 дней»"
    for gone in ("Что вам нужно", "Любое сочетание", "What do you need", "Any combination", "Стартовый пакет", "Starter pack", "докупите",
                 "Buy more", "за рабочую силу", "per workforce unit", "Работа моделей включена", "Model work included", "Буткемп", "Bootcamp",
                 "Начать интервью", "Start the interview", "Цены по уровням", "Prices by level", "Рекомендуем", "Запросить смету",
                 "Request an estimate", "team-chips", "wf-step", "wf-i", "lv-panel", "data-quote", "t-st", "s8.need", "s8.lv", "s8.quote",
                 "Сами", "On your own", "s8.p.experts", "€"):
        assert gone not in sec and gone not in html[html.index("  var EN = {"):html.index("  var ARIA = {")], gone
    assert not re.search(r"(?i)токен|token", html), "ред. 5: слова «токены» на сайте нет"


def test_pricing_money_format_follows_the_owner_table():
    """NFR-SITE114: деньги — в центах из program.json; «€10», «€159», «$100» — без лишних центов, «€4,90» — с центами;
    «за 10» в таблице уровней (руководство партнёров) — с центами, как у владельца («€49,00»); по-английски «€4.90», «€1,620». Те же
    правила у сборщика (tools/build_partners.py) и у скрипта страницы (money, bigMoney)."""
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
    assert "₽" not in _html()


def test_start_free_leads_into_the_product():
    """FR-SITE155 (ред. 9, FR-SITE140, FR-SITE168): «Начать бесплатно» — ссылка в продукт по контракту входа: подписка «Andre AI + Нейроний»
    (platform — в прежнем каталоге и в v4), число сотрудников с ползунка и язык страницы; промокод и партнёр из ссылки партнёра — как
    прежде (FR-SITE141). Внедрение экспертом на сайте не продаётся — его добавляют в продукте галочкой."""
    sec, js = _pricing(), _calc_js()
    labels = re.findall(r'<a class="t-go" href="([^"]+)" data-pick="(\w+)"><span data-i18n="s8\.go\.(\w+)">(.*?)</span></a>', sec)
    assert [(p, k, t) for _h, p, k, t in labels] == [("plan", "plan", "Начать бесплатно")]
    assert labels[0][0] == "https://strategy.andre.technology/?pkg=platform&amp;employees=10&amp;lang=ru"
    assert "var PKG = { plan: 'platform' };" in js and "var PKG4 = { plan: 'platform' }, V4 = false;" in js
    assert ("function entryUrl(key) { return PRODUCT + '?pkg=' + (V4 ? PKG4 : PKG)[key] + '&employees=' + tierOf(EMP).employees + '&lang=' + "
            "state.lang + REF; }") in js   # FR-SITE163, FR-SITE168
    assert "$$('#pkgs .t-go').forEach(function (a) { a.setAttribute('href', entryUrl(a.getAttribute('data-pick'))); });" in js
    assert "var PRODUCT = 'https://strategy.andre.technology/';" in js and '<button class="t-go"' not in sec and "target=" not in sec
    from tools import entry_check as E
    assert E.HOME_PKG == HOME_PKG and E.home_expected("plan", "en", E.PROMO_REF) == \
        "https://strategy.andre.technology/?pkg=platform&employees=10&lang=en&promo=NIKA10&partner=nika-vetrova"
    assert E.home_expected("plan", "ru", "", v4=True, employees=300) == "https://strategy.andre.technology/?pkg=platform&employees=300&lang=ru"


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
    rule = "#pkgs .t-pr, #pkgs .t-pr *, #pricing .frame > .inner, #pkgs .t-go > span, #pkgs .t-go > span * { transition: none !important; }"
    assert rule in html
    assert ("*, *::before, *::after { animation-duration: 0.001s !important; animation-iteration-count: 1 !important; "
            "transition-duration: 0.001s !important; transition-delay: 0s !important; }") in html, "общее правило не трогаем"
    js = _calc_js()
    for line in ("$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });",
                 "$$('#pkgs .t-add').forEach(function (a) { shrink(a, a, 0.7); });",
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
    """FR-SITE95, NFR-SITE103/116 (ред. 9): на компьютере внутри слайда прокрутки нет — на коротком окне содержимое ужимается целиком; на
    телефоне слайд листается внутри (текст не мельче 12 px), поле числа, ползунок, кнопка и «больше 1000 — напишите нам» — не ниже 44 px."""
    html = _html()
    assert "function fitPricing()" in html
    assert "inn.style.zoom = (z * room / now * 0.995).toFixed(4);" in html and "if (window.innerWidth < 768) return;" in html
    assert "buildRoad(); fitPricing(); });" in html, "после загрузки шрифта"
    assert "placeLang(); fitPricing(); if (ORDER[state.i] === 'pricing')" in html, "при смене размера окна"
    assert ".emp-n { font-size: 30px; min-height: 44px; } .emp-r { height: 44px; }" in html
    assert ".emp-more { min-height: 44px; margin-left: 0; font-size: 12.6px; }" in html and ".tier .t-go { min-height: 48px; font-size: 14px; }" in html


def test_faq_prices_follow_v4():
    """FR-SITE156 (ред. 9, FR-SITE174…176): ответы FAQ о цене не спорят с блоком цен: стратегия — ИИ-консалтинг входит в подписку вместе с
    Нейронием, от $19 в месяц по числу сотрудников; платформа — одна цена в месяц по числу сотрудников ($19 за 1, $99 за 10, $9 999 за
    1000), внедрение экспертом — по желанию, от $5 за ИИ-сотрудника; внедрение — по уровню эксперта от $5 (Junior) до $19 (Chief) за
    ИИ-сотрудника, платят за принятый результат, срок — неделя. Без «$7,14», «$50 в час», «до 120 процессов» и евро; суммы — из program.json."""
    html = _html()
    for gone in ("$7,14", "$7.14", "$50 в час", "$50/hour", "до 120 процессов", "Up to 120", "≤120", "$29", "2 900", "$2,500",
                 "до 10 сотрудников", "up to 10 employees", "101–249", "250+", "в зависимости от размера компании",
                 "depending on company size", "как за 10 месяцев", "A year costs 10 months"):
        assert gone not in html, gone
    assert ('<p data-i18n="fa.s5">ИИ-консалтинг Andre AI входит в подписку вместе с Нейронием: от <span data-pv="team.tiers.e1.price">$19</span> '
            'в месяц, цена — по числу сотрудников компании. Диагностика и первый процесс — бесплатно.</p>') in html
    # FR-SITE174 (ред. 9): одна цена в месяц по числу сотрудников; внедрение экспертом — по желанию, за ИИ-сотрудника; без «токенов»
    assert ('<p data-i18n="fa.o6">Одна цена в месяц — по числу сотрудников компании: от <span data-pv="team.tiers.e1.price">$19</span> за 1, '
            '<span data-pv="team.tiers.e10.price">$99</span> за 10, <span data-pv="team.tiers.e1000.price">$9\u00a0999</span> за 1000; больше 1000 — '
            'напишите нам. В неё входят ИИ-консалтинг Andre AI и Нейроний. Внедрение экспертом — по желанию, от <span data-pv="levels.junior.client">$5</span> '
            'за ИИ-сотрудника.</p>') in html
    assert ('<p data-i18n="fa.t4">По уровню эксперта: от <span data-pv="levels.junior.client">$5</span> за ИИ-сотрудника у Junior до '
            '<span data-pv="levels.chief.client">$19</span> у Chief. Эксперт проверит схемы и запустит их в Нейронии. Платите только за принятый '
            'результат, срок — неделя.</p>') in html
    assert ("'fa.t4': 'By expert level: from <span data-pv=\"levels.junior.client\">$5</span> per AI employee with a Junior to "
            "<span data-pv=\"levels.chief.client\">$19</span> with a Chief.") in html
    assert "'fa.s5': 'AI consulting by Andre AI is part of the subscription together with Neuronium: from <span data-pv=\"team.tiers.e1.price\">$19</span>" in html
    assert ("'fa.o6': 'One monthly price by the number of employees in your company: from <span data-pv=\"team.tiers.e1.price\">$19</span> for 1") in html
    faq = html[html.index('<section class="slide" id="faq"'):html.index('<section class="slide scene" id="start"')]
    assert "€" not in faq, "ред. 9: одна валюта для клиента — доллары"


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
                 "ИИ-стратегии", "ИИ-сотрудники", "ИИ-трансформацию"):   # ред. 9: заголовок цен — «ИИ-сотрудники для вашей компании»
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
    """FR-SITE140, FR-SITE155 (ред. 9) в Chromium: компьютер и телефон, RU и EN — «Начать бесплатно» — ссылка на вход в продукт с подпиской,
    числом сотрудников и языком страницы; цена карточки — из program.json; EN | RU меняет язык и в адресе, и суммы."""
    E, st = _stand()
    BP, prog = _program()
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            ctx, pg = st.page(size, lang, touch=size == E.PHONE)
            E.open_home(pg, st.base, lang)
            got = E.home_links(pg)
            assert got == {"plan": (E.home_expected("plan", lang), None, "A")}, (size, lang, got)
            card = E.home_cards(pg)["plan"]
            m = BP.money(BP.resolve(prog, "team.tiers.e10.price"), lang)
            assert m in card["price"] and card["go"] == ("Начать бесплатно" if lang == "ru" else "Start for free"), (size, lang, card)
            other = "en" if lang == "ru" else "ru"
            pg.click('.lang [data-lang="%s"]' % other)
            assert E.home_links(pg)["plan"][0] == E.home_expected("plan", other)
            assert pg.evaluate("document.querySelector('#pricing .addon-pr b').textContent") == BP.money(prog["levels"][0]["client"], other)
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
        pg.click('#pkgs .t-go[data-pick="plan"]')
        pg.wait_for_url(E.PRODUCT + "**")
        assert pg.url == E.home_expected("plan", lang, E.PROMO_REF) and len(ctx.pages) == 1, pg.url
        ctx.close()
    for qs, ref in (("promo=%3Cb%3Ex%3C%2Fb%3E&partner=nika-vetrova", "&partner=nika-vetrova"),
                    ("promo=NIKA10&partner=" + "a" * 65, "&promo=NIKA10"),
                    ("promo=NIKA%2010&partner=", ""), ("utm_source=newsletter", "")):
        ctx, pg = st.page()
        E.open_home(pg, st.base, "ru", qs)
        assert E.home_links(pg)["plan"][0] == E.home_expected("plan", "ru", ref), qs
        ctx.close()


def test_employees_slider_walks_the_steps():
    """FR-SITE173 (владелец 29.11, ред. 8–9: «ползунком колво сотрудников»): один ползунок «Сотрудников в компании» — input type=range по
    индексам шагов program.json (team.steps: 1…10, 20…100 через 10, 150…1000 через 50 — 37 шагов), по умолчанию 10; рядом — поле числа,
    цена карточки — по ползунку; справа — «больше 1000 — напишите нам» (прежняя заявка «Связаться», письмо — для Ctrl/Cmd-клика). Чипов,
    «−/+», значка «i» и докупки нет."""
    BP, prog = _program()
    sec, js, html = _pricing(), _calc_js(), _html()
    steps = [x["employees"] for x in prog["team"]["steps"]]
    assert len(steps) == 37 and steps[:10] == list(range(1, 11)) and steps[9:19] == list(range(10, 101, 10)) and steps[18:] == list(range(100, 1001, 50))
    assert ('<label class="emp-l" for="emp-r" data-i18n="s8.emp">Сотрудников в компании</label>') in sec
    assert "'s8.emp': 'Employees in your company'" in html
    assert ('<input type="range" class="emp-r" id="emp-r" min="0" max="%d" step="1" value="%d" aria-valuetext="10">' % (
        len(steps) - 1, steps.index(prog["team"]["default_employees"]))) in sec
    assert ('<a class="emp-more" href="mailto:admin@andre.technology?subject=Pricing%3A%20Neuronium%20Workforce%20over%201000" data-more '
            'aria-haspopup="dialog"><span data-i18n="s8.emp.more">больше <span data-tv="max">1000</span> — напишите нам</span></a>') in sec
    assert "'s8.emp.more': 'over <span data-tv=\"max\">1,000</span> — contact us'" in html
    for line in ("empR.addEventListener('input', function () { var v = TEAM.steps[+empR.value]; if (v) { EMP = v; EMP_PICKED = true; overMax(false); renderPrices(); } });",
                 "r.max = String(TEAM.steps.length - 1); if (i >= 0 && +r.value !== i) r.value = String(i);",
                 "r.setAttribute('aria-valuetext', String(t.employees));",
                 "e.preventDefault(); e.stopPropagation(); openLead(moreSource(), 'team');",
                 "function moreSource() { return 'Pricing: Neuronium Workforce over ' + lastTier(); }"):
        assert line in js, line
    assert ".emp-r::-webkit-slider-runnable-track { height: 6px;" in html and "var(--fill) 100% no-repeat" in html
    assert "team: ['Больше рабочих сил', 'Оставьте контакт — подберём условия Нейрония под ваш объём.']" not in html
    assert "team: ['Больше 1000 сотрудников', 'Оставьте контакт — подберём условия под вашу компанию.']" in html
    for gone in ("team-chips", "wf-step", "wf-n", "wf-i", "renderChips", "stepEmp", "TEAM.topup"):
        assert gone not in js and gone not in sec, gone


def test_home_reads_the_product_catalog():
    """FR-SITE163, NFR-SITE121: главная спрашивает каталог цен продукта — GET /api/pricing/catalog по CORS, без кук, не дольше 4 с.
    Каталог v4 (`v: 4`; сервер продукта в 73b9ff3 писал `version: 4` — понимаем оба) — его ступени (team) главнее program.json; кнопка — в
    подписку (platform) в любом каталоге (ред. 9). Адрес продукта — одна строка; подменить его может только скрипт страницы (window.AIT_API),
    не адрес страницы."""
    js = _calc_js()
    from tools import build_strategy as B
    for line in ("var PKG4 = { plan: 'platform' }, V4 = false;",
                 "function catalogV4(j) { return !!j && typeof j === 'object' && (Number(j.v) === 4 || Number(j.version) === 4); }",
                 "var PRODUCT_API = (typeof window.AIT_API === 'string' && /^https?:\\/\\/[^\\s\"'<>]+$/.test(window.AIT_API) ? window.AIT_API : 'https://strategy.andre.technology').replace(/\\/+$/, '');",
                 "var opt = { method: 'GET', mode: 'cors', credentials: 'omit', headers: { 'Accept': 'application/json' } };",
                 "fetch(PRODUCT_API + '/api/pricing/catalog', opt)",
                 ".then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })",
                 "clearTimeout(tm); if (!catalogV4(j)) return;",
                 "V4 = true;",
                 "if (t) { TEAM = t; if (!EMP_PICKED || TEAM.steps.indexOf(EMP) < 0) EMP = TEAM.def; }",
                 "tm = setTimeout(function () { if (ctl) ctl.abort(); }, 4000);"):
        assert line in js, line
    assert B.PKG_V4 == {"plan": "platform"} and B.PKG_V3 == {"plan": "platform"}
    assert B.PRODUCT_API == "https://strategy.andre.technology"
    body = js[js.index("var PRODUCT_API"):js.index("function fillTier()")]
    assert "location.search" not in body and "location.hash" not in body, "адрес продукта — не из адреса страницы"


def test_render_home_follows_the_product_catalog():
    """FR-SITE163, NFR-SITE121 в Chromium: каталог цен продукта (заглушка tools/api_stub.py) в каждом виде — v4 (`v: 4` и `version: 4`): его
    ступени главнее program.json (свои ступени продукта — свой предел ползунка и цена), кнопка — в подписку, промокод партнёра — как прежде;
    прежний каталог, нет каталога (404), сбой, не JSON, закрытый CORS — шаги и цены program.json, страница работает."""
    E, st = _stand()
    BP, prog = _program()
    import api_stub as ST
    for mode in ("v4", "v4_team", "v4_live", "v4_badteam", "v4_product", "v3", "off", "error", "badjson", "nocors"):
        v4 = mode.startswith("v4")
        st.stub.reset("empty", "ok", mode)
        for lang in ("ru", "en"):
            ctx, pg = st.page(lang=lang, api=True)
            ctx.add_cookies([{"name": "sid", "value": "secret", "url": st.stub.url}])
            E.open_home(pg, st.base, lang, E.PROMO_QS)
            E.wait_catalog(pg, st.stub, v4)
            got = E.home_links(pg)
            emp = ST.ALT_TEAM["default_employees"] if mode == "v4_team" else None     # FR-SITE169: ступени продукта — своя ступень по умолчанию
            assert got["plan"] == (E.home_expected("plan", lang, E.PROMO_REF, v4, emp), None, "A"), (mode, lang, got)
            top = pg.evaluate("[+document.querySelector('#emp-r').max, document.querySelector('#emp-n').value]")
            assert top == ([len(ST.ALT_TEAM["steps"]) - 1, "20"] if mode == "v4_team" else [36, "10"]), (mode, top)
            want = BP.money({"usd": 19900 if mode == "v4_team" else 9900}, lang)
            assert want.replace(" ", " ") in E.home_cards(pg)["plan"]["price"].replace(" ", " ") or \
                re.sub(r"\s", "", want) in re.sub(r"\s", "", E.home_cards(pg)["plan"]["price"]), (mode, want)
            if mode != "nocors":   # закрытый CORS браузер сам пишет в консоль — это и есть сбой, который страница переживает
                assert not [x for x in pg.errors if "Failed to load resource" not in x], (mode, pg.errors)
            ctx.close()
        asked = list(st.stub.catalogs)    # у заглушки на столе есть кука — каталог спрашивают без неё (NFR-SITE121)
        assert asked and all(p == "/api/pricing/catalog" and c is None for p, o, c in asked), (mode, asked)


def test_render_employees_slider_changes_price_and_links():
    """FR-SITE173, FR-SITE168 в Chromium (tools/pricing_check.py: slider_check): главная и лендинг, RU и EN, компьютер и телефон — ползунок
    37 шагов с 10, стрелки ходят по шагам (10 → 20 → 10 → 9), End — 1000: цена карточки и адрес «Начать бесплатно» (employees=N, промокод
    партнёра — как прежде) — по числу; поле числа округляет вверх (15 → 20, 120 → 150, 7 → 7, 1001 → 1000 и выделено «больше 1000 —
    напишите нам»; 0 и «abc» — прежнее); «больше 1000» на главной — заявка «Связаться» с источником «Pricing: Neuronium Workforce over 1000»."""
    E, st = _stand()
    from tools import pricing_check as PRC
    problems = []
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            for name, opener, probe in (("главная", E.open_home, PRC.MAIN), ("лендинг", E.open_landing, PRC.STRAT)):
                ctx, pg = st.page(size, lang, touch=size == E.PHONE)
                opener(pg, st.base, lang, E.PROMO_QS)
                problems += ["%s %s %s: %s" % (name, lang, size, p) for p in PRC.slider_check(pg, lang, probe, E.home_expected)]
                href = pg.evaluate("document.querySelector('[data-pick=\"plan\"]').getAttribute('href')")
                assert href == E.home_expected("plan", lang, E.PROMO_REF), (name, lang, href)
                if name == "главная":
                    pg.evaluate("document.querySelector('#pricing [data-more]').click()")
                    pg.wait_for_selector("#lead:not([hidden])")
                    pg.fill("#lead-name", "Big Co")
                    pg.fill("#lead-email", "big@example.com")
                    pg.evaluate("document.querySelector('#lead-form').requestSubmit()")
                    pg.wait_for_selector("#lead-done:not([hidden])")
                    assert pg.leads[-1]["interested_in"] == "Pricing: Neuronium Workforce over 1000", pg.leads[-1]
                else:
                    assert pg.evaluate("document.querySelector('#calc [data-more]').getAttribute('href')") == \
                        "mailto:admin@andre.technology?subject=Pricing%3A%20Neuronium%20Workforce%20over%201000"
                assert not [x for x in pg.errors if "Failed to load resource" not in x], pg.errors
                ctx.close()
    assert not problems, "\n".join(problems[:12])


def test_workforce_steps_survive_a_catalog_without_steps():
    """Проход 29.11 (M4): каталог продукта без списка шагов (any/min/max/step, ступень витрины 3) — − / + главной ходят по шагам program.json
    до последней ступени каталога, если все его ступени среди них; по умолчанию — 10 (program.json), default_employees каталога — только если
    10 среди шагов нет; выбор посетителя после ответа каталога остаётся, если такой шаг есть."""
    js, html = _calc_js(), _html()
    for line in ("function teamOf(t, catalog, own) {",
                 "if ((!steps || !steps.length) && own) {",
                 "steps = own.steps.filter(function (n) { return n <= last; });",
                 "if (own && steps.indexOf(own.def) >= 0) def = own.def;",
                 "var OWN_TEAM = teamOf(PROGRAM && PROGRAM.team, false);",
                 "var t = teamOf(j.team, true, OWN_TEAM);",
                 "if (t) { TEAM = t; if (!EMP_PICKED || TEAM.steps.indexOf(EMP) < 0) EMP = TEAM.def; }"):
        assert line in js, line


def test_employees_number_rounds_up_to_a_step():
    """FR-SITE173 (владелец 29.11: «можно еще ввести количество и округляется до нужного»): число над ползунком — поле ввода (крупная цифра без
    рамки, подчёркивание только при фокусе; на телефоне — цифровая клавиатура, inputmode="numeric"); при выходе из поля или Enter — вверх до
    ближайшего шага (15 → 20, 120 → 150, 7 → 7), ползунок встаёт на него, цена пересчитывается; больше 1000 — 1000 и выделено «больше 1000 —
    напишите нам»; 0, пусто, не число — прежнее значение; Esc — прежнее значение."""
    sec, js, html = _pricing(), _calc_js(), _html()
    assert ('<input type="text" class="emp-n" id="emp-n" value="10" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="off" '
            'spellcheck="false" aria-label="Число сотрудников — округлится до ближайшего шага" data-i18n-aria="empn">') in sec
    assert "empn: 'Number of employees — rounded up to the nearest step'" in html
    for line in ("function roundStep(v) { var st = TEAM.steps; for (var i = 0; i < st.length; i++) if (st[i] >= v) return st[i]; return null; }",
                 "var raw = String(empN.value).replace(/[\\s\\u00a0,.]/g, ''), v = /^\\d+$/.test(raw) ? parseInt(raw, 10) : NaN;",
                 "if (v > 0) { var s = roundStep(v); EMP = s || TEAM.steps[TEAM.steps.length - 1]; EMP_PICKED = true; overMax(!s); }",
                 "empN.addEventListener('change', commitEmp);", "empN.addEventListener('blur', commitEmp);",
                 "if (e.key === 'Enter') { e.preventDefault(); e.stopPropagation(); commitEmp(); }",
                 "if (n && document.activeElement !== n) { n.value = String(t.employees);"):
        assert line in js, line
    assert ".emp-n:focus { border-bottom-color: var(--p2); }" in html and "border-bottom: 2px solid transparent;" in html
    assert ".emp-more:hover, .emp-more.on { color: #fff; } .emp-more.on { text-decoration: underline;" in html
    # округление — та же функция, что у страницы: шаги program.json
    BP, prog = _program()
    steps = [x["employees"] for x in prog["team"]["steps"]]
    up = lambda v: next((x for x in steps if x >= v), None)  # noqa: E731
    assert [up(15), up(120), up(7), up(1001)] == [20, 150, 7, None]


def test_render_employees_slider_follows_the_catalog_steps():
    """FR-SITE169, FR-SITE173 в Chromium: главная и лендинг — каталог продукта со своими шагами (team.steps) — ползунок ходит по ним
    (20 → 30 → 40 → 30 → 20 → 15); живой продукт отдаёт ступени без списка шагов (any/min/max/step) и ступень витрины 3 — сайт стартует с 10 и
    ходит по шагам program.json (10 → 20 → 30 → 20 → 10 → 9), цена шага — та же функция цены, что у продукта."""
    E, st = _stand()
    for mode, want in (("v4_team", ["20", "30", "40", "30", "20", "15"]), ("v4_live", ["10", "20", "30", "20", "10", "9"])):
        st.stub.reset("empty", "ok", mode)
        for name, opener in (("главная", E.open_home), ("лендинг", E.open_landing)):
            for lang in ("ru", "en"):
                ctx, pg = st.page(lang=lang, api=True)
                opener(pg, st.base, lang)
                E.wait_catalog(pg, st.stub, True)
                assert E.steps_walk(pg) == want, (mode, name, lang)
                if mode == "v4_live":
                    pg.click("#emp-n")
                    pg.fill("#emp-n", "350")
                    pg.press("#emp-n", "Enter")
                    price = re.sub(r"\s", "", pg.evaluate("document.querySelector('[data-pkg=\"plan\"] [data-tv=\"price\"]').textContent"))
                    assert price == ("$3499" if lang == "ru" else "$3,499"), (name, lang, price)   # разряды — узким промежутком
                    href = pg.evaluate("document.querySelector('[data-pick=\"plan\"]').getAttribute('href')")
                    assert "employees=350&" in href, href
                ctx.close()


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
                "Внедряем <span class=\"go\">ИИ</span>", "Платите только за принятый результат, срок — неделя."):
        assert now in html, now
    assert 'data-i18n="s8.ad.h">Внедрение экспертом<' in _pricing()   # ред. 9: дополнение к цене


def test_prices_are_whole_dollars_and_packages_have_own_buttons():
    """FR-SITE151 (ред. 9, FR-SITE155, NFR-SITE114, FR-SITE176): на блоке цен одна кнопка — «Начать бесплатно»; суммы — в долларах, целые —
    без центов («$99», «$5», «$9 999»); евро на блоке нет."""
    sec = _pricing()
    labels = [re.sub(r"<[^>]+>", "", t) for t in re.findall(r'<span data-i18n="s8\.go\.\w+">(.*?)</span>', sec)]
    assert labels == ["Начать бесплатно"], labels
    assert not re.search(r"[€$]\d+,00\b", sec) and "€" not in sec, "лишние центы или евро"
    assert "Math.floor(c / 100), r = c % 100" in _calc_js()


def test_avatar_is_collapsed_over_pricing_on_phone():
    """FR-SITE151: на телефоне, пока на экране цены, круг с аватаром свёрнут и не закрывает карточки; «Написать» остаётся."""
    html = open(os.path.join(_ROOT, "index.html"), encoding="utf-8").read()
    assert "classList.toggle('on-pricing', id === 'pricing')" in html
    assert re.search(r"@media \(max-width: 767px\) \{ html\.on-pricing #head, html\.on-pricing #ring, html\.on-pricing #tip, html\.on-pricing #bcap \{ opacity: 0 !important;", html)
    assert "on-pricing .msg-btn" not in html


def test_render_phone_avatar_does_not_cover_price_cards():
    """FR-SITE151 в Chromium (390×844, RU и EN): на слайде цен аватар прозрачен, на других слайдах виден; в блоке цен нет лишних центов
    и евро — у внедрения экспертом «$5» (ред. 9)."""
    E, st = _stand()
    for lang in ("ru", "en"):
        ctx, pg = st.page((390, 844), lang, touch=True)
        pg.goto(st.base + "/index.html?lang=" + lang + "#pricing")
        pg.wait_for_function("document.querySelector('#pricing').classList.contains('on')")
        pg.wait_for_timeout(600)
        assert pg.evaluate("getComputedStyle(document.querySelector('#head')).opacity") == "0"
        assert pg.evaluate("getComputedStyle(document.querySelector('#msg-btn')).opacity") == "1"
        txt = pg.inner_text('#pkgs')
        assert not re.search(r"[.,]00\b", txt) and "$5" in txt and "€" not in txt, txt   # ред. 9: доллары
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
    for now in ('data-i18n="s8.ad.h">Внедрение экспертом', 'data-i18n="nav.training">Внедрение<', 'data-i18n="f.l5">ИИ-внедрение<',
                "'s8.ad.h': 'Implementation by an expert'", "'nav.training': 'Implementation'", "'f.l5': 'AI Implementation'",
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

# -*- coding: utf-8 -*-
"""Тесты сайта партнёров partners.andre.technology (partners/) — FR-SITE120…139, NFR-SITE106…110.

Запуск: `python3 tests/test_partners.py` или через pytest. Строковые проверки —
без зависимостей. Проверки в браузере (имя test_render_*) берут Playwright и
Chromium (/opt/pw-browsers/chromium или CHROMIUM_PATH); если их нет — пропускаются,
а не валят прогон. Страница поднимается в двух видах адреса, как на проде: как
GitHub Pages (/partners/) и как поддомен за Caddy (прокси переписывает /x →
/partners/x) — их даёт tools/partners_check.py.

FR-SITE120 — своя папка, стиль главной, главная не меняется.
FR-SITE121 — короткий первый экран: партнёры видны сразу.
FR-SITE122 — порядок «от лучших к худшим» (байесовский рейтинг).
FR-SITE123/124 — карточка каталога, LinkedIn в новой вкладке.
FR-SITE125…129 — поиск, фильтры, сортировка, порции, состояние в адресе.
FR-SITE130…133 — публичная карточка (окно и ?p=), цены по политике, заявка.
FR-SITE134…136 — как стать партнёром: шаги, заработок, заявка.
FR-SITE137/138 — partners.json по схеме, встроенная копия, три примера.
FR-SITE139 — русский и английский по правилу главной.
NFR-SITE106…110 — клавиатура, телефон, движение, качество, хостинг.
FR-SITE152…160, NFR-SITE114…120 — партнёрская программа 29.11: partners/program.json — одно место правды (уровни, цены,
            выплаты, комиссия; копии и суммы вписывает tools/build_partners.py); руководство — текст владельца дословно (из
            SPEC-SITE.md) и по-английски; «Как стать партнёром» — выплата по уровню и 10 %; у консультанта с уровнем (поле
            level продукта) — уровень и цена за процесс; заглушка продукта — с обоими видами; таблицы на телефоне.
FR-SITE143…148, NFR-SITE111…113 — партнёры через продукт: каталог сначала из продукта
            (/api/partners/public), запасной — partners.json; заявки — POST в продукт, при
            сбое — прежнее письмо FormSubmit; ступень после заявки в партнёры; промокод
            партнёра и «Пригласить клиента». Продукт на столе — заглушка tools/api_stub.py
            (CORS как у продукта), адрес подставляется строкой window.AIT_API.
"""
import atexit
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, "tools"))

try:
    import pytest
except ImportError:  # запуск без pytest: python3 tests/test_partners.py
    pytest = None

NIKA, LUKAS, ARUZHAN = "example-nika-vetrova", "example-lukas-brenner", "example-aruzhan-seitova"
BEST = [NIKA, LUKAS, ARUZHAN]
ENDPOINT = "https://formsubmit.co/ajax/admin@andre.technology"
LOGO_URL = "https://i.ibb.co/gn7SmgY/866f2500-dd81-4d09-8c0f-2b55c25a3464-removalai-preview.png"


def _read(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _html():
    return _read("partners/index.html")


def _js():
    return _read("partners/partners.js")


def _css():
    return _read("partners/partners.css")


def _data():
    return json.loads(_read("partners/partners.json"))


def _i18n():
    from tools import build_partners
    return build_partners.read_i18n()


def _cents_half_up(num, den):
    return (2 * num + den) // (2 * den)


def _policy(rate):
    """Ценовая политика §4: клиент = вознаграждение ÷ 0,70, центы, half-up по позиции."""
    rc = round(rate * 100)
    review = _cents_half_up(rc * 10, 7)
    one = _cents_half_up(rc, 7)
    boot = _cents_half_up(rc * 120, 7)
    return {"review": review, "one": one, "boot": boot, "month": _cents_half_up(boot, 3), "pay_review": rc, "pay_boot": rc * 12}


# ── FR-SITE120: своя папка, стиль главной ───────────────────────────────────

def _money(cents, lang):
    """Как на странице: $2 057,14 (неразрывный пробел) по-русски, $2,057.14 по-английски, целые — без копеек."""
    d, r = divmod(cents, 100)
    g = "{:,}".format(d).replace(",", "\u00a0" if lang == "ru" else ",")
    return "$" + g + ("" if not r else ("," if lang == "ru" else ".") + "%02d" % r)


def test_page_is_self_contained_in_its_folder():
    """FR-SITE120: всё новое — в partners/; у страницы свои CSS и JS, данные и значки
    лежат рядом; ни на что из корня сайта она относительным путём не ссылается."""
    for rel in ("index.html", "partners.css", "partners.js", "partners.json", "og.png",
                "favicon.ico", "favicon-32x32.png", "favicon-16x16.png", "apple-touch-icon.png"):
        assert os.path.isfile(os.path.join(_ROOT, "partners", rel)), "нет partners/" + rel
    html = _html()
    assert re.search(r'<link rel="stylesheet" href="partners\.css\?v=[0-9a-f]{8}">', html)
    assert re.search(r'<script src="partners\.js\?v=[0-9a-f]{8}"></script>', html)
    assert "<style" not in html, "стили — в partners.css"
    for name in ("favicon.ico", "favicon-32x32.png", "favicon-16x16.png", "apple-touch-icon.png"):
        with open(os.path.join(_ROOT, name), "rb") as a, open(os.path.join(_ROOT, "partners", name), "rb") as b:
            assert a.read() == b.read(), "partners/%s — копия корневого значка байт в байт" % name


def test_style_tokens_match_the_main_page():
    """FR-SITE120: «в таком же стиле» — те же цвета, шрифт, кнопка, надзаголовок и
    заголовок, что на главной (index.html), но своим файлом."""
    css, main = _css(), _read("index.html")
    for token in ("--bg: #050505", "--p: #8854F3", "--p2: #a071ff", "--o: #F97316", "--o2: #ff8a33", "--tx3: #94a3b8"):
        assert token in css and token in main, token
    assert "--fd: 'JetBrains Mono'" in css and "family=JetBrains+Mono" in _html()
    btn_hover = "background: linear-gradient(100deg, #8854F3 0%, #F97316 50%, #8854F3 100%); background-size: 250% 250%;"
    assert btn_hover in css and btn_hover in main, "кнопка — белая пилюля с переливом, как на главной"
    assert ".kicker { display: flex; align-items: center;" in css and "letter-spacing: 0.18em; text-transform: uppercase; color: var(--tx3); }" in css
    assert ".h2 { margin: 0; font-weight: 800; text-transform: uppercase;" in css
    assert ".glow {" in css and "@keyframes glowW" in css and ".grain {" in css


def test_no_dead_links_and_logo_like_the_main_page():
    """FR-SITE120, FR-SITE11: без заглушек; логотип — с того же адреса, что на главной."""
    html = _html()
    assert 'href="#"' not in html and "заглушк" not in html.lower()
    assert 'src="%s"' % LOGO_URL in html
    logo = re.search(r'<a class="logo" href="([^"]+)" data-href-ru="([^"]+)" data-href-en="([^"]+)"', html)
    assert logo and logo.groups() == ("https://andre.technology/?lang=ru", "https://andre.technology/?lang=ru", "https://andre.technology/")
    for anchor in re.findall(r'href="#([\w-]+)"', html):
        assert 'id="%s"' % anchor in html, "якорь #%s ведёт в никуда" % anchor


# ── NFR-SITE110: хостинг ────────────────────────────────────────────────────

def test_paths_are_relative_and_main_site_links_are_absolute():
    """NFR-SITE110: одни и те же файлы на andre.technology/partners/ и на поддомене —
    свои ресурсы только относительными путями (без «/…» и «../»), чужие страницы —
    полными адресами."""
    html, js = _html(), _js()
    for m in re.finditer(r'\b(?:src|href)="([^"]+)"', html):
        url = m.group(1)
        assert not url.startswith("/") and not url.startswith("../"), "путь от корня не сработает на поддомене: " + url
        assert re.match(r"^(https://|mailto:|#|\?p=|partners\.(css|js)\?v=|favicon|apple-touch-icon)", url), url
    assert "fetch('partners.json'" in js and "'/partners" not in js and '"/partners' not in js
    assert "href=\"?p=' + encodeURIComponent(p.slug)" in js, "адрес профиля — относительный ?p=<slug>"
    for path in re.findall(r'(?:src|href)="(/[^"]*)"', html):
        assert not any(seg.startswith("_") for seg in path.split("/") if seg), path


def test_head_has_canonical_og_hreflang_and_icons():
    """NFR-SITE110: title, description, canonical и og:url — поддомен, hreflang,
    превью для соцсетей, значки — свои файлы рядом."""
    html = _html()
    head = html.split("</head>")[0]
    assert "<title>Партнёры Andre AI — консультанты по ИИ-трансформации</title>" in head
    assert '<meta name="description" content="' in head
    assert '<link rel="canonical" href="https://partners.andre.technology/">' in head
    assert '<meta property="og:url" content="https://partners.andre.technology/">' in head
    for lang in ("ru", "en"):
        assert '<link rel="alternate" hreflang="%s" href="https://partners.andre.technology/?lang=%s">' % (lang, lang) in head
    assert 'hreflang="x-default" href="https://partners.andre.technology/"' in head
    for prop in ("og:title", "og:description", "og:image", "og:image:width", "og:image:height"):
        assert 'property="%s"' % prop in head, prop
    assert '<meta property="og:image" content="https://andre.technology/partners/og.png">' in head
    with open(os.path.join(_ROOT, "partners/og.png"), "rb") as f:
        head_png = f.read(24)
    assert head_png[:8] == b"\x89PNG\r\n\x1a\n" and (int.from_bytes(head_png[16:20], "big"), int.from_bytes(head_png[20:24], "big")) == (1200, 630)
    for rel in re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]+)"', head):
        assert os.path.isfile(os.path.join(_ROOT, "partners", rel)), rel
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S).group(1))
    assert ld["@type"] == "CollectionPage" and ld["url"] == "https://partners.andre.technology/"
    ld_txt = json.dumps(ld)
    for kind in ('"Review"', "aggregateRating", '"Person"', "reviewRating"):
        assert kind not in ld_txt, "примеры — не настоящие отзывы и люди для поисковиков: " + kind


def test_spec_has_the_caddy_block():
    """NFR-SITE110: владельцу — готовый блок Caddy: /x → /partners/x на GitHub Pages."""
    spec = _read("SPEC-SITE.md")
    sec = spec[spec.index("## Сайт партнёров partners.andre.technology"):]
    assert "partners.andre.technology {" in sec
    assert "rewrite * /partners{uri}" in sec
    assert "reverse_proxy https://andre.technology {" in sec and "header_up Host andre.technology" in sec
    assert "proxy_pass https://andre.technology/partners/;" in sec, "и вариант для nginx"


def test_spec_lists_every_requirement_and_its_tests():
    """Трассировка: у каждого FR-SITE120…139 и NFR-SITE106…110 — раздел в спеке, а
    каждый названный там тест есть в этом файле."""
    spec = _read("SPEC-SITE.md")
    sec = spec[spec.index("## Сайт партнёров partners.andre.technology"):]
    for n in range(120, 140):
        assert "### FR-SITE%d — " % n in sec, "нет FR-SITE%d" % n
    for n in range(106, 111):
        assert "### NFR-SITE%d — " % n in sec, "нет NFR-SITE%d" % n
    named = set(re.findall(r"test_partners\.(test_\w+)", sec))
    assert len(named) >= 30
    missing = sorted(t for t in named if t not in globals())
    assert not missing, "в спеке названы тесты, которых нет: %s" % missing


# ── FR-SITE137/138: данные ──────────────────────────────────────────────────

def test_partners_json_follows_the_schema():
    """FR-SITE137: массив профилей по схеме SPEC-SITE.md; та же проверка — в сборщике."""
    from tools import build_partners
    data = _data()
    assert isinstance(data, list)
    assert build_partners.validate(data) == [], build_partners.validate(data)
    # проверка ловит ошибки, а не пропускает всё
    bad = json.loads(json.dumps(data[0]))
    bad.update(slug="Bad Slug", rate_usd=30, services=["consulting"], linkedin="https://example.com/x", joined="2026-13-40")
    bad["industries"] = ["unknown"]
    errs = " ".join(build_partners.validate([bad]))
    for word in ("slug", "rate_usd", "services", "linkedin", "joined", "industries"):
        assert word in errs, word
    dup = build_partners.validate([data[0], data[0]])
    assert any("повторяется" in e for e in dup)


def test_inline_copy_and_versions_are_built_from_the_files():
    """FR-SITE137: встроенная копия = partners.json; метки ?v= = содержимое CSS и JS —
    правка без пересборки ловится здесь (`python3 tools/build_partners.py`)."""
    from tools import build_partners
    html = _html()
    inline = re.search(r'<script type="application/json" id="partners-data">(.*?)</script>', html, re.S).group(1)
    assert json.loads(inline.replace("<\\/", "</")) == _data()
    assert "</" not in inline.replace("<\\/", ""), "«</» в данных экранирован"
    for name in ("partners.css", "partners.js"):
        with open(os.path.join(_ROOT, "partners", name), "rb") as f:
            v = hashlib.sha1(f.read()).hexdigest()[:8]
        assert "%s?v=%s" % (name, v) in html, name + ": метка версии устарела — пересоберите страницу"
    assert build_partners.render_index(html, _data()) == html


def test_three_example_profiles_are_marked_and_fictional():
    """FR-SITE138: ровно три примера, все помечены example, LinkedIn — демо-адреса."""
    data = _data()
    assert len(data) == 3 and all(p.get("example") is True for p in data)
    assert [p["linkedin"] for p in data] == ["https://www.linkedin.com/in/andre-ai-partner-example-%d" % i for i in (1, 2, 3)]
    assert all(p["slug"].startswith("example-") for p in data)
    i18n = _i18n()
    assert i18n["ru"]["bdg.ex"] == "Пример профиля" and i18n["en"]["bdg.ex"] == "Example profile"
    assert "вымышлены" in i18n["ru"]["pf.ex"] and "fictional" in i18n["en"]["pf.ex"]
    for p in data:  # отзывы — без названий настоящих компаний: «сеть магазинов косметики, 120 сотрудников»
        for r in p["reviews"]:
            assert re.search(r"\d+ (сотрудников|человек)$", r["company"]["ru"]) and re.search(r"\d+ people$", r["company"]["en"])


def test_examples_make_every_filter_and_sort_visible():
    """FR-SITE138: ставки $50, около $120 и $300, разные рейтинги, услуги, отрасли,
    языки и «удалённо / очно» — каждый фильтр и каждая сортировка дают другой список."""
    data = {p["slug"]: p for p in _data()}
    assert sorted(p["rate_usd"] for p in data.values()) == [50, 120, 300]
    assert len({p["rating"] for p in data.values()}) == 3
    for svc in ("review", "bootcamp", "neuronium"):
        n = sum(svc in p["services"] for p in data.values())
        assert n == 2, svc
    assert sum(p["location"]["remote"] for p in data.values()) == 2
    assert len({p["location"]["country_code"] for p in data.values()}) == 3
    by = lambda key, rev: [s for s, _ in sorted(data.items(), key=lambda kv: kv[1][key], reverse=rev)]
    assert by("rate_usd", False) != by("projects", True) != BEST


def test_ranking_is_bayesian_and_examples_rank_as_designed():
    """FR-SITE122: score = (5 × 4,0 + rating × отзывы) / (5 + отзывы); примеры — Ника,
    Лукас, Аружан."""
    js = _js()
    assert "var PRIOR_RATING = 4.0, PRIOR_WEIGHT = 5;" in js
    assert "p._score = (PRIOR_WEIGHT * PRIOR_RATING + p.rating * p.reviews_count) / (PRIOR_WEIGHT + p.reviews_count);" in js
    assert "return (b._score - a._score) || (b.projects - a.projects) || (b.reviews_count - a.reviews_count) ||" in js
    score = lambda p: (5 * 4.0 + p["rating"] * p["reviews_count"]) / (5 + p["reviews_count"])
    assert [p["slug"] for p in sorted(_data(), key=lambda p: (-score(p), -p["projects"]))] == BEST
    # один отзыв на 5,0 не обгоняет 4,8 по тридцати отзывам
    assert score({"rating": 5.0, "reviews_count": 1}) < score({"rating": 4.8, "reviews_count": 30})


# ── FR-SITE132/135: цены по политике ────────────────────────────────────────

def test_prices_follow_the_pricing_policy():
    """FR-SITE132: контрольные примеры политики (§4, §7): $50/ч — 10 схем $71,43,
    1 схема $7,14, 5 схем $35,71, буткемп $857,14 (≈ $285,71 в месяц); $200/ч —
    $285,71 и $3 428,57 (≈ $1 142,86); промокод: $500 → $450, партнёру $45."""
    p50, p200 = _policy(50), _policy(200)
    assert (p50["review"], p50["one"], p50["boot"], p50["month"], p50["pay_boot"]) == (7143, 714, 85714, 28571, 60000)
    assert _cents_half_up(5000 * 5, 7) == 3571
    assert p50["review"] - p50["pay_review"] == 2143, "Andre AI с 10 схем по $50/ч — $21,43"
    assert (p200["review"], p200["boot"], p200["month"]) == (28571, 342857, 114286)
    js = _js()
    for line in ("var client = divHalfUp(rc * k, 7), consultant = divHalfUp(rc * k, 10);",
                 "var rc = Math.round(rate * 100), client = divHalfUp(rc * 120, 7), consultant = rc * 12;",
                 "return { client: client, consultant: consultant, andre: client - consultant, month: divHalfUp(client, 3) };",
                 "var discount = divHalfUp(listCents, 10), client = listCents - discount, commission = divHalfUp(client, 10);",
                 "function divHalfUp(num, den) { return Math.floor((2 * num + den) / (2 * den)); }"):
        assert line in js, line
    spec = _read("SPEC-SITE.md")
    for rate, row in ((50, "| $50 | $71,43 | $7,14 | $857,14 | $285,71 |"), (120, "| $120 | $171,43 | $17,14 | $2 057,14 | $685,71 |"),
                      (200, "| $200 | $285,71 | $28,57 | $3 428,57 | $1 142,86 |"), (300, "| $300 | $428,57 | $42,86 | $5 142,86 | $1 714,29 |")):
        assert row in spec, "таблица цен в спеке расходится с формулой: %s" % row


def test_become_a_partner_copy_follows_the_policy():
    """FR-SITE134, FR-SITE158 (ред. FR-SITE135, программа 29.11, ред. 9): три шага; заработок — выплата за внедрение по уровню (от $30 у
    Junior до $100 у Chief за 10 ИИ-сотрудников), оплата за принятый объём, +10 % комиссии с подписки и докупки (с внедрения — нет, ИИ-интервью
    отдельно не продаётся); калькулятор — по уровням program.json вместо ставки в час, «−10 % клиенту» и «70 % ваши» больше не обещаем."""
    html, en, js = _html(), _i18n()["en"], _js()
    sec = html[html.index('<section class="become"'):html.index("</section>", html.index('<section class="become"'))]
    assert re.findall(r'<span class="step-n">(\d\d)</span>', sec) == ["01", "02", "03"]
    assert 'data-i18n="be.s1.h">Пройдите Академию Andre AI<' in sec
    assert 'data-i18n="be.s2.h">Получите сертификат<' in sec
    assert 'data-i18n="be.s3.h">Пройдите собеседование<' in sec and "согласуем ваш уровень" in sec
    assert ('Выплата за внедрение — от <span class="go" data-pv="levels.junior.payout10">$30</span> до '
            '<span class="go" data-pv="levels.chief.payout10">$100</span> за 10 ИИ-сотрудников') in sec
    assert en["be.earn"].startswith("Implementation payout — from <span class=\"go\" data-pv=\"levels.junior.payout10\">$30</span>")
    assert "+10 % за приведённых клиентов" in sec and "С внедрения комиссии нет" in sec and "ИИ-интервью" not in sec[sec.index("be.e3.p"):sec.index("be.e3.p") + 400]
    for gone in ("$50", "$300", "÷ 0,70", "70 % каждой услуги", "−10 %", "promo(50000)", "calc-rate"):
        assert gone not in sec, gone
    assert 'id="calc-lv" type="range" min="0" max="7" step="1" value="5"' in sec, "по умолчанию — Lead"
    assert "$('#c-r-client').textContent = pvMoney(lv.client10); $('#c-r-you').textContent = pvMoney(lv.payout10);" in js
    assert 'data-i18n="calc.r2"' not in sec and "calc.r2" not in en, "ред. 9: строки «ИИ-интервью клиента» в калькуляторе нет"
    for k in ("be.earn", "be.e1.h", "be.e1.p", "be.e2.h", "be.e2.p", "be.e3.h", "be.e3.p", "calc.r1", "calc.r3", "calc.note"):
        assert not re.search(r"\$50|\$300|70%|10% off|0\.70", en[k]), (k, en[k])
    assert "$50" not in html[:html.index("</head>")] and "Партнёрская программа: уровни от Junior до Chief" in html[:html.index("</head>")]


# ── FR-SITE152…160, NFR-SITE114…120: цены v4 и руководство партнёрской программы ──

OWNER_TABLE = {   # ред. 9 (владелец 29.11): уровень → (клиент за 1 ИИ-сотрудника, за 10, выплата эксперту за 10) — доллары
    "Junior": ("$5,00", "$50,00", "$30,00"), "Junior+": ("$7,00", "$70,00", "$40,00"), "Middle": ("$9,00", "$90,00", "$50,00"),
    "Middle+": ("$11,00", "$110,00", "$60,00"), "Senior": ("$13,00", "$130,00", "$70,00"), "Lead": ("$15,00", "$150,00", "$80,00"),
    "Head": ("$17,00", "$170,00", "$90,00"), "Chief": ("$19,00", "$190,00", "$100,00")}


def _program():
    from tools import build_partners as BP
    return BP, BP.load_program()


def test_program_matches_the_owner_table():
    """FR-SITE152, FR-SITE176 (ред. 9, владелец 29.11: одна валюта для клиента — USD, внедрение экспертом — за ИИ-сотрудника):
    partners/program.json — одно место правды для главной и сайта партнёров: таблица уровней в долларах (Junior $5 … Chief $19 за ИИ-сотрудника,
    выплата за 10 — $30 … $100), пример с двумя исполнителями ($42,00 / $24,00, $44,00 / $24,00, итого $86,00 / $48,00), доход Lead ($80 за
    10 ИИ-сотрудников, комиссии за интервью нет, $9,90 с подписки на 10 сотрудников; к 12-му месяцу $1 600 и $2 376 при 240 клиентах).
    Интервью и стартовый пакет — для совместимости каталога продукта ($10, $160). Проверка сборщика ловит ошибку в любом из этих чисел."""
    BP, prog = _program()
    assert BP.validate_program(prog) == []
    m = lambda o, c=False: BP.money(o, "ru", c).replace("\u00a0", " ")  # noqa: E731
    assert [(lv["name"], (m(lv["client"], True), m(lv["client10"], True), m(lv["payout10"], True))) for lv in prog["levels"]] == list(OWNER_TABLE.items())
    assert (m(prog["interview"]["price"]), prog["interview"]["processes"], m(prog["neuronium"]["price"]), prog["neuronium"]["processes"]) == ("$10", 10, "$100", 10)
    assert (m(prog["starter"]["price"]), prog["starter"]["level"], m(prog["review"]["from"]), m(prog["review"]["to"])) == ("$160", "lead", "$5", "$19")
    ex = prog["example"]
    assert [(ln["level"], ln["processes"], m(ln["client"], True), m(ln["payout"], True)) for ln in ex["lines"]] == \
        [("junior_plus", 6, "$42,00", "$24,00"), ("middle_plus", 4, "$44,00", "$24,00")]
    assert (m(ex["client"], True), m(ex["payout"], True)) == ("$86,00", "$48,00")
    c = prog["commission"]
    assert (c["percent"], m(c["interview"])) == (10, "$1") and "neuronium" not in c, "комиссия с подписки — у ступеней Workforce"
    le = prog["lead_example"]
    # FR-SITE170 (Ред. 29.11 по слову владельца): клиенты Lead — на ступени «10 рабочих сил»: $99, комиссия $9,90 в месяц
    assert (m(le["review"]), m(le["interview"]), le["employees"], m(le["neuronium"]), le["clients"], m(le["orders"]), m(le["subscriptions"])) == \
        ("$80", "$0", 10, "$9,90", 240, "$1 600", "$2 376")
    assert (prog["review"]["processes_per_hour"], prog["bootcamp"]["sessions"], prog["bootcamp"]["minutes"]) == (10, 12, 60)
    for path, bad in (("levels.1.client10", {"usd": 7100}), ("example.client", {"usd": 8400}), ("starter.price", {"usd": 15000}),
                      ("commission.interview", {"usd": 200}), ("lead_example.orders", {"usd": 162000}), ("review.from", {"usd": 490}),
                      ("levels.0.client", {"eur": 500}), ("lead_example.interview", {"usd": 100}),
                      ("team.tiers.2.per_unit", {"usd": 1000}), ("team.tiers.3.commission", {"usd": 3000}), ("team.topup.commission", {"usd": 90}),
                      ("lead_example.neuronium", {"usd": 1000}), ("lead_example.subscriptions", {"usd": 240000}), ("team.tiers.1.price", {"eur": 4900}),
                      ("team.default_employees", 20), ("team.tiers.4.employees", 30)):
        broken = json.loads(json.dumps(prog))
        seg = path.split(".")
        node = broken
        for k in seg[:-1]:
            node = node[int(k)] if k.isdigit() else node[k]
        node[seg[-1]] = bad
        assert BP.validate_program(broken), "проверка пропустила ошибку в %s" % path


WORKFORCE = [(1, "$19", "$19"), (3, "$49", "$16,33"), (10, "$99", "$9,90"), (30, "$299", "$9,97"), (100, "$999", "$9,99"),
             (300, "$2 999", "$10"), (1000, "$9 999", "$10")]


def test_workforce_tiers_follow_the_owner():
    """FR-SITE166, NFR-SITE123 (владелец 29.11, ред. 3–5): Нейроний Workforce — ступени рабочих сил 1 · 3 · 10 · 30 · 100 · 300 · 1000 (по
    умолчанию 10), $19 … $9 999 в месяц, «≈ за рабочую силу» — цена ÷ рабочие силы до цента (около $10, у малых дороже); 10 % партнёру —
    с подписки и с докупки рабочей силы за $10; больше 1000 — по договору. Сборка проверяет арифметику."""
    BP, prog = _program()
    t = prog["team"]
    m = lambda o, c=False: BP.money(o, "ru", c).replace("\u00a0", " ")  # noqa: E731
    assert [(x["employees"], m(x["price"]), m(x["per_unit"])) for x in t["tiers"]] == WORKFORCE
    assert [x["id"] for x in t["tiers"]] == ["e%d" % e for e, _p, _u in WORKFORCE] and t["default_employees"] == 10 and t["applies_to"] == "platform"
    assert [m(x["commission"], True) for x in t["tiers"]] == ["$1,90", "$4,90", "$9,90", "$29,90", "$99,90", "$299,90", "$999,90"]
    assert (m(t["topup"]["price"]), m(t["topup"]["commission"])) == ("$10", "$1")
    assert not any(k in json.dumps(t, ensure_ascii=False).lower() for k in ("token", "токен")), "ред. 5: токенов клиент не видит"
    assert BP.validate_team(t, 10) == []
    bad = json.loads(json.dumps(t))
    bad["tiers"][5]["per_unit"] = {"usd": 999}
    assert BP.validate_team(bad, 10), "округление цены за рабочую силу — до цента"


def test_workforce_price_function_matches_the_owner_points():
    """FR-SITE166 (ред. 3), NFR-SITE123 (владелец 29.11, ред. 7: «1 человек, 2, 3 и до 10, потом 20, 30, 40 и тд - а потом 100, 150, 200, и
    тд до 1000 - вот дискретно»): допустимые числа рабочих сил — 37 шагов (1…10, 20…100 через 10, 150…1000 через 50) с ценами в program.json;
    цена шага — функция partners/workforce.js (линейно между ступенями, до доллара), её копии — в главной и лендинге; сборка сверяет шаги с
    функцией и точками владельца: 6 → $70, 8 → $85, 40 → $399, 150 → $1 499, 350 → $3 499, 1000 → $9 999."""
    import shutil
    import subprocess
    BP, prog = _program()
    t = prog["team"]
    anchors = [(x["employees"], x["price"]["usd"]) for x in t["tiers"]]
    assert [x["employees"] for x in t["steps"]] == list(range(1, 11)) + list(range(20, 101, 10)) + list(range(150, 1001, 50)) and "any" not in t
    assert all(x["price"]["usd"] == BP.workforce_price(x["employees"], anchors) for x in t["steps"])
    assert [(x["employees"], x["price"]["usd"]) for x in t["examples"]] == [(6, 7000), (8, 8500), (40, 39900), (150, 149900), (350, 349900), (1000, 999900)]
    assert [x["price"]["usd"] for x in t["steps"][:10]] == [1900, 3400, 4900, 5600, 6300, 7000, 7800, 8500, 9200, 9900]
    for path, bad in (("team.examples.0.price", {"usd": 7100}), ("team.steps.5.price", {"usd": 7100}), ("team.steps.12.employees", 45)):
        broken = json.loads(json.dumps(prog))
        node, seg = broken, path.split(".")
        for k in seg[:-1]:
            node = node[int(k)] if k.isdigit() else node[k]
        node[seg[-1]] = bad
        assert BP.validate_program(broken), "сборка ловит ошибку в %s" % path
    if not shutil.which("node"):
        _skip("нет node")
    code = ("var W = require(%s), a = %s, o = []; for (var n = 1; n <= 1000; n++) o.push(W.price(n, a)); process.stdout.write(JSON.stringify(o));"
            % (json.dumps(BP.WORKFORCE_JS), json.dumps(anchors)))
    got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=30).stdout)
    assert got == [BP.workforce_price(n, anchors) for n in range(1, 1001)], "страница и сборка считают одинаково"
    src = _read("partners/workforce.js")
    for page in ("index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html"):
        inline = re.search(r'<script id="workforce-fn">\n(.*?)\n</script>', _read(page), re.S)
        assert inline and inline.group(1) == src.strip(), "%s: копия partners/workforce.js устарела" % page


def test_program_copies_and_amounts_are_built_from_the_file():
    """FR-SITE152, NFR-SITE119: копии program.json на главной и на странице партнёров совпадают с файлом; каждая сумма в
    руководстве, в блоке заработка и в английском словаре — элемент data-pv с путём в program.json (руками чисел нет); сборщик
    ничего не меняет (`python3 tools/build_partners.py --check`)."""
    BP, prog = _program()
    for rel in ("index.html", "partners/index.html"):
        inline = re.search(r'<script type="application/json" id="program-data">(.*?)</script>', _read(rel), re.S).group(1)
        assert json.loads(inline.replace("<\\/", "</")) == prog, rel
    assert BP.render_js(_js(), prog) == _js() and BP.render_main(_read("index.html"), prog) == _read("index.html")
    assert BP.render_index(_html(), _data()) == _html()
    html = _html()
    for a, b in (('<section class="guide"', "</section>"), ('<div class="earn rv">', '<div class="be-cta rv">')):
        i = html.index(a)
        part = BP.PV_RE.sub("", html[i:html.index(b, i)])
        assert not re.search(r"[€$]\s?\d", part), re.findall(r".{30}[€$]\s?\d.{10}", part)[:3]
    en = _js()[_js().index('    "en": {'):_js().index('\n    },')]
    for k in re.findall(r'"((?:g|be|calc)\.[\w.]+)":', en):
        v = _i18n()["en"][k]
        assert not re.search(r"[€$]\s?\d", BP.PV_RE.sub("", v)), (k, v)
    for path in set(re.findall(r'data-pv=\\?"([a-z0-9_.\-]+)', html + _js())):
        assert BP._money_ok(BP.resolve(prog, path)), path


def _owner_text():
    """Текст владельца 29.11 — дословно, из SPEC-SITE.md (FR-SITE157)."""
    spec = _read("SPEC-SITE.md")
    return spec[spec.index("<!-- owner-text:begin -->"):spec.index("<!-- owner-text:end -->")].split("```text\n", 1)[1].rsplit("```", 1)[0]


def _owner_redactions():
    """FR-SITE170, FR-SITE176: строки текста владельца, пересчитанные «Ред. 29.11 по слову владельца» (ред. 9: одна цена в долларах, внедрение
    экспертом за ИИ-сотрудника), — {было: стало} из SPEC-SITE.md; «стало: —» — строку сняли (ИИ-интервью отдельно не продаётся)."""
    spec = _read("SPEC-SITE.md")
    block = spec[spec.index("<!-- owner-redactions:begin -->"):spec.index("<!-- owner-redactions:end -->")]
    was = re.findall(r"^- было: (.+)$", block, re.M)
    now = re.findall(r"^  стало: (.+)$", block, re.M)
    assert len(was) == len(now)
    return dict(zip(was, now))


def _norm(s):
    import html as H
    return re.sub(r"\s+", " ", H.unescape(s).replace("\u00a0", " ")).strip()


def test_guide_publishes_the_owner_text_verbatim():
    """FR-SITE157: руководство партнёрской программы — текст владельца 29.11 целиком и дословно: каждый абзац и заголовок есть на
    странице (номера шагов — счётчиком списка), каждая строка каждой таблицы — строкой таблицы с теми же ячейками; суммы — из
    program.json, в русском формате владельца."""
    html = _html()
    sec = html[html.index('<section class="guide" id="program"'):html.index("</section>", html.index('<section class="guide" id="program"'))]
    text = _norm(re.sub(r"<[^>]+>", " ", re.sub(r"<(?:span|b|sup)\b[^>]*>|</(?:span|b|sup)>", "", sec)))
    rows = [[_norm(re.sub(r"<[^>]+>", "", c)) for c in re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", tr, re.S)]
            for tr in re.findall(r"<tr\b[^>]*>(.*?)</tr>", sec, re.S)]
    lines = [ln.strip() for ln in _owner_text().splitlines() if ln.strip()]
    assert len(lines) > 60, len(lines)
    red = _owner_redactions()    # FR-SITE170, FR-SITE176 (ред. 9): пересчитанные строки — с пометкой на странице
    assert len(red) == 24 and all(w in lines for w in red), sorted(set(red) - set(lines))
    gone = [ln for ln in lines if red.get(ln) == "—"]
    assert len(gone) == 2 and all("ИИ-интервью" in ln for ln in gone), gone
    lines = [red.get(ln, ln) for ln in lines if red.get(ln) != "—"]
    assert "Ред. 29.11 по слову владельца: у клиента одна цена — подписка «Andre AI + Нейроний»" in text
    seen_tables = 0
    for ln in lines:
        if " | " in ln:
            cells = [_norm(c) for c in ln.split(" | ")]
            assert cells in rows, "нет строки таблицы: %s" % ln
            seen_tables += 1
            continue
        ln = re.sub(r"^\d\. ", "", ln)
        assert _norm(ln) in text, "нет текста владельца: %s" % ln
    assert seen_tables == 28, seen_tables
    assert 'id="apply-g"' in sec and 'data-i18n="g.cta">Стать партнёром<' in sec


def _inner(html, key):
    """Содержимое элемента data-i18n="key" до его собственного закрывающего тега (вложенные теги того же имени учтены)."""
    m = re.search(r'<(\w+)\b[^>]*\bdata-i18n="%s"[^>]*>' % re.escape(key), html)
    tag, i, depth = m.group(1), m.end(), 1
    for t in re.finditer(r"<(/?)%s\b[^>]*>" % tag, html[i:]):
        depth += -1 if t.group(1) else 1
        if not depth:
            return html[i:i + t.start()]
    raise AssertionError("не закрыт элемент " + key)


def test_guide_is_in_english_too():
    """FR-SITE157, FR-SITE139: у каждого текста руководства — английский (переводом простыми словами), с теми же суммами data-pv;
    оглавление ведёт на свои разделы; пункт меню «Программа»."""
    html, en = _html(), _i18n()["en"]
    sec = html[html.index('<section class="guide" id="program"'):html.index("</section>", html.index('<section class="guide" id="program"'))]
    keys = re.findall(r'data-i18n="([^"]+)"', sec)
    assert len(keys) > 95 and not [k for k in keys if k not in en], [k for k in keys if k not in en]   # ред. 9: строк ИИ-интервью нет
    for k in keys:
        assert sorted(re.findall(r'data-pv="([^"]+)"', en[k])) == sorted(re.findall(r'data-pv="([^"]+)"', _inner(sec, k))), \
            (k, "суммы в английском — те же, что в русском")
    for a in re.findall(r'<a href="#(g-\w+)"', sec):
        assert 'id="%s"' % a in sec, a
    assert '<a href="#program" data-i18n="nav.program">Программа</a>' in html and en["nav.program"] == "Program"
    assert en["g.lv.c2"] == "What the consultant does" and en["g.com.h"] == "What the 10% is paid on"
    assert re.search(r"[А-Яа-яЁё]", " ".join(v for k, v in en.items() if k.startswith("g."))) is None, "в английском нет кириллицы"


def test_level_is_optional_and_read_tolerantly():
    """FR-SITE159: у профиля может быть уровень (`level` — поле продукта под флагом PRICING_V4): «Middle+», «middle_plus»,
    «middle-plus» читаются одинаково, незнакомое — как без уровня; с уровнем ставка в час необязательна; в своих данных
    сборщик пропускает только известный уровень. Правило записи одно у страницы и у сборщика."""
    BP, prog = _program()
    for v, want in (("Middle+", "middle_plus"), ("middle_plus", "middle_plus"), ("middle-plus", "middle_plus"), ("JUNIOR PLUS", "junior_plus"),
                    (" Chief ", "chief"), ("lead", "lead"), ("guru", None), ("", None), (5, None)):
        assert BP.level_id(v, [lv["id"] for lv in prog["levels"]]) == want, v
    js = _js()
    assert "var id = v.trim().toLowerCase().replace(/\\+/g, '_plus').replace(/[\\s_-]+/g, '_').replace(/^_+|_+$/g, '');" in js
    assert "if (!levelOf(p.level) && (typeof p.rate_usd !== 'number' || !(p.rate_usd >= RATE_MIN))) return 'rate_usd';" in js
    ok = json.loads(json.dumps(_data()[0]))
    ok["level"] = "Middle+"
    assert BP.validate([ok]) == []
    ok["level"] = "guru"
    assert any("level" in e for e in BP.validate([ok]))
    assert "if (p.rate_usd == null) { if (state.min > RATE_MIN || state.max < RATE_MAX) return false; }" in js
    assert "if (x == null || y == null) return x == null && y == null ? 0 : x == null ? 1 : -1;" in js


def test_stub_serves_both_kinds_of_profiles():
    """FR-SITE160, FR-SITE165: заглушка продукта (tools/api_stub.py, demo_partners) отдаёт оба вида профилей, как продукт под PRICING_V4
    (andre-ai-strategy 73b9ff3; ред. 9 — доллары за ИИ-сотрудника): с уровнем — Ника: level (id `middle_plus`), level_name «Middle+», price_usd 11, certificate и
    промокод; без уровня — Лукас, ставка в час. Оба проходят проверку схемы; ручной запуск заглушки отдаёт их же."""
    from api_stub import demo_partners
    from tools import build_partners as BP
    got = demo_partners(_data())
    keys = ("slug", "level", "level_name", "price_usd", "certificate", "promo_code", "example")
    assert [tuple(p.get(k) for k in keys) for p in got] == \
        [("nika-vetrova", "middle_plus", "Middle+", 11.0, "AAI-2026-0001", "NIKA10", False),
         ("lukas-brenner", None, None, None, None, None, False)]
    prog = BP.load_program()
    lv = [x for x in prog["levels"] if x["id"] == got[0]["level"]][0]
    assert lv["name"] == got[0]["level_name"] and lv["client"]["usd"] == round(got[0]["price_usd"] * 100), "цена уровня — та же"
    assert BP.validate(got) == []
    assert "partners = demo_partners(json.load(f))" in _read("tools/api_stub.py")


def test_stub_catalog_follows_the_product_contract():
    """FR-SITE165, NFR-SITE122: заглушка отдаёт каталог цен продукта по договорённости (andre-ai-strategy 73b9ff3, GET /api/pricing/catalog под
    PRICING_V4): {v: 4, levels[{id, name, price_cents, price10_cents, payout10_cents, work, raises, currency: usd}], interview{cents: 1000,
    block: 10}, platform{cents: 10000, block: 10}, starter{cents: 16000, level: 'lead'}, ops_per_unit: 12, commission_bp: 1000} — числа из
    program.json; то же с version: 4 (так писал сервер продукта в 73b9ff3); без флага — прежний каталог без v: 4; ручки нет — 404.
    CORS — только своим адресам, OPTIONS — 204; запрос каталога записан отдельно от заявок, с Cookie."""
    import urllib.error
    import urllib.request
    from api_stub import ApiStub, catalog_v3, catalog_v4
    from tools import build_partners as BP
    prog = BP.load_program()
    v4 = catalog_v4()
    assert v4["v"] == 4 and "version" not in v4
    assert [(x["id"], x["name"], x["price_cents"], x["price10_cents"], x["payout10_cents"]) for x in v4["levels"]] == \
        [(x["id"], x["name"], x["client"]["usd"], x["client10"]["usd"], x["payout10"]["usd"]) for x in prog["levels"]]
    assert all({"id", "name", "price_cents", "price10_cents", "payout10_cents", "work", "raises"} <= set(x) for x in v4["levels"])
    assert (v4["levels"][0]["id"], v4["levels"][0]["price_cents"], v4["levels"][-1]["price10_cents"]) == ("junior", 500, 19000)   # ред. 9: $5 … $190
    assert v4["interview"] == {"cents": 1000, "block": 10} and v4["platform"] == {"cents": 10000, "block": 10}
    assert v4["starter"] == {"cents": 16000, "level": "lead"} and v4["ops_per_unit"] == 12 and v4["commission_bp"] == 1000
    prod = catalog_v4("version", "v4_product")
    assert prod["version"] == 4 and "v" not in prod and "team" not in prod
    assert {k: x for k, x in prod.items() if k != "version"} == {k: x for k, x in v4.items() if k not in ("v", "team")}
    # FR-SITE171: ступени Workforce в каталоге — {tiers: [{employees, platform_cents, currency}], default_employees}, больше последней — contact
    team = v4["team"]     # вид каталога продукта andre-ai-strategy c97c120
    assert [(x["employees"], x["platform_cents"], x["currency"], x["per_employee_cents"], x["contact"]) for x in team["tiers"][:-1]] == \
        [(x["employees"], x["price"]["usd"], "usd", x["per_unit"]["usd"], False) for x in prog["team"]["tiers"]]
    assert team["tiers"][-1]["contact"] is True and team["tiers"][-1]["employees"] == 1001 and team["default_employees"] == 10
    assert (team["from"], team["text"], team["name"]) == (True, "от $19 в месяц", "Нейроний Workforce") and team["hint"].startswith("1 рабочая сила")
    assert team["addon"] == {"unit_cents": 1000, "units": [1, 3, 10], "currency": "usd", "period": "current_month"}
    assert team["steps"] == list(range(1, 11)) + list(range(20, 101, 10)) + list(range(150, 1001, 50)) and team["max"] == 1000, "ред. 7: шаги"
    assert not {"any", "min", "step"} & set(team), "ред. 7 (39fdb26): полей any/min/step в каталоге нет"
    alt = catalog_v4("v", "v4_team")["team"]
    assert alt["default_employees"] == 20 and [x["employees"] for x in alt["tiers"]] == [5, 20, 50, 51] and alt["tiers"][-1]["contact"] is True
    assert alt["addon"]["unit_cents"] == 1200 and alt["tiers"][1]["per_employee_cents"] == 995
    old = catalog_v3()
    assert old.get("v") != 4 and old.get("version") != 4
    st = ApiStub(origins=["http://site.test"])
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    url = st.url + "/api/pricing/catalog"
    try:
        assert st.catalog_mode == "v3", "по умолчанию — как продукт без PRICING_V4"
        for mode, want in (("v4", v4), ("v4_product", prod), ("v3", old), ("v4_team", catalog_v4("v", "v4_team"))):
            st.reset("ok", "ok", mode)
            r = opener.open(urllib.request.Request(url, headers={"Origin": "http://site.test", "Cookie": "sid=x"}), timeout=5)
            assert r.status == 200 and r.headers.get("Access-Control-Allow-Origin") == "http://site.test", mode
            assert json.loads(r.read()) == want, mode
            assert st.catalogs == [("/api/pricing/catalog", "http://site.test", "sid=x")] and st.seen == [], (mode, st.catalogs, st.seen)
        r = opener.open(urllib.request.Request(url, headers={"Origin": "http://evil.test"}), timeout=5)
        assert r.headers.get("Access-Control-Allow-Origin") is None, "чужому адресу CORS не открыт"
        r = opener.open(urllib.request.Request(url, method="OPTIONS", headers={"Origin": "http://site.test", "Access-Control-Request-Method": "GET"}),
                        timeout=5)
        assert r.status == 204 and r.headers.get("Access-Control-Allow-Origin") == "http://site.test"
        for mode, code in (("off", 404), ("error", 500)):
            st.reset("ok", "ok", mode)
            try:
                opener.open(urllib.request.Request(url, headers={"Origin": "http://site.test"}), timeout=5)
                raise AssertionError("%s: ответ без ошибки" % mode)
            except urllib.error.HTTPError as e:
                assert e.code == code, (mode, e.code)
    finally:
        st.stop()


def test_application_drops_the_rate_under_catalog_v4():
    """FR-SITE164, NFR-SITE121: страница партнёров спрашивает каталог цен продукта (GET /api/pricing/catalog тем же запросом без кук, что и
    каталог партнёров, не дольше 3,5 с); каталог v4 (`v: 4` или `version: 4`) — поле «Ставка, $ в час» в заявке в партнёры прячется, не
    проверяется и не уходит ни в продукт (JSON и форма с CV), ни в письмо; нет ответа, сбой, прежний каталог — поле как прежде."""
    js = _read("partners/partners.js")
    for line in ("function catalogV4(j) { return !!j && typeof j === 'object' && (Number(j.v) === 4 || Number(j.version) === 4); }",
                 "product('/api/pricing/catalog', { method: 'GET', headers: { 'Accept': 'application/json' } }, API_WAIT)",
                 ".then(function (j) { if (catalogV4(j)) { V4 = true; API.v4 = true; rateField(); } }, function () {});",
                 "lab.hidden = V4;",
                 "if (V4) { f.removeAttribute('required'); f.removeAttribute('aria-invalid'); $('#app-rate-err').hidden = true; } else f.setAttribute('required', '');",
                 "if (!V4) checks.push([rt, rt.value !== '' && isFinite(rate) && Math.floor(rate) === rate && rate >= RATE_MIN && rate <= RATE_MAX]);",
                 "if (V4) { delete body.rate_usd; delete payload.rate_usd; }",
                 "opt.credentials = 'omit'; opt.mode = 'cors'; if (ctl) opt.signal = ctl.signal;",
                 "var API_WAIT = 3500, POST_WAIT = 8000;",
                 "readCatalog();                // FR-SITE164"):
        assert line in js, line
    html = _html()
    assert re.search(r'<label class="fld"[^>]*>(?:(?!</label>).)*id="app-rate"', html, re.S), "поле ставки — в своей подписи .fld"
    assert 'id="app-rate-err"' in html


def test_academy_step_leads_to_the_course():
    """FR-SITE134: своей страницы у Академии нет — шаг ведёт на курс для будущих
    ИИ-консультантов на языке посетителя, полным адресом."""
    html = _html()
    a = re.search(r'<a class="link" id="academy" href="([^"]+)" data-href-ru="([^"]+)" data-href-en="([^"]+)">', html)
    assert a and a.groups() == ("https://andre.technology/automation_ru/", "https://andre.technology/automation_ru/",
                                "https://andre.technology/automation/")
    assert os.path.isfile(os.path.join(_ROOT, "automation_ru/index.html")) and os.path.isfile(os.path.join(_ROOT, "automation/index.html"))
    assert "будущих ИИ-консультантов" in _read("automation_ru/index.html")


# ── FR-SITE124/133/136: LinkedIn и формы ────────────────────────────────────

def test_linkedin_is_required_and_opens_in_a_new_tab():
    """FR-SITE124: LinkedIn обязателен; открывается в новой вкладке с rel=noopener."""
    js = _js()
    assert "if (typeof p.linkedin !== 'string' || !IN_RE.test(p.linkedin)) return 'linkedin';" in js
    assert "'\" target=\"_blank\" rel=\"noopener\" aria-label=\"' + esc(fmt(tx('c.in'), { s: L(p.name) }))" in js
    assert all(p["linkedin"].startswith("https://www.linkedin.com/in/") for p in _data())


def test_forms_post_to_formsubmit_like_the_main_page():
    """FR-SITE133/136: тот же канал, что у заявок главной — FormSubmit на
    admin@andre.technology, ловушка _honey, очередь ait_lead_queue при сбое сети;
    в заявке консультанту — slug партнёра."""
    js, html, main = _js(), _html(), _read("index.html")
    assert "var ENDPOINT = '%s';" % ENDPOINT in js and "var LEAD_ENDPOINT = '%s';" % ENDPOINT in main
    assert "headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }" in js
    assert "sget('ait_lead_queue')" in js and "sget('ait_lead_queue')" in main
    assert "_template: 'table', _captcha: 'false'" in js
    assert html.count('name="_honey"') == 2
    assert "type: 'consultant_request'" in js and "partner: p.slug," in js
    assert "type: 'partner_application'" in js and "linkedin: inUrl" in js and "rate_usd: rate" in js
    for field in ("req-name", "req-email", "req-company", "req-msg", "app-name", "app-email", "app-in", "app-exp", "app-rate"):
        assert 'id="%s"' % field in html, field


# ── FR-SITE139: языки ───────────────────────────────────────────────────────

def test_i18n_covers_both_languages():
    """FR-SITE139: у каждого текста разметки есть английский; строки скрипта — на обоих
    языках; подписи отраслей, языков и услуг из данных — тоже."""
    html, i18n = _html(), _i18n()
    en, ru = i18n["en"], i18n["ru"]
    static = set(re.findall(r'data-i18n(?:-ph|-aria)?="([^"]+)"', html))
    assert static and not sorted(static - set(en)), "нет английского для %s" % sorted(static - set(en))
    assert not sorted(set(ru) - set(en)), sorted(set(ru) - set(en))
    orphans = sorted(set(en) - static - set(ru))
    assert not orphans, "английские строки без места на странице: %s" % orphans
    for k, v in list(en.items()) + list(ru.items()):
        assert v not in ("", []), k
        if isinstance(v, list) and k in ("found", "reviews", "projects"):
            assert len(v) == 3 and all("%n" in x for x in v), k
    assert len(en["months"]) == len(ru["months"]) == 12
    for p in _data():
        for k in p["industries"]:
            assert "ind." + k in en and "ind." + k in ru
        for k in p["languages"]:
            assert "lng." + k in en and "lng." + k in ru
        for k in p["services"]:
            assert all(x + k in en and x + k in ru for x in ("svc.", "svcl.", "sd."))


def test_language_rule_is_the_main_page_rule():
    """FR-SITE139: ?lang= → ait_lang → язык браузера — как на главной."""
    html, main = _html(), _read("index.html")
    for line in ("try { l = localStorage.getItem('ait_lang'); } catch (e) {}",
                 "var q = (location.search.match(/[?&]lang=(ru|en)\\b/) || [])[1];",
                 "l = q || l || ((navigator.language || '').toLowerCase().indexOf('ru') === 0 ? 'ru' : 'en');"):
        assert line in html and line in main, line
    assert 'data-lang="en"' in html and 'data-lang="ru"' in html
    assert "sset('ait_lang', lang);" in _js()


# ── NFR-SITE106/108/109 ─────────────────────────────────────────────────────

def test_accessibility_markup():
    """NFR-SITE106: окна — role=dialog aria-modal с заголовком; у полей подписи; ошибки
    связаны с полями; «Найдено» — status; первая ссылка — к каталогу."""
    html = _html()
    assert html.index('<a class="skip" href="#catalog"') < html.index("<header")
    for dlg, head in (("profile", "pf-name"), ("req", "req-h"), ("app", "app-h")):
        block = html[html.index('id="%s"' % dlg):]
        assert re.search(r'role="dialog" aria-modal="true" aria-labelledby="%s"' % head, block[:400]), dlg
    for inp in re.findall(r'<input id="(\w+-\w+)"', html):
        if inp in ("req-company",):
            continue
        assert 'aria-describedby="%s-err"' % inp in html, inp
        assert 'id="%s-err"' % inp in html, inp
    assert '<label class="sr" for="q"' in html and 'role="status" aria-live="polite"' in html
    js = _js()
    assert "if (e.key === 'Escape' || e.key === 'Esc') { e.preventDefault(); closeTop(); return; }" in js
    assert "if (top && el !== top) el.setAttribute('inert', ''); else el.removeAttribute('inert');" in js
    assert "esc(fmt(tx('rating.sr'), { r: rateTxt(p.rating) }))" in js, "звёзды — ещё и текстом"


def test_reduced_motion_is_respected_in_css():
    """NFR-SITE108: при prefers-reduced-motion — без анимаций и плавной прокрутки,
    скрытое для появления видно сразу; без скрипта ничего не прячется."""
    css, html = _css(), _html()
    rm = css[css.index("@media (prefers-reduced-motion: reduce)"):]
    assert "html { scroll-behavior: auto; }" in rm and "html.rv-on .rv:not(.in) { opacity: 1; transform: none; }" in rm
    assert "animation-duration: 0.001s !important;" in rm and "transition-duration: 0.001s !important;" in rm
    assert "html.rv-on .rv:not(.in) { opacity: 0;" in css, "прячется только при работающем скрипте"
    assert "if (!window.__pjs) d.className = d.className.replace(/\\s*rv-on\\b/g, '');" in html, "страховка, если скрипт не загрузился"
    assert "var REDUCED = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);" in _js()


def test_js_syntax_and_escaping():
    """NFR-SITE109: partners.js — валидный JS (node --check, если node есть); всё из
    профиля выводится экранированным."""
    js = _js()
    node = shutil.which("node")
    if node:
        r = subprocess.run([node, "--check", os.path.join(_ROOT, "partners/partners.js")], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
    assert "'use strict';" in js
    assert "function esc(s) { return String(s == null ? '' : s).replace(/[&<>\"']/g," in js
    assert "function nb(s) { return esc(s)." in js, "перенос по дефису — поверх экранирования"
    # всё, что вставляется как HTML из профиля, проходит через esc()/nb() — это проверяет test_render_partner_text_is_escaped


# ── FR-SITE143…148, NFR-SITE111…113: партнёры через продукт ────────────────

def test_product_address_is_one_constant_a_page_script_may_replace():
    """FR-SITE143, NFR-SITE112/113: адрес продукта — одна строка; подменить его может только
    скрипт страницы (window.AIT_API — стенд и тесты), а не адрес страницы; к продукту —
    без кук; ждём каталог 3,5 с, заявку 8 с."""
    js = _js()
    assert ("var PRODUCT_API = (typeof window.AIT_API === 'string' && /^https?:\\/\\/[^\\s\"'<>]+$/.test(window.AIT_API) ? window.AIT_API : "
            "'https://strategy.andre.technology').replace(/\\/+$/, '');") in js
    assert "var API_WAIT = 3500, POST_WAIT = 8000;" in js
    assert "opt.credentials = 'omit'; opt.mode = 'cors';" in js
    assert "if (ctl) ctl.abort(); reject(new Error('timeout'));" in js, "молчание дольше ожидания — сбой, запрос обрывается"
    assert "product('/api/partners/public?lang=' + state.lang," in js
    assert "'/api/partners/requests'" in js and "'/api/partners/applications'" in js
    assert js.count("AIT_API") == 4, "адрес продукта нигде больше не берётся (три — в строке PRODUCT_API, одно — в пояснении)"
    assert "location.search" not in js[js.index("var PRODUCT_API"):js.index("var API_WAIT")]


def test_catalog_order_is_product_then_file_then_inline_copy():
    """FR-SITE143, NFR-SITE111: сначала продукт, затем partners.json, затем встроенная копия;
    пустой список продукта — примеры; на file:// продукт не спрашиваем."""
    js = _js()
    load = js[js.index("function load(cb) {"):js.index("/* ---------- адрес: фильтры")]
    assert "if (api && api.some(function (p) { return !problem(p); })) { finish(api, 'api'); return; }" in load
    assert "if (file) finish(file, 'fetch'); else if (file === null) finish(inlineData(), 'inline');" in load
    assert "if (location.protocol === 'file:' || !window.fetch) { finish(inlineData(), 'inline'); return; }" in load
    assert "api = j && j.ok === true && Array.isArray(j.partners) ? j.partners : null;" in load
    assert load.index("if (location.protocol === 'file:'") < load.index("product('/api/partners/public"), "на file:// — ни одного запроса"
    assert "}, API_WAIT);" in load, "общее ожидание — 3,5 с, как у partners.json прежде"


def test_request_and_application_bodies_follow_the_contract():
    """FR-SITE144/145: в продукт — ровно поля договорённости §3; письмо FormSubmit — прежнее;
    у примера профиля — сразу письмо."""
    js = _js()
    assert ("var body = p.example ? null : { partner_slug: p.slug, name: n.value.trim(), email: em.value.trim(), company: company, "
            "message: msg, lang: state.lang };") in js
    assert ("var body = { name: n.value.trim(), email: em.value.trim(), linkedin: inUrl, experience: ex.value.trim(), "
            "rate_usd: rate, lang: state.lang };") in js
    assert "headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(body) }, POST_WAIT)" in js
    assert "if (j && j.ok === false) throw new Error('not accepted'); return 'product';" in js
    # FR-SITE157 (ред.): с CV — сначала форма multipart, не принял — та же заявка JSON; дальше, как прежде, письмо и очередь
    assert "(file ? toProductForm(path, body, file).catch(function () { return toProduct(path, body); }) : toProduct(path, body))" in js
    assert (".catch(function () { return send(payload).then(function () { return 'mail'; }, "
            "function () { queue(payload); return 'queue'; }); })") in js, "продукт не принял — письмо, письмо не ушло — очередь"
    assert "fd.append('cv', file, file.name);" in js and "for (k in body) if (own(body, k)) fd.append(k, String(body[k]));" in js
    assert "company: company || '—', message: msg || '—'" in js, "письмо FormSubmit — как прежде"


def test_application_stage_is_shown_only_when_the_product_accepted():
    """FR-SITE146: «Заявка принята — следующий шаг: Академия; письмо придёт на …» — только если
    заявку принял продукт; ушла письмом — прежний текст."""
    js, html, i18n = _js(), _html(), _i18n()
    assert "function (via) { appStage = via === 'product' ? body.email : ''; stageUI(); }" in js
    assert "st.innerHTML = appStage ? fmt(esc(tx('app.stage')), { email: '<b>' + esc(appStage) + '</b>' }) : '';" in js
    assert '<p class="m-sub" id="app-ok-p" data-i18n="app.ok.p">' in html and '<p class="m-sub" id="app-stage" hidden></p>' in html
    assert i18n["ru"]["app.stage"] == "Следующий шаг — Академия. Письмо придёт на %email"
    assert i18n["en"]["app.stage"] == "Next step — the Academy. An email is on its way to %email"
    assert "if (appStage) stageUI();" in js, "смена языка переписывает и ступень"


def test_promo_code_is_optional_and_has_the_product_format():
    """FR-SITE147: promo_code — необязательное поле профиля, вид — как у кода партнёра в продукте
    (4–32 знака: латиница, цифры, «_», «-»); у примеров кода нет — ссылка с вымышленным кодом
    в продукте не сработала бы."""
    from tools import build_partners
    data = _data()
    assert not any("promo_code" in p for p in data), "примеры — без промокода"
    ok = json.loads(json.dumps(data[0]))
    for code in ("NIKA10", "nika_10-x", "A1B2", "X" * 32):
        ok["promo_code"] = code
        assert build_partners.validate([ok]) == [], code
    for code in ("x", "NIK", "NIKA 10", "-NIKA", "Ника10", 10, "X" * 33, ""):
        ok["promo_code"] = code
        assert any("promo_code" in e for e in build_partners.validate([ok])), code
    assert build_partners.PROMO_RE.pattern == "^[A-Za-z0-9][A-Za-z0-9_-]{3,31}$"
    assert "var PROMO_RE = /^[A-Za-z0-9][A-Za-z0-9_-]{3,31}$/;" in _js(), "та же проверка на странице"
    spec = _read("SPEC-SITE.md")
    assert "| `promo_code` | строка `^[A-Za-z0-9][A-Za-z0-9_-]{3,31}$` | нет |" in spec


def test_invite_link_is_the_main_page_with_code_and_partner():
    """FR-SITE148: «Пригласить клиента» — только у партнёра с промокодом; копирует
    https://andre.technology/?promo=<код>&partner=<slug> — главная понесёт их в продукт."""
    js, i18n = _js(), _i18n()
    assert "var SITE_HOME = 'https://andre.technology/';" in js
    assert "function inviteUrl(p) { return SITE_HOME + '?promo=' + encodeURIComponent(promoOf(p)) + '&partner=' + encodeURIComponent(p.slug); }" in js
    assert "(promoOf(p) ? '<button class=\"btn btn-ghost btn-invite\" type=\"button\" data-invite aria-describedby=\"pf-invite-d\">'" in js
    assert (i18n["ru"]["pf.invite"], i18n["en"]["pf.invite"]) == ("Пригласить клиента", "Invite a client")
    assert "%code" in i18n["ru"]["pf.invite.d"] and "%code" in i18n["en"]["pf.invite.d"]
    assert '<symbol id="i-invite" viewBox="0 0 24 24">' in _html()
    css = _css()
    assert ".pf-invite { flex: 1 1 100%;" in css and ".pf-act .btn-invite { flex: 1 1 100%; }" in css


def test_stub_speaks_the_product_contract():
    """NFR-SITE113: заглушка продукта отвечает форматом договорённости и открывает CORS только
    своим адресам — как продукт."""
    import urllib.request
    from api_stub import ApiStub
    st = ApiStub(origins=["http://site.test"], partners=_data()[:1])
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        r = opener.open(urllib.request.Request(st.url + "/api/partners/public?lang=ru", headers={"Origin": "http://site.test"}), timeout=5)
        assert r.status == 200 and r.headers.get("Access-Control-Allow-Origin") == "http://site.test"
        assert json.loads(r.read()) == {"ok": True, "partners": _data()[:1]}
        r = opener.open(urllib.request.Request(st.url + "/api/partners/public?lang=ru", headers={"Origin": "http://evil.test"}), timeout=5)
        assert r.headers.get("Access-Control-Allow-Origin") is None, "чужому адресу CORS не открыт"
        body = json.dumps({"name": "x"}).encode()
        r = opener.open(urllib.request.Request(st.url + "/api/partners/applications", data=body, method="POST",
                                               headers={"Content-Type": "application/json", "Origin": "http://site.test"}), timeout=5)
        assert r.status == 201 and json.loads(r.read()) == {"ok": True, "id": 1}
        assert st.posts("/api/partners/applications") == [{"name": "x"}]
    finally:
        st.stop()


# ── проверки в браузере ─────────────────────────────────────────────────────

class Skip(Exception):
    pass


_B = {}


def _skip(msg):
    if pytest is not None:
        pytest.skip(msg)
    raise Skip(msg)


def _env():
    """Браузер и оба адреса страницы — один раз на весь файл."""
    if "browser" in _B:
        return _B
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    import partners_check as C
    if not os.path.exists(C.CHROMIUM):
        _skip("нет Chromium: " + C.CHROMIUM)
    base, base2, site, sub, stop = C.servers()
    pw = C.playwright()          # один на процесс: в том же прогоне браузер нужен и test_site, и test_strategy
    browser = C.launch(pw)
    _B.update(C=C, pw=pw, browser=browser, site=site, sub=sub, stop=stop, base=base, base2=base2)

    def close():
        try:
            browser.close()
        finally:
            stop()
    atexit.register(close)
    return _B


def _page(size=(1440, 900), lang="ru", url=None, query="", **kw):
    e = _env()
    C = e["C"]
    ctx, pg = C.new_page(e["browser"], size, lang=lang, **kw)
    target = (url or e["sub"]) + (query or "")
    if lang and "lang=" not in target:
        target += ("&" if "?" in target else "?") + "lang=" + lang
    pg.goto(target, wait_until="load")
    C.wait_ready(pg)
    return ctx, pg


def _settle(pg):
    """Дождаться конца разовых анимаций (окно «въезжает» с масштабом 0,98 — мерить размеры рано)."""
    pg.evaluate("Promise.all(document.getAnimations().filter(a => a.effect && a.effect.getTiming().iterations !== Infinity)"
                ".map(a => a.finished.catch(() => null)))")


def _order(pg):
    return pg.evaluate("[...document.querySelectorAll('#grid .pc')].map(c => c.dataset.slug)")


def _clean(pg, what):
    assert not pg.errors, "%s: ошибки в консоли %s" % (what, pg.errors)
    assert not pg.bad, "%s: свои запросы с ошибкой %s" % (what, pg.bad)


SIZES = [(1440, 900), (390, 844)]


def test_render_default_order_best_to_worst():
    """FR-SITE121/122: компьютер и телефон, RU и EN — по умолчанию Ника, Лукас, Аружан;
    на компьютере первый ряд карточек начинается в первом окне."""
    for size in SIZES:
        for lang in ("ru", "en"):
            ctx, pg = _page(size, lang, touch=size[0] < 600)
            assert _order(pg) == BEST, (size, lang, _order(pg))
            assert pg.evaluate("window.AndrePartners.view()") == BEST
            found = pg.text_content(".found")
            assert ("3 консультанта" in found) if lang == "ru" else ("3 consultants found" in found), found
            top = pg.evaluate("document.querySelector('#grid .pc').getBoundingClientRect().top")
            if size[0] >= 1024:
                assert top < size[1] - 120, "карточки не видны в первом окне: %d" % top
            else:
                assert pg.evaluate("document.querySelector('#q').getBoundingClientRect().bottom") < size[1], "поиск — в первом окне"
            _clean(pg, "%s %s" % (size, lang))
            ctx.close()


def test_render_card_shows_every_field():
    """FR-SITE123/124: аватар с инициалами, имя, заголовок, бейджи, рейтинг, проекты,
    ставка, отрасли, услуги, место, языки, LinkedIn в новой вкладке."""
    ctx, pg = _page()
    card = pg.evaluate("""() => { const c = document.querySelector('#grid .pc[data-slug="example-nika-vetrova"]'), a = c.querySelector('.pc-in');
      return { ava: c.querySelector('.ava').textContent, name: c.querySelector('.pc-name').textContent, head: c.querySelector('.pc-head').textContent,
        badges: [...c.querySelectorAll('.bdg')].map(b => b.textContent), rating: c.querySelector('.rating').innerText, sr: c.querySelector('.rating .sr').textContent,
        fill: c.querySelector('.stars .fill').style.width, kv: c.querySelector('.kv').innerText, tags: [...c.querySelectorAll('.tags .tag')].map(t => t.textContent),
        meta: c.querySelector('.meta').innerText, href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'), label: a.getAttribute('aria-label'),
        link: c.querySelector('.pc-link').getAttribute('href') }; }""")
    assert card["ava"] == "НВ" and card["name"] == "Ника Ветрова" and card["head"].startswith("ИИ-трансформация ритейла")
    assert card["badges"] == ["Andre AI Certified", "Пример профиля"]
    assert "4,9" in card["rating"] and "32 отзыва" in card["rating"] and card["sr"] == "Рейтинг 4,9 из 5" and float(card["fill"].rstrip("%")) == 98
    assert "41" in card["kv"] and "$120" in card["kv"] and "/ч" in card["kv"]
    assert card["tags"] == ["Ритейл", "E-commerce", "Логистика"]
    for part in ("Проверка схем · Буткемп", "Лиссабон, Португалия · удалённо", "RU · EN"):
        assert part in card["meta"], part
    assert card["href"] == "https://www.linkedin.com/in/andre-ai-partner-example-1" and card["target"] == "_blank" and card["rel"] == "noopener"
    assert card["label"].startswith("LinkedIn — Ника Ветрова") and card["link"] == "?p=" + NIKA
    # LinkedIn в карточке — своя ссылка поверх растянутой ссылки профиля
    with pg.expect_popup() as pop:
        pg.click('#grid .pc[data-slug="%s"] .pc-in' % NIKA)
    pop.value.close()
    assert pg.evaluate("document.querySelector('#profile').hidden") is True, "клик по LinkedIn не открывает профиль"
    aru = pg.evaluate("document.querySelector('#grid .pc[data-slug=\"%s\"] .meta').innerText" % ARUZHAN)
    assert "Алматы, Казахстан · очно" in aru and "RU · KK · EN" in aru
    _clean(pg, "карточка")
    ctx.close()


def test_render_search_narrows_the_list():
    """FR-SITE125/128: поиск по имени, навыку, отрасли и тексту; без учёта регистра и
    «ё»; пусто — «Никого не нашли» и сброс."""
    for lang, cases in (("ru", (("бреннер", [LUKAS]), ("N8N", [NIKA]), ("клиник", [ARUZHAN]), ("ритейл", [NIKA]),
                                ("нейрони", [NIKA, LUKAS, ARUZHAN]), ("финансы берлин", [LUKAS]), ("удаленно", [NIKA, LUKAS]))),
                        ("en", (("brenner", [LUKAS]), ("retail", [NIKA]), ("Kazakh", [ARUZHAN]), ("bootcamp", [NIKA, LUKAS])))):
        ctx, pg = _page(lang=lang)
        for q, want in cases:
            pg.fill("#q", q)
            pg.press("#q", "Enter")
            assert _order(pg) == want, (lang, q, _order(pg))
        pg.fill("#q", "zzzz-nobody")
        pg.press("#q", "Enter")
        assert _order(pg) == [] and pg.is_visible("#empty") and pg.is_visible("#reset")
        pg.click("#empty-reset")
        assert _order(pg) == BEST and pg.input_value("#q") == "" and pg.is_hidden("#empty")
        _clean(pg, "поиск " + lang)
        ctx.close()


def _set_rate(pg, lo, hi):
    """Как рукой: бегунки не перескакивают друг через друга, поэтому сначала «от» — к началу, потом «до», потом «от»."""
    pg.evaluate("""([lo, hi]) => { const a = document.querySelector('#rmin'), b = document.querySelector('#rmax'),
        set = (el, v) => { el.value = v; el.dispatchEvent(new Event('input', {bubbles: true})); };
      set(a, 50); set(b, hi); set(a, lo); }""", [lo, hi])
    pg.wait_for_timeout(50)


def test_render_each_filter_works():
    """FR-SITE126: услуга, отрасль, язык, локация, ставка — каждый сужает список;
    фильтры складываются; «Сбросить фильтры» возвращает всё. Компьютер и телефон."""
    for size in SIZES:
        ctx, pg = _page(size, touch=size[0] < 600)
        if size[0] < 768:
            assert pg.is_hidden("#filters"), "на телефоне фильтры свёрнуты"
            pg.click("#ftoggle")
            assert pg.get_attribute("#ftoggle", "aria-expanded") == "true" and pg.is_visible("#filters")
        for svc, want in (("review", [NIKA, ARUZHAN]), ("bootcamp", [NIKA, LUKAS]), ("neuronium", [LUKAS, ARUZHAN]), ("", BEST)):
            pg.click(".chip:has(input[value='%s'])" % svc)
            assert _order(pg) == want, (size, svc, _order(pg))
        for sel, val, want in (("#ind", "manufacturing", [LUKAS]), ("#ind", "healthcare", [ARUZHAN]), ("#ind", "", BEST),
                               ("#lng", "kk", [ARUZHAN]), ("#lng", "de", [LUKAS]), ("#lng", "", BEST),
                               ("#loc", "remote", [NIKA, LUKAS]), ("#loc", "c:KZ", [ARUZHAN]), ("#loc", "c:PT", [NIKA]), ("#loc", "", BEST)):
            pg.select_option(sel, val)
            assert _order(pg) == want, (size, sel, val, _order(pg))
        opts = pg.evaluate("[...document.querySelectorAll('#loc option')].map(o => o.textContent)")
        assert opts == ["Любая локация", "Удалённо", "Германия", "Казахстан", "Португалия"], opts
        _set_rate(pg, 50, 100)
        assert _order(pg) == [ARUZHAN] and pg.inner_text("#rate-v") == "$50 — $100"
        _set_rate(pg, 250, 300)
        assert _order(pg) == [LUKAS] and pg.inner_text("#rate-v") == "$250 — $300+"
        _set_rate(pg, 100, 300)
        pg.click(".chip:has(input[value='review'])")
        assert _order(pg) == [NIKA], "фильтры складываются"
        if size[0] < 768:
            assert pg.inner_text("#fcount") == "2"
        pg.click("#reset")
        assert _order(pg) == BEST and pg.is_hidden("#reset")
        _clean(pg, "фильтры %s" % (size,))
        ctx.close()


def test_render_sort_changes_the_order():
    """FR-SITE127: по ставке вверх и вниз, по проектам; «Сначала лучшие» — обратно."""
    ctx, pg = _page()
    for val, want in (("rate_up", [ARUZHAN, NIKA, LUKAS]), ("rate_down", [LUKAS, NIKA, ARUZHAN]),
                      ("projects", [LUKAS, NIKA, ARUZHAN]), ("best", BEST)):
        pg.select_option("#sort", val)
        assert _order(pg) == want, (val, _order(pg))
        assert pg.is_visible("#rank") == (val == "best"), "пояснение порядка — только у «Сначала лучшие»"
    _clean(pg, "сортировка")
    ctx.close()


def test_render_filters_live_in_the_address():
    """FR-SITE129: фильтры и сортировка — в адресе (без новой записи в истории);
    заход по такому адресу их восстанавливает; чужие метки не теряются."""
    ctx, pg = _page(query="?utm_source=test")
    n0 = pg.evaluate("history.length")
    pg.click(".chip:has(input[value='review'])")
    pg.select_option("#sort", "rate_up")
    pg.fill("#q", "схем")
    pg.press("#q", "Enter")
    pg.wait_for_timeout(400)
    url = pg.url
    for part in ("utm_source=test", "svc=review", "sort=rate_up", "q=%D1%81%D1%85%D0%B5%D0%BC"):
        assert part in url, (part, url)
    assert pg.evaluate("history.length") == n0, "фильтры не плодят записи в истории"
    ctx.close()
    ctx, pg = _page(query="?svc=bootcamp&sort=rate_down&rate=100-300&ind=retail")
    assert _order(pg) == [NIKA], _order(pg)
    assert pg.input_value("#sort") == "rate_down" and pg.input_value("#ind") == "retail" and pg.inner_text("#rate-v") == "$100 — $300+"
    assert pg.evaluate("document.querySelector('#svc input[value=bootcamp]').checked")
    ctx.close()
    ctx, pg = _page(query="?ind=no-such-industry&sort=weird")
    assert _order(pg) == BEST and pg.input_value("#ind") == "" and pg.input_value("#sort") == "best"
    _clean(pg, "плохие параметры адреса")
    ctx.close()


def test_render_paging_scales_to_hundreds():
    """FR-SITE128, NFR-SITE109: 500 профилей — в DOM 12, автоподгрузка не больше трёх
    порций подряд, дальше «Показать ещё»; поиск по 500 — быстро."""
    base = _data()
    many = []
    for i in range(500):
        p = json.loads(json.dumps(base[i % 3]))
        p["slug"] = "gen-%03d" % i
        p["name"] = {"ru": "Партнёр %03d" % i, "en": "Partner %03d" % i}
        p["rate_usd"] = 50 + (i * 7) % 251
        p["rating"] = round(3.5 + (i % 15) / 10, 1)
        p["reviews_count"] = 3 + i % 40
        p["projects"] = i % 60
        many.append(p)
    e = _env()
    ctx, pg = e["C"].new_page(e["browser"], (1440, 900), lang="ru")
    pg.route("**/partners.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(many, ensure_ascii=False)))
    pg.goto(e["sub"] + "?lang=ru", wait_until="load")
    e["C"].wait_ready(pg)
    assert pg.evaluate("window.AndrePartners.source") == "fetch"
    assert pg.evaluate("document.querySelectorAll('#grid .pc').length") == 12
    assert "500" in pg.inner_text("#found")
    assert pg.text_content("#more") == "Показать ещё · 488"
    for _ in range(8):
        pg.evaluate("document.querySelector('#sentinel').scrollIntoView({block: 'end'})")
        pg.wait_for_timeout(250)
    n = pg.evaluate("document.querySelectorAll('#grid .pc').length")
    assert n == 48, "автоподгрузка — не больше трёх порций подряд: %d" % n
    pg.click("#more")
    assert pg.evaluate("document.querySelectorAll('#grid .pc').length") >= 60
    assert pg.evaluate("document.activeElement.closest('.pc').dataset.slug") == pg.evaluate("window.AndrePartners.view()[48]"), \
        "фокус — на первой новой карточке"
    t = pg.evaluate("""() => { const q = document.querySelector('#q'), t0 = performance.now(); q.value = 'партнёр 123';
      q.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', bubbles: true})); return performance.now() - t0; }""")
    assert t < 150, "поиск по 500 профилям занял %.0f мс" % t
    assert pg.evaluate("window.AndrePartners.view()") == ["gen-123"]
    _clean(pg, "500 профилей")
    ctx.close()


def test_render_card_opens_by_click_and_back_closes_it():
    """FR-SITE130/131, NFR-SITE106: клик открывает профиль поверх каталога с адресом
    ?p=<slug>; в нём все разделы; «Назад» закрывает, фокус — на карточке; Esc и
    крестик тоже закрывают. Компьютер и телефон, RU и EN."""
    for size in SIZES:
        for lang in ("ru", "en"):
            ctx, pg = _page(size, lang, touch=size[0] < 600)
            n0 = pg.evaluate("history.length")
            pg.click('#grid .pc[data-slug="%s"]' % LUKAS)
            pg.wait_for_selector("#profile:not([hidden])")
            assert "p=" + LUKAS in pg.url and pg.evaluate("history.length") == n0 + 1
            assert pg.title() == ("Лукас Бреннер — Партнёры Andre AI" if lang == "ru" else "Lukas Brenner — Andre AI Partners")
            heads = pg.evaluate("[...document.querySelectorAll('#profile .pf-h')].map(h => h.textContent)")
            want = (["О консультанте", "Услуги и цены", "Отзывы", "Навыки", "Отрасли", "Языки", "Сертификаты"] if lang == "ru" else
                    ["About", "Services and prices", "Reviews", "Skills", "Industries", "Languages", "Certificates"])
            assert heads == want, heads
            body = pg.text_content("#profile")
            for part in (("Пример профиля: человек, отзывы", "Выбрать консультанта", "LinkedIn", "Andre AI Certified Consultant", "В каталоге с февраля 2026",
                          "Берлин, Германия · удалённо", "Немецкий, Английский, Русский", "Маркус Л., финансовый директор", "3 ноября 2026")
                         if lang == "ru" else
                         ("Example profile: the person, the reviews", "Choose this consultant", "In the catalog since February 2026",
                          "Berlin, Germany · remote", "German, English, Russian", "Markus L., CFO", "November 3, 2026")):
                assert part in body, (lang, part)
            assert pg.evaluate("document.activeElement.closest('#profile') !== null"), "фокус — в окне"
            assert pg.evaluate("document.querySelector('main').inert") is True, "каталог под окном неактивен"
            pg.go_back()
            pg.wait_for_selector("#profile", state="hidden")
            assert "p=" not in pg.url and pg.evaluate("document.activeElement.dataset.open") == LUKAS
            assert pg.title() in ("Партнёры Andre AI — консультанты по ИИ-трансформации", "Andre AI Partners — AI transformation consultants")
            # Esc и крестик
            pg.click('#grid .pc[data-slug="%s"]' % NIKA)
            pg.wait_for_selector("#profile:not([hidden])")
            pg.keyboard.press("Escape")
            pg.wait_for_selector("#profile", state="hidden")
            assert "p=" not in pg.url
            pg.click('#grid .pc[data-slug="%s"]' % ARUZHAN)
            pg.click("#profile .dlg-x")
            pg.wait_for_selector("#profile", state="hidden")
            assert pg.evaluate("document.activeElement.dataset.open") == ARUZHAN
            _clean(pg, "профиль %s %s" % (size, lang))
            ctx.close()


def test_render_card_opens_by_direct_address():
    """FR-SITE130: заход по ?p=<slug> — профиль поверх каталога; «Назад» закрывает его и
    оставляет каталог; неизвестный slug — просто каталог. На обоих адресах."""
    e = _env()
    for url in (e["sub"], e["site"]):
        ctx, pg = _page(url=url, query="?p=" + ARUZHAN)
        pg.wait_for_selector("#profile:not([hidden])")
        assert pg.text_content("#pf-name") == "Аружан Сейтова" and "p=" + ARUZHAN in pg.url
        pg.go_back()
        pg.wait_for_selector("#profile", state="hidden")
        assert "p=" not in pg.url and _order(pg) == BEST, "«Назад» закрыл профиль и остался в каталоге"
        assert pg.evaluate("document.activeElement.dataset.open") == ARUZHAN
        _clean(pg, "прямой заход " + url)
        ctx.close()
    ctx, pg = _page(query="?p=no-such-partner")
    assert pg.is_hidden("#profile") and "p=" not in pg.url and _order(pg) == BEST
    ctx.close()


def test_render_prices_in_the_card_follow_the_policy():
    """FR-SITE132: в профиле цены — по формуле политики для ставки партнёра; функции
    страницы дают контрольные примеры политики."""
    ctx, pg = _page()
    P = pg.evaluate("""() => { const P = window.AndrePartners.pricing;
      return { r50: P.review(50, 10), r50one: P.review(50, 1), r50five: P.review(50, 5), b50: P.bootcamp(50), r200: P.review(200, 10), b200: P.bootcamp(200),
        promo: P.promo(50000) }; }""")
    assert P["r50"] == {"client": 7143, "consultant": 5000, "andre": 2143}
    assert P["r50one"]["client"] == 714 and P["r50five"]["client"] == 3571
    assert P["b50"] == {"client": 85714, "consultant": 60000, "andre": 25714, "month": 28571}
    assert P["r200"]["client"] == 28571 and P["b200"]["client"] == 342857 and P["b200"]["andre"] == 102857
    assert P["promo"] == {"discount": 5000, "client": 45000, "commission": 4500, "andre": 40500}
    for p in _data():
        pg.click('#grid .pc[data-slug="%s"]' % p["slug"])
        pg.wait_for_selector("#profile:not([hidden])")
        want = _policy(p["rate_usd"])
        got = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#profile .sv')].map(s => [s.dataset.svc, s.querySelector('.sv-p').textContent]))")
        assert set(got) == set(p["services"]), got
        if "review" in got:
            assert pg.get_attribute('#profile .sv[data-svc=review] [data-price]', "data-price") == str(want["review"])
            assert "за 10 схем" in got["review"] and "за схему" in got["review"]
        if "bootcamp" in got:
            assert pg.get_attribute('#profile .sv[data-svc=bootcamp] [data-price]', "data-price") == str(want["boot"])
            assert "за 3 месяца" in got["bootcamp"] and "в месяц" in got["bootcamp"]
        if "neuronium" in got:
            assert got["neuronium"].startswith("По смете")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#profile", state="hidden")
    pg.click('#grid .pc[data-slug="%s"]' % NIKA)
    txt = pg.inner_text("#profile .svcs")
    assert "$171,43" in txt and "$17,14 за схему" in txt and "$2 057,14" in txt and "$685,71" in txt
    ctx.close()
    ctx, pg = _page(lang="en", query="?p=" + NIKA)
    txt = pg.inner_text("#profile .svcs")
    assert "$171.43" in txt and "$2,057.14" in txt and "for 3 months" in txt
    ctx.close()


def _capture_formsubmit(pg):
    sent = []

    def handle(route):
        sent.append(json.loads(route.request.post_data or "{}"))
        route.fulfill(status=200, content_type="application/json", body='{"success":"true"}')
    pg.route(ENDPOINT, handle)
    return sent


def test_render_request_form_validates_and_sends_the_slug():
    """FR-SITE133: «Выбрать консультанта» → форма; пустые поля — подсказки и ничего не
    уходит; верные — заявка на FormSubmit со slug партнёра; Esc закрывает только форму."""
    for size in SIZES:
        ctx, pg = _page(size, touch=size[0] < 600)
        sent = _capture_formsubmit(pg)
        pg.click('#grid .pc[data-slug="%s"]' % LUKAS)
        pg.click("#profile [data-choose]")
        pg.wait_for_selector("#req:not([hidden])")
        assert pg.evaluate("document.activeElement.id") == "req-name"
        assert pg.inner_text("#req-sub") == "Лукас Бреннер · ставка $300/ч" and pg.is_visible("#req-ex")
        pg.click("#req-btn")
        assert pg.is_visible("#req-name-err") and pg.is_visible("#req-email-err") and not sent
        assert pg.get_attribute("#req-name", "aria-invalid") == "true" and pg.evaluate("document.activeElement.id") == "req-name"
        pg.fill("#req-name", "Тест Тестов")
        pg.fill("#req-email", "not-an-email")
        pg.click("#req-btn")
        assert pg.is_hidden("#req-name-err") and pg.is_visible("#req-email-err") and not sent
        pg.fill("#req-email", "test@example.com")
        pg.fill("#req-company", "Тест и Ко")
        pg.fill("#req-msg", "Нужен буткемп для отдела продаж")
        pg.click("#req-btn")
        pg.wait_for_selector("#req-done:not([hidden])")
        assert len(sent) == 1
        s = sent[0]
        assert s["partner"] == LUKAS and s["partner_rate_usd"] == 300 and s["partner_example"] is True and s["type"] == "consultant_request"
        assert (s["name"], s["email"], s["company"], s["message"]) == ("Тест Тестов", "test@example.com", "Тест и Ко", "Нужен буткемп для отдела продаж")
        assert s["_subject"] == "Consultant request — partners.andre.technology" and s["_captcha"] == "false" and s["lang"] == "ru"
        assert "p=" + LUKAS in s["page"]
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#req", state="hidden")
        assert pg.is_visible("#profile"), "Esc закрывает верхнее окно — заявку, профиль остаётся"
        assert pg.evaluate("document.activeElement.hasAttribute('data-choose')"), "фокус вернулся на «Выбрать консультанта»"
        _clean(pg, "заявка консультанту %s" % (size,))
        ctx.close()


def test_render_become_a_partner():
    """FR-SITE134, FR-SITE158 (ред. 9) в Chromium: три шага, Академия — курс на языке посетителя; заработок — выплата по уровню ($30 …
    $100 за 10 ИИ-сотрудников) и комиссия; калькулятор по уровням program.json: Junior — $50 / $30, Lead — $150 / $80, Chief — $190 / $100;
    строка комиссии — подписка $99 / $9,90; на английском — тем же смыслом."""
    from tools import build_partners as BP
    prog = BP.load_program()
    for lang in ("ru", "en"):
        ctx, pg = _page(lang=lang)
        pg.evaluate("document.querySelector('#become').scrollIntoView()")
        steps = pg.evaluate("[...document.querySelectorAll('#steps .step h3')].map(h => h.textContent)")
        assert steps == (["Пройдите Академию Andre AI", "Получите сертификат", "Пройдите собеседование"] if lang == "ru" else
                         ["Complete the Andre AI Academy", "Get certified", "Pass the interview"]), steps
        big = pg.inner_text("#earn-big")
        assert "$30" in big and "$100" in big and "€" not in big, big
        assert pg.get_attribute("#academy", "href") == ("https://andre.technology/automation_ru/" if lang == "ru" else "https://andre.technology/automation/")
        rows = lambda: pg.evaluate("[...document.querySelectorAll('.calc-row dd')].map(d => [...d.children].map(x => x.textContent))")  # noqa: E731
        for i in (5, 0, 7, 3):
            if i != 5:
                pg.evaluate("(v) => { const r = document.querySelector('#calc-lv'); r.value = v; r.dispatchEvent(new Event('input')); }", i)
            lv = prog["levels"][i]
            assert pg.text_content("#calc-v") == lv["name"]
            assert rows() == [[BP.money(lv["client10"], lang), BP.money(lv["payout10"], lang)], ["$99", "$9.90" if lang == "en" else "$9,90"]], (lang, i, rows())
            assert lv["name"] in pg.get_attribute("#calc-lv", "aria-valuetext")
        _clean(pg, "как стать партнёром " + lang)
        ctx.close()


def test_render_guide_reads_on_the_phone():
    """NFR-SITE115 в Chromium: 390×844 и 1440×900, RU и EN — руководство без прокрутки страницы вбок: каждая таблица не шире своей
    колонки; на телефоне текстовые таблицы (что оплачивает клиент, уровни, комиссия) — строками, у каждой ячейки подпись столбца на
    языке страницы; числовые (цены, пример) — таблицей во всю ширину; всё, что нажимают, — не меньше 44 px."""
    for size in SIZES:
        for lang in ("ru", "en"):
            ctx, pg = _page(size, lang, touch=size[0] < 600)
            pg.evaluate("document.querySelector('#program').scrollIntoView()")
            pg.wait_for_timeout(300)
            got = pg.evaluate("""() => { const de = document.documentElement;
              return { doc: de.scrollWidth - de.clientWidth,
                tables: [...document.querySelectorAll('#program .gt')].map(t => [t.className, t.getBoundingClientRect().width - t.parentNode.clientWidth, t.scrollWidth - t.clientWidth]),
                stacked: [...document.querySelectorAll('#program .gt-lv, #program .gt-com, #program .gt-pay')].map(t => getComputedStyle(t).display),
                labels: [...document.querySelectorAll('#program .gt-lv td, #program .gt-com td, #program .gt-pay td')].map(td => td.getAttribute('data-l')),
                head: document.querySelector('#program .gt-lv thead th:nth-child(2)').textContent,
                taps: [...document.querySelectorAll('#program a[href], #program button')].map(e => Math.round(e.getBoundingClientRect().height)) }; }""")
            assert got["doc"] <= 0, (size, lang, got["doc"])
            assert all(w <= 1 and sw <= 1 for _c, w, sw in got["tables"]), (size, lang, got["tables"])
            assert got["stacked"] == (["block"] * 3 if size[0] < 600 else ["table"] * 3), (size, lang, got["stacked"])
            assert all(got["labels"]) and got["head"] in got["labels"], (size, lang, got["labels"][:4])
            assert got["head"] == ("Работа консультанта" if lang == "ru" else "What the consultant does")
            assert min(got["taps"]) >= 44, (size, lang, got["taps"])
            _clean(pg, "руководство %s %s" % (size, lang))
            ctx.close()


def test_render_guide_amounts_follow_the_language():
    """NFR-SITE114, FR-SITE176 (ред. 9) в Chromium: суммы руководства — из program.json на языке страницы, в долларах и за ИИ-сотрудника:
    «$5,00», «$50,00», «$1 600», «$2 376» по-русски и «$5.00», «$50.00», «$1,600», «$2,376» по-английски; EN | RU переписывает их на месте."""
    ctx, pg = _page(lang="en")
    row = lambda: pg.evaluate("[...document.querySelectorAll('#g-prices .gt-prices tbody tr')][0].innerText.split('\\t').map(x => x.trim())")  # noqa: E731
    assert row() == ["Junior", "$5.00", "$50.00", "$30.00"], row()
    lead = pg.inner_text("#g-referral")
    assert "$1,600" in lead and "$2,376" in lead and "$80" in lead and "€" not in lead, lead
    assert "$86.00" in pg.inner_text("#g-prices .gt-ex") and "$99" in pg.inner_text("#g-prices .g-starter")
    pg.click(".lang button[data-lang=ru]")
    assert row() == ["Junior", "$5,00", "$50,00", "$30,00"], row()
    lead = pg.inner_text("#g-referral").replace(" ", " ")
    assert "$1 600" in lead and "$2 376" in lead and "€" not in lead, lead
    _clean(pg, "суммы руководства")
    ctx.close()


def test_render_guide_cta_opens_the_application():
    """FR-SITE157 в Chromium: «Стать партнёром» в конце руководства открывает существующую заявку в партнёры (имя, почта,
    LinkedIn, опыт, ставка — продукт принимает её с CV и LinkedIn), фокус — в форме, закрытие возвращает его на кнопку."""
    ctx, pg = _page((390, 844), touch=True)
    pg.evaluate("document.querySelector('#apply-g').scrollIntoView({block: 'center'})")
    pg.click("#apply-g")
    pg.wait_for_selector("#app:not([hidden])")
    assert pg.evaluate("document.activeElement.id") == "app-name"
    for f in ("app-name", "app-email", "app-in", "app-exp", "app-rate"):
        assert pg.is_visible("#" + f), f
    pg.keyboard.press("Escape")
    pg.wait_for_selector("#app", state="hidden")
    assert pg.evaluate("document.activeElement.id") == "apply-g"
    _clean(pg, "заявка из руководства")
    ctx.close()


def test_render_application_sends_the_cv_to_the_product():
    """FR-SITE157 в Chromium: к заявке в партнёры можно приложить CV (PDF или DOCX до 10 МБ) — заявка уходит в продукт формой
    multipart с теми же полями договорённости и файлом в поле cv; неверный файл — подсказка у поля, ничего не уходит; продукт без
    приёма файлов — та же заявка без файла (JSON), ступень та же; без CV — JSON, как прежде."""
    st = _stub()
    fields = {"name": "Мария Пример", "email": "maria@example.com", "linkedin": "https://linkedin.com/in/maria-example",
              "experience": "Пять лет в операционном консалтинге, BPMN, n8n", "rate_usd": "150", "lang": "ru"}
    for mode in ("ok", "nomultipart"):
        st.reset("empty", mode)
        ctx, pg = _api_page((390, 844), touch=True)
        sent = _capture_formsubmit(pg)
        pg.evaluate("document.querySelector('#become').scrollIntoView()")
        pg.click("#apply")
        pg.wait_for_selector("#app:not([hidden])")
        for f, v in (("name", fields["name"]), ("email", fields["email"]), ("in", "linkedin.com/in/maria-example"), ("exp", fields["experience"]), ("rate", "150")):
            pg.fill("#app-" + f, v)
        pg.set_input_files("#app-cv", files=[{"name": "cv.txt", "mimeType": "text/plain", "buffer": b"plain text"}])
        pg.click("#app-btn")
        assert pg.is_visible("#app-cv-err") and pg.evaluate("document.activeElement.id") == "app-cv" and not st.posts("/api/partners/applications")
        pg.set_input_files("#app-cv", files=[{"name": "maria-cv.pdf", "mimeType": "application/pdf", "buffer": b"%PDF-1.4 example"}])
        pg.click("#app-btn")
        pg.wait_for_selector("#app-done:not([hidden])", timeout=15000)
        got = st.posts("/api/partners/applications")
        cv = {"filename": "maria-cv.pdf", "size": 16, "type": "application/pdf"}
        if mode == "ok":
            assert got == [dict(fields, cv=cv)], got
        else:
            assert got == [dict(fields, cv=cv), dict(fields, rate_usd=150)], got     # форма с файлом — 400, та же заявка JSON — принята
        assert sent == [] and pg.is_visible("#app-stage"), (sent, mode)
        if mode == "ok":
            _clean(pg, "заявка с CV")
        else:   # отказ продукта на форму с файлом — ожидаемый 400 самого запроса, других ошибок нет
            assert not _page_errors(pg) and all("/api/partners/applications" in b for b in pg.bad), (pg.errors, pg.bad)
        ctx.close()


def test_render_application_follows_the_product_catalog():
    """FR-SITE164, NFR-SITE121 в Chromium: каталог цен продукта v4 (`v: 4` и `version: 4`) — поля «Ставка, $ в час» в заявке в партнёры нет,
    заявка проходит без него, ставка не уходит ни в продукт (JSON и форма с CV), ни в письмо FormSubmit (продукт не принял); прежний каталог,
    нет каталога (404), сбой — поле на месте и обязательно, как прежде (FR-SITE145): без ставки — подсказка у поля, ничего не уходит."""
    st = _stub()
    fields = {"name": "Мария Пример", "email": "maria@example.com", "linkedin": "https://linkedin.com/in/maria-example",
              "experience": "Пять лет в операционном консалтинге, BPMN, n8n"}

    def opened(mode, size=(1440, 900), lang="ru", post="ok"):
        st.reset("empty", post, mode)
        ctx, pg = _api_page(size, lang, touch=size[0] < 600)
        sent = _capture_formsubmit(pg)
        if mode.startswith("v4"):
            pg.wait_for_function("window.AndrePartners.v4 === true", timeout=8000)
        else:
            for _ in range(80):
                if st.catalogs:
                    break
                pg.wait_for_timeout(100)
            pg.wait_for_timeout(500)
            assert pg.evaluate("window.AndrePartners.v4") is False, mode
        pg.evaluate("document.querySelector('#become').scrollIntoView()")
        pg.click("#apply")
        pg.wait_for_selector("#app:not([hidden])")
        for f, v in (("name", fields["name"]), ("email", fields["email"]), ("in", "linkedin.com/in/maria-example"), ("exp", fields["experience"])):
            pg.fill("#app-" + f, v)
        return ctx, pg, sent

    for mode in ("v4", "v4_product", "v3", "off", "error"):
        v4 = mode.startswith("v4")
        for size, lang in (((390, 844), "ru"), ((1440, 900), "en")):
            ctx, pg, sent = opened(mode, size, lang)
            assert pg.is_visible("#app-rate") is not v4, (mode, lang)
            assert pg.evaluate("document.querySelector('#app-rate').required") is not v4, (mode, lang)
            pg.click("#app-btn")
            if not v4:
                assert pg.is_visible("#app-rate-err") and pg.evaluate("document.activeElement.id") == "app-rate", (mode, lang)
                assert not st.posts("/api/partners/applications"), mode
                pg.fill("#app-rate", "150")
                pg.click("#app-btn")
            pg.wait_for_selector("#app-done:not([hidden])", timeout=15000)
            want = dict(fields, lang=lang) if v4 else dict(fields, rate_usd=150, lang=lang)
            assert st.posts("/api/partners/applications") == [want], (mode, lang, st.posts())
            assert sent == [] and pg.is_visible("#app-stage"), (mode, sent)
            if mode in ("off", "error"):   # сбой каталога — ожидаемый ответ самого запроса, других ошибок нет
                assert not _page_errors(pg) and all("/api/pricing/catalog" in b for b in pg.bad), (mode, pg.errors, pg.bad)
            else:
                _clean(pg, "заявка в партнёры, каталог %s %s" % (mode, lang))
            ctx.close()
    # каталог v4, продукт заявку не принял — письмо FormSubmit, тоже без ставки
    ctx, pg, sent = opened("v4", post="error")
    pg.click("#app-btn")
    pg.wait_for_selector("#app-done:not([hidden])", timeout=15000)
    assert len(sent) == 1 and sent[0]["type"] == "partner_application" and "rate_usd" not in sent[0], sent
    ctx.close()
    # каталог v4, заявка с CV — форма multipart без ставки
    ctx, pg, sent = opened("v4")
    pg.set_input_files("#app-cv", files=[{"name": "maria-cv.pdf", "mimeType": "application/pdf", "buffer": b"%PDF-1.4 example"}])
    pg.click("#app-btn")
    pg.wait_for_selector("#app-done:not([hidden])", timeout=15000)
    cv = {"filename": "maria-cv.pdf", "size": 16, "type": "application/pdf"}
    assert st.posts("/api/partners/applications") == [dict(fields, lang="ru", cv=cv)], st.posts()
    assert sent == []
    _clean(pg, "заявка с CV, каталог v4")
    ctx.close()


def test_render_level_partner_shows_level_and_price_per_process():
    """FR-SITE159, FR-SITE160 (ред. 9) в Chromium: каталог из заглушки продукта с обоими видами — у Ники уровень Middle+: в карточке
    «Уровень» и «$11» за ИИ-сотрудника вместо ставки в час, в профиле — «Middle+ · $11 за ИИ-сотрудника», внедрение — «$110 за 10
    ИИ-сотрудников», буткемп — по смете, в окне заявки — уровень и цена; у Лукаса без уровня — «$300/ч», как прежде."""
    from api_stub import demo_partners
    st = _stub()
    st.partners = demo_partners(_data())
    st.reset("ok", "ok")
    for lang in ("ru", "en"):
        ctx, pg = _api_page(lang=lang)
        assert pg.evaluate("window.AndrePartners.source") == "api"
        kv = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#grid .pc')].map(c => [c.dataset.slug, c.querySelector('.kv').innerText.replace(/\\s+/g, ' ')]))")
        price = "$11"
        assert "Middle+" in kv["nika-vetrova"] and price in kv["nika-vetrova"] and "€" not in kv["nika-vetrova"], kv
        assert "$300" in kv["lukas-brenner"] and ("/ч" if lang == "ru" else "/h") in kv["lukas-brenner"], kv
        pg.click('#grid .pc[data-slug="nika-vetrova"] .pc-link')
        pg.wait_for_selector("#profile:not([hidden])")
        facts = pg.inner_text("#profile .pf-facts")
        assert ("Middle+ · $11 за ИИ-сотрудника" if lang == "ru" else "Middle+ · $11 per AI employee") in facts, facts
        svc = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#profile .sv')].map(s => [s.dataset.svc, s.querySelector('.sv-p').innerText.replace(/\\s+/g, ' ')]))")
        assert svc["review"].startswith("$110") and ("за 10 ИИ-сотрудников" if lang == "ru" else "per 10 AI employees") in svc["review"], svc
        assert svc["bootcamp"].lower().startswith("по смете" if lang == "ru" else "by estimate"), svc   # капсом — через CSS
        pg.click("#profile [data-choose]")
        pg.wait_for_selector("#req:not([hidden])")
        assert pg.text_content("#req-sub") == ("Ника Ветрова · Middle+ · $11 за ИИ-сотрудника" if lang == "ru" else "Nika Vetrova · Middle+ · $11 per AI employee")
        assert not _page_errors(pg), pg.errors
        ctx.close()


def test_render_application_form_validates():
    """FR-SITE136: заявка в партнёры — имя, email, LinkedIn, опыт, ставка 50…300;
    ошибки у полей, верная — на FormSubmit; LinkedIn без https:// дописывается."""
    ctx, pg = _page((390, 844), touch=True)
    sent = _capture_formsubmit(pg)
    pg.evaluate("document.querySelector('#become').scrollIntoView()")
    pg.click("#apply")
    pg.wait_for_selector("#app:not([hidden])")
    pg.click("#app-btn")
    for f in ("name", "email", "in", "exp", "rate"):
        assert pg.is_visible("#app-%s-err" % f), f
    assert not sent and pg.evaluate("document.activeElement.id") == "app-name"
    pg.fill("#app-name", "Мария Пример")
    pg.fill("#app-email", "maria@example.com")
    pg.fill("#app-in", "https://example.com/maria")
    pg.fill("#app-exp", "Пять лет в операционном консалтинге, BPMN, n8n")
    pg.fill("#app-rate", "40")
    pg.click("#app-btn")
    assert pg.is_visible("#app-in-err") and pg.is_visible("#app-rate-err") and not sent
    assert pg.evaluate("document.activeElement.id") == "app-in"
    pg.fill("#app-in", "linkedin.com/in/maria-example")
    pg.fill("#app-rate", "301")
    pg.click("#app-btn")
    assert pg.is_hidden("#app-in-err") and pg.is_visible("#app-rate-err") and not sent
    pg.fill("#app-rate", "150")
    pg.click("#app-btn")
    pg.wait_for_selector("#app-done:not([hidden])")
    assert len(sent) == 1
    s = sent[0]
    assert s["type"] == "partner_application" and s["linkedin"] == "https://linkedin.com/in/maria-example" and s["rate_usd"] == 150
    assert s["name"] == "Мария Пример" and s["email"] == "maria@example.com" and s["experience"].startswith("Пять лет")
    assert s["_subject"] == "Partner application — partners.andre.technology"
    pg.click("#app-done [data-close]")
    pg.wait_for_selector("#app", state="hidden")
    assert pg.evaluate("document.activeElement.id") == "apply"
    _clean(pg, "заявка в партнёры")
    ctx.close()


def test_render_languages_switch_everything():
    """FR-SITE139: язык по ?lang=, по ait_lang и по языку браузера; EN | RU меняет
    тексты, данные и открытый профиль, пишет ?lang= и ait_lang."""
    e = _env()
    C = e["C"]
    for locale, want in (("en-US", "en"), ("ru-RU", "ru")):
        ctx = e["browser"].new_context(locale=locale)
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith("http://127.0.0.1") else r.abort())
        pg = ctx.new_page()
        pg.goto(e["sub"], wait_until="load")
        C.wait_ready(pg)
        assert pg.evaluate("document.documentElement.lang") == want, (locale, want)
        ctx.close()
    ctx, pg = _page(lang="en", query="?p=" + NIKA)
    assert pg.text_content("#pf-name") == "Nika Vetrova" and pg.title() == "Nika Vetrova — Andre AI Partners"
    assert "AI transformation for retail" in pg.inner_text("#profile .pf-head")
    pg.keyboard.press("Escape")
    pg.wait_for_selector("#profile", state="hidden")
    assert pg.inner_text(".h1").lower().startswith("certified")
    assert pg.get_attribute("#q", "placeholder") == "Name, skill, industry…"
    pg.click(".lang button[data-lang=ru]")
    assert "lang=ru" in pg.url and pg.evaluate("localStorage.getItem('ait_lang')") == "ru"
    assert pg.inner_text(".h1").startswith("СЕРТИФИЦИРОВАННЫЕ") or pg.inner_text(".h1").startswith("Сертифицированные")
    assert pg.text_content('#grid .pc[data-slug="%s"] .pc-name' % NIKA) == "Ника Ветрова"
    assert pg.get_attribute("#academy", "href") == "https://andre.technology/automation_ru/"
    assert pg.get_attribute(".logo", "href") == "https://andre.technology/?lang=ru"
    assert pg.evaluate("document.documentElement.classList.contains('i18n-wait')") is False
    ctx.close()
    # выбор посетителя (ait_lang) — сильнее языка браузера
    ctx = e["browser"].new_context(locale="ru-RU")
    ctx.add_init_script("try { localStorage.setItem('ait_lang', 'en'); } catch (e) {}")
    ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith("http://127.0.0.1") else r.abort())
    pg = ctx.new_page()
    pg.goto(e["sub"], wait_until="load")
    C.wait_ready(pg)
    assert pg.evaluate("document.documentElement.lang") == "en"
    ctx.close()


def test_render_keyboard_and_focus():
    """NFR-SITE106: первая по Tab — ссылка «Перейти к каталогу»; карточка открывается
    с клавиатуры; Tab не выходит из окна; Esc закрывает, фокус — обратно."""
    ctx, pg = _page()
    pg.keyboard.press("Tab")
    assert pg.evaluate("document.activeElement.className") == "skip"
    pg.focus('#grid .pc[data-slug="%s"] .pc-link' % NIKA)
    pg.keyboard.press("Enter")
    pg.wait_for_selector("#profile:not([hidden])")
    inside = []
    for _ in range(14):
        pg.keyboard.press("Tab")
        inside.append(pg.evaluate("!!document.activeElement.closest('#profile')"))
    assert all(inside), "Tab вышел из окна профиля"
    pg.keyboard.press("Shift+Tab")
    assert pg.evaluate("!!document.activeElement.closest('#profile')")
    pg.keyboard.press("Escape")
    pg.wait_for_selector("#profile", state="hidden")
    assert pg.evaluate("document.activeElement.dataset.open") == NIKA
    # радиокнопки услуг — стрелками
    pg.focus("#svc input[value='']")
    pg.keyboard.press("ArrowRight")
    assert _order(pg) == [NIKA, ARUZHAN], "стрелка выбрала «Проверка схем»"
    _clean(pg, "клавиатура")
    ctx.close()


def test_render_phone_has_no_side_scroll_and_44px_targets():
    """NFR-SITE107: 390×844, RU и EN — нет прокрутки вбок в каталоге, в открытых
    фильтрах, профиле и формах; всё нажимаемое — не меньше 44×44."""
    e = _env()
    C = e["C"]
    for lang in ("ru", "en"):
        ctx, pg = _page((390, 844), lang, touch=True)
        pg.click("#ftoggle")
        ov = pg.evaluate(C.OVERFLOW)
        assert ov["doc"] <= 0 and not ov["wide"], (lang, "каталог с открытыми фильтрами", ov)
        # имя в карточке — растянутая ссылка: нажимается вся карточка (её размер и меряем)
        small = [t for t in pg.evaluate(C.TAPS) if (t["h"] < 44 or t["w"] < 44) and not t["what"].startswith("pc-link")]
        assert not small, (lang, small[:6])
        pg.click('#grid .pc[data-slug="%s"]' % LUKAS)
        pg.wait_for_selector("#profile:not([hidden])")
        _settle(pg)
        ov = pg.evaluate("() => { const p = document.querySelector('#profile'); return p.scrollWidth - p.clientWidth; }")
        assert ov <= 0, (lang, "профиль шире экрана", ov)
        small = [t for t in pg.evaluate(C.TAPS) if (t["h"] < 44 or t["w"] < 44) and not t["what"].startswith("pc-link")]
        assert not small, (lang, "профиль", small[:6])
        pg.click("#profile [data-choose]")
        ov = pg.evaluate("() => { const p = document.querySelector('#req'); return p.scrollWidth - p.clientWidth; }")
        assert ov <= 0, (lang, "форма шире экрана", ov)
        pg.keyboard.press("Escape")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#profile", state="hidden")
        for sel in ("#become", ".earn", ".foot"):
            pg.evaluate("document.querySelector('%s').scrollIntoView()" % sel)
            assert pg.evaluate(C.OVERFLOW)["doc"] <= 0, (lang, sel)
        _clean(pg, "телефон " + lang)
        ctx.close()


def test_render_reduced_motion_shows_everything_at_once():
    """NFR-SITE108: при reduced motion блоки видны сразу, без анимаций; без него —
    блоки ниже первого экрана появляются при прокрутке."""
    ctx, pg = _page(reduced=True)
    st = pg.evaluate("""() => ({ hidden: [...document.querySelectorAll('.rv')].filter(e => getComputedStyle(e).opacity !== '1').length,
      anim: [...document.querySelectorAll('.pc, .glow, .kicker .dot')].map(e => parseFloat(getComputedStyle(e).animationDuration) || 0),
      smooth: getComputedStyle(document.documentElement).scrollBehavior })""")
    assert st["hidden"] == 0 and max(st["anim"]) < 0.01 and st["smooth"] == "auto", st
    ctx.close()
    ctx, pg = _page()
    pg.wait_for_timeout(300)
    below = pg.evaluate("getComputedStyle(document.querySelector('#steps .step')).opacity")
    assert below == "0", "шаги ниже первого экрана ждут прокрутки"
    pg.evaluate("document.querySelector('#steps').scrollIntoView()")
    pg.wait_for_function("getComputedStyle(document.querySelector('#steps .step')).opacity === '1'", timeout=4000)
    ctx.close()


def test_render_partner_text_is_escaped():
    """NFR-SITE109: данные профиля (их опубликует кабинет партнёра) выводятся только как
    текст — разметка в имени, заголовке, «О себе», навыках и отзывах не исполняется."""
    e = _env()
    evil = json.loads(json.dumps(_data()[0]))
    bad = '<img src=x onerror="window.__xss=1"><b>x</b>'
    evil["name"] = {"ru": "Злой " + bad, "en": "Evil " + bad}
    evil["headline"] = {"ru": bad, "en": bad}
    evil["about"] = {"ru": bad + " </script><script>window.__xss=2</script>", "en": bad}
    evil["skills"] = {"ru": [bad], "en": [bad]}
    evil["reviews"][0]["text"] = {"ru": bad, "en": bad}
    evil["reviews"][0]["author"] = {"ru": bad, "en": bad}
    ctx, pg = e["C"].new_page(e["browser"], (1440, 900), lang="ru")
    pg.route("**/partners.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps([evil], ensure_ascii=False)))
    pg.goto(e["sub"] + "?lang=ru&p=" + evil["slug"], wait_until="load")
    e["C"].wait_ready(pg)
    pg.wait_for_selector("#profile:not([hidden])")
    assert pg.evaluate("window.__xss === undefined"), "разметка из данных исполнилась"
    assert pg.evaluate("document.querySelectorAll('#grid img, #profile img').length") == 0
    assert pg.evaluate("[...document.querySelectorAll('#grid b, #profile b')].filter(b => b.textContent === 'x').length") == 0
    assert bad in pg.text_content("#pf-name") and bad in pg.text_content("#profile .pf-about")
    ctx.close()


def test_render_both_addresses_work_without_errors():
    """NFR-SITE109/110: andre.technology/partners/ и partners.andre.technology (Caddy:
    /x → /partners/x) — каталог из partners.json, значки без 404, консоль чистая."""
    e = _env()
    for url in (e["site"], e["sub"]):
        for size in SIZES:
            ctx, pg = _page(size, url=url, touch=size[0] < 600)
            assert pg.evaluate("window.AndrePartners.source") == "fetch", url
            st = pg.evaluate("Promise.all([...document.querySelectorAll('link[rel~=icon], link[rel=apple-touch-icon]')].map(l => "
                             "fetch(new URL(l.getAttribute('href') + '?probe', location.href)).then(r => r.status)))")
            assert st and set(st) == {200}, (url, st)
            assert pg.evaluate("fetch('og.png?probe').then(r => r.status)") == 200
            _clean(pg, url)
            ctx.close()


def test_render_loads_json_and_falls_back_to_the_inline_copy():
    """FR-SITE137: данные берутся из partners.json (подмена файла видна на странице);
    сбой загрузки и file:// — встроенная копия, без ошибок страницы."""
    e = _env()
    C = e["C"]
    one = [_data()[2]]
    ctx, pg = C.new_page(e["browser"], (1440, 900), lang="ru")
    pg.route("**/partners.json*", lambda r: r.fulfill(status=200, content_type="application/json", body=json.dumps(one, ensure_ascii=False)))
    pg.goto(e["sub"] + "?lang=ru", wait_until="load")
    C.wait_ready(pg)
    assert pg.evaluate("window.AndrePartners.source") == "fetch" and _order(pg) == [ARUZHAN]
    ctx.close()
    for broken in ("abort", "404", "garbage"):
        ctx, pg = C.new_page(e["browser"], (1440, 900), lang="ru")
        if broken == "abort":
            pg.route("**/partners.json*", lambda r: r.abort())
        elif broken == "404":
            pg.route("**/partners.json*", lambda r: r.fulfill(status=404, body="nope"))
        else:
            pg.route("**/partners.json*", lambda r: r.fulfill(status=200, content_type="application/json", body='{"not": "an array"}'))
        pg.goto(e["sub"] + "?lang=ru", wait_until="load")
        C.wait_ready(pg)
        assert pg.evaluate("window.AndrePartners.source") == "inline" and _order(pg) == BEST, broken
        assert not [x for x in pg.errors if "Failed to load resource" not in x], (broken, pg.errors)
        ctx.close()
    ctx, pg = C.new_page(e["browser"], (1440, 900), lang="ru")
    pg.goto("file://" + os.path.join(_ROOT, "partners/index.html") + "?lang=ru", wait_until="load")
    C.wait_ready(pg)
    assert pg.evaluate("window.AndrePartners.source") == "inline" and _order(pg) == BEST
    assert not pg.errors, pg.errors
    pg.click('#grid .pc[data-slug="%s"]' % NIKA)
    pg.wait_for_selector("#profile:not([hidden])")
    ctx.close()



# ── в браузере: партнёры через продукт (FR-SITE143…148, NFR-SITE111…113) ────

def _stub():
    """Заглушка продукта (tools/api_stub.py): CORS для обоих адресов страницы, как у продукта; одна на файл."""
    e = _env()
    if "stub" not in e:
        from api_stub import ApiStub
        e["stub"] = ApiStub(origins=[e["base"], e["base2"]])
        atexit.register(e["stub"].stop)
    return e["stub"]


def _product_partners():
    """Партнёры «из продукта»: профили примеров со своим slug, без пометки примера; у Ники — промокод."""
    d = _data()
    nika = json.loads(json.dumps(d[0]))
    nika.update(slug="nika-vetrova", example=False, promo_code="NIKA10")
    aru = json.loads(json.dumps(d[2]))
    aru.update(slug="aruzhan-seitova", example=False)
    return [aru, nika]


def _api_page(size=(1440, 900), lang="ru", url=None, query="", api=None, **kw):
    """Страница партнёров, которая спрашивает продукт у заглушки (window.AIT_API ставится до загрузки скрипта)."""
    e = _env()
    ctx, pg = e["C"].new_page(e["browser"], size, lang=lang, **kw)
    ctx.add_init_script("window.AIT_API = %s;" % json.dumps(api or _stub().url))
    target = (url or e["sub"]) + (query or "")
    if lang and "lang=" not in target:
        target += ("&" if "?" in target else "?") + "lang=" + lang
    pg.goto(target, wait_until="load")
    e["C"].wait_ready(pg)
    return ctx, pg


def _page_errors(pg):
    """Ошибки страницы, кроме ожидаемых сбоев самого запроса к продукту (код ответа, закрытый CORS)."""
    return [x for x in pg.errors if "Failed to load resource" not in x and "CORS policy" not in x]


def test_render_catalog_comes_from_the_product_first():
    """FR-SITE143: каталог — из продукта (`/api/partners/public?lang=` на языке страницы), на обоих
    адресах (CORS продукта открыт обоим); у партнёров продукта нет пометки примера."""
    e, st = _env(), _stub()
    st.partners = _product_partners()
    for url, origin in ((e["sub"], e["base2"]), (e["site"], e["base"])):
        for lang in ("ru", "en"):
            st.reset("ok")
            ctx, pg = _api_page(lang=lang, url=url)
            assert pg.evaluate("window.AndrePartners.source") == "api", (url, lang)
            assert _order(pg) == ["nika-vetrova", "aruzhan-seitova"], "из продукта, от лучших к худшим"
            assert st.seen == [("GET", "/api/partners/public?lang=" + lang, origin, None)], st.seen
            assert pg.evaluate("document.querySelectorAll('#grid .bdg-ex').length") == 0 and pg.is_hidden("#ex-note")
            _clean(pg, "каталог из продукта %s %s" % (url, lang))
            ctx.close()


def test_render_catalog_falls_back_to_the_examples_when_the_product_fails():
    """FR-SITE143, NFR-SITE111: пустой список, ошибка, закрытый CORS, не JSON, {ok: false}, только
    профили с ошибками, продукт недоступен или молчит дольше 3,5 с — примеры из partners.json, как
    прежде; продукт лежит и partners.json не грузится — встроенная копия; file:// — продукт не
    спрашивается."""
    e, st, C = _env(), _stub(), _env()["C"]
    broken = json.loads(json.dumps(_product_partners()[1]))
    broken["linkedin"] = "https://example.com/not-linkedin"
    for mode in ("empty", "error", "nocors", "badjson", "notok", "invalid"):
        st.partners = [broken] if mode == "invalid" else _product_partners()
        st.reset("ok" if mode == "invalid" else mode)
        ctx, pg = _api_page()
        assert pg.evaluate("window.AndrePartners.source") == "fetch" and _order(pg) == BEST, mode
        assert [x[:2] for x in st.seen] == [("GET", "/api/partners/public?lang=ru")], (mode, st.seen)
        assert not _page_errors(pg), (mode, pg.errors)
        ctx.close()
    # продукт недоступен: по адресу никто не слушает
    import socket
    sk = socket.socket()
    sk.bind(("127.0.0.1", 0))
    dead = "http://127.0.0.1:%d" % sk.getsockname()[1]
    sk.close()
    ctx, pg = _api_page(api=dead)
    assert pg.evaluate("window.AndrePartners.source") == "fetch" and _order(pg) == BEST and not _page_errors(pg)
    ctx.close()
    # молчит: ответ позже 3,5 с — не ждём его, показываем примеры
    st.partners = _product_partners()
    st.reset("slow")
    t0 = time.time()
    ctx, pg = _api_page()
    took = time.time() - t0
    assert pg.evaluate("window.AndrePartners.source") == "fetch" and _order(pg) == BEST
    assert 3.3 < took < 6.5, "ждём продукт 3,5 с, не дольше: %.1f с" % took
    ctx.close()
    # продукт лежит и partners.json не грузится — встроенная копия
    st.reset("error")
    ctx, pg = C.new_page(e["browser"], (1440, 900), lang="ru")
    ctx.add_init_script("window.AIT_API = %s;" % json.dumps(st.url))
    pg.route("**/partners.json*", lambda r: r.abort())
    pg.goto(e["sub"] + "?lang=ru", wait_until="load")
    C.wait_ready(pg)
    assert pg.evaluate("window.AndrePartners.source") == "inline" and _order(pg) == BEST
    ctx.close()
    # file:// — как прежде: встроенная копия, продукт не спрашиваем
    st.reset("ok")
    ctx, pg = C.new_page(e["browser"], (1440, 900), lang="ru")
    ctx.add_init_script("window.AIT_API = %s;" % json.dumps(st.url))
    pg.goto("file://" + os.path.join(_ROOT, "partners/index.html") + "?lang=ru", wait_until="load")
    C.wait_ready(pg)
    assert pg.evaluate("window.AndrePartners.source") == "inline" and _order(pg) == BEST and st.seen == []
    assert not pg.errors, pg.errors
    ctx.close()


def _fill_request(pg, company="Форма", msg="Нужна проверка схем"):
    pg.fill("#req-name", "Наталья")
    pg.fill("#req-email", "natalia@example.com")
    pg.fill("#req-company", company)
    pg.fill("#req-msg", msg)
    pg.click("#req-btn")
    pg.wait_for_selector("#req-done:not([hidden])", timeout=15000)


def test_render_request_goes_to_the_product_then_to_mail():
    """FR-SITE144: «Выбрать консультанта» → POST /api/partners/requests с полями договорённости;
    продукт не принял (500, 404 без флага, {ok: false}) — прежнее письмо FormSubmit; у примера
    профиля — сразу письмо, продукт не спрашиваем."""
    st = _stub()
    st.partners = _product_partners()
    for post_mode, company, msg in (("ok", "Форма", "Нужна проверка схем"), ("error", "", ""), ("off", "Форма", "Буткемп"), ("notok", "Форма", "Буткемп")):
        st.reset("ok", post_mode)
        ctx, pg = _api_page(query="?p=nika-vetrova")
        sent = _capture_formsubmit(pg)
        pg.wait_for_selector("#profile:not([hidden])")
        pg.click("#profile [data-choose]")
        pg.wait_for_selector("#req:not([hidden])")
        assert pg.is_hidden("#req-ex"), "не пример: заявку получит сам консультант"
        _fill_request(pg, company, msg)
        body = {"partner_slug": "nika-vetrova", "name": "Наталья", "email": "natalia@example.com", "company": company, "message": msg, "lang": "ru"}
        assert st.posts("/api/partners/requests") == [body], (post_mode, st.posts())
        assert st.seen[-1][2] == _env()["base2"], "Origin — адрес страницы"
        if post_mode == "ok":
            assert sent == [] and pg.evaluate("window.AndrePartners.sent") == "product"
            _clean(pg, "заявка консультанту в продукт")
        else:
            assert len(sent) == 1 and pg.evaluate("window.AndrePartners.sent") == "mail", post_mode
            s = sent[0]
            assert s["type"] == "consultant_request" and s["partner"] == "nika-vetrova" and s["partner_example"] is False
            assert (s["company"], s["message"]) == ((company or "—"), (msg or "—")) and s["_subject"] == "Consultant request — partners.andre.technology"
            assert not _page_errors(pg), pg.errors
        ctx.close()
    # пример профиля (продукт отдал пустой список) — сразу письмом
    st.reset("empty", "ok")
    ctx, pg = _api_page(query="?p=" + LUKAS)
    sent = _capture_formsubmit(pg)
    pg.click("#profile [data-choose]")
    pg.wait_for_selector("#req:not([hidden])")
    assert pg.is_visible("#req-ex")
    _fill_request(pg)
    assert st.posts() == [] and len(sent) == 1 and sent[0]["partner"] == LUKAS and sent[0]["partner_example"] is True
    ctx.close()


def _fill_application(pg, lang="ru"):
    pg.evaluate("document.querySelector('#become').scrollIntoView()")
    pg.click("#apply")
    pg.wait_for_selector("#app:not([hidden])")
    pg.fill("#app-name", "Мария Пример")
    pg.fill("#app-email", "maria@example.com")
    pg.fill("#app-in", "linkedin.com/in/maria-example")
    pg.fill("#app-exp", "Пять лет в операционном консалтинге, BPMN, n8n")
    pg.fill("#app-rate", "150")
    pg.click("#app-btn")
    pg.wait_for_selector("#app-done:not([hidden])", timeout=15000)


def test_render_application_goes_to_the_product_and_shows_the_next_stage():
    """FR-SITE145/146: «Подать заявку» → POST /api/partners/applications с полями договорённости;
    продукт принял — «Заявка принята — следующий шаг: Академия; письмо придёт на …» (RU и EN,
    телефон и компьютер); не принял — прежнее письмо и прежний текст."""
    st = _stub()
    body = {"name": "Мария Пример", "email": "maria@example.com", "linkedin": "https://linkedin.com/in/maria-example",
            "experience": "Пять лет в операционном консалтинге, BPMN, n8n", "rate_usd": 150}
    for size, lang in (((390, 844), "ru"), ((1440, 900), "en")):
        st.reset("empty", "ok")
        ctx, pg = _api_page(size, lang, touch=size[0] < 600)
        sent = _capture_formsubmit(pg)
        _fill_application(pg, lang)
        assert st.posts("/api/partners/applications") == [dict(body, lang=lang)], st.posts()
        assert sent == [] and pg.is_visible("#app-stage") and pg.is_hidden("#app-ok-p")
        stage = pg.inner_text("#app-stage")
        assert stage == ("Следующий шаг — Академия. Письмо придёт на maria@example.com" if lang == "ru" else
                         "Next step — the Academy. An email is on its way to maria@example.com"), stage
        assert pg.inner_text("#app-done .m-h").lower() == ("заявка принята" if lang == "ru" else "application received")
        assert pg.evaluate("document.querySelector('#app-stage b').textContent") == "maria@example.com"
        if size[0] < 600:
            assert pg.evaluate("() => { const p = document.querySelector('#app'); return p.scrollWidth - p.clientWidth; }") <= 0
        _clean(pg, "заявка в партнёры %s" % lang)
        ctx.close()
    st.reset("empty", "error")
    ctx, pg = _api_page()
    sent = _capture_formsubmit(pg)
    _fill_application(pg)
    assert len(st.posts("/api/partners/applications")) == 1 and len(sent) == 1 and sent[0]["type"] == "partner_application"
    assert pg.is_hidden("#app-stage") and pg.inner_text("#app-ok-p").startswith("Спасибо! Ответим на почту")
    # следующая заявка начинается чистой: прежней ступени в окне нет
    pg.click("#app-done [data-close]")
    pg.click("#apply")
    pg.wait_for_selector("#app-step:not([hidden])")
    assert pg.is_hidden("#app-stage") and pg.inner_text("#app-stage") == ""
    ctx.close()


def test_render_real_cors_preflight_and_the_queue():
    """NFR-SITE111/113: без перехвата запросов браузер сам шлёт продукту предзапрос CORS (POST с
    JSON) — открыт: заявка в продукте; закрыт: до продукта она не доходит, уходит письмом, а без
    сети — в очередь ait_lead_queue (уйдёт при следующем заходе, как у главной)."""
    e, st = _env(), _stub()
    st.partners = _product_partners()
    for post_mode in ("ok", "nocors"):
        st.reset("ok", post_mode)
        ctx = e["browser"].new_context(viewport={"width": 1440, "height": 900}, locale="ru-RU", reduced_motion="reduce")
        ctx.add_init_script("window.AIT_API = %s;" % json.dumps(st.url))
        pg = ctx.new_page()
        pg.goto(e["sub"] + "?lang=ru&p=nika-vetrova", wait_until="load")
        e["C"].wait_ready(pg)
        assert pg.evaluate("window.AndrePartners.source") == "api"
        pg.wait_for_selector("#profile:not([hidden])")
        pg.click("#profile [data-choose]")
        pg.wait_for_selector("#req:not([hidden])")
        _fill_request(pg)
        assert [x[:2] for x in st.preflights] == [("/api/partners/requests", e["base2"])], st.preflights
        assert "content-type" in (st.preflights[0][2] or "").lower()
        queued = pg.evaluate("JSON.parse(localStorage.getItem('ait_lead_queue') || '[]')")
        if post_mode == "ok":
            assert len(st.posts("/api/partners/requests")) == 1 and queued == [] and pg.evaluate("window.AndrePartners.sent") == "product"
        else:
            assert st.posts() == [], "закрытый CORS: POST до продукта не доходит"
            assert pg.evaluate("window.AndrePartners.sent") == "queue"
            assert len(queued) == 1 and queued[0]["type"] == "consultant_request" and queued[0]["partner"] == "nika-vetrova"
        ctx.close()


def test_render_invite_copies_the_partner_link():
    """FR-SITE147/148: у партнёра с промокодом — «Пригласить клиента» и строка, что даёт ссылка;
    нажатие копирует https://andre.technology/?promo=<код>&partner=<slug>; без кода или с неверным
    кодом кнопки нет (профиль показывается); на телефоне — своей строкой, без прокрутки вбок и не
    меньше 44 px."""
    e, st = _env(), _stub()
    odd = json.loads(json.dumps(_product_partners()[0]))
    odd.update(slug="lukas-brenner", promo_code="NI KA")
    st.partners = _product_partners() + [odd]
    for size, lang in (((1440, 900), "ru"), ((390, 844), "en")):
        st.reset("ok")
        ctx, pg = _api_page(size, lang, query="?p=nika-vetrova", touch=size[0] < 600)
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=e["base2"])
        pg.wait_for_selector("#profile [data-invite]")
        label = "Пригласить клиента" if lang == "ru" else "Invite a client"
        assert pg.inner_text("#profile [data-invite] span").lower() == label.lower()
        assert "NIKA10" in pg.inner_text("#pf-invite-d")
        pg.click("#profile [data-invite]")
        pg.wait_for_function("document.querySelector('#profile [data-invite] span').textContent === %s" %
                             json.dumps("Ссылка скопирована" if lang == "ru" else "Link copied"))
        assert pg.evaluate("navigator.clipboard.readText()") == "https://andre.technology/?promo=NIKA10&partner=nika-vetrova"
        if size[0] < 600:
            _settle(pg)
            assert pg.evaluate("() => { const p = document.querySelector('#profile'); return p.scrollWidth - p.clientWidth; }") <= 0
            small = [t for t in pg.evaluate(e["C"].TAPS) if (t["h"] < 44 or t["w"] < 44) and not t["what"].startswith("pc-link")]
            assert not small, small[:6]
            w = pg.evaluate("[...document.querySelectorAll('#profile .pf-act .btn')].map(b => Math.round(b.getBoundingClientRect().width))")
            assert w[0] == w[-1], "«Выбрать консультанта» и «Пригласить клиента» — во всю ширину: %s" % w
        _clean(pg, "пригласить клиента %s" % lang)
        for slug in ("aruzhan-seitova", "lukas-brenner"):
            pg.keyboard.press("Escape")
            pg.wait_for_selector("#profile", state="hidden")
            pg.click('#grid .pc[data-slug="%s"]' % slug)
            pg.wait_for_selector("#profile:not([hidden])")
            assert pg.evaluate("document.querySelectorAll('#profile [data-invite], #pf-invite-d').length") == 0, slug
        ctx.close()

if __name__ == "__main__":
    failed = skipped = 0
    t0 = time.time()
    for name, fn in sorted(globals().items(), key=lambda kv: (kv[0].startswith("test_render"), kv[0])):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   %s" % name)
            except Skip as e:
                skipped += 1
                print("skip %s: %s" % (name, e))
            except ModuleNotFoundError as e:
                skipped += 1
                print("skip %s: нет модуля %s" % (name, e.name))
            except Exception as e:  # AssertionError и любые сбои
                failed += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    print("\nСайт партнёров: %s, пропущено %d, %.0f с" % ("ПРОВАЛОВ %d" % failed if failed else "все тесты пройдены", skipped, time.time() - t0))
    raise SystemExit(1 if failed else 0)

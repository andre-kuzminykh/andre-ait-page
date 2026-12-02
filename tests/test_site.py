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
FR-SITE140/141 — вход с сайта в продукт: кнопка пакета — ссылка на strategy.andre.technology/?pkg=…&emp=…
            &period=month&lang=…, промокод и партнёр из ссылки партнёра идут дальше.
FR-SITE149 — подгонка цены детерминированная: у того, что она ужимает и меряет, нет переходов.
FR-SITE165…173 (владелец 01.12, озвучка) — «Масштабирую бизнес без роста штата»; диагностика «С чего начать внедрять ИИ?» и шкала
            без кружка; ИИ-плейбук: интервью → «как есть» (6 операций) → «как будет» (3), 10 процессов; ИИ-автоматизация вместо внедрения,
            консультант по сложности карты; кейсы — карточки результатов и реальная история; цены ИИ-плейбук / ИИ ОС / ИИ-автоматизация —
            сетка тарифов ИИ ОС, мультивыбор, private model; FAQ вернули; финал «Начать ИИ-трансформацию», блока «Путь» нет.
FR-SITE150…164 (владелец 30.11, озвучка) — главная без «Дорожной карты» и «Обучения», каждый экран ведёт в продукт
            (с вопросом «сначала …?»); размеры как на neuronium.ai; без неона; лента прогресса и конверт «Написать»
            как на neuronium.ai, сообщения — в Telegram и на почту; цены по числу сотрудников (стратегия разово,
            платформа в месяц, внедрение — от ставки начинающего консультанта, по запросу — от 1000); FAQ — темы слева,
            вопросы справа; финал «Масштабируйте бизнес без роста штата» и путь на чёрном; поиск кейсов по задаче и по
            сайту; лендинг ИИ-стратегии и «Обо мне» собираются из главной; лицо не обрезается на широких экранах.
"""
import json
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

SLIDES = ["hero", "maturity", "strategy", "neuronium",
          "cases", "pricing", "faq", "start"]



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



# ── FR-SITE113…119 (владелец 26.11): только доллары, «Месяц | Год −17%», пакеты по размеру ──






def test_lead_form_payload_is_unchanged():
    """FR-SITE142: заявка 250+ — прежняя: тот же канал FormSubmit и те же поля, промокода в ней нет."""
    html = _html()
    assert ("var payload = { name: (ln.value || '').trim() || '—', email: em, interested_in: state.lead, page: location.href, "
            "submitted_at: new Date().toISOString(), _subject: 'New lead — andre.technology', _template: 'table', _captcha: 'false' };") in html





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
    css = re.search(r"@container stage \(max-width:1023px\) \{\n    \.split > :first-child, \.pr-h > div:first-child, \.faq > \.st \{ text-align: center; \}(.*?)\n  \}", html, re.S)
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




# ── пропуск проверок, которым нужно окружение (Playwright, соседний репозиторий) ───────────────

class Skip(Exception):
    pass


_B = {}


def _skip(msg):
    """Под pytest — его пропуск; при запуске файлом — Skip, его ловит блок запуска внизу."""
    if os.environ.get("PYTEST_CURRENT_TEST"):
        import pytest
        pytest.skip(msg)
    raise Skip(msg)







# ── 30.11: редизайн по озвучке владельца (FR-SITE150…164) ─────────────────

def _pricing():
    html = _html()
    return html[html.index('<section class="slide" id="pricing"'):html.index('<section class="slide" id="faq"')]


def _calc_js():
    html = _html()
    return html[html.index("/* Цены (владелец 01.12"):html.index("var DIMS = {")] + \
        html[html.index("/* ---------- калькулятор (30.11) ---------- */"):html.index("/* ---------- заявки и рассылка")]


def test_slides_in_order():
    """FR-SITE150 (ред. 01.12). «Как проходит ИИ-трансформация» и «Обучение» убраны, начинаем с индекса зрелости; после диагностики —
    ИИ-плейбук, обучение стало автоматизацией; в конце — «Масштабируйте бизнес без роста штата», блока «Путь» нет (FR-SITE172)."""
    ids = re.findall(r'<section class="slide[^"]*" id="([a-z]+)"', _html())
    assert ids == SLIDES, ids


def test_canvas_matches_neuronium_sizes():
    """FR-SITE151. «Как на лендинге Нейрония по размеру кнопок»: до 1440 px окна — один к одному, шире — плавно и умеренно
    (1920 → 1,15; 2560 → 1,35), не в полтора раза; меню в рамке 40 px, пункты 14 px, кнопка шапки 40 px."""
    html = _html()
    # владелец 02.12 (ночь, скрин окна ~950): «так мелко ничего не должно быть, минимально мелко — как скрин 1» — компьютер больше
    # не уменьшается: окно 1024…1440 — масштаб 1, шире — плавно растёт; уже 1024 — мобильная версия в натуральную величину (FR-SITE176 ред. 4)
    assert "k = Math.min(1.35, Math.max(1, 1 + (w - 1440) / 3200)); W = Math.round(w / k); H = Math.round(h / k);" in html
    assert "if (H < 640) { H = 640; k = h / 640; W = Math.round(w / k); }" in html, "уменьшается только невысокое окно"
    assert "if (W < 1024) { W = 1024; k = w / W; H = Math.round(h / k); }" in html, "телефон лёжа — компьютерный холст не уже 1024"
    assert "m = h >= 500 && (w < 1024 || w / h < 0.9)" in html, "окно уже 1024 или портретное — мобильная версия"
    assert "k < 0.8" not in html and "Math.max(1440, w / s)" not in html
    assert "transform: translate(-50%, -50%); height: 40px;" in html and ".nav a { font-size: 14px;" in html
    assert ".cta { height: clamp(2.2rem, 9cqw, 40px);" in html
    for w, k in ((1440, 1), (1920, 1.15), (2560, 1.35), (3440, 1.35), (1280, 1)):
        s = min(1.35, max(1, 1 + (w - 1440) / 3200))
        assert abs(s - k) < 0.001, (w, s)

    def fit(w, h):
        """Тот же расчёт, что fit() на странице: (мобильная?, ширина холста, масштаб)."""
        if h >= 500 and (w < 1024 or w / h < 0.9):
            W = max(360, min(1023, w))
            return True, W, w / W
        k = min(1.35, max(1, 1 + (w - 1440) / 3200))
        W, H = round(w / k), round(h / k)
        if H < 640:
            k = h / 640
            W = round(w / k)
        if W < 1024:
            W = 1024
            k = w / W
        return False, W, k
    # оба скрина владельца — мобильная версия в натуральную величину; ноутбук 1024…1440 — компьютер в натуральную величину
    for w, h in ((920, 827), (950, 827), (390, 844), (768, 1024)):
        m, W, k = fit(w, h)
        assert m and abs(k - 1) < 0.001 and W == w, (w, h, m, W, k)
    for w, h in ((1024, 768), (1100, 800), (1280, 800), (1440, 900)):
        m, W, k = fit(w, h)
        assert not m and k == 1 and W == w, (w, h, m, W, k)
    assert not fit(1280, 600)[0] and 0.93 < fit(1280, 600)[2] < 0.94, "невысокое окно — холст 640 по высоте"
    m, W, k = fit(844, 390)
    assert not m and W >= 1024 and abs(k - 390 / 640) < 0.001, "телефон лёжа — компьютерная версия целиком"


def test_letters_have_no_neon():
    """FR-SITE152. «Убери неоновые буквы — фиолетовые, оранжевые, но без неона»."""
    html = _html()
    assert "@keyframes glowW" not in html and "@keyframes glowP" not in html and "@keyframes glowO" not in html
    assert ".glow, .glow .gp, .glow .pv, .glow .go { text-shadow: 0 2px 8px rgba(0,0,0,0.45); }" in html
    assert ".h2 .gp, .h2 .go, .h2 .pv { text-shadow: 0 2px 8px rgba(0,0,0,0.5); }" in html
    assert "text-shadow: 0 0 18px currentColor" not in html


def test_progress_line_like_neuronium():
    """FR-SITE153. «Ползунок внизу — так же, как в Нейронии»: линия 2 px, заливка градиентом бренда, мягкое свечение у края."""
    html = _html()
    assert '<div class="progress" id="progress" aria-hidden="true"><i></i><b></b></div>' in html
    assert "height: 2px; background: rgba(255,255,255,0.1);" in html and "transform: scaleX(var(--p));" in html
    assert "linear-gradient(90deg, #8b55f6 0%, #c43cf2 34%, #f2449a 66%, #f9894b 100%)" in html
    assert "bar.style.setProperty('--p', ((idx + 1) / slides.length).toFixed(4));" in html


def test_badge_has_sound_on_the_left():
    """FR-SITE154. «Без микрофона на фиолетовом фоне; звук — слева, где его действительно можно включить»."""
    html = _html()
    sp = html[html.index('<div class="speaker">'):html.index('</div>', html.index('<div class="speaker">'))]
    assert sp.index('class="snd"') < sp.index("<b>Andre AI</b>"), "звук — первым, слева"
    assert 'class="mic"' not in sp and "spk-msg" not in sp, "ни микрофона справа, ни самолётика"
    assert "fa-volume-xmark" in sp and "(m ? 'fa-volume-xmark' : 'fa-volume-high')" in html


def test_message_envelope_bottom_right_goes_to_telegram_and_email():
    """FR-SITE155. «Письмо справа внизу, как в Нейронии» на каждом экране; сообщения — «в Телеграм и на почту»:
    FormSubmit (почта) и ретранслятор tools/contact-relay (Telegram) одновременно; не ушло — ждёт в очереди."""
    html = _html()
    assert '<div class="mw" id="mw">' in html and 'id="mw-l"' in html and 'fa-regular fa-envelope' in html
    assert ".mw { position: fixed; right: calc(18px + env(safe-area-inset-right, 0px)); bottom: calc(18px + var(--safe-b, env(safe-area-inset-bottom, 0px)));" in html
    assert "var RELAY = '';" in html and "RELAY.replace(/\\/$/, '') + '/message'" in html
    assert "var jobs = [send(payload)];" in html, "почта — всегда"
    assert "sendMsg(payload).catch(function () { queue(payload); })" in html
    assert "msg-btn" not in html and "news-form" not in html, "ни кнопки под кружком, ни подписки в подвале"
    relay = _read("tools/contact-relay/worker.js")
    assert "api.telegram.org/bot${env.TG_BOT_TOKEN}/sendMessage" in relay and "TG_CHAT_ID" in relay
    assert "if (b && b.website) return json({ ok: true }, 200, origin)" in relay, "ловушка для ботов"
    assert "/^(\\d+\\.){3}\\d+$/.test(h)" in relay, "чтение сайта — без IP-адресов"


def test_every_stage_leads_into_the_product():
    """FR-SITE156. «На каждом экране — переход в продукт, никакого „узнать об ИИ-мозге“»; перед стратегией, платформой и
    внедрением — вопрос «не хотите сначала…?»."""
    html = _html()
    assert "Узнать об ИИ-мозге" not in html and "Discover AI Brain" not in html and "andre.technology/ai-strategy/" not in html
    assert "Обучаем" not in html and "nav.training" not in html and "nav.change" not in html
    mat = html[html.index('id="maturity"'):html.index('id="strategy"')]
    assert 'class="btn btn-s" href="https://maturity.andre.technology/?lang=ru"' in mat
    for sid, ask in (("strategy", "strategy"), ("neuronium", "platform")):
        sec = html[html.index('<section class="slide" id="%s"' % sid):]
        sec = sec[:sec.index('</section>')]
        assert 'data-ask="%s"' % ask in sec, sid
    for k in ("strategy", "platform"):
        assert "%s: ['" % k in html, "вопрос перед этапом: " + k
    assert "f.setAttribute('href', fh);" in html and "k === 'strategy' ? diagUrl() : entryUrl('strategy', curN())" in html


def test_seat_price_formula():
    """FR-SITE157 (ред. 01.12, ответы владельца). ИИ ОС — «для Нейрония так же, как на Нейронии»: в месяц N × (20 − 10/3·log10 N), как
    workforcePrice в nr-page (src/data/pricing.ts): для одного $20, у пятерых $88, дальше к $10 за человека, суммы целые и круглые;
    Pro — до 10 человек, Team — до 100, больше 100 — по запросу; со своим ключом — $19. Консультант — от $59 за воркфлоу."""
    import math
    js = _calc_js()
    # владелец 02.12 (ночь): «цена одна в ценах», «из FAQ тоже убери цены ИИ ОС» — формулы ИИ ОС на сайте нет; сама формула —
    # на neuronium.ai (nr-page, src/data/pricing.ts), здесь — проверка, что она не разошлась с прежней (если цены вернут)
    assert "var MAXN = 251, RNG_MAX = 250;" in js and "CONSULT" not in js and "WORKFLOW" not in js
    assert "osPrice" not in _html() and "OS_MAX" not in _html() and "function nice(" not in _html()

    def nice(x):
        return math.floor(x + 0.5) if x < 100 else math.floor(x / 5 + 0.5) * 5 if x < 1000 else math.floor(x / 10 + 0.5) * 10

    def os_price(n):
        return nice(n * (20 - 10 / 3 * math.log10(n)))
    # те же цифры, что в комментарии nr-page: 1 → $20 · 3 → $55 · 10 → $165 · 30 → $450 · 100 → $1,330
    assert [os_price(n) for n in (1, 3, 5, 10, 30, 100)] == [20, 55, 88, 165, 450, 1330]
    prev = 0
    for n in range(1, 101):
        assert os_price(n) >= prev, n
        prev = os_price(n)
    # 02.12 (вечер): ИИ ОС — допом на карточке цен: своя цена в месяц (больше 100 — по запросу), консультанты — от $59 за воркфлоу
    # владелец 02.12 (ночь): «цена одна в ценах» — у Нейрония цены нет, только ссылка
    assert "ad-os-p" not in _html() and "osP:" not in js and "/* Нейроний — ссылкой, без цены" in js
    assert "own:" not in js and "$19/мес со своим ключом" not in js and "own AI key" not in js, "владелец 02.12: «or $19/mo with your own AI key — убери»"
    assert "своим ключом ИИ-провайдера" not in _html() and "own AI provider key" not in _html(), "и в FAQ свой ключ не упоминаем"
    assert "pkgPrice" not in js and "bxP" not in js and "addOs:" not in js


def test_ai_os_tiers():
    """FR-SITE170 (ред. 01.12). ИИ-плейбук — разово по сетке владельца: 1 — $19, 2–5 — $59, 6–9 — $99, 10–18 — $190, 19–28 — $290,
    29–48 — $490, 49–98 — $990, 99–148 — $1 490, 149–198 — $1 990, 199–250 — $2 490, 251+ — по запросу; полоска кончается на 250,
    число можно набрать любое."""
    js = _calc_js()
    m = re.search(r"var PB_TIERS = (\[\[.*?\]\]);", js)
    assert m, "сетка ИИ-плейбука"
    tiers = json.loads(m.group(1))
    assert tiers == [[1, 19], [5, 59], [9, 99], [18, 190], [28, 290], [48, 490], [98, 990], [148, 1490], [198, 1990], [250, 2490]]

    def pb_price(n):
        for top, price in tiers:
            if n <= top:
                return price
        return None
    want = {1: 19, 2: 59, 5: 59, 6: 99, 9: 99, 10: 190, 18: 190, 19: 290, 28: 290, 29: 490, 48: 490, 49: 990, 98: 990, 99: 1490,
            148: 1490, 149: 1990, 198: 1990, 199: 2490, 250: 2490, 251: None}
    assert {n: pb_price(n) for n in want} == want
    assert "function pbPrice(n) { for (var i = 0; i < PB_TIERS.length; i++) if (n <= PB_TIERS[i][0]) return PB_TIERS[i][1]; return null; }" in js
    assert "var S = more ? null : pbPrice(n), tierTop = 0, i;" in js and "$('#pb-tier').textContent = P.tier(tierTop, more);" in js
    assert "OS_TIERS" not in js and "seatPrice" not in js and "osTier" not in js
    assert "function posToN(v) { return Math.max(1, Math.min(RNG_MAX, Math.round(Math.pow(RNG_MAX, v / 1000)))); }" in js


def test_pricing_controls_and_cards():
    """FR-SITE170 (ред. 02.12 вечер). Владелец: «слева так же на чёрном тайтл и т. д., а справа ползунок и ввод количества сотрудников и
    сразу вся инфа, что получаешь, на карточке с ценником; допом — AI OS со своими ценами и ссылкой, и консультанты допом помогут; основное —
    ставка на плейбук: программа для установки ИИ-сотрудников; ИИ-сотрудники — наборы ИИ-навыков (процессов) по функциональным категориям;
    минималистично». Слева — надзаголовок, заголовок «Программа установки ИИ-сотрудников», строка; справа — «Сотрудников» (ползунок и
    число), карточка ИИ-плейбука (цена разово, тариф, что получаете — с функциями, своя кнопка, «первый процесс — бесплатно»), ниже —
    «Дополнительно»: ИИ ОС — Нейроний (защищённая ИИ-модель, цена в месяц, ссылка) и ИИ-консультанты (от $59 за воркфлоу, ссылка)."""
    sec = _pricing()
    html = _html()
    assert '<div class="inner split pr-split">' in sec and '<div class="pr-r st d1" id="pkgs">' in sec
    assert sec.index('class="pr-h st"') < sec.index('id="pkgs"'), "слева — заголовок, справа — ползунок и карточка"
    assert 'data-i18n="s8.h"><span class="l">Программа <span class="go">установки</span></span><span class="l"><span class="pv nw">ИИ-сотрудников</span></span></h2>' in sec
    assert """'s8.h': '<span class="l">The <span class="go">install program</span></span><span class="l">for <span class="pv">AI employees</span></span>'""" in html
    assert 'id="emp-n" type="range" min="0" max="1000" step="1" value="291"' in sec and 'id="emp-in" type="text" inputmode="numeric"' in sec
    assert sec.index('id="emp-n"') < sec.index('class="pb-card"'), "ползунок — над карточкой"
    assert sec.count('<article class="pb-card"') == 1 and 'class="tier"' not in sec and 'class="tiers"' not in html
    assert 'id="pb-num"' in sec and 'id="pb-tier"' in sec and 'data-pick="strategy"><span data-i18n="s8.c.strategy">Получить ИИ-плейбук</span>' in sec
    assert 'data-i18n="s8.first">Первый процесс — бесплатно</p>' in sec
    for item in ("Карта процессов: как есть и как будет", "ИИ-сотрудники — наборы ИИ-навыков по функциям",
                 "Инструкции сборки для Claude Code, Codex, n8n и Нейрония", "План внедрения по шагам"):
        assert ">%s</span>" % item in sec, item
    assert "fns: ['Менеджмент', 'HR', 'Маркетинг', 'SMM', 'Продажи', 'Поддержка', 'Аналитика', 'Дизайн', 'Разработка', 'Инжиниринг']," in html
    assert "fns: ['Management', 'HR', 'Marketing', 'SMM', 'Sales', 'Support', 'Analytics', 'Design', 'Development', 'Engineering']," in html
    # допом — ИИ ОС (с защищённой моделью): своя цена и ссылка; консультантов нет (владелец 02.12, вечер)
    assert 'ad.h' not in html and sec.count('class="num"') == 1, "в ценах одна цена — ИИ-плейбук"
    assert '<a class="ad" id="ad-os" href="https://neuronium.ai/ru/"' in sec and 'data-i18n="ad.os">Запустить ИИ-сотрудников можно в Нейронии</b>' in sec
    assert 'data-i18n="ad.oss">ИИ-операционная система · защищённая ИИ-модель</small>' in sec and "'ad.os': 'You can launch your AI employees in Neuronium'" in html
    assert "Private model" not in html
    assert 'id="ad-cons"' not in sec and "ИИ-консультант" not in sec and "wfP" not in html and "партнёр" not in sec
    assert "Знания и навыки компании" not in sec and "Company knowledge and skills" not in html
    assert '≈' not in sec and 'Рекомендуем' not in sec and 'id="period"' not in sec and "−17%" not in html
    js = _calc_js()
    assert "empIn.addEventListener('input'" in js and "state.emp = Math.min(v, MAXN)" in js
    # «По запросу» — свой класс: .ask — это всплывающая подсказка
    assert "row.classList.toggle('req', !S);" in js and ".t-pr .req .num {" in html and ".t-pr .ask" not in html
    # телефон: крупно — без повтора заголовка в карточке и без плашек функций, ужатие не мельче 0,9
    assert "@container stage (max-width:767px) { .pb-fn, .pb-desc { display: none; } }" in html
    assert "zmin = SW() < 768 ? 0.9 : 0.5" in js


def test_every_card_has_its_own_button_and_team_box():
    """FR-SITE170 (ред. 02.12 вечер). Кнопка карточки ведёт в продукт с пакетом, размером и языком (FR-SITE140/141); от 251 — «Связаться»
    (заявка); тариф — по сетке плейбука: «до 5 сотрудников», «1 сотрудник», «251+ сотрудников»."""
    js = _calc_js()
    assert "go.setAttribute('href', S ? entryUrl('strategy', n) : 'mailto:admin@andre.technology?subject=' + encodeURIComponent(leadSource('strategy')));" in js
    assert "tier: function (t, more) { return more ? MAXN + '+ сотрудников' : t === 1 ? '1 сотрудник' : 'до ' + t + ' сотрудников'; }," in _html()
    assert "tier: function (t, more) { return more ? MAXN + '+ employees' : t === 1 ? '1 employee' : 'up to ' + t + ' employees'; }," in _html()


def test_251_plus_is_on_request_and_opens_the_lead_form():
    """FR-SITE158 (ред. 01.12). От 251 сотрудника — «По запросу» и «Связаться»: прежняя заявка; до 251 — ссылка в продукт с пакетом,
    числом, языком и промокодом партнёра (FR-SITE140/141)."""
    js = _calc_js()
    assert "if (curN() < MAXN) return;\n      e.preventDefault(); openLead(leadSource(state.pkg), 'quote'); });" in js
    assert "return PRODUCT + '?pkg=' + pkg + '&emp=' + Math.min(n, MAXN) + '&period=' + state.period + '&lang=' + state.lang + REF;" in js
    html = _html()
    assert html.index("var REF = (function () {") < html.index("go(start, true);"), "промокод читается до перезаписи адреса"


def test_price_fit_has_no_transitions_to_wait_for():
    """FR-SITE149 (ред. 30.11): подгонка цены меряет в том же кадре — у ужимаемого переходов нет."""
    html = _html()
    assert "#pkgs .t-pr, #pkgs .t-pr *, #pricing .frame > .inner { transition: none !important; }" in html
    js = _calc_js()
    assert "$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });" in js
    assert "inn.style.zoom = ''; fitPrices();" in js
    assert "document.fonts.ready.then(function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); });" in html


def test_faq_topics_on_the_left_questions_on_the_right():
    """FR-SITE159 (ред. 02.12, FR-SITE171). Владелец 02.12: «FAQ не посередине — плохо», «не влезает», «вопросы не могут быть в две строки»,
    «не надо этого оранжевого»; «в FAQ учти, что можно всё самому сделать без консультантов». FAQ — одной колонкой по центру: темы строкой
    (на телефоне — пять равных клеток: значок и короткая подпись), без оранжевой полосы; вопросы — в одну строку."""
    html = _html()
    assert ".frame > .inner.faq { max-width: 46rem; margin-left: auto; margin-right: auto; }" in html
    assert "grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr)" not in html and "inset 2px 0 0 var(--o2)" not in html
    assert ".faq .tabs button[aria-selected=\"true\"] { background: rgba(255,255,255,0.1); box-shadow: none; }" in html
    assert ".qa summary > span { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }" in html
    assert ".faq .tabs { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); width: 100%;" in html
    faq = html[html.index('<section class="slide" id="faq"'):html.index('<section class="slide scene scene-r" id="start"')]
    # владелец 02.12 (вечер): «убери всё, что касается консультантов» — темы: Общее, Диагностика, Плейбук, ОС
    assert re.findall(r'data-tab="(\w)"', faq) == list("gmso")
    assert re.findall(r'data-i18n="ft\.\w">([^<]+)<', faq) == ["Общее", "Диагностика", "Плейбук", "ОС"]
    assert """'ft.g': "General", 'ft.m': "Assessment", 'ft.s': "Playbook", 'ft.o': "OS",""" in html and "'ft.t'" not in html
    assert "Можно ли всё сделать самому?" in faq and "Can we do it all ourselves?" in html and "онсультант" not in faq
    assert "1 — $19, 2–5 — $59" in faq and "воркфлоу" not in faq and "199–250 — $2 490" in faq and "$88 за пятерых" not in faq
    # владелец 02.12 (ночь): «из FAQ тоже убери цены ИИ ОС»
    assert "Сколько стоит ИИ ОС?" not in faq and "How much is AI OS?" not in html and "$1 330" not in faq and "'fa.o3'" not in html
    assert "Что такое защищённая ИИ-модель?" in faq and "What is a secure AI model?" in html and "private model" not in faq
    # вопросы короткие — в одну строку и на телефоне (до 34 знаков)
    for q in re.findall(r'data-i18n="fq\.\w\d">([^<]+)<', faq) + re.findall(r"'fq\.\w\d': \"([^\"]+)\"", html):
        assert len(q) <= 34, q


def test_final_slide_without_path_block():
    """FR-SITE160 (ред. 01.12, FR-SITE172). Финал — «Масштабируйте бизнес без роста штата», кнопка «Начать ИИ-трансформацию»;
    последнего блока «Путь» нет («последний блок убери»), политика и условия (FR-SITE96) — на финале."""
    html = _html()
    start = html[html.index('id="start"'):html.index('<!-- page:deck:end -->')]
    assert "Масштабируйте</span> бизнес" in start and "без роста <span class=\"pv\">штата</span>" in start
    assert 'data-i18n="s10.cta">Начать <span class="pv">ИИ-трансформацию</span>' in start
    assert "'s10.cta': 'Start <span class=\"pv\">AI transformation</span>'" in html
    assert 'id="path"' not in html and 'id="pth"' not in html
    assert 'href="/privacy/ru/"' in start and 'href="/terms/ru/"' in start and 'class="legal st-legal"' in start
    assert "Антрополит" not in html


def test_cases_search_by_task_or_website():
    """FR-SITE161. «В кейсах нужен поиск — вбить свой кейс и найти, как его решить; можно вбить свой сайт — подкинуть кейсы»:
    строка поиска открывает кейсы во весь экран; база — сценарии Нейрония (assets/cases/<язык>.json); адрес сайта читает
    ретранслятор (без него — слова адреса и выбор сферы)."""
    html = _html()
    assert '<form class="cs-q" id="cs-q" role="search"' in html and '<div class="cx" id="cx" hidden' in html
    assert "fetch('/assets/cases/' + L + '.json')" in html
    # владелец 02.12 (вечер): «website мы не спрашиваем, просто по задаче — Text your task»; подсказки «например… или mysite.com» нет
    assert "var URLRE = " not in html and "/site?url=" not in html and "cxSite" not in html and 'id="cx-site"' not in html
    assert 'placeholder="Опишите задачу" data-i18n-ph="cs.ph"' in html and "'cs.ph': 'Text your task'," in html
    assert "cs-hint" not in html and "cs.hint" not in html and "mysite" not in html
    assert "function classify(text)" in html and "function stem(w)" in html
    import json
    for lang in ("ru", "en"):
        d = json.loads(_read("assets/cases/%s.json" % lang))
        assert d["v"] == 1 and d["cases"] and d["emp"] and len(d["ind"]) == 16, lang
        c = d["cases"][0]
        assert len(c) == 11 and len(c[7]) == 3 and str(c[1]) in d["emp"], c
        assert all(x in d["byId"] if "byId" in d else True for x in d["top"])
    mq = html[html.index("<!-- cases:mq:start -->"):html.index("<!-- cases:mq:end -->")]
    ids = re.findall(r'data-case="([^"]+)"', mq)
    assert ids and all(ids), "карточки лент открывают свой кейс"


def test_cases_index_matches_the_neuronium_base():
    """FR-SITE161: индекс и ленты собраны tools/build_cases.py из базы nr-page и не разошлись с ней."""
    import subprocess
    src = os.path.join(_ROOT, "..", "nr-page", "src", "data", "content")
    if not os.path.isdir(src):
        _skip("нет базы кейсов nr-page рядом")
    r = subprocess.run(["python3", os.path.join(_ROOT, "tools", "build_cases.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_landing_and_about_are_built_from_the_home_page():
    """FR-SITE162/163: /ai-strategy/ и /about/ — та же главная с другими слайдами (tools/build_pages.py), страницы на диске
    совпадают со сборкой."""
    import subprocess
    r = subprocess.run(["python3", os.path.join(_ROOT, "tools", "build_pages.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    html = _html()
    for mark in ("<!-- page:meta:start -->", "<!-- page:nav:start -->", "<!-- page:menu:start -->", "<!-- page:deck:start -->",
                 "/* page:css:start */", "/* page:config:start */"):
        assert mark in html, mark


def test_face_is_never_wider_than_tall():
    """FR-SITE164. «В About me голова поехала — вижу человека только по подбородку»: ролик квадратный, лицо не шире своей
    высоты — на широком мониторе кадр не увеличивается; плашка — под серединой лица."""
    html = _html()
    # владелец 02.12 (ночь): «ровно по середине, и голову выровняй» — экран пополам, лицо по центру своей половины; ролик квадратный:
    # на широком экране кадр подрезается снизу (плечи), голова целиком
    assert "#hero-probe { width: 50cqw; height: 100cqh; }" in html and ".head { width: 50cqw; height: 100cqh; }" in html
    assert "html.head-big .head video { left: 0; width: 100%; object-position: 50% 18%; }" in html
    assert "root.style.setProperty('--hx', (G.hw * (G.dir === 'right' ? 0.5 : 0.42)).toFixed(1) + 'px');" in html
    assert ".speaker { left: var(--hx, 25cqw);" in html


def test_compound_words_use_a_glyph_the_font_has():
    """FR-SITE100: дефис в заголовках — обычный; от переноса слово держит класс .nw."""
    html = _read("index.html")
    assert "&#8209;" not in html and "‑" not in html
    assert ".nw { white-space: nowrap; }" in html
    for word in ("ИИ-операционная", "ИИ-сотрудников", "ИИ-трансформацию"):
        assert re.search(r'class="[^"]*\bnw\b[^"]*">' + word, html), word


def test_links_follow_the_language():
    """Ссылки переставляются вместе с языком; «Обо мне» на главной больше нет (FR-SITE174)."""
    html = _html()
    diag = _tag(html, 'data-href-en="https://maturity.andre.technology/"')
    assert diag and _attr(diag, "data-href-ru") == "https://maturity.andre.technology/?lang=ru"
    assert 'data-href-en="https://andre.technology/about/"' not in html
    assert "$$('[data-href-ru]')" in html, "ссылки переставляются вместе с языком"


# ── 01.12: правки по голосовому владельца (FR-SITE165…173) ─────────────────

def test_hero_scales_without_headcount():
    """FR-SITE165. «На первой странице — „Масштабирую бизнес без роста штата“ вместо „Помогаю компаниям перейти в новую ИИ-экономику“»."""
    html = _html()
    hero = html[html.index('id="hero"'):html.index('id="maturity"')]
    assert 'data-i18n="hero.sub">Масштабирую бизнес без роста штата</p>' in hero and "ИИ-экономику" not in hero
    assert "'hero.sub': 'I scale businesses without growing headcount'" in html


def test_maturity_starts_with_where_to_begin_and_a_continuous_bar():
    """FR-SITE166. Заголовок «С чего начать внедрять ИИ?», ниже — «35 вопросов о том, готов ли ваш бизнес к ИИ-трансформации» (без
    точки); шкала уровней — без белого кружка: светящиеся отрезки заливаются по времени непрерывно, как лента прогресса внизу."""
    html = _html()
    mat = html[html.index('id="maturity"'):html.index('id="strategy"')]
    # владелец 02.12 (вечер): «"Where to start AI Transformation" — не вопрос», «business is AI-ready», «free убери с того блока»
    assert 'С чего <span class="go">начать</span></span><span class="l"><span class="pv nw">ИИ-трансформацию</span></span></h2>' in mat
    assert """'s3.h': '<span class="l">Where to <span class="go">start</span></span><span class="l"><span class="pv">AI Transformation</span></span>'""" in html
    assert '<p class="lede one st d1" data-i18n="s3.p">Готов ли ваш бизнес к ИИ?</p>' in mat and "35 вопросов о том" not in mat
    assert "'s3.p': 'Is your business AI-ready?'" in html and "'s3.p': '35 questions on" not in html
    assert '<span data-i18n="s3.k">ИИ-диагностика</span>' in mat and "'s3.k': 'AI assessment'," in html and "бесплатно" not in mat
    assert "как работает компания" not in mat
    assert '<b></b><i></i></div>' not in mat and ".lvbar i {" not in html and "@keyframes lvm" not in html
    assert ".slide.on .lvbar span::after { animation: lvFill 2s linear forwards; animation-delay: calc(var(--k) * 2s); }" in html
    assert "@keyframes lvFill { to { transform: scaleX(1); } }" in html


def _pbx():
    html = _html()
    m = re.search(r"var PBX = (\[.*?\]);\n", html)
    assert m, "данные процессов ИИ-плейбука"
    return json.loads(m.group(1))


def test_playbook_turns_the_interview_into_as_is_and_to_be():
    """FR-SITE167 (ред. 02.12 вечер). «Там должны быть процессы, а не просто списки — процесс это операции, как на скрине Нейрония: серая —
    система, оранжевая — человек, фиолетовая — ИИ; когда процесс работает — градиент фиолетово-оранжевый»; «Tell me how your business
    works // и получи инструкции для сборки ИИ-сотрудников»; в конце — «Сборка»: робот, вокруг него по кругу его операции, он
    устанавливается и красиво исчезает, дальше — следующий процесс. Слова из рассказа по-прежнему становятся операциями «как есть»,
    операции сливаются в «как будет»; подпись этапа — внизу, в одном месте."""
    html = _html()
    sec = html[html.index('<section class="slide" id="strategy"'):html.index('<section class="slide" id="neuronium"')]
    assert '<span class="l"><span class="pv">Расскажите, как</span></span><span class="l">работает <span class="go">ваш бизнес</span></span></h2>' in sec
    assert """'s4.h': '<span class="l"><span class="pv">Tell me how</span></span><span class="l"><span class="go">your business</span> works</span>'""" in html
    assert 'data-i18n="s4.p">И получите инструкции для сборки ИИ-сотрудников</p>' in sec
    assert "'s4.p': 'And get instructions to build your AI employees'" in html and "персональный плейбук" not in html
    for part in ('id="pbx-stage"', 'id="pbx-txt"', 'id="pbx-grp"', 'id="pbx-brs"', 'id="pbx-ops"', 'id="pbx-tb"', 'id="pbx-bot"', 'id="pbx-ph"',
                 '<div class="inner split vis-top">'):
        assert part in sec, part
    for gone in ('class="pbx-op', '.pbx-ic {', '.pbx-no {', '.pbx-who {', 'pbx-cap', 'pbx-svg', 'pbx-prev', 'pbxLayout'):
        assert gone not in html, gone
    # узлы, как на холсте Нейрония: серый — система, оранжевый — человек, фиолетовый — ИИ; стрелки сверху вниз; рамка процесса с подписью
    assert ".pbx-nd.h { --c: #F97316; --ci: #ff8a33; } .pbx-nd.a { --c: #8854F3; --ci: #b08cff; } .pbx-nd.s { --c: rgba(255,255,255,0.3); --ci: #a0a8b8; }" in html
    assert "PBXI = { h: 'fa-user', a: 'fa-robot', s: 'fa-cube' }" in html
    assert ".pbx-ed::after { content: ''; position: absolute; left: 50%; bottom: -6px;" in html, "стрелка"
    assert ".pbx-grp > b {" in html and ".pbx-grp.full { top: 0; height: var(--sh); width: 100%; }" in html
    # процесс работает — фиолетово-оранжевый градиент по рамке узла и по стрелкам
    assert "linear-gradient(90deg, #8854F3, #F97316, #8854F3) border-box" in html and "@keyframes pbxRun" in html
    assert ".pbx-ed.run { background: linear-gradient(180deg, #a071ff, #ff8a33)" in html
    # сборка: робот в кольце установки 0–100 %, вокруг — его операции, потом он исчезает
    for part in ('.pbx-core {', '.pbx-core.inst .bar { stroke-dashoffset: 0; }', '.pbx-core.ok > em { transform: scale(1); }', '.pbx-sk {', '.pbx-sp {', '.pbx-burst {'):
        assert part in html, part
    js = html[html.index("/* ---------- ИИ-плейбук: рассказ"):html.index("/* ---------- язык ---------- */")]
    for fn in ("function pbxMarked(L)", "function pbxFly()", "function pbxMerge()", "function pbxRunFlow()", "function pbxAssemble()",
               "function pbxGrp(n, label, full, instant)", "function pbxPh(k, instant)", "function pbxPlay(i)", "function pbxShow(i)"):
        assert fn in js, fn
    assert "g.animate(" in js and "r.animate(" in js and "sk.animate(" in js and "core.animate(" in js, "полёт, слияние и сборка — Web Animations"
    assert "ph: ['Интервью', 'AS-IS', 'TO-BE', 'Сборка']" in js and "ph: ['Interview', 'AS-IS', 'TO-BE', 'Build']" in js
    data = _pbx()
    assert [d["k"] for d in data] == ["admin", "hr", "sales", "support", "smm", "marketing", "analytics", "design", "dev", "eng"]
    kinds = set()
    for d in data:
        assert 3 <= len(d["g"]) <= 4, d["k"]
        assert sorted(i for g in d["g"] for i in g) == list(range(len(d["ru"]["a"]))), ("каждая операция «как есть» — в одной группе", d["k"])
        for lang in ("ru", "en"):
            L = d[lang]
            assert L["n"] and L["p"] and L["b"], (d["k"], lang)
            assert 4 <= len(L["a"]) <= 6 and len(L["t"]) == len(d["g"]) and len(L["a"]) == len(d["ru"]["a"]), (d["k"], lang)
            for a in L["a"]:
                assert L["say"].count(a[0]) == 1, ("слово из рассказа", d["k"], lang, a[0])
                assert a[2] in ("h", "s"), ("«как есть» — люди и системы", d["k"], a)
                kinds.add(a[2])
            assert all(t[1] in ("a", "h", "s") for t in L["t"]), (d["k"], lang)
            assert {"a", "h"} <= {t[1] for t in L["t"]}, ("и ИИ, и человек", d["k"], lang)
            kinds.update(t[1] for t in L["t"])
            assert 3 <= len(L["s"]) <= 5 and all(s[1].startswith("fa-") for s in L["s"]), ("операции ИИ-сотрудника в сборке", d["k"], lang)
    assert kinds == {"a", "h", "s"}
    assert "if ($('#pbx')) runPbx(id === 'strategy');" in html

def test_automation_replaces_implementation():
    """FR-SITE180 (заменяет FR-SITE168). Владелец 02.12 (вечер): «убери всё, что касается консультантов, и блок этот». Слайда консалтинга
    нет, пункта меню «Консалтинг» нет, в ценах нет допа «ИИ-консультанты», в FAQ нет темы «Консалтинг» и ответов про консультанта,
    вопроса-подсказки «выбрать консультанта» нет, у плашки ведущего роль — «ИИ-ассистент»."""
    html = _html()
    assert 'id="automation"' not in html and 'data-ask="automation"' not in html and "nav.automation" not in html
    assert 'id="implementation"' not in html and "awp-chat" not in html and "var AW = " not in html and "runAw" not in html
    low = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    low = re.sub(r"/\*.*?\*/", " ", low, flags=re.S)
    for gone in ("ИИ-консультант", "AI consultant", "AI Consultant", "Консалтинг", "Consulting", "консультанта", "Ask AI Consultant"):
        assert gone not in low, gone
    assert '<span class="role" data-i18n="speaker.role">ИИ-ассистент</span>' in html and "'speaker.role': 'AI assistant'," in html
    assert "automation: ['" not in html, "вопроса перед консультантом нет"
    assert "'nav.maturity': 'Assessment', 'nav.strategy': 'Playbook', 'nav.neuronium': 'OS', 'nav.cases': 'Cases', 'nav.pricing': 'Pricing', 'nav.faq': 'FAQ'," in html

def test_case_cards_show_results_not_problems():
    """FR-SITE169 (ред. 02.12 вечер). «Где Find a task — сделай как было до этого: в 2 ряда, по 2 строки, карточка с иконкой белой без фона,
    их можно тыкать, нажимать, и они идут — куча таких, и нет тайтла никакого». Две бегущие ленты задач (заголовки кейсов — как сказал бы
    человек), значок отдела белый без подложки, без подписи отдела; нажатие открывает кейс — решение и итог."""
    html = _html()
    sec = html[html.index('<section class="slide" id="cases"'):html.index('<section class="slide" id="pricing"')]
    assert "cs-card" not in html and "cs-tag" not in html and "Реальная история" not in sec and "cs.real" not in html
    assert sec.count('<div class="mq-row') == 2 and sec.count('<div class="mq-row rev">') == 1 and sec.count('<div class="mq-track">') == 2
    cards = re.findall(r'<a class="mc" href="#cases" data-case="([^"]+)"><i class="fa-solid (fa-[a-z-]+)" aria-hidden="true"></i><span data-i18n="mq\.(\d+)">([^<]+)</span></a>', sec)
    assert 20 <= len(cards) <= 30 and len(cards) == sec.count('class="mc"'), len(cards)
    d = json.loads(_read("assets/cases/ru.json"))
    by = {c[0]: c for c in d["cases"]}
    for cid, _, n, text in cards:
        assert text == by[cid][4], "в карточке — задача (заголовок кейса)"
        assert "'mq.%s': " % n in html, n
    assert ".mc > i { flex: 0 0 auto; width: 1.3rem; text-align: center; font-size: 17px; color: #fff; }" in html, "значок белый, без подложки"
    assert "-webkit-line-clamp: 2" in html[html.index(".mc > span {"):html.index(".mc > span {") + 300], "две строки"
    assert "$$('.mc > span').forEach(function (el) {" in html, "не влезает в две строки — шрифт карточки меньше"
    assert "e.target.closest('.mc[data-case]')" in html, "нажатие открывает кейс"
    assert ".mq-row:hover .mq-track { animation-play-state: paused; }" in html
    assert "b.children[1].textContent = c[8]; b.children[2].textContent = c[5];" in html

def test_phone_bubble_steps_aside_on_dense_slides():
    """FR-SITE173. Телефон: на плотных экранах (ИИ-плейбук, автоматизация, кейсы) кружок с видео меньше и вверху справа под шапкой —
    карточки не закрыты; на ценах (во всю высоту) кружок прячется."""
    html = _html()
    assert "html.bub-s #bubble-probe { width: 72px; height: 72px; top: calc(var(--hdr, 66px) + 10px); bottom: auto; }" in html
    assert "html.bub-off .head, html.bub-off .ring, html.bub-off .tip, html.bub-off #bcap { opacity: 0; visibility: hidden;" in html
    assert "var dense = /^(maturity|strategy|neuronium)$/.test(ORDER[idx]);" in html
    # FAQ (владелец 02.12: «всё должно влезать») — на телефоне без кружка, как цены; кейсы (ленты, 02.12 вечер) — кружок внизу, на
    # невысоком телефоне его нет
    assert "root.classList.toggle('bub-off', ORDER[idx] === 'pricing' || ORDER[idx] === 'faq' || ((dense || ORDER[idx] === 'cases') && SH() < 700));" in html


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


def test_header_sound_icon_and_no_about_links():
    """FR-SITE174 (владелец 01.12): «на мобиле сначала меню, а потом кнопка бесплатной оценки наверху»; «микрофон — круг на фоне убери,
    просто иконка»; «About me и другие подобные ссылки убирай»."""
    html = _html()
    hdr = html[html.index('<header class="hdr">'):html.index('</header>')]
    assert hdr.index('class="lang"') < hdr.index('id="burger"') < hdr.index('class="btn cta"'), "меню — перед кнопкой диагностики"
    # владелец 02.12 (вечер): «выбор языка рядом с кнопкой — из списка» — язык в ряду с кнопками, его больше не двигают в середину
    assert "function placeLang() {}" in html and ".hdr .lang.mid" not in html, "язык — список рядом с кнопкой"
    snd = html[html.index("  .snd { position: relative;"):html.index("  .speaker .role {")]
    assert "border: 0; background: none;" in snd and "border-radius" not in snd and "sndPulse" not in html, "звук — просто значок"
    deck = html[html.index('<main class="deck" id="deck">'):html.index('</main>')]
    assert "hero.about" not in html and "Обо мне</a>" not in deck and "About me" not in html
    assert "/about/" not in deck.replace("без ссылки на «Обо мне»", ""), "на главной нет ссылок на «Обо мне»"


def test_quality_seal_is_stamped_on_the_first_screen():
    """FR-SITE175 (ред. 2, владелец 01.12): вариант 4 — оттиск штампа белыми «чернилами»; «не прямоугольник по центру, а как в других —
    две точки по бокам»; не по центру — штамп на фото рядом с головой («на мобиле ок, также сделай и на компе»); «прям печать ставится красиво анимацией»; «минимализм, не сверкать»;
    заголовок и кнопка — по центру, как были."""
    html = _html()
    hero = html[html.index('id="hero"'):html.index('id="maturity"')]
    # владелец 02.12 (ночь): «давай 100+ и MILLIONS снизу подпишем, и печать будет внизу, но там же»
    assert '<span class="seal" id="seal" role="img" aria-label="$100+ миллионов сэкономлено" data-i18n-aria="seal"></span>' in hero and 'h1w' not in html
    assert "seal: '$100+ миллионов сэкономлено'" in html and "seal: '$100+ millions saved'" in html
    assert "html.side-r #seal { left: calc(50cqw - var(--sz) - 1.4cqw); top: auto; bottom: calc(2.4rem + 3cqh + var(--safe-b, 0px)); }" in html
    js = html[html.index("/* ---------- печать «$100+ MILLIONS SAVED»"):html.index("/* ---------- ИИ-плейбук: рассказ")]
    # владелец 02.12 (ночь): «millions под сотней и внизу saved»
    assert "var SEAL_T = { ru: 'СЭКОНОМЛЕНО', en: 'SAVED' }, SEAL_M = { ru: 'МИЛЛИОНОВ', en: 'MILLIONS' }" in js and ">$100+</text>" in js
    assert "'<text class=\"sl-sub\" x=\"0\" y=\"23\" text-anchor=\"middle\">' + SEAL_M[state.lang] + '</text>" in js and "ANDRE AI TECHNOLOGIES" in js
    assert '<feTurbulence type="fractalNoise"' in js, "фактура чернил"
    assert '<circle class="sl-dot" cx="-75.2" cy="0" r="1.9"/><circle class="sl-dot" cx="75.2" cy="0" r="1.9"/>' in js, "две точки по бокам"
    assert "<rect" not in js, "без ленты-прямоугольника по центру"
    assert "function placeSeal() { var el = $('#seal'), cv = $('#cv'); if (el && cv && el.parentNode !== cv) cv.appendChild(el); }" in js, "печать поверх фото"
    css = html[html.index("  /* печать «$100M+» — оттиск штампа"):html.index("  .hero-sub { margin: 0;")]
    # «на мобиле ок — также сделай и на компе»: штамп на фото, в правом верхнем углу рядом с головой
    # «печать мелкая» (02.12) — крупнее: телефон 104–144 px, компьютер 150–220 px
    assert "#seal { --sz: clamp(104px, 29cqw, 144px); position: fixed; z-index: 48;" in css
    assert "@container stage (min-width:1024px) { #seal { --sz: clamp(150px, 12.5cqw, 220px); right: auto; left: calc(min(60cqw, 95cqh) * 0.655);" in css
    # «анимация дёрганная» (02.12) — только transform и opacity на своём слое, без blur и drop-shadow в кадрах
    assert "will-change: transform, opacity" in css and "blur(" not in css and "drop-shadow" not in css
    assert ".seal.in { animation: slPress 0.9s linear both; }" in css and "0% { opacity: 0; transform: translate3d(5%, -12%, 0) scale(1.45) rotate(-21deg);" in css
    assert ".seal.in::before { animation: slShadow" in css and ".seal.in::after { animation: slInk" in css
    for bad in ("glint", "Glint", "slShock", "#8854F3", "#F97316", "#a071ff", "#ff8a33", "var(--p2)", "var(--o2)"):
        assert bad not in css and bad not in js, bad
    assert "@media (prefers-reduced-motion: reduce) { .seal.in" in css
    assert "if ($('#seal')) stampSeal(id === 'hero');" in html and "buildSeal();" in html


def test_hero_title_is_your_company():
    """FR-SITE165 (владелец 01.12): «на первом — „ИИ-трансформация вашей компании“» (EN — «AI Transformation of Your Company»)."""
    html = _html()
    hero = html[html.index('id="hero"'):html.index('id="maturity"')]
    assert '<span class="l" data-i18n="hero.l2">вашей <span class="go">компании</span></span>' in hero and "бизнеса" not in hero.split("</h1>")[0]
    assert "'hero.l2': 'of Your <span class=\"go\">Company</span>'" in html


def test_menu_and_scale_like_neuronium():
    """Владелец 02.12: «вверху Assessment / Playbook / OS / Consulting / Cases / Pricing / FAQ»; «как в Нейронии — при уменьшении окна
    объекты не меняются, только пропорционально меньше»; «ИИ ОС: сверху только Company Brain, Run AI workflows from your AI Playbook,
    без People review and decide»; «в англ версии, где мозг, — русские буквы»; финал — «Free AI assessment: 30 minutes, no calls» в одну
    строку."""
    html = _html()
    nav = html[html.index('<!-- page:nav:start -->'):html.index('<!-- page:nav:end -->')]
    # владелец 02.12 (вечер): консалтинга нет — меню без «Консалтинг»
    assert re.findall(r'data-i18n="nav\.\w+">([^<]+)</a>', nav) == ["Диагностика", "Плейбук", "ОС", "Кейсы", "Цены", "FAQ"]
    assert "'nav.maturity': 'Assessment', 'nav.strategy': 'Playbook', 'nav.neuronium': 'OS', 'nav.cases': 'Cases', 'nav.pricing': 'Pricing', 'nav.faq': 'FAQ'," in html
    assert "W = Math.round(w / k); H = Math.round(h / k);" in html
    assert 'data-i18n="s5.k">ИИ-мозг компании</span>' in html and "'s5.k': 'Company Brain'" in html
    assert "'s5.p': 'Run AI workflows from your AI Playbook'" in html and "People review and decide" not in html and "Люди проверяют и принимают решения" not in html
    for k, v in (("0", "Request"), ("1", "Plan"), ("2", "Data"), ("3", "Spec"), ("4", "Mockup"), ("5", "Code"), ("6", "Release")):
        assert "'os.n%s': '%s'" % (k, v) in html, v
    assert '<p class="hero-sub one st d1" data-i18n="s10.p">Бесплатная ИИ-диагностика: 30 минут, без звонков</p>' in html
    assert "'s10.p': 'Free AI assessment: 30 minutes, no calls'" in html
    assert "function fitOne() {" in html and ".one { white-space: nowrap;" in html and ".split > * { min-width: 0; }" in html


def test_adaptive_canvas_bubble_face_and_language_list():
    """FR-SITE176 ред. 2, FR-SITE178. Владелец 02.12 (вечер): «мобильная вёрстка растягивается», «всё мелко, ничего не видно — надо
    нормально адаптивно»: мобильная версия — в натуральную величину (холст = ширина окна 360…600, шире — колонка 600 по центру), без
    растяжения; компьютерная — не мельче 0,8 и не уже 1180. «Снизу справа кружок, его можно перетащить без сообщения, сообщения всегда
    там внизу справа»: конверт не двигается, кружок над ним останавливается. «Справа лицо на вебе на главной и в конце». «Выбор языка
    рядом с кнопкой — из списка, минималистично, EN / RU без флагов»."""
    html = _html()
    # владелец 02.12 (ночь, скрин узкого окна): «что за ерунда с мобилкой» — мобильная версия во всю ширину окна (до 1023), масштаб 1;
    # текст и карточки — колонкой по центру до 600 px; на мобиле сверху инфографика, заголовки и кнопки — под ней
    assert "W = Math.max(360, Math.min(1023, w)); k = w / W; H = Math.round(h / k);" in html
    assert "@container stage (min-width:601px) and (max-width:1023px) { #cv { --cw: 600px; } }" in html
    assert "@container stage (max-width:1023px) { .vis-top > .vis { order: -1; margin-bottom: 1.5rem; } }" in html
    for sid in ("maturity", "strategy", "neuronium", "cases"):
        sec = html[html.index('<section class="slide" id="%s"' % sid):]
        assert 'inner split vis-top' in sec[:sec.index('</section>')], sid
    assert "function mobLayout() {\n    var phone = CV().m;" in html
    # владелец 02.12 (ночь, скрин окна ~920): к мобильной версии в невысоком окне примешивались правила «телефона лёжа» (фото слева,
    # текст справа поверх) — их нет: мобильная версия в любом окне как на телефоне — фото сверху, переход в тёмное, текст снизу
    assert "orientation: landscape" not in html and "W = 1180" not in html
    # компьютер в окне 1024…1179 в натуральную величину: карточка цен уже, заголовок пары — кеглем по своей колонке
    assert "@container stage (min-width:1024px) and (max-width:1179px) { .pr-split { grid-template-columns: minmax(0, 1fr) minmax(0, 27rem); gap: 3cqw; } }" in html
    assert "$$('.split > :first-child .h2').forEach(function (el) {" in html
    assert "var x = Math.max(0, (w - W * k) / 2)" in html
    # кружок и конверт
    assert "function offMw() {" in html and "G.by = clamp(drag.by + dy, 0, vh - G.bs); offMw();" in html
    # лицо справа — первый экран и финал
    assert '<section class="slide scene scene-r" id="hero" data-head="big" data-side="right"' in html
    assert '<section class="slide scene scene-r" id="start" data-head="big" data-side="right"' in html
    # владелец 02.12 (вечер): «100М левее, на тёмном фоне, но рядом с границей; это же не середина и центр — на других тоже выровнять»
    assert "html.side-r #seal { left: calc(50cqw - var(--sz) - 1.4cqw); top: auto;" in html, "печать — на тёмной половине, у середины"
    assert ".scene .hero-txt { top: 0; left: 50cqw; right: 0; padding: var(--hdr) 1cqw 0;" in html, "текст — по середине своей половины"
    assert ".scene-r .hero-txt { left: 0; right: 50cqw; }" in html and "#hero .hero-txt { padding-top: 16cqh" not in html
    assert "html.side-r .speaker, html.side-r .caption { left: 75cqw; }" in html, "подпись — под серединой лица"
    # владелец 02.12 (поздний вечер): «переход убери плавный между левым и правым» — на компьютере граница фото чёткая
    assert "var m = G.dir === 'right' ? 'none' : maskFor(G.dir, R.m);" in html
    # кейсы на компьютере — по центру: заголовок и поиск по середине, ленты во всю ширину
    assert ".frame > .inner.split.cases-split { grid-template-columns: minmax(0, 1fr); justify-items: center;" in html
    assert ".cases-split .mq { width: 100cqw; left: 50%; margin: 0 0 0 -50cqw; }" in html
    # язык — список рядом с кнопкой, без флагов
    hdr = html[html.index('<header class="hdr">'):html.index('</header>')]
    assert '<button type="button" class="lang-b" id="lang-b" aria-haspopup="true" aria-expanded="false" aria-label="Language">' in hdr
    assert '<div class="lang-m" id="lang-m" hidden><button type="button" data-lang="en">EN</button><button type="button" data-lang="ru">RU</button></div>' in hdr
    assert hdr.index('id="lang-b"') < hdr.index('class="btn cta"'), "язык — рядом с кнопкой"
    assert "🇷🇺" not in hdr and "🇬🇧" not in hdr and "flag" not in hdr
    assert "function langMenu(on) {" in html and "if ($('#lang-v')) $('#lang-v').textContent = lang.toUpperCase();" in html
    assert ".one, .lede.one { max-width: 100%; }" in html, "строка «в одну строку» не шире своей колонки"


def test_brain_is_pseudo_3d_and_can_be_switched_off():
    """FR-SITE179. Владелец 02.12 (вечер): «давай экспериментально сделаем псевдо-3D мозг: точки расставлены так, чтобы казалось дальше и
    ближе, и когда иконки появляются — тоже дальше и ближе; если что — отключим». У точек глубина (ближние крупнее и ярче), узлы-значки —
    на своей глубине, мозг покачивается, как при повороте вокруг вертикальной оси; ?brain=flat или BR3D = false — прежний плоский вид."""
    html = _html()
    assert "var BR3D = !/[?&]brain=flat\\b/.test(location.search), BR_TH = 0.2, BR_TP = 12000, BR_DZ = 220, BR_CX = 307.5;" in html
    assert "var BZ = BRV.map(function (q, n) {" in html and "function brZ(n) { return BR3D ? BZ[n] : 0.75; }" in html
    assert "for (n = 0; n < BRV.length; n++) X[n] = BR_CX + (BRV[n][0] - BR_CX) * co + (BZ[n] - 0.5) * BR_DZ * sn;" in html, "поворот вокруг вертикальной оси"
    assert "scale(' + (BR3D ? (0.74 + 0.5 * brZ(BRN[n][0])).toFixed(3) : '1') + ')" in html, "значки ближе — крупнее"
    assert "var th = still ? 0 : BR_TH * Math.sin(T / BR_TP * 2 * Math.PI)" in html, "без движения (reduced motion) — без покачивания"


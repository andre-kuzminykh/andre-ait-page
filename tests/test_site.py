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
FR-SITE184…190, NFR-SITE115 (владелец 04.12, сценарий озвучки) — десять экранов по частям сценария: Маппинг, Плейбук, Внедрение и
            Поддержка — свои экраны со сценами; меню из восьми пунктов; заголовок — ровно две строки, под ним — одна; на каждом
            экране голова говорит свою часть сценария (ролики assets/heads/, нарезка tools/cut_heads.py).
FR-SITE193…199, NFR-SITE117 (владелец 04.12, вечер) — вкладки четырёх функций сверху у всех сцен пути; «Маппинг» без луча; в
            «Плейбуке» четыре операции ИИ становятся навыками и собирают ИИ-сотрудника, во «Внедрении» он на тех же местах подключается
            к серым системам; «Поддержка» — скорость · качество · стоимость; цены — ИИ-трансформация подпиской в месяц; FAQ — восемь
            вопросов, раскрытый ответ не листает экран.
FR-SITE200…206, NFR-SITE118 (владелец 04.12, ночь) — вкладки десяти функций в два ряда; карточка-компонент и схема «как есть» с
            циклом, развилкой и слиянием; «Плейбук ИИ-трансформации» — четыре карточки «как будет» рождают ИИ-сотрудника; «Установка» —
            рабочие системы и платформы; «Поддержка» — дашборд и рекомендации снизу; «Начать ИИ-трансформацию» у каждого экрана, кнопка
            на телефоне — под контентом, левая колонка компьютера — на прежних местах; плеер ролика; раскладка на всех размерах.
FR-SITE207…220, NFR-SITE118 (владелец 04.12, ночь — 05.12) — сцена справа стоит и продолжается при листании пути; «Установка» —
            значки баз данных и бегущий пунктир; «Сопровождение» — файлы и три полоски; вкладки без многоточий и без автопереключения;
            всё по центру; глитч в конце превращений; цены владельца; кружок на телефоне крупный и не прячется; поиск кейсов на месте
            кнопки; на телефоне кнопка в ряду кружка, экраны растянуты по высоте, в FAQ воздух.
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

SLIDES = ["hero", "maturity", "mapping", "playbook", "deploy", "support",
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
    """FR-SITE98 (ред. 04.12, ночь — FR-SITE205). Владелец: «по середине пусть тайтлы и анимации будут всё же на мобиле … по центру, по
    середине». На телефоне заголовки — по центру ширины; пара «заголовок + анимация» — по середине экрана под шапкой («тут не по
    середине, а к верху» — потолок по кружку снят). На главной кружок справа внизу: группа помещается над ним — встаёт по середине места
    над ним (лицо видно); не помещается — встаёт под шапку, а кружок заходит на её низ и не прячется (FR-SITE217, владелец 05.12: «а чет
    на мобиле кружок мелкий да и пофиг что он заходит за элементы»)."""
    html = _html()
    # FAQ с 03.12 — тоже пара «заголовок слева, вопросы справа» (.split): на телефоне его заголовок центрует общее правило .split
    css = re.search(r"@container stage \(max-width:1023px\) \{\n    \.split > :first-child, \.pr-h > div:first-child \{ text-align: center; \}(.*?)\n  \}", html, re.S)
    assert css, "правило центровки заголовков на телефоне"
    assert ".split .kicker, .split .actions, .pr-h .kicker { justify-content: center; }" in css.group(1)
    assert "bub = $('#bubble-probe'), bt = (bub ? rr(bub).top : lim) - 12" in html
    assert "var bh = off(vis) + vb.b - t0, bt1 = bubTop(sl), sh = bt1 != null ? Math.floor(Math.max(0, bt1 - t0 - bh) / 2) : Math.floor((lim - t0 - bh) / 2);" in html, \
        "по середине места над кружком; не помещается — под шапкой (кружок заходит на низ); без кружка — по середине экрана"
    assert "bt - t0 - bh" not in html, "потолок «не ниже кружка» прижимал высокие рисунки к верху"
    assert "if (sh > 0) { sp.style.marginTop = sh + 'px';" in html
    assert "sp.style.marginTop = ''" in html, "сдвиг сбрасывается при каждом пересчёте"
    # .vis-top (диагностика, четыре сцены пути, кейсы): группа «текст + рисунок + кнопка» — по тому же правилу
    assert "b0 = bot(), bt0 = bubTop(sl), sh0 = bt0 != null ? Math.floor(Math.max(0, bt0 - b0) / 2) : Math.floor((lim0 - b0) / 2);" in html
    assert "bubNo" not in html, "кружок на главной не прячется (FR-SITE217)"
    # кружок справа внизу — только у главной (у её экранов кнопка под контентом); у других страниц середина — до низа рамки
    assert "var pr = $('#bubble-probe'); if (!pr || !CTAV || !sl || sl.getAttribute('data-head') !== 'bubble') return null;" in html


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
    return html[html.index("/* Цены (владелец 03.12"):html.index("var DIMS = {")] + \
        html[html.index("/* ---------- калькулятор (30.11) ---------- */"):html.index("/* ---------- заявки и рассылка")]


def test_slides_in_order():
    """FR-SITE184 (заменяет порядок FR-SITE150). Владелец 04.12 прислал сценарий озвучки из 10 частей: «Знакомство · Диагностика ·
    Систематизация (Маппинг) · Автоматизация (Плейбук) · Внедрение · Сопровождение (Поддержка) · Результаты (Кейсы) · Стоимость ·
    Консультация (Вопросы) · Финал» — «убери то, что мы делали, это разные блоки»: экранов десять, у каждой части — свой. Путь после
    диагностики — четыре экрана со своими сценами (`.sc-s`), с кружком; блока «Путь» нет (FR-SITE172). Ред. 04.12, ночь (FR-SITE205):
    в левой колонке — надзаголовок, заголовок и кнопка; на телефоне — заголовок, рисунок и под ним кнопка (.cta-v). Ред. 05.12
    (FR-SITE216; владелец 04.12, ночь: «давай вообще уберем вот это вот то, что сверху, там карта процессов, рентген вашего бизнеса»):
    подзаголовков и строк над рисунком (.vis-t) у экранов пути нет."""
    html = _html()
    ids = re.findall(r'<section class="slide[^"]*" id="([a-z]+)"', html)
    assert ids == SLIDES, ids
    for sid, sc, k in (("mapping", "map", "mp"), ("playbook", "pb", "pl"), ("deploy", "dp", "dp"), ("support", "sp", "su")):
        m = re.search(r'<section class="slide sc-s" id="%s" data-head="bubble">(.*?)</section>' % sid, html, re.S)
        assert m, sid
        sec = m.group(1)
        assert '<div class="frame"><div class="inner split vis-top vt">' in sec, sid
        assert re.search(r'<p class="kicker st"><span data-i18n="\w+\.k">[^<]+</span></p>', sec), ("надзаголовок", sid)
        assert '<h2 class="h2 st"' in sec and '<div class="actions st d2 cta-s">' in sec, sid
        assert 'class="lede' not in sec and not re.search(r"\bvis-t\b", sec) and 'data-i18n="%s.p"' % k not in sec, ("без подзаголовка", sid)
        assert "'%s.p':" % k not in html, ("и в словарях его нет", sid)
        assert sec.index('<div class="vis vis-fill vis-mid st d2">') < sec.index('data-sc="%s"' % sc), sid
        assert sec.index('data-sc="%s"' % sc) < sec.index('<div class="actions st d3 cta-v">'), ("кнопка — под рисунком", sid)
        assert '<div class="pbx-stage" aria-hidden="true">' in sec, sid
    assert not re.search(r"\.vis-t\b", html), "строк над рисунком нет и в стилях"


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


def test_message_card_grows_from_envelope_and_is_plain():
    """FR-SITE191. Владелец 04.12: «"I reply personally — on Telegram or by email." — убери; в сообщении сделай не цветастое
    фиолетово-оранжевое, а минималистичное, более однотонное; когда открываем „Написать“, форма вылазит вместе с иконкой — её
    перекрывая и кружок тоже перекрывая». Карточка вырастает из конверта и встаёт на его место; кружок, который она задевает,
    прячется под ней целиком. Так же — виджет на сайте партнёров (partners/mail.js)."""
    html = _html()
    assert 'data-i18n="mw.s"' not in html and "'mw.s':" not in html and 'class="mw-s"' not in html and ".mw-s {" not in html, "строки под заголовком нет"
    assert "Отвечу лично — в Telegram или на почту" not in html and "I reply personally" not in html
    assert '<div class="mw-h"><p class="mw-t" id="mw-t" data-i18n="mw.t">Написать Андрею</p>' in html
    css = html[html.index("/* «Написать Андрею»"):html.index(".bcap span {")]
    for c in ("#8a62f0", "#c25cb8", "#e07a3a", "rgba(160,113,255", "#e06ad8", "rgba(224,106,216", "rgba(214,60,245", "rgba(139,85,246",
              "rgba(249,137,75", "#8b55f6", "#f9894b", "#2AABEE", "linear-gradient"):
        assert c not in css, ("цветное в окне сообщения", c)
    # карточка — на месте конверта и непрозрачная (текст экрана сквозь неё не просвечивает)
    assert ".mw-c { position: absolute; right: 0; bottom: 0; width: min(340px, calc(100cqw - 36px));" in css
    assert "background: #151518; box-shadow: 0 40px 100px -40px rgba(0,0,0,0.9); animation: mwGrow 0.42s var(--ease); }" in css
    assert "@keyframes mwGrow { from { opacity: 0.4; clip-path: inset(calc(100% - var(--mwb)) 0 0 calc(100% - var(--mwb)) round calc(var(--mwb) / 2)); }" in css
    assert ".mw.open .mw-l { opacity: 0; visibility: hidden;" in css, "конверт прячется под карточкой"
    assert "html.mw-cover .head.bubble, html.mw-cover .ring, html.mw-cover #bcap { opacity: 0 !important; visibility: hidden;" in css
    assert "@keyframes mwIn {" in html, "у карточки «Сначала …?» своё появление"
    js = html[html.index("var openMsg = function () {};"):]
    js = js[:js.index("f.addEventListener('submit'")]
    assert "root.classList.toggle('mw-cover', !!c && c.left < G.bx + G.bs + p && G.bx - p < c.left + c.width && c.top < G.by + G.bs + p && G.by - p < c.top + c.height);" in js
    assert "state.mwOpen = true; cover();" in js and "state.mwOpen = false; cover(); }" in js
    assert "window.addEventListener('resize', function () { requestAnimationFrame(cover); });" in js
    # сайт партнёров — тот же вид
    mail = _read("partners/mail.js")
    assert "Отвечу лично — в Telegram" not in mail and "I reply personally" not in mail and "'amw-s'" not in mail and ".amw-s{" not in mail
    for c in ("#8a62f0", "#c25cb8", "#e07a3a", "rgba(160,113,255", "linear-gradient"):
        assert c not in mail, ("цветное в окне сообщения партнёров", c)
    assert "'.amw-l svg{width:18px;height:18px}.amw-c{position:absolute;right:0;bottom:0;" in mail
    assert "'.amw.open .amw-l{opacity:0;visibility:hidden;" in mail and "w.classList.add('open');" in mail and "w.classList.remove('open');" in mail
    assert "document.addEventListener('pointerdown', function (e) { if (!c.hidden && !w.contains(e.target)) close(); });" in mail


def test_every_stage_leads_into_the_product():
    """FR-SITE156 → FR-SITE205 (владелец 04.12, ночь: «первая кнопка на главном "Начать ИИ-трансформацию"»; «и эта кнопка везде до
    последнего!»). У каждого экрана главной, кроме цен (у них — кнопки пакетов), — кнопка «Начать ИИ-трансформацию»: ведёт на
    диагностику на языке посетителя. На компьютере она в тексте блока (.cta-s), на телефоне — под контентом экрана (.cta-v); у первого и
    последнего экранов — одна кнопка под текстом. Вопроса «сначала диагностика?» и заявок на экранах главной больше нет — кнопка одна и
    ведёт в начало пути; у лендинга ИИ-стратегии вопрос остаётся, кнопки главной у него нет. «Никакого „узнать об ИИ-мозге“».
    Ред. 05.12 (FR-SITE216; владелец 04.12, ночь, про кейсы: «кнопку убери просто… только задачу оставишь, поиск»): у кейсов кнопки
    нет — заголовок и поиск."""
    html = _html()
    assert "Узнать об ИИ-мозге" not in html and "Discover AI Brain" not in html and "andre.technology/ai-strategy/" not in html
    assert "Обучаем" not in html and "nav.training" not in html and "nav.change" not in html
    home = {"hero": 1, "maturity": 2, "mapping": 2, "playbook": 2, "deploy": 2, "support": 2, "cases": 0, "pricing": 0, "faq": 2, "start": 1}
    secs = dict((m.group(1), m.group(0)) for m in re.finditer(r'<section class="slide[^"]*" id="([a-z]+)".*?</section>', html, re.S))
    assert list(secs) == SLIDES, list(secs)
    cta = ('href="https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/" '
           'data-href-ru="https://maturity.andre.technology/?lang=ru"><span data-i18n="s10.cta">Начать <span class="pv">ИИ-трансформацию</span></span>')
    assert {sid: secs[sid].count(cta) for sid in SLIDES} == home, "кнопка — у каждого экрана, кроме цен"
    assert {sid: secs[sid].count('data-i18n="s10.cta"') for sid in SLIDES} == home, "других кнопок с этой подписью нет"
    assert "'s10.cta': 'Start <span class=\"pv\">AI transformation</span>'" in html
    for sid, n in home.items():
        s = secs[sid]
        if n == 2:
            assert s.count(' cta-s">') == 1 and s.count(' cta-v">') == 1 and s.index(' cta-s">') < s.index(' cta-v">'), sid
    assert '<a class="btn st d2 cta-s" href="https://maturity.andre.technology/?lang=ru"' in secs["hero"]
    assert '<a class="btn st d2 cta-s" href="https://maturity.andre.technology/?lang=ru"' in secs["start"]
    deck = html[html.index('<section class="slide'):html.rindex('</section>')]
    assert "data-ask=" not in deck and "data-lead=" not in deck, "на экранах главной — одна кнопка, без вопроса и заявки"
    # лендинг ИИ-стратегии: вопрос «сначала диагностика?» перед интервью и плейбуком — как был; кнопки главной у него нет
    assert "strategy: ['" in html and "map: ['" in html and "platform: ['" not in html and 'data-ask="platform"' not in html
    assert "'С ней карта процессов точнее. 30 минут, без звонков.', 'Сначала диагностика', 'Сразу к интервью']" in html
    assert "'It makes the process map sharper. 30 minutes, no calls.', 'Assessment first', 'Straight to the interview']" in html
    assert "var df = k === 'strategy' || k === 'map', fh = df ? diagUrl() : entryUrl('strategy', curN());" in html
    assert """$$('[data-ask="strategy"], [data-ask="map"], #pth [data-step="strategy"]').forEach(function (a) {""" in html
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        page = _read(rel)
        assert page.count('data-ask="strategy"') == 5 and page.count('data-ask="map"') == 1, rel
        assert 'data-i18n="s10.cta"' not in page and not re.search(r'class="[^"]*\bcta-[sv]\b', page), rel


def test_seat_price_formula():
    """FR-SITE157 (ред. 01.12, ответы владельца). ИИ ОС — «для Нейрония так же, как на Нейронии»: в месяц N × (20 − 10/3·log10 N), как
    workforcePrice в nr-page (src/data/pricing.ts): для одного $20, у пятерых $88, дальше к $10 за человека, суммы целые и круглые;
    Pro — до 10 человек, Team — до 100, больше 100 — по запросу; со своим ключом — $19. Консультант — от $59 за воркфлоу."""
    import math
    js = _calc_js()
    # владелец 02.12 (ночь): «цена одна в ценах», «из FAQ тоже убери цены ИИ ОС» — формулы ИИ ОС на сайте нет; сама формула —
    # на neuronium.ai (nr-page, src/data/pricing.ts), здесь — проверка, что она не разошлась с прежней (если цены вернут)
    assert "var MAXN = 249, RNG_MAX = 249;" in js and "RNG_FREE" not in js and "CONSULT" not in js and "WORKFLOW" not in js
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
    # владелец 02.12 (ночь): «цена одна в ценах» — у Нейрония цены нет, только ссылка (с 04.12, вечер — в строке «Внедрение», FR-SITE198)
    assert "ad-os-p" not in _html() and "osP:" not in js and "/* Нейроний — ссылкой в строке «Внедрение»" in js
    assert "own:" not in js and "$19/мес со своим ключом" not in js and "own AI key" not in js, "владелец 02.12: «or $19/mo with your own AI key — убери»"
    assert "своим ключом ИИ-провайдера" not in _html() and "own AI provider key" not in _html(), "и в FAQ свой ключ не упоминаем"
    assert "pkgPrice" not in js and "bxP" not in js and "addOs:" not in js


def test_ai_os_tiers():
    """FR-SITE170 (ред. 03.12, вечер, третий круг) → FR-SITE198 (ред. 04.12, вечер) → FR-SITE214 (ред. 04.12, ночь). Владелец: «Ценники
    я тебе сейчас вышлю. Правильные»; «скидок нет» — подписка в месяц по числу сотрудников: 1 — $19; 2–3 — $49; 4–10 — $99; 11–30 — $249;
    31–48 — $390; 49–98 — $790; 99–148 — $1 190; 149–198 — $1 590; 199–248 — $1 990; 249+ — по запросу. Бесплатного первого процесса
    нет («в конце бесплатная диагностика и первый процесс можешь убрать») — ползунок от одного сотрудника; под ценой — ИИ-навыков, по
    десять на сотрудника («250 сотрудников. Значит, там 2500 процессов можно сделать… 2500 ИИ-навыков»)."""
    import math
    js = _calc_js()
    html = _html()
    m = re.search(r"var PB_TIERS = (\[\[.*?\]\]);", js)
    assert m, "сетка цен"
    tiers = json.loads(m.group(1))
    assert tiers == [[1, 19], [3, 49], [10, 99], [30, 249], [48, 390], [98, 790], [148, 1190], [198, 1590], [248, 1990]]
    assert "var MAXN = 249, RNG_MAX = 249;" in js

    def price(n):
        for top, p in tiers:
            if n <= top:
                return p
        return None
    owner = {1: 19, 2: 49, 3: 49, 4: 99, 10: 99, 11: 249, 30: 249, 31: 390, 48: 390, 49: 790, 98: 790, 99: 1190, 148: 1190,
             149: 1590, 198: 1590, 199: 1990, 248: 1990}
    assert {n: price(n) for n in owner} == owner and price(249) is None and price(1000) is None
    assert "function pbPrice(n) { for (var i = 0; i < PB_TIERS.length; i++) if (n <= PB_TIERS[i][0]) return PB_TIERS[i][1]; return null; }" in js
    assert "var S = more ? null : pbPrice(n);" in js and "more = n >= MAXN" in js
    # в месяц; бесплатной ступени у ползунка нет
    assert "$('#pb-per').textContent = S ? P.month : '';" in js
    assert "month: 'в месяц'," in js and "month: 'per month'," in js
    assert "rg.setAttribute('aria-valuetext', P.emp(n, more));" in js
    for gone in ("RNG_FREE", "state.free", "P.first", "first: '", "P.free", "free: '", "start: 'Начать бесплатно'", "start: 'Start free'",
                 "s8.first", "Первый процесс — бесплатно", "First process free", "PB_SKILLS", "pb-tier", "pb-skills", "skFirst", "tierTop",
                 "P.tier(", "tier: function"):
        assert gone not in html, gone
    # ИИ-навыков — по десять на сотрудника, под ценой
    assert "function pbSkills(n) { return n * 10; }" in js
    assert "$('#pb-sk').textContent = P.skills(pbSkills(Math.min(n, MAXN)), more);" in js
    assert '<p class="pb-sk" id="pb-sk">50 ИИ-навыков</p>' in html, "до скрипта — пять сотрудников, 50 ИИ-навыков"
    assert "skills: function (k, more) { return grp(k, 'en') + (more ? '+' : '') + ' AI skills'; }," in js
    # только прайс: без зачёркнутой цены, без «−10%», без копеек и без слова «скидка» на странице
    assert "roll($('#pb-num'), S ? big(S) : P.req, quiet);" in js
    assert "function big(d) { return thin(money(d, L).slice(1)); }" in js
    seen = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S)
    for gone in ("pb-was", "pb-old", "pb-off", "pbDeal", "PB_OFF", 'class="ct"', ".t-pr .ct", "−10%", "10% off", "17,10", "17.10", "2 691", "2,691"):
        assert gone not in seen, gone
    assert "скидк" not in seen and "discount" not in seen.lower()
    # деньги — целые доллары: «$1 490» (разряды неразрывным пробелом), по-английски «$1,490»
    assert "function money(d, L) { return '$' + grp(Math.round(d), L); }" in js
    assert "function grp(d, L) { return String(d).replace(/\\B(?=(\\d{3})+(?!\\d))/g, L === 'en' ? ',' : '\xa0'); }" in js
    # ползунок: 1…249 по логарифму, край — «249+» (по запросу); 5 сотрудников — 292
    assert "function posToN(v) { return Math.max(1, Math.min(RNG_MAX, Math.round(Math.pow(RNG_MAX, Math.max(0, v) / 1000)))); }" in js
    assert "function nToPos(n) { return n >= RNG_MAX ? 1000 : Math.round(Math.log(Math.max(1, n)) / Math.log(RNG_MAX) * 1000); }" in js

    def n_to_pos(n):
        return 1000 if n >= 249 else round(math.log(max(1, n)) / math.log(249) * 1000)

    def pos_to_n(v):
        return max(1, min(249, round(249 ** (max(0, v) / 1000))))
    assert n_to_pos(5) == 292 and n_to_pos(1) == 0 and pos_to_n(0) == 1 and pos_to_n(1000) == 249
    assert 'id="emp-n" type="range" min="0" max="1000" step="1" value="292"' in html
    # ползунком достаётся каждое число до ста, каждая ступень сетки и «249+»
    assert all(pos_to_n(n_to_pos(n)) == n for n in range(1, 101))
    got = set(price(pos_to_n(v)) for v in range(0, 1001))
    assert got == set(p for _, p in tiers) | {None}, got
    assert "$('#emp-n').addEventListener('input', function (e) { state.emp = posToN(+e.target.value); renderCalc(); });" in js
    assert "if (v >= 1) { state.emp = Math.min(v, MAXN); renderCalc(); }" in js, "набранное число — до «249+»"
    assert "gs.innerHTML = S ? t(gs.getAttribute('data-i18n')) : P.contact;" in js
    # «Связаться» при 249+ открывает заявку — порог тот же, что у цены
    assert "if (curN() < MAXN) return;\n      e.preventDefault(); openLead(leadSource(state.pkg), 'quote'); });" in js
    assert "OS_TIERS" not in js and "seatPrice" not in js and "osTier" not in js


def test_pricing_controls_and_cards():
    """FR-SITE170 (ред. 03.12) → FR-SITE198 (ред. 04.12, вечер) → FR-SITE214 (ред. 04.12, ночь). Владелец 03.12: «где прайс двигаю —
    это один виджет, одна рамка… самую топовую минималистичную»; «фиолетово-оранжевые переходы не надо». 04.12, вечер: «в прайсе не AI
    Playbook, а AI Transformation»; «пунктирные линии — мусорно»; «Closed AI model — secured». 04.12, ночь: «И не надо вот так вот
    справа… просто напиши, что в себя включает… AI зрелость… бесплатно… систематизация бизнеса… плейбук и трансформации… файлы для
    внедрения, там типа Claude, кодекса нейроний… И поддержка после запуска»; «2500 и навыков»; «в конце бесплатная диагностика и первый
    процесс можешь убрать». Слева — надзаголовок, заголовок «ИИ-трансформация в одной подписке», строка «Помесячно, по числу
    сотрудников»; справа — одна рамка: название и защищённая ИИ-модель, цена в месяц, под ней — ИИ-навыков, ползунок с числом, пять
    пунктов «что входит» — каждый одной строкой слева, кнопка «Начать ИИ-трансформацию». Строки «Первый процесс — бесплатно» нет."""
    sec = _pricing()
    html = _html()
    assert '<div class="inner split pr-split">' in sec and '<div class="pr-r st d1" id="pkgs">' in sec
    assert sec.index('class="pr-h st"') < sec.index('id="pkgs"'), "слева — заголовок, справа — рамка цен"
    assert ('<h2 class="h2" data-i18n="s8.h"><span class="l"><span class="pv nw">ИИ-трансформация</span></span><span class="l">в '
            '<span class="go">одной подписке</span></span></h2>') in sec
    assert ("""'s8.h': '<span class="l"><span class="pv nw">AI Transformation</span></span><span class="l">in <span class="go">one """
            """subscription</span></span>'""") in html
    assert '<p class="lede one" data-i18n="s8.sub">Помесячно, по числу сотрудников</p>' in sec and "'s8.sub': 'Monthly, priced by headcount'" in html
    # одна рамка: название → цена в месяц → ИИ-навыков → ползунок → что входит → кнопка
    assert sec.count('<article class="pb-card"') == 1 and 'class="tier"' not in sec and 'class="tiers"' not in html
    card = sec[sec.index('<article class="pb-card"'):sec.index('</article>')]
    order = ['data-i18n="pb.n">ИИ-трансформация</p>', 'data-i18n="pb.lock">Защищённая ИИ-модель</span>', 'id="pb-num"', 'id="pb-per"',
             '<p class="pb-sk" id="pb-sk">', 'id="emp-n" type="range" min="0" max="1000" step="1" value="292"',
             'id="emp-in" type="text" inputmode="numeric"', '<ul class="pb-inc">',
             'data-pick="strategy"><span data-i18n="s8.c.strategy">Начать ИИ-трансформацию</span>']
    at = [card.index(k) for k in order]
    assert at == sorted(at), "порядок в рамке"
    assert card.rstrip().endswith('</a>'), "после кнопки в рамке ничего нет"
    assert sec.count('id="emp-n"') == 1 and sec.count('id="ad-os"') == 1 and '<a class="ad"' not in html and "'ad.os'" not in html
    # что входит — пять пунктов, каждый одной строкой слева: значок и текст, справа ничего; ИИ-зрелость — первой, «бесплатно» оранжевым
    items = re.findall(r'<li><i class="fa-solid (fa-[a-z-]+)" aria-hidden="true"></i><span data-i18n="pb\.s(\d)">(.*?)</span></li>', card)
    assert [(ic, n) for ic, n, _ in items] == [("fa-gauge-high", "1"), ("fa-sitemap", "2"), ("fa-book-open", "3"), ("fa-file-arrow-down", "4"),
                                               ("fa-life-ring", "5")], items
    assert [re.sub(r"<[^>]+>", "", t) for _, _, t in items] == ["ИИ-зрелость — бесплатно", "Систематизация бизнеса", "Плейбук ИИ-трансформации",
                                                               "Файлы для внедрения: Claude, Codex, Нейроний", "Поддержка после запуска"]
    assert '<span data-i18n="pb.s1">ИИ-зрелость — <b class="fr">бесплатно</b></span>' in card
    assert card.count("<li>") == 5 and "<b data-i18n=" not in card and "pb.v" not in html, "справа у пунктов ничего нет"
    # «Файлы для внедрения» — Claude, Codex и Нейроний ссылкой (адрес — по языку)
    assert ('<span data-i18n="pb.s4">Файлы для внедрения: Claude, Codex, <a id="ad-os" href="https://neuronium.ai/ru/" '
            'data-href-ru="https://neuronium.ai/ru/" data-href-en="https://neuronium.ai/" target="_blank" rel="noopener">Нейроний</a></span>') in card
    assert ("'pb.s4': 'Deployment files: Claude, Codex, <a id=\"ad-os\" href=\"https://neuronium.ai/\" data-href-ru=\"https://neuronium.ai/ru/\" "
            "data-href-en=\"https://neuronium.ai/\" target=\"_blank\" rel=\"noopener\">Neuronium</a>'") in html
    for k, v in (("pb.n", "AI Transformation"), ("pb.lock", "Secured AI model"), ("pb.s1", 'AI maturity — <b class="fr">free</b>'),
                 ("pb.s2", "Business systematization"), ("pb.s3", "AI Transformation Playbook"), ("pb.s5", "Support after launch"),
                 ("s8.c.strategy", "Start AI transformation")):
        assert "'%s': '%s'" % (k, v) in html, k
    # убрано: «первый процесс — бесплатно», «Открывается и в Нейронии», тариф, разовая оплата, «закрытая модель», «программа установки»
    seen = re.sub(r"/\*.*?\*/", " ", re.sub(r"<!--.*?-->", " ", html, flags=re.S), flags=re.S)
    for gone in ("s8.first", "t-foot", "Первый процесс — бесплатно", "First process free", "pb-nr", "'pb.nr'", "Also opens in", "Открывается и в",
                 "pb-skl", "'pb.sk'", "one-time", "One-time", "разово", "Разово", "Closed AI model", "Закрытая ИИ-модель", "systematized",
                 "install program", "Программа <span", "ИИ-плейбук</p>", "'pb.n': 'AI Playbook'", "pb-fn", "fns:", "pb-desc", "наборы ИИ-навыков",
                 "100 ИИ-сотрудников", "100 AI employees", "ad.oss"):
        assert gone not in seen, gone
    assert 'ad.h' not in html and sec.count('class="num"') == 1, "в ценах одна цена"
    assert "Private model" not in html and 'id="ad-cons"' not in sec and "ИИ-консультант" not in sec and "wfP" not in html and "партнёр" not in sec
    assert '≈' not in sec and 'Рекомендуем' not in sec and 'id="period"' not in sec and "−17%" not in html
    # без пунктира и «точек-проводников» (владелец: «пунктирные линии — мусорно»)
    css = html[html.index("  /* ===== 8. цены (владелец 03.12"):html.index("  /* ===== 9. вопросы ===== */")]
    assert "dashed" not in css and "dotted" not in css and '<i aria-hidden="true"></i><b' not in card
    assert ".pb-inc li > span { flex: 1 1 auto; min-width: 0; font-weight: 600; color: #fff; }" in css
    assert ".pb-inc .fr { font-weight: 600; color: var(--o2); }" in css
    assert ".pb-sk { margin: 0.6rem 0 0; font-size: 14px; line-height: 1.35; color: #fff; }" in css
    # без фиолетово-оранжевых переходов: рамка, дорожка ползунка, поле числа и кнопка — одним цветом
    for gone in ("#8854F3", "#F97316", "rgba(136,84,243", "rgba(249,115,22", "gradientShimmer", "#a071ff, #ff8a33", "border-box"):
        assert gone not in css, gone
    assert css.count("linear-gradient(") == 1 and "background: linear-gradient(#fff, #fff) 0 0 / var(--fill) 100% no-repeat, rgba(255,255,255,0.14);" in css
    assert ".pb-card { --nf: 60px; position: relative; display: flex; flex-direction: column; padding: 1.55rem 1.6rem 1.3rem; border-radius: 26px;" in css
    assert "border: 1px solid rgba(255,255,255,0.11); background: #0a0a0e; }" in css
    assert ".emp-in:focus { border-color: rgba(255,255,255,0.6); box-shadow: 0 0 0 3px rgba(255,255,255,0.08); }" in html
    js = _calc_js()
    assert "empIn.addEventListener('input'" in js and "state.emp = Math.min(v, MAXN)" in js
    # «По запросу» — свой класс: .ask — это всплывающая подсказка
    assert "var row = $('#pb-row'); row.classList.toggle('req', !S);" in js and ".t-pr .req .num {" in html
    assert ".t-pr .ask" not in html and "row.classList.toggle('free'" not in js
    # телефон: «Сотрудников» и число строкой, ползунок под ними во всю ширину; ужатие не мельче 0,9; на невысоком — без строки-повтора
    assert ".emp { flex-wrap: wrap; justify-content: space-between; gap: 0.15rem 0.5rem; margin-top: 0.9rem; }" in css
    assert ".emp .rng { order: 1; flex: 1 1 100%; height: 40px; }" in css
    assert "@container stage (max-width:767px) and (max-height:700px) { #pricing .pr-h .lede { display: none; }" in html
    assert "#pricing .pb-inc { gap: 0.45rem; padding-top: 0.75rem; } #pricing .emp .rng { height: 34px; } }" in css
    assert "zmin = SW() < 768 ? 0.9 : 0.5" in js
    # телефон: пункты — 12 px, длинный переносится под свой текст, а не мельчит весь список (владелец: «не мельчи сильно»)
    assert ".pb-inc li { gap: 0.5rem; font-size: 12px; }" in css and "--pbk" not in css
    assert ".pb-name { font-size: 11.5px; letter-spacing: 0.16em; white-space: nowrap; }" in css
    # компьютер: колонка заголовка не шире своей дорожки — длинный заголовок ужимается, а не уходит за экран (окно 1024…1179)
    assert ".split > :first-child { justify-self: end; max-width: 100%; text-align: right; }" in html
    # прежних цен (01.12, 30.11) в стилях нет
    for gone in (".pr-n ", ".t-box", ".t-hl", ".t-incl", ".t-note", ".pr-sub"):
        assert gone not in html, gone


def test_every_card_has_its_own_button_and_team_box():
    """FR-SITE170 (ред. 02.12 вечер) → FR-SITE198. Кнопка карточки ведёт в продукт с пакетом, размером и языком (FR-SITE140/141); от 251
    — «Связаться» (заявка). Строки тарифа («до 29 сотрудников») нет (владелец 04.12, вечер: «one-time up to 29 employees — убери, это
    ежемесячная подписка»): размер команды — в поле числа, у цены — «в месяц»."""
    js = _calc_js()
    html = _html()
    assert "go.setAttribute('href', S ? entryUrl('strategy', n) : 'mailto:admin@andre.technology?subject=' + encodeURIComponent(leadSource('strategy')));" in js
    assert "if (S) go.removeAttribute('aria-haspopup'); else go.setAttribute('aria-haspopup', 'dialog');" in js
    assert 'id="pb-tier"' not in html and 'id="pb-skills"' not in html and "tier: function" not in html


def test_251_plus_is_on_request_and_opens_the_lead_form():
    """FR-SITE158 (ред. 01.12). От 251 сотрудника — «По запросу» и «Связаться»: прежняя заявка; до 251 — ссылка в продукт с пакетом,
    числом, языком и промокодом партнёра (FR-SITE140/141)."""
    js = _calc_js()
    assert "if (curN() < MAXN) return;\n      e.preventDefault(); openLead(leadSource(state.pkg), 'quote'); });" in js
    assert "return PRODUCT + '?pkg=' + pkg + '&emp=' + Math.min(n, MAXN) + '&period=' + state.period + '&lang=' + state.lang + REF;" in js
    html = _html()
    assert html.index("var REF = (function () {") < html.index("go(start, true);"), "промокод читается до перезаписи адреса"


def test_price_fit_has_no_transitions_to_wait_for():
    """FR-SITE149 (ред. 30.11): подгонка цены меряет в том же кадре — у ужимаемого переходов нет. Ред. 04.12, ночь (NFR-SITE118): после
    загрузки шрифта раскладка и подгонка считаются сразу и ещё раз через два кадра. Ред. 05.12 (FR-SITE220): и FAQ — ширина кнопки в ряду
    кружка меряется шрифтом (запасной уже — кнопка заходила на кольцо кружка)."""
    html = _html()
    assert "#pkgs .t-pr, #pkgs .t-pr *, #pricing .frame > .inner { transition: none !important; }" in html
    js = _calc_js()
    assert "$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });" in js
    assert "inn.style.zoom = ''; fitPrices();" in js
    assert "var f = function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); pinFaq(); };" in html
    assert "document.fonts.ready.then(fontLay);" in html


def test_faq_is_one_list_of_questions():
    """FR-SITE159 → FR-SITE171 → FR-SITE199 (ред. 04.12, вечер). Владелец: «"From AI maturity to a ready plan" — тоже ведь не то: там не
    готовый план, а уже готовые сотрудники и поддержка»; «вопросов пусть 8 максимум будет»; «не мельчи сильно». На компьютере заголовок
    «От ИИ-зрелости до ИИ-сотрудников» слева, вопросы справа (пара .split, как кейсы и цены); восемь вопросов по экранам пути: диагностика
    → маппинг → плейбук → внедрение → поддержка, потом цена, «сами ли», безопасность; вопрос — в одну строку; открыт один ответ за раз.
    Платформы внедрения названы здесь (Claude, ChatGPT, Codex, n8n, Нейроний), а не на экране «Внедрение»; цена — подписка в месяц;
    безопасность — защищённая ИИ-модель."""
    html = _html()
    assert '<div class="frame"><div class="inner split faq-split">' in html
    assert "@container stage (min-width:1024px) { .faq-split > .fq-r { justify-self: start; width: min(100%, 36rem); } }" in html
    assert ".frame > .inner.faq {" not in html, "одной колонки по центру больше нет"
    assert ".qa summary > span { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }" in html
    faq = html[html.index('<section class="slide" id="faq"'):html.index('<section class="slide scene scene-r" id="start"')]
    assert faq.index('class="fq-l st"') < faq.index('class="fq-r st d1"'), "заголовок слева, вопросы справа"
    assert "data-tab" not in html and ".faq .tabs" not in html and "'ft." not in html and 'class="tabs' not in faq
    assert '<span class="l">От <span class="go">ИИ-зрелости</span></span><span class="l">до <span class="pv nw">ИИ-сотрудников</span></span>' in faq
    assert """'s9.h': '<span class="l">From <span class="go">AI maturity</span></span><span class="l">to <span class="pv nw">AI employees</span></span>'""" in html
    assert "готового плана</span>" not in html and "a ready plan</span>" not in html
    qs = re.findall(r'data-i18n="fq\.(q\d)">([^<]+)<', faq)
    assert [q for q, _ in qs] == ["q%d" % i for i in range(1, 9)], qs
    assert [q for _, q in qs] == ["С чего начать?", "Что такое маппинг?", "Что такое ИИ-плейбук?", "Как подключить ИИ-сотрудников?",
                                  "Что входит в поддержку?", "Сколько это стоит?", "Можно ли всё сделать самим?", "Это безопасно?"]
    assert faq.count("<details") == 8 and "fq.q9" not in html and "'fq.g1'" not in html and "'fq.s1'" not in html
    en = re.findall(r"'fq\.(q\d)': \"([^\"]+)\"", html)
    assert [q for q, _ in en] == ["q%d" % i for i in range(1, 9)] and all(("'fa.%s': \"" % q) in html for q, _ in en)
    assert [q for _, q in en] == ["Where do I start?", "What is mapping?", "What is the AI Playbook?", "How do I connect AI employees?",
                                  "What does support include?", "How much does it cost?", "Can we do it all ourselves?", "Is it secure?"]
    for q in [q for _, q in qs] + [q for _, q in en]:
        assert len(q) <= 34, q
    # по экранам: зрелость — бесплатно, маппинг — систематизация («как есть»), плейбук — что забирает ИИ и что остаётся команде («как
    # будет»), внедрение — платформы (только здесь), поддержка — дообучение на ваших данных
    assert "бесплатной ИИ-диагностики" in faq and "Систематизация бизнеса." in faq and "карту процессов «как есть» (AS-IS)" in faq
    assert "какие решения остаются за командой (процесс «как будет», TO-BE)" in faq
    assert "Выберите платформу — Claude, ChatGPT, Codex, n8n или Нейроний — и по инструкции из плейбука подключите ИИ-сотрудников" in faq
    assert "Pick a platform — Claude, ChatGPT, Codex, n8n or Neuronium — and follow the playbook" in html
    assert "как дообучать ИИ-сотрудников на ваших данных" in faq and "how to train AI employees on your data" in html
    # цена — подписка в месяц, та же сетка, что в ценах (FR-SITE214, владелец 05.12: «1 $19; … 199–248 $1 990; 249+ По запросу»):
    # от 249 — по запросу, по 10 ИИ-навыков на сотрудника; разовой оплаты и «первого процесса бесплатно» нет
    assert ("Диагностика — бесплатно. ИИ-трансформация — подписка в месяц по числу сотрудников: от $19 за одного до $1\xa0990 за 248; "
            "от 249 — по запросу. По 10 ИИ-навыков на сотрудника.") in faq
    assert ("AI transformation is a monthly subscription priced by headcount: from $19 for one employee to $1,990 for 248; 249 and more — "
            "on request. 10 AI skills per employee.") in html
    assert "разово" not in faq and "one-time" not in html and "Первый процесс — бесплатно" not in faq and "first process is free" not in html
    assert "защищённой ИИ-модели" in faq and "secured AI model" in html and "закрытой ИИ-модели" not in html and "closed AI model" not in html
    assert '<p class="lede one" data-i18n="s9.p">Веду весь путь — от интервью до поддержки</p>' in faq
    assert "'s9.p': 'I lead the way — from interviews to support'" in html
    assert "ИИ ОС" not in re.sub(r"<!--.*?-->", " ", faq, flags=re.S) and "How much is AI OS?" not in html and "$1 330" not in faq
    assert "Can we do it all ourselves?" in html and "онсультант" not in faq
    assert ("$$('.qa').forEach(function (qa) { qa.addEventListener('toggle', function (e) { var d = e.target; if (!d.open) return; "
            "$$('details', qa).forEach(function (o) { if (o !== d) o.open = false; }); }, true); });") in html, "открыт один ответ"


def test_faq_never_scrolls_and_stays_clear_of_the_bubble():
    """NFR-SITE117 (владелец 04.12, вечер: «когда открываются — чтобы страница не листалась, у нас всегда статично, и разметка для всех
    экранов норм, и не мельчи сильно»). FAQ держит место под самый длинный ответ (невидимый образец той же ширины): раскрытый ответ растёт
    вниз, заголовок и вопросы над ним стоят, экран не листается; не влезает — строки вопросов плотнее (--qp), но не плотнее 8 px на
    компьютере и 5 px на телефоне. Ничего не уходит под кружок и письмо: на компьютере у FAQ справа то же место под кружок, что у цен; в
    одну колонку место под ответ меряется до верха кнопки письма; на невысоком телефоне — без подписи «FAQ» и строки под заголовком.
    Ред. 04.12, ночь (FR-SITE205): под списком — кнопка «Начать ИИ-трансформацию», место под список — без неё. Ред. 05.12 (FR-SITE217;
    владелец: «а чет на мобиле кружок мелкий да и пофиг что он заходит за элементы»): на главной кружок на FAQ не прячется ни на
    телефоне, ни в мобильной версии 768…1023 — место под ответ меряется до верха кружка; список с кнопкой над ним не помещается
    (360×640) — место до низа экрана, кружок и письмо заходят на низ списка. У других страниц в мобильной версии 768…1023 в окне ниже
    1000 px кружок на ценах и FAQ прячется, как прежде. В браузере проверено на 13 размерах (SPEC-SITE.md, NFR-SITE117, NFR-SITE118),
    по-русски и по-английски, каждый ответ раскрыт."""
    html = _html()
    assert "function faqTallest(qa) {" in html and "function pinFaq() {" in html
    assert "m.className = 'qa qa-m'; m.setAttribute('aria-hidden', 'true');" in html
    assert ".qa.qa-m { position: absolute; left: 0; right: 0; top: 0; border: 0; visibility: hidden; pointer-events: none; }" in html
    assert "if (two) return { L: L, H: H, c: Math.max(L, H), r: Math.max(L + A, H) };" in html
    assert "var top = off(qa) - off(f); return { L: L, H: H, c: top + L, r: top + L + A };" in html
    # не влезает — строки вопросов плотнее, но не плотнее 8 / 5 px
    assert "function qpx() { return parseFloat(getComputedStyle($('summary', qa)).paddingTop); }" in html
    assert "var qp = qpx(), lo = two ? 8 : 5, q1 = qp - (b.r - av) / (2 * rows.length);" in html
    # компьютер: сначала поля не меньше 10 px при списке по середине, потом — список выше середины и поля до 8 px (FR-SITE211)
    assert "var q0 = Math.max(10, qpx() - need() / ((b.c < avC ? 1 : 2) * rows.length));" in html
    assert "f.style.setProperty('--qp', Math.max(lo, q1).toFixed(1) + 'px'); b = box();" in html
    assert "return q1 >= lo || b.r <= av + 2;" in html
    assert "padding: var(--qp, clamp(0.9rem, 2.2cqh, 1.25rem)) 0;" in html
    assert "@container stage (max-width:767px) and (max-height:700px) { #faq .qa summary { padding: var(--qp, 0.72rem) 0; } }" in html
    assert "@container stage (max-width:767px) and (max-height:650px) { #faq .qa summary { padding: var(--qp, 0.6rem) 0; } }" in html
    # ответ растёт вниз: блок не центруется по высоте раскрытого списка
    assert "#faq .frame > .inner.faq-split { min-height: 0; align-items: start; }" in html
    assert "var mt = (two ? Math.max(0, Math.min(Math.round((avC - b.c) / 2), Math.floor(av - b.r))) : 0) + 'px';" in html
    assert "faqRO.observe($('#faq .inner')); faqRO.observe($('#faq .frame'));" in html and "window.addEventListener('resize', pinFaq); pinFaq();" in html
    # «не мельчи сильно»: ответ на телефоне — 14 px
    assert "@container stage (max-width:767px) { #faq .qa details p { font-size: 14px; line-height: 1.55; margin-bottom: 0.85rem; } }" in html
    # кружок и письмо: на компьютере справа — место под кружок, как у цен; в одну колонку — до верха кружка (главная) или кнопки письма
    assert ("@container stage (min-width:1024px) { #pricing .frame > .inner, #faq .frame > .inner { padding-right: calc(var(--bs) * 0.902 + "
            "var(--mwc) + 14px - var(--gut)); }") in html
    assert "var bp = CTAV && $('#bubble-probe'), mo = bp && bp.offsetWidth ? bp : mw;" in html
    assert ("if (!two && mo && mo.offsetWidth) { var mr = rr(mo), qr = rr(qa); if (qr.left + qr.width > mr.left) avM = fr.clientHeight - "
            "(SH() - mr.top) - 8 - parseFloat(cs.paddingTop) - cb; }") in html
    assert "if (avM != null) av = Math.min(av, avM);" in html
    # кнопка под списком (главная): место под список — без неё; с ней не помещается над кружком — место до низа экрана, кружок и
    # письмо остаются на месте и заходят на низ списка (FR-SITE217: письмо и кружок не прячутся)
    assert "cb = !two && cv && cv.offsetHeight ? cv.offsetHeight + parseFloat(getComputedStyle(cv).marginTop) : 0," in html
    assert "if (!fit() && avM != null && av < av0 && CTAV) { av = av0; fit(); }" in html
    assert "mw-off" not in html and "faqMw" not in html
    assert ("@container stage (max-width:767px) and (max-height:700px) { #faq .fq-l .lede, #faq .fq-l .kicker { display: none; } "
            "#faq .qa summary { font-size: 14.5px; } }") in html
    # закрытый список на компьютере — по середине места до обычного нижнего поля (FR-SITE211), под ним — место под самый длинный ответ
    assert "avC = two ? av0 - Math.max(0, sB - parseFloat(cs.paddingBottom)) : av0;" in html
    assert "#faq .frame { padding-bottom: calc(16px + var(--safe-b, env(safe-area-inset-bottom, 0px))); } }" in html
    # другие страницы: в мобильной версии 768…1023 в невысоком окне кружок на ценах и FAQ прячется; на главной — нет (!CTAV)
    assert "var id = ORDER[idx], dense = !CTAV && DENSE.test(id), pf = !CTAV && (id === 'pricing' || id === 'faq');" in html
    assert "root.classList.toggle('bub-pf', pf);" in html
    assert ("@container stage (min-width:768px) and (max-width:1023px) and (max-height:999px) { html.bub-pf .head, html.bub-pf .ring, "
            "html.bub-pf .tip, html.bub-pf #bcap { opacity: 0; visibility: hidden; pointer-events: none;") in html


def test_final_slide_without_path_block():
    """FR-SITE160 (ред. 01.12, FR-SITE172). Финал — «Масштабируйте бизнес без роста штата», кнопка «Начать ИИ-трансформацию»;
    последнего блока «Путь» нет («последний блок убери»), политика и условия (FR-SITE96) — на финале."""
    html = _html()
    start = html[html.index('id="start"'):html.index('<!-- page:deck:end -->')]
    # владелец 03.12: «Scale your business (скейл белые, остальное оранж,) your headcount — фиолетов»
    assert 'data-i18n="s10.l1">Масштабируйте <span class="go">бизнес</span></span>' in start and "без роста <span class=\"pv\">штата</span>" in start
    assert "'s10.l1': 'Scale <span class=\"go\">your business</span>', 's10.l2': 'not <span class=\"pv\">your headcount</span>'" in html
    assert 'data-i18n="s10.cta">Начать <span class="pv">ИИ-трансформацию</span>' in start
    assert "'s10.cta': 'Start <span class=\"pv\">AI transformation</span>'" in html
    assert 'id="path"' not in html and 'id="pth"' not in html
    assert 'href="/privacy/ru/"' in start and 'href="/terms/ru/"' in start and 'class="legal st-legal"' in start
    assert "Антрополит" not in html


def test_final_slide_social_icons():
    """FR-SITE181 (владелец 03.12): «соцсети внизу на последнем слайде поставь только иконки: на русском: ютуб, инст, тикток, телеграм,
    линкдин и почта; англ: ютуб, инст, тикток, х, линкдин и почта — значки однотонные». Строка значков — над копирайтом финала, без
    подписей; Telegram — только по-русски, X — только по-английски, на том же месте; почта — последней; цвет один, без брендовых цветов."""
    html = _html()
    start = html[html.index('id="start"'):html.index('<!-- page:deck:end -->')]
    soc = start[start.index('<div class="soc"'):start.index('</div>', start.index('<div class="soc"'))]
    labels = re.findall(r'aria-label="([^"]+)"', soc)
    assert labels == ["Соцсети", "YouTube", "Instagram", "TikTok", "Telegram", "X", "LinkedIn", "admin@andre.technology"], labels
    assert 'aria-label="Telegram" data-only="ru"' in soc and 'aria-label="X" data-only="en"' in soc
    assert 'href="mailto:admin@andre.technology"' in soc and "fa-envelope" in soc
    assert 'data-href-en="https://www.youtube.com/@andre.dataist"' in soc and 'data-href-ru="https://www.youtube.com/@andre_dataist"' in soc
    assert soc.count("<span") == 0, "только значки, без подписей"
    assert start.index('<div class="soc"') < start.index("2026 &copy;"), "значки — над копирайтом"
    css = html[html.index("  .soc { "):html.index("  .soc a:focus-visible")]
    assert "color: rgba(255,255,255,0.58)" in css and "linear-gradient" not in css and "#8854F3" not in css and "#F97316" not in css


def test_cases_search_by_task_or_website():
    """FR-SITE161 (ред. 03.12). «В кейсах нужен поиск — вбить свой кейс и найти, как его решить; можно вбить свой сайт — подкинуть кейсы»:
    строка поиска открывает кейсы во весь экран; база — сценарии Нейрония (assets/cases/<язык>.json); адрес сайта читает
    ретранслятор (без него — слова адреса и выбор сферы)."""
    html = _html()
    assert '<form class="cs-q" id="cs-q" role="search"' in html and '<div class="cx" id="cx" hidden' in html
    # владелец 03.12: «фиолетово-оранжевые — давай не делаем переходы все эти»: поиск и карточка кейса — без переходов цвета
    cx_css = html[html.index("  /* ===== кейсы: строка поиска на экране"):html.index("  .cx-act {")]
    for gone in ("linear-gradient(120deg, rgba(160,113,255", "rgba(255,138,51", "#8854F3, #F97316", "rgba(249,115,22,0.35)", "border-box"):
        assert gone not in cx_css, gone
    assert ".cs-q:focus-within, .cx-q:focus-within { border-color: rgba(255,255,255,0.5); }" in cx_css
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
    for word in ("ИИ-сотрудников", "ИИ-трансформацию"):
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
    """FR-SITE166 (ред. 05.12 — FR-SITE216). Заголовок «С чего начать ИИ-трансформацию»; подзаголовка нет (владелец 04.12, ночь: убрать
    строки «Готов ли…» и другие подзаголовки над сценами); шкала уровней — без белого кружка: светящиеся отрезки заливаются по времени
    непрерывно, как лента прогресса внизу."""
    html = _html()
    mat = html[html.index('id="maturity"'):html.index('id="mapping"')]
    # владелец 02.12 (вечер): «"Where to start AI Transformation" — не вопрос», «business is AI-ready», «free убери с того блока»
    assert 'С чего <span class="go">начать</span></span><span class="l"><span class="pv nw">ИИ-трансформацию</span></span></h2>' in mat
    assert """'s3.h': '<span class="l">Where to <span class="go">start</span></span><span class="l"><span class="pv">AI Transformation</span></span>'""" in html
    assert 'data-i18n="s3.p"' not in mat and "'s3.p'" not in html and "Is your business AI-ready?" not in html, "подзаголовка нет"
    assert "35 вопросов о том" not in mat and '<p class="lede' not in mat
    assert '<span data-i18n="s3.k">ИИ-диагностика</span>' in mat and "'s3.k': 'AI assessment'," in html and "бесплатно" not in mat
    assert "как работает компания" not in mat
    assert '<b></b><i></i></div>' not in mat and ".lvbar i {" not in html and "@keyframes lvm" not in html
    assert ".slide.on .lvbar span::after { animation: lvFill 2s linear forwards; animation-delay: calc(var(--k) * 2s); }" in html
    assert "@keyframes lvFill { to { transform: scaleX(1); } }" in html


def _js_value(src):
    """Литерал JS (строки в одинарных кавычках, ключи без кавычек) → значение Python: данные сцен лежат в скрипте страницы как есть,
    без JSON."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c == "'":
            j, buf = i + 1, []
            while src[j] != "'":
                if src[j] == "\\":
                    j += 1
                buf.append(src[j])
                j += 1
            out.append(json.dumps("".join(buf), ensure_ascii=False))
            i = j + 1
        elif c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            k = j
            while k < n and src[k] in " \t\n":
                k += 1
            out.append(json.dumps(src[i:j]) if k < n and src[k] == ":" else src[i:j])
            i = j
        else:
            out.append(c)
            i += 1
    return json.loads("".join(out))


def _scenes():
    """Скрипт и стили сцен пути (FR-SITE184…188, FR-SITE193…197, ред. 04.12, ночь — FR-SITE200…206)."""
    html = _html()
    js = html[html.index("/* ---------- сцены пути: Маппинг → Плейбук → Установка → Поддержка"):html.index("/* ---------- язык ---------- */")]
    css = html[html.index("  /* ===== сцены пути: Маппинг → Плейбук → Установка → Поддержка"):html.index("  /* меню (телефон): соцсети")]
    return js, css


def _pbx():
    m = re.search(r"  var PBX = (\[\n.*?\n  \]);\n", _html(), re.S)
    assert m, "данные процессов сцен"
    return _js_value(m.group(1))


def _lay():
    """Рисунки схем (FR-SITE201): места карточек и связи «как есть» (T, M, F) и «как будет» (B)."""
    m = re.search(r"  var LAY = (\{\n.*?\n  \});\n", _html(), re.S)
    assert m, "рисунки схем"
    return _js_value(m.group(1))


def test_scene_tabs_are_shared_by_four_screens():
    """FR-SITE193 → FR-SITE200 (владелец 04.12, ночь: «Там их 10 должно быть»; «компактнее, чтобы было в 2 ряда»; «там не нужны
    дополнительные какое-то подчеркивание, чтобы лишнего не было такого»). Над каждой из четырёх сцен пути — одни и те же вкладки десяти функций: два ряда по пять, значок и слово;
    выбранная — белая, без черты под ней; выбор общий для четырёх экранов; стрелки выбирают соседнюю; подсказка — функция и процесс. На
    телефоне значок над словом; на компьютере в узком окне (подпись хоть одной вкладки не влезает в ряд — длинный заголовок, сцена
    уже) — тоже значок над словом, у всех четырёх сцен сразу (html.pk-col). Ред. 05.12 (FR-SITE210; владелец 04.12, ночь: «разработка,
    например, троеточие. Такого быть не должно, там троеточия никакого»; «Вот не надо, чтобы они переключались»): подписи — целиком,
    без многоточий: самую длинную меряем пробной строкой тем же шрифтом, не влезает и значком над словом — кегль меньше (--pkf, не
    мельче 7 px); вкладки сами не переключаются."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="mapping"'):html.index('<section class="slide" id="cases"')]
    tab = '<div class="pbx-pick" role="radiogroup" aria-label="Функция" data-i18n-aria="pbxpick"></div>'
    assert sec.count(tab) == 4 and sec.count('class="pbx-pick"') == 4 and 'id="pbx-pick"' not in html
    for sc in ("map", "pb", "dp", "sp"):
        part = sec[sec.index('data-sc="%s"' % sc):]
        assert part.index(tab) < part.index('<div class="pbx-stage"'), ("вкладки — над сценой", sc)
    assert html.count("pbxpick: '") == 2 and "pbxpick: 'Функция'" in html and "pbxpick: 'Function'" in html
    data = _pbx()
    assert [d["k"] for d in data] == ["mgmt", "hr", "sales", "support", "smm", "marketing", "analytics", "design", "dev", "eng"]
    assert [d["ru"]["n"] for d in data] == ["Менеджмент", "HR", "Продажи", "Поддержка", "SMM", "Маркетинг", "Аналитика", "Дизайн",
                                            "Разработка", "Инжиниринг"]
    assert [d["en"]["n"] for d in data] == ["Management", "HR", "Sales", "Support", "SMM", "Marketing", "Analytics", "Design",
                                            "Development", "Engineering"]
    assert [d["ic"] for d in data] == ["fa-sitemap", "fa-user-plus", "fa-handshake", "fa-headset", "fa-hashtag", "fa-bullhorn",
                                       "fa-chart-line", "fa-pen-nib", "fa-code", "fa-server"]
    # вкладка — значок и слово; подсказка — «функция · процесс»; одни вкладки у всех четырёх сцен, выбор общий
    assert ("""return '<button type="button" role="radio" data-i="' + i + '" aria-label="' + nm + '" title="' + nm + '"><i class="fa-solid ' + """
            """d.ic + '" aria-hidden="true"></i><span>' + pbxEsc(L.n) + '</span></button>';""") in js
    assert "var L = d[state.lang], nm = pbxEsc(L.n + ' · ' + L.p);" in js
    assert "els.forEach(function (el) { el.innerHTML = h; });" in js, "у всех четырёх сцен — одни вкладки"
    assert "b.setAttribute('aria-checked', i === pbxI ? 'true' : 'false'); b.tabIndex = i === pbxI ? 0 : -1;" in js, "выбор общий"
    assert "var dk = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];" in js
    assert "else if ((e.key === ' ' || e.key === 'Enter') && e.target.tagName === 'BUTTON') e.stopPropagation();" in js
    # два ряда по пять; выбранная — белая, без черты
    assert ".pbx-pick { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 0.2rem 0.3rem; margin: 0 0 1.1rem; }" in css
    assert '.pbx-pick button[aria-checked="true"] { color: #fff; }' in css and ".pbx-pick button::after" not in css and "::after" not in css
    # без многоточий: подпись — целиком
    assert ".pbx-pick button > span { min-width: 0; }" in css and "ellipsis" not in css
    # телефон — значок над словом; кегль может ужаться (--pkf)
    assert ".pbx-pick button { flex-direction: column; gap: 0.32rem; height: 44px; padding: 0 0.2rem; font-size: var(--pkf, 9px); letter-spacing: 0.03em; }" in css
    # компьютер, узкое окно — значок над словом у всех четырёх сцен
    assert "html.pk-col .pbx-pick button { flex-direction: column; gap: 0.3rem; height: 38px; padding: 0 0.2rem; font-size: var(--pkf, 9.5px); letter-spacing: 0.04em; }" in css
    # решение — по пробной строке тем же шрифтом, ничего не переключая (прежняя проверка по многоточию — pkCut — снята)
    assert "function pkFit(phone) {" in html and "pkCut" not in html
    assert "col = phone || tw(10.5, 0.06) + 14 + 1.15 * rem > bw, fs = phone ? 9 : 9.5, w = col ? tw(fs, phone ? 0.03 : 0.04) : 0, room = bw - 0.4 * rem;" in html
    assert "if (!phone) root.classList.toggle('pk-col', col);" in html
    assert ("if (col && w > room) { var f = Math.max(7, Math.floor(fs * room / w * 10) / 10); picks.forEach(function (x) { "
            "x.style.setProperty('--pkf', f + 'px'); }); }") in html
    assert "pkFit(true);" in html and "pkFit(false);" in html


def test_mapping_draws_the_as_is_map_from_the_interview():
    """FR-SITE194 → FR-SITE201 (владелец 04.12, ночь: «AI Process Mapping»; «Расскажите, как вы работаете»; «компактнее… использовать
    такое, как компоненты»; «должно быть видно, где используются циклы, где ветвление, короче, там, мержи»; «все операции только это
    глаголы… То, что AI как бы фиолетовым, то, что человек оранжевым, то, что система серым»). «Маппинг»: фиолетовая волна голоса, рассказ печатается, слова-действия выделяются цветом
    исполнителя и слетают в карточки. Карточка — один компонент на все сцены: рамка и значок цвета исполнителя, глагол до двух строк.
    Схема «как есть» — в две колонки по одному из трёх рисунков: следом с циклом «нет»; слияние двух систем, ветвление и возврат;
    развилка, слияние и возврат «нет» к началу. Связь — цвета карточки, из которой выходит, рисуется, как только встали обе её
    карточки; ещё не нарисованная связь не видна совсем (без точки); карта собрана — держится, без свечения."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="mapping"'):html.index('<section class="slide sc-s" id="playbook"')]
    # тексты: «ИИ-маппинг процессов» / «AI Process Mapping», не «Систематизация»; «Расскажите, как вы работаете»
    assert '<p class="kicker st"><span data-i18n="mp.k">ИИ-маппинг процессов</span></p>' in sec and "'mp.k': 'AI Process Mapping'" in html
    assert "Систематизация" not in sec
    assert ('<h2 class="h2 st" data-i18n="s4.h"><span class="l"><span class="pv">Расскажите</span>, как</span><span class="l">'
            '<span class="go">вы работаете</span></span></h2>') in sec
    assert """'s4.h': '<span class="l"><span class="pv">Tell me</span> how</span><span class="l"><span class="go">you work</span></span>'""" in html
    for part in ('<div class="pbx sc" data-sc="map" role="group"', '<div class="pbx-say"><span class="pbx-wave">', '<p class="pbx-txt"></p></div>',
                 '<div class="pbx-flow pbx-ops"></div>'):
        assert part in sec, part
    # шагов, луча и бегущих штрихов нет; сцены ищутся внутри экрана (без id)
    for gone in ('pbx-steps', "'pbx.k0'", 'pbx-tr', 'aria-current="step"', 'pbxSteps', 'pbxJump', 'id="pbx"', 'pbx-scan', 'mapScan',
                 '@keyframes pbxRun', 'pbx-ed', 'pbxGraph', "classList.add('run')"):
        assert gone not in html, gone
    assert "function pq(q) { return PB.querySelector(q); }" in js and "function pqa(q) { return Array.prototype.slice.call(PB.querySelectorAll(q)); }" in js
    # волна — фиолетовая; слово человека — оранжевым, системы — серым; остальной текст гаснет
    assert ".pbx-wave i { flex: 0 0 3px; height: 100%; border-radius: 2px; background: #8854F3;" in css
    assert ".pbx-txt mark { --mc: #F97316; --mt: #ff9d5c;" in css and ".pbx-txt mark.s { --mc: #8b93a3; --mt: #c6cbd5; }" in css
    assert ".pbx.heard .pbx-txt { color: rgba(255,255,255,0.34); }" in css
    assert """'<mark class="' + m.c + '" data-i="' + m.i + '">'""" in js
    # карточка-компонент: рамка и значок цвета исполнителя, глагол до двух строк
    assert (".pbx-nd .nm { flex: 1; min-width: 0; font: 600 12px/1.25 var(--fd); color: #fff; display: -webkit-box; -webkit-line-clamp: 2; "
            "-webkit-box-orient: vertical; overflow: hidden; }") in css
    assert (".pbx-nd.h { --c: #F97316; --ci: #ff8a33; } .pbx-nd.a { --c: #8854F3; --ci: #b08cff; } "
            ".pbx-nd.s { --c: rgba(255,255,255,0.3); --ci: #a0a8b8; }") in css
    assert "PBXI = { h: 'fa-user', a: 'fa-robot', s: 'fa-cube' }" in js
    assert """'<i class="' + faI(o[2] || PBXI[o[1]]) + '"></i><span class="nm">' + pbxEsc(o[0]) + '</span></div>'""" in js
    # связи — SVG цвета карточки, из которой выходят; «да» / «нет» — у начала
    assert "var R = pbxRoute(G, e[0], e[1]), c = items[e[0]][1]" in js
    # on — схема сразу собранная, без анимации: «Плейбук» продолжает «Маппинг», карта «как есть» стоит сразу (FR-SITE207)
    assert "function pbxMap(G, items, edges, on) {" in js and "var h = '', sv = '', lb = '', o1 = on ? ' on' : '';" in js
    assert """sv += '<path class="pbx-e ' + c + o1 + '" data-e="' + j + '" d="' + R.d + '" pathLength="100"/>' +""" in js
    assert ".pbx-e.h { stroke: rgba(249,115,22,0.75); } .pbx-eh.h { fill: #F97316; }" in css
    assert ".pbx-e.a { stroke: rgba(160,113,255,0.85); } .pbx-eh.a { fill: #a071ff; }" in css
    assert "pbxEsc(SPX[state.lang][e[2]])" in js and ".pbx-el.h { color: #ff9d5c; } .pbx-el.a { color: #b08cff; }" in css
    # цикл — снаружи колонок, по полю справа или слева, входит в карточку сбоку
    assert "var sd = Math.max(A.c, B.c) === 1 ? 1 : -1, xm = G.W / 2 + sd * (G.cg / 2 + G.cw + G.bk), sx = A.x + sd * w;" in js
    # ещё не нарисованная связь не видна совсем: у скруглённого конца штрих нулевой длины рисуется точкой
    assert ("  .pbx-e { fill: none; stroke: rgba(160,168,184,0.6); stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; "
            "stroke-dasharray: 100 100; stroke-dashoffset: 100;\n    opacity: 0; transition: stroke-dashoffset 0.55s cubic-bezier(0.65,0,0.35,1), "
            "opacity 0s linear 0.55s; }") in css
    assert ".pbx-e.on { stroke-dashoffset: 0; opacity: 1; transition: stroke-dashoffset 0.55s cubic-bezier(0.65,0,0.35,1); }" in css
    # связь — как только встали обе её карточки (владелец 03.12: «стрелки появляются в процессе»); карта собрана — и всё
    assert "var at = Math.max(t[e[0]] || 0, t[e[1]] || 0) + 160;" in js and "land[+m.getAttribute('data-i')] = dl + 700;" in js
    assert "return pbxEdgesAt(pq('.pbx-ops'), pbxLay(PBX[pbxI]).e, land) + 600;" in js
    # слово встало карточкой — короткий неназойливый глитч (FR-SITE213; владелец 04.12, ночь: «конечную анимацию сделать получше типа
    # как глитч может какой неназойливый»)
    assert "pbxGl(r, 1000);" in js
    assert "  var SC = {\n    map: { build: pbxBuild, steps: [pbxS0, pbxS1], end: mapEnd },\n" in js
    # без свечений и подложек: цветные сдвиги (drop-shadow) — только в 0,4-секундном глитче конца превращения (FR-SITE213), радиальный
    # градиент — только маска кольца ИИ-сотрудника (внутри круг прозрачный, FR-SITE218)
    gl = css[css.index("  @keyframes pbxGl {"):css.index("56%, 100% { translate: none; clip-path: none; filter: none; }")]
    rest = css.replace(gl, "")
    assert "box-shadow" not in css and "drop-shadow" not in rest, "без свечений и подложек"
    assert rest.count("radial-gradient") == 2 and rest.count("mask: radial-gradient(farthest-side, transparent calc(100% - var(--rw) - 0.6px)") == 2
    # рисунки «как есть»: пять карточек в две колонки (0 и 1; 0,5 — по центру), одно решение с «да» / «нет», «нет» — назад (цикл)
    lay = _lay()
    assert sorted(lay) == ["B", "F", "M", "T"]
    shapes = {}
    for key in ("T", "M", "F"):
        L = lay[key]
        pts, edges = L["p"], L["e"]
        assert len(pts) == 5 and {p[0] for p in pts} <= {0, 0.5, 1}, key
        assert {i for e in edges for i in e[:2]} == set(range(5)), ("все карточки связаны", key)
        out = {}
        for e in edges:
            out.setdefault(e[0], []).append(e)
        dec = [i for i, es in out.items() if sorted(e[2] for e in es if len(e) > 2) == ["n", "y"]]
        assert len(dec) == 1 and all(len(e) == 2 or e[0] == dec[0] for e in edges), ("одно решение «да» / «нет»", key)
        back = [e for e in edges if len(e) > 2 and e[2] == "n"]
        assert len(back) == 1 and pts[back[0][1]][1] < pts[back[0][0]][1], ("«нет» — возврат назад, цикл", key)
        fwd = [e for e in edges if e is not back[0]]
        assert all(pts[b][1] >= pts[a][1] for a, b, *_ in fwd), ("остальные связи — вперёд", key)
        ins = [sum(1 for e in fwd if e[1] == i) for i in range(5)]
        outs = [sum(1 for e in fwd if e[0] == i) for i in range(5)]
        shapes[key] = (max(ins) > 1, max(outs) > 1)
    assert shapes == {"T": (False, False), "M": (True, False), "F": (True, True)}, ("следом · слияние · развилка и слияние", shapes)
    assert lay["B"] == {"p": [[0, 0], [1, 0], [1, 1], [0, 1]], "e": [[0, 1], [1, 2], [2, 3, "y"], [2, 1, "n"]]}
    # данные: у каждой функции — рассказ со словами человека и системы, пять карточек «как есть» — глаголами; решает человек
    for d in _pbx():
        L0 = lay[d["lay"]]
        dec = [e[0] for e in L0["e"] if len(e) > 2][0]
        for lang in ("ru", "en"):
            L = d[lang]
            assert L["n"] and L["p"] and L["say"], (d["k"], lang)
            assert len(L["a"]) == len(L0["p"]), (d["k"], lang)
            for a in L["a"]:
                assert L["say"].count(a[0]) == 1, ("слово из рассказа", d["k"], lang, a[0])
                assert a[2] in ("h", "s"), ("«как есть» — люди и системы", d["k"], a)
                if a[2] == "s":
                    assert a[3] in [y[0] for y in d["y"]], ("система из рассказа — среди систем функции", d["k"], a)
            assert {a[2] for a in L["a"]} == {"h", "s"}, ("в рассказе — и человек (оранжевым), и система (серым)", d["k"], lang)
            assert L["a"][dec][2] == "h", ("решение «да» / «нет» — за человеком", d["k"], lang)
            if lang == "ru":
                for a in L["a"]:
                    assert re.match(r"[А-ЯЁ][а-яё]*(ть|ти)\b", a[1]), ("операция — глагол", d["k"], a[1])


def test_playbook_turns_the_map_into_an_ai_employee():
    """FR-SITE195 → FR-SITE202 (владелец 04.12, вечер: «в туби тоже 4 карточки фиолетовые вместе с другими»; ночь: «Плейбук
    ИИ-трансформации»; «ИИ решает задачи, вы управляете»; «они разлетаются как бы и рождают агента. Они как бы должны наполнять 100%…
    от них это идет как энергия… А агент наполняется фиолетово-оранжевым»). «Плейбук» начинается с карты «Маппинга»; карточки «как есть» группами перетекают в четыре карточки «как будет» 2 × 2 — три
    операции ИИ (фиолетовые) и решение команды (оранжевое) с «да» / «нет» (нет — вернуть ИИ на доработку); потом карточки разлетаются по
    углам, в центре рождается ИИ-сотрудник; от каждой карточки к нему бежит энергия её цвета и заполняет свою четверть кольца — 25, 50,
    75, 100 %; линии остаются. Без белого прогона и свечений."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="playbook"'):html.index('<section class="slide sc-s" id="deploy"')]
    assert '<p class="kicker st"><span data-i18n="pl.k">Плейбук ИИ-трансформации</span></p>' in sec and "'pl.k': 'AI Transformation Playbook'" in html
    # владелец 04.12, ночь: «ИИ решает» — фиолетовым, «вы управляете» — оранжевым (FR-SITE216)
    assert ('<h2 class="h2 st" data-i18n="pl.h"><span class="l"><span class="pv">ИИ решает</span> задачи,</span><span class="l">'
            '<span class="go">вы управляете</span></span></h2>') in sec
    assert """'pl.h': '<span class="l"><span class="pv">AI does</span> the work,</span><span class="l"><span class="go">you stay in charge</span></span>'""" in html
    for part in ('<div class="pbx sc" data-sc="pb" role="group"', '<div class="pbx-flow pbx-ops"></div>', '<div class="pbx-flow pbx-tb"></div>',
                 '<div class="pbx-bot"></div>'):
        assert part in sec, part
    # с «Маппинга» (FR-SITE207): карта «как есть» уже стоит — сразу к «как будет» (k — шаги продолжения)
    assert "    pb: { build: pbxBuild, steps: [pbxA, pbxS2, pbxS3], k: [pbxK, pbxS2, pbxS3], end: pbEnd },\n" in js
    assert "function pbxK() { return 250; }" in js
    # «как есть» → «как будет» 2 × 2: группа едет к своей карточке и перетекает в неё (подписи гаснут по пути); решение команды — после
    assert "if (tb) tb.innerHTML = pbxMap(pbxGeo(S.W, S.H, LAY.B), L.t, LAY.B.e);" in js
    assert "$$('i, .nm', r).forEach(function (x) { x.animate([{ opacity: 1 }, { opacity: 0 }]" in js
    assert "if (g.length) { tn.classList.add('mg');" in js and "if (!g.length) { t[j] = last + 150;" in js
    assert ".pbx-nd.mg { transform: none; transition: opacity 0.45s ease, left 1s cubic-bezier(0.65,0,0.35,1), top 1s cubic-bezier(0.65,0,0.35,1); }" in css
    # рождение ИИ-сотрудника: карточки — по углам (agSpots), энергия её цвета — к кольцу, четверть за четвертью до 100 %
    assert "function pbxS3() { return pbxBirth(false); }" in js and "function pbEnd() { pbxBirth(true); }" in js
    assert """ln += '<path class="pbx-en ' + o[1] + '" d="M' + fx(p.ex) + ' ' + fx(p.ey) + ' L' + fx(p.rx) + ' ' + fx(p.ry) + '" pathLength="100"/>';""" in js
    assert "L.t.forEach(function (o, q) { ag.style.setProperty('--c' + (q + 1), PBXC[o[1]]); });" in js
    assert ("pbxLater(function () { pbxPulse(ag); pbxTween(0, 1, 420, function (f) { agQ(ag, q, f); }); pc.textContent = Math.round((q + 1) / m * 100) "
            "+ '%'; }, at + 360);") in js
    assert ("tbs.forEach(function (nd) { nd.classList.add('on'); }); ag.classList.add('on'); agAll(ag, L.t.map(function (o) { return o[1]; })); "
            "pc.textContent = '100%';") in js, "итог без анимации — собранный ИИ-сотрудник, 100 %"
    assert "PBXC = { a: '#8854F3', h: '#F97316', s: '#8b93a3' }" in js
    # заполнился — кольцо горит целиком, значок и проценты белые; внутри круг прозрачный (FR-SITE218); в конце — короткий глитч
    assert "pbxLater(function () { ag.classList.add('ok'); ag.classList.add('full'); pbxPulse(ag); }, t0 + (m - 1) * gap + 900);" in js
    assert "pbxGl(ag, t0 + (m - 1) * gap + 2000);" in js
    assert ".pbx-ag.full > i, .pbx-ag.full .pc { color: #fff; }" in css
    assert """return '<div class="pbx-ag ' + cls + '"' + (st ? ' style="' + st + '"' : '') + '><i class="fa-solid fa-robot"></i><span class="nm">' + pbxEsc(L.b) + '</span><span class="pc">' + pc + '</span></div>';""" in js
    # кольцо: четыре четверти от «9 часов», каждая — цвета своей карточки, заполняется на 0…90°; один conic-gradient — на ::before,
    # маской оставлено только кольцо толщиной --rw: внутри круг прозрачный (владелец 05.12: «тут круг внутри прозрачный»)
    ring = css[css.index("  .pbx-ag::before {"):]
    ring = ring[:ring.index("}") + 1]
    assert "conic-gradient(" in ring and "mask: radial-gradient(farthest-side, transparent calc(100% - var(--rw) - 0.6px), #000 calc(100% - var(--rw)));" in ring
    assert "border: var(--rw) solid transparent; text-align: center; background: none;" in css
    assert ("conic-gradient(from 270deg, var(--c1) 0 var(--f1), var(--e) 0 90deg, var(--c2) 90deg calc(90deg + var(--f2)), var(--e) 0 180deg,") in css
    assert css.count("conic-gradient(") == 1
    assert "function agQ(ag, q, f) { ag.style.setProperty('--f' + (q + 1), (Math.max(0, Math.min(1, f)) * 90).toFixed(2) + 'deg'); }" in js
    assert ".pbx-en.a { stroke: #a071ff; } .pbx-en.h { stroke: #ff8a33; }" in css and ".pbx-en.on { opacity: 1; animation: pbxFlow 0.7s linear infinite; }" in css
    # вкладка в фоне — значение всё равно встаёт; кадры гасятся вместе с таймерами
    assert "pbxLater(function () { fn(b); }, dur + 120);" in js and "pbxR.forEach(cancelAnimationFrame); pbxR = [];" in js
    # одноцветные заливки; без свечений и белого прогона
    for a, b in re.findall(r"linear-gradient\(([^,()]+(?:\([^()]*\))?)\s*,\s*([^,()]+(?:\([^()]*\))?)\)", css):
        assert a.strip() == b.strip(), ("в стилях сцен — только одноцветные заливки", a, b)
    for gone in ("agRing", "agTo", "pbx-sk", "pbx-ar", "pbxGlow", "@keyframes pbxRun"):
        assert gone not in html, gone
    # данные: «как будет» — четыре карточки 2 × 2: ИИ, ИИ, решение команды, ИИ; каждая карточка «как есть» — ровно в одной группе
    for d in _pbx():
        assert len(d["g"]) == 4 and sorted(i for g in d["g"] for i in g) == list(range(len(d["ru"]["a"]))), d["k"]
        for lang in ("ru", "en"):
            L = d[lang]
            assert [t[1] for t in L["t"]] == ["a", "a", "h", "a"], ("три операции ИИ и решение команды", d["k"], lang)
            assert all(t[0] and t[2].startswith("fa-") for t in L["t"]), (d["k"], lang)
            # рекомендаций у «Поддержки» больше нет (FR-SITE209: «Рекомендации от Andre AI» сняты) — и в данных их нет
            assert L["b"] and "r" not in L, (d["k"], lang)
            if lang == "ru":
                for t in L["t"]:
                    assert re.match(r"[А-ЯЁ][а-яё]*(ть|ти)\b", t[0]), ("операция — глагол", d["k"], t[0])


def test_skills_and_systems_take_the_same_four_corners():
    """FR-SITE195, FR-SITE196 → FR-SITE202, FR-SITE203 → FR-SITE208, FR-SITE215, FR-SITE218 (владелец 04.12: «ИИ-навыки составляют
    ИИ-агента, а потом ИИ-агент вот интегрируется с системами, типа на тех же местах все элементы стоят, чтобы складная история была по
    блокам»; 05.12: «там где внедрение ты чуть расстояние сохрани от того что выше тыкается смм админ и тд»). Места — одна функция
    agSpots: четыре угла сцены по часовой стрелке от левого верхнего, карточка — того же размера, что в схеме; верхние и нижние — на
    18 px внутрь (под вкладками функций воздух), но внутренний угол карточки не ближе 12 px к кругу ИИ-сотрудника. На каждом размере
    сцены (компьютер — сцена 28…40rem, мобильная версия, телефон, невысокие окна, сцена телефона, ужатая до 176 px) карточки не наезжают
    ни на круг, ни друг на друга, не выходят за сцену; линия энергии видна и входит в кольцо в той четверти, которую заполняет (кольцо —
    conic-gradient от «9 часов»). Системы «Установки» — цилиндры баз данных с подписью — на тех же местах: с подписью внутри сцены, на
    круг не наезжают, пунктир от кольца к цилиндру виден. Схемы «как есть» и «как будет» влезают в сцену, ряды не наезжают, поле под
    возврат «нет» — внутри; «Поддержка»: файлы, ИИ-сотрудник и полоски метрик не наезжают друг на друга."""
    import math
    js, css = _scenes()
    assert js.count("P = agSpots(S.W, S.H, cw, rh)") == 2, "карточки «как будет» и системы — на одних местах"
    assert "dpSys(d, agSpots(W, H, pbxCw(W), pbxVar('--rh')), W, H, true, 'spx-old')" in js, "«Поддержка» начинает с итога «Установки»"
    assert ("var tw = pbxVar('--tw'), cx = W / 2, cy = H / 2, mx = W / 2 - cw / 2 - 2, my0 = H / 2 - rh / 2 - 2, ix = mx - cw / 2, ro = tw / 2 + 12,\n"
            "        my = Math.min(my0, Math.max(my0 - 18, rh / 2 + Math.sqrt(Math.max(0, ro * ro - ix * ix))));") in js
    assert "return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (c) {" in js
    assert "var x = cx + c[0] * mx, y = cy + c[1] * my, vx = x - cx, vy = y - cy, ln = Math.sqrt(vx * vx + vy * vy) || 1, ux = vx / ln, uy = vy / ln," in js
    assert "t2 = Math.min(cw / 2 / Math.abs(vx), rh / 2 / Math.abs(vy));" in js
    assert "return { x: x, y: y, ex: x - vx * t2 - ux * 4, ey: y - vy * t2 - uy * 4, rx: cx + ux * (tw / 2 + 5), ry: cy + uy * (tw / 2 + 5) };" in js
    # карточка — ширины схемы: в «Плейбуке» — карточки схемы «как будет», в «Установке» и «Поддержке» — та же формула
    assert "function pbxCw(W) { return Math.min(pbxVar('--nw'), (W - pbxVar('--cg')) / 2 - pbxVar('--bk') - 26); }" in js
    assert "cg = pbxVar('--cg'), rh = pbxVar('--rh'), bk = pbxVar('--bk'), cw = pbxCw(W), n = 0;" in js
    assert "cw = pbxCw(S.W), rh = pbxVar('--rh'), P = agSpots(S.W, S.H, cw, rh)," in js
    assert "cw = tbs[0].offsetWidth, rh = tbs[0].offsetHeight," in js
    assert "var st = n > 1 ? Math.min(pbxVar('--st'), (H - rh - 4) / (n - 1)) : 0, o = (H - (n - 1) * st - rh) / 2;" in js
    # цилиндр системы — по месту, вместе с подписью внутри сцены
    assert ("var dh = Math.round(pbxVar('--rh') * 0.95), dw = Math.round(dh * 0.84), cap = 22, tw = pbxVar('--tw'), cx = W / 2, cy = H / 2, ln = '', h = '',") in js
    assert ("var p = P[q], x = p.x, yc = Math.max(dh / 2 + 2, Math.min(p.y, H - 2 - cap - dh / 2)), vx = x - cx, vy = yc - cy, "
            "l = Math.sqrt(vx * vx + vy * vy) || 1,") in js
    assert ("ux = vx / l, uy = vy / l, t2 = Math.min(dw / 2 / Math.max(Math.abs(vx), 0.01), dh / 2 / Math.max(Math.abs(vy), 0.01)),") in js
    assert "a = [cx + ux * (tw / 2 + 5), cy + uy * (tw / 2 + 5), x - vx * t2 - ux * 6, yc - vy * t2 - uy * 6].map(fx);" in js
    # «Поддержка»: ИИ-сотрудник — на четверти ширины слева, файлы — над ним, полоски — справа от середины
    assert ("var aw = Math.round(Math.min(pbxVar('--tw'), H * 0.46)), fh = Math.round(pbxVar('--rh') * 1.2), gp = Math.round(pbxVar('--rh') * 0.45),\n"
            "        top = Math.max(0, (H - fh - gp - aw) / 2);") in js
    assert "return { aw: aw, ax: Math.round(W * 0.27), cy: top + fh + gp + aw / 2, fy: top + fh / 2, mx: Math.round(W * 0.56) };" in js

    def rule(text):
        assert text in css, text
        return {k: float(v) for k, v in re.findall(r"--(\w+): ([\d.]+)px", text)}
    base = rule(".pbx { position: relative; width: min(100%, 38rem); margin: 0 auto; --nw: 204px; --cg: 64px; --rh: 46px; --st: 76px; --bk: 18px; --ph: 330px; --tw: 136px; }")
    tall = rule(".pbx { --nw: 214px; --rh: 50px; --st: 86px; --ph: 384px; --tw: 156px; }")
    low = rule(".pbx { --rh: 42px; --st: 64px; --ph: 290px; --tw: 122px; }")
    mob = rule(".pbx { width: min(100%, 34rem); --nw: 176px; --cg: 44px; --rh: 42px; --st: 64px; --bk: 16px; --ph: 300px; --tw: 120px; }")
    ph6 = rule(".pbx { --nw: 140px; --cg: 32px; --rh: 38px; --st: 56px; --bk: 13px; --ph: 262px; --tw: 104px; }")
    h760 = rule(".pbx { --ph: 236px; --st: 52px; --rh: 36px; }")
    h680 = rule(".pbx { --ph: 212px; --st: 46px; --rh: 34px; --tw: 92px; }")
    assert ".vt .pbx { width: min(100%, 40rem); }" in css
    assert ".pbx-stage { position: relative; height: var(--ph); }" in css and ".dpx .pbx-stage" not in css, "у всех четырёх сцен — одна высота"
    # телефон: группа не помещается над кружком — сцена ниже, но не ниже 176 px (pathFit, FR-SITE212)
    assert "cut = Math.min(Math.ceil(ex), Math.max(0, ph - 176));" in _html()

    def mix(*parts):
        out = {}
        for p in parts:
            out.update(p)
        return out
    # (где, ширины сцены, переменные, высоты сцены сверх --ph)
    cases = [("компьютер", (448, 544, 640), mix(base), ()), ("компьютер, высокое окно", (448, 640), mix(base, tall), ()),
             ("компьютер, невысокое окно", (448, 640), mix(base, low), ()), ("мобильная версия", (544,), mix(base, mob), ()),
             ("мобильная версия ниже 760", (544,), mix(base, mob, h760), ()), ("мобильная версия ниже 680", (544,), mix(base, mob, h760, h680), ()),
             ("телефон", (288, 328, 358, 398), mix(base, mob, ph6), (176,)), ("телефон ниже 760", (288, 328, 358), mix(base, mob, ph6, h760), (176,)),
             ("телефон ниже 680", (288, 328, 358), mix(base, mob, ph6, h760, h680), (176,))]

    def jr(x):
        return math.floor(x + 0.5)

    def spots(W, H, cw, rh, tw):
        cx, cy, mx, my0 = W / 2, H / 2, W / 2 - cw / 2 - 2, H / 2 - rh / 2 - 2
        ix, ro = mx - cw / 2, tw / 2 + 12
        my = min(my0, max(my0 - 18, rh / 2 + math.sqrt(max(0, ro * ro - ix * ix))))
        out = []
        for c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = cx + c[0] * mx, cy + c[1] * my
            vx, vy = x - cx, y - cy
            ln = math.hypot(vx, vy) or 1
            ux, uy = vx / ln, vy / ln
            t2 = min(cw / 2 / abs(vx), rh / 2 / abs(vy))
            out.append(dict(x=x, y=y, ex=x - vx * t2 - ux * 4, ey=y - vy * t2 - uy * 4, rx=cx + ux * (tw / 2 + 5), ry=cy + uy * (tw / 2 + 5)))
        return out

    def near(b, W, H):
        nx, ny = min(max(W / 2, b[0]), b[2]), min(max(H / 2, b[1]), b[3])
        return math.hypot(nx - W / 2, ny - H / 2)
    lay = _lay()
    for where, widths, v, extra in cases:
        for W in widths:
            cw = min(v["nw"], (W - v["cg"]) / 2 - v["bk"] - 26)
            rh, tw = v["rh"], v["tw"]
            for H in (v["ph"],) + extra:
                P = spots(W, H, cw, rh, tw)
                boxes = [(p["x"] - cw / 2, p["y"] - rh / 2, p["x"] + cw / 2, p["y"] + rh / 2) for p in P]
                for q, (p, b) in enumerate(zip(P, boxes)):
                    assert b[0] >= 0 and b[1] >= 0 and b[2] <= W and b[3] <= H, ("карточка — внутри сцены", where, W, H, q)
                    assert near(b, W, H) > tw / 2 + 11.5, ("карточка не наезжает на круг ИИ-сотрудника", where, W, H, q)
                    if H == v["ph"] and where.startswith("компьютер"):
                        assert min(b[1], H - b[3]) >= 18, ("под вкладками функций — воздух", where, W, H, q)
                    ln = math.hypot(p["rx"] - p["ex"], p["ry"] - p["ey"])
                    # видна: на сцене обычной высоты — не короче 30 px; на сцене телефона, ужатой до 176 px (320 px в ширину), — 10 px
                    assert ln >= (30 if H == v["ph"] else 10), ("линия энергии видна", where, W, H, q, round(ln, 1))
                    # точка входа на кольце — угол по часовой стрелке от «12 часов»; кольцо заполняется от «9 часов» (from 270deg): четверть q
                    ang = (math.degrees(math.atan2(p["rx"] - W / 2, -(p["ry"] - H / 2))) - 270) % 360
                    assert int(ang // 90) == q, ("энергия входит в свою четверть кольца", where, W, H, q, round(ang, 1))
                for i in range(4):
                    for j in range(i + 1, 4):
                        a, b = boxes[i], boxes[j]
                        assert a[2] + 8 <= b[0] or b[2] + 8 <= a[0] or a[3] + 8 <= b[1] or b[3] + 8 <= a[1], ("карточки не наезжают", where, W, H, i, j)
                # «Установка»: цилиндр базы данных с подписью (22 px) — внутри сцены, на круг не наезжает, пунктир от кольца виден
                dh = jr(rh * 0.95)
                dw = jr(dh * 0.84)
                for q, p in enumerate(P):
                    yc = max(dh / 2 + 2, min(p["y"], H - 2 - 22 - dh / 2))
                    cyl = (p["x"] - dw / 2, yc - dh / 2, p["x"] + dw / 2, yc + dh / 2 + 22)
                    assert cyl[0] >= 0 and cyl[1] >= 0 and cyl[2] <= W and cyl[3] <= H, ("цилиндр с подписью — внутри сцены", where, W, H, q)
                    assert near(cyl, W, H) > tw / 2 + 6, ("цилиндр с подписью не наезжает на круг", where, W, H, q)
                    vx, vy = p["x"] - W / 2, yc - H / 2
                    ln = math.hypot(vx, vy) or 1
                    ux, uy = vx / ln, vy / ln
                    t2 = min(dw / 2 / max(abs(vx), 0.01), dh / 2 / max(abs(vy), 0.01))
                    seg = math.hypot(p["x"] - vx * t2 - ux * 6 - (W / 2 + ux * (tw / 2 + 5)), yc - vy * t2 - uy * 6 - (H / 2 + uy * (tw / 2 + 5)))
                    assert seg >= (24 if H == v["ph"] else 10), ("пунктир от кольца к цилиндру виден", where, W, H, q, round(seg, 1))
                # «Поддержка»: файлы над ИИ-сотрудником, полоски справа — без наложений, внутри сцены
                aw, fh, gp = jr(min(tw, H * 0.46)), jr(rh * 1.2), jr(rh * 0.45)
                top = max(0, (H - fh - gp - aw) / 2)
                ax, acy, mx_ = jr(W * 0.27), top + fh + gp + aw / 2, jr(W * 0.56)
                assert H - fh - gp - aw >= 0 and acy + aw / 2 <= H and ax - aw / 2 >= 0, ("файлы и ИИ-сотрудник — внутри сцены", where, W, H)
                assert ax + aw / 2 + 12 <= mx_, ("ИИ-сотрудник не наезжает на полоски", where, W, H)
            # схемы: ряды влезают в сцену и не наезжают (между ними — место под стрелку), поле под возврат «нет» и его подпись — внутри
            H = v["ph"]
            for key, L in lay.items():
                n = max(p[1] for p in L["p"]) + 1
                st = min(v["st"], (H - rh - 4) / (n - 1))
                o = (H - (n - 1) * st - rh) / 2
                assert o >= 0 and st - rh >= 12, ("схема влезает, ряды не наезжают", key, where, W)
                assert W / 2 - v["cg"] / 2 - cw >= v["bk"] + 26 - 0.01, ("поле под возврат «нет» — внутри сцены", key, where, W)


def test_deploy_and_support_scenes():
    """FR-SITE196 → FR-SITE203 → FR-SITE208, FR-SITE218; FR-SITE197 → FR-SITE204 → FR-SITE209. «Установка» (владелец 04.12, ночь:
    «Там, где платформы, Claude, кодекс… Вообще убери их просто»; «системы должны серыми быть, люди оранжевые, и фиолетовые — это типы
    AI»; 05.12: «тут круг внутри прозрачный, системы это значки баз данных», «значки баз данных с иконкой нужной и подписью, линии
    пунктирные и анимированные»): надзаголовок экрана — «Установка» (в меню — по-прежнему «Внедрение»), «Подключите ИИ-сотрудников к
    вашим системам», подзаголовка и строки платформ нет; в центре — тот же собранный ИИ-сотрудник (кольцо — цвета его четырёх карточек,
    внутри прозрачно), по углам, на местах карточек, — четыре рабочие системы процесса («нет никакого hh.ru… там рабочие системы»):
    серые цилиндры баз данных со значком системы и подписью под ним; к каждой по очереди дорастает серый пунктир и бежит, система
    загорается. «Поддержка» (04.12, ночь: «рекомендация от Андрея AI убери», «файлы… как файлы… снизу подпись… белая», «3 полоски,
    скорость, качество… справа», «И нету никакого пунктирного»): надзаголовок «Сопровождение», «ИИ-сотрудники учатся на ваших данных»,
    подзаголовка нет; ИИ-сотрудник слева, над ним по очереди — файлы (значок и белая подпись) падают в него; справа — три полоски:
    скорость, качество, стоимость; ваши примеры и правки команды — дообучение (кольцо наполняется заново, версия v1.0 → v1.2, полоски
    длиннее, фиолетовым), новые случаи — показатели падают (оранжевым)."""
    html = _html()
    data = _pbx()
    js, css = _scenes()
    dep = html[html.index('<section class="slide sc-s" id="deploy"'):html.index('<section class="slide sc-s" id="support"')]
    sup = html[html.index('<section class="slide sc-s" id="support"'):html.index('<section class="slide" id="cases"')]
    # «Установка»
    assert '<p class="kicker st"><span data-i18n="dp.k">Установка</span></p>' in dep and "'dp.k': 'Setup'" in html
    assert 'data-i18n="nav.deploy">Внедрение<' in html and "'nav.deploy': 'Deployment'" in html, "в меню — по-прежнему «Внедрение»"
    assert ('<h2 class="h2 st" data-i18n="dp.h"><span class="l">Подключите <span class="pv nw">ИИ-сотрудников</span></span><span class="l">к '
            '<span class="go">вашим системам</span></span></h2>') in dep
    assert """'dp.h': '<span class="l">Connect <span class="pv nw">AI Employees</span></span><span class="l">to <span class="go">your systems</span></span>'""" in html
    for gone in ('data-i18n="dp.p"', "'dp.p'", "dpx-pf", "'dp.pf'", "Платформы:", "Platforms:"):
        assert gone not in html, ("подзаголовка и платформ нет", gone)
    # системы: у каждой функции — четыре рабочие, с разными значками, по-русски и по-английски
    for d in data:
        assert len(d["y"]) == 4 and len({y[0] for y in d["y"]}) == 4, d["k"]
        assert all(len(y) == 3 and y[0].startswith("fa-") and y[1] and y[2] for y in d["y"]), d["k"]
    assert "hh.ru" not in re.sub(r"/\*.*?\*/", " ", html, flags=re.S), "площадок вроде hh.ru нет — только рабочие системы"
    # система — цилиндр базы данных (корпус и крышка), внутри — значок системы, под ним — подпись
    assert ("""var DB_SVG = '<svg viewBox="0 0 40 48" aria-hidden="true" focusable="false"><path d="M2 7 V41 A18 6 0 0 0 38 41 V7"/>' +\n"""
            """    '<path class="tp" d="M2 7 A18 6 0 0 1 38 7 A18 6 0 0 1 2 7 Z"/></svg>';""") in js
    assert """h += '<div class="dpx-sy' + c + '" style="left:' + fx(x - dw / 2) + 'px;top:' + fx(yc - dh / 2) + 'px;--dw:' + dw + 'px;--dh:' + dh + 'px">' + DB_SVG +""" in js
    assert """'<i class="' + faI(y[0]) + '"></i><span class="nm">' + pbxEsc(y[lg]) + '</span></div>';""" in js
    assert ".dpx-sy { --c: rgba(255,255,255,0.32); --ci: #a0a8b8; position: absolute; z-index: 1; width: var(--dw); height: var(--dh);" in css
    assert ".dpx-sy svg path { fill: #0b0b10; stroke: var(--c); stroke-width: 1.5; vector-effect: non-scaling-stroke;" in css
    assert ".dpx-sy > i { position: absolute; left: 50%; top: 59%; transform: translate(-50%, -50%); font-size: calc(var(--dh) * 0.32);" in css
    assert ".dpx-sy .nm { position: absolute; left: 50%; top: calc(100% + 0.42rem); transform: translateX(-50%);" in css
    assert ".dpx-sy.ok { --c: rgba(255,255,255,0.7); --ci: #fff; }" in css and ".dpx-sy.ok .nm { color: #fff; }" in css
    # связь — серый пунктир: дорастает от кольца до системы и бежит; дорос — система загорается и вздрагивает
    assert (".dpx-ln path { fill: none; stroke: rgba(160,168,184,0.75); stroke-width: 1.5; stroke-linecap: round; stroke-dasharray: 3 5; "
            "opacity: 0; transition: opacity 0.2s ease; }") in css
    assert ".dpx-ln path.on { opacity: 1; animation: dpxFlow 0.8s linear infinite; }" in css and "@keyframes dpxFlow { to { stroke-dashoffset: -8; } }" in css
    assert "function dpGrow(p, dur) {" in js and "pbxTween(0.02, 1, dur, function (k) { p.setAttribute('d', d(k)); });" in js
    assert "pbxLater(function () { dpGrow(tr[q], 520); }, t);" in js and "pbxLater(function () { y.classList.add('ok'); pbxPulse(y); }, t + 560);" in js
    # ИИ-сотрудник уже собран: кольцо — цвета его карточек, внутри прозрачно; заливок и градиентной обводки систем нет
    assert "agAll(pq('.dpx-ag'), L.t.map(function (o) { return o[1]; }));" in js
    assert "agHTML(L, 'dpx-ag full' + (k ? ' on' : ''), '100%')" in js
    assert "linearGradient" not in js, "в сценах — без градиентных обводок"
    for gone in ("pbxFill", "#dpk", ".pbx-rn", "var DPS", "var DPF", "DPB", "dpS2", "dpx-tab", "dpxRun", ".dpx.live"):
        assert gone not in html, gone
    assert "    dp: { build: dpBuild, steps: [dpS0, dpS1], k: [dpK, dpS1], end: dpEnd },\n" in js
    # «Поддержка»
    assert '<p class="kicker st"><span data-i18n="su.k">Сопровождение</span></p>' in sup and "'su.k': 'Ongoing support'" in html
    assert ('<h2 class="h2 st" data-i18n="su.h"><span class="l"><span class="pv">ИИ-сотрудники</span> учатся</span><span class="l">на '
            '<span class="go">ваших данных</span></span></h2>') in sup
    assert """'su.h': '<span class="l"><span class="pv">AI Employees</span> learn</span><span class="l">from <span class="go">your data</span></span>'""" in html
    assert 'data-i18n="su.p"' not in html and "'su.p'" not in html, "подзаголовка нет (FR-SITE216)"
    assert "Agents learn" not in html and "Агенты учатся" not in html
    m = re.search(r"  var SPX = (\{.*?\});\n", js, re.S)
    assert m, "показатели и файлы «Поддержки»"
    assert _js_value(m.group(1)) == {
        "ru": {"m": ["Скорость", "Качество", "Стоимость"],
               "d": [["Ваши примеры", "fa-file-lines", "s"], ["Новые случаи", "fa-file-circle-plus", "s"], ["Правки команды", "fa-file-pen", "h"]],
               "y": "да", "n": "нет"},
        "en": {"m": ["Speed", "Quality", "Cost"],
               "d": [["Your examples", "fa-file-lines", "s"], ["New cases", "fa-file-circle-plus", "s"], ["Team edits", "fa-file-pen", "h"]],
               "y": "yes", "n": "no"}}
    for gone in ("Рекомендации от Andre AI", "Recommendations from Andre AI", "spx-rc", "spx-cap", "spx-t ", ".spx-t", "L.r.forEach"):
        assert gone not in html, gone
    # файлы — значок файла и белая подпись, без рамки; над ИИ-сотрудником по очереди, падают в него
    f = css[css.index("  .spx-f {"):]
    f = f[:f.index("}") + 1]
    assert "border" not in f and "background" not in f, "файл — без рамки и подложки"
    assert ".spx-f > i { font-size: 30px; line-height: 1; color: #a0a8b8; }" in css and ".spx-f.h > i { color: #ff8a33; }" in css
    assert ".spx-f > b { font: 600 12px/1.2 var(--fd); color: #fff; white-space: nowrap; }" in css
    assert ("f.animate([{ transform: 'translate(-50%, -50%)', opacity: 1 }, { transform: 'translate(-50%, -50%) translateY(' + fx(dy * 0.85) + "
            "'px) scale(0.35)', opacity: 0 }],") in js
    # дообучение (ваши примеры, правки команды): кольцо наполняется заново, версия растёт; новые случаи — без дообучения
    assert "var learn = r !== 1;" in js
    assert "pbxLater(function () { pbxPulse(ag); if (learn) { $('.pc', ag).textContent = 'v1.' + (++ver); agRefill(ag); } }, t + 1700);" in js
    assert "function agRefill(ag) { pbxTween(0, 4, 900, function (f) { for (var q = 0; q < 4; q++) agQ(ag, q, f - q); }); }" in js
    assert "ag.classList.add('on'); $('.pc', ag).textContent = 'v1.2';" in js, "итог — версия v1.2"
    # три полоски справа: длиннее — фиолетовым, короче — оранжевым
    assert ".spx-r .bar i { position: absolute; inset: 0; transform-origin: 0 50%; background: #8854F3;" in css and ".spx-r.dn .bar i { background: #F97316; }" in css
    assert "row.classList.toggle('dn', !up);" in js
    assert "    sp: { build: spBuild, steps: [spS0], k: [spK, spS0], end: spEnd }\n" in js
    # показатели: ваши примеры — лучше, новые случаи — хуже, правки команды — выше всего; у стоимости знак по смыслу (дешевле — «−»)
    assert "var s = 1.6 + (i % 3) * 0.2, q = 70 + (i % 5) * 3, c = 30 + (i % 4) * 3;" in js
    assert "return [[s, s + 0.7, s + 0.2, s + 1.3], [q, q + 8, q - 2, q + 14], [c, c + 12, c + 4, c + 20]];" in js
    for i in range(len(data)):
        s, q, c = 1.6 + (i % 3) * 0.2, 70 + (i % 5) * 3, 30 + (i % 4) * 3
        V = [[s, s + 0.7, s + 0.2, s + 1.3], [q, q + 8, q - 2, q + 14], [c, c + 12, c + 4, c + 20]]
        for row in V:
            assert row[1] > row[0] and row[2] < row[1] and row[3] > max(row[:3]), (i, row)
        assert V[0][3] <= 4 and V[1][3] <= 100 and V[2][3] < 100, (i, V)
    assert "function spFmt(k, v) { return k === 0 ? '×' + v.toFixed(1).replace('.', state.lang === 'ru' ? ',' : '.') : (k === 2 ? '−' : '') + Math.round(v) + '%'; }" in js
    assert "return (k === 2 ? (up ? '−' : '+') : (up ? '+' : '−')) + n;" in js
    # без свечений; при reduced motion — без переходов и анимаций
    for bad in ("box-shadow", "blur("):
        assert bad not in css, bad
    assert ("@media (prefers-reduced-motion: reduce) {\n    .pbx-say, .pbx-nd, .pbx-e, .pbx-eh, .pbx-el, .pbx-ag, .pbx-en, .dpx-sy, .dpx-sy .nm, "
            ".dpx-sy > i, .dpx-sy svg path, .dpx-ln path, .pbx-txt mark, .pbx-pick button, .spx-f, .spx-r, .spx-r .d, .spx-r .bar i "
            "{ transition: none !important; }\n    .pbx-wave i, .pbx-cur, .pbx-en.on, .dpx-ln path.on, .gl { animation: none !important; }") in css
    # подписи сцен (aria) на двух языках
    for k in ("scmap", "scpb", "scdp", "scsp"):
        assert html.count("%s: '" % k) == 2 and 'data-i18n-aria="%s"' % k in html, k
    assert "scdp: 'ИИ-сотрудник подключается к рабочим системам'" in html and "scdp: 'The AI employee connects to your work systems'" in html
    assert "scsp: 'The AI employee learns from your data: speed, quality and cost improve'" in html


def test_cta_under_the_content_and_left_column_in_place():
    """FR-SITE205 → ред. 05.12 (FR-SITE211, FR-SITE216, FR-SITE217). Телефон (владелец 04.12, ночь): «сначала тайтл с подтайтлом а ниже
    уже инфографика вся», «кнопка не прям внизу будет на мобиле, а просто ниже вот всего контента нижнего». Компьютер: «то, что справа,
    оно было не по левому выровнено, а по центру выровнено… то, что слева остается как было, вообще те же все места»; «каждый вот на
    каждом экране по центру». На телефоне кнопка экрана — под его контентом, группа «текст + рисунок + кнопка» по середине, экран не
    прокручивается, кружок не прячется. На компьютере левая колонка стоит, где стояла; рисунок — по центру правой части экрана (между
    правым краем текста и краем экрана), сцена 28…40rem; заходит на кружок — поднимается рисунок, колонка стоит. Подзаголовков над
    рисунками нет (FR-SITE216). Стили кнопки — только у главной; у кейсов кнопки нет."""
    html = _html()
    pcss = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    for r in ("#cv .cta-v { display: none; }", "#cv .cta-s { display: none; }", "#cv #hero .cta-s, #cv #start .cta-s { display: inline-flex; }",
              "#cv .cta-v { display: flex; justify-content: center; margin: clamp(1.1rem, 3cqh, 1.6rem) 0 0; }",
              "#cv .vis-top > .vis { order: 0; margin: clamp(1.1rem, 3cqh, 1.8rem) 0 0; }", "#cv .vis-top > .cta-v { order: 1; }",
              "#cv .fq-l .cta-s { position: absolute; top: 100%; right: 0; }"):
        assert r in pcss, r
    assert ".cases-h .cta-s" not in html, "у кейсов кнопки нет — и её стилей тоже"
    assert pcss.index("@container stage (max-width:1023px) {\n    #cv .cta-s { display: none; }") < pcss.index("#cv .vis-top > .cta-v { order: 1; }")
    # телефон: экран не прокручивается — перебор снимаем с отступов над рисунком и над кнопкой, каждый не меньше 8 px
    assert "var ov1 = CTAV ? fr.scrollHeight - fr.clientHeight : 0;" in html
    assert "var m1 = parseFloat(getComputedStyle(e).marginTop) || 0, d = Math.min(n ? ov1 : Math.ceil(ov1 / 2), Math.max(0, m1 - 8));" in html
    assert "sl._cb" not in html, "низ группы больше не решает, прятать ли кружок (FR-SITE217)"
    # компьютер: подзаголовков над рисунками нет; левая колонка — столбиком, рисунок — по центру своей половины
    assert not re.search(r"\bvis-t\b", html), "строки над рисунком нет"
    assert ".vt > :first-child { display: flex; flex-direction: column; }" in html
    assert ".vt > .vis { justify-self: center; width: 100%; }" in html and ".vt .pbx { width: min(100%, 40rem); }" in html
    # рисунок — по центру места от текста до края экрана; сцена — не уже 28rem и не шире 40rem; на кружок — поднимается рисунок, не колонка
    dv = html[html.index("  function deskVt(sp, txt, vis, dx) {"):html.index("  var DENSE = ")]
    assert "if (sp.classList.contains('vt')) { vts.push([sp, txt, vis]); return; }" in html
    assert "if (vts.length) deskVts(vts); else if (!phone) root.classList.remove('pk-col');" in html
    assert "if (sc0) vis.style.width = Math.round(Math.min(40 * rem, Math.max(Wf - te - 2 * g, Math.min(28 * rem, Wf - te - g - 12)))) + 'px';" in dv
    assert "var w = vb.r - vb.l, x = Math.max(te + g, Math.min((te + Wf - w) / 2, Wf - 12 - w)), mx = Math.round(x - (frOff(vis, fr).x + vb.l));" in dv
    assert "b.right" not in dv and "b.bottom" not in dv, "у rr() нет правого и нижнего края (было NaN — ширина сцены не ставилась)"
    assert "var dy = Math.min(p.y + el.offsetHeight - (b.top - gap), frOff(vis, fr).y - (hdr + 14));" in dv, "не выше шапки"
    assert "if (dy > 0.5) vis.style.top = -Math.round(dy) + 'px';" in dv and "sp.style.top = -" not in html, "колонка стоит"
    assert "vis.style.left = ''; vis.style.top = ''; vis.style.width = '';" in html, "сброс при каждом пересчёте"
    # цены и вопросы — тоже по центру правой части; на кружок — левее, не ближе отступа к тексту
    assert "function deskSide(sp, txt, el, full) {" in dv
    assert "if (prR) deskSide(prR.parentNode, $('#pricing .pr-h'), prR); if (fqR) deskSide(fqR.parentNode, $('#faq .fq-l'), fqR, true);" in html
    # собранные страницы — без кнопки и её стилей
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        page = _read(rel)
        assert "#cv .cta-v" not in page and "html.bub-s #cv #bubble-probe" not in page and not re.search(r'class="[^"]*\bcta-[sv]\b', page), rel


def test_cases_search_takes_the_button_place_on_the_phone():
    """FR-SITE219 (владелец 05.12: «давай где поиск он будет вместо кнопки на мобиле»). В мобильной версии (холст до 1023 px) строка
    поиска кейсов — на месте кнопки «Начать ИИ-трансформацию» других экранов: под лентами задач (.cs-v), с тем же отступом. Форма одна —
    её переносит csPlace() только при смене версии (обработчики остаются). На компьютере место пустое и скрыто — поиск под заголовком,
    как был. Рядом с кружком строке нужна вся подсказка, иначе она во всю ширину над кружком (FR-SITE220). В браузере: 360×640 — над
    кружком, 390×844, 412×915, 768×1024 — в ряду кружка, подсказка «Опишите задачу» целиком; компьютер — геометрия та же. У лендинга
    ИИ-стратегии кнопки под контентом нет — поиск под заголовком, как был (стили места — в блоке главной, csPlace — при CTAV)."""
    html = _html()
    cases = html[html.index('<section class="slide" id="cases"'):]
    cases = cases[:cases.index("</section>")]
    assert '<div class="cs-v st d3"></div>' in cases
    assert cases.index('<div class="vis cases-vis st d1">') < cases.index('<div class="cs-v st d3"></div>'), "место — под лентами задач"
    assert cases.index('<form class="cs-q" id="cs-q"') < cases.index('<div class="vis cases-vis'), "в разметке форма — под заголовком"
    assert ".cs-v { display: none; }" in html
    pcss = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    assert "#cv .vis-top > .cs-v { display: flex; justify-content: center; order: 1; margin: clamp(1.1rem, 3cqh, 1.6rem) 0 0; }" in pcss
    assert "#cv .cs-v .cs-q { margin-top: 0; }" in pcss, "стили места — только у главной"
    assert ("var q = $('#cs-q'), v = $('#cases .cs-v'), h = $('#cases .cases-h > div'); if (!q || !v || !h) return;\n"
            "    var to = CTAV && CV().m ? v : h; if (q.parentNode !== to) to.appendChild(q);") in html, "у лендинга (кнопки нет) — как было"
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        assert ".vis-top > .cs-v { display: flex" not in _read(rel), rel
    mob = html[html.index("  function mobLayout() {"):]
    assert mob.index("csPlace();") < mob.index("ctaBot(sp.closest('.slide'), $('.cta-v', sp) || $('.cs-v', sp));") < mob.index("pathFit(phone);")
    assert "var cv0 = $('.cta-v', sp) || $('.cs-v', sp); if (cv0) cv0.style.marginTop = '';" in html, "отступ над строкой — как над кнопкой"
    # рядом с кружком — вся подсказка тем же шрифтом
    assert "pr2.textContent = inp.getAttribute('placeholder') || ''; a.appendChild(pr2); need = a.offsetWidth - inp.offsetWidth + pr2.offsetWidth + 6;" in html
    assert "if (cl + need <= x1) return put(cl, yc - h / 2, Math.min(cr, x1) - cl, true);" in html
    assert "return put(cl, b.top - 10 - h, cr - cl, false);" in html


def test_phone_cta_sits_in_the_bubble_row_and_screens_stretch():
    """FR-SITE220 (владелец 05.12: «тут как будто воздуха нет да и везде можно ж так растянуть чтоб кнопка пониже была»). Телефон и
    мобильная версия главной: кнопка под контентом (у кейсов — строка поиска, FR-SITE219) уходит вниз, в ряд кружка — её середина на
    одной линии с конвертом, она слева от кружка и держит 8 px от кольца прогресса (кольцо — на RINGP px шире кружка); по центру колонки,
    если кружок её не задевает (планшет), иначе от левого края колонки; не хватает места — кнопка плотнее ровно настолько, насколько
    нужно (--ck, ширина проверяется замером); не помещается и так — над кружком, по центру. Заголовок — под шапкой, рисунок — по середине
    места до кружка; сцены пути растут в это место (не выше 1,3 обычной). FAQ: поля строк до 0,85rem, список не ниже верха кружка;
    раскрытый ответ не доходит до кнопки — строки плотнее, плавно, не плотнее 4 px; экран не листается, заголовок стоит. Ширина кнопки
    меряется без перехода (у .btn — transition: all) и после загрузки шрифта — у FAQ тоже. Компьютер — без изменений. В браузере:
    360×640, 375×667, 390×844, 412×915, 768×1024, RU и EN — зазор до кольца 8 px, каждый из восьми ответов FAQ без прокрутки и не доходит
    до кнопки; компьютер 1024×768, 1440×900, 1920×1080 — геометрия экранов та же, что до правки."""
    html = _html()
    pcss = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    for r in ("#cv .cta-b { position: absolute; margin: 0; z-index: 3; }",
              "#cv .cta-b .btn-s { padding: 0 calc(1.15rem - 0.35rem * var(--ck, 0)); font-size: calc(11.5px - 0.5px * var(--ck, 0));",
              "letter-spacing: calc(0.1em - 0.08em * var(--ck, 0)); gap: calc(0.55rem - 0.17rem * var(--ck, 0)); }",
              "#cv .cta-b .cs-q { width: 100%; padding-left: 0.85rem; gap: 0.45rem; }",
              "#cv #faq .qa summary { transition: padding 0.3s ease; }", "#cv #faq .qa-mz .qa summary { transition: none; }"):
        assert r in pcss, r
    assert pcss.index("@container stage (max-width:1023px) {\n    #cv .cta-b {") > 0, "только мобильная версия"
    # замер без перехода; место — только на главной, на телефоне, у экрана с кружком
    assert "var a = cv && cv.firstElementChild; if (a) a.style.transition = 'none';" in html
    assert "if (a) { void a.offsetWidth; a.style.transition = ''; }" in html
    assert ("if (!CTAV || !CV().m || !a || !fr || !inn || !pr || !pr.offsetWidth || !sl || sl.getAttribute('data-head') !== 'bubble' || "
            "!cv.offsetHeight) return null;") in html
    # 8 px от кольца прогресса: кольцо — на RINGP шире кружка, то же число ставит placeAux
    assert "var RINGP = 5;" in html and "R = b.width / 2 + RINGP + 8" in html and "var pad = RINGP;" in html
    assert "R = b.width / 2 + 8," not in html, "считали от кружка без кольца — зазор до кольца был 3 px"
    assert ("yc = Math.min(m ? m.top + m.height / 2 : b.top + b.height - rc, fr.clientHeight - 10 - rc),\n"
            "        dy = Math.abs(yc - by), x1 = dy < R + rc ? bx - Math.sqrt((R + rc) * (R + rc) - dy * dy) + rc : cr,") in html
    # по центру колонки → от левого края → плотнее (с проверкой замером) → над кружком
    assert "if ((cl + cr + w0) / 2 <= x1) return put((cl + cr - w0) / 2, yc - h / 2, 0, true);" in html
    assert "if (cl + w0 <= x1) return put(cl, yc - h / 2, 0, true);" in html
    assert ("for (;;) { cv.style.setProperty('--ck', k.toFixed(2)); if (k >= 1 || cl + a.offsetWidth <= x1) break; "
            "k = Math.min(1, k + 0.02); }") in html
    assert "return put((cl + cr - w0) / 2, b.top - 10 - h, 0, false);" in html
    assert "cv._ct = Math.round(y); cv._g = g; cv._y = low ? Math.floor(b.top - 10) : Math.round(y) - g; return cv._y;" in html
    assert "var op = cv.offsetParent, o2 = op && op !== fr && fr.contains(op) ? frOff(op, fr) : { x: 0, y: 0 };" in html, "у FAQ — от колонки"
    # раскладка: место кнопки решается до сцен; сцены растут до 1,3; рисунок — по середине оставшегося; не помещается — как раньше
    assert "p1 = Math.floor(Math.max(Math.min(p0, 176), Math.min(p0 * 1.3, p0 + fy)));" in html
    assert "it.forEach(function (q) { q.pbx.style.removeProperty('--ph'); ctaOff(q.cv); });" in html
    assert "vis.style.marginTop = (fy >= 0 ? mv + Math.floor(fy / 2) : mv - dv) + 'px';" in html
    assert "vis.style.marginTop = ''; ctaOff(cv0);" in html
    assert "if (c.offsetHeight && !c.classList.contains('cta-b')) mb = Math.max(mb, off(c) + c.offsetHeight);" in html
    # FAQ: строки свободнее, раскрытый ответ — плотнее до 4 px и плавно; пересчёт не посреди перехода; после шрифта — тоже
    fl = html[html.index("  function faqLoose(f, fr, qa, hd, cv) {"):html.index("  function pinFaq() {")]
    assert "cap = 0.85 * (parseFloat(getComputedStyle(document.documentElement).fontSize) || 16), l1 = cv._y - y0, l2 = cv._ct - cv._g - y0;" in fl
    assert "var qt = a ? Math.max(4, Math.min(qc, q0 + (l2 - top - L - a) / (2 * n))) : qc," in fl
    assert "f._qt = Date.now();" in fl
    assert "if (ctaBot($('#faq'), cv1) != null && faqLoose(f, fr, qa, hd, cv1)) { if (G) bubCls(state.i, state.headKind, true); return; }" in html
    assert "ctaOff(cv1); f.classList.add('qa-mz');" in html and "void f.offsetHeight; f.classList.remove('qa-mz');" in html
    assert "if (f && f._qt && Date.now() - f._qt < 340) { clearTimeout(f._qT); f._qT = setTimeout(pinFaq, 360); return; }" in html
    assert "var f = function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); pinFaq(); };" in html
    # собранные страницы — без этого (кнопки под контентом у них нет)
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        assert "#cv .cta-b" not in _read(rel), rel


def test_clip_plays_once_then_player_controls():
    """FR-SITE206 (владелец 04.12, ночь: «когда чел заканчивает разговаривать на блоке, то он просто замолкает и можно сделать или репит
    или некст или назад давай типа плеер»; «и почему последний ролик не озвучивается»). На главной ролик блока играет один раз и встаёт на
    последнем кадре; поверх лица — три кнопки: назад · повторить · дальше (на первом экране «назад», на последнем «дальше» гаснут),
    размер — от размера лица; «повторить» — тот же ролик заново, со звуком, если он включён; другой экран — кнопки убираются; субтитры
    после конца гаснут. У ИИ-стратегии и «Обо мне» ролик один на страницу — идёт по кругу, как раньше. Звук, в котором браузер отказал
    без нажатия, возвращает первое касание страницы — выбор «со звуком» не сбрасывается (иначе финальный ролик шёл без звука)."""
    html = _html()
    assert '<div class="hctl" id="hctl" role="group" aria-label="Плеер" data-i18n-aria="player">' in html
    btns = re.findall(r'<button type="button" data-a="(\w+)" aria-label="([^"]+)" data-i18n-aria="(\w+)"><i class="fa-solid (fa-[a-z-]+)" '
                      r'aria-hidden="true"></i></button>', html)
    assert btns == [("prev", "Назад", "hprev", "fa-backward-step"), ("again", "Повторить", "hagain", "fa-rotate-right"),
                    ("next", "Дальше", "hnext", "fa-forward-step")], btns
    assert "player: 'Плеер', hprev: 'Назад', hagain: 'Повторить', hnext: 'Дальше'," in html
    assert "player: 'Player', hprev: 'Back', hagain: 'Replay', hnext: 'Next'," in html
    assert ".head.ended .hctl { opacity: 1; visibility: visible; transition: opacity 0.35s ease; }" in html
    assert ".head.ended .hs, .head.ended .hplay { opacity: 0; }" in html
    assert "head.style.setProperty('--hb', Math.min(R.w, R.h).toFixed(0) + 'px');" in html, "кнопки — по размеру лица"
    # один раз на главной, по кругу у собранных страниц
    head = html[html.index('<div class="head" id="head"'):html.index('<div class="ring" id="ring"')]
    assert re.findall(r"<video [^>]*>", head) and all(" loop" not in v for v in re.findall(r"<video [^>]*>", head)), "ролики главной — не по кругу"
    assert "if (PAGE.id !== 'home') vids.forEach(function (el) { el.loop = true; });" in html
    assert "el.addEventListener('ended', function () { if (el === vid && !el.loop) { head.classList.add('ended'); ctlSync(); } });" in html
    assert "var b = $$('button', hctl); b[0].disabled = state.i <= 0; b[2].disabled = state.i >= slides.length - 1;" in html
    assert "if (a !== 'again') { go(state.i + (a === 'next' ? 1 : -1)); return; }" in html
    assert "head.classList.remove('ended'); sndOff();" in html and "vid.muted = state.muted; playV(vid);" in html
    assert "if (vid._u !== u) head.classList.remove('ended');" in html, "другой экран — кнопки прежнего ролика убираются"
    assert "var done = vid.ended || head.classList.contains('ended'), txt = state.headKind === 'big' && !done ? c : '';" in html
    # нажатие на кнопку не доходит до лица (перетаскивание, пауза) и до листания страницы
    assert "hctl.addEventListener(t, function (e) { if (e.target.closest && e.target.closest('button')) e.stopPropagation(); });" in html
    # звук: отказ без нажатия — ролик идёт без звука до первого касания; выбор «со звуком» не сбрасывается
    assert "if (n === 'NotAllowedError' && !el.muted) { el.muted = true; if (el === (pend || vid)) { micUI(true); sndLock(); } playV(el); return; }" in html
    assert "state.muted = true; micUI(true); } playV(el)" not in html
    assert "function sndLock() { if (sndL) return; sndL = true; SND_EV.forEach(function (t) { document.addEventListener(t, sndFree, true); }); }" in html
    assert "var v = pend || vid; v.muted = false; if (!v.ended && v.paused) playV(v); bless(); micUI(false);" in html


def test_scene_layout_holds_on_every_size():
    """NFR-SITE118 (ред. 04.12, ночь: сцена крупнее — владелец: «соответственно ты и большего размера можешь сделать!» — и раскладка
    держится на любом размере окна). Раскладка сцен проверена в браузере: компьютер 1024×768, 1280×720,
    1366×768, 1440×900, 1920×1080, 2560×1440, телефоны 360×640, 375×667, 390×844, 430×932, по-русски и по-английски, в итоговом виде
    и посреди анимации (SPEC-SITE.md, NFR-SITE118): подписи вкладок и карточек не режутся, рисунок не заходит под кружок, экран не
    прокручивается, ошибок в консоли нет. Здесь — то, на чём это держится: раскладка считается заново после загрузки шрифта и ещё раз
    через два кадра (Chrome перемеряет текст новым шрифтом не сразу — без второго прохода подпись «Development» резалась на 1 px); вид
    вкладок — один на четыре сцены и решается пробной строкой тем же шрифтом, без своего же класса (FR-SITE210); ещё не нарисованная
    связь схемы не видна совсем; итог «Поддержки» без анимации — версия v1.2 и полоски на последних значениях; сцены четырёх экранов
    одной высоты (строки платформ у «Установки» больше нет, FR-SITE208) — заголовки четырёх экранов при листании стоят."""
    html = _html()
    js, css = _scenes()
    assert ("  function fontLay() {\n    /* FAQ — тоже: ширина кнопки в ряду кружка (FR-SITE220) меряется шрифтом, запасной уже, и кнопка заходила на"
            " кольцо кружка */\n    var f = function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); pinFaq(); };\n"
            "    f(); requestAnimationFrame(function () { requestAnimationFrame(f); });\n  }") in html
    assert "document.fonts.ready.then(fontLay);" in html and "document.fonts.addEventListener('loadingdone', fontLay);" in html
    assert "document.fonts.addEventListener('loadingdone', function () {" not in html, "один обработчик — с двумя проходами"
    assert ("pr.style.cssText = 'position:absolute;left:0;top:0;visibility:hidden;white-space:nowrap;text-transform:uppercase;font-weight:600;"
            "font-family:' + getComputedStyle(b).fontFamily;") in html
    assert "p.removeChild(pr);" in html and "pkCut" not in html
    assert "opacity: 0; transition: stroke-dashoffset 0.55s cubic-bezier(0.65,0,0.35,1), opacity 0s linear 0.55s; }" in css
    assert ("ag.classList.add('on'); $('.pc', ag).textContent = 'v1.2';\n    pqa('.spx-r').forEach(function (row, k) { row.classList.add('on'); "
            "$('.v span', row).textContent = spFmt(k, V[k][3]);") in js
    assert ".pbx-stage { position: relative; height: var(--ph); }" in css and ".dpx .pbx-stage" not in css
    assert "Math.min(40 * rem, Math.max(Wf - te - 2 * g, Math.min(28 * rem, Wf - te - g - 12)))" in html


def test_automation_replaces_implementation():
    """FR-SITE180 (заменяет FR-SITE168). Владелец 02.12 (вечер): «убери всё, что касается консультантов, и блок этот». Слайда консалтинга
    нет, пункта меню «Консалтинг» нет, в ценах нет допа «ИИ-консультанты», в FAQ нет темы «Консалтинг» и ответов про консультанта,
    вопроса-подсказки «выбрать консультанта» нет. Ред. 03.12 (владелец: «Andre AI | AI Consultant»): роль ведущего на плашке —
    «ИИ-консультант» / «AI Consultant»; кроме плашки, слов о консультантах и консалтинге на странице нет."""
    html = _html()
    assert 'id="automation"' not in html and 'data-ask="automation"' not in html and "nav.automation" not in html
    assert 'id="implementation"' not in html and "awp-chat" not in html and "var AW = " not in html and "runAw" not in html
    low = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    low = re.sub(r"/\*.*?\*/", " ", low, flags=re.S)
    role_ru, role_en = '<span class="role" data-i18n="speaker.role">ИИ-консультант</span>', "'speaker.role': 'AI Consultant',"
    assert role_ru in html and role_en in html and 'speaker.role">ИИ-ассистент' not in html and "'speaker.role': 'AI assistant'" not in html
    low = low.replace(role_ru, " ").replace(role_en, " ")
    for gone in ("ИИ-консультант", "AI consultant", "AI Consultant", "Консалтинг", "Consulting", "консультанта", "Ask AI Consultant"):
        assert gone not in low, gone
    assert "automation: ['" not in html, "вопроса перед консультантом нет"
    assert NAV_EN in html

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

def test_headline_accents_0312():
    """FR-SITE182 (владелец 03.12): «Tell me how — how белое», «AI Transformation of Your Company — Your оранж», «"AI solves" —
    фиолетов», «Scale your business (скейл белые, остальное оранж) your headcount — фиолетов»; лид ИИ-плейбука — «закидываешь в Claude
    или в Codex — и готов будет агент»."""
    html = _html()
    hero = html[html.index('<section class="slide'):html.index("</h1>")]
    assert '<span class="l" data-i18n="hero.l2"><span class="go">вашей компании</span></span>' in hero
    assert "'hero.l2': 'of <span class=\"go\">Your Company</span>'" in html
    # ред. 04.12, ночь (FR-SITE201): «Расскажите, как вы работаете» — «как» белое, «вы работаете» — оранжевым
    assert '<span class="l"><span class="pv">Расскажите</span>, как</span><span class="l"><span class="go">вы работаете</span></span>' in html
    assert """'s4.h': '<span class="l"><span class="pv">Tell me</span> how</span><span class="l"><span class="go">you work</span></span>'""" in html
    assert '<span class="l">Найдите <span class="go">свою задачу</span></span><span class="l">и как её <span class="pv">решает ИИ</span></span></h2>' in html
    assert """'s7.h': '<span class="l">Find <span class="go">your task</span></span><span class="l">and how <span class="pv">AI solves</span> it</span>'""" in html
    assert 'data-i18n="s10.l1">Масштабируйте <span class="go">бизнес</span></span>' in html
    assert "'s10.l1': 'Scale <span class=\"go\">your business</span>', 's10.l2': 'not <span class=\"pv\">your headcount</span>'" in html
    # ред. 04.12, вечер (FR-SITE196): строки про Claude и Codex на экране «Внедрение» больше нет — «это в вопросах будет»; ред. 05.12
    # (FR-SITE216): подзаголовка «По плейбуку — сами или с моими коллегами» тоже нет
    assert 'data-i18n="dp.p"' not in html and "'dp.p'" not in html and "Playbook into Claude" not in html


def test_phone_bubble_steps_aside_on_dense_slides():
    """FR-SITE173 → ред. 04.12, ночь (FR-SITE205) → ред. 05.12 (FR-SITE217; владелец: «а чет на мобиле кружок мелкий да и пофиг что
    он заходит за элементы»). На главной кружок на телефоне на всех экранах одного размера — 120 px (самый узкий телефон — 112 px),
    справа внизу, конверт — на его ободке; он не прячется и не ужимается — ни на плотных экранах, ни на ценах и в FAQ, даже если
    заходит на группу «заголовок + рисунок + кнопка». На лендинге ИИ-стратегии (кнопки под контентом нет) — как было: на плотных
    экранах кружок 72 px вверху справа под шапкой, сцена — ниже него; на невысоком телефоне, на ценах и в FAQ кружка нет."""
    html = _html()
    # другие страницы — прежние правила; их классы ставит только страница без нижней кнопки (!CTAV)
    assert "html.bub-s #bubble-probe { width: 72px; height: 72px; top: calc(var(--hdr, 66px) + 10px); bottom: auto; }" in html
    assert "html.bub-off .head, html.bub-off .ring, html.bub-off .tip, html.bub-off #bcap { opacity: 0; visibility: hidden;" in html
    # экраны пути (04.12): маппинг, плейбук, внедрение, поддержка — плотные, как диагностика; strategy — экран лендинга ИИ-стратегии
    assert "var DENSE = /^(maturity|strategy|mapping|playbook|deploy|support)$/;" in html
    assert "var CTAV = !!document.querySelector('.cta-v');" in html
    assert "var id = ORDER[idx], dense = !CTAV && DENSE.test(id), pf = !CTAV && (id === 'pricing' || id === 'faq');" in html
    assert "root.classList.toggle('bub-off', !CTAV && (pf || (dense || id === 'cases') && SH() < 700));" in html
    # главная: ни «спрятать, если группа дошла до кружка», ни меньшего кружка на плотных экранах, ни прятанья письма
    for gone in ("bubNo", "sl._cb", "mw-off", "faqMw", "html.bub-s #cv { --bs: 72px; }"):
        assert gone not in html, gone
    home = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    assert "@container stage (max-width:767px) { #cv { --bs: 120px; } }" in home
    assert "@container stage (max-width:359px) { #cv { --bs: 112px; } }" in home
    assert "bub-off" not in home and "bub-s" not in home and "bub-pf" not in home, "на главной кружок не прячется и не ужимается"
    # кружок и письмо — по одной формуле на всех экранах: письмо на ободке кружка справа внизу
    assert ("#bubble-probe { width: var(--bs); height: var(--bs); right: calc(var(--mwc) - var(--bs) * 0.098 + env(safe-area-inset-right, 0px));\n"
            "    bottom: calc(var(--mwc) - var(--bs) * 0.098 + var(--safe-b, env(safe-area-inset-bottom, 0px))); }") in html
    # лендинг ИИ-стратегии: сцена — ниже кружка вверху, если хватает места
    assert "if (!CTAV && phone && sl && DENSE.test(sl.id) && SH() >= 700)" in html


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
    js = html[html.index("/* ---------- печать «$100+ MILLIONS SAVED»"):html.index("/* ---------- сцены пути")]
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
    # владелец 03.12: «AI Transformation of Your Company — Your оранж»: «Your Company» — оранжевым целиком
    assert '<span class="l" data-i18n="hero.l2"><span class="go">вашей компании</span></span>' in hero and "бизнеса" not in hero.split("</h1>")[0]
    assert "'hero.l2': 'of <span class=\"go\">Your Company</span>'" in html


NAV_EN = ("'nav.maturity': 'Assessment', 'nav.mapping': 'Mapping', 'nav.playbook': 'Playbook', 'nav.deploy': 'Deployment', "
          "'nav.support': 'Support', 'nav.cases': 'Cases', 'nav.pricing': 'Pricing', 'nav.faq': 'FAQ',")
NAV_RU = ["Оценка", "Маппинг", "Плейбук", "Внедрение", "Поддержка", "Кейсы", "Цены", "FAQ"]


def test_menu_is_eight_screens():
    """FR-SITE185 (заменяет FR-SITE183). Владелец 04.12: «в меню были оценка, assessment, у меня был mapping, у меня был playbook, …
    типа внедрение, да. Потом support, отдельно блок. И кейсы, прайсы и FAQ… 8 элементов меню». Меню шапки и телефона — восемь
    пунктов, у каждого свой экран: Оценка · Маппинг · Плейбук · Внедрение · Поддержка · Кейсы · Цены · FAQ (EN — Assessment · Mapping ·
    Playbook · Deployment · Support · Cases · Pricing · FAQ). Пункт горит на своём экране. Восемь пунктов в шапке — с окна 1280 (уже —
    бургер), в окне 1280…1439 меню плотнее. Старые ссылки на экран ИИ-плейбука (#strategy) открывают «Маппинг»."""
    html = _html()
    nav = html[html.index('<!-- page:nav:start -->'):html.index('<!-- page:nav:end -->')]
    items = re.findall(r'<a href="#(\w+)" data-go="(\w+)" style="--ul:(#[0-9A-F]{6})" data-i18n="(nav\.\w+)">([^<]+)</a>', nav)
    ids = ["maturity", "mapping", "playbook", "deploy", "support", "cases", "pricing", "faq"]
    cols = ["#F97316", "#8854F3"] * 4
    assert items == [(i, i, c, "nav." + i, t) for i, c, t in zip(ids, cols, NAV_RU)], items
    assert nav.count("<a ") == 8 and "data-k=" not in nav and "data-on=" not in nav
    menu = html[html.index('<!-- page:menu:start -->'):html.index('<!-- page:menu:end -->')]
    m = re.findall(r'<a href="#(\w+)" data-go="(\w+)" style="--ic:(#[0-9A-F]{6})"><i class="fa-solid (fa-[\w-]+)"></i><span data-i18n="(nav\.\w+)">([^<]+)</span>', menu)
    icons = ["fa-gauge-high", "fa-sitemap", "fa-book-open", "fa-plug", "fa-life-ring", "fa-magnifying-glass", "fa-calculator", "fa-circle-question"]
    assert m == [(i, i, c, ic, "nav." + i, t) for i, c, ic, t in zip(ids, cols, icons, NAV_RU)], m
    assert NAV_EN in html
    # прыжков из меню в шаги плейбука нет (pbxK с 05.12 — шаг продолжения «Плейбука» после «Маппинга», FR-SITE207, а не прыжок)
    for gone in ("'nav.asis'", "'nav.tobe'", "'nav.prq'", "'nav.strategy'", "pbxJump"):
        assert gone not in html, gone
    # подсветка: пункт горит на экранах из data-on (без него — data-go)
    assert ("nav.forEach(function (a) { a.classList.toggle('on', (' ' + (a.getAttribute('data-on') || a.getAttribute('data-go')) + ' ')"
            ".indexOf(' ' + id + ' ') >= 0); });") in html
    assert "    navOn();\n    bar.style.setProperty('--p'" in html, "переход на экран — та же подсветка"
    assert "if (!nav) return;" in html
    assert "if (el.hasAttribute('data-go')) { e.preventDefault(); closeMenu(); go(ORDER.indexOf(el.getAttribute('data-go'))); }" in html
    # старые ссылки: #strategy (экран ИИ-плейбука до 04.12) — на «Маппинг»
    assert ("function hashIdx() { var h = (location.hash || '').slice(1); if (h === 'strategy' && ORDER.indexOf(h) < 0) h = 'mapping'; "
            "return ORDER.indexOf(h); }") in html
    # восемь пунктов в шапке — с окна 1280; в окне 1280…1439 — плотнее, на язык и кнопку не наезжает
    assert "  @container stage (min-width:1280px) {\n    .nav { display: flex;" in html and "@container stage (min-width:1280px) { .burger { display: none; } }" in html
    assert "@container stage (min-width:1280px) and (max-width:1439px) { .nav { padding: 0 0.4rem; } .nav a { padding: 0.3rem 0.42rem; font-size: 13px; } }" in html
    assert "min-width:1180px) {\n    .nav" not in html and "(min-width:1180px) { .burger" not in html


def test_menu_and_scale_like_neuronium():
    """Владелец 02.12: «вверху Assessment / Playbook / OS / Consulting / Cases / Pricing / FAQ»; «как в Нейронии — при уменьшении окна
    объекты не меняются, только пропорционально меньше»; «ИИ ОС: сверху только Company Brain, Run AI workflows from your AI Playbook,
    без People review and decide»; «в англ версии, где мозг, — русские буквы»; финал — «Free AI assessment: 30 minutes, no calls» в одну
    строку."""
    html = _html()
    nav = html[html.index('<!-- page:nav:start -->'):html.index('<!-- page:nav:end -->')]
    # владелец 02.12 (вечер): консалтинга нет — меню без «Консалтинг»
    # ночь: «убери ИИ ОС и блок тоже» — меню без «ОС», мозга нет
    # владелец 04.12: «8 элементов меню» — Оценка · Маппинг · Плейбук · Внедрение · Поддержка · Кейсы · Цены · FAQ (FR-SITE185)
    assert re.findall(r'data-i18n="nav\.\w+">([^<]+)</a>', nav) == NAV_RU
    assert NAV_EN in html
    assert "W = Math.round(w / k); H = Math.round(h / k);" in html
    assert "'s5." not in html and "'os.n" not in html and "People review and decide" not in html
    # финал: строки «Бесплатно: ИИ-диагностика и первый процесс» больше нет (FR-SITE216; владелец 04.12, ночь: «И в конце бесплатная
    # диагностика и первый процесс можешь убрать»)
    assert 'data-i18n="s10.p"' not in html and "'s10.p'" not in html and "Free: AI assessment and your first process" not in html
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
    for sid in ("maturity", "mapping", "playbook", "deploy", "support", "cases"):
        sec = html[re.search(r'<section class="slide[^"]*" id="%s"' % sid, html).start():]
        assert 'inner split vis-top' in sec[:sec.index('</section>')], sid
    assert "function mobLayout() {\n    var phone = CV().m, vts = [];" in html
    # владелец 02.12 (ночь, скрин окна ~920): к мобильной версии в невысоком окне примешивались правила «телефона лёжа» (фото слева,
    # текст справа поверх) — их нет: мобильная версия в любом окне как на телефоне — фото сверху, переход в тёмное, текст снизу
    assert "orientation: landscape" not in html and "W = 1180" not in html
    # компьютер в окне 1024…1179 в натуральную величину: карточка цен уже, заголовок пары — кеглем по своей колонке
    assert "@container stage (min-width:1024px) and (max-width:1179px) { .pr-split { grid-template-columns: minmax(0, 1fr) minmax(0, 27rem); gap: 3cqw; } }" in html
    # с 04.12 (FR-SITE189) так подгоняется любой заголовок: две строки, самая длинная — ровно по колонке
    assert "$$('.h1, .h2').forEach(function (el) {" in html and "$$('.split > :first-child .h2')" not in html
    assert "var x = Math.max(0, (w - W * k) / 2)" in html
    # кружок и письмо (владелец 02.12, ночь, скрин: «я хочу так! … открепить можно — можно кружок перетаскивать куда угодно, а отсюда
    # старт»): на старте серое письмо сидит на ободке кружка справа внизу; кружок тащится куда угодно, письмо остаётся в углу
    assert ("#bubble-probe { width: var(--bs); height: var(--bs); right: calc(var(--mwc) - var(--bs) * 0.098 + env(safe-area-inset-right, 0px));\n"
            "    bottom: calc(var(--mwc) - var(--bs) * 0.098 + var(--safe-b, env(safe-area-inset-bottom, 0px))); }") in html
    assert "offMw" not in html and "G.bx = clamp(drag.bx + dx, 0, vw - G.bs); G.by = clamp(drag.by + dy, 0, vh - G.bs);" in html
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
    # кейсы на компьютере (владелец 02.12, ночь: «кейсы в вебе также надо — слева и справа»): заголовок и поиск — слева, ленты — справа
    # до края экрана, у левого края лент — мягкое затухание
    assert ".split.cases-split > .vis { justify-self: stretch; width: 100%; }" in html
    assert ".cases-split .mq { width: calc(100% + 50cqw); left: 0; margin: 0; }" in html
    assert "mask-image: linear-gradient(90deg, transparent, #000 12%); } }" in html
    # язык — список рядом с кнопкой, без флагов
    hdr = html[html.index('<header class="hdr">'):html.index('</header>')]
    assert '<button type="button" class="lang-b" id="lang-b" aria-haspopup="true" aria-expanded="false" aria-label="Language">' in hdr
    assert '<div class="lang-m" id="lang-m" hidden><button type="button" data-lang="en">EN</button><button type="button" data-lang="ru">RU</button></div>' in hdr
    assert hdr.index('id="lang-b"') < hdr.index('class="btn cta"'), "язык — рядом с кнопкой"
    assert "🇷🇺" not in hdr and "🇬🇧" not in hdr and "flag" not in hdr
    assert "function langMenu(on) {" in html and "if ($('#lang-v')) $('#lang-v').textContent = lang.toUpperCase();" in html
    assert ".one, .lede.one { max-width: 100%; }" in html, "строка «в одну строку» не шире своей колонки"


def test_no_ai_os_block():
    """FR-SITE179 (снято), FR-SITE150 ред. 02.12 ночь. Владелец 02.12 (ночь): «убери ИИ ОС и блок тоже, оставим плейбук … потом уже
    кейсы»: слайда ИИ ОС (мозг, Company Brain) нет, пункта меню нет, вопроса «сначала…?» перед ним нет; Нейроний — только ссылкой в ценах."""
    html = _html()
    for gone in ('id="neuronium"', 'nav.neuronium', 'id="osv"', 'var BRV', 'BR3D', "'os.n", "'s5.", 'data-ask="platform"', "platform: ['",
                 'runBrain', 'buildBrain'):
        assert gone not in html, gone
    low = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    low = re.sub(r"/\*.*?\*/", " ", low, flags=re.S)
    for gone in ("Company Brain", "ИИ-мозг", "ИИ ОС", "AI OS"):
        assert gone not in low, gone
    assert '<a id="ad-os" href="https://neuronium.ai/ru/"' in html, "Нейроний — ссылкой в ценах (под кнопкой, 03.12)"


def _nesting_errors(rel):
    """Лишние и перепутанные закрывающие теги: браузер на них закрывает предков (лишний </div> внутри слайда закрывает колоду
    и #cv), и следующие экраны оказываются вне колоды — под её пустым слоем, где ничего не нажимается."""
    from html.parser import HTMLParser
    void = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr",
            "path", "circle", "rect", "line", "stop", "use", "polyline", "polygon", "ellipse"}

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack, self.bad, self.slides = [], [], []

        def handle_starttag(self, tag, attrs):
            if tag in void:
                return
            a = dict(attrs)
            if tag == "section" and "slide" in (a.get("class") or "").split():
                self.slides.append((a.get("id"), [t for t, _ in self.stack][-1:], [i for _, i in self.stack]))
            self.stack.append((tag, a.get("id")))

        def handle_endtag(self, tag):
            if tag in void:
                return
            if self.stack and self.stack[-1][0] == tag:
                self.stack.pop()
                return
            self.bad.append((self.getpos()[0], tag))
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    break

    p = P()
    p.feed(_read(rel))
    return p


def test_every_slide_sits_inside_the_deck():
    """NFR-SITE114 (владелец 03.12: «прайсинг ничего двинуть не могу»). Лишний </div> в разметке кейсов закрывал колоду раньше времени:
    «Цены», «FAQ» и финал вставали вне <main class="deck"> — под её пустой слой (fixed, z-index 10), ползунок, кнопки и вопросы не
    нажимались. Каждый экран — прямой потомок колоды, закрывающие теги без лишних, — на главной и на собранных из неё страницах."""
    for rel in ("index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        p = _nesting_errors(rel)
        assert not p.bad, (rel, p.bad[:5])
        assert not p.stack, (rel, p.stack[-5:])
        assert p.slides, rel
        for sid, parent, ids in p.slides:
            assert parent == ["main"] and "deck" in ids, (rel, sid, parent, ids[-3:])


def test_titles_are_two_lines_and_ledes_one_line():
    """FR-SITE189 (владелец 04.12): «меньше там вот этих переносов. Короче, у меня всегда title 2 строки, под title 1 строка. Всегда, как
    хочешь, должно вмещаться». На каждом экране главной заголовок — ровно две строки (`.l`, без переносов внутри), под ним — не больше
    одной строки (`.one`; у кейсов — строка поиска); на английском — так же. Ред. 05.12 (FR-SITE216; владелец 04.12, ночь: «давай вот эти
    все, короче, уберем штуки»): строка под заголовком осталась только у первого экрана, цен и FAQ — у диагностики, четырёх сцен пути и
    финала её нет. Не влезает (телефон, длинный перевод, окно 1024…1179) — кегль ровно по колонке (`fitOne`). Невысокое окно мобильной
    версии: радар диагностики ниже — кнопка не уходит за край (920×700)."""
    html = _html()
    deck = html[html.index('<main class="deck" id="deck">'):html.index('</main>')]
    en = html[html.index("    en: {"):]
    for sid in SLIDES:
        sec = re.search(r'<section class="slide[^"]*" id="%s"(.*?)</section>' % sid, deck, re.S).group(1)
        h = re.findall(r'<(h[12]) class="h[12][^"]*"([^>]*)>(.*?)</\1>', sec, re.S)
        assert len(h) == 1, (sid, "один заголовок")
        tag, attrs, body = h[0]
        assert body.count('<span class="l"') == 2 and "<br" not in body, ("заголовок — две строки", sid)
        key = re.search(r'data-i18n="([\w.]+)"', attrs)
        if key:
            val = re.search(r"'%s': '(.*?)'(?:,|\n)" % re.escape(key.group(1)), en).group(1)
            assert val.count('<span class="l">') == 2, ("EN: заголовок — две строки", sid, val)
        else:
            keys = re.findall(r'<span class="l" data-i18n="([\w.]+)">', body)
            assert len(keys) == 2 and all(("'%s': '" % k) in en for k in keys), sid
        ones = re.findall(r'<p class="(?:lede|hero-sub) one[^"]*" data-i18n="([\w.]+)">([^<]+)</p>', sec)
        if sid == "cases":
            assert not ones and '<form class="cs-q" id="cs-q" role="search" novalidate>' in sec, "у кейсов под заголовком — строка поиска"
        elif sid in ("hero", "pricing", "faq"):
            assert len(ones) == 1, ("под заголовком — одна строка", sid, ones)
            assert ("'%s': '" % ones[0][0]) in en, (sid, ones[0][0])
        else:
            assert not ones and '<p class="lede' not in sec and 'class="hero-sub' not in sec, ("подзаголовка нет (FR-SITE216)", sid)
    assert ".one { white-space: nowrap;" in html
    assert ("    $$('.h1, .h2').forEach(function (el) {\n      el.style.fontSize = '';\n      var p = el.parentElement, cs = getComputedStyle(p), "
            "w = Math.min(el.clientWidth, p.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)), sw = 0;\n"
            "      $$('.l', el).forEach(function (l) { sw = Math.max(sw, l.scrollWidth); });\n"
            "      if (w > 0 && sw > w + 0.5) { var fs = parseFloat(getComputedStyle(el).fontSize); "
            "el.style.fontSize = Math.max(14, Math.floor(fs * w / sw * 10) / 10) + 'px'; }") in html
    assert "@container stage (max-width:1023px) { #radar { max-height: min(60cqh, calc(100cqh - 400px)); } }" in html


def _mp4(path):
    """Короткий разбор MP4 без ffmpeg: порядок верхних коробок, видео (профиль, сторона), звук (каналы, частота), длительность."""
    data = open(path, "rb").read()
    top, i = [], 0
    while i + 8 <= len(data):
        size, kind = int.from_bytes(data[i:i + 4], "big"), data[i + 4:i + 8].decode("latin-1")
        if size == 1:
            size = int.from_bytes(data[i + 8:i + 16], "big")
        top.append(kind)
        if size < 8:
            break
        i += size
    moov = data[data.index(b"moov"):]
    a = moov.index(b"avc1")
    c = moov.index(b"avcC")
    m = moov.index(b"mp4a")
    h = moov.index(b"mvhd")
    scale, dur = int.from_bytes(moov[h + 16:h + 20], "big"), int.from_bytes(moov[h + 20:h + 24], "big")
    return {"top": top, "w": int.from_bytes(moov[a + 28:a + 30], "big"), "h": int.from_bytes(moov[a + 30:a + 32], "big"),
            "profile": moov[c + 5], "ch": int.from_bytes(moov[m + 20:m + 22], "big"), "rate": int.from_bytes(moov[m + 28:m + 30], "big"),
            "dur": dur / float(scale), "head": data[:4096] + moov[:65536]}


def test_head_clip_per_screen():
    """FR-SITE190, NFR-SITE115 (владелец 04.12: «добавил новые видосы — en1, en2 и en3 + ru; мне надо нарезать эти видосы на каждый блок;
    я скинул тайминги, чтобы нарезать на блоки»). На каждом экране главной голова говорит свою часть сценария: ролики
    `assets/heads/<язык>/NN-<экран>.mp4`, нарезанные из записей владельца по паузам между частями (`tools/cut_heads.py`), субтитры — фразы
    из расшифровки по времени ролика. Лендинг ИИ-стратегии и «Обо мне» — со своим роликом. Ролики лёгкие и играют везде: H.264 High
    4:2:0, moov в начале, звук AAC моно 48 кГц, кружок — до 720×720, большая голова — до 960×960, каждый — не больше 3 МБ;
    `tools/cut_heads.py --check` сверяет HEADS с расшифровкой и таблицей разрезов."""
    import subprocess
    html = _html()
    js = html[html.index("  /* heads:start */\n"):html.index("  /* heads:end */\n")]
    assert "  /* Собрано tools/cut_heads.py из assets/heads/*.srt и таблицы разрезов — правьте их, не этот участок */\n  var HEADS = {" in js
    heads = re.findall(r"^    (\w+): \{ label: \{ ru: \"([^\"]+)\", en: \"([^\"]+)\" \}, src: \{ ru: \"([^\"]+)\", en: \"([^\"]+)\" \},\n"
                       r"      cues: \{ ru: (\[.*?\]),\n              en: (\[.*?\]) \} \}", js, re.M)
    assert [x[0] for x in heads] == SLIDES, [x[0] for x in heads]
    big = ("hero", "start")
    for k, (sid, lru, len_, sru, sen, cru, cen) in enumerate(heads):
        for lang, src, cues in (("ru", sru, cru), ("en", sen, cen)):
            assert src == "/assets/heads/%s/%02d-%s.mp4" % (lang, k + 1, sid), src
            path = os.path.join(_ROOT, src.lstrip("/"))
            assert os.path.isfile(path), src
            v = _mp4(path)
            assert v["top"].index("moov") < v["top"].index("mdat"), ("moov в начале — играет, не докачав", src)
            assert v["profile"] == 100, ("H.264 High (не 4:4:4 — iPhone его не играет)", src, v["profile"])
            assert v["w"] == v["h"] and v["w"] <= (960 if sid in big else 720), (src, v["w"], v["h"])
            assert v["ch"] == 1 and v["rate"] == 48000, (src, v["ch"], v["rate"])
            assert b"\xa9xyz" not in v["head"] and b"com.apple.quicktime" not in v["head"], ("без метаданных телефона", src)
            assert os.path.getsize(path) <= 3 * 1024 * 1024, (src, os.path.getsize(path))
            assert 6 <= v["dur"] <= 20, (src, v["dur"])
            cs = json.loads(cues)
            assert cs and all(0 <= t < v["dur"] for t, _ in cs), ("субтитры — внутри ролика", src)
            assert [t for t, _ in cs] == sorted(t for t, _ in cs) and all(len(p) <= 40 for _, p in cs), src
    # голова главной берёт ролик и субтитры экрана; на лендинге и «Обо мне» (PAGE.id не 'home') — свои
    assert "function headOf(id) { return PAGE.id === 'home' ? HEADS[id] || null : null; }" in html
    assert "function headSrc(id) { var h = headOf(id); return (h && h.src && h.src[state.lang]) || VIDEO[state.lang]; }" in html
    assert "function headCues(id) { var h = headOf(id); if (h && h.src) return (h.cues && h.cues[state.lang]) || []; return CUES[state.lang]; }" in html
    assert "var PAGE = { id: 'home'," in html
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        page = _read(rel)
        assert "var PAGE = { id: 'home'," not in page, rel
    # расшифровки владельца — в репозитории, таблица разрезов и HEADS совпадают
    for lang in ("ru", "en"):
        assert os.path.isfile(os.path.join(_ROOT, "assets", "heads", lang + ".srt")), lang
    r = subprocess.run([sys.executable, os.path.join(_ROOT, "tools", "cut_heads.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0 and "HEADS OK" in r.stdout, (r.stdout, r.stderr)


def test_head_clips_switch_smoothly_and_load_one_by_one():
    """FR-SITE192, NFR-SITE116. Владелец 04.12: «нарезать ролики на части под каждый блок, но так, чтобы всё плавно переключалось и сразу
    подгружалось видео следующего блока — эффективно: не все видео сразу скачиваются, а сначала 1-й блок, сразу же второй и т. д.».
    Два слоя <video>: новый ролик проявляется поверх старого, когда пошли кадры; загрузка — по одному файлу: ролик открытого экрана
    (по сети), затем следующие два экрана целиком в память; ненужное обрывается. Проверено в браузере на WebM-копиях роликов."""
    html = _html()
    head = html[html.index('<div class="head" id="head"'):html.index('<div class="ring" id="ring"')]
    # ред. 04.12, ночь (FR-SITE206): ролик блока играет один раз — loop ставит скрипт только собранным страницам
    assert '<video id="head-video" poster="/andre_ai.jpg" muted autoplay playsinline preload="auto"></video>' in head
    assert '<video id="head-video-2" poster="/andre_ai.jpg" muted playsinline preload="auto" style="opacity:0"></video>' in head
    assert ".head video { position: absolute; left: 0; top: 0; width: 100%; height: 100%; object-fit: cover;" in html, "слои друг на друге"
    assert "vids = [vid, $('#head-video-2')].filter(Boolean)" in html
    eng = html[html.index("  /* ---------- ролики головы: плавная смена"):html.index("  /* колесо, свайп, клавиши — блок за блоком;")]
    # очередь: открытый экран и два следующих (экономия трафика — один), по одному файлу, сначала — ролик на экране
    assert "AHEAD = navigator.connection && navigator.connection.saveData ? 1 : 2;" in eng
    assert "if (PAGE.id !== 'home' || state.i < 0) return out;" in eng, "лендинг и «Обо мне» ничего не подгружают"
    assert "for (k = 0; k <= AHEAD && state.i + k < ORDER.length; k++) { id = ORDER[state.i + k]; if (headOf(id)) out.push(headSrc(id)); }" in eng
    assert "if (net && list.indexOf(net) < 0) { c0 = CLIP[net]; if (c0 && c0.ctl) c0.ctl.abort(); delete CLIP[net]; net = null; }" in eng
    assert "if (net || !cur._full) return;" in eng
    assert "fetch(u, { signal: ctl ? ctl.signal : undefined, priority: 'low' })" in eng
    assert "rec.b = URL.createObjectURL(new Blob([b], { type: 'video/mp4' }));" in eng
    assert "if (!c) CLIP[u] = { s: 'net' };" in eng, "ролик, что играет по сети, второй раз не качаем"
    assert "if (e.type === 'progress' && !(b && b.length && d && b.end(b.length - 1) >= d - 0.3)) return;" in eng
    assert "if (!el._full) el._ft = setTimeout(function () { el._full = true; if (el === (pend || vid)) pump(); }, 8000);" in eng
    # смена: новый проявляется поверх, старый без звука договаривает; прошлый переход сразу встаёт целиком
    assert "pend = el; vid.muted = true;" in eng
    assert "el.style.transition = vid.style.transition = 'none'; vid.style.opacity = '1';\n    el.style.opacity = '0'; el.style.zIndex = '2'; vid.style.zIndex = '1';" in eng
    assert "el._pt = setTimeout(function () { if (el === pend) shown(el); }, 6000);" in eng
    assert "old._t = setTimeout(function () { if (old !== vid && old !== pend) { old.pause(); old.style.opacity = '0'; } }, 450);" in eng
    assert "el.addEventListener('playing', function () { if (el === pend) shown(el); });" in html
    # уже качающийся ролик экрана — ждём (до 2 с), а не тянем второй раз
    assert "if (c && c.s === 'get') {" in eng and "applyHeadSrc(); }, 2000);" in eng
    assert "if (wait === u) applyHeadSrc(); else pump();" in eng
    # звук: звучит то, что на экране или вот-вот будет; iPhone — «разрешаем» оба слоя; не разрешили — без звука
    assert "var v = pend || vid;" in html and "if (!m) bless();" in html
    assert "vids.forEach(function (el) { if (el === vid || el === pend) return; var p = el.play && el.play(); if (p && p.catch) p.catch(noop); el.pause(); });" in html
    assert "if (n === 'NotAllowedError' && !el.muted) { el.muted = true; if (el === (pend || vid)) { micUI(true); sndLock(); } playV(el); return; }" in eng
    # из памяти не играет — тот же ролик по сети
    assert "if (el._blob) { CLIP[el._u] = { s: 'bad' }; setClip(el, el._u, el._id); if (el === pend || el === vid) playV(el); return; }" in html
    # субтитры — того ролика, что играет; «кинескоп» — обоим слоям; первый ролик ставит go(), не setLang
    assert "var list = pend || wait ? [] : (vid._cues || headCues(ORDER[state.i])), ct = vid.currentTime || 0" in html
    assert "vset('transform', 'translateY(-50%) scaleY(' + sq.toFixed(4) + ')');" in html and "vid.style.transform" not in html
    assert "if (init) vid.muted = true; else if (changed) applyHeadSrc();" in html
    assert "var swapT;" not in html, "прежняя смена с затуханием в пустоту — убрана"
    # NFR-SITE116: у функций основного скрипта уникальные имена — поздняя одноимённая молча подменяет раннюю
    # (так однажды `function done` формы заявки подменил завершение смены ролика)
    main = html[html.index("/* page:config:start */"):]
    names = re.findall(r"^  function (\w+)\(", main, re.M)
    assert not sorted({n for n in names if names.count(n) > 1}), sorted({n for n in names if names.count(n) > 1})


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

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
    """FR-SITE98. Владелец: «по середине пусть тайтлы и анимации будут всё же на
    мобиле … по центру, по середине». На телефоне заголовки — по центру ширины;
    пара «заголовок + анимация» — ровно по середине экрана под шапкой
    («тут не по середине, а к верху» — потолок по кружку снят)."""
    html = _html()
    # FAQ с 03.12 — тоже пара «заголовок слева, вопросы справа» (.split): на телефоне его заголовок центрует общее правило .split
    css = re.search(r"@container stage \(max-width:1023px\) \{\n    \.split > :first-child, \.pr-h > div:first-child \{ text-align: center; \}(.*?)\n  \}", html, re.S)
    assert css, "правило центровки заголовков на телефоне"
    assert ".split .kicker, .split .actions, .pr-h .kicker { justify-content: center; }" in css.group(1)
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
    return html[html.index("/* Цены (владелец 03.12"):html.index("var DIMS = {")] + \
        html[html.index("/* ---------- калькулятор (30.11) ---------- */"):html.index("/* ---------- заявки и рассылка")]


def test_slides_in_order():
    """FR-SITE184 (заменяет порядок FR-SITE150). Владелец 04.12 прислал сценарий озвучки из 10 частей: «Знакомство · Диагностика ·
    Систематизация (Маппинг) · Автоматизация (Плейбук) · Внедрение · Сопровождение (Поддержка) · Результаты (Кейсы) · Стоимость ·
    Консультация (Вопросы) · Финал» — «убери то, что мы делали, это разные блоки»: экранов десять, у каждой части — свой. Путь после
    диагностики — четыре экрана со своими сценами (`.sc-s`), с кружком; блока «Путь» нет (FR-SITE172)."""
    html = _html()
    ids = re.findall(r'<section class="slide[^"]*" id="([a-z]+)"', html)
    assert ids == SLIDES, ids
    for sid, sc in (("mapping", "map"), ("playbook", "pb"), ("deploy", "dp"), ("support", "sp")):
        m = re.search(r'<section class="slide sc-s" id="%s" data-head="bubble">(.*?)</section>' % sid, html, re.S)
        assert m, sid
        sec = m.group(1)
        assert '<div class="frame"><div class="inner split vis-top">' in sec, sid
        assert re.search(r'<p class="kicker st"><span data-i18n="\w+\.k">[^<]+</span></p>', sec), ("надзаголовок", sid)
        assert '<h2 class="h2 st"' in sec and '<p class="lede one st d1"' in sec and '<div class="actions st d2">' in sec, sid
        assert 'data-sc="%s"' % sc in sec and '<div class="pbx-stage" aria-hidden="true">' in sec, sid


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
    """FR-SITE156. «На каждом экране — переход в продукт, никакого „узнать об ИИ-мозге“»; перед ИИ-плейбуком — вопрос «не хотите
    сначала…?» (блока ИИ ОС с 02.12, ночь, нет — и вопроса перед ним)."""
    html = _html()
    assert "Узнать об ИИ-мозге" not in html and "Discover AI Brain" not in html and "andre.technology/ai-strategy/" not in html
    assert "Обучаем" not in html and "nav.training" not in html and "nav.change" not in html
    mat = html[html.index('id="maturity"'):html.index('id="mapping"')]
    assert 'class="btn btn-s" href="https://maturity.andre.technology/?lang=ru"' in mat
    # FR-SITE184: «Маппинг» — начать интервью, «Плейбук» — получить плейбук (оба — в продукт, перед ним «сначала диагностика?»);
    # «Внедрение» и «Поддержка» — заявка (сценарий: «если понадобится помощь — обратитесь к моим коллегам»)
    for sid, ask in (("mapping", "map"), ("playbook", "strategy")):
        sec = html[html.index('<section class="slide sc-s" id="%s"' % sid):]
        sec = sec[:sec.index('</section>')]
        assert 'href="https://strategy.andre.technology/?pkg=strategy&amp;emp=5&amp;period=month&amp;lang=ru" data-ask="%s"' % ask in sec, sid
    for sid in ("deploy", "support"):
        sec = html[html.index('<section class="slide sc-s" id="%s"' % sid):]
        sec = sec[:sec.index('</section>')]
        assert 'href="#%s" data-lead="' % sid in sec and 'data-lead-kind="%s" aria-haspopup="dialog"' % sid in sec, sid
    assert "strategy: ['" in html and "map: ['" in html and "platform: ['" not in html and 'data-ask="platform"' not in html
    assert "'С ней карта процессов точнее. 30 минут, без звонков.', 'Сначала диагностика', 'Сразу к интервью']" in html
    assert "'It makes the process map sharper. 30 minutes, no calls.', 'Assessment first', 'Straight to the interview']" in html
    assert "f.setAttribute('href', fh);" in html
    assert "var df = k === 'strategy' || k === 'map', fh = df ? diagUrl() : entryUrl('strategy', curN());" in html
    assert """$$('[data-ask="strategy"], [data-ask="map"], #pth [data-step="strategy"]').forEach(function (a) {""" in html


def test_seat_price_formula():
    """FR-SITE157 (ред. 01.12, ответы владельца). ИИ ОС — «для Нейрония так же, как на Нейронии»: в месяц N × (20 − 10/3·log10 N), как
    workforcePrice в nr-page (src/data/pricing.ts): для одного $20, у пятерых $88, дальше к $10 за человека, суммы целые и круглые;
    Pro — до 10 человек, Team — до 100, больше 100 — по запросу; со своим ключом — $19. Консультант — от $59 за воркфлоу."""
    import math
    js = _calc_js()
    # владелец 02.12 (ночь): «цена одна в ценах», «из FAQ тоже убери цены ИИ ОС» — формулы ИИ ОС на сайте нет; сама формула —
    # на neuronium.ai (nr-page, src/data/pricing.ts), здесь — проверка, что она не разошлась с прежней (если цены вернут)
    assert "var MAXN = 251, RNG_MAX = 250, RNG_FREE = 60;" in js and "CONSULT" not in js and "WORKFLOW" not in js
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
    """FR-SITE170 (ред. 03.12, вечер, третий круг) → FR-SITE198 (ред. 04.12, вечер). Таблица владельца «Сотрудников · Прайс · Цена для
    клиента» — «мне прайс надо перетащить, без „цена со скидкой“»; на сайте — только прайс, и теперь это подписка в месяц («one-time up to
    29 employees — убери, это ежемесячная подписка»): 1 — $19; 2–3 — $49; 4–7 — $99; 8–14 — $190; 15–29 — $390; 30–45 — $590; 46–76 —
    $990; 77–115 — $1 490; 116–155 — $1 990; 156–198 — $2 490; 199–250 — $2 990; 251+ — по запросу; бесплатно — только первый процесс;
    полоска кончается на 250, число можно набрать любое. Строки тарифа и ИИ-навыков нет."""
    import math
    js = _calc_js()
    html = _html()
    m = re.search(r"var PB_TIERS = (\[\[.*?\]\]);", js)
    assert m, "сетка цен"
    tiers = json.loads(m.group(1))
    assert tiers == [[1, 19], [3, 49], [7, 99], [14, 190], [29, 390], [45, 590], [76, 990], [115, 1490], [155, 1990], [198, 2490], [250, 2990]]
    assert "var MAXN = 251, RNG_MAX = 250, RNG_FREE = 60;" in js

    def price(n):
        for top, p in tiers:
            if n <= top:
                return p
        return None
    owner = {1: 19, 2: 49, 3: 49, 4: 99, 7: 99, 8: 190, 14: 190, 15: 390, 29: 390, 30: 590, 45: 590, 46: 990, 76: 990, 77: 1490,
             115: 1490, 116: 1990, 155: 1990, 156: 2490, 198: 2490, 199: 2990, 250: 2990}
    assert {n: price(n) for n in owner} == owner and price(251) is None
    assert "function pbPrice(n) { for (var i = 0; i < PB_TIERS.length; i++) if (n <= PB_TIERS[i][0]) return PB_TIERS[i][1]; return null; }" in js
    assert "var S = more ? null : pbPrice(n);" in js
    # в месяц; крайнее левое положение — «Бесплатно»: первый процесс (владелец 03.12: «бесплатно только первый процесс»)
    assert "$('#pb-per').textContent = free ? P.first : S ? P.month : '';" in js
    assert "month: 'в месяц'," in js and "month: 'per month'," in js and "first: 'первый процесс'," in js and "first: 'first process'," in js
    assert "rg.setAttribute('aria-valuetext', free ? P.free + ', ' + P.first : P.emp(n, more));" in js
    for gone in ("PB_SKILLS", "pb-tier", "pb-skills", "skFirst", "tierTop", "P.tier(", "P.sk(", "tier: function", "sk: function"):
        assert gone not in html, gone
    # только прайс: без зачёркнутой цены, без «−10%», без копеек и без слова «скидка» на странице
    assert "roll($('#pb-num'), free ? P.free : S ? big(S) : P.req, quiet);" in js
    assert "function big(d) { return thin(money(d, L).slice(1)); }" in js
    seen = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S)
    for gone in ("pb-was", "pb-old", "pb-off", "pbDeal", "PB_OFF", 'class="ct"', ".t-pr .ct", "−10%", "10% off", "17,10", "17.10", "2 691", "2,691"):
        assert gone not in seen, gone
    assert "скидк" not in seen and "discount" not in seen.lower()
    # деньги — целые доллары: «$1 490» (разряды неразрывным пробелом), по-английски «$1,490»
    assert "function money(d, L) { return '$' + grp(Math.round(d), L); }" in js
    assert "function grp(d, L) { return String(d).replace(/\\B(?=(\\d{3})+(?!\\d))/g, L === 'en' ? ',' : '\xa0'); }" in js
    # ползунок: слева — «Бесплатно» (0…60), дальше 1…250 по логарифму; 5 сотрудников — 334
    assert ("function posToN(v) { return Math.max(1, Math.min(RNG_MAX, Math.round(Math.pow(RNG_MAX, Math.max(0, v - RNG_FREE) / (1000 - RNG_FREE))))); }"
            in js)
    assert "function nToPos(n) { return n >= RNG_MAX ? 1000 : RNG_FREE + Math.round(Math.log(Math.max(1, n)) / Math.log(RNG_MAX) * (1000 - RNG_FREE)); }" in js

    def n_to_pos(n):
        return 1000 if n >= 250 else 60 + round(math.log(max(1, n)) / math.log(250) * 940)

    def pos_to_n(v):
        return max(1, min(250, round(250 ** (max(0, v - 60) / 940))))
    assert n_to_pos(5) == 334 and n_to_pos(1) == 60 and pos_to_n(60) == 1 and pos_to_n(1000) == 250
    # ползунком достаётся каждая ступень (верхняя граница) и каждое число до 60
    assert all(pos_to_n(n_to_pos(n)) == n for n in [1, 3, 7, 14, 29, 45, 76, 115, 155, 198, 250] + list(range(1, 61)))
    assert ("$('#emp-n').addEventListener('input', function (e) { var v = +e.target.value; state.free = v < RNG_FREE; "
            "state.emp = state.free ? 1 : posToN(v); renderCalc(); });") in js
    assert "if (v >= 1) { state.free = false; state.emp = Math.min(v, MAXN); renderCalc(); }" in js, "набранное число — платная ступень"
    assert "gs.innerHTML = free ? P.start : S ? t(gs.getAttribute('data-i18n')) : P.contact;" in js
    assert "start: 'Начать бесплатно'," in js and "start: 'Start free'," in js
    assert "OS_TIERS" not in js and "seatPrice" not in js and "osTier" not in js


def test_pricing_controls_and_cards():
    """FR-SITE170 (ред. 03.12) → FR-SITE198 (ред. 04.12, вечер). Владелец 03.12: «где прайс двигаю — это один виджет, одна рамка… самую
    топовую минималистичную»; «фиолетово-оранжевые переходы не надо». 04.12, вечер: «в прайсе не AI Playbook, а AI Transformation»; «The
    install program for AI employees, one-time, priced by headcount — всё не так, мы продаём ИИ-трансформацию»; «AI maturity free — самое
    первое»; «пунктирные линии — мусорно, и так же, как выше: маппинг, плейбук и т. д.»; «Also opens in Neuronium — like Claude and Codex —
    убери»; «one-time up to 29 employees — убери, это ежемесячная подписка»; «не systemized, а organized, недолго, минималистично»;
    «Closed AI model — secured»; «во внедрении пишем, что можете установить сотрудников в Claude, Codex, n8n или Нейроний (с Нейронием —
    гиперссылка)». Слева — надзаголовок, заголовок «ИИ-трансформация в одной подписке», строка «Помесячно, по числу сотрудников»; справа —
    одна рамка: название и защищённая ИИ-модель, цена в месяц, ползунок с числом, пять шагов пути строками без пунктира, кнопка «Начать
    ИИ-трансформацию», под ней — «Первый процесс — бесплатно»."""
    sec = _pricing()
    html = _html()
    assert '<div class="inner split pr-split">' in sec and '<div class="pr-r st d1" id="pkgs">' in sec
    assert sec.index('class="pr-h st"') < sec.index('id="pkgs"'), "слева — заголовок, справа — рамка цен"
    assert ('<h2 class="h2" data-i18n="s8.h"><span class="l"><span class="pv nw">ИИ-трансформация</span></span><span class="l">в '
            '<span class="go">одной подписке</span></span></h2>') in sec
    assert ("""'s8.h': '<span class="l"><span class="pv nw">AI Transformation</span></span><span class="l">in <span class="go">one """
            """subscription</span></span>'""") in html
    assert '<p class="lede one" data-i18n="s8.sub">Помесячно, по числу сотрудников</p>' in sec and "'s8.sub': 'Monthly, priced by headcount'" in html
    # одна рамка: название → цена в месяц → ползунок → шаги → кнопка → «первый процесс — бесплатно»
    assert sec.count('<article class="pb-card"') == 1 and 'class="tier"' not in sec and 'class="tiers"' not in html
    card = sec[sec.index('<article class="pb-card"'):sec.index('</article>')]
    order = ['data-i18n="pb.n">ИИ-трансформация</p>', 'data-i18n="pb.lock">Защищённая ИИ-модель</span>', 'id="pb-num"', 'id="pb-per"',
             'id="emp-n" type="range" min="0" max="1000" step="1" value="334"', 'id="emp-in" type="text" inputmode="numeric"', '<ul class="pb-inc">',
             'data-pick="strategy"><span data-i18n="s8.c.strategy">Начать ИИ-трансформацию</span>', 'data-i18n="s8.first">Первый процесс — бесплатно</p>']
    at = [card.index(k) for k in order]
    assert at == sorted(at), "порядок в рамке"
    assert sec.count('id="emp-n"') == 1 and sec.count('id="ad-os"') == 1 and '<a class="ad"' not in html and "'ad.os'" not in html
    # шаги — как в меню: значок, шаг и что даёт; ИИ-зрелость — первой и бесплатно (оранжевым); без пунктира
    steps = re.findall(r'<li><i class="fa-solid (fa-[a-z-]+)" aria-hidden="true"></i><span data-i18n="pb\.s(\d)">([^<]+)</span>'
                       r'<b(?: class="fr")? data-i18n="pb\.v\d">(.*?)</b></li>', card)
    assert [(n, w) for _, n, w, _ in steps] == [("1", "ИИ-зрелость"), ("2", "Маппинг"), ("3", "Плейбук"), ("4", "Внедрение"), ("5", "Поддержка")], steps
    assert [v for _, _, _, v in steps][:3] == ["бесплатно", "систематизация бизнеса", "редизайн под ИИ"] and steps[4][3] == "после запуска"
    assert [ic for ic, _, _, _ in steps] == ["fa-gauge-high", "fa-sitemap", "fa-book-open", "fa-plug", "fa-life-ring"], "значки — как в меню телефона"
    assert '<b class="fr" data-i18n="pb.v1">бесплатно</b>' in card, "ИИ-зрелость — бесплатно, оранжевым"
    # Внедрение — площадки строкой, Нейроний — ссылкой (адрес — по языку)
    assert ('<b data-i18n="pb.v4">Claude, Codex, n8n, <a id="ad-os" href="https://neuronium.ai/ru/" data-href-ru="https://neuronium.ai/ru/" '
            'data-href-en="https://neuronium.ai/" target="_blank" rel="noopener">Нейроний</a></b>') in card
    assert ("'pb.v4': 'Claude, Codex, n8n, <a id=\"ad-os\" href=\"https://neuronium.ai/\" data-href-ru=\"https://neuronium.ai/ru/\" "
            "data-href-en=\"https://neuronium.ai/\" target=\"_blank\" rel=\"noopener\">Neuronium</a>'") in html
    for k, v in (("pb.n", "AI Transformation"), ("pb.lock", "Secured AI model"), ("pb.s1", "AI maturity"), ("pb.v1", "free"), ("pb.s2", "Mapping"),
                 ("pb.v2", "your business, organized"), ("pb.s3", "Playbook"), ("pb.v3", "redesigned for AI"), ("pb.s4", "Deployment"),
                 ("pb.s5", "Support"), ("pb.v5", "after launch"), ("s8.c.strategy", "Start AI transformation"), ("s8.first", "First process free")):
        assert "'%s': '%s'" % (k, v) in html, k
    # убрано: «Открывается и в Нейронии», тариф и ИИ-навыки, разовая оплата, «закрытая модель», «systematized», «программа установки»
    seen = re.sub(r"/\*.*?\*/", " ", re.sub(r"<!--.*?-->", " ", html, flags=re.S), flags=re.S)
    for gone in ("pb-nr", "'pb.nr'", "Also opens in", "Открывается и в", "pb-skl", "'pb.sk'", "one-time", "One-time", "разово", "Разово",
                 "Closed AI model", "Закрытая ИИ-модель", "systematized", "install program", "Программа <span", "ИИ-плейбук</p>",
                 "'pb.n': 'AI Playbook'", "pb-fn", "fns:", "pb-desc", "наборы ИИ-навыков", "100 ИИ-сотрудников", "100 AI employees", "ad.oss"):
        assert gone not in seen, gone
    assert 'ad.h' not in html and sec.count('class="num"') == 1, "в ценах одна цена"
    assert "Private model" not in html and 'id="ad-cons"' not in sec and "ИИ-консультант" not in sec and "wfP" not in html and "партнёр" not in sec
    assert '≈' not in sec and 'Рекомендуем' not in sec and 'id="period"' not in sec and "−17%" not in html
    # без пунктира и «точек-проводников» (владелец: «пунктирные линии — мусорно»)
    css = html[html.index("  /* ===== 8. цены (владелец 03.12"):html.index("  /* ===== 9. вопросы ===== */")]
    assert "dashed" not in css and "dotted" not in css and '<i aria-hidden="true"></i><b' not in card
    assert ".pb-inc li > b.fr { font-weight: 600; color: var(--o2); }" in css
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
    assert "row.classList.toggle('req', !S || free); row.classList.toggle('free', free);" in js and ".t-pr .req .num {" in html
    assert ".t-pr .ask" not in html
    # телефон: «Сотрудников» и число строкой, ползунок под ними во всю ширину; ужатие не мельче 0,9; на невысоком — без строки-повтора
    assert ".emp { flex-wrap: wrap; justify-content: space-between; gap: 0.15rem 0.5rem; margin-top: 0.9rem; }" in css
    assert ".emp .rng { order: 1; flex: 1 1 100%; height: 40px; }" in css
    assert "@container stage (max-width:767px) and (max-height:700px) { #pricing .pr-h .lede { display: none; } }" in html
    assert "zmin = SW() < 768 ? 0.9 : 0.5" in js
    # телефон: каждая строка шагов — в одну строку (кегль — от ширины списка), название и замок — одной строкой
    assert '.pb-inc { container-type: inline-size; --pbk: 22.4; } html[lang="en"] .pb-inc { --pbk: 23.6; }' in css
    assert ".pb-inc li { gap: 0.5rem; font-size: min(12px, calc((100cqi - 36px) / var(--pbk))); }" in css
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
    """FR-SITE149 (ред. 30.11): подгонка цены меряет в том же кадре — у ужимаемого переходов нет."""
    html = _html()
    assert "#pkgs .t-pr, #pkgs .t-pr *, #pricing .frame > .inner { transition: none !important; }" in html
    js = _calc_js()
    assert "$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });" in js
    assert "inn.style.zoom = ''; fitPrices();" in js
    assert "document.fonts.ready.then(function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); });" in html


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
    # цена — подписка в месяц, та же сетка; разовой оплаты и ИИ-навыков нет
    assert ("Диагностика — бесплатно. ИИ-трансформация — подписка в месяц по числу сотрудников: от $19 за одного до $2\xa0990 за 250; "
            "больше 250 — по запросу. Первый процесс — бесплатно.") in faq
    assert ("AI transformation is a monthly subscription priced by headcount: from $19 for one employee to $2,990 for 250; over 250 — on "
            "request. The first process is free.") in html
    assert "разово" not in faq and "one-time" not in html and "ИИ-навыков" not in faq and "AI skills per employee" not in html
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
    компьютере и 6 px на телефоне. Ничего не уходит под кружок и письмо: на компьютере у FAQ справа то же место под кружок, что у цен; в
    одну колонку место под ответ меряется до верха кнопки письма; на невысоком телефоне — без подписи «FAQ» и строки под заголовком; в
    мобильной версии 768…1023 в окне ниже 1000 px кружок на ценах и FAQ прячется, как на телефоне. В браузере проверено на 13 размерах
    (SPEC-SITE.md, NFR-SITE117), по-русски и по-английски, каждый ответ раскрыт."""
    html = _html()
    assert "function faqTallest(qa) {" in html and "function pinFaq() {" in html
    assert "m.className = 'qa qa-m'; m.setAttribute('aria-hidden', 'true');" in html
    assert ".qa.qa-m { position: absolute; left: 0; right: 0; top: 0; border: 0; visibility: hidden; pointer-events: none; }" in html
    assert "if (two) return { L: L, H: H, c: Math.max(L, H), r: Math.max(L + A, H) };" in html
    assert "var top = off(qa) - off(f); return { L: L, H: H, c: top + L, r: top + L + A };" in html
    # не влезает — строки вопросов плотнее, но не плотнее 8 / 6 px
    assert "f.style.setProperty('--qp', Math.max(two ? 8 : 6, qp - (b.r - av) / (2 * rows.length)).toFixed(1) + 'px');" in html
    assert "padding: var(--qp, clamp(0.9rem, 2.2cqh, 1.25rem)) 0;" in html
    assert "@container stage (max-width:767px) and (max-height:700px) { #faq .qa summary { padding: var(--qp, 0.72rem) 0; } }" in html
    assert "@container stage (max-width:767px) and (max-height:650px) { #faq .qa summary { padding: var(--qp, 0.6rem) 0; } }" in html
    # ответ растёт вниз: блок не центруется по высоте раскрытого списка
    assert "#faq .frame > .inner.faq-split { min-height: 0; align-items: start; }" in html
    assert "var mt = (two ? Math.max(0, Math.min(Math.round((av - b.c) / 2), Math.floor(av - b.r))) : 0) + 'px';" in html
    assert "faqRO.observe($('#faq .inner')); faqRO.observe($('#faq .frame'));" in html and "window.addEventListener('resize', pinFaq); pinFaq();" in html
    # «не мельчи сильно»: ответ на телефоне — 14 px
    assert "@container stage (max-width:767px) { #faq .qa details p { font-size: 14px; line-height: 1.55; margin-bottom: 0.85rem; } }" in html
    # кружок и письмо: на компьютере справа — место под кружок, как у цен; в одну колонку — до верха кнопки письма
    assert ("@container stage (min-width:1024px) { #pricing .frame > .inner, #faq .frame > .inner { padding-right: calc(var(--bs) * 0.902 + "
            "var(--mwc) + 14px - var(--gut)); }") in html
    assert ("if (!two && mw && mw.offsetWidth) { var mr = rr(mw), qr = rr(qa); if (qr.left + qr.width > mr.left) av = Math.min(av, "
            "fr.clientHeight - (SH() - mr.top) - 8 - parseFloat(cs.paddingTop)); }") in html
    assert ("@container stage (max-width:767px) and (max-height:700px) { #faq .fq-l .lede, #faq .fq-l .kicker { display: none; } "
            "#faq .qa summary { font-size: 14.5px; } }") in html
    assert "root.classList.toggle('bub-pf', ORDER[idx] === 'pricing' || ORDER[idx] === 'faq');" in html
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
    """FR-SITE166. Заголовок «С чего начать внедрять ИИ?», ниже — «35 вопросов о том, готов ли ваш бизнес к ИИ-трансформации» (без
    точки); шкала уровней — без белого кружка: светящиеся отрезки заливаются по времени непрерывно, как лента прогресса внизу."""
    html = _html()
    mat = html[html.index('id="maturity"'):html.index('id="mapping"')]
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
    """Скрипт и стили сцен пути (FR-SITE184…188, FR-SITE193…197)."""
    html = _html()
    js = html[html.index("/* ---------- сцены пути: Маппинг → Плейбук → Внедрение → Поддержка"):html.index("/* ---------- язык ---------- */")]
    css = html[html.index("  /* ===== сцены пути: Маппинг → Плейбук → Внедрение → Поддержка"):html.index("  /* меню (телефон): соцсети")]
    return js, css


def _pbx():
    m = re.search(r"  var PBX = (\[\n.*?\n  \]);\n", _html(), re.S)
    assert m, "данные процессов сцен"
    return _js_value(m.group(1))


def test_playbook_turns_the_interview_into_as_is_and_to_be():
    """FR-SITE167 → FR-SITE186 → ред. 04.12, вечер (FR-SITE194, FR-SITE195). «Маппинг»: фиолетовая волна голоса, рассказ печатается,
    слова-действия выделяются цветом исполнителя — оранжевым человек, серым система — и слетают в узлы «как есть»; карта собрана — и всё
    («не прогоняем это свечение в конце белым — просто собрали, и всё»). «Плейбук»: карта «как есть» перестраивается в «как будет» —
    ровно четыре операции ИИ (фиолетовые) и решение команды (оранжевое); четыре операции ИИ уезжают по углам и становятся навыками с тем
    же именем, навыки стрелками входят в круг ИИ-сотрудника — каждый заполняет свою четверть кольца, в 100 % кольцо ровно фиолетовое
    («ИИ-навыки составляют ИИ-агента»; «у агента в итоге по 4 карточки, значит в TO-BE тоже 4 карточки фиолетовые вместе с другими»)."""
    html = _html()
    sec = html[html.index('<section class="slide sc-s" id="mapping"'):html.index('<section class="slide" id="cases"')]
    js, css = _scenes()
    # владелец 03.12: «"Tell me how your business works" — how белое»
    assert '<span class="l"><span class="pv">Расскажите</span>, как</span><span class="l">работает <span class="go">ваш бизнес</span></span></h2>' in sec
    assert """'s4.h': '<span class="l"><span class="pv">Tell me</span> how</span><span class="l"><span class="go">your business</span> works</span>'""" in html
    # шагов нет ни в блоке, ни в шапке (владелец 04.12: «это разные блоки»); луча «рентгена», выбора из 10 процессов и штрихов по рамкам нет
    for gone in ('pbx-steps', 'pbxsteps', "'pbx.k0'", 'pbx-tr', 'aria-current="step"', 'pbxSteps', 'pbxJump', 'pbxK', 'pbxShow', 'runPbx',
                 'id="pbx"', "$('#pbx')", 'pbx-name', 'pbx-top', 'pbx-ph', 'pbx-grp', 'pbx-br', 'pbx-core', 'pbx-burst', '@keyframes pbxRun',
                 'class="pbx-op', 'pbxLayout', 'pbx-scan', 'mapScan', 'pbxLap', 'id="pbx-pick"', '.sc.pick'):
        assert gone not in html, gone
    assert "<small" not in sec and "'pbx.d" not in html and "classList.add('run')" not in js
    # у сцен нет id: части одинаковые, ищутся внутри сцены на экране (PB, pq/pqa)
    for part in ('<div class="pbx sc" data-sc="map" role="group"', '<p class="pbx-txt"></p>', '<div class="pbx-flow pbx-ops"></div>',
                 '<div class="pbx sc" data-sc="pb" role="group"', '<div class="pbx-flow pbx-tb"></div>', '<div class="pbx-bot"></div>',
                 '<div class="pbx sc dpx" data-sc="dp" role="group"', '<div class="pbx sc spx" data-sc="sp" role="group"'):
        assert part in sec, part
    assert sec.count('<div class="inner split vis-top">') == 4 and sec.count('<div class="pbx-stage" aria-hidden="true">') == 4
    assert "function pq(q) { return PB.querySelector(q); }" in js and "function pqa(q) { return Array.prototype.slice.call(PB.querySelectorAll(q)); }" in js
    assert "box-shadow" not in css and "radial-gradient" not in css and "drop-shadow" not in css, "без свечений и подложек"
    # Маппинг: волна — фиолетовая; слово человека — оранжевым, системы — серым; остальной текст гаснет
    assert ".pbx-wave i { flex: 0 0 3px; height: 100%; border-radius: 2px; background: #8854F3;" in css
    assert ".pbx-txt mark { --mc: #F97316; --mt: #ff9d5c;" in css and ".pbx-txt mark.s { --mc: #8b93a3; --mt: #c6cbd5; }" in css
    assert ".pbx.heard .pbx-txt { color: rgba(255,255,255,0.34); }" in css
    assert """'<mark class="' + m.c + '" data-i="' + m.i + '">'""" in js
    # «просто собрали, и всё»: карта держится, сцена идёт дальше — без луча и бегущих штрихов
    assert "  var SC = {\n    map: { build: pbxBuild, steps: [pbxS0, pbxS1], end: mapEnd },\n" in js
    assert "return end + 3000;" in js
    # узлы, как на холсте Нейрония: серый — система, оранжевый — человек, фиолетовый — ИИ; стрелка — цвета узла, из которого выходит
    assert (".pbx-nd.h { --c: #F97316; --ci: #ff8a33; } .pbx-nd.a { --c: #8854F3; --ci: #b08cff; } "
            ".pbx-nd.s { --c: rgba(255,255,255,0.3); --ci: #a0a8b8; }") in css
    assert "PBXI = { h: 'fa-user', a: 'fa-robot', s: 'fa-cube' }" in js
    assert ".pbx-ed.h { --ec: #F97316; --eb: rgba(249,115,22,0.5); } .pbx-ed.a { --ec: #a071ff; --eb: rgba(136,84,243,0.6); }" in css
    assert "if (i) h += '<i class=\"pbx-ed ' + list[i - 1][1] + '\"" in js, "у стрелки — исполнитель узла, из которого она выходит"
    # одноцветные заливки; фиолетово-оранжевый переход — только у кольца ИИ-сотрудника (и у связи с системой во «Внедрении», в SVG)
    for a, b in re.findall(r"linear-gradient\(([^,()]+(?:\([^()]*\))?)\s*,\s*([^,()]+(?:\([^()]*\))?)\)", css):
        assert a.strip() == b.strip(), ("в стилях сцен — только одноцветные заливки", a, b)
    assert css.count("conic-gradient(") == 1 and "<linearGradient" not in sec
    # AS-IS: стрелка — как только встали оба её узла (владелец 03.12: «стрелки появляются в процессе, пока блоки операций ставятся»)
    assert "return land;" in js and "var at = Math.max(land[j] || 0, land[j + 1] || 0) + 200;" in js
    # TO-BE: подписи «как есть» гаснут по пути, к месту приезжают рамки, в них проявляется узел «как будет»; неизменный — просто переезжает
    assert "$$('i, .nm', r).forEach(function (x) { x.animate([{ opacity: 1 }, { opacity: 0 }]" in js
    assert "tbs[j].classList.add('mg');" in js and ".pbx-nd.mg { transform: none; transition: opacity 0.45s ease; }" in css
    assert "if (g.length === 1 && L.a[g[0]][1] === L.t[j][0] && L.a[g[0]][2] === L.t[j][1] && r0.animate) {" in js
    assert ".pbx-nd.mg.same, .pbx-nd.mg.same > i, .pbx-nd.mg.same .nm { transition: none; }" in css
    # Плейбук: четыре операции ИИ едут в углы и по пути становятся карточками навыков; круг ИИ-сотрудника — в центре
    assert "  var SC = {\n    map: { build: pbxBuild, steps: [pbxS0, pbxS1], end: mapEnd },\n    pb: { build: pbxBuild, steps: [pbxA, pbxS2, pbxS3], end: pbEnd }," in js
    assert "nd.classList.add('fly');" in js and "pbxLater(function () { sks[q].classList.add('now'); sks[q].classList.add('on'); nd.style.opacity = '0'; }, at + 820);" in js
    assert """'<span class="pbx-sk" style="--x:' + fx(p.x) + 'px;--y:' + fx(p.y) + 'px"><i class="fa-solid ' + sk[1] + '"></i><span>' + pbxEsc(sk[0]) + '</span></span>'""" in js
    assert """'<div class="pbx-ag"><i class="fa-solid fa-robot"></i><span class="nm">' + pbxEsc(L.b) + '</span><span class="pc">0%</span></div>'""" in js
    assert ".pbx-ag { --p: 0deg; --v: 0deg; position: absolute; left: 50%; top: 50%; width: var(--tw); height: var(--tw);" in css
    assert "padding: 0.6rem; border-radius: 50%;" in css and ".pbx-sk, .dpx-sy {" in css and "border: 1.5px solid #8854F3;" in css
    # стрелка — от навыка к кольцу, всегда фиолетовая (владелец 03.12: «у робота стрелочки всегда фиолетовые»)
    assert "color: #8854F3; background: currentColor;" in css and "border-left: 6px solid currentColor; }" in css
    # кольцо: от «9 часов» по часовой стрелке, четверть на навык; впереди — оранжевая голова; 100 % — ровно фиолетовое, без шва
    assert ("background: linear-gradient(#0b0b10, #0b0b10) padding-box, conic-gradient(from 270deg, #8854F3 var(--v), #F97316 var(--p), "
            "rgba(136,84,243,0.28) 0) border-box;") in css
    assert ".pbx-ag.ok { background: linear-gradient(#0b0b10, #0b0b10) padding-box, linear-gradient(#8854F3, #8854F3) border-box; }" in css
    assert "var v = Math.max(0, Math.min(1, f)) * 360, p = f >= 1 || !hd ? v : Math.min(360, v + 26);" in js
    assert "ag.classList.toggle('ok', f >= 1);" in js
    assert "pbxPulse(ag); pc.textContent = Math.round((q + 1) / m * 100) + '%'; agTo(ag, q / m, (q + 1) / m, 380);" in js, "навык — четверть кольца"
    assert "pbxLater(function () { ars[q].classList.add('on'); }, at);" in js
    assert "pbxLater(function () { agRing(ag, f1, false); }, dur + 150);" in js, "вкладка в фоне — кольцо всё равно встаёт"
    assert "if (pbxR) cancelAnimationFrame(pbxR); pbxR = 0;" in js and "pbxR = k < 1 ? requestAnimationFrame(tick) : 0;" in js, "кадр гасится с таймерами"
    assert "agRing(ag, 1); ag.classList.add('on'); pc.textContent = '100%';" in js, "итог — собранный ИИ-сотрудник, 100 %"
    for f in (0.1, 0.25, 0.5, 0.99):
        v = max(0, min(1, f)) * 360
        p = min(360, v + 26)
        assert v < p <= v + 26, "голова — впереди, на короткий отрезок"
    # сцены — таблицей; шаги идут сами, потом — следующая функция; при reduced motion — сразу итог; ушли с экрана — таймеры стоят
    for fn in ("function pbxPick()", "function pbxMarked(L)", "function pbxFlow(list)", "function pbxBuild()", "function pbxFly()", "function pbxS0()",
               "function pbxS1()", "function pbxS2()", "function pbxS3()", "function pbxGraph(now)", "function pbxA()", "function agSpots(W, H)",
               "function agRing(ag, f, hd)", "function agTo(ag, f0, f1, dur)", "function mapEnd()", "function pbEnd()", "function scStep(k)",
               "function pbxPlay(i)", "function runScene(id)"):
        assert fn in js, fn
    assert ("function scStep(k) { var S = scOf(); if (k >= S.steps.length) { pbxPlay(pbxI + 1); return; } "
            "pbxLater(function () { scStep(k + 1); }, S.steps[k]()); }") in js, "шаги идут сами, потом — следующая функция"
    assert "if (RM) { PB.classList.remove('swap'); S.build(); S.end(); return; }" in js
    assert "var el = $('#' + id + ' .sc');\n    if (el === PB) return;\n    pbxClear(); if (PB) PB.classList.remove('swap');\n    PB = el; if (PB) pbxPlay(pbxI);" in js
    assert "    runScene(id);\n" in html and "if (PB) pbxPlay(pbxI);" in html, "язык сменился — сцена заново на новом языке"
    # данные: у каждой функции рассказ со словами человека и системы; «как будет» — ровно четыре операции ИИ и решение команды;
    # навыки ИИ-сотрудника — те же четыре операции ИИ, по порядку, со своими значками
    data = _pbx()
    for d in data:
        assert sorted(i for g in d["g"] for i in g) == list(range(len(d["ru"]["a"]))), ("каждая операция «как есть» — в одной группе", d["k"])
        for lang in ("ru", "en"):
            L = d[lang]
            assert L["n"] and L["p"] and L["b"], (d["k"], lang)
            assert len(L["a"]) == len(d["ru"]["a"]) and 4 <= len(L["a"]) <= 6 and len(L["t"]) == len(d["g"]), (d["k"], lang)
            for a in L["a"]:
                assert L["say"].count(a[0]) == 1, ("слово из рассказа", d["k"], lang, a[0])
                assert a[2] in ("h", "s"), ("«как есть» — люди и системы", d["k"], a)
            assert {a[2] for a in L["a"]} == {"h", "s"}, ("в рассказе — и человек (оранжевым), и система (серым)", d["k"], lang)
            ai = [t[0] for t in L["t"] if t[1] == "a"]
            assert len(ai) == 4 and all(t[1] in ("a", "h") for t in L["t"]) and len(L["t"]) > 4, ("четыре операции ИИ и решение команды", d["k"], lang)
            assert [x[0] for x in L["s"]] == ai and all(x[1].startswith("fa-") for x in L["s"]), ("навыки — те же четыре операции ИИ", d["k"], lang)
            assert len({x[1] for x in L["s"]}) == 4, ("у навыков разные значки", d["k"], lang)


def test_scene_tabs_are_shared_by_four_screens():
    """FR-SITE193 (владелец 04.12, вечер): «иконки вместе со словами вверху можно выбрать — красиво, удобно расставь всё»; «сверху
    остаются до суппорта включительно эти функции». Над каждой из четырёх сцен пути — одни и те же вкладки четырёх функций (Офис · HR ·
    Продажи · Поддержка): значок и слово одной строкой; выбранная — белая с чертой; выбор общий для четырёх экранов; стрелки выбирают
    соседнюю; подсказка — функция и процесс; сцены четырёх экранов одной высоты."""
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
    assert [d["k"] for d in data] == ["admin", "hr", "sales", "support"], "четыре функции — до поддержки включительно"
    assert [d["ru"]["n"] for d in data] == ["Офис", "HR", "Продажи", "Поддержка"]
    assert [d["en"]["n"] for d in data] == ["Admin", "HR", "Sales", "Support"]
    assert [d["ic"] for d in data] == ["fa-clipboard-list", "fa-user-plus", "fa-handshake", "fa-headset"]
    # вкладка — значок и слово; подсказка — «функция · процесс»; одни вкладки у всех четырёх сцен
    assert ("""return '<button type="button" role="radio" data-i="' + i + '" aria-label="' + nm + '" title="' + nm + '"><i class="fa-solid ' + """
            """d.ic + '" aria-hidden="true"></i><span>' + pbxEsc(L.n) + '</span></button>';""") in js
    assert "var L = d[state.lang], nm = pbxEsc(L.n + ' · ' + L.p);" in js
    assert "els.forEach(function (el) { el.innerHTML = h; });" in js, "у всех четырёх сцен — одни вкладки"
    assert "b.setAttribute('aria-checked', i === pbxI ? 'true' : 'false'); b.tabIndex = i === pbxI ? 0 : -1;" in js, "выбор общий"
    assert "var dk = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];" in js
    assert "else if ((e.key === ' ' || e.key === 'Enter') && e.target.tagName === 'BUTTON') e.stopPropagation();" in js
    # значок и слово одной строкой; выбранная — белая, под ней черта
    assert "display: inline-flex; align-items: center; gap: 0.5rem; height: 34px;" in css and "white-space: nowrap; cursor: pointer;" in css
    assert '.pbx-pick button[aria-checked="true"] { color: #fff; }' in css and '.pbx-pick button[aria-checked="true"]::after { transform: none; }' in css
    # одна высота у четырёх сцен: вкладки сверху, под ними сцена
    assert ".sc { --H: var(--sh); }" in css and ".pbx-stage { position: relative; height: var(--H); }" in css
    assert ".pbx-pick { height: var(--pk); display: flex; align-items: flex-start; justify-content: center; gap: 0.15rem; }" in css


def test_skills_and_systems_take_the_same_four_corners():
    """FR-SITE195, FR-SITE196 (владелец 04.12, вечер: «ИИ-навыки составляют ИИ-агента, а потом ИИ-агент интегрируется с системами — на
    тех же местах все элементы стоят, чтобы складная история была по блокам»; «в агенте что-то запаздывают»). Места — одна функция
    agSpots: четыре угла сцены по часовой стрелке от левого верхнего. На каждом размере сцены карточки не наезжают ни на круг
    ИИ-сотрудника, ни друг на друга, не выходят за сцену; стрелка видна и входит в кольцо в той четверти, которую заполняет (кольцо —
    conic-gradient от «9 часов»): заполнение идёт туда, куда пришла стрелка."""
    import math
    js, css = _scenes()
    assert js.count("P = agSpots(W, H)") == 2, "навыки и системы — на одних местах"
    assert "var tw = pbxVar('--tw'), kw = pbxVar('--kw'), kh = pbxVar('--kh'), cx = W / 2, cy = H / 2, mx = W / 2 - kw / 2 - 2, my = H / 2 - kh / 2 - 6;" in js
    assert "return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(function (c) {" in js
    assert "var x = cx + c[0] * mx, y = cy + c[1] * my, vx = x - cx, vy = y - cy, ln = Math.sqrt(vx * vx + vy * vy) || 1, ux = vx / ln, uy = vy / ln," in js
    assert "t2 = Math.min(kw / 2 / Math.abs(vx), kh / 2 / Math.abs(vy));" in js
    assert "return { x: x, y: y, ex: x - vx * t2 - ux * 4, ey: y - vy * t2 - uy * 4, rx: cx + ux * (tw / 2 + 4), ry: cy + uy * (tw / 2 + 4) };" in js
    assert "conic-gradient(from 270deg," in css

    def spots(W, H, tw, kw, kh):
        cx, cy, mx, my = W / 2, H / 2, W / 2 - kw / 2 - 2, H / 2 - kh / 2 - 6
        out = []
        for c in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            x, y = cx + c[0] * mx, cy + c[1] * my
            vx, vy = x - cx, y - cy
            ln = math.hypot(vx, vy) or 1
            ux, uy = vx / ln, vy / ln
            t2 = min(kw / 2 / abs(vx), kh / 2 / abs(vy))
            out.append(dict(x=x, y=y, ex=x - vx * t2 - ux * 4, ey=y - vy * t2 - uy * 4, rx=cx + ux * (tw / 2 + 4), ry=cy + uy * (tw / 2 + 4)))
        return out
    # размеры сцены (ширина — колонка, высота — --sh) и карточек — из стилей: компьютер; мобильная версия 768…1023 в окне ниже 900 и
    # ниже 760; телефон; телефон ниже 820; телефон ниже 760 (узкий, 360 − поля)
    assert "--sh: 330px; --nw: 252px; --pk: 52px;\n    --tw: 132px; --kw: 168px; --kh: 36px; }" in css
    assert ".pbx { --rh: 36px; --st: 52px; --sh: 296px; }" in css and ".pbx { --rh: 30px; --st: 42px; --sh: 228px; --pk: 40px; --tw: 108px; --kh: 32px; }" in css
    assert ".pbx { --rh: 32px; --st: 45px; --sh: 252px; --nw: 214px; --pk: 44px; --tw: 104px; --kw: 140px; --kh: 30px; }" in css
    assert ".pbx { --rh: 30px; --st: 42px; --sh: 228px; --nw: 210px; --pk: 40px; }" in css
    assert ".pbx { --rh: 28px; --st: 39px; --sh: 200px; --nw: 204px; --pk: 36px; --tw: 92px; --kh: 28px; }" in css
    for W, H, tw, kw, kh in ((512, 330, 132, 168, 36), (512, 296, 132, 168, 36), (512, 228, 108, 168, 32),
                             (358, 252, 104, 140, 30), (358, 228, 104, 140, 30), (328, 200, 92, 140, 28)):
        P = spots(W, H, tw, kw, kh)
        boxes = [(p["x"] - kw / 2, p["y"] - kh / 2, p["x"] + kw / 2, p["y"] + kh / 2) for p in P]
        for q, (p, b) in enumerate(zip(P, boxes)):
            assert b[0] >= 0 and b[1] >= 0 and b[2] <= W and b[3] <= H, ("карточка — внутри сцены", W, H, q)
            nx, ny = min(max(W / 2, b[0]), b[2]), min(max(H / 2, b[1]), b[3])
            assert math.hypot(nx - W / 2, ny - H / 2) > tw / 2 + 8, ("карточка не наезжает на круг ИИ-сотрудника", W, H, q)
            ln = math.hypot(p["rx"] - p["ex"], p["ry"] - p["ey"])
            assert 20 <= ln <= 200, ("стрелка видна", W, H, q, round(ln, 1))
            # точка входа на кольце — угол по часовой стрелке от «12 часов»; кольцо заполняется от «9 часов» (from 270deg): четверть q
            ang = (math.degrees(math.atan2(p["rx"] - W / 2, -(p["ry"] - H / 2))) - 270) % 360
            assert int(ang // 90) == q, ("стрелка входит в свою четверть кольца", W, H, q, round(ang, 1))
        for i in range(4):
            for j in range(i + 1, 4):
                a, b = boxes[i], boxes[j]
                assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], ("карточки не наезжают друг на друга", W, H, i, j)


def test_deploy_and_support_scenes():
    """FR-SITE187 → FR-SITE196, FR-SITE188 → FR-SITE197 (владелец 04.12, вечер). «Внедрение»: заголовок «Подключите ИИ-сотрудников к
    вашим системам» / «Connect AI Employees to your systems», строка под ним — без платформ («на том блоке вообще не надо писать ни
    Claude, ни Нейроний, ни ChatGPT, ни n8n — это в вопросах будет»); в центре — тот же собранный ИИ-сотрудник, по углам на местах навыков
    — четыре системы процесса, серые; связи от кольца доходят до систем одна за другой, и рамка системы заполняется фиолетово-оранжевым
    («системы серые, а фиолетово-оранжевое появляется, когда интегрируем, — заполняется красиво»). «Поддержка»: «AI Employees», не
    «Agents»; файлы, на которых учится ИИ-сотрудник, — без рамок: значок и подпись под ним; показатели «скорость — качество — стоимость»;
    ваши примеры поднимают показатели, новые случаи опускают — оранжевым («может оранжевое быть — метрики упали»), правки команды
    поднимают снова; версия v1.0 → v1.2."""
    html = _html()
    data = _pbx()
    js, css = _scenes()
    dep = html[html.index('<section class="slide sc-s" id="deploy"'):html.index('<section class="slide sc-s" id="support"')]
    sup = html[html.index('<section class="slide sc-s" id="support"'):html.index('<section class="slide" id="cases"')]
    # «Внедрение»: заголовок и строка — без платформ
    assert ('<h2 class="h2 st" data-i18n="dp.h"><span class="l">Подключите <span class="pv nw">ИИ-сотрудников</span></span><span class="l">к '
            '<span class="go">вашим системам</span></span></h2>') in dep
    assert """'dp.h': '<span class="l">Connect <span class="pv nw">AI Employees</span></span><span class="l">to <span class="go">your systems</span></span>'""" in html
    assert '<p class="lede one st d1" data-i18n="dp.p">По плейбуку — сами или с моими коллегами</p>' in dep
    assert "'dp.p': 'By the playbook — yourself or with my team'" in html
    shown = re.sub(r"<!--.*?-->", " ", dep, flags=re.S)
    texts = re.findall(r"'dp\.[a-z]+': '([^']*)'", html) + re.findall(r"scdp: '([^']*)'", html)
    assert len(texts) >= 5
    for name in ("Claude", "Codex", "ChatGPT", "n8n", "Нейрони", "Neuronium", "Playbook into", "agent ready", "агент готов"):
        assert name not in shown and all(name not in x for x in texts), name
    assert "scdp: 'The AI employee connects to your systems'" in html and "scdp: 'ИИ-сотрудник подключается к вашим системам'" in html
    # системы: у каждой функции — четыре, на местах навыков (agSpots), серые; связь — фиолетовый → оранжевый; рамка заполняется так же
    m = re.search(r"  var DPS = (\{\n.*?\n  \});\n", js, re.S)
    assert m, "системы функций"
    dps = _js_value(m.group(1))
    assert list(dps) == [d["k"] for d in data], "у каждой функции — свои системы"
    for k, items in dps.items():
        assert len(items) == 4 and all(len(y) == 3 and y[0].startswith(("fa-", "fa-brands fa-")) and y[1] and y[2] for y in items), k
    assert ".dpx-sy { border-color: rgba(255,255,255,0.22); color: rgba(255,255,255,0.55); }" in css and ".dpx-sy > i { color: #a0a8b8; }" in css
    assert ".dpx-sy .pbx-rn rect { stroke: url(#dpk); }" in css and ".dpx-sy.ok .pbx-rn rect { animation: pbxFill 0.8s" in css
    assert ".dpx-sy.ok { color: #fff; } .dpx-sy.ok > i { color: #fff; }" in css
    assert "@keyframes pbxFill { from { stroke-dasharray: 0 100; } to { stroke-dasharray: 100 0; } }" in css
    assert ("""'<linearGradient id="dpk" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8854F3"/><stop offset="1" """
            """stop-color="#F97316"/></linearGradient></defs>'""") in js
    assert """'<path d="M' + fx(p.rx) + ' ' + fx(p.ry) + ' L' + fx(p.ex) + ' ' + fx(p.ey) + '" stroke="url(#dpl' + q + ')" pathLength="100"/>'""" in js
    assert """'<stop offset="0" stop-color="#8854F3"/><stop offset="1" stop-color="#F97316"/></linearGradient>'""" in js
    assert "pbxLater(function () { tr[q].classList.add('on'); }, t);" in js and "pbxLater(function () { y.classList.add('ok'); }, t + 520);" in js, \
        "связь дошла — рамка заполняется"
    assert "agRing(pq('.dpx-ag'), 1);" in js, "ИИ-сотрудник уже собран — кольцо фиолетовое"
    assert ".dpx-ln path { fill: none; stroke-width: 1.5; stroke-linecap: round; stroke-dasharray: 100 100; stroke-dashoffset: 100; opacity: 0;" in css
    assert ".dpx-ln path.on { stroke-dashoffset: 0; opacity: 1; }" in css
    assert "    dp: { build: dpBuild, steps: [dpS0, dpS1], end: dpEnd },\n" in js
    for gone in ("var DPF", "DPB", "dpS2", ".dpx-pf", "dpx-tab", "dpxRun", ".dpx.live", "ИИ-плейбук'"):
        assert gone not in html, gone
    for fn in ("function dpBuild()", "function dpS0()", "function dpS1()", "function dpEnd()", "function spVals(i)", "function spBuild()",
               "function spGrow(r, V)", "function spS0()", "function spEnd()", "function pbxPulse(el)", "function faI(c)"):
        assert fn in js, fn
    # «Поддержка»: «AI Employees», не «Agents»
    assert '<h2 class="h2 st" data-i18n="su.h"><span class="l"><span class="pv">ИИ-сотрудники</span> учатся</span><span class="l">на <span class="go">ваших данных</span></span></h2>' in sup
    assert """'su.h': '<span class="l"><span class="pv">AI Employees</span> learn</span><span class="l">from <span class="go">your data</span></span>'""" in html
    assert "Agents learn" not in html and "Агенты учатся" not in html
    m = re.search(r"  var SPX = (\{.*?\});\n", js, re.S)
    assert m, "показатели и файлы «Поддержки»"
    assert _js_value(m.group(1)) == {
        "ru": {"m": ["Скорость", "Качество", "Стоимость"], "d": [["Ваши примеры", "fa-file-lines", "s"], ["Новые случаи", "fa-inbox", "s"], ["Правки команды", "fa-file-pen", "h"]]},
        "en": {"m": ["Speed", "Quality", "Cost"], "d": [["Your examples", "fa-file-lines", "s"], ["New cases", "fa-inbox", "s"], ["Team edits", "fa-file-pen", "h"]]}}
    # файлы — без рамок: значок и подпись под ним; правки команды — оранжевым (люди)
    a = css.index(".spx-f {")
    rule = css[a:css.index("}", a)]
    assert "border" not in rule and "background" not in rule, "файл — без рамки и подложки"
    assert ".spx-f > i { font-size: 22px; line-height: 1; color: #a0a8b8; }" in css and ".spx-f.h > i { color: #ff8a33; }" in css
    assert """'<span class="spx-f ' + c[2] + '" style="left:' + ax + 'px;top:' + fx(fy) + 'px"><i class="fa-solid ' + c[1] + '"></i><b>' + pbxEsc(c[0]) + '</b></span>'""" in js
    # показатели: ваши примеры — вверх, новые случаи — вниз (оранжевым), правки команды — вверх; в итоге — лучше старта
    assert "var s = 1.6 + (i % 3) * 0.2, q = 78 + i * 2, c = 34 + i * 3;" in js
    assert "return [[s, s + 0.7, s + 0.2, s + 1.3], [q, q + 8, q - 2, Math.min(97, q + 14)], [c, c + 12, c + 4, Math.min(80, c + 20)]];" in js

    def sp_vals(i):
        sp, q, c = 1.6 + (i % 3) * 0.2, 78 + i * 2, 34 + i * 3
        return [[sp, sp + 0.7, sp + 0.2, sp + 1.3], [q, q + 8, q - 2, min(97, q + 14)], [c, c + 12, c + 4, min(80, c + 20)]]
    for i in range(len(data)):
        V = sp_vals(i)
        for row in V:
            assert row[1] > row[0] and row[2] < row[1] and row[3] > row[2] and row[3] > row[0], (i, row)
        assert V[0][3] <= 4 and V[1][3] <= 97 and V[2][3] <= 80, (i, V)
    assert "row.classList.toggle('dn', !up);" in js and ".spx-r.dn .bar i { background: #F97316; }" in css and ".spx-r .d.dn { color: #ff8a33; }" in css
    assert ".spx-r .bar i { position: absolute; inset: 0; transform-origin: 0 50%; background: #8854F3;" in css
    # дообучают ваши примеры и правки команды (новые случаи — нет): версия v1.0 → v1.1 → v1.2
    assert "var learn = r !== 1;" in js and "if (learn) { $('.pc', ag).textContent = 'v1.' + (++ver); agTo(ag, 0, 1, 1100); }" in js
    assert '<span class="pc">v1.0</span>' in js and "$('.pc', ag).textContent = 'v1.2';" in js
    # числа: «×2,3», «86%», «−46%»; у стоимости знак прироста — по смыслу (дешевле — «−»)
    assert "function spFmt(k, v) { return k === 0 ? '×' + v.toFixed(1).replace('.', state.lang === 'ru' ? ',' : '.') : (k === 2 ? '−' : '') + Math.round(v) + '%'; }" in js
    assert "return (k === 2 ? (up ? '−' : '+') : (up ? '+' : '−')) + n;" in js
    # без рамок вокруг и свечений; при reduced motion — без переходов и анимаций
    for bad in ("box-shadow", "drop-shadow", "radial-gradient", "blur("):
        assert bad not in css, bad
    assert "@media (prefers-reduced-motion: reduce) {\n    .pbx-say, .pbx-nd, .pbx-ed, .pbx-ag, .pbx-ar, .pbx-sk, .dpx-sy, .dpx-ln path" in css
    # подписи сцен на двух языках (aria): сцена — картинка с понятной подписью
    for k in ("scmap", "scpb", "scdp", "scsp"):
        assert html.count("%s: '" % k) == 2 and 'data-i18n-aria="%s"' % k in html, k
    assert "scsp: 'The AI employee learns from your data: speed, quality and cost improve'" in html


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
    assert '<span class="l"><span class="pv">Расскажите</span>, как</span><span class="l">работает <span class="go">ваш бизнес</span></span>' in html
    assert """'s4.h': '<span class="l"><span class="pv">Tell me</span> how</span><span class="l"><span class="go">your business</span> works</span>'""" in html
    assert '<span class="l">Найдите <span class="go">свою задачу</span></span><span class="l">и как её <span class="pv">решает ИИ</span></span></h2>' in html
    assert """'s7.h': '<span class="l">Find <span class="go">your task</span></span><span class="l">and how <span class="pv">AI solves</span> it</span>'""" in html
    assert 'data-i18n="s10.l1">Масштабируйте <span class="go">бизнес</span></span>' in html
    assert "'s10.l1': 'Scale <span class=\"go\">your business</span>', 's10.l2': 'not <span class=\"pv\">your headcount</span>'" in html
    # ред. 04.12, вечер (FR-SITE196): строки про Claude и Codex на экране «Внедрение» больше нет — «это в вопросах будет»
    assert 'data-i18n="dp.p">По плейбуку — сами или с моими коллегами</p>' in html
    assert "'dp.p': 'By the playbook — yourself or with my team'" in html and "Playbook into Claude" not in html


def test_phone_bubble_steps_aside_on_dense_slides():
    """FR-SITE173. Телефон: на плотных экранах (ИИ-плейбук, автоматизация, кейсы) кружок с видео меньше и вверху справа под шапкой —
    карточки не закрыты; на ценах (во всю высоту) кружок прячется."""
    html = _html()
    assert "html.bub-s #bubble-probe { width: 72px; height: 72px; top: calc(var(--hdr, 66px) + 10px); bottom: auto; }" in html
    assert "html.bub-off .head, html.bub-off .ring, html.bub-off .tip, html.bub-off #bcap { opacity: 0; visibility: hidden;" in html
    # экраны пути (04.12): маппинг, плейбук, внедрение, поддержка — плотные, как диагностика; strategy — экран лендинга ИИ-стратегии
    assert "var dense = /^(maturity|strategy|mapping|playbook|deploy|support)$/.test(ORDER[idx]);" in html
    # на плотном экране телефона сцена встаёт ниже кружка, если хватает места
    assert "if (phone && /^(maturity|strategy|mapping|playbook|deploy|support)$/.test(sp.closest('.slide').id) && SH() >= 700)" in html
    # FAQ (владелец 02.12: «всё должно влезать») — на телефоне без кружка, как цены; кейсы (ленты, 02.12 вечер) — кружок внизу, на
    # невысоком телефоне его нет
    assert "root.classList.toggle('bub-off', ORDER[idx] === 'pricing' || ORDER[idx] === 'faq' || ((dense || ORDER[idx] === 'cases') && SH() < 700));" in html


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
    for gone in ("'nav.asis'", "'nav.tobe'", "'nav.prq'", "'nav.strategy'", "pbxJump", "pbxK"):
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
    # финал по сценарию озвучки (04.12): «начните с бесплатной ИИ-диагностики и бесплатного разбора первого процесса» — одной строкой
    assert '<p class="hero-sub one st d1" data-i18n="s10.p">Бесплатно: ИИ-диагностика и первый процесс</p>' in html
    assert "'s10.p': 'Free: AI assessment and your first process'" in html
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
    assert "function mobLayout() {\n    var phone = CV().m;" in html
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
    хочешь, должно вмещаться». На каждом экране главной заголовок — ровно две строки (`.l`, без переносов внутри), под ним — одна строка
    (`.one`; у кейсов — строка поиска); на английском — так же. Не влезает (телефон, длинный перевод, окно 1024…1179) — кегль ровно по
    колонке (`fitOne`). Невысокое окно мобильной версии: радар диагностики ниже — кнопка не уходит за край (920×700)."""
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
        else:
            assert len(ones) == 1, ("под заголовком — одна строка", sid, ones)
            assert ("'%s': '" % ones[0][0]) in en, (sid, ones[0][0])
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
    assert '<video id="head-video" poster="/andre_ai.jpg" muted autoplay loop playsinline preload="auto"></video>' in head
    assert '<video id="head-video-2" poster="/andre_ai.jpg" muted loop playsinline preload="auto" style="opacity:0"></video>' in head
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
    assert "if (n === 'NotAllowedError' && !el.muted) { el.muted = true; if (el === (pend || vid)) { state.muted = true; micUI(true); } playV(el); return; }" in eng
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

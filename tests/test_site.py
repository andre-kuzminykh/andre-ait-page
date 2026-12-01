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
FR-SITE150…164 (владелец 30.11, озвучка) — главная без «Дорожной карты» и «Обучения», каждый экран ведёт в продукт
            (с вопросом «сначала …?»); размеры как на neuronium.ai; без неона; лента прогресса и конверт «Написать»
            как на neuronium.ai, сообщения — в Telegram и на почту; цены по числу сотрудников (стратегия разово,
            платформа в месяц, внедрение — от ставки начинающего консультанта, по запросу — от 1000); финал «Масштабируйте
            бизнес без роста штата» и путь на чёрном; поиск кейсов по задаче и по сайту; лендинг ИИ-стратегии и «Обо мне»
            собираются из главной; лицо не обрезается на широких экранах.
FR-SITE165 (владелец 01.12: «FAQ везде убрать») — ни экрана «Вопросы», ни пункта FAQ в меню, ни его стилей и скриптов.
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

SLIDES = ["hero", "maturity", "strategy", "neuronium", "implementation",
          "cases", "pricing", "start", "path"]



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
    css = re.search(r"@container stage \(max-width:767px\) \{\n    \.split > :first-child, \.pr-h > div:first-child \{ text-align: center; \}(.*?)\n  \}", html, re.S)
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
    return html[html.index('<section class="slide" id="pricing"'):html.index('<section class="slide scene" id="start"')]


def _calc_js():
    html = _html()
    return html[html.index("/* Цены (владелец 30.11"):html.index("var DIMS = {")] + \
        html[html.index("/* ---------- калькулятор (30.11) ---------- */"):html.index("/* ---------- заявки и рассылка")]


def test_slides_in_order():
    """FR-SITE150. «Как проходит ИИ-трансформация» и «Обучение» убраны, начинаем с индекса зрелости; обучение стало внедрением;
    в конце — «Масштабируйте бизнес без роста штата» и путь на чёрном."""
    ids = re.findall(r'<section class="slide[^"]*" id="([a-z]+)"', _html())
    assert ids == SLIDES, ids


def test_canvas_matches_neuronium_sizes():
    """FR-SITE151. «Как на лендинге Нейрония по размеру кнопок»: до 1440 px окна — один к одному, шире — плавно и умеренно
    (1920 → 1,15; 2560 → 1,35), не в полтора раза; меню в рамке 40 px, пункты 14 px, кнопка шапки 40 px."""
    html = _html()
    assert "var s = Math.min(1.35, Math.max(1, 1 + (w - 1440) / 3200));" in html
    assert "W = Math.round(Math.max(1180, w / s)); k = w / W; H = Math.round(h / k);" in html
    assert "m = w / h < 0.9 || (w / h <= 1 && w < 900)" in html, "небольшое почти квадратное окно — одна колонка"
    assert "transform: translate(-50%, -50%); height: 40px;" in html and ".nav a { font-size: 14px;" in html
    assert ".cta { height: clamp(2.2rem, 9cqw, 40px);" in html
    for w, k in ((1440, 1), (1920, 1.15), (2560, 1.35), (3440, 1.35), (1280, 1)):
        s = min(1.35, max(1, 1 + (w - 1440) / 3200))
        assert abs(s - k) < 0.001, (w, s)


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
    for sid, ask in (("strategy", "strategy"), ("neuronium", "platform"), ("implementation", "implementation")):
        sec = html[html.index('<section class="slide" id="%s"' % sid):]
        sec = sec[:sec.index('</section>')]
        assert 'data-ask="%s"' % ask in sec, sid
    for k in ("strategy", "platform", "implementation"):
        assert "%s: ['" % k in html, "вопрос перед этапом: " + k
    assert "f.setAttribute('href', fh);" in html and "k === 'strategy' ? diagUrl() : entryUrl('strategy', curN())" in html


def test_seat_price_formula():
    """FR-SITE157. Стратегия для одного — $20, дальше цена приближается к $10 за сотрудника; суммы целые и круглые;
    платформа — та же кривая в месяц плюс стратегия разово; консультант — от $857 в месяц (12 ч начинающего ÷ 0,70);
    по запросу — только от 1000."""
    import math
    js = _calc_js()
    assert "var MAXN = 1000, CONSULT_H = 12, JUNIOR_RATE = 50, PARTNER_SHARE = 0.7;" in js
    assert "function nice(x) { return x < 100 ? Math.round(x) : x < 1000 ? Math.round(x / 5) * 5 : Math.round(x / 10) * 10; }" in js
    assert "function seatPrice(n) { return nice(n * (20 - 10 / 3 * Math.log(n) / Math.LN10)); }" in js

    def nice(x):
        return math.floor(x + 0.5) if x < 100 else math.floor(x / 5 + 0.5) * 5 if x < 1000 else math.floor(x / 10 + 0.5) * 10

    def seat(n):
        return nice(n * (20 - 10 / 3 * math.log10(n)))
    assert [seat(n) for n in (1, 2, 5, 10, 50, 100, 250, 500, 999)] == [20, 38, 88, 165, 715, 1330, 3000, 5500, 9990]
    prev = 0
    for n in range(1, 1000):
        assert seat(n) >= prev, n
        prev = seat(n)
    assert round(12 * 50 / 0.7) == 857
    assert "if (n >= MAXN) return null;" in js
    assert "return { now: P + CONSULT, per: 'mo', s: S, p: P, from: true };" in js


def test_pricing_controls_and_cards():
    """FR-SITE158. Сотрудников — ползунком или цифрами; без «Месяц | Год» и групп 1–10/11–100/101–249; у пакетов — значки;
    стратегия «разово», платформа и внедрение — «/мес» и «+ стратегия разово»; под каждой — «Первый процесс — бесплатно»."""
    sec = _pricing()
    assert 'id="emp-n" type="range" min="0" max="1000"' in sec and 'id="emp-in" type="text" inputmode="numeric"' in sec
    assert 'id="period"' not in sec and 'id="bands"' not in sec and "−17%" not in _html()
    assert re.findall(r'<article class="tier( hot)?" data-pkg="(\w+)"', sec) == [("", "strategy"), ("", "platform"), (" hot", "transformation")]
    for ic in ("fa-chess-knight", "fa-brain", "fa-handshake"):
        assert '<span class="t-ic"><i class="fa-solid %s"></i></span>' % ic in sec, ic
    assert '<p class="t-name" data-i18n="p3">ИИ-внедрение</p>' in sec and "ИИ-трансформация</p>" not in sec
    assert sec.count('data-i18n="s8.first">Первый процесс — бесплатно</p>') == 3
    js = _calc_js()
    assert "addS: function (m) { return '+ ' + m + ' разово — ИИ-стратегия'; }" in js
    assert "consult: function (c, p) { return 'консультант от ' + c + ' + платформа ' + p; }" in js
    assert "empIn.addEventListener('input'" in js and "state.emp = Math.min(v, MAXN)" in js


def test_thousand_plus_is_on_request_and_opens_the_lead_form():
    """FR-SITE158. С 1000 сотрудников — «По запросу» и «Связаться»: прежняя заявка; до 1000 — ссылка в продукт с пакетом,
    числом, языком и промокодом партнёра (FR-SITE140/141)."""
    js = _calc_js()
    assert "if (curN() < MAXN) { remember(state.pkg); return; }" in js
    assert "e.preventDefault(); openLead(leadSource(state.pkg), 'quote');" in js
    assert "return PRODUCT + '?pkg=' + pkg + '&emp=' + Math.min(n, MAXN) + '&period=' + state.period + '&lang=' + state.lang + REF;" in js
    html = _html()
    assert html.index("var REF = (function () {") < html.index("go(start, true);"), "промокод читается до перезаписи адреса"


def test_price_fit_has_no_transitions_to_wait_for():
    """FR-SITE149 (ред. 30.11): подгонка цены меряет в том же кадре — у ужимаемого переходов нет."""
    html = _html()
    assert "#pkgs .t-pr, #pkgs .t-pr *, #pkgs .t-c, #pkgs .t-c *, #pricing .frame > .inner { transition: none !important; }" in html
    js = _calc_js()
    assert "$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });" in js
    assert "inn.style.zoom = ''; fitPrices();" in js
    assert "document.fonts.ready.then(function () { placeLang(); mobLayout(); buildPath(); fitPricing(); });" in html


def test_no_faq_anywhere():
    """FR-SITE165 (заменяет FR-SITE159). Владелец 01.12: «FAQ везде убрать» — ни экрана «Вопросы», ни пункта в меню, ни
    стилей, переводов и скриптов вкладок; на страницах, собранных из главной, — тоже."""
    for rel in ("index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
            s = f.read()
        assert not re.search(r"faq|FAQ|'fq\.|'fa\.|\.qa\b|class=\"tabs", s), rel
    html = _html()
    nav = html[html.index("<!-- page:nav:start -->"):html.index("<!-- page:nav:end -->")]
    assert re.findall(r'data-go="(\w+)"', nav) == ["maturity", "strategy", "neuronium", "implementation", "cases", "pricing"], nav
    assert "$100 — до 10 сотрудников" not in html and "За год — как за 10 месяцев" not in html
    assert "$100 — до 10 сотрудников" not in html and "За год — как за 10 месяцев" not in html


def test_final_slide_and_path_block():
    """FR-SITE160. Финал — «Масштабируйте бизнес без роста штата»; последний блок — на чёрном весь путь как меню (диагностика,
    стратегия, платформа, внедрение), без соцсетей и Антрополита; выбор запоминается; лицо сворачивается в линию пути."""
    html = _html()
    start = html[html.index('id="start"'):html.index('id="path"')]
    assert "Масштабируйте</span> бизнес" in start and "без роста <span class=\"pv\">штата</span>" in start
    path = html[html.index('<section class="slide" id="path"'):html.index('<!-- page:deck:end -->')]
    assert 'data-head="none"' in path and "#path { background: #000; }" in html
    assert re.findall(r'data-step="(\w+)"', path) == ["diag", "strategy", "platform", "transformation"]
    assert "social" not in path and "antropolis" not in path.lower() and "Антрополит" not in html
    assert 'href="/privacy/ru/"' in path and 'href="/terms/ru/"' in path
    assert "sset('ait_path', JSON.stringify({ step: step, n: curN(), t: Date.now() }));" in html
    assert "pl = pathLine()" in html and "runPath(true)" in html


def test_cases_search_by_task_or_website():
    """FR-SITE161. «В кейсах нужен поиск — вбить свой кейс и найти, как его решить; можно вбить свой сайт — подкинуть кейсы»:
    строка поиска открывает кейсы во весь экран; база — сценарии Нейрония (assets/cases/<язык>.json); адрес сайта читает
    ретранслятор (без него — слова адреса и выбор сферы)."""
    html = _html()
    assert '<form class="cs-q" id="cs-q" role="search"' in html and '<div class="cx" id="cx" hidden' in html
    assert "fetch('/assets/cases/' + L + '.json')" in html
    assert "var URLRE = " in html and "RELAY.replace(/\\/$/, '') + '/site?url='" in html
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
    assert "#hero-probe { width: min(60cqw, 95cqh); height: 100cqh; }" in html
    assert ".head { width: min(64cqw, 100cqh); height: 100cqh; }" in html
    assert "root.style.setProperty('--hx', (G.hw * 0.42).toFixed(1) + 'px');" in html
    assert ".speaker { left: var(--hx, 25cqw);" in html


def test_compound_words_use_a_glyph_the_font_has():
    """FR-SITE100: дефис в заголовках — обычный; от переноса слово держит класс .nw."""
    html = _read("index.html")
    assert "&#8209;" not in html and "‑" not in html
    assert ".nw { white-space: nowrap; }" in html
    for word in ("ИИ-экономику", "ИИ-операционная", "ИИ-трансформации"):
        assert re.search(r'class="[^"]*\bnw\b[^"]*">' + word, html), word


def test_about_link_follows_the_language():
    html = _html()
    about = _tag(html, 'data-href-en="https://andre.technology/about/"')
    assert about and _attr(about, "data-href-ru") == "https://andre.technology/about/ru/"
    assert "$$('[data-href-ru]')" in html, "ссылки переставляются вместе с языком"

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

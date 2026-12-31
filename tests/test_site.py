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
            &lang=…, промокод и партнёр из ссылки партнёра идут дальше.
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
            кнопки; FAQ на телефоне — с воздухом, кнопка внизу, в ряду кружка.
FR-SITE328…335 (владелец 23.12) — сайт продаёт ИИ-трансформацию: один платёж по размеру компании (четыре ступени), месячная
            подписка — только в Нейронии; «Начать ИИ-трансформацию» — с бесплатного первого процесса; FAQ, условия, ролик цен — про то же.
FR-SITE150…164 (владелец 30.11, озвучка) — главная без «Дорожной карты» и «Обучения», каждый экран ведёт в продукт
            (с вопросом «сначала …?»); размеры как на neuronium.ai; без неона; лента прогресса и конверт «Написать»
            как на neuronium.ai, сообщения — в Telegram и на почту; цены по числу сотрудников (стратегия разово,
            платформа в месяц, внедрение — от ставки начинающего консультанта, по запросу — от 1000); FAQ — темы слева,
            вопросы справа; финал «Масштабируйте бизнес без роста штата» и путь на чёрном; поиск кейсов по задаче и по
            сайту; лендинг ИИ-стратегии и «Обо мне» собираются из главной; лицо не обрезается на широких экранах.
"""
import base64
import gzip
import html as html_lib
import json
import os
import re
import shutil
import subprocess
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

SLIDES = ["hero", "maturity", "mapping", "playbook", "deploy", "private",
          "cases", "pricing", "faq", "start"]



def test_no_dead_links():
    """Владелец: «ты всё заполни» — на проде ни одной ссылки в никуда."""
    html = _html()
    assert 'href="#"' not in html, "осталась ссылка-заглушка href=\"#\""
    assert not re.search(r"<a\s[^>]*\bdata-todo\b", html), "осталась ссылка с пометкой data-todo"
    assert "заглушк" not in html.lower(), "в разметке остались пометки про заглушки"


def test_diagnostic_buttons_lead_to_maturity_in_the_visitor_language():
    """Кнопка «Бесплатная ИИ-диагностика» (меню) ведёт в диагностику на языке посетителя (FR-SITE85/86). Ред. 13.12 (FR-SITE306): кнопки
    «Начать ИИ-трансформацию» и шапки ведут во вход стратегии — в диагностику ведёт только кнопка, которая так и называется."""
    html = _html()
    tags = [m.group(0) for m in re.finditer(r"<a\s[^>]*maturity\.andre\.technology[^>]*>", html)]
    # ред. 26.12 (FR-SITE338): экран ИИ-теста ведёт в диагностику через своё окно — кнопка «Пройти диагностику»
    assert len(tags) == 3 and [_attr(t, "id") for t in tags].count("ask-first") == 1, "в диагностику — меню, вопрос лендинга и окно экрана ИИ-теста"
    mat = html[html.index('<section class="slide" id="maturity"'):html.index('<section class="slide sc-s" id="mapping"')]
    assert "maturity.andre.technology" not in mat
    win = html[html.index('<article class="lm-p" data-lm="maturity"'):html.index('<article class="lm-p" data-lm="mapping"')]
    assert win.count("maturity.andre.technology/?lang=ru\" data-href-en=") == 1 and '<span data-i18n="lm.m.go">Пройти диагностику</span>' in win
    for t in tags:
        assert _attr(t, "data-href-en") == "https://maturity.andre.technology/", t
        assert _attr(t, "data-href-ru") == "https://maturity.andre.technology/?lang=ru", t
    m = html[html.index('<a class="btn" href="https://maturity.andre.technology/?lang=ru"'):]
    assert m[:m.index('</a>')].count('data-i18n="hero.cta">Бесплатная <span class="pv">ИИ-диагностика</span>') == 1


def test_start_buttons_lead_into_the_strategy():
    """FR-SITE306 (владелец 13.12, на «одна кнопка ведёт в два разных места»: «в стратегию пока веди а не плейбук») → FR-SITE330. «Начать
    ИИ-трансформацию» у каждого экрана и кнопка шапки «ИИ-трансформация» ведут во вход стратегии: без pkg продукт отправил бы гостя в
    тест зрелости. pkg=interview — с бесплатного первого процесса, как обещает сайт: с pkg=strategy продукт сразу после входа открывает
    оплату, а человек цен ещё не видел. Промокод партнёра (FR-SITE141) и язык подставляет renderCalc; в разметке — русский адрес."""
    html = _html()
    entry = 'href="https://strategy.andre.technology/?pkg=interview&amp;lang=ru" data-entry="interview"'
    tags = [m.group(0) for m in re.finditer(r'<a\s[^>]*data-entry="[a-z]+"[^>]*>', html)]
    # ред. 26.12 (FR-SITE338): шапка, первый экран, FAQ (два места кнопки), финал — и окна первого экрана, «Систематизации», «Плейбука»
    # и, с 31.12 (FR-SITE372), «Внедрения»
    assert len(tags) == 9 and all(entry in t for t in tags), tags
    hdr = html[html.index('<header class="hdr">'):html.index('</header>')]
    assert 'class="btn cta" ' + entry in hdr
    # ред. 31.12 (FR-SITE370): в разметке цен — «Начать бесплатно»; «Начать ИИ-трансформацию» на ней появляется вместе с размером компании
    acts = [m.group(0) for m in re.finditer(r'<a\s[^>]*>(?=<span data-i18n="s10.cta">)', html)]
    assert html.count('data-i18n="s10.cta"') == len(acts) == 6 and all(entry in a for a in acts)
    assert ("$$('[data-entry], [data-ask=\"strategy\"], [data-ask=\"map\"], #pth [data-step=\"strategy\"]').forEach(function (a) "
            "{ a.setAttribute('href', entryUrl('interview')); });") in html
    assert not any("data-href-ru" in t for t in tags), "язык подставляет entryUrl, а не data-href-*"
    # платный вход — только у кнопки цен и только когда выбран размер (renderCalc): без скрипта и до выбора она ведёт к бесплатному
    # первому процессу (FR-SITE370); размер — верхняя граница ступени, периода в адресе нет (платёж разовый)
    seen = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S)
    assert "?pkg=strategy" not in seen and 'id="pb-go" href="https://strategy.andre.technology/?pkg=interview&amp;lang=ru" data-pick="strategy">' in seen
    assert "go.setAttribute('href', !n ? entryUrl('interview') : S ? entryUrl('strategy', n) : 'mailto:" in seen
    assert "period" not in seen, "ни в адресах, ни в состоянии"
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):   # лендинг ИИ-стратегии — туда же (язык — тоже renderCalc)
        asks = [m.group(0) for m in re.finditer(r'<a\s[^>]*data-ask="(?:strategy|map)"[^>]*>', _read(rel))]
        assert len(asks) == 4 and all('?pkg=interview&amp;lang=ru"' in a for a in asks), (rel, asks)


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
    assert os.path.exists(os.path.join(_ROOT, "assets/og/home-en.jpg"))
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
    """FR-SITE142: заявка 250+ — прежняя: те же поля, промокода в ней нет; канал — ретранслятор, как у всех форм (FR-SITE283)."""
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
    # диагностика (FR-SITE264; владелец 06.12: «пофиг на кружок — сделай нормально») — по середине между шапкой и низом экрана
    assert "b0 = bot(), bt0 = sl && sl.id === 'maturity' ? null : bubTop(sl), sh0 = bt0 != null ? Math.floor(Math.max(0, bt0 - b0) / 2) : Math.floor((lim0 - b0) / 2);" in html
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


def test_legal_security_section():
    """FR-SITE318: для службы безопасности — раздел «Данные компании и безопасность» в политике (#security, на него ведут FAQ и
    условия) и подписка, оплата и файлы в условиях; только факты продукта, без заявлений о 152-ФЗ, GDPR и SOC 2."""
    want = {
        "ru": ("Данные компании и безопасность", ("на серверах Google Cloud в Бельгии (ЕС)", "OpenAI и Anthropic", "Мы не обучаем модели на ваших данных",
               "Закрытый контур.", "180 дней", "NDA и договор об обработке данных (DPA) подписываем по запросу", "данные карты видит только Stripe"),
               ("<h2>Оплата</h2>", "Автопродление можно отключить в любой момент", "репозиторий в вашем GitHub", 'href="/privacy/ru/#security"')),
        "en": ("Company data and security", ("Google Cloud servers in Belgium (EU)", "OpenAI and Anthropic", "We do not train models on your data",
               "Private deployment.", "180 days", "We sign an NDA and a data processing agreement (DPA) on request", "card details are seen by Stripe only"),
               ("<h2>Payment</h2>", "You can turn off auto-renewal at any time", "repository in your own GitHub", 'href="/privacy/#security"')),
    }
    for lang, (h, priv, terms) in want.items():
        pp = _read("privacy/%sindex.html" % ("ru/" if lang == "ru" else ""))
        tt = _read("terms/%sindex.html" % ("ru/" if lang == "ru" else ""))
        assert '<h2 id="security">%s</h2>' % h in pp, lang
        sec = pp[pp.index('<h2 id="security">'):]
        sec = sec[:sec.index("<h2>")]
        for w in priv:
            assert w in sec, (lang, w)
        for w in terms:
            assert w in tt, (lang, w)
        # политика обновлена 15.12 (значки со своего домена, FR-SITE326), условия — 29.12 (месяц — по объёму работы, FR-SITE343)
        assert "15" in pp[pp.index('class="upd"'):][:80] and "29" in tt[tt.index('class="upd"'):][:80], lang
        for p in (pp, tt):
            # GDPR — применимый закон (компания на Кипре, FR-SITE319), а не сертификат: «соответствует», SOC 2, ISO и 152-ФЗ не заявляем
            assert not re.search(r"152-ФЗ|SOC ?2|ISO 27001|сертифиц|certified|compliant|ИИ-стратеги|AI strategy", p), lang


def test_legal_company_in_cyprus():
    """FR-SITE319 (владелец 14.12: «кипр у нас»): Andre AI Technologies LTD зарегистрирована на Кипре (ЕС) — в политике это сказано
    вместе с GDPR как применимым законом и кипрским надзорным органом, в условиях — право Республики Кипр, в разметке главной —
    страна организации. Адреса нет: его владелец не давал."""
    pr, pe = _read("privacy/ru/index.html"), _read("privacy/index.html")
    tr, te = _read("terms/ru/index.html"), _read("terms/index.html")
    assert "компания, зарегистрированная на Кипре (ЕС)" in pr and "по Общему регламенту ЕС о защите данных (GDPR)" in pr
    assert "a company registered in Cyprus (EU)" in pe and "under the EU General Data Protection Regulation (GDPR)" in pe
    assert "Уполномоченный по защите персональных данных (Commissioner for Personal Data Protection)" in pr
    assert "in Cyprus, the Commissioner for Personal Data Protection" in pe
    assert "стандартными договорными условиями ЕС" in pr and "EU standard contractual clauses" in pe
    assert "применяется право Республики Кипр" in tr and "governed by the law of the Republic of Cyprus" in te
    assert '"address": { "@type": "PostalAddress", "addressCountry": "CY" }' in _html()


def test_site_analysis_is_kept_but_not_deployed():
    """FR-SITE325 (владелец 15.12: «подпиши эту ветку как анализ сайта и следующему агенту задание дай»): анализ сайта и задание
    следующему агенту лежат в analysis/, а выкладка их на сайт не отдаёт — иначе внутренние заметки стали бы страницами."""
    for f in ("README.md", "TASK.md", "diagnostic.md"):
        assert os.path.isfile(os.path.join(_ROOT, "analysis", f)), "нет analysis/%s" % f
    wf = open(os.path.join(_ROOT, ".github/workflows/deploy-pages-manual.yml"), encoding="utf-8").read()
    assert "--exclude=./analysis " in wf, "деплой выкладывает analysis/ на сайт"
    # ред. 24.12: передача работы следующему агенту — одна, HANDOFF-SITE.md в корне; страницей сайта она тоже не становится
    assert "--exclude='./HANDOFF*.md' " in wf, "деплой выкладывает передачу работы на сайт"
    assert "HANDOFF-SITE.md" in open(os.path.join(_ROOT, "analysis", "TASK.md"), encoding="utf-8").read()


def test_terms_one_payment_and_neuronium_subscription():
    """FR-SITE333 (владелец 23.12: «мы именно ИИ-трансформацию продаём… и месячная подписка уже на Нейроний будет только»). Условия — одни
    на оба сайта (Нейроний ссылается на эту же страницу): ИИ-трансформация — один платёж без автопродления, Нейроний — отдельная
    ежемесячная подписка, её можно отключить; файлы — клиента и без подписки. Подписки «на ИИ-сотрудников» в условиях нет; цифр цен —
    тоже: они в ценах сайта и на странице оплаты. Ред. 29.12 (FR-SITE343): цена подписки зависит от объёма работы ИИ-сотрудников."""
    want = {
        "ru": ("terms/ru/index.html", ("Сайт рассказывает о наших услугах — ИИ-трансформации бизнеса:", "а также о Нейронии, закрытом контуре и консалтинге",
               "<b>ИИ-трансформация</b> — один платёж, цена зависит от числа сотрудников компании. Автопродления нет.",
               "<b>Нейроний</b> (neuronium.ai), где работают ваши ИИ-сотрудники, — отдельная ежемесячная подписка, её цена зависит от объёма их работы.",
               "подписка работает до конца оплаченного месяца, дальше списаний нет", "есть у вас подписка на Нейроний или нет", "29 декабря 2026"),
               ("Подписка на ИИ-сотрудников", "Подписка и оплата", "после окончания подписки", "адрес, на который оформлена подписка")),
        "en": ("terms/index.html", ("The site describes our services: AI transformation of your business —", "as well as Neuronium, private deployment and consulting",
               "<b>AI transformation</b> is a one-time payment; its price depends on your company’s headcount. Nothing renews.",
               "<b>Neuronium</b> (neuronium.ai), where your AI employees work, is a separate monthly subscription; its price depends on how much they work.",
               "the subscription runs to the end of the paid month, and no further charges are made", "with or without a Neuronium subscription", "December 29, 2026"),
               ("The AI employees subscription", "Subscription and payment", "after the subscription ends")),
    }
    for lang, (path, has, gone) in want.items():
        t = _read(path)
        for w in has:
            assert w in t, (lang, w)
        for w in gone:
            assert w not in t, (lang, w)
        assert not re.search(r"\$\s?\d", t), (lang, "цифр цен в условиях нет")


def test_legal_refund_section():
    """FR-SITE323 (владелец 14.12: «Возврат денег надо, как и везде, сделать… за потраченные токены только взять, а остальное
    вернуть»): в условиях — раздел «Возврат денег» (#refund) сразу после «Оплаты»: 14 дней, удерживаются только
    израсходованные токены по ценам поставщиков, на ту же карту без комиссий, права потребителя не ограничиваются; на раздел ведёт
    ответ FAQ про цену. FR-SITE322: бесплатные диагностика и первый процесс — «пока мы их предлагаем». Ред. 23.12 (FR-SITE333):
    возврат — и за разовый платёж за ИИ-трансформацию, и за подписку на Нейроний."""
    want = {
        "ru": ("terms/ru/index.html", "Оплата", "Возврат денег", "/terms/ru/#refund",
               ("Если ИИ-трансформация или Нейроний не подошли, напишите нам в течение 14\u00a0дней после первой оплаты", "Удержим только стоимость ИИ-моделей, которые ваша компания уже израсходовала (токены), по ценам их поставщиков",
                "Так можно один раз для компании.", "на ту же карту в течение 14\u00a0дней, без комиссий", "Разовый платёж и уже оплаченные месяцы не возвращаются",
                "вернём соразмерную часть платы — и после 14\u00a0дней", "<b>Закрытый контур.</b> По его договору",
                "права отказаться от договора, заключённого дистанционно, в течение 14\u00a0дней", 'href="mailto:admin@andre.technology"'),
               "Бесплатные ИИ-диагностика и первый процесс доступны, пока мы их предлагаем"),
        "en": ("terms/index.html", "Payment", "Refunds", "/terms/#refund",
               ("If AI transformation or Neuronium isn’t right for you, write to us within 14\u00a0days of your first payment", "We keep only the cost of the AI models your company has already used (tokens), at their providers’ prices",
                "This is available once per company.", "to the same card within 14\u00a0days, with no fees", "The one-time payment and months already paid are not refunded",
                "we refund a proportionate part of the fee — after 14\u00a0days too", "<b>Private deployment.</b> Governed by its agreement",
                "the right to withdraw from a distance contract within 14\u00a0days", 'href="mailto:admin@andre.technology"'),
               "The free AI diagnostic and first process are offered as long as we offer them"),
    }
    html = _html()
    for lang, (path, prev, h, href, items, free) in want.items():
        t = _read(path)
        assert '<h2 id="refund">%s</h2>' % h in t, lang
        assert t.index("<h2>%s</h2>" % prev) < t.index('<h2 id="refund">') < t.index("<h2>", t.index('<h2 id="refund">')), lang
        sec = t[t.index('<h2 id="refund">'):]
        sec = sec[:sec.index("<h2>")]
        for w in items:
            assert w in sec, (lang, w)
        assert free in t, lang
        assert ('href="%s"' % href if lang == "ru" else 'href=\\"%s\\"' % href) in html, (lang, href)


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


def _no_win(html):
    """Главная без окон «Узнать больше» (FR-SITE338): в них — свои слова (расчёт месяца, письмо со «скидкой»), их проверяет test_more."""
    for k, a, b in (("more-css", "/*", "*/"), ("more", "<!--", "-->"), ("more-en", "/*", "*/"), ("more-js", "/*", "*/")):
        i, j = (html.index("%s page:%s:%s %s" % (a, k, w, b)) for w in ("start", "end"))
        html = html[:i] + html[j:]
    return html


def _calc_js():
    html = _html()
    return html[html.index("  /* Цены (FR-SITE347;"):html.index("var DIMS = {")] + \
        html[html.index("/* ---------- калькулятор (30.11) ---------- */"):html.index("/* ---------- заявки и сообщения")]


def test_slides_in_order():
    """FR-SITE184 (заменяет порядок FR-SITE150). Владелец 04.12 прислал сценарий озвучки из 10 частей: «Знакомство · Диагностика ·
    Систематизация (Маппинг) · Автоматизация (Плейбук) · Внедрение · Сопровождение (Поддержка) · Результаты (Кейсы) · Стоимость ·
    Консультация (Вопросы) · Финал» — «убери то, что мы делали, это разные блоки»: экранов десять, у каждой части — свой. Путь после
    диагностики — четыре экрана со своими сценами (`.sc-s`), с кружком; блока «Путь» нет (FR-SITE172). Ред. 04.12, ночь (FR-SITE205):
    в левой колонке — надзаголовок, заголовок и кнопка; на телефоне — заголовок, рисунок и под ним кнопка (.cta-v). Ред. 05.12
    (FR-SITE216; владелец 04.12, ночь: «давай вообще уберем вот это вот то, что сверху, там карта процессов, рентген вашего бизнеса»):
    подзаголовков и строк над рисунком (.vis-t) у экранов пути нет. Ред. 29.12 (FR-SITE348; владелец: «"Support after launch…" — вот это
    убираем, тк у нас единоразово, а не на постоянке», «вместо этого давай сделаем в закрытом контуре это все»): шестой экран —
    «Закрытый контур» (#private)."""
    html = _html()
    ids = re.findall(r'<section class="slide[^"]*" id="([a-z]+)"', html)
    assert ids == SLIDES, ids
    for sid, sc, k in (("mapping", "map", "mp"), ("playbook", "pb", "pl"), ("deploy", "dp", "dp"), ("private", "pc", "pc")):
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
    # «Поддержки» нет нигде: ни экрана, ни рисунка, ни слов; старые ссылки ведут на экран, который встал на её место
    seen = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S)
    for gone in ('id="support"', 'data-sc="sp"', "spGeo", "spx-", "'su.h'", "nav.support", "Поддержка после", "Support after"):
        assert gone not in seen, gone
    assert "old = { strategy: 'mapping', support: 'private' }; if (ORDER.indexOf(h) < 0 && old[h]) h = old[h];" in html


def test_canvas_matches_neuronium_sizes():
    """FR-SITE151. «Как на лендинге Нейрония по размеру кнопок»: до 1440 px окна — один к одному, шире — плавно и умеренно
    (1920 → 1,15; 2560 → 1,35), не в полтора раза; меню в рамке 40 px, пункты 14 px, кнопка шапки 40 px."""
    html = _html()
    # владелец 02.12 (ночь, скрин окна ~950): «так мелко ничего не должно быть, минимально мелко — как скрин 1» — компьютер больше
    # не уменьшается: окно 1024…1440 — масштаб 1, шире — плавно растёт; уже 1024 — мобильная версия в натуральную величину (FR-SITE176 ред. 4)
    assert "k = Math.min(1.35, Math.max(1, 1 + (w - 1440) / 3200)); W = Math.round(w / k); H = Math.round(h / k);" in html
    assert "if (H < 640) { H = 640; k = h / 640; W = Math.round(w / k); }" in html, "уменьшается только невысокое окно"
    assert "if (W < 1024) { W = 1024; k = w / W; H = Math.round(h / k); }" in html, "телефон лёжа — компьютерный холст не уже 1024"
    # владелец 29.12 (снимок окна 980×669, лицо по нос: «проверь чтобы такого не было») — окно 922…1023, вытянутое вширь, тоже
    # компьютерная версия: она ужимается там не больше чем на 10 % (FR-SITE176 ред. 5, FR-SITE345)
    assert "m = h >= 500 && (w < 922 || w / h < (w < 1024 ? 1.2 : 0.9))" in html, "окно уже 922, почти квадратное или портретное — мобильная версия"
    assert "k < 0.8" not in html and "Math.max(1440, w / s)" not in html
    assert "transform: translate(-50%, -50%); height: 40px;" in html and ".nav a { font-size: 14px;" in html
    assert ".cta { height: var(--hbt);" in html and ".hdr { --hbt: 40px; }" in html   # высота одна на всю шапку (FR-SITE365)
    for w, k in ((1440, 1), (1920, 1.15), (2560, 1.35), (3440, 1.35), (1280, 1)):
        s = min(1.35, max(1, 1 + (w - 1440) / 3200))
        assert abs(s - k) < 0.001, (w, s)

    def fit(w, h):
        """Тот же расчёт, что fit() на странице: (мобильная?, ширина холста, масштаб)."""
        if h >= 500 and (w < 922 or w / h < (1.2 if w < 1024 else 0.9)):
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
    for w, h in ((980, 669), (922, 640), (1000, 800), (1023, 700)):
        m, W, k = fit(w, h)
        assert not m and W == 1024 and k >= 0.9, (w, h, m, W, k)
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
    """FR-SITE155. «Письмо справа внизу, как в Нейронии» на каждом экране; сообщения — «в Телеграм и на почту»: ретранслятор
    tools/contact-relay (Telegram, с ключом Resend — и почта; с 07.12 — единственный канал, FR-SITE283); не ушло — ждёт в очереди,
    а посетитель видит честное «Не отправилось» и письмо с тем же текстом (FR-SITE282)."""
    html = _html()
    assert '<div class="mw" id="mw">' in html and 'id="mw-l"' in html and 'fa-regular fa-envelope' in html
    assert ".mw { position: fixed; right: calc(18px + env(safe-area-inset-right, 0px)); bottom: calc(18px + var(--safe-b, env(safe-area-inset-bottom, 0px)));" in html
    assert re.search(r"var RELAY = '(https://[^'\s]+|)';", html) and "return fetch(u + '/message', {" in html
    assert "send(payload).then(function () { sb.disabled = false;" in html and "function () { queue(payload); sb.disabled = false;" in html
    assert "msg-btn" not in html and "news-form" not in html, "ни кнопки под кружком, ни подписки в подвале"
    relay = _read("tools/contact-relay/worker.js")
    assert "const token = val(env.TG_BOT_TOKEN).replace(/^bot(?=\\d)/i, ''), chat = val(env.TG_CHAT_ID)" in relay
    assert "api.telegram.org/bot${token}/sendMessage" in relay and "chat_id: chat," in relay
    assert "if (b.website || b._honey) return json({ ok: true }, 200, origin)" in relay, "ловушка для ботов"
    assert "/^(\\d+\\.){3}\\d+$/.test(h)" in relay, "чтение сайта — без IP-адресов"


def test_failed_send_is_honest_and_offers_email():
    """FR-SITE282. Владелец 07.12: «у нас отправка писем и прочее всё работает? можем хостить наконец?» — FormSubmit с ноября отвечает
    521, ретранслятор не подключён, а формы всё равно писали «Отправлено» / «Спасибо!»: сообщение тихо ложилось в очередь браузера
    посетителя. Теперь FormSubmit верим по полю success (отказ он отдаёт с кодом 200); не ушло ни одним путём — честное «Не
    отправилось», адрес почты в тексте и кнопка «Открыть письмо» (mailto с той же темой и текстом), текст в форме остаётся, очередь —
    как была. Так же — заявка 250+, конверт и заявки сайта партнёров."""
    import shutil
    import subprocess
    html = _html()
    # ретранслятор не принял (502 или ok: false с кодом 200) — тоже не ушло (FR-SITE283: FormSubmit больше нет)
    assert ("return r.json().then(function (d) { if (d && d.ok === false) throw new Error('relay refused'); return r; }, "
            "function () { return r; }); }); }") in html
    assert ("function mailto(subj, body) { return 'mailto:admin@andre.technology?subject=' + encodeURIComponent(subj) + '&body=' + "
            "encodeURIComponent(String(body).slice(0, 1800)); }") in html
    # «Написать»: успех — «Отправлено», сбой — «Не отправилось» и письмо; ложного «Отправлено» после сбоя нет
    assert ".catch(function () { queue(payload); }).then(" not in html
    assert ("send(payload).then(function () { sb.disabled = false; f.hidden = true; $('#mw-done').hidden = false; f.reset(); },\n"
            "        function () { queue(payload); sb.disabled = false; f.hidden = true; $('#mw-mail').href = mailto(state.lang === 'ru' ? payload._subject : 'Message to Andre — andre.technology', m + '\\n\\n' + c); "
            "$('#mw-fail').hidden = false; cover(); });") in html
    assert '<div class="mw-done" id="mw-fail" hidden role="alert">' in html and 'id="mw-mail" href="mailto:admin@andre.technology"' in html
    assert "$('#mw-back').addEventListener('click', function () { $('#mw-fail').hidden = true; f.hidden = false;" in html, "назад — к тому же тексту"
    assert "$('#mw-done').hidden = true; $('#mw-fail').hidden = true; f.hidden = false; open(); };" in html
    # заявка 250+
    assert "send(payload).then(function () { done(gen); }, function () { queue(payload); failed(gen, payload); });" in html
    assert '<div id="lead-fail" hidden role="alert">' in html and 'id="lead-mail" href="mailto:admin@andre.technology"' in html
    assert "$('#lead-done').hidden = true; $('#lead-fail').hidden = true;" in html
    # тексты на обоих языках, адрес почты виден в тексте
    for k in ("mw.fail", "mw.mail", "mw.back", "lead.fail", "lead.fails", "lead.mail"):
        assert 'data-i18n="%s"' % k in html and "'%s': '" % k in html, k
    assert "Напишите на admin@andre.technology" in html and "Email admin@andre.technology" in html
    # лендинг и «Обо мне» собраны из главной — с тем же
    for rel, txt in (("ai-strategy/index.html", "Not sent: the sending service"), ("ai-strategy/ru/index.html", "Не отправилось: сервис отправки"),
                     ("about/index.html", "Not sent: the sending service"), ("about/ru/index.html", "Не отправилось: сервис отправки")):
        assert txt in _read(rel), rel
    # сайт партнёров: конверт ждёт ответа, заявки — тот же честный сбой
    mail = _read("partners/mail.js")
    assert "f.hidden = true; done.hidden = false; f.reset();\n      };" not in mail, "«Отправлено» — по ответу, не сразу"
    assert ": Promise.reject(new Error('no relay'))).then(function () { sb.disabled = false; f.hidden = true; done.hidden = false; f.reset(); }, function () {" in mail
    assert "if (d && d.ok === false) throw new Error('relay refused');" in mail
    assert "localStorage.setItem('ait_lead_queue', JSON.stringify(q));" in mail and "f.hidden = true; fl.hidden = false;" in mail
    pj = _read("partners/partners.js")
    assert "if (via === 'queue') { failView(step, payload); return; }" in pj
    assert "var mf = $('.m-fail', ov); if (mf) mf.hidden = true;" in pj
    assert '"fail.h": "Not sent"' in pj and '"fail.h": "Не отправилось"' in pj
    # поведение send() на ответах ретранслятора: 200 + ok: true — ушло; 502 (ни Telegram, ни почта не взяли), 200 + ok: false, нет
    # адреса — не ушло; 200 без JSON — ушло (код важнее); адрес — window.AIT_RELAY (стенд), иначе RELAY (последний случай — RELAY пуст)
    node = shutil.which("node")
    if not node:
        _skip("нет node — поведение send() не проверено")
    src = html[html.index("  var RELAY = '"):html.index("  var ov = $('#lead')")]
    src += html[html.index("  function relayUrl() {"):html.index("  /* не ушло ни одним путём — говорим честно")]
    js = ("globalThis.window = globalThis; var calls = [];\n" + src + "\n"
          "function J(o) { return function () { return Promise.resolve(o); }; }\n"
          "var R = [['https://relay.test', { ok: true, json: J({ ok: true, telegram: true }) }, true],\n"
          "         ['https://relay.test/', { ok: false, status: 502, json: J({ ok: false }) }, false],\n"
          "         ['https://relay.test', { ok: true, json: J({ ok: false }) }, false],\n"
          "         ['https://relay.test', { ok: true, json: function () { return Promise.reject(new Error('html')); } }, true],\n"
          "         ['', { ok: true, json: J({ ok: true }) }, RELAY !== ''],\n"
          "         ['javascript:alert(1)', { ok: true, json: J({ ok: true }) }, RELAY !== ''],\n"
          "         ['', { ok: true, json: J({ ok: true }) }, false, '']], out = [], MAIN = RELAY;\n"
          "R.reduce(function (p, c) { return p.then(function () { window.AIT_RELAY = c[0]; if (c.length > 3) RELAY = c[3];\n"
          "  globalThis.fetch = function (u) { calls.push(u); return Promise.resolve(c[1]); };\n"
          "  return send({}).then(function () { return true; }, function () { return false; }).then(function (v) { out.push(v === c[2]); }); }); },\n"
          "  Promise.resolve()).then(function () { console.log(JSON.stringify({ out: out, calls: calls, main: MAIN })); });\n")
    r = subprocess.run([node, "-e", js], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    res = json.loads(r.stdout)
    assert res["out"] == [True] * 7, res
    assert res["calls"][:4] == ["https://relay.test/message"] * 4, "адрес — без двойной косой черты"
    assert res["calls"][4:] == [res["main"] + "/message"] * 2, ("нет адреса стенда — RELAY; RELAY пуст — запроса нет", res["calls"])


def test_all_forms_go_to_the_telegram_relay():
    """FR-SITE283. Владелец 07.12: «8739736994 — чат айди, токен тоже есть, меняем сервис отправки»; «но мне будут только в тг
    тогда отправлять, а не на почту?». FormSubmit (с ноября — 521) убран: «Написать», заявка 250+, очередь, конверт и заявки сайта
    партнёров идут в ретранслятор tools/contact-relay — один адрес RELAY на всех страницах; токен бота и ключ почты — в Cloudflare,
    не на сайте (сайт статический, репозиторий открыт). Ретранслятор пишет в Telegram и — с ключом Resend — на admin@andre.technology;
    заявки без текста собирает из их полей; чужой Origin и ловушка для ботов — ничего не шлют; не ушло никуда — 502 и ok: false.
    В политике конфиденциальности вместо FormSubmit — Cloudflare Workers, Telegram и Resend.
    Развёртывание 07.12 (первая проверка ответила «telegram: false, email: false» — по ней не понять, что поправить): путь, который
    не сработал, называет причину в why — нет переменных или код ответа Telegram / Resend; текст их ответа — только в логах воркера,
    токена и ключа нет нигде; пробелы и перевод строки, вставленные вместе с токеном и chat id, не мешают."""
    import shutil
    import subprocess
    html = _html()
    relay = re.search(r"var RELAY = '([^']*)';", html).group(1)
    # развёрнут 07.12: живая проверка — Telegram принял (почта — когда будет ключ Resend); пустой адрес снова отключил бы все формы
    assert re.fullmatch(r"https://[a-z0-9-]+\.[a-z0-9-]+\.workers\.dev", relay), relay
    files = ["index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html",
             "partners/mail.js", "partners/partners.js", "partners/index.html"]
    for rel in files:
        src = _read(rel)
        assert "formsubmit.co" not in src, ("FormSubmit больше нет", rel)
        if rel != "partners/index.html":
            assert "var RELAY = '%s';" % relay in src, ("один адрес ретранслятора", rel)
            assert ("function relayUrl() { var w = window.AIT_RELAY; return (typeof w === 'string' && /^https?:\\/\\/[^\\s\"'<>]+$/.test(w) ? w : "
                    "RELAY).replace(/\\/+$/, ''); }") in src, ("адрес — RELAY или стенд", rel)
    assert "send(payload).then(function () { done(gen); }, function () { queue(payload); failed(gen, payload); });" in html, "заявка 250+"
    assert "      send(h).then(function () {" in html, "очередь — тоже в ретранслятор"
    assert "sendMsg" not in html and "LEAD_ENDPOINT" not in html
    # политика конфиденциальности
    for rel, line in (("privacy/index.html", "Cloudflare Workers receives form submissions and passes them to us via Telegram and, through Resend, by email."),
                      ("privacy/ru/index.html", "Cloudflare Workers принимает отправленные формы и передаёт их нам в Telegram и через Resend — на почту.")):
        page = _read(rel)
        assert line in page and "FormSubmit" not in page, rel
    # ред. 14.12 (FR-SITE318): обе страницы обновлены — раздел о данных компании в политике, подписка и файлы в условиях;
    # 15.12 — значки со своего домена, без cdnjs: дата политики 15.12 (FR-SITE326); 29.12 — месяц по объёму работы: дата условий (FR-SITE343)
    assert "December 15, 2026" in _read("privacy/index.html") and "15 декабря 2026" in _read("privacy/ru/index.html")
    assert "December 29, 2026" in _read("terms/index.html") and "29 декабря 2026" in _read("terms/ru/index.html")
    # ретранслятор: поведение на подставном Telegram и Resend
    node = shutil.which("node")
    if not node:
        _skip("нет node — ретранслятор не проверен")
    url = "file://" + os.path.join(_ROOT, "tools", "contact-relay", "worker.js")
    js = """
const m = await import(%s); const W = m.default, calls = [], logs = []; let tgStatus = 200, mailStatus = 200;
const print = console.log; console.log = (...a) => logs.push(a.join(' '));
const fail = (s, d) => new Response(JSON.stringify({ ok: false, error_code: s, description: d }), { status: s });
globalThis.fetch = async (u, init) => { u = String(u); calls.push({ u, b: JSON.parse(init.body), h: init.headers });
  if (u.startsWith('https://api.telegram.org/')) return tgStatus === 200 ? new Response('{"ok":true}') : fail(tgStatus, "Forbidden: bot can't initiate conversation with a user");
  if (u.startsWith('https://api.resend.com/')) return mailStatus === 200 ? new Response('{"id":"1"}') : fail(mailStatus, 'You can only send testing emails to your own email address');
  return new Response('{}', { status: 404 }); };
const env = { TG_BOT_TOKEN: 'T', TG_CHAT_ID: '42', RESEND_API_KEY: 'R' };
const post = (b, e = env, origin = 'https://andre.technology') => W.fetch(new Request('https://relay.test/message', { method: 'POST',
  headers: { Origin: origin, 'Content-Type': 'application/json' }, body: JSON.stringify(b) }), e);
const out = {}; let r;
r = await post({ name: 'Тест', email: 'test@example.com', interested_in: 'Pricing: 250+ employees, analysis and plan', page: 'https://andre.technology/',
  submitted_at: '2026-12-07T20:00:00Z', _subject: 'New lead — andre.technology', _template: 'table', _captcha: 'false' });
out.lead = { s: r.status, b: await r.json(), tg: calls.find((c) => c.u.includes('telegram')), mail: calls.find((c) => c.u.includes('resend')) };
calls.length = 0; r = await post({ site: 'andre.technology', kind: 'message', contact: 'tester_name', message: 'Нужен ассистент', lang: 'ru' });
out.msg = { s: r.status, text: calls.find((c) => c.u.includes('telegram')).b.text };
calls.length = 0; r = await post({ contact: '@x', message: 'spam', _honey: 'bot' }); out.honey = { s: r.status, n: calls.length };
calls.length = 0; r = await post({ contact: '@x', message: 'hi' }, env, 'https://evil.example'); out.origin = { s: r.status, n: calls.length };
calls.length = 0; tgStatus = 403; r = await post({ contact: '@x', message: 'hi' }, { TG_BOT_TOKEN: 'T', TG_CHAT_ID: '42' }); out.down = { s: r.status, raw: await r.text() };
calls.length = 0; r = await post({ contact: '@x', message: 'hi' }, {}); out.nocfg = { s: r.status, b: await r.json(), n: calls.length };
calls.length = 0; tgStatus = 200; mailStatus = 403;
r = await post({ contact: '@x', message: 'hi' }, { TG_BOT_TOKEN: ' bot123:ABC\\n', TG_CHAT_ID: ' 42 ', RESEND_API_KEY: ' re_k \\n' });
out.trim = { s: r.status, b: await r.json(), tg: calls.find((c) => c.u.includes('telegram')), auth: calls.find((c) => c.u.includes('resend')).h.Authorization };
calls.length = 0; r = await post({ email: 'test@example.com' }); out.empty = { s: r.status, n: calls.length };
out.logs = logs; print(JSON.stringify(out));
""" % json.dumps(url)
    r = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    o = json.loads(r.stdout)
    lead = o["lead"]
    assert lead["s"] == 200 and lead["b"] == {"ok": True, "telegram": True, "email": True}, lead
    assert lead["tg"]["u"] == "https://api.telegram.org/botT/sendMessage" and lead["tg"]["b"]["chat_id"] == "42"
    text = lead["tg"]["b"]["text"]
    for part in ("<b>andre.technology</b> · request", "<b>От:</b> test@example.com", "<b>Тема:</b> New lead — andre.technology",
                 "name: Тест", "interested_in: Pricing: 250+ employees, analysis and plan", "<i>https://andre.technology/</i>"):
        assert part in text, (part, text)
    assert "_template" not in text and "submitted_at" not in text and "_captcha" not in text, text
    mail = lead["mail"]["b"]
    assert mail["to"] == ["admin@andre.technology"] and "onboarding@resend.dev" in mail["from"] and mail["reply_to"] == "test@example.com", mail
    assert "<b>andre.technology</b> · message · ru" in o["msg"]["text"] and "<b>От:</b> @tester_name" in o["msg"]["text"] and "Нужен ассистент" in o["msg"]["text"]
    assert o["honey"] == {"s": 200, "n": 0} and o["origin"] == {"s": 403, "n": 0}, (o["honey"], o["origin"])
    down = o["down"]
    assert down["s"] == 502 and json.loads(down["raw"]) == {"ok": False, "telegram": False, "email": False,
                                                           "why": {"telegram": "http-403", "email": "no-key"}}, down
    assert "Forbidden" not in down["raw"], "текст ответа Telegram — только в логах воркера, не посетителю"
    assert o["nocfg"] == {"s": 502, "b": {"ok": False, "telegram": False, "email": False,
                                          "why": {"telegram": "no-config", "email": "no-key"}}, "n": 0}, o["nocfg"]
    t = o["trim"]
    assert t["s"] == 200 and t["b"] == {"ok": True, "telegram": True, "email": False, "why": {"telegram": "ok", "email": "http-403"}}, t
    assert t["tg"]["u"] == "https://api.telegram.org/bot123:ABC/sendMessage" and t["tg"]["b"]["chat_id"] == "42", t["tg"]
    assert t["auth"] == "Bearer re_k", t["auth"]
    logs = "\n".join(o["logs"])
    assert "telegram 403" in logs and "Forbidden: bot can't initiate" in logs and "email 403" in logs, logs
    assert "123:ABC" not in logs and "re_k" not in logs, ("токена и ключа в логах нет", logs)
    assert o["empty"] == {"s": 400, "n": 0}, o["empty"]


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
    """FR-SITE156 → FR-SITE205 → FR-SITE338 (владелец 26.12: «на каждом блоке кнопка будет про узнать больше об этом и будет открываться
    типа всплывающее окно»). У экранов пути и у цен — «Узнать больше» (окно о блоке), «Начать ИИ-трансформацию» — в шапке, на первом
    экране, в рамке цен, у FAQ и в финале. На компьютере кнопка экрана — в тексте блока (.cta-s), на телефоне — под контентом
    (.cta-v), у цен на телефоне — в рамке, справа от цены. Вопроса «сначала диагностика?» и заявок на экранах главной больше нет — кнопка одна и
    ведёт в начало пути; у лендинга ИИ-стратегии вопрос остаётся, кнопки главной у него нет. «Никакого „узнать об ИИ-мозге“».
    Ред. 05.12 (FR-SITE216; владелец 04.12, ночь, про кейсы: «кнопку убери просто… только задачу оставишь, поиск»): у кейсов кнопки
    нет — заголовок и поиск. Ред. 29.12 (владелец: «Без "learn more" где прайсинг», «почему кнопки разного размера каждый блок????
    БРЕД», FR-SITE346): у цен окна нет — кнопка одна, «Начать ИИ-трансформацию», на том же месте, что у других блоков; у закрытого
    контура «Узнать больше» открывает его собственное окно."""
    html = _html()
    assert "Узнать об ИИ-мозге" not in html and "Discover AI Brain" not in html and "andre.technology/ai-strategy/" not in html
    assert "Обучаем" not in html and "nav.training" not in html and "nav.change" not in html
    home = dict.fromkeys(SLIDES, 0)
    home.update(hero=1, faq=2, start=1)
    more = dict.fromkeys(SLIDES, 2)
    more.update(hero=1, private=0, cases=0, pricing=0, faq=0, start=0)
    secs = dict((m.group(1), m.group(0)) for m in re.finditer(r'<section class="slide[^"]*" id="([a-z]+)".*?</section>', html, re.S))
    assert list(secs) == SLIDES, list(secs)
    # ред. 13.12 (FR-SITE306): ведёт во вход стратегии; ред. 23.12 (FR-SITE328, FR-SITE330): снова «Начать ИИ-трансформацию» — с
    # бесплатного первого процесса
    cta = ('href="https://strategy.andre.technology/?pkg=interview&amp;lang=ru" data-entry="interview">'
           '<span data-i18n="s10.cta">Начать <span class="pv">ИИ-трансформацию</span></span>')
    assert {sid: secs[sid].count(cta) for sid in SLIDES} == home, "«Начать ИИ-трансформацию» — первый экран, FAQ, финал"
    assert {sid: secs[sid].count('data-more="%s" aria-haspopup="dialog"' % sid) for sid in SLIDES} == more, "«Узнать больше» — своё окно у каждого"
    assert sum(secs[sid].count("data-more=") for sid in SLIDES) == sum(more.values()), "кнопка блока открывает окно только своего блока"
    assert {sid: secs[sid].count("data-tk-open aria-haspopup=") for sid in SLIDES} == dict(dict.fromkeys(SLIDES, 0), private=2), "контур — своё окно"
    assert html.count('data-i18n="more">Узнать больше<') == sum(more.values()) + 2 and "'more': 'Learn more'," in html
    assert {sid: secs[sid].count('data-i18n="s10.cta"') for sid in SLIDES} == home, "других кнопок с этой подписью нет"
    assert "'s10.cta': 'Start <span class=\"pv\">AI transformation</span>'" in html
    # ред. 31.12 (FR-SITE370): у цен кнопка — «Начать бесплатно», пока выбран первый процесс
    assert {sid: secs[sid].count('data-i18n="pr.go">Начать <span class="pv">бесплатно</span></span>') for sid in SLIDES} == dict(dict.fromkeys(SLIDES, 0), pricing=1)
    for sid in SLIDES:
        s = secs[sid]
        if sid in ("maturity", "mapping", "playbook", "deploy", "private", "pricing", "faq"):
            assert s.count(' cta-s">') == 1 and s.count(' cta-v">') == 1 and s.index(' cta-s">') < s.index(' cta-v">'), sid
    assert '<div class="hero-b st d2"><a class="btn cta-s" href="https://strategy.andre.technology/?pkg=interview' in secs["hero"]
    assert '<a class="btn st d2 cta-s" href="https://strategy.andre.technology/?pkg=interview' in secs["start"]
    deck = html[html.index('<section class="slide'):html.rindex('</section>')]
    assert "data-ask=" not in deck and "data-lead=" not in deck, "на экранах главной — одна кнопка, без вопроса и заявки"
    # лендинг ИИ-стратегии: вопрос «сначала диагностика?» перед интервью и плейбуком — как был; кнопки главной у него нет
    assert "strategy: ['" in html and "map: ['" in html and "platform: ['" not in html and 'data-ask="platform"' not in html
    assert "'С ней карта процессов точнее. Онлайн, без\u00a0звонков.', 'Сначала диагностика', 'Сразу к интервью']" in html
    assert "'It makes the process map sharper. Online, no\u00a0calls.', 'Assessment first', 'Straight to the interview']" in html
    assert "var df = k === 'strategy' || k === 'map', fh = df ? diagUrl() : entryUrl('strategy', curN());" in html
    assert """$$('[data-entry], [data-ask="strategy"], [data-ask="map"], #pth [data-step="strategy"]').forEach(function (a) {""" in html
    # из вопроса можно сразу к делу — теперь это интервью первого процесса и у «стратегии», и у «карты» (FR-SITE330)
    assert html.count("'Сначала диагностика', 'Сразу к интервью']") == 2 and html.count("'Assessment first', 'Straight to the interview']") == 2
    assert "Сразу к плейбуку" not in html and "Straight to the playbook" not in html
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        page = _read(rel)
        assert page.count('data-ask="strategy"') == 5 and page.count('data-ask="map"') == 1, rel
        # ред. 29.12 (FR-SITE346): у экрана цен кнопка своя — она и на лендинге под заголовком (телефон — под рамкой, .cta-u)
        assert page.count('data-i18n="pr.go"') == 1 and page.count('data-i18n="s10.cta"') == 0 and re.findall(r'class="[^"]*\b(cta-[suv])\b', page) == ["cta-s", "cta-u"], rel


def test_seat_price_formula():
    """FR-SITE157 (ред. 01.12, ответы владельца). ИИ ОС — «для Нейрония так же, как на Нейронии»: в месяц N × (20 − 10/3·log10 N), как
    workforcePrice в nr-page (src/data/pricing.ts): для одного $20, у пятерых $88, дальше к $10 за человека, суммы целые и круглые;
    Pro — до 10 человек, Team — до 100, больше 100 — по запросу; со своим ключом — $19. Консультант — от $59 за воркфлоу."""
    import math
    js = _calc_js()
    # владелец 02.12 (ночь): «цена одна в ценах», «из FAQ тоже убери цены ИИ ОС» — формулы ИИ ОС на сайте нет; сама формула —
    # на neuronium.ai (nr-page, src/data/pricing.ts), здесь — проверка, что она не разошлась с прежней (если цены вернут)
    assert "RNG_FREE" not in js and "CONSULT" not in js and "WORKFLOW" not in js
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
    # ред. 31.12 (FR-SITE372): в ценах нет ни ссылки на платформу, ни её имени
    assert "ad-os" not in _html() and "osP:" not in js and "neuronium" not in _pricing().lower() and "нейрони" not in _pricing().lower()
    assert not re.search(r"\bown:", js) and "$19/мес со своим ключом" not in js and "own AI key" not in js, "владелец 02.12: «or $19/mo with your own AI key — убери»"
    low = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", _html(), flags=re.S).lower()
    for gone in ("своим ключом", "свой ключ", "own ai provider key", "own ai model key", "own key"):
        assert gone not in low, ("владелец 02.12: «own model убери вообще» (про свой ключ) — ни в ценах, ни в окне, ни в FAQ", gone)
    assert "pkgPrice" not in js and "bxP" not in js and "addOs:" not in js


def test_ai_os_tiers():
    """FR-SITE170 → … → FR-SITE329 → FR-SITE347. Владелец 29.12: «1 — 19, 10 — 99, 50 — 490, 100 — 890, 250 — 1990», «соло тоже надо»,
    «250+ типа контакт аз». Цена — один платёж по числу сотрудников: одному — $19, 2–10 — $99, 11–50 — $490, 51–100 — $890, 101–250 —
    $1 990, больше 250 — по договору. Те же ступени берёт продукт. Проверка прогоняет сам код страницы (pbPrice, money, entryUrl) в
    Node, если он есть. Это — разовая часть, «анализ и план» (FR-SITE343); месячная — в test_monthly_part_is_the_same_everywhere."""
    js = _calc_js()
    html = _no_win(_html())
    m = re.search(r"var PB_TIERS = (\[\[.*?\]\]);", js)
    assert m, "сетка цен"
    tiers = json.loads(m.group(1))
    assert tiers == [[1, 19], [10, 99], [50, 490], [100, 890], [250, 1990]]
    assert "var MAXN = 251;" in js

    def price(n):
        for top, p in tiers:
            if n <= top:
                return p
        return None
    owner = {1: 19, 2: 99, 10: 99, 11: 490, 50: 490, 51: 890, 100: 890, 101: 1990, 250: 1990, 251: None, 1000: None}
    assert {n: price(n) for n in owner} == owner
    assert ("function pbPrice(n) { for (var i = 0; i < PB_TIERS.length; i++) if (n <= PB_TIERS[i][0]) return PB_TIERS[i][1]; return null; }") in js
    # ред. 31.12 (FR-SITE370; владелец: «просто кнопка с выбором сотрудников»): размеры — списком под кнопкой, вместе с ценами; строки
    # собирает код из той же сетки, и последняя — «250+». Пока размер не выбран — ни размера, ни цены: выбран бесплатный первый процесс
    assert "pkFill(pk, PB_TIERS.concat([[MAXN]]).map(function (r) { return [r[0], '<span>' + empSize(r[0]) + '</span><b>' + (r[1] ? money(r[1], L) : P.req) + '</b>']; }), n);" in js
    assert "emp: 0, paid: false," in html and "function curN() { return state.paid ? state.emp : 0; }" in js
    # прежнего нет: месяца на сайте, навыков, ползунка с полем, шести кнопок-ступеней
    for gone in ("в месяц", "per month", "a month", "pbSkills", "pb-sk", "RNG_MAX", "posToN", "nToPos", 'id="emp-n"', 'id="emp-in"', "state.period",
                 "RNG_FREE", "state.free", "Start free<", "s8.first", "pb-tier", "tier: function", 'type="radio"', 'class="szs"', "s8.step1"):
        assert gone not in re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S), gone
    # только прайс: без зачёркнутой цены, без «−10%», без копеек и без слова «скидка» на странице
    assert "roll($('#pb-num'), S ? thin(money(S, L).slice(1)) : n ? P.req : t('pb.free'), quiet);" in js
    seen = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S)
    for gone in ("pb-was", "pb-old", "pb-off", "pbDeal", "PB_OFF", 'class="ct"', ".pb-p .ct", "−10%", "10% off"):
        assert gone not in seen, gone
    assert "скидк" not in seen and "discount" not in seen.lower()
    # деньги — целые доллары: «$1 990» (разряды неразрывным пробелом), по-английски «$1,990»
    assert "function money(d, L) { return '$' + grp(Math.round(d), L); }" in js
    assert "function grp(d, L) { return String(d).replace(/\\B(?=(\\d{3})+(?!\\d))/g, L === 'en' ? ',' : '\xa0'); }" in js
    assert "gs.innerHTML = !n ? t('pr.go') : S ? t('s10.cta') : P.contact; prPlace();" in js
    # «Contact me», а не «us»: на сайте говорит один человек (FR-SITE373)
    assert "ru: { req: 'По договору', contact: 'Связаться'," in js and "en: { req: 'Custom', contact: 'Contact me'," in js
    # «Связаться» больше 250 открывает заявку — порог тот же, что у цены
    assert "if (curN() < MAXN) return;\n      e.preventDefault(); openLead(leadSource(), 'quote'); });" in js
    # цена в FAQ — та же сетка, слово в слово
    flat = html.replace("\xa0", " ")
    assert "соло — $19, до 10 человек — $99, до 50 — $490, до 100 — $890, до 250 — $1 990, больше — по договору" in flat
    assert "$19 solo, $99 up to 10 people, $490 up to 50, $890 up to 100, $1,990 up to 250, custom above that" in flat


def test_neuronium_is_not_revealed():
    """FR-SITE372 (заменяет месячную часть FR-SITE343 и FR-SITE347). Владелец 31.12: «мы не продаем нейроний - это отдельно». На главной и на
    лендинге ИИ-стратегии платформы нет вовсе — ни имени, ни ссылки, ни её цены в месяц: ни в ценах, ни в FAQ, ни в окнах, ни в сценах, ни
    на английском. Про деньги честно: в ответе о цене — одна строка, что платформа для ИИ-сотрудников оплачивается отдельно, и нигде не
    обещано «без подписки». Исходник страницы открыт любому: и в комментариях о продаже платформы — ни слова."""
    for rel in ("index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html"):
        assert not re.search(r"не прода[её]м нейрони|не раскрыва", _read(rel), re.I), (rel, "слова владельца о платформе — в исходнике страницы")
        page = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", _read(rel), flags=re.S)
        for gone in ("neuronium", "нейрони", "/мес", "в месяц", "a month", "per month", "/mo<", "подписк", "subscription", "NR_PACKS", "NR_TEAM", "lmPrice"):
            assert gone.lower() not in page.lower(), (rel, gone)
    html = _html().replace("\xa0", " ").replace("&nbsp;", " ")
    assert 'Платформа для <span class="nw">ИИ-сотрудников</span> оплачивается отдельно.' in html
    assert "The platform AI employees run on is billed separately." in html
    assert html.count("оплачивается отдельно") == 1 == html.count("billed separately"), "один раз — в ответе о цене"


def test_price_code_runs_like_the_table():
    """FR-SITE329, FR-SITE330: код страницы, а не его копия в тесте, — в Node: цена по числу сотрудников, деньги на двух языках, адреса
    входа (промокод партнёра — в конце, периода нет), источник заявки больше 250."""
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        _skip("нет node")
    js = _calc_js()
    pick = [re.search(r"^  var MAXN = .*?;$", js, re.M).group(0), re.search(r"^  var PB_TIERS = .*?;$", js, re.M).group(0)]
    pick += [re.search(r"^  function %s\(.*\}$" % f, js, re.M).group(0) for f in ("pbPrice", "grp", "money", "curN", "entryUrl", "leadSource")]
    pick.append(re.search(r"^  function empSize\(n\) \{\n.*?^  \}$", js, re.M | re.S).group(0))
    code = ("var PRODUCT = 'https://strategy.andre.technology/', REF = '&promo=NIKA10&partner=nika', TXT = { ru: { solo: 'Соло' } }, state = { emp: 10, paid: true, lang: 'ru' };\n" + "\n".join(pick) + """
    var out = { p: [1, 2, 10, 11, 50, 51, 100, 101, 250, 251, 5000].map(pbPrice), ru: money(1990, 'ru'), en: money(1990, 'en'),
      free: entryUrl('interview'), pay: entryUrl('strategy', 250), src: [], sz: PB_TIERS.map(function (r) { return empSize(r[0]); }).concat(empSize(MAXN)), n: [curN()] };
    state.paid = false; out.n.push(curN()); state.paid = true;
    state.lang = 'en'; out.en2 = entryUrl('strategy', 100); state.emp = 251; out.src.push(leadSource()); state.lang = 'ru'; out.src.push(leadSource()); console.log(JSON.stringify(out));""")
    r = subprocess.run([node, "-e", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    o = json.loads(r.stdout)
    assert o["p"] == [19, 99, 99, 490, 490, 890, 890, 1990, 1990, None, None] and o["ru"] == "$1\xa0990" and o["en"] == "$1,990", o
    assert o["free"] == "https://strategy.andre.technology/?pkg=interview&lang=ru&promo=NIKA10&partner=nika", o
    assert o["pay"] == "https://strategy.andre.technology/?pkg=strategy&emp=250&lang=ru&promo=NIKA10&partner=nika", o
    assert o["en2"] == "https://strategy.andre.technology/?pkg=strategy&emp=100&lang=en&promo=NIKA10&partner=nika", o
    # строки списка размеров; пока выбран первый процесс, размера нет (FR-SITE370)
    assert o["sz"] == ["Соло", "2–10", "11–50", "51–100", "101–250", "250+"] and o["n"] == [10, 0], o
    # тема письма и заявки — на языке страницы: посетитель видит её у себя в почте (FR-SITE361)
    assert o["src"] == ["Pricing: 250+ employees, analysis and plan", "Цены: 250+ сотрудников, анализ и план"], o


def test_pricing_controls_and_cards():
    """FR-SITE170 → … → FR-SITE347 → FR-SITE370. Владелец 03.12: «где прайс двигаю — это один виджет, одна рамка… самую топовую
    минималистичную»; «фиолетово-оранжевые переходы не надо»; 04.12: «пунктирные линии — мусорно»; 29.12: «надо по пунктам», «Без "learn more" где
    прайсинг, но оставь там типа нужен private deployment». Ред. 31.12: «либо 0 бесплатно попробовать либо сколько сотрудников — но сделай так
    чтобы это было не 0 а про это что просто бесплатно… просто кнопка с выбором сотрудников». Слева — «Сначала попробуйте, потом решайте» и
    кнопка; справа — одна рамка с одним ответом: сверху выбор «Первый процесс | Сколько сотрудников?», под ним крупно «Бесплатно» или цена за
    всю компанию, три пункта, что входит, и «Нужен закрытый контур?». Ни нуля, ни цены в месяц, ни другой платформы (FR-SITE372)."""
    sec = _pricing()
    html = _html()
    assert '<div class="inner split pr-split">' in sec and '<div class="pr-r st d1" id="pkgs">' in sec
    assert sec.index('class="pr-h"') < sec.index('id="pkgs"'), "слева — заголовок и кнопка, справа — рамка цен"
    assert ('<h2 class="h2 st" data-i18n="s8.h"><span class="l">Сначала <span class="go">попробуйте</span><span class="hc">,</span></span><span class="l">потом '
            '<span class="pv">решайте</span></span></h2>') in sec
    assert ("""'s8.h': '<span class="l"><span class="go">Try it</span> first<span class="hc">,</span></span><span class="l"><span class="pv">decide</span> later</span>'""") in html
    assert "s8.sub" not in html and "Помесячно, по числу сотрудников" not in html and "Monthly, priced by headcount" not in html
    head = sec[sec.index('class="pr-h"'):sec.index('id="pkgs"')]
    assert head.count("<p ") == 1 and head.count("<a ") == 1 and "data-more" not in sec, "у заголовка — надзаголовок и одна кнопка; окна у цен нет"
    # одна рамка: выбор → ответ → что входит → контур
    assert sec.count('<article class="pb-card"') == 1 and 'class="tier"' not in sec and 'class="tiers"' not in html
    card = sec[sec.index('<article class="pb-card"'):sec.index('</article>')]
    order = ['<div class="pb-sw" id="pb-sw">', '<button type="button" id="pb-free" aria-pressed="true"><span data-i18n="pb.one">Первый процесс</span></button>',
             '<div class="pk" id="emp-s"><button type="button" class="pk-b" id="emp-b"><span id="emp-v" data-i18n="pb.ask">Сколько сотрудников?</span>',
             '<div class="pk-m" hidden></div>', '<p class="pb-p" aria-live="polite">', 'id="pb-num" data-i18n="pb.free">Бесплатно</span>',
             'id="pb-per" data-i18n="pb.d1">Проверьте на своей работе</span>', '<ul class="pb-i" id="pb-i0">', 'data-i18n="pr.f1">Индекс <span class="nw">ИИ-зрелости</span></span>',
             'data-i18n="pr.f2">Интервью о вашей работе</span>', 'data-i18n="pr.f3">Карта первого процесса</span>', '<ul class="pb-i off" id="pb-i1">',
             'data-i18n="pb.i1">Карта всех процессов</span>', 'data-i18n="pb.i2">Плейбук <span class="nw">ИИ-трансформации</span></span>',
             'data-i18n="pb.i3">Готовые к работе <span class="nw">ИИ-сотрудники</span></span>', '<a class="pb-tk"']
    flat = card.replace("\xa0", " ")
    at = [flat.find(k) for k in order]
    assert -1 not in at and at == sorted(at), [k for k, a in zip(order, at) if a < 0] or "порядок в рамке"
    assert card.rstrip().endswith('</a>') and card.count("<button") == 2 and 'id="pb-go"' not in card, "после контура в рамке ничего нет; кнопка — вне рамки"
    assert "pb-name" not in html and "'pb.n'" not in html, "названия у рамки нет"
    assert sec.count('id="emp-s"') == 1 and 'id="ad-os"' not in html and '<a class="ad"' not in html and "'ad.os'" not in html
    # пунктов — по три у каждого ответа, у каждого галочка; значков у остальных строк нет
    assert len(re.findall(r'<li><i class="fa-solid fa-check" aria-hidden="true"></i>', card)) == 6 == card.count("fa-check")
    # не «0»: бесплатно — словом (владелец: «чтобы это было не 0 а… просто бесплатно»), и цены в разметке нет, пока размер не выбран
    assert not re.search(r">\s*\$?\d", card.replace('<span class="cur">$</span>', "")), "в рамке до выбора — ни одного числа"
    for gone in ("pb-inc", "pb-nr", "pb.nr", "pb.d2", "pb-ex", "pb-mo", "pb.pm", "pb.s1", "pb.s2", "pb.s3", "pb.d3", "pb.i4", "pb.per", "pb.solo", 'class="pb-a"', 'class="pb-1"', "pb-n nw"):
        assert gone not in html, gone
    # других платформ на страницах нет: ни названий, ни значков, ни «совместимо с»
    for rel in ("index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        page = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", _read(rel), flags=re.S)
        for gone in ("Claude", "Codex", "n8n", "claude.ai", "openai.com", "pi-cl", "pi-cx", "pi-n8", "Совместимо с", "Works with",
                     "Файлы для внедрения", "Files to deploy"):
            assert gone not in page, (rel, gone)
    assert "Готовые ИИ" not in re.sub(r"<!--.*?-->", " ", html, flags=re.S), "«готовые» — только «готовые к работе»"
    for k, v in (("pb.one", "First process"), ("pb.ask", "How many employees?"), ("pb.free", "Free"), ("pb.d1", "Try it on your own work"),
                 ("pr.go", 'Start <span class="pv">for free</span>'), ("pr.f1", "AI maturity index"), ("pr.f2", "An interview about your work"),
                 ("pr.f3", "A map of your first process"), ("pb.i1", "A map of every process"), ("pb.i2", "AI transformation playbook"),
                 ("pb.i3", '<span class="nw">Ready-to-work</span> <span class="nw">AI employees</span>')):
        assert "'%s': '%s'" % (k, v) in html, k
    assert "per: 'Один раз за всю компанию'," in html and "per: 'One-time, for the whole company'," in html, "у цены — за что и сколько раз"
    # убрано: «в одной подписке», «Открывается и в Нейронии», «закрытая модель», «программа установки»
    seen = re.sub(r"/\*.*?\*/", " ", re.sub(r"<!--.*?-->", " ", html, flags=re.S), flags=re.S)
    for gone in ("s8.first", "t-foot", "First process free", "Also opens in", "Открывается и в", "одной подписке", "one subscription", "pb.s4", "pb-ic",
                 "pb-skl", "'pb.sk'", "Closed AI model", "Закрытая ИИ-модель", "systematized",
                 "install program", "Программа <span", "ИИ-плейбук</p>", "pb-fn", "fns:", "pb-desc", "наборы ИИ-навыков",
                 "100 ИИ-сотрудников", "100 AI employees", "ad.oss"):
        assert gone not in seen, gone
    assert 'ad.h' not in html and sec.count('class="num"') == 1, "ответ один: бесплатно или цена"
    assert "Private model" not in html and 'id="ad-cons"' not in sec and "ИИ-консультант" not in sec and "wfP" not in html and "партнёр" not in sec
    assert '≈' not in sec and 'Рекомендуем' not in sec and 'id="period"' not in sec and "−17%" not in html
    # без пунктира и «точек-проводников» (владелец: «пунктирные линии — мусорно»)
    css = html[html.index("  /* ===== 8. цены (владелец 03.12"):html.index("  /* ===== 9. вопросы ===== */")]
    assert "dashed" not in css and "dotted" not in css and "border-top" not in css
    assert ".pb-p .num { font-size: var(--nf); font-weight: 800; line-height: 1; letter-spacing: -0.045em; }" in css
    # без фиолетово-оранжевых переходов: рамка, переключатель и кнопка — одним цветом
    for gone in ("#8854F3", "#F97316", "rgba(136,84,243", "rgba(249,115,22", "gradientShimmer", "#a071ff, #ff8a33", "border-box", "linear-gradient("):
        assert gone not in css, gone
    assert ".pb-card { --nf: 62px; --px: 1.9rem; position: relative; display: flex; flex-direction: column;" in css
    assert "border: 1px solid rgba(255,255,255,0.11); background: #0a0a0e; }" in css
    # переключатель: две половины, плашка переезжает к выбранной; размеры — списком под ним, вместе с ценами
    assert "grid-template-columns: 2fr 3fr; height: 52px;" in css and "right: calc(3px + (100% - 6px) * 0.6);" in css and ".pb-sw.on::before { left: calc(3px + (100% - 6px) * 0.4); right: 3px; }" in css
    # список — под своей половиной, не у́же её; на низком телефоне — поверх самой кнопки, иначе «250+» уходила под кружок
    assert ".pb-sw .pk-m { left: auto; right: 0; min-width: 100%;" in css
    assert "@container stage (max-width:600px) and (max-height:631px) { .pb-sw .pk-m { top: -5px; } }" in css
    # список открыт — остальное гаснет: видно только выбор
    assert ".pk-on .pbx-stage, .pk-on .pbx-cap, .pk-on .pb-p, .pk-on .pb-l, .pk-on .pb-tk { opacity: 0.16; }" in html
    assert "function pkBox(p) { return p.closest('.pbx, .pr-split'); }" in html
    # оба списка стоят в одной клетке: рамка не меняет высоту, когда меняется выбор
    assert ".pb-l > .pb-i { grid-area: 1 / 1; }" in css and ".pb-i.off { opacity: 0; visibility: hidden; transition: none; }" in css
    js = _calc_js()
    assert "$('#pb-sw').classList.toggle('on', !!n); $('#pb-free').setAttribute('aria-pressed', String(!n));" in js
    assert "$('#pb-i0').classList.toggle('off', !!n); $('#pb-i1').classList.toggle('off', !n);" in js
    assert "$('#emp-v').textContent = state.emp ? empSize(state.emp) + (state.emp > 1 ? P.staff : '') : t('pb.ask');" in js
    # выбрали мышью или пальцем — фокус с кнопки снят: стрелки снова листают экраны (FR-SITE329)
    assert "$('#pb-free').addEventListener('click', function (e) { state.paid = false; renderCalc(); if (e.detail) this.blur(); });" in js
    assert ("pkInit($('#emp-s'), function (n) { state.emp = n; state.paid = true; renderCalc(); }, function () { if (state.paid || !state.emp) return false; "
            "state.paid = true; renderCalc(); return true; });") in js, "размер уже выбирали — первое нажатие возвращает к нему"
    # знак доллара — только у цены; у «Бесплатно» и «По договору» его нет
    assert "$('#pb-row').classList.toggle('usd', !!S);" in js and ".pb-p .cur { display: none;" in css and ".pb-p .usd .cur { display: block; }" in css
    # телефон: пункты — 13,5 px, переключатель — 12,5 px (владелец: «не мельчи сильно»)
    assert ".pb-i li { gap: 0.6rem; font-size: 13.5px; }" in css and ".pb-sw > button, .pb-sw .pk-b { padding: 0 0.3rem; font-size: 12.5px; }" in css
    # компьютер: колонка заголовка не шире своей дорожки — длинный заголовок ужимается, а не уходит за экран (окно 1024…1179)
    assert ".split > :first-child { justify-self: end; max-width: 100%; text-align: right; }" in html
    # прежних цен (01.12, 30.11, 04.12) в стилях нет
    for gone in (".pr-n ", ".t-box", ".t-hl", ".t-incl", ".t-note", ".pr-sub", ".rng", ".emp-in", ".pb-top", ".t-go"):
        assert gone not in html, gone


def test_every_card_has_its_own_button_and_team_box():
    """FR-SITE170 (ред. 02.12 вечер) → FR-SITE198 → FR-SITE329. Кнопка карточки ведёт в продукт с пакетом, размером и языком
    (FR-SITE140/141); больше 250 — «Связаться» (заявка). Строки тарифа («до 29 сотрудников») нет: размер команды — в переключателе, у цены —
    «один раз» (23.12: подписка в месяц — только в Нейронии)."""
    js = _calc_js()
    html = _html()
    assert ("go.setAttribute('href', !n ? entryUrl('interview') : S ? entryUrl('strategy', n) : 'mailto:admin@andre.technology?subject=' + "
            "encodeURIComponent(leadSource()));") in js, "ред. 31.12 (FR-SITE370): пока выбран первый процесс — вход в него"
    assert "if (n && !S) go.setAttribute('aria-haspopup', 'dialog'); else go.removeAttribute('aria-haspopup');" in js
    assert 'id="pb-tier"' not in html and 'id="pb-skills"' not in html and "tier: function" not in html


def test_250_plus_is_by_agreement_and_opens_the_lead_form():
    """FR-SITE158 → FR-SITE265 → FR-SITE329 → FR-SITE347. Больше 250 сотрудников — «По договору» и «Связаться»: заявка; до 250 — ссылка в продукт с пакетом,
    размером, языком и промокодом партнёра (FR-SITE140/141)."""
    js = _calc_js()
    assert "if (curN() < MAXN) return;\n      e.preventDefault(); openLead(leadSource(), 'quote'); });" in js
    assert "return PRODUCT + '?pkg=' + pkg + (n ? '&emp=' + Math.min(n, MAXN) : '') + '&lang=' + state.lang + REF; }" in js
    html = _html()
    assert html.index("var REF = (function () {") < html.index("go(start, true);"), "промокод читается до перезаписи адреса"
    # окно заявки называет дело без слова «пакет»: пакетов на сайте нет
    assert "quote: ['Цена по договору', 'Оставьте контакт — пришлю расчёт для вашей компании.']" in html
    assert "quote: ['Custom pricing', 'Leave your contact details and I’ll send a quote for your company.']" in html


def test_price_fit_has_no_transitions_to_wait_for():
    """FR-SITE149 (ред. 30.11): подгонка цены меряет в том же кадре — у ужимаемого переходов нет. Ред. 04.12, ночь (NFR-SITE118): после
    загрузки шрифта раскладка и подгонка считаются сразу и ещё раз через два кадра. Ред. 05.12 (FR-SITE220): и FAQ — ширина кнопки в ряду
    кружка меряется шрифтом (запасной уже — кнопка заходила на кольцо кружка)."""
    html = _html()
    assert "#pkgs .pb-p, #pkgs .pb-p *, #pricing .frame > .inner { transition: none !important; }" in html
    js = _calc_js()
    assert "$$('#pkgs .pr-row').forEach(function (r) { shrink(r, $('.num', r), 0.55); });" in js
    fp = js[js.index("  function fitPricing() {"):]
    assert "prPlace(); sl.style.removeProperty('--pq'); card.style.zoom = ''; inn.style.marginTop = inn.style.rowGap = card.parentNode.style.marginTop = ''; if (cv) { ctaOff(cv); ctaClear(sl, cv, true); }" in fp, "с нуля"
    assert fp.index("prRoom(card, fr)") < fp.index("    fitPrices();\n") < fp.index("n0 = over();"), "сначала ширина рамки, потом кегль цены, потом высота"
    assert "var f = function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); pinFaq(); };" in html
    assert "document.fonts.ready.then(fontLay);" in html


def test_phone_pricing_fits_above_the_bubble():
    """FR-SITE276, FR-SITE278 (владелец 07.12: «тут можно чуть ниже поставить элементы все», «финально проверь что на всех любых размерах
    все ок отображается»), ред. FR-SITE346 (29.12: «почему кнопки разного размера каждый блок???? БРЕД»). Кнопка цен — той же величины и
    на том же месте, что у других блоков: под рамкой, над кружком. Группа не помещается — плотнее отступы рамки (--pq, ровно на
    нужное), не хватило — мельче сама рамка, но не мельче 0,83 (владелец 02.12: «всё мелко, ничего не видно»); кнопка не ужимается. Не
    хватило и так — кнопка левее кружка (ctaClear). Дальше — по середине места над кружком и на общую высоту кнопок (ctaRow). Значки
    и шрифт приходят позже — наблюдатель размера рамки пересчитывает в следующем кадре."""
    html = _html()
    fp = html[html.index("  function fitPricing() {"):]
    fp = fp[:fp.index("\n  }\n") + 4]
    steps = ["prPlace(); sl.style.removeProperty('--pq'); card.style.zoom = ''; inn.style.marginTop = inn.style.rowGap = card.parentNode.style.marginTop = '';",   # с нуля, кнопка на своём месте
             "sl.style.setProperty('--pq', '1'); n1 = over();", "z > (m ? 0.83 : 0.5)", "card.style.zoom = z.toFixed(4);",
             # плотнее → мельче рамка → но не мельче, чем надо; компьютер — выше кружка и по середине места (deskSide)
             "if (z < 1) for (i = 0; i < 14 && over() <= 0; i++) {", "deskSide(side.parentNode, $('#pricing .pr-h'), side, false, side._g);",
             # телефон — шапка, заголовок, рамка и кнопка с ровными просветами (FR-SITE368); дальше — планшет и лендинг ИИ-стратегии
             "    if (air) {\n      inn.style.rowGap = '0px';", "sh = Math.floor((lim - y) / 2);", "ctaRow(sl, inn, card.parentNode, cv, off);", "if (cv) ctaClear(sl, cv);\n  }"]
    at = [fp.find(x) for x in steps]
    assert -1 not in at and at == sorted(at), list(zip(steps, at))
    assert "Math.max(0, fr.scrollHeight - fr.clientHeight, m && cv ? ctaNeed(sl, cv) : 0, bot != null ? side.offsetHeight - (bot - top) : 0)" in fp, \
        "и прокрутка, и кружок у кнопки, и кружок у рамки на компьютере"
    # компьютер, 1024…1340 px: между колонкой и кружком рамке тесно — у́же (не у́же 26,5rem), а не хватает и на это — вся выше кружка
    pr = html[html.index("  function prRoom(card, fr) {"):html.index("  /* цены без прокрутки (FR-SITE95, ред. FR-SITE346):")]
    assert "if (CV().m || SW() < 1024 || !t || !b || !b.offsetWidth) return null;" in pr and "if (W >= r.offsetWidth) return null;" in pr
    assert "if (W + g - 28 < min) return rr(b).top - 24;" in pr and "card.classList.add('pb-sl'); return null;" in pr
    # телефон 360 px: поля у́же, и у строки поиска кейсов — ширина кнопки
    assert "@container stage (max-width:374px) { .pb-card { --px: 0.95rem; }" in html and "@container stage (max-width:374px) { .cs-q { gap: 0.4rem; padding-left: 1rem; } }" in html
    assert "pb-go" not in fp and "inn.style.zoom" not in fp, "кнопка не ужимается"
    # доля --pq — наименьшая подходящая: с запасом вниз, потом вверх по 0,05
    assert "q -= 0.05" in fp and "q += 0.05" in fp
    # --pq сужает только отступы и кегль чисел; 0 — как было
    for rule in ("#pricing .kicker { margin-bottom: calc(0.7rem - 0.25rem * var(--pq, 0)); }", ".pr-split { gap: calc(1rem - 0.45rem * var(--pq, 0)); }",
                 "#cv .pr-split > .cta-v { margin-top: calc(0.4rem - 0.35rem * var(--pq, 0)); }", ".pb-card { --nf: calc(48px - 6px * var(--pq, 0));",
                 ".pb-sw { height: calc(48px - 4px * var(--pq, 0)); }"):
        assert rule in html, rule
    # кнопка переезжает: компьютер — под заголовком, телефон — под рамкой (у лендинга ИИ-стратегии это место — .cta-u)
    assert "var a = $('#pb-go'), v = $('#pricing .cta-v, #pricing .cta-u'), h = $('#pricing .cta-s');" in html
    assert "var to = CV().m ? v : h; if (a.parentNode !== to) to.appendChild(a);" in html
    fo = html[html.index("  function fitOne() {"):html.index("  function fitPricing() {")]
    assert "    fitPricing();\n  }" in fo, "после кеглей заголовков — заново"
    assert ("new ResizeObserver(function () { cancelAnimationFrame(prRaf); prRaf = requestAnimationFrame(fitPricing); }).observe($('#pricing .pb-card'));") in html
    assert "#pricing .frame > .inner { margin-top: 0; }" in html
    assert "@container stage (max-width:767px) and (max-height:700px) { #pricing .kicker { display: none; } }" in html, "невысокий телефон — без надзаголовка"


def test_maturity_scale_clears_the_bubble():
    """FR-SITE280 (владелец 07.12: «финально проверь что на всех любых размерах все ок отображается»). Диагностика на компьютере:
    радар стоит по середине высоты (FR-SITE264), но на невысоком окне (1024×600…1280×720, 1366×657, телефон боком) правый край шкалы
    уровней и подпись под ней уходили под кружок справа внизу — на 1024×640 на 43 px шкалы и 41 px подписи. Теперь шкала и подпись (каждая
    из пяти — по своему тексту) держат от кольца кружка 8 px, как кнопки: радар левее ровно на нужное, не ближе отступа колонок к тексту;
    не хватило — рисунок ниже ростом (группа остаётся по середине, не ниже 240 px); остаток — вверх, не выше шапки. Так же — радар
    лендинга ИИ-стратегии (экран без .vt). На 1180×820, 1280×800, 1366×768, 1440×900, 1920×1080 ничего не меняется."""
    html = _html()
    f = html[html.index("  function radClear("):]
    f = f[:f.index("\n  }\n") + 4]
    assert "R = b.width / 2 + RINGP + 8" in f, "8 px до кольца, как у кнопок (FR-SITE232)"
    assert "$$('.lvbar span, .rd-cap span', vis)" in f and "g.selectNodeContents(e)" in f, "шкала и каждая подпись — по тексту"
    assert "var p = frOff(e, fr)" in f, "по раскладке: экран у соседних слайдов сдвинут анимацией смены"
    assert "if ((nx - cx) * (nx - cx) + (ny - cy) * (ny - cy) >= R * R) return;" in f, "двигаем только то, что заходит в круг"
    assert "u = h ? ny - cy : nx - cx; u = Math.sqrt(R * R - u * u);" in f
    i1, i2, i3 = f.index("vis.style.left ="), f.index("rd.style.maxHeight ="), f.index("vis.style.top =")
    assert i1 < i2 < i3, "левее → ниже ростом → вверх"
    assert "(frOff(txt, fr).x + txt.offsetWidth + (parseFloat(getComputedStyle(vis.parentNode).columnGap) || 0))" in f, \
        "левее — не ближе отступа колонок к тексту"
    assert "if (rh - 2 * n > 240) rd.style.maxHeight = Math.floor(rh - 2 * n) + 'px'; else if (rh > 240) rd.style.maxHeight = '240px';" in f
    assert "rd.offsetHeight" not in f and "rd.parentNode.offsetWidth / rw" in f, "у SVG нет offsetHeight — высота по рамке"
    assert "frOff(vis, fr).y - (hdr + 14)" in f, "вверх — не выше шапки"
    # вызовы: главная (.vt — вместе со сценами пути) и лендинг ИИ-стратегии (без .vt)
    # ред. 29.12 (FR-SITE346): колонка у всех блоков одна, поэтому сначала сдвигаются все рисунки, потом радар уходит от кружка
    assert "list.forEach(function (a) { if (path.indexOf(a) < 0) radClear(a[2]); });" in html
    assert ("deskCenter(sp, txt, vis, vb0); }\n        /* радар лендинга ИИ-стратегии (экран без .vt) — так же: шкала и подпись не под "
            "кружком (FR-SITE280) */\n        radClear(vis);\n        return;") in html
    # перед каждой раскладкой высота радара — из стилей, сдвиги рисунка сброшены
    assert "if (rd) { rd.style.maxHeight = '';" in html and "vis.style.left = ''; vis.style.top = '';" in html
    # модель: 1024×640 — кружок 170 в (830, 446), шкала 532…952 × 480…484, самая длинная подпись («ИИ используют точечно, без системы»)
    # 615…869 × 495…512, до текста слева — 13 px
    import math

    def need(q, h, cx, cy, R):
        x1, x2, y1, y2 = q
        nx, ny = max(x1, min(cx, x2)), max(y1, min(cy, y2))
        if (nx - cx) ** 2 + (ny - cy) ** 2 >= R * R:
            return 0
        u = ny - cy if h else nx - cx
        u = math.sqrt(R * R - u * u)
        return x2 - (cx - u) if h else y2 - (cy - u)

    def sh(q, dx=0, dy=0):
        return (q[0] - dx, q[1] - dx, q[2] - dy, q[3] - dy)
    c = dict(cx=915, cy=531, R=85 + 5 + 8)
    bar, cap = (532, 952, 480, 484), (615, 869, 495, 512)
    assert round(max(need(bar, True, **c), need(cap, True, **c))) == 123, "левее нужно 123 px, а места — 13"
    assert round(max(need(sh(bar, 13), False, **c), need(sh(cap, 13), False, **c))) == 59, "после сдвига на 13 — выше на 59"
    # радар 254 → 240 (не ниже): группа по середине, её низ выше на 7; остаток — 53 px вверх, и шкала с подписью свободны
    assert all(need(sh(q, 13, 7 + 53), False, **c) <= 0 for q in (bar, cap))
    assert need(sh(cap, 13, 7 + 52), False, **c) > 0, "ровно на нужное"
    # 1440×900: кружок 196 в (1222, 682), шкала 785…1205 × 653…657, подпись 867…1122 × 668…685 — свободны: всё как было (FR-SITE264)
    c2 = dict(cx=1320, cy=780, R=98 + 5 + 8)
    assert need((785, 1205, 653, 657), True, **c2) == 0 and need((867, 1122, 668, 685), False, **c2) == 0


def test_faq_is_one_list_of_questions():
    """FR-SITE159 → FR-SITE171 → FR-SITE199 (ред. 04.12, вечер). Владелец: «"From AI maturity to a ready plan" — тоже ведь не то: там не
    готовый план, а уже готовые сотрудники и поддержка»; «вопросов пусть 8 максимум будет»; «не мельчи сильно». На компьютере заголовок
    «От ИИ-зрелости до ИИ-сотрудников» слева, вопросы справа (пара .split, как кейсы и цены); восемь вопросов по экранам пути: диагностика
    → маппинг → плейбук → внедрение → поддержка, потом цена, «сами ли», безопасность; вопрос — в одну строку; открыт один ответ за раз.
    ИИ-сотрудники работают в Нейронии, других платформ нет (FR-SITE339); цена — один платёж;
    безопасность — защищённая ИИ-модель. FR-SITE263 (владелец 06.12): заголовок — «От ИИ-диагностики до ИИ-сотрудников» («давай так»);
    в ответе про плейбук срока нет («Готов за срок от нескольких дней до двух недель» — «убери»). FR-SITE331 (владелец 23.12: «мы именно
    ИИ-трансформацию продаём… и месячная подписка уже на Нейроний будет только»): первый вопрос — про ИИ-трансформацию, цена (ред.
    FR-SITE347) — анализ и план один раз по сетке цен. Ред. 31.12 (FR-SITE372, FR-SITE373): Нейроний не назван — платформа для
    ИИ-сотрудников «оплачивается отдельно»; за Андре — «я»: «подключу сам», «я веду весь путь», «установлю закрытый контур»."""
    html = _html()
    assert '<div class="frame"><div class="inner split faq-split">' in html
    assert "@container stage (min-width:1024px) { .faq-split > .fq-r { justify-self: start; width: min(100%, 36rem); } }" in html
    assert ".frame > .inner.faq {" not in html, "одной колонки по центру больше нет"
    assert ".qa summary > span { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }" in html
    faq = html[html.index('<section class="slide" id="faq"'):html.index('<section class="slide scene scene-r" id="start"')]
    assert faq.index('class="fq-l"') < faq.index('class="fq-r"'), "заголовок слева, вопросы справа"
    assert "data-tab" not in html and ".faq .tabs" not in html and "'ft." not in html and 'class="tabs' not in faq
    assert '<span class="l">От <span class="go">ИИ-диагностики</span></span><span class="l">до <span class="pv nw">ИИ-сотрудников</span></span>' in faq
    assert """'s9.h': '<span class="l">From <span class="go">AI assessment</span></span><span class="l">to <span class="pv nw">AI employees</span></span>'""" in html
    assert "ИИ-зрелости</span></span><span class=\"l\">до" not in html and "AI maturity</span></span><span class=\"l\">to" not in html
    for gone in ("нескольких дней", "двух недель", "a few days", "two weeks"):
        assert gone not in html, ("срока плейбука в FAQ нет", gone)
    # дальше сверяются слова ответов: обёртка .nw («ИИ-сотрудники» не рвутся по дефису, FR-SITE331) — не текст
    faq = re.sub(r'<span class="nw">([^<]*)</span>', r"\1", faq)
    assert "каких ИИ-сотрудников подключить и в каком порядке. Первый процесс — бесплатно.</p>" in faq   # FR-SITE322
    assert "which AI employees to add and in what order. Your first process is free.\"," in html
    assert "готового плана</span>" not in html and "a ready plan</span>" not in html
    qs = re.findall(r'data-i18n="fq\.(q\d)">([^<]+)<', faq)
    assert [q for q, _ in qs] == ["q%d" % i for i in range(1, 9)], qs
    # вопросы — про ИИ-трансформацию и ИИ-сотрудников (FR-SITE313, FR-SITE331; раньше — по экранам пути, FR-SITE237)
    assert [q for _, q in qs] == FAQ_RU
    assert faq.count("<details") == 8 and "fq.q9" not in html and "'fq.g1'" not in html and "'fq.s1'" not in html
    en = re.findall(r"'fq\.(q\d)': \"([^\"]+)\"", html)
    assert [q for q, _ in en] == ["q%d" % i for i in range(1, 9)] and all(("'fa.%s': \"" % q) in html for q, _ in en)
    assert [q for _, q in en] == FAQ_EN
    for q in [q for _, q in qs] + [q for _, q in en]:
        assert len(q) <= 34, q
    # диагностика — бесплатно; работают в Нейронии (FR-SITE339, владелец 26.12: «не будем для нейрония клод кода и тд выводить»)
    # ред. FR-SITE317: дообучение — на экране «Сопровождение» («ИИ-сотрудники учатся на ваших данных»), в ответе — срок и каналы
    assert "С бесплатной диагностики ИИ-зрелости" in faq and "карта процессов «как есть»" in faq
    flat = faq.replace("\xa0", " ").replace("&nbsp;", " ")
    assert "Включаете их одной кнопкой и подключаете к своим системам — они уже готовы к работе. Пишут вам в Telegram, Slack или на почту. Нужна помощь — подключу сам." in flat
    assert "You switch them on in one click and connect your systems: they come ready to work." in html and "I’ll set them up myself." in html
    assert "Я веду весь путь — от первого интервью до запуска." in flat and "I guide you the whole way, from the first interview to launch." in html
    assert "Установлю закрытый контур." in flat and "I’ll set up a private deployment." in html
    assert "ChatGPT" not in faq and "Claude" not in faq and "n8n" not in faq and "Pick a platform" not in html and "With the free AI maturity assessment" in html
    # цена — разовая часть по числу сотрудников, та же сетка, что в ценах (FR-SITE329), и месячная — от первой ступени (FR-SITE343)
    # цена и её размер — одной связкой из неразрывных пробелов: строка рвётся только по запятым, а не «до 10 — / $99»
    nb = lambda t: t.replace(" ", "\xa0")
    assert "Анализ и\xa0план\xa0— один раз за\xa0всю компанию: " + ", ".join(map(nb, ("соло — $19", "до 10 человек — $99", "до 50 — $490", "до 100 — $890", "до 250 — $1 990"))) in faq
    assert "Analysis and plan, one-time for the whole company: " + ", ".join(map(nb, ("$19 solo", "$99 up to 10 people", "$490 up to 50", "$890 up to 100", "$1,990 up to 250"))) in html
    assert "ИИ-навыков" not in re.sub(r"<!--.*?-->", " ", faq, flags=re.S) and "AI skills" not in html
    # первый процесс — бесплатно: в ответе «С чего начать?», и только в нём (FR-SITE322; в ответе про цену был бы повтор)
    assert faq.count("Первый процесс — бесплатно") == 1 and html.count("first process is free") == 1
    assert "закрытой ИИ-модели" not in html and "closed AI model" not in html
    # строки под заголовком нет (FR-SITE229; владелец 06.12: «@Веду весь путь — от интервью до поддержки@ - убери»): под заголовком —
    # сразу кнопка (компьютер), на телефоне — список
    assert 'data-i18n="s9.p"' not in html and "'s9.p'" not in html and "Веду весь путь" not in html and "I lead the way" not in html   # ответ «Я веду весь путь» — не строка под заголовком
    assert '<p class="lede' not in faq
    assert "ИИ ОС" not in re.sub(r"<!--.*?-->", " ", faq, flags=re.S) and "How much is AI OS?" not in html and "$1 330" not in faq
    assert "Can we do it all ourselves?" in html and "онсультант" not in faq
    assert ("$$('.qa').forEach(function (qa) { qa.addEventListener('toggle', function (e) { var d = e.target; if (!d.open) return; "
            "$$('details', qa).forEach(function (o) { if (o !== d) o.open = false; }); }, true); });") in html, "открыт один ответ"


def test_render_faq_answers_fit_small_phones():
    """NFR-SITE117, FR-SITE331 в Chromium: на самых низких телефонах каждый из восьми ответов раскрывается без прокрутки — по-русски и
    по-английски. Правка 23.12 сделала английский «How do they start working?» на строку длиннее, и на 360×640 рамка листалась на 8 px;
    длина в знаках (≤ 240) этого не ловила."""
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import partners_check as C
    if not os.path.exists(C.CHROMIUM):
        _skip("нет Chromium: " + C.CHROMIUM)
    base, _b2, _s, _sub, stop = C.servers()
    browser = C.launch(C.playwright())
    try:
        for size in ((320, 568), (360, 640)):
            for lang in ("ru", "en"):
                ctx, pg = C.new_page(browser, size, lang=lang, touch=True)
                pg.goto(base + "/?lang=%s#faq" % lang, wait_until="load")
                pg.wait_for_function("document.querySelector('.slide.on') && document.querySelector('.slide.on').id === 'faq'")
                pg.wait_for_timeout(700)
                over = pg.evaluate("""async () => {
                  const f = document.querySelector('#faq .frame'), ds = [...document.querySelectorAll('#faq details')].filter(d => d.querySelector('[data-i18n]')), out = [];
                  for (const d of ds) { d.querySelector('summary').click(); await new Promise(r => setTimeout(r, 380)); out.push(f.scrollHeight - f.clientHeight); }
                  return out; }""")
                assert len(over) == 8 and max(over) <= 1, (size, lang, "экран FAQ листается, px по вопросам", over)
                ctx.close()
    finally:
        browser.close()
        stop()


def test_render_faq_answer_is_never_under_the_face():
    """FR-SITE376 в Chromium. Прогон 31.12: на телефоне раскрытый ответ уходил вниз, а кружок ложился на его слова и на кнопку. Теперь: список
    закрыт или раскрыт любой из восьми ответов — ни слова вопроса, ответа и кнопки под кружком нет, экран не листается, кнопка и заголовок не
    сдвинулись ни на пиксель; ответ, которому тесно, — на экране один, закрыли — вернулись все вопросы."""
    js = r"""const W = ms => new Promise(r => setTimeout(r, ms)), Q = q => document.querySelector(q), B = e => e.getBoundingClientRect(), bad = [], D = [...document.querySelectorAll('#faq-qa details')], f = Q('#faq .frame'), at = [];
      const h = B(Q('#head')), R = h.width / 2, cx = h.left + R, cy = h.top + R, see = () => D.filter(d => d.offsetHeight).length;
      const words = (e, n) => { const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); while (w.nextNode()) { if (!w.currentNode.data.trim()) continue; const g = document.createRange(); g.selectNodeContents(w.currentNode);
        [...g.getClientRects()].forEach(r => { if (r.width && Math.hypot(Math.max(r.left, Math.min(cx, r.right)) - cx, Math.max(r.top + r.height * 0.18, Math.min(cy, r.bottom - r.height * 0.18)) - cy) < R) bad.push(n + ' под кружком «' + w.currentNode.data.trim().slice(0, 20) + '»'); }); } };
      if (D.length !== 8) bad.push('вопросов ' + D.length);
      for (let q = -1; q < 8; q++) { if (q >= 0) D[q].querySelector('summary').click(); await W(q < 0 ? 60 : 420); const b = Q('#faq .cta-v .btn'), n = 'вопрос ' + (q + 1), A = q < 0 ? null : D[q].querySelector('p'), t = B(b), hd = B(Q('#faq .h2')); at.push([t.left, t.top, t.width, hd.top].map(Math.round).join());
        if (A && !D[q].open) bad.push(n + ' не раскрылся'); D.forEach(d => { if (d.offsetHeight) words(d.querySelector('summary'), n); }); if (A) { words(A, n); if (B(A).bottom > t.top + 1) bad.push(n + ': ответ на кнопке'); } words(b, n + ', кнопка');
        if (f.scrollHeight - f.clientHeight > 1) bad.push(n + ': экран листается'); if (t.bottom > innerHeight - 4) bad.push(n + ': кнопка ниже экрана');
        if (A && Q('#faq-qa').classList.contains('solo') && see() !== 1) bad.push(n + ': на экране вопросов ' + see());
        if (A) { D[q].querySelector('summary').click(); await W(380); if (see() !== 8 || document.querySelector('#faq-qa details[open]')) bad.push(n + ': закрыли, а список не вернулся'); } }
      if (new Set(at).size > 1) bad.push('кнопка или заголовок сдвинулись: ' + [...new Set(at)].join(' / ')); return bad;"""
    jobs = [((lang, size), size, lang, True, False, "/#faq", js) for lang in ("ru", "en") for size in ((390, 664), (390, 844), (360, 640), (375, 667), (320, 568), (412, 785))]
    for key, got in _at_once(jobs):
        assert got == [], (key, got if not isinstance(got, list) else got[:6])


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
    assert "@container stage (max-width:767px) and (max-height:700px) { #faq .qa summary { padding: var(--qp, 0.72rem) 0; line-height: 1.3; } }" in html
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
    # владелец 03.12: «Scale your business (скейл белые, остальное оранж,) your headcount — фиолетов»; 06.12 (FR-SITE263): «"роста
    # штата" — фиолет» — фиолетовые оба слова, «без» белое
    assert 'data-i18n="s10.l1">Масштабируйте <span class="go">бизнес</span></span>' in start and "без <span class=\"pv\">роста штата</span>" in start
    assert "'s10.l1': 'Scale <span class=\"go\">your business</span><span class=\"hc\">,</span>', 's10.l2': 'not <span class=\"pv\">your headcount</span>'" in html
    assert 'data-i18n="s10.cta">Начать <span class="pv">ИИ-трансформацию</span>' in start   # ред. 23.12 (FR-SITE328)
    assert "'s10.cta': 'Start <span class=\"pv\">AI transformation</span>'" in html
    assert 'id="path"' not in html and 'id="pth"' not in html
    assert 'href="/privacy/ru/"' in start and 'href="/terms/ru/"' in start and 'class="legal st-legal"' in start
    assert "Антрополит" not in html


def test_final_legal_order_on_phone():
    """FR-SITE239 (владелец 06.12: «в самом низу 2026 © Andre AI Technologies Ltd. И выше политика конфиденциальности, условия
    использования»): на телефоне строка © — последней, своей строкой; разметка и компьютер — как были. Кейсы (FR-SITE238): на телефоне
    у лент нет своего верхнего отступа поверх отступа рисунка."""
    html = _html()
    start = html[html.index('id="start"'):html.index("<!-- page:deck:end -->")]
    assert '<span class="cp">2026 &copy; Andre AI Technologies LTD</span><a href="/privacy/ru/"' in start
    assert "@container stage (max-width:767px) { .legal .cp { order: 1; flex: 0 0 100%; text-align: center; } }" in html
    assert "    #cv .cases-vis .mq { margin-top: 0; }\n  }" in html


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
    cx_css = html[html.index("  /* ===== кейсы: строка поиска на экране"):html.index("  .cx-tail {")]  # с FR-SITE293 окна кейса (.cx-act) нет
    for gone in ("linear-gradient(120deg, rgba(160,113,255", "rgba(255,138,51", "#8854F3, #F97316", "rgba(249,115,22,0.35)", "border-box"):
        assert gone not in cx_css, gone
    assert ".cs-q:focus-within, .cx-q:focus-within { border-color: rgba(255,255,255,0.5); }" in cx_css
    assert "fetch('/assets/cases/' + L + '.json')" in html
    # владелец 02.12 (вечер): «website мы не спрашиваем, просто по задаче — Text your task»; подсказки «например… или mysite.com» нет
    assert "var URLRE = " not in html and "/site?url=" not in html and "cxSite" not in html and 'id="cx-site"' not in html
    # владелец 06.12: «Опишите вашу задачу, должно быть» (FR-SITE238)
    assert html.count('placeholder="Опишите вашу задачу" data-i18n-ph="cs.ph"') == 2 and "'cs.ph': 'Describe your task'," in html
    assert "cs-hint" not in html and "cs.hint" not in html and "mysite" not in html
    # ред. 07.12 (FR-SITE286): база — 1000 сценариев andre-ai-cases; подбор сферы по сайту (classify) ушёл вместе с базой Нейрония
    assert "function classify(text)" not in html and "IND_RAW" not in html and "function stem(w)" in html
    import json
    for lang in ("ru", "en"):
        d = json.loads(_read("assets/cases/%s.json" % lang))
        assert d["v"] == 2 and len(d["cases"]) == 1000 and len(d["segs"]) == 5 and len(d["subs"]) == 100, lang
        c = d["cases"][0]
        assert len(c) == 16 and c[1] in {f[0] for f in d["funcs"]} and isinstance(c[9], list), c
    mq = html[html.index("<!-- cases:mq:start -->"):html.index("<!-- cases:mq:end -->")]
    ids = re.findall(r'data-case="([^"]+)"', mq)
    assert ids and all(ids), "карточки лент открывают свой кейс"


def test_cases_index_matches_the_scenario_base():
    """FR-SITE161, FR-SITE286: индекс, ленты и переводы собраны tools/build_cases.py из базы andre-ai-cases и не разошлись с ней
    (ред. 07.12: прежде — база Нейрония nr-page)."""
    import subprocess
    src = os.path.join(_ROOT, "..", "andre-ai-cases", "facts", "scenarios")
    if not os.path.isdir(src):
        _skip("нет базы сценариев andre-ai-cases рядом")
    r = subprocess.run(["python3", os.path.join(_ROOT, "tools", "build_cases.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    # переводы — по правилам tools/cases/TRANSLATE.md: без кириллицы, те же числа в «было / стало» и заголовке
    r = subprocess.run(["python3", os.path.join(_ROOT, "tools", "cases", "check_en.py"), "all"], capture_output=True, text=True)
    assert r.returncode == 0, "\n".join(l for l in r.stdout.splitlines() if "ERROR" in l)[:2000] + r.stderr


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
    # «ИИ-трансформацию» с 06.12 — только в кнопке (её от переноса держит .btn), в заголовке «Диагностики» его нет (FR-SITE229)
    for word in ("ИИ-сотрудников", "ИИ-сотрудники"):   # FR-SITE312: «ИИ-трансформация» ушла из заголовков
        assert re.search(r'class="[^"]*\bnw\b[^"]*">' + word, html), word


def test_links_follow_the_language():
    """Ссылки переставляются вместе с языком; «Обо мне» на главной больше нет (FR-SITE174)."""
    html = _html()
    diag = _tag(html, 'data-href-en="https://maturity.andre.technology/"')
    assert diag and _attr(diag, "data-href-ru") == "https://maturity.andre.technology/?lang=ru"
    assert 'data-href-en="https://andre.technology/about/"' not in html
    assert "$$('[data-href-ru]')" in html, "ссылки переставляются вместе с языком"


# ── 01.12: правки по голосовому владельца (FR-SITE165…173) ─────────────────

def _vals(s, en):
    """Числа строки «было»/«стало» с учётом разрядов и множителей: «2 500 ₽» = «₽2,500», «350 тыс. ₽» = «₽350k», «1,5 ч» = «1.5 h»."""
    s = s.replace("\u00a0", " ").replace("\u202f", " ")
    s = re.sub(r"(?<=\d),(?=\d{3}\b)", "", s) if en else re.sub(r"(?<=\d) (?=\d{3}\b)", "", s).replace(",", ".")
    mul = {"k": 1e3, "тыс": 1e3, "M": 1e6, "млн": 1e6, "B": 1e9, "млрд": 1e9}
    return sorted(round(float(m.group(1)) * mul.get(m.group(2) or "", 1), 3)
                  for m in re.finditer(r"(\d+(?:\.\d+)?)(?:\s*(k|M|B|тыс|млн|млрд)(?![a-zа-я]))?", s))


def test_cases_are_1000_scenarios_in_ru_and_en():
    """FR-SITE286. Владелец 07.12: кейсы — 1000 сценариев ИИ-трансформации из andre-ai-cases (100 видов бизнеса от соло до крупного ×
    10 процессов) вместо базы Нейрония, «заменить и перевести на EN». В обоих языках — одни и те же 1000 кейсов. Ред. 07.12 вечер
    (владелец: «хрень полная, это нейрослоп, надо просто иконку и тайтл и никаких фильтров и т. д., только поиск»): в списке — значок и
    заголовок, фильтров и счётчика нет. В кейсе — было → стало, как это делают ИИ-агенты, что остаётся человеку, как было, и подпись:
    компания — собирательный пример, цифры — оценка. Ссылок в Нейроний из кейсов нет."""
    import json, shutil, subprocess
    html = _html()
    ru, en = (json.loads(_read("assets/cases/%s.json" % l)) for l in ("ru", "en"))
    assert [c[0] for c in ru["cases"]] == [c[0] for c in en["cases"]], "одни и те же кейсы в том же порядке"
    assert [f[0] for f in ru["funcs"]] == [f[0] for f in en["funcs"]] and [g[0] for g in ru["segs"]] == ["s", "m", "sm", "md", "lg"]
    assert sorted(ru["subs"]) == sorted(en["subs"])
    cyr = re.compile("[А-Яа-яЁё]")
    segs = {}
    for r, e in zip(ru["cases"], en["cases"]):
        sub = r[0].split("-")[0]
        segs[re.sub(r"\d", "", sub)] = segs.get(re.sub(r"\d", "", sub), 0) + 1
        assert sub in ru["subs"] and r[1] == e[1] and r[14] == e[14] in ("↓", "↑"), r[0]
        assert r[2].startswith("Как ") and e[2].startswith("How "), (r[2], e[2])
        assert all(x for x in r[2:14] + e[2:14]) and len(r[9]) == len(e[9]) >= 2, r[0]
        assert not cyr.search(json.dumps(e, ensure_ascii=False)), e
        # числа «было» и «стало» переведены без потерь
        assert _vals(r[12], False) == _vals(e[12], True) and _vals(r[13], False) == _vals(e[13], True), (r[12], e[12], r[13], e[13])
    assert segs == {"s": 200, "m": 200, "sm": 200, "md": 200, "lg": 200}, segs
    assert not any(cyr.search(v[0] + v[1]) for v in en["subs"].values())
    assert [c[0].split("-")[0] for c in ru["cases"][:5]] == ["s01", "m01", "sm01", "md01", "lg01"], "без запроса — разные бизнесы вперемешку"
    # переводы лежат в репозитории, у каждого — отпечаток русского текста (по нему --check видит устаревшие)
    tr = sorted(os.listdir(os.path.join(_ROOT, "tools", "cases", "en")))
    assert len(tr) == 100
    for f in tr[:3]:
        t = json.loads(_read("tools/cases/en/" + f))
        assert re.fullmatch(r"[0-9a-f]{10}", t["sub"]["ru"]) and all(re.fullmatch(r"[0-9a-f]{10}", x["ru"]) for x in t["items"]), f
    # экран: только поиск, карточка — картинка сценария и заголовок (FR-SITE290, владелец 10.12: «без описаний, только тайтлы и
    # картинка»); кейс
    # (с FR-SITE293 короткого кейса в окне нет — карточка ведёт на страницу кейса со схемой)
    cx = html[html.index('<div class="cx" id="cx"'):html.index('<!-- «Написать Андрею»')]
    js = html[html.index("/* ---------- кейсы: своя задача"):html.index("/* ---------- меню и ссылки")]
    for gone in ('class="cx-f"', "cx-g", "cxFilters", "data-seg", "data-fn", "cx-tag", "cx-kv", "P.found", "P.top"):
        assert gone not in cx + js, gone
    assert ("b.innerHTML = '<img src=\"/assets/cases/thumb/' + c[0] + '.jpg\" alt=\"\" width=\"640\" height=\"360\" loading=\"lazy\" "
            "decoding=\"async\"><b></b>'; b.lastChild.textContent = c[2];") in js
    assert "$('#cx-n').textContent = '';" in js and ".cx-n:empty { display: none; }" in html, "счётчика над списком нет"
    assert ".cx-it::before { content: \"\"; position: absolute; right: 0.95rem; bottom: 1rem;" in html, "стрелка — карточку можно нажать"
    assert "neuronium" not in js and not re.search(r"cx-emp\b", html) and "cx-steps" not in html
    assert "b.href = cxPage(c[0]); b.className = 'cx-it';" in js and '<article class="cx-case"' not in html, "карточка — ссылка на страницу кейса"
    # ред. 13.12 (FR-SITE305, владелец: «"компания — собирательный пример, цифры — оценка" — эти все подписи убрать надо»)
    assert "собирательн" not in html and "composite example" not in html
    assert "else if (ASK) cxLoad().then(function (d) { var c = d.byId[ASK]; openMsg(c ? TXT[state.lang].cs.ask(c[2]) : ''); });" in js, \
        "«Обсудить такой процесс» со страницы кейса — письмо Андрею"
    # поиск в node: по виду бизнеса и по задаче — на обоих языках
    node = shutil.which("node")
    if not node:
        _skip("нет node — поиск кейсов не проверен")
    fns = js[js.index("  function norm(s)"):js.index("  function cxPage(id)")]
    probe = fns + """
    var fs = require('fs'), out = {};
    function find(L, q) { var d = JSON.parse(fs.readFileSync('assets/cases/' + L + '.json', 'utf8')); if (!d.byId) cxIndex(d);
      var qs = words(q), W = weights(d, qs);
      return d.cases.map(function (c) { return [score(c, qs, W), c[0]]; }).filter(function (x) { return x[0] > 0; })
        .sort(function (a, b) { return b[0] - a[0]; }).slice(0, 5).map(function (x) { return x[1]; }); }
    out.ru1 = find('ru', 'стоматология неявки'); out.ru2 = find('ru', 'кофейня'); out.en1 = find('en', 'dental no-shows'); out.en2 = find('en', 'coffee shop');
    out.ru3 = find('ru', 'стоматология запись пациентов');
    var S = {}; new Function('window', fs.readFileSync('assets/cases/sem.js', 'utf8'))(S); S = S.caseSem;
    out.blend = [S.blend(['a', 'b'], {}, { a: 0.7, b: 0.68 }), S.blend(['a', 'b'], {}, { a: 0.7, b: 0.68 }, { b: 0.8 }), S.blend(['a', 'b'], {}, { a: 0.7, b: 0.6 }, { b: 1 })];
    console.log(JSON.stringify(out));"""
    r = subprocess.run([node, "-e", probe], capture_output=True, text=True, timeout=60, cwd=_ROOT)
    assert r.returncode == 0, r.stderr
    got = json.loads(r.stdout)
    for k in ("ru1", "en1"):
        # стоматология: кабинет (m09), медцентр (sm05), сеть клиник (md01), федеральная сеть (lg08)
        assert got[k] and got[k][0].split("-")[0] in ("m09", "sm05", "md01", "lg08"), (k, got[k])
    for k in ("ru2", "en2"):
        assert got[k] and got[k][0].split("-")[0] in ("m14", "md02"), (k, got[k])  # кофейня; сеть кафе и кофеен
    # ред. 29.12 (персона Ольга): назвал свой бизнес — первым кейс из него, а не из соседнего (гинекология в том же подсегменте)
    co = {c[0]: c[4].lower() for c in ru["cases"]}
    assert "стоматолог" in co[got["ru3"][0]], [(x, co[x]) for x in got["ru3"]]
    # по смыслу — так же: при близком косинусе свой бизнес выше, при далёком — нет
    assert got["blend"] == [["a", "b"], ["b", "a"], ["a", "b"]], got["blend"]


def test_case_pages_for_search_engines():
    """FR-SITE287 (владелец 07.12: «как сделать, чтобы эти все кейсы индексировались»): у каждого из 1000 кейсов — статическая страница
    на двух языках с полным текстом, своим title, описанием, canonical и hreflang; оглавления ссылаются на все кейсы; карта сайта и
    robots.txt; ленты и карточки главной — ссылки на страницы кейсов."""
    import shutil
    import subprocess
    r = subprocess.run(["python3", os.path.join(_ROOT, "tools", "build_case_pages.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    site = "https://andre.technology"
    robots = _read("robots.txt")
    assert "Sitemap: %s/sitemap.xml" % site in robots and "User-agent: *" in robots
    for need in ("/assets/", "/cases/", "/about/", "/ai-strategy/"):
        assert "Disallow: %s" % need not in robots, need
    near = json.loads(_read("tools/case-search/near.json"))["near"]
    locs = re.findall(r"<loc>([^<]+)</loc>", _read("sitemap.xml"))
    assert len(locs) == len(set(locs)) and locs[0] == site + "/", "карта без повторов, первой — главная"
    for u in locs:
        rel = u[len(site):].strip("/")
        assert u.startswith(site + "/") and u.endswith("/") and os.path.exists(os.path.join(_ROOT, rel, "index.html")), u
    for lang, base in (("ru", "/cases/ru/"), ("en", "/cases/")):
        d = json.loads(_read("assets/cases/%s.json" % lang))
        hub = _read(base.strip("/") + "/index.html")
        assert '<link rel="canonical" href="%s%s">' % (site, base) in hub and "<html lang=\"%s\">" % lang in hub
        hrefs = set(re.findall(r'<a href="(%s[a-z]{1,2}\d\d-\d\d/)">' % re.escape(base), hub))
        assert hrefs == {base + c[0] + "/" for c in d["cases"]}, "оглавление ссылается на каждый кейс"
        assert sum(1 for u in locs if re.fullmatch(re.escape(site + base) + r"[a-z]{1,2}\d\d-\d\d/", u)) == 1000, lang
        assert 'id="cq" name="q" type="search"' in hub and '<script src="/cases/cases.js" defer></script>' in hub, "сверху — поиск по кейсам"
        for c in d["cases"][::97] + [d["cases"][-1]]:
            p = _read((base + c[0]).strip("/") + "/index.html")
            other = ("/cases/" if lang == "ru" else "/cases/ru/") + c[0] + "/"
            assert '<link rel="canonical" href="%s%s%s/">' % (site, base, c[0]) in p, c[0]
            assert ('<link rel="alternate" hreflang="%s" href="%s%s">' % ("en" if lang == "ru" else "ru", site, other)) in p, c[0]
            assert "<html lang=\"%s\">" % lang in p and '<meta name="robots" content="index, follow' in p
            t = re.search(r"<title>([^<]+)</title>", p).group(1)
            assert t.startswith(html_lib.escape(c[2])), (c[0], t)
            assert '<meta name="description" content="%s">' % html_lib.escape(c[15]) in p, "описание — хук кейса"
            # вид — FR-SITE351…353: заголовок двумя строками, вопрос, компания, шаги «было» и «стало», вывод; всё — текстом в самой странице,
            # без скрипта. Простая страница кейса без пошаговых данных — tests/test_cases.py, test_case_without_flow_keeps_old_page
            plain = lambda h: html_lib.unescape(re.sub(r"<[^>]+>", "", h)).replace("\u00a0", " ")   # noqa: E731
            assert '<main class="st">' in p and plain(re.search(r"<h1[^>]*>(.*?)</h1>", p).group(1)) == plain(c[2]), c[0]
            main = p[p.index("<main"):p.index("</main>")]
            for text in [c[3], c[4], c[5], c[15]]:
                assert plain(text) in plain(main), (c[0], text[:40])
            assert main.count("<h3>") >= 9 and len(plain(main)) > 1500, (c[0], len(plain(main)))
            # «Обсудить такой процесс» — письмо Андрею на главной; на странице кейса его нет (владелец 09.12, FR-SITE288)
            assert "ask=%s#cases" % c[0] not in main, c[0]
            if lang == "en":
                assert not re.search("[А-Яа-яЁё]", main + t), c[0]
            graph = json.loads(re.search(r'<script type="application/ld\+json">(.+?)</script>', p).group(1))["@graph"]
            assert {g["@type"] for g in graph} == {"BreadcrumbList", "Article"} and graph[1]["headline"] == c[2]
            # минимально (владелец 08.12): без крошек, строки «размер · люди · бизнес», ссылок в шапке и подвала; поиск — справа
            # вверху, в шапке, язык — списком (владелец 10.12, FR-SITE291); с FR-SITE296 в шапке — лупа, строка — в окне поиска
            assert 'class="crumbs"' not in p and "<footer" not in p, c[0]
            assert p.index('id="cq-b"') < p.index("</header>") < p.index("<h1") and 'id="lang-m"' in p, "поиск — в шапке"
            assert p.index('id="cso"') < p.index('id="cq"') < p.index("<h1"), "строка поиска — в окне поиска"
            # в конце, перед кнопками, — лента похожих вбок; порядок — по смыслу, посчитан заранее (FR-SITE364; до 29.12 — сначала весь этот бизнес)
            at = main.index('<section class="strip">')
            strip = main[at:main.index("</section>", at)]
            assert at < main.index('<section class="fin in" id="offer">'), "лента — до предложения"
            rel = re.findall(r'<a href="%s([a-z]{1,2}\d\d-\d\d)/">' % re.escape(base), strip)
            assert len(rel) == 24 and len(set(rel)) == 24 and c[0] not in rel, c[0]
            assert rel == near[c[0]].split()[:24], (c[0], "порядок — ближайшие по смыслу", rel[:4])
    # главная: ленты и карточки поиска — ссылки на страницы кейсов; с FR-SITE293 и нажатие ведёт на страницу кейса со схемой
    # (короткого кейса в окне и его ленты похожих больше нет — лента похожих только на странице кейса)
    html = _html()
    mq = html[html.index("<!-- cases:mq:start -->"):html.index("<!-- cases:mq:end -->")]
    for cid, a, b, c in re.findall(r'<a class="mc" href="/cases/ru/([^"/]+)/" data-href-ru="/cases/ru/([^"/]+)/" data-href-en="/cases/([^"/]+)/" data-case="([^"]+)">', mq):
        assert cid == a == b == c and os.path.exists(os.path.join(_ROOT, "cases", cid, "index.html")), cid
    assert mq.count('class="mc"') == len(re.findall(r'class="mc" href="/cases/ru/', mq)) > 0
    assert "function cxPage(id) { return '/cases/' + (state.lang === 'ru' ? 'ru/' : '') + id + '/'; }" in html
    assert "var b = document.createElement('a');\n    b.href = cxPage(c[0]);" in html
    assert "cxPlain" not in html and "cxShow" not in html and "cx-rel" not in html and "cx-who" not in html, "нажатие не перехватывается"
    assert "var ASK = (/[?&]ask=([a-z]{1,2}\\d\\d-\\d\\d|1)(?=&|#|$)/.exec(window.AIT_Q || location.search) || [])[1];" in html


def test_hero_kicker_growth_without_headcount():
    """FR-SITE285. Владелец 07.12: «Рост бизнеса без роста штата — давай на первом главном перед кнопкой выше также небольшим текстом,
    как в других блоках подпись». Над заголовком первого экрана — надпись тем же стилем, что у остальных экранов (.kicker): RU «Рост
    бизнеса без роста штата», EN «Grow your business without growing headcount». От заголовка — на отступ надписи других экранов, а не
    на шаг колонки. На компьютере заголовок и кнопка стоят там же, где без надписи: снизу — запас на её высоту, иначе на невысоком окне
    печать «$100+» наезжает на кнопку. Между заголовком и кнопкой по-прежнему ничего (FR-SITE233)."""
    html = _html()
    hero = html[html.index('id="hero"'):html.index('id="maturity"')]
    txt = hero[hero.index('<div class="hero-txt">'):hero.index('<h1')]
    assert '<p class="kicker st"><span data-i18n="hero.k">Рост бизнеса без роста штата</span></p>' in txt, "надпись — над заголовком"
    assert "'hero.k': 'Grow your business without growing headcount'," in html
    assert ".scene .hero-txt .kicker { margin: 0 0 calc(0.7rem - clamp(0.75rem, 2.1cqh, 1.4rem)); line-height: 20px; }" in html
    assert ("@container stage (min-width:1024px) { .scene .hero-txt .kicker { margin-bottom: calc(clamp(0.8rem, 2cqh, 1.3rem) - "
            "clamp(1.1rem, 2.6cqh, 1.9rem)); }\n    #hero .hero-txt { padding-bottom: calc(20px + clamp(0.8rem, 2cqh, 1.3rem)); } }") in html
    # у последнего экрана надписи нет — там эта мысль и так в заголовке («Масштабируйте бизнес без роста штата»)
    start = html[html.index('id="start"'):html.index('<div class="legal st-legal">')]
    assert 'class="kicker' not in start


def test_hero_has_no_subtitle():
    """FR-SITE165 → FR-SITE233 (владелец 06.12: «вообще убери этим серым фразу … никаких подтайтлов давай не делать»). На первом экране
    под заголовком сразу кнопка: серой строки «Масштабирую бизнес без роста штата» (EN «I scale businesses without growing headcount»)
    нет ни в разметке, ни в словаре; прежней «Помогаю компаниям перейти в новую ИИ-экономику» — тоже. Правила `.hero-sub` остаются —
    ими пользуются подзаголовки собранных страниц /ai-strategy/ и /about/ (у них свой текст)."""
    html = _html()
    hero = html[html.index('id="hero"'):html.index('id="maturity"')]
    assert "hero-sub" not in hero and "hero.sub" not in html and "ИИ-экономику" not in hero
    assert "Масштабирую бизнес без роста штата" not in html and "I scale businesses without growing headcount" not in html
    txt = hero[hero.index('<div class="hero-txt">'):hero.index('<div class="hint"')]
    # ред. 07.12 (FR-SITE285): над заголовком — надпись, как у других экранов; между заголовком и кнопкой — по-прежнему ничего
    assert re.findall(r'<(h1|p|a)\b', txt) == ["p", "h1", "a"], "надпись, заголовок и кнопка — между заголовком и кнопкой ничего"
    # ред. 29.12 (FR-SITE356): кнопка одна, «Узнать больше» — строкой под ней и без стрелки, а не второй кнопкой рядом
    assert '<div class="hero-b st d2"><a class="btn cta-s" href="https://strategy.andre.technology/?pkg=interview' in txt
    assert txt.count("<button") == 1 and '<button type="button" class="link" data-more="hero" aria-haspopup="dialog"><span data-i18n="more">Узнать больше</span></button></div>' in txt
    assert "  .hero-sub { margin: 0;" in html and ".hero-sub.pb-sub" in _read("ai-strategy/index.html") and ".hero-sub.cv-sub" in _read("about/index.html")


def test_nowhere_does_the_site_say_how_long_the_assessment_takes():
    """FR-SITE369. Владелец 30.12 про строку «Точный индекс — за 30 минут» над кнопкой окна диагностики: «про 30 минут ничего не пиши…
    Другое что-нибудь сделай». Полчаса — это цена, а не польза: ни на одной странице, ни в текстах для роликов, ни в записанных роликах
    времени диагностики нет. Пробелы сводятся к обычным: строку в окне простой поиск не видел из-за неразрывного пробела."""
    rx = re.compile(r"\b30[ -]?(?:минут|мин\b|minute|min\b)|полчаса|half an hour|half-hour|тридцат\w* минут|thirty[ -]minute", re.I)
    home = _html()
    # ленты кейсов — не про диагностику: там «за 30 минут вместо 4 часов» — это результат
    for a, b in (("<!-- cases:mq:start -->", "<!-- cases:mq:end -->"), ("/* cases:mq-en:start */", "/* cases:mq-en:end */")):
        home = home[:home.index(a)] + home[home.index(b):]
    texts = {"index.html": home}
    for rel in ("about/index.html", "about/ru/index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html", "partners/index.html", "privacy/index.html",
                "privacy/ru/index.html", "terms/index.html", "terms/ru/index.html", "tools/build_pages.py", "VIDEO-SCRIPTS.md"):
        texts[rel] = _read(rel)
    for lang in ("ru", "en"):
        for f in sorted(os.listdir(os.path.join(_ROOT, "assets/heads", lang))):
            if f.endswith(".srt"):
                texts["%s/%s" % (lang, f)] = _read("assets/heads/%s/%s" % (lang, f))
    for rel, t in texts.items():
        t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
        t = re.sub(r"&nbsp;|\\u00a0|[\u00a0\u202f\u2009]", " ", t)
        assert not rx.search(t), (rel, t[max(0, rx.search(t).start() - 60):rx.search(t).end() + 30])
    # вместо времени — что человек получит и что звонков нет
    flat = home.replace("\u00a0", " ").replace("&nbsp;", " ")
    assert "ИИ-зрелости</span>: 35 вопросов. Дальше — интервью с командой" in flat and "maturity assessment: 35 questions. Then team interviews" in flat
    assert "'С ней плейбук точнее. Онлайн, без звонков.'" in flat and "'It makes the playbook sharper. Online, no calls.'" in flat
    pb = {k: _read("ai-strategy/%sindex.html" % k).replace("&nbsp;", " ") for k in ("", "ru/")}
    assert "Онлайн, без звонков — и вы знаете, с чего начать<" in pb["ru/"] and "Online, no calls — and you know where to start<" in pb[""]


def test_maturity_starts_with_where_to_begin_and_a_continuous_bar():
    """FR-SITE166 (ред. 05.12 — FR-SITE216; ред. 06.12 — FR-SITE229). Заголовок говорит, что сделать и что получить: «Ответьте на 35
    вопросов и узнайте, с чего начать» (владелец 06.12 про «С чего начать ИИ-трансформацию»: «мне не нравится непонятно зачем»); кнопка —
    та же «Начать ИИ-трансформацию» (владелец: «и эта кнопка везде до последнего!»), слова «бесплатно» на блоке нет (02.12: «free убери с
    того блока»); подзаголовка нет (владелец 04.12, ночь: убрать строки «Готов ли…» и другие подзаголовки над сценами); шкала уровней —
    без белого кружка: светящиеся отрезки заливаются по времени непрерывно, как лента прогресса внизу."""
    html = _html()
    mat = html[html.index('id="maturity"'):html.index('id="mapping"')]
    # владелец 02.12 (вечер): «"Where to start AI Transformation" — не вопрос», «business is AI-ready», «free убери с того блока»;
    # 06.12: «непонятно зачем» — заголовок называет действие (35 вопросов) и результат (с чего начать)
    assert ('<h2 class="h2 st" data-i18n="s3.h"><span class="l">Ответьте на <span class="pv">35 вопросов</span></span><span class="l">и узнайте, '
            '<span class="go">с чего начать</span></span></h2>') in mat
    assert """'s3.h': '<span class="l">Answer <span class="pv">35 questions</span></span><span class="l">and see <span class="go">where to start</span></span>'""" in html
    assert 'ИИ-трансформацию</span></span></h2>' not in mat and 'Where to <span class="go">start</span>' not in html
    # ред. 14.12 (FR-SITE311): кнопка экрана вела в тест зрелости; ред. 26.12 (FR-SITE338; владелец: «в всплывающем окне кнопка пройти
    # диагностику»): у экрана — «Узнать больше», в тест зрелости ведёт кнопка окна
    btn = '<button type="button" class="btn btn-s" data-more="maturity" aria-haspopup="dialog"><span data-i18n="more">Узнать больше</span>'
    assert mat.count(btn) == 2 and 'data-i18n="s10.cta"' not in mat and "s3.cta" not in html, "«Узнать больше» (компьютер и телефон)"
    assert 'data-i18n="s3.p"' not in mat and "'s3.p'" not in html and "Is your business AI-ready?" not in html, "подзаголовка нет"
    assert "35 вопросов о том" not in mat and '<p class="lede' not in mat
    assert '<span data-i18n="s3.k">Диагностика ИИ-зрелости</span>' in mat and "'s3.k': 'AI maturity assessment'," in html and "бесплатно" not in mat
    assert "как работает компания" not in mat
    assert '<b></b><i></i></div>' not in mat and ".lvbar i {" not in html and "@keyframes lvm" not in html
    assert ".slide.on .lvbar span::after { animation: lvFill 2s linear forwards; animation-delay: calc(var(--k) * 2s); }" in html
    assert "@keyframes lvFill { to { transform: scaleX(1); } }" in html


def _kf_opacity(html, name):
    """Прозрачность по ходу @keyframes name (ключевые точки «0%, 18% { opacity: 1; }») — функция от процента времени."""
    m = re.search(r"@keyframes %s \{ (.*?) \}\n" % name, html)
    assert m, name
    pts = sorted((float(p), float(o)) for ps, o in re.findall(r"((?:\d+%(?:, )?)+) \{ opacity: ([\d.]+); \}", m.group(1))
                 for p in re.findall(r"(\d+)%", ps))

    def op(t):
        for (t0, o0), (t1, o1) in zip(pts, pts[1:]):
            if t0 <= t <= t1:
                return o0 if t1 == t0 else o0 + (o1 - o0) * (t - t0) / (t1 - t0)
        return pts[-1][1]
    return op


def test_maturity_level_captions_change_with_the_level():
    """FR-SITE258 (владелец 06.12, вечер: «и где диагностика где подписи»; раньше про сцены пути: «вот такие все фразы серые и они
    меняются по мере анимации»). Под шкалой уровней диагностики — серая строка: что значит уровень, который сейчас на радаре, простыми
    словами, как в отчёте самой диагностики: «ИИ почти не используется в работе» → «ИИ используют точечно, без системы» → «ИИ работает в
    нескольких отделах» → «Решения опираются на данные и ИИ» → «Процессы выстроены вокруг ИИ» (EN — «AI is barely used at work» → «A few
    people use AI, but there’s no system» → «AI works in several departments» → «Decisions rely on data and AI» → «Processes are built around
    AI»). Строка меняется вместе с названием уровня над радаром — те же 10 с, строка уровня k — с 2k до 2k+2 с; старая гаснет, новая
    проступает, без наложения; к концу остаётся последняя (без движения — сразу она, как и название); при входе на экран — с начала,
    вместе с радаром. Одна строка (не длиннее 44 знаков), как подписи сцен пути: 12,5 px, серым (--tx3), по центру, для глаз (aria-hidden)."""
    html = _html()
    mat = html[html.index('id="maturity"'):html.index('id="mapping"')]
    rad = mat[mat.index('<div class="radar">'):mat.index('<div class="actions st d3 cta-v">')]
    m = re.search(r'<p class="rd-cap" aria-hidden="true">(.*?)</p>', rad)
    assert m, "строка под шкалой уровней"
    assert rad.index('<div class="lvbar"') < rad.index('<p class="rd-cap"'), "строка — под шкалой"
    ru = re.findall(r'<span data-i18n="rc(\d)">([^<]+)</span>', m.group(1))
    assert [k for k, _ in ru] == ["0", "1", "2", "3", "4"] and m.group(1).count("<span") == 5
    assert [t for _, t in ru] == ["ИИ почти не используется в работе", "ИИ используют точечно, без системы", "ИИ работает в нескольких отделах",
                                  "Решения опираются на данные и ИИ", "Процессы выстроены вокруг ИИ"]
    en = [re.search(r"'rc%d': '([^']+)'" % k, html).group(1) for k in range(5)]
    assert en == ["AI is barely used at work", "A few people use AI, but there’s no system", "AI works in several departments",
                  "Decisions rely on data and AI", "Processes are built around AI"]
    for t in [t for _, t in ru] + en:
        assert 10 <= len(t) <= 44 and "<" not in t and "&" not in t, ("одна строка простым текстом", t)
    # вид — как у подписей сцен пути
    assert (".rd-cap { position: relative; height: 1.35em; margin: 0.7rem 0 0; font: 500 12.5px/1.35 var(--fd); color: var(--tx3); "
            "text-align: center; }") in html
    assert ".rd-cap span { position: absolute; left: 0; right: 0; top: 0; white-space: nowrap; opacity: 0; }" in html
    for k in range(1, 6):
        assert ".rd-cap span:nth-child(%d) { animation: rc%d 10s linear both; }" % (k, k) in html
        assert ".lvnow span:nth-child(%d) { animation: n%d 10s linear both; }" % (k, k) in html
    # те же 10 с, что у названия уровня: в окне уровня k видна строка k, и только она; соседние не накладываются
    cap = [_kf_opacity(html, "rc%d" % k) for k in range(1, 6)]
    lvl = [_kf_opacity(html, "n%d" % k) for k in range(1, 6)]
    for i in range(0, 1001):
        t = i / 10
        assert sum(c(t) for c in cap) <= 1.0001, ("строки не накладываются", t)
        k = min(4, int(t // 20))
        if 20 * k + 2.5 <= t <= 20 * k + 17.5:
            assert cap[k](t) == 1 and lvl[k](t) == 1, ("строка — уровня, который сейчас на радаре", t)
    assert cap[4](100) == 1 and all(c(100) == 0 for c in cap[:4]), "к концу — последняя"
    # перезапуск — вместе с названием уровня и радаром
    assert "$$('.lvnow span, .rd-cap span').forEach(function (n) { n.style.animation = 'none'; void n.offsetWidth; n.style.animation = ''; });" in html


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


def test_one_function_button_over_four_scenes():
    """FR-SITE371 (заменяет вкладки FR-SITE193, 200, 210, 259, 267, 275, 327, 337). Владелец 31.12: «мне не нравится что-то типа менеджмент -
    дизайн и прочее - не знаю как это сделать более минималистично но чтобы чел все таки мог выбрать свою функцию». Над каждой из четырёх
    сцен пути — одна кнопка: значок и название выбранной функции; нажал — список всех десяти в две колонки. Выбор общий для четырёх
    экранов; функция сама не переключается (04.12: «Вот не надо, чтобы они переключались»); названия — целиком, без многоточий; кнопка — над
    сценой, серая подпись — под ней (06.12: «подписи анимаций под ними, а выбор смм и тд сверху над анимацией»)."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="mapping"'):html.index('<section class="slide" id="cases"')]
    pick = ('<div class="pbx-pick pk" data-cols="2"><button type="button" class="pk-b"></button><div class="pk-m" aria-label="Функция" '
            'data-i18n-aria="pbxpick" hidden></div></div>')
    assert sec.count(pick) == 4 == html.count('class="pbx-pick') and 'role="radiogroup"' not in sec
    for sc in ("map", "pb", "dp", "pc"):
        part = sec[sec.index('data-sc="%s"' % sc):]
        assert part.index(pick) < part.index('<div class="pbx-stage"') < part.index('<p class="pbx-cap" aria-hidden="true"></p>'), (
            "функция — над сценой, подпись — под ней", sc)
        assert part[part.index(">") + 1:].lstrip().startswith(pick), ("функция — первой в сцене", sc)
    assert html.count("pbxpick: '") == 2 and "pbxpick: 'Функция'" in html and "pbxpick: 'Function'" in html
    data = _pbx()
    assert [d["k"] for d in data] == ["mgmt", "hr", "sales", "support", "smm", "marketing", "analytics", "design", "dev", "eng"]
    assert [d["ru"]["n"] for d in data] == ["Менеджмент", "HR", "Продажи", "Поддержка", "SMM", "Маркетинг", "Аналитика", "Дизайн",
                                            "Разработка", "Инжиниринг"]
    assert [d["en"]["n"] for d in data] == ["Management", "HR", "Sales", "Support", "SMM", "Marketing", "Analytics", "Design",
                                            "Development", "Engineering"]
    assert [d["ic"] for d in data] == ["fa-sitemap", "fa-user-plus", "fa-handshake", "fa-headset", "fa-hashtag", "fa-bullhorn",
                                       "fa-chart-line", "fa-pen-nib", "fa-code", "fa-server"]
    # на кнопке — значок и слово, в списке — все десять; одно и то же у всех четырёх сцен, выбор общий
    assert ("""row = function (d) { return '<i class="fa-solid ' + d.ic + '" aria-hidden="true"></i><span>' + pbxEsc(d[L].n) + '</span>'; };""") in js
    assert "b.innerHTML = row(D) + '<i class=\"fa-solid fa-chevron-down\" aria-hidden=\"true\"></i>'; b.setAttribute('aria-label', ARIA[L].pbxpick + ': ' + D[L].n);" in js
    assert "pkFill(el, PBX.map(function (d, i) { return [i, row(d)]; }), pbxI);" in js, "в списке — все функции"
    assert "$$('.pbx-pick').forEach(function (el) { pkInit(el, function (i) { if (i !== pbxI) pbxPlay(i); }); });" in js
    # ширина кнопки — под самое длинное название: меняется функция — кнопка стоит; место под палец — 44 px (низкий телефон — 40)
    assert ".pbx-pick { width: max-content; margin: 0 auto var(--pkm, 1.5rem); }" in css and ".pbx-pick .pk-b { min-width: 12.4rem; height: 44px;" in css
    assert ".pbx-pick .pk-m { grid-template-columns: repeat(2, 1fr);" in css
    # ::after в сценах — только в правиле «без переходов» (.now, FR-SITE249); слой обучения кольца ушёл с «Поддержкой» (FR-SITE348)
    assert [l.split("{")[0].strip() for l in css.split("\n") if "::after" in l and not l.lstrip().startswith("/*")] == [
        ".pbx.sc.now .pbx-stage *, .pbx.sc.now .pbx-stage *::before, .pbx.sc.now .pbx-stage *::after"]
    assert "ellipsis" not in css, "без многоточий: название — целиком"
    # вкладок и подгонки их кегля больше нет
    for gone in ("pkFit", "pk-col", "--pkf", "pkKey", ".pbx-pick button {", "вкладки десяти функций; выбор"):
        assert gone not in html, gone
    # один вид выбора на всю страницу (.pk): список открыт — стрелки ходят по нему, Esc, Tab и нажатие мимо закрывают; экраны не листаются
    pk = html[html.index("  /* ---------- выбор одной кнопкой (.pk, FR-SITE370, FR-SITE371) ---------- */"):html.index("  /* длинная цена не переносится")]
    assert "b.setAttribute('aria-haspopup', 'menu'); b.setAttribute('aria-expanded', 'false'); m.setAttribute('role', 'menu');" in pk
    assert 'role="menuitemradio" tabindex="-1" data-v="' in pk and "aria-checked=\"' + (r[0] === cur) + '\"" in pk
    assert "if (pkO && !pkO.contains(e.target)) pkShut(); }, true);" in pk and "else if (e.key === 'Tab') pkShut();" in pk
    assert "d = { ArrowDown: c, ArrowUp: -c, ArrowRight: 1, ArrowLeft: -1 }[e.key];" in pk and "e.preventDefault(); e.stopPropagation(); if (d) pkGo(d); else if (e.key === 'Escape') pkShut(true);" in pk
    assert "pkShut();" in html[html.index("  function go("):html.index("  function go(") + 6000], "ушли с экрана — список закрыт"


def test_mapping_draws_the_as_is_map_from_the_interview():
    """FR-SITE194 → FR-SITE201 (владелец 04.12, ночь: «AI Process Mapping»; «Расскажите, как вы работаете»; «компактнее… использовать
    такое, как компоненты»; «должно быть видно, где используются циклы, где ветвление, короче, там, мержи»; «все операции только это
    глаголы… То, что AI как бы фиолетовым, то, что человек оранжевым, то, что система серым»). «Маппинг»: фиолетовая волна голоса, рассказ печатается, слова-действия выделяются цветом
    исполнителя и слетают в карточки. Карточка — один компонент на все сцены: рамка и значок цвета исполнителя, глагол до двух строк.
    Схема «как есть» — в две колонки по одному из трёх рисунков: следом с циклом «нет»; слияние двух систем, ветвление и возврат;
    развилка, слияние и возврат «нет» к началу. Связь — цвета карточки, из которой выходит, рисуется, как только встали обе её
    карточки; ещё не нарисованная связь не видна совсем (без точки); карта собрана — держится, без свечения. Ред. 06.12 (FR-SITE246;
    владелец: «почему где-то „да“ прилипает к карточке там, где стрелки»): все три рисунка — в три ряда, «да» — вбок в своём ряду
    (подпись над линией), у вертикальной связи подпись — посередине промежутка, а не у рамки карточки."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="mapping"'):html.index('<section class="slide sc-s" id="playbook"')]
    # тексты: «ИИ-маппинг процессов» / «AI Process Mapping», не «Систематизация»; «Расскажите, как вы работаете»
    # надзаголовок — понятие прайса (FR-SITE237, владелец 06.12); «маппинг» — в меню и в ответе FAQ, чтобы было понятно, что это
    assert '<p class="kicker st"><span data-i18n="mp.k">ИИ-систематизация бизнеса</span></p>' in sec and "'mp.k': 'AI business process mapping'" in html
    assert "Систематизация" not in sec
    assert ('<h2 class="h2 st" data-i18n="s4.h"><span class="l"><span class="pv">Расскажите</span>, как</span><span class="l">'
            'вы <span class="go">работаете</span></span></h2>') in sec, "FR-SITE234: «вы» белым"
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
    # подписи крупнее — вкладок над сценой нет, место есть (FR-SITE371; владельцу было мелко: «10 px на 1920»)
    assert (".pbx-nd .nm { flex: 1; min-width: 0; font: 600 13.5px/1.25 var(--fd); color: #fff; display: -webkit-box; -webkit-line-clamp: 2; "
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
    # глитча нет (FR-SITE222, заменяет FR-SITE213; владелец 05.12: «Давай все-таки такого глича не будет, просто очень плавный такой
    # переход, без вот таких вот рывков. Вот, везде, где сейчас глич был»): слово плавно доезжает до карточки и гаснет, карточка проявляется
    assert "pbxGl" not in html
    for gone in ("@keyframes pbxGl", ".gl ", "hue-rotate", "clip-path"):
        assert gone not in js + css, ("без глитча", gone)
    assert "pbxLater(function () { r.classList.add('on'); }, 700);" in js
    assert "  var SC = {\n    map: { build: pbxBuild, steps: [pbxS0, pbxS1], end: mapEnd },\n" in js
    # без свечений и подложек; радиальный градиент — только маска кольца ИИ-сотрудника (внутри круг прозрачный, FR-SITE218): у кольца в
    # сборке, у собранного (.full) и у слоя обучения (::after, FR-SITE254), с приставкой -webkit- и без
    assert "box-shadow" not in css and "drop-shadow" not in css, "без свечений и подложек"
    assert css.count("radial-gradient") == 4 and css.count("mask: radial-gradient(farthest-side, transparent calc(100% - var(--rw) - 0.6px)") == 4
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
    # FR-SITE246: у всех трёх — три ряда; «да» — вбок, в своём ряду (подпись над линией, не у рамки карточки в узком промежутке)
    for key in ("T", "M", "F"):
        pts = lay[key]["p"]
        assert max(p[1] for p in pts) == 2, ("три ряда", key)
        yes = [e for e in lay[key]["e"] if len(e) > 2 and e[2] == "y"]
        assert len(yes) == 1 and pts[yes[0][0]][1] == pts[yes[0][1]][1] and pts[yes[0][0]][0] != pts[yes[0][1]][0], ("«да» — вбок", key)
    assert "F: { p: [[0.5, 0], [0, 1], [1, 1], [0, 2], [1, 2]], e: [[0, 1], [0, 2], [1, 3], [2, 3], [3, 4, 'y'], [3, 0, 'n']] }" in js
    # подпись у вертикальной связи — посередине промежутка между карточками; у ступеньки — посередине первого отрезка
    assert "lx = A.x + 7; ly = Math.abs(B.x - A.x) < 1 ? (y1 + y2 + g) / 2 : (y1 + ym) / 2; la = 'l';" in js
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
    """FR-SITE195 → FR-SITE202 → FR-SITE227 (владелец 04.12, вечер: «в туби тоже 4 карточки фиолетовые вместе с другими»; ночь:
    «Плейбук ИИ-трансформации»; «они разлетаются как бы и рождают агента. Они как бы должны наполнять 100%… от них это идет как
    энергия… А агент наполняется фиолетово-оранжевым»; 06.12: «давай слева ИИ сотрудник и справа будут вот навыки и слева от них идут
    пунктиром / и оттуда потом все сделай так чтобы не перемещать ии сотрудника и на одном месте оставалось»; про «ИИ решает задачи, вы
    управляете»: «тоже непонятно» — FR-SITE229). «Плейбук» начинается с карты «Маппинга»; карточки «как есть» группами перетекают в
    четыре карточки «как будет» 2 × 2 — три операции ИИ (фиолетовые) и решение команды (оранжевое) с «да» / «нет» (нет — вернуть ИИ на
    доработку); потом карточки расходятся по сторонам — задача человека налево, задачи ИИ столбиком направо, — посередине, на месте,
    общем для трёх сцен, рождается ИИ-сотрудник (FR-SITE240, FR-SITE247; владелец 06.12: «ИИ сотрудник по середине и для веба то же
    всё это действует»); от каждой карточки к нему бежит пунктир её цвета, кольцо по часовой стрелке от «12 часов» прибавляет
    четверть — 25, 50, 75, 100 %; линии остаются. Без белого прогона и свечений."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="playbook"'):html.index('<section class="slide sc-s" id="deploy"')]
    assert '<p class="kicker st"><span data-i18n="pl.k">Плейбук ИИ-трансформации</span></p>' in sec and "'pl.k': 'AI Transformation Playbook'" in html
    # заголовок — что делает ИИ и что решает команда (FR-SITE229; владелец 06.12 про «ИИ решает задачи, вы управляете»: «тоже
    # непонятно»): «ИИ» — фиолетовым, «команда» — оранжевым, как карточки «как будет» (FR-SITE216)
    # ред. 06.12, ночь (FR-SITE235; владелец: «здесь не команда а что-то другое, т. к. 1 человек тоже может быть юзер»): «человек» —
    # как оранжевая карточка человека; подходит и одному владельцу, и команде
    assert ('<h2 class="h2 st" data-i18n="pl.h"><span class="l">Что делает <span class="pv">ИИ</span>,</span><span class="l">что решает '
            '<span class="go">человек</span></span></h2>') in sec
    assert """'pl.h': '<span class="l">What <span class="pv">AI</span> does,</span><span class="l">what <span class="go">humans</span> decide</span>'""" in html
    assert "решает <span class=\"go\">команда" not in html and "your team</span> decides" not in html
    assert html.count("три задачи ИИ и решение человека рождают ИИ-сотрудника") == 2 and "one human decision add up to an AI employee" in html
    assert "решение команды рождают" not in html and "team decision give birth" not in html
    bare = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    assert "вы управляете" not in bare and "you stay in charge" not in bare
    for part in ('<div class="pbx sc" data-sc="pb" role="group"', '<div class="pbx-flow pbx-ops"></div>', '<div class="pbx-flow pbx-tb"></div>',
                 '<div class="pbx-bot"></div>'):
        assert part in sec, part
    # с «Маппинга» (FR-SITE207): карта «как есть» уже стоит — сразу к «как будет» (k — шаги продолжения)
    assert "    pb: { build: pbxBuild, steps: [pbxA, pbxS2, pbxS3], k: [pbxK, pbxS2, pbxS3], end: pbEnd },\n" in js
    assert "function pbxK() { pbxCap('p0'); return 250; }" in js
    # «как есть» → «как будет» 2 × 2: группа едет к своей карточке и перетекает в неё (подписи гаснут по пути); решение команды — после
    assert "if (tb) tb.innerHTML = pbxMap(pbxGeo(S.W, S.H, LAY.B), L.t, LAY.B.e);" in js
    assert "$$('i, .nm', r).forEach(function (x) { x.animate([{ opacity: 1 }, { opacity: 0 }]" in js
    assert "if (g.length) { tn.classList.add('mg');" in js and "if (!g.length) { t[j] = last + 150;" in js
    assert ".pbx-nd.mg { transform: none; transition: opacity 0.45s ease, left 1s cubic-bezier(0.65,0,0.35,1), top 1s cubic-bezier(0.65,0,0.35,1); }" in css
    # рождение ИИ-сотрудника (FR-SITE227, FR-SITE247): карточки расходятся по сторонам — сначала по высоте, потом вбок (не задевают
    # друг друга), ИИ-сотрудник — на общем месте посередине (agGeo), энергия её цвета — пунктиром к кольцу, четверть за четвертью до 100 %;
    # карточка встаёт на своё место и своего размера (на телефоне — значок над словами, agVt)
    assert "function pbxS3() { return pbxBirth(false); }" in js and "function pbEnd() { pbxBirth(true); }" in js
    assert "tbs = pqa('.pbx-tb .pbx-nd'), g = agGeo(S.W, S.H)," in js
    assert ("    tbs.forEach(function (nd, q) {\n      nd.classList.add('mv'); nd.style.left = fx(g.C[q].x - g.cw / 2) + 'px'; nd.style.top = "
            "fx(g.C[q].y - g.rh / 2) + 'px';\n      nd.style.width = fx(g.cw) + 'px'; nd.style.height = fx(g.rh) + 'px'; "
            "if (g.vt) agVt(nd, now, g.cw); else agFs($('.nm', nd), g.cw - 52);\n    });") in js
    assert (".pbx-nd.mv { transition: opacity 0.45s ease, transform 0.55s cubic-bezier(0.22,1,0.36,1), top 0.7s cubic-bezier(0.65,0,0.35,1), "
            "left 1s cubic-bezier(0.65,0,0.35,1) 0.25s,\n    width 1s cubic-bezier(0.65,0,0.35,1) 0.25s, height 0.7s cubic-bezier(0.65,0,0.35,1); }") in css
    assert "pbxLater(function () { ag.classList.add('on'); }, 950);" in js, "круг вырастает, когда карточки ушли с его места"
    assert """ln += '<path class="pbx-en ' + o[1] + '" d="M' + fx(p.ex) + ' ' + fx(p.ey) + ' L' + fx(p.rx) + ' ' + fx(p.ry) + '" pathLength="100"/>';""" in js
    assert ("pbxLater(function () { pbxPulse(ag); pbxTween(0, 1, 520, function (f) { agQ(ag, q, f); if (q === hq) agHc(ag, f); }); "
            "pc.textContent = Math.round((q + 1) / m * 100) + '%'; }, at + 360);") in js
    assert ("tbs.forEach(function (nd) { nd.classList.add('on'); }); ag.classList.add('on'); agAll(ag); pc.textContent = '100%';") in js, \
        "итог без анимации — собранный ИИ-сотрудник, 100 %"
    # энергия бежит по общим часам: «Установка» собирает этот итог заново — пунктир подхватывается с той же фазы, без рывка (FR-SITE222)
    assert "pbxLater(function () { e.classList.add('on'); pbxPh(e, 700); }, at);" in js
    assert "ens.forEach(function (e) { e.classList.add('on'); pbxPh(e, 700); }); return 0;" in js
    assert "function pbxDl(P, off) { return Math.round((off || 0) - performance.now() % P); }" in js
    assert "function pbxPh(el, P, off) { el.style.animationDelay = pbxDl(P, off) + 'ms'; }" in js
    # заполнился — кольцо горит целиком, значок и проценты белые; внутри круг прозрачный (FR-SITE218); вдох мягкий и плавный, без глитча
    # (FR-SITE222): чуть крупнее и обратно, поверх текущего вида — два вдоха подряд не дёргают друг друга
    assert "pbxLater(function () { ag.classList.add('ok'); ag.classList.add('full'); pbxPulse(ag); }, t0 + (m - 1) * gap + 900);" in js
    assert ("el.animate([{ transform: 'scale(1)' }, { transform: 'scale(1.035)', offset: 0.4 }, { transform: 'scale(1)' }], { duration: 640, "
            "easing: 'cubic-bezier(0.37, 0, 0.63, 1)', composite: 'add' });") in js
    assert ".pbx-ag.full > i, .pbx-ag.full .pc { color: #fff; }" in css
    assert ("""return '<div class="pbx-ag ' + cls + '" style="--ho:' + agHo(L, g) + 'deg;left:' + fx(g.ax) + 'px;top:' + fx(g.ay) + 'px"><i class="fa-solid """
            """fa-robot"></i><span class="nm" style="--k:' +""") in js, "ИИ-сотрудник — на общем месте g у всех трёх сцен"
    # кольцо (FR-SITE223; владелец 05.12: «фиолетово-оранжевый градиент, то есть он из градиента состоит… Но градиент в той стороне,
    # вот если оранжевый, да, то как бы на той стороне оранжевого, где вот там человек»): conic-gradient на ::before — оранжевое на стороне
    # карточки человека (--ho — угол на неё от «12 часов» по часовой стрелке), по кругу плавно уходит в фиолетовый; маски — кольцо
    # толщиной --rw (внутри прозрачно) и заполненные четверти по часовой стрелке от «12 часов» по порядку (--f1…--f4, FR-SITE227: энергия
    # идёт справа — кольцо заполняется подряд, а не четвертью у карточки); собран (.full) — одна маска кольца, без швов
    ring = css[css.index("  .pbx-ag::before {"):]
    ring = ring[:ring.index("mask-composite: intersect; }") + 1]
    # ред. 06.12, ночь (FR-SITE231; владелец: «оранжевый только третий, а ты второй тоже оранжевый градиент сделал, там градиент должен
    # быть только где оранж»): оранжевое — узкой дугой по линии карточки человека: чистое ±12°, к ±23° уходит в фиолетовый (линии соседних
    # карточек — дальше 29°: на 1440×900 — 75° и 139° при 105°); цвет дуги — --hc, по умолчанию оранжевый
    # ширина дуги — --hp (чистое оранжевое) и --hf (где уже чистый фиолетовый): в «Плейбуке» 12° и 23° (было 157…203° от противоположной
    # стороны — то же самое)
    assert ("background: conic-gradient(from calc(var(--ho) + 180deg), #8854F3 0deg, #8854F3 calc(180deg - var(--hf)), var(--hc) calc(180deg - var(--hp)),\n"
            "      var(--hc) calc(180deg + var(--hp)), #8854F3 calc(180deg + var(--hf)), #8854F3 360deg);") in ring
    assert "#F97316 150deg" not in css and "#8854F3 60deg" not in css
    assert ".pbx-ag { --f1: 0deg; --f2: 0deg; --f3: 0deg; --f4: 0deg; --ho: 135deg; --hc: #F97316; --hp: 12deg; --hf: 23deg;" in css
    # FR-SITE269 (владелец 07.12: «после плейбука когда фиолетовый и оранжевый слева и справа, то при переходе на внедрение — все это
    # ГРАДИЕНТ ФИОЛЕТОВО ОРАНЖЕВЫЙ, НО ОРАНЖЕВЫЙ СЛЕВА… ТАМ ГДЕ СИСТЕМЫ ИЛИ ОПЕРАЦИИ ЧТО-ТО ОТ ЧЕЛОВЕКА»): в «Установке» и «Сопровождении»
    # (.hg) — весь круг градиентом: чистое оранжевое ±25° на стороне человека, к ±155° — чистый фиолетовый на стороне систем ИИ; из
    # «Плейбука» узкая дуга расходится в градиент плавно — --hp и --hf объявлены через @property и переходят за 1,2 с
    assert "  @property --hp { syntax: '<angle>'; inherits: true; initial-value: 12deg; }" in css
    assert "  @property --hf { syntax: '<angle>'; inherits: true; initial-value: 23deg; }" in css
    assert "transition: opacity 0.7s ease, transform 1s cubic-bezier(0.22,1,0.36,1), --hp 1.2s ease, --hf 1.2s ease; }" in css
    assert "  .pbx-ag.hg { --hp: 25deg; --hf: 155deg; }" in css
    assert "agHTML(L, 'dpx-ag' + (k ? ' on' : ' hg'), '100%', g);" in js, "«Установка» с нуля — сразу градиент; продолжает «Плейбук» — его дуга"
    assert ("pbxLater(function () { pqa('.dpx-tb, .dpx-en .pbx-en').forEach(function (e) { e.classList.add('out'); }); pq('.dpx-ag').classList.add('hg'); }, 250);"
            in js), "навыки растворяются — дуга расходится в градиент"
    assert "pq('.dpx-ag').classList.add('on'); pq('.dpx-ag').classList.add('hg');" in js, "итог «Установки» без анимации — градиент"
    assert "agHTML(L, 'hg on', '100%', g)" in js, "«Закрытый контур» — градиент: тот же ИИ-сотрудник, что во «Внедрении» (FR-SITE348)"
    assert css.count("classList.add('hg')") == 0 and js.count("classList.add('hg')") == 2
    # дуга загорается, когда до кольца дошла энергия карточки человека, а не со своей четвертью соседней (её линия — в той же четверти);
    # сразу собранный («Установка», «Сопровождение», заход без анимации) — дуга оранжевая
    assert "function agHq(L) { var q = -1; L.t.forEach(function (o, j) { if (q < 0 && o[1] === 'h') q = j; }); return q < 0 ? 2 : q; }" in js
    assert ("ag.style.setProperty('--hc', 'rgb(' + Math.round(136 + 113 * k) + ', ' + Math.round(84 + 31 * k) + ', ' + Math.round(243 - 221 * k) + ')');"
            in js), "f = 0 — #8854F3, 1 — #F97316"
    birth = js[js.index("  function pbxBirth(now) {"):]
    birth = birth[:birth.index("\n  }\n") + 4]
    assert "ens = $$('.pbx-en', bot), hq = agHq(L);" in birth
    assert birth.index("agAll(ag); pc.textContent = '100%';") < birth.index("return 0;") < birth.index("    agHc(ag, 0);\n"), "сначала фиолетовая — только у анимации"
    assert "pbxTween(0, 1, 520, function (f) { agQ(ag, q, f); if (q === hq) agHc(ag, f); });" in birth
    assert js.count("agHc(") == 3, "объявление, фиолетовая в начале рождения, загорание с энергией человека"
    for part in ("-webkit-mask: radial-gradient(farthest-side, transparent calc(100% - var(--rw) - 0.6px), #000 calc(100% - var(--rw))),",
                 "    mask: radial-gradient(farthest-side, transparent calc(100% - var(--rw) - 0.6px), #000 calc(100% - var(--rw))),",
                 "conic-gradient(from 0deg, #000 0 var(--f1), transparent 0 90deg, #000 90deg calc(90deg + var(--f2)), transparent 0 180deg,",
                 "-webkit-mask-composite: source-in;"):
        assert part in ring, part
    assert ".pbx-ag.full::before { -webkit-mask: radial-gradient(farthest-side," in css
    assert "border: var(--rw) solid var(--e); text-align: center; background: none;" in css
    assert css.count("conic-gradient(") == 3 and "from 270deg" not in css, "кольцо: фон и две маски"
    assert "function agQ(ag, q, f) { ag.style.setProperty('--f' + (q + 1), (Math.max(0, Math.min(1, f)) * 90).toFixed(2) + 'deg'); }" in js
    # оранжевое — по линии к карточке человека в столбике (угол по часовой стрелке от «12 часов»); место навыков общее у трёх сцен
    assert "function agHo(L, g) {" in js and "var p = g.C[agHq(L)];" in js
    assert "return Math.round((Math.atan2(p.ex - g.ax, g.ay - p.ey) * 180 / Math.PI + 360) % 360);" in js
    for d in _pbx():
        for lang in ("ru", "en"):
            assert [t[1] for t in d[lang]["t"]].index("h") == 2, ("карточка человека — третья в столбике: оранжевое — справа, чуть ниже", d["k"], lang)
    # ИИ-сотрудник не переезжает (FR-SITE227): у круга — только проявление (и ширина оранжевой дуги, FR-SITE269); сдвига translate нет
    # ни в стилях, ни в скрипте
    assert "opacity: 0; transform: scale(0.72); transition: opacity 0.7s ease, transform 1s cubic-bezier(0.22,1,0.36,1), --hp 1.2s ease, --hf 1.2s ease; }" in css
    assert "translate 1.1s" not in css and "style.translate" not in js and "';translate:'" not in js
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


def test_ai_employee_keeps_one_place_in_the_middle():
    """FR-SITE227 → FR-SITE240 → FR-SITE247 (ред. FR-SITE202, FR-SITE215, FR-SITE218, FR-SITE224, FR-SITE225, FR-SITE248; владелец
    06.12: «и оттуда потом все сделай так чтобы не перемещать ии сотрудника и на одном месте оставалось»; «я хочу, чтобы этот робот стоял
    посередине на мобиле… навыки тоже надо сделать и слева и справа… человеческие слева, фиолетовые справа… если про системы, то они
    слева и справа… файлы… слева летят, а справа… скорость, качество, стоимость»; «ии сотрудник по середине и для веба то же все это
    действует, а полоски скорости качества и тд можно покороче сделать»). Место ИИ-сотрудника одно на три сцены и на все функции
    (agGeo → agMid) — посередине сцены на любом размере: на компьютере, в мобильной версии и на телефоне; сцены трёх экранов разнятся на
    пиксель — место по самой узкой и самой низкой. «Плейбук»: карточка человека — слева, карточки ИИ — столбиком справа, пунктир энергии
    от края карточки к кольцу — со своей стороны; карточки внутри сцены, не касаются друг друга и круга; оранжевое кольца — к карточке
    человека. Карточка на телефоне и в мобильной версии (холст уже 1024 px) — значок над словами, на 30 % выше; на компьютере — значок
    слева от слов, как в схемах, шаг столбика больше: под цилиндром — подпись. «Установка» (dpGeo): система задачи — на месте её
    карточки, чуть выше, подпись под цилиндром (и на компьютере); цилиндры не наезжают на круг, подпись не заходит на цилиндр под ней и
    на кольцо, над верхним — место под конфетти, пунктир от кольца виден. «Сопровождение» (spGeo): задачи прилетают слева — с середины
    левого столбика; три строки показателей — справа от круга с отступом --mg (16 px, на телефоне 12; было 8), по высоте круга — от его
    верха до низа (FR-SITE260), между строками воздух; прирост — справа от числа, в своей колонке --dw, внутри сцены; полоска не шире
    --mw — 140 px, на телефоне 104 px (FR-SITE248: было до края сцены, до 300 px); подпись и число не влезают в строку (места меньше
    --mn) — компактно: подпись строкой выше, полоска — слева от числа, не короче 24 px. Высота
    сцены — по содержимому (FR-SITE247): 220 px на компьютере (240 — в высоком окне, 204 — в невысоком), 196 и 180 px в мобильной версии
    и на телефоне, ниже — в невысоких окнах; на телефоне её ужимает pathFit, но не ниже места трёх рядов карточек (pathPm, от 150 px) —
    нижняя подпись системы тогда может зайти в поле над вкладками, но не до вкладок. Каждый размер: компьютер (сцена 28…44rem),
    мобильная версия, телефон (холст телефона не уже 360 px, сцена — не уже 328 px), невысокие окна.
    FR-SITE267 (владелец 06.12, вечер: «не надо так линии и артефакты слева прям ужимать, дай простор если возможно до границ меню
    сверху»): края — по вкладкам над сценой (pkEdge): карточка «Плейбука» — внешним краем у края вкладок, если между ней и кольцом
    остаётся зазор; системы «Установки» — столбиком у края (внешний край самой широкой — цилиндр или подпись — у края вкладок, не ближе к
    кругу, чем место карточки); артефакты «Сопровождения» — столбиком у левого края вкладок (середины на одной вертикали, самый широкий —
    краем у края), не помещается левее кольца с отступом --mg — дугой у круга, как было (FR-SITE262). Края вкладок в модели — от края
    сцены (0) до 24 px от него (компьютер).
    FR-SITE268 (владелец 06.12, ночь: «линии можно и поправее а артефакты тоже правее то есть короче расстояние… чуть сократи
    расстояния и везде также»): не до самых краёв — на 0,8 пути от середины сцены до края вкладок (pkIn, доля PKF); одна доля у
    карточек, систем и артефактов, на всех размерах. Артефакты на компьютере — столбиком от 544 px сцены, уже — дугой у круга."""
    import math
    html = _html()
    js, css = _scenes()
    for gone in ("agSpots", "agRing", "agTo", "';translate:'", "style.translate", "agArc", "dpFit", "pbxMid", "g.mid", "mid: true"):
        assert gone not in html, ("прежней раскладки нет", gone)
    for gone in ("--lw", "--lg", "--sg", "--rs", "--sw"):
        assert gone not in js + css, ("переменных прежней раскладки (подпись системы справа, дуга) нет", gone)
    # одно место на три сцены: «Плейбук» — agGeo, «Установка» — dpGeo поверх agGeo, «Закрытый контур» — pcGeo поверх dpGeo (FR-SITE348)
    assert "tbs = pqa('.pbx-tb .pbx-nd'), g = agGeo(S.W, S.H)," in js
    assert ("    $$('#playbook .pbx-stage, #deploy .pbx-stage, #private .pbx-stage').forEach(function (e) { if (e.offsetWidth) { W = Math.min(W, e.offsetWidth); "
            "H = Math.min(H, e.offsetHeight); } });\n    return agMid(W, H);\n  }") in js, \
        "место — по самой узкой и самой низкой из трёх сцен, и всегда посередине: при листании ИИ-сотрудник не сдвигается"
    # посередине (agMid): человек — слева, ИИ — справа; на телефоне и в мобильной версии (vt) карточка выше, значок над словами
    assert ("    var vt = SW() < 1024, R = pbxVar('--tw') / 2, lm = Math.max(8, Math.round(pbxVar('--ln') * 0.4)), rh = Math.round(pbxVar('--rh') * (vt ? 1.3 : 1)),\n"
            "        cw = Math.min(pbxVar('--nw'), Math.floor(W / 2 - R - 8 - lm)), sd = [[], []], g = { vt: vt, R: R, ax: W / 2, ay: H / 2, cw: cw, rh: rh, C: [], e: pkIn(pkEdge(W), W / 2) };\n"
            "    PBX[pbxI].ru.t.forEach(function (o, q) { sd[o[1] === 'h' ? 0 : 1].push(q); });\n") in js
    assert ("    g.sc = Math.min(rh + (vt ? 10 : 24), (H - rh - 4) / Math.max(1, sd[0].length - 1, sd[1].length - 1));\n"
            "    sd.forEach(function (Q, s) {\n") in js
    assert "g.lx" not in js and "g.Q" not in js, "места столбика задач «Сопровождения» больше нет: артефакты — у края вкладок (spNear, FR-SITE267)"
    # края, к которым расходится сцена (ред. FR-SITE371; было — края вкладок над ней, FR-SITE267): телефон и мобильная версия — вся сцена,
    # компьютер — на 1/30 её ширины от края
    assert "  function pkEdge(W) { var d = SW() < 1024 ? 0 : W / 30; return { l: d, r: W - d }; }" in js
    # не до самых краёв (FR-SITE268): схемы расходятся на 0,8 пути от середины сцены до края — одна доля у всех трёх сцен
    assert "  var PKF = 0.8;\n  function pkIn(e, ax) { return { l: ax - (ax - e.l) * PKF, r: ax + (e.r - ax) * PKF }; }" in js
    assert js.count("pkIn(") == 2, "доля — в одном месте, у места ИИ-сотрудника (agMid): карточки, системы и артефакты берут края оттуда"
    assert ("      var k = s ? 1 : -1, D = s ? g.e.r - g.ax : g.ax - g.e.l;\n"
            "      Q.forEach(function (q, j) {\n") in js
    assert ("        var y = g.ay + (j - (Q.length - 1) / 2) * g.sc, x = g.ax + k * Math.max(R + 6 + lm + cw / 2, D - cw / 2), ex = x - k * (cw / 2 + 4), vx = ex - g.ax, vy = y - g.ay,\n"
            "            l = Math.sqrt(vx * vx + vy * vy) || 1;\n"
            "        g.C[q] = { x: x, y: y, ex: ex, ey: y, rx: g.ax + vx / l * (R + 5), ry: g.ay + vy / l * (R + 5), sd: k };\n      });") in js
    # значок над словами — сразу или после того, как слова погасли (кегль — под новую ширину, целыми словами: agFs, FR-SITE371)
    assert ("    var n = nd.querySelector('.nm'), go = function () { nd.classList.add('vt'); if (n) agFs(n, cw - 14.5); };\n"
            "    if (now) { go(); return; }\n"
            "    nd.classList.add('vf'); pbxLater(function () { go(); nd.classList.remove('vf'); }, 650);") in js
    assert ".pbx-nd.vt { flex-direction: column; justify-content: center; gap: 3px; padding: 0 0.35rem; text-align: center; }" in css
    assert ".pbx .pbx-nd.vf > i, .pbx .pbx-nd.vf .nm { opacity: 0 !important; transition: opacity 0.25s ease !important; }" in css
    assert "tb += '<div class=\"pbx-nd ' + o[1] + ' dpx-tb on' + (g.vt ? ' vt' : '') + '\"' + box + '>" in js, "«Установка» с «Плейбука» — те же карточки"
    # «Установка»: система задачи — на высоте её карточки, чуть выше, столбиком у края вкладок (FR-SITE267; ширина — по самой широкой
    # подписи своей стороны, её меряет проба), не ближе к кругу, чем место карточки; цилиндр на компьютере — 0,8 высоты карточки, у vt — 0,72
    assert ("    var g = agGeo(W, H), dh = Math.round(g.rh * (g.vt ? (airPh() ? 0.64 : 0.72) : 0.8)), dw = Math.round(dh * 0.84);\n"
            "    g.dw = dw; g.dh = dh;\n") in js
    assert "Y.forEach(function (y, q) { var s = g.C[q].sd < 0 ? 0 : 1; pr.firstChild.textContent = y[lg]; hw[s] = Math.max(hw[s], pr.firstChild.offsetWidth / 2); });" in js
    assert "    g.P = g.C.map(function (c) { return { x: c.sd < 0 ? Math.min(c.x, g.e.l + hw[0]) : Math.max(c.x, g.e.r - hw[1]), y: c.y - 7 }; });" in js
    # подпись системы — под цилиндром и на компьютере (FR-SITE247); на телефоне и в мобильной версии — ближе и уже
    assert (".dpx-sy .nm { position: absolute; left: 50%; top: calc(100% + 4px); transform: translateX(-50%); width: max-content; max-width: 8.5rem; "
            "text-align: center;\n    font: 600 13px/1.2 var(--fd);") in css
    assert ".dpx-sy .nm { top: calc(100% + 3px); }" in css and ".dpx-sy .nm { font-size: 11.5px; max-width: 7.5rem; }" in css
    # «Закрытый контур»: сцена — итог «Внедрения» целиком, чуть мельче (z), вокруг неё стена по краям вкладок (test_private_contour_scene)
    assert "    var g = dpGeo(W, H), e = pkEdge(W), p = g.vt ? 5 : 16, q = agHq(PBX[pbxI].ru)," in js
    assert "function pbxCw(W) { return Math.min(pbxVar('--nw'), (W - pbxVar('--cg')) / 2 - pbxVar('--bk') - 26); }" in js
    assert "cg = pbxVar('--cg'), rh = pbxVar('--rh'), bk = pbxVar('--bk'), cw = pbxCw(W), n = 0;" in js
    assert "var st = n > 1 ? Math.min(pbxVar('--st'), (H - rh - 4) / (n - 1)) : 0, o = (H - (n - 1) * st - rh) / 2;" in js
    assert "function dpEdge(g, x, y, pad) { var vx = x - g.ax, vy = y - g.ay, l = Math.sqrt(vx * vx + vy * vy) || 1; return [g.ax + vx / l * (g.R + pad), g.ay + vy / l * (g.R + pad)]; }" in js
    assert "(max-width:340px)" not in css, "холст телефона не уже 360 px — правил уже него нет"

    def rule(text):
        assert text in css, text
        out = {k: float(v) for k, v in re.findall(r"--(\w+): ([\d.]+)px", text)}
        out.update({k: float(v) * 16 for k, v in re.findall(r"--(\w+): ([\d.]+)rem", text)})
        return out
    # сцены крупнее (FR-SITE371): над ними одна кнопка вместо двух рядов вкладок — освободившееся место отдано рисунку
    base = rule(".pbx { position: relative; width: min(100%, 38rem); margin: 0 auto; --nw: 226px; --cg: 68px; --rh: 52px; --st: 82px; --bk: 18px; --ph: 256px; "
                "--tw: 164px;\n    --ln: 46px; --af: 14px; }")
    tall = rule(".pbx { --nw: 236px; --rh: 58px; --st: 92px; --ph: 290px; --tw: 184px; --af: 16px; }")
    nar = rule("@container stage (min-width:1024px) and (max-width:1179px) { .pbx { --tw: 136px; }")
    low = rule(".pbx { --rh: 44px; --st: 68px; --ph: 216px; --tw: 136px; }")
    mob = rule(".pbx { width: min(100%, 38rem); --nw: 200px; --cg: 48px; --rh: 50px; --st: 76px; --bk: 16px; --ph: 240px; --tw: 144px;\n"
               "      --ln: 38px; --af: 13px; --cpm: 0.55rem; --pkm: 0.75rem; }")
    ph6 = rule(".pbx { --nw: 160px; --cg: 28px; --rh: 46px; --st: 68px; --bk: 11px; --ph: 214px; --tw: 112px;\n"
               "      --ln: 26px; --af: 14px; }")
    n380 = rule("@container stage (max-width:380px) { .pbx { --tw: 100px; }")
    h760 = rule(".pbx { --ph: 206px; --st: 64px; --rh: 44px; }")
    pk760 = rule(".pbx { --cpm: 0.4rem; --pkm: 0.55rem; }")
    h680 = rule(".pbx { --ph: 196px; --st: 60px; --rh: 42px; --tw: 104px; }")
    assert ".vt .pbx { width: min(100%, 48rem); }" in css
    assert ".pbx-stage { position: relative; height: var(--ph); }" in css and ".dpx .pbx-stage" not in css, "у всех четырёх сцен — одна высота"
    # телефон: группа не помещается над кружком — сцена ниже, но не ниже места трёх рядов карточек ИИ-сотрудника (pathPm, от 150 px)
    assert "cut = Math.min(Math.ceil(ex), Math.max(0, ph - pathPm(o.pbx)));" in html
    assert ("function pathPm(pbx) { return Math.max(150, 3 * Math.round((parseFloat(getComputedStyle(pbx).getPropertyValue('--rh')) || 0) * 1.3) + 16); }"
            in html)
    # холст телефона — не уже 360 px (окно уже — тот же холст в масштабе), сцена — без полей по 16 px
    assert "W = Math.max(360, Math.min(1023, w)); k = w / W; H = Math.round(h / k);" in html

    def mix(*parts):
        out = {"pkm": 16, "cpm": 9.6}
        for p in parts:
            out.update(p)
        return out
    # (где, ширины сцены, переменные, холст: d — компьютер, m — мобильная версия, p — телефон)
    cases = [("компьютер", (534, 596, 671, 768), mix(base), "d"), ("компьютер, узкое окно", (463, 534), mix(base, nar), "d"),
             ("компьютер, высокое окно", (534, 735, 768), mix(base, tall), "d"), ("компьютер, узкое высокое окно", (463, 534), mix(base, tall, nar), "d"),
             ("компьютер, невысокое окно", (463, 596, 768), mix(base, low), "d"), ("мобильная версия", (552, 600), mix(base, mob), "m"),
             ("мобильная версия ниже 760", (552, 600), mix(base, mob, h760, pk760), "m"),
             ("мобильная версия ниже 680", (552, 600), mix(base, mob, h760, pk760, h680), "m"),
             ("телефон", (328, 358, 398, 552), mix(base, mob, ph6), "p"), ("телефон ниже 760", (328, 358, 552), mix(base, mob, ph6, h760, pk760), "p"),
             ("телефон ниже 680", (328, 358, 552), mix(base, mob, ph6, h760, pk760, h680), "p")]

    def jr(x):
        return math.floor(x + 0.5)

    def geo(W, H, v, pat, vt, ed):
        R, lm, rh = v["tw"] / 2, max(8, jr(v["ln"] * 0.4)), jr(v["rh"] * (1.3 if vt else 1))
        cw = min(v["nw"], math.floor(W / 2 - R - 8 - lm))
        sd = [[q for q, t in enumerate(pat) if t == "h"], [q for q, t in enumerate(pat) if t != "h"]]
        ax, ay = W / 2, H / 2
        sc = min(rh + (10 if vt else 24), (H - rh - 4) / max(1, len(sd[0]) - 1, len(sd[1]) - 1))
        C = [None] * len(pat)
        for s_, Q in enumerate(sd):
            k = 1 if s_ else -1
            D = (W - ed) - ax if s_ else ax - ed
            for j, q in enumerate(Q):
                y = ay + (j - (len(Q) - 1) / 2) * sc
                x = ax + k * max(R + 6 + lm + cw / 2, D - cw / 2)
                ex = x - k * (cw / 2 + 4)
                vx, vy = ex - ax, y - ay
                ln2 = math.hypot(vx, vy) or 1
                C[q] = dict(x=x, y=y, ex=ex, ey=y, rx=ax + vx / ln2 * (R + 5), ry=ay + vy / ln2 * (R + 5), sd=k)
        return R, ax, ay, cw, rh, sc, lm, C

    def near(b, cx, cy):
        nx, ny = min(max(cx, b[0]), b[2]), min(max(cy, b[1]), b[3])
        return math.hypot(nx - cx, ny - cy)
    lay = _lay()
    pats = sorted({tuple(t[1] for t in d["ru"]["t"]) for d in _pbx()})
    slen = max(len(y[i]) for d in _pbx() for y in d["y"] for i in (1, 2))
    assert slen == 17, slen

    def checks(W, H, v, pat, kind, k0, ed):
        vt = kind != "d"
        R, ax, ay, cw, rh, sc, lm, C = geo(W, H, v, pat, vt, ed)
        assert ax == W / 2 and ax - R >= 0 and ay - R >= 0 and ay + R <= H, ("ИИ-сотрудник — посередине сцены", k0)
        assert cw >= (90 if vt else 110), ("карточка задачи не уже 90 px (значок над словами) и 110 px (значок слева от слов)", k0, cw)
        boxes = [(p["x"] - cw / 2, p["y"] - rh / 2, p["x"] + cw / 2, p["y"] + rh / 2) for p in C]
        for q, (p, b) in enumerate(zip(C, boxes)):
            k = (k0, q)
            assert b[0] >= 0 and b[1] >= 0 and b[2] <= W and b[3] <= H, ("карточка — внутри сцены", k)
            assert (p["sd"] < 0) == (pat[q] == "h"), ("человек — слева, ИИ — справа", k)
            far = (b[0] - ed) if p["sd"] < 0 else (W - ed - b[2])
            assert abs(far) < 0.01 or (far < 0 and abs(abs(p["x"] - ax) - cw / 2 - R - 6 - lm) < 0.01), \
                ("карточка — внешним краем у края вкладок; места нет — у кольца, как было (FR-SITE267)", k, round(far, 1))
            assert (b[2] < ax - R) if p["sd"] < 0 else (b[0] > ax + R), ("карточка — сбоку от ИИ-сотрудника", k)
            assert near(b, ax, ay) >= R + 12, ("карточка не наезжает на круг", k)
            assert math.hypot(p["rx"] - p["ex"], p["ry"] - p["ey"]) >= 5, ("линия энергии видна", k)
            ang = math.degrees(math.atan2(p["rx"] - ax, -(p["ry"] - ay))) % 360
            assert (15 <= ang <= 165) if p["sd"] > 0 else (195 <= ang <= 345), ("энергия входит в кольцо со стороны карточки", k, round(ang, 1))
        for s_ in (-1, 1):
            col = sorted((b for p, b in zip(C, boxes) if p["sd"] == s_), key=lambda b: b[1])
            for a, b in zip(col, col[1:]):
                assert b[1] - a[3] >= 6, ("карточки не касаются друг друга", k0)
        hp = C[pat.index("h")]
        ho = (math.degrees(math.atan2(hp["ex"] - ax, ay - hp["ey"])) + 360) % 360
        assert 225 <= ho <= 315, ("оранжевое кольца — к карточке человека слева", k0, round(ho, 1))
        # «Установка»: цилиндр — на месте карточки, чуть выше, подпись под ним (строка 12 px на телефоне, 13,8 — шире; не шире
        # 7,5rem / 8,5rem); нижняя подпись может зайти в поле над серой строкой под сценой (--cpm, FR-SITE259), но не до неё; артефакт
        # (FR-SITE270) едет по пунктиру от цилиндра к кольцу — значком целиком в сцене на всём пути (над сценой — вкладки)
        dh = jr(rh * (0.64 if kind == "p" else 0.72 if vt else 0.8))
        dw = jr(dh * 0.84)
        # подпись системы — строкой (самая длинная — 17 знаков, «Мониторинг ошибок»; кегль 13 px, на телефоне 11,5 — FR-SITE371), не влезает в
        # свою ширину — в две строки; или не шире цилиндра
        off, fs, cap = (3 if vt else 4), (11.5 if kind == "p" else 13), (120 if kind == "p" else 136)
        lw0 = min(cap, 0.6 * fs * slen)
        lh = 1.2 * fs * (1 if 0.6 * fs * slen <= cap else 2)
        # столбик систем у края вкладок (FR-SITE267): сдвинута — внешним краем у края; место карточки и так дальше — стоит на нём
        for lw, q, p in [(lw, q, p) for lw in (lw0, dw) for q, p in enumerate(C)]:
            hw = max(dw / 2, lw / 2)
            x = min(p["x"], ed + hw) if p["sd"] < 0 else max(p["x"], W - ed - hw)
            y, k = p["y"] - 7, (k0, q, lw)
            far = x - hw - ed if p["sd"] < 0 else W - ed - x - hw
            assert abs(x - ax) >= abs(p["x"] - ax) - 0.01 and (abs(x - p["x"]) < 0.01 or abs(far) < 0.01), \
                ("система — у края вкладок или на месте карточки, не ближе к кругу", k, round(far, 1))
            b = (x - dw / 2, y - dh / 2, x + dw / 2, y + dh / 2)
            lab = (x - lw / 2, b[3] + off, x + lw / 2, b[3] + off + lh)
            # подпись шире места карточки у края (телефон) — может выйти за сцену на пару пикселей, но не за поле экрана (16 px)
            assert lab[0] >= -9 and lab[2] <= W + 9, ("подпись системы — в сцене или в поле экрана рядом", k, round(lab[0], 1))
            assert b[1] >= 0 and lab[3] <= H + v["cpm"] - 2, ("цилиндр и подпись под ним — в сцене, подпись — не до строки под сценой", k,
                                                              round(lab[3] - H, 1))
            assert near(b, ax, ay) >= R + 12, ("цилиндр не наезжает на круг", k)
            assert near(lab, ax, ay) >= R + 4, ("подпись системы не заходит на кольцо", k)
            vx, vy = x - ax, y - ay
            ln = math.hypot(vx, vy)
            t2 = min(dw / 2 / max(abs(vx), 0.01), dh / 2 / max(abs(vy), 0.01))
            b0 = (x - vx * t2 - vx / ln * 5, y - vy * t2 - vy / ln * 5)
            a0 = (ax + vx / ln * (R + 5), ay + vy / ln * (R + 5))
            seg = math.hypot(b0[0] - a0[0], b0[1] - a0[1])
            assert seg >= 10, ("пунктир от кольца к цилиндру виден", k, round(seg, 1))
            for px_, py_ in (b0, a0):
                assert py_ - v["af"] / 2 >= -0.01 and py_ + v["af"] / 2 <= H + v["cpm"] and px_ - v["af"] / 2 >= -8 and px_ + v["af"] / 2 <= W + 8, \
                    ("артефакт на пути от цилиндра к кольцу — в сцене, значком целиком", k)
        for s_ in (-1, 1):
            ys = sorted(p["y"] - 7 for p in C if p["sd"] == s_)
            for a, b in zip(ys, ys[1:]):
                assert (b - dh / 2) - (a + dh / 2 + off + lh) >= 2, ("подпись системы не заходит на цилиндр под ней", k0)

    for where, widths, v0, kind in cases:
        for W in widths:
            v = mix(v0, n380) if kind == "p" and W + 32 <= 380 else v0
            rh = v["rh"]
            pm = (max(150, 3 * jr(rh * 1.3) + 16),) if kind != "d" else ()
            for H in (v["ph"],) + pm:
                k0 = (where, W, H)
                for pat in pats:
                    for ed in (0, 6, 24):
                        # края вкладок ed от края сцены, схемы — на 0,8 пути от середины до них (FR-SITE268)
                        checks(W, H, v, pat, kind, k0 + (ed,), W / 2 - (W / 2 - ed) * 0.8)
                # схемы «Маппинга» и «Плейбука»: ряды влезают в сцену и не наезжают (между ними — место под стрелку), поле под
                # возврат «нет» и его подпись — внутри
                cw = min(v["nw"], (W - v["cg"]) / 2 - v["bk"] - 26)
                for key, L in lay.items():
                    n = max(p[1] for p in L["p"]) + 1
                    st = min(v["st"], (H - rh - 4) / (n - 1))
                    o = (H - (n - 1) * st - rh) / 2
                    assert o >= 0 and st - rh >= 12, ("схема влезает, ряды не наезжают", key, k0)
                    assert W / 2 - v["cg"] / 2 - cw >= v["bk"] + 26 - 0.01, ("поле под возврат «нет» — внутри сцены", key, k0)


def test_deploy_scene():
    """FR-SITE208 → FR-SITE224, FR-SITE218; FR-SITE209 → FR-SITE225; FR-SITE222, FR-SITE223. «Установка» (владелец 04.12, ночь: «Там, где
    платформы, Claude, кодекс… Вообще убери их просто»; 05.12: «значки баз данных с иконкой нужной и подписью, линии пунктирные и
    анимированные»; «давай оно не по центру будет, давай оно будет слева, вот этот ассистент… Типа он слева собирается. И у него все вот
    эти вот системы, они будут как бы справа типа подключаться»; «он подключается уже весь такой градиентный к системам… своими
    градиентными анимированными пунктирными линиями. И вот эти все трекер-задачи и все прочее тоже начинают становиться
    фиолетово-оранжевыми, типа они в работе… путь от ассистента к системам линия. Туда анимация двигается»; «Там, если календарь, там
    встречи сделай какую-нибудь… как конфетти такое, типа встречи, почта, значит, письма, Zoom там… задачки там, типа сделано»; «Там
    где-то может быть 3 системы… где-то 5 систем может быть»): надзаголовок — «Установка» (в меню — «Внедрение»), подзаголовка и
    платформ нет; ИИ-сотрудник с градиентным кольцом — слева; у каждой функции 3…5 рабочих систем — серые цилиндры баз данных со
    значком и подписью справа; к каждой по очереди дорастает пунктир (фиолетовый у ИИ-сотрудника, оранжевый у системы) и бежит к ней;
    дошёл — система «в работе»: фиолетово-оранжевая обводка и лёгкий тон того же градиента, из неё конфетти её артефактов (у каждой
    системы — свой значок результата), потом по одному в цикле. С «Плейбука» сцена продолжается: навыки и энергия гаснут, ИИ-сотрудник
    стоит на месте (FR-SITE227).
    Бегущий пунктир «Установки» — по общим часам: на соседнем экране подхватывается с той же фазы; у кривых нет выброса — ничего не
    перелетает и не отскакивает (NFR-SITE119).
    Ред. FR-SITE240 (владелец 06.12: «системы подключаются такие, чтобы выполнять те или иные операции… не много систем… там, где
    человек… свои системы могут быть, градиент остаётся такой же»): у каждой задачи «как будет» — своя система, по смыслу (протокол —
    Zoom, задачи — трекер, утвердить итоги — почта, разослать — календарь); система задачи человека в работе — оранжевая, задач ИИ —
    фиолетовые, пунктир — того же цвета. Ред. FR-SITE247: ИИ-сотрудник посередине и на компьютере —
    подпись системы под цилиндром. Ред. 29.12 (FR-SITE348):
    после «Внедрения» — «Закрытый контур» (test_private_contour_scene), «Поддержки» нет."""
    html = _html()
    data = _pbx()
    js, css = _scenes()
    dep = html[html.index('<section class="slide sc-s" id="deploy"'):html.index('<section class="slide sc-s" id="private"')]
    # «Установка»
    assert '<p class="kicker st"><span data-i18n="dp.k">Внедрение ИИ-сотрудников</span></p>' in dep and "'dp.k': 'AI employee deployment'" in html
    assert 'data-i18n="nav.deploy">Внедрение<' in html and "'nav.deploy': 'Deployment'" in html, "в меню — по-прежнему «Внедрение»"
    # (ред. 14.12, FR-SITE312: «он получает готовых сотрудников, которые у него работают»): результат, а не действие клиента — «ИИ-сотрудники работают в ваших системах»
    assert ('<h2 class="h2 st" data-i18n="dp.h"><span class="l"><span class="pv nw">ИИ-сотрудники</span> работают</span><span class="l">в '
            'ваших <span class="go">системах</span></span></h2>') in dep, "«ваших» белым, «системах» оранжевым (FR-SITE256)"
    assert """'dp.h': '<span class="l"><span class="pv nw">AI Employees</span> work</span><span class="l">in <span class="go">your systems</span></span>'""" in html
    for gone in ('data-i18n="dp.p"', "'dp.p'", "dpx-pf", "'dp.pf'", "Платформы:", "Platforms:"):
        assert gone not in html, ("подзаголовка и платформ нет", gone)
    # системы: у функции 3…5 рабочих, с разными значками; у каждой — подпись по-русски и по-английски, значок её результата и подпись
    # этого результата — что за артефакт летит в ИИ-сотрудника в «Сопровождении» (FR-SITE228), по-русски и по-английски
    for d in data:
        assert 4 <= len(d["y"]) <= 5 and len({y[0] for y in d["y"]}) == len(d["y"]) and len({y[1] for y in d["y"]}) == len(d["y"]), d["k"]
        assert all(len(y) == 6 and y[0].startswith("fa-") and y[1] and y[2] and y[3].startswith("fa-") and y[4] and y[5] for y in d["y"]), d["k"]
        # у каждой задачи «как будет» — своя система (FR-SITE240): s — номера систем по задачам, без повторов
        assert len(d["s"]) == len(d["ru"]["t"]) == 4 and len(set(d["s"])) == 4 and all(0 <= i < len(d["y"]) for i in d["s"]), d["k"]
    sy = {d["k"]: [(y[1], y[3]) for y in d["y"]] for d in data}
    assert sy["mgmt"] == [("Видеозвонок", "fa-circle-play"), ("Почта", "fa-envelope"), ("Календарь", "fa-bell"), ("Трекер задач", "fa-square-check")], \
        "записи, письма, напоминания о сроках (FR-SITE277), задачи «сделано»; системы — общими словами (ред. FR-SITE304)"
    # ред. FR-SITE304 (владелец 13.12: «системы должны быть обобщены»): ни одного сервиса по имени, кроме Telegram
    brands = {"Zoom", "Notion", "Instagram", "1С", "Figma", "Jira", "GitHub", "Excel", "Slack", "Trello", "amoCRM", "Bitrix24"}
    assert not [y[k] for d in data for y in d["y"] for k in (1, 2) if y[k] in brands], "в сценках главной — только общие названия систем"
    assert [y[1] for d in data for y in d["y"] if y[0].startswith("fa-brands") or y[3].startswith("fa-brands")] == ["Telegram"], \
        "значки систем — общие, свой значок — только у Telegram"
    task_sys = {d["k"]: [(t[0], d["y"][i][1]) for t, i in zip(d["ru"]["t"], d["s"])] for d in data}
    assert task_sys["mgmt"] == [("Составить протокол", "Видеозвонок"), ("Выделить задачи", "Трекер задач"), ("Утвердить итоги", "Почта"),
                                ("Разослать и напомнить", "Календарь")], "система — по смыслу задачи"
    assert task_sys["dev"] == [("Разобрать задачу", "Трекер"), ("Написать код", "Редактор кода"), ("Проверить код", "Репозиторий"),
                               ("Выкатить релиз", "CI/CD")]
    assert "function pbxSys(d) { return d.s.map(function (i) { return d.y[i]; }); }" in js
    assert "hh.ru" not in re.sub(r"/\*.*?\*/", " ", html, flags=re.S), "площадок вроде hh.ru нет — только рабочие системы"
    # цилиндр: серый слой и тот же цилиндр фиолетово-оранжевым поверх (проявляется «в работе»); градиенты — один раз на экране
    assert """var DB_PATHS = '<path d="M2 7 V41 A18 6 0 0 0 38 41 V7"/><path class="tp" d="M2 7 A18 6 0 0 1 38 7 A18 6 0 0 1 2 7 Z"/>',""" in js
    assert """DB_SVG = '<svg viewBox="0 0 40 48" aria-hidden="true" focusable="false"><g class="g0">' + DB_PATHS + '</g><g class="g1">' + DB_PATHS + '</g></svg>';""" in js
    assert dep.count('<linearGradient id="pbx-po" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="40" y2="48"><stop offset="0" stop-color="#a071ff"/>'
                     '<stop offset="1" stop-color="#ff8a33"/></linearGradient>') == 1
    assert ('<linearGradient id="pbx-pf" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="40" y2="48"><stop offset="0" stop-color="#8854F3" stop-opacity="0.24"/>'
            '<stop offset="1" stop-color="#F97316" stop-opacity="0.24"/></linearGradient>') in dep
    assert html.count('id="pbx-po"') == 1 and html.count('id="pbx-pf"') == 1
    assert ".dpx-sy .g0 path { fill: #0b0b10; stroke: rgba(255,255,255,0.32); }" in css
    assert ".dpx-sy .g1 { opacity: 0; transition: opacity 0.8s ease; }" in css and ".dpx-sy .g1 path { fill: url(#pbx-pf); stroke: url(#pbx-po); }" in css
    assert ".dpx-sy.ok .g1 { opacity: 1; }" in css and ".dpx-sy.ok > i, .dpx-sy.ok .nm { color: #fff; }" in css
    # подпись — под цилиндром, и на компьютере (FR-SITE247: ИИ-сотрудник посередине, система — на месте карточки задачи)
    assert (".dpx-sy .nm { position: absolute; left: 50%; top: calc(100% + 4px); transform: translateX(-50%); width: max-content; max-width: 8.5rem; "
            "text-align: center;") in css
    assert ("""h += '<div class="dpx-sy ' + c + (on ? ' on ok' : '') + '" style="left:' + fx(p.x - dw / 2) + 'px;top:' + fx(p.y - dh / 2) + 'px;--dw:' + dw + 'px;--dh:' + dh + 'px">' + DB_SVG +""") in js
    # цвет — того, кто делает задачу (FR-SITE240): ИИ — фиолетовым, человек — оранжевым (и система, и пунктир, и её артефакты)
    assert "Y = pbxSys(d), n = Y.length;\n    Y.forEach(function (y, q) {\n      var p = g.P[q], c = T[q][1] === 'h' ? 'h' : 'a', vx = p.x - g.ax, vy = p.y - g.ay," in js
    assert ".dpx-sy.a .g1 path { fill: rgba(136,84,243,0.24); stroke: #a071ff; } .dpx-sy.h .g1 path { fill: rgba(249,115,22,0.24); stroke: #ff8a33; }" in css
    assert ".dpx-ln path.a { stroke: #a071ff; } .dpx-ln path.h { stroke: #ff8a33; }" in css
    assert """'<i class="' + faI(y[0]) + '"></i><span class="nm">' + pbxEsc(y[lg]) + '</span></div>';""" in js
    # связь — пунктир цвета задачи, бежит от начала к концу — от системы к ИИ-сотруднику (FR-SITE270; владелец 07.12: «из систем в
    # агента направление линий»; было — к системе): начало b — у цилиндра, конец a — у кольца
    assert """ln += '<path class="' + c + (on ? ' on" style="animation-delay:' + pbxDl(800) + 'ms"' : '"') + ' data-l="' + [b[0], b[1], a[0], a[1]].map(fx).join(' ') +""" in js
    assert """'" d="M' + fx(b[0]) + ' ' + fx(b[1]) + ' L' + fx(a[0]) + ' ' + fx(a[1]) + '"/>';""" in js
    assert "pbxGrad" not in html
    assert (".dpx-ln path { fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-dasharray: 3 5; opacity: 0; transition: opacity 0.3s ease; }") in css
    assert ".dpx-ln path.on { opacity: 1; animation: dpxFlow 0.8s linear infinite; }" in css and "@keyframes dpxFlow { to { stroke-dashoffset: -8; } }" in css
    # градиентов у связей нет — и id у них тоже
    assert "dpSys(d, g, S.W, S.H, false)" in js and "dpSys(d, g, W, H, true)" in js and "'dpg'" not in js and "'spo'" not in js and "'spg'" not in js
    # путь — по очереди сверху вниз: пунктир дорос — система «в работе», мягкий вдох, конфетти артефактов; потом — по одному в цикле
    assert "function dpGrow(p, dur) {" in js and "pbxTween(0.02, 1, dur, function (k) { p.setAttribute('d', d(k)); });" in js
    assert "p.setAttribute('d', d(0.02)); p.classList.add('on'); pbxPh(p, 800);" in js
    assert "pbxLater(function () { y.classList.add('ok'); pbxPulse(y); dpGrow(tr[q], 560); }, t);" in js, "система загорелась — от неё к кольцу дорастает пунктир"
    # FR-SITE270 (владелец 07.12: «давай не прыгают артефакты в бд а по одному по линиям к ассистенту проходят красивой анимацией»):
    # дошла связь — система «в работе», мягкий вдох, и её артефакт — в цикл; один артефакт на систему: от конца связи у цилиндра по
    # пунктиру к кольцу (--x/--y — до другого конца), доли цикла 5,6 с поровну — по одному, сверху вниз; конфетти и подпрыгиваний нет
    assert "pbxLater(function () { pqa('.dpx-f[data-q=\"' + q + '\"]').forEach(dpFlow); }, t + 560);" in js, "пунктир дорос — поехал артефакт"
    assert "ic = faI(y[3]), o = c === 'h' ? ' o' : '', t = Math.round(q * 5600 / n);" in js
    assert ("ar += '<i class=\"dpx-ar dpx-f ' + ic + o + (on ? ' fw' : '') + '\" data-q=\"' + q + '\" data-o=\"' + t + '\" style=\"left:' + fx(b[0]) + 'px;top:' + fx(b[1]) + 'px;--x:' +\n"
            "            fx(a[0] - b[0]) + 'px;--y:' + fx(a[1] - b[1]) + 'px' + (on ? ';animation-delay:' + dpDl(t) + 'ms' : '') + '\"></i>';") in js
    assert js.count("class=\"dpx-ar") == 1, "один артефакт на систему"
    # по общим часам (FR-SITE222), но задержка — всегда вперёд: пущенный посреди своей доли не возникает на середине пунктира
    assert "function dpDl(t) { var d = pbxDl(5600, t); return d < 0 ? d + 5600 : d; }" in js
    assert "function dpFlow(a) { a.style.animationDelay = dpDl(+a.getAttribute('data-o')) + 'ms'; a.classList.add('fw'); }" in js
    assert "pqa('.dpx-f').forEach(dpFlow);" in js, "итог без анимации — артефакты в цикле"
    for gone in ("dpx-b", "dpxBu", "dpxLp", "dpLoop", "--cr", "g.cr", "g.af", "* cr * up"):
        assert gone not in js + css, ("конфетти и подпрыгиваний над цилиндром больше нет", gone)
    assert not re.search(r"dpx-l(?!n)", js + css), "и прежних артефактов в цикле (.dpx-l) — тоже"
    assert ".dpx-ar { position: absolute; z-index: 3; font-size: var(--af); line-height: 1; color: #b08cff; opacity: 0;" in css and ".dpx-ar.o { color: #ff9d5c; }" in css
    assert ".dpx-ar.fw { animation: dpxFw 5.6s linear infinite both; }" in css
    fw = css[css.index("@keyframes dpxFw {"):]
    fw = fw[:fw.index("} }") + 3]
    assert "0% { opacity: 0; transform: translate(-50%, -50%) scale(0.5);" in fw, "выходит из цилиндра"
    assert "20% { opacity: 1; transform: translate(calc(-50% + var(--x)), calc(-50% + var(--y))) scale(0.85);" in fw, "доезжает до кольца за 20 % цикла"
    assert "24%, 100% { opacity: 0;" in fw, "тает у кольца, до своей следующей доли его не видно"
    # доли не накладываются: при пяти системах доля — 20 % цикла, путь — до 20 %, тает — к 24 % (следующий только выходит)
    assert 5600 / 5 >= 0.20 * 5600
    # ИИ-сотрудник — слева, уже собран; с «Плейбука» — из центра плавным переездом (translate), карточки и энергия гаснут
    assert "S.st.innerHTML = en + dpSys(d, g, S.W, S.H, false) + tb + agHTML(L, 'dpx-ag' + (k ? ' on' : ' hg'), '100%', g);\n    agAll(pq('.dpx-ag'));" in js
    assert "var p = g.C[q], box = ' style=\"left:' + fx(p.x - g.cw / 2) + 'px;top:' + fx(p.y - g.rh / 2) + 'px;width:' + fx(g.cw) + 'px;height:' + fx(g.rh) + 'px\"';" in js
    assert "pbxLater(function () { pqa('.dpx-tb, .dpx-en .pbx-en').forEach(function (e) { e.classList.add('out'); }); pq('.dpx-ag').classList.add('hg'); }, 250);" in js
    assert "ag.style.translate" not in js and "';translate:'" not in js, "ИИ-сотрудник не переезжает (FR-SITE227)"
    assert "pqa('.dpx-sy').forEach(function (y, q) { pbxLater(function () { y.classList.add('on'); }, 750 + q * 110); });" in js
    # энергия «Плейбука» в начале «Установки» — с той же фазы (общие часы)
    assert "en += '<path class=\"pbx-en ' + o[1] + ' on\" style=\"animation-delay:' + ed + 'ms\"" in js
    for gone in ("pbxFill", "#dpk", ".pbx-rn", "var DPS", "var DPF", "DPB", "dpS2", "dpx-tab", "dpxRun", ".dpx.live", "PBXC", "pbxGl", "agRefill", "spx-f"):
        assert gone not in html, gone
    assert "    dp: { build: dpBuild, steps: [dpS0, dpS1], k: [dpK, dpS1], end: dpEnd },\n" in js
    # без свечений и без отскоков; при reduced motion — без переходов и анимаций, артефактов нет
    for bad in ("box-shadow", "blur("):
        assert bad not in css, bad
    for cb in re.findall(r"cubic-bezier\(([^)]*)\)", css + js):
        y1, y2 = (float(x) for x in cb.split(",")[1::2])
        assert 0 <= y1 <= 1 and 0 <= y2 <= 1, ("без отскока", cb)
    assert ("@media (prefers-reduced-motion: reduce) {\n    .pbx-say, .pbx-nd, .pbx-e, .pbx-eh, .pbx-el, .pbx-ag, .pbx-ag .pc, .pbx-en, .dpx-sy, .dpx-sy .nm, "
            ".dpx-sy > i, .dpx-sy .g1, .dpx-ln path, .pbx-txt mark, .ctx-in, .ctx-w path, .ctx-l, .ctx-m { transition: none !important; }\n"
            "    .pbx-wave i, .pbx-cur, .pbx-en.on, .dpx-ln path.on { animation: none !important; }\n    .dpx-ar, .ctx-f, .ctx-k, .ctx-h { display: none !important; }") in css
    # подписи сцен (aria) на двух языках
    for k in ("scmap", "scpb", "scdp", "scpc"):
        assert html.count("%s: '" % k) == 2 and 'data-i18n-aria="%s"' % k in html, k
    assert "scdp: 'ИИ-сотрудник подключается к рабочим системам'" in html and "scdp: 'The AI employee connects to your work systems'" in html


def test_private_contour_scene():
    """FR-SITE348. Владелец 29.12: «"Support after launch" — тупая вкладка… у нас единоразово, а не на постоянке», «вместо этого давай
    сделаем в закрытом контуре это все тоже так вот продолжи как до этого было». После «Внедрения» — та же команда и те же системы, только
    вокруг них встаёт стена компании: внутри появляется своя модель, артефакт летит наружу, а стена его возвращает, и от Андре прилетает
    ключ. Ни замков, ни щитов, ни свечений; тезис — в заголовке, четыре подписи — по шагам. Кнопка экрана открывает окно #tkx — то же,
    что строка в ценах: отдельного окна «Узнать больше» у контура нет."""
    html = _html()
    js, css = _scenes()
    sec = html[html.index('<section class="slide sc-s" id="private" data-head="bubble">'):]
    sec = sec[:sec.index("</section>")]
    assert '<p class="kicker st"><span data-i18n="pc.k">Закрытый контур</span></p>' in sec and "'pc.k': 'Private deployment'" in html
    assert ('<h2 class="h2 st" data-i18n="pc.h"><span class="l"><span class="pv">Данные</span> остаются</span><span class="l">в вашей '
            '<span class="go">компании</span></span></h2>') in sec
    assert """'pc.h': '<span class="l"><span class="pv">Your data</span> stays</span><span class="l">in <span class="go">your company</span></span>'""" in html
    assert sec.count("data-tk-open") == 2 and "data-more" not in sec and 'data-sc="pc"' in sec, "кнопка — в окно контура (#tkx)"
    assert "scpc: 'Тот же ИИ-сотрудник, его системы и своя модель — внутри контура вашей компании: данные наружу не выходят'" in html
    # сцена продолжает «Внедрение»: те же функции рисуют тех же сотрудника и системы — уже подключёнными (true, 'hg on')
    assert "    pc: { build: pcBuild, steps: [pcS0, pcS1], k: [pcK, pcS1], end: pcEnd }\n" in js
    pc = js[js.index("  function pcGeo("):js.index("  /* «Плейбук» продолжает «Маппинг»")]
    assert "var g = dpGeo(W, H), e = pkEdge(W)" in pc and "dpSys(d, g, W, H, true)" in pc and "agHTML(L, 'hg on', '100%', g)" in pc
    # слова: стена и модель — на двух языках, четыре подписи без цены и без «поддержки»
    assert "co: 'Ваша компания', md: 'Своя модель'" in js and "co: 'Your company', md: 'Your model'" in js
    # всё делает Андре сам — от первого лица, без «мы» и «коллег» (FR-SITE373; владелец 31.12: «все равно все я типа делаю»)
    caps = {"ru": ["Всё то же — внутри вашего контура", "Модель тоже ваша", "Наружу не уходит ничего", "Устанавливаю и передаю вам"],
            "en": ["The same team, now inside your walls", "The model is yours too", "Nothing gets out", "I install it and hand it over to you"]}
    for lg in caps:
        for i, c in enumerate(caps[lg]):
            assert "c%d: '%s'" % (i, c) in js, (lg, c)
    # стена белая: фиолетовое — ИИ, оранжевое — люди, а она — сама компания; растёт от середины низа двумя половинами к подписи
    assert ".ctx-w path { fill: none; stroke: #fff;" in css and "pcWall(g, -1," in pc and "pcWall(g, 1," in pc
    for gone in ("fa-lock", "fa-shield", "box-shadow", "blur("):
        assert gone not in sec + pc + css[css.index("  .ctx-in {"):css.index("  .ctx-h {")], gone
    # ход: стена → подпись → модель → два удара о стену → ключ; удар и ключ идут по кругу, пока экран открыт
    s1 = pc[pc.index("  function pcS1() {"):pc.index("  /* итог без анимации")]
    at = [s1.index(x) for x in ("pq('.ctx-w').classList.add('on')", "pq('.ctx-l').classList.add('on')", "pbxCap('c1'); pq('.ctx-m').classList.add('on')",
                                "dpGrow(pq('.ctx-ml path'), 520)", "pbxCap('c2'); pbxLater(function () { pcHit(n); }, 260)", "pbxCap('c3'); pcKey();", "round(n + 2)")]
    assert at == sorted(at), "сначала стена, потом модель, потом удары и ключ"
    # уменьшенное движение: итог сразу, ничего не летает
    assert "function pcEnd() {" in pc and ".dpx-ar, .ctx-f, .ctx-k, .ctx-h { display: none !important; }" in css
    # «Поддержки» нет ни экраном, ни словом в меню; старая ссылка ведёт сюда
    assert 'id="support"' not in html and "'nav.support'" not in html and "support: 'private'" in html[html.index("function hashIdx"):][:300]



def test_ten_functions_hold_together_end_to_end():
    """FR-SITE277 (владелец 07.12: «проверь что кейсы все реально правильные и четкие и там все в них сквозному прям по системам по
    ASIS TOBE что это действительно там все четко»). Каждая из десяти функций — один сквозной кейс через четыре экрана пути: рассказ →
    карта «как есть» (Маппинг) → «как будет» (Плейбук) → системы задач (Внедрение) → артефакты и новый случай (Сопровождение).
    1. Слова рассказа идут в том же порядке, что и карточки «как есть» (подсветка бежит по рассказу слева направо).
    2. Каждая карточка «как есть» перетекает ровно в одну карточку «как будет» (g); решение человека «как будет» — из решения «как
       есть» или новое.
    3. Каждая система из «как есть» (серые карточки) есть и во «Внедрении» — ни одна не пропадает по дороге (было: у «Аналитики» CRM,
       у «Инжиниринга» хелпдеск).
    4. У каждой задачи — своя система, и артефакт этой системы — то, что получается в задаче: «Составить КП» — КП, а не «Сделка»;
       «Написать посты» — пост, а не расписание; «Разослать и напомнить» — напоминание, а не встреча."""
    data = _pbx()
    assert [d["k"] for d in data] == ["mgmt", "hr", "sales", "support", "smm", "marketing", "analytics", "design", "dev", "eng"]
    lay = _lay()
    for d in data:
        L0 = lay[d["lay"]]
        dec = [e[0] for e in L0["e"] if len(e) > 2][0]
        flat = [j for grp in d["g"] for j in grp]
        assert sorted(flat) == list(range(len(L0["p"]))), ("каждая карточка «как есть» — ровно в одну «как будет»", d["k"])
        assert all(grp == sorted(grp) for grp in d["g"]) and len(d["g"]) == 4, d["k"]
        assert d["ru"]["t"][2][1] == "h" and d["g"][2] in ([], [dec]), ("решение человека — из решения «как есть» или новое", d["k"])
        for lang in ("ru", "en"):
            L = d[lang]
            pos = [L["say"].index(a[0]) for a in L["a"]]
            assert pos == sorted(pos), ("слова рассказа — по порядку карточек", d["k"], lang)
            assert [t[1] for t in L["t"]] == [t[1] for t in d["ru"]["t"]] and [a[2] for a in L["a"]] == [a[2] for a in d["ru"]["a"]], d["k"]
            assert [a[3] for a in L["a"] if a[2] == "s"] == [a[3] for a in d["ru"]["a"] if a[2] == "s"], d["k"]
        asis = [a[3] for a in d["ru"]["a"] if a[2] == "s"]
        deploy = [d["y"][i][0] for i in d["s"]]
        assert all(x in deploy for x in asis), ("система «как есть» есть и во «Внедрении»", d["k"], asis, deploy)
    flow = {d["k"]: [(t[0], d["y"][i][1], d["y"][i][4]) for t, i in zip(d["ru"]["t"], d["s"])] for d in data}
    assert flow == {
        "mgmt": [("Составить протокол", "Видеозвонок", "Запись"), ("Выделить задачи", "Трекер задач", "Задача"), ("Утвердить итоги", "Почта", "Письмо"),
                 ("Разослать и напомнить", "Календарь", "Напоминание")],
        "hr": [("Написать вакансию", "Документы", "Вакансия"), ("Отобрать резюме", "Почта", "Отклик"), ("Утвердить кандидатов", "ATS", "Кандидат"),
               ("Назначить интервью", "Календарь", "Интервью")],
        "sales": [("Оценить лид", "Телефония", "Звонок"), ("Составить КП", "Почта", "КП"), ("Утвердить цену", "CRM", "Сделка"),
                  ("Отправить и дожать", "Мессенджеры", "Сообщение")],
        "support": [("Собрать обращения", "Чат", "Вопрос"), ("Подготовить ответ", "База знаний", "Статья"), ("Проверить ответ", "Хелпдеск", "Тикет"),
                    ("Ответить клиенту", "Почта", "Письмо")],
        "smm": [("Предложить темы", "Заметки", "Идея"), ("Написать посты", "Telegram", "Пост"), ("Утвердить посты", "Планировщик", "Расписание"),
                ("Опубликовать и ответить", "Соцсети", "Комментарий")],
        "marketing": [("Собрать аудитории", "CRM", "Аудитория"), ("Запустить кампании", "Рекламный кабинет", "Объявление"),
                      ("Утвердить бюджет", "Веб-аналитика", "Конверсии"), ("Усилить и отчитаться", "Таблицы", "Отчёт")],
        "analytics": [("Собрать данные", "ERP", "Выгрузка"), ("Построить отчёт", "BI", "Дашборд"), ("Проверить выводы", "Таблицы", "Сводка"),
                      ("Разослать отчёт", "Почта", "Отчёт")],
        "design": [("Разобрать ТЗ", "Трекер задач", "ТЗ"), ("Сделать варианты", "Редактор", "Макет"), ("Выбрать вариант", "Мессенджер", "Выбор"),
                   ("Подготовить форматы", "Диск", "Исходники")],
        "dev": [("Разобрать задачу", "Трекер", "Задача"), ("Написать код", "Редактор кода", "Код"), ("Проверить код", "Репозиторий", "Пул-реквест"),
                ("Выкатить релиз", "CI/CD", "Сборка")],
        "eng": [("Собрать алерты", "Мониторинг", "Алерт"), ("Найти причину", "Логи", "Причина"), ("Утвердить исправление", "Хелпдеск", "Инцидент"),
                ("Написать разбор", "База знаний", "Разбор")]}
    # «Аналитика»: второй вход — отчёты отделов на почту (почта — и вход, и рассылка отчёта, как у «Поддержки»); «Инжиниринг»: исправление
    # человек утверждает в инциденте хелпдеска; по-английски артефакты — те же
    an = {d["k"]: d for d in data}
    assert an["analytics"]["ru"]["say"] == ("«Выгружаем данные из учётной системы, отчёты отделов приходят на почту, сводим всё в таблицу, "
                                            "проверяем цифры — не сходится, сводим заново, — и отправляем отчёт»"), "общими словами (ред. FR-SITE304)"
    assert not [d["k"] for d in data for lang in ("ru", "en") if any(b in d[lang]["say"] for b in ("Zoom", "Notion", "1С", "Excel", "Figma",
                                                                                                    "Jira", "GitHub", "Instagram"))], \
        "и в рассказе сотрудника — без названий сервисов (FR-SITE304)"
    assert an["analytics"]["en"]["a"][1] == ["by email", "Receive reports", "s", "fa-envelope"] and "CRM" not in str(an["analytics"])
    assert "Серверы" not in str(an["eng"]) and [y[5] for y in an["eng"]["y"]] == ["Alert", "Incident", "Root cause", "Postmortem"]
    assert an["mgmt"]["y"][2][3:] == ["fa-bell", "Напоминание", "Reminder"]
    # по-английски ИИ-сотрудник поддержки — как «AI Sales Rep», без «agent» (на сайте «агентов» нет)
    assert an["support"]["en"]["b"] == "AI Support Rep" and all("agent" not in d["en"]["b"].lower() for d in data)



def test_path_card_labels_fit_narrow_phones():
    """FR-SITE279 (владелец 07.12: «финально проверь что на всех любых размерах все ок отображается»). На телефоне 320 и 360 px карточка
    схемы — 96 px, подпись — 72 px: обрезались «Опубликовать посты», «Масштабировать лучшее», «Квалифицировать лид», «Сделать макет
    постов» (третьей строкой) и «Receive applications». Теперь на узком телефоне поля карточки и зазор у значка меньше — подпись на 5 px
    шире; слова длиннее любого места заменены («Оценить лид», «Усилить лучшее», «Усилить и отчитаться»); не влезает и так — кегль этой
    карточки меньше по 0,5 px, но не меньше 9,5 px (pbxNmFit). Карточки значком над словами (.vt) — свои правила."""
    html = _html()
    # подпись системы там чуть плотнее: «Рекламный кабинет» — между стеной контура и кругом, не касаясь ни того, ни другого (31.12)
    assert ".pbx-nd { gap: 0.32rem; padding: 0 0.4rem; } .dpx-sy .nm { letter-spacing: -0.03em; } }" in html
    assert "g.P.forEach(function (o, i) { var m = (g.ax - g.x0 - 5) / g.z - g.hw[g.C[i].sd < 0 ? 0 : 1]; o.x = g.ax + clamp(o.x - g.ax, -m, m); });" in html
    nm = html[html.index("  function pbxNmFit(box) {"):]
    nm = nm[:nm.index("\n  }\n") + 4]
    assert "$$('.pbx-nd:not(.vt) .nm', box)" in nm and "fs > 9.5" in nm and "fs -= 0.5" in nm
    assert "pbxNmFit(ops); pbxNmFit(tb);" in html and "agAll(pq('.dpx-ag')); pbxNmFit(S.st);" in html
    vt = html[html.index("  function agVt(nd, now, cw) {"):]
    vt = vt[:vt.index("\n  }\n")]
    # значок над словами — свой кегль: по длинной из двух строк, целыми словами (agFs, FR-SITE371)
    assert "if (n) agFs(n, cw - 14.5);" in vt
    fs = html[html.index("  function agFs(n, w) {"):]
    fs = fs[:fs.index("\n  }\n")]
    assert "n.style.fontSize = '';" in fs and "i = w / (0.6 * k); if (i < parseFloat(getComputedStyle(n).fontSize)) n.style.fontSize = i.toFixed(2) + 'px';" in fs
    # данные: подпись — не больше двух строк по 12 знаков (12 знаков JetBrains Mono 10,5 px — 75,6 px при месте 76,8 px)
    def lines(text, width=12):
        out, cur = [], ""
        for w in text.split():
            assert len(w) <= width, ("слово шире карточки на узком телефоне", text)
            cur = w if not cur else (cur + " " + w if len(cur) + 1 + len(w) <= width else (out.append(cur) or w))
        return out + [cur]
    # имя ИИ-сотрудника в круге: слово через дефис целиком («ИИ-» / «маркетолог» — так было на телефоне до 31.12), кегль — по длинному слову
    assert "calc(var(--tw) * 0.104), calc((var(--tw) - 17px) / (var(--k) * 0.6)))" in html and "replace(/\\S+-\\S+/g, '<span class=\"nw\">$&</span>') + '</span><span class=\"pc\">'" in html
    for d in _pbx():
        for lang in ("ru", "en"):
            assert max(len(w) for w in d[lang]["b"].split()) <= 15, ("на круге в 100 px кегль имени стал бы ниже 9 px", d["k"], lang, d[lang]["b"])
            for label in [a[1] for a in d[lang]["a"]] + [t[0] for t in d[lang]["t"]]:
                assert len(lines(label)) <= 2, ("подпись карточки — в две строки", d["k"], lang, label)
    rus = {d["k"]: d["ru"] for d in _pbx()}
    assert rus["sales"]["t"][0][0] == "Оценить лид" and rus["marketing"]["a"][3][1] == "Усилить лучшее"
    assert rus["marketing"]["t"][3][0] == "Усилить и отчитаться"


def test_scene_captions_say_what_happens():
    """FR-SITE242 (владелец 06.12: «к этим всем анимациям некие подписи к анимациям красиво… чтобы было понятно, что происходит…
    чтобы я как человек заходил, и мне было все понятно, ненужные термины [не] использовались»). Над каждой из четырёх сцен — одна
    строка простыми словами, меняется по шагам анимации: Маппинг — «Вы рассказываете, как работаете» → «Из рассказа — карта процесса»;
    Плейбук — «Так процесс идёт сейчас» → «Задачи — ИИ, решение — человеку» → «Задачи собираются в ИИ-сотрудника»; Установка — «У каждой
    задачи — своя система» → «ИИ-сотрудник работает в ваших системах»; Сопровождение — «ИИ-сотрудник делает задачи» → «Новый случай —
    показатели просели» → «Человек даёт пример — ИИ учится» → «Работа снова стабильна» (и по кругу). Фиолетовым — ИИ, оранжевым — человек
    и просадка, как на схемах; по-английски — то же. Строка не длиннее 44 знаков — одна строка и на телефоне; без «AS-IS», «TO-BE»,
    «агентов» и прочих терминов. Смена — плавно: старая гаснет, новая проступает; тот же ключ на том же языке — без мигания. Строка — для
    глаз (aria-hidden): у сцены есть своя подпись для чтения с экрана. Ред. 06.12 (FR-SITE245; владелец: «сверху подпись серая, потом
    анимация, потом выборы из менеджмента и т. д.»; «в подписи не надо цветов»): строка — серая, простым текстом, без выделения слов
    цветом; над сценой, вкладки функций — под сценой; «Человек даёт пример — ИИ учится» → «Человек решает — ИИ учится» (решение человека,
    FR-SITE254). Ред. 06.12, вечер: FR-SITE257 (владелец: «", как вы работаете Вы рассказываете, как работаете" — нет, типа я беру у вас
    интервью») — первая строка «Маппинга» не повторяет заголовок, а говорит, что происходит: «Беру у вас интервью» (EN «I interview your
    team»); FR-SITE259 («подписи анимаций под ними, а выбор смм и тд сверху над анимацией») — строка под сценой, вкладки — над ней.
    Ред. 06.12, ночь (3): FR-SITE261 (владелец: «"Из рассказа собираю карту бизнес-процесса" и тд что я делаю на каждом шаге», «ищу
    точки автоматизации») — каждая строка от первого лица: что на этом шаге делает Андре (по-английски — с «I …»); заголовок экрана
    строка не повторяет; в одну строку и на телефоне 360 px — подпись шириной 328 px, 12,5 px моноширинным, 0,6 em на знак.
    Ред. 06.12, ночь (FR-SITE268; владелец: «и на русском "решать задачи"», «и английскую поменяй на solve»): «Слежу, как
    ИИ-сотрудник решает задачи» (было «делает задачи»), по-английски — «I watch the AI employee solve tasks» (было «do the tasks»).
    Ред. 07.12 (FR-SITE275; владелец: «"I retrain the AI on a human decision" — давай не I, а просто друг за другом не только Я, но
    и Вы и что еще чтобы разнообразие было»): строки — по очереди от разных лиц: я, вы, мы, ИИ и сами вещи; две соседние строки не
    начинаются с одного лица. Ред. 23.12 (FR-SITE335): «ИИ-сотрудник работает в ваших системах» слово в слово повторял заголовок экрана
    «Внедрение» — теперь говорит, что происходит на сцене: «ИИ-сотрудник сам берёт из них данные» (из систем строкой раньше). Ред. 29.12 (FR-SITE348): вместо четырёх строк «Сопровождения» —
    «Закрытый контур»: «Всё то же — внутри вашего контура» → «Модель тоже ваша» → «Наружу не уходит ничего» → «Мы устанавливаем и
    передаём вам»; последние две — по кругу."""
    html = _html()
    js, css = _scenes()
    m = re.search(r"  var CAP = (\{.*?\});\n", js, re.S)
    assert m, "подписи к анимациям"
    cap = _js_value(m.group(1))
    keys = ["m0", "m1", "p0", "p1", "p2", "d0", "d1", "c0", "c1", "c2", "c3"]
    assert sorted(cap["ru"]) == sorted(keys) == sorted(cap["en"])
    for lang in ("ru", "en"):
        for k in keys:
            t = cap[lang][k]
            plain = t
            assert 10 <= len(plain) <= 38, ("одна строка простыми словами", lang, k, plain)
            assert "<" not in t and "&" not in t, ("простым текстом, без выделения цветом", lang, k)
            for term in ("AS-IS", "TO-BE", "агент", "agent", "LLM", "пайплайн", "pipeline", "workflow"):
                assert term.lower() not in plain.lower(), ("без терминов", lang, k, term)
    # ред. 31.12 (FR-SITE371, FR-SITE373): строка крупнее (14 px), поэтому короче — до 38 знаков; устанавливает и передаёт сам Андре — «я», а не «мы»
    assert [cap["ru"][k] for k in keys] == [
        "Беру у вас интервью", "Ваш рассказ становится картой процесса", "Вместе ищем точки автоматизации", "ИИ берёт задачи, люди — решения",
        "Собираю задачи в ИИ-сотрудника", "У каждой задачи — своя система", "ИИ-сотрудник сам берёт из них данные",
        "Всё то же — внутри вашего контура", "Модель тоже ваша", "Наружу не уходит ничего", "Устанавливаю и передаю вам"]
    assert [cap["en"][k] for k in keys] == [
        "I interview your team", "Your story becomes a process map", "Together we find what to automate",
        "AI does the work, people decide", "I turn the tasks into an AI employee", "Every task gets its own system",
        "The AI employee pulls data from them", "The same team, now inside your walls", "The model is yours too", "Nothing gets out",
        "I install it and hand it over to you"]
    # не только «я» (FR-SITE275, ред. FR-SITE261): строки от разных лиц — я, вы, мы вместе, ИИ и вещи; соседние — не от одного лица
    en = [cap["en"][k] for k in keys]
    assert sum(t.startswith("I ") for t in en) == 3 and "I retrain" not in " ".join(en) and not any(t.startswith("We ") for t in en)
    for who in ("I ", "Your", "Together we", "AI ", "The AI"):
        assert any(t.startswith(who) for t in en), who
    assert all(not (a.startswith("I ") and b.startswith("I ")) for a, b in zip(en, en[1:])), "две строки подряд с «I»"
    ru = [cap["ru"][k] for k in keys]
    for who in ("Беру ", "Ваш ", "Вместе ", "ИИ ", "ИИ-сотрудник ", "Устанавливаю "):
        assert any(t.startswith(who) for t in ru), who
    assert "Дообучаю" not in " ".join(ru) and "Держу" not in " ".join(ru)
    # в одну строку на телефоне 360 px (подпись 328 px, 14 px, 0,6 em на знак)
    for lang in ("ru", "en"):
        for k in keys:
            assert len(cap[lang][k]) * 0.6 * 14 <= 328, ("в одну строку и на телефоне", lang, k)
    # заголовки экранов строки не повторяют: «Расскажите, как вы работаете», «ИИ-сотрудники работают в ваших системах», «Данные
    # остаются в вашей компании»
    for gone in ("Расскажите", "Вы рассказываете", "Подключите", "ваших системах", "Данные остаются", "Connect AI", "your systems", "data stays"):
        assert all(gone.lower() not in cap[lang][k].lower() for lang in ("ru", "en") for k in keys), gone
    # строка — под каждой из четырёх сцен, сразу за ней (FR-SITE259); над сценой — вкладки функций
    assert html.count('<p class="pbx-cap" aria-hidden="true"></p>') == 4
    for sc in ("map", "pb", "dp", "pc"):
        blk = html[html.index('data-sc="%s"' % sc):]
        blk = blk[:blk.index('<p class="pbx-cap" aria-hidden="true"></p>') + 40]
        assert blk.index('<div class="pbx-pick pk"') < blk.index('<div class="pbx-stage') < blk.index('<p class="pbx-cap"'), sc
        assert blk.count('<div class="pbx-stage') == 1 and "<section" not in blk, sc
        assert blk[:blk.index('<p class="pbx-cap"')].rstrip().endswith("</div>"), ("подпись — сразу под сценой", sc)
    # каждый шаг ставит свою строку
    for fn, k in (("pbxS0", "m0"), ("pbxS1", "m1"), ("mapEnd", "m1"), ("pbxA", "p0"), ("pbxK", "p0"), ("pbxS2", "p1"), ("pbxBirth", "p2"),
                  ("dpS0", "d0"), ("dpK", "d0"), ("dpS1", "d1"), ("dpEnd", "d1"), ("pcS0", "c0"), ("pcK", "c0"), ("pcEnd", "c3")):
        i = js.index("  function %s(" % fn)
        body = js[i:js.index("\n  function ", i + 10)]
        assert "pbxCap('%s')" % k in body, (fn, k)
    pc1 = js[js.index("  function pcS1() {"):js.index("  function pcEnd() {")]
    for k in ("c0", "c1", "c2", "c3"):
        assert "pbxCap('%s')" % k in pc1, ("история «Закрытого контура» — с подписями", k)
    # смена плавная: старая гаснет (.out), через 0,22 с — новая; тот же ключ на том же языке — ничего не делаем
    pc = js[js.index("  function pbxCap(k) {"):]
    pc = pc[:pc.index("\n  }\n") + 4]
    assert "var c = pq('.pbx-cap'), id = state.lang + k;" in pc and "if (!c || c._k === id) return;" in pc
    assert "c._k = id; c.classList.add('out'); clearTimeout(c._t);" in pc
    assert "c._t = setTimeout(function () { c.textContent = CAP[state.lang][k] || ''; c.classList.remove('out'); }, 220);" in pc
    assert "innerHTML = CAP" not in js
    # серая, обычного начертания, 14 px — читается и с телефона (FR-SITE371); отступ от сцены — --cpm (на телефоне плотнее)
    assert (".pbx-cap { min-height: 1.35em; margin: var(--cpm, 0.6rem) 0 0; font: 500 14px/1.35 var(--fd); color: var(--tx2); text-align: center; "
            "transition: opacity 0.22s ease; }") in css
    assert ".pbx-cap.out { opacity: 0; }" in css and ".pbx-cap b" not in css, "без выделения цветом"


def test_experiments_tagline_and_playbook_layouts():
    """FR-SITE243 — эксперимент, только по адресу с ?x=1 (без него страница как обычно); FR-SITE244 — эксперимент окончен; FR-SITE255 —
    снят. FR-SITE243 (владелец 06.12: «в тайтле… там, где Андрей и консультант написано… чтобы типа снизу было написано…»; ред. 06.12:
    «неровно всё, микрофон по центру выровнять, в подписи не надо цветов, там тот же шрифт и написано „Рост бизнеса без роста штата“ — и
    на англ одинаковые слова»; «"Andre AI | ИИ-консультант / Масштабируй бизнес без роста штата" — это тоже по серединке, по центру
    бейджа выровни»; «поч не ровно»): плашка «Andre AI | ИИ-консультант» — в две строки, под именем и ролью — «Рост бизнеса без роста
    штата» (по-английски — «Business growth without headcount growth») тем же шрифтом, что роль (12 px, прописные, белым на 80 %), без
    цветов; обе строки — по центру друг под другом, звук слева — по середине высоты плашки, поля сверху и снизу равные; плашка — по
    ширине строк (стоит от середины экрана); по-английски на узком телефоне кегль строки чуть меньше — до края экрана не ближе 16 px;
    субтитры ролика над плашкой поднимаются на её прибавку. FR-SITE244: раскладка «Плейбука» больше не эксперимент — выбран вариант c, у
    всех четырёх сцен подпись над анимацией, вкладки под ней (FR-SITE245); переключателя «Вариант X · n/4», ?pl= и data-lay нет.
    FR-SITE255 (кружок с видео на телефоне вверху по центру, ?bub=top) — попробован и снят: владелец 06.12 — «херня давай как было внизу
    справа»; кружок — справа внизу, как был."""
    html = _html()
    # адрес запоминается до того, как страница его перепишет
    head = html[:html.index("</head>")]
    assert "window.AIT_Q = location.search;" in head
    sp = html[html.index('<div class="speaker">'):]
    sp = sp[:sp.index("</div>")]
    assert ('<span class="sp-t"><span class="sp-1"><b>Andre AI</b><span class="sep">|</span><span class="role" data-i18n="speaker.role">'
            'ИИ-консультант</span></span><span class="tag" data-i18n="speaker.tag">Рост бизнеса без роста штата</span></span>') in sp
    assert sp.index('<button class="snd"') < sp.index('<span class="sp-t">'), "звук — слева"
    assert "'speaker.role': 'AI Consultant', 'speaker.tag': 'Business growth without headcount growth'," in html
    css = html[:html.index("</style>")]
    # без эксперимента обёртки строк не участвуют в раскладке — плашка как была: звук, имя, черта, роль в один ряд
    assert ".speaker .sp-t, .speaker .sp-1 { display: contents; }" in css and ".speaker .tag { display: none; }" in css
    for r in (".x-tag .speaker { width: max-content; padding-top: 0.3rem; padding-bottom: 0.3rem; }",
              ".x-tag .speaker .sp-t { display: flex; flex-direction: column; align-items: center; gap: 0.15rem; }",
              ".x-tag .speaker .sp-1 { display: flex; align-items: center; gap: 0.45rem; }",
              "@container stage (min-width:1024px) { .x-tag .speaker .sp-1 { gap: 0.7rem; } }",
              ".x-tag .speaker .tag { display: block; font-size: 12px; line-height: 1.3; color: rgba(255,255,255,0.8); text-transform: uppercase; "
              "letter-spacing: 0.08em; }",
              "html[lang=en].x-tag .speaker .tag { font-size: min(12px, calc((100cqw - 2 * 16px - 76px) / 25.6)); letter-spacing: 0.04em; }",
              ".x-tag .caption { top: calc(var(--heroH) - 4.75rem); }",
              "@container stage (min-width:1024px) { .x-tag .caption { top: auto; bottom: calc(8% + 4.25rem); } }"):
        assert r in css, r
    # строка — тем же шрифтом, что роль, и без цветов
    assert ".speaker .role { font-size: 12px; color: rgba(255,255,255,0.8); text-transform: uppercase; letter-spacing: 0.08em; }" in css
    for gone in (".tag .go", ".tag .pv", 'data-i18n="speaker.tag">Масштабируй', "'speaker.tag': 'Scale", "grid-template-columns: auto auto auto 1fr",
                 "100cqw - 103px"):
        assert gone not in html, ("строка без цветов и прежней сетки", gone)
    # эксперимент — только класс x-tag по ?x=; раскладок «Плейбука» (FR-SITE244) и кружка вверху (FR-SITE255) больше нет
    x = html[html.index("/* эксперимент (FR-SITE243): ?x=1"):]
    x = x[:x.index("</script>")]
    assert ("(function () {\n  var Q = window.AIT_Q || location.search;\n  if (/[?&]x=/.test(Q)) document.documentElement.classList.add('x-tag');\n})();"
            in x), "без ?x — ничего не меняется"
    for gone in ("data-lay", "x-sw", "pl=", "'Вариант '", "'Layout '", "bub-top", "bubUp", "bub=top"):
        assert gone not in html, ("раскладок «Плейбука» и кружка вверху нет", gone)


def test_reduced_motion_has_no_transitions_that_delay_layout():
    """NFR-SITE120. При prefers-reduced-motion переходов нет вовсе. Прежнее правило «длительность 0,001 с» у всех элементов при
    transition-property по умолчанию all само заводило переход на любое свойство: раскладка, читающая размеры сразу после правки стилей
    (высота сцен пути — pathFit, отступы телефона — mobLayout), получала прежнее значение, и сцена строилась по старой высоте —
    ИИ-сотрудник стоял в «Плейбуке» на 128,5 px, а в «Установке» — на 141 (375×812, 360×760, 360×700; зависело от того, когда догрузился
    шрифт). В браузере с reduced motion (375×812, 360×760, 390×664; прямой заход на «Плейбук», «Установку», «Сопровождение» и переход с
    первого экрана) — место одно и высота сцен та же, что без него."""
    html = _html()
    css = html[:html.index("</style>")]
    rm = "".join(re.findall(r"@media \(prefers-reduced-motion: reduce\) \{\n.*?\n  \}", css, re.S))   # ниже — ещё и у окон (FR-SITE338)
    assert "*, *::before, *::after { animation-duration: 0.001s !important; animation-iteration-count: 1 !important; transition: none !important; }" in rm
    assert "transition-duration: 0.001s" not in css
    assert "transitionend" not in html, "конца перехода никто не ждёт — без переходов ничего не зависает"
    # ред. 30.12: радар «Диагностики» — сразу на последнем уровне, как его название и подпись
    assert ".slide.on .lvbar span::after { animation-delay: 0s; }" in rm, "шкала уровней — сразу вся"
    assert "rd.setCurrentTime(RM ? 10 : 0); } catch (e) {} if (RM) rd.pauseAnimations(); else rd.unpauseAnimations();" in html


def test_cta_clears_the_bubble_on_short_phones():
    """FR-SITE232 (заменяет FR-SITE230; владелец 06.12: «сделай кнопку "Начать ИИ-трансформацию" по середине кнопку на мобиле а не
    слева»). На невысоком телефоне (iPhone в Safari с панелями: 390×664, 393×659; 375×667, 360×640, 320×568) кружок задевал кнопку под
    рисунком, и она уходила влево. Теперь кнопка стоит по центру, а поднимается группа над ней — по шагам и ровно на нужное (ctaNeed —
    на сколько кнопке подняться, чтобы её скруглённый край был не ближе 8 px к кольцу кружка): «Диагностика» — отступы над рисунком и над
    кнопкой до 8 px, зазоры сетки до 8 px, отступ под надзаголовком до 8 px, радар ниже, но не ниже 96 px (ctaLift); четыре экрана пути —
    одинаково: зазоры, отступ под надзаголовком, сцена не ниже 150 px (pathLift). Группа по середине места над кружком не опускается ниже,
    чем он пускает. Поджатием не поднять (375×548 — iPhone SE в Safari с панелями) — группа не трогается, кнопка, как раньше, левее
    кружка ровно настолько, чтобы её край был не ближе 8 px к кольцу (запасной ход ctaClear; у края колонки — плотнее, --ck). В
    браузере (320×568, 360×640, 375×667, 390×664, 393×659, 390×844 — по центру, зазор до кольца 7–9 px; 375×548 — «Диагностика» по
    центру, путь и FAQ — левее кружка, зазор 8 px): кружок не закрывает кнопку ни на одном экране, рамка не прокручивается."""
    html = _html()
    need = html[html.index("  function ctaNeed(sl, cv) {"):]
    need = need[:need.index("\n  }\n") + 4]
    assert "if (!a || !fr || !pr || !pr.offsetWidth || !a.offsetWidth || !CTAV || !CV().m || bubTop(sl) == null) return 0;" in need
    assert "d = b.width / 2 + RINGP + rgap() + rc," in need, "не ближе rgap к кольцу (FR-SITE368); кнопка — капсула с полукругами радиуса h/2"
    assert "return Math.abs(dx) < d ? Math.max(0, Math.ceil(o.y + rc - (by - Math.sqrt(d * d - dx * dx)))) : 0;" in need
    # «Диагностика»: поднимаем, только если поднимет целиком (иначе — запасной ход), по шагам и ровно на нужное
    lift = html[html.index("  function ctaLift(sl, sp, txt, vis, cv) {"):]
    lift = lift[:lift.index("\n  }\n") + 4]
    assert "if (nd > room) return;" in lift
    assert "e.style.marginTop = Math.max(8, m - nd).toFixed(1) + 'px'; nd = ctaNeed(sl, cv);" in lift
    assert "if (nd > 0 && rg > 8) { sp.style.rowGap = Math.max(8, rg - nd / 2).toFixed(1) + 'px'; nd = ctaNeed(sl, cv); }" in lift
    assert "if (nd > 0 && km > 8) { k.style.marginBottom = Math.max(8, km - nd).toFixed(1) + 'px'; nd = ctaNeed(sl, cv); }" in lift
    assert "var rh = rd ? rd.getBoundingClientRect().height / (CV().k || 1) : 0;" in lift, "радар — SVG: offsetHeight у него нет"
    assert "if (nd > 0 && rh > 96) rd.style.maxHeight = Math.max(96, Math.floor(rh - nd)) + 'px';" in lift
    # четыре экрана пути — одинаково на всех четырёх, сцена не ниже 150 px и не ниже pm — трёх карточек столбиком по 1,3 · --rh с
    # промежутками (FR-SITE240): без нахлёста
    pl = html[html.index("  function pathLift(it, o) {"):]
    pl = pl[:pl.index("\n  }\n") + 4]
    assert "pm = pathPm(o.pbx);" in pl
    assert ("function pathPm(pbx) { return Math.max(150, 3 * Math.round((parseFloat(getComputedStyle(pbx).getPropertyValue('--rh')) || 0) * 1.3) "
            "+ 16); }") in html, "одна мера на поджатие (pathFit) и подъём (pathLift)"
    assert "if (nd > 2 * Math.max(0, rg - 8) + Math.max(0, km - 8) + Math.max(0, ph - pm)) return;" in pl
    assert "rg = Math.max(8, rg - nd / 2); it.forEach(function (q) { q.sp.style.rowGap = rg.toFixed(1) + 'px'; });" in pl
    assert "km = Math.max(8, km - nd);" in pl and "it.forEach(function (q) { q.txt.style.minHeight = th + 'px'; });" in pl, "текст — снова одной высоты"
    assert "if (ph > pm) it.forEach(function (q) { q.pbx.style.setProperty('--ph', Math.max(pm, ph - nd) + 'px'); });" in pl
    # подпись над сценой и вкладки под ней (FR-SITE242, ред. FR-SITE245) на невысоком телефоне — без лишних полей: группа почти не выше прежней
    assert "@container stage (max-width:1023px) and (max-height:760px) { .pbx { --cpm: 0.4rem; --pkm: 0.55rem; } }" in html
    fit = html[html.index("  function pathFit(phone) {"):html.index("  function pathLift(it, o) {")]
    assert "o.sp._vm = o.sp._air = null; liftOff(o.sp); });" in fit and "    if (o.cv) pathLift(it, o);\n  }" in fit
    assert fit.index("{ pathAir(it, o, low); return; }") < fit.index("var last = "), "телефон — ровные просветы (FR-SITE368), поджатие — у планшета"
    assert "cut = Math.min(Math.ceil(ex), Math.max(0, ph - pathPm(o.pbx)));" in fit, "сцена ниже, но не ниже pathPm"
    # группа над кружком поместилась, а кольцо кнопку по центру задевает (оно шире запаса bubTop) — поджатие тоже: раньше при ex ≤ 0 его
    # не было, и кнопка уходила влево (320×568, 360×640)
    assert "if (ex <= 0) return;" not in fit and fit.count("    if (ex > 0) {\n") == 2
    assert ("function liftOff(sp) { var k = $('.kicker', sp), rd = $('#radar', sp); sp.style.rowGap = ''; if (k) k.style.marginBottom = ''; "
            "if (rd) { rd.style.maxHeight = ''; $$('.lvnow, .lvbar, .rd-cap', sp).forEach(function (e) { e.style.margin = ''; }); } }") in html
    # раскладка: сброс → поджатие → по середине, но не ниже, чем пускает кружок → запасной ход
    mob = html[html.index("  function mobLayout() {"):html.index("  /* размер сцены поменялся (новая раскладка")]
    assert ("var cv0 = $('.cta-v', sp) || $('.cs-v', sp), low = !!cv0 && cv0.classList.contains('cta-v') && lowPh(); if (cv0) { cv0.style.marginTop = ''; ctaOff(cv0); } ctaClear(sl, cv0, true); "
            "if (!sl || !sl.classList.contains('sc-s')) liftOff(sp);") in mob, "у четырёх экранов пути поджатие ставит pathFit"
    i1 = mob.index("if (CTAV && sl && !sl.classList.contains('sc-s')) ctaLift(sl, sp, txt, vis, cv0);")
    i2 = mob.index("if (sh0 > 0) { var nd1 = ctaNeed(sl, cv0); if (nd1 > 0) sp.style.marginTop = Math.max(0, (parseFloat(sp.style.marginTop) || 0) - nd1) + 'px'; }")
    i3 = mob.index("        ctaClear(sl, cv0);\n        return;")
    assert i1 < mob.index("var lim0 = fr.clientHeight") < i2 < i3
    # запасной ход — прежний сдвиг влево (FR-SITE230): без перестройки строки, плотность — как у кнопки в ряду кружка FAQ
    fn = html[html.index("  function ctaClear(sl, cv, off) {"):]
    fn = fn[:fn.index("\n  }\n") + 4]
    assert "if (!cv || !cv.classList.contains('cta-v')) return;" in fn
    assert "cv.classList.remove('cta-x'); cv.style.removeProperty('--cx'); cv.style.removeProperty('--ck');" in fn
    assert "R = b.width / 2 + RINGP + rgap(), cl = frOff(inn, fr).x," in fn, "не ближе rgap к кольцу (FR-SITE368); левый край — край колонки"
    assert "var x1 = bx - Math.sqrt((R + rc) * (R + rc) - dy * dy) + rc, x0 = frOff(a, fr).x, w0 = a.offsetWidth;" in fn
    assert "if (x0 + w0 <= x1) return;" in fn, "кружок не задевает — по центру"
    assert "if (x1 - w0 >= cl) { cv.style.setProperty('--cx', Math.ceil(x0 + w0 - x1) + 'px'); return; }" in fn
    assert "if (w1 >= w0 || cl + w1 > x1) { cv.classList.remove('cta-x'); cv.style.removeProperty('--ck'); return; }" in fn, "не помещается и плотной — по центру"
    assert "cv.style.setProperty('--cx', Math.max(0, Math.round(frOff(a, fr).x - cl)) + 'px');" in fn
    assert "#cv .cta-x { position: relative; left: calc(-1 * var(--cx, 0px)); }" in html
    assert "#cv .cta-b .btn-s, #cv .cta-x .btn-s { width: calc(var(--btw) - (var(--btw) - var(--btn)) * var(--ck, 0)); font-size: calc(12px - 1px * var(--ck, 0));" in html
    # собранные страницы — без этого (кнопки под контентом у них нет, CTAV — false)
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        page = _read(rel)
        assert "#cv .cta-x" not in page, rel


def test_cta_under_the_content_and_left_column_in_place():
    """FR-SITE205 → ред. 05.12 (FR-SITE211, FR-SITE216, FR-SITE217). Телефон (владелец 04.12, ночь): «сначала тайтл с подтайтлом а ниже
    уже инфографика вся», «кнопка не прям внизу будет на мобиле, а просто ниже вот всего контента нижнего». Компьютер: «то, что справа,
    оно было не по левому выровнено, а по центру выровнено… то, что слева остается как было, вообще те же все места»; «каждый вот на
    каждом экране по центру». На телефоне кнопка экрана — под его контентом, группа «текст + рисунок + кнопка» по середине, экран не
    прокручивается, кружок не прячется. На компьютере левая колонка стоит, где стояла; рисунок — по центру правой части экрана (между
    правым краем текста и краем экрана), сцена 28…44rem; заходит на кружок — поднимается рисунок, колонка стоит. Подзаголовков над
    рисунками нет (FR-SITE216). Ред. 06.12 (FR-SITE247; владелец: «ии сотрудник по середине и для веба то же все это действует»):
    ИИ-сотрудник — посередине сцены, сцене справа нужно больше места — она до 44rem (было 40rem), колонку текста ставим, как будто
    сцена 40rem (было 32rem), — текст левее; ниже сцену не делаем — её высота и так по содержимому. Стили кнопки — только у главной; у кейсов кнопки нет. Ред. 05.12, вечер (FR-SITE226; владелец: «проверь,
    чтобы кнопка «Начать ИИ-трансформацию» не дергалась, чтобы вот между переходами было все очень плавно»): у кнопок переходы — только
    цвета, тени и сдвига при наведении; с transition: all кнопка тянула унаследованную смену видимости экрана и на соседних экранах пути,
    где экраны меняются в один кадр, 1–2 кадра была скрыта — мигала. В браузере (390×844 и 1440×900, покадрово, все переходы вниз и
    вверх): на соседних экранах пути кнопка не двигается и не пропадает ни на кадр, на остальных — едет плавно, без скачков в конце."""
    html = _html()
    btn = html[html.index("  .btn { display: inline-flex;"):]
    btn = btn[:btn.index("}")]
    assert "transition: background-color 0.3s ease, color 0.3s ease, border-color 0.3s ease, box-shadow 0.3s ease, transform 0.3s ease;" in btn
    assert "transition: all" not in re.sub(r"/\*.*?\*/", " ", html, flags=re.S), "переходы всего подряд тянут и видимость — кнопка мигает"
    pcss = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    for r in ("#cv .cta-v { display: none; }", "#cv .cta-s { display: none; }", "#cv #hero .cta-s, #cv #start .cta-s { display: inline-flex; }",
              "#cv .cta-v { display: flex; justify-content: center; margin: clamp(1.1rem, 3cqh, 1.6rem) 0 0; }",
              "#cv .vis-top > .vis { order: 0; margin: clamp(1.1rem, 3cqh, 1.8rem) 0 0; }", "#cv .vis-top > .cta-v { order: 1; }",
              # ред. 29.12 (FR-SITE346): у цен и FAQ кнопка — в колонке, как у всех, а не подвешена под текстом
              "#cv .fq-l, #cv .pr-h, #cv .cases-h { position: relative; }"):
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
    assert ".vt > .vis { justify-self: center; width: 100%; }" in html and ".vt .pbx { width: min(100%, 48rem); }" in html
    # рисунок — по центру места от текста до края экрана; сцена — не уже 28rem и не шире 44rem; на кружок — поднимается рисунок, не колонка
    dv = html[html.index("  function deskVt(sp, txt, vis, dx) {"):html.index("  var DENSE = ")]
    assert "if (sp.classList.contains('vt')) { vts.push([sp, txt, vis]); return; }" in html
    assert "if (vts.length) deskVts(vts);" in html
    # ред. 31.12 (FR-SITE371): вкладок над сценой нет — сцена до 48rem
    assert "if (sc0) vis.style.width = Math.round(Math.min(48 * rem, Math.max(Wf - te - 2 * g, Math.min(28 * rem, Wf - te - g - 12)))) + 'px';" in dv
    # колонка — как будто сцена 40rem посередине своей половины (FR-SITE247): у одного экрана и у четырёх экранов пути — одинаково
    assert "cw = vis.offsetWidth, w0 = Math.min(cw, 40 * rem), vb;" in dv
    assert "var cw = a[2].offsetWidth, w0 = Math.min(cw, 40 * rem), d = deskDx(a[0], a[1], a[2], { l: (cw - w0) / 2, r: (cw + w0) / 2 });" in dv
    assert "32 * rem" not in html, "прежняя мера колонки"
    # ниже сцену на компьютере не делаем — её высота по содержимому: на кружок она только поднимается
    vts = dv[dv.index("  function deskVts(list) {"):]
    assert "'--ph'" not in vts and "path.forEach(function (q) { deskBub(q[2], q[2].querySelector('.pbx')); });" in vts
    assert "var w = vb.r - vb.l, x = Math.max(te + g, Math.min((te + Wf - w) / 2, Wf - 12 - w)), mx = Math.round(x - (frOff(vis, fr).x + vb.l));" in dv
    assert "b.right" not in dv and "b.bottom" not in dv, "у rr() нет правого и нижнего края (было NaN — ширина сцены не ставилась)"
    assert "var dy = Math.min(p.y + el.offsetHeight - (b.top - gap), frOff(vis, fr).y - (hdr + 14));" in dv, "не выше шапки"
    assert "if (dy > 0.5) vis.style.top = -Math.round(dy) + 'px';" in dv and "sp.style.top = -" not in html, "колонка стоит"
    assert "vis.style.left = ''; vis.style.top = ''; vis.style.width = '';" in html, "сброс при каждом пересчёте"
    # цены и вопросы — тоже по центру правой части; на кружок — левее, не ближе отступа к тексту
    assert "function deskSide(sp, txt, el, full, gp) {" in dv
    assert "if (prR) deskSide(prR.parentNode, $('#pricing .pr-h'), prR); if (fqR) deskSide(fqR.parentNode, $('#faq .fq-l'), fqR, true);" in html
    # собранные страницы — без кнопки и её стилей
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        page = _read(rel)
        assert "#cv .cta-v" not in page and "html.bub-s #cv #bubble-probe" not in page and not re.search(r'class="[^"]*\bcta-v\b', page), rel
        # своя кнопка на лендинге — только у экрана цен (FR-SITE346); места .cta-v нет: по нему движок узнаёт главную (CTAV)
        assert len(re.findall(r'class="[^"]*\bcta-s\b', page)) == ("ai-strategy" in rel), rel


def test_cases_search_takes_the_button_place_on_the_phone():
    """FR-SITE219 (владелец 05.12: «давай где поиск он будет вместо кнопки на мобиле»). В мобильной версии (холст до 1023 px) строка
    поиска кейсов — на месте кнопки «Начать ИИ-трансформацию» других экранов: под лентами задач (.cs-v), с тем же отступом. Форма одна —
    её переносит csPlace() только при смене версии (обработчики остаются). Строка стоит, как кнопка других экранов: по центру, сразу
    под лентами, группа — по середине места над кружком (в ряд кружка её не ставит ctaBot — это только у FAQ, FR-SITE220). На
    компьютере место пустое и скрыто — поиск под заголовком, как был. У лендинга ИИ-стратегии кнопки под контентом нет — поиск под
    заголовком, как был (стили места — в блоке главной, csPlace — при CTAV)."""
    html = _html()
    cases = html[html.index('<section class="slide" id="cases"'):]
    cases = cases[:cases.index("</section>")]
    assert '<div class="cs-v st d3"></div>' in cases
    assert cases.index('<div class="vis cases-vis st d1">') < cases.index('<div class="cs-v st d3"></div>'), "место — под лентами задач"
    assert cases.index('<form class="cs-q" id="cs-q"') < cases.index('<div class="vis cases-vis'), "в разметке форма — под заголовком"
    assert ".cs-v { display: none; }" in html
    pcss = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    assert "#cv .vis-top > .cs-v { display: flex; justify-content: center; order: 1; margin: clamp(1.1rem, 3cqh, 1.6rem) 0 0; }" in pcss
    assert "#cv .cs-v .cs-q { margin-top: 0; width: var(--btw); }" in pcss, "стили места — только у главной"
    assert ("var q = $('#cs-q'), v = $('#cases .cs-v'), h = $('#cases .cases-h > div'); if (!q || !v || !h) return;\n"
            "    var to = CTAV && CV().m ? v : h; if (q.parentNode !== to) to.appendChild(q);") in html, "у лендинга (кнопки нет) — как было"
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        assert ".vis-top > .cs-v { display: flex" not in _read(rel), rel
    mob = html[html.index("  function mobLayout() {"):]
    assert mob.index("csPlace();") < mob.index("pathFit(phone);")
    assert "var cv0 = $('.cta-v', sp) || $('.cs-v', sp)" in html and "if (cv0) { cv0.style.marginTop = ''; ctaOff(cv0); }" in html, "отступ над строкой — как над кнопкой"
    assert "#cv .cta-b .cs-q" not in html and "srch" not in html, "в ряд кружка строку поиска не ставим — она под лентами"


def test_phone_faq_has_air_and_the_button_in_the_bubble_row():
    """FR-SITE220, ред. FR-SITE232 (владелец 05.12, снимок FAQ на 360×640: «тут как будто воздуха нет да и везде можно ж так растянуть
    чтоб кнопка пониже была»; про экраны с рисунком, снимок «Маппинг — было»: «мне так норм»; 06.12: «сделай кнопку "Начать
    ИИ-трансформацию" по середине кнопку на мобиле а не слева»). FAQ на телефоне и в мобильной версии главной: кнопка под списком уходит
    вниз и стоит по центру колонки — в ряду кружка (её середина на одной линии с конвертом, 8 px от кольца прогресса; кольцо — на RINGP
    px шире кружка), если кружок её там не задевает (планшет), иначе — над кружком (телефон). Над кнопкой по центру не помещается и
    закрытый список (375×548) — запасной ход, как раньше: в ряду кружка слева от него, от левого края колонки, не хватает места — плотнее
    ровно настолько, насколько нужно (--ck, ширина проверяется замером). Ред. 06.12 (FR-SITE252; владелец: «когда вопросы открываются —
    это ок, чтобы кнопка ниже уходила! это ок, что кружок может что-то перекрывать: мы изначально проектируем так, чтобы он не
    перекрывал, но если перекрыл — это ок, его оттащить можно»): раскрытый длинный ответ над кнопкой по центру не помещается и при
    строках в 4 px — кнопка не уезжает влево в ряд кружка, а остаётся по центру и уходит ниже, сразу под ответ (её обычный отступ), не
    ниже 10 px от низа экрана; строки — как у закрытого списка, внизу тесно — плотнее, до 4 px; кружок может зайти на кнопку. Ответ
    закрыли — кнопка обратно над кружком. Переезд — плавно, 0,3 с, как поля строк (прежние место и плотность без перехода, новые — с ним; переход
    плотности — только пока кнопка едет). Поля строк — до 0,85rem, список не ниже верха кружка; раскрытый ответ не доходит до кнопки — строки плотнее, плавно, не
    плотнее 4 px; экран не листается, заголовок стоит. Ширина кнопки меряется сразу (у .btn переходы только цвета, тени и сдвига —
    FR-SITE226) и после загрузки шрифта. На экранах с рисунком (диагностика, путь, кейсы) — как было: кнопка по центру сразу под контентом, сцены не растягиваются.
    Компьютер — без изменений. В браузере: 360×640, 375×667, 390×844, 412×915, 768×1024, RU и EN — зазор до кольца 8 px, каждый из восьми
    ответов без прокрутки и не доходит до кнопки; все экраны, кроме FAQ, на телефоне и компьютере — геометрия та же, что до правки.
    Ред. FR-SITE232 — в браузере 320×568, 360×640, 375×667, 390×664, 393×659, 390×844, 412×915, RU и EN: список закрыт — кнопка по центру
    над кружком, 7,5–8,5 px до кольца (320×568 — 6,4: холст уменьшен); раскрыт ответ на невысоком телефоне — кнопка в ряду кружка (как до
    правки), каждый из восьми ответов без прокрутки и не доходит до кнопки (12–21 px); 390×844 и 412×915 — по центру и с раскрытым
    ответом (25–27 px); 375×548 — в ряду кружка слева, 8 px до кольца.
    Ред. 31.12 (FR-SITE376): кнопка больше не ездит вовсе. Раскрытый ответ не помещается над ней — вопрос остаётся на экране один (.solo),
    заголовок и кнопка на месте; слова — вне кружка (проверка в браузере — test_render_faq_answer_is_never_under_the_face)."""
    html = _html()
    pcss = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    for r in ("#cv .cta-b { position: absolute; margin: 0; z-index: 3; }",
              # ред. FR-SITE346: плотная кнопка — от общей ширины (--btw) к своей (--btn)
              "#cv .cta-b .btn-s, #cv .cta-x .btn-s { width: calc(var(--btw) - (var(--btw) - var(--btn)) * var(--ck, 0)); font-size: calc(12px - 1px * var(--ck, 0));",
              "letter-spacing: calc(0.06em - 0.05em * var(--ck, 0)); gap: calc(0.6rem - 0.15rem * var(--ck, 0)); }",
              "#cv #faq .qa summary { transition: padding 0.3s ease; }", "#cv #faq .qa-mz .qa summary { transition: none; }"):
        assert r in pcss, r
    for gone in ("cta-gl", "cta-mz", "ctaGlide", "yAt"):
        assert gone not in html, (gone, "кнопка FAQ стоит на месте — ехать ей некуда")
    assert pcss.index("@container stage (max-width:1023px) {\n    #cv .cta-b {") > 0, "только мобильная версия"
    # замер — сразу: у кнопки размеры без переходов (FR-SITE226); место — только на главной, на телефоне, у экрана с кружком
    assert "ctaBot0" not in html and "a.style.transition = 'none'" not in html
    assert "  function ctaBot(sl, cv, side) {\n    if (!cv) return null;\n    var a = cv.firstElementChild;" in html
    assert ("cv.classList.remove('cta-b'); cv.style.left = cv.style.top = cv.style.width = ''; "
            "cv.style.removeProperty('--ck'); cv._y = cv._ct = null;\n    var pr = $('#bubble-probe'),") in html, "замер — с нуля"
    assert ("if (!CTAV || !CV().m || !a || !fr || !inn || !pr || !pr.offsetWidth || !sl || sl.getAttribute('data-head') !== 'bubble' || "
            "!cv.offsetHeight) return null;") in html
    # 8 px от кольца прогресса: кольцо — на RINGP шире кружка, то же число ставит placeAux
    assert "var RINGP = 5;" in html and "R = b.width / 2 + RINGP + rgap(true), m = ml" in html and "var pad = RINGP;" in html
    assert "R = b.width / 2 + 8," not in html, "считали от кружка без кольца — зазор до кольца был 3 px"
    assert ("yc = Math.min(m ? m.top + m.height / 2 : b.top + b.height - rc, fr.clientHeight - 10 - rc),\n"
            "        dy = Math.abs(yc - by), x1 = dy < R + rc ? bx - Math.sqrt((R + rc) * (R + rc) - dy * dy) + rc : cr,") in html
    # по центру: в ряду кружка → над кружком; запасной ход (side): от левого края → плотнее (с проверкой замером)
    bot = html[html.index("  function ctaBot(sl, cv, side) {"):]
    bot = bot[:bot.index("\n  }\n") + 4]
    i1 = bot.index("if ((cl + cr + w0) / 2 <= x1) return put((cl + cr - w0) / 2, yc - h / 2, true);")
    i2 = bot.index("if (!side) return put((cl + cr - w0) / 2, b.top - RINGP - rgap() - h, false);")
    i3 = bot.index("if (cl + w0 <= x1) return put(cl, yc - h / 2, true);")
    i4 = bot.index("for (;;) { cv.style.setProperty('--ck', k.toFixed(2)); if (k >= 1 || cl + a.offsetWidth <= x1) break; k = Math.min(1, k + 0.02); }")
    assert i1 < i2 < i3 < i4 and bot.rstrip().endswith("cv.style.removeProperty('--ck');\n    return null;\n  }")
    assert "cv._ct = Math.round(y); cv._g = g; cv._y = low ? Math.floor(b.top - (airPh() ? RINGP + rgap(true) : 10)) : Math.round(y) - g; return cv._y;" in html
    assert "var op = cv.offsetParent, o2 = op && op !== fr && fr.contains(op) ? frOff(op, fr) : { x: 0, y: 0 };" in html, "у FAQ — от колонки"
    # экраны с рисунком — как было (владелец: «мне так норм»): ctaBot их не трогает, сцены не растягиваются; только на низком телефоне
    # (FR-SITE367) кнопка и у них — в ряду кружка
    assert html.count("ctaBot(") == 11, ("два комментария в стилях, объявление, два вызова у FAQ (по центру, запасной) и шесть у низкого "
                                         "телефона (FR-SITE367, FR-SITE368): экраны пути, диагностика и цены — кнопку из потока и обратно в ряд кружка")
    mob = html[html.index("  function mobLayout() {"):html.index("  /* размер сцены поменялся (новая раскладка")]
    assert len(mob) > 2000 and "pathFit(phone);" in mob
    assert len(re.findall(r"if \(low\) (?:low = )?ctaBot\(sl, cv0, true\)", mob)) == mob.count("ctaBot(") == 3, "только на низком телефоне"
    assert "p0 * 1.3" not in html and "cv0._y" not in html and "o.cv._y" not in html
    assert ("var lim0 = fr.clientHeight - parseFloat(getComputedStyle(fr).paddingBottom), bot = function () {\n"
            "              var mb = 0, c, q; for (q = 0; q < sp.children.length; q++) { c = sp.children[q]; if (c.offsetHeight) mb = Math.max(mb, off(c) + c.offsetHeight); } return mb; },") in html
    # FAQ: строки свободнее; раскрыт ответ — плотнее, но не плотнее QM, и плавно; самый длинный ответ так не помещается — вопрос один на
    # экране (.solo), и так — у всех восьми, а не у того, кому повезло; пересчёт не посреди перехода; после шрифта — тоже
    fl = html[html.index("  function faqLoose(f, fr, qa, hd, cv) {"):html.index("  function pinFaq() {")]
    assert "var QM = 4.5, rows" in fl and fl.index("if (qc < 5) return false;") < fl.index("var solo = !!a && qp(faqTallest(qa), l1) < QM,") < fl.index("qa.classList.toggle('solo', solo);")
    assert "cap = 0.85 * (parseFloat(getComputedStyle(document.documentElement).fontSize) || 16), l1 = cv._y - y0," in fl
    assert "f._qt = Date.now();" in fl and fl.rstrip().endswith("return true;\n  }")
    css = html[html.index("  .qa.solo { border-top-color: transparent; }"):]
    assert ".qa.solo details:not([open]) { display: none; }" in css and "#cv #faq .qa.solo details p { margin: 0.35rem 0 0; font-size: 16px; line-height: 1.65; }" in css
    pf = html[html.index("  function pinFaq() {"):]
    j2 = pf.index("ok = !lowPh() && ctaBot(fl, cv1) != null && faqLoose(f, fr, qa, hd, cv1);")
    j3 = pf.index("if (!ok) { if (qp0) f.style.setProperty('--qp', qp0); ok = ctaBot(fl, cv1, true) != null && faqLoose(f, fr, qa, hd, cv1); }")
    j4 = pf.index("if (ok) { if (G) bubCls(state.i, state.headKind, true); return; }")
    assert j2 < j3 < j4 < pf.index("qa.classList.remove('solo');") < pf.index("ctaOff(cv1); f.classList.add('qa-mz');"), "по центру → в ряду кружка → под списком (компьютер)"
    # нажатие (телефон): раскладка — в том же кадре, вопрос едет к началу списка и обратно на своё место; при уменьшении движения — сразу
    assert "e.preventDefault(); all.forEach(function (o) { o.open = o === d && on; }); pinFaq();\n    if (RM || !d.animate || qa.classList.contains('solo') === was) return;" in html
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
    связь схемы не видна совсем; итог «Закрытого контура» без анимации — стена стоит, модель подключена, ключ у компании (FR-SITE348); сцены четырёх экранов
    одной высоты (строки платформ у «Установки» больше нет, FR-SITE208) — заголовки четырёх экранов при листании стоят. Ред. 06.12
    (FR-SITE247): сцена на компьютере — до 44rem (ИИ-сотрудник посередине, справа нужно больше места)."""
    html = _html()
    js, css = _scenes()
    assert ("  function fontLay() {\n    /* FAQ — тоже: ширина кнопки в ряду кружка (FR-SITE220) меряется шрифтом, запасной уже, и кнопка заходила на"
            " кольцо кружка */\n    var f = function () { placeLang(); mobLayout(); buildPath(); fitPricing(); fitOne(); pinFaq(); };\n"
            "    f(); requestAnimationFrame(function () { requestAnimationFrame(f); });\n  }") in html
    assert "document.fonts.ready.then(fontLay);" in html and "document.fonts.addEventListener('loadingdone', fontLay);" in html
    assert "document.fonts.addEventListener('loadingdone', function () {" not in html, "один обработчик — с двумя проходами"
    # ред. 31.12 (FR-SITE371): вкладок нет — пробной строки для них тоже; ширина кнопки функции задана в стилях
    assert "p.removeChild(pr);" not in html and "pkCut" not in html
    assert "opacity: 0; transition: stroke-dashoffset 0.55s cubic-bezier(0.65,0,0.35,1), opacity 0s linear 0.55s; }" in css
    pe = js[js.index("  function pcEnd() {"):]
    pe = pe[:pe.index("\n  }\n")]
    assert "pqa('.ctx-w, .ctx-l, .ctx-m').forEach(function (e) { e.classList.add('on'); });" in pe and "pq('.ctx-l').classList.add('key');" in pe
    assert ".pbx-stage { position: relative; height: var(--ph); }" in css and ".dpx .pbx-stage" not in css
    assert "Math.min(48 * rem, Math.max(Wf - te - 2 * g, Math.min(28 * rem, Wf - te - g - 12)))" in html


def test_scene_refits_on_resize_in_one_step():
    """FR-SITE249 (владелец 06.12: «когда на вебе меняю масштаб экрана, то все прямоугольники и прочее элементы плохо летят куда-то, а
    не плавно адаптируются красиво вместе с линиями»). Размер сцены поменялся (окно, масштаб, шрифт, язык) — сцена собирается заново
    под новый размер. Прошла — сразу её итог и без переходов (.pbx.sc.now): карточки, линии, подписи и системы встают на новые места
    разом, вместе (раньше карточки ИИ-сотрудника переезжали к местам за секунду — сцена «разлеталась»). Ещё идёт, а окно меняет
    посетитель (resize меньше секунды назад) — тоже сразу итог: при каждом шаге перетаскивания рисунок перестраивается, а не начинается
    заново; иначе (шрифт пришёл позже) — сначала, чтобы сцену увидели целиком. Размер тот же — ничего не трогаем. .now снимается
    через кадр — дальше переходы как обычно. В браузере (1440 → 1280 → 1100 → 1366, RU и EN, все четыре сцены, итог и посреди
    анимации): после каждого шага окна карточки, линии и подписи — на своих местах в том же кадре, без переездов."""
    html = _html()
    assert ".pbx.sc.now .pbx-stage *, .pbx.sc.now .pbx-stage *::before, .pbx.sc.now .pbx-stage *::after { transition: none !important; }" in html
    fn = html[html.index("  function pbxRefit() {"):]
    fn = fn[:fn.index("\n  }\n") + 4]
    assert "var rzAt = -1e9;\n  function pbxRefit() {" in html
    assert "if (!PB || PB._w == null) return;" in fn
    # ред. 31.12 (FR-SITE371): края сцены — доля её ширины (pkEdge), следить за краями вкладок больше не нужно — только за размером
    assert "if (!st || (Math.abs(st.offsetWidth - PB._w) < 1 && Math.abs(st.offsetHeight - PB._h) < 1)) return;" in fn, "размер тот же"
    assert "if (!PB._done && Date.now() - rzAt > 1000) { pbxPlay(pbxI, ''); return; }" in fn, "шрифт пришёл позже — сцена сначала"
    assert ("var sc = PB, S = scOf(); pbxClear(); sc.classList.remove('swap'); sc.classList.add('now'); sc._w = st.offsetWidth; "
            "sc._h = st.offsetHeight;\n    S.build(); S.end(); sc._done = true; void sc.offsetWidth;\n"
            "    requestAnimationFrame(function () { sc.classList.remove('now'); });") in fn
    # размер, под который сцена собрана, — при каждом запуске; итог отмечается в конце шагов и при reduced motion
    play = html[html.index("  function pbxPlay(i, from, hold) {"):]
    play = play[:play.index("\n  }\n") + 4]
    assert "PB._done = false; PB.classList.remove('swap'); PB._w = st.offsetWidth; PB._h = st.offsetHeight;" in play
    assert "if (RM) { S.build(); S.end(); PB._done = true; return; }" in play
    assert ("pbxLater(function () { PB.classList.remove('swap'); PB._w = st.offsetWidth; PB._h = st.offsetHeight; S.build(); "
            "scStep(S.steps, 0); }, 450);") in play
    assert "function scStep(L, k) { if (k >= L.length) { PB._done = true; return; }" in html
    # пересборка — в конце каждой раскладки (окно, шрифт, язык); событие resize помечает время
    mob = html[html.index("  function mobLayout() {"):html.index("  /* размер сцены поменялся (новая раскладка")]
    assert "if (G) bubCls(state.i, state.headKind, true);\n    pbxRefit();\n  }\n" in mob
    assert html.count("pbxRefit()") == 2, "объявление и вызов в конце раскладки"
    assert "window.addEventListener('resize', function () {\n    rzAt = Date.now(); measure();" in html


def test_phone_kicker_gap_and_even_footer():
    """FR-SITE250 (владелец 06.12: «"Цены / ИИ-трансформация в одной подписке" — расстояние тоже между ними большое на мобиле смотрю —
    пройдись по всем местам»): на телефоне и планшете надзаголовок ближе к заголовку — 0,7rem (было 1,3rem — почти целый кегль
    заголовка), как на компьютере; на всех экранах одно правило. FR-SITE251 (владелец 06.12, скрин финала: «поч не ровно»): подвал
    финала на телефоне — поля одинаковые слева и справа (3,6rem — как под письмо в углу), соцсети, ссылки и © — по оси экрана, как
    заголовок и кнопка (было 1rem слева и 3,6rem справа — ряд уезжал влево на ~21 px). В браузере (320×568, 360×640, 375×667, 390×844,
    412×915, RU и EN): у всех экранов зазор надзаголовок — заголовок 11 px, подвал — по оси экрана (±1 px), длинные ссылки по-русски
    переносятся по центру и не заходят под письмо; над подвалом у текста финала — 6,6rem (подвал в две строки)."""
    html = _html()
    assert "@container stage (max-width:1023px) { .kicker { margin-bottom: 0.7rem; } }" in html
    k = [m.group(0) for m in re.finditer(r"\.kicker \{[^}]*margin-bottom:[^}]*\}", html)]
    # исключение — надпись первого экрана на компьютере (FR-SITE285): отступ тот же, что у надписей других экранов на компьютере
    # (clamp до 1,3rem), за вычетом шага колонки; на телефоне у неё — те же 0,7rem
    hero_k = ".kicker { margin-bottom: calc(clamp(0.8rem, 2cqh, 1.3rem) - clamp(1.1rem, 2.6cqh, 1.9rem)); }"
    assert len(k) >= 1 and all("1.3rem" not in x for x in k if x != hero_k), k
    assert ".split .kicker { margin-bottom: 1.3rem; }" not in html, "прежний зазор — почти целый кегль заголовка"
    assert ("@container stage (max-width:1023px) { #start .hero-txt { padding-bottom: 6.6rem; } .scene .st-legal { bottom: calc(var(--safe-b, "
            "env(safe-area-inset-bottom, 0px)) + 0.55rem); padding: 0 3.6rem; gap: 0.2rem 1.1rem; font-size: 9px; } }") in html
    assert "padding: 0 3.6rem 0 1rem" not in html, "прежние поля — неровные"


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
    # ред. 14.12 (FR-SITE310, FR-SITE315; владелец: «про консалтинг это будет в целом отдельный блок»): консалтинг вернулся окном
    # «Под ключ» (его открывает строка в ценах) — вне окна слов о консультантах и консалтинге по-прежнему нет
    for a, b in (('<div class="tkx" id="tkx"', '<div class="mw" id="mw">'),):
        i = low.index(a); low = low[:i] + low[low.index(b, i):]
    for k in re.findall(r"'(tkx?\.[a-z0-9]+)'", html):
        low = re.sub(r"'%s': '(?:[^'\\]|\\.)*'," % re.escape(k), " ", low)
    for gone in ("ИИ-консультант", "AI consultant", "AI Consultant", "Консалтинг", "Consulting", "консультанта", "Ask AI Consultant"):
        assert gone not in low, gone
    assert "automation: ['" not in html, "вопроса перед консультантом нет"
    assert NAV_EN in html

def test_case_cards_show_results_not_problems():
    """FR-SITE169 (ред. 02.12 вечер), ред. 31.12 (FR-SITE374). «Где Find a task — сделай как было до этого: в 2 ряда… их можно тыкать,
    нажимать, и они идут — куча таких, и нет тайтла никакого». Две бегущие ленты задач (заголовки кейсов — как сказал бы человек); на
    карточке — снимок кейса и заголовок со стрелкой, как у карточек кейсов везде (FR-SITE290: «на сайте должны быть карточки с
    картинками… только тайтлы и картинка»), вместо белого значка; без подписи отдела; нажатие открывает кейс."""
    html = _html()
    sec = html[html.index('<section class="slide" id="cases"'):html.index('<section class="slide" id="pricing"')]
    assert "cs-card" not in html and "cs-tag" not in html and "Реальная история" not in sec and "cs.real" not in html
    assert sec.count('<div class="mq-row') == 2 and sec.count('<div class="mq-row rev">') == 1 and sec.count('<div class="mq-track">') == 2
    cards = re.findall(r'<a class="mc" href="/cases/ru/[^"]+" data-href-ru="[^"]+" data-href-en="[^"]+" data-case="([^"]+)"><img data-src="/assets/cases/thumb/([^"]+)\.jpg" '
                       r'alt="" width="640" height="360" decoding="async"><span data-i18n="mq\.(\d+)">(.+?)</span><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>', sec)
    assert 20 <= len(cards) <= 30 and len(cards) == sec.count('class="mc"'), len(cards)
    assert all(cid == img and os.path.exists(os.path.join(_ROOT, "assets/cases/thumb/%s.jpg" % img)) for cid, img, _, _ in cards), "снимок — этого же кейса"
    # снимки (0,7 МБ) грузятся, только когда до «Кейсов» осталось два экрана, — первый экран от них не медленнее
    assert "L = c < 0 || Math.abs(i - c) > 2 ? [] : $$('.mc img[data-src]');" in html and "m.src = m.getAttribute('data-src'); m.removeAttribute('data-src');" in html
    assert ".mc > img { position: absolute; inset: 0; z-index: -2; width: 100%; height: 100%; object-fit: cover; opacity: 0;" in html and ".mc > img.in { opacity: 1; }" in html
    # ред. 29.12: слово через дефис в карточке целое — «пилот ИИ-» / «автоматизации» рвалось на всех размерах
    whole = lambda t: re.sub(r'<span class="nw">([^<]+)</span>', r"\1", t)
    for t in [c[3] for c in cards] + re.findall(r"""'mq\.\d+': "((?:[^"\\]|\\.)*)\"""", html):
        assert not re.search(r"\w-\w", re.sub(r'<span class=\\?"nw\\?">[^<]+</span>', "", t)), t
        # 31.12: и число не отрывается от единицы — на телефоне стояло “…an A/B test in 1” / “day instead of 5”
        assert not re.search(r"\d (?:дн[яей]|день|час|минут|недел|раза?\b|days?\b|hours?\b|minutes?\b|weeks?\b|times\b|visits\b)", t), t
    d = json.loads(_read("assets/cases/ru.json"))
    by = {c[0]: c for c in d["cases"]}
    for cid, _, n, text in cards:
        assert whole(text).replace("\xa0", " ") == by[cid][2].replace("\xa0", " "), "в карточке — задача (заголовок кейса)"
        assert "'mq.%s': " % n in html, n
    assert ".mc > i { position: absolute; right: 1rem; bottom: 1.05rem; font-size: 12px; color: #fff;" in html, "стрелка — справа внизу"
    span = html[html.index(".mc > span {"):html.index(".mc > span {") + 400]
    assert "-webkit-line-clamp: 3" in span and "text-wrap: balance" in span, "до трёх строк, без одинокого слова в последней"
    assert "$$('.mc > span').forEach(function (el) {" in html, "не влезает в три строки — шрифт карточки меньше"
    assert "cxPlain" not in html, "нажатие открывает страницу кейса: карточка — обычная ссылка (FR-SITE293)"
    assert ".mq-row:hover .mq-track { animation-play-state: paused; }" in html
    assert "b.lastChild.textContent = c[2];" in html, "FR-SITE286: в карточке поиска — снимок и заголовок «Как … на N»"

def test_headline_accents_0312():
    """FR-SITE182 (владелец 03.12): «Tell me how — how белое», «AI Transformation of Your Company — Your оранж», «"AI solves" —
    фиолетов», «Scale your business (скейл белые, остальное оранж) your headcount — фиолетов»; лид ИИ-плейбука — «закидываешь в Claude
    или в Codex — и готов будет агент»."""
    html = _html()
    hero = html[html.index('<section class="slide'):html.index("</h1>")]
    assert '<span class="l" data-i18n="hero.l2">вашего <span class="go">бизнеса</span></span>' in hero, "FR-SITE234: «вашего» белым"
    assert "'hero.l2': 'of <span class=\"go\">Your Business</span>'" in html
    # ред. 04.12, ночь (FR-SITE201): «Расскажите, как вы работаете» — «как» белое, «вы работаете» — оранжевым;
    # ред. 06.12, ночь (FR-SITE234; владелец: «"Расскажите, как вы работаете" вы белым»): «вы» белым, оранжевым — «работаете»
    assert '<span class="l"><span class="pv">Расскажите</span>, как</span><span class="l">вы <span class="go">работаете</span></span>' in html
    assert """'s4.h': '<span class="l"><span class="pv">Tell me</span> how</span><span class="l"><span class="go">you work</span></span>'""" in html
    assert '<span class="l">Найдите <span class="go">свою задачу</span></span><span class="l">и как её <span class="pv">решает ИИ</span></span></h2>' in html
    assert """'s7.h': '<span class="l">Find <span class="go">your task</span></span><span class="l">and how <span class="pv">AI solves</span> it</span>'""" in html
    assert 'data-i18n="s10.l1">Масштабируйте <span class="go">бизнес</span></span>' in html
    assert "'s10.l1': 'Scale <span class=\"go\">your business</span><span class=\"hc\">,</span>', 's10.l2': 'not <span class=\"pv\">your headcount</span>'" in html
    # ред. 04.12, вечер (FR-SITE196): строки про Claude и Codex на экране «Внедрение» больше нет — «это в вопросах будет»; ред. 05.12
    # (FR-SITE216): подзаголовка «По плейбуку — сами или с моими коллегами» тоже нет
    assert 'data-i18n="dp.p"' not in html and "'dp.p'" not in html and "Playbook into Claude" not in html


def test_bubble_a_bit_bigger_0712():
    """FR-SITE284. Владелец 07.12: «кружок давай чуть побольше сделаем». Кружок с лицом крупнее примерно на 13%: компьютер —
    clamp(190px, 15.4cqw, 270px) вместо clamp(170px, 13.6cqw, 240px) (окно 1440 — 222 px вместо 196), телефон — 134 px вместо 120
    (уже 360 — 124 вместо 112); планшет в портрете (768) — как телефон, а не 104 px. Конверт — на ободке по той же формуле, раскладка
    (кнопки, цены, FAQ, радар) берёт размер кружка из замера, поэтому новых наездов нет — проверено на 18 размерах от 320×568 до
    2560×1440."""
    html = _html()
    assert "--heroH: 62cqh; --bs: clamp(190px, 15.4cqw, 270px); --mwc: 41px;" in html
    assert "@container stage (max-width:768px) { #cv { --bs: 134px; --hdr: 66px; } }" in html
    assert "@container stage (max-width:359px) { #cv { --bs: 124px; } }" in html
    sizes = re.findall(r"--bs: ([^;]+);", html)
    for old in ("clamp(170px, 13.6cqw, 240px)", "104px", "120px", "112px"):
        assert old not in sizes, ("прежний размер кружка", old, sizes)


def test_phone_bubble_steps_aside_on_dense_slides():
    """FR-SITE173 → ред. 04.12, ночь (FR-SITE205) → ред. 05.12 (FR-SITE217; владелец: «а чет на мобиле кружок мелкий да и пофиг что
    он заходит за элементы»). На главной кружок на телефоне на всех экранах одного размера — 120 px (самый узкий телефон — 112 px;
    с 07.12 — 134 и 124 px, FR-SITE284),
    справа внизу, конверт — на его ободке; он не прячется и не ужимается — ни на плотных экранах, ни на ценах и в FAQ, даже если
    заходит на группу «заголовок + рисунок + кнопка». На лендинге ИИ-стратегии (кнопки под контентом нет) — как было: на плотных
    экранах кружок 72 px вверху справа под шапкой, сцена — ниже него; на невысоком телефоне, на ценах и в FAQ кружка нет."""
    html = _html()
    # другие страницы — прежние правила; их классы ставит только страница без нижней кнопки (!CTAV)
    assert "html.bub-s #bubble-probe { width: 72px; height: 72px; top: calc(var(--hdr, 66px) + 10px); bottom: auto; }" in html
    assert "html.bub-off .head, html.bub-off .ring, html.bub-off .tip, html.bub-off #bcap { opacity: 0; visibility: hidden;" in html
    # экраны пути (04.12): маппинг, плейбук, внедрение, контур — плотные, как диагностика; strategy — экран лендинга ИИ-стратегии
    assert "var DENSE = /^(maturity|strategy|mapping|playbook|deploy|private)$/;" in html
    assert "var CTAV = !!document.querySelector('.cta-v');" in html
    assert "var id = ORDER[idx], dense = !CTAV && DENSE.test(id), pf = !CTAV && (id === 'pricing' || id === 'faq');" in html
    assert "root.classList.toggle('bub-off', !CTAV && (pf || (dense || id === 'cases') && SH() < 700));" in html
    # главная: ни «спрятать, если группа дошла до кружка», ни меньшего кружка на плотных экранах, ни прятанья письма
    for gone in ("bubNo", "sl._cb", "mw-off", "faqMw", "html.bub-s #cv { --bs: 72px; }"):
        assert gone not in html, gone
    home = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    assert "@container stage (max-width:768px) { #cv { --bs: 134px; } }" in home
    assert "@container stage (max-width:359px) { #cv { --bs: 124px; } }" in home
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
    assert "if ($('#seal')) stampSeal(id === 'hero', fx);" in html and "buildSeal();" in html


def test_hero_title_is_your_company():
    """FR-SITE165 (владелец 01.12): «на первом — „ИИ-трансформация вашей компании“» (EN — «AI Transformation of Your Company»);
    ред. FR-SITE234 (06.12, ночь): RU — «ИИ-трансформация вашего бизнеса», «вашего» белым, «бизнеса» оранжевым."""
    html = _html()
    hero = html[html.index('id="hero"'):html.index('id="maturity"')]
    # владелец 03.12: «AI Transformation of Your Company — Your оранж»: «Your Company» — оранжевым целиком
    # ред. 06.12, ночь (FR-SITE234; владелец: «на главной "вашего бизнеса" и вашего белым»): RU — «вашего бизнеса», «вашего» белым
    # 14.12 (FR-SITE312) здесь было «ИИ-сотрудники для вашего бизнеса»; ред. 23.12 (FR-SITE328; владелец: «мы именно ИИ-трансформацию
    # продаём»): снова «ИИ-трансформация / вашего бизнеса»; «готовых» нет (FR-SITE314)
    assert '<span class="l" data-i18n="hero.l1"><span class="pv">ИИ-трансформация</span></span>' in hero and "Готовые" not in re.sub(r"<!--.*?-->", " ", hero, flags=re.S)
    assert '<span class="l" data-i18n="hero.l2">вашего <span class="go">бизнеса</span></span>' in hero and "компании" not in hero.split("</h1>")[0]
    assert 'aria-label="ИИ-трансформация вашего бизнеса"' in hero and "hero: 'ИИ-трансформация вашего бизнеса'," in html
    assert "ИИ-трансформация вашей компании" not in html
    # ред. 07.12 (FR-SITE273; владелец: «of Your Business надо»): EN — как RU, «AI Transformation / of Your Business», «of» белым,
    # «Your Business» оранжевым; подпись для экранного диктора — та же
    assert "'hero.l1': '<span class=\"pv\">AI Transformation</span>', 'hero.l2': 'of <span class=\"go\">Your Business</span>'," in html
    assert "hero: 'AI transformation of your business'," in html
    assert "Your Company" not in html and "of your company" not in html


NAV_EN = ("'nav.maturity': 'Assessment', 'nav.mapping': 'Mapping', 'nav.playbook': 'Playbook', 'nav.deploy': 'Deployment', "
          "'nav.private': 'Private', 'nav.cases': 'Cases', 'nav.pricing': 'Pricing', 'nav.faq': 'FAQ',")
# первый пункт — «Диагностика», как и надпись экрана (FR-SITE377): в меню было «Оценка» — два имени у одного и того же
NAV_RU = ["Диагностика", "Маппинг", "Плейбук", "Внедрение", "Контур", "Кейсы", "Цены", "FAQ"]


def test_menu_is_eight_screens():
    """FR-SITE185 (заменяет FR-SITE183). Владелец 04.12: «в меню были оценка, assessment, у меня был mapping, у меня был playbook, …
    типа внедрение, да. Потом support, отдельно блок. И кейсы, прайсы и FAQ… 8 элементов меню». Меню шапки и телефона — восемь
    пунктов, у каждого свой экран: Оценка · Маппинг · Плейбук · Внедрение · Поддержка · Кейсы · Цены · FAQ (EN — Assessment · Mapping ·
    Playbook · Deployment · Support · Cases · Pricing · FAQ). Пункт горит на своём экране. Восемь пунктов в шапке — с окна 1280 (уже —
    бургер), в окне 1280…1439 меню плотнее. Старые ссылки на экран ИИ-плейбука (#strategy) открывают «Маппинг». Ред. 29.12 (FR-SITE348):
    на месте «Поддержки» — «Контур» (EN — Private); старые ссылки #support ведут туда же."""
    html = _html()
    nav = html[html.index('<!-- page:nav:start -->'):html.index('<!-- page:nav:end -->')]
    items = re.findall(r'<a href="#(\w+)" data-go="(\w+)" style="--ul:(#[0-9A-F]{6})" data-i18n="(nav\.\w+)">([^<]+)</a>', nav)
    ids = ["maturity", "mapping", "playbook", "deploy", "private", "cases", "pricing", "faq"]
    cols = ["#F97316", "#8854F3"] * 4
    assert items == [(i, i, c, "nav." + i, t) for i, c, t in zip(ids, cols, NAV_RU)], items
    assert nav.count("<a ") == 8 and "data-k=" not in nav and "data-on=" not in nav
    menu = html[html.index('<!-- page:menu:start -->'):html.index('<!-- page:menu:end -->')]
    m = re.findall(r'<a href="#(\w+)" data-go="(\w+)" style="--ic:(#[0-9A-F]{6})"><i class="fa-solid (fa-[\w-]+)"></i><span data-i18n="(nav\.\w+)">([^<]+)</span>', menu)
    icons = ["fa-gauge-high", "fa-sitemap", "fa-book-open", "fa-plug", "fa-building", "fa-magnifying-glass", "fa-calculator", "fa-circle-question"]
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
    assert ("function hashIdx() { var h = (location.hash || '').slice(1), old = { strategy: 'mapping', support: 'private' }; "
            "if (ORDER.indexOf(h) < 0 && old[h]) h = old[h]; return ORDER.indexOf(h); }") in html
    # восемь пунктов в шапке — с окна 1280; в окне 1280…1439 — плотнее, на язык и кнопку не наезжает
    assert "  @container stage (min-width:1280px) {\n    .nav { display: flex;" in html and "@container stage (min-width:1280px) { .burger { display: none; } }" in html
    assert ("@container stage (min-width:1280px) and (max-width:1439px) { .nav { padding: 0 0.4rem; left: calc(50% - (1440px - 100cqw) * 0.2); } "
            ".nav a { padding: 0.3rem 0.42rem; font-size: 13px; } }") in html
    assert "min-width:1180px) {\n    .nav" not in html and "(min-width:1180px) { .burger" not in html


def test_render_menu_keeps_clear_of_the_search():
    """FR-SITE185, ред. 29.12: в Chromium на 1280, 1366 и 1440 на обоих языках меню шапки не касается ни логотипа, ни лупы. В английском
    пункты длиннее, и в окне 1280 рамка меню заходила на лупу."""
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import partners_check as C
    if not os.path.exists(C.CHROMIUM):
        _skip("нет Chromium: " + C.CHROMIUM)
    base, _b2, _s, _sub, stop = C.servers()
    browser = C.launch(C.playwright())
    try:
        for width in (1280, 1366, 1440):
            for lang in ("ru", "en"):
                ctx, pg = C.new_page(browser, (width, 800), lang=lang)
                pg.goto(base + "/?lang=%s#mapping" % lang, wait_until="load")
                pg.wait_for_timeout(500)
                g = pg.evaluate("(() => { const R = s => document.querySelector(s).getBoundingClientRect(), n = R('.nav'); "
                                "return { left: n.left - R('.logo img').right, right: R('.hdr-r .fa-magnifying-glass').left - n.right }; })()")
                assert g["left"] >= 40 and g["right"] >= 12, (width, lang, g)
                ctx.close()
    finally:
        browser.close()
        stop()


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
    # диагностика и первый процесс можешь убрать»). Ред. 14.12 (FR-SITE322; владелец: «бесплатный первый процесс… должен быть написан,
    # да, везде, где можно») — снова одной строкой между заголовком и кнопкой, «бесплатно» оранжевым
    st = html[html.index('id="start"'):]
    assert st.index('data-i18n="s10.l2"') < st.index('<p class="hero-sub one st d1" data-i18n="s10.p">Диагностика и первый процесс — '
                                                     '<b class="fr">бесплатно</b></p>') < st.index('data-i18n="s10.cta"')
    assert html.count('data-i18n="s10.p"') == 1 and "'s10.p': 'Your assessment and first process are <b class=\"fr\">free</b>'," in html
    assert ".hero-sub .fr { font-weight: 600; color: var(--o2); }" in html and "Free: AI assessment and your first process" not in html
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
    for sid in ("maturity", "mapping", "playbook", "deploy", "private", "cases"):
        sec = html[re.search(r'<section class="slide[^"]*" id="%s"' % sid, html).start():]
        assert 'inner split vis-top' in sec[:sec.index('</section>')], sid
    assert "function mobLayout() {\n    var phone = CV().m, vts = [];" in html
    # владелец 02.12 (ночь, скрин окна ~920): к мобильной версии в невысоком окне примешивались правила «телефона лёжа» (фото слева,
    # текст справа поверх) — их нет: мобильная версия в любом окне как на телефоне — фото сверху, переход в тёмное, текст снизу
    assert "orientation: landscape" not in html and "W = 1180" not in html
    # компьютер в окне 1024…1179 в натуральную величину: карточка цен уже, заголовок пары — кеглем по своей колонке
    assert "@container stage (min-width:1024px) and (max-width:1179px) { .pr-split { grid-template-columns: minmax(0, 1fr) minmax(0, 28rem); gap: 3cqw; } " in html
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
    кейсы»: слайда ИИ ОС (мозг, Company Brain) нет, пункта меню нет, вопроса «сначала…?» перед ним нет. Ред. 31.12 (FR-SITE372):
    ссылок на Нейроний нет вовсе."""
    html = _html()
    for gone in ('id="neuronium"', 'nav.neuronium', 'id="osv"', 'var BRV', 'BR3D', "'os.n", "'s5.", 'data-ask="platform"', "platform: ['",
                 'runBrain', 'buildBrain'):
        assert gone not in html, gone
    low = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    low = re.sub(r"/\*.*?\*/", " ", low, flags=re.S)
    for gone in ("Company Brain", "ИИ-мозг", "ИИ ОС", "AI OS"):
        assert gone not in low, gone
    # подробно — test_neuronium_is_not_revealed; здесь — ни одной ссылки и в окнах
    assert "neuronium.ai" not in low and "ейрони" not in low, "платформа на сайте не названа (FR-SITE372)"


def test_neuronium_link_opens_a_real_page():
    """FR-SITE334: у Нейрония только английский сайт — neuronium.ai/ru/ открывал «Not found» и через 4 секунды возвращал на главную. На
    страницах сайта и в генераторах — один адрес на оба языка, https://neuronium.ai/."""
    for rel in ("index.html", "ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html", "terms/index.html",
                "terms/ru/index.html", "privacy/index.html", "privacy/ru/index.html", "tools/build_pages.py", "tools/build_legal.py", "tools/build_case_pages.py"):
        assert "neuronium.ai/ru" not in _read(rel), rel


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
    финала её нет. Ред. 05.12 (FR-SITE221; владелец: «там, где и трансформация в одной подписке, там надо убрать вот это по числу
    сотрудников, помесячно») — у цен строки нет. Ред. 06.12 (FR-SITE229; владелец: «@Веду весь путь — от интервью до поддержки@ -
    убери») — у FAQ строки нет: она осталась только у первого экрана. Ред. 06.12, ночь (FR-SITE233; владелец: «вообще убери этим серым
    фразу … никаких подтайтлов давай не делать») — и у первого экрана строки нет: подзаголовков на главной нет совсем. Не влезает
    (телефон, длинный перевод, окно 1024…1179) — кегль ровно по колонке (`fitOne`). Невысокое окно
    мобильной версии: радар диагностики ниже — кнопка не уходит за край (920×700)."""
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
        if sid == "start":   # ред. 14.12, FR-SITE322: в финале — строка «Диагностика и первый процесс — бесплатно»
            sec = sec.replace('<p class="hero-sub one st d1" data-i18n="s10.p">Диагностика и первый процесс — <b class="fr">бесплатно</b></p>', "", 1)
        ones = re.findall(r'<p class="(?:lede|hero-sub) one[^"]*" data-i18n="([\w.]+)">([^<]+)</p>', sec)
        assert not ones and '<p class="lede' not in sec and 'class="hero-sub' not in sec, ("подзаголовка нет (FR-SITE216, FR-SITE233)", sid)
        if sid == "cases":
            assert '<form class="cs-q" id="cs-q" role="search" novalidate>' in sec, "у кейсов под заголовком — строка поиска"
    assert ".one { white-space: nowrap;" in html
    assert ("    $$('.h1, .h2').forEach(function (el) {\n      el.style.fontSize = '';\n      var p = el.parentElement, cs = getComputedStyle(p), "
            "w = Math.min(el.clientWidth, p.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)), sw = 0;\n"
            "      /* запятая, вынесенная за край строки (.hc у цен), в ширину не входит — иначе заголовок цен был мельче остальных */\n"
            "      $$('.l', el).forEach(function (l) { var c = $('.hc', l); sw = Math.max(sw, l.scrollWidth - (c ? c.offsetWidth : 0)); });\n"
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
    `tools/cut_heads.py --check` сверяет HEADS с расшифровкой и таблицей разрезов. Ред. 29.12 (FR-SITE348): «Поддержки» нет — ролик
    «Внедрения» разрезан надвое по фразам: инструкция — «Внедрению», «обратиться к моим коллегам» — «Закрытому контуру»; оба короткие —
    одна фраза, остальные — как были, от 6 до 20 с."""
    import subprocess
    html = _html()
    js = html[html.index("  /* heads:start */\n"):html.index("  /* heads:end */\n")]
    assert "  /* Собрано tools/cut_heads.py из assets/heads/*.srt и таблицы разрезов — правьте их, не этот участок */\n  var HEADS = {" in js
    heads = re.findall(r"^    (\w+): \{ label: \{ ru: \"([^\"]+)\", en: \"([^\"]+)\" \}, src: \{ ru: \"([^\"]+)\", en: \"([^\"]+)\" \},\n"
                       r"      cues: \{ ru: (\[.*?\]),\n              en: (\[.*?\]) \} \}", js, re.M)
    # экрана «Под ключ» нет (FR-SITE315) — у каждого из десяти экранов свой ролик, как до FR-SITE310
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
            assert (2.5 if sid in ("deploy", "private") else 6) <= v["dur"] <= 20, (src, v["dur"])   # одна фраза — FR-SITE348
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


def test_pricing_clip_has_no_subscription_phrase():
    """FR-SITE332 (владелец 23.12: «месячная подписка уже на Нейроний будет только»; про записи, 14.12: «я не хочу переделывать эту
    озвучку»). В записи «Стоимости» есть фраза «В подписку входят…» — подписки на сайте нет, и ролик собран из двух отрезков той же
    записи без неё; у остальных роликов отрезок один. Длина ролика — сумма отрезков минус наплыв на стыке, субтитры — без этой фразы."""
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import cut_heads as H
    html = _html()
    k = SLIDES.index("pricing")
    for lang, said, word in (("ru", "В подписку", "одписк"), ("en", "Your subscription", "ubscription")):
        assert said in _read("assets/heads/%s.srt" % lang), "запись владельца — как была"
        assert [len(H.segs(lang, i)) for i in range(len(SLIDES))] == [2 if i == k else 1 for i in range(len(SLIDES))], lang
        parts = H.segs(lang, k)
        assert parts[0][0] == parts[1][0] and parts[0][2] < parts[1][1], (lang, "из одной записи, между отрезками — вырезанная фраза")
        dur = _mp4(os.path.join(_ROOT, "assets", "heads", lang, "08-pricing.mp4"))["dur"]
        assert abs(sum(b - a for _, a, b in parts) - H.XF - dur) <= 0.15, (lang, dur)
        i = html.index('    pricing: { label: {')
        cues = html[i:html.index("    faq: { label: {", i)]
        assert word not in cues, (lang, "субтитры")


def test_deploy_clip_starts_after_choosing_a_platform():
    """FR-SITE340 (владелец 26.12: «мы не будем для нейрония клод кода и тд выводить, только для нейрония»). В записи «Внедрения» первые
    слова — «Вы выбираете платформу и…», а платформа теперь одна: ролик начинается сразу с «По инструкции подключаете…». Записи — как
    были; перед первым словом — короткая тишина, как у остальных роликов, субтитры — по новому началу."""
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import cut_heads as H
    html = _html()
    k = SLIDES.index("deploy")
    i = html.index('    deploy: { label: {')
    cues = html[i:html.index("    private: { label: {", i)]
    assert "платформ" not in cues and "platform" not in cues, "субтитры"
    for lang, said, first in (("ru", "платформу", "По инструкции"), ("en", "a platform", "Follow the instructions")):
        said_at = [t for t, s in H.srt(lang) if said in s]
        assert len(said_at) == 1, (lang, "запись владельца — как была")
        (f, a, b, *head), = H.segs(lang, k)
        assert head and a > said_at[0] - H.OFF[f] + 0.3, (lang, "слова о выборе платформы — до начала ролика")
        assert '[[%s,"%s' % (H.LEAD, first) in cues, (lang, "первая фраза — с большой буквы и после тишины")
        dur = _mp4(os.path.join(_ROOT, "assets", "heads", lang, "05-deploy.mp4"))["dur"]
        assert abs(b - a + H.LEAD - dur) <= 0.15, (lang, dur)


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



def test_owner_revision_06_12_evening():
    """FR-SITE263…267 (владелец 06.12, вечер). Шапка справа — «ИИ-трансформация» вместо «ИИ-диагностика» (по-английски «AI
    Transformation»; ведёт туда же — в диагностику, с неё начинается трансформация). Финал: «роста штата» — фиолетовым целиком
    (FR-SITE263). Диагностика: «сделай анимацию центрирование по середине а то смещено вверх видимо изза круга, пофиг на кружок» —
    радар на компьютере не поднимается над кружком (на одной линии с текстом), на телефоне группа — по середине между шапкой и низом
    экрана, кружок не в счёт; кнопку он не закрывает (FR-SITE264). «Маппинг»: «там где аудиоволна сделай по середине а не слева
    выравнивание» — волна и рассказ по центру (FR-SITE266). Цены и простор сцен пути (FR-SITE265, FR-SITE267) — в test_ai_os_tiers и
    test_ai_employee_keeps_one_place_in_the_middle."""
    html = _html()
    js, css = _scenes()
    hdr = html[html.index('<header class="hdr">'):html.index('</header>')]
    # 14.12 (FR-SITE312) здесь было «ИИ-сотрудники»; ред. 23.12 (FR-SITE328): снова «ИИ-трансформация»
    assert '<span data-i18n="cta.diag"><span class="pv">ИИ-трансформация</span></span>' in hdr and "ИИ-диагностика" not in hdr
    assert "'cta.diag': '<span class=\"pv\">AI Transformation</span>'," in html and "'cta.diag': 'Free" not in html
    assert 'class="btn cta" href="https://strategy.andre.technology/?pkg=interview' in hdr, "кнопка ведёт во вход стратегии (FR-SITE306, FR-SITE330)"
    # диагностика: на компьютере радар не поднимается над кружком по рамке (deskBub — только у сцен пути); шкалу и подпись из-под
    # кружка на невысоком окне убирает radClear (FR-SITE280), на 1024×768…1920×1080 он ничего не трогает; на телефоне — середина без кружка
    assert "list.forEach(function (a) { if (path.indexOf(a) < 0) radClear(a[2]); });" in html
    assert "deskBub(a[2], a[2].querySelector('.radar') || a[2])" not in html
    assert "bt0 = sl && sl.id === 'maturity' ? null : bubTop(sl)" in html
    assert "if (sh0 > 0) { var nd1 = ctaNeed(sl, cv0); if (nd1 > 0) sp.style.marginTop = Math.max(0, (parseFloat(sp.style.marginTop) || 0) - nd1) + 'px'; }" in html, \
        "ниже, чем пускает кнопку кольцо кружка, группа не встаёт"
    # «Маппинг»: волна и рассказ — по центру сцены
    assert ".pbx-wave { display: flex; align-items: center; justify-content: center; gap: 4px; height: 30px; }" in css
    assert ".pbx-txt { margin: 0; font-size: 17px; line-height: 1.6; font-weight: 500; color: #fff; text-align: center; transition: color 0.5s ease; }" in css
    # слова летят в карточки от своего места на экране — выравнивание рассказа им не мешает
    assert "mr = m.getBoundingClientRect(), nr = nm.getBoundingClientRect()," in js


# ── 13.12: прогон тремя персонами — правки владельца (FR-SITE305…308, FR-SITE11) ─────────────────

def test_positioning_ai_transformation():
    """FR-SITE312 (14.12: «он получает готовых сотрудников, которые у него работают») → FR-SITE328 (владелец 23.12: «мы именно
    ИИ-трансформацию продаём, давай и месячная подписка уже на Нейроний будет только»). Продаём ИИ-трансформацию: первый экран, кнопка у
    первого экрана, у FAQ, в финале и в рамке цен, кнопка шапки, заголовок вкладки, превью ссылки и страницы кейсов — про неё;
    ИИ-сотрудники — то, что компания получает: «Внедрение», пункт цен, FAQ. «ИИ-сотрудников в одной подписке» нет — это Нейроний. Ролики и
    экраны — как были (14.12: «я не хочу переделывать эту озвучку»): озвучка говорит и про трансформацию, и про AI-сотрудников."""
    html = _html()
    deck = html[html.index('<section class="slide'):html.index('<div class="tkx" id="tkx"')]   # экраны; окна — в test_more
    seen = re.sub(r"<!--.*?-->", " ", deck, flags=re.S)
    btns = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r'<a class="(?:btn|t-go)[^"]*"[^>]*>.*?</a>', seen, re.S)]
    # ред. 26.12 (FR-SITE338): первый экран, FAQ (компьютер и телефон) и финал; у экранов пути — «Узнать больше». Ред. 31.12 (FR-SITE370): у
    # цен — «Начать бесплатно», а выбран размер компании — та же «Начать ИИ-трансформацию» (меняет скрипт, s10.cta)
    assert btns.count("Начать ИИ-трансформацию") == 4 and btns.count("Начать бесплатно") == 1 and not any("Подобрать" in b for b in btns), btns
    heads = [re.sub(r"<[^>]+>", " ", x) for x in re.findall(r'<h[12] class="h[12][^"]*"[^>]*>.*?</h[12]>', seen, re.S)]
    assert sum("ИИ-трансформация" in h for h in heads) == 1, heads   # первый экран; у цен с FR-SITE370 — «Сначала попробуйте, потом решайте»
    assert sum("ИИ-сотрудник" in h for h in heads) == 2, heads       # «Внедрение», FAQ
    assert html.count('<span data-i18n="s10.cta">Начать <span class="pv">ИИ-трансформацию</span></span>') == 6   # четыре на экранах и две в окнах: первый экран, «Внедрение»
    assert "UI = { ru: { listen: 'Послушать', title: 'ИИ-трансформация бизнеса | Andre AI Technologies' }, en: { listen: 'Listen', title: 'AI Transformation of Your Business | Andre AI Technologies' } };" in html
    plain = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", html, flags=re.S)
    for gone in ("Подобрать ИИ-сотрудников", "Get your AI employees", "ИИ-сотрудники для вашего бизнеса", "AI Employees for Your Business", "в одной подписке",
                 "in one subscription", "одной подпиской"):
        assert gone not in plain and gone not in re.sub(r"<[^>]+>", "", plain), gone
    bp = _read("tools/build_case_pages.py")
    assert "'go': 'Начать ИИ-трансформацию', 'diag': 'ИИ-трансформация'," in bp and "'go': 'Start AI transformation', 'diag': 'AI Transformation'," in bp
    assert "'title': '{t} — кейс ИИ-трансформации | Andre AI'," in bp, "заголовки страниц кейсов для поисковиков — как были"
    # ролики не перезаписывали: озвучка первого экрана — про AI-сотрудников и людей-менеджеров
    js = html[html.index("  /* heads:start */\n"):html.index("  /* heads:end */\n")]
    assert '"делегировать AI-сотрудникам."' in js and '"люди становятся их менеджерами."' in js
    # телефон: разрядка кнопки шапки растёт с шириной плавно — английская надпись на знак длиннее, кнопка стояла в 7 px от края экрана
    assert ".hdr .cta { letter-spacing: clamp(0.055em, calc(1.167cqw - 4.22px), 0.1em); }" in html


FAQ_RU = ["Что такое ИИ-трансформация?", "Кто такие ИИ-сотрудники?", "Кто ими управляет?", "С чего начать?", "Как они выходят на работу?",
          "Сколько это стоит?", "Можно ли всё сделать самим?", "Это безопасно?"]
FAQ_EN = ["What is AI transformation?", "What are AI employees?", "Who manages them?", "Where do I start?", "How do they start working?",
          "How much does it cost?", "Can we do it all ourselves?", "Is it secure?"]


def test_faq_about_ai_transformation_and_headcount_now():
    """FR-SITE313 (ред. FR-SITE199) → FR-SITE331. Владелец 14.12: «мы спрашиваем у клиента, сколько у него сотрудников и сколько сотрудников
    у него в итоге станет… как новая ролевая модель. И ею будут управлять вот такие вот роли. Он сам их может расставить»; 23.12: «мы
    именно ИИ-трансформацию продаём… и месячная подписка уже на Нейроний будет только». Первый вопрос — что такое ИИ-трансформация и
    что компания получает один раз; потом — кто такие ИИ-сотрудники (навык — одной фразой там же), кто ими управляет, с чего
    начать, как выходят на работу, цена, «сами ли», безопасность; восемь вопросов, как было (NFR-SITE117: каждый ответ влезает без
    прокрутки — проверено в браузере). «Защищённой модели» в ответах нет (владелец 13.12: «Защищенные и модель писать не надо»)."""
    html = _html()
    faq = html[html.index('<section class="slide" id="faq"'):html.index('<section class="slide scene scene-r" id="start"')]
    ru = dict(re.findall(r'<span data-i18n="fq\.(q\d)">([^<]+)</span>', faq))
    raw = dict(re.findall(r'<p data-i18n="fa\.(q\d)">(.*?)</p>', faq))   # в ответе «Это безопасно?» — ссылка (FR-SITE317)
    # «ИИ-сотрудники» не рвётся по дефису: каждое такое слово в ответах — в .nw (FR-SITE331)
    assert not [k for k, v in raw.items() if re.search(r'(?<!<span class="nw">)ИИ-[а-яё]', v)], raw
    ra = {k: re.sub(r'<span class="nw">([^<]*)</span>', r'\1', v) for k, v in raw.items()}
    en = dict(re.findall(r"'fq\.(q\d)': \"([^\"]+)\"", html))
    ea = dict(re.findall(r"'fa\.(q\d)': \"((?:[^\"\\]|\\.)*)\"", html))
    keys = ["q%d" % i for i in range(1, 9)]
    assert [ru[k] for k in keys] == FAQ_RU and [en[k] for k in keys] == FAQ_EN and sorted(ra) == keys and sorted(ea) == keys
    # что такое ИИ-трансформация: рутина — ИИ-сотрудникам, решения — людям; платит один раз — за анализ и план, и они остаются у компании
    # (ред. FR-SITE343 → FR-SITE347; владелец 29.12: «у нас единоразово, а не на постоянке»)
    ra1 = ra["q1"].replace("\xa0", " ")
    assert ra1.startswith("Рутину берут ИИ-сотрудники, решения остаются за людьми. Вы один раз платите за анализ и план:")
    assert all(w in ra1 for w in ("карту процессов", "плейбук", "ИИ-сотрудников под каждый процесс", "Всё это остаётся у вас."))
    assert ra1.endswith("Всё это остаётся у вас.") and "подпис" not in ra1 and "Дальше платите" not in ra1
    assert ea["q1"].startswith("AI employees do the routine work, and your people make the decisions. You pay once for the analysis and the plan:")
    assert ea["q1"].endswith("It’s all yours to keep.")
    # кто такие ИИ-сотрудники: роль, задачи, навыки, доступы, менеджер из команды; навык — одна работа с результатом, как в продукте
    assert ra["q2"].startswith("ИИ-агенты с ролью, как у человека в штате:") and "менеджер из вашей команды" in ra["q2"]
    assert "Навык — одна работа с понятным результатом:" in ra["q2"] and "A skill is one piece of work with a clear result:" in ea["q2"]
    # кто управляет: люди; ролевая модель в плейбуке — от числа сотрудников сейчас; роли расставляет клиент
    assert ra["q3"].startswith("Ваши люди. В плейбуке — новая ролевая модель: сколько сотрудников у вас сейчас") and ra["q3"].endswith("Роли расставляете вы.")
    assert ea["q3"].startswith("Your people do. The playbook includes a new org chart") and ea["q3"].endswith("You assign the roles.")
    # как выходят на работу: одной кнопкой, уже готовые к работе (владелец 14.12: «сотрдуники работают сразу же»); без имени платформы
    # (FR-SITE372); пишут там, где команда уже работает, — без WhatsApp: в продукте его нет
    ra5 = ra["q5"].replace("&nbsp;", " ").replace("\xa0", " ")
    assert ra5.startswith("Включаете их одной кнопкой и подключаете к своим системам — они уже готовы к работе.")
    assert ea["q5"].startswith("You switch them on in one click and connect your systems: they come ready to work.")
    assert "Пишут вам в Telegram, Slack или на почту." in ra5 and "They message you on Telegram, Slack or email." in ea["q5"]
    # нужна помощь — подключает сам Андре: коллег нет (FR-SITE373; владелец 31.12: «не „обратитесь к моим коллегам“… все равно все я типа делаю»)
    assert ra5.endswith("Нужна помощь — подключу сам.") and ea["q5"].endswith("Need a hand? I’ll set them up myself.")
    assert "WhatsApp" not in ra5 + ea["q5"]
    # цена (ред. FR-SITE347, FR-SITE370): анализ и план — один раз за всю компанию, все пять размеров с ценами — те же, что в PB_TIERS;
    # платформа для ИИ-сотрудников — отдельно, без имени и цены (FR-SITE372); возврат — 14 дней, ссылкой на раздел условий (FR-SITE323).
    # Размер не отрывается от своей цены: «— $19» со строки не начинается
    q6, e6 = ra["q6"], ea["q6"].replace("\\u00a0", "\xa0")
    tiers = json.loads(re.search(r"var PB_TIERS = (\[\[.*?\]\]);", html).group(1))
    num = lambda v, sep: format(v, ",").replace(",", sep)
    assert q6.replace("\xa0", " ").startswith("Анализ и план — один раз за всю компанию: соло — $%d, " % tiers[0][1])
    assert e6.startswith("Analysis and plan, one-time for the whole company: $%d\xa0solo, " % tiers[0][1])
    for n_, p in tiers[1:]:
        assert ("до\xa0%d%s\xa0—\xa0$%s" % (n_, "\xa0человек" if n_ == 10 else "", num(p, "\xa0"))) in q6, (n_, p, q6)
        assert ("$%s\xa0up\xa0to\xa0%d" % (num(p, ","), n_)) in e6, (n_, p, e6)
    assert "больше\xa0— по\xa0договору." in q6 and "custom above that." in e6
    assert "Платформа для ИИ-сотрудников оплачивается отдельно." in q6.replace("\xa0", " ") and "The platform AI employees run on is billed separately." in e6.replace("\xa0", " ")
    assert "$59" not in q6 + e6 and "в месяц" not in q6.replace("\xa0", " ") and "month" not in e6, "месячной цены на главной нет (FR-SITE372)"
    assert q6.replace("&nbsp;", "\xa0").endswith('<a href="/terms/ru/#refund">Возврат</a>\xa0—\xa014\xa0дней.'), q6
    assert e6.replace("&nbsp;", " ").replace("\xa0", " ").endswith('<a href=\\"/terms/#refund\\">Money back</a> within 14 days.'), e6
    # сами: специалисты и весь путь — с Андре, от первого лица (FR-SITE373)
    assert ra["q7"].startswith("Можно, но понадобятся специалисты:") and "Я веду весь путь" in ra["q7"] and "I guide you the whole way" in ea["q7"]
    # безопасность — только то, что правда (FR-SITE317): данные идут в модели OpenAI и Anthropic через API, поэтому не «не уходят в
    # публичные модели», а «модели на них не обучаются»; не должны покидать компанию — закрытый контур; подробно — в политике (FR-SITE318)
    # серверы — в ЕС, в Бельгии (FR-SITE321; владелец 14.12: «это там в Бельгии сервера»)
    assert ra["q8"].startswith("Данные остаются вашими и хранятся в ЕС (Бельгия). Модели на них не обучаются") and "закрытый контур" in ra["q8"]
    assert ra["q8"].endswith('Подробнее — в <a href="/privacy/ru/#security">политике конфиденциальности</a>.')
    assert ea["q8"].startswith("Your data stays yours: it’s stored in the EU (Belgium), models aren’t trained on it") and "a private deployment" in ea["q8"]
    assert ea["q8"].endswith('More in the <a href=\\"/privacy/#security\\">Privacy Policy</a>.')
    assert "публичн" not in ra["q8"] and "public models" not in ea["q8"]
    for a in [re.sub(r"<[^>]+>", "", x) for x in list(ra.values()) + list(ea.values())]:
        for gone in ("защищённ", "ecured", "AS-IS", "TO-BE", "под ключ", "turnkey"):
            assert gone not in a, (gone, a)
        assert len(a) <= 240, (len(a), a)  # «не листается» (NFR-SITE117): самый длинный ответ — не длиннее прежних
    # по-русски строки шире: ответ длиннее 225 знаков на 360×640 уходит на седьмую строку и рамка листается (проверено 14.12, FR-SITE321…323)
    assert max(len(re.sub(r"<[^>]+>", "", x)) for x in ra.values()) <= 225, {k: len(re.sub(r"<[^>]+>", "", x)) for k, x in ra.items()}
    # размер в ценах — сколько людей в компании сейчас: кнопка с выбором (FR-SITE370)
    assert '<span id="emp-v" data-i18n="pb.ask">Сколько сотрудников?</span>' in html and "'pb.ask': 'How many employees?'" in html, "вопрос — на самой кнопке"
    assert "s8.step1" not in html and "empn:" not in html


def test_closed_contour_line_in_pricing_opens_window():
    """FR-SITE310 → FR-SITE315 (владелец 14.12: «То, что под ключ, это… дополнительно ты разворачиваешь закрытый контур… если нужно,
    чтобы… закрытая модель, данные не утекали… свое решение»; про экран «Под ключ» — «на скрине это херня», из двух вариантов — «2»):
    отдельного экрана нет — экранов снова десять, как роликов. В рамке цен между пунктами и кнопкой — строка «Нужен закрытый контур?» /
    «Need a private deployment?» (замок, стрелка); она открывает окно #tkx: надзаголовок «Закрытый контур», «ИИ под ключ в вашем
    контуре», «Когда данные не должны уходить наружу…», цена из продукта ($990 внедрение и первый месяц,
    дальше $590 в месяц, $490 — если серверы оплачиваете сами), что получаете — общими словами, без RAG, RunPod и ролей; без срока
    («Неделя — это я не знаю, кто говорит», FR-SITE314) и без «защищённой» (FR-SITE309); кнопка в продукт /contour на языке
    посетителя. Без скрипта строка ведёт прямо в /contour. Пока окно открыто, экраны не листаются. Ред. 15.12, FR-SITE324 (владелец:
    «неделя да, у нас ведь каждая роль SLA 1 день»): под составом команды — срок, как в продукте, «Неделя после получения доступов»;
    сколько дней у каждой роли — не пишем. Ред. 23.12 (FR-SITE335): «Дополнительно к подписке» нет — подписки на сайте нет; $590 в месяц —
    «серверы и поддержка»: так понятно, чем эта цена отличается от $490, «если серверы оплачиваете сами». Ред. 29.12 (FR-SITE344; владелец:
    «ну тут много всего - это так себе, мы же за минимализм»): окно — один экран, как «Узнать больше»: одна фраза, рисунок контура (данные →
    своя модель → ИИ-сотрудники внутри одной замкнутой линии), две цены, срок и кнопка. Состав работ, команда и $490 «если серверы
    оплачиваете сами» — на странице продукта за кнопкой. Ред. 29.12 (FR-SITE348; владелец: «у нас единоразово, а не на постоянке»;
    «на обслуживание» — «это убираем»): цена одна — $990, «один раз: устанавливаем и передаём вам»; месячной $590 и слов о поддержке нет.
    Окно открывают ещё две кнопки «Узнать больше» — у экрана «Закрытый контур» (компьютер и телефон)."""
    html = _html()
    assert 'id="turnkey"' not in html and "turnkey" not in SLIDES and ".tk-box" not in html and ".tk-ln" not in html
    for k in ("tk.h", "tk.cta", "tk.lb", "tk.n1", "tk.n2", "tk.n3", "tk.team"):
        assert "'%s'" % k not in html and 'data-i18n="%s"' % k not in html, k
    card = html[html.index('<article class="pb-card" data-pkg="strategy">'):html.index('</article>')]
    tk = ('<a class="pb-tk" href="https://strategy.andre.technology/contour?lang=ru" data-href-ru="https://strategy.andre.technology/contour?lang=ru" '
          'data-href-en="https://strategy.andre.technology/contour?lang=en" data-tk-open>'
          '<span data-i18n="pb.tk">Нужен закрытый контур?</span><i class="fa-solid fa-arrow-right" aria-hidden="true"></i></a>')
    assert card.count(tk) == 1 and card.index("</ul>") < card.index(tk) and 'id="pb-go"' not in card, "строка — в рамке, под тремя строками цен; кнопка — вне рамки (FR-SITE346)"
    assert len(re.findall(r"<(?:a|button)[^>]*data-tk-open[ >]", html)) == 3 and "'pb.tk': 'Need a private deployment?'," in html
    scr = html[html.index('<section class="slide sc-s" id="private"'):]
    scr = scr[:scr.index("</section>")]
    assert re.findall(r'<div class="actions st d\d (cta-[sv])"><button type="button" class="btn btn-s" data-tk-open aria-haspopup="dialog">'
                      r'<span data-i18n="more">Узнать больше</span>', scr) == ["cta-s", "cta-v"], "у экрана — та же кнопка на том же месте, что у соседних"
    win = html[html.index('<div class="tkx" id="tkx" hidden role="dialog" aria-modal="true" aria-labelledby="tkx-h">'):]
    win = win[:win.index('<!-- page:more:start -->')].replace("\xa0", " ")
    assert "tk.k'" not in html and 'class="kicker"' not in win, "надзаголовка капсом нет: «контур» — на рисунке и в тексте"
    # рисунок: три вида данных → своя модель → три ИИ-сотрудника, всё внутри одной замкнутой линии; замка нет (FR-SITE309)
    v = win[win.index('<div class="tkx-v" aria-hidden="true">'):win.index('<p class="tkx-pr">')]
    assert v.count('class="tkx-n"') == 3 and v.count('class="tkx-n m"') == 1 and v.count('class="tkx-n a"') == 3 and v.count('class="tkx-e"') == 1 and "fa-lock" not in win
    assert re.findall(r'data-i18n="tkx\.v\d">([^<]+)<', v) == ["Ваша компания", "Ваши данные", "Своя модель", "ИИ-сотрудники"]
    # минимализм: одна фраза, одна цена — один раз, срок и кнопка; разделов и списков нет
    price = re.findall(r'<b>(\$\d+)</b><span data-i18n="(tkx\.\w+)">(.*?)</span>', win)
    assert price == [("$990", "tkx.per", "один раз: устанавливаю<br>и передаю вам")], price   # делает сам Андре (FR-SITE373)
    assert win.count('class="tkx-lead"') == 1 and 'data-i18n="tkx.lead">Когда данные не должны уходить наружу</p>' in win and "'tkx.lead': 'When your data can’t leave the company'," in html
    plain = re.sub(r"<!--.*?-->", " ", win, flags=re.S)
    assert len(re.sub(r"<[^>]+>", " ", plain).split()) <= 40 and not re.search(r"<(?:section|ul|ol|h4)\b", plain), "коротко: один экран"
    for w in ("подписк", "в месяц", "поддержк", "RAG", "RunPod", "дообуч", "Chief AI Officer", "AI Engineer", "Готов", "eady AI", "ащищ", "ecure", "сутки", "1 день", "SLA<"):
        assert w not in plain, w
    sla = '<p class="tkx-m" data-i18n="tkx.sla">Неделя после получения доступов</p>'
    assert win.count(sla) == 1 and win.index('class="tkx-pr"') < win.index(sla) < win.index('id="tkx-go"') and plain.lower().count("недел") == 1
    assert "'tkx.sla': 'One week after I get access'," in html
    assert 'id="tkx-go" href="https://strategy.andre.technology/contour?lang=ru" data-href-ru="https://strategy.andre.technology/contour?lang=ru" ' \
           'data-href-en="https://strategy.andre.technology/contour?lang=en"' in win
    assert '<button type="button" class="cx-x tkx-x" id="tkx-x"' in win
    for k in ("pb.tk", "tkx.v0", "tkx.v1", "tkx.v2", "tkx.v3", "tkx.h", "tkx.lead", "tkx.per", "tkx.go"):
        assert "    '%s': " % k in html or ", '%s': " % k in html, k
    assert "'tkx.per': 'one-time: I install it<br>and hand it over to you'," in html.replace("\xa0", " ")
    for k in ("tkx.then", "tkx.alt", "tkx.s1", "tkx.d1", "tkx.s4", "tkx.d4", "tkx.s5", "tkx.sup", "tkx.team"):
        assert "'%s'" % k not in html, k
    for g in ("state.leadOpen || state.cxOpen || state.tkOpen || state.lmOpen || state.mwOpen || menu.classList.contains('open')) return;",
              "state.leadOpen || state.cxOpen || state.tkOpen || state.lmOpen || state.mwOpen || menu.classList.contains('open') || tx == null) return;",
              "if (state.cxOpen || state.tkOpen || state.lmOpen || state.mwOpen) return;",
              "$$('[data-tk-open]').forEach(function (a) { a.addEventListener('click', tkOpen); });"):
        assert g in html, g
    assert "@media (prefers-reduced-motion: reduce) { .tkx, .tkx-in, .tkx-e { animation: none; } .tkx-v path.f { display: none; } }" in html


def test_render_closed_contour_window():
    """FR-SITE315 в Chromium: на телефоне (обычном и невысоком) и компьютере строка «Нужен закрытый контур?» видна в рамке цен — в одну
    строку, на телефоне над кнопкой, на компьютере кнопка в колонке слева (FR-SITE346) — и не уходит под кружок; нажатие открывает окно, колесо не уводит с экрана, Esc закрывает окно и оставляет на ценах. Ред.
    29.12 (FR-SITE344): окно — на одном экране без прокрутки, линии рисунка на месте, кнопка на виду, вширь ничего не вылезает; ролик
    экрана под окном молчит; закрывают и «назад» браузера, и крестик, фокус возвращается на строку в ценах."""
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import partners_check as C
    if not os.path.exists(C.CHROMIUM):
        _skip("нет Chromium: " + C.CHROMIUM)
    base, _b2, _s, _sub, stop = C.servers()
    browser = C.launch(C.playwright())
    try:
        for size, touch, lang in (((390, 844), True, "ru"), ((360, 640), True, "en"), ((1440, 900), False, "ru")):
            ctx, pg = C.new_page(browser, size, lang=lang, touch=touch)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "/?lang=%s#pricing" % lang, wait_until="load")
            pg.wait_for_function("document.querySelector('.slide.on') && document.querySelector('.slide.on').id === 'pricing'")
            pg.wait_for_timeout(1200)
            assert not pg.evaluate("document.documentElement.scrollWidth > innerWidth"), size
            geo = pg.evaluate("(() => { const R = e => e.getBoundingClientRect(), T = document.querySelector('.pb-tk[data-tk-open]'), t = R(T), C = getComputedStyle(T), "
                              "g = R(document.querySelector('#pb-go')), p = document.querySelector('#bubble-probe'), b = p && p.offsetWidth ? R(p) : null; "
                              "return { tb: t.bottom, gt: g.top, gr: g.right, tl: t.left, n: (T.clientHeight - parseFloat(C.paddingTop) - parseFloat(C.paddingBottom)) / parseFloat(C.lineHeight), under: !!b && t.right > b.left && t.bottom > b.top, vh: innerHeight }; })()")
            assert 0.9 < geo["n"] < 1.2 and geo["tb"] < geo["vh"] and (geo["tb"] <= geo["gt"] if touch else geo["gr"] < geo["tl"]), (size, geo)
            assert not geo["under"], (size, "строка не под кружком", geo)
            url, shut = pg.url, "document.querySelector('#tkx').hidden && document.querySelector('.slide.on').id === 'pricing'"
            pg.locator("#pricing [data-tk-open]").click()
            pg.wait_for_timeout(750)
            assert pg.evaluate("!document.querySelector('#tkx').hidden")
            see = pg.evaluate("(() => { const R = e => e.getBoundingClientRect(), s = document.querySelector('.tkx-s'), g = R(document.querySelector('#tkx-go')), "
                              "h = [...document.querySelectorAll('.tkx-h .l, .tkx-c')].map(e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); }); "
                              "return { wide: s.scrollWidth - s.clientWidth, more: s.scrollHeight - s.clientHeight, paths: document.querySelectorAll('.tkx-v svg path').length, go: g.bottom <= innerHeight && g.top > 0, "
                              "play: [...document.querySelectorAll('video')].filter(v => !v.paused).length, out: h.filter(r => r.left < R(s).left || r.right > R(s).right).length }; })()")
            assert see["wide"] <= 1 and see["more"] <= 1 and see["paths"] == 12 and see["go"] and not see["out"] and not see["play"], (size, see)
            pg.mouse.move(size[0] // 2, size[1] // 2)
            pg.mouse.wheel(0, 700)
            pg.wait_for_timeout(500)
            assert pg.evaluate("document.querySelector('.slide.on').id") == "pricing", "пока окно открыто, экраны не листаются"
            pg.keyboard.press("Escape")
            pg.wait_for_function(shut, timeout=3000)
            for close in (lambda: pg.go_back(), lambda: pg.click("#tkx-x")):
                pg.locator("#pricing [data-tk-open]").click()
                pg.wait_for_timeout(450)
                assert pg.evaluate("!document.querySelector('#tkx').hidden")
                close()
                pg.wait_for_function(shut, timeout=3000)
                assert pg.url == url and pg.evaluate("document.activeElement.hasAttribute('data-tk-open')"), (size, pg.url)
            assert not errs, errs
            ctx.close()
    finally:
        browser.close()
        stop()


def test_price_card_has_no_secured_model_label():
    """FR-SITE309 (владелец 14.12: «Защищенные и модель писать не надо»). В ценах ни замка, ни «Защищённая ИИ-модель» / «Secured AI
    model» — ни в разметке, ни в переводе, ни в стилях. Названия в рамке нет с FR-SITE329."""
    html = _html()
    sec = html[html.index('<section class="slide" id="pricing"'):html.index('</section>', html.index('<section class="slide" id="pricing"'))]
    assert "pb-name" not in sec
    assert "fa-lock" not in sec and "pb-lock" not in html and "pb.lock" not in html
    seen = re.sub(r"/\*.*?\*/", " ", re.sub(r"<!--.*?-->", " ", html, flags=re.S), flags=re.S)
    assert "Защищённая ИИ-модель" not in seen and "Secured AI model" not in seen
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        h = _read(rel)
        assert "pb-lock" not in h and "Secured AI model" not in h and ">Защищённая ИИ-модель<" not in h, rel


def test_case_note_is_gone():
    """FR-SITE305 (владелец 13.12: «"компания — собирательный пример, цифры — оценка" — эти все подписи убрать надо»). Подписи нет ни под
    кейсом, ни в оглавлении кейсов, ни в стилях: сборщик страниц её не пишет."""
    html = _html()
    bp = _read("tools/build_case_pages.py")
    for src in (html, bp, _read("tools/cases/story/page.css")):
        assert "собирательн" not in src and "composite example" not in src
    assert "'note'" not in bp and 'class="note"' not in bp and ".step .note" not in _read("tools/cases/story/page.css")
    for rel in ("cases/index.html", "cases/ru/index.html"):
        h = _read(rel)
        assert "собирательн" not in h and "composite" not in h, rel


def test_logo_is_served_by_the_site():
    """FR-SITE11, ред. 13.12 (прогон персонами: на телефоне вместо лого — битая картинка, сторонний хостинг i.ibb.co закрыт сетью). Лого —
    свой файл `assets/ait-logo.png` (256 px, имя без «_», в корне .nojekyll); сторонних адресов картинок нет ни на главной, ни у собранных
    страниц, ни у сборщиков."""
    html = _html()
    assert '<img src="/assets/ait-logo.png" alt="AIT">' in html
    assert os.path.exists(os.path.join(_ROOT, ".nojekyll"))
    from PIL import Image  # noqa: E402 — Pillow нужен и сборке картинок кейсов
    assert Image.open(os.path.join(_ROOT, "assets", "ait-logo.png")).size == (256, 256)
    for rel in ("index.html", "about/index.html", "ai-strategy/index.html", "privacy/index.html", "terms/ru/index.html", "cases/index.html",
                "cases/ru/lg01-01/index.html", "partners/index.html", "tools/build_case_pages.py", "tools/build_legal.py",
                "tools/build_course_entry.py", "automation/index.html"):
        assert "i.ibb.co" not in _read(rel), rel


def test_preview_is_english_and_current():
    """FR-SITE307 (владелец 13.12: «мета чини и чтобы вебвью были классные на англ»). Превью ссылки на главную — по-английски и про
    нынешний оффер (без «Neuronium AI Business OS и 3 месяцев обучения»): заголовок героя, путь от диагностики до ИИ-сотрудников; «за один
    платёж» (FR-SITE328) с FR-SITE343 нет — есть и месячная часть; картинка 1200×630 — как первый экран (лицо на фиолетово-оранжевом), новый адрес — соцсети не держат прежнюю из кэша. Описание
    для поиска — по-русски, тем же оффером."""
    html = _html()
    head = html.split("</head>")[0]
    assert "Нейроний и 3 месяца" not in head and "3 months of team training" not in head and "team training with a mentor" not in head
    og = dict(re.findall(r'<meta (?:property|name)="((?:og|twitter):[a-z:_]+)" content="([^"]*)">', head))
    assert og["og:title"] == og["twitter:title"] == "AI Transformation of Your Business | Andre AI Technologies"   # FR-SITE328
    assert og["og:description"] == og["twitter:description"] and "without growing headcount" in og["og:description"]
    metas = " ".join(re.findall(r'<meta [^>]*content="([^"]*)"', head)) + head[head.index('<script type="application/ld+json">'):head.index("</script>", head.index('<script type="application/ld+json">'))]
    assert "AI transformation: a process map, a playbook and AI employees for every process" in og["og:description"] and "ubscription" not in metas and "одписк" not in metas
    for gone in ("one payment", "один платёж"):
        assert gone not in html and gone not in _read("tools/build_case_pages.py"), gone
    assert og["og:image"] == og["twitter:image"] == "https://andre.technology/assets/og/home-en.jpg"
    # подпись картинки — как заголовок: в X/Twitter однажды осталась прежней (прогон персонами 14.12)
    assert og["og:image:alt"] == og["twitter:image:alt"] == "AI Transformation of Your Business — Andre AI Technologies"
    assert og["og:locale"] == "en_US" and og["og:locale:alternate"] == "ru_RU" and og["og:image:type"] == "image/jpeg"
    assert not re.search("[А-Яа-яЁё]", "".join(v for k, v in og.items()))
    assert '<meta name="description" content="Рост бизнеса без роста штата. ИИ-трансформация: карта процессов, плейбук и ИИ-сотрудники' in head   # FR-SITE328, 343
    assert "<title>ИИ-трансформация бизнеса | Andre AI Technologies</title>" in head
    from PIL import Image  # noqa: E402
    im = Image.open(os.path.join(_ROOT, "assets", "og", "home-en.jpg"))
    assert im.size == (1200, 630) and os.path.getsize(os.path.join(_ROOT, "assets", "og", "home-en.jpg")) < 300 * 1024
    tpl = _read("tools/og/home-en.html")
    assert '<span class="v">AI Transformation</span><br>of your <span class="o">business</span>' in tpl and "andre_ai.jpg" in tpl and "$100" not in tpl
    assert "/assets/og/home-en.jpg" in _read("tools/build_pages.py") and "/assets/og/home-en.jpg" in _read("tools/build_case_pages.py")


def test_company_size_does_not_restore_a_stale_choice():
    """FR-SITE308 (прогон персонами 13.12: «Назад» возвращал ползунок на 25, а цену — за 5) → FR-SITE370: выбор — кнопка со списком, полей
    формы в рамке нет вовсе, браузеру восстанавливать нечего; что выбрано, знает одно состояние страницы, а рамку рисует один renderCalc.
    Начинается она с бесплатного первого процесса."""
    html, card = _html(), _pricing()
    assert "<input" not in card and "<select" not in card and 'type="radio"' not in card
    assert "emp: 0, paid: false," in html and "function renderCalc() {" in html


def test_render_company_size_switch():
    """FR-SITE370 в Chromium (телефон и компьютер, RU и EN; было FR-SITE329). Сначала — бесплатный первый процесс. «Сколько сотрудников?»
    открывает список из шести размеров со своими ценами; выбор ставит цену, состав, кнопку и её адрес, а рамка и кнопка не прыгают;
    «Первый процесс» возвращает «Бесплатно», нажатие на размер — прежнюю цену, не открывая список; больше 250 — заявка. Список закрывают Esc
    и нажатие мимо; с клавиатуры — стрелки и Enter; после мыши ↓ листает экраны; после страницы кейса и «Назад» (FR-SITE308) всё в рамке —
    одного состояния."""
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import partners_check as C
    if not os.path.exists(C.CHROMIUM):
        _skip("нет Chromium: " + C.CHROMIUM)
    base, _b2, _s, _sub, stop = C.servers()
    browser = C.launch(C.playwright())
    st = ("() => { const Q = q => document.querySelector(q), R = e => e.getBoundingClientRect(), c = R(Q('.pb-card')), b = R(Q('#pb-go')), "
          "a = Q('#emp-s [aria-checked=\"true\"]'), tx = e => e.textContent.replace(/\\s+/g, ' ').trim(); "
          "return { v: a ? +a.dataset.v : 0, free: Q('#pb-free').getAttribute('aria-pressed') === 'true', "
          "p: (Q('#pb-row').classList.contains('usd') ? '$' : '') + Q('#pb-num').textContent.replace(/\\s/g, ''), "
          "say: tx(Q('#emp-v')), h: Q('#pb-go').getAttribute('href'), g: tx(Q('#pb-go')), list: [...document.querySelectorAll('.pb-i:not(.off) li')].map(tx), "
          "open: !Q('#emp-s .pk-m').hidden, foc: document.activeElement && (document.activeElement.id || document.activeElement.dataset.v) || '', "
          "box: [c.top, c.height, b.left, b.top, b.width].map(Math.round) }; }")
    T = {"ru": dict(ask="Сколько сотрудников?", free="Бесплатно", go="Начать бесплатно", buy="Начать ИИ-трансформацию", own="Подоговору", talk="Связаться",
                    f="Индекс ИИ-зрелости", p="Карта всех процессов", s=lambda x: x + " сотрудников", solo="Соло"),
         "en": dict(ask="How many employees?", free="Free", go="Start for free", buy="Start AI transformation", own="Custom", talk="Contact me",
                    f="AI maturity index", p="A map of every process", s=lambda x: x + " employees", solo="Solo")}
    try:
        for size, touch, lang in (((1440, 900), False, "ru"), ((390, 844), True, "en"), ((360, 640), True, "ru")):
            ctx, pg = C.new_page(browser, size, lang=lang, touch=touch)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "/?lang=%s#pricing" % lang, wait_until="load")
            pg.wait_for_function("document.querySelector('.slide.on') && document.querySelector('.slide.on').id === 'pricing'")
            pg.wait_for_timeout(1200)
            W, wait = T[lang], lambda ms=380: pg.wait_for_timeout(ms)
            calm = lambda got: all(abs(a - b) <= 1 for a, b in zip(got["box"], first["box"]))
            first = pg.evaluate(st)
            assert first["free"] and first["v"] == 0 and first["p"] == W["free"] and first["say"] == W["ask"] and not first["open"], (size, first)
            assert first["g"] == W["go"] and first["h"] == "https://strategy.andre.technology/?pkg=interview&lang=" + lang and first["list"][0] == W["f"], (size, first)
            # шесть размеров (FR-SITE347): соло, 2–10, 11–50, 51–100, 101–250, больше — по договору
            want = [(50, "$490", "11–50"), (100, "$890", "51–100"), (250, "$1990" if lang == "ru" else "$1,990", "101–250"), (251, W["own"], "250+"), (1, "$19", ""), (10, "$99", "2–10")]
            for v, p, name in want:
                pg.click("#emp-b"); wait(220)
                assert pg.evaluate(st)["open"] and pg.locator("#emp-s [data-v]").count() == 6, (size, v, "список")
                pg.click('#emp-s [data-v="%d"]' % v); wait(420)
                got = pg.evaluate(st)
                assert got["v"] == v and got["p"] == p and not got["free"] and not got["open"] and got["foc"] == "", (size, got)
                assert got["say"] == (W["s"](name) if name else W["solo"]) and got["list"][0] == W["p"], (size, got)
                assert calm(got), (size, "рамка и кнопка не прыгают", first["box"], got["box"])
                if v == 251:
                    assert got["h"].startswith("mailto:") and got["g"] == W["talk"], got
                else:
                    assert got["h"] == "https://strategy.andre.technology/?pkg=strategy&emp=%d&lang=%s" % (v, lang) and got["g"] == W["buy"], got
            # «Первый процесс» — снова бесплатно; нажатие на размер возвращает его цену, а список не открывает
            pg.click("#pb-free"); wait(420)
            back = pg.evaluate(st)
            assert back["free"] and back["p"] == W["free"] and back["g"] == W["go"] and calm(back), (size, back)
            pg.click("#emp-b"); wait(420)
            again = pg.evaluate(st)
            assert not again["open"] and again["p"] == "$99" and again["v"] == 10, (size, again)
            # список закрывают нажатие мимо и Esc — экран при этом не меняется
            pg.click("#emp-b"); wait(200); assert pg.evaluate(st)["open"]
            pg.mouse.click(size[0] // 2, 100); wait(200); assert not pg.evaluate(st)["open"], (size, "мимо")
            if not touch:
                # с клавиатуры: Enter открывает список, стрелки ходят по нему, Enter выбирает; Esc закрывает, фокус — на кнопке
                pg.focus("#emp-b"); pg.keyboard.press("Enter"); wait(200)
                assert pg.evaluate(st)["foc"] == "10", "фокус — на выбранном размере"
                pg.keyboard.press("ArrowDown"); pg.keyboard.press("Enter"); wait(420)
                kb = pg.evaluate(st)
                assert kb["v"] == 50 and kb["p"] == "$490" and kb["foc"] == "emp-b" and pg.evaluate("document.querySelector('.slide.on').id") == "pricing", kb
                pg.keyboard.press("Enter"); wait(200); pg.keyboard.press("Escape"); wait(200)
                kb = pg.evaluate(st)
                assert not kb["open"] and kb["foc"] == "emp-b" and kb["v"] == 50, kb
                # заявка, если сотрудников больше 250
                pg.click("#emp-b"); wait(200); pg.click('#emp-s [data-v="251"]'); wait(300)
                pg.click("#pb-go"); wait(500)
                assert pg.evaluate("document.querySelector('#lead').classList.contains('open') || !document.querySelector('#lead').hidden"), "больше 250 — заявка"
                pg.keyboard.press("Escape"); wait(400)
                # «Назад» со страницы кейса: заново — бесплатно, из bfcache — прежнее; разнобоя нет
                pg.click("#emp-b"); wait(200); pg.click('#emp-s [data-v="100"]'); wait(420)
                before = pg.evaluate(st)
                pg.goto(base + "/cases/ru/m09-03/", wait_until="load")
                pg.go_back(wait_until="load"); wait(1200)
                after = pg.evaluate(st)
                same = lambda s: [s[k] for k in ("v", "p", "free", "say", "g", "h", "list")]
                assert same(after) in (same(first), same(before)), (before, after)
                # мышью — и снова листаем: ↓ уводит на следующий экран
                if not after["free"]:
                    pg.click("#pb-free"); wait(200)
                pg.click("#emp-b"); wait(420)
                if pg.evaluate(st)["open"]:
                    pg.click('#emp-s [data-v="250"]'); wait(300)
                pg.keyboard.press("ArrowDown"); wait(1300)
                assert pg.evaluate("document.querySelector('.slide.on').id") == "faq", "после мыши стрелки листают экраны"
            assert not errs, errs
            ctx.close()
    finally:
        browser.close()
        stop()


def test_render_size_list_is_in_full_view():
    """FR-SITE370. Список размеров открыт — он весь на экране и ни одним словом не под кружком (на низком телефоне строка «250+» уходила под
    него — там список открывается поверх самой кнопки), строка — под палец, «По договору» — со своим полем. Остальное на экране гаснет: видно
    только выбор; закрыли — вернулось. То же у списка функций (FR-SITE371)."""
    js = r"""const W = ms => new Promise(r => setTimeout(r, ms)), Q = q => document.querySelector(q), B = e => e.getBoundingClientRect(), bad = [], k = (window.__cv || {}).k || 1;
      const op = q => +getComputedStyle(Q(q)).opacity; Q('#emp-b').click(); await W(60); const m = Q('#emp-s .pk-m'), M = B(m), L = [...m.querySelectorAll('[data-v]')], h = B(Q('#head')), R = h.width / 2, cx = h.left + R, cy = h.top + R;
      if (M.left < 2 || M.top < 0 || M.right > innerWidth - 2 || M.bottom > innerHeight - 4) bad.push('список за экраном');
      if (L.length !== 6) bad.push('размеров ' + L.length); if (Math.min(...L.map(o => B(o).height / k)) < (innerWidth < 1000 ? 43.5 : 41.5)) bad.push('строка мелкая');
      L.forEach(o => { const c = [...o.children].map(e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); }); if (c[1].left - c[0].right < 14 * k || c[1].right > B(o).right - 8 * k) bad.push('тесно «' + o.textContent + '»');
        c.forEach(r => { if (Math.hypot(Math.max(r.left, Math.min(cx, r.right)) - cx, Math.max(r.top, Math.min(cy, r.bottom)) - cy) < R) bad.push('под кружком «' + o.textContent + '»'); }); });
      if (op('.pb-l') > 0.2 || op('.pb-p') > 0.2) bad.push('рамка не погасла'); Q('#emp-b').click(); await W(60); if (op('.pb-l') < 1 || op('.pb-p') < 1 || +getComputedStyle(Q('#pb-go')).opacity < 1) bad.push('рамка не вернулась');
      Q('[data-go="playbook"]').click(); await W(500); Q('#playbook .pk-b').click(); await W(60); if (op('#playbook .pbx-stage') > 0.2) bad.push('сцена не погасла'); Q('#playbook .pk-b').click(); await W(60); if (op('#playbook .pbx-stage') < 1) bad.push('сцена не вернулась');
      return bad;"""
    jobs = [((lang, size), size, lang, touch, False, "/#pricing", js) for lang in ("ru", "en")
            for size, touch in (((360, 560), True), ((375, 548), True), ((320, 568), True), ((390, 664), True), ((1024, 640), False), ((1440, 900), False))]
    for key, got in _at_once(jobs):
        assert got == [], (key, got if not isinstance(got, list) else got[:6])


# ── FR-SITE326: значки и логотип — со своего домена ────────────────────────

FA_CSS = "/assets/fa/css/all.min.css"
LOGO = "/assets/ait-logo.png"
_CDN = re.compile(r'(?:src|href)="https://(?:cdnjs\.cloudflare\.com/ajax/libs/font-awesome|i\.ibb\.co)/')


def _site_html():
    for d, ds, fs in os.walk(_ROOT):
        ds[:] = [x for x in ds if x not in (".git", "backup", "node_modules")]
        for f in fs:
            if f.endswith(".html"):
                p = os.path.join(d, f)
                with open(p, encoding="utf-8", errors="ignore") as fh:
                    yield os.path.relpath(p, _ROOT), fh.read()


def test_icons_and_logo_are_self_hosted():
    """FR-SITE326 (15.12: «i cant see any icons on the site»): Font Awesome и логотип лежат на andre.technology —
    cdnjs (Cloudflare) и i.ibb.co в части сетей не открываются, и вместе с ними пропадали все значки и логотип."""
    css = _read(FA_CSS.lstrip("/"))
    assert css.startswith("/*!\n * Font Awesome Free 6.4.2 "), "копия Font Awesome Free 6.4.2 как есть, с лицензией в шапке"
    fonts = re.findall(r"url\(\.\./webfonts/([\w-]+\.woff2)\)", css)
    assert len(fonts) >= 4, fonts
    for f in fonts:
        assert os.path.isfile(os.path.join(_ROOT, "assets/fa/webfonts", f)), "нет шрифта значков " + f
    assert os.path.isfile(os.path.join(_ROOT, "assets/fa/LICENSE.txt"))
    with open(os.path.join(_ROOT, LOGO.lstrip("/")), "rb") as f:
        assert f.read(8) == b"\x89PNG\r\n\x1a\n", LOGO
    bad, nolink, n = [], [], 0
    for rel, html in _site_html():
        if _CDN.search(html):
            bad.append(rel)
        if re.search(r'class="fa-(?:solid|regular|brands)\b', html):
            n += 1
            if FA_CSS not in html:
                nolink.append(rel)
    assert not bad, ("значки или логотип со стороннего CDN", len(bad), bad[:5])
    assert n > 2000 and not nolink, ("страница со значками без своей копии Font Awesome", n, nolink[:5])
    for gen in ("tools/build_case_pages.py", "tools/build_course_entry.py", "tools/build_legal.py"):
        assert "cdnjs.cloudflare.com/ajax" not in _read(gen) and "https://i.ibb.co" not in _read(gen), gen
    home = _html()
    assert '<link rel="stylesheet" href="%s" media="print" onload="this.media=\'all\';this.onload=null">' % FA_CSS in home, \
        "значки по-прежнему не блокируют первый кадр"
    assert 'preconnect" href="https://cdnjs' not in home and '<img src="%s" alt="AIT">' % LOGO in home


def _env():
    if "browser" in _B:
        return _B
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
    import atexit
    if os.path.join(_ROOT, "tools") not in sys.path:
        sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import partners_check as C
    from tg_miniapp_check import serve
    if not os.path.exists(C.CHROMIUM):
        _skip("нет Chromium: " + C.CHROMIUM)
    srv, base = serve(_ROOT)
    browser = C.launch(C.playwright())
    _B.update(C=C, browser=browser, base=base)

    def close():
        try:
            browser.close()
        finally:
            srv.shutdown()
    atexit.register(close)
    return _B


def test_render_icons_without_outside_hosts():
    """FR-SITE326: все чужие хосты закрыты (так видит сайт посетитель, у которого не открываются CDN) — значки и логотип всё
    равно на месте: шрифт Font Awesome загружен, у значка в шапке есть ширина, логотип нарисован."""
    e = _env()
    for path, size, icon in (("/", (1440, 900), "#hdr-q i"), ("/", (390, 844), "#burger i"), ("/about/", (1440, 900), "#hdr-q i"),
                             ("/cases/m09-01/", (1440, 900), "main i.fa-user"), ("/404.html", (1024, 768), "i")):
        ctx, pg = e["C"].new_page(e["browser"], size)
        try:
            pg.goto(e["base"] + path, wait_until="load")
            pg.wait_for_function("() => [...document.fonts].some(f => f.family.includes('Font Awesome 6') && f.status === 'loaded')",
                                 timeout=8000)
            w, logo = pg.evaluate("""s => {
                const i = document.querySelector(s), l = document.querySelector('img[src$="ait-logo.png"]');
                return [i ? i.getBoundingClientRect().width : -1, l ? l.naturalWidth : -1];
            }""", icon)
            assert w > 0, (path, size, "значок без ширины", w)
            assert logo > 0 or path == "/404.html", (path, size, "логотип не загрузился", logo)
            assert not pg.bad, (path, size, pg.bad[:3])
        finally:
            ctx.close()


def test_render_sound_is_one_keyboard_stop():
    """FR-SITE336 (обход персонами 16.12: «первые две остановки Tab — „Включить звук“, дважды подряд»): на первом экране и финале Tab
    останавливается на звуке один раз — на кнопке плашки, рамка фокуса у неё видна; у кружка плашки нет, остановка — сам кружок."""
    e = _env()
    for size, touch in (((1440, 900), False), ((390, 844), True)):
        ctx, pg = e["C"].new_page(e["browser"], size, lang="ru", touch=touch)
        try:
            pg.goto(e["base"] + "/", wait_until="load")
            pg.wait_for_function("() => document.documentElement.classList.contains('head-big')", timeout=8000)
            stops = []
            for _ in range(3):
                pg.keyboard.press("Tab")
                stops.append(pg.evaluate("() => document.activeElement.id || document.activeElement.className"))
            assert stops[0] == "snd" and "head" not in stops and stops.count("snd") == 1, (size, stops)
            pg.evaluate("() => document.querySelector('.snd').focus()")
            pg.keyboard.press("Enter")
            assert pg.evaluate("() => document.querySelector('.snd').classList.contains('live')"), (size, "звук с клавиатуры не включился")
            pg.evaluate("() => { location.hash = 'pricing'; }")
            pg.wait_for_function("() => document.documentElement.classList.contains('has-bubble')", timeout=8000)
            assert pg.evaluate("() => document.querySelector('#head').tabIndex") == 0, (size, "до звука у кружка с клавиатуры не дойти")
            assert pg.evaluate("() => getComputedStyle(document.querySelector('.speaker')).visibility") == "hidden", size
            # ролик, брошенный на полпути (экран сменили раньше, чем он докачался), — не ошибка страницы
            bad = [x for x in pg.bad if ".mp4" not in x]
            assert not bad, (size, bad[:3])
        finally:
            ctx.close()


def test_render_function_button_is_clear_and_steady():
    """FR-SITE371 в Chromium (вместо вкладок FR-SITE327, где подпись на телефоне была 9–10,5 px). На кнопке — название функции 14 px холста;
    под палец — не ниже 40 px холста; в списке — все десять, целиком на экране, ни одно слово не под кружком и не шире своей строки;
    контраст — не ниже 4,5 : 1. Выбрали — функция одна на всех четырёх экранах, кнопка не сдвинулась ни на пиксель; ← → и ↑ ↓ ходят по
    списку и экран не листают; ушли с экрана — список закрыт."""
    js = r"""const W = ms => new Promise(r => setTimeout(r, ms)), bad = [], k = (window.__cv || {}).k || 1, B = e => e.getBoundingClientRect(), S = document.querySelector('#mapping'), pk = S.querySelector('.pbx-pick'), b = pk.querySelector('.pk-b'), m = pk.querySelector('.pk-m');
      const ch = c => c.match(/[\d.]+/g).map(Number), lin = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }, lum = c => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
      const ratio = (f, g) => { f = ch(f); g = ch(g); const a = f.length > 3 ? f[3] : 1, x = lum([0, 1, 2].map(i => f[i] * a + g[i] * (1 - a))), y = lum(g); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
      if (parseFloat(getComputedStyle(b).fontSize) < 14) bad.push('кегль'); if (B(b).height / k < 39.5) bad.push('под палец ' + B(b).height / k); if (!m.hidden) bad.push('открыт сразу');
      const h = B(document.querySelector('#head')), R = h.width / 2, cx = h.left + R, cy = h.top + R, pos = [], names = [];
      for (let i = 0; i < 10; i++) { b.click(); await W(30); const L = [...m.querySelectorAll('[data-v]')]; if (L.length !== 10) bad.push('строк ' + L.length);
        if (!i) L.forEach(o => { const q = o.querySelector('span'), g = document.createRange(); g.selectNodeContents(q); const r = g.getBoundingClientRect(), z = B(o); names.push(q.textContent);
          if (z.left < 0 || z.right > innerWidth || z.bottom > innerHeight || z.top < 0) bad.push(q.textContent + ' за экраном'); if (r.right > z.right - 4 || r.left < z.left) bad.push(q.textContent + ' шире строки');
          if (Math.hypot(Math.max(r.left, Math.min(cx, r.right)) - cx, Math.max(r.top, Math.min(cy, r.bottom)) - cy) < R) bad.push(q.textContent + ' под кружком');
          if (ratio(getComputedStyle(o).color, getComputedStyle(m).backgroundColor) < 4.5) bad.push(q.textContent + ' бледно'); });
        L[i].click(); await W(60); if (!m.hidden) bad.push('не закрылся'); const z = B(b); pos.push([z.left, z.top, z.width, z.height].map(v => Math.round(v * 2) / 2).join());
        if (b.querySelector('span').textContent !== names[i]) bad.push(['на кнопке', names[i]]);
        if ([...document.querySelectorAll('.pbx-pick .pk-b span')].some(q => q.textContent !== names[i])) bad.push(['у четырёх экранов — разное', names[i]]); }
      if (new Set(pos).size !== 1) bad.push(['кнопка сдвинулась', [...new Set(pos)]]);
      /* с клавиатуры: стрелка вниз открывает список на выбранной, → — соседняя, Enter — выбор; экран стоит */
      const key = (e, n) => e.dispatchEvent(new KeyboardEvent('keydown', { key: n, bubbles: true, cancelable: true })); b.focus(); key(b, 'ArrowDown'); await W(40);
      if (m.hidden || document.activeElement.dataset.v !== '9') bad.push('стрелка не открыла'); key(document.activeElement, 'ArrowLeft'); if (document.activeElement.dataset.v !== '8') bad.push('стрелка влево'); key(document.activeElement, 'ArrowUp'); if (document.activeElement.dataset.v !== '6') bad.push('стрелка вверх');
      if (document.querySelector('.slide.on').id !== 'mapping') bad.push('стрелки листают экран'); key(document.activeElement, 'Escape'); if (!m.hidden || document.activeElement !== b) bad.push('Esc');
      b.click(); await W(30); document.querySelector('[data-go="faq"]').click(); await W(500); if (!m.hidden) bad.push('ушли с экрана — список открыт');
      if (document.documentElement.scrollWidth > innerWidth) bad.push('вширь'); return bad;"""
    jobs = [((lang, size), size, lang, touch, False, "/#mapping", js) for lang in ("ru", "en")
            for size, touch in (((1440, 900), False), ((1024, 768), False), ((820, 1180), True), ((390, 844), True), ((360, 560), True), ((320, 568), True))]
    for key, got in _at_once(jobs):
        assert got == [], (key, got if not isinstance(got, list) else got[:6])


# Окна между телефоном и компьютером и сами телефон с компьютером — для FR-SITE345
_WINDOWS = ((980, 669), (922, 768), (900, 660), (841, 701), (800, 600), (700, 560), (920, 827), (950, 827), (900, 900), (768, 1024), (820, 1180),
            (1024, 768), (1100, 800), (1440, 900), (390, 844), (360, 640))


def _windows(lang, slide, js, wait=260, more=()):
    """Один и тот же экран во всех окнах _WINDOWS: страница одна, меняется только размер окна — как когда его тянут за край."""
    e = _env()
    ctx, pg = e["C"].new_page(e["browser"], (1440, 900), lang=lang, reduced=True)
    out = []
    try:
        pg.goto(e["base"] + "/#" + slide, wait_until="load")
        pg.wait_for_function("() => document.fonts.status === 'loaded'", timeout=8000)
        pg.wait_for_timeout(500)
        for w, h in _WINDOWS + tuple(more):
            pg.set_viewport_size({"width": w, "height": h})
            pg.wait_for_timeout(wait)
            out += [((w, h), lang, slide, b) for b in pg.evaluate(js)]
        assert not pg.bad, (lang, slide, pg.bad[:3])
    finally:
        ctx.close()
    return out


def test_render_whole_face_in_any_window():
    """FR-SITE345. Владелец 29.12, к снимку окна 980×669 — лицо во всю ширину, обрезано по нос, кнопки плеера на лбу, плашка на носу:
    «проверь чтобы такого не было». На первом экране и в финале в любом окне: голова в кадре целиком (волосы, глаза, рот, борода), кнопки
    плеера — ниже рта и выше плашки, текст — под лицом или рядом, весь на экране, и ни одна строка не сжата."""
    js = r"""() => { const B = e => e.getBoundingClientRect(), Q = q => [...document.querySelectorAll(q)], bad = [], H = B(document.querySelector('#head')), v = B(document.querySelector('#head-video'));
      document.querySelector('#head').classList.add('ended');
      /* кадр квадратный, object-fit: cover, object-position: 50% 18% — где в нём голова: волосы с 8 % высоты, рот на 58 %, борода до 79 % */
      const s = Math.max(v.width, v.height), y = p => v.top - (s - v.height) * 0.18 + s * p, pill = B(document.querySelector('.speaker'));
      if (y(0.08) < 0) bad.push('волосы за краем ' + Math.round(y(0.08))); if (y(0.79) > H.bottom + 1) bad.push('борода обрезана');
      if (pill.top < y(0.62)) bad.push('плашка на лице'); if (Math.abs((v.left + v.right) / 2 - (H.left + H.right) / 2) > 1.5) bad.push('лицо не по середине');
      Q('.hctl button').forEach(b => { const q = B(b); if (!q.width) return; if (q.top < y(0.585)) bad.push('кнопка плеера на рту или выше'); if (q.bottom > pill.top) bad.push('кнопка плеера на плашке'); });
      Q('.slide.on .hero-txt .h1, .slide.on .hero-txt .hero-sub, .slide.on .hero-txt .btn, .slide.on .st-legal').forEach(e => { const q = B(e); if (!q.width) return;
        if (q.height < 14) bad.push('строка сжата: ' + e.className); if (q.bottom > innerHeight + 1 || q.right > innerWidth + 1 || q.left < -1) bad.push('за экраном: ' + e.className);
        if (q.top < pill.bottom && q.bottom > H.top && q.right > H.left + 1 && q.left < H.right - 1) bad.push('на лице: ' + e.className); });
      return bad; }"""
    bad = []
    for lang in ("ru", "en"):
        for slide in ("hero", "start"):
            bad += _windows(lang, slide, js)
    assert not bad, (len(bad), bad[:8])


def test_render_bubble_hides_nothing_in_small_windows():
    """FR-SITE345: в окне шире телефона кружок не закрывает ни вопроса, ни его плюса, экраны не прокручиваются, а имя в круге ИИ-сотрудника не
    обрезано (в окне 900×660 два последних плюса были под кружком, а «ИИ-ассистент руководителя» — без последней строки). Ред. 29.12
    (FR-SITE346): колонка слева у всех блоков одна, и на 1024…1300 px рамка цен заходила под кружок — «в Нейронии, кредитами» и «Нужен
    закрытый контур?» были закрыты лицом; слова рамки — не под кружком и не за её краем."""
    faq = r"""() => { const B = e => e.getBoundingClientRect(), h = B(document.querySelector('#head')), cx = h.left + h.width / 2, cy = h.top + h.height / 2, bad = [];
      if (innerWidth > 600) document.querySelectorAll('#faq-qa summary').forEach(s => { const q = B(s), x = Math.max(q.left, Math.min(cx, q.right)), y = Math.max(q.top + q.height / 2 - 7, Math.min(cy, q.top + q.height / 2 + 7));
        if (Math.hypot(x - cx, y - cy) < h.width / 2) bad.push('под кружком: ' + s.textContent.trim().slice(0, 24)); });
      const f = document.querySelector('#faq .frame'); if (f.scrollHeight - f.clientHeight > 1) bad.push('прокрутка ' + (f.scrollHeight - f.clientHeight)); return bad; }"""
    ring = r"""() => { const n = document.querySelector('#private .pbx-ag .nm'), f = document.querySelector('#private .frame'), bad = [];
      if (!n) return ['круга нет']; if (n.scrollHeight - n.clientHeight > 1) bad.push('имя обрезано'); if (f.scrollHeight - f.clientHeight > 1) bad.push('прокрутка'); return bad; }"""
    price = r"""() => { const B = e => e.getBoundingClientRect(), h = B(document.querySelector('#head')), cx = h.left + h.width / 2, cy = h.top + h.height / 2, c = B(document.querySelector('.pb-card')), bad = [];
      document.querySelectorAll('.pb-card .pb-p, .pb-card .pb-t b, .pb-card .pb-t > span, .pb-card .pb-i li, .pb-card .emp, .pb-card .pb-tk, #pb-go').forEach(e => {
        const g = document.createRange(); g.selectNodeContents(e); [...g.getClientRects()].forEach(q => { if (!q.width) return; const s = e.textContent.trim().slice(0, 24);
          if (Math.hypot(Math.max(q.left, Math.min(cx, q.right)) - cx, Math.max(q.top, Math.min(cy, q.bottom)) - cy) < h.width / 2) bad.push('под кружком: ' + s);
          if (e.id !== 'pb-go' && q.right > c.right - 6) bad.push('за краем рамки: ' + s); if (q.bottom > innerHeight || q.top < 0) bad.push('за экраном: ' + s); }); });
      const f = document.querySelector('#pricing .frame'); if (f.scrollHeight - f.clientHeight > 1) bad.push('прокрутка'); return [...new Set(bad)]; }"""
    bad = []
    for lang in ("ru", "en"):
        bad += _windows(lang, "faq", faq) + _windows(lang, "private", ring, 420) + _windows(lang, "pricing", price, 320, ((1180, 820), (1280, 720), (1280, 800), (1366, 768)))
    assert not bad, (len(bad), bad[:8])


def _at_once(jobs):
    """Одна и та же проверка сразу на нескольких страницах: скрипт запускается на всех, потом собираются ответы, — ждём один раз, а не
    столько раз, сколько размеров. jobs — [(метка, размер, язык, телефон?, движение?, адрес, js)], js — тело async-функции, возвращает ответ."""
    e, pages, out = _env(), [], []
    try:
        for key, size, lang, touch, move, path, js in jobs:
            ctx, pg = e["C"].new_page(e["browser"], size, lang=lang, touch=touch, reduced=not move)
            pages.append((key, ctx, pg, js))
            pg.goto(e["base"] + path, wait_until="load")
        for key, ctx, pg, js in pages:
            pg.wait_for_function("() => document.fonts.status === 'loaded' && document.querySelector('.slide.on')", timeout=8000)
            pg.wait_for_timeout(300)
            pg.evaluate("() => { window.__r = null; (async () => { %s })().then(r => { window.__r = [r]; }, x => { window.__r = ['ОШИБКА ' + x]; }); }" % js)
        for key, ctx, pg, js in pages:
            pg.wait_for_function("() => window.__r", timeout=60000)
            out.append((key, pg.evaluate("() => window.__r[0]")))
            # ролик, брошенный на полпути (экран сменили раньше, чем он докачался), — не ошибка страницы
            bad = [x for x in pg.bad if ".mp4" not in x]
            assert not bad and not pg.errors, (key, bad[:3], pg.errors[:3])
    finally:
        for key, ctx, pg, js in pages:
            ctx.close()
    return out


def test_render_one_button_on_every_screen():
    """FR-SITE346. Владелец 29.12: «почему кнопки разного размера каждый блок???? БРЕД». Кнопка блока — одного размера на всех экранах, и
    у экранов от диагностики до вопросов — на одном и том же месте; у кейсов на её месте строка поиска той же величины. Правый край
    заголовков тоже один. Исключение одно: вопросы в окне 1024…1179 px — их колонка левее, иначе списку не хватает ширины до кружка."""
    js = r"""const W = ms => new Promise(r => setTimeout(r, ms)), out = [];
      for (const id of [...document.querySelectorAll('.slide')].map(s => s.id)) {
        const a = document.querySelector('[data-go="' + id + '"]'); if (a) a.click(); else window.dispatchEvent(new KeyboardEvent('keydown', { key: id === 'start' ? 'End' : 'Home' }));
        await W(260); const s = document.getElementById(id);
        const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && getComputedStyle(e).visibility !== 'hidden' && !e.closest('[hidden]') && !e.closest('.pb-card') && !e.closest('.qa'); };
        for (const b of [...s.querySelectorAll('.btn, .cs-q')].filter(vis)) { const r = b.getBoundingClientRect(); out.push([id, b.className, r.left, r.top, r.width, r.height, s.classList.contains('on')]); } }
      return out;"""
    sizes = [((1440, 900), False), ((1024, 768), False), ((1280, 720), False), ((390, 844), True), ((390, 664), True), ((360, 640), True), ((360, 800), True), ((320, 568), True)]
    for lang in ("ru", "en"):
        for (size, touch), got in _at_once([((s, t), s, lang, t, False, "/", js) for s, t in sizes]):
            # по одной на экран: у первого «Узнать больше» — строкой под кнопкой, а не второй кнопкой (FR-SITE356)
            assert isinstance(got, list) and len(got) == 10 and all(g[6] for g in got), (lang, size, got)
            w, h = {(round(g[4]), round(g[5])) for g in got if g[0] == "mapping"}.pop()
            assert all(abs(g[4] - w) <= 1 and abs(g[5] - h) <= 1 for g in got), (lang, size, "размер", [(g[0], g[4], g[5]) for g in got])
            row = [g for g in got if g[0] not in ("hero", "start")]
            assert [g[0] for g in row] == ["maturity", "mapping", "playbook", "deploy", "private", "cases", "pricing", "faq"], (size, row)
            x, y = row[1][2], row[1][3]
            for g in row:
                left = 80 if g[0] == "faq" and 1024 <= size[0] < 1180 else 1.6
                assert abs(g[3] - y) <= 1.6 and x - left <= g[2] <= x + 1.6, (lang, size, g[0], "место", g[2:4], (x, y))


def test_low_phone_button_stands_beside_the_face():
    """FR-SITE367: порог один и тот же в CSS (кружок меньше, фото ниже) и в JS (кнопка в ряду кружка) — иначе на границе кружок уже маленький,
    а кнопка ещё ищет место над ним. Рамка экрана не прокручивается, кнопка считается после того, как группа встала на место."""
    html = _html()
    lim = int(re.search(r"function lowPh\(\) \{ return CTAV && CV\(\)\.m && SW\(\) <= 600 && SH\(\) < (\d+); \}", html).group(1))
    q = "@container stage (max-width:600px) and (max-height:%dpx)" % (lim - 1)
    assert q + " { #cv { --bs: 108px; } }" in html and q + " { #cv { --heroH: 50cqh; } }" in html
    home = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    assert "#cv { --bs: 108px; } }" in home and "#cv .vis-top > .cta-b, #cv .pr-split > .cta-b { margin: 0 !important; }" in home
    mob, fp, pf = (html[html.index("  function %s() {" % n):] for n in ("mobLayout", "fitPricing", "pinFaq"))
    assert mob.index("if (low) low = ctaBot(sl, cv0, true) != null;") < mob.index("if (low) ctaBot(sl, cv0, true); else cv0.style.marginTop = sp._air[2] + 'px'; return; }") < \
        mob.index("{ matAir(sp, vis, cv0, low); if (low) ctaBot(sl, cv0, true); return; }")
    assert fp.index("low = !!cv && lowPh() && ctaBot(sl, cv, true) != null") < fp.index("if (low) ctaBot(sl, cv, true); else { cv.style.marginTop")
    assert "ok = !lowPh() && ctaBot(fl, cv1) != null" in pf[:2500], "FAQ: на низком телефоне место над кружком не ищется — сразу ряд кружка"


def test_render_low_phone_nothing_under_the_face():
    """FR-SITE367. Владелец 29.12 про кейс на телефоне: «все друг на друга находит не хочу так». На главной то же было на низком телефоне
    (360 × 560 — браузер с панелями): кружок закрывал «Узнать больше» на пяти экранах, а на последнем кнопка касалась значков соцсетей.
    Ред. FR-SITE368 (30.12: «это ок если заходит под кружок»): ни одного слова под кружком нет и сейчас; в ряду кружка до кнопки 12 px, а на
    632…699 px кружок заходит на край кнопки не больше чем на 12 px."""
    js = r"""const W = ms => new Promise(r => setTimeout(r, ms)), bad = [], at = [], B = e => e.getBoundingClientRect();
      for (const id of ['maturity', 'mapping', 'playbook', 'deploy', 'private', 'cases', 'pricing', 'faq', 'start']) {
        const a = document.querySelector('[data-go="' + id + '"]'); if (a) a.click(); else window.dispatchEvent(new KeyboardEvent('keydown', { key: 'End' }));
        await W(420); for (let i = 0; id !== 'start' && i < 40 && !document.querySelector('#head.bubble'); i++) await W(100);
        const s = document.getElementById(id), seen = e => { const r = B(e), c = getComputedStyle(e); return r.width > 0 && c.visibility !== 'hidden' && !e.closest('[hidden]'); };
        const b = [...s.querySelectorAll('.btn, .cs-q')].filter(e => seen(e) && !e.closest('.pb-card') && !e.closest('.qa'))[0], q = b && B(b);
        if (!s.classList.contains('on') || !b) { bad.push([id, 'экран не открылся']); continue; }
        if (id === 'start') { const n = [...s.querySelectorAll('a i')].filter(e => seen(e) && !b.contains(e)).map(e => B(e).top); if (Math.min(...n) - q.bottom < 9) bad.push([id, 'кнопка у значков', Math.min(...n) - q.bottom]); continue; }
        const h = B(document.querySelector('#head')), R = h.width / 2, cx = h.left + R, cy = h.top + R, gap = r => Math.hypot(Math.max(r.left, Math.min(cx, r.right)) - cx, Math.max(r.top, Math.min(cy, r.bottom)) - cy) - R;
        /* кнопка — капсула: ближе всего к кружку её скруглённый край */
        const rc = q.height / 2, g = Math.hypot(Math.max(q.left + rc, Math.min(cx, q.right - rc)) - cx, q.top + rc - cy) - rc - R;
        const k = (window.__cv || {}).k || 1, H = innerHeight / k; if (g / k < (H < 632 ? 15 : -8)) bad.push([id, 'кнопка у кружка', g / k]);
        if (id !== 'cases') at.push([id, Math.round(q.left), Math.round(q.top), Math.round(q.width), Math.round(q.height)]);
        const t = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); while (t.nextNode()) { const e = t.currentNode.parentElement;
          if (!t.currentNode.textContent.trim() || !e.closest('.inner') || !seen(e) || e.closest('details:not([open]) > :not(summary)')) continue;
          const r = document.createRange(); r.selectNodeContents(t.currentNode); if ([...r.getClientRects()].some(c => c.width && gap(c) < -1)) bad.push([id, 'под кружком', t.currentNode.textContent.trim().slice(0, 30)]); }
        const f = s.querySelector('.frame'); if (f.scrollHeight - f.clientHeight > 1) bad.push([id, 'прокрутка']); }
      return { bad, at };"""
    sizes = [(360, 560), (375, 548), (360, 612), (390, 620), (320, 545), (375, 632), (375, 635)]
    for lang in ("ru", "en"):
        for size, got in _at_once([(s, s, lang, True, False, "/", js) for s in sizes]):
            assert isinstance(got, dict) and not got["bad"], (lang, size, got if not isinstance(got, dict) else got["bad"][:4])
            for i, name in enumerate(("слева", "сверху", "ширина", "высота")):
                v = [g[i + 1] for g in got["at"]]
                assert max(v) - min(v) <= 1, (lang, size, name, got["at"])


def test_phone_parts_share_the_air():
    """FR-SITE368. Владелец 30.12, снимок главной на телефоне 360 × 560: «слишком прилепает друг к другу все»; «это ок если заходит под кружок».
    Свободное место висело сверху и снизу экрана, а внутри части стояли вплотную. Экран — столбик частей: место между ними делится по долям
    (airCol), меряется нарисованное, а не рамки строк. Пороги высоты в CSS и JS одни и те же."""
    html = _html()
    home = html[html.index("/* page:css:start */"):html.index("/* page:css:end */")]
    low = "@container stage (max-width:600px) and (max-height:759px) { #cv { --hdr: 60px; } #cv .frame .kicker { display: none; }"
    assert low in home, "надзаголовок — только там, где есть место: телефон от 760 px"
    assert "#cv .pb-t > span" not in html and ".pb-i .lw" not in html, "вторых строк в рамке цен больше нет ни на одном размере (FR-SITE370) — прятать нечего"
    # кнопка: 12 px от кольца; с 632 до 699 px — под край кружка, но не больше 12 px (до надписи внутри кнопки — ещё 8)
    assert "function rgap(side) { return SW() > 600 || !CTAV ? 8 : side || SH() >= 700 || lowPh() ? 12 : -12; }" in html
    # фото уступает тексту первого и последнего экранов непрерывно — без ступеней по высоте
    assert "#cv { --heroH: max(45cqh, min(62cqh, 100cqh - 312px)); }" in home
    # шапка: просвет от меню до кнопки — не меньше 13 px (вкладок с их просветами больше нет, FR-SITE371)
    assert "#cv .pbx-pick {" not in home
    assert "@container stage (max-width:600px) { .hdr-r { gap: clamp(13px, 3.4cqw, 16px); }" in html
    # четыре экрана пути — одни и те же отступы: сцена продолжается (FR-SITE207)
    pa = html[html.index("  function pathAir(it, o, low) {"):html.index("  function matAir(sp, vis, cv, low) {")]
    assert "it.forEach(function (q) { q.pbx.style.setProperty('--ph', ph + 'px');" in pa and "q.sp._air = [r[0], r[1], m]; });" in pa
    # расчёт: сумма просветов — ровно свободное место; внутри не шире 40 px своей доли, остаток — сверху и снизу
    node = shutil.which("node")
    if not node:
        _skip("нет Node")
    src = "var AIRM = 40, AIRN = 22;\n" + html[html.index("  function airCol(top, bot, P, w) {"):html.index("  /* верх кнопки, которая стоит над кружком")]
    assert "  var AIRM = 40, AIRN = 22;\n" in html
    js = src + """
      const P = [[60, 100], [120, 180], [190, 340], [350, 362]], w = [1.1, 1, 1.1, 0.8, 1], R = {};
      for (const [k, bot] of [['tight', 420], ['norm', 470], ['tall', 720]]) { const G = airCol(50, bot, P, w); R[k] = { G: [0, 1, 2, 3, 4].map(i => G[i]), u: G.u }; }
      console.log(JSON.stringify(R));"""
    got = json.loads(subprocess.run([node, "-e", js], capture_output=True, text=True, check=True).stdout)
    used, w = 40 + 60 + 150 + 12, [1.1, 1, 1.1, 0.8, 1]
    for k, bot in (("tight", 420), ("norm", 470), ("tall", 720)):
        G = got[k]["G"]
        assert abs(sum(G) - (bot - 50 - used)) < 0.01 and min(G) > 0, (k, G)
        assert all(G[i] <= 40 * w[i] + 0.01 for i in (1, 2, 3)), (k, G)
        assert abs(G[0] / w[0] - G[4] / w[4]) < 0.01, (k, "сверху и снизу — по доле", G)
    assert all(abs(got["norm"]["G"][i] / w[i] - got["norm"]["u"]) < 0.01 for i in range(5)), "места в обрез — всем поровну"


def test_render_phone_has_air():
    """FR-SITE368 в Chromium: tools/qa/air.js меряет по буквам, значкам и рамкам. На обычном и низком телефоне между любыми соседними частями десяти
    экранов — от 10 px, вокруг рамки цен — от 17, в шапке между кнопками — от 12, между словами вкладок — от 9; ни одного слова под кружком."""
    e = _env()
    node = shutil.which("node")
    env = dict(os.environ, PORT=e["base"].rsplit(":", 1)[1].strip("/"))
    if node and "NODE_PATH" not in env:
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    if not node or subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        _skip("нет Node или Playwright для него")
    runs = [subprocess.Popen([node, os.path.join(_ROOT, "tools", "qa", "air.js")] + a, env=env, stdout=subprocess.PIPE, text=True)
            for a in (["ru", "390x664", "360x560"], ["en", "390x664", "360x560"], ["all", "375x548"], ["all", "412x785"])]
    for r in runs:
        out = r.communicate()[0]
        assert "экранов 20, тесно 0" in out, out[out.find("экранов "):][:1500] or out[-600:]


def test_everything_is_centred():
    """FR-SITE365. Владелец 29.12, снимок шапки с телефона: «по середине все - че неровно то». Кружок меню был 40 px, кнопка рядом — 37, а значок и
    надпись стояли на 1 px выше середины. Высота у шапки одна (--hbt), и у страниц кейсов та же; line-height: normal — браузер ставит базовую
    линию сам, без округления вверх; кегль значков кратен четырём — рисунок попадает в целые пиксели."""
    html = _html()
    assert ".hdr { --hbt: 40px; } @container stage (max-width:399px) { .hdr { --hbt: 38px; } } @container stage (max-width:389px) { .hdr { --hbt: 36px; } }" in html
    for sel in (".cta { height: var(--hbt);", ".lang-b { display: inline-flex; align-items: center; gap: 0.4rem; height: var(--hbt);"):
        assert html.count(sel) == 1, sel
    assert len(re.findall(r"\.(?:burger|hdr-q) \{[^}]*width: var\(--hbt\); height: var\(--hbt\);", html)) == 2, "меню и лупа — кружки той же высоты"
    assert ".fa-solid, .fa-regular, .fa-brands { line-height: normal; }" in html and re.search(r"\n  \.btn \{[^}]*line-height: normal;", html)
    # кегль значков в кнопках: 11, 13, 14 и 15 px рисунок размазывают по двум строкам пикселей
    css = html[html.index("<style"):html.index("</style>")]
    for sel in (r"\.btn-s i", r"\.lm-nx i", r"\.nc-a i", r"\.mw-x", r"\.nt-i button", r"\.tkx \.tkx-x", r"\.burger", r"\.cx-x"):
        got = re.findall(r"(?:^|[\s,}])%s(?:, [^{]*)? \{[^}]*?font(?:-size)?: (?:\d+ )?(\d+)px" % sel, css)
        assert got and all(int(x) % 4 == 0 for x in got), (sel, got)
    page, base = _read("tools/cases/story/page.css"), _read("tools/cases/story/base.css")
    assert re.search(r"\.cta ?\{height:40px;", page.replace("; ", ";").replace(": ", ":").replace(" {", "{").replace("{ ", "{")), "у страниц кейсов на телефоне — те же 40 px"
    assert "font:700 .75rem/normal var(--fm)" in base and ".btn>span{position:relative;top:.03em}" in base
    # полоски меню — рамкой, а не буквой: кружок стоит на дробном пикселе, букву браузер ставит на целый
    assert ".burger i { width: 14px; height: 2px;" in html and ".burger i::before { content: none; }" in html


def test_one_file_pages_still_build():
    """tools/qa/onefile.py и onefile_case.py: владелец смотрит главную и кейс одним файлом до выкладки («где хтмл дай мне», 24.12). Окно методологии
    добавило портрет — и сборка главной тихо сломалась: заметили только 30.12, перед показом. Здесь — та же сборка без роликов и сети: всё, что
    страница берёт со своего домена, лежит внутри файла."""
    qa = os.path.join(_ROOT, "tools", "qa")
    if qa not in sys.path:
        sys.path.insert(0, qa)
    import onefile
    keep = onefile.fonts, onefile.clip
    try:
        onefile.fonts, onefile.clip = (lambda: ""), (lambda p: b"x")
        page = onefile.build()
        import onefile_all   # весь сайт одним файлом (владелец 30.12: «как мне все посмотреть? хтмл дашь?»): в нём всё новое, а не прежний сайт
        every = onefile_all.build()
    finally:
        onefile.fonts, onefile.clip = keep
    assert page.count("--one-face:url(") == 1 and page.count("var(--one-face)") == 2 and '"/andre_ai.jpg"' not in page
    for lang in ("ru", "en"):
        for part in ["k-%s-%d" % (lang, i) for i in range(20)] + ["p-%s-%s" % (k, lang) for k in ("cases", "about", "ai-strategy")]:
            assert every.count('id="%s"' % part) == 1, part
    where = json.loads(re.search(r'id="one-where">(.*?)</script>', every).group(1))
    raw = gzip.decompress(base64.b64decode(re.search(r'id="k-ru-%d">(.*?)</script>' % (where["m09-01"] // 50), every).group(1))).decode()
    assert "неявки в стоматологии" in raw.split("\x01")[where["m09-01"] % 50].split("</title>")[0], "кейс лежит там, где его ищет страница"


def test_render_reduced_motion_radar_is_on_the_last_level():
    """NFR-SITE120, ред. 30.12. С «уменьшением движения» название уровня и подпись сразу были последними («AI-NATIVE», «Процессы выстроены вокруг
    ИИ»), а фигура ещё десять секунд росла с первого уровня, и горела одна полоска из пяти. Теперь всё — на последнем уровне и стоит."""
    e = _env()
    js = r"""() => { const s = document.querySelector('#maturity'), p = s.querySelector('#radar .rp'), at = q => [...s.querySelectorAll(q)].findIndex(x => +getComputedStyle(x).opacity > 0.9);
      const last = p.querySelector('animate[attributeName="points"]').getAttribute('values').split(';').pop().split(/[ ,]/).map(Number), now = [...p.animatedPoints].flatMap(q => [q.x, q.y]);
      return { on: s.classList.contains('on'), name: at('.lvnow span'), cap: at('.rd-cap span'), off: Math.max(...last.map((v, i) => Math.abs(v - now[i]))),
        bars: [...s.querySelectorAll('.lvbar span')].map(x => new DOMMatrix(getComputedStyle(x, '::after').transform).a) }; }"""
    for size, path in (((390, 664), "/?lang=ru#maturity"), ((1440, 900), "/?lang=en#maturity")):
        ctx = e["browser"].new_context(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
        try:
            pg = ctx.new_page()
            pg.goto(e["base"] + path, wait_until="load")
            pg.wait_for_function("() => document.querySelector('#maturity').classList.contains('on')", timeout=8000)
            pg.wait_for_timeout(700)
            got = pg.evaluate(js)
            assert got["name"] == 4 and got["cap"] == 4 and got["off"] < 0.2 and got["bars"] == [1] * 5, (size, got)
        finally:
            ctx.close()


def test_render_everything_is_centred():
    """FR-SITE365 в Chromium: tools/qa/centered.js меряет нарисованное, а не рамки. Шапка, первый экран, окно, письмо, поиск и страница кейса — ничего не
    сдвинуто больше чем на 0,6 px; все размеры и экраны — тот же скрипт без --quick."""
    e = _env()
    node = shutil.which("node")
    env = dict(os.environ)
    if node and "NODE_PATH" not in env:
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    if not node or subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        _skip("нет Node или Playwright для него")
    runs = [subprocess.Popen([node, os.path.join(_ROOT, "tools", "qa", "centered.js"), e["base"], size, "--quick"], env=env, stdout=subprocess.PIPE, text=True)
            for size in ("390x664", "375x548", "1440x900")]   # телефоны — с панелями браузера: на 375 × 548 надпись кнопки стояла на 0,8 px ниже
    for r in runs:
        out = r.communicate()[0]
        n = re.search(r"промерено (\d+), неровно (\d+)", out)
        assert n and int(n.group(1)) > 60 and n.group(2) == "0", out[-1500:]


def test_render_transitions_between_screens():
    """FR-SITE349. Владелец 29.12: «чтобы друг за другом на каждом блоке все двигалось анимацией — просто невероятные переходы должны быть!».
    Рисунок уходящего экрана разбирается на детали и складывается в рисунок следующего — на холсте .fx; сели — холста нет, и классов
    перехода тоже. Между экранами пути холста нет: там сцена и так продолжается. Пролистали пять экранов подряд, не дожидаясь, — на месте
    последний, и ничего лишнего не осталось. При уменьшении движения холста нет вовсе."""
    ids = ["hero", "maturity", "mapping", "playbook", "deploy", "private", "cases", "pricing", "faq", "start"]
    path = {"mapping", "playbook", "deploy", "private"}
    js = r"""const W = ms => new Promise(r => setTimeout(r, ms)), out = [], on = () => [...document.querySelectorAll('.slide.on')].map(s => s.id).join();
      const go = id => { const a = document.querySelector('[data-go="' + id + '"]'); if (a) a.click(); else window.dispatchEvent(new KeyboardEvent('keydown', { key: id === 'start' ? 'End' : 'Home' })); }, left = () => document.querySelectorAll('canvas.fx, .fx-o, .fx-i, .fx-a').length;
      const look = async (a, b) => { go(b); await W(330); const c = document.querySelector('canvas.fx'); let ink = 0;
        if (c) { const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; for (let i = 3; i < d.length; i += 40) if (d[i] > 20) ink++; }
        await W(1500); out.push([a, on(), c ? ink : -1, left()]); };
      const L = IDS; for (let i = 0; i < 9; i++) await look(L[i], L[i + 1]);
      await look('start', 'hero'); await look('hero', 'start');
      for (const id of ['faq', 'pricing', 'cases', 'private', 'maturity']) { go(id); await W(130); }
      await W(2600); out.push(['quick', on(), -1, left()]); return out;""".replace("IDS", repr(ids))
    still = r"""const W = ms => new Promise(r => setTimeout(r, ms)); let seen = 0;
      for (const id of ['maturity', 'private', 'cases', 'pricing', 'faq', 'maturity']) { document.querySelector('[data-go="' + id + '"]').click(); for (let k = 0; k < 6; k++) { await W(50); if (document.querySelector('canvas.fx, .fx-o, .fx-i')) seen++; } }
      return [seen, document.querySelector('.slide.on').id];"""
    got = dict(_at_once([("en", (1440, 900), "en", False, True, "/", js), ("ru", (390, 844), "ru", True, True, "/", js), ("still", (1440, 900), "ru", False, False, "/", still)]))
    assert got["still"] == [0, "maturity"], got["still"]
    for k in ("en", "ru"):
        r = got[k]
        assert isinstance(r, list) and [x[1] for x in r[:9]] == ids[1:] and [x[1] for x in r[9:11]] == ["hero", "start"], (k, r)
        for a, b, ink, left in r[:11]:
            assert left == 0, (k, a, b, "остались следы перехода", left)
            assert (ink == -1) if (a in path and b in path) else ink >= 20, (k, a, b, "холст", ink)
        assert r[11][3] == 0 and r[11][1] == "maturity", (k, "пролистали подряд", r[11])


def test_render_private_contour():
    """FR-SITE348. Стена — вокруг всего: у всех десяти функций сотрудник, его системы, их подписи и своя модель — внутри неё, друг на друга не
    заходят, и подпись сцены — под стеной. Вживую: стена встаёт, модель подключается, артефакт долетает до стены, но ни разу не выходит за
    неё, а потом у подписи компании — ключ от Андре."""
    # функция выбирается в списке кнопки (FR-SITE371): строки собираются заново при каждом выборе
    geo = r"""const W = ms => new Promise(r => setTimeout(r, ms)), bad = [], P = document.querySelector('#private'), T = Array.from({ length: 10 }, (_, i) => ({ click: () => P.querySelector('.pbx-pick [data-v="' + i + '"]').click() }));
      for (let i = 0; i < T.length; i++) { T[i].click(); await W(120);
        const st = P.querySelector('.pbx-stage'), B = e => e.getBoundingClientRect(), w = [...P.querySelectorAll('.ctx-w path')].map(p => { const b = p.getBBox(), m = p.getScreenCTM(); return [b.x * m.a + m.e, b.y * m.d + m.f, (b.x + b.width) * m.a + m.e, (b.y + b.height) * m.d + m.f]; });
        const x0 = Math.min(w[0][0], w[1][0]), y0 = Math.min(w[0][1], w[1][1]), x1 = Math.max(w[0][2], w[1][2]), y1 = Math.max(w[0][3], w[1][3]), it = [];
        const text = e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
        P.querySelectorAll('.dpx-sy, .ctx-m, .pbx-ag').forEach(e => { it.push([e.className + ' ' + i, B(e)]); }); P.querySelectorAll('.dpx-sy .nm, .ctx-m .nm').forEach(e => it.push(['«' + e.textContent + '»', text(e)]));
        /* 31.12: «Рекламный кабинет» на 360 px стоял к стене вплотную — у подписей просвет не меньше 4 px */
        it.forEach(([n, r]) => { const z = n[0] === '«' ? 4 : 2; if (r.left < x0 + z || r.right > x1 - z || r.top < y0 + 2 || r.bottom > y1 - 2) bad.push([i, n, 'за стеной', Math.round(Math.min(r.left - x0, x1 - r.right, r.top - y0, y1 - r.bottom))]); });
        const nm = it.filter(x => x[0][0] === '«'); nm.forEach(([a, r], k) => nm.slice(k + 1).forEach(([b, q]) => { if (r.left < q.right - 1 && q.left < r.right - 1 && r.top < q.bottom - 1 && q.top < r.bottom - 1) bad.push([i, a, b, 'друг на друге']); }));
        const cap = text(P.querySelector('.pbx-cap')); if (cap.top < y1 - 1) bad.push([i, 'подпись на стене']); if (x0 < -1 || x1 > innerWidth + 1) bad.push([i, 'стена за экраном']);
        if (!P.querySelector('.ctx-l.key') || P.querySelectorAll('.ctx-w.on, .ctx-m.on').length !== 2) bad.push([i, 'итог не собран']); }
      return bad;"""
    # другая функция — сцена с первого шага
    live = r"""const S = document.querySelector('#private'); S.querySelector('.pbx-pick [data-v="2"]').click(); const t0 = performance.now(), B = e => e.getBoundingClientRect(), r = { hit: 0, out: 0, seen: 0, caps: [], key: false }; let near = false;
      while (performance.now() - t0 < 9600) { await new Promise(requestAnimationFrame); const f = S.querySelector('.ctx-f'), p = S.querySelectorAll('.ctx-w path'), c = S.querySelector('.pbx-cap').textContent;
        if (c && performance.now() - t0 > 1000 && r.caps[r.caps.length - 1] !== c) r.caps.push(c); if (!f || p.length < 2) continue;
        if (+getComputedStyle(f).opacity > 0.3) { r.seen++; const b = B(f), y = b.top + b.height / 2, v = [B(p[0]), B(p[1])], y0 = Math.min(v[0].top, v[1].top), y1 = Math.max(v[0].bottom, v[1].bottom), x0 = Math.min(v[0].left, v[1].left), x1 = Math.max(v[0].right, v[1].right);
          if (y < y0 || y > y1 || b.left < x0 || b.right > x1) r.out++; const n = Math.min(y - y0, y1 - y) < 24; if (n && !near) r.hit++; near = n; }
        if (S.querySelector('.ctx-l.key')) r.key = true; }
      return r;"""
    jobs = [((lang, size), size, lang, touch, False, "/#private", geo) for lang in ("ru", "en")
            for size, touch in (((1440, 900), False), ((1024, 768), False), ((390, 844), True), ((360, 640), True))]
    jobs += [(("live", lang), size, lang, touch, True, "/#private", live) for lang, size, touch in (("en", (1440, 900), False), ("ru", (390, 844), True))]
    for key, got in _at_once(jobs):
        if key[0] != "live":
            assert got == [], (key, got[:6])
            continue
        want = {"ru": ["Всё то же — внутри вашего контура", "Модель тоже ваша", "Наружу не уходит ничего", "Устанавливаю и передаю вам"],
                "en": ["The same team, now inside your walls", "The model is yours too", "Nothing gets out", "I install it and hand it over to you"]}[key[1]]
        assert isinstance(got, dict) and got["seen"] > 20 and got["out"] == 0 and got["hit"] >= 2 and got["key"], (key, got)
        assert [c.replace("\u00a0", " ") for c in got["caps"]][:4] == want, (key, got["caps"])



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

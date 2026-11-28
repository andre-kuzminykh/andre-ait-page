# -*- coding: utf-8 -*-
"""FR-SITE41 — лендинг AI Strategy (/ai-strategy/ и /ai-strategy/ru/).
FR-SITE102 — тарифы: ползунок «сколько сотрудников» (ред. 26.11 — FR-SITE119).
FR-SITE113…119, NFR-SITE103…105 — цены 26.11: только доллары, «Месяц | Год −17%» над
ползунком, три пакета главной по ценовой политике, «Первый процесс — бесплатно» под
каждым, 250+ — «По запросу» и письмо; в браузере их проверяет tools/pricing_check.py.
FR-SITE140…142 — до 250 сотрудников кнопка пакета ведёт прямо в продукт: пакет, размер,
период и язык страницы, промокод и партнёр из ссылки партнёра; у 250+ — письмо. В браузере
(test_render_*: Playwright и Chromium, нет их — пропуск) — стенд tools/entry_check.py.

Страница листается экранами, как биография и главная. Без зависимостей:
`python3 tests/test_strategy.py` или через pytest.
"""
import os
import re

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _raw(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _read(rel):
    """Страница с обычными пробелами вместо неразрывных.

    Генератор клеит служебные слова со следующим неразрывным пробелом
    (FR-SITE42, tools/typo.py), а проверки ниже про текст, а не про перенос:
    без нормализации каждая такая проверка падала бы на \u00a0. Сам перенос
    проверяется отдельно — по сырому файлу через _raw()."""
    return _raw(rel).replace(u"\u00a0", " ").replace(u"\u2011", "-")


def _en():
    return _read("ai-strategy/index.html")


def _ru():
    return _read("ai-strategy/ru/index.html")


def _pages():
    return (("en", _en()), ("ru", _ru()))


# ── страницы, общая вёрстка, языки ────────────────────────────────────────

def test_pages_and_shared_assets_exist():
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html",
                "assets/strategy.css", "assets/strategy.js",
                "tools/build_strategy.py", "tools/strategy_copy.py"):
        assert os.path.exists(os.path.join(_ROOT, rel)), "нет файла " + rel


def test_pages_share_css_and_js():
    for lang, html in _pages():
        assert '<link rel="stylesheet" href="/assets/strategy.css">' in html, lang
        assert '<script src="/assets/strategy.js"></script>' in html, lang


def test_html_lang_and_cross_links():
    en, ru = _en(), _ru()
    assert '<html lang="en">' in en and '<html lang="ru">' in ru
    assert '<a class="lang-opt" href="/ai-strategy/ru/">RU</a>' in en
    assert '<a class="lang-opt" href="/ai-strategy/">EN</a>' in ru
    assert '<span class="lang-opt active">EN</span>' in en
    assert '<span class="lang-opt active">RU</span>' in ru


def test_each_page_uses_its_own_video():
    """У лендинга свои ролики — владелец прислал их отдельно от главной."""
    assert 'src="/assets/strategy_en.mp4"' in _en()
    assert 'src="/assets/strategy_ru.mp4"' in _ru()


def test_language_is_stored_for_the_main_site():
    assert "localStorage.setItem('ait_lang', lang)" in _read("assets/strategy.js")


def test_pages_are_generated_not_hand_written():
    """Править ai-strategy/*.html руками нельзя — сборка перезапишет."""
    for lang, html in _pages():
        assert "tools/build_strategy.py" in html, lang + ": в шапке файла нет отметки о сборке"


# ── FR-SITE41: лицо слева на полэкрана, кружок только на мобилке ──────────

def test_face_keeps_the_proportions_of_the_main_site():
    """Пропорции как на главной в вебе: ролик 67%, колонка текста 44%.

    Правка владельца «сильно скрыл за чёрным»: раньше ролик был 60% при колоде
    с 50%, а растушёвка была скопирована из ЛАНДШАФТНОГО мобильного правила
    главной и начинала гасить лицо почти с середины экрана. Замер по столбцам
    яркости: на 40% ширины было 53 при 104 у главной."""
    css = _read("assets/strategy.css")
    assert "--head-w: 56%;" in css, "колода начинается там же, где на главной кончается лицо"
    assert re.search(r"\.head \{ left: 0; top: 0; width: 67%;[^}]*z-index: 3", css), \
        "ролик шире отступа колоды и лежит ПОД ней — как 67% на главной"
    assert ".head video { transform: translateX(-6%); }" in css, \
        "кадр сдвинут влево ровно как на главной, иначе лицо жмётся к тексту"
    assert "50vw" not in css, "рамку страницы нельзя мерить в vw: body{zoom} их умножает"
    assert ".head.mini" not in css, "на вебе голова не сжимается в кружок"
    mob = [b for b in re.findall(r"@media \(max-width:1023px\) \{.*?\n\}", css, re.S) if ".head {" in b]
    assert mob and "border-radius: 50%" in mob[0], "на мобилке голова — кружок"


def test_head_can_be_dragged_and_keeps_its_corner():
    """Правка владельца: «с хуя ли я не могу кружок двигать». Кружок таскают
    снова, но точка хранится как отступы от ПРАВОГО-НИЖНЕГО угла (FR-SITE94:
    «голова-кружок всегда справа»), а не как
    `top`: у мобильного браузера при показе адресной строки видимая область и
    координаты position:fixed расходятся, и сохранённый `top` выбрасывал
    кружок на середину экрана."""
    js = _read("assets/strategy.js")
    assert "pointerdown" in js and "pointermove" in js, "кружок перетаскивается"
    assert "head.style.bottom = p.b + 'px';" in js and "head.style.top = 'auto';" in js, \
        "точка считается от нижнего края, а не от верхнего"
    assert "b: window.innerHeight - e.clientY - drag.dy" in js, \
        "и при перетаскивании тоже"
    assert "function clampPos(p)" in js and "window.innerHeight - h - 8" in js, \
        "любая точка прижимается к окну — кружок не теряется"
    assert "if (drag && drag.moved < 8)" in js, \
        "тап с дрожанием пальца не считается перетаскиванием"
    css = _read("assets/strategy.css")
    mob = css[css.index("@media (max-width:1023px)"):]
    assert ".head { left: auto; right: clamp(" in mob and "bottom: calc(clamp(" in mob, \
        "исходное место кружка — правый нижний угол, задано в CSS"
    assert "head.style.right = p.r + 'px';" in js and "r: window.innerWidth - e.clientX - drag.dx" in js, \
        "точка считается от правого края"
    assert "var POS_KEY = 'ait_strategy_head_r';" in js, "новый ключ: прежние места от левого края сброшены"


# ── лендинг листается экранами, как биография ─────────────────────────────

SCREEN_IDS = ["top", "numbers", "usecases", "solution",
              "learning", "pricing", "start"]


def test_landing_is_a_deck_of_screens():
    """Не простыня и не scroll-snap: экраны сменяют друг друга анимацией."""
    css = _read("assets/strategy.css")
    assert "scroll-snap-type: y" not in css, "вертикальной прокрутки страницы нет — только смена экранов"
    assert "scroll-snap-type" not in css, \
        "лент с прокруткой на странице не осталось — листаем только экранами"
    assert re.search(r"html, body \{.*?overflow: hidden", css, re.S), "страница сама не прокручивается"
    assert "overflow: hidden; scrollbar-width: none; }" in css, \
        "и внутри экрана прокрутки нет: правка владельца «не листать, только по блокам»"
    assert ".screen.active { display: flex; }" in css
    assert ".deck.leaving .screen.active" in css and ".deck.entering .screen.active" in css
    assert "@keyframes slideInScreen" in css
    for lang, html in _pages():
        assert html.count('<section class="screen') == 13, lang + ": тринадцать экранов"
        for sid in SCREEN_IDS:
            assert 'id="%s"' % sid in html, "%s: нет экрана %s" % (lang, sid)


def test_screens_switch_by_wheel_swipe_and_keys():
    js = _read("assets/strategy.js")
    for handler in ("'wheel'", "'touchstart'", "'touchend'", "'keydown'"):
        assert js.count(handler), "нет обработчика " + handler
    assert "innerScroll" in js, "внутри прокручиваемых лент колесо не перехватывается"
    assert re.search(r"now - lastWheel < \d+", js), "один жест = один экран"


def test_menu_lists_six_product_chapters():
    """Экран с вопросами удалён, первый пункт теперь «Solution» (правка владельца)."""
    nav = ["solution", "usecases", "process", "learning", "pricing", "start"]
    for lang, html in _pages():
        header = html[html.index("<header>"):html.index("</header>")]
        for key in nav:
            assert 'data-go="%s"' % key in header, "%s: в меню нет раздела %s" % (lang, key)
        assert header.count('class="nav-tab') == len(nav), lang + ": в меню шесть разделов"
    assert ">Use Cases<" in _en(), "раздел называется Use Cases, а не Businesses"
    assert ">Problem<" not in _en(), "пункта «Problem» в меню быть не должно"
    assert ">Solution<" in _en(), "первый раздел называется Solution"


def test_home_icon_replaces_the_back_button():
    """Правка владельца: «вместо кнопки BACK иконку домой рядом с меню»."""
    css = _read("assets/strategy.css")
    assert ".back {" not in css, "овала «назад» на странице больше нет"
    home = re.search(r"\.nav-home \{(.*?)\}", css, re.S)
    assert home, "нет стиля иконки дома"
    for lang, html in _pages():
        header = html[html.index("<header>"):html.index("</header>")]
        assert header.count('class="nav-home" href="/"') == 1, lang + ": одна иконка дома в шапке"
        assert header.index('class="nav-home"') < header.index('class="nav-tab'), \
            lang + ": иконка дома стоит ПЕРЕД пунктами меню"
        assert 'class="back"' not in html, lang + ": кнопок «назад» на экранах больше нет"
        assert 'class="prod-name"' not in html, lang + ": у лого не пишем название продукта"
    assert "location.href = '/'" not in _read("assets/strategy.js"), \
        "иконка дома — обычная ссылка, скрипт тут не нужен"


def test_header_matches_the_main_site():
    """Кнопки сверху — того же размера и на тех же местах, что на главной."""
    css = _read("assets/strategy.css")
    for rule in ("width: clamp(2.85rem, 12vw, 3.6rem)",     # лого (FR-SITE89: = десктопному)
                 "height: 2.85rem",                          # пилюля меню и кнопка
                 "font-size: clamp(12.5px, 1.05vw, 14px); font-weight: 500",        # пункты меню
                 "padding: 0 1.4rem; font-size: 11.5px"):    # кнопка действия
        assert rule in css, "в шапке лендинга нет правила «%s» с главной" % rule
    # палочки между пунктами — как на главной и в биографии
    assert '.nav-divider { display: inline; color: rgba(255,255,255,0.22); font-size: 12px;' in css, \
        "нет разделителей меню с главной"
    for lang, html in _pages():
        assert html.count('<span class="nav-divider" aria-hidden="true">|</span>') == 5, \
            lang + ": палочка стоит между каждой парой из шести пунктов"
    assert "location.href = '/'" not in _read("assets/strategy.js"), \
        "«назад» — обычная ссылка на главную, скрипт тут не нужен"


def test_page_scales_like_the_main_site():
    """Масштабирование body zoom — как на главной, чтобы вид совпадал.
    FR-SITE89: коэффициент непрерывный (ширина/1480, 1…1.5) — без корзин
    1.15/1.3/1.5, на которых при растягивании окна прыгал весь макет; пороги
    плотности по высоте пересчитаны под него точно (соотношение сторон)."""
    css = _read("assets/strategy.css")
    assert "@media (min-width:1480px) { body { zoom: var(--zb, 1); } }" in css
    for k in ("1.15", "1.3", "1.5"):
        assert "zoom: %s;" % k not in css, "корзина зума " + k
    for w in ("1600px", "1900px", "2300px"):
        assert not re.search(r"min-width: ?%s" % w, css), "осталась ступень масштаба " + w
    for x in (700, 760, 880):
        assert ("(min-width:1480px) and (max-width:2219.98px) and (min-aspect-ratio:1480/%d)" % x) in css, x
    for lang, html in _pages():
        head = html.split("</head>")[0]
        assert "root.style.setProperty('--zb', w >= 1480 ? Math.min(w / 1480, 1.5).toFixed(4) : '1');" in head, lang


# ── первый экран ──────────────────────────────────────────────────────────

def test_hero_headline_is_two_lines():
    """Правка владельца: «Where should you start with AI?» — в две строки и на
    вебе, и на телефоне. Прежние .lm (четыре строки на телефоне) убраны."""
    css = _read("assets/strategy.css")
    assert ".lm" not in css, "механика половинок строки больше не нужна"
    for lang, html in _pages():
        h1 = html[html.index("<h1"):html.index("</h1>")]
        assert h1.count('<span class="l">') == 2, lang + ": ровно две строки заголовка"
        assert 'class="lm"' not in h1, lang + ": половинок строки нет"
    assert 'Where should <span class="hl-o">you</span>' in _en(), "you оранжевым"
    assert 'start with <span class="hl-p">AI</span>?' in _en(), "AI фиолетовым"
    assert 'внедрять <span class="hl-p">ИИ</span>?' in _ru()


def test_hero_has_a_button_and_a_grey_link_under_it():
    """Правка владельца: «чтобы не было две кнопки на одной линии — Start for
    free, а ниже How it works серым без овала, как на главной». Серая ссылка
    под кнопкой героя — это приём главной (FR-SITE7, .about-link)."""
    css = _read("assets/strategy.css")
    hero = re.search(r"\.hero-cta \{([^}]*)\}", css).group(1)
    assert "flex-direction: column" in hero, "кнопка и ссылка стоят друг под другом"
    how = re.search(r"\.hero-how \{([^}]*)\}", css, re.S).group(1)
    assert "border: 0" in how and "background: none" in how, "у ссылки нет овала и заливки"
    assert "color: rgba(255,255,255,0.5)" in how, "серая, как «About me» на главной"
    assert "letter-spacing: 0.12em" in how and "text-transform: uppercase" in how, \
        "трекинг и капитель — как у серых ссылок главной"
    for lang, html in _pages():
        hero = html[html.index('id="top"'):html.index("</section>", html.index('id="top"'))]
        assert hero.count('class="btn btn-') == 1, lang + ": на первом экране одна кнопка"
        assert 'class="hero-how" data-go="process"' in hero, lang + ": под ней серая ссылка"
    assert ">How it works<" in _en(), "надпись без «See»"
    assert ">Как это работает<" in _ru()


def test_buttons_do_not_move_on_hover():
    """Правка владельца: кнопка не должна ездить под курсором."""
    css, js = _read("assets/strategy.css"), _read("assets/strategy.js")
    assert "magnetic" not in css and "magnetic" not in js, "магнитных кнопок быть не должно"
    for m in re.finditer(r"\.btn[^{]*:hover \{([^}]*)\}", css):
        assert "translate" not in m.group(1), "кнопка не смещается при наведении: " + m.group(1)


# ── экран «Problem» и цифры рынка ─────────────────────────────────────────

def test_questions_screen_is_gone():
    """Владелец убрал экран «The problem is no longer access to AI» целиком."""
    for lang, html in _pages():
        assert 'class="q-item"' not in html, lang + ": экран с вопросами должен быть удалён"
        for mark in ("The problem is no longer", "Проблема больше не в доступе",
                     "That is exactly what AI Strategy", "Именно на эти вопросы"):
            assert mark not in html, "%s: остался текст «%s»" % (lang, mark)
    assert ".q-item" not in _read("assets/strategy.css"), "правила удалённого экрана убраны"


def test_process_intro_screen_is_gone():
    """«От „нам нужен ИИ“…» убран — сразу к зрелости."""
    for lang, html in _pages():
        for mark in ("here’s what to build", "вот что мы строим"):
            assert mark not in html, "%s: вводный экран шагов должен быть удалён" % lang
        first_step = html.index('data-step="1"')
        assert html.index('id="usecases"') < first_step, lang + ": шаги идут после кейсов"


def test_market_numbers_are_four_squares_without_hover_jump():
    css = _read("assets/strategy.css")
    for m in re.finditer(r"\.num-card:hover \{([^}]*)\}", css):
        assert "translate" not in m.group(1), "квадраты не прыгают при наведении"
    for lang, html in _pages():
        assert html.count('class="num-card"') == 4, lang + ": четыре квадрата рынка"
        assert html.count('class="num-val"') == 4, lang + ": четыре цифры"
        for v in ("76", "14", "81", "73"):
            assert ">%s" % v in html, "%s: нет цифры %s" % (lang, v)
        assert 'class="nums-foot"' in html, lang + ": оранжевая строка про конкурентов"
    assert "Don’t let your competitors get ahead with AI" in _en()
    assert "Anthropic" not in _en(), "сноску про Anthropic владелец просил убрать"


# ── Use Cases ─────────────────────────────────────────────────────────────

def test_use_cases_fit_one_screen_with_one_metric_each():
    for lang, html in _pages():
        assert html.count('class="biz"') == 8, lang + ": восемь карточек"
        assert html.count('class="biz-metric"') == 8, lang + ": по одной метрике на карточку"
        assert html.count('class="biz-ic"') == 8, lang + ": иконка слева от названия"
        assert html.count('class="biz-go"') == 8, lang + ": «Explore» справа"
        assert 'class="biz-all"' in html, lang + ": простая ссылка на все типы бизнеса"
    css = _read("assets/strategy.css")
    assert re.search(r"\.biz-grid \{[^}]*minmax\(0, ?1fr\)", css), "карточки не вылезают за экран"
    assert "View all business types" in _en() and "Все типы бизнеса" in _ru(), \
        "ссылка под списком названа коротко (правка владельца)"


# ── Solution: восемь артефактов с новыми названиями ───────────────────────

DELIVERABLES_EN = ["AI Maturity Index", "Process Map", "Cognitive Map", "AI Opportunities",
                   "Human + AI", "AI-First Model", "AI Agents", "Roadmap"]


def test_solution_cards_use_the_agreed_names():
    en = _en()
    assert en.count('class="out"') == 8, "восемь артефактов"
    for name in DELIVERABLES_EN:
        assert ">%s<" % name in en, "нет карточки «%s»" % name
    for lang, html in _pages():
        assert html.count('class="out"') == 8, lang + ": восемь артефактов"


# ── How it works: шесть шагов и перелёт оранжевых блоков ──────────────────

def test_six_steps_each_on_its_own_screen():
    for lang, html in _pages():
        assert html.count('class="screen step-screen"') == 6, lang + ": шесть шагов"
        assert html.count('<div class="stage-card"') == 6, lang + ": шесть сцен продукта"
        for n in range(1, 7):
            assert 'data-step="%d"' % n in html, "%s: нет шага %d" % (lang, n)
        assert 'data-step="7"' not in html, lang + ": шагов должно быть шесть, не больше"


def test_orange_blocks_fly_from_process_to_opportunities_to_ai_first():
    """Правка владельца: оранжевые блоки перелетают AS-IS → AI Opportunity → AI-First."""
    for lang, html in _pages():
        keys = re.findall(r'data-flip="([a-zа-яё0-9-]+)"', html)
        trio = [k for k in set(keys) if keys.count(k) == 3]
        assert len(trio) == 3, \
            "%s: три блока должны проходить все три сцены, нашлось %s" % (lang, sorted(trio))
        for cls in ("pnode human", "opnode human", "fnode human"):
            assert re.search(r'class="%s" data-seq data-flip="[a-zа-яё0-9-]+"' % cls, html), \
                "%s: нет связанного блока на сцене «%s»" % (lang, cls)
        # то, что забрал ИИ, пары не находит и просто гаснет
        solo = [k for k in set(keys) if keys.count(k) == 1]
        assert solo, lang + ": операции, ушедшие к ИИ, не должны иметь пары"
    js = _read("assets/strategy.js")
    assert "captureFlip" in js and "playFlip" in js, "перелёт блоков должен быть реализован"
    assert "offsetIn" in js, "позиции считаются через offset, чтобы transform не мешал"
    css = _read("assets/strategy.css")
    assert ".deck.morph .screen.active .stage-card" in css, \
        "во время перелёта карточка не въезжает заново"
    assert ".deck.leaving.morph-out .screen.active { transform: none; }" in css, \
        "уходящий экран при перелёте только гаснет"


def test_people_are_orange_and_agents_are_purple():
    css = _read("assets/strategy.css")
    ORANGE, PURPLE = "249,115,22", "136,84,243"
    assert re.search(r"\.pnode\.human \{[^}]*" + ORANGE, css), "люди в процессах — оранжевые"
    assert re.search(r"\.fnode\.human \{[^}]*" + ORANGE, css), "люди в AI-First — оранжевые"
    assert re.search(r"\.fnode\.ai \{[^}]*" + PURPLE, css), "агенты — фиолетовые"


def test_maturity_score_stands_right_above_the_bars():
    """Правка владельца: «оценку выровни с графиками чтобы над ними ровно была».

    Значит оценка живёт в одной колонке с графиками, а не по центру всей
    панели. Колонку держит сетка .maturity (области), а не лишняя обёртка:
    на телефоне та же сетка ставит оценку СЛЕВА от паутины."""
    css = _read("assets/strategy.css")
    assert re.search(r"\.score \{[^}]*justify-content: flex-start", css), \
        "оценка выключена по левому краю колонки графиков"
    assert ".dimcol" not in css, "обёртки-колонки больше нет: раскладку держит сетка"
    for lang, html in _pages():
        card = html[html.index('data-step="1"'):html.index('data-step="2"')]
        assert card.index('class="score"') < card.index('class="dims"'), \
            lang + ": оценка стоит НАД графиками"
        assert card.index('class="radar"') < card.index('class="score"'), \
            lang + ": паутина слева, оценка и графики справа"
    en = _en()
    for dim in ("Strategy", "People", "Infrastructure", "Data", "Models", "Implementation", "R&D"):
        assert ">%s<" % dim in en, "нет оси зрелости «%s»" % dim


def test_agent_passport_fields_sit_around_the_agent():
    """Иконка агента — в центре, поля вокруг. Радиус кольца ОДИН на обе оси,
    в вёрстку уходят только косинус и синус."""
    css = _read("assets/strategy.css")
    # FR-SITE83: кольцо повёрнуто на одно место (--mx/--my), --cx/--cy —
    # запасное положение
    assert "var(--mx, var(--cx, 0)) * var(--r)" in css and "var(--my, var(--cy, 0)) * var(--r)" in css, \
        "положение поля считается из --cx/--cy и одного радиуса"
    for lang, html in _pages():
        spokes = re.findall(r'<span class="spoke" data-seq style="--cx:(-?[\d.]+); --cy:(-?[\d.]+);', html)
        assert len(spokes) == 8, lang + ": восемь полей паспорта агента"
        assert len(set(spokes)) == 8, lang + ": поля не должны слипаться в центре"
        assert 'class="hub-core"' in html, lang + ": агент в центре"


def test_agent_passport_fields_are_opaque_and_have_icons():
    """Правка владельца: «сделай чтобы не прозрачные были эти теги тёмные и
    иконки у каждого тега»."""
    css = _read("assets/strategy.css")
    assert re.search(r"\.spoke \{[^}]*background: #060609", css, re.S), \
        "плашка поля закрашена чёрным, а не полупрозрачная"
    assert re.search(r"\.spoke \{[^}]*z-index: 2", css, re.S), \
        "плашка выше орбиты: ::after у .hub — последний ребёнок и рисовался поверх текста"
    assert ".spoke i { font-size: 0.95em; color: var(--p-l); }" in css, "иконка поля фиолетовая"
    assert ".spoke:nth-of-type(even) i { color: var(--o-l); }" in css, "через одно — оранжевая"
    for lang, html in _pages():
        hub = html[html.index('class="hub"'):html.index('class="hub"') + 3000]
        icons = re.findall(r'<span class="spoke"[^>]*><i class="fa-solid (fa-[a-z-]+)"></i>', hub)
        assert len(icons) == 8, lang + ": иконка у каждого из восьми полей"
        assert len(set(icons)) == 8, lang + ": иконки полей не повторяются"


def test_company_model_and_team_blocks_are_gone():
    """Владелец просил убрать блоки модели компании и команды."""
    for lang, html in _pages():
        assert 'id="model"' not in html, lang + ": блок модели компании удалён"
        assert 'id="team"' not in html, lang + ": блок команды удалён"


# ── Learning ──────────────────────────────────────────────────────────────

def test_learning_has_an_endless_roles_ticker():
    """Правка владельца: «почему не листается как было — там в одну линию
    нужно». Роли идут одной бесконечной лентой, а растушёвка по краям шире
    прежней: при маске 12%/88% плашка обрывалась резко."""
    css = _read("assets/strategy.css")
    assert "@keyframes tick" in css and "translateX(-50%)" in css, "лента ролей крутится без конца"
    assert "linear-gradient(90deg, transparent 0, #000 18%, #000 82%, transparent 100%)" in css, \
        "края ленты растворяются, а не обрезаются"
    for lang, html in _pages():
        assert html.count('class="role"') == 24, lang + ": 12 ролей, продублированных для бесшовной ленты"
        roles = html[html.index('class="ticker"'):]
        assert roles.count("fa-solid") >= 24, lang + ": у каждой роли своя иконка"


# ── Pricing ───────────────────────────────────────────────────────────────

def test_pricing_is_one_block_with_strikethrough_comparison():
    """FR-SITE102 (ред. FR-SITE162): на экране тарифов один блок цен — четыре позиции v4 — и прежнее зачёркнутое сравнение с
    консалтингом; ни сетки по размеру компании, ни ползунка, ни периода, ни прежних пакетов по операциям."""
    for lang, html in _pages():
        sec = _pricing_sec(html)
        assert '<article class="plan' not in html and sec.count('class="calc"') == 1, lang + ": один блок цен"
        assert sec.count('class="cmp old"') >= 1, lang + ": сравнение зачёркнуто"
        for gone in ("$59", "$199", "$499", "operations", "операций", "One-time purchase", "Разовая покупка", 'id="calc-n"', "data-period",
                     "calc-bands", "−17%", "On request", "По запросу", "per employee", "на сотрудника", "1–10", "250+", "$857", "$1,257",
                     "$1 257", 'type="range"', "Month", "Месяц"):
            assert gone not in sec, lang + ": " + gone
        assert "What is an operation?" not in html and "Что такое операция?" not in html, \
            lang + ": пояснение про операции владелец просил убрать"
    css = _read("assets/strategy.css")
    assert "text-decoration: line-through" in css, "старая цена зачёркнута"
    assert ".calc { width: 100%; max-width: 34rem; margin: 1rem auto 0.9rem;" in css, "блок цен не вылезает за экран"
    for gone in (".calc-rng", ".calc-bands", ".seg button", ".calc-card", ".pk-was", ".pk-emp", ".calc-per"):
        assert gone not in css, gone


def _pricing_sec(html):
    a = html.index('id="pricing"')
    return html[a:html.index("</section>", a)]


def _calc_data(raw):
    import html as H
    import json
    m = re.search(r'<div class="calc" id="calc" data-calc="([^"]+)">', raw)
    assert m, "нет блока цен"
    return json.loads(H.unescape(m.group(1)))


def _builder():
    import sys
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import build_strategy as B
    return B


def _program():
    import sys
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import build_partners as BP
    return BP, BP.load_program()


def _norm(s):
    """Текст для сравнения: неразрывные пробелы и дефисы (FR-SITE42) — обычные, пробелы схлопнуты."""
    return " ".join(s.replace(u" ", " ").replace(u"‑", "-").split())


def _strip(s):
    import html as H
    return _norm(H.unescape(re.sub(r"<[^>]+>", "", s)))


def _inner(src, attr):
    """Содержимое элемента, у которого есть attr (первого), — с вложенными элементами того же тега."""
    i = src.index(attr)
    k = src.rindex("<", 0, i)
    tag = re.match(r"<(\w+)", src[k:]).group(1)
    j = src.index(">", i) + 1
    pat, depth, pos = re.compile(r"<(/?)%s\b[^>]*>" % tag), 1, j
    while True:
        m = pat.search(src, pos)
        depth += -1 if m.group(1) else 1
        if not depth:
            return src[j:m.start()]
        pos = m.end()


def _home_words(lang):
    """Слова главной (index.html) по ключу словаря: по-русски — из разметки, по-английски — из словаря EN."""
    home = _raw("index.html")
    if lang == "ru":
        return lambda k: _strip(_inner(home, 'data-i18n="%s"' % k))
    a = home.index("  var EN = {")
    en = home[a:home.index("\n  };", a)]
    return lambda k: _strip(re.search(r"'%s': '((?:[^'\\]|\\.)*)'" % re.escape(k), en).group(1).replace("\\'", "'"))


def test_landing_positions_follow_the_program_and_the_home_page():
    """FR-SITE162 (координатор 29.11: «цифры совпадали с главной, структура и кнопки — как на главной»): четыре позиции — ИИ-интервью,
    экспертная проверка, Нейроний, стартовый пакет с Lead (выделен, «Рекомендуем»); суммы — из partners/program.json на языке страницы;
    названия, «за что», строки под ценой, надписи кнопок, условия под ними, таблица уровней и «по смете» — те же слова, что на главной."""
    import sys
    BP, prog = _program()
    B = _builder()
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import strategy_copy as SC
    paths = {"interview": "interview.price", "review": "review.from", "neuronium": "team.tiers.e10.price", "starter": "starter.price"}
    # FR-SITE167 (владелец 29.11, ред. 2–5): ИИ-стратегия с Andre AI, консультант внедряет, Нейроний Workforce — слова главной
    home_keys = {"interview": ("p5.s", "s8.once", "s8.add.i", "s8.go.interview", "s8.first"),
                 "review": ("p5.r", "s8.per.p", "s8.add.r", "s8.go.review", "s8.paid"),
                 "neuronium": ("p5.n", "s8.per.m", None, "s8.go.neuronium", "s8.month1"),
                 "starter": ("p4.s", "s8.once", "s8.add.s", "s8.go.starter", "s8.extra")}
    assert B.POSITIONS == ("interview", "review", "neuronium", "starter") and B.PRICE_PATH == paths
    home_raw = _raw("index.html")
    home_cards = home_raw[home_raw.index('id="pkgs"'):]
    for lang, raw in (("en", _raw("ai-strategy/index.html")), ("ru", _raw("ai-strategy/ru/index.html"))):
        sec, home = _pricing_sec(raw), _home_words(lang)
        rows = re.findall(r'<article class="pk( hot)?" data-pkg="(\w+)">(.*?)</article>', sec, re.S)
        assert [(h, k) for h, k, _ in rows] == [("", "interview"), ("", "review"), ("", "neuronium")], lang   # стартовый — строкой в проверке
        st = re.search(r'<div class="pk-st"><p class="pk-st-h"><em class="pk-badge">(.*?)</em> <b>(.*?)</b></p><a class="btn btn-primary btn-sm pk-go" '
                       r'href="[^"]+" data-pick="starter" rel="noopener"><span>(.*?)</span>', sec)
        assert st and (_strip(st.group(1)), _strip(st.group(2)), _strip(st.group(3))) == (home("rec"), home("p4.s"), home("s8.go.starter")), lang
        assert _strip(re.search(r'<p class="wf-top">(.*?)</p>', sec).group(1)) == home("s8.topup"), lang
        for _h, key, body in rows:
            text = lambda cls: _strip(re.search(r'class="%s"[^>]*>(.*?)</(?:p|span|b)>' % cls, body, re.S).group(1))  # noqa: E731
            money = BP.money(BP.resolve(prog, paths[key]), lang)
            tv = ' data-tv="price"' if key == "neuronium" else ""
            assert '<b class="pk-num" data-pv="%s"%s>%s</b>' % (paths[key], tv, money) in body, (lang, key)
            if lang == "ru":   # разметка главной — русская; английские суммы ставит её скрипт из той же программы
                assert _strip(_inner(home_cards, 'data-pv="%s"' % paths[key])) == _norm(money), (key, money)
            name_k, per_k, add_k, go_k, foot_k = home_keys[key]
            assert text("pk-name").startswith(home(name_k)), (lang, key, text("pk-name"))
            assert text("pk-per") == home(per_k), (lang, key)
            # координатор 29.11 (экран без прокрутки, минимализм): у позиции одна строка под ценой — у проверки условие оплаты и
            # «Цены по уровням», у интервью и Нейрония — что входит
            assert body.count('class="pk-free"') + body.count('class="pk-next"') == 1, (lang, key)
            if key == "review":
                free = _strip(re.sub(r"<button\b.*?</button>", "", re.search(r'<p class="pk-free">(.*?)</p>', body, re.S).group(1), flags=re.S))
                assert free == home(foot_k), (lang, key, free)
            elif add_k:
                assert text("pk-ren") == home(add_k), (lang, key)
            else:   # Нейроний Workforce: «≈ $9,90 за рабочую силу» и «работа моделей включена» — одной строкой
                ren = _strip(re.search(r'<p class="pk-next"><span class="pk-ren">(.*?)</span></p>', body, re.S).group(1))
                assert ren == home("s8.pu") + " · " + home("s8.inc")[0].lower() + home("s8.inc")[1:], (lang, ren)
            go = _strip(re.search(r'class="btn [^"]*pk-go"[^>]*><span>(.*?)</span> <i ', body).group(1))
            assert go == home(go_k) and _norm(money) in go, (lang, key, go)
        assert ('<em class="pk-badge">%s</em>' % home("rec")) in sec, lang
        assert _strip(re.search(r'<p class="calc-gift"><i [^>]*></i> (.*?)</p>', sec).group(1)) == home("s8.gift"), lang
        quote = re.search(r'<p class="calc-quote"><span>(.*?)</span> <a class="calc-quote-go"[^>]*>(.*?)<i ', sec)
        assert _strip(quote.group(1)) == home("s8.quote") and _strip(quote.group(2)) == home("s8.quote.go"), lang
        assert _strip(re.search(r'<button type="button" class="pk-lv"[^>]*>(.*?)<i ', sec).group(1)) == home("s8.lv"), lang
        assert _strip(re.search(r'<p class="pk-lv-h" id="pk-lv-h">(.*?)</p>', sec).group(1)) == home("s8.lv.h"), lang
        assert [_strip(c) for c in re.findall(r'<th scope="col">(.*?)</th>', sec)] == [home("s8.lv.c%d" % i) for i in (1, 2, 3)], lang
        assert _strip(re.search(r'<p class="pk-lv-note">(.*?)</p>', sec).group(1)) == home("s8.lv.note"), lang
        # FR-SITE166 (ред. 4): «Сколько рабочих сил вам нужно?», чипы ступеней program.json (по умолчанию 10), «больше N», подсказка
        assert _strip(re.search(r'<p class="wf-q" id="wf-q">(.*?)</p>', sec).group(1)) == home("s8.wf.q"), lang
        assert _strip(re.search(r'<p class="wf-hint">(.*?)</p>', sec).group(1)) == home("s8.wf.hint"), lang
        # координатор 29.11: подсказка и докупка — в значке «i» у вопроса (наведение, фокус, нажатие)
        tip = re.search(r'<button type="button" class="wf-i" aria-expanded="false" aria-controls="wf-tip" aria-label="[^"]+">i</button>'
                        r'<div class="wf-tip" id="wf-tip" role="tooltip">(.*?)</div>', sec, re.S)
        assert tip and 'class="wf-hint"' in tip.group(1) and 'class="wf-top"' in tip.group(1), lang
        assert '<div class="calc-top"><p class="calc-gift">' in sec, lang   # «Что вам нужно?» и подарок — одной строкой на компьютере
        assert re.findall(r'data-emp="(\d+)" aria-pressed="(true|false)"', sec) == \
            [(str(x["employees"]), "true" if x["employees"] == prog["team"]["default_employees"] else "false") for x in prog["team"]["tiers"]]
        assert _strip(re.search(r'data-more rel="noopener">(.*?)</a>', sec).group(1)) == home("s8.wf.more"), lang

    def strings(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                yield from strings(v)
        elif isinstance(o, str):
            yield o
    for words in (SC.EN["pr_v4"], SC.RU["pr_v4"]):
        for t in strings(words):
            assert not re.search(r"[€$]\s?\d", t), "суммы в текстах лендинга — только из program.json ({price}): " + t
    for gone in ("pr_calc", "plans"):
        assert gone not in SC.EN and gone not in SC.RU, gone


def test_landing_buttons_lead_into_the_product():
    """FR-SITE155, FR-SITE162: кнопки позиций лендинга — тот же вход в продукт, что на главной (?pkg=<пакет продукта>&lang=<язык>, без
    размера и периода); карта позиция → пакет — одна у сборщика, у главной и в data-calc; промокод партнёра — как прежде (FR-SITE141)."""
    B = _builder()
    home = _read("index.html")
    assert B.PKG_V3 == {"interview": "strategy", "review": "transformation", "neuronium": "platform", "starter": "transformation"}
    assert "var PKG = { interview: 'strategy', review: 'transformation', neuronium: 'platform', starter: 'transformation' };" in home
    assert B.entry_href("review", "ru") == "https://strategy.andre.technology/?pkg=transformation&employees=10&lang=ru"
    assert B.entry_href("review", "en", True, 300) == "https://strategy.andre.technology/?pkg=review&employees=300&lang=en"
    for lang, raw in (("en", _raw("ai-strategy/index.html")), ("ru", _raw("ai-strategy/ru/index.html"))):
        hrefs = re.findall(r'class="btn btn-[a-z]+ btn-sm pk-go" href="([^"]+)" data-pick="(\w+)"', raw)
        order = ("interview", "review", "starter", "neuronium")     # стартовый пакет — строкой внутри «Консультант внедряет»
        assert hrefs == [(B.entry_href(k, lang).replace("&", "&amp;"), k) for k in order], (lang, hrefs)
        data = _calc_data(raw)
        prog = B.BP.load_program()
        team = {"tiers": [{"employees": x["employees"], "price": x["price"]["usd"], "pu": x["per_unit"]["usd"]} for x in prog["team"]["tiers"]],
                "def": prog["team"]["default_employees"], "topup": prog["team"]["topup"]["price"]["usd"],
                "steps": [x["employees"] for x in prog["team"]["steps"]]}
        assert data == {"entry": B.PRODUCT_ENTRY, "api": B.PRODUCT_API, "pkg3": B.PKG_V3, "pkg4": B.PKG_V4, "team": team,
                        "mail": "admin@andre.technology"}, data
        assert 'target="_blank"' not in _pricing_sec(raw), "та же вкладка"
    js = _read("assets/strategy.js")
    assert ("function calcEntry(key) { return CD.entry + '?pkg=' + (calcV4 ? CD.pkg4 : CD.pkg3)[key] + '&employees=' + calcCur().employees + "
            "'&lang=' + lang + calcRef; }") in js
    assert "$$('.pk-go', calc).forEach(function (a) { a.setAttribute('href', calcEntry(a.getAttribute('data-pick'))); });" in js
    assert "var lang = document.documentElement.lang === 'ru' ? 'ru' : 'en';" in js


def test_landing_levels_table_and_quote():
    """FR-SITE154/162, NFR-SITE117: «Цены по уровням» у проверки раскрывает таблицу восьми уровней поверх строк (aria-expanded,
    role=region с заголовком, суммы из program.json); «Свернуть» и Esc сворачивают; «Запросить смету» — письмо с темой заявки «по смете»."""
    BP, prog = _program()
    B = _builder()
    for lang, raw in (("en", _raw("ai-strategy/index.html")), ("ru", _raw("ai-strategy/ru/index.html"))):
        sec = _pricing_sec(raw)
        assert '<button type="button" class="pk-lv" aria-expanded="false" aria-controls="pk-levels">' in sec
        assert '<div class="pk-levels" id="pk-levels" role="region" aria-labelledby="pk-lv-h" hidden>' in sec
        for lv in prog["levels"]:
            row = ('<tr><th scope="row">%s</th><td data-pv="levels.%s.client">%s</td><td data-pv="levels.%s.client10" data-c>%s</td></tr>'
                   % (lv["name"], lv["id"], BP.money(lv["client"], lang), lv["id"], BP.money(lv["client10"], lang, True)))
            assert row in sec, (lang, lv["id"])
        assert sec.count('<th scope="row">') == len(prog["levels"]) == 8
        assert 'class="calc-quote-go" href="%s"' % B.quote_href().replace("&", "&amp;") in sec
        assert B.quote_href() == "mailto:admin@andre.technology?subject=Pricing%3A%20quote%20(bootcamp%2C%20custom%20work)"
    js = _read("assets/strategy.js")
    for line in ("lvBtn.setAttribute('aria-expanded', open ? 'true' : 'false');",
                 "$$(':scope > :not(.pk-levels)', lvPanel.parentNode).forEach(function (el) { if (open) el.setAttribute('inert', ''); else el.removeAttribute('inert'); });",
                 "if (e.key === 'Escape' || e.key === 'Esc') { e.preventDefault(); e.stopPropagation(); levels(false, true); } else keepKey(e);",
                 "function keepKey(e) { if (e.key === ' ' || e.key === 'Enter') e.stopPropagation(); }"):
        assert line in js, line
    css = _read("assets/strategy.css")
    assert ".pk-levels { position: absolute; inset: 0;" in css, "таблица — поверх строк, строки не растут"
    assert ".pks.lv-on > :not(.pk-levels) { opacity: 0; }" in css, "под таблицей строки не видны (opacity, не visibility: фокус возвращается)"


def test_landing_reads_the_product_catalog():
    """FR-SITE163, NFR-SITE121: лендинг спрашивает каталог цен продукта (GET /api/pricing/catalog, без кук, не дольше 4 с); каталог v4
    (`v: 4` или `version: 4`) — кнопки шлют пакеты v4 interview / review / platform / starter; иначе — прежние. Адрес продукта — из
    data-calc, подменить его может только window.AIT_API."""
    B = _builder()
    js = _read("assets/strategy.js")
    assert B.PKG_V4 == {"interview": "interview", "review": "review", "neuronium": "platform", "starter": "starter"}
    assert "var PKG4 = { interview: 'interview', review: 'review', neuronium: 'platform', starter: 'starter' }, V4 = false;" in _read("index.html")
    for line in ("var calcApi = (typeof window.AIT_API === 'string' && /^https?:\\/\\/[^\\s\"'<>]+$/.test(window.AIT_API) ? window.AIT_API : (CD && CD.api) || '').replace(/\\/+$/, '');",
                 "var opt = { method: 'GET', mode: 'cors', credentials: 'omit', headers: { 'Accept': 'application/json' } };",
                 "fetch(calcApi + '/api/pricing/catalog', opt)",
                 "clearTimeout(t); if (!j || !(Number(j.v) === 4 || Number(j.version) === 4)) return;",
                 "if (tm) { calcTeam = tm; if (!calcPicked || !calcTier(calcEmp)) calcEmp = calcTeam.def; calcChips(); }",
                 "t = setTimeout(function () { if (ctl) ctl.abort(); }, 4000);"):
        assert line in js, line
    assert "location.search" not in js[js.index("var calcApi"):js.index("function calcCatalog")], "адрес продукта — не из адреса страницы"


def test_pricing_keys_and_phone_targets():
    """FR-SITE102 (ред. FR-SITE162), NFR-SITE103/116: длинные строки позиций ужимаются по ширине, когда экран показан (скрытый экран мерить
    нечем), высота строки прежняя; надпись кнопки — внутри её отступов (FR-SITE161); на телефоне кнопки позиций, «Цены по уровням»,
    «Свернуть» и «Запросить смету» — не ниже 44px; клавиши в полях ввода экраны не листают."""
    js, css = _read("assets/strategy.js"), _read("assets/strategy.css")
    assert "if (/^(INPUT|TEXTAREA|SELECT)$/.test((e.target && e.target.tagName) || '')) return;" in js
    assert "fitHeadings(screens[cur]);\n    fitCalcPrice();\n    fitScreen(screens[cur]);" in js
    assert "$$('.pk-price, .pk-next, .pk-name, .pk-free, .calc-gift', calc).forEach(fitLine);" in js and "$$('.pk-go', calc).forEach(fitGo);" in js
    assert "if (el.style.fontSize) el.style.minHeight = h + 'px';" in js
    assert ".pk-go > span, .pk-go > span * { transition: none !important; }" in css
    assert ".calc-quote-go { display: inline-flex; align-items: center; gap: 0.4rem; min-height: 44px;" in css
    assert "if (over <= 1) return;" in js, "ширины округлены до пикселя — перебор в 1 px не ужимаем"
    mob = _mobile_block()
    for rule in (".pk .pk-go { min-height: 44px;", ".pk-lv { min-height: 44px; }", ".pk-lv-x { width: 44px; height: 44px;"):
        assert rule in mob, rule
    # телефон: кнопка не шире 52 % строки, надпись — в две строки, название и цена слева не ужимаются в мелочь; бейдж — на рамке
    for rule in (".pk { position: relative; grid-template-columns: minmax(0, 1fr) minmax(0, 52%); }",
                 ".pk .pk-go { padding: 0.4rem 0.75rem; font-size: 10.5px; line-height: 1.2; white-space: normal; text-wrap: balance; }",
                 ".pk-badge { position: absolute; top: 0; right: 1.2rem; transform: translateY(-50%);"):
        assert rule in mob, rule


def test_partner_promo_passes_through_on_the_landing():
    """FR-SITE141: промокод и партнёр из адреса лендинга дописываются к адресу входа — та же
    выборка, что на главной (латиница, цифры, «_», «-», до 64 знаков)."""
    js, home = _read("assets/strategy.js"), _read("index.html")
    a, b = js.index("var calcRef = (function () {"), home.index("var REF = (function () {")
    body = lambda src, i: src[src.index("var out = '';", i):src.index("return out;", i)]  # noqa: E731
    assert " ".join(body(js, a).split()) == " ".join(body(home, b).split()), "выборка промокода — одна на двух страницах"


# ── финал и подвал ────────────────────────────────────────────────────────

def test_final_screen_carries_the_footer():
    for lang, html in _pages():
        final = html[html.index('id="start"'):]
        assert "<footer" in final, lang + ": подвал живёт на последнем экране"
        assert 'class="company"' not in final, \
            lang + ": отдельной строки с названием компании перед иконками быть не должно"
        assert "Andre AI Technologies LTD" in final, lang + ": название компании — в копирайте внизу"
        assert "2026" in final, lang + ": копирайт внизу"
        assert final.count("fa-") >= 3, lang + ": иконки соцсетей внизу"


def test_cta_targets_the_product():
    """Все кнопки — в продукт. FR-SITE140, FR-SITE162: кнопки четырёх позиций — во вход с выбранным
    пакетом и языком (без размера и периода); «Запросить смету» — ссылка-письмо, не кнопка (FR-SITE155)."""
    B = _builder()
    for lang, html in _pages():
        hrefs = re.findall(r'class="btn btn-[a-z]+[^"]*" href="([^"]+)"', html)
        assert hrefs, lang + ": на странице должны быть кнопки"
        pk = re.findall(r'class="btn btn-[a-z]+ btn-sm pk-go" href="([^"]+)"', html)
        assert pk == [B.entry_href(k, lang).replace("&", "&amp;") for k in ("interview", "review", "starter", "neuronium")], \
            lang + ": кнопки четырёх позиций — вход в продукт с выбором"
        for h in hrefs:
            if h in pk:
                continue
            # FR-SITE85: русская — с ?lang=ru, английская — без (язык по браузеру)
            want = "https://strategy.andre.technology/" + ("?lang=ru" if lang == "ru" else "")
            assert h == want, lang + ": кнопка ведёт мимо продукта: " + h


# ── общие правила спеки и владельца ───────────────────────────────────────

def test_reduced_motion_is_respected():
    css, js = _read("assets/strategy.css"), _read("assets/strategy.js")
    assert "@media (prefers-reduced-motion: reduce)" in css
    assert "prefers-reduced-motion: reduce" in js, "скрипт тоже должен уважать настройку"


def test_headings_have_no_trailing_dots():
    for lang, html in _pages():
        for tag in ("h1", "h2", "h3"):
            for m in re.finditer(r"<%s[^>]*>(.*?)</%s>" % (tag, tag), html, re.S):
                text = re.sub(r"<[^>]+>", "", m.group(1)).strip()
                assert not text.endswith("."), "%s: точка в конце <%s>: %s" % (lang, tag, text[-40:])


def test_copy_makes_no_guarantees():
    for lang, html in _pages():
        assert "replace McKinsey" not in html and "заменяем McKinsey" not in html, lang


def test_agent_passport_is_purple_orange():
    """Правка владельца: «где агент давай фиолетово-оранжевый»."""
    css = _read("assets/strategy.css")
    core = re.search(r"\.hub-core \{(.*?)\}", css, re.S).group(1)
    assert "rgba(136,84,243" in core and "rgba(249,115,22" in core, \
        "карточка агента должна быть фиолетово-оранжевой"
    edge = re.search(r"\.hub-core::before \{(.*?)\}", css, re.S).group(1)
    assert "var(--p)" in edge and "var(--o)" in edge, "рамка агента — градиент из двух цветов"
    assert ".spoke:nth-of-type(even) { border-color: rgba(249,115,22" in css, \
        "поля вокруг агента чередуются фиолетовым и оранжевым"


def test_process_chain_has_no_dangling_connectors():
    """Цепочка идёт рядами по три со стрелкой переноса — без висящих чёрточек."""
    css = _read("assets/strategy.css")
    assert ".pnode.linked::after" not in css, "псевдо-соединители убраны"
    assert ".prow {" in css and ".pwrap {" in css, "цепочка рисуется рядами"
    for lang, html in _pages():
        # FR-SITE83: ряды по два — на вебе кегль цепочки вырос с 9–12.5px
        assert html.count('class="prow"') == 3, lang + ": три ряда процессов"
        assert html.count('class="pwrap"') == 2, lang + ": две стрелки переноса"
        # Правка владельца «первый экран не вмещается»: ряд из четырёх блоков
        # на 1280 и 1366 выходил за панель (замер: 548px против 500px), и
        # цепочка AI-First разложена тремя рядами — 3 + 2 + 2.
        assert html.count('class="frow"') == 4, lang + ": AI-First идёт рядами по два"
        assert html.count('class="fwrap"') == 3, lang + ": три стрелки переноса"


def test_dragged_circle_never_leaves_the_window():
    """Жалоба владельца «и где кружок?»: сохранённая точка с широкого окна на
    узком оказывалась за краем экрана. Любая точка прижимается к окну, на
    вебе inline-координаты сбрасываются — там у ролика своя колонка."""
    js = _read("assets/strategy.js")
    assert "function clearPos()" in js and "if (mqDesk.matches) { clearPos(); return; }" in js
    assert "window.addEventListener('resize', function () { applyPos(savedPos()); });" in js


def test_solution_heading_is_one_line_on_the_web():
    """Правка владельца: «model оранжевым и можно в одну строку?». В вебе обе
    строки заголовка встают в одну (кегль подбирает скрипт), на телефоне
    29 знаков — по-русски 34 — в строку не лезут, там остаётся авторский
    перенос по .l. Замер: одна строка на 1280…2560 в обоих языках."""
    import sys, os
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    from strategy_copy import EN, RU
    assert '<span class="l">operating <span class="hl-o">model</span></span>' in EN["d_head"], \
        "model оранжевый"
    assert '<span class="l">операционная <span class="hl-o">модель</span></span>' in RU["d_head"], \
        "по-русски «модель» оранжевая"
    css = _read("assets/strategy.css")
    assert "h2.d-head { white-space: nowrap; }" in css and "h2.d-head .l { display: inline; }" in css, \
        "в вебе строки заголовка становятся одной"
    assert 'h2.d-head .l + .l::before { content: " "; white-space: pre; }' in css, \
        "между строками нужен пробел — в разметке его нет"
    js = _read("assets/strategy.js")
    assert "$$('h2.one-line, h2.d-head', root)" in js, "кегль этого заголовка тоже подбирается"
    for lang, html in _pages():
        assert '<h2 class="d-head">' in html, lang


def test_agent_orbit_is_a_circle_at_every_size():
    """Правка владельца: «какого хуя на мобиле овал». У круга агента было ПЯТЬ
    разных геометрий — по ширине (620px), по высоте (799px) и внутри мобильного
    блока, — и в двух радиусы по осям были разные (33%/43% и 60%/43%), то есть
    кольцо становилось эллипсом. Осталась одна геометрия: радиус один на обе
    оси, размеры — в долях контейнера, поэтому она просто масштабируется."""
    css = _read("assets/strategy.css")
    assert "--rx" not in css and "--ry" not in css, "разных радиусов по осям больше нет"
    assert "width: calc(var(--r) * 2); height: calc(var(--r) * 2);" in css, \
        "орбита — окружность того же радиуса, что и кольцо полей"
    assert "--r: min(50cqw - var(--gut), 50cqh - 5.5cqmin);" in css, \
        "радиус: по ширине с запасом под плашку, по высоте — под её высоту, берём меньшее"
    assert "container-type: size;" in css, "размеры внутри круга считаются от самого круга"
    assert re.search(r"\.hub \{[^}]*container-type", css, re.S), "контейнер — сам .hub"
    assert "@media (max-height:799px)" not in css, "отдельной вёрстки под низкое окно больше нет"
    hub = css[css.index(".hub { position: relative;"):]
    hub = hub[:hub.index("@keyframes hubSpin")]
    assert "animation: none" not in hub, "орбита теперь круглая и крутится всегда"


def test_use_case_metrics_carry_a_direction_arrow():
    """Правка владельца: «стрелки поставь перед hiring speed, launch speed и
    всех других — вверх или вниз в зависимости от смысла»."""
    import sys, os
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    from strategy_copy import EN, RU
    for lang, t in (("en", EN), ("ru", RU)):
        for row in t["businesses"]:
            assert len(row) == 3 and row[2] in ("up", "down"), \
                "%s: у метрики «%s» нет направления" % (lang, row[0])
    assert dict((b[0], b[2]) for b in EN["businesses"])["Call Center"] == "down", \
        "стоимость звонка падает — стрелка вниз"
    assert dict((b[0], b[2]) for b in EN["businesses"])["Software Development"] == "up", \
        "скорость запуска растёт — стрелка вверх"
    css = _read("assets/strategy.css")
    assert ".biz-dir.up { color: var(--p-l); }" in css and ".biz-dir.down { color: var(--o-l); }" in css
    for lang, html in _pages():
        assert html.count('class="biz-dir up fa-solid fa-arrow-trend-up"') == 7, lang
        assert html.count('class="biz-dir down fa-solid fa-arrow-trend-down"') == 1, lang
        # стрелка стоит ПЕРЕД подписью
        m = re.search(r'<p class="biz-metric">(.*?)</p>', html, re.S).group(1)
        assert m.index("biz-dir") < m.index("<span>"), lang + ": стрелка перед текстом"


def test_price_comparison_has_no_dangling_dot():
    """Правка владельца «убери точку после 10к»: строка переносилась по
    ширине колонки, и разделитель повисал в конце первой строки."""
    css = _read("assets/strategy.css")
    assert ".compare .cmp.now { color: var(--w); font-weight: 700; flex-basis: 100%; }" in css, \
        "последний пункт всегда начинает новую строку"
    for lang, html in _pages():
        line = re.search(r'<p class="compare">(.*?)</p>', html, re.S).group(1)
        assert line.count("fa-circle") == 1, lang + ": разделитель только между ценами"
        assert line.index("fa-circle") < line.index('class="cmp now"'), \
            lang + ": после последней цены разделителя нет"


def test_one_line_headings_are_fitted_by_script():
    """clamp в vw не спасал: на 1280–1366px строка вылезала за колонку."""
    js = _read("assets/strategy.js")
    assert "function fitHeadings" in js, "нет подбора кегля"
    assert "fitHeadings(screens[cur])" in js, \
        "подбор обязан работать на показанном экране: у скрытого clientWidth = 0"
    assert "!root.querySelectorAll" in js, \
        "resize передаёт событие — его нельзя принимать за узел"


def test_nothing_scrolls_inside_a_screen():
    """Правка владельца: «никакие эти страницы внутри себя не листались — не
    листать! только по блокам листать». Горизонтальная лента карточек решения
    убрана, вместе с ней — растушёвка краёв и подсказка «листайте карточки»."""
    css, js = _read("assets/strategy.css"), _read("assets/strategy.js")
    for gone in (".rail", ".rail-wrap", ".rail-hint", "scroll-padding-inline", "scroll-snap-align"):
        assert gone not in css, "остатки ленты в стилях: " + gone
    for gone in ("paintFades", "rail"):
        assert gone not in js, "остатки ленты в скрипте: " + gone
    for lang, html in _pages():
        assert 'class="rail' not in html, lang + ": ленты в разметке нет"
        assert 'class="outs"' in html, lang + ": карточки решения стоят сеткой"


def test_explore_label_survives_on_mobile():
    """Владелец просил подпись «Explore →», а не голую стрелку."""
    css = _read("assets/strategy.css")
    assert ".biz-go span { display: none; }" not in css, \
        "на мобилке подпись «Explore» не прячем"


def test_final_screen_content_is_centred():
    """На финальном экране между кнопкой и подвалом зияла половина экрана."""
    css = _read("assets/strategy.css")
    wrap = re.search(r"\.final \.wrap \{(.*?)\}", css, re.S).group(1)
    assert "justify-content: center" in wrap, "призыв — по центру экрана"
    assert "flex: 1 1 auto" in wrap, "блок занимает высоту до подвала"
    assert ".final footer { margin-top: auto;" in css, "подвал прижат к низу"


def test_screens_never_clip_their_top_when_content_is_tall():
    """Обе страницы центрируют экран по вертикали (правка владельца «по
    середине всё»), но именно `safe center`: при обычном center содержимое
    выше экрана обрезается сверху и до него не доскроллить."""
    for name in ("assets/strategy.css", "assets/about.css"):
        css = _read(name)
        assert "justify-content: center; justify-content: safe center" in css, \
            name + ": экран центрируется, но именно safe — иначе верх длинного экрана обрезается"


def test_process_blocks_are_the_same_size_on_every_scene():
    """Правка владельца «элементы покрупнее» самонейтрализовалась: в правилах
    .node и .opnode было ПО ДВА объявления font-size, и меньшее побеждало."""
    css = _read("assets/strategy.css")
    for sel in (".node {", ".opnode {"):
        i = css.index(sel)
        body = css[i:css.index("}", i)]
        assert body.count("font-size:") <= 1, \
            "в правиле «%s» два объявления font-size — крупное перебивается мелким" % sel
    assert ".node, .pnode, .opnode, .fnode { font-size: 12px;" in css, \
        "один и тот же шаг обязан быть одного кегля на всех сценах"


def test_step_panel_geometry_is_fixed():
    """Шесть шагов обязаны стоять на одном месте: фиксируем и шапку, и рамку.

    Постоянную высоту шапки держит РЕЗЕРВ ПОДЗАГОЛОВОКА в две строки, а не
    height на всём блоке: с фиксированной высотой под худший случай под
    текстом шага зияла пустота почти в 90px до панели (правка владельца
    «текст поближе надо к карточке, и это во всех таких слайдах»)."""
    css = _read("assets/strategy.css")
    assert ".step-copy { height:" not in css, \
        "фиксированной высоты у шапки шага нет — от неё пустота под текстом"
    assert ".step-copy p { margin-bottom: 0; line-height: 1.6; min-height: 1.6em; }" in css, \
        "высоту шапки держит резерв подзаголовка в одну строку"
    assert re.search(r"\.stage-card \{[^}]*height: min\(", css, re.S), "высота панели фиксирована"
    assert ".stage-card > .ui { width: 100%; height: 100%;" in css, \
        "рамка тянется на всю панель, иначе она скакала со 152 до 414px"
    assert "grid-template-columns: minmax(0, 1fr); grid-template-rows" in css, \
        "неявная колонка грида равна max-content и растягивала шаг за экран"


def test_market_squares_are_equal_height_without_aspect_ratio():
    """aspect-ratio вместе с align-self:stretch считал ШИРИНУ от высоты и
    выбрасывал карточки из ячеек на 86px."""
    css = _read("assets/strategy.css")
    assert "aspect-ratio: 1 / 0.46" not in css, "пропорции у квадратов рынка быть не должно"
    assert ".num-card { align-self: stretch; }" in css, "карточки тянутся на высоту ряда"
    assert re.search(r"\.num-card \{[^}]*min-height:", css, re.S), "высота задана min-height"


def test_grids_never_widen_past_their_column():
    """У 1fr минимум равен min-content: блок в одну строку раздвигал сетку."""
    css = _read("assets/strategy.css")
    assert "repeat(4, 1fr)" not in css and "repeat(2, 1fr)" not in css, \
        "во всех сетках нужен minmax(0, 1fr)"


def test_mobile_hero_headline_is_bigger_than_section_headings():
    """Правка владельца «побольше надо»: на мобилке nowrap зажимал заголовок
    первого экрана до размера обычных заголовков разделов."""
    css = _read("assets/strategy.css")
    blocks = [b for b in re.findall(r"@media \(max-width:1023px\) \{(.*?)\n\}", css, re.S)
              if re.search(r"\bh1 \{", b)]
    assert blocks, "нет мобильного правила для заголовка первого экрана"
    assert any("8.4vw" in b for b in blocks), \
        "кегль заголовка на мобилке считается от ширины окна"
    assert "h1 .l { white-space: normal; }" in css, "на мобилке строки переносятся"
    assert "if (!mqDesk.matches)" in _read("assets/strategy.js"), \
        "подбор кегля не должен трогать мобильный заголовок"


def test_maturity_scene_has_radar_left_and_seven_bars_right():
    """Правка владельца: «слева паутина, справа графики горизонтальные»."""
    css = _read("assets/strategy.css")
    assert ".maturity { --mgap: 0.9rem; display: grid;" in css, "сцена зрелости — две половины"
    for lang, html in _pages():
        card = html[html.index('data-step="1"'):html.index('data-step="2"')]
        assert card.index('class="radar"') < card.index('class="dims"'), \
            lang + ": паутина слева, графики справа"
        assert card.count('class="dim"') == 7, lang + ": семь показателей"
        assert "/ 5 &middot; " not in card, lang + ": название индекса дублировать не нужно"
        assert 'class="ui-bar"' in card, lang + ": название индекса остаётся на панели"
    assert "<text" not in _en(), "подписей осей на самой паутине нет — они у графиков справа"


def test_scene_animations_start_after_the_screen_is_shown():
    """Переход НЕ стартует для элемента, который в этом же кадре был display:none:
    браузеру не от чего анимировать. Поэтому конечное состояние — на классе .lit."""
    js = _read("assets/strategy.js")
    assert "function sceneIn" in js and "classList.add('lit')" in js, "нет запуска анимаций сцены"
    assert "sceneIn(screens[cur])" in js, "анимации запускаются при показе экрана"
    css = _read("assets/strategy.css")
    for rule in (".screen.lit .dim-fill", ".screen.lit .radar .shape", ".screen.lit .stage-card .prow"):
        assert rule in css, "конечное состояние «%s» должно висеть на .lit" % rule
    assert ".screen.active .radar .shape" not in css, \
        "старое правило на .active зажигало паутину сразу"


def test_quote_is_typed_out():
    """Правка владельца: фраза про заявки с сайта должна ПЕЧАТАТЬСЯ."""
    for lang, html in _pages():
        assert 'class="typing" data-type="' in html, lang + ": цитата набирается скриптом"
        assert 'class="typed"' in html, lang + ": есть место под набираемый текст"
    js = _read("assets/strategy.js")
    assert "function typeIn" in js and "setInterval" in js, "нет печати"
    assert "if (reduce)" in js, "при отключённых анимациях текст ставится сразу"


def test_removed_labels_are_gone():
    """Владелец убрал чипы эффекта/сложности и легенду People / AI agents."""
    css = _read("assets/strategy.css")
    for lang, html in _pages():
        assert 'class="chips"' not in html, lang + ": чипы эффекта и сложности убраны"
        assert 'class="legend"' not in html, lang + ": легенда убрана"
    assert ">Explore<" not in _en() and ">Открыть<" not in _ru(), \
        "у карточек кейсов только стрелка, без подписи"


def test_everything_is_centred_including_buttons():
    css = _read("assets/strategy.css")
    assert re.search(r"\.hero-cta \{[^}]*align-items: center", css), \
        "кнопка и ссылка первого экрана по центру колонки"
    assert re.search(r"\.biz-all \{[^}]*margin: 0 auto", css), "ссылка на все типы бизнеса по центру"


def test_opportunities_use_the_same_rows_as_the_other_scenes():
    """Жалоба владельца «не вмещается документ анализ»: жёсткая сетка 4×2
    давала колонку в четверть ширины панели, и длинная подпись не влезала в
    неё даже на минимальном кегле. Теперь сцена собрана такими же рядами,
    как соседние, и блоки стоят своей естественной ширины."""
    css = _read("assets/strategy.css")
    assert ".opgrid" not in css, "жёсткой сетки возможностей больше нет"
    assert re.search(r"\.opnode \{ display: inline-flex", css), "блок занимает свою ширину"
    assert "width: fit-content; max-width: 100%" not in css, \
        "ограничения по ширине колонки быть не должно — оно и обрезало подпись"
    for lang, html in _pages():
        card = html[html.index('data-step="4"'):html.index('data-step="5"')]
        assert 'class="opgrid"' not in card, lang + ": сетки возможностей нет"
        assert card.count('class="opgroup"') == 2, lang + ": две группы — что забирает ИИ и что остаётся"
        assert card.count('class="prow oprow"') == 4, lang + ": ряды не длиннее трёх блоков (4+4 = 2+2 ряда)"
        assert card.count('class="opnode') == 8, lang + ": восемь операций"
        # правка владельца: ряд никогда не смешивает группы — сверху то, что
        # забирает ИИ, снизу то, что остаётся как было
        first, second = card.split('class="opgroup"')[1:3]
        assert first.count("opnode ai") == 4, lang + ": сверху четыре операции для ИИ"
        assert second.count("opnode ai") == 0, lang + ": снизу агентов нет"
        assert second.count("opnode human") == 3 and second.count("opnode sys") == 1, \
            lang + ": снизу три человеческих шага и один системный"
        # цвета соседних сцен сохранены, а у агента круглый значок
        assert card.count('class="op-ic"') == 4, lang + ": у каждого агента круглый значок"
    assert "Document analysis" in _en() and "Разбор документов" in _ru(), \
        "подпись операции сохранена целиком, а не урезана ради вёрстки"


def test_process_cascade_runs_through_both_rows():
    """Правка владельца «анимация во всех слайдах с процессами фиговая»:
    задержки висели на :nth-child внутри ряда, поэтому второй ряд начинался
    заново, а сцены возможностей и AI-First вообще не были подключены и
    вспыхивали целиком."""
    css = _read("assets/strategy.css")
    assert "transition-delay: calc(var(--i, 0) * 0.055s)" in css, \
        "задержка считается из сквозного номера элемента"
    assert ".prow > :nth-child(1) { transition-delay" not in css, \
        "порядковых задержек внутри ряда больше нет"
    for sel in (".stage-card .prow > *", ".stage-card .frow > *", ".stage-card .pwrap", ".stage-card .fwrap"):
        assert sel in css, "каскад не подключён к " + sel
    assert ".screen.lit .stage-card .frow > *" in css, \
        "конечное состояние на .lit: переход не стартует для скрытого в этом же кадре элемента"
    assert ".stage-card .flying { opacity: 1 !important; transition-delay: 0s !important; }" in css, \
        "прилетевший с прошлой сцены блок каскад не ждёт"
    for lang, html in _pages():
        for step in (3, 4, 5):
            card = html[html.index('data-step="%d"' % step):html.index('data-step="%d"' % (step + 1))]
            nums = [int(x) for x in re.findall(r'style="--i:(\d+)"', card)]
            assert nums == list(range(len(nums))), \
                "%s: шаг %d — сквозная нумерация без пропусков" % (lang, step)
            assert len(nums) >= 8, "%s: шаг %d — пронумерованы и блоки, и связи" % (lang, step)


def test_chain_keeps_air_at_the_panel_edges():
    """Жалоба владельца «почти за края выходит»: подгонка сравнивала ряд с
    внешней рамкой панели, и цепочка вставала вплотную к ней."""
    js = _read("assets/strategy.js")
    assert "var AIR = 14;" in js, "у ряда остаётся воздух по краям"
    assert "paddingLeft" in js and "paddingRight" in js, \
        "ширина считается по содержимому панели, а не по внешней рамке"
    assert "$$('.pnode, .fnode, .node, .opnode', root)" in js, \
        "кегль блокам возможностей подбирается вместе с остальными"


def test_final_screen_has_the_robot_and_coins_mark():
    """Правка владельца: «просто иконка агента, а слева и справа монетки как
    фонтан появляются и исчезают бесконечно»."""
    css = _read("assets/strategy.css")
    assert re.search(r"\.fm-bot \{[^}]*color: var\(--p-l\)", css), "робот фиолетовый"
    assert re.search(r"\.fm-side i \{[^}]*color: var\(--o-l\)", css), "монеты оранжевые"
    assert "@keyframes coinL" in css and "@keyframes coinR" in css, "монеты летят в обе стороны"
    assert "animation: coinL 2.4s ease-out infinite" in css, "фонтан бесконечный"
    assert "@keyframes markSpin" not in css and ".fm-ring" not in css, \
        "колец вокруг знака больше нет — осталась только иконка агента"
    for lang, html in _pages():
        mark = html[html.index('class="final-mark"'):html.index('class="final-1"')]
        assert "fa-robot" in mark, lang + ": иконка агента"
        assert mark.count("fa-coins") == 6, lang + ": по три монеты с каждой стороны"
        assert 'class="fm-side fm-l"' in mark and 'class="fm-side fm-r"' in mark, \
            lang + ": монеты слева и справа"
        assert len(set(re.findall(r"--d:([\d.]+)s", mark))) == 3, \
            lang + ": монеты вылетают по очереди, а не разом"
        assert html.index('class="final-mark"') < html.index('class="final-1"'), \
            lang + ": знак стоит НАД заголовком финала"


def test_final_screen_is_a_question_and_an_answer():
    """Правка владельца: «в конце „Where to start with AI?“ в одну строчку и
    ниже „AI Strategy shows you“, а „You don't need to know“ не надо»."""
    css = _read("assets/strategy.css")
    assert ".final-2" not in css, "средней строки финала больше нет и в стилях"
    # правка владельца «поближе друг к другу»: было 0.85rem с каждой стороны
    assert ".final-1 { margin-bottom: 0.3rem; }" in css, "вопрос и ответ стоят рядом"
    assert ".final-3 { color: var(--w); margin: 0.3rem 0 1.5rem; }" in css
    for lang, html in _pages():
        final = html[html.index('class="final'):]
        assert 'class="final-2"' not in final, lang + ": средняя строка убрана"
        assert final.count('class="final-1"') == 1 and final.count('class="final-3"') == 1, lang
    assert "You don’t need to know" not in _en() and "Вам не обязательно" not in _ru(), \
        "убранная строка не осталась в тексте"
    # правка владельца: «старт оранжевым», по-русски — «внедрять оранжевым,
    # а не начать»; русская строка длиннее английской, поэтому перенос в ней
    # задан руками, как в шапке, и не зависит от ширины окна
    assert 'Where to <span class="hl-o">start</span> with <span class="hl-p">AI</span>?' in _en()
    assert ('<span class="l">С чего начать</span>'
            '<span class="l"><span class="hl-o">внедрять</span> '
            '<span class="hl-p">ИИ</span>?</span>') in _ru()
    # FR-SITE91: продукт называется AI Playbook
    assert '<span class="hl-p">AI</span> Playbook shows <span class="hl-o">you</span>' in _en()
    # и в шапке по-русски «начать» тоже оранжевым
    assert '<span class="l">С чего <span class="hl-o">начать</span></span>' in _ru()


def test_titles_paint_ai_purple_and_business_orange():
    """Правка владельца: «AI везде фиолетовый, automate — оранж, business —
    оранж, processes — фиолетовый, you — оранж»."""
    en, ru = _en(), _ru()
    assert 'Where to <span class="hl-o">start</span> with <span class="hl-p">AI</span>?' in en, \
        "на финале start оранжевый, AI фиолетовый"
    assert 'Where should <span class="hl-o">you</span>' in en, "в шапке первого экрана you оранжевый"
    assert 'can <span class="hl-o">automate</span>' in en, "automate оранжевый"
    assert 'as <span class="hl-p">processes</span>' in en, "processes фиолетовый"
    assert 'New <span class="hl-p">human</span> roles' in en, \
        "правка владельца: human фиолетовым и второй строкой"
    # правка владельца: «AI for Your Business» вместо «How AI fits your business»
    assert '<span class="hl-p">AI</span> for your <span class="hl-o">business</span>' in en, \
        "заголовок пятого шага: AI фиолетовый, business оранжевый"
    assert '<span class="hl-p">ИИ</span> для вашего <span class="hl-o">бизнеса</span>' in ru, \
        "по-русски тот же смысл"
    assert "should work with" not in en, "старая формулировка убрана"
    assert ">See how your business" not in en, "из заголовка пятого шага убрано See"
    assert ">Start AI transformation <" in en, "надпись кнопки финала"
    assert "Start AI transformation for free" not in en, \
        "правка владельца: на кнопке финала «бесплатно» больше нет"
    assert ">Начать ИИ-трансформацию <" in ru, "по-русски тоже без «бесплатно»"


def test_use_cases_headline_is_two_short_lines():
    """Правка владельца: вместо «Built for the way your business actually
    works» — «Built for how your / business works», смысл тот же, но чище."""
    assert '<span class="l">Built for how your</span>' in _en()
    assert '<span class="l"><span class="hl-o">business</span> <span class="hl-p">works</span></span>' in _en()
    assert '<span class="l">Собрано под ваш <span class="hl-o">бизнес</span></span>' in _ru()
    assert "actually" not in _en(), "старой формулировки не осталось"


def test_pricing_grid_stays_centred_in_dense_mode():
    """Жалоба владельца «какого хуя всё не по середине»: короткая запись
    margin: 1rem 0 0.8rem в плотном режиме обнуляла боковое auto."""
    css = _read("assets/strategy.css")
    dense = css[css.index("Плотнее на невысоких окнах"):]
    dense = dense[:dense.index("@media (prefers-reduced-motion")]
    for sel in (".nums", ".biz-grid", ".calc"):
        m = re.search(re.escape(sel) + r" \{ (?:gap: [^;]+; )?margin: [^;]+;", dense)
        assert m and " auto " in m.group(0), sel + ": боковое auto в плотном режиме сохранено"


# ── мобильная вёрстка: вторая, самостоятельная ────────────────────────────

def _mobile_block():
    """Последний блок @media (max-width:1023px) — мобильная вёрстка целиком."""
    css = _read("assets/strategy.css")
    # именно ПОЛНОЕ условие: ниже по файлу есть ещё блок телефона в горизонте
    # «@media (max-width:1023px) and (min-width:600px) and (max-height:520px)»
    i = css.rindex("@media (max-width:1023px) {")
    # ...и обрезаем ПЕРЕД ним: горизонт телефона — не «третья вёрстка», а та же
    # мобильная, только перевёрнутая; в ней высота падает до ~360px и круг
    # агента физически не влезает (замер: коробка кольца 93–145px), поэтому там
    # своя раскладка-паспорт. Правило «только веб и мобилка» проверяем на
    # ВЕРТИКАЛЬНОЙ мобилке.
    j = css.find("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)", i)
    return css[i:j] if j > i else css[i:]


def test_mobile_layout_is_a_second_layout_not_a_squeeze():
    """Правило владельца: вёрстки ровно две — веб и мобилка, и адаптивен
    только РАЗМЕР, а не формат. Поэтому подгонку кегля скриптом на телефоне
    выключаем: она зажимала заголовки и подписи до 8–10px."""
    js = _read("assets/strategy.js")
    assert "if (!mqDesk.matches)" in js, "на телефоне fitHeadings выходит сразу"
    mob = _mobile_block()
    for sel, size in (("p {", "14px"), (".lead {", "15.5px"), (".biz h3 {", "15px")):  # noqa: B007
        assert sel in mob, "мобильный размер задан явно: " + sel
    assert "font-size: 14px" in mob and "clamp(13.5px, 4vw, 15.5px)" in mob, \
        "лид на узком телефоне ужимается, чтобы строка не разъезжалась"


def test_mobile_chain_runs_top_down_with_arrows():
    """Правка владельца: «стрелки проебал и тут, и где AI fits». Ряд из трёх
    блоков со стрелками в 306px ширины не помещается никак, поэтому на
    телефоне цепочка идёт СВЕРХУ ВНИЗ: между двумя блоками всегда стрелка и ни
    одна не повисает в конце строки. Размеры звеньев считаются от высоты
    окна — на 640px высоты панель всего 233px."""
    mob = _mobile_block()
    assert ".parrow, .farrow, .pwrap, .fwrap { display: none; }" not in mob, \
        "стрелки на телефоне видны"
    assert ".parrow, .farrow { display: block; transform: rotate(90deg);" in mob, \
        "стрелка развёрнута вниз"
    assert ".pchain .prow, .fflow .frow { display: flex; flex-direction: column;" in mob, \
        "ряды идут колонкой"
    assert ".node, .pnode, .fnode, .opnode { font-size: clamp(8.5px, 1.75vh, 15px);" in mob, \
        "звенья считаются от высоты окна"
    assert ".opgroup .oprow { display: contents; }" in mob, \
        "на сцене возможностей поток свой у каждой группы"


def test_mobile_maturity_scene_shows_all_seven_bars():
    """Паутина занимает ВЕСЬ остаток верхнего ряда и потому не распирает
    панель: при квадратной svg во всю ширину колонки половина графиков
    уезжала за нижний край панели. Правка владельца: «какая маленькая
    паутинка на мобиле — можно справа паутинку, а слева 2.4 / 5»."""
    css = _read("assets/strategy.css")
    assert ".stage-card > .ui > .ui-body { flex: 1; min-height: 0;" in css, \
        "без min-height:0 тело панели растёт под содержимое и графики срезает рамка"
    mob = _mobile_block()
    # FR-SITE83: раскладка одна на всех ширинах — две равные половины,
    # оценка и паутина по центру своих половин
    assert ".maturity { --mgap: 0.9rem; display: grid; flex: 1; min-height: 0;" in css
    assert "grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);\n  grid-template-rows: minmax(84px, 1fr) auto;" in css, \
        "верхний ряд: слева оценка, справа паутина — две равные половины"
    # Правка владельца: «почему 5 внизу — должно быть на одной линии».
    assert ".maturity .radar { grid-area: radar; width: auto; height: 100%; aspect-ratio: 1 / 1;" in css, \
        "паутина — квадрат во всю высоту ряда, а не по ширине ячейки"
    assert "justify-self: center; margin: 0; }" in css and \
        ".maturity .score { grid-area: score; justify-self: center;" in css, \
        "оценка и паутина — по центру своих половин"
    assert ".score { align-items: baseline; gap: 0.4rem; margin-bottom: 0; }" in mob, \
        "«2.4 / 5» стоит одной строкой"
    assert "flex-direction: column" not in mob.split(".score {")[1][:120], \
        "оценка больше не столбиком"
    # Высота панели считается от окна за вычетом шапки, заголовка шага и
    # кружка с роликом: фиксированные 64vh заезжали под кружок, и он закрывал
    # два последних графика зрелости.
    assert ".stage-card { height: clamp(14rem, calc(100dvh / var(--z, 1) - 16rem - var(--vid-d) / var(--z, 1)), 32rem); }" in mob, \
        "высота панели выведена из окна, а не задана долей высоты"
    css_areas = _read("assets/strategy.css")
    assert 'grid-template-areas: "score radar" "dims dims";' in css_areas, \
        "на телефоне оценка слева, паутина справа, графики под ними"
    # FR-SITE83: на вебе та же раскладка — при растягивании окна паутина
    # больше не перескакивает на левую сторону
    assert 'grid-template-areas: "radar score" "radar dims";' not in css_areas, \
        "в вебе раскладка та же, что на телефоне"


def test_mobile_footer_stands_just_above_the_dots():
    """Правка владельца: подвал «должен быть ещё ниже, чуть перед точками»."""
    mob = _mobile_block()
    assert ".final footer { margin-top: auto;" in mob, "подвал прижат к низу экрана"
    assert ".legal { font-size: 12px;" in mob and "flex-wrap: wrap" in mob, \
        "ссылки подвала переносятся целыми словами, а не по буквам"
    # Правка владельца: подвал стоит у самого низа, кружку разрешено его
    # перекрывать — «кружок можно перемещать, поэтому пофигу что он там
    # закрывает» (FR-SITE55).
    # FR-SITE87: нижний отступ — var(--safe-b, env(…)): вне Telegram то же env()
    assert ".screen.final { padding-bottom: calc(2.4rem + var(--safe-b, env(safe-area-inset-bottom, 0px))); }" in mob, \
        "подвал финала прижат к низу экрана"
    # правка владельца: подвал по центру, кружку разрешено его перекрывать
    assert "padding-left" not in mob.split(".final footer")[1][:160], \
        "колонка подвала больше не смещена правее ролика"


def test_mobile_header_button_keeps_its_own_size():
    """Кнопка шапки не берёт мобильный размер обычных кнопок: с ним «Начать
    бесплатно» распирало шапку и переключатель языка наезжал на логотип."""
    mob = _mobile_block()
    assert ".btn-primary:not(.cta-head), .btn-ghost {" in mob


def test_quote_scene_shows_only_the_speech():
    """Правка владельца: блоки процессов с экрана диктовки убраны — они
    принадлежат следующему шагу, где из услышанного собирается цепочка, а
    здесь просто повторялись раньше времени."""
    for lang, html in _pages():
        quote = html[html.index('data-step="2"'):html.index('data-step="3"')]
        proc = html[html.index('data-step="3"'):html.index('data-step="4"')]
        assert 'class="flow-row"' not in quote, lang + ": на экране диктовки только речь"
        assert quote.count('class="node ') == 0, lang + ": блоков процессов здесь нет"
        assert 'class="typing"' in quote and 'class="wave"' in quote, \
            lang + ": остаются цитата и звуковая дорожка"
        assert proc.count('class="pnode ') == 6, lang + ": цепочка процессов — на следующем шаге"


def test_solution_cards_are_a_grid_without_numbers():
    """Правки владельца: в карточках нет чисел и всё внутри по центру, а сами
    восемь карточек стоят СЕТКОЙ и видны целиком — без прокрутки."""
    css = _read("assets/strategy.css")
    assert ".out-n" not in css, "номера карточек убраны и из стилей"
    assert ".out { text-align: center; }" in css
    assert ".out-ic {" in css, "вместо номера — иконка над заголовком"
    assert "grid-template-columns: repeat(2, minmax(0, 1fr))" in \
        re.search(r"\.outs \{[^}]*\}", css, re.S).group(0), "сетка в два столбца"
    for lang, html in _pages():
        outs = html[html.index('class="outs"'):html.index("</section>", html.index('class="outs"'))]
        assert 'class="out-n"' not in outs, lang + ": в карточках решения чисел нет"
        assert outs.count('class="out-ic"') == 8, lang + ": у каждой карточки своя иконка"
        assert outs.count('class="l"') == 0, lang + ": подпись карточки — одна короткая строка"


def test_step_subtitles_are_one_line_and_press_to_the_panel():
    """Правка владельца: «тайтл и подтайтл ещё ближе к интерфейсу»."""
    css = _read("assets/strategy.css")
    assert "gap: clamp(0.5rem, 1.1vh, 0.85rem); align-content: start; }" in css, \
        "шапка шага стоит вплотную к панели"


# ── адрес лендинга и вход с главной ───────────────────────────────────────

def _site():
    return _read("index.html")


def test_landing_lives_at_ai_strategy():
    """Правка владельца: лендинг — раздел сайта andre.technology/ai-strategy."""
    import os
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        assert os.path.exists(os.path.join(_ROOT, rel)), "нет " + rel
    assert '<link rel="canonical" href="https://andre.technology/ai-strategy/">' in _en()
    assert '<link rel="canonical" href="https://andre.technology/ai-strategy/ru/">' in _ru()
    for lang, html in _pages():
        assert '<link rel="alternate" hreflang="en" href="https://andre.technology/ai-strategy/">' in html, lang
        assert '<link rel="alternate" hreflang="ru" href="https://andre.technology/ai-strategy/ru/">' in html, lang
        assert '<link rel="alternate" hreflang="x-default" href="https://andre.technology/ai-strategy/">' in html, lang
        assert "andre.technology/strategy/" not in html, lang + ": старого адреса на странице не осталось"
    assert '<meta property="og:url" content="https://andre.technology/ai-strategy/">' in _en()
    assert '<meta property="og:url" content="https://andre.technology/ai-strategy/ru/">' in _ru()


def test_old_address_redirects_to_the_new_one():
    """Адрес /strategy/ успел постоять живым, поэтому со старого пути ведёт
    страница-переезд: Pages не отдаёт 301, значит canonical + переход скриптом
    и meta refresh как запасной вариант. noindex рядом с canonical не ставим —
    запрет на индексацию может уехать на новый адрес вместе со склейкой."""
    for rel, to, lang in (("strategy/index.html", "/ai-strategy/", "en"),
                          ("strategy/ru/index.html", "/ai-strategy/ru/", "ru")):
        html = _read(rel)
        assert "noindex" not in html, \
            rel + ": noindex рядом с canonical может утащить за собой новый адрес"
        assert '<link rel="canonical" href="https://andre.technology%s">' % to in html, rel
        assert 'content="0; url=%s"' % to in html, rel + ": meta refresh для выключенных скриптов"
        assert "location.replace('%s' + location.search + location.hash)" % to in html, \
            rel + ": переход скриптом сохраняет query и хеш"
        assert '<a href="%s">' % to in html, rel + ": ссылка работает и без скриптов, и без refresh"
        assert '<html lang="%s">' % lang in html, rel + ": язык заглушки совпадает с языком нового адреса"
        assert "tools/build_strategy.py" in html, rel + ": заглушка тоже собирается, а не пишется руками"
    # русского посетителя со старого адреса не встречает английская надпись
    assert "Страница переехала" in _read("strategy/ru/index.html")
    assert "This page has moved" in _read("strategy/index.html")


def test_main_site_opens_the_landing_in_the_right_language():
    """С главной на лендинг ведёт ссылка «С чего начать» / «Where to start» на
    слайде дорожной карты (FR-SITE95). Ссылка языковая, как вход в курс и
    «Обо мне»: главная переставляет href из data-href-en / data-href-ru.
    Кнопка «Построить ИИ-стратегию» ведёт в продукт, а не на лендинг."""
    site = _site()
    m = re.search(r'<a\s[^>]*>\s*<span data-i18n="s2\.link">([^<]+)</span>', site)
    assert m, "ссылка на лендинг AI Strategy не найдена"
    assert m.group(1).strip() == "С чего начать", m.group(1)
    el = m.group(0)
    for attr, value in (("href", "https://andre.technology/ai-strategy/ru/"),
                        ("data-href-en", "https://andre.technology/ai-strategy/"),
                        ("data-href-ru", "https://andre.technology/ai-strategy/ru/")):
        got = re.search(r'\b%s="([^"]*)"' % attr, el)
        assert got and got.group(1) == value, "%s: ожидали %s, получили %s" % (attr, value, got and got.group(1))
    assert "$$('[data-href-ru]')" in site, "главная переставляет такие ссылки вместе с языком"
    en = re.search(r"'s2\.link':\s*'([^']*)'", site)
    assert en and en.group(1) == "Where to start", "английская подпись ссылки: " + str(en and en.group(1))
    assert 'data-href-en="https://strategy.andre.technology/"' in site, \
        "кнопка «Построить ИИ-стратегию» ведёт в кабинет продукта"

def test_face_is_not_buried_under_the_shade():
    """Растушёвка отсчитывается от ЛЕВОГО КРАЯ КОЛОДЫ, а не от края колонки.

    Так чернота всегда набирается ровно к тексту: лицо остаётся светлым до
    самого края колоды, а текст всегда стоит на чёрном — при любой ширине
    колонки. Прежние стопы (35% … 88% ширины колонки) были привязаны к колонке
    и при её изменении либо гасили лицо, либо не докрывали край кадра."""
    css = _read("assets/strategy.css")
    shade = re.search(r"\.head-shade \{[^}]*\}", css, re.S)
    assert shade, "растушёвка ролика на месте"
    body = shade.group(0)
    assert "35%" not in body and "88%" not in body, \
        "старые стопы от края колонки — они и хоронили лицо под чёрным"
    assert body.count("calc(var(--head-w)") >= 7, \
        "все стопы считаются от отступа колоды, а не от ширины колонки"
    assert "rgba(5,5,5,0)    calc(var(--head-w) * 0.746)" in body, \
        "до половины пути к колоде затемнения нет вовсе"
    assert "var(--bg)        calc(var(--head-w) * 1.493)" in body, \
        "полная чернота ровно на левом крае колоды (0.56 * 1.493 = 0.836 ширины ролика)"


def test_hero_lead_is_two_short_lines():
    """Правка владельца: «Tell me how your business works. / Get your AI-First
    model» — в две строки, и по-русски так же коротко."""
    for lang, html in _pages():
        lead = html[html.index('class="lead"'):html.index("</p>", html.index('class="lead"'))]
        assert lead.count('<span class="l">') == 2, lang + ": лид в две строки"
    assert '<span class="l">Tell me how your business works.</span>' in _en()
    assert '<span class="l">Get your AI-First model</span>' in _en()
    assert '<span class="l">Расскажите, как работает ваш бизнес.</span>' in _ru()
    assert '<span class="l">Получите свою AI-First модель</span>' in _ru()


def test_every_step_subtitle_is_one_short_line():
    """Правка владельца: «подзаголовки везде в одну строку — можно назвать
    по-другому, но чтобы на мобиле и в вебе одинаково». На телефоне колонка
    даёт ~42 знака при кегле 14px, поэтому длину сторожим прямо в тексте.
    Порог проверен замером в браузере: «I map what I heard into business
    processes» (42 знака) на 360×740 и 390×844 стоит одной строкой."""
    import sys, os
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    from strategy_copy import EN, RU
    for lang, t in (("en", EN), ("ru", RU)):
        for tag, title, sub in t["steps"]:
            assert "<span" not in sub, "%s: подзаголовок «%s» без переносов" % (lang, tag)
            assert len(sub) <= 42, "%s: подзаголовок «%s» длиннее строки: %d знаков" % (lang, tag, len(sub))
    assert EN["steps"][0][2] == "Assess your AI maturity. Find the gaps"
    assert EN["steps"][5][2] == "Build-ready agent specifications"
    # правка владельца: «I map what I heard into business processes»
    assert EN["steps"][2][2] == "I map what I heard into business processes"
    assert RU["steps"][2][2] == "Разложу услышанное на бизнес-процессы"


def test_pricing_buttons_all_say_start():
    """Правка владельца: «вместо choose везде start, просто, без SMB/Стартап».
    FR-SITE162 (29.11): у каждой позиции своя кнопка, как на главной — «Start the interview — €10»,
    «Order a review — from €4.90», «Connect Neuronium — $100/mo», «Starter pack — €159»
    (суммы — из program.json); «Start free — 1 process», «Contact us» и «Choose» убраны."""
    import sys, os
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    from strategy_copy import EN, RU
    assert "plans" not in EN and "plans" not in RU and "pr_calc" not in EN and "pr_calc" not in RU, "прежних карточек тарифов нет"
    assert [EN["pr_v4"]["pos"][k]["go"] for k in ("interview", "review", "neuronium", "starter")] == [
        "Start the interview — {price}", "Order a review — from {price}", "Connect Neuronium — from {price}/mo", "Starter pack — {price}"]
    assert [RU["pr_v4"]["pos"][k]["go"] for k in ("interview", "review", "neuronium", "starter")] == [
        "Начать интервью — {price}", "Заказать проверку — от {price}", "Подключить Нейроний — от {price}/мес", "Стартовый пакет — {price}"]
    for lang, html in _pages():
        sec = _pricing_sec(html)
        assert "Choose" not in html and "Выбрать" not in html, lang + ": старых надписей нет"
        for gone in ("Contact us", "Связаться", "— 1 process", "— 1 процесс"):
            assert gone not in sec, lang + ": " + gone


def test_pricing_and_learning_headings_break_in_two():
    """Правки владельца: «Scale as you grow» — на вторую строку; «New human
    roles» — второй строкой, human фиолетовым."""
    for lang, html in _pages():
        for key in ("pricing", "learning"):
            sec = html[html.index('id="%s"' % key):html.index("</section>", html.index('id="%s"' % key))]
            h2 = sec[sec.index("<h2"):sec.index("</h2>")]
            assert h2.count('<span class="l">') == 2, "%s: заголовок %s в две строки" % (lang, key)
    assert '<span class="l">Scale as you <span class="hl-o">grow</span></span>' in _en()


def test_video_circle_scales_with_the_window():
    """Правка владельца: «размер кружка давай побольше — он может элементы
    закрывать, это ок», и следом: «когда на компе сжимаю, голова не должна
    заходить за рамки — подтягивайся под размер экрана». Поэтому диаметр
    считается от МЕНЬШЕЙ стороны окна: 34vw на узком, 18vh на низком.
    Нижнее поле экранов считается от того же диаметра, но с коэффициентом:
    иначе высокие экраны срезались бы краем, ведь прокрутки внутри
    экранов больше нет."""
    css = _read("assets/strategy.css")
    assert "--vid-d: clamp(88px, min(34vw, 18vh), 168px);" in css, \
        "диаметр кружка тянется за меньшей стороной окна"
    assert "36vw" not in css.split("--vid-d")[1][:80], "ширина больше не решает одна"
    # FR-SITE84: в большом окне экраны увеличены zoom, а кружок нет —
    # поэтому его диаметр в поле экрана делится на --z
    # FR-SITE87: нижний отступ — var(--safe-b, env(…)): вне Telegram то же env()
    assert "calc(var(--vid-d) * 0.82 / var(--z, 1) + 1.1rem + var(--safe-b, env(safe-area-inset-bottom, 0px)))" in css, \
        "нижнее поле меньше диаметра — кружку разрешено перекрывать"
    mob = _mobile_block()
    assert "padding-left" not in mob.split(".final footer")[1][:160], \
        "подвал финала больше не смещён правее кружка — он по центру"


def test_agent_ring_scales_instead_of_switching_layouts():
    """Правило владельца: «только два вида: веб и мобилка, остальное
    масштабируется». У круга агента нет ни одной точки перелома: и кольцо, и
    плашки, и ядро заданы в долях контейнера и тянутся вместе с панелью."""
    css = _read("assets/strategy.css")
    assert "font-size: clamp(9px, 3.4cqmin, 13.5px);" in css, "кегль полей тянется за кругом"
    assert "padding: 0.36em 0.72em;" in css, "поля плашки заданы в em — тянутся за кеглем"
    assert "width: clamp(2.8rem, 22cqmin, 6.6rem); height: clamp(2.8rem, 22cqmin, 6.6rem);" in css, \
        "ядро агента — тоже доля круга"
    for dead in (".hub { height: min(38vh, 15rem); }", ".hub { height: min(100%, 23rem); }",
                 ".spoke { font-size: 9px;", ".spoke { font-size: 12px;", ".spoke { font-size: 10px;",
                 ".spoke { font-size: 11px;"):
        assert dead not in css, "ступенчатых размеров круга не осталось: " + dead
    mob = _mobile_block()
    assert ".hub" not in mob, "у круга агента нет отдельной мобильной вёрстки"


def test_maturity_switches_only_at_the_one_site_wide_breakpoint():
    """Та же правка: у зрелости была СВОЯ граница 700px, и между 700 и 1023
    стояла третья вёрстка. Граница одна на весь сайт — 1024px."""
    css = _read("assets/strategy.css")
    assert "@media (min-width:700px)" not in css and "@media (max-width:699px)" not in css, \
        "своей границы 700px у зрелости больше нет"
    assert "@media (max-width:359px)" not in css, \
        "и отдельной вёрстки под узкий телефон тоже"
    # FR-SITE83: «при растягивании так и должно сохраняться» — раскладка
    # зрелости теперь одна на всех ширинах, и границы у неё нет вовсе
    assert '"radar score"' not in css, "паутина больше не перескакивает влево на вебе"
    assert 'grid-template-areas: "score radar" "dims dims"; }' in css


def test_maturity_web_fills_its_picture():
    """Паутина занимает почти всю свою картинку: при r=68 из 100 треть svg
    была пустым полем, и схема выглядела мелкой при большом элементе
    (правка владельца «паутина всё равно небольшая — надо побольше»).
    Подписей на осях нет — названия стоят у графиков, поле под них не нужно."""
    src = _read("tools/build_strategy.py")
    assert re.search(r"^    r = 95$", src, re.M), "радиус паутины почти во всю картинку"
    for page in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        html = _read(page)
        svg = html[html.index('<svg class="radar"'):]
        svg = svg[:svg.index("</svg>")]
        assert 'viewBox="0 0 200 200"' in svg, "система координат картинки — 200x200"
        # колец три, и смотреть надо на САМОЕ внешнее: первый points= — это
        # внутреннее кольцо, по нему радиус не проверишь
        nums = [float(v) for ring in re.findall(r'points="([^"]+)"', svg)
                for v in ring.replace(",", " ").split()]
        assert max(nums) > 180, page + ": внешнее кольцо почти у края картинки"


def test_mobile_maturity_bars_stand_in_two_columns():
    """Семь графиков столбиком съедали высоту ряда, и паутина упиралась
    в неё: на 360px она была 147px, на сжатом окне 503px — 204px. В два
    столбца графики занимают четыре ряда, и паутина вырастает."""
    mob = _mobile_block()
    assert ".dims { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);" in _read("assets/strategy.css"), \
        "на телефоне графики зрелости стоят в два столбца"
    assert ".dim-name { font-size: clamp(10px, 3.3vw, 13px); }" in mob, \
        "подписи тянутся по ширине окна: на 320px «Инфраструктура» влезает целиком"
    assert ".step-copy h2 { font-size: clamp(1.05rem, 5.8vw, 1.7rem); }" in mob, \
        "и заголовок шага тянется, а не ломает панель на узком телефоне"


def test_web_type_is_bigger_without_new_line_breaks():
    """Правка владельца: «можешь ещё побольше весь текст сделать? на компе всё
    мелко — но чтобы не переходить на след строчки, а оставить как щас».
    Кегль веб-шкалы поднят на 10–20%, и каждое место замерено до и после:
    число строк у всех текстов на 13 экранах × 11 размеров × два языка
    осталось прежним. Отдельно названы владельцем: финал, сравнение цен,
    подписи шагов и подзаголовок обучения."""
    css = _read("assets/strategy.css")
    assert "p { margin: 0 0 0.8rem; font-size: clamp(13.5px, 1.08vw, 17px);" in css, \
        "общий текст крупнее: от него живут подписи шагов"
    assert ".lead { font-size: clamp(14.5px, 1.25vw, 19px);" in css, \
        "подзаголовки экранов крупнее — «Работайте с ИИ и собирайте агентов»"
    assert "  font-size: clamp(11.5px, 1.05vw, 15px); }" in css, \
        "сравнение цен крупнее: «Консалтинговая компания — $100K+»"
    assert ".final-1, .final-3 { font-size: clamp(1.45rem, 2.25vw, 2.2rem); line-height: 1.2; }" in css, \
        "финал набран крупнее общих заголовков и всё ещё влезает в строку"
    assert ".step-copy h2 { font-size: clamp(1.3rem, 2.3vw, 1.95rem);" in css
    assert ".node, .pnode, .opnode, .fnode { font-size: clamp(14.5px, 1.2vw, 18px); }" in css, \
        "блоки процессов крупнее"


def test_phone_in_landscape_fits_without_scrolling():
    """Правка владельца: «видишь, как фигово, когда переворачиваешь экран на
    мобилке — я не должен ничего листать, и круг должен быть не такой мелкий»,
    с примером главной. Это не третья вёрстка: та же мобильная в других
    пропорциях — места много по ширине и мало по высоте, поэтому кружок уходит
    влево, содержимое встаёт правее него, сетки разворачиваются в четыре
    колонки, а кегль считается от высоты окна."""
    css = _read("assets/strategy.css")
    i = css.index("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)")
    block = css[i:]
    # поля СИММЕТРИЧНЫЕ и равны ширине кружка: владелец потребовал «пусть всё
    # будет по середине по центру по горизонтали», а кружок стоит слева
    assert ".screen { padding: 3.5rem calc(var(--vid-d) + 1.6rem); }" in block, \
        "содержимое стоит по центру между кружком и точками"
    assert ".screen:has(.stage-card), .screen.final { padding: 3.5rem calc(var(--vid-d) + 1.6rem); }" in block, \
        "экраны шагов и финал считаются по тому же правилу, иначе включались портретные поля"
    assert "--vid-d: clamp(104px, 34vh, 150px);" in block, \
        "кружок такой же, как в портрете: владелец мерил его на глаз по вертикалке"
    assert ".nums, .outs, .biz-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); }" in block, \
        "сетки разворачиваются в ширину, иначе они не влезают по высоте"
    assert "h1 { font-size: clamp(1.45rem, 8.4vh, 2.4rem)" in block, \
        "кегль считается от ВЫСОТЫ окна: по 8.6vw заголовок вырастал до 78px"
    # 13.4rem оставляли панели 144px при 360px высоты, а содержимому нужно до
    # 156px: у «Зрелости» срезало нижнюю строку и край паутины, у «Голоса» —
    # последнюю строку цитаты, у «AI-First модели» — нижний ряд цепочки.
    # 12.3rem, наоборот, распирали экран на 915×412 и 932×430: у паутины
    # aspect-ratio 1/1, она растёт вместе с панелью. 12.8rem — середина.
    assert ".stage-card { height: clamp(6.5rem, calc(100dvh - 12.8rem), 20rem); }" in block, \
        "панель шага тоже от высоты окна, с запасом под заголовок и подпись"


def test_owner_batch_of_short_copy_and_card_sizes():
    """Правки владельца одним списком: короткие подписи карточек решения,
    «Что автоматизировать с ИИ» и «Что именно разрабатывать» по-русски,
    вторая строка обучения про самостоятельную разработку агентов, точки
    после «business model» и «Start free» убраны, в подвале нет точки-
    разделителя, кнопка тарифа одинаковая у всех (с FR-SITE162 — четыре позиции: у
    интервью, проверки и Нейрония ghost-кнопка, у рекомендованного стартового пакета —
    белая, размер у всех один — btn-sm)."""
    en, ru = _en(), _ru()
    for page in (en, ru):
        assert "&middot;" not in page.split('class="legal"')[1][:200], \
            "в подвале между ссылками нет точки"
        assert page.count('class="btn btn-ghost btn-sm pk-go"') == 3 and page.count('class="btn btn-primary btn-sm pk-go"') == 1, \
            "на экране тарифов кнопки четырёх позиций одного размера"
    assert "Who does what</p>" in en and "Кто что делает</p>" in ru, "без «человек или ИИ»"
    assert "Your business processes</p>" in en and "Ваши бизнес-процессы</p>" in ru
    assert "How people think</p>" in en and "Как люди думают</p>" in ru
    assert "AI for your business</p>" in en and "ИИ для вашего бизнеса</p>" in ru
    assert '<span class="hl-o">автоматизировать</span> с <span class="hl-p">ИИ</span>' in ru
    assert '<span class="hl-o">Что</span> именно разрабатывать' in ru
    assert "Develop AI agents yourself" in en and "Разработайте ИИ-агентов сами" in ru
    assert "более сложных кейсов" in ru, "«кейсов», а не «задач»"
    assert "model.</span>" not in en and "модель.</span>" not in ru, "точки после модели нет"
    assert "free</span>.</span>" not in en and "бесплатно</span>.</span>" not in ru
    css = _read("assets/strategy.css")
    assert ".fm-bot { font-size: clamp(58px, 6vw, 92px);" in css, "знак финала крупнее"
    assert ".biz { display: flex; align-items: center; gap: 0.65rem; min-width: 0; min-height: 4.1rem;" in css, \
        "карточки кейсов выше"
    assert ".biz-body { flex: 1 1 auto; min-width: 0; display: flex; flex-direction: column; gap: 0.32rem; }" in css, \
        "между названием компании и метрикой чуть больше воздуха"


# ── девятнадцатый проход: переносы и палец ───────────────────────────────

def test_function_words_are_bound_to_the_next_word():
    """FR-SITE42. То же правило переносов, что и в биографии: служебное слово
    не остаётся в конце строки, оно уезжает вместе со своим. Ставит общий
    модуль tools/typo.py при сборке — словари текстов остаются чистыми."""
    nb = u"\u00a0"
    gen = _read("tools/build_strategy.py")
    assert "from typo import bind_copy" in gen, "правило общее на весь сайт, а не своя копия"
    assert 'bind_copy(EN, "en")' in gen and 'bind_copy(RU, "ru")' in gen
    src = _read("tools/strategy_copy.py")
    assert nb not in src, "в словаре текстов неразрывных пробелов нет — их ставит сборка"
    # места, где строки рвались по скриншотам владельца
    for probe in (u"it" + nb + u"effectively", u"to" + nb + u"implement", u"A" + nb + u"manager"):
        assert probe in _raw("ai-strategy/index.html"), "EN: не склеено «%s»" % probe.replace(nb, " ")
    assert u"в" + nb + u"основную" in _raw("ai-strategy/ru/index.html"), "RU: не склеено «в основную»"


def test_circle_follows_a_finger():
    """FR-SITE44. «КРУЖОЧКИ НИХУЯ НЕ ДВИГАЮТСЯ»: мышью кружок таскался, а
    пальцем нет. touch-action: manipulation отдавал жест браузеру, а путь
    считался по movementX, который у тач-событий ВСЕГДА 0."""
    css = _read("assets/strategy.css")
    assert re.search(r"\.head \{[^}]*touch-action: none;", css), \
        "с manipulation браузер съедает жест и pointermove не приходит"
    js = _read("assets/strategy.js")
    assert "e.movementX" not in js, "у тач-событий movementX всегда 0"
    assert "drag.sx" in js and "drag.sy" in js, "путь считается от точки касания"
    assert "head.style.bottom" in js, "кружок держится за левый нижний угол"


def test_runner_stands_at_the_end_of_the_file():
    """Блок запуска исполняется В МОМЕНТ, когда до него дошёл разбор файла,
    поэтому тесты, дописанные ПОСЛЕ него, молча не выполнялись — так мимо
    прогона прошли пять проверок сразу. Он должен быть последним в файле."""
    src = _raw("tests/test_strategy.py")
    tail = src[src.rindex('\nif __name__ == "__main__":'):]
    assert "\ndef test_" not in tail, "тесты после блока запуска не запускаются"



def test_agent_passport_has_no_stray_oval_in_landscape():
    """FR-SITE54.1: у ядра агента есть ::before с inset:0. Пока ядро стоит
    static, этот ::before считается от .hub и рисует овал во всю панель, а
    проценты left/top уносят само ядро на плашку «Инструкции»."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".hub-core { position: relative; transform: none; left: auto; top: auto;" in land, \
        "ядро паспорта: relative и обнулённые left/top"
    assert ".hub::before, .hub::after { display: none; }" in land, "пунктирная орбита в горизонте не рисуется"


def test_landscape_chains_run_in_a_row():
    """FR-SITE54.3: в горизонте панель 175px высоты при 526px ширины —
    столбик из шести узлов туда не влезает."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".pchain .prow, .fflow .frow { flex-direction: row;" in land


def test_landscape_case_cards_show_their_whole_name():
    """FR-SITE54.2: в колонке 127px значок, поля и стрелка съедали 100px."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".biz-go { display: none; }" in land, "стрелка «ВСЕ ТИПЫ →» в горизонте лишняя"
    assert ".biz h3 { white-space: normal; overflow: visible; text-overflow: clip;" in land, \
        "название кейса не обрезается многоточием"


def test_landscape_roles_ticker_stays_in_the_column():
    """FR-SITE54.4: без ограничения коробка бегущей строки росла до 3833px,
    и растушёвка по краям уезжала за экран."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".ticker { width: 100%; max-width: 100%; }" in land


def test_landscape_step_copy_is_centred():
    """FR-SITE50: в горизонте колонка одна, шапка шага не висит слева."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".step-copy, .step-copy h2, .step-copy p, .step-n { text-align: center; }" in land


def test_legal_links_are_separated_by_a_dot():
    """FR-SITE54.6: «ПОЛИТИКА КОНФИДЕНЦИАЛЬНОСТИ» и «УСЛОВИЯ ИСПОЛЬЗОВАНИЯ»
    читались как одна строка."""
    css = _read("assets/strategy.css")
    assert ".legal a + a::before { content: '\\00b7';" in css


def test_landscape_finale_has_symmetric_padding():
    """FR-SITE55: в ГОРИЗОНТЕ поля финала симметричны и заданы явно —
    портретное `.screen.final` иначе перебивает ландшафтное `.screen`."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".screen:has(.stage-card), .screen.final { padding: 3.5rem calc(var(--vid-d) + 1.6rem); }" in land, \
        "в горизонте запас свой: кружок стоит слева, а не снизу"



def test_learning_badge_icon_sits_on_the_first_line():
    """FR-SITE51: на телефоне надпись плашки «Для более сложных кейсов»
    переносится на две строки, и при align-items:center значок повисал
    ПОСЕРЕДИНЕ между ними — замер: +12px от центра первой строки."""
    css = _read("assets/strategy.css")
    assert ".l-note { display: inline-flex; align-items: flex-start;" in css, \
        "значок плашки равняется по первой строке, а не по середине блока"
    assert ".l-note i { color: var(--p-l); font-size: 1em; line-height: inherit; flex-shrink: 0; }" in css, \
        "у значка кегль и интерлиньяж текста — тогда его строка совпадает с первой строкой надписи"




def test_finale_button_does_not_cover_the_footer():
    """FR-SITE63: подвал финала в горизонте прижат абсолютом к низу и НЕ
    занимает места в потоке. Содержимое, центрируясь во всю высоту, ложилось
    на него: белая кнопка CTA накрывала ряд иконок соцсетей целиком (замер:
    перекрытие 148×20px при высоте иконки 20px) и юридические ссылки."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    # FR-SITE83: юридические ссылки на телефоне ушли в меню, подвал — одна
    # строка, и запас под него меньше
    assert ".final .wrap { flex: 1 1 auto; justify-content: center; padding-bottom: 2.6rem; }" in land and \
        ".final footer { flex-direction: row;" in land, \
        "содержимое финала центрируется НАД подвалом, а не поверх него"


def test_case_card_labels_stay_inside_their_card():
    """FR-SITE63: overflow:visible снял обрезку многоточием, и длинные слова
    стали вылезать за карточку на соседнюю (замер на 740×360:
    «Удовлетворённость» наружу 29px).

    min-width:0 обязателен: .biz-metric — флекс, а у флекс-элемента min-width
    по умолчанию auto, то есть он не ужимается уже своего min-content, и
    никакой break-word не срабатывает."""
    css = _read("assets/strategy.css")
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert "overflow-wrap: break-word; }" in land, "длинное слово ломается, а не вылезает"
    assert ".biz-metric > * { min-width: 0; }" in land, \
        "флекс-элемент должен уметь ужаться уже своего min-content"




def test_use_case_cards_fit_short_phones():
    """FR-SITE64: восемь карточек в одну колонку не помещались на коротких
    телефонах — экран вылезал на 7px при 360×780 и на 13px при 375×780, и низ
    срезался (у экрана overflow:hidden). Зазоры сетки и её поля ужаты."""
    css = _read("assets/strategy.css")
    assert ".biz-grid { grid-template-columns: minmax(0, 1fr); gap: 0.2rem; margin: 0.5rem auto 0.5rem; }" in css




def test_agent_passport_labels_are_bigger_on_the_web():
    """FR-SITE68: «сделай больше размер шрифта тут, но чтобы друг на друга не
    наслаивалось и не выходило за пределы». На вебе подписи ≈16px вместо
    ≈10.5px; замер 1024…2560px — зазоры ≥7px, за панель ничего не выходит."""
    css = _read("assets/strategy.css")
    # FR-SITE83: на узкой панели (1024×768) кегль ограничен её шириной —
    # боковая плашка вылезала за край на 19–33px
    assert ".hub { --sf: clamp(12px, min(5.2cqmin, 4.7cqw - 2px), 18px); --gut: calc(var(--sf) * 3.7); }" in css
    # базовое правило (телефон) прежнее — там запаса нет
    assert "font-size: clamp(9px, 3.4cqmin, 13.5px);" in css

def test_ru_page_leads_to_the_russian_product():
    """FR-SITE85: все кнопки «Начать» русской страницы ведут в продукт с
    ?lang=ru — продукт выбирает язык по браузеру, а страницу открывает
    русский Telegram-бот (и кнопка «🔑 Ввести код на сайте»); английская —
    без параметра, язык по браузеру."""
    ru, en = _raw("ai-strategy/ru/index.html"), _raw("ai-strategy/index.html")
    hrefs = re.findall(r'href="(https://strategy\.andre\.technology/[^"]*)"', ru)
    # FR-SITE140, FR-SITE162: кнопки четырёх позиций на экране тарифов — вход с выбором, язык в нём же (&lang=ru)
    plain = [h for h in hrefs if "pkg=" not in h]
    assert len(plain) >= 4 and set(plain) == {"https://strategy.andre.technology/?lang=ru"}, hrefs   # шапка, первый экран, кейсы, финал
    assert len(hrefs) - len(plain) == 4 and all(h.endswith("&amp;lang=ru") for h in hrefs if "pkg=" in h), hrefs
    en_hrefs = re.findall(r'href="(https://strategy[^"]*)"', en)
    assert "lang=" not in "".join(h for h in en_hrefs if "pkg=" not in h), "прочие кнопки английской — без языка"
    assert [h for h in en_hrefs if "pkg=" in h] and all(h.endswith("&amp;lang=en") for h in en_hrefs if "pkg=" in h), \
        "кнопки пакетов — с языком страницы (контракт входа §1)"


def test_owner_landing_fixes_2026_09_27():
    """FR-SITE83. Правки владельца по лендингу: цепочка «Пришёл лид…» мелкая на
    вебе; «2.4/5» и паутинка — по центру своих половин и при растягивании так
    и остаются; кейсы при растягивании уходили под точки; финал на окне
    ~1000px «криво»; мелкие слова в круге агента на телефоне; юридические
    ссылки на телефоне — в меню, на вебе — через точку."""
    css = _read("assets/strategy.css")
    js = _read("assets/strategy.js")
    # колонка экрана, которая выше окна, уменьшается целиком
    assert "function fitScreen(s)" in js and "w.style.zoom = (room / h * 0.99)" in js
    assert "fitScreen(screens[cur]);" in js
    # финал: колонка по центру и на окнах 794–1023px
    assert ".final .wrap { flex: 1 1 auto; margin: 0 auto; }" in css
    # точка между юридическими ссылками — во всех вёрстках
    assert ".legal a + a::before { content: '\\00b7';" in css
    # на телефоне ссылки в меню, в подвале их нет
    assert ".final .legal { display: none; }" in css and ".nav.open .nav-legal { display: flex;" in css
    for lang, html in _pages():
        assert html.count('class="nav-legal-link"') == 2, lang + ": обе ссылки в меню"
        # кольцо агента на телефоне повёрнуто: длинные подписи сверху
        assert html.count("--mx:") == 8 and html.count("--my:") == 8, lang
    assert "font-size: clamp(9px, 4.2cqmin, 20px); padding: 0.3em 0.6em; gap: 0.3em; }" in css, \
        "подписи круга на телефоне крупнее: 14px вместо 11.3 на 390px"
    # в горизонте шаг 05 — три ряда (2+2+3), иначе панель не вмещает
    land = css[css.rindex("@media (max-width:1023px) and (min-width:600px) and (max-height:520px)"):]
    assert ".fflow { display: grid; grid-template-columns: auto auto auto;" in land

def test_big_window_scales_the_mobile_layout():
    """FR-SITE84. Окно 600–1023px (не телефон) получало мобильную вёрстку
    телефонного размера — теперь она целиком крупнее (--z, zoom у шапки,
    экранов и точек); кружок и размеры от окна поделены на --z."""
    css = _read("assets/strategy.css")
    js = _read("assets/strategy.js")
    # точек больше нет — их заменила лента внизу (FR-SITE93), она не масштабируется
    assert "@media (min-width:600px) and (min-height:521px) {\n    header, .deck { zoom: var(--z, 1); }" in css
    assert "function bandZoom()" in js and "Math.min(w / 600, h / 880, 1.8)" in js
    assert js.index("bandZoom();") < js.index("fitHeadings();"), "масштаб ставится до подгонки"


def test_no_sign_in_link_on_the_hero():
    """FR-SITE92: «„Уже есть компания? Войти“ — убери это». Под главной
    кнопкой героя снова только «Как это работает»; вход в продукт — с его
    собственного экрана, а не с лендинга."""
    for lang, html in _pages():
        hero = html[html.index('id="top"'):html.index("</section>", html.index('id="top"'))]
        cta = hero[hero.index('<div class="hero-cta">'):hero.index("</div>", hero.index('<div class="hero-cta">'))]
        for gone in ("hero-login", "?login=1", "Уже есть компания", "Already have a company", "Войти</b>", "Sign in"):
            assert gone not in html, "%s: ссылка входа убрана (%s)" % (lang, gone)
        assert cta.index('class="btn btn-primary"') < cta.index('data-go="process"'), lang
        assert hero.count('class="btn btn-') == 1, lang + ": кнопка на первом экране одна"
    assert "hero-login" not in _read("assets/strategy.css"), "стили убранной ссылки тоже убраны"
    assert "login" not in _read("tools/strategy_copy.py"), "и тексты в копирайте"


def test_pages_turn_native_inside_telegram():
    """FR-SITE87: в <head> обеих страниц — проверка запуска Telegram Mini App
    (tools/tg_miniapp.py) в режиме листающихся экранов; SDK Telegram
    разметкой не подключается — вне Telegram лишних запросов нет. Подробно —
    tests/test_tg_miniapp.py."""
    import sys, os
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    from tg_miniapp import head_snippet
    for lang, html in ((l, _raw(r)) for l, r in (("en", "ai-strategy/index.html"), ("ru", "ai-strategy/ru/index.html"))):
        head = html[:html.index("</head>")]
        assert head.count(head_snippet("deck")) == 1, lang
        assert '<script src="https://telegram.org' not in html, lang

# ── в браузере: вход в продукт (FR-SITE140…142) ───────────────────────────
# Playwright и Chromium (/opt/pw-browsers/chromium или CHROMIUM_PATH); нет их — проверка пропускается, а не валит прогон.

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
    import sys
    sys.path.insert(0, os.path.join(_ROOT, "tools"))
    import entry_check as E
    if not os.path.exists(E.PC.CHROMIUM):
        _skip("нет Chromium: " + E.PC.CHROMIUM)
    st = E.Stand(E.PC.playwright())     # Playwright — один на процесс (tools/partners_check.py), браузер — свой
    _B.update(E=E, stand=st)
    import atexit
    atexit.register(st.close)
    return E, st


def test_render_landing_positions_carry_language_and_promo():
    """FR-SITE140…142, FR-SITE162 в Chromium: RU и EN, компьютер и телефон — кнопка каждой позиции ведёт во вход в продукт (?pkg=…&lang=…),
    со ссылки партнёра — с промокодом и партнёром; «Запросить смету» — письмо с темой заявки; «Цены по уровням» раскрывает таблицу
    (фокус — на «Свернуть»), Esc сворачивает (фокус — на кнопку); нажатие кнопки — переход в продукт в той же вкладке."""
    E, st = _stand()
    B = _builder()
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            for query, ref in (("", ""), (E.PROMO_QS, E.PROMO_REF)):
                ctx, pg = st.page(size, lang, touch=size == E.PHONE)
                E.open_landing(pg, st.base, lang, query)
                got = E.landing_links(pg)
                assert got == {k: E.home_expected(k, lang, ref) for k in B.POSITIONS}, (size, lang, query, got)
                assert pg.evaluate("document.querySelector('#calc .calc-quote-go').getAttribute('href')") == B.quote_href()
                pg.click("#calc .pk-lv")
                pg.wait_for_selector("#pk-levels:not([hidden])")
                assert pg.evaluate("document.activeElement.classList.contains('pk-lv-x')"), (size, lang)
                assert pg.evaluate("document.querySelector('#calc .pk[data-pkg=review]').hasAttribute('inert')"), "строки под таблицей неактивны"
                pg.keyboard.press("Escape")
                pg.wait_for_selector("#pk-levels", state="hidden")
                assert pg.evaluate("document.activeElement.classList.contains('pk-lv')"), (size, lang)
                pg.click('#calc .pk[data-pkg="neuronium"] .pk-go')
                pg.wait_for_url(E.PRODUCT + "**")
                assert pg.url == E.home_expected("neuronium", lang, ref) and len(ctx.pages) == 1, pg.url
                assert not [x for x in pg.errors if "Failed to load resource" not in x], pg.errors
                ctx.close()


def test_render_landing_follows_the_product_catalog():
    """FR-SITE163, NFR-SITE121 в Chromium: каталог цен продукта (заглушка tools/api_stub.py) в каждом виде. v4 — как в договорённости
    (`v: 4`) и как писал сервер продукта в 73b9ff3 (`version: 4`): кнопки позиций шлют пакеты v4 interview / review / platform / starter, промокод
    партнёра — как прежде. Прежний каталог, нет каталога (404), сбой, не JSON, закрытый CORS — прежние пакеты, страница работает."""
    E, st = _stand()
    B = _builder()
    import api_stub as ST
    for mode in ("v4", "v4_team", "v4_badteam", "v4_product", "v3", "off", "error", "badjson", "nocors"):
        v4 = mode.startswith("v4")
        st.stub.reset("empty", "ok", mode)
        for lang in ("ru", "en"):
            ctx, pg = st.page(E.DESKTOP, lang, api=True)
            ctx.add_cookies([{"name": "sid", "value": "secret", "url": st.stub.url}])
            E.open_landing(pg, st.base, lang, E.PROMO_QS)
            E.wait_catalog(pg, st.stub, v4)
            got = E.landing_links(pg)
            emp = ST.ALT_TEAM["default_employees"] if mode == "v4_team" else None     # FR-SITE169: ступени продукта — своя ступень по умолчанию
            assert got == {k: E.home_expected(k, lang, E.PROMO_REF, v4, emp) for k in B.POSITIONS}, (mode, lang, got)
            chips = pg.evaluate("[...document.querySelectorAll('#team-chips [data-emp]')].map(b => +b.dataset.emp)")
            assert chips == ([5, 20, 50] if mode == "v4_team" else [x["employees"] for x in B.BP.load_program()["team"]["tiers"]]), (mode, chips)
            if v4:
                assert got["neuronium"].startswith(B.PRODUCT_ENTRY + "?pkg=platform&employees="), got
            if mode != "nocors":   # закрытый CORS браузер сам пишет в консоль — это и есть сбой, который страница переживает
                assert not [x for x in pg.errors if "Failed to load resource" not in x], (mode, pg.errors)
            ctx.close()
        asked = list(st.stub.catalogs)    # у заглушки на столе есть кука — каталог спрашивают без неё (NFR-SITE121)
        assert asked and all(p == "/api/pricing/catalog" and c is None for p, o, c in asked), (mode, asked)


def test_render_landing_workforce_chips():
    """FR-SITE166, FR-SITE168, FR-SITE172 в Chromium: RU и EN, компьютер и телефон — на лендинге чип рабочих сил меняет цену «от», «≈ за
    рабочую силу» и надпись кнопки Нейрония и адреса всех кнопок (employees=N, промокод партнёра — как прежде); «больше 1000» — письмо
    «Связаться» с темой «Pricing: Neuronium Workforce over 1000»."""
    E, st = _stand()
    B = _builder()
    BP, prog = _program()
    probe = ("(() => { const r = document.querySelector('#calc .pk[data-pkg=neuronium]'), t = e => e.innerText.replace(/\\s+/g, ' ').trim();"
             " return [t(r.querySelector('.pk-price')), t(r.querySelector('.pk-next')), t(r.querySelector('.pk-go'))]; })()")
    for size in (E.DESKTOP, E.PHONE):
        for lang in ("ru", "en"):
            ctx, pg = st.page(size, lang, touch=size == E.PHONE)
            E.open_landing(pg, st.base, lang, E.PROMO_QS)
            for x in prog["team"]["tiers"]:
                pg.evaluate("document.querySelector('#team-chips [data-emp=\"%d\"]').click()" % x["employees"])
                got = E.landing_links(pg)
                assert got == {k: E.home_expected(k, lang, E.PROMO_REF, employees=x["employees"]) for k in B.POSITIONS}, (size, lang, x["id"], got)
                price, nxt, go = pg.evaluate(probe)
                m, u = BP.money(x["price"], lang).replace("\u00a0", " "), BP.money(x["per_unit"], lang).replace("\u00a0", " ")
                assert m in price and m.upper() in go.upper() and u in nxt, (size, lang, x["id"], price, nxt, go)
            assert pg.evaluate("document.querySelector('#team-chips [data-more]').getAttribute('href')") == \
                "mailto:admin@andre.technology?subject=Pricing%3A%20Neuronium%20Workforce%20over%201000"
            assert not [x for x in pg.errors if "Failed to load resource" not in x], pg.errors
            ctx.close()


if __name__ == "__main__":
    import sys
    fails = skipped = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   " + name)
            except Skip as e:
                skipped += 1
                print("skip " + name + ": " + str(e))
            except AssertionError as e:
                fails += 1
                print("FAIL " + name + ": " + str(e))
            except Exception as e:
                fails += 1
                print("ERR  " + name + ": " + type(e).__name__ + ": " + str(e))
    print(("ВСЕ ТЕСТЫ ПРОЙДЕНЫ" if not fails else "ПРОВАЛЕНО: %d" % fails) + (" (пропущено: %d)" % skipped if skipped else ""))
    sys.exit(1 if fails else 0)


#!/usr/bin/env python3
"""Окна «Узнать больше» (FR-SITE338, ред. FR-SITE344) и книга плейбука (FR-SITE350); платформа в них не названа (FR-SITE339, ред. FR-SITE372).

Владелец 26.12: «на каждом блоке кнопка будет про узнать больше об этом и будет открываться типа всплывающее окно которое можно
листать и это все шикарно дорого выглядит… и потом быстро и выйти можно и в сплывающем окне кнопка пройти диагностику или там еще что
сделать о чем написано и мы не будем для нейрония клод кода и тд выводить, только для нейрония типа Готовые к работе ИИ-сотрудники».
29.12: «ну тут много всего - это так себе, мы же за минимализм, надо просто чтобы все потрясающе было но в то же время оптимально удобно
краисво и дорого» и «они не такие здорове прямоугольники - у тебя много лишнего путсоты… проверяй все качественно». Поэтому окно — один
экран: заголовок, одна фраза, одна вещь, одна кнопка; без прокрутки, без наездов и без полупустых карточек на всех размерах.
Там же, 29.12: «вот это убираем, тк у нас единоразово, а не на постоянке» — окна «Поддержка» нет, «Закрытый контур» открывает своё (#tkx,
FR-SITE348); «сделай эту кнопку как на других экранах» — у цен окна нет: кнопка ведёт сразу в продукт (FR-SITE347). Про плейбук:
«сделай как книгу… чтобы листалась анимация» (FR-SITE350).

Запуск: python3 tests/test_more.py (зависимостей нет; проверки в Chromium — если есть Playwright).
"""
import json
import os
import re
import shutil
import subprocess
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_ROOT, os.path.join(_ROOT, "tests")]
import test_site as S  # noqa: E402

PAGES = ["hero", "maturity", "mapping", "playbook", "deploy"]


def _win():
    h = S._html()
    return h[h.index("<!-- page:more:start -->"):h.index("<!-- page:more:end -->")]


def _part(a, b):
    h = S._html()
    return h[h.index(a):h.index(b)]


def _book():
    """Слова вещей (LMT), системы по задачам (LMY) и второй разворот книги (LMW) — прямо из кода страницы, через Node."""
    if not shutil.which("node"):
        S._skip("нет node")
    js = _part("/* page:more-js:start */", "/* page:more-js:end */")
    code = (js[js.index("  var LMT = {"):js.index("  /* «ИИ-что-то» не рвётся")] +
            "console.log(JSON.stringify([LMT, LMY, LMW], function (k, v) { return typeof v === 'function' ? v('x') : v; }));")
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def _shape(v):
    return {k: _shape(x) for k, x in sorted(v.items())} if isinstance(v, dict) else [_shape(x) for x in v] if isinstance(v, list) else 0


def _pages():
    w = re.sub(r"<!--.*?-->", " ", _win(), flags=re.S)
    p = {m.group(1): m.group(0) for m in re.finditer(r'<article class="lm-p" data-lm="(\w+)" hidden>.*?</article>', w, re.S)}
    assert list(p) == PAGES, list(p)
    return p


def test_one_window_with_a_page_for_each_block():
    """Одно окно, страница на блок. Минимализм (FR-SITE344): на странице ровно три части — заголовок в две строки и не больше одной фразы,
    одна вещь, одна кнопка действия с короткой припиской; разделов, подзаголовков и списков под вещью нет. Стрелка ведёт к соседнему окну;
    у первого экрана — методология (FR-SITE356): четыре шага — четыре окна. Контур открывает своё окно (#tkx), кнопка цен ведёт сразу в продукт (FR-SITE347); кейсы,
    вопросы и финал — без окна: поиск кейсов и так открывается окном, в вопросах — ответы, финал — сама кнопка."""
    w = _win()
    assert w.count('id="lm"') == 1 and 'role="dialog" aria-modal="true" aria-labelledby="lm-h-hero"' in w
    assert re.search(r'<button type="button" class="lm-x" id="lm-x" aria-label="Закрыть" data-i18n-aria="\w+"', w), "крестик — с подписью"
    pages = _pages()
    go = {
        "hero": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Начать ИИ-трансформацию"),
        "maturity": ('https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/"', "Пройти диагностику"),
        "mapping": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Разобрать первый процесс"),
        "playbook": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Получить плейбук"),
        # ред. 31.12 (FR-SITE372; владелец: «мы не продаем нейроний… изначально не раскрываем»): было «Открыть Нейроний»
        "deploy": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Начать ИИ-трансформацию")}
    nxt = {"maturity": ["mapping"], "mapping": ["playbook"], "playbook": ["deploy"], "deploy": [], "hero": PAGES[1:]}
    thing = {"hero": "path", "maturity": "dial", "mapping": "xray", "playbook": "book", "deploy": "notes"}
    for k, s in pages.items():
        assert re.findall(r'<div class="(lm-[tob])"', s) == ["lm-t", "lm-o", "lm-b"], (k, "заголовок, вещь, кнопка — и всё")
        assert s.count('class="lm-lead"') == (0 if k == "playbook" else 1), (k, "фраза — одна; где вещь говорит сама — ни одной")
        assert not re.search(r"<(?:section|h3|h4|ul|table|details)\b", s), (k, "разделов под вещью нет")
        bar = s[s.index('<div class="lm-b">'):]
        assert s.count('class="btn"') == 1 and s.count('class="btn') == 1 and go[k][0] in bar, (k, "кнопка действия — одна, внизу окна")
        assert re.sub(r"<[^>]+>", "", bar[bar.index('class="btn"'):bar.index("</a>", bar.index('class="btn"'))]).split(">", 1)[1].strip() == go[k][1], k
        assert s.count('<h2 class="lm-h" id="lm-h-%s"' % k) == 1, k
        assert re.search(r'<h2 class="lm-h"[^>]*>(.*?)</h2>', s, re.S).group(1).count('class="l') == 2, (k, "заголовок — две строки")
        assert re.findall(r'data-more="(\w+)"', s) == nxt[k], (k, re.findall(r'data-more="(\w+)"', s))
        # вещь окна — одна и своя; рисует её скрипт по этому имени
        assert re.findall(r'data-v="([\w-]+)"', s) == [thing[k]], (k, re.findall(r'data-v="([\w-]+)"', s))
        words = len(re.sub(r"<[^>]+>", " ", s).split())
        assert words <= (50 if k == "hero" else 24), (k, words, "коротко: минимализм")
    js = _part("/* page:more-js:start */", "/* page:more-js:end */")
    assert re.findall(r"^    (\w+): function \(el", js, re.M) == list(thing.values()), "вещей — пять, лишних нет"
    assert "var LMO = ['hero', 'maturity', 'mapping', 'playbook', 'deploy'];" in js, "← → листают окна по порядку экранов"
    # кнопки «Узнать больше» — у пяти блоков с окном, на компьютере и телефоне (у первого экрана на компьютере — в тексте, на телефоне — под ним);
    # у контура — та же кнопка на своё окно
    out = S._html().replace(_win(), "")
    for k in PAGES[1:]:
        assert out.count('data-more="%s"' % k) == 2, k
    assert 'data-more="hero"' in out and 'data-more="pricing"' not in out and 'data-more="support"' not in out and 'data-more="private"' not in out


def test_window_texts_have_english_and_follow_the_owner():
    """Каждый текст окна — на двух языках, лишних ключей нет. Слова владельца: «Готовые к работе ИИ-сотрудники», платформа не названа
    (31.12: «мы не продаем нейроний… изначально не раскрываем», FR-SITE372); на
    блоке диагностики нет «бесплатно» («free убери с того блока»); чужих платформ, своего ключа модели («own model убери вообще»),
    WhatsApp, 152-ФЗ и выдуманных результатов нет; первый процесс и диагностика — бесплатно."""
    w = re.sub(r"<!--.*?-->", " ", _win(), flags=re.S)
    keys = set(re.findall(r'data-i18n="(lm\.[\w.]+)"', w))
    en = _part("/* page:more-en:start */", "/* page:more-en:end */")
    have = re.findall(r"^\s*'(lm\.[\w.]+|more)': ", en, re.M) + re.findall(r", '(lm\.[\w.]+|more)': ", en)
    assert len(have) == len(set(have)), "ключ — один раз"
    assert set(have) == keys | {"more"}, (sorted(keys - set(have)), sorted(set(have) - keys - {"more"}))
    assert not re.search(r"[А-Яа-яЁё]", re.sub(r"/\*.*?\*/", "", en, flags=re.S)), "английский — без кириллицы"
    pages = _pages()
    assert '<span class="l">Готовые к работе</span><span class="l pv">ИИ-сотрудники</span>' in pages["deploy"].replace("\xa0", " ")
    assert "бесплатно" not in pages["maturity"] and "free" not in "".join(re.findall(r"'lm\.m\.[\w]+': '[^']*'", en))
    # над кнопкой — что человек получит, а не сколько это займёт (владелец 30.12: «про 30 минут ничего не пиши», FR-SITE369)
    assert ">Точный индекс и первые шаги<" in pages["maturity"].replace("\xa0", " ")
    assert "'lm.m.n': 'Your exact index and first steps'" in en.replace("\xa0", " ")
    js = _part("/* page:more-js:start */", "/* page:more-js:end */")
    both = w + en + re.sub(r"/\*.*?\*/", " ", js, flags=re.S)
    for gone in ("Claude", "Codex", "n8n", "ChatGPT", "WhatsApp", "152-ФЗ", "защищённ", "под ключ", "ИИ-коуч", "IKEA", "ИКЕА", "…", "своим ключом", "own key", "own AI key",
                 "ейрони", "euronium", "коллег", "colleague"):
        assert gone not in both, gone
    # цен в окнах нет вовсе: они на экране цен, из одной сетки (FR-SITE347); подписки и поддержки «на постоянке» — тоже (FR-SITE348)
    assert not re.search(r"\$\s?\d", w + en) and "PB_TIERS" not in js and "NR_PACKS" not in S._html() and "pbPrice" not in js
    for gone in ("подписк", "ubscription", "в месяц", "a month", "Поддержка"):
        assert gone not in w + en, gone
    # предлог и тире не висят на краю строки
    for t in re.findall(r'data-i18n="lm\.[\w.]+">(.*?)</(?:p|b|span|h3|h2|small)>', w, re.S):
        assert " — " not in t, ("перед тире — неразрывный пробел", t[:80])


def test_window_words_are_the_same_in_both_languages():
    """Слова вещей (LMT) и второй разворот книги (LMW) — на двух языках одинаковые по составу: семь вопросов диагностики, у каждого три
    ответа; у каждой из десяти функций (PBX) — одно сообщение ИИ-сотрудника: что сделал и что спрашивает. Английский — без кириллицы.
    Проверяется сам код страницы в Node."""
    T, _y, W = _book()
    for t in (T, W):
        assert _shape(t["ru"]) == _shape(t["en"]), "состав языков разошёлся"
        assert not re.search(r"[А-Яа-яЁё]", json.dumps(t["en"], ensure_ascii=False)), "английский — без кириллицы"
    for L in ("ru", "en"):
        t = T[L]
        assert len(t["q"]) == len(t["acc"]) == 7 and len(t["ans"]) == 3 and all(q.endswith("?") and len(q) <= 48 for q in t["q"]), L
        # сообщение — «сделал. Спросил?»: карточка делит его по последней точке
        assert len(t["ms"]) == 10 and all(re.match(r"^.+[^.]\. [^.?]+\?$", m) and len(m) <= 56 and len(a) <= 10 for m, a in t["ms"]), L
        assert set(t) == {"out", "ans", "q", "acc", "low", "top", "again", "beam", "as", "to", "bk", "ar", "jd", "nx", "pv", "fn", "ok", "who", "ms"}, \
            ("слов прежних вещей (письмо, цены) не осталось", L, sorted(t))


def test_book_continues_the_screen():
    """FR-SITE350. Книга — та же история, что на экранах, а не новая: на первом развороте — «как есть» и «как будет» функции (PBX), на
    втором — «Архитектура агента» и «Должностная инструкция». Три задачи агента — ровно три задачи ИИ из «как будет», в том же порядке;
    первое дело человека — решение, которое за ним осталось. Системы — те же, что во «Внедрении»: каждая при своей задаче и один раз.
    Обложка — функция и подпись «Плейбук ИИ-трансформации»."""
    T, Y, W = _book()
    data = S._pbx()
    assert T["ru"]["ar"] == "Архитектура агента" and T["ru"]["jd"] == "Должностная инструкция" and T["en"]["ar"] == "Agent architecture" and T["en"]["jd"] == "Job description"
    assert [d["k"] for d in data] == list(Y) == list(W["ru"]) == list(W["en"])
    cut = lambda s: [x[:4].lower().rstrip("s") for x in s.split()]
    for d in data:
        k = d["k"]
        assert sorted(q for a in Y[k] for q in a) == list(range(len(d["y"]))) and len(Y[k]) == 3 and max(len(a) for a in Y[k]) <= 2, (k, "система — при одной задаче, не больше двух в строке")
        # у задачи ИИ в книге — и та система, что стоит при ней во «Внедрении» (s — система каждой задачи «как будет»)
        assert all(d["s"][q] in Y[k][j] for j, q in enumerate(q for q, t in enumerate(d["ru"]["t"]) if t[1] == "a")), (k, d["s"], Y[k])
        for L in ("ru", "en"):
            ai, man = [t[0] for t in d[L]["t"] if t[1] == "a"], [t[0] for t in d[L]["t"] if t[1] == "h"]
            tasks, who, duty = W[L][k][0], W[L][k][1], W[L][k][2:]
            assert len(ai) == len(tasks) == len(duty) == 3 and len(man) == 1 and who, (k, L)
            for a, b in list(zip(ai, tasks)) + [(man[0], duty[0][0])]:
                # по-английски — та же фраза в третьем лице, по-русски — то же дополнение (глагол меняет корень: «Написать» → «Пишет»)
                assert cut(a) == cut(b) if L == "en" else " и " in a and " и " in b or a.split()[-1][:5] == b.split()[-1][:5], (k, L, a, b)
            for t, s_ in duty:
                assert 6 <= len(t) <= 26 and 6 <= len(s_) <= 30 and not (t + s_).endswith("."), (k, L, t, s_)


def test_window_is_only_on_the_home_page():
    """Лендинг ИИ-стратегии и «Обо мне» собираются из главной: окон, их стилей, текстов и скрипта там нет, кнопок «Узнать больше» —
    тоже. Стили не задевают страницу: каждый класс окна живёт внутри #lm."""
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html", "about/index.html", "about/ru/index.html"):
        s = re.sub(r"<!--.*?-->|/\*.*?\*/", " ", S._read(rel), flags=re.S)
        for gone in ('id="lm"', "data-more=", "page:more", "'lm.", "function lmOpen", ">Узнать больше<", "Learn more", "pb-mo"):
            assert gone not in s, (rel, gone)
        assert "state.lmOpen" in s, "страж общий: без окна он всегда пропускает"
    b = S._read("tools/build_pages.py")
    assert "def no_home_more(s):" in b and "s = home = no_home_more(home)" in b


def test_window_does_not_let_the_deck_scroll_and_closes_every_way():
    """Пока окно открыто, колесо, палец и клавиши экраны не листают, ролик экрана молчит. Выход — крестик, Esc, нажатие мимо, «назад»
    браузера, на телефоне — смахнуть вниз. Рамка фокуса не выходит из окна, после закрытия — на кнопке, которой его открыли."""
    h, js = S._html(), _part("/* page:more-js:start */", "/* page:more-js:end */")
    assert h.count("state.tkOpen || state.lmOpen || state.mwOpen") == 3
    for r in ("history.pushState({ lm: 1 }, '')", "window.addEventListener('popstate'", "if (e.key === 'Escape') { e.preventDefault(); lmClose(); return; }",
              "outside(lm, lmClose);", "sheetDrag(lm, lmW, lmS, '.xr', lmClose);", "$('#lm-x').addEventListener('click', function () { lmClose(); });",
              "LM.el.focus({ preventScroll: true });", "if (state.lmOpen && v === (pend || vid)) { LM.vid = v; v.pause(); }"):
        assert r in js, r
    # закрытый контур — то же окно по поведению: ролик под ним тоже ждёт
    assert "tkV = v && !v.paused && !v.ended ? v : null; if (tkV) v.pause();" in h and "if (tkV && tkV === (pend || vid)) playV(tkV); tkV = null;" in h
    # нажатие, начатое внутри и отпущенное снаружи (выделяли текст), окно не закрывает
    assert "if (e.target === box && dn === box) close();" in h
    css = _part("/* page:more-css:start */", "/* page:more-css:end */")
    assert "position: fixed; inset: 0; z-index: 95;" in css
    assert "@media (prefers-reduced-motion: reduce) { .lm-lead, .lm-o, .lm-b { opacity: 1; } .lm-h .l { clip-path: none; transform: none; }" in css
    # «они не такие здоровые прямоугольники»: шаги процесса — линия с кружками, коробок в окнах нет; плиток, неона и свечений — тоже
    assert not re.search(r"\.x[cel]\b|text-shadow|backdrop-filter|drop-shadow", css), "коробок и свечений нет"


def test_first_window_is_the_methodology():
    """FR-SITE356. Владелец 29.12: «а что там learn more - там мож обо мне там типа методология моя», «ну типа узнать больше да ок типа
    методология», «там без кнопки будет отдельно лен мор а снизу типа так». На первом экране кнопка одна, «Узнать больше» — строкой под
    ней; в окне — портрет, «Моя методология», одна фраза и четыре шага, у каждого своя вещь, слово и фраза. О себе больше ничего: «Кто
    такой Андрей — они узнают из соцсетей»."""
    h, p = S._html(), _pages()["hero"]
    hero = h[h.index('id="hero"'):h.index('id="maturity"')]
    assert hero.count('class="btn') == 1 and '</a><button type="button" class="link" data-more="hero"' in hero, "кнопка одна, под ней — строка"
    assert "#cv .hero-b { display: grid; justify-items: center; }" in h, "строка — под кнопкой, а не рядом"
    assert "min-height: max(44px, calc(36px / var(--sk, 1)))" in h, "по строке легко попасть пальцем"
    assert '<span class="rg-a mt-me" role="img" aria-label="Andre AI"></span>' in p and "url(/andre_ai.jpg)" in h, "портрет — тот же, что постер ролика"
    assert '<span class="l">Моя методология</span><span class="l pv">ИИ-трансформации</span>' in p
    assert "'lm.a.h': '<span class=\"l\">My AI transformation</span><span class=\"l pv\">methodology</span>'," in h
    steps = re.findall(r'<li><button type="button" data-more="(\w+)"><span class="mt-d"></span><b data-i18n="lm\.k(\d)">[^<]+</b><small data-i18n="lm\.a\.(\d)">', p)
    assert steps == [(k, str(i + 1), str(i + 1)) for i, k in enumerate(PAGES[1:])], steps
    assert not re.search(r"\d+\s*(?:\+|лет|years)|резюме|основатель|founder", re.sub(r"<[^>]+>", " ", p), re.I), "о себе — только портрет"
    js = _part("/* page:more-js:start */", "/* page:more-js:end */")
    assert "function lmMini(k)" in js and all("k === %d" % k in js for k in range(4)), "у каждого шага своя вещь"


# ---------------------------------------------------------------- в браузере
_OPEN = """id => { const b = document.createElement('button'); b.setAttribute('data-more', id); document.querySelector('#cv').appendChild(b);
    b.click(); b.remove(); }"""
_ST = """() => { const l = document.querySelector('#lm'), s = document.querySelector('#lm-s'), p = document.querySelector('.lm-p:not([hidden])');
    return { shut: l.hidden, id: p && p.dataset.lm, more: s.scrollHeight - s.clientHeight, on: document.querySelector('.slide.on').id,
             foc: document.activeElement.getAttribute('data-more') || document.activeElement.id, url: location.href,
             play: [...document.querySelectorAll('video')].filter(v => !v.paused).length }; }"""


def _go(size, lang="ru", touch=False, hash_="", reduced=False):
    e = S._env()
    ctx, pg = e["C"].new_page(e["browser"], size, lang=lang, touch=touch, reduced=reduced)
    pg.goto(e["base"] + "/?lang=" + lang + hash_, wait_until="load")
    pg.wait_for_function("() => document.fonts.status === 'loaded'", timeout=8000)
    pg.wait_for_timeout(900)
    return ctx, pg


def test_render_window_opens_and_closes_on_a_computer():
    """Компьютер: кнопка блока открывает своё окно, оно целиком на экране; колесо и стрелки вниз экраны под ним не листают; Esc, крестик,
    нажатие мимо и «назад» закрывают; стрелка в углу и ← → листают окна; Tab не выходит из окна; после закрытия экраны листаются."""
    ctx, pg = _go((1440, 900), hash_="#maturity")
    try:
        st, btn, url = lambda: pg.evaluate(_ST), pg.locator("#maturity .cta-s [data-more]"), pg.url
        btn.click(); pg.wait_for_timeout(400)
        s = st(); assert not s["shut"] and s["id"] == "maturity" and s["foc"] == "lm-s" and s["more"] <= 1 and s["play"] == 0, s
        pg.mouse.move(700, 500); pg.mouse.wheel(0, 900); pg.keyboard.press("ArrowDown"); pg.wait_for_timeout(700)
        s = st(); assert s["on"] == "maturity" and s["id"] == "maturity" and not s["shut"], s
        pg.keyboard.press("Escape"); pg.wait_for_timeout(420)
        s = st(); assert s["shut"] and s["foc"] == "maturity" and s["url"] == url, s
        for close in (lambda: pg.click("#lm-x"), lambda: pg.mouse.click(60, 450), lambda: pg.go_back()):
            btn.click(); pg.wait_for_timeout(350); assert not st()["shut"]
            close(); pg.wait_for_timeout(420)
            s = st(); assert s["shut"] and s["on"] == "maturity" and s["url"] == url, s
        btn.click(); pg.wait_for_timeout(350)
        pg.click(".lm-p[data-lm=\"maturity\"] .lm-nx"); pg.wait_for_timeout(250); assert st()["id"] == "mapping"
        seen = []
        for k in ("ArrowRight",) * 4 + ("ArrowLeft",) * 6:
            pg.keyboard.press(k); pg.wait_for_timeout(60); seen.append(st()["id"])
        assert seen == PAGES[3:] + ["deploy"] * 2 + PAGES[3::-1] + ["hero"] * 2, seen
        for _ in range(9):
            pg.keyboard.press("Tab")
            assert pg.evaluate("() => document.querySelector('#lm-w').contains(document.activeElement)"), "Tab вышел из окна"
        pg.keyboard.press("Escape"); pg.wait_for_timeout(1100)
        assert st()["shut"]
        pg.mouse.move(400, 700); pg.mouse.wheel(0, 200); pg.wait_for_timeout(1300)
        assert st()["on"] == "mapping", "после закрытия экраны листаются"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_window_on_a_phone_is_a_sheet():
    """Телефон: лист снизу; экран под ним стоит; потянул вниз — закрылся, чуть потянул — вернулся; смахнул вбок — соседнее окно; тап над
    листом и крестик закрывают."""
    ctx, pg = _go((390, 844), touch=True, hash_="#mapping")
    try:
        st, cdp = lambda: pg.evaluate(_ST), ctx.new_cdp_session(pg)

        def swipe(a, b, ms=160, n=8):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a[0], "y": a[1]}]})
            for i in range(1, n + 1):
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a[0] + (b[0] - a[0]) * i / n, "y": a[1] + (b[1] - a[1]) * i / n}]})
                pg.wait_for_timeout(ms / n)
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        pg.locator("#mapping .cta-v [data-more]").tap(); pg.wait_for_timeout(650)
        s = st(); assert not s["shut"] and s["more"] <= 1 and s["play"] == 0, s
        swipe((200, 640), (200, 300)); pg.wait_for_timeout(500)
        s = st(); assert s["on"] == "mapping" and s["id"] == "mapping" and not s["shut"], s
        swipe((200, 160), (200, 195), 400); pg.wait_for_timeout(450)
        assert not st()["shut"], "чуть потянул — вернулось"
        swipe((320, 180), (90, 190)); pg.wait_for_timeout(300)
        assert st()["id"] == "playbook", "вбок — соседнее окно"
        y = pg.evaluate("() => { const r = document.querySelector('#lm-h-playbook').getBoundingClientRect(); return r.top + r.height / 2; }")
        swipe((90, y), (320, y + 6)); pg.wait_for_timeout(300)   # по заголовку: по самой книге смахивают страницу (FR-SITE350)
        assert st()["id"] == "mapping", st()
        swipe((200, 160), (200, 480)); pg.wait_for_timeout(450)
        s = st(); assert s["shut"] and s["on"] == "mapping", s
        for close in (lambda: pg.touchscreen.tap(200, 12), lambda: pg.locator("#lm-x").tap()):
            pg.locator("#mapping .cta-v [data-more]").tap(); pg.wait_for_timeout(650); assert not st()["shut"]
            close(); pg.wait_for_timeout(450)
            s = st(); assert s["shut"] and s["on"] == "mapping", s
        pg.wait_for_timeout(500); swipe((200, 500), (200, 250)); pg.wait_for_timeout(1300)
        assert st()["on"] == "playbook", "после закрытия экраны листаются"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


# Каждое окно и закрытый контур на одном размере и языке, во всех состояниях вещи: всё на одном экране, без прокрутки; текст не выходит за лист,
# не наезжает на другой и не лежит под крестиком; кнопка действия — в одну строку и на виду; белые карточки заполнены, а не полупустые. Книга
# (FR-SITE350) — все десять функций, все страницы: слова не ближе 8 px к краю бумаги и к сгибу, заголовок, дело и система — в одну строку, не мельче 14 px
_FIT = r"""async lang => { const Q = (q, r) => [...(r || document).querySelectorAll(q)], B = e => e.getBoundingClientRect(), bad = [], open = %s, zz = ms => new Promise(f => setTimeout(f, ms));
  const words = P => { const T = [], w = document.createTreeWalker(P, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const t = w.currentNode, v = t.data.trim(); if (!v) continue;
    const g = document.createRange(); g.selectNodeContents(t); T.push([v.slice(0, 22), [...g.getClientRects()].filter(q => q.width > 1 && q.height > 1), t.parentElement]); } return T; };
  const look = (tag, root, sc, xx) => { const S = Q(sc)[0], s = B(S), P = Q(root)[0], x = B(Q(xx)[0]), T = [], say = t => bad.push(tag + ': ' + t), D = S.scrollHeight - S.clientHeight;
    if (D > 1) say('прокрутка ' + D); if (S.scrollWidth > S.clientWidth + 1) say('вширь ' + (S.scrollWidth - S.clientWidth)); if (s.left < -0.5 || s.right > innerWidth + 0.5) say('лист за экраном');
    words(P).forEach(([v, q, e]) => { if (lang === 'en' && /[А-Яа-яЁё]/.test(v)) say('кириллица ' + v);
      if (getComputedStyle(e).visibility === 'hidden' || e.closest('.gh, [hidden], .xr-t, .lm-nx') || (e.closest('.nc') && e.closest('.nc').dataset.k !== '0')) return;
      q.forEach(r => T.push([v, r])); });
    T.forEach(([t, q]) => { if (q.right > s.right - 6 || q.left < s.left + 6 || q.bottom > s.bottom - 6) say('край «' + t + '»');
      if (Math.min(q.right, x.right) - Math.max(q.left, x.left) > 1 && Math.min(q.bottom, x.bottom) - Math.max(q.top, x.top) > 1) say('под крестиком «' + t + '»'); });
    T.forEach(([a, p], i) => T.slice(i + 1).forEach(([b, q]) => { const ix = Math.min(p.right, q.right) - Math.max(p.left, q.left), iy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
      if (a !== b && ix > 2 && iy > Math.min(p.height, q.height) * 0.45) say('наезд «' + a + '» / «' + b + '»'); }));
    Q('.lm-h .l, .tkx-h .l, .btn [data-i18n], .bk-t, .dq-a button, .nc-h > span:last-child', P).forEach(e => { if (!B(e).width) return; const g = document.createRange(); g.selectNodeContents(e);
      if (g.getBoundingClientRect().height > parseFloat(getComputedStyle(e).fontSize) * 1.9 * B(S).width / S.offsetWidth) say('в две строки «' + e.textContent.trim().slice(0, 20) + '»'); });
    const I = Q('.nt-i', P)[0]; if (I && B(I).height) Q('.nc:not(.gh), .bk', P).forEach(c => { if (+getComputedStyle(c).opacity > 0 && B(c).bottom > B(I).top - 3) say('значки под карточкой'); });
    /* кружки шагов не слипаются, стопка карточек не касается строки под ней (FR-SITE367) */
    const R = Q('.xr .ln > li:not(.ln-b) > i', P).map(B), n = Q('.lm-n', P)[0], c2 = Q('.nc[data-k="2"]', P)[0]; R.slice(1).forEach((r, i) => { if (Math.max(r.top - R[i].bottom, r.left - R[i].right) < 3) say('кружки слиплись'); });
    if (n && c2 && B(c2).bottom > B(n).top - 6) say('стопка на строке');
    const b = B(Q('.btn', P)[0]); if (b.bottom > s.bottom - 6 || b.top < s.top) say('кнопка не на виду'); if (B(Q(xx)[0]).width < 34) say('крестик мелкий');
    /* строка — ровно над кнопкой, а не по центру листа: справа от кнопки на телефоне стрелка (владелец 29.12: «подпись над кнопкой»); там же — не шире кнопки; у
       первого окна строка длиннее («Диагностика и первый процесс — бесплатно»), а кнопка у всех одна (FR-SITE346): не ближе 20 px к краю листа */
    Q('.lm-n, .tkx-m', P).forEach(e => { const g = document.createRange(); g.selectNodeContents(e); const q = g.getBoundingClientRect(), d = (q.left + q.right - b.left - b.right) / 2;
      if (Math.abs(d) > 1.5) say('строка не над кнопкой: ' + Math.round(d)); if (S.clientWidth < 640 && (/^hero/.test(tag) ? q.left < s.left + 20 * B(S).width / S.offsetWidth : q.width > b.width + 1)) say('строка шире кнопки'); });
    /* полупустых карточек нет: содержимое занимает не меньше половины высоты белого листа и половины ширины; страница книги — столбик шагов под
       заголовком, самые короткие подписи («Взять задачу») — 0,44 ширины */
    Q('.nc[data-k="0"], .bk-p.a, .bk-p.t, .bk-p.m, .bk-p.j', P).forEach(c => { const q = B(c); let l = 1e9, r = -1e9, t = 1e9, d = -1e9; const add = z => { l = Math.min(l, z.left); r = Math.max(r, z.right); t = Math.min(t, z.top); d = Math.max(d, z.bottom); };
      words(c).forEach(w => w[1].forEach(add)); Q('.nc-a, .rg-a', c).forEach(e => add(B(e)));
      if ((d - t) / q.height < 0.5 || (r - l) / q.width < (c.matches('.bk-p') ? 0.42 : 0.5)) say('пусто в .' + c.className.split(' ').join('.') + ' ' + Math.round((d - t) / q.height * 100) + '×' + Math.round((r - l) / q.width * 100)); }); };
  /* страница книги */
  const leaf = tag => { const K = Q('#lm .bk')[0], z = window.__cv ? window.__cv.k : 1, ps = Q('.bk-l > .bk-p, .bk-r > .bk-p', K); if (Q('.bk-f', K).length) bad.push(tag + ': лист не улёгся'); if (!ps.length) bad.push(tag + ': страниц нет');
    ps.forEach(P => { const p = B(P), T = words(P), say = t => bad.push(tag + ' ' + P.className.replace(/^bk-p s[lr] /, '') + ': ' + t);
      T.forEach(([t, q, e]) => { if (e.closest('.bk-t, .bk-g b, .bk-g small, .bk-h') && new Set(q.map(r => Math.round(r.top / 6))).size > 1) say('в две строки «' + t + '»'); });
      if (!/\bc[lr]\b/.test(P.className)) T.forEach(([t, q]) => q.forEach(r => { const d = Math.min(r.left - p.left, p.right - r.right, r.top - p.top, p.bottom - r.bottom) / z; if (d < 8) say('край бумаги «' + t + '» ' + Math.round(d)); }));
      Q('li', P).forEach(e => { const s = Q('span', e)[0]; if (s && B(s).height > B(e).height + 1) say('строка выше места «' + s.textContent.slice(0, 20) + '»'); });
      Q('.bk-g b, .ln b', P).forEach(e => { if (parseFloat(getComputedStyle(e).fontSize) < 14) say('мелко ' + getComputedStyle(e).fontSize); }); }); };
  for (const id of ['hero', 'maturity', 'mapping', 'playbook', 'deploy']) for (const f of id === 'mapping' ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] : [0]) {
    if (id === 'mapping') { Q('#lm-x')[0].click(); await zz(95); Q('.pbx-pick [data-v="' + f + '"]')[0].click(); }   /* функция окна — та, что на экране; закрытие возвращает историю не сразу */
    open(id); await zz(id === 'hero' ? 60 : 25); const root = '#lm .lm-p[data-lm="' + id + '"]', L = t => look(id + (f || '') + (t || ''), root, '#lm-s', '#lm-x'), P = Q(root)[0]; if (P.hidden) { bad.push(id + ' не открылось'); continue; } L();
    if (id === 'maturity') { for (let i = 0; i < 7; i++) { Q('.dq-a button', P)[i %% 3].click(); await zz(6); L(' вопрос ' + (i + 2)); } if (Q('.dq-a button', P).length !== 1) bad.push('итога нет'); }
    if (id === 'playbook') { const I = Q('.nt-i button', P), N = Q('.bk.one-p', P).length ? 5 : 3, at = () => I.findIndex(b => b.getAttribute('aria-pressed') === 'true'); I[0].click(); await zz(6);
      for (let k = 0; k < 10 * N; k++) { const t = ' функция ' + at() + ' страница ' + k %% N; leaf(id + t); if (k %% N !== N - 1) L(t); Q('.bk-b.n', P)[0].click(); await zz(4); }
      if (Q('.bk-p', P).length < 1) bad.push('книга пуста'); }
    if (id === 'deploy') for (let k = 1; k < 10; k++) { Q('.nt-i button', P)[k].click(); L(' карточка ' + k); }
  }
  Q('#lm-x')[0].click(); await zz(95); Q('#pricing [data-tk-open]')[0].click(); await zz(60); look('контур', '#tkx .tkx-p', '#tkx .tkx-s', '#tkx-x');
  return [...new Set(bad)]; }""" % _OPEN


def _fits(sizes):
    """Размеры не зависят друг от друга, поэтому на каждом — своя страница, а в ней оба языка по очереди."""
    for size, touch in sizes:
        for lang in ("ru", "en"):
            ctx, pg = _go(size, lang=lang, touch=touch, reduced=True)
            try:
                bad = pg.evaluate(_FIT, lang)
                assert not bad, (size, lang, len(bad), bad[:8])
                assert not pg.errors, (size, lang, pg.errors[:3])
            finally:
                ctx.close()


def test_render_windows_fit_phones():
    """Телефоны от самого узкого до большого, RU и EN: окно целиком на одном экране во всех состояниях — десять функций карты, все страницы
    книги, семь вопросов, десять карточек, закрытый контур; английское окно — без русских слов."""
    _fits((((320, 568), True), ((360, 640), True), ((390, 844), True)))


def test_render_windows_fit_low_phones():
    """FR-SITE367: телефон вместе с панелями браузера. На 360 × 560 кнопка «Индекса ИИ-зрелости» уходила под край листа, кружки «Рентгена»
    слипались, а стопка карточек лежала на строке «Нужен человек?» — проверка знала только полные экраны телефонов."""
    _fits((((360, 560), True), ((375, 548), True), ((390, 620), True)))


def test_render_windows_fit_tablets_and_laptops():
    """То же — планшет стоя, небольшой ноутбук и невысокое окно браузера."""
    _fits((((820, 1180), True), ((1024, 768), False), ((1366, 650), False)))


def test_render_windows_fit_computers():
    """То же — обычный компьютер, большой экран и небольшое окно браузера (FR-SITE345: в окне 800×600 листы прокручивались на 6–28 px)."""
    _fits((((1440, 900), False), ((2560, 1440), False), ((800, 600), False)))


def test_render_windows_are_ready_at_once_without_motion():
    """Движение выключено в системе: всё на местах сразу — карта видна целиком, книга раскрыта на «Как есть → Как будет», карточка ждёт
    решения; ничего не крутится и само не меняется, страница книги сменяется без листа в воздухе."""
    ctx, pg = _go((1440, 900), reduced=True)
    try:
        want = {"hero": "() => document.querySelectorAll('.mt .on .mt-d > *').length === 4", "maturity": "() => document.querySelectorAll('.dq-a button').length === 3 && !document.querySelector('.dl line.on')",
                "mapping": "() => document.querySelector('.xr').style.getPropertyValue('--x') === '100.00%'", "playbook": "() => !document.querySelector('.bk.shut') && !!document.querySelector('.bk-l > .bk-p.a') && !!document.querySelector('.bk-r > .bk-p.t')",
                "deploy": "() => document.querySelectorAll('.nc:not(.gh)').length === 4"}
        for k in PAGES:
            pg.evaluate(_OPEN, k); pg.wait_for_timeout(150)
            r = pg.evaluate("""() => { const p = document.querySelector('.lm-p:not([hidden])'), G = getComputedStyle;
                return { id: p.dataset.lm, dim: [...p.querySelectorAll('.lm-lead, .lm-o, .lm-b, .lm-h .l')].filter(e => G(e).opacity !== '1' || /[( ][1-9]/.test(G(e).clipPath)).length,
                         run: p.getAnimations({ subtree: true }).filter(a => a.playState === 'running').length }; }""")
            assert r["id"] == k and r["dim"] == 0 and r["run"] == 0, r
            assert pg.evaluate(want[k]), k
            if k == "playbook":
                pg.click(".bk-b.n")
                assert pg.evaluate("() => !document.querySelector('.bk-f') && !!document.querySelector('.bk-l > .bk-p.m') && !!document.querySelector('.bk-r > .bk-p.j')")
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_methodology_lights_up_and_leads_to_the_steps():
    """FR-SITE356. Свет идёт по линии: сразу после открытия горит не всё, через три с лишним секунды — все четыре вещи, слова и линии между
    ними. Нажал на шаг — его окно. Строка под кнопкой первого экрана нажимается вся, на компьютере и на телефоне."""
    for size, touch in (((1440, 900), False), ((390, 844), True)):
        ctx, pg = _go(size, lang="en", touch=touch)
        try:
            r = pg.evaluate("""() => { const L = document.querySelector('#hero .hero-b .link'), a = L.getBoundingClientRect(), b = document.querySelector('#hero .hero-b .btn').getBoundingClientRect();
                return { under: a.top >= b.bottom, mid: Math.abs(a.left + a.width / 2 - b.left - b.width / 2), h: a.height,
                         hit: [[.5, .5], [.04, .1], [.96, .9]].every(([x, y]) => document.elementFromPoint(a.left + a.width * x, a.top + a.height * y).closest('.link') === L) }; }""")
            assert r["under"] and r["mid"] < 1.5 and r["h"] >= 40 and r["hit"], (size, r)
            link = pg.locator("#hero .hero-b .link"); link.tap() if touch else link.click()
            pg.wait_for_timeout(350)
            on = "() => document.querySelectorAll('.mt .on').length"
            assert pg.evaluate(on) < 4, "сначала горит не всё"
            pg.wait_for_function("() => document.querySelectorAll('.mt .on').length === 4", timeout=6000); pg.wait_for_timeout(1000)
            r = pg.evaluate("""() => { const G = getComputedStyle, L = [...document.querySelectorAll('.mt li')], B = e => e.getBoundingClientRect();
                return { op: L.every(l => G(l.querySelector('.mt-d')).opacity === '1' && G(l.querySelector('small')).opacity === '1'), line: L.slice(1).every(l => G(l, '::after').transform === 'none'),
                         row: L.map(l => [Math.round(B(l).left), Math.round(B(l).top)]) }; }""")
            assert r["op"] and r["line"], (size, r)
            x, y = {a for a, _ in r["row"]}, {b for _, b in r["row"]}
            assert (len(x), len(y)) == ((1, 4) if touch else (4, 1)), ("телефон — одна под другой, компьютер — в ряд", r["row"])
            step = pg.locator('.mt [data-more="playbook"]'); step.tap() if touch else step.click()
            pg.wait_for_timeout(300)
            assert pg.evaluate(_ST)["id"] == "playbook"
            assert not pg.errors, pg.errors[:3]
        finally:
            ctx.close()


def test_render_things_in_the_windows_work():
    """FR-SITE344: вещи окон — настоящие, а не картинки. Диагностика: семь ответов — индекс, уровень и совет по самому слабому направлению,
    «Ещё раз» — с начала. Рентген: луч едет за клавишами и мышью. Функция, выбранная на экране, — и в карте, и в книге, и на первой карточке.
    «Утвердить» — карточка ушла, под ней следующая; значок — сразу нужная."""
    ctx, pg = _go((1440, 900), reduced=True, hash_="#maturity")
    try:
        pg.evaluate("() => document.querySelector('.pbx-pick [data-v=\"3\"]').click()")
        pg.evaluate(_OPEN, "maturity"); pg.wait_for_timeout(80)
        # индекс растёт с ответами (FR-SITE378): первое «Да» — 14 из 100, а не сразу «100 · AI-Native» из одного ответа
        seen = []
        for a in (2, 1, 0, 1, 2, 1, 0):   # 7 из 14 — ровно середина; слабее всего — инфраструктура
            pg.evaluate("a => document.querySelectorAll('.dq-a button')[a].click()", a); pg.wait_for_timeout(25)
            seen.append(int(pg.evaluate("() => document.querySelector('.dl-c b').textContent")))
        assert seen == [14, 21, 21, 29, 43, 50, 50], seen
        r = pg.evaluate("() => ({ n: document.querySelector('.dl-c b').textContent, l: document.querySelector('.dl-c span').textContent, tip: document.querySelector('.dq p').textContent, on: document.querySelectorAll('.dl line.on').length, b: document.querySelectorAll('.dq-a button').length })")
        assert r["n"] == "50" and r["l"] == "AI-Driven" and r["tip"].replace("\xa0", " ") == "Начните с инфраструктуры" and r["on"] == 51 and r["b"] == 1, r
        pg.evaluate("() => document.querySelector('.dq-a button').click()"); pg.wait_for_timeout(40)
        assert pg.evaluate("() => document.querySelectorAll('.dq-a button').length === 3 && document.querySelector('.dl-c b').textContent === '0'")
        # рентген
        pg.evaluate(_OPEN, "mapping"); pg.wait_for_timeout(80)
        x = lambda: float(pg.evaluate("() => parseFloat(document.querySelector('.xr').style.getPropertyValue('--x'))"))
        pg.evaluate("() => document.querySelector('.xr-k').focus({ preventScroll: true })"); assert x() == 100
        pg.keyboard.press("ArrowLeft"); assert abs(x() - 94) < 0.1 and pg.evaluate(_ST)["id"] == "mapping", "стрелки двигают луч, а не окна"
        b = pg.evaluate("() => { const r = document.querySelector('.xr').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        pg.mouse.move(b[0] + b[2] * 0.6, b[1] + b[3] / 2); pg.mouse.down(); pg.mouse.move(b[0] + b[2] * 0.2, b[1] + b[3] / 2, steps=4); pg.mouse.up()
        assert abs(x() - 20) < 1.5 and pg.evaluate("() => document.querySelector('.xr-k').getAttribute('aria-valuenow')") in ("19", "20", "21"), x()
        steps = pg.evaluate("() => [...document.querySelectorAll('.xr .ln b')].map(b => b.textContent.replace(/\\s+/g, ' '))")
        # книга и карточка — той же функции
        pg.evaluate(_OPEN, "playbook"); pg.wait_for_timeout(80)
        r = pg.evaluate("() => ({ c: document.querySelector('[data-v=\"book\"] .nt-i button[aria-pressed=\"true\"]').getAttribute('aria-label'), a: [...document.querySelectorAll('.bk-p.a .ln b')].map(b => b.textContent.replace(/\\s+/g, ' ')), t: document.querySelectorAll('.bk-p.t .ln li:not(.ln-b)').length, me: document.querySelector('.pbx-pick .pk-b span').textContent.trim() })")
        assert r["a"] == steps and len(steps) >= 4 and r["t"] >= 3 and r["c"].lower() == r["me"].lower(), (steps, r)
        pg.evaluate(_OPEN, "deploy"); pg.wait_for_timeout(80)
        at = lambda: pg.evaluate("() => [[...document.querySelectorAll('[data-v=notes] .nt-i button')].findIndex(b => b.getAttribute('aria-pressed') === 'true'), document.querySelector('.nc[data-k=\"0\"]')._i, document.querySelectorAll('.nc:not(.gh)').length]")
        assert at() == [3, 3, 4], at()
        pg.click(".nc[data-k=\"0\"]:not(.gh) .nc-a"); pg.wait_for_timeout(80)
        assert at() == [4, 4, 4], ("утвердили — следующая", at())
        pg.evaluate("() => document.querySelectorAll('[data-v=notes] .nt-i button')[9].click()"); assert at() == [9, 9, 4], at()
        assert pg.evaluate("() => !document.querySelector('.nc[data-k=\"0\"]:not(.gh)').inert && document.querySelector('.nc[data-k=\"1\"]').inert"), "под фокус попадает только верхняя карточка"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_things_show_themselves():
    """Пока вещь не трогали, она показывает себя сама: луч проходит по рассказу и открывает карту; первая карточка утверждается (книга — в test_render_book_turns_its_pages_itself)."""
    ctx, pg = _go((1440, 900))
    try:
        pg.evaluate(_OPEN, "mapping")
        pg.wait_for_function("() => document.querySelector('.xr').style.getPropertyValue('--x') === '100.00%'", timeout=9000)
        pg.evaluate(_OPEN, "deploy"); a = pg.evaluate("() => document.querySelector('.nc[data-k=\"0\"]:not(.gh)')._i")
        pg.wait_for_function("a => document.querySelector('.nc[data-k=\"0\"]:not(.gh)')._i === (a + 1) % 10", arg=a, timeout=9000)
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


# ---------------------------------------------------------------- книга плейбука (FR-SITE350)
_BK = """() => { const B = document.querySelector('.bk'), k = [...B.querySelectorAll('.bk-l > .bk-p, .bk-r > .bk-p')].map(e => [...e.classList].filter(c => !['bk-p', 'sl', 'sr'].includes(c)).join('')).join('|');
    return [document.querySelector('#lm').hidden ? 'закрыто' : document.querySelector('#lm .lm-p:not([hidden])').dataset.lm, [...document.querySelectorAll('[data-v=book] .nt-i button')].findIndex(b => b.getAttribute('aria-pressed') === 'true'),
            k, B.classList.contains('shut'), B.querySelectorAll('.bk-f').length]; }"""


def _book_page(pg, f, k, ms=6000):
    """Дождаться, пока книга ляжет на страницу k функции f."""
    pg.wait_for_function("([f, k]) => { const r = (" + _BK + ")(); return r[1] === f && r[2] === k && !r[4]; }", arg=[f, k], timeout=ms)


def test_render_book_turns_its_pages_itself():
    """Компьютер: книга лежит закрытой, открывается сама, показывает «как есть → как будет», перелистывает на «архитектуру | инструкцию» и
    дальше — к следующей функции (владелец 29.12: «чтобы листалась анимация»). Тронули — сама больше не листается."""
    ctx, pg = _go((1440, 900), hash_="#playbook")
    try:
        pg.locator("#playbook .cta-s [data-more]").click(); pg.wait_for_timeout(250)
        assert pg.evaluate(_BK) == ["playbook", 0, "c", True, 0], pg.evaluate(_BK)
        _book_page(pg, 0, "a|t"); _book_page(pg, 0, "m|j", 8000); _book_page(pg, 1, "cl|cr", 9500)
        # пока лист в воздухе, под ним уже лежит страница, которую он откроет: пустого места нет ни в одном кадре
        pg.wait_for_function("() => !!document.querySelector('.bk-f')", timeout=5000)
        assert pg.evaluate("() => [...document.querySelectorAll('.bk-l, .bk-r')].every(e => e.children.length === 1)")
        _book_page(pg, 1, "a|t")
        pg.click(".bk-b.p"); _book_page(pg, 1, "cl|cr"); pg.wait_for_timeout(3000)
        assert pg.evaluate(_BK)[:3] == ["playbook", 1, "cl|cr"], "тронули — дальше только рука"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_book_goes_where_you_point():
    """Компьютер: страницу листает нажатие на неё и стрелки (фокус в книге), быстрые нажатия не теряются; значок ведёт к своей функции —
    титул, потом её «как есть → как будет»; без фокуса в книге ← → листают окна; Esc закрывает."""
    ctx, pg = _go((1440, 900), lang="en", hash_="#playbook")
    try:
        pg.locator("#playbook .cta-s [data-more]").click(); pg.wait_for_timeout(300)
        pg.click(".bk-b.n"); _book_page(pg, 0, "a|t")
        pg.keyboard.press("ArrowRight"); _book_page(pg, 0, "m|j"); pg.keyboard.press("ArrowLeft"); _book_page(pg, 0, "a|t")
        for _ in range(4):
            pg.evaluate("() => document.querySelector('.bk-b.n').click()"); pg.wait_for_timeout(80)
        _book_page(pg, 1, "m|j", 9000)
        pg.click("[data-v=book] .nt-i button:nth-child(9)"); _book_page(pg, 8, "a|t", 9000)
        pg.click("[data-v=book] .nt-i button:nth-child(2)"); _book_page(pg, 1, "a|t", 9000)
        pg.evaluate("() => document.querySelector('#lm-s').focus()"); pg.keyboard.press("ArrowRight"); pg.wait_for_timeout(200)
        assert pg.evaluate(_ST)["id"] == "deploy"
        pg.keyboard.press("Escape"); pg.wait_for_timeout(420)
        assert pg.evaluate(_ST)["shut"] and not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_book_on_a_phone_is_turned_with_a_finger():
    """Телефон: страница одна; тап и смахивание влево — дальше, вправо — назад; смахнули мимо книги — соседнее окно; потянули книгу вниз —
    лист закрылся, как и за любое другое место."""
    ctx, pg = _go((390, 844), touch=True, hash_="#playbook")
    try:
        cdp = ctx.new_cdp_session(pg)

        def swipe(a, b, n=6):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": a[0], "y": a[1]}]})
            for i in range(1, n + 1):
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": a[0] + (b[0] - a[0]) * i / n, "y": a[1] + (b[1] - a[1]) * i / n}]})
                pg.wait_for_timeout(16)
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        pg.locator("#playbook .cta-v [data-more]").tap(); pg.wait_for_timeout(600)
        b = pg.locator(".bk").bounding_box()
        x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
        at = pg.evaluate(_BK)[2]
        order = ["c", "a", "t", "m", "j"]
        assert at in order[:2], at
        swipe((x + 80, y), (x - 70, y + 4)); k = order.index(at) + 1; _book_page(pg, 0, order[k])
        pg.touchscreen.tap(x + 60, y); _book_page(pg, 0, order[k + 1])
        swipe((x - 70, y), (x + 80, y)); _book_page(pg, 0, order[k]); pg.wait_for_timeout(200)
        swipe((300, b["y"] - 50), (100, b["y"] - 50)); pg.wait_for_timeout(300)
        assert pg.evaluate(_ST)["id"] == "deploy", "мимо книги — соседнее окно"
        swipe((100, b["y"] - 50), (300, b["y"] - 50)); pg.wait_for_timeout(500)
        assert pg.evaluate(_ST)["id"] == "playbook"
        swipe((x, y), (x, y + 300)); pg.wait_for_timeout(500)
        assert pg.evaluate(_ST)["shut"], "вниз — лист закрылся"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


if __name__ == "__main__":
    n = skipped = 0
    for name, fn in sorted(globals().items(), key=lambda kv: (kv[0].startswith("test_render"), kv[0])):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
            except S.Skip as e:
                skipped += 1
                print("skip", name + ":", e)
                continue
            print("ok  ", name)
            n += 1
    print("\nВсе тесты окон пройдены:", n, "(пропущено: %d)" % skipped if skipped else "")

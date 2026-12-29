#!/usr/bin/env python3
"""Окна «Узнать больше» (FR-SITE338, ред. FR-SITE344) и «только Нейроний» в них (FR-SITE339).

Владелец 26.12: «на каждом блоке кнопка будет про узнать больше об этом и будет открываться типа всплывающее окно которое можно
листать и это все шикарно дорого выглядит… и потом быстро и выйти можно и в сплывающем окне кнопка пройти диагностику или там еще что
сделать о чем написано и мы не будем для нейрония клод кода и тд выводить, только для нейрония типа Готовые к работе ИИ-сотрудники».
29.12: «ну тут много всего - это так себе, мы же за минимализм, надо просто чтобы все потрясающе было но в то же время оптимально удобно
краисво и дорого» и «они не такие здорове прямоугольники - у тебя много лишнего путсоты… проверяй все качественно». Поэтому окно — один
экран: заголовок, одна фраза, одна вещь, одна кнопка; без прокрутки, без наездов и без полупустых карточек на всех размерах.

Запуск: python3 tests/test_more.py (зависимостей нет; проверки в Chromium — если есть Playwright).
"""
import os
import re
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_ROOT, os.path.join(_ROOT, "tests")]
import test_site as S  # noqa: E402

PAGES = ["hero", "maturity", "mapping", "playbook", "deploy", "support", "pricing"]


def _win():
    h = S._html()
    return h[h.index("<!-- page:more:start -->"):h.index("<!-- page:more:end -->")]


def _part(a, b):
    h = S._html()
    return h[h.index(a):h.index(b)]


def _pages():
    w = re.sub(r"<!--.*?-->", " ", _win(), flags=re.S)
    p = {m.group(1): m.group(0) for m in re.finditer(r'<article class="lm-p" data-lm="(\w+)" hidden>.*?</article>', w, re.S)}
    assert list(p) == PAGES, list(p)
    return p


def test_one_window_with_a_page_for_each_block():
    """Одно окно, страница на блок. Минимализм (FR-SITE344): на странице ровно три части — заголовок в две строки и не больше одной фразы,
    одна вещь, одна кнопка действия с короткой припиской; разделов, подзаголовков и списков под вещью нет. Стрелка ведёт к соседнему окну;
    у первого экрана пять слов — пять окон. Кейсы, вопросы и финал — без окна: поиск кейсов и так открывается окном, в вопросах —
    ответы, финал — сама кнопка."""
    w = _win()
    assert w.count('id="lm"') == 1 and 'role="dialog" aria-modal="true" aria-labelledby="lm-h-hero"' in w
    assert re.search(r'<button type="button" class="lm-x" id="lm-x" aria-label="Закрыть" data-i18n-aria="\w+"', w), "крестик — с подписью"
    pages = _pages()
    go = {
        "hero": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Начать ИИ-трансформацию"),
        "maturity": ('https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/"', "Пройти диагностику"),
        "mapping": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Разобрать первый процесс"),
        "playbook": ('?pkg=interview&amp;lang=ru" data-entry="interview"', "Получить плейбук"),
        "deploy": ('href="https://neuronium.ai/" target="_blank" rel="noopener"', "Открыть Нейроний"),
        "support": ('href="https://neuronium.ai/" target="_blank" rel="noopener"', "Открыть Нейроний"),
        "pricing": ('id="lm-go" href="https://strategy.andre.technology/?pkg=strategy&amp;emp=10&amp;lang=ru"', "Начать ИИ-трансформацию")}
    nxt = {"maturity": ["mapping"], "mapping": ["playbook"], "playbook": ["deploy"], "deploy": ["support"], "support": ["pricing"],
           "pricing": [], "hero": PAGES[1:6]}
    thing = {"hero": "path", "maturity": "dial", "mapping": "xray", "playbook": "book", "deploy": "notes", "support": "letter", "pricing": "price"}
    for k, s in pages.items():
        assert re.findall(r'<div class="(lm-[tob])"', s) == ["lm-t", "lm-o", "lm-b"], (k, "заголовок, вещь, кнопка — и всё")
        assert s.count('class="lm-lead"') == (0 if k in ("hero", "pricing") else 1), (k, "фраза — одна; где вещь говорит сама — ни одной")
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
    assert re.findall(r"^    (\w+): function \(el", js, re.M) == list(thing.values()), "вещей — семь, лишних нет"
    assert "var LMO = ['hero', 'maturity', 'mapping', 'playbook', 'deploy', 'support', 'pricing'];" in js, "← → листают окна по порядку экранов"


def test_window_texts_have_english_and_follow_the_owner():
    """Каждый текст окна — на двух языках, лишних ключей нет. Слова владельца: только Нейроний, «Готовые к работе ИИ-сотрудники»; на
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
    js = _part("/* page:more-js:start */", "/* page:more-js:end */")
    both = w + en + re.sub(r"/\*.*?\*/", " ", js, flags=re.S)
    for gone in ("Claude", "Codex", "n8n", "ChatGPT", "WhatsApp", "152-ФЗ", "защищённ", "под ключ", "ИИ-коуч", "IKEA", "ИКЕА", "…", "своим ключом", "own key", "own AI key"):
        assert gone not in both, gone
    # цены — только из сеток: разовая — PB_TIERS главной, месячная — NR_PACKS (FR-SITE343); в тексте окон чисел-цен нет
    assert not re.search(r"\$\s?\d", w + en), "цены в окне ставит скрипт"
    assert "PB_TIERS" in S._html() and "S = pbPrice(n), P = NR_PACKS[LM.pk]" in js and "S ? big(S) : TXT[L].req" in js and "big(P[1])" in js
    # предлог и тире не висят на краю строки
    for t in re.findall(r'data-i18n="lm\.[\w.]+">(.*?)</(?:p|b|span|h3|h2|small)>', w, re.S):
        assert " — " not in t, ("перед тире — неразрывный пробел", t[:80])


def test_window_words_are_the_same_in_both_languages():
    """Слова вещей (LMT) — на двух языках одинаковые по составу: семь вопросов диагностики, у каждого три ответа; у каждой из десяти функций
    (PBX) — одно сообщение ИИ-сотрудника: что сделал и что спрашивает; три письма, где правок всё меньше (3 → 1 → 0). Объём работы
    переведён в людей: 160 часов — человек на месяц. Английский — без кириллицы. Проверяется сам код страницы в Node."""
    import json
    import shutil
    import subprocess
    if not shutil.which("node"):
        S._skip("нет node")
    js = _part("/* page:more-js:start */", "/* page:more-js:end */")
    code = ("var grp = String, plural = function (n, f) { var a = n % 10, b = n % 100; return f[a === 1 && b !== 11 ? 0 : a > 1 && a < 5 && (b < 12 || b > 14) ? 1 : 2]; };\n" +
            js[js.index("  var LMT = {"):js.index("  /* «ИИ-что-то» не рвётся")] +
            "console.log(JSON.stringify(LMT, function (k, v) { return typeof v === 'function' ? [300, 500, 1000, 3000, 5000, 10000].map(v) : v; }));")
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    t = json.loads(r.stdout)

    def shape(v):
        return {k: shape(x) for k, x in sorted(v.items())} if isinstance(v, dict) else [shape(x) for x in v] if isinstance(v, list) else 0
    assert shape(t["ru"]) == shape(t["en"]), "состав языков разошёлся"
    assert not re.search(r"[А-Яа-яЁё]", json.dumps(t["en"], ensure_ascii=False)), "английский — без кириллицы"
    for L in ("ru", "en"):
        T = t[L]
        assert len(T["q"]) == len(T["acc"]) == 7 and len(T["ans"]) == 3 and all(q.endswith("?") and len(q) <= 48 for q in T["q"]), L
        # сообщение — «сделал. Спросил?»: карточка делит его по последней точке
        assert len(T["ms"]) == 10 and all(re.match(r"^.+[^.]\. [^.?]+\?$", m) and len(m) <= 56 and len(a) <= 10 for m, a in T["ms"]), L
        assert [sum(isinstance(p, list) for p in x) for x in T["lts"]] == [3, 1, 0] and len(T["fix"]) == 3 and len(T["seat"]) == 2, L
    assert t["ru"]["eq"] == [x + " на месяц" for x in ("2 человека", "3 человека", "6 человек", "19 человек", "31 человек", "63 человека")], t["ru"]["eq"]
    assert t["en"]["eq"][0] == "2 people for a month" and t["ru"]["cr"][0] == "300 кредитов" and t["en"]["cr"][0] == "300 credits"
    assert len(re.findall(r"\{ k: '\w+', ic: 'fa-|^      \{ k: ", S._html(), re.M)) in (0, 10)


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
        for k in ("ArrowRight",) * 6 + ("ArrowLeft",) * 8:
            pg.keyboard.press(k); pg.wait_for_timeout(60); seen.append(st()["id"])
        assert seen == PAGES[3:] + ["pricing"] * 2 + PAGES[5::-1] + ["hero"] * 2, seen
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


def test_render_pricing_window_shares_the_size_with_the_card():
    """Окно цен (FR-SITE343): размер компании в окне и в рамке цен — один, разовая сумма и адрес кнопки те же; от 250 — «По договору» и
    заявка поверх окна; столбики меняют только месячную сумму и подпись: сколько кредитов и сколько это людей."""
    ctx, pg = _go((1440, 900), reduced=True, hash_="#pricing")
    try:
        pg.locator("#pricing .cta-s [data-more]").click(); pg.wait_for_timeout(300)
        q = """v => { const T = s => { const c = document.querySelector(s).cloneNode(true); c.querySelectorAll('.th, br').forEach(e => e.replaceWith(' ')); return c.textContent.replace(/\\s+/g, ' ').trim(); }; if (v) document.querySelector('.lm input[name="lm-emp"][value="' + v + '"]').click(); const g = document.querySelector('#lm-go');
            return [T('.pc-1 .pc-n'), T('.pc-m .pc-n'), g.getAttribute('href'), document.querySelector('#pb-go').getAttribute('href'), document.querySelector('#emp-s input:checked').value, T('#lm-go'), T('.pc-m .pc-l'), document.querySelectorAll('.vb label.on').length]; }"""
        for v, price in (("100", "$500"), ("249", "$1 000"), ("250", "По договору"), ("10", "$100")):
            r = pg.evaluate(q, v)
            assert r[0] == price and r[1] == "$59" and r[2] == r[3] and r[4] == v, r
            assert ("pkg=strategy&emp=" + v in r[2]) == (v != "250") and (r[5] == "Связаться") == (v == "250"), r
        packs = pg.evaluate("n => [...Array(n).keys()].map(i => { document.querySelectorAll('.lm input[name=\"lm-pk\"]')[i].click(); return (" + q + ")(''); })", 6)
        assert [p[1] for p in packs] == ["$59", "$99", "$190", "$290", "$490", "$990"] and [p[7] for p in packs] == [1, 2, 3, 4, 5, 6], packs
        assert all(p[0] == "$100" for p in packs), "разовая сумма от объёма работы не зависит"
        assert packs[0][6] == "300 кредитов ≈ 2 человека на месяц Доступ — для одного руководителя", packs[0]
        assert packs[5][6] == "10 000 кредитов ≈ 63 человека на месяц Доступ — для команды до 10 человек", packs[5]
        # заявка от 250 сотрудников — поверх окна, Esc закрывает сначала её
        over = "s => { const b = document.querySelector(s).getBoundingClientRect(); return !!document.elementFromPoint(b.x + b.width / 2, b.y + 24).closest(s); }"
        pg.evaluate(q, "250"); pg.evaluate("() => document.querySelector('#lm-go').click()"); pg.wait_for_timeout(300)
        assert pg.evaluate(over, "#lead .modal"), "заявка — поверх окна"
        pg.keyboard.press("Escape"); pg.wait_for_timeout(250)
        assert pg.evaluate("() => document.querySelector('#lead').hidden && !document.querySelector('#lm').hidden")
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
        swipe((90, 180), (320, 190)); pg.wait_for_timeout(300)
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
# не наезжает на другой и не лежит под крестиком; кнопка действия — в одну строку и на виду; белые карточки заполнены, а не полупустые
_FIT = r"""async lang => { const Q = (q, r) => [...(r || document).querySelectorAll(q)], B = e => e.getBoundingClientRect(), bad = [], open = %s, zz = ms => new Promise(f => setTimeout(f, ms));
  const look = (tag, root, sc, xx) => { const S = Q(sc)[0], s = B(S), P = Q(root)[0], x = B(Q(xx)[0]), T = [], say = t => bad.push(tag + ': ' + t), D = S.scrollHeight - S.clientHeight;
    if (D > 1) say('прокрутка ' + D); if (S.scrollWidth > S.clientWidth + 1) say('вширь ' + (S.scrollWidth - S.clientWidth)); if (s.left < -0.5 || s.right > innerWidth + 0.5) say('лист за экраном');
    const tw = document.createTreeWalker(P, NodeFilter.SHOW_TEXT);
    while (tw.nextNode()) { const t = tw.currentNode, e = t.parentElement, v = t.data.trim(); if (!v) continue;
      if (lang === 'en' && /[А-Яа-яЁё]/.test(v)) say('кириллица ' + v.slice(0, 20));
      if (getComputedStyle(e).visibility === 'hidden' || e.closest('.gh, [hidden], .bk-f > .bk-c, .xr-t, .lm-nx') || (e.closest('small') && !e.closest('.on')) || (e.closest('.nc') && e.closest('.nc').dataset.k !== '0')) continue;
      const m = e.closest('.bk-m'); if (m && getComputedStyle(m).opacity === '0') continue;   /* телефон: вторая страница книги ждёт под первой */
      const g = document.createRange(); g.selectNodeContents(t); for (const q of g.getClientRects()) if (q.width > 1 && q.height > 1) T.push([v.slice(0, 22), q]); }
    T.forEach(([t, q]) => { if (q.right > s.right - 6 || q.left < s.left + 6 || q.bottom > s.bottom - 6) say('край «' + t + '»');
      if (Math.min(q.right, x.right) - Math.max(q.left, x.left) > 1 && Math.min(q.bottom, x.bottom) - Math.max(q.top, x.top) > 1) say('под крестиком «' + t + '»'); });
    T.forEach(([a, p], i) => T.slice(i + 1).forEach(([b, q]) => { const ix = Math.min(p.right, q.right) - Math.max(p.left, q.left), iy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
      if (a !== b && ix > 2 && iy > Math.min(p.height, q.height) * 0.45) say('наезд «' + a + '» / «' + b + '»'); }));
    Q('.lm-h .l, .tkx-h .l, .btn [data-i18n], .bk-t button, .pc-u, .pc-n, .szs span, .lt-t button, .dq-a button, .nc-h > span:last-child', P).forEach(e => { if (!B(e).width) return; const g = document.createRange(); g.selectNodeContents(e);
      if (g.getBoundingClientRect().height > parseFloat(getComputedStyle(e).fontSize) * 1.9 * B(S).width / S.offsetWidth) say('в две строки «' + e.textContent.trim().slice(0, 20) + '»'); });
    const I = Q('.nt-i', P)[0]; if (I && B(I).height) Q('.nc:not(.gh)', P).forEach(c => { if (+getComputedStyle(c).opacity > 0 && B(c).bottom > B(I).top - 3) say('значки под карточкой'); });
    const b = B(Q('.btn', P)[0]); if (b.bottom > s.bottom - 6 || b.top < s.top) say('кнопка не на виду'); if (B(Q(xx)[0]).width < 34) say('крестик мелкий');
    /* строка — ровно над кнопкой, а не по центру листа: справа от кнопки на телефоне стрелка (владелец 29.12: «подпись над кнопкой»); там же — не шире кнопки */
    Q('.lm-n, .tkx-m', P).forEach(e => { const g = document.createRange(); g.selectNodeContents(e); const q = g.getBoundingClientRect(), d = (q.left + q.right - b.left - b.right) / 2;
      if (Math.abs(d) > 1.5) say('строка не над кнопкой: ' + Math.round(d)); if (S.clientWidth < 640 && q.width > b.width + 1) say('строка шире кнопки'); });
    /* полупустых карточек нет: содержимое занимает не меньше половины высоты белого листа (остальное — поля) и двух третей ширины */
    Q('.nc[data-k="0"], .lt-p:not(.gh):not(.off), .bk-r, .bk:not(.one-p) .bk-l', P).forEach(c => { const q = B(c); let l = 1e9, r = -1e9, t = 1e9, d = -1e9; const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
      const add = z => { l = Math.min(l, z.left); r = Math.max(r, z.right); t = Math.min(t, z.top); d = Math.max(d, z.bottom); };
      while (w.nextNode()) if (w.currentNode.data.trim()) { const g = document.createRange(); g.selectNodeContents(w.currentNode); [...g.getClientRects()].forEach(add); } Q('.nc-a, .rg-a', c).forEach(e => add(B(e)));
      if ((d - t) / q.height < 0.5 || (r - l) / q.width < 0.5) say('пусто в .' + c.className.split(' ').join('.') + ' ' + Math.round((d - t) / q.height * 100) + '×' + Math.round((r - l) / q.width * 100)); }); };
  for (const id of ['hero', 'maturity', 'mapping', 'playbook', 'deploy', 'support', 'pricing']) for (const f of ['mapping', 'playbook'].includes(id) ? [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] : [0]) {
    if (f || id === 'mapping' || id === 'playbook') { Q('#lm-x')[0].click(); await zz(95); Q('.pbx-pick button[data-i="' + f + '"]')[0].click(); }   /* функция окна — та, что на экране; закрытие возвращает историю не сразу */
    open(id); await zz(id === 'hero' ? 60 : 25); const root = '#lm .lm-p[data-lm="' + id + '"]', L = t => look(id + (f || '') + (t || ''), root, '#lm-s', '#lm-x'), P = Q(root)[0]; if (P.hidden) { bad.push(id + ' не открылось'); continue; } L();
    if (id === 'maturity') { for (let i = 0; i < 7; i++) { Q('.dq-a button', P)[i %% 3].click(); await zz(6); L(' вопрос ' + (i + 2)); } if (Q('.dq-a button', P).length !== 1) bad.push('итога нет'); }
    if (id === 'playbook' && Q('.bk-t button', P).length) { Q('.bk-t button', P)[1].click(); await zz(6); L(' как будет'); }
    if (id === 'deploy') for (let k = 1; k < 10; k++) { Q('.nt-i button', P)[k].click(); L(' карточка ' + k); }
    if (id === 'support') for (let k = 1; k < 3; k++) { Q('.lt-t button', P)[k].click(); await zz(6); L(' письмо ' + k); }
    if (id === 'pricing') for (const v of ['100', '249', '250']) for (const k of [2, 5]) { Q('input[name="lm-emp"][value="' + v + '"]', P)[0].click(); Q('input[name="lm-pk"]', P)[k].click(); await zz(6); L(' ' + v + '/' + k); }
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
    """Телефоны от самого узкого до большого, RU и EN: окно целиком на одном экране во всех состояниях — десять функций карты и книги, семь
    вопросов, десять карточек, три письма, все цены, закрытый контур; английское окно — без русских слов."""
    _fits((((320, 568), True), ((360, 640), True), ((390, 844), True)))


def test_render_windows_fit_tablets_and_laptops():
    """То же — планшет стоя, небольшой ноутбук и невысокое окно браузера."""
    _fits((((820, 1180), True), ((1024, 768), False), ((1366, 650), False)))


def test_render_windows_fit_computers():
    """То же — обычный компьютер, большой экран и небольшое окно браузера (FR-SITE345: в окне 800×600 листы прокручивались на 6–28 px)."""
    _fits((((1440, 900), False), ((2560, 1440), False), ((800, 600), False)))


def test_render_windows_are_ready_at_once_without_motion():
    """Движение выключено в системе: всё на местах сразу — карта видна целиком, книга раскрыта, в письме все правки, карточка ждёт решения;
    ничего не крутится и само не меняется."""
    ctx, pg = _go((1440, 900), reduced=True)
    try:
        want = {"hero": "() => document.querySelectorAll('.pt .on').length === 1", "maturity": "() => document.querySelectorAll('.dq-a button').length === 3 && !document.querySelector('.dl line.on')",
                "mapping": "() => document.querySelector('.xr').style.getPropertyValue('--x') === '100.00%'", "playbook": "() => !document.querySelector('.bk').classList.contains('shut')",
                "deploy": "() => document.querySelectorAll('.nc:not(.gh)').length === 4", "support": "() => document.querySelectorAll('.lt-p:not(.gh) ins').length === 3 && document.querySelectorAll('.lt-p:not(.gh) ins.on').length === 3",
                "pricing": "() => document.querySelector('.pc-1 .pc-n').textContent.length > 2"}
        for k in PAGES:
            pg.evaluate(_OPEN, k); pg.wait_for_timeout(150)
            r = pg.evaluate("""() => { const p = document.querySelector('.lm-p:not([hidden])'), G = getComputedStyle;
                return { id: p.dataset.lm, dim: [...p.querySelectorAll('.lm-lead, .lm-o, .lm-b, .lm-h .l')].filter(e => G(e).opacity !== '1' || /[( ][1-9]/.test(G(e).clipPath)).length,
                         run: p.getAnimations({ subtree: true }).filter(a => a.playState === 'running').length }; }""")
            assert r["id"] == k and r["dim"] == 0 and r["run"] == 0, r
            assert pg.evaluate(want[k]), k
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_things_in_the_windows_work():
    """FR-SITE344: вещи окон — настоящие, а не картинки. Диагностика: семь ответов — индекс, уровень и совет по самому слабому направлению,
    «Ещё раз» — с начала. Рентген: луч едет за клавишами и мышью. Функция, выбранная на экране, — и в карте, и в книге, и на первой карточке.
    «Утвердить» — карточка ушла, под ней следующая; значок — сразу нужная."""
    ctx, pg = _go((1440, 900), reduced=True, hash_="#maturity")
    try:
        pg.evaluate("() => document.querySelector('.pbx-pick button[data-i=\"3\"]').click()")
        pg.evaluate(_OPEN, "maturity"); pg.wait_for_timeout(80)
        for a in (2, 1, 0, 1, 2, 1, 0):   # 7 из 14 — ровно середина; слабее всего — инфраструктура
            pg.evaluate("a => document.querySelectorAll('.dq-a button')[a].click()", a); pg.wait_for_timeout(25)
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
        r = pg.evaluate("() => ({ c: document.querySelector('.bk-c').textContent, a: [...document.querySelectorAll('.bk-m[data-m=\"a\"] .ln b')].map(b => b.textContent.replace(/\\s+/g, ' ')), t: document.querySelectorAll('.bk-m[data-m=\"t\"] .ln li:not(.ln-b)').length, me: document.querySelector('.pbx-pick button[data-i=\"3\"]').textContent.trim() })")
        assert r["a"] == steps and len(steps) >= 4 and r["t"] >= 3 and r["c"].lower() == r["me"].lower(), (steps, r)
        pg.evaluate(_OPEN, "deploy"); pg.wait_for_timeout(80)
        at = lambda: pg.evaluate("() => [[...document.querySelectorAll('.nt-i button')].findIndex(b => b.getAttribute('aria-pressed') === 'true'), document.querySelector('.nc[data-k=\"0\"]')._i, document.querySelectorAll('.nc:not(.gh)').length]")
        assert at() == [3, 3, 4], at()
        pg.click(".nc[data-k=\"0\"]:not(.gh) .nc-a"); pg.wait_for_timeout(80)
        assert at() == [4, 4, 4], ("утвердили — следующая", at())
        pg.evaluate("() => document.querySelectorAll('.nt-i button')[9].click()"); assert at() == [9, 9, 4], at()
        assert pg.evaluate("() => !document.querySelector('.nc[data-k=\"0\"]:not(.gh)').inert && document.querySelector('.nc[data-k=\"1\"]').inert"), "под фокус попадает только верхняя карточка"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_things_show_themselves():
    """Пока вещь не трогали, она показывает себя сама: луч проходит по рассказу и открывает карту; книга открывается; первая карточка
    утверждается; письма сменяют друг друга — три правки, одна, ни одной; лист растёт вместе с правками."""
    ctx, pg = _go((1440, 900))
    try:
        pg.evaluate(_OPEN, "mapping")
        pg.wait_for_function("() => document.querySelector('.xr').style.getPropertyValue('--x') === '100.00%'", timeout=9000)
        pg.evaluate(_OPEN, "playbook"); pg.wait_for_function("() => !document.querySelector('.bk').classList.contains('shut')", timeout=4000)
        pg.evaluate(_OPEN, "deploy"); a = pg.evaluate("() => document.querySelector('.nc[data-k=\"0\"]:not(.gh)')._i")
        pg.wait_for_function("a => document.querySelector('.nc[data-k=\"0\"]:not(.gh)')._i === (a + 1) % 10", arg=a, timeout=9000)
        pg.evaluate(_OPEN, "support"); pg.wait_for_timeout(700)
        h0 = pg.evaluate("() => document.querySelector('.lt-p:not(.gh)').offsetHeight")
        for k, n in enumerate((3, 1, 0)):
            pg.wait_for_function("""a => { const b = document.querySelectorAll('.lt-t button')[a[0]], p = document.querySelector('.lt-p:not(.off):not(.gh)');
                return b && p && b.getAttribute('aria-pressed') === 'true' && p.querySelectorAll('ins').length === a[1] && p.querySelectorAll('ins.on').length === a[1]; }""", arg=[k, n], timeout=12000)
            if k == 0:
                pg.wait_for_function("h => document.querySelector('.lt-p:not(.off):not(.gh)').offsetHeight > h + 30", arg=h0, timeout=3000)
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

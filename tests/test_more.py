#!/usr/bin/env python3
"""Окна «Узнать больше» (FR-SITE338) и «только Нейроний» в них (FR-SITE339).

Владелец 26.12: «на каждом блоке кнопка будет про узнать больше об этом и будет открываться типа всплывающее окно которое можно
листать и это все шикарно дорого выглядит… и потом быстро и выйти можно и в сплывающем окне кнопка пройти диагностику или там еще что
сделать о чем написано и мы не будем для нейрония клод кода и тд выводить, только для нейрония типа Готовые к работе ИИ-сотрудники».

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
    """Одно окно, страница на блок: крупный рисунок, заголовок в две строки, короткий рассказ и одна кнопка действия — о том, о чём
    написано. Со страницы пути можно перейти к следующему шагу; у первого экрана все пять шагов — плитками. Кейсы, вопросы и финал — без
    окна: поиск кейсов и так открывается окном, в вопросах — ответы, финал — сама кнопка."""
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
    for k, s in pages.items():
        bar = s[s.index('<div class="lm-b">'):]
        assert s.count('class="btn"') == 1 and bar.count("<a ") == 1 and go[k][0] in bar, (k, "кнопка действия — одна, внизу окна")
        assert re.sub(r"<[^>]+>", "", bar[bar.index("<a "):]).strip() == go[k][1], k
        assert s.count('<h2 class="lm-h" id="lm-h-%s"' % k) == 1, k
        assert re.search(r'<h2 class="lm-h"[^>]*>(.*?)</h2>', s, re.S).group(1).count('class="l') == 2, (k, "заголовок — две строки")
        assert re.findall(r'data-more="(\w+)"', s) == nxt[k], (k, re.findall(r'data-more="(\w+)"', s))
        words = len(re.sub(r"<[^>]+>", " ", s).split())
        assert words <= 140, (k, words, "коротко: минимализм")


def test_window_texts_have_english_and_follow_the_owner():
    """Каждый текст окна — на двух языках, лишних ключей нет. Слова владельца: только Нейроний, «Готовые к работе ИИ-сотрудники»; на
    блоке диагностики нет «бесплатно» («free убери с того блока»); цены Нейрония, чужих платформ, WhatsApp, 152-ФЗ и выдуманных
    результатов нет; первый процесс и диагностика — бесплатно, платёж — один."""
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
    for gone in ("Claude", "Codex", "n8n", "ChatGPT", "WhatsApp", "152-ФЗ", "защищённ", "под ключ", "ИИ-коуч", "IKEA", "ИКЕА", "…"):
        assert gone not in both, gone
    # цены — только из сетки главной (PB_TIERS), в тексте окон чисел-цен нет: Нейроний — без цены
    assert not re.search(r"\$\s?\d", w + en), "цены в окне ставит скрипт"
    assert "PB_TIERS" in S._html() and "pbPrice(p[0])" in js and "money(S, L)" in js
    # предлог и тире не висят на краю строки
    for t in re.findall(r'data-i18n="lm\.[\w.]+">(.*?)</(?:p|b|span|h3|h2)>', w, re.S):
        assert " — " not in t, ("перед тире — неразрывный пробел", t[:80])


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
    """Пока окно открыто, колесо, палец и клавиши экраны не листают. Выход — крестик, Esc, нажатие мимо, «назад» браузера, на телефоне —
    смахнуть вниз. Рамка фокуса не выходит из окна, после закрытия — на кнопке, которой его открыли."""
    h, js = S._html(), _part("/* page:more-js:start */", "/* page:more-js:end */")
    assert h.count("state.tkOpen || state.lmOpen || state.mwOpen") == 3
    for r in ("history.pushState({ lm: 1 }, '')", "window.addEventListener('popstate'", "if (e.key === 'Escape') { e.preventDefault(); lmClose(); return; }",
              "if (e.target === lm && lmDn === lm) lmClose();", "$('#lm-x').addEventListener('click', function () { lmClose(); });",
              "if (!state.lmOpen || state.leadOpen || state.tkOpen) return;", "LM.el.focus({ preventScroll: true });"):
        assert r in js, r
    css = _part("/* page:more-css:start */", "/* page:more-css:end */")
    assert "position: fixed; inset: 0; z-index: 95;" in css and ".tkx { z-index: 96; }" in css, "закрытый контур и заявка — поверх окна"
    assert "@media (prefers-reduced-motion: reduce) {\n    .lm .rv, .lm-lead { opacity: 1; transform: none; }" in css


# ---------------------------------------------------------------- в браузере
_OPEN = """id => { const b = document.createElement('button'); b.setAttribute('data-more', id); document.querySelector('#cv').appendChild(b);
    b.click(); b.remove(); }"""
_ST = """() => { const l = document.querySelector('#lm'), s = document.querySelector('#lm-s'), p = document.querySelector('.lm-p:not([hidden])');
    return { shut: l.hidden, id: p && p.dataset.lm, y: Math.round(s.scrollTop), on: document.querySelector('.slide.on').id,
             foc: document.activeElement.getAttribute('data-more') || document.activeElement.id, url: location.href }; }"""


def _go(size, lang="ru", touch=False, hash_="", reduced=False):
    e = S._env()
    ctx, pg = e["C"].new_page(e["browser"], size, lang=lang, touch=touch, reduced=reduced)
    pg.goto(e["base"] + "/?lang=" + lang + hash_, wait_until="load")
    pg.wait_for_function("() => document.fonts.status === 'loaded'", timeout=8000)
    pg.wait_for_timeout(900)
    return ctx, pg


def test_render_window_opens_scrolls_and_closes_on_a_computer():
    """Компьютер: кнопка блока открывает своё окно; колесо и стрелки листают его, экран стоит; Esc, крестик, нажатие мимо и «назад»
    закрывают; «Дальше» открывает соседнее окно с начала; Tab не выходит из окна; после закрытия экраны листаются."""
    ctx, pg = _go((1440, 900), hash_="#maturity")
    try:
        st, btn, url = lambda: pg.evaluate(_ST), pg.locator("#maturity .cta-s [data-more]"), pg.url
        btn.click(); pg.wait_for_timeout(400)
        s = st(); assert not s["shut"] and s["id"] == "maturity" and s["foc"] == "lm-s", s
        pg.mouse.move(700, 500); pg.mouse.wheel(0, 500); pg.wait_for_timeout(400)
        s = st(); assert s["y"] > 300 and s["on"] == "maturity", s
        pg.mouse.wheel(0, 9000); pg.wait_for_timeout(300); pg.mouse.wheel(0, 900); pg.keyboard.press("ArrowDown"); pg.wait_for_timeout(500)
        s = st(); assert s["on"] == "maturity" and not s["shut"], s
        pg.keyboard.press("Escape"); pg.wait_for_timeout(420)
        s = st(); assert s["shut"] and s["foc"] == "maturity" and s["url"] == url, s
        for close in (lambda: pg.click("#lm-x"), lambda: pg.mouse.click(60, 450), lambda: pg.go_back()):
            btn.click(); pg.wait_for_timeout(350); assert not st()["shut"]
            close(); pg.wait_for_timeout(420)
            s = st(); assert s["shut"] and s["on"] == "maturity" and s["url"] == url, s
        btn.click(); pg.wait_for_timeout(350)
        pg.evaluate("() => document.querySelector('.lm-p[data-lm=\"maturity\"] .lm-nx').click()"); pg.wait_for_timeout(350)
        s = st(); assert s["id"] == "mapping" and s["y"] == 0, s
        for _ in range(12):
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
    """Окно цен: размер компании в окне и в рамке цен — один, цена и адрес кнопки те же; от 250 — «По договору» и заявка поверх окна;
    закрытый контур открывается поверх, Esc закрывает сначала его."""
    ctx, pg = _go((1440, 900), hash_="#pricing")
    try:
        pg.locator("#pricing .cta-s [data-more]").click(); pg.wait_for_timeout(500)
        q = """v => { document.querySelector('.tt input[value="' + v + '"]').click(); const g = document.querySelector('#lm-go');
            return [document.querySelector('#lm-pr').textContent.replace(/\\s/g, ' '), g.getAttribute('href'), document.querySelector('#pb-go').getAttribute('href'),
                    document.querySelector('#emp-s input:checked').value]; }"""
        for v, price in (("100", "$500"), ("249", "$1 000"), ("250", "По договору"), ("10", "$100")):
            r = pg.evaluate(q, v)
            assert r[0].startswith(price) and r[1] == r[2] and r[3] == v, r
            assert ("pkg=strategy&emp=" + v in r[1]) == (v != "250"), r
        over = "s => { const b = document.querySelector(s).getBoundingClientRect(); return !!document.elementFromPoint(b.x + b.width / 2, b.y + 24).closest(s); }"
        pg.evaluate("() => document.querySelector('.lm-p[data-lm=\"pricing\"] [data-tk-open]').click()"); pg.wait_for_timeout(300)
        assert pg.evaluate("() => !!document.elementFromPoint(720, 450).closest('#tkx')"), "закрытый контур — поверх окна"
        pg.keyboard.press("Escape"); pg.wait_for_timeout(250)
        assert pg.evaluate("() => document.querySelector('#tkx').hidden && !document.querySelector('#lm').hidden"), "Esc закрыл верхнее"
        pg.evaluate(q, "250"); pg.evaluate("() => document.querySelector('#lm-go').click()"); pg.wait_for_timeout(300)
        assert pg.evaluate(over, "#lead .modal"), "заявка — поверх окна"
        pg.keyboard.press("Escape"); pg.wait_for_timeout(250)
        assert pg.evaluate("() => document.querySelector('#lead').hidden && !document.querySelector('#lm').hidden")
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


def test_render_window_on_a_phone_is_a_sheet():
    """Телефон: лист снизу; палец листает его, экран стоит; потянул вниз от начала — закрылся, чуть потянул — вернулся; тап над листом и
    крестик закрывают; «Узнать больше» у цен — в строке цены."""
    ctx, pg = _go((390, 844), touch=True, hash_="#mapping")
    try:
        st, cdp = lambda: pg.evaluate(_ST), ctx.new_cdp_session(pg)

        def swipe(y0, y1, ms=160, n=8):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 200, "y": y0}]})
            for i in range(1, n + 1):
                cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 200, "y": y0 + (y1 - y0) * i / n}]})
                pg.wait_for_timeout(ms / n)
            cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        pg.locator("#mapping .cta-v [data-more]").tap(); pg.wait_for_timeout(650)
        assert not st()["shut"]
        swipe(600, 250); pg.wait_for_timeout(600)
        s = st(); assert s["y"] > 150 and s["on"] == "mapping" and not s["shut"], s
        pg.evaluate("() => { document.querySelector('#lm-s').scrollTop = 0; }"); pg.wait_for_timeout(150)
        swipe(260, 300, 400); pg.wait_for_timeout(450)
        assert not st()["shut"], "чуть потянул — вернулось"
        swipe(200, 520); pg.wait_for_timeout(450)
        s = st(); assert s["shut"] and s["on"] == "mapping", s
        for close in (lambda: pg.touchscreen.tap(200, 12), lambda: pg.locator("#lm-x").tap()):
            pg.locator("#mapping .cta-v [data-more]").tap(); pg.wait_for_timeout(650); assert not st()["shut"]
            close(); pg.wait_for_timeout(450)
            s = st(); assert s["shut"] and s["on"] == "mapping", s
        pg.wait_for_timeout(500); swipe(500, 250); pg.wait_for_timeout(1300)
        assert st()["on"] == "playbook", "после закрытия экраны листаются"
        assert not pg.errors, pg.errors[:3]
    finally:
        ctx.close()


_FIT = r"""lang => { const Q = (q, r) => [...(r || document).querySelectorAll(q)], bad = [], w = document.querySelector('#lm-w'), s = document.querySelector('#lm-s');
  const open = %s, R = e => e.getBoundingClientRect(), W = innerWidth, H = innerHeight;
  for (const id of ['hero', 'maturity', 'mapping', 'playbook', 'deploy', 'support', 'pricing']) for (const f of id === 'mapping' || id === 'playbook' ? [0, 1, 3, 4, 8, 9] : [0]) {
    if (f || id === 'mapping' || id === 'playbook') document.querySelector('.pbx-pick button[data-i="' + f + '"]').click();
    open(id); const P = document.querySelector('.lm-p:not([hidden])'), wr = R(w), n = [], k = wr.width / w.offsetWidth, say = t => bad.push(id + f + ' ' + t);
    if (P.dataset.lm !== id) say('открылось другое'); if (s.scrollWidth > s.clientWidth + 1) say('вширь ' + s.scrollWidth + '>' + s.clientWidth);
    if (wr.left < -0.5 || wr.right > W + 0.5) say('лист за экраном');
    const b = Q('.lm-b .btn', P)[0], l = Q('[data-i18n]', b)[0]; if (R(l).height > parseFloat(getComputedStyle(l).fontSize) * 2.1 * k) say('кнопка в две строки');
    if (R(document.querySelector('#lm-x')).width < 34) say('крестик мелкий');
    const tw = document.createTreeWalker(P, NodeFilter.SHOW_TEXT); let t;
    while ((t = tw.nextNode())) { const v = t.nodeValue.trim(), e = t.parentElement; if (!v || !R(e).width) continue; if (lang === 'en' && /[А-Яа-яЁё]/.test(v)) say('кириллица ' + v.slice(0, 20));
      if (e.closest('.cr, .bk, .p-cr')) continue; const g = document.createRange(); g.selectNodeContents(t); const r = g.getBoundingClientRect(), c = R(e.closest('.lm-c, .tt label, li, .lm-b, .lm-w'));
      if (r.left < c.left - 1 || r.right > c.right + 1) say('за рамкой «' + v.slice(0, 22) + '»'); }
    Q('.xc', P).forEach(x => { const c = x.querySelector('b'); if (!c.offsetWidth) return; const g = document.createRange(); g.selectNodeContents(c); const r = g.getBoundingClientRect(), q = R(x);
      if (q.right - r.right < 1.5 * k || q.bottom - r.bottom < 2 * k) say('подпись карточки «' + c.textContent + '»'); });
  } return [...new Set(bad)]; }""" % _OPEN


def test_render_windows_fit_every_size():
    """Телефон, планшет, ноутбук, компьютер, RU и EN: ничего не шире окна, заголовки и кнопки не переносятся лишний раз, подписи карточек
    схем не выходят за рамки — у разных функций; английское окно — без русских слов."""
    for size, touch in (((320, 568), True), ((390, 844), True), ((820, 1180), True), ((1024, 768), False), ((1440, 900), False), ((2560, 1440), False)):
        for lang in ("ru", "en"):
            ctx, pg = _go(size, lang=lang, touch=touch)
            try:
                bad = pg.evaluate(_FIT, lang)
                assert not bad, (size, lang, bad[:6])
                assert not pg.errors, (size, lang, pg.errors[:3])
            finally:
                ctx.close()


def test_render_windows_are_ready_at_once_without_motion():
    """Движение выключено в системе: всё на местах сразу — «рентген» показывает готовую карту (общее правило укорачивает анимацию, но не её
    задержку: первую секунду карта была бы пустой), разделы не ждут прокрутки, шкала стоит на числе."""
    ctx, pg = _go((1440, 900), reduced=True)
    try:
        for k in PAGES:
            pg.evaluate(_OPEN, k); pg.wait_for_timeout(120)
            r = pg.evaluate("""() => { const p = document.querySelector('.lm-p:not([hidden])'), G = getComputedStyle, m = p.querySelector('.xr-m');
                return { id: p.dataset.lm, dim: [...p.querySelectorAll('.rv, .lm-lead, .lm-h .l')].filter(e => G(e).opacity !== '1' || /[( ][1-9]/.test(G(e).clipPath)).length,
                         map: !m || (G(m).clipPath === 'none' && m.querySelectorAll('.xc').length > 10), run: p.getAnimations({ subtree: true }).filter(a => a.playState === 'running').length }; }""")
            assert r["id"] == k and r["dim"] == 0 and r["map"] and r["run"] == 0, r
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

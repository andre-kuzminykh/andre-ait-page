# -*- coding: utf-8 -*-
"""Цены главной (цены v4: FR-SITE152…156, NFR-SITE114…119) и лендинга ИИ-стратегии (FR-SITE113…119) в Chromium.

Строковые тесты (tests/test_site.py, tests/test_strategy.py) видят разметку и код, но не то, что получается в браузере. Здесь
это меряется по факту — компьютер и телефон, по-русски и по-английски; в консоли нет ошибок, страница не уезжает вбок, слайд
(экран) не листается внутри и не срезается; на телефоне (уже 768 px) слайд цен главной и экран тарифов лендинга листаются внутри —
текст не мельче 12 px (координатор 29.11).

Главная и лендинг — ред. 9–9.1 (владелец 29.11): одна цена «Andre AI + Нейроний» и дополнение «Внедрение экспертом», числа — из
partners/program.json:
  * карточка: цена в месяц по числу сотрудников на языке страницы, без лишних центов, три строки и «Начать бесплатно» — вход в продукт
    по контракту (FR-SITE155, FR-SITE168, tools/entry_check.py: home_expected);
  * ползунок — 37 шагов, по умолчанию 10; стрелки ходят по шагам, End — 1000; поле числа над ним округляет вверх до шага (15 → 20,
    120 → 150, 7 → 7, 1001 → 1000 и выделено «больше 1000 — напишите нам»); цена пакетов и адреса — по числу (slider_check);
  * EN | RU переписывает суммы и адреса; на телефоне ползунок, кнопки и «больше 1000» — не ниже 44px;
  * лендинг: экран не срезается, на 1440×900 и больше — без прокрутки внутри.

Внешние шрифты и значки по умолчанию закрыты, как в песочнице (JetBrains Mono обычно стоит в системе); с --net они идут через
прокси окружения, как у посетителя, — так делаются снимки.

    python3 tools/pricing_check.py                        → «PRICING OK»
    python3 tools/pricing_check.py --net --shots DIR      # и снимки состояний
    python3 tools/pricing_check.py --table                # цены позиций (главная и лендинг — одни) по-русски и по-английски
    python3 tools/pricing_check.py --fit [--net]          → «FIT OK»: только подгонка цены главной (FR-SITE149) —
                                                            1440, 1280, 1024, 390, RU и EN, с уменьшением движения и без
"""
import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tg_miniapp_check import serve  # noqa: E402 — тот же тихий локальный сервер
import build_strategy as B  # noqa: E402 — сетка и формулы ценовой политики
import build_partners as BP  # noqa: E402 — цены v4 главной: partners/program.json (FR-SITE152)
import entry_check as EC  # noqa: E402 — адреса входа в продукт с главной (FR-SITE155)

VIEWPORTS = [(1440, 900), (1024, 768), (390, 844)]
PHONE_W = 600            # уже — телефонная вёрстка: там всё, что нажимают, не ниже 44px
IGNORED_ERR = ("fonts.googleapis", "fonts.gstatic", "cdnjs", "i.ibb.co", "ERR_", "Failed to load resource")
TXT = {
    # прежняя кнопка «Начать бесплатно — 1 процесс» (заголовок лендинга «Start free / Начните бесплатно» — не она)
    "ru": {"free": ("— 1 процесс", "— 1 process")},
    "en": {"free": ("— 1 process", "— 1 процесс")},
}


def norm(s):
    """Сравниваем текст без пробелов: разряды на главной — узкие промежутки-span, на лендинге — неразрывный пробел."""
    return re.sub(r"\s+", "", (s or "").replace(u"‑", "-"))


def table():
    """Цены позиций (главная и лендинг — одни, из partners/program.json) — для отчёта владельцу."""
    for lang in ("ru", "en"):
        print("\n%s: %s" % (lang.upper(), " · ".join("%s %s" % (k, v) for k, v in home_expected(lang).items())))


# главная и лендинг (ред. 9–9.1, FR-SITE173…176): одна цена «Andre AI + Нейроний» — внутри ползунок «Сотрудников в компании» и поле
# числа; дополнение «Внедрение экспертом» (только информация)
MAIN = r"""() => {
  const sl = document.querySelector('#pricing'), fr = sl.querySelector('.frame');
  const vis = el => el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const box = el => { const b = el.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
  const side = (box) => { const de = document.documentElement, ov = getComputedStyle(de).overflowX + getComputedStyle(document.body).overflowX;
    return (!/hidden|clip/.test(ov) && de.scrollWidth > de.clientWidth + 1) || box.scrollWidth > box.clientWidth + 1; };
  const r = sl.querySelector('#emp-r'), n = sl.querySelector('#emp-n');
  return {
    side: side(fr), frameOver: fr.scrollHeight - fr.clientHeight, on: sl.classList.contains('on'),
    scale: ((window.__cv && window.__cv.k) || 1) * (parseFloat(sl.querySelector('.frame > .inner').style.zoom) || 1),
    cards: [...sl.querySelectorAll('.tier')].map(c => ({ key: c.getAttribute('data-pkg'),
      price: c.querySelector('.pr-row').innerText.replace(/\s+/g, ' ').trim(),
      go: c.querySelector('.t-go').innerText.replace(/\s+/g, ' ').trim(), href: c.querySelector('.t-go').getAttribute('href'),
      lines: c.querySelectorAll('.t-li li').length, size: box(c) })),
    range: [r.min, r.max, r.value, r.getAttribute('aria-valuetext')], n: n.value,
    text: sl.innerText,
    over: [...sl.querySelectorAll('.pr-row, .t-li li, .emp-l, .addon-pr, .t-go')].filter(e => vis(e) && e.scrollWidth > e.clientWidth + 1).length,
    spill: [...sl.querySelectorAll('.tier')].filter(c => { const b = c.getBoundingClientRect();
      return [...c.querySelectorAll('.pr-row, .t-li, .t-go, .emp, .pr-free')].filter(vis).some(e => { const q = e.getBoundingClientRect(); return q.left < b.left - 1 || q.right > b.right + 1; }); }).length,
    taps: [...sl.querySelectorAll('.tier .t-go, #emp-r, .emp-more')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height)),
    // FR-SITE161: надпись кнопки пакета — внутри отступов кнопки (центрированное переполнение уходит в обе стороны)
    goOut: [...sl.querySelectorAll('.tier .t-go')].filter(a => a.getClientRects().length).map(a => { const cs = getComputedStyle(a), q = a.getBoundingClientRect(), ks = [...a.children].map(k => k.getBoundingClientRect()); return [a.dataset.pick, Math.min(Math.min(...ks.map(k => k.left)) - q.left - parseFloat(cs.paddingLeft), q.right - parseFloat(cs.paddingRight) - Math.max(...ks.map(k => k.right)))]; }).filter(x => x[1] < -1.5),
  };
}"""


def home_expected(lang, employees=None):
    """Цена в месяц (ред. 9) — по числу сотрудников из program.json (ступень или шаг между ступенями)."""
    prog = BP.load_program()
    n = employees or prog["team"]["default_employees"]
    step = next(x for x in prog["team"]["steps"] if x["employees"] == n)
    return {k: BP.money(step["price"], lang) for k in B.POSITIONS}


# лендинг ИИ-стратегии: экран «Тарифы» (ред. 9) — тот же ползунок, та же цена и то же дополнение, что на главной
STRAT = r"""() => {
  const sc = document.querySelector('#pricing'), w = sc.querySelector(':scope > .wrap');
  const s = sc.getBoundingClientRect(), wb = w.getBoundingClientRect();
  const box = el => { const b = el.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
  const side = (box) => { const de = document.documentElement, ov = getComputedStyle(de).overflowX + getComputedStyle(document.body).overflowX;
    return (!/hidden|clip/.test(ov) && de.scrollWidth > de.clientWidth + 1) || box.scrollWidth > box.clientWidth + 1; };
  const r = sc.querySelector('#emp-r'), n = sc.querySelector('#emp-n');
  return {
    side: side(sc), scale: parseFloat(w.style.zoom) || 1, clipped: wb.top < s.top - 1 || wb.bottom > s.bottom + 1, on: sc.classList.contains('active'),
    scrolls: getComputedStyle(sc).overflowY === 'auto' && sc.scrollHeight > sc.clientHeight,
    cards: [...sc.querySelectorAll('.pk')].map(c => ({ key: c.getAttribute('data-pkg'),
      price: c.querySelector('.pk-price').innerText.replace(/\s+/g, ' ').trim(),
      go: c.querySelector('.pk-go').innerText.replace(/\s+/g, ' ').trim(), href: c.querySelector('.pk-go').getAttribute('href'),
      lines: c.querySelectorAll('.pk-li li').length, size: box(c) })),
    range: [r.min, r.max, r.value, r.getAttribute('aria-valuetext')], n: n.value,
    text: sc.innerText,
    over: [...sc.querySelectorAll('.pk-price, .pk-name, .addon-pr, .emp-l, .pk-go')].filter(e => e.scrollWidth > e.clientWidth + 1).length,
    spill: 0,
    goOut: [...sc.querySelectorAll('.pk-go')].filter(a => a.getClientRects().length).map(a => { const cs = getComputedStyle(a), q = a.getBoundingClientRect(),
      z = parseFloat(w.style.zoom) || 1, ks = [...a.children].map(k => k.getBoundingClientRect());
      return [a.dataset.pick, Math.min(Math.min(...ks.map(k => k.left)) - q.left - parseFloat(cs.paddingLeft) * z,
      q.right - parseFloat(cs.paddingRight) * z - Math.max(...ks.map(k => k.right)))]; }).filter(x => x[1] < -1.5),
    taps: [...sc.querySelectorAll('.pk-go, #emp-r, .emp-more')].map(e => Math.round(e.getBoundingClientRect().height)),
  };
}"""


def slider_check(pg, lang, probe, expected_href):
    """Ред. 8, FR-SITE173: ползунок — 37 шагов, по умолчанию 10; стрелки ходят по шагам (10 → 20 → 10 → 9), End — 1000; поле числа над ним
    округляет вверх до шага (15 → 20, 120 → 150, 7 → 7, 1001 → 1000 и выделено «больше 1000»); цена пакетов и адреса — по числу."""
    problems, prog = [], BP.load_program()
    steps = [x["employees"] for x in prog["team"]["steps"]]
    s = pg.evaluate(probe)
    if s["range"] != ["0", str(len(steps) - 1), str(steps.index(prog["team"]["default_employees"])), "10"] or s["n"] != "10":
        problems.append("ползунок %s, число %s — не 37 шагов с 10" % (s["range"], s["n"]))
    pg.focus("#emp-r")
    path = []
    for k in ("ArrowRight", "ArrowLeft", "ArrowLeft", "End"):
        pg.keyboard.press(k)
        path.append(pg.evaluate("document.querySelector('#emp-n').value"))
    if path != ["20", "10", "9", "1000"]:
        problems.append("ползунок стрелками идёт %s, а не 20 → 10 → 9 → 1000" % path)
    s = pg.evaluate(probe)
    want = home_expected(lang, 1000)
    for c in s["cards"]:
        if norm(want[c["key"]]) not in norm(c["price"]) or "employees=1000&" not in c["href"]:
            problems.append("на 1000 сотрудниках %s — цена %r, адрес %r" % (c["key"], c["price"], c["href"]))
    for typed, got in (("15", "20"), ("120", "150"), ("7", "7"), ("1001", "1000"), ("0", "1000"), ("abc", "1000")):
        pg.click("#emp-n")
        pg.fill("#emp-n", typed)
        pg.press("#emp-n", "Enter")
        n = pg.evaluate("[document.querySelector('#emp-n').value, document.querySelector('[data-more]').classList.contains('on'), "
                        "document.querySelector('#emp-r').getAttribute('aria-valuetext')]")
        if n[0] != got or n[2] != got:
            problems.append("в поле числа %r → %s (ползунок %s), а не %s" % (typed, n[0], n[2], got))
        if typed == "1001" and not n[1]:
            problems.append("1001 — «больше 1000 — напишите нам» не выделено")
    pg.click("#emp-n")
    pg.fill("#emp-n", "10")
    pg.press("#emp-n", "Enter")
    return problems


def same(a, b):
    return len(a) == len(b) and all(abs(x - y) <= 1 for p, q in zip(a, b) for x, y in zip(p, q))


class Check:
    def __init__(self, browser, base, net, shots):
        self.b, self.base, self.net, self.shots, self.problems = browser, base, net, shots, []

    def bad(self, msg):
        self.problems.append(msg)
        print("  !!", msg)

    def page(self, w, h):
        ctx = self.b.new_context(viewport={"width": w, "height": h})
        ctx.route("**/*", lambda r: r.continue_() if (self.net or r.request.url.startswith("http://127.0.0.1")) else r.abort())
        pg = ctx.new_page()
        pg._errs, pg._leads = [], []

        # заявки FormSubmit не уходят наружу: тело запоминаем и отвечаем «принято»
        def lead(route):
            if route.request.method == "POST":
                pg._leads.append(json.loads(route.request.post_data or "{}"))
            route.fulfill(status=200, content_type="application/json", body='{"success":"true"}')
        ctx.route("https://formsubmit.co/**", lead)
        pg.on("console", lambda m: m.type == "error" and pg._errs.append(m.text))
        pg.on("pageerror", lambda e: pg._errs.append(str(e)))
        return ctx, pg

    def shot(self, pg, name):
        if self.shots:
            os.makedirs(self.shots, exist_ok=True)
            pg.screenshot(path=os.path.join(self.shots, name + ".png"))

    def common(self, tag, pg, s, w):
        errs = [e for e in pg._errs if not any(k in e for k in IGNORED_ERR)]
        if errs:
            self.bad("%s: ошибки в консоли: %s" % (tag, errs[:3]))
        if s["side"]:
            self.bad("%s: страница уезжает вбок или блок цен выходит за окно" % tag)
        if w < PHONE_W:
            # 44px — в пикселях вёрстки; на телефоне уже эталонного (390) холст ужат целиком, и
            # на экране кнопки пропорционально меньше — это не правка цен, а масштаб всей страницы
            css = [round(x / s["scale"]) for x in s["taps"]]
            if min(css) < 44:
                self.bad("%s: на телефоне кнопка или ползунок ниже 44px: %s" % (tag, css))
            elif min(s["taps"]) < 44:
                print("  ·· %s: окно меньше эталонного, всё ужато ×%.2f — на экране %dpx" % (tag, s["scale"], min(s["taps"])))

    def compare_home(self, tag, s, lang):
        """Карточка против program.json: цена в месяц по числу сотрудников, вход в продукт, три строки, кнопка."""
        want = home_expected(lang)
        keys = [c["key"] for c in s["cards"]]
        if keys != list(EC.HOME_POSITIONS):
            self.bad("%s: пакеты %s, а не %s" % (tag, keys, list(EC.HOME_POSITIONS)))
        for card in s["cards"]:
            m = want.get(card["key"])
            if not m or norm(m) not in norm(card["price"]):
                self.bad("%s: %s — цена %r, а по program.json %s" % (tag, card["key"], card["price"], m))
            href = EC.home_expected(card["key"], lang)
            if card["href"] != href:
                self.bad("%s: %s ведёт на %r, а не %r" % (tag, card["key"], card["href"], href))
            if card["lines"] != 3 or not card["go"]:
                self.bad("%s: у %s строк %d, кнопка %r" % (tag, card["key"], card["lines"], card["go"]))
        if "₽" in s["text"] or any(x in s["text"] for x in TXT[lang]["free"]):
            self.bad("%s: в блоке цен рубли или «Начать бесплатно — 1 процесс»" % tag)
        if re.search(r"[€$]\s?\d+[.,]00\b", s["text"]):
            self.bad("%s: лишние центы у целой суммы: %s" % (tag, re.findall(r"[€$]\s?\d+[.,]00\b", s["text"])[:3]))
        if s["over"] or s.get("spill"):
            self.bad("%s: строка цены вылезает за карточку (%d / %d)" % (tag, s["over"], s.get("spill", 0)))
        if s.get("goOut"):
            self.bad("%s: надпись кнопки заходит за отступ: %s" % (tag, s["goOut"]))

    def main(self, w, h, lang):
        tag = "главная %s %dx%d" % (lang, w, h)
        ctx, pg = self.page(w, h)
        pg.goto(self.base + "/index.html?lang=%s#pricing" % lang, wait_until="load")
        pg.wait_for_timeout(2600)
        s0 = pg.evaluate(MAIN)
        self.shot(pg, "main-%s-%dx%d-1-positions" % (lang, w, h))
        self.compare_home(tag, s0, lang)
        if not s0["on"]:
            self.bad("%s: слайд цен не открылся" % tag)
        if s0["frameOver"] > 0 and w >= 768:   # телефон: слайд листается внутри (текст не мельче 12 px)
            self.bad("%s: слайд листается внутри на %dpx" % (tag, s0["frameOver"]))
        # язык: EN | RU переписывает суммы и адреса, карточки не меняют размер
        other = "en" if lang == "ru" else "ru"
        for to in (other, lang):
            pg.click('.lang [data-lang="%s"]' % to)
            pg.wait_for_timeout(300)
            s1 = pg.evaluate(MAIN)
            self.compare_home("%s → %s" % (tag, to), s1, to)
        if not same([c["size"] for c in s1["cards"]], [c["size"] for c in s0["cards"]]):
            self.bad("%s: после смены языка карточки поменяли размер" % tag)
        # ред. 8, FR-SITE173: ползунок и поле числа
        for p in slider_check(pg, lang, MAIN, EC.home_expected):
            self.bad("%s: %s" % (tag, p))
        self.shot(pg, "main-%s-%dx%d-2-employees" % (lang, w, h))
        self.common(tag, pg, s0, w)
        ctx.close()
        print("  ok %-28s %s" % (tag, " · ".join(c["price"] for c in s0["cards"])))

    # ── лендинг ИИ-стратегии ─────────────────────────────────────────────
    def strategy(self, w, h, lang):
        """FR-SITE162 (ред. 8): лендинг ИИ-стратегии — те же пакеты, ползунок, суммы и адреса, что на главной."""
        tag = "ИИ-стратегия %s %dx%d" % (lang, w, h)
        ctx, pg = self.page(w, h)
        pg.goto(self.base + ("/ai-strategy/ru/" if lang == "ru" else "/ai-strategy/"), wait_until="load")
        pg.wait_for_timeout(800)
        pg.evaluate("document.querySelector('[data-go=\"pricing\"]').click()")
        pg.wait_for_timeout(1500)
        s0 = pg.evaluate(STRAT)
        self.shot(pg, "strategy-%s-%dx%d-1-positions" % (lang, w, h))
        self.compare_home(tag, s0, lang)
        if s0["clipped"] and not s0["scrolls"]:   # экран тарифов не ужимается — выше окна листается внутри (координатор 29.11)
            self.bad("%s: экран срезает содержимое" % tag)
        if s0["scrolls"] and w >= 1440 and h >= 900:   # владелец лендинга: «не листать, только по блокам» — на 1440×900 без прокрутки
            self.bad("%s: экран тарифов листается внутри" % tag)
        # ред. 8, FR-SITE173: ползунок и поле числа — те же, что на главной
        for p in slider_check(pg, lang, STRAT, EC.home_expected):
            self.bad("%s: %s" % (tag, p))
        self.shot(pg, "strategy-%s-%dx%d-2-employees" % (lang, w, h))
        s1 = pg.evaluate(STRAT)
        if not same([c["size"] for c in s1["cards"]], [c["size"] for c in s0["cards"]]):
            self.bad("%s: пакеты поменяли размер" % tag)
        self.common(tag, pg, s0, w)
        ctx.close()
        print("  ok %-28s %s" % (tag, " · ".join(c["price"] for c in s0["cards"])))


# ── FR-SITE149 (ред. NFR-SITE103, NFR-SITE116): подгонка цены главной — детерминированная и всегда внутри карточки ──
# Подгонку (fitPricing → shrink) меряют сразу после смены кегля. При prefers-reduced-motion общее правило сайта давало каждому
# элементу переход в 1 мс по всем свойствам, замер видел прежнюю раскладку, и подгонки чередовали «влезло» / «вылезло». Проверка (цены
# v4): после загрузки шрифтов, с раскрытой таблицей уровней и после смены языка цена, строка под ней и строки состава не выходят за
# карточку, слайд не листается, а повторная подгонка (как при смене размера окна) ничего не меняет — с уменьшением движения и без.
FIT_SIZES = [(1440, 900), (1280, 800), (1024, 768), (390, 844)]
FIT = r"""async () => {
  const raf = () => new Promise(r => requestAnimationFrame(() => r()));
  await raf(); await raf();
  const fr = document.querySelector('#pricing .frame'), inn = fr.firstElementChild, pk = document.querySelector('#pkgs');
  const sizes = [...pk.querySelectorAll('.num, .t-add, .t-go > span')].map(e => e.style.fontSize || '-');
  const over = [...pk.querySelectorAll('.pr-row, .t-add, .t-li li')].filter(e => e.scrollWidth > e.clientWidth + 1)
    .map(e => e.closest('.tier').dataset.pkg + ':' + e.className + '+' + (e.scrollWidth - e.clientWidth));
  const spill = [...pk.querySelectorAll('.tier')].filter(c => { const b = c.getBoundingClientRect();
    return [...c.querySelectorAll('.pr-row > *, .t-add, .t-li li')].some(e => { const r = e.getBoundingClientRect();
      return r.width && (r.left < b.left - 1 || r.right > b.right + 1); }); }).map(c => c.dataset.pkg);
  const go = [...pk.querySelectorAll('.tier .t-go')].filter(a => a.getClientRects().length).map(a => { const cs = getComputedStyle(a), r = a.getBoundingClientRect(), ks = [...a.children].map(k => k.getBoundingClientRect()); return [a.dataset.pick, Math.min(Math.min(...ks.map(k => k.left)) - r.left - parseFloat(cs.paddingLeft), r.right - parseFloat(cs.paddingRight) - Math.max(...ks.map(k => k.right)))]; }).filter(x => x[1] < -1.5).map(x => x[0]);
  return { state: sizes.join(' ') + ' zoom=' + (inn.style.zoom || '-'), over: over, spill: spill.concat(go), scroll: fr.scrollHeight - fr.clientHeight };
}"""
WEBFONT = "[...document.fonts].some(f => /JetBrains Mono/.test(f.family) && f.status === 'loaded') && document.fonts.status === 'loaded'"


def fit_page(pg, base, lang, net=False):
    """Одна открытая вкладка (размер окна и уменьшение движения задаёт контекст): главная на слайде цен. Возвращает список проблем."""
    problems = []
    pg.goto(base + "/?lang=%s#pricing" % lang, wait_until="load")
    pg.wait_for_function("document.querySelector('#pricing').classList.contains('on')")
    if net:   # шрифт Google, как у посетителя: подгонка должна пройти после его загрузки
        try:
            pg.wait_for_function(WEBFONT, timeout=10000)
        except Exception:
            problems.append("%s: шрифт JetBrains Mono из Google Fonts не загрузился" % lang)
    pg.evaluate("document.fonts.ready.then(() => true)")
    pg.wait_for_timeout(300)

    def probe(tag):
        first = pg.evaluate(FIT)
        snaps = [first]
        for _ in range(2):
            pg.evaluate("window.dispatchEvent(new Event('resize'))")
            snaps.append(pg.evaluate(FIT))
        states = [s["state"] for s in snaps]
        if len(set(states)) > 1:
            problems.append("%s: повторная подгонка меняет результат: %s" % (tag, " → ".join(states)))
        for s in snaps:
            if s["over"] or s["spill"]:
                problems.append("%s: за край карточки: %s %s (%s)" % (tag, s["over"], s["spill"], s["state"]))
                break
        if first["scroll"] > 1 and pg.viewport_size["width"] >= 768:   # телефон: листается внутри (текст не мельче 12 px)
            problems.append("%s: слайд листается внутри на %dpx" % (tag, first["scroll"]))
    probe("%s после загрузки шрифтов" % lang)
    pg.focus("#emp-r")                    # ред. 8: самая длинная цена — 1000 сотрудников ($9 999): подгонка та же
    pg.keyboard.press("End")
    probe("%s 1000 сотрудников" % lang)
    pg.keyboard.press("Home")
    other = "en" if lang == "ru" else "ru"
    for to in (other, lang):     # язык меняет суммы и подписи — подгонка та же
        pg.click('.lang [data-lang="%s"]' % to)
        probe("%s → язык %s" % (lang, to))
    return problems


def fit_context(browser, size, lang, reduced, net):
    ctx = browser.new_context(viewport={"width": size[0], "height": size[1]}, locale="en-US" if lang == "en" else "ru-RU",
                              reduced_motion="reduce" if reduced else "no-preference",
                              **({"has_touch": True, "is_mobile": True, "device_scale_factor": 2} if size[0] < PHONE_W else {}))
    ctx.route("**/*", lambda r: r.continue_() if (net or r.request.url.startswith("http://127.0.0.1")) else r.abort())
    return ctx, ctx.new_page()


def fit(browser, base, sizes, net):
    problems = []
    for size in sizes:
        for reduced in (True, False):
            for lang in ("ru", "en"):
                ctx, pg = fit_context(browser, size, lang, reduced, net)
                got = fit_page(pg, base, lang, net)
                tag = "%dx%d %s %s" % (size[0], size[1], lang, "reduce" if reduced else "motion")
                print(("  ok " if not got else "  !! ") + tag + ("" if not got else ": %d" % len(got)))
                problems += ["%s: %s" % (tag, p) for p in got]
                ctx.close()
    return problems


def main():
    from playwright.sync_api import sync_playwright

    ap = argparse.ArgumentParser()
    ap.add_argument("--net", action="store_true", help="пускать шрифты и значки из сети (через прокси окружения)")
    ap.add_argument("--shots", help="папка для снимков состояний")
    ap.add_argument("--sizes", help="размеры окна через запятую, например 1440x900,390x844")
    ap.add_argument("--table", action="store_true", help="напечатать цены позиций (главная и лендинг) по-русски и по-английски")
    ap.add_argument("--fit", action="store_true", help="только подгонку цены главной (FR-SITE149): 1440, 1280, 1024, 390 — с уменьшением движения и без")
    args = ap.parse_args()
    if args.table:
        table()
    sizes = [tuple(map(int, s.split("x"))) for s in args.sizes.split(",")] if args.sizes else (FIT_SIZES if args.fit else VIEWPORTS)
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")

    srv, base = serve(ROOT)
    try:
        with sync_playwright() as pw:
            opts = {"executable_path": os.environ.get("CHROMIUM_PATH") or "/opt/pw-browsers/chromium",
                    "args": ["--no-sandbox"]}
            if args.net and proxy:
                opts["proxy"] = {"server": proxy, "bypass": "127.0.0.1,localhost"}
            browser = pw.chromium.launch(**opts)
            if args.fit:
                problems = fit(browser, base, sizes, args.net)
                browser.close()
                for p in problems:
                    print("  !!", p)
                if problems:
                    print("\nПРОБЛЕМ: %d" % len(problems))
                    sys.exit(1)
                print("\nFIT OK")
                return
            check = Check(browser, base, args.net, args.shots)
            for w, h in sizes:
                print("== %dx%d" % (w, h))
                for lang in ("ru", "en"):
                    check.main(w, h, lang)
                    check.strategy(w, h, lang)
            browser.close()
    finally:
        srv.shutdown()
    if check.problems:
        print("\nПРОБЛЕМ: %d" % len(check.problems))
        sys.exit(1)
    print("\nPRICING OK")


if __name__ == "__main__":
    main()

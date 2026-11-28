# -*- coding: utf-8 -*-
"""Цены главной (цены v4: FR-SITE152…156, NFR-SITE114…119) и лендинга ИИ-стратегии (FR-SITE113…119) в Chromium.

Строковые тесты (tests/test_site.py, tests/test_strategy.py) видят разметку и код, но не то, что получается в браузере. Здесь
это меряется по факту — компьютер и телефон, по-русски и по-английски; в консоли нет ошибок, страница не уезжает вбок, слайд
(экран) не листается внутри и не срезается; на телефоне (уже 768 px) слайд цен главной и экран тарифов лендинга листаются внутри —
текст не мельче 12 px (координатор 29.11).

Главная — цены v4 (владелец 29.11), числа — из partners/program.json:
  * три позиции и стартовый пакет: в строке цены и на кнопке — сумма из program.json на языке страницы («€4,90» / «€4.90»),
    без лишних центов у целых сумм; кнопка — вход в продукт по контракту (FR-SITE155, tools/entry_check.py: home_expected);
  * «Цены по уровням» — мышью и Пробелом: таблица восьми уровней поверх карточки проверки, суммы из program.json, всё внутри
    карточки, карточки не меняют размер, фокус — на «Свернуть», Esc и крестик сворачивают (levels_check);
  * EN | RU переписывает суммы и адреса; «Запросить смету» открывает прежнюю заявку, FormSubmit получает
    «Pricing: quote (bootcamp, custom work)»; на телефоне кнопки — не ниже 44px.

Лендинг ИИ-стратегии (FR-SITE162) — те же позиции, суммы и адреса кнопок, что на главной; таблица уровней поверх строк (мышью,
Пробелом, Esc и крестиком); «Запросить смету» — письмо с темой заявки; экран не срезается, строки позиций не меняют размер.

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


# главная: слайд «Цены» (цены v4, FR-SITE152…156) — три позиции и стартовый пакет, «по смете»
MAIN = r"""() => {
  const sl = document.querySelector('#pricing'), fr = sl.querySelector('.frame');
  const vis = el => el && el.getClientRects().length > 0 && getComputedStyle(el).visibility !== 'hidden';
  const box = el => { const b = el.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
  // вбок: у корня прокрутка открыта и документ шире окна — или слайд шире себя и срезает содержимое
  // (лента позиций на телефоне листается внутри себя, это задумано и сюда не попадает)
  const side = (box) => { const de = document.documentElement, ov = getComputedStyle(de).overflowX + getComputedStyle(document.body).overflowX;
    return (!/hidden|clip/.test(ov) && de.scrollWidth > de.clientWidth + 1) || box.scrollWidth > box.clientWidth + 1; };
  const q = sl.querySelector('[data-quote]');
  return {
    side: side(fr), frameOver: fr.scrollHeight - fr.clientHeight, on: sl.classList.contains('on'),
    scale: ((window.__cv && window.__cv.k) || 1) * (parseFloat(sl.querySelector('.frame > .inner').style.zoom) || 1),
    // стартовый пакет — строкой внутри «Консультант внедряет» (координатор 29.11): своя «карточка» проверки — .t-st
    cards: [...sl.querySelectorAll('.tier, .t-st')].map(c => ({ key: c.getAttribute('data-pkg') || 'starter',
      price: (c.querySelector('.pr-row') || c.querySelector('.t-go')).innerText.replace(/\s+/g, ' ').trim(),
      go: c.querySelector('.t-go').innerText.replace(/\s+/g, ' ').trim(), href: c.querySelector('.t-go').getAttribute('href'),
      foot: ((c.querySelector('.t-foot') || c.querySelector('.t-st-h') || {}).textContent || '').trim(), size: box(c) })),
    quote: [q.getAttribute('href'), q.getAttribute('aria-haspopup'), q.innerText.trim()],
    text: sl.innerText,
    over: [...sl.querySelectorAll('.pr-row, .t-add, .t-inc button')].filter(e => vis(e) && e.scrollWidth > e.clientWidth + 1).length,
    spill: [...sl.querySelectorAll('.tier')].filter(c => { const b = c.getBoundingClientRect();
      return [...c.querySelectorAll('.pr-row, .t-add, .t-inc button, .t-go, .t-foot')].filter(vis).some(e => { const r = e.getBoundingClientRect(); return r.left < b.left - 1 || r.right > b.right + 1; }); }).length,
    taps: [...sl.querySelectorAll('.tier .t-go, [data-quote], .lv-open')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height)),
    // FR-SITE161: надпись кнопки позиции — внутри отступов кнопки (центрированное переполнение уходит в обе стороны)
    goOut: [...sl.querySelectorAll('.tier .t-go')].filter(a => a.getClientRects().length).map(a => { const cs = getComputedStyle(a), r = a.getBoundingClientRect(), ks = [...a.children].map(k => k.getBoundingClientRect()); return [a.dataset.pick, Math.min(Math.min(...ks.map(k => k.left)) - r.left - parseFloat(cs.paddingLeft), r.right - parseFloat(cs.paddingRight) - Math.max(...ks.map(k => k.right)))]; }).filter(x => x[1] < -1.5),
  };
}"""

# таблица уровней поверх карточки проверки (FR-SITE154, NFR-SITE116/117)
MAIN_LV = {"btn": "#pkgs .lv-open", "panel": "#lv-panel", "x": "#lv-panel .lv-x", "card": "#pkgs .tier[data-pkg=review]", "cards": "#pkgs .tier",
           "frame": "#pricing .frame", "on": "document.querySelector('#pricing').classList.contains('on')"}
LAND_LV = {"btn": "#calc .pk-lv", "panel": "#pk-levels", "x": "#pk-levels .pk-lv-x", "card": "#calc .pks", "cards": "#calc .pk",
           "frame": "", "on": "document.querySelector('#pricing').classList.contains('active')"}
LEVELS = r"""(S) => { const card = document.querySelector(S.card), p = document.querySelector(S.panel), btn = document.querySelector(S.btn);
  const b = card.getBoundingClientRect(), pb = p.getBoundingClientRect(), fr = S.frame ? document.querySelector(S.frame) : null;
  const wz = document.querySelector('#pricing > .wrap'), Z = S.frame ? ((window.__cv && window.__cv.k) || 1) * (parseFloat(document.querySelector('#pricing .frame > .inner').style.zoom) || 1) : ((wz && parseFloat(wz.style.zoom)) || 1);
  return { hidden: p.hidden, expanded: btn.getAttribute('aria-expanded'), focus: (document.activeElement && document.activeElement.className) || '',
    rows: [...p.querySelectorAll('tbody tr')].map(tr => [...tr.children].map(x => x.textContent.trim())),
    fits: p.scrollHeight <= p.clientHeight + 1, inside: p.hidden || (pb.top >= b.top - 1 && pb.bottom <= b.bottom + 1 && pb.left >= b.left - 1 && pb.right <= b.right + 1),
    tableOver: [...p.querySelectorAll('.lv-t')].some(t => t.scrollWidth > p.clientWidth + 1),
    sizes: [...document.querySelectorAll(S.cards)].map(c => { const r = c.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }),
    // высота «Свернуть» и «Цены по уровням» — в пикселях вёрстки: на узком телефоне экран ужат целиком (zoom), это не правка цен
    x: Math.round(document.querySelector(S.x).getBoundingClientRect().height / Z), toggle: Math.round(btn.getBoundingClientRect().height / Z),
    frameOver: fr ? fr.scrollHeight - fr.clientHeight : 0 }; }"""


def home_expected(lang):
    """Что должна показать каждая позиция главной (цены v4 — из partners/program.json): сумма в строке цены и на кнопке."""
    prog = BP.load_program()
    return {k: BP.money(BP.resolve(prog, B.PRICE_PATH[k]), lang) for k in B.POSITIONS}   # Нейроний Workforce — ступень по умолчанию


def levels_check(pg, lang, phone, sel=MAIN_LV):
    """«Цены по уровням»: раскрывается поверх карточки, суммы — из program.json на языке страницы, всё внутри карточки, карточки не
    меняют размер, фокус — на «Свернуть»; Esc и крестик сворачивают и возвращают фокус на кнопку; на телефоне — не ниже 44 px."""
    problems, prog = [], BP.load_program()
    if phone and sel is MAIN_LV:   # лента позиций главной на телефоне листается вбок — карточка проверки должна быть на экране
        pg.evaluate("(c => { c.parentNode.scrollLeft = c.offsetLeft - 16; })(document.querySelector('#pkgs .tier[data-pkg=review]'))")
        pg.wait_for_timeout(250)
    before = pg.evaluate(LEVELS, sel)
    if not before["hidden"] or before["expanded"] != "false":
        problems.append("таблица уровней открыта до нажатия")
    want = [[lv["name"], BP.money(lv["client"], lang), BP.money(lv["client10"], lang, True)] for lv in prog["levels"]]
    for how in ("click", "keyboard"):
        if how == "click":
            pg.click(sel["btn"])
        else:
            pg.focus(sel["btn"])
            pg.keyboard.press("Space")
        pg.wait_for_timeout(200)
        s = pg.evaluate(LEVELS, sel)
        if s["hidden"] or s["expanded"] != "true":
            problems.append("«Цены по уровням» (%s) не раскрыла таблицу" % how)
            continue
        if "lv-x" not in s["focus"]:   # «Свернуть»: lv-x на главной, pk-lv-x на лендинге
            problems.append("фокус после раскрытия — %r, а не «Свернуть»" % s["focus"])
        if s["rows"] != want:
            problems.append("таблица уровней %r, а по program.json %r" % (s["rows"][:2], want[:2]))
        if not s["fits"] or not s["inside"] or s["tableOver"]:
            problems.append("таблица уровней не помещается в карточку (fits=%s inside=%s over=%s)" % (s["fits"], s["inside"], s["tableOver"]))
        if any(abs(a - c) > 1 or abs(b - d) > 1 for (a, b), (c, d) in zip(s["sizes"], before["sizes"])):
            problems.append("карточки поменяли размер: %s → %s" % (before["sizes"], s["sizes"]))
        if s["frameOver"] > 0 and not phone:   # координатор 29.11: на телефоне текст не мельче 12 px — слайд листается внутри, а не ужимается
            problems.append("слайд листается внутри на %dpx" % s["frameOver"])
        if not pg.evaluate(sel["on"]):
            problems.append("раскрытие таблицы (%s) перелистнуло слайд" % how)
        if phone and (s["x"] < 44 or s["toggle"] < 44):
            problems.append("на телефоне «Свернуть» %dpx, «Цены по уровням» %dpx — меньше 44" % (s["x"], s["toggle"]))
        if how == "click":
            pg.keyboard.press("Escape")
        else:
            pg.click(sel["x"])
        pg.wait_for_timeout(200)
        e = pg.evaluate(LEVELS, sel)
        if not e["hidden"] or e["expanded"] != "false" or sel["btn"].split(".")[-1] not in e["focus"].split():
            problems.append("%s не свернул таблицу или фокус не вернулся на кнопку (%s)" % ("Esc" if how == "click" else "крестик", e["focus"]))
    return problems


# лендинг ИИ-стратегии: экран «Тарифы» (цены v4, FR-SITE162) — те же позиции и кнопки, что на главной
STRAT = r"""() => {
  const sc = document.querySelector('#pricing'), w = sc.querySelector(':scope > .wrap');
  const s = sc.getBoundingClientRect(), wb = w.getBoundingClientRect();
  const box = el => { const b = el.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
  const side = (box) => { const de = document.documentElement, ov = getComputedStyle(de).overflowX + getComputedStyle(document.body).overflowX;
    return (!/hidden|clip/.test(ov) && de.scrollWidth > de.clientWidth + 1) || box.scrollWidth > box.clientWidth + 1; };
  const q = sc.querySelector('.calc-quote-go');
  return {
    side: side(sc), scale: parseFloat(w.style.zoom) || 1, clipped: wb.top < s.top - 1 || wb.bottom > s.bottom + 1, on: sc.classList.contains('active'),
    scrolls: getComputedStyle(sc).overflowY === 'auto' && sc.scrollHeight > sc.clientHeight,
    cards: [...sc.querySelectorAll('.pk, .pk-st')].map(c => ({ key: c.getAttribute('data-pkg') || 'starter',
      price: (c.querySelector('.pk-price') || c.querySelector('.pk-go')).innerText.replace(/\s+/g, ' ').trim(),
      go: c.querySelector('.pk-go').innerText.replace(/\s+/g, ' ').trim(), href: c.querySelector('.pk-go').getAttribute('href'),
      // у позиции одна строка под ценой (координатор 29.11): у проверки — условие оплаты, у интервью и Нейрония — что входит
      foot: (c.querySelector('.pk-free') || c.querySelector('.pk-next') || c.querySelector('.pk-st-h')).textContent.trim(), size: box(c) })),
    quote: [q.getAttribute('href'), q.getAttribute('aria-haspopup'), q.innerText.trim()],
    text: sc.innerText,
    over: [...sc.querySelectorAll('.pk-price, .pk-next, .pk-name, .pk-free, .calc-gift')].filter(e => e.scrollWidth > e.clientWidth + 1).length,
    spill: 0,
    // экран ужат целиком (zoom у .wrap): прямоугольники — в ужатых пикселях, отступы из стилей — нет, их тоже ужимаем
    goOut: [...sc.querySelectorAll('.pk-go')].filter(a => a.getClientRects().length).map(a => { const cs = getComputedStyle(a), r = a.getBoundingClientRect(),
      z = parseFloat(w.style.zoom) || 1, ks = [...a.children].map(k => k.getBoundingClientRect());
      return [a.dataset.pick, Math.min(Math.min(...ks.map(k => k.left)) - r.left - parseFloat(cs.paddingLeft) * z,
      r.right - parseFloat(cs.paddingRight) * z - Math.max(...ks.map(k => k.right)))]; }).filter(x => x[1] < -1.5),
    taps: [...sc.querySelectorAll('.pk-go, .pk-lv, .calc-quote-go')].map(e => Math.round(e.getBoundingClientRect().height)),
  };
}"""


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

    def compare_home(self, tag, s, lang, quote=None):
        """Позиции против program.json: сумма в строке цены и на кнопке, вход в продукт, строка под кнопкой, «по смете»."""
        want = home_expected(lang)
        keys = sorted(c["key"] for c in s["cards"])
        if keys != sorted(EC.HOME_POSITIONS):
            self.bad("%s: позиции %s, а не %s" % (tag, keys, list(EC.HOME_POSITIONS)))
        for card in s["cards"]:
            m = want.get(card["key"])
            if not m or norm(m) not in norm(card["price"]) or norm(m) not in norm(card["go"]):
                self.bad("%s: %s — цена %r, кнопка %r, а по program.json %s" % (tag, card["key"], card["price"], card["go"], m))
            href = EC.home_expected(card["key"], lang)
            if card["href"] != href:
                self.bad("%s: %s ведёт на %r, а не %r" % (tag, card["key"], card["href"], href))
            if not card["foot"]:
                self.bad("%s: под кнопкой %s нет условия" % (tag, card["key"]))
        quote = quote or [B.quote_href(), "dialog"]   # главная: письмо — для Ctrl-клика, нажатие открывает заявку; лендинг — письмо
        if s["quote"][:2] != quote:
            self.bad("%s: «Запросить смету» — %r" % (tag, s["quote"]))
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
        # FR-SITE154: «Цены по уровням» — мышью и с клавиатуры, Esc и крестик
        for p in levels_check(pg, lang, w < PHONE_W):
            self.bad("%s: %s" % (tag, p))
        pg.click("#pkgs .lv-open")
        pg.wait_for_timeout(300)
        self.shot(pg, "main-%s-%dx%d-2-levels" % (lang, w, h))
        pg.keyboard.press("Escape")
        # язык: EN | RU переписывает суммы и адреса, карточки не меняют размер
        other = "en" if lang == "ru" else "ru"
        for to in (other, lang):
            pg.click('.lang [data-lang="%s"]' % to)
            pg.wait_for_timeout(300)
            s1 = pg.evaluate(MAIN)
            self.compare_home("%s → %s" % (tag, to), s1, to)
        if not same([c["size"] for c in s1["cards"]], [c["size"] for c in s0["cards"]]):
            self.bad("%s: после смены языка карточки поменяли размер" % tag)
        # FR-SITE155: «по смете» — прежняя заявка с источником «Pricing: quote (bootcamp, custom work)»
        pg.evaluate("document.querySelector('#pricing [data-quote]').click()")
        pg.wait_for_timeout(300)
        if pg.evaluate("document.querySelector('#lead').hidden"):
            self.bad("%s: «Запросить смету» не открыла заявку" % tag)
        else:
            pg.fill("#lead-email", "pricing-check@example.com")
            pg.evaluate("document.querySelector('#lead-form').requestSubmit()")
            pg.wait_for_timeout(600)
            got = [x.get("interested_in") for x in pg._leads]
            if got != [EC.QUOTE_SOURCE]:
                self.bad("%s: заявка ушла с %r" % (tag, got))
            self.shot(pg, "main-%s-%dx%d-3-quote" % (lang, w, h))
            pg.evaluate("document.querySelector('[data-lead-close]').click()")
        self.common(tag, pg, s0, w)
        ctx.close()
        print("  ok %-28s %s" % (tag, " · ".join(c["price"] for c in s0["cards"])))

    # ── лендинг ИИ-стратегии ─────────────────────────────────────────────
    def strategy(self, w, h, lang):
        """FR-SITE162: лендинг ИИ-стратегии — те же позиции, суммы и адреса, что на главной; таблица уровней; «по смете» — письмо."""
        tag = "ИИ-стратегия %s %dx%d" % (lang, w, h)
        ctx, pg = self.page(w, h)
        pg.goto(self.base + ("/ai-strategy/ru/" if lang == "ru" else "/ai-strategy/"), wait_until="load")
        pg.wait_for_timeout(800)
        pg.evaluate("document.querySelector('[data-go=\"pricing\"]').click()")
        pg.wait_for_timeout(1500)
        s0 = pg.evaluate(STRAT)
        self.shot(pg, "strategy-%s-%dx%d-1-positions" % (lang, w, h))
        self.compare_home(tag, s0, lang, quote=[B.quote_href(), None])
        if s0["clipped"] and not s0["scrolls"]:   # экран тарифов не ужимается — выше окна листается внутри (координатор 29.11)
            self.bad("%s: экран срезает содержимое" % tag)
        if s0["scrolls"] and w >= 1440 and h >= 900:   # владелец лендинга: «не листать, только по блокам» — на 1440×900 без прокрутки
            self.bad("%s: экран тарифов листается внутри" % tag)
        for p in levels_check(pg, lang, w < PHONE_W, LAND_LV):
            self.bad("%s: %s" % (tag, p))
        pg.click(LAND_LV["btn"])
        pg.wait_for_timeout(300)
        self.shot(pg, "strategy-%s-%dx%d-2-levels" % (lang, w, h))
        pg.keyboard.press("Escape")
        s1 = pg.evaluate(STRAT)
        if not same([c["size"] for c in s1["cards"]], [c["size"] for c in s0["cards"]]):
            self.bad("%s: строки позиций поменяли размер" % tag)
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
  const sizes = [...pk.querySelectorAll('.num, .t-add, .t-c, .t-go > span')].map(e => e.style.fontSize || '-');
  const over = [...pk.querySelectorAll('.pr-row, .t-add, .t-inc button')].filter(e => e.scrollWidth > e.clientWidth + 1)
    .map(e => e.closest('.tier').dataset.pkg + ':' + e.className + '+' + (e.scrollWidth - e.clientWidth));
  const spill = [...pk.querySelectorAll('.tier')].filter(c => { const b = c.getBoundingClientRect();
    return [...c.querySelectorAll('.pr-row > *, .t-add, .t-inc button > *')].some(e => { const r = e.getBoundingClientRect();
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
    pg.click("#pkgs .lv-open")            # таблица уровней поверх карточки — подгонка та же
    probe("%s таблица уровней раскрыта" % lang)
    pg.keyboard.press("Escape")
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

# -*- coding: utf-8 -*-
"""Цены главной (цены v4: FR-SITE152…156, NFR-SITE114…119) и лендинга ИИ-стратегии (FR-SITE113…119) в Chromium.

Строковые тесты (tests/test_site.py, tests/test_strategy.py) видят разметку и код, но не то, что получается в браузере. Здесь
это меряется по факту — компьютер и телефон, по-русски и по-английски; в консоли нет ошибок, страница не уезжает вбок, слайд
(экран) не листается внутри и не срезается.

Главная — цены v4 (владелец 29.11), числа — из partners/program.json:
  * три позиции и стартовый пакет: в строке цены и на кнопке — сумма из program.json на языке страницы («€4,90» / «€4.90»),
    без лишних центов у целых сумм; кнопка — вход в продукт по контракту (FR-SITE155, tools/entry_check.py: home_expected);
  * «Цены по уровням» — мышью и Пробелом: таблица восьми уровней поверх карточки проверки, суммы из program.json, всё внутри
    карточки, карточки не меняют размер, фокус — на «Свернуть», Esc и крестик сворачивают (levels_check);
  * EN | RU переписывает суммы и адреса; «Запросить смету» открывает прежнюю заявку, FormSubmit получает
    «Pricing: quote (bootcamp, custom work)»; на телефоне кнопки — не ниже 44px.

Лендинг ИИ-стратегии — прежняя сетка по размеру компании (до решения владельца): ползунок через границы групп 10 | 11,
100 | 101, 249 | 250 в «Месяц» и «Год», цены — по tools/build_strategy.py, у 250+ — «По запросу» и «Связаться»; карточки не
меняют размер; клавиши на ползунке двигают ползунок.

Внешние шрифты и значки по умолчанию закрыты, как в песочнице (JetBrains Mono обычно стоит в системе); с --net они идут через
прокси окружения, как у посетителя, — так делаются снимки.

    python3 tools/pricing_check.py                        → «PRICING OK»
    python3 tools/pricing_check.py --net --shots DIR      # и снимки состояний
    python3 tools/pricing_check.py --table                # цены лендинга на 5, 50, 150, 300 сотрудниках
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
from strategy_copy import EN, RU  # noqa: E402 — тексты цен лендинга
import build_partners as BP  # noqa: E402 — цены v4 главной: partners/program.json (FR-SITE152)
import entry_check as EC  # noqa: E402 — адреса входа в продукт с главной (FR-SITE155)

VIEWPORTS = [(1440, 900), (1024, 768), (390, 844)]
PHONE_W = 600            # уже — телефонная вёрстка: там всё, что нажимают, не ниже 44px
IGNORED_ERR = ("fonts.googleapis", "fonts.gstatic", "cdnjs", "i.ibb.co", "ERR_", "Failed to load resource")
PROBES = (5, 10, 11, 50, 100, 101, 150, 249, 250, 300)    # границы групп и примеры из отчёта
TXT = {
    # прежняя кнопка «Начать бесплатно — 1 процесс» (заголовок лендинга «Start free / Начните бесплатно» — не она)
    "ru": {"contact": "Связаться", "first": "Первый процесс — бесплатно", "free": ("— 1 процесс", "— 1 process")},
    "en": {"contact": "Contact us", "first": "First process free", "free": ("— 1 process", "— 1 процесс")},
}
COPY = {"en": EN["pr_calc"], "ru": RU["pr_calc"]}


def norm(s):
    """Сравниваем текст без пробелов: разряды на главной — узкие промежутки-span, на лендинге — неразрывный пробел."""
    return re.sub(r"\s+", "", (s or "").replace(u"‑", "-"))


def expected(lang, n, period, whole=False):
    """Что должна показать каждая карточка (ценовая политика §2–§3 и тексты лендинга)."""
    c, band = COPY[lang], B.band_of(n)
    sep, dec = c["sep"], c["dec"]
    out = {"band": band[0]}
    for k in B.PACKAGES:
        p = B.package_price(k, band, period)
        if p is None:
            out[k] = {"now": c["ask"], "per": "", "was": "", "next": "", "emp": ""}
            continue
        # FR-SITE151: главная показывает целые доллары (вверх от .5), лендинг ИИ-стратегии — с центами
        m = (lambda v: B.money((v + 50) // 100 * 100, sep, dec)) if whole else (lambda v: B.money(v, sep, dec))  # noqa: E731
        out[k] = {
            "now": m(p["now"]),
            "per": c["per"]["strategy"] if k == "strategy" else c["per"]["year" if period == "year" else k],
            "was": (c["was"] + " " + m(p["was"])) if p["was"] else "",
            "next": c["next"][period].replace("{m}", m(p["next"])) if p["next"] else "",
            "emp": c["emp_line"].replace("{m}", m(100 * B.per_employee(band, period, n))) if p["next"] else "",
        }
    return out


def table():
    """Цены на 5, 50, 150, 300 сотрудниках в «Месяц» и «Год» — для отчёта владельцу."""
    for lang in ("ru", "en"):
        print("\n%s:" % lang.upper())
        for n in (5, 50, 150, 300):
            for period in ("month", "year"):
                e = expected(lang, n, period)
                cells = []
                for k in B.PACKAGES:
                    x = e[k]
                    s = x["now"] + (" " + x["per"] if x["per"] else "")
                    if x["was"]:
                        s = "~~%s~~ %s" % (x["was"].split(" ", 1)[1], s)
                    if x["next"]:
                        s += "; " + x["next"]
                    cells.append(s)
                emp = e["platform"]["emp"]
                print(("  %4d (%s) %-5s | " % (n, e["band"], period)) + " | ".join(cells) + ((" | " + emp) if emp else ""))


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
    cards: [...sl.querySelectorAll('.tier')].map(c => ({ key: c.getAttribute('data-pkg'), price: c.querySelector('.pr-row').innerText.replace(/\s+/g, ' ').trim(),
      go: c.querySelector('.t-go').innerText.replace(/\s+/g, ' ').trim(), href: c.querySelector('.t-go').getAttribute('href'),
      foot: ((c.querySelector('.t-foot') || {}).textContent || '').trim(), size: box(c) })),
    quote: [q.getAttribute('href'), q.getAttribute('aria-haspopup'), q.innerText.trim()],
    text: sl.innerText,
    over: [...sl.querySelectorAll('.pr-row, .t-add, .t-inc button')].filter(e => vis(e) && e.scrollWidth > e.clientWidth + 1).length,
    spill: [...sl.querySelectorAll('.tier')].filter(c => { const b = c.getBoundingClientRect();
      return [...c.querySelectorAll('.pr-row, .t-add, .t-inc button, .t-go, .t-foot')].filter(vis).some(e => { const r = e.getBoundingClientRect(); return r.left < b.left - 1 || r.right > b.right + 1; }); }).length,
    taps: [...sl.querySelectorAll('.tier .t-go, [data-quote], .lv-open')].filter(vis).map(e => Math.round(e.getBoundingClientRect().height)),
  };
}"""

# таблица уровней поверх карточки проверки (FR-SITE154, NFR-SITE116/117)
LEVELS = r"""() => { const card = document.querySelector('#pkgs .tier[data-pkg=review]'), p = document.querySelector('#lv-panel'), btn = document.querySelector('#pkgs .lv-open');
  const b = card.getBoundingClientRect(), pb = p.getBoundingClientRect(), fr = document.querySelector('#pricing .frame');
  return { hidden: p.hidden, expanded: btn.getAttribute('aria-expanded'), focus: (document.activeElement && document.activeElement.className) || '',
    rows: [...p.querySelectorAll('tbody tr')].map(tr => [...tr.children].map(x => x.textContent.trim())),
    fits: p.scrollHeight <= p.clientHeight + 1, inside: p.hidden || (pb.top >= b.top - 1 && pb.bottom <= b.bottom + 1 && pb.left >= b.left - 1 && pb.right <= b.right + 1),
    tableOver: [...p.querySelectorAll('.lv-t')].some(t => t.scrollWidth > p.clientWidth + 1),
    sizes: [...document.querySelectorAll('#pkgs .tier')].map(c => { const r = c.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }),
    x: Math.round(p.querySelector('.lv-x').getBoundingClientRect().height), toggle: Math.round(btn.getBoundingClientRect().height),
    frameOver: fr.scrollHeight - fr.clientHeight }; }"""


def home_expected(lang):
    """Что должна показать каждая позиция главной (цены v4 — из partners/program.json): сумма в строке цены и на кнопке."""
    prog = BP.load_program()
    return {k: BP.money(BP.resolve(prog, p), lang) for k, p in (("interview", "interview.price"), ("review", "review.from"),
                                                                 ("neuronium", "neuronium.price"), ("starter", "starter.price"))}


def levels_check(pg, lang, phone):
    """«Цены по уровням»: раскрывается поверх карточки, суммы — из program.json на языке страницы, всё внутри карточки, карточки не
    меняют размер, фокус — на «Свернуть»; Esc и крестик сворачивают и возвращают фокус на кнопку; на телефоне — не ниже 44 px."""
    problems, prog = [], BP.load_program()
    if phone:   # лента позиций на телефоне листается вбок — карточка проверки должна быть на экране
        pg.evaluate("(c => { c.parentNode.scrollLeft = c.offsetLeft - 16; })(document.querySelector('#pkgs .tier[data-pkg=review]'))")
        pg.wait_for_timeout(250)
    before = pg.evaluate(LEVELS)
    if not before["hidden"] or before["expanded"] != "false":
        problems.append("таблица уровней открыта до нажатия")
    want = [[lv["name"], BP.money(lv["client"], lang), BP.money(lv["client10"], lang, True)] for lv in prog["levels"]]
    for how in ("click", "keyboard"):
        if how == "click":
            pg.click("#pkgs .lv-open")
        else:
            pg.focus("#pkgs .lv-open")
            pg.keyboard.press("Space")
        pg.wait_for_timeout(200)
        s = pg.evaluate(LEVELS)
        if s["hidden"] or s["expanded"] != "true":
            problems.append("«Цены по уровням» (%s) не раскрыла таблицу" % how)
            continue
        if "lv-x" not in s["focus"]:
            problems.append("фокус после раскрытия — %r, а не «Свернуть»" % s["focus"])
        if s["rows"] != want:
            problems.append("таблица уровней %r, а по program.json %r" % (s["rows"][:2], want[:2]))
        if not s["fits"] or not s["inside"] or s["tableOver"]:
            problems.append("таблица уровней не помещается в карточку (fits=%s inside=%s over=%s)" % (s["fits"], s["inside"], s["tableOver"]))
        if any(abs(a - c) > 1 or abs(b - d) > 1 for (a, b), (c, d) in zip(s["sizes"], before["sizes"])):
            problems.append("карточки поменяли размер: %s → %s" % (before["sizes"], s["sizes"]))
        if s["frameOver"] > 0:
            problems.append("слайд листается внутри на %dpx" % s["frameOver"])
        if not pg.evaluate("document.querySelector('#pricing').classList.contains('on')"):
            problems.append("раскрытие таблицы (%s) перелистнуло слайд" % how)
        if phone and (s["x"] < 44 or s["toggle"] < 44):
            problems.append("на телефоне «Свернуть» %dpx, «Цены по уровням» %dpx — меньше 44" % (s["x"], s["toggle"]))
        if how == "click":
            pg.keyboard.press("Escape")
        else:
            pg.click("#lv-panel .lv-x")
        pg.wait_for_timeout(200)
        e = pg.evaluate(LEVELS)
        if not e["hidden"] or e["expanded"] != "false" or "lv-open" not in e["focus"]:
            problems.append("%s не свернул таблицу или фокус не вернулся на кнопку (%s)" % ("Esc" if how == "click" else "крестик", e["focus"]))
    return problems


# лендинг ИИ-стратегии: экран «Тарифы»
STRAT = r"""() => {
  const sc = document.querySelector('#pricing'), w = sc.querySelector(':scope > .wrap');
  const s = sc.getBoundingClientRect(), wb = w.getBoundingClientRect();
  const box = el => { const b = el.getBoundingClientRect(); return [Math.round(b.width), Math.round(b.height)]; };
  const side = (box) => { const de = document.documentElement, ov = getComputedStyle(de).overflowX + getComputedStyle(document.body).overflowX;
    return (!/hidden|clip/.test(ov) && de.scrollWidth > de.clientWidth + 1) || box.scrollWidth > box.clientWidth + 1; };
  return {
    side: side(sc), scale: parseFloat(w.style.zoom) || 1, clipped: wb.top < s.top - 1 || wb.bottom > s.bottom + 1, on: sc.classList.contains('active'),
    emp: sc.querySelector('#calc-v').textContent.trim(), band: (sc.querySelector('.calc-bands li.on') || {}).textContent || '',
    bandsOn: sc.querySelectorAll('.calc-bands li.on').length,
    period: sc.querySelector('[data-period][aria-pressed=true]').getAttribute('data-period'),
    cards: [...sc.querySelectorAll('.pk')].map(c => ({ key: c.getAttribute('data-pkg'), now: c.querySelector('.pk-num').textContent,
      per: c.querySelector('.pk-per').textContent, was: c.querySelector('.pk-was').textContent, struck: c.querySelector('.pk-was').textContent !== '',
      next: c.querySelector('.pk-ren').textContent, emp: c.querySelector('.pk-emp').textContent,
      go: c.querySelector('.pk-go').textContent.trim(), href: c.querySelector('.pk-go').getAttribute('href'),
      foot: c.querySelector('.pk-free').textContent, size: box(c) })),
    card: box(sc.querySelector('.calc-card')),
    text: sc.innerText,
    over: [...sc.querySelectorAll('.pk-price, .pk-next, .pk-name, .pk-free')].filter(e => e.scrollWidth > e.clientWidth + 1).length,
    taps: [...sc.querySelectorAll('.seg button, .pk-go, #calc-n')].map(e => Math.round(e.getBoundingClientRect().height)),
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

    def compare(self, tag, s, lang, n, period, landing):
        """Карточки против ценовой политики: цена, период, зачёркнутая, продление, «на сотрудника», кнопка, строка под ней."""
        e, more = expected(lang, n, period, whole=not landing), n >= B.EMP_STOPS[-1]
        state = "%d %s" % (n, period)
        if s["emp"] != "%d%s" % (n, "+" if more else ""):
            self.bad("%s (%s): у ползунка %r" % (tag, state, s["emp"]))
        if s["band"] != e["band"] or s["bandsOn"] != 1:
            self.bad("%s (%s): подсвечена группа %r (%d шт.), а не %s" % (tag, state, s["band"], s["bandsOn"], e["band"]))
        if s["period"] != period:
            self.bad("%s (%s): нажат период %r" % (tag, state, s["period"]))
        for card in s["cards"]:
            want = e[card["key"]]
            for f in ("now", "per", "was", "next", "emp"):
                if norm(card[f]) != norm(want[f]):
                    self.bad("%s (%s): %s.%s = %r, а по политике %r" % (tag, state, card["key"], f, card[f], want[f]))
            if card["struck"] != bool(want["was"]):
                self.bad("%s (%s): %s — зачёркнутая цена %s" % (tag, state, card["key"], "есть" if card["struck"] else "нет"))
            ask = want["now"] == COPY[lang]["ask"]
            if ask != (card["go"] == TXT[lang]["contact"]):
                self.bad("%s (%s): %s — кнопка %r" % (tag, state, card["key"], card["go"]))
            if norm(card["foot"]) != norm(TXT[lang]["first"]):
                self.bad("%s (%s): под %s нет «%s»: %r" % (tag, state, card["key"], TXT[lang]["first"], card["foot"]))
            # FR-SITE140, FR-SITE118: до 250 — вход в продукт с пакетом, размером, периодом и языком; у 250+ — письмо с темой заявки
            # (на главной нажатие открывает заявку, адрес — для Ctrl-клика)
            subj = B.lead_subject(n, more, B.band_of(n), period, card["key"])
            want_href = ("mailto:%s?subject=%s" % (B.CONTACT_MAIL, B.mail_quote(subj))) if ask else B.entry_href(card["key"], n, period, lang)
            if card["href"] != want_href:
                self.bad("%s (%s): %s ведёт на %r, а не %r" % (tag, state, card["key"], card["href"], want_href))
        if "₽" in s["text"] or any(x in s["text"] for x in TXT[lang]["free"]):
            self.bad("%s (%s): в блоке цен рубли или «Начать бесплатно — 1 процесс»" % (tag, state))
        if s["over"] or s.get("spill"):
            self.bad("%s (%s): строка цены вылезает за карточку (%d / %d)" % (tag, state, s["over"], s.get("spill", 0)))

    def set_emp(self, pg, sel, n):
        pg.evaluate("([s, i]) => { const r = document.querySelector(s); r.value = i; r.dispatchEvent(new Event('input', { bubbles: true })); }",
                    [sel, B.EMP_STOPS.index(n)])

    def drag(self, tag, pg, sel, probe, lang, landing):
        """Мышью: бегунок тянется вправо — цена меняется ещё до отпускания (input, а не change)."""
        r = pg.evaluate("s => { const b = document.querySelector(s).getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }", sel)
        i0 = pg.evaluate("s => +document.querySelector(s).value", sel)
        x0 = r[0] + 10 + (r[2] - 20) * i0 / (len(B.EMP_STOPS) - 1)
        y = r[1] + r[3] / 2
        pg.mouse.move(x0, y)
        pg.mouse.down()
        pg.mouse.move(r[0] + r[2] * 0.62, y, steps=8)
        mid = pg.evaluate(probe)
        i1 = pg.evaluate("s => +document.querySelector(s).value", sel)
        pg.mouse.up()
        n = B.EMP_STOPS[i1]
        if i1 == i0:
            self.bad("%s: ползунок не сдвинулся мышью" % tag)
        else:
            before = len(self.problems)
            self.compare(tag + " (тянется мышью)", mid, lang, n, "month", landing)
            if len(self.problems) == before:
                print("  ok %-28s мышью до отпускания: %s → %s" % (tag, B.EMP_STOPS[i0], mid["emp"]))

    def walk(self, tag, pg, sel, probe, period_sel, lang, landing):
        """Обе границы каждой группы и примеры в «Месяц» и «Год»; карточки одного размера во всех состояниях."""
        sizes = None
        for period in ("month", "year"):
            pg.click(period_sel % period)
            for n in PROBES:
                self.set_emp(pg, sel, n)
                s = pg.evaluate(probe)
                self.compare(tag, s, lang, n, period, landing)
                now = [c["size"] for c in s["cards"]]
                if sizes is None:
                    sizes = now
                elif not same(now, sizes):
                    self.bad("%s (%d %s): карточки пакетов поменяли размер: %s → %s" % (tag, n, period, sizes, now))
                if not landing and s["frameOver"] > 0:
                    self.bad("%s (%d %s): слайд листается внутри на %dpx" % (tag, n, period, s["frameOver"]))
                if landing and s["clipped"]:
                    self.bad("%s (%d %s): экран срезает содержимое" % (tag, n, period))
        pg.click(period_sel % "month")

    # ── главная (цены v4, FR-SITE152…156) ─────────────────────────────────
    def compare_home(self, tag, s, lang):
        """Позиции против program.json: сумма в строке цены и на кнопке, вход в продукт, строка под кнопкой, «по смете»."""
        want = home_expected(lang)
        keys = [c["key"] for c in s["cards"]]
        if keys != list(EC.HOME_POSITIONS):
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
        quote = "mailto:%s?subject=%s" % (B.CONTACT_MAIL, B.mail_quote(EC.QUOTE_SOURCE))
        if s["quote"][:2] != [quote, "dialog"]:
            self.bad("%s: «Запросить смету» — %r" % (tag, s["quote"]))
        if "₽" in s["text"] or any(x in s["text"] for x in TXT[lang]["free"]):
            self.bad("%s: в блоке цен рубли или «Начать бесплатно — 1 процесс»" % tag)
        if re.search(r"[€$]\s?\d+[.,]00\b", s["text"]):
            self.bad("%s: лишние центы у целой суммы: %s" % (tag, re.findall(r"[€$]\s?\d+[.,]00\b", s["text"])[:3]))
        if s["over"] or s.get("spill"):
            self.bad("%s: строка цены вылезает за карточку (%d / %d)" % (tag, s["over"], s.get("spill", 0)))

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
        if s0["frameOver"] > 0:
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
        tag = "ИИ-стратегия %s %dx%d" % (lang, w, h)
        ctx, pg = self.page(w, h)
        pg.goto(self.base + ("/ai-strategy/ru/" if lang == "ru" else "/ai-strategy/"), wait_until="load")
        pg.wait_for_timeout(800)
        pg.evaluate("document.querySelector('[data-go=\"pricing\"]').click()")
        pg.wait_for_timeout(1500)
        s0 = pg.evaluate(STRAT)
        self.shot(pg, "strategy-%s-%dx%d-1-month-5" % (lang, w, h))
        self.compare(tag, s0, lang, 5, "month", True)
        self.drag(tag, pg, "#calc-n", STRAT, lang, True)
        self.walk(tag, pg, "#calc-n", STRAT, "#calc [data-period=%s]", lang, True)
        pg.click("#calc [data-period=year]")
        self.set_emp(pg, "#calc-n", 150)
        pg.wait_for_timeout(400)
        self.shot(pg, "strategy-%s-%dx%d-2-year-150" % (lang, w, h))
        pg.focus("#calc-n")
        pg.keyboard.press("End")
        pg.wait_for_timeout(300)
        s3 = pg.evaluate(STRAT)
        self.shot(pg, "strategy-%s-%dx%d-3-year-1000" % (lang, w, h))
        self.compare(tag + " End", s3, lang, 1000, "year", True)
        if not s3["on"]:
            self.bad("%s: клавиша на ползунке перелистнула экран" % tag)
        if not same([s3["card"]], [s0["card"]]):
            self.bad("%s: карточка с ползунком поменяла размер: %s → %s" % (tag, s0["card"], s3["card"]))
        self.common(tag, pg, s3, w)
        ctx.close()
        print("  ok %-28s %s → %s" % (tag, norm(s0["cards"][2]["now"]), norm(s3["cards"][2]["now"])))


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
  const sizes = [...pk.querySelectorAll('.num, .t-add, .t-c')].map(e => e.style.fontSize || '-');
  const over = [...pk.querySelectorAll('.pr-row, .t-add, .t-inc button')].filter(e => e.scrollWidth > e.clientWidth + 1)
    .map(e => e.closest('.tier').dataset.pkg + ':' + e.className + '+' + (e.scrollWidth - e.clientWidth));
  const spill = [...pk.querySelectorAll('.tier')].filter(c => { const b = c.getBoundingClientRect();
    return [...c.querySelectorAll('.pr-row > *, .t-add, .t-inc button > *')].some(e => { const r = e.getBoundingClientRect();
      return r.width && (r.left < b.left - 1 || r.right > b.right + 1); }); }).map(c => c.dataset.pkg);
  return { state: sizes.join(' ') + ' zoom=' + (inn.style.zoom || '-'), over: over, spill: spill, scroll: fr.scrollHeight - fr.clientHeight };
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
        if first["scroll"] > 1:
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
    ap.add_argument("--table", action="store_true", help="напечатать цены на 5, 50, 150, 300 сотрудниках")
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

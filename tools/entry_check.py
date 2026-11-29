# -*- coding: utf-8 -*-
"""FR-SITE140…148, NFR-SITE111…113 — вход с сайта в продукт и партнёры через продукт, в Chromium.

Строковые тесты видят код, но не то, что получается в браузере: какой адрес стоит у кнопки пакета при
данном размере команды, периоде и языке, доезжают ли до продукта промокод и партнёр из ссылки партнёра,
уводит ли нажатие в той же вкладке; откуда сайт партнёров взял каталог, когда продукт отвечает, молчит,
отдаёт пустой список или закрыт CORS, и куда ушла заявка. Здесь это видно по факту.

Стенд — один на прогон: сайт как GitHub Pages, сайт партнёров ещё и как поддомен за Caddy (те же серверы,
что у tools/partners_check.py), заглушка продукта (tools/api_stub.py — CORS только для этих двух адресов,
как у продукта) и Chromium без выхода наружу. Подробные проверки — tests/test_site.py,
tests/test_strategy.py, tests/test_partners.py (test_render_*): они берут стенд отсюда.

    python3 tools/entry_check.py                     → «ENTRY OK»
    python3 tools/entry_check.py --urls              # адреса кнопок позиций (RU и EN; прежний каталог продукта и v4), затем проверка
    python3 tools/entry_check.py --shots DIR         # и снимки изменённых кнопок и состояний
    python3 tools/entry_check.py --net --shots DIR   # то же со шрифтами и значками из сети (через прокси окружения)
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_strategy as B  # noqa: E402 — адрес входа (entry_href), сетка и деления ползунка
import partners_check as PC  # noqa: E402 — серверы сайта и поддомена, запуск браузера, сбор ошибок
from api_stub import ApiStub, demo_partners  # noqa: E402 — заглушка продукта и её профили обоих видов (FR-SITE160)
import api_stub as ST  # noqa: E402 — ступени Workforce продукта для проверки каталога (FR-SITE169)
import build_partners as BP  # noqa: E402 — program.json (ступени Workforce)

PROMO_QS = "promo=NIKA10&partner=nika-vetrova"
PROMO_REF = "&" + PROMO_QS
PRODUCT = B.PRODUCT_ENTRY
FORMSUBMIT = "https://formsubmit.co/ajax/admin@andre.technology"
DESKTOP, PHONE = (1440, 900), (390, 844)
# страница «продукта» на стенде: показывает адрес, с которым её открыли (снимок перехода)
PRODUCT_PAGE = """<!doctype html><meta charset="utf-8"><title>strategy.andre.technology</title>
<body style="margin:0;background:#050505;color:#e5e7eb;font:15px/1.6 'JetBrains Mono',monospace;display:flex;align-items:center;justify-content:center;height:100vh">
<div style="max-width:90vw;padding:2rem;border:1px solid #333;border-radius:20px"><p style="margin:0 0 .6rem;color:#94a3b8">Andre AI — вход с сайта (стенд)</p>
<p id="u" style="margin:0;word-break:break-all;color:#c4a6ff"></p></div><script>document.getElementById('u').textContent = location.href;</script></body>"""


# FR-SITE155, FR-SITE162: позиции главной и лендинга — одни: карта позиция → пакет продукта и адрес входа — в tools/build_strategy.py
# (PKG_V3, PKG_V4, entry_href), их же держат index.html (PKG, PKG4) и data-calc лендинга — сверяет тест. FR-SITE163: каталог продукта v4 —
# свои пакеты interview / review / platform / starter
HOME_POSITIONS = B.POSITIONS
HOME_PKG = B.PKG_V3
QUOTE_SOURCE = B.QUOTE_SOURCE
CATALOG_MODES = ("v4", "v4_team", "v4_live", "v4_product", "v3", "off", "error")   # v4_team — свои ступени Workforce продукта (FR-SITE169)   # каталог цен заглушки: v4 (v: 4 / version: 4), прежний, без флага, сбой


def home_expected(key, lang, ref="", v4=False, employees=None):
    """Адрес «Начать бесплатно» (главная и лендинг): strategy.andre.technology/?pkg=<пакет продукта>&employees=<N>&lang=<язык>[&promo=…&partner=…]."""
    return B.entry_href(key, lang, v4, employees) + ref


def stand_partner(src, slug, promo=None):
    """Партнёр «из продукта» для стенда: профиль-пример без пометки примера, свой slug и (если задан) промокод."""
    p = json.loads(json.dumps(src))
    p.update(slug=slug, example=False)
    if promo:
        p["promo_code"] = promo
    return p


class Stand:
    """Серверы сайта и поддомена, заглушка продукта и браузер."""

    def __init__(self, pw, net=False):
        self.base, self.base2, self.partners_site, self.partners_sub, self._stop = PC.servers()
        self.stub = ApiStub(origins=[self.base, self.base2])
        self.browser = PC.launch(pw, net)
        self.net = net

    def close(self):
        try:
            self.browser.close()
        finally:
            self.stub.stop()
            self._stop()

    def page(self, size=DESKTOP, lang="ru", touch=False, reduced=True, api=False):
        """Страница со сбором ошибок (partners_check.new_page). Заявки FormSubmit наружу не уходят — тела копятся в pg.leads; переход в
        продукт тоже — «продукт» отвечает страницей стенда с адресом. api=True — страница партнёров берёт продукт у заглушки."""
        ctx, pg = PC.new_page(self.browser, size, net=self.net, lang=lang, reduced=reduced, touch=touch)
        pg.leads = []

        def lead(route):
            if route.request.method == "POST":
                pg.leads.append(json.loads(route.request.post_data or "{}"))
            route.fulfill(status=200, content_type="application/json", body='{"success":"true"}')
        ctx.route("https://formsubmit.co/**", lead)
        ctx.route(PRODUCT + "**", lambda r: r.fulfill(status=200, content_type="text/html; charset=utf-8", body=PRODUCT_PAGE))
        if api:
            ctx.add_init_script("window.AIT_API = %s;" % json.dumps(self.stub.url))
        return ctx, pg

    def bare_page(self, size=DESKTOP, lang="ru"):
        """Страница БЕЗ перехвата запросов: только так браузер сам шлёт предзапрос CORS к заглушке (с перехватом его отвечает Playwright).
        Наружу её не пускает запуск браузера (partners_check.launch): FormSubmit недоступен — заявка ложится в очередь ait_lead_queue."""
        ctx = self.browser.new_context(viewport={"width": size[0], "height": size[1]}, locale="en-US" if lang == "en" else "ru-RU",
                                       reduced_motion="reduce")
        ctx.add_init_script("window.AIT_API = %s;" % json.dumps(self.stub.url))
        pg = ctx.new_page()
        pg.errors = []
        pg.on("console", lambda m: m.type == "error" and pg.errors.append(m.text))
        pg.on("pageerror", lambda e: pg.errors.append(str(e)))
        return ctx, pg


# ── главная: слайд «Цены» ─────────────────────────────────────────────────

def open_home(pg, base, lang="ru", query=""):
    """Главная сразу на слайде цен; query — метки адреса без «?» (например, промокод партнёра)."""
    qs = "lang=" + lang + ("&" + query if query else "")
    pg.goto(base + "/?" + qs + "#pricing", wait_until="load")
    pg.wait_for_function("document.querySelector('#pricing').classList.contains('on') && /pkg=/.test(document.querySelector('#pkgs .t-go').getAttribute('href') || '')")


def home_links(pg):
    """{позиция: (адрес, aria-haspopup, тег)} кнопок позиций главной."""
    return {k: tuple(v) for k, v in pg.evaluate(
        "Object.fromEntries([...document.querySelectorAll('#pkgs .t-go')].map(a => [a.dataset.pick, [a.getAttribute('href'), a.getAttribute('aria-haspopup'), a.tagName]]))").items()}


def home_cards(pg):
    """{пакет: {price — строка цены, go — надпись кнопки}} карточек главной (пробелы — обычные)."""
    return pg.evaluate("Object.fromEntries([...document.querySelectorAll('#pkgs .tier')].map(c => [c.dataset.pkg, "
                       "{ price: (c.querySelector('.pr-row') || c.querySelector('.t-go')).innerText.replace(/\\s+/g, ' ').trim(), go: c.querySelector('.t-go').innerText.replace(/\\s+/g, ' ').trim() }]))")


# ── лендинг ИИ-стратегии: экран «Тарифы» ─────────────────────────────────

def open_landing(pg, base, lang="ru", query=""):
    pg.goto(base + ("/ai-strategy/ru/" if lang == "ru" else "/ai-strategy/") + ("?" + query if query else ""), wait_until="load")
    pg.evaluate("document.querySelector('[data-go=\"pricing\"]').click()")
    pg.wait_for_function("document.querySelector('#pricing').classList.contains('active')")


def landing_links(pg):
    """{позиция: адрес} кнопок позиций лендинга."""
    return pg.evaluate("Object.fromEntries([...document.querySelectorAll('#calc .pk-go')].map(a => [a.dataset.pick, a.getAttribute('href')]))")


# ── прогон для человека ───────────────────────────────────────────────────

def urls_table():
    """Адреса кнопок позиций (главная и лендинг — одни): прежний каталог продукта и каталог v4 — для отчёта владельцу."""
    for v4 in (False, True):
        print("\nкаталог продукта %s:" % ("v4" if v4 else "прежний / нет ответа"))
        for lang in ("ru", "en"):
            for key in HOME_POSITIONS:
                print("  %s %-10s %s" % (lang, key, home_expected(key, lang, v4=v4)))
    print("\nпо ссылке партнёра (?%s) к каждому адресу дописывается %s" % (PROMO_QS, PROMO_REF))


def steps_walk(pg):
    """Ред. 8: ползунок сотрудников стрелками — →, →, ←, ←, ←: число над ползунком после каждого нажатия (первое — стартовое)."""
    out = [pg.evaluate("document.querySelector('#emp-n').value")]
    pg.focus("#emp-r")
    for k in ("ArrowRight", "ArrowRight", "ArrowLeft", "ArrowLeft", "ArrowLeft"):
        pg.keyboard.press(k)
        out.append(pg.evaluate("document.querySelector('#emp-n').value"))
    return out

def wait_catalog(pg, st, v4, ready="!!document.querySelector('#pricing[data-catalog=v4], #calc[data-catalog=v4]')"):
    """Дождаться ответа каталога: v4 — пока страница не применит его; иначе — пока заглушка не получит запрос, и ещё полсекунды."""
    if v4:
        pg.wait_for_function(ready, timeout=8000)
        return
    for _ in range(80):
        if list(st.catalogs):
            break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(500)


class Check:
    def __init__(self, stand, shots=None):
        self.s, self.shots, self.problems = stand, shots, []

    def bad(self, msg):
        self.problems.append(msg)
        print("  !!", msg)

    def shot(self, pg, name, full=False):
        if self.shots:
            os.makedirs(self.shots, exist_ok=True)
            pg.screenshot(path=os.path.join(self.shots, name + ".png"), full_page=full)

    def caption(self, pg, sel, label):
        """Для снимка: строка состояния браузера с адресом кнопки, на которую навели (сайт её не рисует — это подпись стенда)."""
        pg.hover(sel)
        pg.evaluate("""([sel, label]) => { const a = document.querySelector(sel), d = document.createElement('div');
          d.id = '__cap'; d.textContent = label + ' ' + a.href;
          d.style.cssText = 'position:fixed;left:8px;bottom:8px;z-index:99999;max-width:calc(100vw - 16px);padding:4px 9px;border-radius:6px;' +
            'background:#e9e9ee;color:#111;font:12px/1.35 system-ui,sans-serif;word-break:break-all;box-shadow:0 2px 8px rgba(0,0,0,.4)';
          document.body.appendChild(d); }""", [sel, label])

    def uncaption(self, pg):
        pg.evaluate("document.getElementById('__cap') && document.getElementById('__cap').remove()")

    def fonts(self, pg):
        """С --net шрифт заголовков приходит из Google Fonts позже загрузки страницы и после себя переукладывает цены (fitPricing на
        loadingdone) — снимок до этого показал бы цену, ещё не ужатую под новый шрифт. Без сети шрифт системный, ждать нечего."""
        if not self.s.net:
            return
        try:
            pg.wait_for_function("[...document.fonts].some(f => /JetBrains Mono/.test(f.family) && f.status === 'loaded') && document.fonts.status === 'loaded'",
                                 timeout=8000)
        except Exception:  # шрифт так и не пришёл — снимаем как есть
            pass
        pg.wait_for_timeout(400)

    def home(self, size, lang):
        tag = "главная %s %dx%d" % (lang, size[0], size[1])
        ctx, pg = self.s.page(size, lang, touch=size == PHONE)
        open_home(pg, self.s.base, lang, PROMO_QS)
        self.fonts(pg)
        if "promo=" in pg.url:
            self.bad("%s: адрес страницы не переписан — проверка промокода ничего не доказывает" % tag)
        # FR-SITE155: у каждой позиции — вход в продукт с пакетом по смыслу позиции, языком и кодом партнёра
        got = home_links(pg)
        for key in HOME_POSITIONS:
            want = home_expected(key, lang, PROMO_REF)
            if got.get(key, ("",))[0] != want:
                self.bad("%s: %s ведёт на %r, а не %r" % (tag, key, got.get(key), want))
        # снимок; подгонку цены по ширине карточки проверяет pricing_check.py --fit
        pg.wait_for_timeout(300)
        self.caption(pg, '#pkgs .t-go[data-pick="plan"]',
                     "кнопка ведёт:" if lang == "ru" else "button opens:")
        self.shot(pg, "home-%s-%dx%d-1-positions-promo" % (lang, size[0], size[1]))
        self.uncaption(pg)
        # нажатие — переход в продукт в той же вкладке
        pg.click('#pkgs .t-go[data-pick="plan"]')
        pg.wait_for_url(PRODUCT + "**")
        want = home_expected("plan", lang, PROMO_REF)
        if pg.url != want or len(ctx.pages) != 1:
            self.bad("%s: переход %r (вкладок %d), а не %r" % (tag, pg.url, len(ctx.pages), want))
        self.shot(pg, "home-%s-%dx%d-3-product-opened" % (lang, size[0], size[1]))
        errs = [e for e in pg.errors if "Failed to load resource" not in e]
        if errs:
            self.bad("%s: ошибки в консоли %s" % (tag, errs[:3]))
        ctx.close()
        print("  ok", tag)

    def landing(self, size, lang):
        """FR-SITE162: лендинг ИИ-стратегии — те же позиции и адреса, что на главной; «по смете» — письмо с темой заявки."""
        tag = "ИИ-стратегия %s %dx%d" % (lang, size[0], size[1])
        ctx, pg = self.s.page(size, lang, touch=size == PHONE)
        open_landing(pg, self.s.base, lang, PROMO_QS)
        self.fonts(pg)
        got = landing_links(pg)
        for key in HOME_POSITIONS:
            want = home_expected(key, lang, PROMO_REF)
            if got.get(key) != want:
                self.bad("%s: %s ведёт на %r, а не %r" % (tag, key, got.get(key), want))
        pg.evaluate("window.dispatchEvent(new Event('resize'))")
        pg.wait_for_timeout(600)
        self.caption(pg, '#calc .pk[data-pkg="plan"] .pk-go', "кнопка ведёт:" if lang == "ru" else "button opens:")
        self.shot(pg, "landing-%s-%dx%d-1-positions-promo" % (lang, size[0], size[1]))
        self.uncaption(pg)
        pg.click('#calc .pk[data-pkg="plan"] .pk-go')
        pg.wait_for_url(PRODUCT + "**")
        want = home_expected("plan", lang, PROMO_REF)
        if pg.url != want or len(ctx.pages) != 1:
            self.bad("%s: переход %r (вкладок %d), а не %r" % (tag, pg.url, len(ctx.pages), want))
        errs = [e for e in pg.errors if "Failed to load resource" not in e]
        if errs:
            self.bad("%s: ошибки в консоли %s" % (tag, errs[:3]))
        ctx.close()
        print("  ok", tag)

    def catalog(self, size, lang):
        """FR-SITE163…165: каталог цен продукта (заглушка) в каждом виде — v4 (v: 4 и version: 4): кнопки главной и лендинга шлют пакеты v4, в
        заявке в партнёры поля ставки нет и ставка не уходит; прежний, без флага, сбой — всё как сейчас."""
        st = self.s.stub
        for mode in CATALOG_MODES:
            v4 = mode.startswith("v4")
            st.reset("empty", "ok", mode)
            tag = "каталог %s %s %dx%d" % (mode, lang, size[0], size[1])
            for name, url, links in (("главная", self.s.base + "/?lang=%s#pricing" % lang, home_links),
                                     ("лендинг", self.s.base + ("/ai-strategy/ru/" if lang == "ru" else "/ai-strategy/"), landing_links)):
                ctx, pg = self.s.page(size, lang, touch=size == PHONE, api=True)
                pg.goto(url, wait_until="load")
                if name == "лендинг":   # ползунок — на экране «Тарифы»: скрытый экран клавиш не принимает
                    pg.evaluate("document.querySelector('[data-go=\"pricing\"]').click()")
                    pg.wait_for_function("document.querySelector('#pricing').classList.contains('active')")
                wait_catalog(pg, st, v4)
                got = links(pg)
                emp = ST.ALT_TEAM["default_employees"] if mode == "v4_team" else None    # ступени продукта — своя ступень по умолчанию
                for key in HOME_POSITIONS:
                    href = got[key][0] if isinstance(got[key], (list, tuple)) else got[key]
                    if href != home_expected(key, lang, v4=v4, employees=emp):
                        self.bad("%s, %s: %s ведёт на %r" % (tag, name, key, href))
                top = pg.evaluate("[+document.querySelector('#emp-r').max, document.querySelector('[data-more] [data-tv=max]').textContent]")
                wtop = [len(ST.ALT_TEAM["steps"]) - 1, "50"] if mode == "v4_team" else [36, "1,000" if lang == "en" else "1000"]
                if top != wtop:
                    self.bad("%s, %s: ползунок до %s, а не %s" % (tag, name, top, wtop))
                # проход 29.11 (M4): ползунок ходит по шагам program.json (1…10, 20…100, 150…1000), старт — 10, и когда каталог отдал ступени
                # без списка шагов (v4_live); у ступеней продукта со своим списком — по нему
                path = steps_walk(pg)
                wantp = ["20", "30", "40", "30", "20", "15"] if mode == "v4_team" else ["10", "20", "30", "20", "10", "9"]
                if path != wantp:
                    self.bad("%s, %s: ползунок сотрудников идёт %s, а не %s" % (tag, name, path, wantp))
                ctx.close()
            ctx, pg = self.s.page(size, lang, touch=size == PHONE, api=True)
            pg.goto(self.s.partners_sub + "?lang=" + lang, wait_until="load")
            PC.wait_ready(pg)
            wait_catalog(pg, st, v4, "window.AndrePartners.v4 === true")
            pg.evaluate("document.querySelector('#become').scrollIntoView()")
            pg.click("#apply")
            pg.wait_for_selector("#app:not([hidden])")
            if pg.is_visible("#app-rate") == v4:
                self.bad("%s: поле ставки в заявке %s" % (tag, "видно" if v4 else "спрятано"))
            if v4 and lang == "ru":
                self.shot(pg, "partners-%s-%dx%d-catalog-%s-application" % (lang, size[0], size[1], mode))
            ctx.close()
            print("  ok", tag)


    def partners(self, size, lang):
        tag = "партнёры %s %dx%d" % (lang, size[0], size[1])
        st = self.s.stub
        with open(os.path.join(ROOT, "partners", "partners.json"), encoding="utf-8") as f:
            ex = json.load(f)
        # FR-SITE160: оба вида профилей продукта — Ника с уровнем (Middle+) и промокодом, Лукас без уровня (ставка в час)
        st.partners = demo_partners(ex)
        st.reset("ok", "ok")
        ctx, pg = self.s.page(size, lang, touch=size == PHONE, api=True)
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=self.s.base2)
        pg.goto(self.s.partners_sub + "?lang=" + lang, wait_until="load")
        PC.wait_ready(pg)
        src = pg.evaluate("window.AndrePartners.source")
        cards = pg.evaluate("[...document.querySelectorAll('#grid .pc')].map(c => c.dataset.slug)")
        if src != "api" or cards != ["nika-vetrova", "lukas-brenner"]:
            self.bad("%s: каталог %s %s, а не из продукта" % (tag, src, cards))
        kv = pg.evaluate("Object.fromEntries([...document.querySelectorAll('#grid .pc')].map(c => [c.dataset.slug, c.querySelector('.kv').innerText.replace(/\\s+/g, ' ')]))")
        lv_price = "$11"   # ред. 9: Middle+ — $11 за ИИ-сотрудника
        if "Middle+" not in kv.get("nika-vetrova", "") or lv_price not in kv.get("nika-vetrova", "") or "$300" not in kv.get("lukas-brenner", ""):
            self.bad("%s: уровень и цена за процесс / ставка в час в карточках — %r" % (tag, kv))
        pg.evaluate("document.querySelector('#catalog').scrollIntoView()")
        pg.wait_for_timeout(500)
        self.shot(pg, "partners-%s-%dx%d-1-catalog-from-product" % (lang, size[0], size[1]))
        pg.click('#grid .pc[data-slug="nika-vetrova"] .pc-link')
        pg.wait_for_selector("#profile:not([hidden])")
        pg.click("#profile [data-invite]")
        pg.wait_for_function("document.querySelector('#profile [data-invite] span').textContent !== %s" % json.dumps("Пригласить клиента" if lang == "ru" else "Invite a client"))
        clip = pg.evaluate("navigator.clipboard.readText()")
        if clip != "https://andre.technology/?promo=NIKA10&partner=nika-vetrova":
            self.bad("%s: «Пригласить клиента» скопировала %r" % (tag, clip))
        self.shot(pg, "partners-%s-%dx%d-2-invite-copied" % (lang, size[0], size[1]))
        pg.click("#profile [data-choose]")
        pg.wait_for_selector("#req:not([hidden])")
        pg.fill("#req-name", "Наталья" if lang == "ru" else "Natalia")
        pg.fill("#req-email", "natalia@example.com")
        pg.click("#req-btn")
        pg.wait_for_selector("#req-done:not([hidden])")
        reqs = st.posts("/api/partners/requests")
        if len(reqs) != 1 or reqs[0].get("partner_slug") != "nika-vetrova" or pg.leads:
            self.bad("%s: заявка партнёру — в продукт %r, письмом %r" % (tag, reqs, pg.leads))
        pg.keyboard.press("Escape")
        pg.keyboard.press("Escape")
        pg.wait_for_selector("#profile", state="hidden")
        pg.evaluate("document.querySelector('#become').scrollIntoView()")
        pg.click("#apply")
        pg.wait_for_selector("#app:not([hidden])")
        pg.fill("#app-name", "Иван" if lang == "ru" else "Ivan")
        pg.fill("#app-email", "ivan@example.com")
        pg.fill("#app-in", "linkedin.com/in/ivan-example")
        pg.fill("#app-exp", "Пять лет в операционном консалтинге: BPMN, n8n, ИИ-агенты" if lang == "ru" else "Five years of operations consulting: BPMN, n8n, AI agents")
        pg.fill("#app-rate", "100")
        pg.click("#app-btn")
        pg.wait_for_selector("#app-done:not([hidden])")
        if not pg.is_visible("#app-stage") or "ivan@example.com" not in pg.inner_text("#app-stage"):
            self.bad("%s: после заявки в партнёры нет ступени" % tag)
        self.shot(pg, "partners-%s-%dx%d-3-application-stage" % (lang, size[0], size[1]))
        if pg.errors or pg.bad:
            self.bad("%s: ошибки %s %s" % (tag, pg.errors[:3], pg.bad[:3]))
        ctx.close()
        # продукт молчит — примеры из partners.json, как прежде
        st.reset("error", "error")
        ctx, pg = self.s.page(size, lang, touch=size == PHONE, api=True)
        pg.goto(self.s.partners_sub + "?lang=" + lang, wait_until="load")
        PC.wait_ready(pg)
        if pg.evaluate("window.AndrePartners.source") != "fetch":
            self.bad("%s: при сбое продукта каталог не из partners.json" % tag)
        pg.evaluate("document.querySelector('#catalog').scrollIntoView()")
        pg.wait_for_timeout(500)
        self.shot(pg, "partners-%s-%dx%d-4-product-down-examples" % (lang, size[0], size[1]))
        ctx.close()
        print("  ok", tag)


def main():
    from playwright.sync_api import sync_playwright
    ap = argparse.ArgumentParser()
    ap.add_argument("--net", action="store_true", help="пускать шрифты и значки из сети (через прокси окружения)")
    ap.add_argument("--shots", help="папка для снимков")
    ap.add_argument("--urls", action="store_true", help="напечатать адреса кнопок позиций (прежний каталог продукта и v4)")
    a = ap.parse_args()
    if a.urls:
        urls_table()
    with sync_playwright() as pw:
        stand = Stand(pw, a.net)
        try:
            check = Check(stand, a.shots)
            for size in (DESKTOP, PHONE):
                print("== %dx%d" % size)
                for lang in ("ru", "en"):
                    check.home(size, lang)
                    check.landing(size, lang)
                    check.partners(size, lang)
                    check.catalog(size, lang)
        finally:
            stand.close()
    if check.problems:
        print("\nПРОБЛЕМ: %d" % len(check.problems))
        sys.exit(1)
    print("\nENTRY OK")


if __name__ == "__main__":
    main()

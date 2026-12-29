# -*- coding: utf-8 -*-
"""Тесты страниц кейсов — FR-SITE288…299 (данные шагов, поиск, нюансы), FR-SITE351…353 (вид страницы: процесс в масштабе времени).

Запуск: `python3 tests/test_cases.py` или через pytest. Проверки данных и собранных страниц — без зависимостей; страница в движении — в
Chromium через Playwright (имя test_render_*; нет его — пропуск).

Страницы собирает `python3 tools/build_case_pages.py` из assets/cases и tools/cases/flow; расчёты — tools/cases/story/story.py. Общие проверки
страниц кейсов (FR-SITE287) — в tests/test_site.py; вёрстка всех страниц на четырёх размерах — tools/qa/case-fit.js.
"""
import atexit
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, "tools"))

try:
    import pytest
except ImportError:  # запуск без pytest: python3 tests/test_cases.py
    pytest = None

PILOT = ["m09-%02d" % i for i in range(1, 11)]   # обычные кейсы одного бизнеса — на них проверки, которым всё равно, какой кейс
# непохожие случаи (FR-SITE352), их же владелец смотрел первыми: дни, минуты, недели, доля, деньги, «30 дней → 42 минуты», срок не
# сократился, мало часов, обычный, счёт штук, система и шаги одновременно
KINDS = ["md18-02", "sm07-01", "lg09-01", "m09-01", "lg03-10", "lg11-04", "m08-02", "s03-09", "lg05-01", "m16-10", "lg06-01"]
CYR = re.compile("[А-Яа-яЁё]")


class Skip(Exception):
    pass


def _skip(msg):
    # pytest.skip — только под самим pytest: при запуске файлом его пропуск никто не ловит, и прогон обрывался на первом же тесте
    if pytest is not None and os.environ.get("PYTEST_CURRENT_TEST"):
        pytest.skip(msg)
    raise Skip(msg)


def _read(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _page(lang, cid):
    return _read(("cases/ru/%s/index.html" if lang == "ru" else "cases/%s/index.html") % cid)


def _index():
    import build_case_flows as BF
    return BF.load_index()


def _json(page, sid):
    m = re.search(r'<script id="%s" type="application/json">(.*?)</script>' % sid, page, re.S)
    assert m, "нет <script id=%s>" % sid
    return json.loads(m.group(1).replace("<\\/", "</"))


def _text(h):
    return html_lib.unescape(re.sub(r"<[^>]+>", "", h)).replace("\u00a0", " ")


def _story():
    import build_case_pages  # noqa: F401  путь к tools/cases/story ставит он
    import story
    return story


# ── сборка и данные ─────────────────────────────────────────────────────────

def test_case_flows_build_is_fresh():
    """FR-SITE288: пошаговые данные кейсов целы и сверены с текущими сценариями (отпечатки сходятся)."""
    r = subprocess.run([sys.executable, os.path.join(_ROOT, "tools", "build_case_flows.py"), "--check"],
                       capture_output=True, text=True, cwd=_ROOT)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def test_words_fit_the_phone():
    """FR-SITE292, FR-SITE352: строки рвутся по смыслу, а самый длинный неразрывный кусок помещается в строку телефона: в заголовке — 21
    знак (кегль 7,6 % ширины), в имени шага и вопросе — 24. Число не расстаётся со словом, строка не начинается с тире и не кончается
    предлогом, слово через дефис до 16 знаков цело."""
    import build_case_flows as BF
    import build_case_pages as P
    t = P.st_text
    assert t("за 2 дня вместо 12 — и без 3 правок") == "за\u00a02\u00a0дня вместо 12\u00a0— и\u00a0без 3\u00a0правок"
    assert t("$1 900 вместо $12 500 000 за год") == "$1\u00a0900\u00a0вместо $12\u00a0500\u00a0000\u00a0за\u00a0год", "число не рвётся посередине"
    assert t("что-то в Telegram-канале") == '<span class="nw">что-то</span> в\u00a0<span class="nw">Telegram-канале</span>'
    assert "nw" not in t("inquiry-to-sales-office-visit conversion")
    idx, flows, nu = _index(), BF.load_flows(), P.nuances()

    def longest(x):
        h = re.sub(r'<span class="nw">(.*?)</span>', lambda m: m[1].replace("-", "\u2011"), t(x))
        return max((len(w), w) for w in re.split(r" |(?<=-)(?=\w)", html_lib.unescape(h)))
    for li, lang in enumerate(("ru", "en")):
        for cid, f in flows.items():
            c = idx[lang][cid]
            for lim, xs in ((21, f["title"][li].split(" / ")), (24, [c[3], c[11], c[15], nu[cid][lang]] + [s[k][li] for s in f["ops"] + f["tobe"] for k in ("n", "t", "w")])):
                for x in xs:
                    assert longest(x)[0] <= lim, (lang, cid, longest(x))


def test_case_numbers_are_bright_and_consistent():
    """FR-SITE294 (владелец 11.12: «пройдись по всем цифрам на всех кейсах… реалистично, но чтобы выглядело прям вау»): метрика каждого
    кейса яркая — «меньше — лучше» не слабее ×2,5, «больше — лучше» не слабее +30 %; агенты забирают большую часть часов людей (не
    меньше ×2, человеку остаётся от 4 %); «в N раз» в заголовке (RU и EN) не преувеличивает метрику и не сильно её преуменьшает;
    поправки цифр сайта (tools/cases/num) — только разрешённые поля существующих сценариев (с FR-SITE301 — и «бизнес», системы,
    агенты списком)."""
    import build_case_flows as BF
    import build_cases as BC
    idx, flows = _index(), BF.load_flows()
    weak = []
    for cid, c in idx["ru"].items():
        g = BC.metric_gain(c[12], c[13], c[14])
        assert g, (cid, "метрика без числа", c[12], c[13])
        if (c[14] == "↓" and g < 2.5) or (c[14] == "↑" and g < 1.3):
            weak.append((cid, c[12], c[13], round(g, 2)))
        (h0, _), (h1, _) = BF.totals(flows[cid])
        assert h0 >= 2 * h1 and h1 >= 0.04 * h0, (cid, "часы людей «было → стало»", h0, h1)
        for lang, rx in (("ru", r"в\s+(\d+(?:[.,]\d+)?)\s+раз"), ("en", r"(\d+(?:\.\d+)?)\s*(?:times|×)")):
            m = re.search(rx, idx[lang][cid][2])
            if m:
                n = float(m.group(1).replace(",", "."))
                assert g * 0.6 <= n <= g * 1.08, (cid, lang, idx[lang][cid][2], c[12], c[13], round(g, 2))
    assert not weak, ("слабые метрики", len(weak), weak[:10])
    nd = os.path.join(_ROOT, "tools", "cases", "num")
    for f in sorted(os.listdir(nd)) if os.path.isdir(nd) else []:
        for cid, fix in json.load(open(os.path.join(nd, f), encoding="utf-8")).items():
            assert cid.split("-")[0] + ".json" == f and cid in idx["ru"], (f, cid)
            # FR-SITE301: тем же слоем правят ошибки в сценариях — агенты списком, остальное текстом
            ok = [isinstance(v, list) and v and all(isinstance(x, str) and x.strip() for x in v) if k == "agents"
                  else isinstance(v, str) and v.strip() for k, v in fix.items()]
            assert set(fix) <= set(BC.NUM_KEYS) and all(ok), (f, cid)


def test_all_cases_have_flows():
    """FR-SITE292: пошаговые данные — у всех 1000 кейсов (по файлу на подсегмент), целы на обоих языках; форма — как у принятого пилота: три этапа, 4–6 шагов «Было» и 4–7 «Стало», агенты и в «Было», и в «Стало», людям «Стало» — меньше часов, развилки —
    в этапе шага над ними, цикл начинает шаг основного ряда (иначе дуга ляжет на соседей), не больше одной развилки-исключения и одного цикла."""
    import build_case_flows as BF
    idx, flows = _index(), BF.load_flows()
    assert set(flows) == set(idx["ru"]), sorted(set(idx["ru"]) - set(flows))[:20]
    files = sorted(f for f in os.listdir(os.path.join(_ROOT, "tools", "cases", "flow")) if f.endswith(".json"))
    assert files == sorted({c.split("-")[0] + ".json" for c in idx["ru"]}), "по файлу на подсегмент"
    ready, bad = BF.ready(idx)
    assert not bad and set(ready) == set(flows), bad[:10]
    for cid, f in flows.items():
        assert len(f["stages"]) == 3 and 4 <= len(f["ops"]) <= 6 and 4 <= len(f["tobe"]) <= 7, cid
        assert any(s["x"] == "ai" for s in f["ops"]) and any(s["x"] == "ai" for s in f["tobe"]), cid
        (h0, _), (h1, _) = BF.totals(f)
        assert h1 < h0, (cid, "людям «Стало» — меньше часов", h0, h1)
        alts = loops = 0
        for steps in (f["ops"], f["tobe"]):
            for j, s in enumerate(steps):
                fork = lambda i: 0 <= i < len(steps) and (steps[i].get("par") or steps[i].get("alt"))  # noqa: E731
                if s.get("par") or s.get("alt"):
                    assert j and steps[j - 1]["s"] == s["s"] and not (s.get("par") and s.get("alt")), (cid, s["n"][0])
                if s.get("loop"):
                    # дуга стоит над своим отрезком полосы (FR-SITE352): шаги, что идут рядом, — рядом ниже и ей не мешают (снимки m01-01 и
                    # lg12-08); сам такой шаг цикла не начинает — его дуга легла бы на верхний ряд
                    assert j and not fork(j), (cid, "цикл у развилки", s["n"][0])
                if s.get("ns"):
                    assert not (s.get("a") or s.get("b")), (cid, s["n"][0])
                alts += bool(s.get("alt"))
                loops += bool(s.get("loop"))
        assert alts <= 1 and loops <= 1, cid


def test_case_story_assets():
    """FR-SITE351, FR-SITE353: стили и скрипт страницы кейса — сборка из tools/cases/story; прежнего движка схем (рилс во фрейме, веб-схема,
    12 МБ расчётов) в репозитории нет, и ни одна страница на него не ссылается. На снимках ничего не лежит, без скрипта и без движения
    страница читается."""
    import build_case_pages as P
    css, js = _read("cases/story/page.css"), _read("cases/story/page.js")
    assert css == P.story_css() and js == _read("tools/cases/story/page.js"), "cases/story — сборка, руками не правится"
    for old in ("cases/scrolly", "tools/cases/scrolly", "tools/cases/flow/out", "tools/case_flow_extract.js"):
        assert not os.path.exists(os.path.join(_ROOT, old)), old
    own = _read("tools/cases/story/page.css")
    assert "blur(" not in own and ".hero-i::" not in own and ".row a::before,.row a::after{display:none}" in own, "снимки — без вуали"
    assert ":root:not(.js) .run{height:auto}" in own and "prefers-reduced-motion:reduce" in own, "без скрипта и без движения страница читается"
    # класс лица карточки не должен перебивать значки: шрифт Font Awesome — только у <i>
    assert "setInterval" not in js and "setTimeout" not in js, "шаг — по месту на странице, без таймеров: назад — так же, как вперёд"


def test_lines_of_a_step_never_touch():
    """FR-SITE366 (владелец 29.12: «все друг на друга находит не хочу так»): место под крупное число — по самому высокому шагу, а не по первому;
    место над полосой — только там, где есть подпись возврата; просветы между строками меряет case-fit.js — и на экранах с панелями браузера."""
    js, css, fit = _read("tools/cases/story/page.js"), _read("tools/cases/story/page.css"), _read("tools/qa/case-fit.js")
    assert 'Math.max(...kinds.map(' in js and 'setProperty("--ch"' in js and "min-height:var(--ch," in css, "место — по самому высокому шагу"
    assert "--wl" in js and "var(--wl,28)" in css, "подпись под числом — в одну строку"
    for what in ("полоса → число", "число → подпись", "полоса → исполнитель", "число → исполнитель", "исполнитель → имя", "имя → текст", "заголовок → подпись возврата"):
        assert "'%s'" % what in fit, what
    for size in ("375x548", "390x664", "360x560", "1366x650"):
        assert "'%s'" % size in fit, size
    loops = 0
    for lang in ("ru", "en"):
        for cid in _index()[lang]:
            p = _page(lang, cid)
            assert ('class="wk lo"' in p) == ('class="lp' in p), (lang, cid)
            loops += 'class="wk lo"' in p
            # число и вопрос ставит innerHTML (у «%» свой просвет) — разметки в данных быть не должно
            assert not any(re.search("[<>&]", x.get("q") or x.get("n") or "") for x in _json(p, "data")["st"]), (lang, cid)
    assert 600 <= loops <= 1400, loops


# ── страница кейса ──────────────────────────────────────────────────────────

def test_case_story_pages():
    """FR-SITE351…353 (владелец 29.12: «мне кейсы вот так вот нравятся в таком формате. Давай так это сделаем»): все 1000 кейсов на двух языках —
    в новом виде. Тексты и числа — из сценария и пошаговых данных; место шага на полосе — его время, люди — оранжевые, ИИ — фиолетовый, у
    шага вне времени — капсула; часы людей и деньги — сумма шагов; английская страница — без кириллицы."""
    import build_case_flows as BF
    import build_case_pages as P
    SY, idx, flows = _story(), _index(), BF.load_flows()
    assert len(flows) == 1000
    kinds = {"scale": 0, "same": 0, "cells": 0}
    for cid, f in flows.items():
        plan = SY.plan(f, *idx["ru"][cid][11:14])
        kinds["same" if plan["same"] else "scale" if plan["scale"] else "cells"] += 1
        for li, lang in enumerate(("ru", "en")):
            c, p, where = [x.replace("\u00a0", " ") if isinstance(x, str) else x for x in idx[lang][cid]], _page(lang, cid), (lang, cid)
            t = _text(p)
            assert '<main class="st">' in p and p.count("<h1") == 1 and "/cases/scrolly/" not in p and 'class="cov"' not in p, where
            assert p.count('href="/cases/story/page.css"') == 1 and p.count('src="/cases/story/page.js"') == 1, where
            # шапка: поиск и язык — в шапке, до заголовка; окно поиска — после неё
            hdr = p[p.index('<header class="hdr"'):p.index("</header>")]
            assert 'id="cq-b"' in hdr and 'id="lang-b"' in hdr and 'class="btn cta"' in hdr and p.index('<div class="cso" id="cso" hidden') > p.index("</header>"), where
            h1 = re.search(r'<h1[^>]*><span class="l">(.*?)</span> <span class="l pv">(.*?)</span></h1>', p)
            assert h1 and " / ".join(map(_text, h1.groups())) == f["title"][li].replace("\u00a0", " "), where
            assert c[3] in t and c[15] in t and c[4] in t and c[5] in t, (where, "вопрос, лид, компания — из индекса")
            for k, s in [("a", s) for s in f["ops"]] + [("b", s) for s in f["tobe"]]:
                assert all(x.replace("\u00a0", " ") in t for x in (s["n"][li], s["w"][li], SY.drop_who(lang, s["w"][li], s["t"][li], k == "b" and s["x"] == "ai"))), (where, s["n"][li])
            # полоса: в масштабе — доли по времени, равные клетки — поровну; в сумме — вся полоса; роботы — ровно у шагов ИИ
            for cls, steps, k in (("wk-a", f["ops"], "a"), ("wk-b", f["tobe"], "b")):
                bar = re.search(r'<ol class="%s"[^>]*>(.*?)</ol>' % cls, p, re.S).group(1)
                li_ = re.findall(r'<li class="([^"]*)" style="--x:([\d.]+);--w:([\d.]+)', bar)
                assert len(li_) == len(steps), (where, cls, len(li_))
                assert bar.count("fa-robot") == (sum(s["x"] == "ai" for s in steps) if k == "b" else 0), (where, cls)
                xs, ws = [float(x) for _, x, _w in li_], [float(w) for _, _x, w in li_]
                assert xs == sorted(xs) and max(x + w for x, w in zip(xs, ws)) <= 100.01, (where, cls)
                tm = [SY.spent(s, k) for s in (SY.labor(steps, k) if plan.get("work") else steps)]     # часы людей вместо срока — FR-SITE362
                if plan["scale"]:
                    assert [" p" in a or a.endswith("p") for a, *_r in li_] == [x is None for x in tm], (where, cls, "капсула — у шага без времени")
                    big = [(x, w) for x, w in zip(tm, ws) if x and w > SY.PILL + .01]
                    assert all((a[0] - b[0]) * (a[1] - b[1]) >= -1e-6 for a in big for b in big), (where, cls, "дольше шаг — шире брусок")
                else:
                    assert max(ws) - min(ws) < .01, (where, cls, "равные клетки")
            d = _json(p, "data")
            assert len(d["st"]) == len(f["ops"]) + 1 + len(f["tobe"]) == p.count("<h3>"), (where, len(d["st"]))
            assert all(sum(k in x for k in ("n", "q", "i")) == 1 for x in d["st"]), where
            # часы людей и труд — сумма шагов; число точек — по часам, оставшихся меньше
            (h0, m0), (h1_, m1) = BF.totals(f)
            assert SY.hours(lang, h1_).replace("\u00a0", " ") in t and SY.money(lang, m0 / BF.RATE_RUB).replace("\u00a0", " ") in t and SY.money(lang, m1 / BF.RATE_RUB).replace("\u00a0", " ") in t, where
            assert d["h"][0] > d["h"][1] > 0 and 1 <= d["left"] < d["n"] <= 1200 and d["cols"] <= d["n"], (where, d["h"], d["n"])
            # похожие кейсы — до предложения; кнопок «Начать» две: на титуле и в конце
            assert 0 < p.index('class="rel"') < p.index('<section class="fin in"') and p.count('class="btn big') == 2, where
            if lang == "en":
                assert not CYR.search(re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", p, flags=re.S)) and not CYR.search(json.dumps(d, ensure_ascii=False)), where
    assert kinds["cells"] <= 120 and kinds["same"] >= 130, kinds   # равными клетками — только где сравнивать полосы по длине было бы неправдой


def test_cells_count_the_hours():
    """FR-SITE355: время шагов не складывается в срок — крупно стоят часы людей в месяц нарастающим итогом. Число не убывает и на последнем
    шаге равно тому, что стоит под точками («64,5 … вместо 296»); в кейсах в масштабе времени таких чисел нет."""
    import build_case_flows as BF
    SY, idx, n = _story(), _index(), 0
    for cid, f in BF.load_flows().items():
        cells = not SY.plan(f, *idx["ru"][cid][11:14])["scale"]
        n += cells
        for lang in ("ru", "en"):
            p = _page(lang, cid)
            d = _json(p, "data")
            st, k = d["st"], len(f["ops"])
            # число — у шага, у которого есть свои часы; у остальных — значок того, кто делает (FR-SITE363)
            own = [bool(s) and not s.get("alt") and not s.get("ns") and s[key][1] > 0 for s, key in [(s, "a") for s in f["ops"]] + [(None, "")] + [(s, "b") for s in f["tobe"]]]
            assert [bool(x.get("h")) for x in st] == [cells and x for x in own], (lang, cid)
            if not cells:
                continue
            for part, end in ((st[:k], d["h"][0]), (st[k + 1:], d["h"][1])):
                v = [x["v"] for x in part if x.get("h")]
                assert v == sorted(v) and v[-1] == end, (lang, cid, v, end)
                assert all(x["n"] == SY.hours(lang, x["v"]) and x["w"] == SY.work(lang, x["v"])["w"] for x in part if x.get("h")), (lang, cid)
    assert 60 <= n <= 120, n
    x, y = SY.work("ru", 296), SY.work("en", 1)
    assert (x["n"], x["w"], y["n"], y["w"]) == ("296", "часов работы людей в месяц", "1", "hour of\u00a0human work a month")
    assert SY.work("ru", 1304.6)["n"] == "1\u00a0304,5" or SY.work("ru", 1304.6)["n"] == "1\u00a0305"


def test_case_conclusion_is_agent_then_human():
    """FR-SITE288: вывод кейса — две фразы «… — агенту. … — человеку.» на обоих языках, строка не длиннее END_MAX; иначе данные не
    принимаются. На странице агент — фиолетовым, человек — оранжевым, как везде на сайте (FR-SITE351)."""
    import copy
    import build_case_flows as BF
    idx, f = _index(), BF.load_flows()["m09-03"]
    assert not BF.problems_of("m09-03", f, idx)
    for li, end in ((0, "План лечения — врачу. Напоминания — агенту."), (0, "Напоминания — агенту."),
                    (1, "Reminders — to the agent. Plan — to the doctor. More — to the nurse."),
                    (1, "Reminders and answers to every question — to the agent. Plan — to the doctor.")):
        g = copy.deepcopy(f)
        g["end"][li] = end
        assert any("end[%d]" % li in b for b in BF.problems_of("m09-03", g, idx)), end
    # на странице — по-русски с тире, по-английски — глагол: такое тире там калька (FR-SITE354)
    SY = _story()
    assert SY.ending("en", 0, "Reminders and answers", "to the agent") == ("Reminders and answers go", "to the agent")
    assert SY.ending("en", 1, "The treatment plan", "to the doctor") == ("The treatment plan stays", "with the doctor")
    assert SY.ending("ru", 0, "Напоминания", "агенту") == ("Напоминания", "агенту")
    ru = f["end"][0].rstrip(".").split(". ")
    en = [" ".join(SY.ending("en", k, *x.split(" — "))) for k, x in enumerate(f["end"][1].rstrip(".").split(". "))]
    for lang, want in (("ru", ru), ("en", en)):
        p = _page(lang, "m09-03")
        h = p[p.index('<section class="end">'):p.index("</h2>", p.index('<section class="end">'))]
        ln = h.split('<span class="ln">')[1:]
        assert [_text("<p>" + x) for x in ln] == want and '<em class="pv">' in ln[0] and '<em class="go">' in ln[1], (lang, ln, want)
    for a, n in (("Reminders and replies", True), ("Treatment plan", False), ("Finding cover", False), ("Pricing decisions", True), ("Calls to directors", True),
                 ("Diagnosis", False), ("Check of dates and sums", False), ("What to offer", False), ("Access", False)):
        assert SY.many(a) == n, a


# ── нюанс у шага «Стало» (FR-SITE297) ──────────────────────────────────────

def _nuances():
    import build_case_pages as P
    return P.nuances()


def test_case_nuances_data():
    """FR-SITE297: нюанс есть у каждого из 1000 кейсов — у шага «Стало», который есть в схеме (имя шага сверяется: шаг сдвинули —
    тест падает); одна-две фразы, по-русски до 220 знаков, по-английски до 240 и без кириллицы; цифры — только из самого кейса; без
    общих слов и канцелярита; о своём кейсе (есть слово из его текстов); тексты не повторяются. Проверки — tools/cases/kit/nukit.py."""
    import build_case_flows as BF
    sys.path.insert(0, os.path.join(_ROOT, "tools", "cases", "kit"))
    import nukit
    flows, nu = BF.load_flows(), _nuances()
    assert set(PILOT) <= set(nu), sorted(set(PILOT) - set(nu))
    miss = sorted(set(flows) - set(nu))
    assert not miss, ("нет нюанса", len(miss), miss[:10])
    bad = nukit.problems()
    assert not bad, (len(bad), bad[:10])


def test_case_country_neutral():
    """FR-SITE302: в кейсах нет сервисов и российской привязки (владелец 12.12: «никаких Wildberries и озон не должно быть, каких
    русских сервисов и прочего»): ни названий сервисов (Telegram — можно), ни российских законов, ведомств, реестров, городов и
    праздников — во всех полях сценария, агентах, схеме, нюансе и названиях подсегментов, по-русски и по-английски. Суммы в
    английском — в долларах. Списки названий — tools/cases/kit/neukit.py (HARD_RU, LAT_OK, HARD_EN, EN_BRANDS, MONEY_EN)."""
    import build_case_flows as BF
    sys.path.insert(0, os.path.join(_ROOT, "tools", "cases", "kit"))
    import neukit as NK
    RUB_RU = re.compile(r"₽|\bруб(?:\.|л)", re.I)
    idx = {lang: json.loads(_read("assets/cases/%s.json" % lang)) for lang in ("ru", "en")}
    flows, nu = BF.load_flows(), _nuances()
    bad = []
    for lang, d in idx.items():
        for code, pair in d["subs"].items():
            bad += ["%s %s sub: %s" % (lang, code, h) for t in pair for h in NK.hits(t, lang)]
        for c in d["cases"]:
            for t in c[2:]:
                for s in (t if isinstance(t, list) else [t]):
                    if isinstance(s, str):
                        bad += ["%s %s: %s" % (lang, c[0], h) for h in NK.hits(s, lang)]
                        if NK.MONEY_EN.search(s) or RUB_RU.search(s):  # FR-SITE304: и по-русски — доллары
                            bad.append("%s %s: рубли — %s" % (lang, c[0], s[:60]))
    for cid, f in flows.items():
        strings = [f["title"], f["kc"], f["end"]] + f["stages"]
        strings += [s[k] for s in f["ops"] + f["tobe"] for k in ("n", "w", "t", "alt", "loop", "at", "bt") if s.get(k)]
        if cid in nu:
            strings.append([nu[cid]["ru"], nu[cid]["en"]])
        for ru, en in strings:
            bad += ["ru %s flow: %s" % (cid, h) for h in NK.hits(ru, "ru")] + ["en %s flow: %s" % (cid, h) for h in NK.hits(en, "en")]
            if NK.MONEY_EN.search(en) or RUB_RU.search(ru):
                bad.append("%s flow: рубли — %s" % (cid, (en if NK.MONEY_EN.search(en) else ru)[:60]))
    # фразы, которыми кейс ищут, — теми же словами: «авито» и «осаго» в запросе понимает сам поиск (FR-SITE357, test_case_search_knows_service_names)
    for lang in ("ru", "en"):
        for cid, q in json.loads(_read("assets/cases/q-%s.json" % lang)).items():
            bad += ["%s %s фраза: %s" % (lang, cid, h) for x in q.split(" · ") for h in NK.hits(x, lang)]
    # апостроф в английском — один на весь сайт, типографский
    for n in sorted(os.listdir(os.path.join(_ROOT, "tools", "cases", "en"))):
        bad += ["en %s: прямой апостроф — %s" % (n, x) for x in re.findall(r"[^\"]{0,16}[a-z]'[^\"]{0,8}", _read("tools/cases/en/" + n))]
    # и собранные страницы: труд в месяц — в долларах на обоих языках (ставки шагов в данных — рубли, страница переводит, FR-SITE358)
    for cid in flows:
        bad += ["%s %s: ₽ на странице" % (lang, cid) for lang in ("ru", "en") if "₽" in _page(lang, cid)]
    assert not bad, (len(bad), bad[:20])
    assert BF.USD_RUB == 80 and _story().money("ru", 62125.4) == "$62\u00a0125" and _story().money("en", 62125.4) == "$62,125"


def test_cases_are_realistic():
    """FR-SITE357 (владелец 29.12: «проверь что все кейсы реалистично»): объём сходится с часами людей, один процесс не съедает время всей
    компании, людям остаётся работа, показатель — в пределах жизни. Число, которое выглядит ошибкой, но верно, — в real-ok.json с причиной."""
    import build_case_flows as BF
    sys.path.insert(0, os.path.join(_ROOT, "tools", "cases", "kit"))
    import realkit as RK
    ok = json.loads(_read("tools/cases/kit/real-ok.json"))
    idx, flows = {c[0]: c for c in json.loads(_read("assets/cases/ru.json"))["cases"]}, BF.load_flows()
    bad, used = [], set()
    for cid, f in flows.items():
        for b in RK.numbers(idx[cid], f)[1]:
            used.add(cid)
            if len(ok.get(cid, "")) < 20:
                bad.append("%s %s" % (cid, b))
    assert not bad, (len(bad), bad[:20])
    assert not set(ok) - used, ("причина есть, а находки уже нет", sorted(set(ok) - used))
    # сама проверка ловит то, ради чего написана: восемь человек не могут отдать одному процессу больше, чем работают
    c = list(idx["m06-03"])
    c[4], c[5] = "Таможенный представитель, 8 декларантов", "≈350 деклараций в месяц"
    f = json.loads(json.dumps(flows["m06-03"]))
    f["ops"][0]["a"][1] = 1500
    assert any("времени всех" in b for b in RK.numbers(c, f)[1])


def test_labor_is_priced_like_the_market():
    """FR-SITE358 (владелец 29.12: «реалистично… и ничего про русское»): час работы — от $12 до $160, администратор — не $5, юрист — не $19;
    где показатель — сам труд, он не меньше труда по шагам."""
    import build_case_flows as BF
    sys.path.insert(0, os.path.join(_ROOT, "tools", "cases", "kit"))
    import realkit as RK
    flows, idx = BF.load_flows(), {c[0]: c for c in json.loads(_read("assets/cases/ru.json"))["cases"]}
    pay = {}
    for cid, f in flows.items():
        for s in f["ops"] + f["tobe"]:
            if s["x"] == "human" and s.get("r"):
                assert RK.HOUR[0] <= s["r"] / BF.RATE_RUB <= RK.HOUR[1], (cid, s["w"][0], s["r"] / BF.RATE_RUB)
                pay.setdefault(s["w"][0], []).append(s["r"] / BF.RATE_RUB)
    for who, lo, hi in (("Администратор", 14, 20), ("Бухгалтер", 24, 40), ("Юрист", 48, 80), ("Врач", 48, 80), ("Разработчик", 45, 70)):
        assert lo <= sorted(pay[who])[len(pay[who]) // 2] <= hi, (who, pay[who])
    # стоматология: 102 часа администратора — $1 632, а не $510
    (h0, m0), (h1, m1) = BF.totals(flows["m09-01"])
    assert (h0, m0 / BF.RATE_RUB, m1 / BF.RATE_RUB) == (102, 1632, 208), (h0, m0 / BF.RATE_RUB, m1 / BF.RATE_RUB)
    # проверка ловит то, ради чего написана: поддержка на 50 400 часов в месяц не может стоить $6,5 млн в год
    assert not RK.numbers(idx["lg06-02"], flows["lg06-02"])[1]
    c = list(idx["lg06-02"])
    c[12], c[13] = "$6,5 млн", "$2,1 млн"
    assert sum("меньше самого труда" in b for b in RK.numbers(c, flows["lg06-02"])[1]) == 2


def test_case_nuance_on_page():
    """FR-SITE297, ред. 29.12: нюанс — одна-две фразы под выводом кейса, один на страницу, на обоих языках, без подписи «Нюанс»."""
    nu = _nuances()
    assert len(nu) == 1000
    for cid, x in sorted(nu.items()):
        for lang in ("ru", "en"):
            p = _page(lang, cid)
            end = p[p.index('<section class="end">'):p.index('<div class="rel">')]
            m = re.findall(r'<p class="nu r" style="--d:1">(.*?)</p>', end)
            assert len(m) == p.count('class="nu ') == 1 and _text(m[0]) == x[lang].replace("\u00a0", " "), (lang, cid)
            assert "Нюанс" not in end and "The catch" not in end, (lang, cid)


def test_no_whatsapp_in_cases():
    """FR-SITE298: в кейсах WhatsApp заменён на Telegram (владелец 11.12: «вотсап на тг»). Пара «WhatsApp и Telegram» — один Telegram,
    союз в перечне остаётся, системы без повтора, «Telegram-канал» не склеивается с чатом. Слова WhatsApp нет ни в индексе кейсов, ни в
    слоях сайта (переводы, схемы, цифры, нюансы), ни на страницах и в лентах главной. «Запись в ватсапе» находит такой кейс и без этого
    слова во фразах: поиск подменяет его сам (say в sem.js, test_case_search_knows_service_names)."""
    import build_cases as B
    f = B.no_whatsapp
    assert f("WhatsApp, Telegram, телефония", True) == "Telegram, телефония"
    assert f("Авито, Telegram, VK, WhatsApp", True) == "Авито, Telegram, VK"
    assert f("отвечает в WhatsApp и Telegram, а сложное — администратору") == "отвечает в Telegram, а сложное — администратору"
    assert f("в VK, WhatsApp и Telegram") == "в VK и Telegram" and f("в VK, Telegram и WhatsApp") == "в VK и Telegram"
    assert f("в WhatsApp, ВКонтакте или Telegram — сразу") == "в Telegram или ВКонтакте — сразу"
    assert f("replies in WhatsApp and Telegram") == "replies in Telegram" and f("смету в WhatsApp: что") == "смету в Telegram: что"
    assert f("пишет в WhatsApp и Telegram-канал") == "пишет в Telegram и Telegram-канал"
    wa = re.compile("whatsapp", re.I)
    files = [os.path.join(_ROOT, "assets", "cases", l + ".json") for l in ("ru", "en")] + [os.path.join(_ROOT, "index.html")]
    for d in ("en", "flow", "num", "nuance"):
        p = os.path.join(_ROOT, "tools", "cases", d)
        files += [os.path.join(p, n) for n in sorted(os.listdir(p)) if n.endswith(".json")]
    bad = [os.path.relpath(p, _ROOT) for p in files if wa.search(open(p, encoding="utf-8").read())]
    for top in (os.path.join(_ROOT, "cases"), os.path.join(_ROOT, "cases", "ru")):
        for cid in sorted(os.listdir(top)):
            p = os.path.join(top, cid, "index.html")
            if os.path.exists(p) and wa.search(open(p, encoding="utf-8").read()):
                bad.append(os.path.relpath(p, _ROOT))
    assert not bad, "WhatsApp: " + ", ".join(bad[:10])


def test_case_header_cta():
    """FR-SITE300: кнопка в шапке кейса — «ИИ-трансформация» / «AI Transformation», как на главной (владелец 11.12: «"ИИ диагностика"
    неровно и пусть будет ИИ-трансформация»). Неразрывного дефиса «‑» на страницах кейсов нет: в JetBrains Mono его нет, и он
    рисовался чужим шрифтом."""
    want = {"ru": "ИИ-трансформация", "en": "AI Transformation"}   # ред. 14.12 (FR-SITE312) и 23.12 (FR-SITE328)
    cta = re.compile(r'<a class="btn cta" href="([^"]+)"><span>([^<]+)</span>')   # надпись — в своём span: её середину держит CSS (FR-SITE365)
    nb = []
    for lang, top in (("en", os.path.join(_ROOT, "cases")), ("ru", os.path.join(_ROOT, "cases", "ru"))):
        for cid in sorted(os.listdir(top)):
            p = os.path.join(top, cid, "index.html")
            if not re.match(r"^[a-z]+\d\d-\d\d$", cid) or not os.path.exists(p):
                continue
            h = open(p, encoding="utf-8").read()
            m = cta.search(h)
            # ред. 13.12 (FR-SITE306): шапка, первый экран и оффер кейса — во вход стратегии, как на главной; ред. 23.12 (FR-SITE330):
            # с бесплатного первого процесса, как обещает финал кейса
            entry = "https://strategy.andre.technology/?pkg=interview&amp;lang=" + lang
            assert m and m.group(2) == want[lang] and m.group(1) == entry, (lang, cid, m and m.groups())
            assert h.count('href="%s"' % entry) == 3 and "maturity.andre.technology" not in h, (lang, cid)
            assert "собирательн" not in h and "composite example" not in h, ("подписи «собирательный пример» нет (FR-SITE305)", lang, cid)
            if "\u2011" in h:
                nb.append((lang, cid))
    assert not nb, nb[:5]


def test_case_offer_matches_home():
    """FR-SITE316 → FR-SITE328: финал кейса говорит то же, что главная, — рост без роста штата и план ИИ-трансформации под компанию;
    «ИИ-стратегии» и «AI-First» в нём нет. FR-SITE322: бесплатны диагностика и первый процесс, как в ценах и на последнем экране
    главной. «За один платёж» — тоже нет: за план платят один раз, за работу ИИ-сотрудников — в месяц (ред. FR-SITE343)."""
    want = {"ru": ("Масштабируйте бизнес без роста штата", "Диагностика и первый процесс — бесплатно, дальше — план ИИ-трансформации под вашу компанию."),
            "en": ("Scale your business, not your headcount", "The assessment and your first process are free. Then you get an AI transformation plan built around your company.")}
    for lang in ("ru", "en"):
        off = _page(lang, PILOT[0])
        off = off[off.index('<section class="fin in" id="offer">'):off.index("</section>", off.index('<section class="fin in" id="offer">'))]
        of = html_lib.unescape(re.sub(r"</?span[^>]*>", "", off))
        assert all(w in of.replace("\u00a0", " ") for w in want[lang]), (lang, of)
        assert " — " not in of and ("\u00a0— " in of or lang == "en"), (lang, "перед тире — неразрывный пробел: строка не начинается с тире; по-английски тире нет")
        assert not re.search("ИИ-стратеги|AI strategy|AI-First|один платёж|one payment", of), (lang, of)


def test_case_numbers_formatted():
    """FR-SITE320: часы на страницах кейсов — с тысячами, как деньги рядом («14 200 ч» / «14,200 h», а не «14200 ч»), и без «2 дн..». Проверяем
    видимый текст всех страниц и данные счётчика."""
    SY = _story()
    assert [SY.hours("ru", x) for x in (14200, 1305, 35.5, 35.6, 102.2, 0.3)] == ["14\u00a0200", "1\u00a0305", "35,5", "35,5", "102", "0,3"]
    assert [SY.hours("en", x) for x in (14200, 1305, 35.5, 7.9)] == ["14,200", "1,305", "35.5", "8"]
    bad = []
    for lang in ("ru", "en"):
        for cid in _index()[lang]:
            s = _page(lang, cid)
            vis = html_lib.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script\b[^>]*>.*?</script>", "", s, flags=re.S)))
            if re.search(r"\d{4,} (ч|h|час|hour)", vis) or any(re.search(r"\d{4,}", x.get("n", "")) for x in _json(s, "data")["st"]):
                bad.append((lang, cid, "часы без тысяч"))
            if re.search(r"[^.]\.\.(?!\.)", vis):
                bad.append((lang, cid, "две точки"))
    assert not bad, bad[:10]


def test_case_photo_shows_the_face():
    """FR-SITE352: у каждого из 1000 снимков известно, где лицо (tools/cases/face.json), и на титуле компьютера оно видно целиком: рамка почти
    квадратная, от кадра 16 : 9 видна половина. Телефон — test_render_case_photo_on_the_phone."""
    import build_case_pages as P
    assert set(P.FACE) == set(_index()["ru"])
    for cid, (x, y, w) in P.FACE.items():
        assert .5 < x < .8 and .05 < y < .4 and .08 < w < .25, (cid, x, y, w)
        for ar in (.8, .86, .93):   # рамка на 1440 × 900, 1280 × 720, 1024 × 768
            left = (16 / 9 - ar) * P.story_face(cid) / 100   # доля кадра, ушедшая за левый край (в высотах рамки)
            a, b = 16 / 9 * (x - w / 2) - left, 16 / 9 * (x + w / 2) - left
            assert a > .02 and b < ar - .02, (cid, ar, round(a, 3), round(b, 3))


def test_case_scenario_fixes():
    """FR-SITE301: ошибки в самих сценариях кейсов (список в tools/cases/kit/nuance-review.md) исправлены слоями сайта (владелец
    11.12: «правь ошибки»): поля сценария — tools/cases/num, перевод — tools/cases/en, схема — tools/cases/flow, нюанс — его файл.
    Проверяем по собранному индексу кейсов (RU и EN) и по схемам. Правила одной страны, на которых держались исправления 11.12 (реестр
    инвестсоветников, критерии одного экзамена, выписка без имени, «Мой налог», поверка), 29.12 сменились общими (FR-SITE357)."""
    import build_cases as B
    case = {}
    for lang in ("ru", "en"):
        for c in json.loads(_read("assets/cases/%s.json" % lang))["cases"]:
            case[(lang, c[0])] = dict(zip(B.TEXT, c[2:2 + len(B.TEXT)]), hook=c[-1])

    def flow(cid):
        return json.loads(_read("tools/cases/flow/%s.json" % cid.split("-")[0]))[cid]

    def step(cid, ref):
        return flow(cid)["ops" if ref[0] == "O" else "tobe"][int(ref[1:])]

    def nuance(cid):
        return json.loads(_read("tools/cases/nuance/%s.json" % cid.split("-")[0]))[cid]

    def text(cid, lang="ru"):  # всё о кейсе одной строкой: сценарий, схема и нюанс
        li, f, nu = (0 if lang == "ru" else 1), flow(cid), nuance(cid)
        parts = [json.dumps(case[(lang, cid)], ensure_ascii=False), f["end"][li], f["title"][li], f["kc"][li], nu[lang]]
        parts += [st[li] for st in f["stages"]] + ([nu["n"]] if lang == "ru" else [])
        parts += [s[k][li] for s in f["ops"] + f["tobe"] for k in ("n", "w", "t", "alt", "loop") if s.get(k)]
        return " ".join(parts)

    ru = lambda cid, k: case[("ru", cid)][k]  # noqa: E731
    # по существу
    assert "ставит диагноз" not in text("md18-08") and "назначает лечение" in ru("md18-08", "human")
    assert "с лицензией" in ru("s03-08", "company")   # планы и советы по деньгам — работа с лицензией; как она называется, в каждой стране своё
    assert "формулировка проблемы" not in text("s05-03") and "главная мысль, доводы, примеры и связь между ними" in ru("s05-03", "to_be")
    assert "по выписке из реестра недвижимости" in ru("m07-05", "to_be") and "берёт выписку из реестра" in step("m07-05", "T2")["t"][0]
    assert "допускающий выдаёт" not in text("lg15-02") and step("lg15-02", "T3")["w"][0] == "Начальник участка"
    assert "Мой налог" not in text("lg16-07") and "My Tax" not in text("lg16-07", "en") and "разрешение на работу" in ru("lg16-07", "to_be")
    assert "продлени" not in text("md09-06") and "renewal" not in text("md09-06", "en").lower()
    assert "Агент сроков и загрузки документов" in ru("md09-06", "agents")
    assert "калибровку в аккредитованную лабораторию, а на обслуживание — в сервисную фирму" in ru("sm05-10", "to_be")
    assert "премиям и штрафам по договору" in ru("sm03-10", "to_be")
    assert "декабре–феврале" in ru("m18-05", "to_be") and not re.search("октябр|ноябре|летом", text("m18-05"), re.I)
    assert "уполномоченн" not in text("lg07-07").lower() and "authorized" not in text("lg07-07", "en").lower()
    # роли и шаги
    assert step("lg08-02", "T4")["w"][0] == "Координатор" and "до врача" in step("lg08-02", "T4")["t"][0].lower(), "критический результат врачу передаёт человек"
    assert step("lg16-03", "T3")["w"][0] == "Начальник смены"
    assert re.search("зовёт администратора.* врача", step("sm05-05", "T2")["t"][0]), "врача зовёт администратор, а не агент"
    assert (step("m16-02", "T6")["x"], step("sm18-01", "T0")["x"]) == ("ai", "ai")
    assert "Простоять без клиента" not in [s["n"][0] for s in flow("m12-05")["tobe"]]
    # цифры и текст
    assert "28 часов" in ru("s10-08", "as_is") and "3 рабочих дня" not in ru("sm15-01", "as_is")
    assert "в 4,5 раза" in ru("sm16-02", "title") and "78% fewer" in case[("en", "sm16-02")]["title"]   # «в 4,5 раза меньше» (FR-SITE361)
    assert "6 млрд" not in ru("lg13-09", "company") and "150 заказов" not in ru("sm15-06", "company")
    assert "вместо 2" not in ru("sm01-10", "title") and "на 10 дней вперёд" in ru("sm01-10", "title")
    assert "у ушедших" not in text("s10-09")
    # «негатив» — по-человечески: плохие отзывы, жалобы; прилагательное в метрике («доля негативных отзывов») остаётся
    for cid in ("s15-05", "s14-10", "s19-05", "m09-09"):
        assert "негатив" not in text(cid).lower(), cid
    noun = re.compile("негатив(?!н)", re.I)
    files = [os.path.join(_ROOT, "assets", "cases", "ru.json")]
    for d in ("flow", "nuance"):
        p = os.path.join(_ROOT, "tools", "cases", d)
        files += [os.path.join(p, n) for n in sorted(os.listdir(p)) if n.endswith(".json")]
    bad = [os.path.relpath(p, _ROOT) for p in files if noun.search(open(p, encoding="utf-8").read())]
    assert not bad, bad


def test_case_without_flow_keeps_old_page():
    """FR-SITE288: пока у кейса нет пошаговых данных (или они устарели) — простая страница FR-SITE287. С FR-SITE292 данные есть у всех
    1000 кейсов, поэтому простую страницу собираем сами — сборка должна уметь её и дальше (новый сценарий в каталоге без шагов)."""
    import build_case_flows as BF
    import build_case_pages as BP
    flows, data = BF.load_flows(), BP.load()
    cid = next((c for c in sorted(_index()["ru"]) if c not in flows), "s01-01")
    for lang in ("ru", "en"):
        c = next(x for x in data[lang]["cases"] if x[0] == cid)
        p = _page(lang, cid) if cid not in flows else BP.case_page(lang, data[lang], c, None)
        assert '<main class="st">' not in p and "/cases/story/" not in p and "/cases/cases.css" in p, (lang, cid)
        assert "<h1>%s</h1>" % html_lib.escape(c[2]) in p and "ask=%s#cases" % cid in p, (lang, cid)
        for text in [c[3], c[4], c[6], c[7], c[8], c[10], c[11], c[12], c[13]] + c[9]:   # весь сценарий — текстом: там это единственный рассказ
            assert html_lib.escape(text) in p, (lang, cid, text[:40])


def _jpeg_size(path):
    """Ширина и высота JPEG по маркеру SOF — без Pillow (тесты без зависимостей)."""
    with open(path, "rb") as f:
        b = f.read(64 * 1024)
    assert b[:2] == b"\xff\xd8", path
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        m, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
        if m in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
        i += 2 + n
    raise AssertionError("нет SOF: " + path)


def test_case_images():
    """FR-SITE289: у каждого из 1000 сценариев — картинка 1600 × 900 (не тяжелее 220 КБ); она на титуле каждой страницы кейса,
    в превью ссылки (og:image с размером, twitter:image, image в JSON-LD) и в окне кейса на главной."""
    import build_case_images as BI
    idx = _index()
    problems, _, _ = BI.run(BI.SRC, check=True)
    assert not problems, problems[:5]
    for cid in sorted(idx["ru"]):
        f = os.path.join(_ROOT, "assets", "cases", "img", cid + ".jpg")
        assert os.path.getsize(f) <= 220 * 1024, (cid, os.path.getsize(f))
        if cid in PILOT or cid.endswith("-01"):
            assert _jpeg_size(f) == (1600, 900), (cid, _jpeg_size(f))
        url = "https://andre.technology/assets/cases/img/%s.jpg" % cid
        for lang in ("ru", "en"):
            p, where = _page(lang, cid), (lang, cid)
            assert '<meta property="og:image" content="%s">' % url in p and '<meta name="twitter:image" content="%s">' % url in p, where
            assert '<meta property="og:image:width" content="1600">' in p and '"image":"%s"' % url in p, where
            # на титуле снимок — рядом с заголовком, на нём ничего не лежит (FR-SITE351)
            assert p.count('<figure class="hero-i r"><img src="/assets/cases/img/%s.jpg" alt="" width="1600" height="900"' % cid) == 1, where
    home = _read("index.html")
    # с FR-SITE293 кейс из окна поиска главной открывается своей страницей — картинка на её обложке (проверено выше), в окне — миниатюры
    assert "function cxShow(" not in home and "b.innerHTML = '<img src=\"/assets/cases/thumb/' + c[0] + '.jpg\"" in home, "окно кейсов — миниатюры, кейс — страницей"


def test_case_cards_and_header_search():
    """FR-SITE290 (владелец 10.12: «карточки с картинками… когда поиск открывает человек — без описаний, только тайтлы и картинка»;
    «стрелка должна быть, что можно нажать, минималистичная»): карточка кейса — миниатюра картинки сценария (640 × 360) и заголовок,
    со стрелкой — в оглавлениях, в лентах «Похожие кейсы», в найденном на страницах кейсов и в окне кейсов главной.
    FR-SITE291 («поиск всегда справа вверху и даже на главной — иконка»; «Ru/En поле со списком»): у всех страниц кейсов и
    оглавлений поиск и язык списком — в шапке; на главной в шапке — лупа, она открывает поиск кейсов."""
    import build_case_images as BI
    idx = _index()
    for cid in sorted(idx["ru"])[::50] + PILOT[:1]:
        t = os.path.join(_ROOT, "assets", "cases", "thumb", cid + ".jpg")
        assert _jpeg_size(t) == (BI.TW, BI.TH) and os.path.getsize(t) <= 60 * 1024, (cid, os.path.getsize(t))
    card = re.compile(r'<li><a href="(/cases/(?:ru/)?([a-z]{1,2}\d\d-\d\d)/)"><img src="/assets/cases/thumb/\2\.jpg" alt="" width="640" '
                      r'height="360" loading="lazy" decoding="async"><span>[^<]+</span></a></li>')
    for lang, hub in (("ru", "cases/ru/index.html"), ("en", "cases/index.html")):
        h = _read(hub)
        assert len(card.findall(h)) == 1000 and "fa-solid" not in h[h.index("<main"):], (lang, "оглавление — карточки с картинками")
        for cid in ("s01-01", "m09-03", "lg20-10"):
            p, where = _page(lang, cid), (lang, cid)
            strip = p[p.index('<ul class="row"'):]
            strip = strip[:strip.index("</ul>")]
            assert len(card.findall(strip)) == 24, (where, "лента похожих — карточки с картинками")
            hdr = p[p.index('<header class="hdr"'):p.index("</header>")]
            assert 'id="cq-b"' in hdr and 'id="lang-b"' in hdr and 'id="lang-m"' in hdr, (where, "лупа и язык списком — в шапке")
            assert 'id="cq"' in p[p.index('<div class="cso" id="cso" hidden'):], (where, "строка поиска — в окне поиска")
            assert '<span class="lang"><a' not in p, (where, "без «EN | RU»")
    js = _read("cases/cases.js")
    assert "a.innerHTML = '<img src=\"/assets/cases/thumb/' + h[2][0] + '.jpg\"" in js, "найденное — карточками с картинкой"
    assert "if (lb && lm) {" in js, "язык списком — на всех страницах кейсов"
    css = _read("cases/cases.css")
    assert ".list a::before, .row a::before { content: \"\"; position: absolute; right: 0.95rem; bottom: 1rem;" in css
    assert ".hdr { position: sticky; top: 0;" in css, "поиск всегда сверху"
    home = _read("index.html")
    hdr = home[home.index('<header class="hdr">'):home.index("</header>")]
    assert hdr.index('id="hdr-q"') < hdr.index('id="lang"'), "лупа — справа вверху, перед языком"
    # FR-SITE293: кейс из поиска и с экрана кейсов — полная страница со схемой, не короткая карточка в окне; списки — без «Показать ещё»
    assert "function cxShow(" not in home and 'id="cx-case"' not in home and "cx-more" not in home, "кейс в окне поиска убран"
    assert "function cxMore() {" in home and "new IntersectionObserver(" in home, "окно кейсов догружается при листании"
    assert "hits.slice(0, 40)" not in js and "var more = function () {" in js, "найденное на страницах кейсов — без потолка, догрузкой"
    assert "if ($('#hdr-q')) $('#hdr-q').addEventListener('click', function () { cxOpen(''); });" in home


def test_search_is_icon_and_overlay():
    """FR-SITE296 (владелец 11.12: «таак не должно быть, просто иконка поиска и нажимаешь»; «по два будут в ряд, а не три, и сам элемент
    поиска огромный — посмотри размеры в меню»; «Такого кейса пока нет… по середине надо»; «из статьи… уйти из поиска по крестику — и ты
    в статье окажешься»): в шапке страниц кейсов и оглавлений — только лупа; поиск — окно на весь экран после шапки: строка 44 px с крестиком,
    найденное — по две карточки в ряд, «нет такого кейса» — по центру; стили окна одни на страницах кейсов и в оглавлении
    (сборка вставляет build_case_pages.SO_CSS); окно кейсов главной — тех же размеров и тоже по две в ряд."""
    import build_case_pages as BP
    for lang, hub in (("ru", "cases/ru/index.html"), ("en", "cases/index.html")):
        pages = [(hub, _read(hub))] + [(cid, _page(lang, cid)) for cid in ("s01-01", "m09-03", "lg20-10")]
        for where, p in pages:
            hdr = p[p.index('<header class="hdr"'):p.index("</header>")]
            assert '<a class="cq-b" id="cq-b" href="' in hdr and 'aria-controls="cso"' in hdr, (lang, where, "в шапке — лупа")
            assert "<form" not in hdr and "<input" not in hdr, (lang, where, "в шапке — без строки поиска")
            ov = p[p.index('<div class="cso" id="cso" hidden role="dialog" aria-modal="true"'):]
            ov = ov[:ov.index('<ul class="cres list" id="cres" hidden></ul>')]
            assert 'id="cq"' in ov and 'class="cso-x" id="cso-x"' in ov and 'class="cnone" id="cnone" hidden' in ov, (lang, where)
            assert p.count('id="cres"') == 1 and p.count('id="cnone"') == 1, (lang, where, "найденное и «нет кейса» — только в окне")
    assert BP.SO_CSS in _read("cases/cases.css") and BP.SO_CSS in _read("cases/story/page.css"), "стили окна — одни на все страницы"
    for rule in (".cso .cform{display:flex;align-items:center;gap:.6rem;width:auto;height:44px;",
                 ".cso .cres{position:static;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));",
                 "text-align:center;", "@media (max-width:600px){.cso .cres{grid-template-columns:minmax(0,1fr)}"):
        assert rule in BP.SO_CSS, rule
    js = _read("cases/cases.js")
    for code in ("var openS = function (q) {", "var closeS = function () {", "qx.addEventListener('click', closeS);",
                 "if (ev.key === 'Escape' && !ov.hidden) closeS();"):
        assert code in js, code
    home = _read("index.html")
    assert ".cx-q { display: flex; align-items: center; gap: 0.6rem; height: 44px;" in home, "строка поиска главной — 44 px"
    assert ".cx-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.7rem; }" in home, "главная — по две в ряд"
    assert ".cx-empty { grid-column: 1 / -1;" in home, "главная: «нет кейса» — во всю ширину сетки"


# ── расчёты страницы кейса (FR-SITE352) ──────────────────────────────────────

def test_story_clock():
    """FR-SITE352: счётчик говорит, как человек: до минуты — секунды, до часа — минуты, до дня — часы, дальше — дни; слово — в своей форме;
    весь процесс короче двух часов — только минуты («68 минут» после «58»); часов в кейсе «в часах» — до трёх суток; десятые — у коротких
    чисел и когда «30 дней» иначе стояло бы на месте."""
    SY = _story()
    c = lambda *a: " ".join((SY.clock(*a)["n"], SY.clock(*a)["w"]))  # noqa: E731
    assert [c("ru", m, "hour", t) for m, t in ((.25, 30), (2.5, 30), (68, 85), (90, 1000), (150, 1000), (47 * 60, 9e9), (80 * 60, 9e9))] == [
        "15 секунд", "2,5 минуты", "68 минут", "1,5 часа", "2,5 часа", "47 часов", "3,3 дня"]
    assert [c("en", m, "day", 9e9) for m in (30, 240, 480, 1200, 6720, 14640)] == ["30 minutes", "4 hours", "1 day", "2.5 days", "14 days", "30.5 days"]
    assert [SY.word("ru", x, ["день", "дня", "дней"]) for x in (1, 2, 5, 11, 21, 22, 112, 2.5)] == ["день", "дня", "дней", "дней", "день", "дня", "дней", "дня"]


def test_counter_never_goes_back():
    """FR-SITE352 (ред. 29.12): крупное число шага не меньше предыдущего — «14,1 часа», а потом «14 часов» читается как ошибка. Соседи,
    округлившиеся одинаково, — с десятыми оба; перед сроком из цифры результата число не больше него. Все кейсы, оба языка."""
    import build_case_flows as BF
    SY, idx, n = _story(), _index(), 0
    big = lambda ts, unit, end=None: ["%s %s" % (x["n"], x["w"]) for x in SY.run("ru", ts, unit, ts[-1], end)]  # noqa: E731
    assert big([0, 13.6 * 60, 13.9 * 60, 14.2 * 60], "hour") == ["0 часов", "13,6 часа", "13,9 часа", "14 часов"]
    assert big([30.12 * 480, 30.22 * 480, 30.23 * 480], "day", {"n": "30", "w": "дней"}) == ["30 дней"] * 3
    assert big([0, 5 * 480, 5 * 480, 8 * 480], "day") == ["0 дней", "5 дней", "5 дней", "8 дней"], "шаги одновременно — число то же"
    units = ["sec", "min", "hour", "day_"]
    for cid, f in BF.load_flows().items():
        P = SY.plan(f, *idx["ru"][cid][11:14])
        if not P["scale"]:
            continue
        for lang in ("ru", "en"):
            say = (SY.EFFORT if P.get("work") else SY.SINCE)[lang]      # под числом — «2 дня с начала» (FR-SITE360)
            form = {say % w: k for k in units for w in SY.TXT[lang][k]}
            # последнее число — словами цифры результата: «3 недели» после «19 дней» — сравниваем в днях
            long = {say % w for v in SY.KP[lang].values() if v[2] not in (1, 60) for w in v[0]} - set(form)
            form.update({w: "day_" for w in long})
            st, k = _json(_page(lang, cid), "data")["st"], len(f["ops"])
            for part in (st[:k], st[k + 1:]):
                assert all(x["w"] in form for x in part if x.get("n")), (lang, cid, [x["w"] for x in part if x.get("n")])
                xs = [(form[x["w"]], x["v"] / SY.DAY[f["unit"]] if x["w"] in long else SY.value(x["n"]), x["n"] + " " + x["w"]) for x in part if x.get("n")]
                for a, b in zip(xs, xs[1:]):
                    n += 1
                    if a[0] == b[0]:
                        assert a[1] <= b[1] + 1e-9, (lang, cid, a[2], b[2])
                    else:
                        assert units.index(a[0]) < units.index(b[0]), (lang, cid, a[2], b[2])
    assert n > 10000, n


def test_step_without_its_own_time_shows_who_does_it():
    """FR-SITE363 (персона 29.12, Игорь: «“Утвердить закупку” и “Купить детали” — оба “3,1 дня с начала”»): крупное число — только у шага, который к счёту
    что-то добавил; у остальных — значок того, кто его делает. Часы людей стоят на шагах людей. Все кейсы, оба языка."""
    import build_case_flows as BF
    SY, idx, icons = _story(), _index(), 0
    for cid, f in BF.load_flows().items():
        P = SY.plan(f, *idx["ru"][cid][11:14])
        own = lambda s, k: (s[k][1] and not s.get("ns") and not s.get("off")) if P.get("work") or not P["scale"] else SY.spent(s, k)  # noqa: E731
        for lang in ("ru", "en"):
            st, k = _json(_page(lang, cid), "data")["st"], len(f["ops"])
            for x, s, side in [(x, s, "a") for x, s in zip(st[:k], f["ops"])] + [(x, s, "b") for x, s in zip(st[k + 1:], f["tobe"])]:
                if s.get("alt"):
                    assert x.get("q") and not x.get("n"), (lang, cid, s["n"][0])
                    continue
                if x.get("n"):
                    assert own(s, side), (lang, cid, s["n"][0], "число у шага без своего времени", x)
                else:
                    icons += 1
                    assert x["i"].startswith("fa-") and x["c"] == (s["x"] if side == "b" and s["x"] in ("ai", "system") else ""), (lang, cid, s["n"][0], x)
    assert icons > 1500, icons


_PERSON = re.compile(r"человек|\bлюд|менеджер|администратор|специалист|сотрудник|врач|мастер|оператор|инженер|бухгалтер|юрист|аналитик|хозя|владел|собственник|"
                     r"руководител|диспетчер|тренер|продав[ец]|консультант|редактор|дизайнер|водител|репетитор|преподавател|кладовщик|флорист|хостес|старший", re.I)


def test_people_hours_stand_on_people_steps():
    """FR-SITE363: там, где счётчик ведёт часы людей, у шага агента они стоят, только если человек прямо назван в его тексте (сверяет, читает,
    подтверждает), — иначе «36 часов работы людей» растут на шаге, где никто из людей не работает."""
    import build_case_flows as BF
    SY, idx, bad = _story(), _index(), []
    for cid, f in BF.load_flows().items():
        plan = SY.plan(f, *idx["ru"][cid][11:14])
        if plan["scale"] and not plan.get("work"):
            continue
        roles = {w[:5] for s in f["ops"] + f["tobe"] if s["x"] == "human" for w in re.findall("[а-яё]{4,}", s["w"][0].lower())}
        bad += [(cid, i, s["b"][1], s["t"][0]) for i, s in enumerate(f["tobe"]) if s["x"] == "ai" and s.get("b") and s["b"][1]
                and not _PERSON.search(s["t"][0]) and not any(r in s["t"][0].lower() for r in roles)]
    assert not bad, (len(bad), bad[:5])


def test_similar_cases_are_similar_by_meaning():
    """FR-SITE364 (персона 29.12, Марк: «“SIMILAR CASES” под кейсом о поддержке — в основном магазины, салоны и химчистки»): лента идёт по смыслу, порядок
    посчитан заранее (near.json) и один у двух языков; кейса самого по себе в ней нет; свой вид бизнеса её не занимает целиком."""
    near = json.loads(_read("tools/case-search/near.json"))["near"]
    ids = set(_index()["ru"])
    assert set(near) == ids
    own = 0
    for cid, row in near.items():
        got = row.split()
        assert len(got) == 24 == len(set(got)) and cid not in got and set(got) <= ids, (cid, got)
        own += sum(x.split("-")[0] == cid.split("-")[0] for x in got)
    assert 2 < own / 1000 < 7, own      # свои — рядом, но не вся лента: раньше первыми шли все девять
    for cid in ("m09-01", "m16-03", "lg15-02", "s01-06"):
        for lang in ("ru", "en"):
            p = _page(lang, cid)
            strip = p[p.index('<ul class="row"'):]
            assert re.findall(r'href="/cases/(?:ru/)?([a-z]{1,2}\d\d-\d\d)/"', strip[:strip.index("</ul>")]) == near[cid].split(), (lang, cid)
    assert near["m09-01"].split()[0] == "m12-05", "неявки у стоматолога → неявки у грумера"
    assert {"s11-04", "md17-02", "lg03-05"} <= set(near["m16-03"].split()[:6]), "ответы покупателям → ответы подписчикам, ученикам, мерчантам"


def test_number_of_a_step_says_what_it_is():
    """FR-SITE360: под крупным числом шага написано, что это, — «20 дней с начала» / “20 days in”: персоны 29.12 читали его как длительность самого
    шага («перенести приём — 20,2 часа?») и считали ошибкой. В кейсах, где заголовок — часы работы, — «16 часов работы людей с начала»."""
    SY = _story()
    assert (SY.SINCE["ru"] % "дней", SY.SINCE["en"] % "days") == ("дней с\u00a0начала", "days\u00a0in")
    assert (SY.EFFORT["ru"] % "часов", SY.EFFORT["en"] % "hours") == ("часов работы людей с\u00a0начала", "hours of\u00a0human work so\u00a0far")
    st = {lang: _json(_page(lang, "m09-01"), "data")["st"] for lang in ("ru", "en")}
    for lang, tail in (("ru", "с\u00a0начала"), ("en", "\u00a0in")):
        steps = [x for x in st[lang] if x.get("n") and not x.get("k")]      # k — экран с результатом: там «4% вместо 16%»
        assert len(steps) > 6 and all(x["w"].endswith(tail) for x in steps), steps


def test_headline_hours_are_the_hours_on_the_strip():
    """FR-SITE362 (персоны 29.12: «“ready in 3” hours, and the clock stops at 4.8»): если цифра результата — часы работы на одну штуку, полоса и счётчик
    ведут часы людей: последнее число — ровно то, что в заголовке, а часы в месяц, делённые на число штук, дают его же (±10 %)."""
    import build_case_flows as BF
    SY, idx, flows, n = _story(), _index(), BF.load_flows(), 0
    for cid, f in flows.items():
        c = idx["ru"][cid]
        if not f.get("per"):
            continue
        n += 1
        P = SY.plan(f, *c[11:14])
        assert P.get("work") and P["same"], cid
        for x, y, side in zip(SY.each(f), P["same"], "ab"):
            assert abs(x - y) <= .1 * y, (cid, side, "на штуку %.1f мин, в заголовке — %.1f" % (x, y))
        for lang in ("ru", "en"):
            st, k, w = _json(_page(lang, cid), "data")["st"], len(f["ops"]), idx[lang][cid]
            for part, was in ((st[:k], w[12]), (st[k + 1:], w[13])):
                last = [x for x in part if x.get("n")][-1]
                a, b = SY.nominal(lang, was), SY.EFFORT[lang]
                assert (last["n"], last["w"]) == (a["n"], b % a["w"]), (lang, cid, last, a)
    assert n >= 70, n
    # отчёт одному клиенту: «16 ч → 3 ч», пять клиентов — по 2, 8, 12, 14 и 16 часов с начала, а не «2 дня» и не «4,8 часа»
    st = _json(_page("ru", "s01-06"), "data")["st"]
    assert [x.get("n") for x in st[:5]] == ["2", "8", "12", "14", "16"] and st[-1]["n"] == "3", st
    # проверка сама ловит ошибку: другое число клиентов — часы больше не сходятся с заголовком
    broken = dict(flows["s01-06"], per=9)
    assert any("на одну штуку" in x for x in BF.problems_of("s01-06", broken, {k: {"s01-06": idx[k]["s01-06"]} for k in ("ru", "en")})), "лишняя штука — часы не сходятся"


def test_headline_time_is_seen_on_the_strip():
    """FR-SITE362: срок из заголовка — «за 2 дня вместо 12» — читатель находит на счётчике: либо это вся полоса, либо шаг, к концу которого
    прошло столько же (±15 %), либо расстояние между двумя шагами («после замера»). Не нашлось — цифра в заголовке ничем не подтверждена."""
    import build_case_flows as BF
    SY, idx, n, bad = _story(), _index(), 0, []
    for cid, f in BF.load_flows().items():
        c = idx["ru"][cid]
        P = SY.plan(f, *c[11:14])
        if not P["scale"] or P["same"] or SY.PER["ru"].search(c[11]):
            continue
        a, b = SY.minutes("ru", c[12], f["unit"]), SY.minutes("ru", c[13], f["unit"])
        if not a or not b:
            continue        # не срок: доля, деньги, штуки
        n += 1
        for part, k, xs in (("ops", "a", a), ("tobe", "b", b)):
            end = [0] + SY.Lane(f[part], k, f["unit"], True).end
            if not any(abs(y - x - v) <= .15 * v for v in xs for i, x in enumerate(end) for y in end[i + 1:]):
                bad.append((cid, c[11], c[12] if k == "a" else c[13]))
    assert n > 60 and not [x for x in bad if x[0] not in SPAN_OK], [x for x in bad if x[0] not in SPAN_OK]
    assert set(SPAN_OK) == {x[0] for x in bad}, ("исключение без причины", set(SPAN_OK) - {x[0] for x in bad})


# работа одного человека внутри длинного процесса: на часах — весь процесс («на план новичок выходит за 4 недели вместо 8»), а часы этого
# человека названы в текстах шагов («тратил часов по 10 на новичка», «ещё около 2 часов на каждого», «хватает 2 часов»)
SPAN_OK = {"lg05-10": "время наставника"}


def test_story_result_words():
    """FR-SITE352: цифра результата — крупно, под ней — «вместо чего»: слово в своей форме, единица повторяется, только если она другая."""
    k = _story().kpi
    assert [k("ru", *x) for x in (("2 ч", "2 мин"), ("5 раб. дн.", "1 раб. дн."), ("20 заявок", "34 заявки"), ("20%", "30%"), ("21 ч", "40 мин"))] == [
        ("2", "минуты вместо 2\u00a0часов"), ("1", "рабочий день вместо 5"), ("34", "заявки вместо 20"), ("30%", "вместо 20%"), ("40", "минут вместо 21\u00a0часа")]
    assert [k("en", *x) for x in (("5 business days", "1 business day"), ("2 h", "2 min"), ("$1,100", "$250"))] == [
        ("1", "business day instead of 5"), ("2", "minutes instead of 2\u00a0hours"), ("$250", "instead of $1,100")]


def test_story_text_does_not_repeat_the_name():
    """FR-SITE352: исполнитель стоит строкой выше — в начале текста шага его имя лишнее. Убираем, только если дальше идёт действие."""
    d = _story().drop_who
    assert d("ru", "Аналитик", "Аналитик вручную проверял каждую заявку.") == "Вручную проверял каждую заявку."
    assert d("ru", "Агент качества событий", "Агент качества событий сверяет теги.") == "Сверяет теги."
    assert d("en", "Analyst", "The analyst checked every request by hand.") == "Checked every request by hand."
    for lang, who, t in (("ru", "Менеджер", "Менеджер и юрист спорили неделю."), ("ru", "Агент заявок", "Агент, который видит всё."), ("en", "Analyst", "Analysts were short of time.")):
        assert d(lang, who, t) == t, t
    # одного слова из имени мало: «график», «продажи» — подлежащее фразы, а не исполнитель (FR-SITE357)
    for lang, who, t in (("en", "Schedule agent", "The schedule needs a second look."), ("en", "Sales manager", "Sales drops every May."),
                         ("ru", "Владелец студии", "Студии звонили сами.")):
        assert d(lang, who, t) == d(lang, who, t, True) == t, t
    # местоимение — это заявка, отзывы, заказ, а не тот, кто стоит строкой выше: без него выходило, что пришёл менеджер (FR-SITE354)
    for lang, who, t in (("en", "Franchise manager", "They came by messenger and by email, from 360 restaurants."),
                         ("ru", "Дежурный врач", "Она попадала в общую очередь поддержки."), ("ru", "Партнёр", "Она приходит в Telegram.")):
        assert d(lang, who, t) == d(lang, who, t, True) == t, t
    # у ИИ-агента — ещё «тот же агент» и имя в середине; по-английски там — “it”
    for lang, who, t, want in (
            ("ru", "Агент сверки остатков", "Раз в неделю агент сверки сравнивает остатки.", "Раз в неделю сравнивает остатки."),
            ("ru", "Агент сводок", "Раз в день тот же агент присылает сводку.", "Раз в день присылает сводку."),
            ("ru", "Агент напоминаний", "Если клиент молчит, агент напоминаний через сутки пишет снова.", "Если клиент молчит, через сутки пишет снова."),
            ("ru", "Агент оценки", "Клиент присылает фото, и агент оценки считает смету.", "Клиент присылает фото, и агент оценки считает смету."),
            ("en", "Slot filling agent", "Every evening the slot filling agent finds empty slots.", "Every evening it finds empty slots."),
            ("en", "Findings agent", "The same agent ranks the findings.", "Ranks the findings."),
            ("en", "Reply agent", "It is a draft, not the final reply.", "It is a draft, not the final reply.")):
        assert d(lang, who, t, True) == want, (t, d(lang, who, t, True))
    assert d("en", "Studio manager", "It was too late to talk to the client.") == "It was too late to talk to the client."


def _kit():
    """Инструменты правки текстов (tools/cases/kit) — без базы andre-ai-cases: ей в проверках делать нечего."""
    sys.path.insert(0, os.path.join(_ROOT, "tools", "cases", "kit"))
    import langkit
    return langkit


def test_case_texts_read_naturally():
    """FR-SITE354 (владелец 29.12: «1000 из них все проверил на естественность языка»). Текст шага говорит то, чего на экране ещё нет: не
    пересказывает заголовок, исполнителя и срок, которые стоят рядом крупно, и не тянется через тире; должности по-английски — как в США,
    а не кальки. Проверяем подсегменты, отмеченные в журнале вычитки: зацепка — подсказка, а не ошибка, поэтому допускаем один шаг из 12."""
    LK, idx = _kit(), _index()
    done = set(re.findall(r"^([a-z]+\d+): OK", _read("tools/cases/kit/lang-review.md"), re.M))
    assert {"md17", "md18"} <= done, "журнал вычитки"
    flows, nu, bad = LK.BF.load_flows(), _nuances(), []
    for sub in sorted(done):
        ids = [c for c in flows if c.split("-")[0] == sub]
        assert len(ids) == 10, sub
        for lang in ("ru", "en"):
            n, hit = 0, []
            for cid in ids:
                who = name = ""
                big = LK.clocks(lang, cid)
                for addr, t in LK.lines(lang, idx[lang][cid], flows[cid], nu.get(cid)):
                    who, name = t if addr.endswith(".w") else who, t if addr.endswith(".n") else name
                    if addr.endswith(".t"):
                        n += 1
                        fl = LK.flags(lang, addr, t, who, name, big.get(addr[:-2]))
                        hit += ["%s %s%s" % (cid, addr, fl)] if fl else []
            if len(hit) > n / 12:
                bad.append("%s %s: %d из %d — %s" % (sub, lang, len(hit), n, "; ".join(hit[:4])))
        for cid in ids:
            for o in flows[cid]["ops"] + flows[cid]["tobe"]:
                if o["x"] != "ai" and LK.CALQUE.search(o["w"][1]):
                    bad.append("%s: по-английски так не называют — %s" % (cid, o["w"][1]))
    assert not bad, (len(bad), bad[:12])


def test_case_rename_and_single_writer():
    """FR-SITE354: имя агента меняется и посреди фразы, со строчной; слой пишется подменой и под замком — сборка, которая ставит отпечатки,
    не вернёт на место текст, прочитанный до чужой правки."""
    import tempfile
    import time
    LK = _kit()
    import case_layers as CL
    ra = LK.NE.rename_agent
    assert ra("The non-renewal risk agent rates clients.", "Non-renewal risk agent", "Churn risk agent") == ("The churn risk agent rates clients.", 1)
    assert ra("Агент сверки пишет, и агент сверки звонит.", "Агент сверки", "Агент сверки счетов") == ("Агент сверки счетов пишет, и агент сверки счетов звонит.", 2)
    assert LK.rename("Methodologists meet a methodologist.", "Methodologist", "Instructional designer") == "Instructional designers meet an instructional designer."
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x.json")
        CL.write(p, "1")
        os.utime(p, (1, 1))
        CL.write(p, "1")
        assert os.path.getmtime(p) == 1, "текст тот же — файл не трогаем"
        CL.write(p, "2")
        assert _read(p) == "2" and os.listdir(d) == ["x.json"], "подмена не оставляет времянок"
    if CL.fcntl is None or os.environ.get("LAYERS_LOCKED"):
        return
    # замок берёт другой процесс — наш ждёт, пока тот не отпустит
    code = "import sys, time; sys.path.insert(0, %r); import case_layers as C\nwith C.locked():\n print('взял', flush=True); time.sleep(.6); print(time.time(), flush=True)" % os.path.join(_ROOT, "tools")
    r = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, text=True)
    assert r.stdout.readline().strip() == "взял"
    with CL.locked():
        mine = time.time()
        with CL.locked():   # свой замок второй раз не запирает
            pass
    assert float(r.stdout.readline()) <= mine, "вошли, пока замок был чужим"
    r.wait()


def test_story_strip():
    """FR-SITE352: шаги на полосе. Сумма долей — вся полоса, короткий шаг подтянут до видимой ширины, а «День 2» и «20 мин» стоят там, куда
    уехало их время; одновременные — друг над другом; шаг вне времени — капсула в том порядке, в каком он в рассказе; срок ведём по цифре
    результата."""
    SY = _story()
    st = lambda *a: [dict(b=t, **k) for t, k in a]  # noqa: E731
    L = SY.Lane(st(([.1, 1], {}), ([20, 1], {}), ([20, 1], {})), "b", "hour", True)
    assert abs(sum(b["w"] for b in L.bars) - 100) < 1e-6 and abs(L.bars[0]["w"] - SY.PILL) < 1e-6 and L.at(.1 * 60)[0] == L.bars[1]["x"]
    assert L.end == [6, 1206, 2406] and L.total == 2406
    L = SY.Lane(st(([2, 1], {}), ([1, 1], {"par": 1}), ([1, 1], {})), "b", "hour", True)
    assert [(b["x"], b["l"], b["L"]) for b in L.bars[:2]] == [(0, 0, 2), (0, 1, 2)] and L.bars[1]["w"] == L.bars[0]["w"] / 2 and L.total == 180
    L = SY.Lane(st((None, {"ns": 1}), ([1, 1], {"par": 1}), (None, {"alt": ["?", "?"]}), ([3, 1], {})), "b", "hour", True)
    assert [(b["x"], b["q"], b["pill"]) for b in L.bars] == [(0, 0, True), (0, 1, False), (25, 1, True), (25, 2, False)] and L.pills == 2
    assert SY.Lane(st(([1, 1], {}), ([1, 1], {})), "b", "day", True, 480).total == 480
    cells = SY.Lane(st(([1, 1], {}), ([9, 1], {})), "b", "day", False)
    assert [(b["x"], b["w"]) for b in cells.bars] == [(0, 50), (50, 50)] and not cells.total


def test_story_plan_and_ruler():
    """FR-SITE352: что показывать у непохожих кейсов: срок процесса и есть цифра результата — ведём по ней; доля, деньги, штуки — масштаб
    времени отдельно, цифра отдельно; срок не сократился или не сходится с шагами — равные клетки. Подписи времени: дни по именам до
    десяти, дальше — «10 дней», у коротких — «10 мин», «3 ч». Вид английской страницы — тот же, что у русской."""
    import build_case_flows as BF
    SY, idx, flows = _story(), _index(), BF.load_flows()
    pl = {cid: SY.plan(flows[cid], *idx["ru"][cid][11:14]) for cid in KINDS}
    assert {c for c, p in pl.items() if not p["scale"]} == {"m08-02"}
    assert {c: p["same"] for c, p in pl.items() if p["same"]} == {"md18-02": (2400, 480), "lg09-01": (84 * 480, 21 * 480), "lg05-01": (12 * 480, 2 * 480), "lg06-01": (18 * 60, 60)}
    lab = lambda c: [t for *_x, t, _k in SY.ruler("ru", SY.Lane(flows[c]["ops"], "a", flows[c]["unit"], True, pl[c]["same"] and pl[c]["same"][0]), flows[c]["unit"]) if t]  # noqa: E731
    assert lab("md18-02") == ["День %d" % i for i in range(1, 6)] and lab("sm07-01") == ["%d мин" % i for i in range(10, 60, 10)]
    assert lab("lg03-10") == ["5 дней", "10 дней"] and lab("m09-01")[:2] == ["3 ч", "6 ч"]
    # срок в цифре результата не может разойтись с часами: «5 дней» в заголовке — «5 дней» на последнем шаге
    for cid, f in flows.items():
        p = SY.plan(f, *idx["ru"][cid][11:14])
        if p["same"]:
            for lang in ("ru", "en"):
                d, k, want = _json(_page(lang, cid), "data")["st"], len(f["ops"]), [SY.nominal(lang, x)["n"] for x in idx[lang][cid][12:14]]
                # у шага-развилки («Клиент спорит?») вместо срока — вопрос, поэтому смотрим последний шаг со сроком
                assert [[x["n"] for x in part if "n" in x][-1] for part in (d[:k], d[k + 1:])] == want, (lang, cid, want)


def test_story_dots():
    """FR-SITE352: точка — час; больше 1200 часов — десять, сто, тогда это подписано под полем; поле — примерно 2,5 : 1, у образца — 35 в ряд."""
    d = _story().dots
    assert [tuple(d(a, b)[k] for k in ("k", "n", "left", "cols")) for a, b in ((490, 60), (9450, 1305), (70000, 7800), (10, 3), (330, 35.5))] == [
        (1, 490, 60, 35), (10, 945, 131, 49), (100, 700, 78, 42), (1, 10, 3, 5), (1, 330, 36, 29)]
    assert "1 точка — 10 часов" in _text(_page("ru", "lg09-01")) and "1 dot = 100 hours" in _text(_page("en", "lg06-01")) and "1 точка" not in _text(_page("ru", "md18-02"))


# ── в браузере ──────────────────────────────────────────────────────────────

_B = {}


# ── поиск по смыслу и по фразам (FR-SITE295) ────────────────────────────────

SEARCH_API = "https://case-search.purple-leaf-2f6b.workers.dev"


def test_case_search_build_is_fresh():
    """FR-SITE295: фразы людей у каждого кейса (10–14 на язык, без цифр), векторы кейсов посчитаны bge-m3 по текущим текстам,
    общий код поиска — копия источника; воркер — только вектор запроса, без ключей; главная и страницы кейсов грузят общий код."""
    r = subprocess.run([sys.executable, os.path.join(_ROOT, "tools", "build_case_search.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    for lang in ("ru", "en"):
        q = json.loads(_read("assets/cases/q-%s.json" % lang))
        idx = json.loads(_read("assets/cases/%s.json" % lang))
        ids = [c[0] for c in idx["cases"]]
        assert sorted(q) == sorted(ids), (lang, "фразы — у каждого кейса")
        for cid, t in q.items():
            ps = t.split(" · ")
            assert 10 <= len(ps) <= 14 and not re.search(r"\d", t), (lang, cid, len(ps))
            assert bool(CYR.search(t)) == (lang == "ru"), (lang, cid, "фразы на языке страницы")
        m = json.loads(_read("assets/cases/sem-%s.json" % lang))
        assert m["model"] == "@cf/baai/bge-m3" and m["dim"] == 1024 and m["ids"] == ids, lang
        assert os.path.getsize(os.path.join(_ROOT, "assets/cases/vec-%s.i8" % lang)) == 1024 * len(ids), lang
    w = _read("tools/case-search/worker.js")
    assert "@cf/baai/bge-m3" in w and "env.AI.run(" in w and "/embed" in w, "воркер — вектор запроса моделью сборки"
    assert not re.search(r"(api[_-]?key|token|secret)\s*[:=]\s*['\"][^'\"]+", w, re.I), "в воркере нет ключей"
    assert '[ai]' in _read("tools/case-search/wrangler.toml") and 'binding = "AI"' in _read("tools/case-search/wrangler.toml")
    sem = _read("assets/cases/sem.js")
    assert sem == _read("tools/case-search/sem.js") and "var API = '%s'" % SEARCH_API in sem
    home, js = _read("index.html"), _read("cases/cases.js")
    for where, t in (("главная", home), ("страницы кейсов", js)):
        assert "/assets/cases/sem.js" in t and ".phrases(" in t and ".scores(" in t and ".blend(" in t and "caseSem.say(" in t, where


def test_case_search_knows_service_names():
    """FR-SITE357: в кейсах и фразах нет названий сервисов и местных бумаг, а люди ищут так, как говорят, — «запись в ватсапе», «ремонт по
    осаго», “quickbooks”. Поиск подменяет такие слова словами кейсов (say в sem.js) и для поиска по словам, и для вектора; обычные слова
    не трогает; то, на что подменил, в кейсах есть, и свой кейс находится по словам в первой тройке."""
    import shutil
    node = shutil.which("node")
    if not node:
        _skip("нет node — подмена слов в поиске не проверена")
    sem = _read("tools/case-search/sem.js")
    assert "q = clean(say(q));" in sem, "вектор — от запроса с подменёнными словами"
    say = {"Запись в ватсапе": "запись в telegram", "заявки с авито": "заявки с площадка объявлений", "остатки на вайлдберриз": "остатки на маркетплейс",
           "отчёт в экселе": "отчет в таблица", "выгрузка из 1С": "выгрузка из учетная система", "отзывы на 2ГИС": "отзывы на карты", "кп за час": "коммерческое предложение за час",
           "егэ": "экзамен", "medical spa": "medical spa", "укладка волос": "укладка волос", "вклад": "вклад", "11 смен": "11 смен", "кпд станка": "кпд станка",
           "WhatsApp booking": "telegram booking", "Excel report": "spreadsheet report", "excellent service": "excellent service", "отчёт в excel": "отчет в таблица"}
    top = {"ru": {"ремонт по осаго": "lg02", "медкнижки": "sm14", "путевые листы": "sm18", "егэ сочинения": "s05", "егаис": "sm07", "кп за час": "md14", "маркировка этикетки": "md09"},
           "en": {"airbnb cleaning": "s19", "zillow leads": "m07", "doordash commission": "lg18", "quickbooks receipts": "s01"}}
    js = _read("index.html")
    probe = js[js.index("  function norm(s)"):js.index("  function cxPage(id)")] + """
    var fs = require('fs'), S = {}, out = { say: {}, to: [], top: {} }, IN = JSON.parse(fs.readFileSync(0, 'utf8'));
    new Function('window', fs.readFileSync('tools/case-search/sem.js', 'utf8'))(S); S = S.caseSem;
    Object.keys(IN.say).forEach(function (q) { out.say[q] = S.say(q); });
    ['ru', 'en'].forEach(function (L) {
      var d = JSON.parse(fs.readFileSync('assets/cases/' + L + '.json', 'utf8')); d.ph = JSON.parse(fs.readFileSync('assets/cases/q-' + L + '.json', 'utf8')); cxIndex(d);
      out.to = out.to.concat(IN.to[L].filter(function (w) { return words(w).some(function (x) { return !d.cases.some(function (c) { return c._a.indexOf(' ' + x) >= 0; }); }); }));
      Object.keys(IN.top[L]).forEach(function (q) { var qs = words(S.say(q)), W = weights(d, qs);
        out.top[q] = d.cases.map(function (c, i) { return [score(c, qs, W), i, c[0]]; }).sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; }).slice(0, 3).map(function (x) { return x[2]; }); });
    });
    console.log(JSON.stringify(out));"""
    # правая часть таблицы: слово кейсов того же языка
    to = {"ru": [], "en": []}
    for a, both, one in re.findall(r"^    \['(.+)', (?:\{ (.+) \}|'(.+)')\],?$", sem, re.M):
        if both:
            for lang, w in re.findall(r"(ru|en): '([^']+)'", both):
                to[lang].append(w)
        else:
            to["ru" if CYR.search(one) else "en"].append(one)
    assert len(to["ru"]) >= 24 and len(to["en"]) >= 14, to
    r = subprocess.run([node, "-e", probe], input=json.dumps({"say": say, "to": to, "top": top}), capture_output=True, text=True, timeout=60, cwd=_ROOT)
    assert r.returncode == 0, r.stderr[-800:]
    got = json.loads(r.stdout)
    assert got["say"] == say, [(k, v, say[k]) for k, v in got["say"].items() if v != say[k]]
    assert not got["to"], ("слов, на которые подменяем, в кейсах нет", got["to"])
    for q, sub in {**top["ru"], **top["en"]}.items():
        assert any(x.startswith(sub + "-") for x in got["top"][q]), (q, sub, got["top"][q])


def _env():
    if "browser" in _B:
        return _B
    try:
        import playwright.sync_api  # noqa: F401
    except ImportError:
        _skip("нет Playwright")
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


def _open(lang, cid, size):
    e = _env()
    ctx, pg = e["C"].new_page(e["browser"], size, lang=lang)
    pg.goto(e["base"] + ("/cases/ru/%s/" if lang == "ru" else "/cases/%s/") % cid, wait_until="load")
    pg.wait_for_timeout(600)
    return ctx, pg


def _clean(pg, where):
    over = pg.evaluate("() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
    assert over <= 0, (where, "переполнение по ширине", over)
    assert not pg.errors and not pg.bad, (where, pg.errors[:3], pg.bad[:3])


def test_render_conclusion_two_lines():
    """FR-SITE288, FR-SITE351: вывод кейса — на компьютере ровно две строки; на телефоне «— агенту» и «— врачу» — своей строкой («Напоминания» /
    «агенту»), и нигде не шире экрана: на самой длинной строке из всех 1000 кейсов."""
    import build_case_flows as BF
    flows = BF.load_flows()
    longest = max(((lang, cid) for cid in flows for lang in ("ru", "en")),
                  key=lambda k: max(len(x) for x in flows[k[1]]["end"][0 if k[0] == "ru" else 1].split(". ")))
    for size in ((1440, 900), (1024, 768), (390, 844), (320, 568)):
        for lang, cid in (longest, ("ru", "m09-03")):
            ctx, pg = _open(lang, cid, size)
            try:
                pg.evaluate("() => document.fonts.ready")
                r = pg.evaluate("""() => {
                  const h = document.querySelector('.end h2'), box = h.parentNode.getBoundingClientRect();
                  const w = [...h.querySelectorAll('.ln')].map((l) => { const g = document.createRange(); g.selectNodeContents(l); const b = g.getBoundingClientRect();
                    return [b.left, b.right, Math.round(l.getBoundingClientRect().height / parseFloat(getComputedStyle(h).lineHeight))]; });
                  return { w, box: [box.left, box.right] };
                }""")
                where = (lang, cid, size, r)
                assert len(r["w"]) == 2 and all(n == 1 if size[0] > 700 else 2 <= n <= 4 for *_x, n in r["w"]), where
                assert all(a >= r["box"][0] - 0.5 and b <= r["box"][1] + 0.5 for a, b, _n in r["w"]), where
                _clean(pg, where)
            finally:
                ctx.close()
    # на телефоне короткое слово не остаётся в строке одно: “Pricing and scope / stay / with the owner” (так было у каждой второй английской страницы)
    for cid in ("sm02-09", "lg06-02", "lg09-04", "lg10-10", "lg03-08"):
        ctx, pg = _open("en", cid, (390, 844))
        try:
            pg.evaluate("() => document.fonts.ready")
            r = pg.evaluate("""() => [...document.querySelectorAll('.end .ln')].map((l) => { const g = document.createRange(), n = l.firstChild; g.selectNodeContents(n);
              const w = {}; for (const b of g.getClientRects()) if (b.width > 1) w[Math.round(b.top)] = (w[Math.round(b.top)] || 0) + b.width; return Object.values(w); })""")
            assert any(len(w) > 1 for w in r) and all(w[-1] > .4 * max(w) for w in r), (cid, r)
        finally:
            ctx.close()


# самая высокая полоса экрана, на которой ничего не видно: буквы, снимки, бруски и точки — по их настоящему месту
_VOID_JS = """() => {
  const H = innerHeight, top = document.getElementById('hdr').getBoundingClientRect().bottom, seen = [];
  const vis = (e) => { for (; e && e !== document.body; e = e.parentElement) { const s = getComputedStyle(e); if (s.visibility === 'hidden' || s.display === 'none' || +s.opacity < 0.2) return false; } return true; };
  const add = (r) => { if (r.width > 2 && r.height > 2 && r.bottom > top && r.top < H) seen.push([Math.max(top, r.top), Math.min(H, r.bottom)]); };
  const w = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT), g = document.createRange();
  while (w.nextNode()) { const n = w.currentNode; if (!n.data.trim()) continue; g.selectNodeContents(n); const r = g.getBoundingClientRect(); if (r.bottom > top && r.top < H && vis(n.parentElement)) add(r); }
  document.querySelectorAll('main img, main canvas, .b > span, .btn').forEach((e) => { const r = e.getBoundingClientRect(); if (r.bottom > top && r.top < H && vis(e)) add(r); });
  seen.sort((a, b) => a[0] - b[0]);
  let at = top, gap = 0; seen.forEach(([a, b]) => { gap = Math.max(gap, a - at); at = Math.max(at, b); });
  return Math.max(gap, H - at) / (H - top);
}"""


def test_render_no_black_voids():
    """FR-SITE288 → FR-SITE351 (владелец 09.12: «черных пустот быть вообще не должно»): где бы ни остановился — на экране есть что читать:
    пустая полоса — не выше 62 % экрана; всё, что появляется при прокрутке, в конце видно; копирайт — по центру и не под стрелкой «наверх»;
    лента похожих листается стрелками клавиатуры."""
    for lang, cid, size in (("ru", "m09-03", (512, 1057)), ("en", "m08-02", (390, 844)), ("ru", "lg11-04", (320, 568)), ("ru", "m09-01", (1440, 900))):
        ctx, pg = _open(lang, cid, size)
        where = (lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(900)
            H, worst = pg.evaluate("() => document.documentElement.scrollHeight - innerHeight"), []
            for y in range(0, H + 1, size[1] // 2):   # первый проход — блоки проявились
                pg.evaluate("(y) => scrollTo(0, y)", y)
                pg.wait_for_timeout(50)
            pg.wait_for_timeout(1200)
            pg.emulate_media(reduced_motion="reduce")   # шаги встают сразу — меряем то, на чём человек остановился, а не середину перехода
            for y in range(H, -1, -int(size[1] * 0.35)):
                pg.evaluate("(y) => scrollTo(0, y)", y)
                pg.wait_for_timeout(60)
                worst.append((round(pg.evaluate(_VOID_JS), 2), y))
            pg.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)")
            pg.wait_for_timeout(500)
            assert max(worst)[0] <= 0.62, (where, "пустой экран", sorted(worst)[-3:])
            r = pg.evaluate("""() => { const g = document.createRange(); g.selectNodeContents(document.querySelector('.by')); const by = g.getBoundingClientRect(), up = document.querySelector('.up').getBoundingClientRect();
              return { hid: [...document.querySelectorAll('.r')].filter((e) => +getComputedStyle(e).opacity < 1).map((e) => e.className),
                byX: (by.left + by.right) / 2 - innerWidth / 2, byHitsUp: by.right > up.left - 4 && by.bottom > up.top, up: document.querySelector('.up').classList.contains('on') }; }""")
            assert not r["hid"], (where, "не проявилось", r)
            assert abs(r["byX"]) <= 2 and not r["byHitsUp"] and r["up"], (where, "копирайт — по центру, «наверх» — рядом", r)
            pg.focus(".rel .row")
            x0 = pg.evaluate("() => document.querySelector('.rel .row').scrollLeft")
            pg.keyboard.press("ArrowRight")
            pg.wait_for_timeout(700)
            assert pg.evaluate("() => document.querySelector('.rel .row').scrollLeft") > x0 + 100, (where, "стрелка вправо листает ленту")
            _clean(pg, where)
        finally:
            ctx.close()


def test_render_title_is_the_first_screen():
    """FR-SITE288 → FR-SITE351 (владелец 09.12: «титул — страница отдельная, хорошо выровненная»): титул — ровно первый экран, кнопка на нём
    видна, снимок от верха до низа места; даже у кейса с самым длинным заголовком и лидом, от 320 × 568 до 1920 × 1080."""
    idx = _index()
    for lang in ("ru", "en"):
        cid = max(idx[lang], key=lambda c: len(idx[lang][c][2]) * 2 + len(idx[lang][c][15]))
        for size in ((1920, 1080), (1440, 900), (1024, 768), (390, 844), (375, 667), (320, 568)):
            ctx, pg = _open(lang, cid, size)
            try:
                pg.evaluate("() => document.fonts.ready")
                r = pg.evaluate("""() => { const q = (s) => document.querySelector(s).getBoundingClientRect(), b = q('.hero .btn'), t = q('.hero-t'), i = q('.hero-i'), h = q('.h1');
                  return { hero: q('.hero').height, vh: innerHeight, btn: b.bottom, ask: q('.ask').top, hdr: q('#hdr').bottom, h1: h.top, i: [i.top, i.bottom, i.height], mid: (h.top + b.bottom) / 2 - (i.top + i.bottom) / 2 }; }""")
                where = (lang, cid, size, r)
                assert r["btn"] <= r["vh"] - 4 and r["h1"] >= r["hdr"], where
                assert abs(r["hero"] - r["vh"]) <= 1 and r["ask"] >= r["vh"] - 1, where
                if size[0] > 700:
                    assert abs(r["mid"]) <= 24, (where, "текст — посередине снимка")
                else:
                    assert r["i"][2] >= 90 and r["i"][1] <= r["h1"], (where, "снимок над заголовком")
                _clean(pg, where)
            finally:
                ctx.close()


def test_render_search_cards_and_header():
    """FR-SITE290, FR-SITE291: лупа в шапке главной открывает поиск кейсов (курсор — в строке), найденное — карточками с картинкой;
    в оглавлении поиск в шапке, шапка не уезжает; язык — списком. Телефон и ноутбук, без бокового скролла."""
    e = _env()
    for size in ((390, 844), (1440, 900)):
        ctx, pg = e["C"].new_page(e["browser"], size, lang="ru")
        try:
            pg.goto(e["base"] + "/?lang=ru", wait_until="load")
            pg.wait_for_timeout(500)
            pg.click("#hdr-q")
            pg.wait_for_function("() => document.querySelectorAll('#cx-list .cx-it img').length >= 12", timeout=8000)
            r = pg.evaluate("""() => ({ open: !document.getElementById('cx').hidden, focus: document.activeElement.id,
                b: [...document.querySelectorAll('#cx-list .cx-it b')].slice(0, 3).map((x) => x.textContent) })""")
            assert r["open"] and r["focus"] == "cx-in" and all(r["b"]), (size, r)
            pg.goto(e["base"] + "/cases/ru/", wait_until="load")
            pg.wait_for_timeout(300)
            pg.click("#lang-b")
            assert pg.evaluate("() => !document.getElementById('lang-m').hidden"), (size, "язык — списком")
            pg.mouse.click(5, size[1] - 5)
            pg.evaluate("() => scrollTo(0, 2000)")
            pg.wait_for_timeout(200)
            top = pg.evaluate("() => document.querySelector('.hdr').getBoundingClientRect().top")
            assert abs(top) < 1, (size, "шапка с лупой не уезжает", top)
            pg.click("#cq-b")
            pg.keyboard.type("стоматолог")
            pg.wait_for_function("() => document.querySelectorAll('#cres li:not(.tail)').length >= 10", timeout=8000)
            r = pg.evaluate("""() => { const v = [...document.querySelectorAll('#cres li:not(.tail)')];
                return { n: v.length, img: v.every((li) => li.querySelector('img')), sw: document.documentElement.scrollWidth - innerWidth }; }""")
            assert r["n"] >= 10 and r["img"] and r["sw"] <= 0, (size, r)
            assert not pg.errors, (size, pg.errors[:3])
        finally:
            ctx.close()


def test_render_search_opens_full_case_and_loads_on_scroll():
    """FR-SITE293 (владелец 11.12: «ГДЕ СХЕМА?? ГДЕ МЕТРИКИ… ОБЛОЖКА… И НА НЕЙ ТЕКСТ» — кейс из поиска открывался короткой карточкой в окне;
    «не надо "показать еще" при листании — просто пагинация листай»; «кнопка лупа поиска без кружка сзади»): лупа — без фона и рамки;
    в окне кейсов главной и в найденном на странице кейса листаешь — карточки догружаются сами, кнопки нет; карточка ведёт на страницу
    кейса со схемой (обложка с заголовком, метрики). Телефон и ноутбук."""
    e = _env()
    for size in ((390, 844), (1440, 900)):
        ctx, pg = e["C"].new_page(e["browser"], size, lang="ru")
        try:
            pg.goto(e["base"] + "/?lang=ru", wait_until="load")
            pg.wait_for_timeout(500)
            q = pg.evaluate("() => { const s = getComputedStyle(document.getElementById('hdr-q')); return [s.backgroundColor, s.borderTopWidth]; }")
            assert q == ["rgba(0, 0, 0, 0)", "0px"], (size, "лупа на главной — без кружка", q)
            pg.click("#hdr-q")
            pg.wait_for_function("() => document.querySelectorAll('#cx-list .cx-it').length >= 24", timeout=8000)
            n0 = pg.evaluate("() => document.querySelectorAll('#cx-list .cx-it').length")
            for _ in range(4):
                pg.evaluate("() => { const c = document.getElementById('cx'); c.scrollTop = c.scrollHeight; }")
                pg.wait_for_timeout(350)
            n1 = pg.evaluate("() => document.querySelectorAll('#cx-list .cx-it').length")
            assert n1 > n0 and not pg.query_selector(".cx-more"), (size, "окно кейсов догружается при листании", n0, n1)
            href = pg.evaluate("() => document.querySelector('#cx-list .cx-it').getAttribute('href')")
            pg.click("#cx-list .cx-it")         # адрес меняет ещё и history.replaceState окна (FR-SITE359) — ждём саму страницу кейса
            pg.wait_for_url("**" + href, wait_until="load")
            r = pg.evaluate("() => ({ path: location.pathname, sc: !!document.querySelector('main.st'), h1: (document.querySelector('h1') || {}).textContent || '' })")
            assert r["path"] == href and r["sc"] and r["h1"].strip(), (size, "карточка — на страницу кейса со схемой", r)
            q = pg.evaluate("() => { const s = getComputedStyle(document.getElementById('cq-b')); return [s.backgroundColor, s.borderTopWidth]; }")
            assert q == ["rgba(0, 0, 0, 0)", "0px"], (size, "лупа на странице кейса — без кружка", q)
            pg.click("#cq-b")
            pg.keyboard.type("клиент")
            pg.wait_for_function("() => document.querySelectorAll('#cres li:not(.tail)').length >= 24", timeout=8000)
            m0 = pg.evaluate("() => document.querySelectorAll('#cres li:not(.tail)').length")
            for _ in range(4):
                pg.evaluate("() => { const c = document.getElementById('cso'); c.scrollTop = c.scrollHeight; }")
                pg.wait_for_timeout(350)
            m1 = pg.evaluate("() => document.querySelectorAll('#cres li:not(.tail)').length")
            assert m1 > max(m0, 40), (size, "найденное на странице кейса — без потолка 40, догрузкой", m0, m1)
            assert not pg.errors, (size, pg.errors[:3])
        finally:
            ctx.close()


def test_render_search_overlay():
    """FR-SITE296: со страницы кейса лупа открывает окно поиска (курсор — в строке), найденное — по две карточки в ряд на компьютере и по
    одной на телефоне; ничего не нашлось — «Такого кейса пока нет» и кнопка по центру; крестик и Esc закрывают окно — и ты в статье на том
    же месте. На главной строка поиска — 44 px, найденное — по две в ряд."""
    e = _env()
    for size in ((390, 844), (1440, 900)):
        ctx, pg = e["C"].new_page(e["browser"], size, lang="ru")
        _semantic_route(ctx, status=503)
        where = size
        try:
            pg.goto(e["base"] + "/cases/ru/m09-01/", wait_until="load")
            pg.wait_for_timeout(400)
            y0 = pg.evaluate("() => { scrollTo(0, 1800); return scrollY; }")
            pg.wait_for_timeout(300)
            y0 = pg.evaluate("() => scrollY")
            pg.click("#cq-b")
            r = pg.evaluate("""() => ({ open: !document.getElementById('cso').hidden, focus: document.activeElement.id,
                lock: document.documentElement.classList.contains('cso-on'),
                h: document.querySelector('#cso .cform').getBoundingClientRect().height })""")
            assert r["open"] and r["focus"] == "cq" and r["lock"] and abs(r["h"] - 44) <= 1, (where, r)
            pg.keyboard.type("клиент")
            pg.wait_for_function("() => document.querySelectorAll('#cres li:not(.tail)').length >= 3", timeout=8000)
            b = pg.evaluate("() => [...document.querySelectorAll('#cres li:not(.tail)')].slice(0, 3).map((li) => { const r = li.getBoundingClientRect(); return [r.left, r.top, r.width]; })")
            if size[0] >= 1024:
                assert abs(b[0][1] - b[1][1]) < 1 and b[1][0] > b[0][0] + b[0][2] - 1 and b[2][1] > b[0][1], (where, "по две в ряд", b)
            else:
                assert b[1][1] > b[0][1] and abs(b[0][0] - b[1][0]) < 1, (where, "на телефоне — по одной", b)
            pg.click("#cso-x")
            pg.wait_for_timeout(200)
            r = pg.evaluate("""() => ({ open: !document.getElementById('cso').hidden, y: scrollY, focus: document.activeElement.id,
                lock: document.documentElement.classList.contains('cso-on') })""")
            assert not r["open"] and not r["lock"] and abs(r["y"] - y0) <= 2 and r["focus"] == "cq-b", (where, "крестик — назад в статью", y0, r)
            pg.click("#cq-b")
            pg.keyboard.type("ъъъ щщщ")
            pg.wait_for_function("() => !document.getElementById('cnone').hidden", timeout=8000)
            c = pg.evaluate("""() => { const n = document.getElementById('cnone'), a = n.querySelector('a'), r = n.getBoundingClientRect(),
                ar = a.getBoundingClientRect(); return { mid: r.left + r.width / 2 - innerWidth / 2, amid: ar.left + ar.width / 2 - innerWidth / 2,
                below: ar.top >= r.top + 10, href: a.getAttribute('href'), ta: getComputedStyle(n).textAlign }; }""")
            assert abs(c["mid"]) <= 8 and abs(c["amid"]) <= 8 and c["below"] and c["ta"] == "center" and "ask=1" in c["href"], (where, "«нет кейса» — по центру", c)
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(200)
            assert pg.evaluate("() => document.getElementById('cso').hidden") and abs(pg.evaluate("() => scrollY") - y0) <= 2, (where, "Esc — назад в статью")
            pg.goto(e["base"] + "/?lang=ru", wait_until="load")
            pg.wait_for_timeout(500)
            pg.click("#hdr-q")
            pg.wait_for_function("() => document.querySelectorAll('#cx-list .cx-it').length >= 3", timeout=8000)
            h = pg.evaluate("() => document.querySelector('.cx-q').getBoundingClientRect().height")
            b = pg.evaluate("() => [...document.querySelectorAll('#cx-list .cx-it')].slice(0, 3).map((x) => { const r = x.getBoundingClientRect(); return [r.left, r.top]; })")
            sk = pg.evaluate("() => parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--sk')) || 1")
            assert abs(h - 44 * sk) <= 2, (where, "строка поиска главной — 44 px", h, sk)
            if size[0] >= 1024:
                assert abs(b[0][1] - b[1][1]) < 1 and b[2][1] > b[0][1], (where, "главная — по две в ряд", b)
            pg.fill("#cx-in", "ъъъ щщщ")
            pg.wait_for_selector(".cx-empty", timeout=8000)
            c = pg.evaluate("""() => { const n = document.querySelector('.cx-empty'), a = n.querySelector('button'), r = n.getBoundingClientRect(),
                ar = a.getBoundingClientRect(), w = document.getElementById('cx-list').getBoundingClientRect(), m = w.left + w.width / 2;
                return { mid: r.left + r.width / 2 - m, amid: ar.left + ar.width / 2 - m, below: ar.top >= r.top + 10 }; }""")
            assert abs(c["mid"]) <= 8 and abs(c["amid"]) <= 8 and c["below"], (where, "главная: «нет кейса» — по центру", c)
            assert not pg.errors, (where, pg.errors[:3])
        finally:
            ctx.close()


def test_render_back_from_case_returns_to_the_found_list():
    """FR-SITE359 (персоны 29.12: «вернулась из кейса — список поиска закрылся, второй кейс пришлось бы искать заново»): открыли кейс из
    найденного, нажали «назад» — поиск открыт, запрос и место те же, карточка на экране; крестик — и после обновления страницы поиска нет.
    На главной и на странице кейса. Playwright держит страницы без кэша «назад» — как встроенный браузер Telegram."""
    e = _env()
    for size in ((390, 844), (1440, 900)):
        ctx, pg = e["C"].new_page(e["browser"], size, lang="ru")
        _semantic_route(ctx, status=503)
        try:
            for url, lupa, box, inp, card, x in (("/?lang=ru", "#hdr-q", "#cx", "#cx-in", "#cx-list .cx-it", "#cx-x"),
                                                 ("/cases/ru/m09-01/", "#cq-b", "#cso", "#cq", "#cres li:not(.tail) a", "#cso-x")):
                where = (size, url)
                pg.goto(e["base"] + url, wait_until="load")
                pg.wait_for_timeout(500)
                pg.click(lupa)
                pg.fill(inp, "клиент")
                pg.wait_for_function("(s) => document.querySelectorAll(s).length >= 24", arg=card, timeout=8000)
                pg.wait_for_timeout(700)
                for _ in range(2):
                    pg.evaluate("(s) => { const c = document.querySelector(s); c.scrollTop = c.scrollHeight; }", box)
                    pg.wait_for_timeout(350)
                a = pg.evaluate("""([card, box]) => { const L = [...document.querySelectorAll(card)], k = 32; L[k].scrollIntoView({ block: 'center' });
                    return { y: document.querySelector(box).scrollTop, href: L[k].getAttribute('href'), n: L.length }; }""", [card, box])
                assert a["n"] > 40 and a["y"] > 1000, (where, a)
                pg.click('%s[href="%s"]' % (card.split(" a")[0] + " a" if card.endswith(" a") else card, a["href"]))
                pg.wait_for_url("**" + a["href"], wait_until="load")
                pg.go_back(wait_until="load")
                pg.wait_for_function("(s) => document.querySelectorAll(s).length > 32", arg=card, timeout=8000)
                pg.wait_for_timeout(700)
                b = pg.evaluate("""([card, box, inp, href]) => { const o = document.querySelector(box), r = document.querySelector(card + '[href="' + href + '"]').getBoundingClientRect();
                    return { open: !o.hidden, q: document.querySelector(inp).value, y: o.scrollTop, see: r.top >= 0 && r.bottom <= innerHeight, url: location.href }; }""", [card, box, inp, a["href"]])
                assert b["open"] and b["q"] == "клиент" and abs(b["y"] - a["y"]) <= 4 and b["see"], (where, a, b)
                assert "клиент" not in b["url"] and "%D0" not in b["url"], (where, "запрос в адрес не попадает", b["url"])
                pg.click(x)
                pg.reload(wait_until="load")
                pg.wait_for_timeout(500)
                assert pg.evaluate("(s) => document.querySelector(s).hidden", box), (where, "закрыл — и после обновления закрыто")
            assert not pg.errors, (size, pg.errors[:3])
        finally:
            ctx.close()


def _semantic_route(ctx, vec=None, status=200):
    """Воркер поиска по смыслу на столе: вектор запроса — заданный (вектор кейса из vec-*.i8), или ошибка — запасной путь."""
    calls = []

    def handle(route):
        calls.append(route.request.url)
        if status != 200:
            route.fulfill(status=status, content_type="application/json", body='{"error":"ai"}',
                          headers={"Access-Control-Allow-Origin": "*"})
        else:
            route.fulfill(status=200, content_type="application/json", body=json.dumps({"model": "@cf/baai/bge-m3", "v": vec}),
                          headers={"Access-Control-Allow-Origin": "*"})
    ctx.route(SEARCH_API + "/**", handle)
    return calls


def _case_vec(lang, cid):
    m = json.loads(_read("assets/cases/sem-%s.json" % lang))
    i = m["ids"].index(cid)
    with open(os.path.join(_ROOT, "assets/cases/vec-%s.i8" % lang), "rb") as f:
        f.seek(i * m["dim"])
        raw = f.read(m["dim"])
    v = [(b - 256 if b > 127 else b) * m["s"][i] for b in raw]
    n = sum(x * x for x in v) ** 0.5
    return [x / n for x in v]


def test_render_semantic_search_and_fallback():
    """FR-SITE295 (владелец 11.12: «можно поиск на сайте семантический сделать? … и так и так должно работать»): запрос без
    общих слов с кейсом находится по смыслу — на главной и на странице кейса кейс встаёт первым; воркер не ответил — поиск
    по словам и фразам людей остаётся и находит кейс по фразе, которой нет в его тексте; ошибок страницы нет."""
    e = _env()
    target = "s01-02"
    vec = _case_vec("ru", target)
    # запрос, которого нет ни в одном кейсе и ни в одной фразе: найти его можно только по смыслу
    nonce = "щъюфыв"
    # фраза людей к другому кейсу, слов которой нет в тексте самого кейса
    idx = json.loads(_read("assets/cases/ru.json"))
    q = json.loads(_read("assets/cases/q-ru.json"))
    byid = {c[0]: c for c in idx["cases"]}
    pick = None
    for cid in sorted(q):
        body = " ".join(str(x) for x in byid[cid][2:16]).lower()
        for ph in q[cid].split(" · "):
            ws = [w for w in re.findall(r"[а-яё]{5,}", ph.lower())]
            if len(ws) >= 2 and not any(w[:-2] in body for w in ws):
                pick = (cid, ph)
                break
        if pick:
            break
    assert pick, "нет фразы, которой нет в тексте кейса"
    for size in ((390, 844), (1440, 900)):
        ctx, pg = e["C"].new_page(e["browser"], size, lang="ru")
        try:
            calls = _semantic_route(ctx, vec)
            pg.goto(e["base"] + "/?lang=ru", wait_until="load")
            pg.wait_for_timeout(400)
            pg.click("#hdr-q")
            pg.wait_for_function("() => document.querySelectorAll('#cx-list .cx-it').length >= 24", timeout=8000)
            pg.fill("#cx-in", nonce)
            pg.wait_for_function("(id) => { const a = document.querySelector('#cx-list .cx-it'); return a && a.getAttribute('data-id') === id; }",
                                 arg=target, timeout=8000)
            assert calls and "embed?q=" in calls[-1], (size, "главная спросила воркер", calls[-3:])
            pg.goto(e["base"] + "/cases/ru/m09-01/", wait_until="load")
            pg.wait_for_timeout(400)
            pg.click("#cq-b")
            pg.keyboard.type(nonce)
            pg.wait_for_function("(id) => { const a = document.querySelector('#cres li a'); return a && a.getAttribute('href').indexOf('/' + id + '/') >= 0; }",
                                 arg=target, timeout=8000)
            assert not pg.errors, (size, pg.errors[:3])
        finally:
            ctx.close()
    # запасной путь: воркер отвечает ошибкой — находит фраза людей
    ctx, pg = e["C"].new_page(e["browser"], (1440, 900), lang="ru")
    try:
        calls = _semantic_route(ctx, status=503)
        pg.goto(e["base"] + "/?lang=ru", wait_until="load")
        pg.wait_for_timeout(400)
        pg.click("#hdr-q")
        pg.wait_for_function("() => document.querySelectorAll('#cx-list .cx-it').length >= 24", timeout=8000)
        pg.fill("#cx-in", pick[1])
        pg.wait_for_timeout(1200)
        ids = pg.evaluate("() => [...document.querySelectorAll('#cx-list .cx-it')].slice(0, 24).map(a => a.getAttribute('data-id'))")
        assert pick[0] in ids, ("без воркера фраза людей находит кейс", pick, ids[:5])
        assert calls, "воркер спрашивали, ответ — ошибка"
        assert not pg.errors and not pg.bad, (pg.errors[:3], pg.bad[:3])
    finally:
        ctx.close()


def test_render_case_photo_on_the_phone():
    """FR-SITE341, FR-SITE352: на телефоне лицо на снимке видно целиком и не под шапкой — у кейсов, где оно стоит с краю или выше всех."""
    import build_case_pages as P
    F = P.FACE
    ids = {min(F, key=lambda c: F[c][0]), max(F, key=lambda c: F[c][0]), min(F, key=lambda c: F[c][1] - F[c][2]), max(F, key=lambda c: F[c][2])}
    for cid in sorted(ids):
        for lang, size in (("ru", (390, 664)), ("en", (390, 844)), ("ru", (360, 640)), ("en", (430, 932)), ("ru", (768, 1024))):
            ctx, pg = _open(lang, cid, size)
            try:
                pg.evaluate("() => document.fonts.ready")
                r = pg.evaluate("""([x, y, w]) => { const f = document.querySelector('.hero-i').getBoundingClientRect(), i = document.querySelector('.hero-i img');
                  const p = getComputedStyle(i).objectPosition.split(' ').map((v) => parseFloat(v) / 100), k = Math.max(f.width / 16, f.height / 9), W = 16 * k, H = 9 * k;
                  const L = f.left + (f.width - W) * p[0], T = f.top + (f.height - H) * p[1], h = w * W * 1.3 / 2;   /* лицо чуть выше своей ширины */
                  return { face: [L + (x - w / 2) * W, L + (x + w / 2) * W, T + y * H - h, T + y * H + h], f: [f.left, f.right, f.top, f.bottom], hdr: document.getElementById('hdr').getBoundingClientRect().bottom }; }""", list(F[cid]))
                a, b, t, z = r["face"]
                assert a >= r["f"][0] and b <= r["f"][1] and t >= r["hdr"] - 6 and z <= r["f"][3] + 6, (lang, cid, size, r)
            finally:
                ctx.close()


def test_render_extreme_cases_fit():
    """FR-SITE352, FR-SITE353: у кейсов с самыми длинными заголовком, лидом, вопросом, шагом, числом, часами и нюансом каждый шаг помещается
    на экране целиком, ничто ни на что не наезжает. Те же проверки по всем 2000 страниц — tools/qa/case-fit.js (шесть минут)."""
    import build_case_flows as BF
    e, node = _env(), shutil.which("node")
    if not node:
        _skip("нет node")
    env = dict(os.environ, BASE=e["base"], ROOT=_ROOT)
    env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    if subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        _skip("нет Playwright для Node")
    SY, idx, flows, nu = _story(), _index(), BF.load_flows(), _nuances()
    ids = {"lg06-01", "lg03-10", "m08-02"}
    for li, lang in enumerate(("ru", "en")):
        c, st = idx[lang], lambda x: flows[x]["ops"] + flows[x]["tobe"]
        for key in (lambda x: len(c[x][2]), lambda x: len(c[x][15]), lambda x: len(c[x][3]), lambda x: max(len(s["t"][li]) + 2 * len(s["n"][li]) for s in st(x)),
                    lambda x: len(SY.kpi(lang, c[x][12], c[x][13])[0]), lambda x: BF.totals(flows[x])[0][0], lambda x: len(nu[x][lang]),
                    lambda x: max(len(w) for s in st(x) for w in s["n"][li].split())):
            ids.add(max(flows, key=lambda x: (key(x), x)))
    r = subprocess.run([node, os.path.join(_ROOT, "tools", "qa", "case-fit.js")] + sorted(ids), env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "замечаний 0" in r.stdout, (r.stdout + r.stderr)[-1500:]


def test_render_lines_of_a_step_have_air():
    """FR-SITE366: два снимка владельца 29.12 — узкий телефон 320 × 568 и телефон лёжа: между часами под полосой, числом, подписью, исполнителем,
    именем шага и текстом везде просвет; то же — у кейсов с возвратом, длинным вопросом и подписью и на экранах с панелями браузера."""
    e, node = _env(), shutil.which("node")
    if not node:
        _skip("нет node")
    env = dict(os.environ, BASE=e["base"], ROOT=_ROOT)
    env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    if subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        _skip("нет Playwright для Node")
    r = subprocess.run([node, os.path.join(_ROOT, "tools", "qa", "case-fit.js"), "m17-03", "m09-01", "m12-04", "lg04-06", "s15-06"]
                       + ["320x568", "360x560", "375x548", "390x664", "844x390", "750x342", "1366x650"], env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "замечаний 0" in r.stdout, (r.stdout + r.stderr)[-1500:]


def test_render_header_cta_fits():
    """FR-SITE300: шапка кейса с кнопкой «ИИ-трансформация» — в один ряд, кнопка в одну строку и в экране, без бокового скролла."""
    for lang in ("ru", "en"):
        for size in ((320, 568), (390, 844), (1440, 900)):
            ctx, pg = _open(lang, "m09-04", size)
            try:
                r = pg.evaluate("""() => { const c = document.querySelector('.cta'), b = c.getBoundingClientRect(),
                    l = document.querySelector('.hdr .logo').getBoundingClientRect(), g = document.querySelector('.hdr-r').getBoundingClientRect();
                    return { t: c.textContent.trim(), r: b.right, h: b.height, gap: g.left - l.right, fit: c.scrollWidth <= c.clientWidth }; }""")
                assert r["t"] == ("ИИ-трансформация" if lang == "ru" else "AI Transformation"), (lang, size, r)
                assert r["r"] <= size[0] and r["h"] < 70 and r["gap"] >= 8 and r["fit"], (lang, size, r)
                _clean(pg, (lang, size))
            finally:
                ctx.close()


def test_render_case_story():
    """FR-SITE351, FR-SITE352: прокрутка ведёт процесс по шагам туда и обратно, число и шаг совпадают с данными, кнопка — на первом экране, поиск
    и язык в шапке открываются, ничего не вылезает — у непохожих кейсов: дни, деньги и спорный случай, равные клетки, «30 дней → 42
    минуты»."""
    go = """([i, n]) => { const r = document.getElementById('run').getBoundingClientRect(); scrollTo(0, r.top + scrollY + (r.height - innerHeight) * (i + 0.5) / n); }"""
    for lang, cid, size in (("ru", "md18-02", (1440, 900)), ("en", "lg03-10", (390, 844)), ("ru", "m08-02", (375, 667)), ("en", "lg11-04", (1024, 768))):
        where = (lang, cid, size)
        ctx, pg = _open(lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            assert pg.evaluate("() => document.querySelector('.hero .btn').getBoundingClientRect().bottom") <= size[1], (where, "кнопка титула")
            st = _json(_page(lang, cid), "data")["st"]
            n = len(st)
            for i in list(range(n)) + [2, 0]:   # вперёд по всем и назад
                pg.evaluate(go, [i, n])
                want = st[i].get("q") or st[i].get("n") or ""
                pg.wait_for_function("([i, t]) => document.querySelectorAll('.sx li')[i].classList.contains('on') && document.querySelector('.ct b').textContent === t",
                                     arg=[i, want], timeout=4000)
                pg.wait_for_function("(i) => +getComputedStyle(document.querySelectorAll('.sx li')[i]).opacity > .95", arg=i, timeout=4000)
                pg.wait_for_timeout(120)
                r = pg.evaluate("""() => { const l = document.querySelector('.sx li.on'), b = l.getBoundingClientRect(), t = l.querySelector('h3').getBoundingClientRect();
                    return [b.bottom, innerHeight, +getComputedStyle(l).opacity, document.querySelectorAll('.sx li.on').length, b.top,
                            document.querySelector('.wk').getBoundingClientRect().bottom, t.right, innerWidth, !!document.querySelector('.ct b i')]; }""")
                assert r[0] <= r[1] and r[2] > .9 and r[3] == 1 and r[4] > r[5] and r[6] <= r[7] and r[8] == ("i" in st[i]), (where, i, r)
            pg.evaluate("() => { scrollTo(0, 0); }")
            pg.click("#lang-b")
            assert pg.is_visible("#lang-m a") and pg.get_attribute("#lang-m a", "href") == ("/cases/%s/" if lang == "ru" else "/cases/ru/%s/") % cid, where
            pg.keyboard.press("Escape")
            pg.click("#cq-b")
            pg.wait_for_selector("#cso:not([hidden])", timeout=4000)
            pg.keyboard.press("Escape")
            _clean(pg, where)
        finally:
            ctx.close()


def test_render_case_without_script():
    """FR-SITE351: скрипт не загрузился — весь кейс всё равно читается: шаги списком, снимок и кнопки на месте, ничего не спрятано."""
    e = _env()
    for lang, size in (("ru", (1440, 900)), ("en", (390, 844))):
        ctx = e["browser"].new_context(viewport={"width": size[0], "height": size[1]}, java_script_enabled=False)
        try:
            pg = ctx.new_page()
            pg.goto(e["base"] + ("/cases/ru/m09-01/" if lang == "ru" else "/cases/m09-01/"), wait_until="load")
            r = pg.evaluate("""() => { const v = (e) => { const s = getComputedStyle(e), b = e.getBoundingClientRect(); return s.visibility === 'visible' && +s.opacity === 1 && b.height > 20; };
              const li = [...document.querySelectorAll('.sx li')]; return { n: li.length, li: li.every(v), r: [...document.querySelectorAll('.r')].every(v),
                order: li.every((x, i) => !i || x.getBoundingClientRect().top >= li[i - 1].getBoundingClientRect().bottom - 1), over: document.documentElement.scrollWidth - innerWidth }; }""")
            assert r["n"] >= 9 and r["li"] and r["r"] and r["order"] and r["over"] <= 0, (lang, size, r)
        finally:
            ctx.close()


def test_render_case_story_phone():
    """FR-SITE351, ред. 29.12 (владелец: «на мобилке сейчас как-то вообще не очень оно такое сверху… карточки какие-то здоровые… [кнопку] можно
    посередине»): снимок — от края до края под шапкой и не выше 40 % экрана, заголовок, лид и кнопка — по центру под ним, на первом экране;
    бруски недели — 64 px, число шага — по центру; похожих кейсов видно больше одного."""
    for lang, cid, size in (("ru", "md18-02", (390, 844)), ("en", "lg06-01", (390, 664)), ("en", "sm07-01", (360, 640))):
        ctx, pg = _open(lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            r = pg.evaluate("""() => { const q = (s) => document.querySelector(s).getBoundingClientRect(), i = q('.hero-i'), b = q('.hero .btn'), c = q('.row li');
                return {i: [i.left, i.right, i.top, i.height], h: q('#hdr').bottom, b: [b.width, b.height, b.bottom], w: innerWidth, H: innerHeight,
                        mid: ['.hero .btn', '.h1', '.lead', '.ct'].map((s) => { const x = document.createRange(); x.selectNodeContents(document.querySelector(s));
                              const y = s === '.hero .btn' ? b : x.getBoundingClientRect(); return (y.left + y.right) / 2 - innerWidth / 2; }),
                        rad: getComputedStyle(document.querySelector('.hero-i')).borderTopLeftRadius, wk: q('.wk').height, card: c.width}; }""")
            where = (lang, cid, size, r)
            assert r["i"][0] <= 0 and r["i"][1] >= r["w"] and abs(r["i"][2] - r["h"]) <= 1 and r["rad"] == "0px", where
            assert 0.17 * r["H"] <= r["i"][3] <= 0.4 * r["H"], where
            assert r["b"][0] == 288 and r["b"][1] == 52 and r["b"][2] <= r["H"], where
            assert all(abs(x) <= 8 for x in r["mid"]), where
            assert 56 <= r["wk"] <= 72 and r["card"] <= 0.68 * r["w"], where
            _clean(pg, where)
        finally:
            ctx.close()


def test_home_cases_open_from_light_index():
    """FR-SITE303 (владелец 13.12: «"загружаем кейсы" очень долго ща было на сайте — надо сразу открывать»): окно кейсов на
    главной рисует список из лёгкого индекса страниц кейсов (search.json), берёт его заранее, когда страница простаивает,
    а полную базу не держит за фразами людей."""
    home = _read("index.html")
    assert "function cxLite(" in home and "'search.json'" in home, "лёгкий индекс для списка"
    assert "requestIdleCallback(go" in home, "лёгкий индекс берётся заранее"
    load = home[home.index("function cxLoad()"):home.index("function norm(")]
    assert "Promise.all" not in load, "полная база не ждёт фраз людей"
    for lang in ("ru", "en"):
        idx = json.loads(_read("cases/ru/search.json" if lang == "ru" else "cases/search.json"))
        full = json.loads(_read("assets/cases/%s.json" % lang))
        assert [c[0] for c in idx["c"]] == [c[0] for c in full["cases"]], (lang, "порядок лёгкого индекса = порядок базы")
        assert [c[2] for c in idx["c"]] == [c[2] for c in full["cases"]], (lang, "заголовки те же")


def test_render_home_cases_open_at_once():
    """FR-SITE303: полная база кейсов идёт 5 секунд — карточки в окне поиска всё равно есть через полсекунды после лупы, запрос
    ищет по лёгкому индексу, а когда база пришла — по ней; ошибок страницы нет."""
    e = _env()
    for lang, size in (("ru", (390, 844)), ("en", (1440, 900))):
        ctx, pg = e["C"].new_page(e["browser"], size, lang=lang)
        try:
            slow = []
            def hold(route, *_):
                slow.append(route)
            ctx.route(re.compile(r"/assets/cases/(ru|en)\.json$"), hold)
            pg.goto(e["base"] + "/?lang=" + lang, wait_until="load")
            pg.wait_for_timeout(1500)
            pg.click("#hdr-q")
            pg.wait_for_function("() => document.querySelectorAll('#cx-list .cx-it').length >= 24", timeout=500)
            pg.fill("#cx-in", "стоматология" if lang == "ru" else "dental")
            pg.wait_for_timeout(300)
            assert pg.evaluate("() => document.querySelectorAll('#cx-list .cx-it').length") > 0, (lang, "поиск по лёгкому индексу")
            assert slow, (lang, "полную базу просили")
            for r in slow:
                r.continue_()
            pg.wait_for_timeout(1500)
            assert pg.evaluate("() => document.querySelectorAll('#cx-list .cx-it').length") > 0, (lang, "поиск по полной базе")
            assert not pg.errors, (lang, pg.errors[:3])
        finally:
            ctx.close()


if __name__ == "__main__":
    failed = skipped = 0
    for name, fn in sorted(globals().items(), key=lambda kv: (kv[0].startswith("test_render"), kv[0])):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("ok   %s" % name)
            except Skip as e:
                skipped += 1
                print("skip %s: %s" % (name, e))
            except Exception as e:  # AssertionError и любые сбои
                failed += 1
                print("FAIL %s: %s: %s" % (name, type(e).__name__, e))
    print("\nСтраницы кейсов со схемой: %s, пропущено %d" % ("ПРОВАЛОВ %d" % failed if failed else "все тесты пройдены", skipped))
    raise SystemExit(1 if failed else 0)

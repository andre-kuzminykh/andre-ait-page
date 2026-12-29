# -*- coding: utf-8 -*-
"""Тесты страниц кейсов со схемой — FR-SITE288 (скроллителлинг по шаблону andre-ai-cases/reels/scrolly).

Запуск: `python3 tests/test_cases.py` или через pytest. Строковые проверки — без зависимостей; формат веб-схемы проверяется
в Node (нет node — пропуск), страница целиком — в Chromium через Playwright (имя test_render_*; нет их — пропуск).

Страницы собирает `python3 tools/build_case_flows.py` (схема: движок рилса в Chromium по tools/cases/flow/*.json) и
`python3 tools/build_case_pages.py` (страницы). Общие проверки страниц кейсов (FR-SITE287) — в tests/test_site.py.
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

PILOT = ["m09-%02d" % i for i in range(1, 11)]   # пилот FR-SITE288: 10 сценариев m09, на них — проверки вёрстки; схема — у всех (FR-SITE292)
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


# ── сборка и данные ─────────────────────────────────────────────────────────

def test_case_flows_build_is_fresh():
    """FR-SITE288: схемы и движок собраны из текущих данных (отпечатки сходятся) — как build_case_pages.py --check у страниц."""
    r = subprocess.run([sys.executable, os.path.join(_ROOT, "tools", "build_case_flows.py"), "--check"],
                       capture_output=True, text=True, cwd=_ROOT)
    assert r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def test_pilot_cases_have_flows():
    """FR-SITE288: у всех десяти кейсов пилота есть пошаговые данные, они целы и пересчитаны на обоих языках."""
    import build_case_flows as BF
    flows = BF.load_flows()
    assert set(PILOT) <= set(flows), sorted(set(PILOT) - set(flows))
    ready, stale = BF.scrolly_cases()
    assert not stale, stale[:10]
    for cid in PILOT:
        assert set(ready.get(cid, {})) == {"ru", "en"}, cid
        f = flows[cid]
        assert f["ops"] and f["tobe"] and f["end"][0] and f["end"][1], cid
        for s in f["ops"] + f["tobe"]:
            assert s["t"][0] and s["t"][1] and not CYR.search(s["t"][1] + s["n"][1]), (cid, s["n"])


def test_title_words_fit_the_phone():
    """FR-SITE292: заголовок страницы кейса не вылезает за экран телефона: слово через дефис не рвётся, только пока влезает в
    строку (21 знак при кегле «ширина / 13»), длиннее — переносится по дефису; неразрывного куска длиннее строки нет ни у одного
    кейса."""
    import build_case_pages as BP
    assert 'class="nw"' not in BP.accent("How to raise inquiry-to-sales-office-visit conversion")
    assert '<span class="nw">санаторно-курортной</span>' in BP.accent("путёвки санаторно-курортной")
    idx = _index()
    for lang in ("ru", "en"):
        for cid, c in idx[lang].items():
            h = BP.accent(c[2])
            nw = r'<span class="nw">((?:<span class="pv">\w+</span>|[^<])*)</span>'
            chunks = re.findall(nw, h)
            words = re.sub(nw, " ", h)
            words = re.sub(r"<[^>]+>", "", words).replace("-", " ").split()
            for w in [re.sub(r"<[^>]+>", "", x) for x in chunks] + [html_lib.unescape(x) for x in words]:
                assert len(w) <= BP.NW_MAX, (lang, cid, w)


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
    """FR-SITE292: схема — у всех 1000 кейсов (по файлу на подсегмент), данные целы и пересчитаны на обоих языках; форма — как у
    принятого пилота: три этапа, 4–6 шагов «Было» и 4–7 «Стало», агенты и в «Было», и в «Стало», людям «Стало» — меньше часов, развилки —
    в этапе шага над ними, цикл — не у развилки (иначе дуга ляжет на её линии), не больше одной развилки-исключения и одного цикла."""
    import build_case_flows as BF
    idx, flows = _index(), BF.load_flows()
    assert set(flows) == set(idx["ru"]), sorted(set(idx["ru"]) - set(flows))[:20]
    files = sorted(f for f in os.listdir(os.path.join(_ROOT, "tools", "cases", "flow")) if f.endswith(".json"))
    assert files == sorted({c.split("-")[0] + ".json" for c in idx["ru"]}), "по файлу на подсегмент"
    ready, stale = BF.scrolly_cases(idx)
    assert not stale and set(ready) == set(flows), stale[:10]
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
                    assert j and not (fork(j) or fork(j - 1) or fork(j + 1)), (cid, "цикл у развилки", s["n"][0])
                if s.get("ns"):
                    assert not (s.get("a") or s.get("b")), (cid, s["n"][0])
                alts += bool(s.get("alt"))
                loops += bool(s.get("loop"))
        assert alts <= 1 and loops <= 1, cid


def test_reel_engine_is_shared_and_patched():
    """FR-SITE288: один движок на все кейсы — место для данных, метрика кейса, рубли, камера и мост шаблона; сам не играет."""
    t = _read("cases/scrolly/reel.html")
    assert t.count("/*CASE-DATA*/") == 1
    assert 'if (typeof KPI !== "undefined") { mets[0].oldV.textContent = KPI[0]' in t
    assert 'kpi: typeof KPI !== "undefined" ? KPI : null' in t
    # FR-SITE304: и по-русски — доллары, тысячи через неразрывный пробел
    assert '"$" + String(Math.round(v / 80)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, "\\u00a0")' in t and '₽' not in t and 'typeof LANG0 !== "undefined"' in t
    assert "SCROLLY_CAM" in t and "window.__MODEL" in t and 'm.k !== "t"' in t
    assert "autoplay" not in t
    # FR-SITE292: длинная метрика кейса ужимается по ширине своей колонки итогов (и в веб-схеме телефона — колонки по значениям)
    assert "function fitKpi() {" in t and "  function fitText() {\n    fitKpi();\n" in t
    d = _read("cases/scrolly/diagram.js")
    assert "const fitBar = () => {" in d and "  function setBar(T) {\n    fitBar();\n" in d
    # FR-SITE292: длинное слово в названии шага уменьшает кегль своей карточки — до замера её высоты
    assert "const fitNm = (e) => {" in d and '      e.el.style.transform = "none";\n      fitNm(e);\n' in d
    assert 'bar.style.gridTemplateColumns = L.map((s) => "minmax(0," + Math.max(7, s.length) + "fr)").join(" ");' in d


def test_scrolly_assets_match_sources():
    """FR-SITE288: page.css и page.js — копии исходников из tools/cases/scrolly (руками в cases/ не правятся)."""
    for name in ("page.css", "page.js"):
        assert _read("cases/scrolly/" + name) == _read("tools/cases/scrolly/" + name), name
    css, js = _read("cases/scrolly/page.css"), _read("cases/scrolly/page.js")
    # класс лица карточки .fa совпадает с классом Font Awesome главной — шрифт карточки сбрасывается
    assert ".panel .fa{font-family:inherit" in css
    assert 't.replace("/*CASE-DATA*/", () => CJ)' in js and "createObjectURL" in js
    # владелец 09.12 (так же в шаблоне andre-ai-cases, 161b2a0): хук — описанием, итоги — по центру карточек, без пустого хвоста и
    # растворения статьи перед финалом, финал — по содержимому, без пятен свечения
    assert "--fin" not in js + css
    # на титуле — картинка сценария (FR-SITE289), схемы на нём нет: она появляется, только когда начинаешь листать (владелец 10.12) —
    # на телефоне панель выезжает с первых пикселей прокрутки, на ноутбуке кадр рилса проявляется, как только титул тронулся
    assert "fitCover" not in js and "trimCover" not in js and "intro .panel" not in css
    assert 'if (!wide && intro.classList.contains("im")) showAt = 4;' in js
    assert 'root.classList.toggle("top", y < 4);' in js and ".js.top .pl{opacity:0;" in css
    # титул — отдельный первый экран; между титулом и статьёй прокрутка не останавливается (владелец 09.12)
    assert ".intro{min-height:100svh;justify-content:center;" in css and "function settle()" in js
    assert ".lead .s{display:inline}" in css and ".ko:empty{display:none}" in css and "justify-content:center;padding:.85rem" in css
    # карточки похожих и найденного — картинка сценария и заголовок поверх неё внизу, стрелка справа (FR-SITE290)
    assert ".cres a,.row a{position:relative;isolation:isolate;display:flex;align-items:flex-end;aspect-ratio:16/9;" in css
    assert ".cres a::before,.row a::before{content:\"\";position:absolute;right:.95rem;bottom:1rem;" in css
    assert "min-height:100svh;\n  padding:calc(var(--hdt) + 2.5rem)" not in css and ".offer::before" not in css and ".of-cw::before" not in css
    assert "seen.observe(offer);" in js and "new IntersectionObserver((es) => es.forEach((e) => {\n    if (e.intersectionRatio" not in js
    # «Итог» одним абзацем — на веб-схеме все строки итога сразу
    assert 'S.board >= brs.length ? "all"' in _read("cases/scrolly/diagram.js")
    # общий план: перенос строки — снаружи рамок этапов, углы связей скруглены (DIAG_PATCH)
    assert "ex = right(prev[0]) + 28, en = first.x - 28," in _read("cases/scrolly/diagram.js")
    assert "line(path(p), head(last[0], last[1], dir), j);" in _read("cases/scrolly/diagram.js")
    assert "DiagramFmt" in _read("cases/scrolly/diagram.js")


# ── страница кейса ──────────────────────────────────────────────────────────

def test_scrolly_case_pages():
    """FR-SITE288: титул (заголовок, хук, четыре цифры), статья по шагам схемы, похожие кейсы до финала, финал с оффером."""
    import build_case_flows as BF
    idx, flows = _index(), BF.load_flows()
    for cid in PILOT:
        f = flows[cid]
        for lang in ("ru", "en"):
            li, c, p = (0 if lang == "ru" else 1), idx[lang][cid], _page(lang, cid)
            where = "%s/%s" % (lang, cid)
            assert '<main class="sc">' in p, where
            for ref in ("/cases/scrolly/diagram.css", "/cases/scrolly/page.css", "/cases/scrolly/diagram.js", "/cases/scrolly/page.js"):
                assert ref in p, (where, ref)
            # шапка: поиск и язык — в шапке, до заголовка
            hdr = p[p.index('<header class="hdr"'):p.index("</header>")]
            assert 'id="cq-b"' in hdr and 'id="cq"' not in hdr and 'id="lang"' in hdr and 'class="btn cta"' in hdr, where
            assert p.index('<div class="cso" id="cso" hidden') > p.index("</header>"), (where, "окно поиска — после шапки")
            intro = p[p.index('<section class="intro'):p.index('</section>', p.index('<section class="intro'))]
            # на титуле — картинка сценария, схемы нет (владелец 10.12: «схема появляется, только когда листать уже начинаешь»)
            assert intro.startswith('<section class="intro im"'), where
            assert '<div class="cov" aria-hidden="true"><img src="/assets/cases/img/%s.jpg"' % cid in intro, where
            assert 'class="panel"' not in intro, (where, "на титуле схемы нет")
            # заголовок — две строки из данных схемы
            h1 = re.search(r'<h1[^>]*><span class="l">(.*?)</span> <span class="l go">(.*?)</span></h1>', p)
            t1, _, t2 = f["title"][li].partition(" / ")
            assert h1 and _text(h1.group(1)) == t1 and _text(h1.group(2)) == t2, where
            # четыре цифры: метрика сценария, часы людей, стоимость труда, шаги агентов
            kp = re.findall(r'<div class="kpi" style="--i:\d"><s class="ko"[^>]*>(.*?)</s><b class="kn"(?: style="--n:\d+")?>(.*?)</b><span class="kc">(.*?)</span></div>', p)
            assert len(kp) == 4, (where, kp)
            assert (_text(kp[0][0]), _text(kp[0][1]), _text(kp[0][2])) == (c[12].replace("\u00a0", " "), c[13].replace("\u00a0", " "), f["kc"][li]), (where, kp[0])
            assert re.search(r"\d", kp[1][1]) and re.search(r"\d", kp[2][1]) and re.search(r"\d", kp[3][1]), where
            # статья: блоки по порядку схемы, тексты всех шагов на месте
            main = p[p.index('<main class="sc">'):p.index("</main>")]
            got = re.findall(r'<section class="step" data-a="([^"]+)">', main)
            want = (["start"] + ["ops:%d" % i for i in range(len(f["ops"]))] + ["overview", "switch"]
                    + ["tobe:%d" % j for j in range(len(f["tobe"]))] + ["human", "totals"])
            it = iter(want)
            assert got[0] == "start" and all(a in it for a in got), (where, got)
            assert {"switch", "human", "totals"} <= set(got), (where, got)
            for s in f["ops"] + f["tobe"]:
                assert html_lib.escape(s["t"][li], quote=False) in main, (where, s["n"][li])
            # данные страницы: шаги статьи ↔ отрезки ролика ↔ состояния веб-схемы
            D, M, CJ = _json(p, "data"), _json(p, "model"), _json(p, "case-js")
            assert D["lead"] == 1 and len(D["steps"]) == len(got) == len(M["states"]), where
            assert M["states"][0] == {"k": "hero", "n": -1} and M["states"][-1] == {"k": "totals", "n": 4}, where
            for (a0, a1), (b0, _) in zip(D["steps"][1:], D["steps"][2:]):
                assert a0 <= a1 <= D["poster"] and a0 <= b0, (where, D["steps"])
            assert M["kpi"] == [c[12], c[13]] and M["SA"]["days"] == 0 and M["SB"]["days"] == 1, where
            assert M["lang"] == lang and len(M["mets"]) == 4, where
            assert 'var LANG0 = "%s";' % lang in CJ and "var KPI = %s;" % json.dumps([c[12], c[13]], ensure_ascii=False) in CJ, where
            # похожие кейсы — в конце до финала (владелец 08.12); финал: вывод кейса, оффер, кнопка, подпись; «Обсудить такой процесс»
            # убран (владелец 09.12)
            off = main[main.index('<section class="offer"'):]
            assert 0 < main.index('class="rel"') < main.index('<section class="offer"'), where
            assert '<ul class="row" tabindex="0"' in main, (where, "лента похожих — и с клавиатуры")
            assert 'class="by of-r"' in off and off.count('class="btn"') == 1, where
            assert "ask=" not in off and 'class="link"' not in off, (where, "«Обсудить такой процесс» убран")
            # вывод — всегда две строки (владелец 09.12): верхняя — что берёт агент (оранжевым), нижняя — что остаётся человеку
            # (фиолетовым); кегль — по самой длинной строке (--n)
            n, punch = re.search(r'<h2 class="of-h[^"]*" id="of-h" style="--d:0;--n:(\d+)">(.*?)</h2>', off).groups()
            lines = re.findall(r'<span class="ln">(.*?)</span>', punch)
            assert len(lines) == 2 and '<em class="go">' in lines[0] and '<em class="pv">' in lines[1], (where, lines)
            assert int(n) == max(len(_text(x)) for x in lines) <= BF.END_MAX, (where, n)
            assert re.sub(r"\W+", "", _text(punch)) == re.sub(r"\W+", "", f["end"][li]), where
            assert not re.search(r"\.(</em>)?</span>", punch), (where, "точка в конце строки вывода")
            if lang == "en":   # английская страница — без кириллицы: шапка, статья, данные схемы и ролика
                for part in (hdr, main, json.dumps(M, ensure_ascii=False), CJ):
                    assert not CYR.search(_text(part) if part is main or part is hdr else part), (where, CYR.findall(part)[:5])


def test_case_conclusion_is_agent_then_human():
    """FR-SITE288: вывод кейса — две фразы «… — агенту. … — человеку.» на обоих языках, строка не длиннее END_MAX; иначе схема устарела
    и у кейса остаётся прежняя страница."""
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
    # итоги и шаги английской схемы (пересчёт движка, tools/cases/flow/out) — тоже в долларах
    for cid in flows:
        out = json.loads(_read("tools/cases/flow/out/%s.json" % cid))
        if "₽" in json.dumps(out["en"], ensure_ascii=False):
            bad.append("en %s out: ₽ в пересчёте схемы" % cid)
    assert not bad, (len(bad), bad[:20])
    # и движок английской схемы считает в долларах: те же ставки в рублях / курс
    assert BF.USD_RUB > 0 and '"$" + String(Math.round(v / %d))' % BF.USD_RUB in BF.MONEY_TO[1]
    assert "v / %d" % BF.USD_RUB in BF.DIAG_FMT and '"₽"' not in BF.DIAG_FMT.split("money(v)")[1].split("}")[0]


def test_case_nuance_on_page():
    """FR-SITE297: врезка нюанса — в статье сразу за абзацем своего шага «Стало», одна на страницу, на обоих языках, без подписи
    «Нюанс · шаг» (слово «Нюанс» — только aria-label); у кейса без нюанса её нет."""
    import build_case_flows as BF
    import build_case_pages as P
    flows, nu = BF.load_flows(), _nuances()
    for cid, x in sorted(nu.items()):
        s = flows[cid]["tobe"][x["tobe"]]
        for lang in ("ru", "en"):
            li, p = (0 if lang == "ru" else 1), _page(lang, cid)
            if cid in P.STORY:   # новый вид (FR-SITE351): нюанс — при выводе, крупнее
                assert p.count('class="nu ') == 1 and P.e(x[lang]) in p.replace("\u00a0", " "), (lang, cid)
                continue
            art = p[p.index('<article class="txt" id="story">'):p.index("</article>")]
            want = ('<p>%s</p><aside class="nu" aria-label="%s"><p>%s</p></aside>'
                    % (P.e(s["t"][li]), P.UI[lang]["nu"], P.e(x[lang])))
            assert p.count('class="nu"') == 1 and want in art, (lang, cid)
    for bare in [cid for cid in sorted(flows) if cid not in nu][:1]:   # пока не у всех: страница без нюанса — без врезки
        for lang in ("ru", "en"):
            assert 'class="nu"' not in _page(lang, bare), (lang, bare)


def test_no_whatsapp_in_cases():
    """FR-SITE298: в кейсах WhatsApp заменён на Telegram (владелец 11.12: «вотсап на тг»). Пара «WhatsApp и Telegram» — один Telegram,
    союз в перечне остаётся, системы без повтора, «Telegram-канал» не склеивается с чатом. Слова WhatsApp нет ни в индексе кейсов, ни в
    слоях сайта (переводы, схемы, цифры, нюансы), ни на страницах и в лентах главной. Фразы людей для поиска (tools/cases/q) — как люди
    пишут запрос, их не трогаем: «запись в ватсапе» по-прежнему находит такой кейс."""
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
    for d in ("en", "flow", os.path.join("flow", "out"), "num", "nuance"):
        p = os.path.join(_ROOT, "tools", "cases", d)
        files += [os.path.join(p, n) for n in sorted(os.listdir(p)) if n.endswith(".json")]
    bad = [os.path.relpath(p, _ROOT) for p in files if wa.search(open(p, encoding="utf-8").read())]
    for top in (os.path.join(_ROOT, "cases"), os.path.join(_ROOT, "cases", "ru")):
        for cid in sorted(os.listdir(top)):
            p = os.path.join(top, cid, "index.html")
            if os.path.exists(p) and wa.search(open(p, encoding="utf-8").read()):
                bad.append(os.path.relpath(p, _ROOT))
    assert not bad, "WhatsApp: " + ", ".join(bad[:10])


def test_case_toggle_icons():
    """FR-SITE299: переключатель «Было / Стало» у схемы — значки человека и робота, без стрелки и меньше (владелец 11.12: «сделай как
    тут было стало только вот человек и робот но без стрелки и скролл поменьше размер», «поменьше» — сам переключатель). На ноутбуке —
    в кадре схемы (правка сборки движка), на телефоне — над цифрами панели; слова остаются подсказкой."""
    import build_case_pages as BP
    reel = _read("cases/scrolly/reel.html")
    assert '$("segA").innerHTML = icon("human", "#F97316"); $("segB").innerHTML = icon("ai", "#a071ff");' in reel
    assert '$("segA").title = C.seg[0]; $("segB").title = C.seg[1];' in reel and "textContent = C.seg" not in reel
    assert ".toggle .seg { position: relative; width: 62px; height: 48px;" in reel and 'translateX(" + (62 * g) + "px)' in reel
    assert "180 * g" not in reel
    css, js = _read("cases/scrolly/page.css"), _read("cases/scrolly/page.js")
    assert ".tg{display:none}" in css and ".pl.st .tk{transform:translateX(34px)}" in css
    assert 'pl.classList.toggle("st", after(i))' in js and "dg.set(i, force)" in js
    for lang in ("ru", "en"):
        for cid in PILOT[:3] + ["s05-03", "lg19-07"]:
            h = _page(lang, cid)
            assert h.count(BP.TOGGLE) == 1, (lang, cid)
            assert h.index(BP.TOGGLE) < h.index('<div class="panel"></div>'), (lang, cid)
    # без стрелки: в переключателе только ползунок и два значка
    assert BP.TOGGLE.count("<svg") == 2 and "→" not in BP.TOGGLE and "arrow" not in BP.TOGGLE


def test_case_header_cta():
    """FR-SITE300: кнопка в шапке кейса — «ИИ-трансформация» / «AI Transformation», как на главной (владелец 11.12: «"ИИ диагностика"
    неровно и пусть будет ИИ-трансформация»). Неразрывного дефиса «‑» на страницах кейсов нет: в JetBrains Mono его нет, и он
    рисовался чужим шрифтом."""
    want = {"ru": "ИИ-трансформация", "en": "AI Transformation"}   # ред. 14.12 (FR-SITE312) и 23.12 (FR-SITE328)
    cta = re.compile(r'<a class="btn cta" href="([^"]+)">([^<]+)<')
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
            "en": ("Scale your business, not your headcount", "The assessment and your first process are free — then an AI transformation plan built around your company.")}
    for lang in ("ru", "en"):
        off = _page(lang, PILOT[0])
        off = off[off.index('<section class="offer"'):]
        of = re.sub(r"<[^>]+>", "", " ".join(re.findall(r'<p class="of-[ts]">(.*?)</p>', off)))
        assert all(w in of.replace("\u00a0", " ") for w in want[lang]), (lang, of)
        assert " — " not in of and "\u00a0— " in of, (lang, "перед тире — неразрывный пробел: строка не начинается с тире")
        assert not re.search("ИИ-стратеги|AI strategy|AI-First|один платёж|one payment", of), (lang, of)


def test_case_numbers_formatted():
    """FR-SITE320: часы на страницах кейсов — с тысячами, как деньги рядом («14 200 ч» / «14,200 h», а не «14200 ч»), и без «2 дн..»
    там, где цифра сценария со своей точкой встаёт перед точкой шаблона. Проверяем видимый текст всех страниц, «Итог» и шаги схемы
    (модель страницы) и форматы веб-схемы, которыми докручиваются цифры титула."""
    import build_case_pages as BP
    assert BP.thou("14200 ч", "ru") == "14\u00a0200 ч" and BP.thou("3550 h", "en") == "3,550 h"
    assert BP.thou("14\u00a0200 ч", "ru") == "14\u00a0200 ч" and BP.thou("962 ч", "ru") == "962 ч"
    assert BP.sentence("стоимость — 2 дн..") == "стоимость — 2 дн." and BP.sentence("и так далее...") == "и так далее..."
    js = _read("cases/scrolly/diagram.js")
    out = subprocess.run(["node", "-e", js + "\nconst r = DiagramFmt({lang: 'ru', unit: 'day', of: ' из ', SB: {n: 6}}),"
                          " e = DiagramFmt({lang: 'en', unit: 'day', of: ' of ', SB: {n: 6}});"
                          "console.log(JSON.stringify([r[1](14200), e[1](14200), r[1](1365.5), r[2](4970000)]))"],
                         capture_output=True, text=True) if shutil.which("node") else None
    if out is not None:
        assert json.loads(out.stdout) == ["14\u00a0200 ч", "14,200 h", "1\u00a0365,5 ч", "$62\u00a0125"], out.stdout + out.stderr
    # кадр ролика на компьютере — движок рилса с той же записью часов (ENGINE_PATCH), итоги в данных схем — уже с тысячами
    eng = _read("cases/scrolly/reel.html")
    assert 'String(Math.round(h)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, "\\u00a0")) + " ч"; },' in eng
    assert 'String(Math.round(h)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, ",")) + " h"; },' in eng
    bad = []
    for lang in ("ru", "en"):
        for cid in sorted(os.listdir(os.path.join(_ROOT, "cases" if lang == "en" else "cases/ru"))):
            p = os.path.join(_ROOT, "cases" if lang == "en" else "cases/ru", cid, "index.html")
            if not re.match(r"^[a-z]+\d+-\d+$", cid) or not os.path.exists(p):
                continue
            s = open(p, encoding="utf-8").read()
            model = re.search(r'<script id="model" type="application/json">(.*?)</script>', s, re.S)
            vis = html_lib.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script\b[^>]*>.*?</script>", "", s, flags=re.S)))
            if re.search(r"\d{4,} (ч|h)\b", vis) or (model and re.search(r'"\d{4,} (ч|h)"', model.group(1))):
                bad.append((lang, cid, "часы без тысяч"))
            if re.search(r"[^.]\.\.(?!\.)", vis):
                bad.append((lang, cid, "две точки"))
    assert not bad, bad[:10]

def test_phone_cover_starts_under_header():
    """FR-SITE341: на телефоне картинка титула — под шапкой, а не за ней: голова у самого верха кадра, и шапка закрывала лицо."""
    css = _read("tools/cases/scrolly/page.css")
    ph = css[css.index("/* ── телефон и планшет стоя ── */"):]
    img = re.search(r"\n  \.cov img\{(.*?)\}", ph, re.S).group(1)
    assert "top:calc(var(--hdt) - 10px)" in img and "height:max(100% - var(--hdt) + 46px,56.25vw)" in img and "object-position:72% 0" in img, img
    assert "mask-image:linear-gradient(180deg,transparent 0,#000 26px," in img
    assert re.search(r"\.cov\{[^}]*overflow:visible\}", ph), "картинка уходит под заголовок — не обрезаем"
    low = ph[ph.index("(max-width:559px) and (max-height:740px){"):]
    assert ".im .kicker{display:none}" in low[:low.index("(max-height:600px)")], "надпись «Кейс» на невысоком экране ложилась на лицо"


def test_long_case_numbers_fit():
    """FR-SITE342: у числа длиннее KN_MAX знаков кегль — по ширине карточки (--n), у остальных — обычный."""
    import build_case_pages as BP
    css = _read("cases/scrolly/page.css")
    assert "container-type:inline-size" in re.search(r"\n\.kpi\{([^}]*)\}", css).group(1)
    assert len(re.findall(r"\.kn\{[^}]*calc\(100cqi / var\(--n,1\) / \.6\)", css)) == 2, "и на компьютере, и на телефоне"
    seen = 0
    for lang in ("ru", "en"):
        for cid in _index()[lang]:
            for old, n, now in re.findall(r'<s class="ko"[^>]*>(.*?)</s><b class="kn"(?: style="--n:(\d+)")?>(.*?)</b>', _page(lang, cid)):
                w = max(len(html_lib.unescape(old)), len(html_lib.unescape(now)))
                assert (int(n) == w) if n else w <= BP.KN_MAX, (lang, cid, old, now, n)
                seen += bool(n)
    assert seen > 100, seen


def test_case_scenario_fixes():
    """FR-SITE301: ошибки в самих сценариях кейсов (список в tools/cases/kit/nuance-review.md) исправлены слоями сайта (владелец
    11.12: «правь ошибки»): поля сценария — tools/cases/num, перевод — tools/cases/en, схема — tools/cases/flow, нюанс — его файл.
    Проверяем по собранному индексу кейсов (RU и EN) и по схемам."""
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
    assert "ставит диагноз" not in text("md18-08") and "может поправить лечение" in ru("md18-08", "human")
    assert "зарегистрированный инвестсоветник" in ru("s03-08", "company")
    assert "формулировка проблемы" not in text("s05-03") and "позиция автора по заданной проблеме" in ru("s05-03", "to_be")
    assert "выписку просят у него самого" in ru("m07-05", "to_be") and "выписку агент просит у него самого" in step("m07-05", "T2")["t"][0]
    assert "допускающий выдаёт" not in text("lg15-02") and step("lg15-02", "T3")["w"] == ["Начальник участка", "Section head"]
    assert "Мой налог" not in text("lg16-07") and "My Tax" not in text("lg16-07", "en") and "сайт налоговой" in ru("lg16-07", "systems")
    assert "продлени" not in text("md09-06") and "renewal" not in text("md09-06", "en").lower()
    assert "Агент сроков и загрузки документов" in ru("md09-06", "agents")
    assert "аккредитованную метрологическую организацию" in ru("sm05-10", "to_be")
    assert "премиям и штрафам по договору" in ru("sm03-10", "to_be")
    assert "декабре–феврале" in ru("m18-05", "to_be") and not re.search("октябр|ноябре|летом", text("m18-05"), re.I)
    assert "уполномоченн" not in text("lg07-07").lower() and "authorized" not in text("lg07-07", "en").lower()
    # роли и шаги
    assert step("lg08-02", "T4")["t"][0].endswith("а координатор дозванивается до врача.")
    assert step("lg16-03", "T3")["w"][0] == "Начальник смены"
    assert "а тот сразу вызывает дежурного врача" in step("sm05-05", "T2")["t"][0]
    assert (step("m16-02", "T6")["x"], step("sm18-01", "T0")["x"]) == ("ai", "ai")
    assert "Простоять без клиента" not in [s["n"][0] for s in flow("m12-05")["tobe"]]
    # цифры и текст
    assert "28 часов" in ru("s10-08", "as_is") and "3 рабочих дня" not in ru("sm15-01", "as_is")
    assert "в 4,5 раза" in ru("sm16-02", "title") and "4.5x" in case[("en", "sm16-02")]["title"]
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
    """FR-SITE288: пока у кейса нет пошаговых данных (или они устарели) — прежняя страница FR-SITE287. С FR-SITE292 схема есть у всех
    1000 кейсов, поэтому запасную страницу собираем сами — сборка должна уметь её и дальше (новый сценарий в каталоге без схемы)."""
    import build_case_flows as BF
    import build_case_pages as BP
    flows, data = BF.load_flows(), BP.load()
    cid = next((c for c in sorted(_index()["ru"]) if c not in flows), "s01-01")
    for lang in ("ru", "en"):
        c = next(x for x in data[lang]["cases"] if x[0] == cid)
        p = _page(lang, cid) if cid not in flows else BP.case_page(lang, data[lang], c, None)
        assert '<main class="sc">' not in p and "/cases/scrolly/" not in p and "/cases/cases.css" in p, (lang, cid)
        assert "<h1>%s</h1>" % html_lib.escape(c[2]) in p and "ask=%s#cases" % cid in p, (lang, cid)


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
    import build_case_pages as P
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
            if cid in P.STORY:   # новый вид (FR-SITE351): снимок рядом с заголовком, на нём ничего не лежит
                assert p.count('<figure class="hero-i r"><img src="/assets/cases/img/%s.jpg" alt="" width="1600" height="900"' % cid) == 1, where
                continue
            # на титуле: у страницы-скроллителлинга — фоном титула, у прежней — баннером над заголовком
            cov = '<div class="cov" aria-hidden="true"><img src="/assets/cases/img/%s.jpg" alt="" width="1600" height="900"' % cid
            assert p.count(cov) == 1 and p.index(cov) < p.index("<h1"), where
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
    assert "if (lb && lm && !document.querySelector('main.sc'))" in js, "язык списком — на всех страницах кейсов"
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
    найденное — по две карточки в ряд, «нет такого кейса» — по центру; стили окна одни и те же у страниц-скроллителлингов и прочих
    (page.css берёт их из build_case_pages.SO_CSS); окно кейсов главной — тех же размеров и тоже по две в ряд."""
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
    assert BP.SO_CSS in _read("cases/cases.css") and BP.SO_CSS in _read("tools/cases/scrolly/page.css"), "стили окна — одни на все страницы"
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


def test_web_diagram_formats_kpi():
    """FR-SITE288: веб-схема на телефоне докручивает метрику кейса (14% → 11% → 8%), деньги — в рублях (по-английски — в долларах
    по курсу, FR-SITE302), язык — страницы."""
    node = shutil.which("node")
    if not node:
        _skip("нет node")
    probe = r"""
var M = { kpi: ['14%', '8%'], lang: 'ru', unit: 'hour', of: ' из ', SB: { n: 6 } }, F = DiagramFmt(M),
    E = DiagramFmt(Object.assign({}, M, { lang: 'en', kpi: ['3 days', '1 day'] }));
console.log(JSON.stringify([F[0](0), F[0](0.5), F[0](1), F[2](55200), E[0](0.3), E[0](1), E[2](55200)]));
"""
    r = subprocess.run([node, "-e", _read("cases/scrolly/diagram.js") + probe], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    assert json.loads(r.stdout) == ["14%", "11%", "8%", "$690", "3 days", "1 day", "$690"], r.stdout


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
        assert "/assets/cases/sem.js" in t and ".phrases(" in t and ".scores(" in t and ".blend(" in t, where


def test_case_story_sample():
    """FR-SITE351 (владелец 29.12: «сделай чтобы шикарно было пример 1 страницы… без затемнений лишних и все четко работало»; «если мне
    понравится, то остальное переведем, но пока еще не дал добро»): новый вид — только у md18-02, остальные кейсы прежние. Тексты и числа —
    те же данные, что у прежней страницы; место шага на полосе — его время; люди — оранжевые, ИИ — фиолетовый; снимок не затемнён."""
    import build_case_flows as BF
    import build_case_pages as P
    assert P.STORY == ("md18-02",), "остальные кейсы — после телефона и десяти разных (HANDOFF-SITE.md, 0.6)"
    css, js = _read("cases/story/page.css"), _read("cases/story/page.js")
    assert css == P.story_css() and js == _read("tools/cases/story/page.js"), "cases/story — сборка, руками не правится"
    own = _read("tools/cases/story/page.css")
    assert "blur(" not in own and ".hero-i::" not in own and ".row a::before,.row a::after{display:none}" in own, "снимки — без вуали"
    assert ":root:not(.js) .run{height:auto}" in own and "prefers-reduced-motion:reduce" in own, "без скрипта и без движения страница читается"
    for cid in P.STORY:
        f, c = BF.load_flows()[cid], {l: _index()[l][cid] for l in ("ru", "en")}
        for lang in ("ru", "en"):
            li, p, where = (0 if lang == "ru" else 1), _page(lang, cid), (lang, cid)
            t = _text(p)
            assert p.count("<h1") == 1 and "/cases/scrolly/" not in p and 'class="cov"' not in p, where
            assert p.count('href="/cases/story/page.css"') == 1 and p.count('src="/cases/story/page.js"') == 1, where
            for s in f["ops"] + f["tobe"]:
                assert s["n"][li] in t and s["w"][li] in t and s["t"][li] in t, (where, s["n"][li])
            assert c[lang][3] in t and c[lang][15] in t, (where, "вопрос и лид — из индекса")
            # полоса: доли шагов — по времени, в сумме — вся полоса; роботы — ровно у шагов ИИ
            for cls, steps, k in (("wk-a", f["ops"], "a"), ("wk-b", f["tobe"], "b")):
                bar = re.search(r'<ol class="%s">(.*?)</ol>' % cls, p, re.S).group(1)
                w = [float(x) for x in re.findall(r"--w:([\d.]+)", bar)]
                tot = sum(s[k][0] for s in steps)
                assert len(w) == len(steps) and abs(sum(w) - 100) < 0.05, (where, cls, w)
                assert all(abs(x - s[k][0] / tot * 100) < 0.01 for x, s in zip(w, steps)), (where, cls, w)
                assert bar.count("fa-robot") == (sum(s["x"] == "ai" for s in steps) if k == "b" else 0), (where, cls)
            d = _json(p, "data")
            assert len(d["st"]) == len(f["ops"]) + 1 + len(f["tobe"]) == p.count('<h3>'), (where, len(d["st"]))
            assert d["st"][len(f["ops"]) - 1]["v"] == sum(s["a"][0] for s in f["ops"]) and d["st"][-1]["v"] == d["st"][len(f["ops"])]["v"], where
            assert d["h"][0] > d["h"][1] > 0 and P.thou(str(d["h"][1]), lang) in t and str(d["h"][0]) in t, (where, d["h"])
            if lang == "en":
                assert not CYR.search(re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", p, flags=re.S)), where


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


def test_render_scrolly_laptop():
    """FR-SITE288: на ноутбуке кадр рилса — из общего движка через blob, с данными и метрикой кейса."""
    idx = _index()
    for lang, cid, size in (("ru", "m09-01", (1440, 900)), ("en", "m09-03", (1024, 768))):
        ctx, pg = _open(lang, cid, size)
        try:
            pg.wait_for_function("() => { const w = document.getElementById('reel').contentWindow; return w && w.ANIM && w.__MODEL; }",
                                 timeout=15000)
            src, kpi = pg.evaluate("() => { const f = document.getElementById('reel'); return [f.src, f.contentWindow.__MODEL.kpi]; }")
            c = idx[lang][cid]
            assert src.startswith("blob:") and kpi == [c[12], c[13]], (lang, cid, src[:20], kpi)
            pg.wait_for_selector(".pl.on", timeout=6000)
            _clean(pg, (lang, cid, size))
        finally:
            ctx.close()


def test_render_conclusion_two_lines():
    """FR-SITE288: на финале вывод — ровно две строки и не шире экрана: от ноутбука до телефона 320 px, на самой длинной строке пилота."""
    import build_case_flows as BF
    flows = BF.load_flows()
    longest = max(((lang, cid) for cid in PILOT for lang in ("ru", "en")),
                  key=lambda k: max(len(x) for x in flows[k[1]]["end"][0 if k[0] == "ru" else 1].split(". ")))
    for size in ((1440, 900), (1024, 768), (390, 844), (320, 568)):
        for lang, cid in (longest, ("ru", "m09-03")):
            ctx, pg = _open(lang, cid, size)
            try:
                pg.evaluate("() => document.fonts.ready")
                r = pg.evaluate("""() => {
                  const h = document.querySelector('.of-h'), of = document.querySelector('.offer'), cs = getComputedStyle(of);
                  const box = of.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
                  const w = [...h.querySelectorAll('.ln')].map((l) => { const g = document.createRange(); g.selectNodeContents(l);
                    return g.getBoundingClientRect().width; });
                  return { n: w.length, w: Math.max(...w), box, h: h.getBoundingClientRect().height,
                           lh: parseFloat(getComputedStyle(h).lineHeight), link: !!of.querySelector('.link') };
                }""")
                where = (lang, cid, size)
                assert r["n"] == 2 and r["h"] <= 2 * r["lh"] + 2, (where, r)
                assert r["w"] <= r["box"] + 0.5 and not r["link"], (where, r)
                _clean(pg, where)
            finally:
                ctx.close()


def test_render_no_black_voids():
    """FR-SITE288 (владелец 09.12: «черных пустот быть вообще не должно»): титул телефона — по содержимому, статья сразу под ним, хвоста
    нет, лента похожих и финал — следом; итоги по центру карточек; копирайт по центру на линии стрелки; панель схемы в конце уходит;
    лента похожих листается стрелками клавиатуры."""
    for lang, cid, size in (("ru", "m09-03", (512, 1057)), ("en", "m09-02", (390, 844)), ("ru", "m09-08", (320, 568)), ("ru", "m09-01", (1440, 900))):
        ctx, pg = _open(lang, cid, size)
        where = (lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(2600)   # цифры титула докрутились
            H = pg.evaluate("() => document.documentElement.scrollHeight")
            for y in range(0, H + 1, int(size[1] * 0.6)):
                pg.evaluate("(y) => scrollTo(0, y)", y)
                pg.wait_for_timeout(40)
            pg.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)")
            pg.wait_for_timeout(900)
            r = pg.evaluate("""() => {
              const R = (s) => { const q = document.querySelector(s).getBoundingClientRect(); return { t: q.top + scrollY, b: q.bottom + scrollY, h: q.height }; };
              const steps = [...document.querySelectorAll('.step')], first = R('.step'), last = steps[steps.length - 1].getBoundingClientRect().bottom + scrollY;
              const act = R('.intro .actions'), strip = R('.rel .row'), oh = R('.of-h'), off = R('.offer'), card = R('.of-card');
              const kp = [...document.querySelectorAll('.kpi')].map((k) => { const q = k.getBoundingClientRect(), c = [...k.children].filter((x) => x.offsetHeight);
                return Math.abs((Math.min(...c.map((x) => x.getBoundingClientRect().top)) - q.top) - (q.bottom - Math.max(...c.map((x) => x.getBoundingClientRect().bottom)))); });
              const g = document.createRange(); g.selectNodeContents(document.querySelector('.by')); const by = g.getBoundingClientRect(), up = document.querySelector('.up').getBoundingClientRect();
              return { wide: matchMedia('(min-width: 860px), (min-width: 560px) and (min-aspect-ratio: 5/4)').matches, introH: R('.intro').h, vh: innerHeight,
                gaps: [first.t - act.b, strip.t - last, oh.t - strip.b], tail: document.querySelector('.tail').offsetHeight,
                offH: off.h, below: off.b - card.b, kp: Math.max(...kp), byX: (by.left + by.right) / 2 - innerWidth / 2,
                byY: (by.top + by.bottom) / 2 - (up.top + up.bottom) / 2, byHitsUp: by.right > up.left - 4,
                glow: getComputedStyle(document.querySelector('.offer'), '::before').content, panelIn: document.querySelector('.pl').classList.contains('in'),
                cards: [...document.querySelectorAll('.rel .row a')].map((a) => { const q = a.getBoundingClientRect(), t = document.createRange(); t.selectNodeContents(a);
                  const c = t.getBoundingClientRect(); return { d: Math.abs((c.top - q.top) - (q.bottom - c.bottom)), two: c.height > 1.6 * parseFloat(getComputedStyle(a).lineHeight) }; }) };
            }""")
            assert r["tail"] == 0 and max(r["gaps"]) < 160, (where, r)
            assert r["wide"] or r["introH"] <= r["vh"], (where, r)
            assert r["offH"] <= r["vh"] and r["below"] < 110 and r["glow"] in ("none", "normal"), (where, r)
            assert r["kp"] <= 3, (where, "итоги — по центру карточек", r)
            assert abs(r["byX"]) <= 2 and abs(r["byY"]) <= 2 and not r["byHitsUp"], (where, "копирайт — по центру, на линии стрелки", r)
            assert not r["panelIn"], (where, "панель схемы в конце уходит", r)
            # владелец 09.12: «где по 2 строки кейс — посередине» — название в карточке похожих по центру по высоте, в одну строку и в две
            assert r["cards"] and max(c["d"] for c in r["cards"]) <= 2 and any(c["two"] for c in r["cards"]), (where, "название — по середине карточки", r["cards"])
            # лента похожих — стрелками клавиатуры
            pg.focus(".rel .row")
            x0 = pg.evaluate("() => document.querySelector('.rel .row').scrollLeft")
            pg.keyboard.press("ArrowRight")
            pg.wait_for_timeout(700)
            assert pg.evaluate("() => document.querySelector('.rel .row').scrollLeft") > x0 + 100, (where, "стрелка вправо листает ленту")
            _clean(pg, where)
        finally:
            ctx.close()


# связи общего плана (лента строками: обзоры в панели) — ни один прямой отрезок не идёт по рамке этапа
_BORDER_JS = """() => {
  const bad = [];
  document.querySelectorAll('.panel .ph.w svg').forEach((svg) => {
    const rs = [...svg.querySelectorAll('rect.frw')].map((r) => ({ x: +r.getAttribute('x'), y: +r.getAttribute('y'),
      w: +r.getAttribute('width'), h: +r.getAttribute('height') }));
    const seg = (a, b) => rs.forEach((r) => {
      const v = Math.abs(a[0] - b[0]) < 0.5 && Math.abs(a[1] - b[1]) > 12, h = Math.abs(a[1] - b[1]) < 0.5 && Math.abs(a[0] - b[0]) > 12;
      if (v) { const lo = Math.max(Math.min(a[1], b[1]), r.y), hi = Math.min(Math.max(a[1], b[1]), r.y + r.h);
        if (hi - lo > 6 && (Math.abs(a[0] - r.x) < 5 || Math.abs(a[0] - r.x - r.w) < 5)) bad.push(['v', a, b, r]); }
      if (h) { const lo = Math.max(Math.min(a[0], b[0]), r.x), hi = Math.min(Math.max(a[0], b[0]), r.x + r.w);
        if (hi - lo > 6 && (Math.abs(a[1] - r.y) < 5 || Math.abs(a[1] - r.y - r.h) < 5)) bad.push(['h', a, b, r]); }
    });
    svg.querySelectorAll('.e path.bs').forEach((p) => {
      const t = p.getAttribute('d').match(/[MLQC]|-?[0-9.]+/g); let cur = null, k = 0;
      while (k < t.length) {
        const c = t[k++];
        if (c === 'M') { cur = [+t[k], +t[k + 1]]; k += 2; }
        else if (c === 'L') { const n = [+t[k], +t[k + 1]]; k += 2; seg(cur, n); cur = n; }
        else if (c === 'Q') { cur = [+t[k + 2], +t[k + 3]]; k += 4; }
        else if (c === 'C') { cur = [+t[k + 4], +t[k + 5]]; k += 6; }
      }
    });
  });
  return { bad: bad.slice(0, 3), n: document.querySelectorAll('.panel .ph.w svg').length };
}"""


def test_render_cover_image_then_diagram():
    """FR-SITE289, FR-SITE288 (владелец 10.12: «картинки будут на первом тайтле… а схема появляется только когда листать уже
    начинаешь»): на титуле — картинка сценария, схемы нет. Телефон: картинка — верх титула во всю ширину, под ней надпись, заголовок,
    цифры и кнопка (на первом экране до 320 × 568); панель со схемой выезжает с первых пикселей прокрутки и дальше видна всё время.
    Ноутбук: картинка — фоном всего первого экрана, кадр рилса скрыт и проявляется, как только начали листать. Связи общего плана
    в панели — снаружи рамок этапов: ни один отрезок не идёт по рамке (у всех кейсов пилота)."""
    for lang, cid, size in (("ru", "m09-03", (512, 1057)), ("en", "m09-02", (390, 844)), ("ru", "m09-06", (375, 667)), ("en", "m09-08", (320, 568)),
                            ("ru", "m09-01", (1440, 900)), ("en", "m09-05", (1024, 768))):
        ctx, pg = _open(lang, cid, size)
        where = (lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_function("() => { const i = document.querySelector('.cov img'); return i && i.complete && i.naturalWidth; }", timeout=8000)
            pg.wait_for_timeout(1500)
            r = pg.evaluate("""async () => {
              const q = (s) => document.querySelector(s).getBoundingClientRect(), cov = q('.cov'), pl = document.querySelector('.pl');
              const st = document.querySelector('.step'), top0 = st.getBoundingClientRect().top + scrollY, gaps = [];
              const r = { cov: [cov.top, cov.bottom, cov.left, cov.right], img: document.querySelector('.cov img').naturalWidth,
                h1: q('h1').top, actB: q('.intro .actions').bottom, vw: innerWidth, vh: innerHeight, panel: !!document.querySelector('.intro .panel'),
                pin0: pl.classList.contains('in'), plOp0: +getComputedStyle(pl).opacity,
                wide: matchMedia('(min-width: 860px), (min-width: 560px) and (min-aspect-ratio: 5/4)').matches };
              for (let y = 6; y <= top0; y += 6) {
                scrollTo(0, y); await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
                if (!r.wide && !pl.classList.contains('in')) gaps.push(y);
              }
              await new Promise((r) => setTimeout(r, 700));
              r.plOp1 = +getComputedStyle(pl).opacity; r.gaps = gaps.slice(0, 5);
              return r;
            }""")
            assert r["img"] == 1600 and not r["panel"], (where, "на титуле — картинка, схемы нет", r)
            assert r["actB"] <= r["vh"], (where, "кнопка и «Читать кейс» — на первом экране", r)
            assert abs(r["cov"][2]) <= 1 and abs(r["cov"][3] - r["vw"]) <= 1 and r["cov"][0] <= 0, (where, "картинка — во всю ширину от верха", r)
            if r["wide"]:
                assert abs(r["cov"][1] - r["vh"]) <= 1 and r["plOp0"] == 0 and r["plOp1"] == 1, (where, "ноутбук: картинка — весь экран, рилс — с прокруткой", r)
            else:
                assert r["cov"][1] >= 110 and r["cov"][1] - 40 <= r["h1"], (where, "телефон: картинка — верх титула, заголовок под ней", r)
                assert not r["pin0"] and not r["gaps"], (where, "телефон: панели на титуле нет, с первых пикселей прокрутки — есть", r)
            _clean(pg, where)
        finally:
            ctx.close()
    for cid in PILOT:
        ctx, pg = _open("ru", cid, (390, 844))
        try:
            pg.evaluate("() => document.fonts.ready")
            r = pg.evaluate(_BORDER_JS)
            assert r["n"] >= 2 and not r["bad"], (cid, "связь общего плана идёт по рамке этапа", r)
        finally:
            ctx.close()


def test_render_cover_is_own_screen():
    """FR-SITE288 (владелец 09.12: «титул — страница отдельная, хорошо выровненная, потом её листать начинаем красиво»): титул — ровно
    первый экран, статьи на нём нет; на ноутбуке содержимое — посередине между шапкой и низом, на телефоне — под картинкой сценария,
    кнопка и «Читать кейс» — у низа экрана (FR-SITE289); прокрутка
    не останавливается между титулом и статьёй — доезжает вниз к началу статьи (первый блок у верха: на телефоне сразу под панелью
    со схемой, на ноутбуке под шапкой, титул ушёл целиком) или вверх на титул; дальше по статье листается свободно."""
    for lang, cid, size in (("ru", "m09-03", (512, 1057)), ("en", "m09-02", (390, 844)), ("ru", "m09-08", (375, 667)), ("en", "m09-05", (320, 568)),
                            ("ru", "m09-01", (1440, 900)), ("en", "m09-03", (1024, 768))):
        ctx, pg = _open(lang, cid, size)
        where = (lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(1800)
            r = pg.evaluate("""() => { const hb = document.getElementById('hdr').getBoundingClientRect().bottom;
              return { top: document.querySelector('.kicker').getBoundingClientRect().top - hb, bottom: innerHeight - document.querySelector('.more').getBoundingClientRect().bottom,
                intro: document.querySelector('.intro').offsetHeight, step: document.querySelector('.step').getBoundingClientRect().top, vh: innerHeight,
                wide: matchMedia('(min-width: 860px), (min-width: 560px) and (min-aspect-ratio: 5/4)').matches }; }""")
            assert abs(r["intro"] - r["vh"]) <= 1 and r["step"] >= r["vh"] - 1, (where, "титул — ровно первый экран, статья — со второго", r)
            if r["wide"]:
                assert abs(r["top"] - r["bottom"]) <= 8, (where, "содержимое титула — посередине", r)
            else:
                assert 8 <= r["bottom"] <= 30, (where, "телефон: кнопка и «Читать кейс» — у низа экрана, под картинкой", r)
            land = """() => { const st = document.querySelector('.step').getBoundingClientRect().top, pl = document.querySelector('.pl');
              return { y: scrollY, step: st, pl: pl.getBoundingClientRect().bottom, pin: pl.classList.contains('in'), hb: document.getElementById('hdr').getBoundingClientRect().bottom,
                out: +getComputedStyle(document.querySelector('.intro')).getPropertyValue('--out'), wide: matchMedia('(min-width: 860px), (min-width: 560px) and (min-aspect-ratio: 5/4)').matches }; }"""
            pg.mouse.move(size[0] / 2, size[1] / 2)
            pg.mouse.wheel(0, 120)
            pg.wait_for_timeout(1500)
            a = pg.evaluate(land)
            if a["wide"]:
                assert 30 <= a["step"] - a["hb"] <= 70 and a["out"] >= 0.999, (where, "ноутбук: к началу статьи, титул ушёл целиком", a)
            else:
                assert a["pin"] and 10 <= a["step"] - a["pl"] <= 40, (where, "телефон: первый блок — сразу под панелью", a)
            pg.mouse.wheel(0, -150)
            pg.wait_for_timeout(1500)
            assert pg.evaluate("() => scrollY") == 0, (where, "вверх — снова на титул")
            y3 = pg.evaluate("() => { scrollTo(0, document.querySelectorAll('.step')[3].getBoundingClientRect().top + scrollY - 200); return scrollY; }")
            pg.wait_for_timeout(600)
            pg.mouse.wheel(0, 100)
            pg.wait_for_timeout(900)
            assert abs(pg.evaluate("() => scrollY") - y3 - 100) <= 12, (where, "по статье листается свободно", y3)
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
            with pg.expect_navigation(wait_until="load"):
                pg.click("#cx-list .cx-it")
            r = pg.evaluate("() => ({ path: location.pathname, sc: !!document.querySelector('main.sc'), h1: (document.querySelector('h1') || {}).textContent || '' })")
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


def test_render_long_kpi_fits():
    """FR-SITE292: самая длинная метрика кейса («10 business days») не наезжает на соседнюю цифру — ни в строке счётчиков над
    схемой на телефоне (320 и 390 px), ни в итогах кадра рилса на ноутбуке."""
    idx = _index()
    import build_case_flows as BF
    flows = BF.load_flows()
    cid = max((c for c in flows), key=lambda c: (max(len(idx["en"][c][12]), len(idx["en"][c][13])), c))
    for size in ((320, 568), (390, 844), (1440, 900)):
        ctx, pg = _open("en", cid, size)
        where = (cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            if size[0] > 1000:
                pg.wait_for_function("() => { const w = document.getElementById('reel').contentWindow; return w && w.ANIM && w.__MODEL; }",
                                     timeout=15000)
                pg.wait_for_timeout(800)
                r = pg.evaluate("""() => { const d = document.getElementById('reel').contentDocument;
                  return [...d.querySelectorAll('.metric')].slice(0, 1).flatMap((m) => [...m.querySelectorAll('.m-now, .m-to, .m-old')])
                    .map((e) => [e.textContent, e.scrollWidth, e.clientWidth]); }""")
            else:
                y = pg.evaluate("() => document.querySelector('.step[data-a=\"ops:1\"]').getBoundingClientRect().top + scrollY")
                pg.evaluate("(y) => scrollTo(0, y)", y - size[1] / 2)
                pg.wait_for_selector(".pl.in", timeout=4000)
                pg.wait_for_timeout(1200)
                r = pg.evaluate("() => [...document.querySelectorAll('.pl .panel .bar .mv')].map((v) => [v.textContent, v.scrollWidth, v.clientWidth])")
            assert r and all(sw <= cw + 1 for _, sw, cw in r), (where, "цифра шире своей колонки", r)
            _clean(pg, where)
        finally:
            ctx.close()


def test_render_phone_cover_shows_the_face():
    """FR-SITE341: на телефоне лицо на обложке — не под шапкой: верх картинки у её нижнего края, до заголовка видно не меньше трети
    кадра (лицо — в верхней трети), кнопка и «Читать кейс» — на первом экране, заголовок — поверх затемнения."""
    for lang, cid, size in (("ru", "s16-06", (390, 664)), ("ru", "lg16-08", (390, 844)), ("ru", "sm06-05", (360, 640)), ("en", "m05-01", (430, 932)),
                            ("ru", "md17-07", (768, 1024))):
        ctx, pg = _open(lang, cid, size)
        where = (lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(900)
            r = pg.evaluate("""() => { const q = (s) => document.querySelector(s).getBoundingClientRect(), i = q('.cov img');
              return { top: i.top, h: i.height, hdr: q('#hdr').bottom, h1: q('h1').top, act: q('.intro .actions').bottom, vh: innerHeight, vw: innerWidth }; }""")
            assert -11 <= r["top"] - r["hdr"] <= 0, (where, "картинка начинается у нижнего края шапки", r)
            assert r["h"] >= r["vw"] * 9 / 16 - 1 and r["h1"] - r["top"] >= r["h"] * 0.34, (where, "лицо — над заголовком", r)
            assert r["act"] <= r["vh"], (where, "кнопка — на первом экране", r)
            _clean(pg, where)
        finally:
            ctx.close()


def test_render_long_numbers_fit_the_card():
    """FR-SITE342: самое длинное число титула — внутри своей карточки на телефоне и компьютере."""
    idx = _index()
    for lang in ("ru", "en"):
        cid = max(idx[lang], key=lambda c: (max(len(idx[lang][c][12]), len(idx[lang][c][13])), c))
        for size in ((320, 568), (390, 844), (1440, 900)):
            ctx, pg = _open(lang, cid, size)
            try:
                pg.evaluate("() => document.fonts.ready")
                pg.wait_for_timeout(2600)
                r = pg.evaluate("""() => [...document.querySelectorAll('.kpi')].map((e) => { const s = getComputedStyle(e), n = e.querySelector('.kn'), g = document.createRange();
                  g.selectNodeContents(n); return [n.textContent, g.getBoundingClientRect().width, e.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight)]; })""")
                assert len(r) == 4 and all(w <= box + 1 for _, w, box in r), (lang, cid, size, r)
                _clean(pg, (lang, cid, size))
            finally:
                ctx.close()


def test_render_long_word_fits_card():
    """FR-SITE292: название шага с самым длинным словом (``Проконсультировать``, ``contraindications``) на самом узком телефоне
    (320 px) — внутри своей карточки ленты: кегль этой карточки меньше, у остальных — прежний."""
    import build_case_flows as BF
    flows = BF.load_flows()
    best = {}
    for cid, f in flows.items():
        for st in f["ops"] + f["tobe"]:
            for k, lang in enumerate(("ru", "en")):
                w = max(st["n"][k].split(), key=len)
                if len(w) > len(best.get(lang, ("", ""))[1]):
                    best[lang] = (cid, w)
    for lang, (cid, word) in sorted(best.items()):
        ctx, pg = _open(lang, cid, (320, 568))
        where = (lang, cid, word)
        try:
            pg.evaluate("() => document.fonts.ready")
            y = pg.evaluate("() => document.querySelector('.step[data-a=\"ops:1\"]').getBoundingClientRect().top + scrollY")
            pg.evaluate("(y) => scrollTo(0, y)", y - 284)
            pg.wait_for_selector(".pl.in", timeout=4000)
            pg.wait_for_timeout(800)
            r = pg.evaluate("""() => [...document.querySelectorAll('.pl .panel .nm')].filter((n) => n.offsetParent)
              .map((n) => [n.textContent, n.scrollWidth, n.clientWidth, parseFloat(getComputedStyle(n).fontSize)])""")
            assert r and all(sw <= cw + 1 for _, sw, cw, _f in r), (where, "название шире карточки", r)
            assert any(word in t for t, *_x in r), (where, "нет карточки с этим словом", r)
            assert min(fs for *_x, fs in r) >= 10, (where, r)
            _clean(pg, where)
        finally:
            ctx.close()


def test_render_scrolly_phone():
    """FR-SITE288: на телефоне титул — один экран (кнопка видна сразу), схема — веб-панель под шапкой со своим шрифтом карточек,
    кадр рилса не грузится."""
    for lang, cid, size in (("ru", "m09-06", (390, 844)), ("en", "m09-02", (320, 568))):
        ctx, pg = _open(lang, cid, size)
        try:
            # шрифт Font Awesome главной не перехватывает карточки схемы (класс .fa) — подложим его правило
            pg.add_style_tag(content=".fa{font-family:FontAwesome;font-weight:400;font-style:normal}")
            # титул встал на место: шрифты пришли, строки докатили анимацию подъёма (16 px снизу)
            pg.evaluate("() => document.fonts.ready")
            pg.wait_for_timeout(1800)
            bottom = pg.evaluate("() => document.querySelector('.intro .actions').getBoundingClientRect().bottom")
            assert bottom <= size[1], (lang, cid, "кнопка титула ниже экрана", bottom)
            assert pg.evaluate("() => !document.getElementById('reel').hasAttribute('src')"), (lang, cid)
            y = pg.evaluate("() => document.querySelector('.step[data-a=\"ops:1\"]').getBoundingClientRect().top + scrollY")
            pg.evaluate("(y) => scrollTo(0, y)", y - size[1] / 2)
            pg.wait_for_selector(".pl.in", timeout=4000)
            fam = pg.evaluate("() => getComputedStyle(document.querySelector('.pl .panel .nm')).fontFamily")
            assert "JetBrains Mono" in fam, (lang, cid, fam)
            _clean(pg, (lang, cid, size))
        finally:
            ctx.close()


def test_render_case_toggle():
    """FR-SITE299: переключатель «человек / робот». Ноутбук: в кадре схемы два значка вместо слов, переключатель узкий. Телефон: над
    цифрами панели, маленький; на шагах «Было» — человек, на шагах «Стало» — робот."""
    ctx, pg = _open("ru", "m09-06", (1440, 900))
    try:
        pg.wait_for_function("() => { const w = document.getElementById('reel').contentWindow; return w && w.ANIM && w.__MODEL; }",
                             timeout=15000)
        r = pg.evaluate("""() => { const d = document.getElementById('reel').contentDocument, t = d.querySelector('.toggle');
            return { w: t.offsetWidth, h: t.offsetHeight, svg: t.querySelectorAll('.seg svg').length, txt: t.textContent.trim(),
                     tips: [d.getElementById('segA').title, d.getElementById('segB').title] }; }""")
        assert r["svg"] == 2 and not r["txt"] and r["tips"] == ["Было", "Стало"], r
        assert r["w"] <= 140 and r["h"] <= 60, r
        _clean(pg, ("ru", "m09-06", "laptop"))
    finally:
        ctx.close()
    for lang, cid, size in (("ru", "m09-06", (390, 844)), ("en", "m09-02", (320, 568))):
        ctx, pg = _open(lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            for a, st in (("ops:1", False), ("tobe:1", True)):
                y = pg.evaluate("(a) => document.querySelector('.step[data-a=\"' + a + '\"]').getBoundingClientRect().top + scrollY", a)
                pg.evaluate("(y) => scrollTo(0, y)", y - size[1] / 2)
                pg.wait_for_selector(".pl.in", timeout=4000)
                pg.wait_for_timeout(1200)
                r = pg.evaluate("""() => { const t = document.querySelector('.pl .tg'), b = t.getBoundingClientRect(),
                    m = document.querySelector('.pl .bar').getBoundingClientRect();
                    return { st: document.querySelector('.pl').classList.contains('st'), w: b.width, h: b.height,
                             c: (b.left + b.right) / 2, above: b.bottom <= m.top + 0.5, vis: getComputedStyle(t).display }; }""")
                assert r["vis"] == "flex" and r["st"] == st and r["above"], (lang, cid, a, r)
                assert r["w"] <= 90 and r["h"] <= 32 and abs(r["c"] - size[0] / 2) < 2, (lang, cid, a, r)
            _clean(pg, (lang, cid, size))
        finally:
            ctx.close()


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


def test_render_nuance():
    """FR-SITE297: врезка нюанса видна, когда до неё долистали, не шире статьи и экрана — ноутбук, телефон, узкий телефон."""
    for lang, cid, size in (("ru", "m09-01", (1440, 900)), ("en", "m09-05", (390, 844)), ("ru", "m09-03", (320, 568))):
        ctx, pg = _open(lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            y = pg.evaluate("() => document.querySelector('.nu').getBoundingClientRect().top + scrollY")
            pg.evaluate("([y, h]) => scrollTo(0, y - h * 0.55)", [y, size[1]])
            pg.wait_for_selector(".step.on .nu", timeout=4000)
            pg.wait_for_timeout(900)
            r = pg.evaluate("""() => { const n = document.querySelector('.nu'), b = n.getBoundingClientRect(),
                p = n.closest('.step').querySelector('p').getBoundingClientRect();
                return {op: +getComputedStyle(n).opacity, l: b.left, r: b.right, pl: p.left, w: innerWidth,
                        line: getComputedStyle(n).borderLeftWidth, kids: n.children.length}; }""")
            assert r["op"] == 1 and r["line"] == "2px" and r["kids"] == 1, (lang, cid, size, r)
            assert r["l"] >= r["pl"] - 0.5 and r["r"] <= r["w"], (lang, cid, size, r)
            _clean(pg, (lang, cid, size))
        finally:
            ctx.close()


def test_render_case_story():
    """FR-SITE351: образец в Chromium — прокрутка ведёт процесс по шагам туда и обратно, число и шаг совпадают с данными, кнопка — на первом
    экране, поиск и язык в шапке открываются, ничего не вылезает. Все размеры — tools/qa/case-fit.js."""
    import build_case_pages as P
    for lang, size in (("ru", (1440, 900)), ("en", (390, 844)), ("ru", (375, 667))):
        cid, where = P.STORY[0], (lang, size)
        ctx, pg = _open(lang, cid, size)
        try:
            pg.evaluate("() => document.fonts.ready")
            assert pg.evaluate("() => document.querySelector('.hero .btn').getBoundingClientRect().bottom") <= size[1], (where, "кнопка титула")
            d, go = _json(_page(lang, cid), "data"), """([i, n]) => { const r = document.getElementById('run').getBoundingClientRect();
                scrollTo(0, r.top + scrollY + (r.height - innerHeight) * (i + 0.5) / n); }"""
            n = len(d["st"])
            for i in (0, 1, 4, 5, 6, n - 1, 2):   # вперёд и назад
                pg.evaluate(go, [i, n])
                pg.wait_for_function("([i, t]) => document.querySelectorAll('.sx li')[i].classList.contains('on') && document.querySelector('.ct b').textContent === t",
                                     arg=[i, d["st"][i]["n"]], timeout=4000)
                pg.wait_for_timeout(500)
                r = pg.evaluate("""() => { const l = document.querySelector('.sx li.on'), b = l.getBoundingClientRect(), t = l.querySelector('h3').getBoundingClientRect();
                    return [b.bottom, innerHeight, +getComputedStyle(l).opacity, document.querySelectorAll('.sx li.on').length, b.top,
                            document.querySelector('.wk').getBoundingClientRect().bottom, t.right, innerWidth]; }""")
                assert r[0] <= r[1] and r[2] == 1 and r[3] == 1 and r[4] > r[5] and r[6] <= r[7], (where, i, r)
            pg.evaluate("() => { scrollTo(0, 0); }")
            pg.click("#lang-b")
            assert pg.is_visible("#lang-m a") and pg.get_attribute("#lang-m a", "href") == ("/cases/%s/" if lang == "ru" else "/cases/ru/%s/") % cid, where
            pg.keyboard.press("Escape")
            pg.click("#cq-b")
            pg.wait_for_selector("#cso.on, #cso.open, #cso:not([hidden])", timeout=4000)
            pg.keyboard.press("Escape")
            _clean(pg, where)
        finally:
            ctx.close()


def test_render_case_story_phone():
    """FR-SITE351, ред. 29.12 (владелец: «на мобилке сейчас как-то вообще не очень оно такое сверху… карточки какие-то здоровые… [кнопку] можно
    посередине»): снимок — от края до края под шапкой и не выше 40 % экрана, заголовок, лид и кнопка — по центру под ним, на первом экране;
    бруски недели — 64 px, число шага — по центру; похожих кейсов видно больше одного."""
    import build_case_pages as P
    for lang, size in (("ru", (390, 844)), ("en", (390, 664)), ("en", (360, 640))):
        ctx, pg = _open(lang, P.STORY[0], size)
        try:
            pg.evaluate("() => document.fonts.ready")
            r = pg.evaluate("""() => { const q = (s) => document.querySelector(s).getBoundingClientRect(), i = q('.hero-i'), b = q('.hero .btn'), c = q('.row li');
                return {i: [i.left, i.right, i.top, i.height], h: q('#hdr').bottom, b: [b.width, b.height, b.bottom], w: innerWidth, H: innerHeight,
                        mid: ['.hero .btn', '.h1', '.lead', '.ct'].map((s) => { const x = document.createRange(); x.selectNodeContents(document.querySelector(s));
                              const y = s === '.hero .btn' ? b : x.getBoundingClientRect(); return (y.left + y.right) / 2 - innerWidth / 2; }),
                        rad: getComputedStyle(document.querySelector('.hero-i')).borderTopLeftRadius, wk: q('.wk').height, card: c.width}; }""")
            where = (lang, size, r)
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

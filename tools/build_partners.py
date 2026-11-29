# -*- coding: utf-8 -*-
"""FR-SITE137 — сборка страницы партнёров (partners/) из partners/partners.json.

Источник правды о партнёрах — partners/partners.json (массив публичных профилей,
схема — SPEC-SITE.md, раздел «Сайт партнёров»). Тот же файл сможет публиковать
будущий кабинет партнёра. Страница грузит его через fetch, а на случай file:// и
сбоя загрузки держит встроенную копию в partners/index.html — её вписывает этот
сборщик, руками она не правится (тест сверяет копию с файлом).

Что делает:
  * проверяет каждый профиль по схеме (обязательные поля, slug, LinkedIn,
    услуги, отрасли и языки с подписями на обоих языках, даты, отзывы);
  * вписывает в partners/index.html компактную копию JSON
    (<script type="application/json" id="partners-data">);
  * ставит в адреса partners.css и partners.js метку версии ?v=<sha1[:8]>
    содержимого — после правки посетитель не получит старый файл из кеша.

    python3 tools/build_partners.py           # проверить и собрать
    python3 tools/build_partners.py --check   # только сверить (exit 1, если сборка устарела)
    python3 tools/build_partners.py --og      # ещё и превью для соцсетей partners/og.png (нужен Playwright)

Добавить партнёра: дописать профиль в partners/partners.json → запустить сборку →
python3 tests/test_partners.py → коммит.

FR-SITE152 (цены v4, владелец 29.11) — второй источник правды, partners/program.json: уровни консультантов,
цены, выплаты, комиссия, стартовый пакет и примеры владельца. Сборщик проверяет его (поля и арифметику: за 10
процессов = 10 × за процесс, пример €85,00 / €48,00, €159 = интервью + проверка Lead…), вписывает встроенную копию
<script type="application/json" id="program-data"> в главную (index.html) и в partners/index.html и ставит суммы
во все элементы с data-pv="<путь в program.json>" — по-русски в разметке, по-английски в словарях (EN главной,
I18N.en partners.js). Страницы при смене языка переписывают те же элементы теми же правилами (NFR-SITE114).
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "partners")
INDEX = os.path.join(DIR, "index.html")
DATA = os.path.join(DIR, "partners.json")
CSS = os.path.join(DIR, "partners.css")
JS = os.path.join(DIR, "partners.js")
PROGRAM = os.path.join(DIR, "program.json")
MAIN = os.path.join(ROOT, "index.html")

SERVICES = ("review", "bootcamp", "neuronium")
CERTIFIED = "andre-ai-certified"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINKEDIN_RE = re.compile(r"^https://(?:[a-z]{2,3}\.)?linkedin\.com/in/[A-Za-z0-9\-_%.]+/?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
# FR-SITE147: промокод партнёра — необязательное поле; вид — как у кода партнёра в продукте (ценовая политика v3: 4–32 знака, латиница,
# цифры, «_» и «-», первый — буква или цифра). По нему «Пригласить клиента» собирает ссылку andre.technology/?promo=…&partner=…
PROMO_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{3,31}$")
INLINE_RE = re.compile(r'(<script type="application/json" id="partners-data">)(.*?)(</script>)', re.S)
VER_RE = re.compile(r'(partners\.(?:css|js))\?v=[0-9a-f]{8}')


def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_i18n():
    """Словарь I18N из partners.js — он записан как JSON между пометками I18N:BEGIN / I18N:END."""
    js = _read(JS)
    m = re.search(r"/\* I18N:BEGIN.*?\*/\s*var I18N = (\{.*?\});\s*/\* I18N:END \*/", js, re.S)
    if not m:
        raise ValueError("partners.js: не найден блок I18N:BEGIN … I18N:END")
    return json.loads(m.group(1))


def load_partners():
    return json.loads(_read(DATA))


def _both(o):
    return isinstance(o, dict) and all(isinstance(o.get(k), str) and o.get(k).strip() for k in ("ru", "en"))


def _date(s):
    if not isinstance(s, str) or not DATE_RE.match(s):
        return False
    try:
        datetime.date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _int(x):
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def validate(partners, i18n=None):
    """Ошибки схемы — список строк; пустой список — всё верно. Правила — те же, что у страницы
    (partners.js: problem()), плюс то, что страница прощает молча: подписи отраслей и языков,
    одинаковое число навыков на двух языках, даты и оценки отзывов."""
    i18n = i18n or read_i18n()
    errs = []
    if not isinstance(partners, list):
        return ["partners.json: верхний уровень — массив профилей"]
    seen = set()
    for i, p in enumerate(partners):
        tag = "профиль #%d" % i
        if not isinstance(p, dict):
            errs.append(tag + ": не объект")
            continue
        slug = p.get("slug")
        tag = "%s (%s)" % (tag, slug)
        if not isinstance(slug, str) or not SLUG_RE.match(slug):
            errs.append(tag + ": slug — латиница в нижнем регистре, цифры и дефисы")
        elif slug in seen:
            errs.append(tag + ": slug повторяется")
        seen.add(slug)
        if "example" in p and not isinstance(p["example"], bool):
            errs.append(tag + ": example — true/false")
        if "promo_code" in p and (not isinstance(p["promo_code"], str) or not PROMO_RE.match(p["promo_code"])):
            errs.append(tag + ": promo_code — код партнёра: 4–32 знака, латиница, цифры, «_» и «-», первый — буква или цифра")
        for k in ("name", "headline", "about"):
            if not _both(p.get(k)):
                errs.append(tag + ": %s — {ru, en}, оба непустые" % k)
        if not _num(p.get("rating")) or not 0 <= p["rating"] <= 5:
            errs.append(tag + ": rating — число от 0 до 5")
        for k in ("reviews_count", "projects"):
            if not _int(p.get(k)):
                errs.append(tag + ": %s — целое ≥ 0" % k)
        if not _num(p.get("rate_usd")) or p["rate_usd"] < 50:
            errs.append(tag + ": rate_usd — ставка консультанта в $ за час, от 50 (ценовая политика §4)")
        sv = p.get("services")
        if not isinstance(sv, list) or not sv or any(s not in SERVICES for s in sv) or len(set(sv)) != len(sv):
            errs.append(tag + ": services — непустой список из %s без повторов" % (SERVICES,))
        for k, prefix in (("industries", "ind."), ("languages", "lng.")):
            v = p.get(k)
            if not isinstance(v, list) or not v or len(set(v)) != len(v):
                errs.append(tag + ": %s — непустой список без повторов" % k)
                continue
            for code in v:
                if not isinstance(code, str) or prefix + code not in i18n["ru"] or prefix + code not in i18n["en"]:
                    errs.append(tag + ": %s «%s» — нет подписи %s%s в I18N partners.js (ru и en)" % (k, code, prefix, code))
        for code in p.get("languages") or []:
            if isinstance(code, str) and not re.match(r"^[a-z]{2}$", code):
                errs.append(tag + ": язык «%s» — двухбуквенный код ISO 639-1" % code)
        loc = p.get("location")
        if not isinstance(loc, dict) or not _both(loc.get("city")) or not _both(loc.get("country")) \
                or not re.match(r"^[A-Z]{2}$", str(loc.get("country_code", ""))) or not isinstance(loc.get("remote"), bool):
            errs.append(tag + ": location — {city {ru,en}, country {ru,en}, country_code ISO 3166 (две заглавные), remote true/false}")
        if not isinstance(p.get("linkedin"), str) or not LINKEDIN_RE.match(p["linkedin"]):
            errs.append(tag + ": linkedin — https://www.linkedin.com/in/<профиль>")
        sk = p.get("skills")
        if not isinstance(sk, dict) or not all(isinstance(sk.get(k), list) and sk.get(k) and all(isinstance(x, str) and x for x in sk[k]) for k in ("ru", "en")):
            errs.append(tag + ": skills — {ru: [...], en: [...]}")
        elif len(sk["ru"]) != len(sk["en"]):
            errs.append(tag + ": skills — на двух языках одинаковое число навыков")
        certs = p.get("certificates")
        if not isinstance(certs, list):
            errs.append(tag + ": certificates — список")
        else:
            for c in certs:
                if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not _both(c.get("title")) or not _int(c.get("year")):
                    errs.append(tag + ": сертификат — {id, year, title {ru, en}}")
            if not any(isinstance(c, dict) and c.get("id") == CERTIFIED for c in certs):
                errs.append(tag + ": в каталоге только сертифицированные — нужен сертификат id «%s»" % CERTIFIED)
        revs = p.get("reviews")
        if not isinstance(revs, list):
            errs.append(tag + ": reviews — список")
        else:
            for r in revs:
                ok = isinstance(r, dict) and _both(r.get("author")) and _both(r.get("text")) and _date(r.get("date")) \
                    and _num(r.get("rating")) and 1 <= r["rating"] <= 5 and ("company" not in r or _both(r.get("company")))
                if not ok:
                    errs.append(tag + ": отзыв — {author {ru,en}, company {ru,en}?, rating 1…5, date ГГГГ-ММ-ДД, text {ru,en}}")
            if isinstance(p.get("reviews_count"), int) and len(revs) > p["reviews_count"]:
                errs.append(tag + ": reviews_count меньше числа опубликованных отзывов")
        if not _date(p.get("joined")):
            errs.append(tag + ": joined — дата ГГГГ-ММ-ДД")
        # FR-SITE159: уровень консультанта (поле продукта под флагом PRICING_V4) — необязателен; в своих данных — только известный
        if "level" in p and level_id(p["level"], _levels()) is None:
            errs.append(tag + ": level — один из %s" % ", ".join(_levels()))
    return errs


# ── FR-SITE152: цены v4 и партнёрская программа — partners/program.json ─────

SIGN = {"eur": "€", "usd": "$"}
LEVEL_IDS = ("junior", "junior_plus", "middle", "middle_plus", "senior", "lead", "head", "chief")
PV_RE = re.compile(r'(<(span|td|b)\b[^>]*?\bdata-pv=(\\?)"([a-z0-9_.\-]+)\\?"[^>]*>)(.*?)(</\2>)', re.S)
WORKFORCE_JS = os.path.join(ROOT, "partners", "workforce.js")   # FR-SITE166 (ред. 2): цена за любое число рабочих сил — одна функция
WORKFORCE_INLINE_RE = re.compile(r'(<script id="workforce-fn">)(.*?)(</script>)', re.S)
PROGRAM_INLINE_RE = re.compile(r'(<script type="application/json" id="program-data">)(.*?)(</script>)', re.S)


def load_program():
    return json.loads(_read(PROGRAM))


def _levels():
    try:
        return [lv["id"] for lv in load_program()["levels"]]
    except (OSError, ValueError, KeyError, TypeError):
        return list(LEVEL_IDS)


def level_id(value, ids=LEVEL_IDS):
    """Уровень из продукта — как бы ни был записан: «Middle+», «middle_plus», «middle-plus», «MIDDLE PLUS» → middle_plus.
    Незнакомое — None (карточка показывает ставку в час, как без уровня)."""
    if not isinstance(value, str):
        return None
    v = re.sub(r"[\s_-]+", "_", value.strip().lower().replace("+", "_plus")).strip("_")
    return v if v in ids else None


def _money_ok(o):
    return isinstance(o, dict) and len(o) == 1 and next(iter(o)) in SIGN and _int(next(iter(o.values())))


def cents(o):
    return next(iter(o.values()))


def resolve(prog, path):
    """Значение по пути «levels.junior.client», «example.lines.0.client»: в списке — по номеру или по id."""
    cur = prog
    for seg in path.split("."):
        if isinstance(cur, list):
            if seg.isdigit() and int(seg) < len(cur):
                cur = cur[int(seg)]
            else:
                cur = next((x for x in cur if isinstance(x, dict) and x.get("id") == seg), None)
        elif isinstance(cur, dict):
            cur = cur.get(seg)
        else:
            return None
        if cur is None:
            return None
    return cur


def money(o, lang, always=False):
    """NFR-SITE114: «€4,90», «€1 620» (неразрывный пробел), «$2 400» по-русски; «€4.90», «€1,620», «$2,400» по-английски.
    Целые — без центов («€10», «€159»), always — центы всегда, как в таблицах владельца («€49,00»)."""
    cur, c = next(iter(o.items()))
    d, r = divmod(c, 100)
    g = "{:,}".format(d).replace(",", " " if lang == "ru" else ",")
    return SIGN[cur] + g + (("," if lang == "ru" else ".") + "%02d" % r if (r or always) else "")


def big_money(o, lang):
    """Крупная цена карточки главной: знак валюты мельче (span.cur), центы мельче (small), разряды узким промежутком (span.th)."""
    cur, c = next(iter(o.items()))
    d, r = divmod(c, 100)
    g = "{:,}".format(d).replace(",", '<span class="th"></span>' if lang == "ru" else ",")
    return '<span class="cur">%s</span>%s%s' % (SIGN[cur], g, ("<small>%s%02d</small>" % ("," if lang == "ru" else ".", r)) if r else "")


def validate_program(prog):
    """Ошибки program.json — список строк. Кроме полей — арифметика владельца: за 10 процессов = 10 × за процесс; от и до —
    крайние уровни; стартовый пакет = интервью + проверка 10 процессов уровнем пакета; комиссия = процент от оплаты; пример
    с двумя исполнителями и доход Lead — из цен уровней."""
    errs = []
    if not isinstance(prog, dict):
        return ["program.json: верхний уровень — объект"]
    money_paths = ["interview.price", "neuronium.price", "starter.price", "review.from", "review.to", "commission.interview",
                   "example.client", "example.payout", "lead_example.review", "lead_example.interview",
                   "lead_example.neuronium", "lead_example.orders", "lead_example.subscriptions"]
    for path in money_paths:
        if not _money_ok(resolve(prog, path)):
            errs.append("%s — деньги {\"eur\"|\"usd\": центы}" % path)
    lv = prog.get("levels")
    if not isinstance(lv, list) or [x.get("id") for x in lv if isinstance(x, dict)] != list(LEVEL_IDS):
        errs.append("levels — восемь уровней по порядку: %s" % ", ".join(LEVEL_IDS))
        return errs
    for x in lv:
        for k in ("client", "client10", "payout10"):
            if not _money_ok(x.get(k)) or next(iter(x[k])) != "usd":   # ред. 9 (владелец 29.11): одна валюта для клиента — USD
                errs.append("levels.%s.%s — в долларах" % (x["id"], k))
        if not isinstance(x.get("name"), str) or not x["name"]:
            errs.append("levels.%s.name — подпись уровня" % x["id"])
    if errs:
        return errs
    by = {x["id"]: x for x in lv}
    for x in lv:
        if cents(x["client10"]) != 10 * cents(x["client"]):
            errs.append("levels.%s: за 10 ИИ-сотрудников ≠ 10 × за одного" % x["id"])
    pays = [cents(x["payout10"]) for x in lv]
    if pays != sorted(pays) or [cents(x["client"]) for x in lv] != sorted(cents(x["client"]) for x in lv):
        errs.append("levels: цены и выплаты растут от Junior к Chief")
    if cents(prog["review"]["from"]) != min(cents(x["client"]) for x in lv) or cents(prog["review"]["to"]) != max(cents(x["client"]) for x in lv):
        errs.append("review.from / review.to — цена за ИИ-сотрудника у первого и последнего уровня")
    st = prog["starter"]
    if st.get("level") not in by or cents(st["price"]) != cents(prog["interview"]["price"]) + cents(by[st["level"]]["client10"]):
        errs.append("starter.price — интервью + проверка 10 процессов уровнем пакета")
    pct = prog["commission"].get("percent")
    base = prog["interview"]["price"]
    if not isinstance(pct, int) or next(iter(prog["commission"]["interview"])) != next(iter(base)) or cents(prog["commission"]["interview"]) * 100 != cents(base) * pct:
        errs.append("commission.interview — %s %% от оплаты интервью" % pct)
    errs += validate_team(prog.get("team"), pct)
    if errs:
        return errs
    tiers = {t["employees"]: t for t in prog["team"]["tiers"]}
    ex = prog["example"]
    tot_c = tot_p = 0
    for i, line in enumerate(ex.get("lines") or []):
        x = by.get(line.get("level"))
        n = line.get("processes")
        if not x or not _int(n) or cents(line["client"]) != n * cents(x["client"]) or cents(line["payout"]) * 10 != n * cents(x["payout10"]):
            errs.append("example.lines.%d — клиент = процессы × цена уровня, исполнитель = процессы × выплата за 10 ÷ 10" % i)
            continue
        tot_c += cents(line["client"])
        tot_p += cents(line["payout"])
    if (tot_c, tot_p) != (cents(ex["client"]), cents(ex["payout"])):
        errs.append("example.client / example.payout — суммы строк")
    le = prog["lead_example"]
    x = by.get(le.get("level"))
    month_new = le.get("clients_per_day", 0) * le.get("workdays", 0)
    tier = tiers.get(le.get("employees"))      # FR-SITE170: клиенты Lead — на ступени «10 сотрудников», комиссия — с её подписки
    # ред. 9: ИИ-интервью отдельно не продаётся — у Lead комиссии за интервью нет (lead_example.interview — ноль)
    if not x or not tier or cents(le["review"]) != cents(x["payout10"]) or cents(le["interview"]) != 0 \
            or le["neuronium"] != tier["commission"] or le.get("clients") != month_new * le.get("month", 0) \
            or cents(le["orders"]) != month_new * (cents(le["review"]) + cents(le["interview"])) \
            or cents(le["subscriptions"]) != le["clients"] * cents(le["neuronium"]):
        errs.append("lead_example — выплата Lead за 10 ИИ-сотрудников, комиссия с подписки (ступень employees) и суммы к 12-му месяцу")
    return errs


def validate_team(team, pct):
    """FR-SITE166, NFR-SITE123: Нейроний Workforce по рабочим силам (Ред. 29.11 по слову владельца, ред. 4). Ступени по возрастанию, id —
    «e<рабочих сил>»; цена, цена за рабочую силу и комиссия — в долларах; цена за рабочую силу — цена ÷ рабочие силы, до цента; комиссия —
    процент от оплаты подписки; ступень по умолчанию — одна из ступеней."""
    tiers = team.get("tiers") if isinstance(team, dict) else None
    if not isinstance(tiers, list) or not tiers or team.get("applies_to") != "platform":
        return ["team — {applies_to: \"platform\", default_employees, tiers: [...]}"]
    errs, prev = [], 0
    for i, t in enumerate(tiers):
        e = t.get("employees") if isinstance(t, dict) else None
        if not _int(e) or e <= prev or t.get("id") != "e%d" % e:
            errs.append("team.tiers.%d — id e<рабочих сил>, рабочих сил по возрастанию" % i)
            continue
        prev = e
        if not all(_money_ok(t.get(k)) and next(iter(t[k])) == "usd" for k in ("price", "per_unit", "commission")):
            errs.append("team.tiers.%s — price, per_unit, commission в долларах" % t["id"])
            continue
        if cents(t["per_unit"]) != (2 * cents(t["price"]) + e) // (2 * e):
            errs.append("team.tiers.%s.per_unit — цена ÷ рабочие силы, до цента" % t["id"])
        if not isinstance(pct, int) or cents(t["commission"]) * 100 != cents(t["price"]) * pct:
            errs.append("team.tiers.%s.commission — %s %% от оплаты подписки" % (t["id"], pct))
    if team.get("default_employees") not in [t.get("employees") for t in tiers if isinstance(t, dict)]:
        errs.append("team.default_employees — одна из ступеней")
    if not errs:          # ред. 7: допустимые числа — список шагов; цена шага — функция цены (partners/workforce.js и её двойник здесь)
        anchors = [(t["employees"], cents(t["price"])) for t in tiers]
        steps = team.get("steps") or []
        nums = [x.get("employees") for x in steps if isinstance(x, dict)]
        if len(nums) != len(steps) or nums != sorted(set(nums)) or not all(_int(n) for n in nums) or not set(t["employees"] for t in tiers) <= set(nums):
            errs.append("team.steps — числа рабочих сил по возрастанию, все ступени — среди них")
        for x in steps:
            if isinstance(x, dict) and (not _money_ok(x.get("price")) or workforce_price(x.get("employees"), anchors) != cents(x["price"])):
                errs.append("team.steps — цена %r ≠ функции цены (линейно между ступенями, до доллара)" % (x,))
        for x in team.get("examples") or [None]:
            if not isinstance(x, dict) or not _money_ok(x.get("price")) or workforce_price(x.get("employees"), anchors) != cents(x["price"]) \
                    or x.get("employees") not in nums:
                errs.append("team.examples — точка владельца %r не сходится с шагами и функцией цены" % (x,))
        js = workforce_js_check(anchors, team.get("examples") or [])
        if js:
            errs.append("partners/workforce.js: " + js)
    up = team.get("topup")      # ред. 5: не хватит — докупка рабочей силы на текущий месяц; 10 % партнёру — и с неё
    if not isinstance(up, dict) or not all(_money_ok(up.get(k)) and next(iter(up[k])) == "usd" for k in ("price", "commission")) \
            or not isinstance(pct, int) or cents(up["commission"]) * 100 != cents(up["price"]) * pct:
        errs.append("team.topup — цена докупки рабочей силы и %s %% партнёру, в долларах" % pct)
    return errs


def workforce_price(n, anchors):
    """Двойник partners/workforce.js (price): цена n рабочих сил — линейно между соседними опорными ступенями, до доллара (половина — вверх)."""
    if not anchors or not _int(n):
        return None
    if n <= anchors[0][0]:
        return anchors[0][1]
    for (e0, c0), (e1, c1) in zip(anchors, anchors[1:]):
        if n == e1:
            return c1
        if n < e1:
            num, den = c0 * (e1 - e0) + (c1 - c0) * (n - e0), e1 - e0
            return (2 * num + 100 * den) // (200 * den) * 100
    return anchors[-1][1]


def workforce_js_check(anchors, examples):
    """Сама функция страницы — partners/workforce.js — через node: точки владельца и совпадение с двойником на всех n до последней ступени.
    Нет node — проверяет тест (tests/test_partners.py)."""
    import shutil
    import subprocess
    if not shutil.which("node"):
        return ""
    want = {n: workforce_price(n, anchors) for n in range(1, anchors[-1][0] + 1)}
    code = ("var W = require(%s), a = %s, out = {}; for (var n = 1; n <= %d; n++) out[n] = W.price(n, a); process.stdout.write(JSON.stringify(out));"
            % (json.dumps(WORKFORCE_JS), json.dumps(anchors), anchors[-1][0]))
    try:
        got = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=30).stdout)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        return "не запускается: %s" % e
    bad = [n for n in want if got.get(str(n)) != want[n]]
    bad += [x["employees"] for x in examples if isinstance(x, dict) and got.get(str(x.get("employees"))) != (x.get("price") or {}).get("usd")]
    return ("расходится с двойником и точками владельца: %s" % bad[:5]) if bad else ""


def fill_prices(text, prog, lang):
    """Суммы во всех data-pv: у b.num — крупная цена, у остальных — строка (data-c — центы всегда)."""
    def sub(m):
        o = resolve(prog, m.group(4))
        if not _money_ok(o):
            raise ValueError("data-pv=\"%s\": нет такой суммы в program.json" % m.group(4))
        if re.search(r'class=\\?"[^"\\]*\bnum\b', m.group(1)):
            if m.group(3):
                raise ValueError("data-pv=\"%s\": крупная цена (.num) — только в разметке, не в строках словаря" % m.group(4))
            body = big_money(o, lang)
        else:
            body = money(o, lang, always=" data-c" in m.group(1))
        return m.group(1) + body + m.group(6)
    return PV_RE.sub(sub, text)


def _split(text, start, end):
    """(до, участок, после): участок — от строки start до строки end включительно (словарь другого языка)."""
    i = text.index(start)
    j = text.index(end, i) + len(end)
    return text[:i], text[i:j], text[j:]


def render_main(html, prog):
    """Главная: копия program.json для скрипта, суммы — по-русски в разметке, по-английски в словаре EN."""
    if not PROGRAM_INLINE_RE.search(html):
        raise ValueError("index.html: нет <script type=\"application/json\" id=\"program-data\">")
    html = PROGRAM_INLINE_RE.sub(lambda m: m.group(1) + inline_json(prog) + m.group(3), html, count=1)
    if not WORKFORCE_INLINE_RE.search(html):
        raise ValueError("index.html: нет <script id=\"workforce-fn\">")
    html = WORKFORCE_INLINE_RE.sub(lambda m: m.group(1) + "\n" + _read(WORKFORCE_JS).strip() + "\n" + m.group(3), html, count=1)
    a, en, b = _split(html, "  var EN = {", "\n  };")
    return fill_prices(a, prog, "ru") + fill_prices(en, prog, "en") + fill_prices(b, prog, "ru")


def render_js(js, prog):
    """partners.js: суммы в строках I18N — по-английски в «en», по-русски в «ru»."""
    a, en, b = _split(js, '    "en": {', '\n    },')
    return a + fill_prices(en, prog, "en") + fill_prices(b, prog, "ru")


def inline_json(partners):
    """Компактная копия для страницы; «</» экранирован, чтобы текст профиля не закрыл тег <script>."""
    return json.dumps(partners, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def version(path):
    with open(path, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def render_index(html, partners, prog=None, js=None):
    """partners/index.html: копии partners.json и program.json, суммы руководства по-русски (FR-SITE152), метки версий CSS и JS.
    js — текст partners.js после сборки (метка версии считается от него), по умолчанию — файл как есть."""
    if not INLINE_RE.search(html):
        raise ValueError("partners/index.html: нет <script type=\"application/json\" id=\"partners-data\">")
    html = INLINE_RE.sub(lambda m: m.group(1) + inline_json(partners) + m.group(3), html, count=1)
    prog = prog if prog is not None else load_program()
    if not PROGRAM_INLINE_RE.search(html):
        raise ValueError("partners/index.html: нет <script type=\"application/json\" id=\"program-data\">")
    html = PROGRAM_INLINE_RE.sub(lambda m: m.group(1) + inline_json(prog) + m.group(3), html, count=1)
    html = fill_prices(html, prog, "ru")
    js_ver = hashlib.sha1(js.encode("utf-8")).hexdigest()[:8] if js is not None else version(JS)
    vers = {"partners.css": version(CSS), "partners.js": js_ver}
    return VER_RE.sub(lambda m: "%s?v=%s" % (m.group(1), vers[m.group(1)]), html)


def build(check=False):
    partners = load_partners()
    errs = validate(partners)
    if errs:
        raise SystemExit("partners.json не прошёл проверку схемы:\n  " + "\n  ".join(errs))
    prog = load_program()
    errs = validate_program(prog)
    if errs:
        raise SystemExit("program.json не прошёл проверку:\n  " + "\n  ".join(errs))
    js_cur = _read(JS)
    js_new = render_js(js_cur, prog)
    outs = [(JS, js_cur, js_new)]
    cur = _read(INDEX)
    outs.append((INDEX, cur, render_index(cur, partners, prog, js_new)))
    main_cur = _read(MAIN)
    outs.append((MAIN, main_cur, render_main(main_cur, prog)))
    stale = [os.path.relpath(p, ROOT) for p, a, b in outs if a != b]
    if check:
        if stale:
            raise SystemExit("устарело: %s — запустите python3 tools/build_partners.py" % ", ".join(stale))
        return False
    for path, a, b in outs:
        if a != b:
            with open(path, "w", encoding="utf-8") as f:
                f.write(b)
    return bool(stale)


# ── превью для соцсетей ────────────────────────────────────────────────────

OG_HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
  html, body { margin: 0; width: 1200px; height: 630px; overflow: hidden; background: #050505; }
  body { position: relative; font-family: 'JetBrains Mono', monospace; color: #E5E7EB;
    background: radial-gradient(60% 70% at 0% 0%, rgba(136,84,243,0.30), transparent 70%), radial-gradient(55% 65% at 100% 100%, rgba(249,115,22,0.22), transparent 70%), #050505; }
  .frame { position: absolute; inset: 0; border: 2px solid rgba(255,255,255,0.08); }
  .top { position: absolute; left: 78px; top: 78px; display: flex; align-items: center; gap: 30px; font-size: 34px; }
  .top img { width: 104px; height: 104px; object-fit: contain; margin: -20px 0; }
  .top b { color: #fff; font-weight: 700; } .top span { color: #94a3b8; }
  h1 { position: absolute; left: 76px; top: 232px; margin: 0; font-size: 74px; line-height: 1.16; font-weight: 800; letter-spacing: -0.02em; }
  h1 .p { color: #8854F3; } h1 .o { color: #F97316; }
  .sub { position: absolute; left: 78px; top: 448px; font-size: 27px; color: #cbd5e1; letter-spacing: 0.01em; }
  .pill { position: absolute; left: 70px; top: 538px; padding: 12px 24px; border: 2px solid #fff; border-radius: 999px; font-size: 24px; font-weight: 700; color: #fff; background: rgba(20,18,26,0.9); }
  .earn { position: absolute; right: 78px; top: 546px; font-size: 25px; font-weight: 700; color: #ff8a33; }
</style></head><body><div class="frame"></div>
  <div class="top"><img src="%LOGO%" alt=""><span><b>Andre AI</b> Partners</span></div>
  <h1><span class="p">Certified AI</span><br><span class="o">Consultants</span></h1>
  <p class="sub">model reviews · team bootcamps · Neuronium launches</p>
  <div class="pill">partners.andre.technology</div>
  <div class="earn">partner program · Junior → Chief</div>
</body></html>"""


def build_og(out=None):
    """partners/og.png 1200×630 — в стиле превью главной (assets/og/andre-ai-technologies.png).
    Логотип — локальная копия из корня репозитория, шрифт — JetBrains Mono из системы."""
    import base64
    from playwright.sync_api import sync_playwright
    out = out or os.path.join(DIR, "og.png")
    with open(os.path.join(ROOT, "866f2500-dd81-4d09-8c0f-2b55c25a3464-removalai-preview.png"), "rb") as f:
        logo = "data:image/png;base64," + base64.b64encode(f.read()).decode()
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or "/opt/pw-browsers/chromium", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1200, "height": 630})
        pg.set_content(OG_HTML.replace("%LOGO%", logo), wait_until="load")
        pg.wait_for_timeout(300)
        pg.screenshot(path=out)
        b.close()
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="только сверить, собрана ли страница из текущих файлов")
    ap.add_argument("--og", action="store_true", help="пересобрать partners/og.png (нужен Playwright и Chromium)")
    a = ap.parse_args()
    changed = build(check=a.check)
    if a.check:
        print("PARTNERS BUILD OK — страницы собраны из текущих partners.json, program.json, partners.css, partners.js")
        return
    print("partners/index.html, partners/partners.js, index.html " + ("обновлены" if changed else "уже актуальны"))
    if a.og:
        print("превью:", build_og())


if __name__ == "__main__":
    sys.exit(main())

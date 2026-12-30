#!/usr/bin/env python3
"""Лендинг ИИ-стратегии (/ai-strategy/) и «Обо мне» (/about/) — FR-SITE162, FR-SITE163.

Обе страницы с 30.11 собирает tools/build_pages.py из главной (index.html): та же шапка, голова «лицо → кружок», плашка
«Andre AI | ИИ-консультант» со звуком слева, конверт «Написать» справа внизу, лента прогресса, кейсы и цены. Здесь проверяется,
что страницы на диске совпадают со сборкой, что в них нет убранного владельцем и есть то, что он просил.

Запуск: python3 tests/test_pages.py (зависимостей нет; проверка в Chromium — если есть Playwright).
"""
import os
import re
import shutil
import subprocess
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [_ROOT, os.path.join(_ROOT, "tests")]
import test_site as S  # noqa: E402

PAGES = {"ai-strategy/index.html": "en", "ai-strategy/ru/index.html": "ru", "about/index.html": "en", "about/ru/index.html": "ru"}


def _read(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


def _body(rel):
    s = _read(rel)
    return s[s.index("<body>"):s.index("<script>\n(function () {")]


def _ids(rel):
    return re.findall(r'<section class="slide[^"]*" id="([a-z-]+)"', _read(rel))


def test_pages_match_the_build():
    r = subprocess.run([sys.executable, os.path.join(_ROOT, "tools", "build_pages.py"), "--check"], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr


def test_same_shell_as_the_home_page():
    """Шапка в рамке, плашка со звуком слева, конверт, лента — как на главной; язык — по адресу."""
    for rel, lang in PAGES.items():
        s = _read(rel)
        assert '<nav class="nav"' in s and 'class="btn cta"' in s, rel
        sp = s[s.index('<div class="speaker">'):]
        sp = sp[:sp.index("</div>")]
        assert sp.index('class="snd"') < sp.index("<b>Andre AI</b>"), rel
        assert ("AI Consultant" if lang == "en" else "ИИ-консультант") in sp, rel
        assert '<div class="mw" id="mw">' in s and '<div class="progress" id="progress"' in s, rel
        assert "window.AIT_PAGE_LANG = \"%s\";" % lang in s and '<html lang="%s">' % lang in s, rel
        assert "tgWebAppData" in s, rel + ": Telegram Mini App (FR-SITE87)"
        assert '"paths": {"en": "/' in s, rel


def test_english_pages_are_in_english():
    """Английские версии — английский текст прямо в разметке (не подмена скриптом после загрузки)."""
    for rel, lang in PAGES.items():
        if lang != "en":
            continue
        body = re.sub(r"<[^>]+>", " ", _body(rel))
        body = re.sub(r"₽3B|EN\s*\|\s*RU", " ", body)
        cyr = re.findall(r"[А-Яа-яЁё][А-Яа-яЁё\- ]{2,}", body)
        assert not cyr, (rel, cyr[:5])


def test_landing_is_an_ad_for_the_product():
    """Владелец: «реклама продукта Andre AI — как это работает»; «Рынок сегодня» и «Обучение» убрать, «обо мне не делаем»;
    шаг 6 — ИИ-автоматизация (владелец 01.12: «не внедрение, а автоматизация»); дальше кейсы, цены — те же, что на главной, и «начать»;
    последнего блока «Путь» нет."""
    for rel in ("ai-strategy/index.html", "ai-strategy/ru/index.html"):
        s = _read(rel)
        # владелец 02.12 (вечер): «убери всё, что касается консультантов» — шага 06 «ИИ-автоматизация — или с консультантом» нет
        assert _ids(rel) == ["hero", "maturity", "voice", "procmap", "strategy", "agents", "cases", "pricing", "start"], _ids(rel)
        low = re.sub(r"<[^>]+>", " ", _body(rel)).lower()
        # «AI Playbook» с 01.12 — имя пакета в ценах (владелец: «по-английски будет AI Playbook»), поэтому из запретов убран
        for gone in ("рынок сегодня", "the market today", "learning", "обучение команды", "about me", "обо мне"):
            assert not re.search(r"\b%s\b" % re.escape(gone), low), (rel, gone)
        assert re.findall(r'<span class="stepn">(\d\d)</span>', s) == ["01", "02", "03", "04", "05"]
        assert "/assets/strategy_" in s, "свой ролик"
    home = _read("index.html")
    sys.path.insert(0, _ROOT)
    from tools.build_pages import no_home_cta
    for sid in ("cases", "pricing"):
        a = re.search(r'<section class="slide[^"]*" id="%s".*?\n  </section>' % sid, home, re.S).group(0)
        b = re.search(r'<section class="slide[^"]*" id="%s".*?\n  </section>' % sid, _read("ai-strategy/ru/index.html"), re.S).group(0)
        # FR-SITE205: кнопка «Начать ИИ-трансформацию» у каждого экрана — только у главной; на лендинге блок тот же, но без неё. У цен
        # кнопка своя (#pb-go, FR-SITE346) — она есть и здесь; место под рамкой зовётся .cta-u: по .cta-v движок узнаёт главную
        assert no_home_cta(a, keep=sid == "pricing") == b, sid + ": на лендинге — тот же блок, что на главной (без кнопки главной)"
        b = re.sub(r"<!--.*?-->", " ", b, flags=re.S)
        assert 'cta-v' not in b and ('cta-s' in b) == (sid == "pricing"), sid
        assert b.count('id="pb-go"') == (sid == "pricing") and b.count('cta-u') == (sid == "pricing"), sid
    assert no_home_cta(re.search(r'<section class="slide[^"]*" id="cases".*?\n  </section>', home, re.S).group(0)).count('class="actions') == 0


def test_about_is_a_one_page_cv():
    """Владелец: «как CV, одностраничное, полистать красиво; только профессиональное — по странице на роль; турниры и прочее —
    это для соцсетей»."""
    for rel in ("about/index.html", "about/ru/index.html"):
        s = _read(rel)
        assert _ids(rel) == ["hero", "cv-now", "cv-consult", "cv-studio", "cv-sber", "cv-edu", "cv-end"], _ids(rel)
        low = re.sub(r"<[^>]+>", " ", _body(rel)).lower()
        for gone in ("шахмат", "chess", "турнир", "tournament", "единоборств", "martial", "пауэрлифтинг", "powerlifting", "тигр", "tiger",
                     "dating", "дейтинг", "уссурийск", "ussuriysk", "дедушк", "grandfather"):
            assert not re.search(r"\b%s" % re.escape(gone), low), (rel, gone)
        assert s.count('<ul class="cvl">') == 5 and s.count('<p class="cvm-n"') == 5
        assert 'class="cv-soc' in s and "linkedin.com/in/andre-kuzminykh" in s, "соцсети — здесь, без кружков"
        assert ".cv-soc a { color: var(--tx3); font-size: 18px;" in s


def test_face_is_not_cropped_on_wide_screens():
    """«Вижу человека только по подбородку»: лицо не шире своей высоты (FR-SITE164) — на всех страницах, собранных из главной."""
    for rel in PAGES:
        s = _read(rel)
        # владелец 02.12 (ночь): «ровно по середине, и голову выровняй» — лицо на половине экрана; ролик квадратный — на широком экране
        # кадр подрезается снизу, голова целиком
        assert "#hero-probe { width: 50cqw; height: 100cqh; }" in s, rel
        assert "html.head-big .head video { left: 0; width: 100%; object-position: 50% 18%; }" in s, rel


def test_render_phone_cards_do_not_touch_the_link_above():
    """FR-SITE368 в Chromium, та же просьба владельца 30.12 («слишком прилепает друг к другу все») на страницах, собранных из главной: на 390 × 664
    имя в «Обо мне» заходило под плашку с голосом, «Резюме» — за низ экрана, ссылка «Начать» касалась карточки под ней. tools/qa/pages-air.js:
    просветы от 10 px, последняя карточка — выше низа экрана."""
    e = S._env()
    node = shutil.which("node")
    env = dict(os.environ, PORT=e["base"].rsplit(":", 1)[1].strip("/"))
    if node and "NODE_PATH" not in env:
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    if not node or subprocess.run([node, "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        S._skip("нет Node или Playwright для него")
    out = subprocess.run([node, os.path.join(_ROOT, "tools", "qa", "pages-air.js"), "390x664", "360x560"], env=env, capture_output=True, text=True).stdout
    assert "экранов 56, тесно 0" in out, out[-1500:]


if __name__ == "__main__":
    n = skipped = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
            except S.Skip as e:
                skipped += 1
                print("skip", name + ":", e)
                continue
            print("ok  ", name)
            n += 1
    print("\nВсе тесты страниц пройдены:", n, "(пропущено: %d)" % skipped if skipped else "")

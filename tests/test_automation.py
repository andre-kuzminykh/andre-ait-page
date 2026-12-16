# -*- coding: utf-8 -*-
"""Тесты страниц курса /automation/ (FR-SITE6, SPEC-SITE.md). Без зависимостей —
запускается и как `python3 tests/test_automation.py`, и через pytest.

Область: 4 страницы визарда (welcome, roles, skills, main). Лекции
/automation/1 и /automation/2 — отдельные слайд-страницы, их НЕ проверяем.
"""
import os
import re

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PAGES = (
    "automation/index.html",
    "automation/roles/index.html",
    "automation/skills/index.html",
    "automation/main/index.html",
)


def _pages():
    for rel in _PAGES:
        with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
            yield rel, f.read()


# ── FR-SITE6: меню убрано полностью ───────────────────────────────────────

def test_no_nav_menu():
    for rel, html in _pages():
        for bad in ("navpill", "mobileMenu", "burger", "AI Strategy"):
            assert bad not in html, "%s: следа меню быть не должно (%s)" % (rel, bad)


# ── FR-SITE6: шрифт как на главной ────────────────────────────────────────

_MONTSERRAT_PAGES = ("automation/main/index.html",)   # FR-SITE80


def test_jetbrains_mono_font():
    for rel, html in _pages():
        if rel in _MONTSERRAT_PAGES:
            continue
        assert "Montserrat" not in html, rel + ": Montserrat должен быть заменён"
        assert "family=JetBrains+Mono" in html, rel + ": нужен Google Fonts JetBrains Mono"
        assert re.search(r"font-family:'JetBrains Mono'", html), \
            rel + ": body должен использовать JetBrains Mono"


def test_montserrat_on_automation_ru_and_main():
    """FR-SITE80: /automation_ru/ и /automation/main/ — Montserrat вместо
    JetBrains Mono, фолбэк — sans-serif, не моноширинный."""
    for rel in ("automation_ru/index.html", "automation/main/index.html"):
        with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
            html = f.read()
        assert "family=Montserrat:" in html, rel + ": нужен Google Fonts Montserrat"
        assert "JetBrains" not in html, rel + ": JetBrains Mono здесь больше не нужен"
        assert re.search(r"font-family:'Montserrat',[^;]*sans-serif;", html), \
            rel + ": body должен использовать Montserrat"
        assert "monospace" not in html.split("<body")[0].split("font-family:'Montserrat'")[1][:120]


def test_automation_ru_hero_four_lines():
    """FR-SITE81: заголовок /automation_ru/ — четыре неразрывные строки,
    «с» в начале последней, кегль по ширине колонки (cqi)."""
    with open(os.path.join(_ROOT, "automation_ru/index.html"), encoding="utf-8") as f:
        html = f.read()
    h1 = re.search(r'<h1 class="hero" id="hero-h">(.*?)</h1>', html, re.S).group(1)
    lines = re.findall(r'<span class="line">(.*?)</span>(?=<span class="line">|$)', h1)
    assert len(lines) == 4, lines
    assert lines[3].startswith('с <span class="flame">'), lines[3]
    # страница собирается tools/build_course_entry.py: nowrap — русским ключом
    assert re.search(r"\.hero span\.line\{[^}]*white-space:nowrap", html)
    assert "container-type:inline-size" in html and "100cqi / 17.6" in html


def test_automation_en_hero_fits_phone_width():
    """FR-SITE281 (владелец 07.12: «финально проверь что на всех любых размерах все ок отображается»): неразрывная строка
    «business process automation» (≈ 15,66em в JetBrains Mono 800) была шире колонки телефона — /automation/ уезжала вбок
    (390 px — на 21 px, 360 — на 51, 320 — на 91). Кегль — прежний, но не больше ширины колонки / 15,9; с 768 px — как был."""
    with open(os.path.join(_ROOT, "automation/index.html"), encoding="utf-8") as f:
        html = f.read()
    assert '<div class="hero-fit"><h1 class="hero" id="hero-h">' in html
    assert ".hero-fit{container-type:inline-size}" in html
    assert ".hero{font-size:min(clamp(1.55rem,5vw,3.3rem),calc((100vw - 46px) / 15.9))}" in html
    assert "@supports (font-size:1cqi){ .hero{font-size:min(clamp(1.55rem,5vw,3.3rem),calc(100cqi / 15.9))} }" in html
    assert ".hero .plum,.hero .flame{white-space:nowrap}" in html, "строка по-прежнему неразрывная"
    # модель: колонка = окно − 45 px; строка 15,66em влезает на любом телефоне, а с 768 px кегль — прежний (5vw / 3,3rem)
    for w in (320, 360, 375, 390, 414, 430):
        fs = min(max(1.55 * 16, 0.05 * w), 3.3 * 16, (w - 45) / 15.9)
        assert 15.66 * fs <= w - 45, w
    for w in (768, 1024, 1440):
        assert (w - 45) / 15.9 >= min(max(1.55 * 16, 0.05 * w), 3.3 * 16), w


# ── FR-SITE6: без теней за иконками-плитками героя ────────────────────────

def test_no_tile_shadows():
    for rel, html in _pages():
        tile = re.search(r"\.tile\{[^}]*\}", html)
        if tile:  # у main/index.html плиток нет
            assert "box-shadow" not in tile.group(0), rel + ": у .tile не должно быть box-shadow"
        for m in re.finditer(r'class="tile[^"]*" style="([^"]*)"', html):
            assert "box-shadow" not in m.group(1), rel + ": инлайн-тень плитки должна быть убрана"


# ── FR-SITE6: шапка на всю ширину, CTA как на главной ─────────────────────

def test_header_full_width_and_cta():
    """Шапка курса повторяет геометрию главной andre.technology.

    Ряд шапки называется по-разному (.row на страницах-визарда, .header-row на
    входной странице — она собрана по разметке главной), но правило одно: ряд
    на всю ширину, десктопный паддинг 2rem, правая кнопка тех же метрик и лого
    того же размера.
    """
    for rel, html in _pages():
        row = re.search(r"\.(?:header-)?row\{[^}]*\}", html)
        assert row and "max-width" not in row.group(0), \
            rel + ": ряд шапки должен быть на всю ширину (без max-width)"
        assert re.search(r"@media\(min-width:1024px\)\{(?:\.row|header)\{padding:2rem\}\}", html), \
            rel + ": десктопный паддинг шапки 2rem (как на главной)"
        assert re.search(r"height:3\.1rem;(?:box-sizing:border-box;)?padding:0 1\.8rem;"
                         r"font-size:16px;letter-spacing:\.13em", html), \
            rel + ": десктопная кнопка «Буткемп» — крупный кегль (заказчик дважды просил больше)"
        assert "clamp(2.85rem,12vw,3.7rem)" in html and "3.6rem" in html, \
            rel + ": лого шапки того же размера, что на главной"


# ── FR-SITE11: единый рабочий адрес лого на всех страницах ────────────────

# FR-SITE11, ред. 13.12: свой файл (.nojekyll в корне, имя без «_»), не сторонний хостинг — его закрывают сети и он падает
LOGO_URL = "/assets/ait-logo.png"


def test_logo_url():
    assert os.path.isfile(os.path.join(_ROOT, LOGO_URL.lstrip("/"))), LOGO_URL + ": файла лого нет"
    for rel, html in _pages():
        assert 'src="%s"' % LOGO_URL in html, rel + ": лого должно грузиться с " + LOGO_URL
        assert "/assets/_ait_logo.png" not in html, \
            rel + ": путь с ведущим «_» Jekyll не публикует (см. FR-SITE11)"


def test_no_underscore_asset_paths():
    """Jekyll (GitHub Pages) не публикует файлы/папки, чьи имена начинаются
    с «_» — если только в корне не лежит .nojekyll, который отключает Jekyll
    целиком и заставляет Pages отдавать репозиторий как есть. Ролики говорящих
    голов заказчик кладёт с именами вида «_auto_0-кв-1.mp4», поэтому контракт
    такой: либо в путях нет «_», либо .nojekyll обязан существовать."""
    import os
    if os.path.isfile(os.path.join(_ROOT, ".nojekyll")):
        return
    for rel, html in _pages():
        for m in re.finditer(r'(?:src|href)="(/[^"]*)"', html):
            parts = [p for p in m.group(1).split("/") if p]
            assert not any(p.startswith("_") for p in parts), \
                rel + ": ресурс с «_» в пути не будет опубликован: " + m.group(1)


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for fn in fns:
        fn()
        print("PASS", fn.__name__)
    print("\nВсе тесты /automation пройдены:", len(fns))

#!/usr/bin/env python3
"""Лендинг ИИ-стратегии (/ai-strategy/) и «Обо мне» (/about/) — из главной, одним движком (владелец 30.11).

«Where should you start with AI — тоже прибери, чтобы начиналось так же, как везде: шрифт, стили одни и те же… там написано AI Playbook,
а должно быть как на главном — Andre AI и ИИ-ассистент… когда листаю, Andre AI должен свернуться в кружочек». «Обо мне — как CV,
одностраничное, полистать красиво; только главное, по странице на каждую роль».

Поэтому обе страницы — это index.html с другими слайдами: та же шапка (меню в рамке, EN | RU, кнопка), та же голова «лицо → кружок»,
плашка «Andre AI | ИИ-консультант» со звуком слева, конверт «Написать» справа внизу, лента прогресса, цены и кейсы. Сборка берёт
index.html и подменяет участки между метками:
  <!-- page:meta:start/end -->   заголовок, описание, канонический адрес и языковые версии;
  <!-- page:nav:start/end -->    пункты меню шапки;  <!-- page:menu:start/end --> — пункты меню телефона;
  <!-- page:deck:start/end -->   слайды;  /* page:css:start/end */ — стили своих рисунков;  /* page:config:start/end */ — PAGE.
Английская версия получает английский текст прямо в разметке (словарь главной + свой), язык страницы фиксирован адресом:
EN | RU ведёт на адрес другой версии. Слайды «Кейсы», «Цены» и последний блок берутся с главной как есть.

  python3 tools/build_pages.py           # пишет ai-strategy/index.html, ai-strategy/ru/index.html, about/index.html, about/ru/index.html
  python3 tools/build_pages.py --check   # ничего не пишет; падает, если страницы разошлись с главной
"""
import argparse, html, json, os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from tg_miniapp import head_snippet  # noqa: E402 — FR-SITE87: страницы открываются и как Telegram Mini App

SITE = 'https://andre.technology'
NOTE = '<!-- Собрано tools/build_pages.py из index.html — правьте их, не этот файл -->\n'


# ---------------------------------------------------------------- разбор словаря главной (JS-литерал: 'ключ': 'значение')
def js_pairs(src):
    """Пары «ключ: 'строка'» из JS-литерала; ключ — в кавычках ('nav.faq') или без (send)."""
    out = {}
    for m in re.finditer(r"""(?:(['"])((?:\\.|(?!\1).)*)\1|\b([A-Za-z_]\w*))\s*:\s*(['"])((?:\\.|(?!\4).)*)\4""", src):
        k, v = m.group(2) if m.group(1) else m.group(3), m.group(5)
        out[k] = re.sub(r'\\(.)', r'\1', v)
    return out


def block(s, start, end):
    a = s.index(start); b = s.index(end, a)
    return s[a:b]


def home_dicts(s):
    en = js_pairs(block(s, '  var EN = {', '\n  };\n'))
    en.update(js_pairs(block(s, '/* cases:mq-en:start */', '/* cases:mq-en:end */')))
    aria = block(s, '  var ARIA = {', '  var LEAD_TXT = {')
    aria_en = js_pairs(aria[aria.index('    en: {'):])
    aria_ru = js_pairs(aria[aria.index('    ru: {'):aria.index('    en: {')])
    return en, aria_en, aria_ru


# ---------------------------------------------------------------- перевод разметки: data-i18n, data-i18n-ph, data-i18n-aria, data-href-en
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Spans(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.starts = [0] + [i + 1 for i, ch in enumerate(text) if ch == '\n']
        self.stack, self.spans = [], []

    def off(self):
        line, col = self.getpos()
        return self.starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append((tag, dict(attrs).get('data-i18n'), self.off() + len(self.get_starttag_text())))

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                _, key, inner = self.stack[i]
                del self.stack[i:]
                if key:
                    self.spans.append((inner, self.off(), key))
                return


def translate(body, d, aria):
    p = Spans(body); p.feed(body); p.close()
    spans = sorted(p.spans, key=lambda x: x[0])
    out, at, missing = [], 0, []
    for a, b, k in spans:
        if a < at:
            continue  # вложенный ключ уже заменён внешним
        if k not in d:
            missing.append(k); continue
        out.append(body[at:a]); out.append(d[k]); at = b
    out.append(body[at:])
    s = ''.join(out)

    def attr_sub(tag_re, key_attr, attr, table):
        def one(m):
            tag = m.group(0)
            k = re.search(r'%s="([^"]+)"' % key_attr, tag)
            if not k or k.group(1) not in table:
                if k: missing.append(k.group(1))
                return tag
            v = html.escape(table[k.group(1)], quote=True)
            return re.sub(r'%s="[^"]*"' % attr, '%s="%s"' % (attr, v), tag) if re.search(r'%s="' % attr, tag) else tag
        return re.sub(tag_re, one, s)
    s = attr_sub(r'<[^<>]*data-i18n-ph="[^"]+"[^<>]*>', 'data-i18n-ph', 'placeholder', d)
    s = attr_sub(r'<[^<>]*data-i18n-aria="[^"]+"[^<>]*>', 'data-i18n-aria', 'aria-label', aria)
    s = re.sub(r'<[^<>]*data-href-en="[^"]*"[^<>]*>', lambda m: re.sub(r'\shref="[^"]*"', ' href="%s"' % re.search(r'data-href-en="([^"]*)"', m.group(0)).group(1), m.group(0)), s)
    if missing:
        sys.exit('✗ no English for: ' + ', '.join(sorted(set(missing))))
    return s


def ru_aria(body, aria_ru):
    return re.sub(r'<[^<>]*data-i18n-aria="[^"]+"[^<>]*>', lambda m: re.sub(r'aria-label="[^"]*"', 'aria-label="%s"' % html.escape(aria_ru.get(re.search(r'data-i18n-aria="([^"]+)"', m.group(0)).group(1), ''), quote=True), m.group(0)) if re.search(r'data-i18n-aria="([^"]+)"', m.group(0)).group(1) in aria_ru else m.group(0), body)


def section(s, sid):
    m = re.search(r'\n  <!--[^\n]*-->\n  <section class="slide[^"]*" id="%s".*?\n  </section>\n' % re.escape(sid), s, re.S)
    if not m:
        m = re.search(r'\n  <section class="slide[^"]*" id="%s".*?\n  </section>\n' % re.escape(sid), s, re.S)
    return m.group(0)


def no_home_cta(sec, keep=False):
    """Кнопка «Начать ИИ-трансформацию» у каждого экрана — только у главной (FR-SITE205: «и эта кнопка везде до последнего!»;
    в тексте блока — .cta-s, на телефоне под контентом — .cta-v): экран кейсов лендинга ИИ-стратегии остаётся, как был, без неё.
    keep — цены: у них с FR-SITE346 своя кнопка (#pb-go) стоит на том же месте, в .cta-s, и на лендинге остаётся. Место под рамкой для
    телефона здесь .cta-u, а не .cta-v: по .cta-v движок узнаёт главную, где в этом углу кружок (CTAV)"""
    if keep:
        return sec.replace('<div class="actions st d3 cta-v"></div>', '<div class="actions st d3 cta-u"></div>')
    return re.sub(r'\n *<div class="actions[^"]*\bcta-[sv]\b[^"]*">[^\n]*?</div>(?=\n)', '', sec)


# окна «Узнать больше» (FR-SITE338) — только у главной: в страницы, собранные из неё, не попадают ни стили, ни разметка, ни тексты, ни скрипт
MORE = (('  /* page:more-css:start */', '  /* page:more-css:end */\n'), ('<!-- page:more:start -->', '<!-- page:more:end -->\n'),
        ('    /* page:more-en:start */', '    /* page:more-en:end */\n'), ('  /* page:more-js:start */', '  /* page:more-js:end */\n'))


def no_home_more(s):
    for a, b in MORE:
        i, j = s.index(a), s.index(b)
        s = s[:i] + s[j + len(b):]
    return s


# ---------------------------------------------------------------- страницы
def meta(page, lang):
    url = SITE + page['paths'][lang]
    t, dsc = page['title'][lang], page['desc'][lang]
    alt = ''.join('<link rel="alternate" hreflang="%s" href="%s%s">\n' % (l, SITE, page['paths'][l]) for l in ('en', 'ru'))
    return ('<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n<meta name="robots" content="index, follow, max-image-preview:large">\n'
            '<link rel="preload" as="image" href="/andre_ai.jpg" fetchpriority="high">\n%s<link rel="alternate" hreflang="x-default" href="%s%s">\n'
            '<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">\n'
            '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">\n<link rel="manifest" href="/site.webmanifest">\n'
            '<meta property="og:type" content="website">\n<meta property="og:url" content="%s">\n<meta property="og:site_name" content="Andre AI Technologies">\n'
            '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n'
            '<meta property="og:image" content="https://andre.technology/assets/og/home-en.jpg">\n<meta name="twitter:card" content="summary_large_image">\n'
            % (html.escape(t), html.escape(dsc, quote=True), url, alt, SITE, page['paths']['en'], url, html.escape(t, quote=True), html.escape(dsc, quote=True)))


def build(page, home, lang):
    s = home = no_home_more(home)
    en, aria_en, aria_ru = home_dicts(home)
    d = dict(en); d.update(page['en'])
    # меню и слайды — разметка страницы на русском (как на главной), английская версия переводится ниже
    deck = page['deck'](home)
    s = s.replace(block(s, '<!-- page:meta:start -->', '<!-- page:meta:end -->'), '<!-- page:meta:start -->\n' + meta(page, lang))
    s = s.replace(block(s, '<!-- page:nav:start -->', '<!-- page:nav:end -->'), '<!-- page:nav:start -->\n' + page['nav'])
    s = s.replace(block(s, '<!-- page:menu:start -->', '<!-- page:menu:end -->'), '<!-- page:menu:start -->\n' + page['menu'])
    s = s.replace(block(s, '<!-- page:deck:start -->', '<!-- page:deck:end -->'), '<!-- page:deck:start -->\n' + deck)
    s = s.replace(block(s, '/* page:css:start */', '/* page:css:end */'), '/* page:css:start */\n' + page['css'] + '\n  ')
    cfg = {'id': page['id'], 'base': lang, 'paths': page['paths'], 'video': page.get('video'), 'cues': page.get('cues'), 'title': page['title']}
    s = s.replace(block(s, '/* page:config:start */', '/* page:config:end */'), '/* page:config:start */\n  var PAGE = %s;\n  ' % json.dumps(cfg, ensure_ascii=False))
    # язык страницы — до первой отрисовки; мини-апп Telegram — как у прежних страниц (FR-SITE87)
    s = s.replace('<meta charset="utf-8">\n', '<meta charset="utf-8">\n<script>window.AIT_PAGE_LANG = %s;</script>\n%s' % (json.dumps(lang), head_snippet('deck')), 1)
    s = s.replace('<!DOCTYPE html>\n', '<!DOCTYPE html>\n' + NOTE, 1)
    # главная знает о себе в LD+JSON — у страниц его нет
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', s, count=1, flags=re.S)
    a, b = s.index('<body>'), s.index('<script>\n(function () {')
    body = s[a:b]
    if lang == 'en':
        body = translate(body, d, aria_en)
        s = s.replace('<html lang="ru">', '<html lang="en">', 1)
    else:
        body = ru_aria(body, aria_ru)
    s = s[:a] + body + s[b:]
    # ссылки EN | RU — на адреса версий (без скрипта тоже работают)
    s = s.replace('<button type="button" data-lang="en">EN</button>', '<button type="button" data-lang="en" onclick="location.href=\'%s\'+location.hash">EN</button>' % page['paths']['en'])
    s = s.replace('<button type="button" data-lang="ru">RU</button>', '<button type="button" data-lang="ru" onclick="location.href=\'%s\'+location.hash">RU</button>' % page['paths']['ru'])
    return s


# ================================================================ лендинг ИИ-стратегии
PB_NAV = '''    <a href="#maturity" data-go="maturity" style="--ul:#F97316" data-i18n="pb.nav1">Как это работает</a>
    <a href="#cases" data-go="cases" style="--ul:#F97316" data-i18n="nav.cases">Кейсы</a>
    <a href="#pricing" data-go="pricing" style="--ul:#8854F3" data-i18n="nav.pricing">Цены</a>
    <a href="/" data-i18n="pb.nav5" data-href-en="/?lang=en" data-href-ru="/?lang=ru">Andre AI</a>
'''
PB_MENU = '''    <a href="#maturity" data-go="maturity" style="--ic:#F97316"><i class="fa-solid fa-gauge-high"></i><span data-i18n="pb.nav1">Как это работает</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="#cases" data-go="cases" style="--ic:#F97316"><i class="fa-solid fa-magnifying-glass"></i><span data-i18n="nav.cases">Кейсы</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="#pricing" data-go="pricing" style="--ic:#8854F3"><i class="fa-solid fa-calculator"></i><span data-i18n="nav.pricing">Цены</span><i class="fa-solid fa-arrow-right"></i></a>
'''


def step(sid, k, kicker_key, kicker, h_key, h, p_key, p, vis, cta=''):
    return '''
  <section class="slide" id="%s" data-head="bubble">
    <div class="frame"><div class="inner split">
      <div>
        <p class="kicker st"><span class="stepn">%s</span><span data-i18n="%s">%s</span></p>
        <h2 class="h2 st" data-i18n="%s">%s</h2>
        <p class="lede st d1" data-i18n="%s">%s</p>%s
      </div>
      <div class="vis st d2%s">
%s
      </div>
    </div></div>
  </section>
''' % (sid, k, kicker_key, kicker, h_key, h, p_key, p, ('\n        <div class="actions st d2">%s</div>' % cta) if cta else '', ' vis-fill' if 'class="vc"' in vis or 'class="pm"' in vis or 'class="ag"' in vis or 'class="aut"' in vis else '', vis)


VOICE = '''        <div class="vc" aria-hidden="true">
          <div class="vc-top"><span class="vc-mic"><i class="fa-solid fa-microphone"></i></span><span class="vc-wave">%s</span><span class="vc-rec" data-i18n="pb.v.rec">Идёт запись</span></div>
          <ol class="vc-lines">
            <li style="--k:0" data-i18n="pb.v1">«Заявки приходят с сайта и в <b>Telegram</b>»</li>
            <li style="--k:1" data-i18n="pb.v2">«Менеджер перезванивает <b>в течение дня</b>»</li>
            <li style="--k:2" data-i18n="pb.v3">«КП собираем вручную в <b>Google Docs</b>»</li>
            <li style="--k:3" data-i18n="pb.v4">«Оплаты сверяет бухгалтер <b>раз в неделю</b>»</li>
          </ol>
        </div>''' % ''.join('<i style="--k:%d;--h:%.2f"></i>' % (i, h) for i, h in enumerate(
    [0.35, 0.6, 0.9, 0.55, 0.75, 1, 0.65, 0.4, 0.8, 0.95, 0.5, 0.7, 0.45, 0.85, 0.6, 0.3, 0.7, 0.9, 0.55, 0.4, 0.75, 0.6, 0.35, 0.5]))

PROC = '''        <div class="pm" aria-hidden="true">
          <div class="pm-lane"><p class="pm-h"><i class="fa-solid fa-handshake"></i><span data-i18n="pb.p.l1">Продажи</span></p><div class="pm-row">
            <span class="pm-s" style="--k:0"><i class="fa-solid fa-inbox"></i><span data-i18n="pb.p1">Заявка</span></span><span class="pm-a" style="--k:0">→</span>
            <span class="pm-s" style="--k:1"><i class="fa-solid fa-address-book"></i><span>CRM</span></span><span class="pm-a" style="--k:1">→</span>
            <span class="pm-s slow" style="--k:2"><i class="fa-solid fa-phone"></i><span data-i18n="pb.p3">Звонок</span><em data-i18n="pb.p3s">до суток</em></span><span class="pm-a" style="--k:2">→</span>
            <span class="pm-s slow" style="--k:3"><i class="fa-solid fa-file-lines"></i><span data-i18n="pb.p4">КП</span><em data-i18n="pb.p4s">2 дня</em></span><span class="pm-a" style="--k:3">→</span>
            <span class="pm-s" style="--k:4"><i class="fa-solid fa-file-signature"></i><span data-i18n="pb.p5">Договор</span></span><span class="pm-a" style="--k:4">→</span>
            <span class="pm-s" style="--k:5"><i class="fa-solid fa-credit-card"></i><span data-i18n="pb.p6">Оплата</span></span>
          </div></div>
          <div class="pm-lane"><p class="pm-h"><i class="fa-solid fa-headset"></i><span data-i18n="pb.p.l2">Поддержка</span></p><div class="pm-row">
            <span class="pm-s" style="--k:6"><i class="fa-solid fa-comment"></i><span data-i18n="pb.p7">Вопрос</span></span><span class="pm-a" style="--k:6">→</span>
            <span class="pm-s slow" style="--k:7"><i class="fa-solid fa-magnifying-glass"></i><span data-i18n="pb.p8">Поиск ответа</span><em data-i18n="pb.p8s">вручную</em></span><span class="pm-a" style="--k:7">→</span>
            <span class="pm-s" style="--k:8"><i class="fa-solid fa-reply"></i><span data-i18n="pb.p9">Ответ</span></span><span class="pm-a" style="--k:8">→</span>
            <span class="pm-s" style="--k:9"><i class="fa-solid fa-list-check"></i><span data-i18n="pb.p10">Задача в работу</span></span>
          </div></div>
          <p class="pm-n" data-i18n="pb.p.note">Пример карты процессов</p>
        </div>'''

AGENTS = '''        <div class="ag" aria-hidden="true">
          <div class="ag-c" style="--k:0"><span class="ag-n">1</span><b class="ag-t" data-i18n="pb.a1">ИИ-агент квалификации заявок</b><em class="ag-m" data-i18n="pb.am1">Месяц 1</em>
            <span class="ag-f"><span data-i18n="pb.a1a">Вход: заявки с сайта и Telegram</span><span data-i18n="pb.a1b">Выход: класс клиента и следующий шаг</span><span class="h" data-i18n="pb.a1c">Человек: звонит горячим</span></span></div>
          <div class="ag-c" style="--k:1"><span class="ag-n">2</span><b class="ag-t" data-i18n="pb.a2">ИИ-агент коммерческих предложений</b><em class="ag-m" data-i18n="pb.am2">Месяц 1–2</em>
            <span class="ag-f"><span data-i18n="pb.a2a">Вход: итоги созвона</span><span data-i18n="pb.a2b">Выход: КП в Google Docs</span><span class="h" data-i18n="pb.a2c">Человек: утверждает цену</span></span></div>
          <div class="ag-c" style="--k:2"><span class="ag-n">3</span><b class="ag-t" data-i18n="pb.a3">ИИ-агент сверки оплат</b><em class="ag-m" data-i18n="pb.am3">Месяц 2</em>
            <span class="ag-f"><span data-i18n="pb.a3a">Вход: выписка банка</span><span data-i18n="pb.a3b">Выход: отметки в таблице</span><span class="h" data-i18n="pb.a3c">Человек: разбирает расхождения</span></span></div>
        </div>'''


def pb_deck(home):
    hero = '''
  <section class="slide scene" id="hero" data-head="big" aria-label="С чего начать с ИИ" data-i18n-aria="pbhero">
    <div class="hero-txt">
      <h1 class="h1 glow st"><span class="l" data-i18n="pb.h1">С чего <span class="go">начать</span></span><span class="l" data-i18n="pb.h2">с <span class="pv">ИИ</span>?</span></h1>
      <p class="hero-sub pb-sub st d1" data-i18n="pb.sub">Расскажите, как работает бизнес, — получите ИИ-стратегию</p>
      <a class="btn st d2" href="https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/" data-href-ru="https://maturity.andre.technology/?lang=ru"><span data-i18n="hero.cta">Бесплатная <span class="pv">ИИ-диагностика</span></span><i class="fa-solid fa-arrow-right"></i></a>
      <a class="link st d3" href="#maturity" data-go="maturity" data-i18n="pb.how">Как это работает</a>
    </div>
    <div class="hint" aria-hidden="true"><i class="fa-solid fa-chevron-down"></i><span data-i18n="hero.scroll">Листайте</span></div>
  </section>
'''
    radar = re.search(r'        <div class="radar">.*?\n        </div>\n', section(home, 'maturity'), re.S).group(0).rstrip('\n')
    flow = '        <svg id="flow" viewBox="0 0 600 390" aria-label="Процесс как есть и как будет" data-i18n-aria="flow"></svg>'
    diag_btn = '<a class="btn btn-s" href="https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/" data-href-ru="https://maturity.andre.technology/?lang=ru"><span data-i18n="pb.s1.cta">Пройти бесплатно</span><i class="fa-solid fa-arrow-right"></i></a>'
    # вход с лендинга — бесплатный первый процесс, как у «Начать ИИ-трансформацию» главной (FR-SITE330); цена — на своём экране
    strat_link = '<a class="link" href="https://strategy.andre.technology/?pkg=interview&amp;lang=ru" data-ask="strategy"><span data-i18n="pb.go">Начать</span><i class="fa-solid fa-arrow-right"></i></a>'
    strat_btn = '<a class="btn btn-s" href="https://strategy.andre.technology/?pkg=interview&amp;lang=ru" data-ask="strategy"><span data-i18n="s4.cta">Построить ИИ-стратегию</span><i class="fa-solid fa-arrow-right"></i></a>'
    steps = (
        step('maturity', '01', 'pb.s1.k', 'Где вы сейчас', 'pb.s1.h', '<span class="l">Посмотрите,</span><span class="l">где вы <span class="go">сейчас</span></span>',
             'pb.s1.p', '35 вопросов о бизнесе — и ваш уровень <span class="nw">ИИ-зрелости</span> по&nbsp;7&nbsp;измерениям.', radar, diag_btn) +
        step('voice', '02', 'pb.s2.k', 'Интервью', 'pb.s2.h', '<span class="l">Просто <span class="pv">расскажите</span>,</span><span class="l">как вы работаете</span>',
             'pb.s2.p', 'Голосом, как коллеге: откуда приходят клиенты, кто что делает, где всё застревает.', VOICE, strat_link) +
        step('procmap', '03', 'pb.s3.k', 'Процессы', 'pb.s3.h', '<span class="l">Ваш <span class="go">бизнес</span> —</span><span class="l">как <span class="pv">процессы</span></span>',
             'pb.s3.p', 'Из рассказа собирается карта процессов: шаги, роли, системы и где теряется время.', PROC, strat_link) +
        step('strategy', '04', 'pb.s4.k', 'Где будет ИИ', 'pb.s4.h', '<span class="l">Что заберут</span><span class="l"><span class="pv">ИИ-агенты</span></span>',
             'pb.s4.p', 'Видно, какие шаги автоматизировать, где решает человек и каким станет процесс.', flow, strat_link) +
        step('agents', '05', 'pb.s5.k', 'План', 'pb.s5.h', '<span class="l">Что разрабатывать</span><span class="l">и в каком <span class="go">порядке</span></span>',
             'pb.s5.p', 'ТЗ на каждого ИИ-агента — входы, выходы, системы, роль человека — и очередь внедрения.', AGENTS, strat_btn)
    )
    start = '''
  <section class="slide scene" id="start" data-head="big" data-side="left" aria-label="Начните с диагностики" data-i18n-aria="pbstart">
    <div class="hero-txt">
      <h2 class="h1 glow st"><span class="l" data-i18n="pb.f1"><span class="go">Начните</span></span><span class="l" data-i18n="pb.f2">с <span class="pv">диагностики</span></span></h2>
      <p class="hero-sub st d1" data-i18n="pb.fp">Онлайн, без звонков — и вы знаете, с&nbsp;чего&nbsp;начать</p>
      <a class="btn st d2" href="https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/" data-href-ru="https://maturity.andre.technology/?lang=ru"><span data-i18n="hero.cta">Бесплатная <span class="pv">ИИ-диагностика</span></span><i class="fa-solid fa-arrow-right"></i></a>
    </div>
  </section>
'''
    return hero + steps + no_home_cta(section(home, 'cases')) + no_home_cta(section(home, 'pricing'), keep=True) + start


PB_CSS = r'''  /* ===== лендинг ИИ-стратегии: номер шага, интервью голосом, карта процессов, ТЗ на агентов ===== */
  /* кнопка цены на телефоне — под рамкой, как на главной (FR-SITE346); на компьютере это место пусто */
  .cta-u:empty { display: none; } #cv .pr-split > .cta-u { margin-top: 0; }
  .hero-sub.pb-sub, #hero .hero-sub.pb-sub { white-space: normal; text-wrap: balance; max-width: 30rem; font-size: 15px; }
  .stepn { display: inline-grid; place-items: center; min-width: 1.9rem; height: 1.3rem; padding: 0 0.35rem; border-radius: 6px; background: linear-gradient(140deg, #8854F3, #F97316); color: #fff; font-weight: 700; letter-spacing: 0.04em; }
  .vc { position: relative; width: min(100%, 34rem); margin: 0 auto; padding: 1.5rem 1.4rem 1.3rem; border-radius: 26px; border: 1px solid var(--line); background: linear-gradient(170deg, rgba(255,255,255,0.045), rgba(255,255,255,0.01)); }
  .vc-top { display: flex; align-items: center; gap: 1rem; }
  .vc-mic { position: relative; flex: 0 0 auto; width: 3.2rem; height: 3.2rem; border-radius: 50%; display: grid; place-items: center; color: #fff; font-size: 17px; background: linear-gradient(140deg, #8854F3, #F97316); }
  .vc-mic::before, .vc-mic::after { content: ''; position: absolute; inset: 0; border-radius: 50%; border: 1px solid rgba(160,113,255,0.7); animation: vcRing 2.2s ease-out infinite; }
  .vc-mic::after { animation-delay: 1.1s; }
  @keyframes vcRing { from { transform: scale(1); opacity: 0.8; } to { transform: scale(1.8); opacity: 0; } }
  .vc-wave { flex: 1; min-width: 0; display: flex; align-items: center; gap: 3px; height: 2.4rem; }
  .vc-wave i { flex: 1; height: 100%; border-radius: 2px; background: linear-gradient(180deg, #a071ff, #F97316); transform: scaleY(0.15); animation: vcBar 1.1s ease-in-out infinite; animation-delay: calc(var(--k) * -0.09s); }
  @keyframes vcBar { 0%, 100% { transform: scaleY(0.15); } 50% { transform: scaleY(var(--h, 0.8)); } }
  .vc-rec { flex: 0 0 auto; font-size: 10.5px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--o2); white-space: nowrap; }
  .vc-lines { list-style: none; margin: 1.2rem 0 0; padding: 0; display: grid; gap: 0.55rem; }
  .vc-lines li { padding: 0.7rem 0.9rem; border-radius: 14px; background: rgba(255,255,255,0.04); border: 1px solid var(--line); font-size: 14px; line-height: 1.5; color: var(--tx2); opacity: 0; transform: translateY(8px); }
  .vc-lines li b { color: #fff; font-weight: 600; }
  .slide.on .vc-lines li { animation: vcIn 0.6s var(--ease) forwards; animation-delay: calc(0.9s + var(--k) * 1.1s); }
  @keyframes vcIn { to { opacity: 1; transform: none; } }
  .pm { width: min(100%, 36rem); margin: 0 auto; display: grid; gap: 0.9rem; }
  .pm-lane { padding: 1rem 1.1rem 1.1rem; border-radius: 22px; border: 1px solid var(--line); background: linear-gradient(170deg, rgba(255,255,255,0.04), rgba(255,255,255,0.01)); }
  .pm-h { display: flex; align-items: center; gap: 0.6rem; margin: 0 0 0.85rem; font-size: 11px; letter-spacing: 0.16em; text-transform: uppercase; color: var(--tx3); }
  .pm-h i { color: var(--p2); }
  .pm-row { display: flex; align-items: center; flex-wrap: wrap; gap: 0.5rem 0.35rem; }
  .pm-s { display: inline-flex; align-items: center; gap: 0.45rem; padding: 0.45rem 0.7rem; border-radius: 10px; background: rgba(255,255,255,0.05); border: 1px solid var(--line2); font-size: 12.5px; color: #fff; opacity: 0; transform: scale(0.9); white-space: nowrap; }
  .pm-s i { color: var(--p2); font-size: 11px; }
  .pm-s.slow { border-color: rgba(249,115,22,0.6); background: rgba(249,115,22,0.1); }
  .pm-s em { font-style: normal; font-size: 10px; color: var(--o2); }
  .pm-a { color: rgba(255,255,255,0.3); font-size: 11px; opacity: 0; }
  .slide.on .pm-s, .slide.on .pm-a { animation: pmIn 0.45s var(--ease) forwards; animation-delay: calc(0.7s + var(--k) * 0.22s); }
  @keyframes pmIn { to { opacity: 1; transform: none; } }
  .pm-n { margin: 0; text-align: right; font-size: 10.5px; letter-spacing: 0.12em; text-transform: uppercase; color: rgba(255,255,255,0.35); }
  .ag { width: min(100%, 36rem); margin: 0 auto; display: grid; gap: 0.7rem; }
  .ag-c { position: relative; display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 0.55rem 1rem; align-items: center; padding: 1rem 1.1rem; border-radius: 20px; border: 1px solid var(--line);
    background: linear-gradient(170deg, rgba(255,255,255,0.045), rgba(255,255,255,0.01)); opacity: 0; transform: translateX(18px); }
  .slide.on .ag-c { animation: vcIn 0.6s var(--ease) forwards; animation-delay: calc(0.7s + var(--k) * 0.55s); }
  .ag-n { grid-row: span 2; align-self: start; width: 2.2rem; height: 2.2rem; border-radius: 50%; display: grid; place-items: center; font-weight: 800; font-size: 13px; color: #fff; background: linear-gradient(140deg, #8854F3, #F97316); }
  .ag-t { font-size: 15px; font-weight: 700; color: #fff; padding-right: 5.5rem; }
  .ag-m { position: absolute; right: 1.1rem; top: 1.15rem; font-style: normal; font-size: 10px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx3); }
  .ag-f { display: flex; flex-wrap: wrap; gap: 0.35rem; }
  .ag-f span { font-size: 11.5px; line-height: 1.35; padding: 0.25rem 0.5rem; border-radius: 6px; background: rgba(136,84,243,0.14); color: #ddd0ff; }
  .ag-f span.h { background: rgba(249,115,22,0.14); color: #ffcca6; }
  @container stage (max-width:767px) { .vc-lines li, .pm-s { font-size: 12px; } .ag-t { font-size: 13.5px; padding-right: 0; } .ag-m { position: static; grid-column: 2; }
    .ag-f { grid-column: 1 / -1; } .ag-f span { font-size: 11px; } .ag-c { padding: 0.8rem 0.9rem; gap: 0.35rem 0.8rem; } .vc { padding: 1.1rem 1rem; } }
  /* невысокий телефон: два агента из трёх и две строки интервью из четырёх — экран не листается внутри */
  @container stage (max-width:767px) and (max-height:859px) { .ag-c:nth-child(3) { display: none; } }
  @container stage (max-width:767px) and (max-height:799px) { .vc-lines li:nth-child(4) { display: none; } .pm { gap: 0.6rem; } .pm-lane { padding: 0.75rem 0.85rem 0.85rem; } }
  /* …а с панелями браузера (390 × 664, 360 × 560) — ещё короче: ссылка и кнопка над карточками стояли вплотную к ним (FR-SITE368) */
  @container stage (max-width:600px) and (max-height:700px) { .vc-lines li:nth-child(3) { display: none; } }
  /* у радара здесь меньше места, чем на главной: над ним ещё и кнопка */
  @container stage (max-width:600px) { #cv #maturity #radar { max-height: min(calc(100cqh - 410px), calc(55cqw - 13px)); } }
  @container stage (max-width:600px) and (max-height:631px) { .ag-c:nth-child(2), .pm-lane:nth-child(2) { display: none; } }
  /* подпись под картой стояла под кружком с лицом: буквы из-под него не прочесть */
  @container stage (max-width:600px) { .pm-n { display: none; } }'''

PB_EN = {
    'pb.nav1': 'How it works', 'pb.nav5': 'Andre AI', 'pb.h1': 'Where to <span class="go">start</span>', 'pb.h2': 'with <span class="pv">AI</span>?',
    'pb.sub': 'Tell me how your business works — get your AI strategy', 'pb.how': 'How it works',
    'pb.s1.k': 'Where you are', 'pb.s1.h': '<span class="l">See where</span><span class="l">you stand <span class="go">today</span></span>',
    'pb.s1.p': '35 questions about your business — and your AI maturity level across&nbsp;7&nbsp;dimensions.', 'pb.s1.cta': 'Take it free',
    'pb.s2.k': 'Interview', 'pb.s2.h': '<span class="l">Just <span class="pv">tell</span> me</span><span class="l">how you work</span>',
    'pb.s2.p': 'Out loud, as you would to a colleague: where clients come from, who does what, where things get stuck.',
    'pb.v.rec': 'Recording', 'pb.v1': '“Leads come from the website and <b>Telegram</b>”', 'pb.v2': '“A manager calls back <b>within a day</b>”',
    'pb.v3': '“We put proposals together by hand in <b>Google Docs</b>”', 'pb.v4': '“The accountant checks payments <b>once a week</b>”',
    'pb.s3.k': 'Processes', 'pb.s3.h': '<span class="l">Your <span class="go">business</span></span><span class="l">as <span class="pv">processes</span></span>',
    'pb.s3.p': 'Your story becomes a process map: steps, roles, systems and where time gets lost.',
    'pb.p.l1': 'Sales', 'pb.p1': 'Lead', 'pb.p3': 'Call', 'pb.p3s': 'up to a day', 'pb.p4': 'Proposal', 'pb.p4s': '2 days', 'pb.p5': 'Contract', 'pb.p6': 'Payment',
    'pb.p.l2': 'Support', 'pb.p7': 'Question', 'pb.p8': 'Finding the answer', 'pb.p8s': 'by hand', 'pb.p9': 'Reply', 'pb.p10': 'Task created', 'pb.p.note': 'Sample process map',
    'pb.s4.k': 'Where AI fits', 'pb.s4.h': '<span class="l">What</span><span class="l"><span class="pv">AI agents</span> take over</span>',
    'pb.s4.p': 'You see which steps to automate, where a person decides and what the process becomes.',
    'pb.s5.k': 'Plan', 'pb.s5.h': '<span class="l">What to build</span><span class="l">and in what <span class="go">order</span></span>',
    'pb.s5.p': 'A spec for every AI agent — inputs, outputs, systems, the human’s role — and the rollout order.',
    'pb.a1': 'Lead qualification AI agent', 'pb.am1': 'Month 1', 'pb.a1a': 'In: leads from the website and Telegram', 'pb.a1b': 'Out: client class and next step', 'pb.a1c': 'Human: calls the hot ones',
    'pb.a2': 'Proposal AI agent', 'pb.am2': 'Month 1–2', 'pb.a2a': 'In: notes from the call', 'pb.a2b': 'Out: a proposal in Google Docs', 'pb.a2c': 'Human: approves the price',
    'pb.a3': 'Payment matching AI agent', 'pb.am3': 'Month 2', 'pb.a3a': 'In: the bank statement', 'pb.a3b': 'Out: marks in the sheet', 'pb.a3c': 'Human: sorts out mismatches',
    'pb.go': 'Start', 'pb.f1': '<span class="go">Start</span>', 'pb.f2': 'with the <span class="pv">assessment</span>', 'pb.fp': 'Online, no calls — and you know where&nbsp;to&nbsp;start',
}
PLAYBOOK = {
    'id': 'playbook', 'paths': {'en': '/ai-strategy/', 'ru': '/ai-strategy/ru/'},
    'title': {'ru': 'С чего начать с ИИ — ИИ-стратегия для бизнеса | Andre AI', 'en': 'Where to start with AI — an AI strategy for your business | Andre AI'},
    'desc': {'ru': 'Расскажите, как работает ваш бизнес, и получите ИИ-стратегию: процессы «как есть → как будет», ТЗ на ИИ-агентов и план внедрения. Начните с бесплатной ИИ-диагностики.',
             'en': 'Tell how your business works and get an AI strategy: processes as-is → to-be, AI agent specs and a rollout plan. Start with the free AI assessment.'},
    'video': {'en': '/assets/strategy_en.mp4', 'ru': '/assets/strategy_ru.mp4'}, 'cues': {'en': [], 'ru': []},
    'nav': PB_NAV, 'menu': PB_MENU, 'deck': pb_deck, 'css': PB_CSS, 'en': PB_EN,
}

# ================================================================ «Обо мне» — одностраничное CV, по экрану на роль
CV_NAV = '''    <a href="#cv-now" data-go="cv-now" style="--ul:#F97316" data-i18n="cv.n1">Сейчас</a>
    <a href="#cv-consult" data-go="cv-consult" style="--ul:#8854F3" data-i18n="cv.n2">Консалтинг</a>
    <a href="#cv-studio" data-go="cv-studio" style="--ul:#F97316" data-i18n="cv.n3">Стартапы</a>
    <a href="#cv-sber" data-go="cv-sber" style="--ul:#8854F3" data-i18n="cv.n4">Сбер</a>
    <a href="#cv-edu" data-go="cv-edu" style="--ul:#F97316" data-i18n="cv.n5">Образование</a>
'''
CV_MENU = '''    <a href="#cv-now" data-go="cv-now" style="--ic:#F97316"><i class="fa-solid fa-rocket"></i><span data-i18n="cv.n1">Сейчас</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="#cv-consult" data-go="cv-consult" style="--ic:#8854F3"><i class="fa-solid fa-chess-knight"></i><span data-i18n="cv.n2">Консалтинг</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="#cv-studio" data-go="cv-studio" style="--ic:#F97316"><i class="fa-solid fa-flask"></i><span data-i18n="cv.n3">Стартапы</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="#cv-sber" data-go="cv-sber" style="--ic:#8854F3"><i class="fa-solid fa-building-columns"></i><span data-i18n="cv.n4">Сбер</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="#cv-edu" data-go="cv-edu" style="--ic:#F97316"><i class="fa-solid fa-graduation-cap"></i><span data-i18n="cv.n5">Образование</span><i class="fa-solid fa-arrow-right"></i></a>
    <a href="/?lang=ru" data-href-en="/?lang=en" data-href-ru="/?lang=ru" style="--ic:#8854F3"><i class="fa-solid fa-house"></i><span data-i18n="cv.home">Andre AI Technologies</span><i class="fa-solid fa-arrow-right"></i></a>
'''

ROLES = [
    # id, ключ, подпись (ru), заголовок (ru), абзац (ru), цифра, подпись цифры (ru), три пункта (значок, ru)
    ('cv-now', 'now', 'Сейчас · основатель', '<span class="l">Andre AI</span><span class="l"><span class="go">Technologies</span></span>',
     'Строю ИИ-операционную систему для бизнеса и методологию, которая ведёт компанию от диагностики до внедрения.',
     '100', 'ИИ-сотрудников в Нейронии',
     [('fa-brain', 'Нейроний — ИИ-операционная система: знания, навыки и ИИ-сотрудники компании'),
      ('fa-chess-knight', 'ИИ-диагностика и ИИ-стратегия — методология для компаний любого размера'),
      ('fa-graduation-cap', 'Бесплатное обучение ИИ-трансформации')]),
    ('cv-consult', 'consult', 'Консалтинг', '<span class="l"><span class="pv">ИИ-стратегии</span></span><span class="l">для стартапов и корпораций</span>',
     'Консультирую по ИИ-стратегии, ИИ-продуктам и ИИ-трансформации — и тех, кому не хватает скорости, и тех, кому не хватает ресурсов.',
     '$20M+', 'совокупный финансовый эффект решений',
     [('fa-magnifying-glass-chart', 'Диагностика бизнеса: где ИИ даёт реальную ценность'),
      ('fa-route', 'Стратегия с понятным направлением и дорожной картой'),
      ('fa-handshake', 'Сопровождение внедрения — от первых агентов до новых ролей')]),
    ('cv-studio', 'studio', 'CTO · ИИ-стартап-студия, Кипр', '<span class="l">Технологии</span><span class="l">для разных <span class="go">индустрий</span></span>',
     'Руководил инженерами, запускал продукты и превращал технологии в бизнесы.',
     '200K+', 'пользователей — «продукт дня» и «недели» на Product Hunt',
     [('fa-car', 'Обучение беспилотных автомобилей в симуляции'),
      ('fa-bolt', 'ИИ-двойник энергосети для поиска потерь'),
      ('fa-users', 'Платформа для тысяч виртуальных инфлюенсеров')]),
    ('cv-sber', 'sber', 'Сбербанк', '<span class="l">Директор</span><span class="l">по данным и <span class="pv">ИИ</span></span>',
     'Прошёл путь от инженера по данным до руководителя масштабной ИИ-трансформации. Признан одним из лучших руководителей банка.',
     '₽3 млрд', 'экономический эффект',
     [('fa-chart-line', 'ИИ в стратегическом управлении и макроэкономическом анализе'),
      ('fa-sitemap', 'ИИ в HR, организационном дизайне и тысячах бизнес-процессов'),
      ('fa-trophy', 'Победа в корпоративном стартап-акселераторе с собственным ИИ-сервисом')]),
    ('cv-edu', 'edu', 'Образование · начало карьеры', '<span class="l">Бизнес-информатика</span><span class="l">и наука о <span class="go">данных</span></span>',
     'Бакалавр ДВФУ и магистр ВШЭ по бизнес-информатике, диплом Международного института бизнес-анализа, аспирантура по ИИ. Карьеру начал в Accenture — с данными крупнейших финансовых организаций.',
     '№1', 'Всероссийская олимпиада по бизнес-информатике',
     [('fa-medal', 'Победы в соревнованиях по машинному обучению'),
      ('fa-chalkboard-user', 'Преподавание в университетах'),
      ('fa-flask', 'Сотрудничество с университетами и исследовательскими центрами')]),
]
ROLES_EN = {
    'now': ('Now · founder', '<span class="l">Andre AI</span><span class="l"><span class="go">Technologies</span></span>',
            'Building an AI operating system for business and a method that takes a company from assessment to implementation.',
            '100', 'AI employees in Neuronium',
            ['Neuronium — an AI operating system: company knowledge, skills and AI employees',
             'AI assessment and AI strategy — a method for companies of any size',
             'Free AI transformation education']),
    'consult': ('Consulting', '<span class="l"><span class="pv">AI strategy</span></span><span class="l">for startups and corporates</span>',
                'I advise on AI strategy, AI products and AI transformation — companies short on speed and companies short on resources.',
                '$20M+', 'combined financial impact of the solutions',
                ['Business assessment: where AI creates real value', 'A strategy with a clear direction and a roadmap',
                 'Implementation support — from the first agents to new roles']),
    'studio': ('CTO · AI startup studio, Cyprus', '<span class="l">Technology</span><span class="l">across <span class="go">industries</span></span>',
               'Led engineering teams, launched products and turned technology into businesses.',
               '200K+', 'users — Product Hunt product of the day and of the week',
               ['Training self-driving cars in simulation', 'An AI twin of a power grid to find losses', 'A platform for thousands of virtual influencers']),
    'sber': ('Sber', '<span class="l">Director</span><span class="l">of data and <span class="pv">AI</span></span>',
             'Went from data engineer to leading a large-scale AI transformation. Recognized as one of the bank’s best managers.',
             '₽3B', 'economic impact',
             ['AI in strategic management and macroeconomic analysis', 'AI in HR, organizational design and thousands of business processes',
              'Won the corporate startup accelerator with my own AI service']),
    'edu': ('Education · first job', '<span class="l">Business informatics</span><span class="l">and data <span class="go">science</span></span>',
            'Bachelor’s from FEFU and master’s from HSE in business informatics, an IIBA diploma, postgraduate studies in AI. Started my career at Accenture, with data from the largest financial organizations.',
            'No. 1', 'All-Russian Olympiad in Business Informatics',
            ['Wins in machine learning competitions', 'University teaching', 'Partnerships with universities and research centers']),
}


def cv_role(r):
    sid, key, kick, h, p, num, lab, items = r
    lis = ''.join('<li style="--k:%d"><i class="fa-solid %s"></i><span data-i18n="cv.%s.i%d">%s</span></li>' % (i, ic, key, i + 1, tx) for i, (ic, tx) in enumerate(items))
    return '''
  <section class="slide" id="%s" data-head="bubble">
    <div class="frame"><div class="inner split">
      <div>
        <p class="kicker st"><span data-i18n="cv.%s.k">%s</span></p>
        <h2 class="h2 st" data-i18n="cv.%s.h">%s</h2>
        <p class="lede st d1" data-i18n="cv.%s.p">%s</p>
      </div>
      <div class="vis st d2 vis-fill">
        <div class="cvm"><p class="cvm-n" data-i18n="cv.%s.n">%s</p><p class="cvm-l" data-i18n="cv.%s.l">%s</p><ul class="cvl">%s</ul></div>
      </div>
    </div></div>
  </section>
''' % (sid, key, kick, key, h, key, p, key, num, key, lab, lis)


SOCIAL = '''<div class="cv-soc st d3">
        <a href="https://www.linkedin.com/in/andre-kuzminykh/" target="_blank" rel="noopener" aria-label="LinkedIn"><i class="fa-brands fa-linkedin-in"></i></a>
        <a href="https://www.youtube.com/@andre_dataist" data-href-ru="https://www.youtube.com/@andre_dataist" data-href-en="https://www.youtube.com/@andre.dataist" target="_blank" rel="noopener" aria-label="YouTube"><i class="fa-brands fa-youtube"></i></a>
        <a href="https://www.instagram.com/andre_dataist" data-href-ru="https://www.instagram.com/andre_dataist" data-href-en="https://www.instagram.com/andre.dataist" target="_blank" rel="noopener" aria-label="Instagram"><i class="fa-brands fa-instagram"></i></a>
        <a href="https://www.tiktok.com/@andre_dataist" data-href-ru="https://www.tiktok.com/@andre_dataist" data-href-en="https://www.tiktok.com/@andre.dataist" target="_blank" rel="noopener" aria-label="TikTok"><i class="fa-brands fa-tiktok"></i></a>
        <a href="https://t.me/andre_dataist" target="_blank" rel="noopener" aria-label="Telegram" data-only="ru"><i class="fa-solid fa-paper-plane"></i></a>
        <a href="https://x.com/andre_dataist" target="_blank" rel="noopener" aria-label="X" data-only="en"><i class="fa-brands fa-x-twitter"></i></a>
        <a href="https://dataist.ai/" target="_blank" rel="noopener" aria-label="Dataist"><i class="fa-solid fa-globe"></i></a>
      </div>'''


def cv_deck(home):
    hero = '''
  <section class="slide scene" id="hero" data-head="big" aria-label="Andre Kuzminykh" data-i18n-aria="cvhero">
    <div class="hero-txt">
      <h1 class="h1 glow st"><span class="l">Andre</span><span class="l"><span class="go">Kuzminykh</span></span></h1>
      <p class="hero-sub cv-sub st d1" data-i18n="cv.sub">Основатель Andre AI Technologies · 10+ лет в данных и ИИ</p>
      <ul class="cv-facts st d1"><li><b data-i18n="cv.f1n">₽3 млрд</b><span data-i18n="cv.f1">эффект в Сбере</span></li><li><b>$20M+</b><span data-i18n="cv.f2">эффект решений</span></li><li><b>200K+</b><span data-i18n="cv.f3">пользователей продукта</span></li></ul>
      <a class="btn st d2" href="https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/" data-href-ru="https://maturity.andre.technology/?lang=ru"><span data-i18n="hero.cta">Бесплатная <span class="pv">ИИ-диагностика</span></span><i class="fa-solid fa-arrow-right"></i></a>
      <a class="link st d3" href="#cv-now" data-go="cv-now" data-i18n="cv.cv">Резюме</a>
    </div>
    <div class="hint" aria-hidden="true"><i class="fa-solid fa-chevron-down"></i><span data-i18n="hero.scroll">Листайте</span></div>
  </section>
'''
    end = '''
  <section class="slide scene" id="cv-end" data-head="big" data-side="left" aria-label="AI for Human Good">
    <div class="hero-txt">
      <h2 class="h1 glow st"><span class="l" data-i18n="cv.e1"><span class="pv">AI-Native</span> экосистема</span><span class="l" data-i18n="cv.e2">во благо <span class="go">людей</span></span></h2>
      <p class="hero-sub st d1" data-i18n="cv.ep">Новая экономика — люди и ИИ-агенты работают вместе</p>
      <a class="btn st d2" href="https://maturity.andre.technology/?lang=ru" data-href-en="https://maturity.andre.technology/" data-href-ru="https://maturity.andre.technology/?lang=ru"><span data-i18n="hero.cta">Бесплатная <span class="pv">ИИ-диагностика</span></span><i class="fa-solid fa-arrow-right"></i></a>
      ''' + SOCIAL + '''
    </div>
  </section>
'''
    return hero + ''.join(cv_role(r) for r in ROLES) + end


CV_CSS = r'''  /* ===== «Обо мне»: цифры в шапке, большая цифра роли и три пункта, соцсети без кружков ===== */
  .hero-sub.cv-sub, #hero .hero-sub.cv-sub { white-space: normal; text-wrap: balance; max-width: 32rem; font-size: 15px; }
  .cv-facts { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; justify-content: center; gap: 0.6rem 1.6rem; }
  .cv-facts li { display: flex; flex-direction: column; align-items: center; gap: 0.15rem; }
  .cv-facts b { font-size: 20px; font-weight: 800; color: #fff; letter-spacing: -0.01em; }
  .cv-facts span { font-size: 10.5px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--tx3); }
  .cvm { width: min(100%, 32rem); margin: 0 auto; }
  .cvm-n { margin: 0; font-size: clamp(52px, 5.6cqw, 84px); font-weight: 800; letter-spacing: -0.04em; line-height: 1; background: linear-gradient(100deg, #ff8a33, #a071ff); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .cvm-l { margin: 0.55rem 0 1.3rem; font-size: 12.5px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--tx3); }
  .cvl { list-style: none; margin: 0; padding: 0; display: grid; gap: 0.55rem; }
  .cvl li { display: flex; gap: 0.8rem; align-items: flex-start; padding: 0.8rem 0.95rem; border-radius: 16px; border: 1px solid var(--line); background: rgba(255,255,255,0.035);
    font-size: 14px; line-height: 1.5; color: var(--tx2); opacity: 0; transform: translateY(10px); }
  .cvl li i { flex: 0 0 1rem; margin-top: 0.22rem; color: var(--p2); text-align: center; }
  .slide.on .cvl li { animation: cvIn 0.6s var(--ease) forwards; animation-delay: calc(0.6s + var(--k) * 0.18s); }
  @keyframes cvIn { to { opacity: 1; transform: none; } }
  .cv-soc { display: flex; flex-wrap: wrap; justify-content: center; gap: 1.4rem; margin-top: 0.4rem; }
  .cv-soc a { color: var(--tx3); font-size: 18px; transition: color 0.2s, transform 0.2s; } .cv-soc a:hover { color: #fff; transform: translateY(-1px); }
  @container stage (max-width:767px) { .cv-facts b { font-size: 16px; } .cv-facts { gap: 0.4rem 1rem; } .cvl li { font-size: 12.5px; padding: 0.6rem 0.75rem; } .cvm-l { margin-bottom: 0.8rem; } }
  /* телефон (FR-SITE368): три цифры — в один ряд, подпись под цифрой — в две строки, фото — по месту под текст. Раньше на 390 × 664 имя заходило
     под плашку с голосом, а «Резюме» — за низ экрана */
  @container stage (max-width:600px) { #cv { --heroH: max(40cqh, min(62cqh, 100cqh - 330px)); } #hero .hero-txt { gap: 0.8rem; }
    .cv-facts { display: grid; grid-template-columns: repeat(3, auto); gap: 0 1.1rem; } .cv-facts span { max-width: 7.4rem; text-align: center; text-wrap: balance; font-size: 9.5px; letter-spacing: 0.08em; } }
  /* низкий телефон (360 × 560): третий пункт роли уходил за низ экрана */
  @container stage (max-width:600px) and (max-height:631px) { .cvl li:nth-child(3) { display: none; } }'''

CV_EN = {
    'cv.n1': 'Now', 'cv.n2': 'Consulting', 'cv.n3': 'Startups', 'cv.n4': 'Sber', 'cv.n5': 'Education', 'cv.home': 'Andre AI Technologies',
    'cv.sub': 'Founder of Andre AI Technologies · 10+ years in data and AI', 'cv.f1n': '₽3B', 'cv.f1': 'impact at Sber', 'cv.f2': 'solutions impact',
    'cv.f3': 'product users', 'cv.cv': 'Résumé', 'cv.e1': 'An <span class="pv">AI-native</span> ecosystem', 'cv.e2': 'for human <span class="go">good</span>',
    'cv.ep': 'The new economy — people and AI agents working together',
}
for key, (k, h, p, n, l, items) in ROLES_EN.items():
    CV_EN.update({'cv.%s.k' % key: k, 'cv.%s.h' % key: h, 'cv.%s.p' % key: p, 'cv.%s.n' % key: n, 'cv.%s.l' % key: l})
    for i, tx in enumerate(items):
        CV_EN['cv.%s.i%d' % (key, i + 1)] = tx

ABOUT = {
    'id': 'about', 'paths': {'en': '/about/', 'ru': '/about/ru/'},
    'title': {'ru': 'Andre Kuzminykh — обо мне | Andre AI Technologies', 'en': 'Andre Kuzminykh — about | Andre AI Technologies'},
    'desc': {'ru': 'Основатель Andre AI Technologies: больше 10 лет в данных и ИИ — Сбербанк, ИИ-стартап-студия, консалтинг. ₽3 млрд эффекта в Сбере, $20M+ эффекта решений.',
             'en': 'Founder of Andre AI Technologies: 10+ years in data and AI — Sber, an AI startup studio, consulting. ₽3B impact at Sber, $20M+ impact of the solutions.'},
    'nav': CV_NAV, 'menu': CV_MENU, 'deck': cv_deck, 'css': CV_CSS, 'en': CV_EN,
}

ARIA_EXTRA = {'en': {'pbhero': 'Where to start with AI', 'pbstart': 'Start with the assessment', 'cvhero': 'Andre Kuzminykh'},
              'ru': {'pbhero': 'С чего начать с ИИ', 'pbstart': 'Начните с диагностики', 'cvhero': 'Andre Kuzminykh'}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    home = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    # подписи для экранного диктора у страниц — к общим подписям главной
    global home_dicts
    base_dicts = home_dicts

    def with_extra(s):
        en, aen, aru = base_dicts(s)
        aen = dict(aen, **ARIA_EXTRA['en']); aru = dict(aru, **ARIA_EXTRA['ru'])
        return en, aen, aru
    home_dicts = with_extra
    bad = []
    for page in (PLAYBOOK, ABOUT):
        for lang in ('en', 'ru'):
            out = build(page, home, lang)
            path = os.path.join(ROOT, page['paths'][lang].strip('/'), 'index.html')
            if a.check:
                if not os.path.exists(path) or open(path, encoding='utf-8').read() != out:
                    bad.append(path)
            else:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, 'w', encoding='utf-8').write(out)
                print('✓', os.path.relpath(path, ROOT))
    if a.check:
        if bad:
            sys.exit('✗ out of date (run python3 tools/build_pages.py): ' + ', '.join(os.path.relpath(b, ROOT) for b in bad))
        print('PAGES OK')


if __name__ == '__main__':
    main()

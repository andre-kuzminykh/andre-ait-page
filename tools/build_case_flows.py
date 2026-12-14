#!/usr/bin/env python3
"""Схемы «было → стало» для страниц кейсов — как страница-скроллителлинг кейса из andre-ai-cases (FR-SITE288; владелец 09.12 о шаблоне
reels/scrolly: «у всех должно быть так и может чуть получше выровнено»).

Схему рисует HTML-движок рилса (andre-ai-cases, reels/reel_engine.html) по пошаговым данным процесса: шаги «Было» и «Стало», кто их
делает, срок, часы людей и ставка, что забирают ИИ-агенты. В сценариях каталога таких данных нет — их пишут сюда (с FR-SITE292 — у всех
1000 сценариев, по файлу на подсегмент):

  tools/cases/flow/<подсегмент>.json — {id: данные}; строки — парами [по-русски, по-английски]:
    ru      — отпечаток русского текста сценария (как у переводов tools/cases/en): сценарий поменяли — схема устарела;
    unit    — единица срока шага: "hour" или "day" (как UNIT ролика);
    title   — заголовок титула «строка 1 / строка 2» (вторая — оранжевым); вместе — заголовок кейса слово в слово;
    kc      — подпись метрики сценария в строке итогов схемы (до 20 знаков): на месте срока ролика стоит метрика кейса (14% → 8%);
    stages  — этапы процесса;
    ops     — шаги «Было»: s — этап, n — название (до 30 знаков), w — кто делает, x — "ai", если шаг можно отдать ИИ, иначе "human",
              r — ставка, ₽/ч, a — [срок шага, часы людей в месяц], t — абзац статьи про этот шаг; loop / par / alt — как в ролике;
    tobe    — шаги «Стало»: from — какие шаги «Было» продолжает (нет — новый шаг, два — слияние), x — "ai" / "human" / "system",
              b — [срок, часы людей в месяц], остальное — как у ops; alt — ветка-исключение (вне цикла, без цифр);
    end     — вывод кейса для финального экрана: «… — агенту. … — человеку.».
  Цифры — оценка для такого бизнеса, как и у сценария: часы людей и стоимость труда — в месяц, срок — у одного обращения.

Пишет:
  cases/scrolly/reel.html — движок для всех страниц: без лого, шапки, субтитров и головы (scrolly/bridge.js), шрифт главной,
    деньги в ₽, язык из данных, первая цифра итогов — метрика сценария; данные кейса страница вставляет вместо /*CASE-DATA*/;
  cases/scrolly/diagram.js, diagram.css — веб-схема телефона (scrolly/diagram.js) с теми же правками;
  tools/cases/flow/out/<id>.json — что посчитал движок (тайминг, итоги, модель веб-схемы) по каждому языку, с отпечатком данных
    и движка; по ним tools/build_case_pages.py собирает страницы без браузера.
  В конце — tools/build_case_pages.py.

Запуск: python3 tools/build_case_flows.py [--src ../andre-ai-cases]   (нужны Node и Playwright: движок считает в Chromium)
Проверка: python3 tools/build_case_flows.py --check (без браузера: данные целы, отпечатки совпадают; если рядом andre-ai-cases —
  ещё и движок совпадает с ним)."""
import argparse, hashlib, importlib.util, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLOW_DIR = os.path.join(ROOT, 'tools', 'cases', 'flow')
OUT_DIR = os.path.join(FLOW_DIR, 'out')
SCROLLY = os.path.join(ROOT, 'cases', 'scrolly')
SRC = os.path.join(ROOT, '..', 'andre-ai-cases')
PLACE = '/*CASE-DATA*/'
CYR = re.compile('[А-Яа-яЁё]')
AGENT_RU, AGENT_EN = re.compile(r'агент(у|ам)$'), re.compile(r'to the agents?$')
END_MAX = 40   # строка вывода не переносится (FR-SITE288): длиннее — кегль на узком телефоне слишком мелкий
LANGS = ('ru', 'en')
CAPS = {
    'ru': [['часы людей в месяц'] * 2, ['труд в месяц'] * 2, ['можно отдать ИИ', 'делают ИИ-агенты']],
    'en': [['people hours a month'] * 2, ['labour a month'] * 2, ['could go to AI', 'done by AI agents']],
}
EM = {'time': ['⏳', '⚡'], 'hour': ['🧑‍💻', '🔍', '🤝'], 'cash': ['🪙', '🪙']}
HEADER = '<!-- FR-SITE288: собрано tools/build_case_flows.py из andre-ai-cases/reels (движок рилса и scrolly/bridge.js) — правьте там -->\n'
# правки движка для сайта: (что было — ровно один раз, на что заменить)
ENGINE_PATCH = [
    # язык — из данных кейса (страница грузит движок из blob: — без ?lang=)
    ('var LANG = qs.get("lang") === "en" && COPY.en ? "en" : "ru";',
     'var LANG = (typeof LANG0 !== "undefined" ? LANG0 : qs.get("lang")) === "en" && COPY.en ? "en" : "ru";'),
    # первая цифра итогов — метрика сценария (неявки 14% → 8%), а не срок цикла: срок в кейсе — у одного обращения
    ('  mets[0].oldV.textContent = C.dur(SA.days); mets[0].to.textContent = C.dur(SBt.days);',
     '  mets[0].oldV.textContent = C.dur(SA.days); mets[0].to.textContent = C.dur(SBt.days);\n'
     '  if (typeof KPI !== "undefined") { mets[0].oldV.textContent = KPI[0]; mets[0].to.textContent = KPI[1]; }   // FR-SITE288: метрика кейса'),
    ('    mets[0].now.textContent = C.dur(Math.max(0, fbDays - cDays));',
     '    mets[0].now.textContent = typeof KPI !== "undefined" ? KPI[0] : C.dur(Math.max(0, fbDays - cDays));'),
    ('    unit: D_UNIT, stages: C.stages,',
     '    unit: D_UNIT, lang: LANG, kpi: typeof KPI !== "undefined" ? KPI : null, stages: C.stages,'),
    # FR-SITE292: метрика кейса бывает длинной («5 раб. дн.», «10 business days» — до 18 знаков, у пилота — до 10), часы и деньги
    # крупных компаний — тоже («₽7,400,000»): в своей колонке итогов цифра наезжала на соседнюю. Шрифт цифры ужимается по ширине колонки
    # (было и стало — одним кеглем; счётчик меряется по самому длинному из двух значений)
    ('  function fitText() {\n',
     '  function fitKpi() {\n'
     '    var fit = function (e) {\n'
     '      e.style.removeProperty("font-size");\n'
     '      var f = parseFloat(getComputedStyle(e).fontSize), lo = f / 2;\n'
     '      while (f > lo && e.scrollWidth > e.clientWidth + 1) { f -= 1; e.style.setProperty("font-size", f + "px", "important"); }\n'
     '      return f;\n'
     '    };\n'
     '    mets.slice(0, 3).forEach(function (m) {\n'
     '      var keep = m.now.textContent, a = m.oldV.textContent, b = m.to.textContent;\n'
     '      m.now.textContent = a.length > b.length ? a : b;\n'
     '      var f = Math.min(fit(m.now), fit(m.to));\n'
     '      m.now.textContent = keep;\n'
     '      [m.now, m.to].forEach(function (e) { e.style.setProperty("font-size", f + "px", "important"); });\n'
     '      fit(m.old);\n'
     '    });\n'
     '  }\n'
     '  function fitText() {\n'
     '    fitKpi();\n'),
    # FR-SITE299: переключатель «Было / Стало» — значки человека и робота, без стрелки и меньше (владелец 11.12 по образцу
    # другого приложения: «сделай как тут было стало только вот человек и робот но без стрелки и скролл поменьше размер»;
    # уточнил: меньше — сам переключатель). Слова остаются подсказкой (title) и для чтения с экрана
    # на странице верх кадра режет шапку на 13 единиц выше переключателя (он и прежний был срезан сверху) — опускаем его
    # целиком в кадр; до цифр итогов остаётся 20 единиц
    ('  .toggle { position: relative; display: inline-flex; margin-top: 18px; height: 68px; padding: 5px;',
     '  .toggle { position: relative; display: inline-flex; margin-top: 40px; height: 60px; padding: 4px;'),
    ('  .toggle .knob { position: absolute; top: 5px; left: 5px; height: 54px; width: 180px; border-radius: 999px; background: #251c3d; }',
     '  .toggle .knob { position: absolute; top: 4px; left: 4px; height: 48px; width: 62px; border-radius: 999px; background: #2c2150; }'),
    ('  .toggle .seg { position: relative; width: 180px; height: 54px; display: flex;',
     '  .toggle .seg svg { width: 28px; height: 28px; display: block; }\n'
     '  .toggle .seg { position: relative; width: 62px; height: 48px; display: flex;'),
    ('$("segA").textContent = C.seg[0]; $("segB").textContent = C.seg[1];',
     '$("segA").innerHTML = icon("human", "#F97316"); $("segB").innerHTML = icon("ai", "#a071ff");\n'
     '  $("segA").title = C.seg[0]; $("segB").title = C.seg[1]; $("segA").setAttribute("aria-label", C.seg[0]); $("segB").setAttribute("aria-label", C.seg[1]);'),
    ('    $("knob").style.transform = "translateX(" + (180 * g) + "px)";\n'
     '    $("segA").style.color = mix(VIOLET, INK2, g); $("segB").style.color = mix(INK2, VIOLET, g);',
     '    $("knob").style.transform = "translateX(" + (62 * g) + "px)";\n'
     '    $("segA").style.opacity = 1 - 0.55 * g; $("segB").style.opacity = 0.45 + 0.55 * g;'),
    # часы людей — с тысячами, как деньги рядом: «14 200 ч» / «14,200 h», а не «14200 ч» (FR-SITE320, прогон кейсов 14.12)
    ('? fl + ",5" : Math.round(h)) + " ч"; },',
     r'? String(fl).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0") + ",5" : String(Math.round(h)).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0")) + " ч"; },'),
    ('? fl + ".5" : Math.round(h)) + " h"; },',
     r'? String(fl).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + ".5" : String(Math.round(h)).replace(/\B(?=(\d{3})+(?!\d))/g, ",")) + " h"; },'),
]
# деньги: в долларах на обоих языках (FR-SITE302 — английский, владелец 12.12: «EN — в долларах»; FR-SITE304 — и русский,
# владелец 13.12: «я нацелен на доллары даже на русском языке»). Ставки шагов (r) в данных — рубли в час; страница делит суммы
# на USD_RUB (тот же курс — у перевода сумм в текстах, usd.py и rusd.py). По-русски тысячи — через неразрывный пробел: $1 800.
USD_RUB = 80
MONEY = re.compile(r'money: function \(v\) \{ return "\$" \+ .*? \}\n')
MONEY_TO = ['money: function (v) { return "$" + String(Math.round(v / %d)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, "\\u00a0"); }\n' % USD_RUB,
            'money: function (v) { return "$" + String(Math.round(v / %d)).replace(/\\B(?=(\\d{3})+(?!\\d))/g, ","); }\n' % USD_RUB]
# веб-схема телефона: форматы на языке страницы, $ и метрика сценария вместо срока (модель: дни 0 → «было», 1 → «стало»)
DIAG_FMT = r'''function DiagramFmt(M) {   // FR-SITE288: язык страницы, $ на обоих языках (FR-SITE302, 303), первая цифра — метрика кейса (tools/build_case_flows.py)
  const en = M.lang === "en", dot = en ? "." : ",";
  const F = {
    num(v, f) { const fl = Math.floor(v), n = Math.round(v), a = n % 10, b = n % 100;
      if (fl > 0 && Math.abs(v - fl - 0.5) < 0.15) return fl + dot + "5 " + f[1];
      if (en) return n + " " + f[n === 1 ? 0 : 1];
      return n + " " + f[a === 1 && b !== 11 ? 0 : a >= 2 && a <= 4 && (b < 12 || b > 14) ? 1 : 2]; },
    days(d) { return d > 0 && d < 0.75 ? F.durHour(d * 8) : F.num(d, en ? ["day", "days"] : ["день", "дня", "дней"]); },
    weeks(d) { return d < 4.5 ? F.days(d) : F.num(d / 5, en ? ["week", "weeks"] : ["неделя", "недели", "недель"]); },
    durHour(h) { return h < 1 ? Math.round(h * 60) + (en ? " min" : " мин") : String(Math.round(h * 10) / 10).replace(".", dot) + (en ? " h" : " ч"); },
    durMin(m) { return m < 1 ? Math.round(m * 60) + (en ? " s" : " с") : String(Math.round(m * (m < 10 ? 10 : 1)) / (m < 10 ? 10 : 1)).replace(".", dot) + (en ? " min" : " мин"); },
    th(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, en ? "," : "\u00a0"); },   // тысячи — как у денег (FR-SITE320)
    hours(h) { const fl = Math.floor(h);
      return (h > 0 && h < 1 ? String(Math.round(h * 10) / 10).replace(".", dot) : Math.abs(h - fl - 0.5) < 0.15 ? F.th(fl) + dot + "5" : F.th(Math.round(h))) + (en ? " h" : " ч"); },
    money(v) { return "$" + F.th(Math.round(v / USD_RUB)); }
  };
  // метрика кейса: модель страницы ведёт её от 0 («было») к 1 («стало») — число докручивается, если у обоих одна запись (14% → 8%)
  const KP = M.kpi && M.kpi.map((s) => /^(\D*?)(\d+(?:[.,]\d+)?)(\D*)$/.exec(s)),
    KI = KP && KP[0] && KP[1] && KP[0][1] === KP[1][1] && KP[0][3] === KP[1][3],
    kn = (x) => parseFloat(x.replace(",", ".")), kd = (x) => (x.split(/[.,]/)[1] || "").length;
  const KPI = (v) => {
    if (v <= 0.001 || v >= 0.999 || !KI) return M.kpi[v < 0.5 ? 0 : 1];
    const a = kn(KP[0][2]), b = kn(KP[1][2]), d = Math.max(kd(KP[0][2]), kd(KP[1][2]));
    return KP[0][1] + (a + (b - a) * v).toFixed(d).replace(".", KP[0][2].indexOf(",") >= 0 || KP[1][2].indexOf(",") >= 0 ? "," : ".") + KP[0][3];
  };
  const DUR = M.kpi ? KPI : M.unit === "hour" ? F.durHour : M.unit === "min" ? F.durMin : M.unit === "week" ? F.weeks : F.days;
  const HRS = M.unit === "min" ? F.durMin : F.hours;
  return [(v) => DUR(v), (v) => HRS(v), (v) => F.money(v), (v) => Math.round(v) + M.of + M.SB.n];
}
'''.replace('USD_RUB', str(USD_RUB))
DIAG_PATCH = [("board.innerHTML = '<p class=\"bh\">Итог</p>' +",
               "board.innerHTML = '<p class=\"bh\">' + (M.lang === \"en\" ? \"Result\" : \"Итог\") + '</p>' +"),
              # «Итог» на странице — одним абзацем про все четыре цифры (в шаблоне по абзацу на строку): номер строки за последней —
              # все строки сразу, ни одна не приглушена
              ('const st = !bd ? "wait" : k < S.board ? "done" : k === S.board ? "cur" : "wait";',
               'const st = !bd ? "wait" : S.board >= brs.length ? "all" : k < S.board ? "done" : k === S.board ? "cur" : "wait";'),
              # общий план лентой по строкам (титул телефона и обзоры в панели; владелец 09.12: «только стрелки норм»): перенос строки
              # шёл ровно по рамкам этапов — вниз по правой рамке, влево по щели, вниз по левой, ромб и наконечник на самой рамке.
              # Теперь он — снаружи рамок, в своём поле (14 единиц от рамки), щель между строками шире, углы связей скруглены
              ('rows = ph ? M.rowsB : M.rowsA, gap = 22, lh = S.h;', 'rows = ph ? M.rowsB : M.rowsA, gap = 34, lh = S.h;'),
              ('u.push(r); u.r = x + G.CW + 26; }', 'u.push(r); u.r = x + G.CW + 36; }'),
              ('u.l = x - 28; u.r = x + G.CW + 26; units.push(u);', 'u.l = x - 36; u.r = x + G.CW + 36; units.push(u);'),
              ('ex = right(prev[0]) + 12, en = first.x - 14,', 'ex = right(prev[0]) + 28, en = first.x - 28,'),
              ('    const edge = (p, j, dir) => {\n',
               '    // общий план: углы ломаной — дугами (радиус не больше половины соседних отрезков, короткие изломы развилок остаются)\n'
               '    const R = wr ? 18 : 0, xy = (q) => q[0].toFixed(1) + " " + q[1].toFixed(1);\n'
               '    const path = (p) => {\n'
               '      let d = "M" + xy(p[0]);\n'
               '      for (let k = 1; k < p.length - 1; k++) {\n'
               '        const a = p[k - 1], b = p[k], c = p[k + 1], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1]);\n'
               '        const r = Math.min(R, l1 / 2, l2 / 2);\n'
               '        if (r < 1) { d += " L" + xy(b); continue; }\n'
               '        d += " L" + xy([b[0] - (b[0] - a[0]) / l1 * r, b[1] - (b[1] - a[1]) / l1 * r]) + " Q" + xy(b) + " " +\n'
               '          xy([b[0] + (c[0] - b[0]) / l2 * r, b[1] + (c[1] - b[1]) / l2 * r]);\n'
               '      }\n'
               '      return d + (p.length > 1 ? " L" + xy(p[p.length - 1]) : "");\n'
               '    };\n'
               '    const edge = (p, j, dir) => {\n'),
              ('line("M" + p.map((q) => q[0].toFixed(1) + " " + q[1].toFixed(1)).join(" L"), head(last[0], last[1], dir), j);',
               'line(path(p), head(last[0], last[1], dir), j);'),
              # FR-SITE292: длинное слово в названии шага («Проконсультировать», «contraindications») на самом узком телефоне (320)
              # не влезало в карточку ленты — у этой карточки кегль названия меньше, пока слово не встанет (не мельче 10 px);
              # до замера высоты — карточка ниже не станет выше рамки
              ('  function relayout() {\n',
               '  const fitNm = (e) => {\n'
               '    e.el.style.width = Math.min(e.a >= 0 ? wOf(0, e.a) : 1e4, e.b >= 0 ? wOf(1, e.b) : 1e4) + "px";\n'
               '    e.el.querySelectorAll(".nm").forEach((n) => {\n'
               '      n.style.fontSize = "";\n'
               '      let f = parseFloat(getComputedStyle(n).fontSize);\n'
               '      while (f > 10 && n.scrollWidth > n.clientWidth + 0.5) { f -= 0.5; n.style.fontSize = f + "px"; }\n'
               '    });\n'
               '  };\n'
               '  function relayout() {\n'),
              ('      e.el.style.transform = "none";\n      if (e.a >= 0) {',
               '      e.el.style.transform = "none";\n      fitNm(e);\n      if (e.a >= 0) {'),
              # FR-SITE292: длинная метрика кейса («5 раб. дн.», «10 business days» — до 18 знаков, у пилота — до 10) в постоянной колонке
              # строки счётчиков наезжала на соседнюю цифру. Колонки — постоянные (цифры не ёрзают, пока докручиваются), но по самым
              # длинным значениям кейса (было, стало, итог, половинки по пути; не уже 7 знаков — подписи в две строки); не влезло и так — кегль
              # цифр меньше.
              # Один раз на ширину панели (и после загрузки шрифта)
              ('  function setBar(T) {\n',
               '  let fitW = 0;\n'
               '  const fitBar = () => {\n'
               '    const W = bar.clientWidth;\n'
               '    if (!W || W === fitW) return;\n'
               '    fitW = W;\n'
               '    const keep = mts.map((m) => m.v.textContent);\n'
               # пока число докручивается, бывают и половинки («1078,5 ч») — длиннее итогов: их тоже в расчёт
               '    const L = mts.map((m, k) => (k < 3 ? [SAv[k], SBv[k]].flatMap((x) => [FMT[k](x), FMT[k](Math.floor(x) + 0.5)]) : [])\n'
               '      .concat([M.mets[k].now || "", M.mets[k].old || ""])\n'
               '      .reduce((a, b) => (b.length > a.length ? b : a), ""));\n'
               '    bar.style.gridTemplateColumns = L.map((s) => "minmax(0," + Math.max(7, s.length) + "fr)").join(" ");\n'
               '    mts.forEach((m, k) => { m.v.textContent = L[k]; m.v.style.fontSize = ""; });\n'
               '    let f = parseFloat(getComputedStyle(mts[0].v).fontSize);\n'
               '    while (f > 9 && mts.some((m) => m.v.scrollWidth > m.v.clientWidth + 0.5)) {\n'
               '      f -= 0.5; mts.forEach((m) => { m.v.style.fontSize = f + "px"; });\n'
               '    }\n'
               '    mts.forEach((m, k) => { m.v.textContent = keep[k]; });\n'
               '  };\n'
               '  if (document.fonts) document.fonts.ready.then(() => { fitW = 0; fitBar(); });\n'
               '  function setBar(T) {\n'
               '    fitBar();\n')]


def fingerprint(obj):
    """Как у переводов (tools/build_cases.py): sha1 от JSON русских полей сценария."""
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:10]


def ru_print(c):
    """Отпечаток русского сценария по строке индекса assets/cases/ru.json — тот же, что ru_print(сценарий) в build_cases."""
    keys = ['company', 'title', 'question', 'volume', 'as_is', 'to_be', 'human', 'agents', 'systems', 'kpi', 'before', 'after', 'hook']
    vals = [c[4], c[2], c[3], c[5], c[6], c[7], c[8], c[9], c[10], c[11], c[12], c[13], c[15]]
    return fingerprint(dict(zip(keys, vals)))


def sha(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:12]


def load_flows():
    out = {}
    if os.path.isdir(FLOW_DIR):
        for f in sorted(os.listdir(FLOW_DIR)):
            if f.endswith('.json'):
                for cid, x in json.load(open(os.path.join(FLOW_DIR, f), encoding='utf-8')).items():
                    out[cid] = x
    return out


def load_index():
    return {lang: {c[0]: c for c in json.load(open(os.path.join(ROOT, 'assets', 'cases', lang + '.json'), encoding='utf-8'))['cases']}
            for lang in LANGS}


def problems_of(cid, f, idx):
    """Данные схемы целы: заголовок совпадает с кейсом, шаги ссылаются куда надо, английский без кириллицы, сценарий не менялся."""
    bad = []
    ru, en = idx['ru'].get(cid), idx['en'].get(cid)
    if not ru or not en:
        return ['%s: нет кейса в индексе' % cid]
    if f.get('ru') != ru_print(ru):
        bad.append('%s: сценарий поменялся — проверьте схему и поставьте отпечаток (--stamp)' % cid)
    for li, c in ((0, ru), (1, en)):
        if f['title'][li].replace(' / ', ' ') != c[2] or f['title'][li].count(' / ') != 1:
            bad.append('%s: title[%d] — не заголовок кейса «%s»' % (cid, li, c[2]))
    if any(len(k) > 20 for k in f['kc']):
        bad.append('%s: kc длиннее 20 знаков' % cid)
    if f.get('unit') not in ('hour', 'day'):
        bad.append('%s: unit — hour или day' % cid)
    ops, tobe, ns = f['ops'], f['tobe'], len(f['stages'])
    seen = set()
    for L, steps in (('ops', ops), ('tobe', tobe)):
        prev = 0
        for j, s in enumerate(steps):
            if not 0 <= s['s'] < ns or s['s'] < prev:
                bad.append('%s: %s[%d] — этап' % (cid, L, j))
            prev = s['s']
            if s['x'] not in (('human', 'ai') if L == 'ops' else ('human', 'ai', 'system')):
                bad.append('%s: %s[%d] — x' % (cid, L, j))
            if any(len(n) > 30 for n in s['n']):
                bad.append('%s: %s[%d] — название длиннее 30 знаков' % (cid, L, j))
            num = s.get('a' if L == 'ops' else 'b')
            if not s.get('alt') and not s.get('ns') and (not isinstance(num, list) or len(num) != 2 or min(num) < 0):
                bad.append('%s: %s[%d] — нужны [срок, часы]' % (cid, L, j))
            if L == 'tobe':
                # шаг ИИ делает агент сценария — тем же именем, что в списке агентов кейса (на странице они рядом)
                if s['x'] == 'ai' and any(s['w'][li] not in c[9] for li, c in ((0, ru), (1, en))):
                    bad.append('%s: tobe[%d] — исполнитель не из агентов сценария: %s' % (cid, j, ' / '.join(s['w'])))
                for i in s.get('from') or []:
                    if not 0 <= i < len(ops) or i in seen:
                        bad.append('%s: tobe[%d] — from %d' % (cid, j, i))
                    seen.add(i)
    strings = [f['title'], f['kc'], f['end']] + f['stages']
    for s in ops + tobe:
        strings += [s['n'], s['w'], s['t']] + [s[k] for k in ('alt', 'loop', 'at', 'bt') if s.get(k)]
    for pair in strings:
        if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(x, str) and x for x in pair)):
            bad.append('%s: строка не парой [ru, en]: %r' % (cid, pair))
        elif CYR.search(pair[1]):
            bad.append('%s: кириллица в английском: %s' % (cid, pair[1][:40]))
    # вывод — финал страницы в две строки (владелец 09.12): верхняя — что берёт агент, нижняя — что остаётся человеку
    for li, agent in ((0, AGENT_RU), (1, AGENT_EN)):
        ss = [x.rstrip('.').split(' — ') for x in re.split(r'(?<=[.!?…])\s+', f['end'][li].strip())]
        if (len(ss) != 2 or any(len(x) != 2 or not all(x) for x in ss)
                or not agent.match(ss[0][1]) or agent.match(ss[1][1])):
            bad.append('%s: end[%d] — две фразы: «… — агенту. … — врачу.» / «… — to the agent. … — to the doctor.»' % (cid, li))
        elif max(len(x[0]) + 3 + len(x[1]) for x in ss) > END_MAX:
            bad.append('%s: end[%d] — строка вывода длиннее %d знаков: на телефоне 320 px вывод станет совсем мелким (40 знаков — уже 12 px)' % (cid, li, END_MAX))
    return bad


def totals(f):
    """Часы людей и стоимость труда в месяц, «было» и «стало» (шаги вне цикла не считаются) — как итоги движка."""
    def tot(steps, key):
        h = sum(s[key][1] for s in steps if not s.get('alt') and not s.get('ns'))
        rub = sum(s[key][1] * s['r'] for s in steps if not s.get('alt') and not s.get('ns'))
        return h, rub
    return tot(f['ops'], 'a'), tot(f['tobe'], 'b')


def voice(f, c, lang):
    """Текст по сценам — движок по нему оценивает тайминг (голоса у кейсов нет). По шагу — его название: так шаг идёт
    2–2,5 с, как в ролике; абзацы статьи растянули бы его до 10 с (движок предупреждает «шаг … с — проверьте asis/tobe»). Вступление —
    заголовок кейса, а не хук: движок читает его поверх первых шагов «Было», и длинный хук тянет их до 4 с."""
    li = LANGS.index(lang)
    (h0, m0), (h1, m1) = totals(f)
    tot = ('%s: %s → %s. Людям нужно %d часов вместо %d.' if lang == 'ru' else '%s: %s → %s. People need %d hours instead of %d.') % (
        c[11], c[12], c[13], round(h1), round(h0))
    step = lambda s: s['n'][li] + '.'  # noqa: E731
    return {'intro': c[2], 'asis': ' '.join(step(s) for s in f['ops']), 'tobe': ' '.join(step(s) for s in f['tobe']),
            'human': c[8], 'totals': tot, 'outro': f['end'][li]}


def case_js(f, c, lang):
    """Данные ролика (README рилсов, §3) на языке страницы — их страница вставляет в движок вместо /*CASE-DATA*/."""
    li = LANGS.index(lang)
    J = lambda v: json.dumps(v, ensure_ascii=False)  # noqa: E731

    def common(s, o):
        for k in ('loop', 'alt', 'at', 'bt'):
            if s.get(k):
                o[k] = s[k][li]
        if s.get('par'):
            o['par'] = 1
        if s.get('ns'):
            o['ns'] = 1
        return o
    ops = [common(s, {'stage': s['s'], 'ru': s['n'][li], 'en': s['n'][li], 'x': s['x'], 'r': s['r'], 'w': [s['w'][li]] * 2,
                      'a': s.get('a') or [0, 0]}) for s in f['ops']]
    tobe = []
    for s in f['tobe']:
        o = {'stage': s['s'], 'ru': s['n'][li], 'en': s['n'][li], 'x': s['x'], 'r': s['r'], 'w': s['w'][li]}
        if s.get('from'):
            o['from'] = s['from']
        if s.get('b'):
            o['b'] = s['b']
        tobe.append(common(s, o))
    a, _, b = f['end'][li].partition('. ')
    copy = {'kicker': '', 'title': c[2], 'stages': [x[li] for x in f['stages']],
            'caps': [[f['kc'][li]] * 2] + CAPS[lang], 'outro1': a + ('.' if b else ''), 'outro2': b}
    lines = [
        '  var UNIT = %s;' % J(f['unit']),
        '  var LANG0 = %s;' % J(lang),
        '  var KPI = %s;' % J([c[12], c[13]]),
        '  var RATE = 400;',
        '  var OPS = [\n%s\n  ];' % ',\n'.join('    ' + J(o) for o in ops),
        '  var TOBE = [\n%s\n  ];' % ',\n'.join('    ' + J(o) for o in tobe),
        '  var COPY = { ru: %s, en: %s };' % (J(copy), J(copy)),
        '  var EM = %s;' % J(EM),
        '  var VOICE = %s;' % J(voice(f, c, lang)),
    ]
    return '\n'.join(lines) + '\n'


def scrolly_build(src):
    """scrolly/build.py из andre-ai-cases — его reel_html (схема без лого, шапки, субтитров и головы, мост bridge.js)."""
    path = os.path.join(src, 'reels', 'scrolly', 'build.py')
    spec = importlib.util.spec_from_file_location('scrolly_build', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def engine(src):
    """Движок для всех страниц кейсов: reel_html шаблона с местом для данных и правками сайта (язык, ₽, метрика кейса)."""
    sb = scrolly_build(src)
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, 'case.js')
        open(p, 'w', encoding='utf-8').write(PLACE + '\n')
        out = sb.reel_html(p)
    for a, b in ENGINE_PATCH:
        assert out.count(a) == 1, 'в движке не нашлось: ' + a[:60]
        out = out.replace(a, b)
    hits = MONEY.findall(out)
    assert len(hits) == 2, 'в движке не два формата денег (ru, en)'
    for h, to in zip(hits, MONEY_TO):
        out = out.replace(h, to, 1)
    assert out.count(PLACE) == 1
    return out.replace('<!DOCTYPE html>\n', '<!DOCTYPE html>\n' + HEADER, 1) if out.startswith('<!DOCTYPE html>\n') else HEADER + out


def diagram(src):
    js = open(os.path.join(src, 'reels', 'scrolly', 'diagram.js'), encoding='utf-8').read()
    i, j = js.index('function DiagramFmt(M) {'), js.index('function Diagram(panel, M, opts) {')
    js = js[:i] + DIAG_FMT + js[j:]
    for a, b in DIAG_PATCH:
        assert js.count(a) == 1, 'в diagram.js не нашлось: ' + a[:60]
        js = js.replace(a, b)
    css = open(os.path.join(src, 'reels', 'scrolly', 'diagram.css'), encoding='utf-8').read()
    head = '/* FR-SITE288: собрано tools/build_case_flows.py из andre-ai-cases/reels/scrolly — правьте там */\n'
    return head + js, head + css


def out_path(cid):
    return os.path.join(OUT_DIR, cid + '.json')


def read_out(cid):
    p = out_path(cid)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def kpi_model(m):
    """Модель веб-схемы для страницы: первая цифра — метрика кейса, её «срок» идёт от 0 («было») к 1 («стало»): по шагам «Было» не
    копится, а шаги «Стало», которые забрали ИИ-агенты, двигают её поровну (DiagramFmt докручивает 14% → 8%)."""
    m = json.loads(json.dumps(m))
    auto = [j for j, s in enumerate(m['B']) if s['auto'] and not s.get('alt')]
    for o in m['A']:
        o['days'] = 0
    for j, s in enumerate(m['B']):
        s['dlt'] = dict(s['dlt'], days=-1.0 / len(auto) if j in auto else 0)
    m['SA'], m['SB'], m['goneD'] = dict(m['SA'], days=0), dict(m['SB'], days=1), dict(m['goneD'], days=0)
    return m


def scrolly_cases(idx=None):
    """Кейсы со схемой, готовые к сборке страницы: {id: {lang: {flow, js, T, end, mets, model}}}; и список того, что устарело.
    Отпечаток — данные кейса на языке страницы плюс собранный движок cases/scrolly/reel.html."""
    idx = idx or load_index()
    reel = os.path.join(SCROLLY, 'reel.html')
    eng = sha(open(reel, encoding='utf-8').read()) if os.path.exists(reel) else ''
    ready, stale = {}, []
    for cid, f in sorted(load_flows().items()):
        bad = problems_of(cid, f, idx)
        if bad:
            stale += bad
            continue
        got, o = {}, read_out(cid)
        for lang in LANGS:
            js = case_js(f, idx[lang][cid], lang)
            x = o.get(lang) or {}
            if not eng or x.get('fp') != sha(js + eng):
                stale.append('%s:%s — схема не пересчитана (python3 tools/build_case_flows.py)' % (cid, lang))
                break
            got[lang] = dict(x, flow=f, js=js)
        else:
            ready[cid] = got
    return ready, stale


def extract(jobs):
    """Движок в Chromium: [(key, html)] → {key: результат}. Один браузер на все кейсы."""
    env = dict(os.environ)
    npm = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
    if npm:
        env['NODE_PATH'] = npm + os.pathsep + env.get('NODE_PATH', '')
    with tempfile.TemporaryDirectory() as tmp:
        lst = []
        for k, (key, page) in enumerate(jobs):
            p = os.path.join(tmp, '%d.html' % k)
            open(p, 'w', encoding='utf-8').write(page)
            lst.append({'key': key, 'file': p})
        r = subprocess.run(['node', os.path.join(ROOT, 'tools', 'case_flow_extract.js')], input=json.dumps(lst),
                           capture_output=True, text=True, env=env)
    if r.returncode:
        sys.exit('case_flow_extract.js: ' + r.stderr[-3000:])
    return json.loads(r.stdout)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)


def stamp(idx):
    """Отпечатки русского текста в данных схем — после того как схемы сверены с текущими сценариями."""
    for fn in sorted(os.listdir(FLOW_DIR)):
        if not fn.endswith('.json'):
            continue
        p = os.path.join(FLOW_DIR, fn)
        d = json.load(open(p, encoding='utf-8'))
        for cid, f in d.items():
            f['ru'] = ru_print(idx['ru'][cid])
        write(p, json.dumps(d, ensure_ascii=False, indent=2) + '\n')


def build(src, check=False):
    idx = load_index()
    flows = load_flows()
    problems = [b for cid, f in sorted(flows.items()) for b in problems_of(cid, f, idx)]
    have_src = os.path.exists(os.path.join(src, 'reels', 'reel_engine.html'))
    files = {}
    if have_src:
        files['reel.html'] = engine(src)
        files['diagram.js'], files['diagram.css'] = diagram(src)
    for name, text in files.items():
        p = os.path.join(SCROLLY, name)
        cur = open(p, encoding='utf-8').read() if os.path.exists(p) else None
        if cur != text:
            if check:
                problems.append('cases/scrolly/%s разошёлся с andre-ai-cases' % name)
            else:
                write(p, text)
    if check:
        problems += [s for s in scrolly_cases(idx)[1] if s not in problems]
        for fn in sorted(os.listdir(OUT_DIR)) if os.path.isdir(OUT_DIR) else []:
            if fn.endswith('.json') and fn[:-5] not in flows:
                problems.append('tools/cases/flow/out/%s — схемы такого кейса больше нет' % fn)
        return problems, len(flows), have_src
    if problems:
        sys.exit('✗ ' + '\n✗ '.join(problems))
    if not have_src:
        sys.exit('нет %s — нужен движок рилса (git clone -b claude/gracious-ptolemy-n6q6gj '
                 'https://github.com/andre-kuzminykh/andre-ai-cases ../andre-ai-cases)' % src)
    eng_text = open(os.path.join(SCROLLY, 'reel.html'), encoding='utf-8').read()
    eng = sha(eng_text)
    jobs, fps = [], {}
    for cid, f in sorted(flows.items()):
        o = read_out(cid)
        for lang in LANGS:
            js = case_js(f, idx[lang][cid], lang)
            fp = sha(js + eng)
            if (o.get(lang) or {}).get('fp') != fp:
                jobs.append(('%s:%s' % (cid, lang), eng_text.replace(PLACE, js)))
                fps['%s:%s' % (cid, lang)] = fp
    res = extract(jobs) if jobs else {}
    warns = []
    for key, r in sorted(res.items()):
        cid, lang = key.split(':')
        o = read_out(cid)
        o[lang] = dict(r, fp=fps[key])
        # длина шага ролика странице не важна: кусок схемы играет, пока читают свой блок статьи
        warns += ['%s: %s' % (key, w) for w in r.get('warn') or [] if not w.startswith(('шаг «Было»', 'шаг «Стало»'))]
        write(out_path(cid), json.dumps(o, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '\n')
    for fn in sorted(os.listdir(OUT_DIR)) if os.path.isdir(OUT_DIR) else []:
        if fn.endswith('.json') and fn[:-5] not in flows:
            os.remove(os.path.join(OUT_DIR, fn))
    for w in warns:
        print('! ' + w)
    return [], len(flows), have_src


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=SRC)
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--stamp', action='store_true')
    a = ap.parse_args()
    if a.stamp:
        stamp(load_index())
        print('✓ отпечатки сценариев в tools/cases/flow/*.json')
        return
    problems, n, have_src = build(a.src, a.check)
    if a.check:
        if problems:
            sys.exit('✗ case flows: ' + '\n  '.join(problems[:20]))
        print('CASE FLOWS OK — %d cases with a diagram%s' % (n, '' if have_src else ' (engine not compared: no andre-ai-cases)'))
        return
    import build_case_pages
    bad, pages = build_case_pages.build()
    print('✓ %d cases with a diagram → tools/cases/flow/out/, cases/scrolly/; %d case pages' % (n, pages))


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()

#!/usr/bin/env python3
"""Ролики-кружки главной по экранам: нарезка записей владельца и субтитры к ним (владелец 04.12, FR-SITE190, NFR-SITE115).

«Добавил новые видосы — en1, en2 и en3 + ru; мне надо нарезать эти видосы на каждый блок; я скинул тайминги, чтобы нарезать на
блоки». Записи — сценарий озвучки из 10 частей (VIDEO-SCRIPTS.md, раздел 4): русская одним файлом (assets/ru.mp4), английская —
тремя (assets/en1.mp4 — части 1–4, en2.mp4 — 5–8, en3.mp4 — 9–10). Тайминги — расшифровка по словам (assets/heads/ru.srt,
assets/heads/en.srt; английская снята со склейки трёх файлов, поэтому у каждого файла свой сдвиг OFF).

Где резать. Границы частей — по SRT (последнее слово части → первое слово следующей), но слова в расшифровке «тянутся» до
начала следующего (конец «бизнеса.» — 43,35 с, а голос стих в 42,96 с), поэтому точка разреза — середина паузы в звуке
(ffmpeg silencedetect, -38 dB, от 0,12 с) между частями: у каждого кружка ~0,2–0,3 с тишины в начале и в конце, ни одно слово
не режется. Записи обрезаны плотно — первое слово с первых кадров, последнее до конца файла: там режем по краю файла.

Как кодируем. H.264 High 4:2:0 (iPhone не играет 4:4:4), moov в начале (faststart — играет, не докачав), без метаданных
телефона, звук AAC моно 96 кбит/с с короткими затуханиями на краях (без щелчков). Размер: «Знакомство» и «Финал» — большая
голова (половина экрана) — до 960×960, кружки — до 720×720 (кружок ≤ 240 px × 1,35 × 2 dpr); выше исходника не растягиваем
(en1 записан 640×640).

Ролик из двух кусков (FR-SITE332; владелец 23.12: «месячная подписка уже на нейроний будет только», а про записи прежде: «я не хочу
переделывать эту озвучку»). В «Стоимости» середина говорила «В подписку входят…» — подписки на сайте больше нет. Фраза вырезана,
голос тот же: в таблице у ролика два отрезка, стык — в паузах между фразами, на кадрах с почти той же позой, с наплывом XF
(4 кадра): пауза на стыке ≈0,5 с, как между другими фразами.

Ролик без первых слов (FR-SITE340; владелец 26.12: «мы не будем для нейрония клод кода и тд выводить, только для нейрония»).
«Внедрение» начиналось с «Вы выбираете платформу и…» — выбирать больше не из чего. Ролик просто стартует позже, без склейки: в паузе
перед «по инструкции…» / “follow the instructions…”. Расшифровка держит слово на разрезе в одном куске с вырезанным («and follow»),
поэтому у отрезка есть четвёртое поле — с каких слов он начинается. Перед словом — LEAD тишины на первом кадре, как у остальных
роликов: без неё при включённом звуке первый слог съедался бы, пока ролик сменяет предыдущий.

«Поддержки» на главной больше нет (FR-SITE348; владелец 29.12: «вот это убираем, тк у нас единоразово, а не на постоянке… вместо этого
давай сделаем в закрытом контуре»), а записи прежние («я не хочу переделывать эту озвучку»). «Внедрение» — только про инструкцию.
«Вопросы» кончаются на «Я профессионально веду весь процесс» — дальше в записи шло «…до готового плана и поддержки». Разрезы — в паузах.

«Закрытый контур» — ред. 31.12 (FR-SITE373; владелец: «не „обратитесь к моим коллегам“ — это типа всё равно всё я делаю»). Фраза «Если
понадобится помощь, вы можете обратиться к моим коллегам» больше нигде не звучит; вместо неё — следующая в записи: «После запуска я
помогаю вашей команде адаптироваться к работе с AI-сотрудниками» / “After launch, I help your team get comfortable working with AI
employees”. Дальше в записи «…и подсказываю, как обучать агентов» — это снятая 29.12 «Поддержка», её здесь нет.

Субтитры кружка — фразы из SRT по времени ролика: фраза кончается на точке, вопросе, восклицании; на запятой или тире —
если уже не короче 14 знаков; длиннее 34 знаков не растёт. Куски слов («AI» + «-сотрудникам», «x» + «-ray») склеиваются.
Пишутся в index.html между метками /* heads:start */ … /* heads:end */ — руками этот участок не правится.

  python3 tools/cut_heads.py            # режет ролики в assets/heads/<язык>/NN-<экран>.mp4 и пишет HEADS в index.html
  python3 tools/cut_heads.py --only pricing   # то же для одного экрана (остальные ролики не пережимаются)
  python3 tools/cut_heads.py --cues     # только HEADS (субтитры) — без ffmpeg
  python3 tools/cut_heads.py --check    # ничего не пишет; падает, если HEADS разошёлся с SRT и таблицей или ролика нет
"""
import argparse, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, 'index.html')
START, END = '  /* heads:start */\n', '  /* heads:end */\n'

# экраны главной по порядку — части сценария; подпись — раздел сценария
SCREENS = [('hero', 'Знакомство', 'Intro'), ('maturity', 'Диагностика', 'Assessment'), ('mapping', 'Систематизация', 'Mapping'),
           ('playbook', 'Автоматизация', 'Playbook'), ('deploy', 'Внедрение', 'Deployment'), ('private', 'Закрытый контур', 'Private deployment'),
           ('cases', 'Результаты', 'Cases'), ('pricing', 'Стоимость', 'Pricing'), ('faq', 'Вопросы', 'FAQ'), ('start', 'Финал', 'Final')]
BIG = ('hero', 'start')  # на этих экранах голова — половина экрана, на остальных — кружок

# сдвиг времени SRT для каждого файла: время в файле = время в SRT − OFF (английская расшифровка — со склейки en1 + en2 + en3;
# сдвиги сверены по паузам между фразами: en2 — по четырём паузам 49,84…49,96, en3 — по трём 94,86…94,90)
OFF = {'ru': 0.0, 'en1': -0.07, 'en2': 49.90, 'en3': 94.88}
# разрезы: (файл, начало, конец) в секундах файла; None — край файла. Середины пауз между частями (silencedetect):
# ru  13,44–14,01 · 26,42–26,95 · 42,96–43,43 · 55,85–56,36 · 65,17–65,62 · 75,24–75,75 · 88,61–89,09 · 103,74–104,24 · 121,20–121,70
# en1 12,32–12,72 · 23,62–24,03 · 38,05–38,40;  en2 (тишина до 0,43) 8,49–8,85 · 17,54–17,90 · 30,17–30,53 · (до 44,72);  en3 15,63–16,00
# «Внедрение» — без «Вы выбираете платформу и» / “You choose a platform and” (FR-SITE340): ru — тишина 57,83–57,88 перед «по»;
# en2 — 1,55, глухое начало «follow» (слово целиком)
# «Внедрение» — до «Если понадобится помощь…»: ru 61,51–62,11;  en2 5,80–6,16. «Вопросы» — до «от интервью…»: ru 118,40–118,65;
# en3 12,41–12,67 (FR-SITE348)
# «Закрытый контур» — от «После запуска…» до «…и подсказываю» (FR-SITE373): ru 65,17–65,62 · 70,11–70,27;  en2 8,49–8,85 · 12,57–12,94
# «Стоимость» — без фразы «В подписку входят…» (FR-SITE332), паузы вокруг неё: ru 92,17–92,74 · 100,33–100,81;  en2 34,09–34,48 · 41,81–42,17
XF = 0.16    # наплыв на стыке двух отрезков, с
LEAD = 0.2   # тишина перед первым словом, если ролик начат с середины предложения (пять кадров — первый кадр стоит)
TAIL = 0.4   # конец отрезка перед стыком — уже тишина: фраза, которую расшифровка начинает здесь, в ролик не вошла
LAST = 0.2   # то же в конце ролика: «и подсказываю» расшифровка начинает за 0,2 с до паузы, а звучит оно после неё
CUTS = {
    'ru': [('ru', 0.0, 13.72), ('ru', 13.72, 26.69), ('ru', 26.69, 43.20), ('ru', 43.20, 56.10), ('ru', 57.85, 61.81, 'По инструкции'),
           ('ru', 65.40, 70.24), ('ru', 75.50, 88.85), [('ru', 88.85, 92.60), ('ru', 100.56, 103.99)], ('ru', 103.99, 118.52), ('ru', 121.45, None)],
    'en': [('en1', 0.0, 12.52), ('en1', 12.52, 23.83), ('en1', 23.83, 38.23), ('en1', 38.23, None), ('en2', 1.55, 5.98, 'Follow'),
           ('en2', 8.67, 12.80), ('en2', 17.72, 30.35), [('en2', 30.35, 34.46), ('en2', 41.88, 45.00)], ('en3', 0.0, 12.54), ('en3', 15.82, None)],
}
WATERMARK = re.compile(r'\(Transcribed by TurboScribe[^)]*\)\s*')


def segs(lang, k):
    """Отрезки записи, из которых собран ролик экрана: обычно один."""
    c = CUTS[lang][k]
    return c if isinstance(c, list) else [c]


def lead(sg):
    """Тишина перед роликом, который начат не с начала предложения."""
    return LEAD if len(sg[0]) > 3 else 0.0


def src_path(name):
    return os.path.join(ROOT, 'assets', name + '.mp4')


def clip_path(lang, k):
    return 'assets/heads/%s/%02d-%s.mp4' % (lang, k + 1, SCREENS[k][0])


def duration(name):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0',
                          src_path(name)], capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def side(name):
    out = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width', '-of', 'csv=p=0',
                          src_path(name)], capture_output=True, text=True, check=True).stdout
    return int(out.strip())


# ---------------------------------------------------------------- расшифровка
def srt(lang):
    """[(начало, текст)] — куски расшифровки по 1–3 слова, без строки сервиса расшифровки."""
    txt = open(os.path.join(ROOT, 'assets', 'heads', lang + '.srt'), encoding='utf-8').read()
    out = []
    for blk in re.split(r'\n\s*\n', txt.strip()):
        lines = blk.strip().splitlines()
        if len(lines) < 3:
            continue
        m = re.match(r'(\d+):(\d+):(\d+)[,.](\d+)', lines[1])
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4)) / 1000.0
        s = WATERMARK.sub('', ' '.join(lines[2:])).strip()
        if lang == 'ru':                         # типографика сайта: ё и длинное тире (расшифровка пишет «остается», «ее», «–»)
            s = re.sub(r'\bостается\b', 'остаётся', re.sub(r'\bее\b', 'её', s)).replace('–', '—')
        if s:
            out.append((t, s))
    return out


def phrases(units):
    """Куски расшифровки → фразы субтитров [(начало, фраза)]: предложение делится на ровные фразы по кускам, лучше — после запятой,
    не длиннее 34 знаков, без огрызков вроде одиночного «начать.» (раскладка с наименьшей ценой)."""
    words = []
    for t, s in units:                           # «AI» + «-сотрудникам», «x» + «-ray», «step» + «-by-step»
        if s.startswith('-') and words:
            words[-1] = (words[-1][0], words[-1][1] + s)
        else:
            words.append((t, s))
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.?!…]$', w[1]):
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)

    def cost(ch, whole):
        n = len(' '.join(w[1] for w in ch))
        c = 2 + max(0, n - 34) * 5 + ((n - 26) / 12.0) ** 2
        if not whole:
            c += max(0, 14 - n) * 1.5
            if not re.search(r'[,;:—–.?!…]$', ch[-1][1]):
                c += 1.5
        return c

    out = []
    for sn in sents:
        best = [0.0] + [1e18] * len(sn)
        cut_at = [0] * (len(sn) + 1)
        for j in range(1, len(sn) + 1):
            for i in range(j):
                c = best[i] + cost(sn[i:j], i == 0 and j == len(sn))
                if c < best[j]:
                    best[j], cut_at[j] = c, i
        parts, j = [], len(sn)
        while j > 0:
            parts.append(sn[cut_at[j]:j]); j = cut_at[j]
        for ch in reversed(parts):
            out.append((ch[0][0], ' '.join(w[1] for w in ch)))
    return out


def owner(lang, t):
    """Файл, на чей отрезок расшифровки приходится время t: английская снята со склейки en1 + en2 + en3 — кусок принадлежит последнему
    файлу, чей сдвиг не больше t (без этого последний кусок en1 забирал бы субтитры всех следующих файлов)."""
    own = None
    for f in sorted({c[0] for k in range(len(SCREENS)) for c in segs(lang, k)}, key=lambda g: OFF[g]):
        if own is None or OFF[f] <= t:
            own = f
    return own


def cues(lang):
    """Субтитры каждого ролика: [[время в ролике, фраза]]."""
    units, res = srt(lang), []
    for k in range(len(SCREENS)):
        sg = segs(lang, k)
        out, at = [], lead(sg)
        for i, (f, a, b, *head) in enumerate(sg):
            end = (b if b is not None else 1e9) - (TAIL if i + 1 < len(sg) else LAST)
            mine = [(t - OFF[f], s) for t, s in units if owner(lang, t) == f and a - (0 if head else 0.05) <= t - OFF[f] < end]
            mine = [(a, h) for h in head] + mine
            out += [[round(max(0.0, t - a) + at, 2), p] for t, p in phrases(mine)]
            if i + 1 < len(sg):
                at += b - a - XF
        if out and not re.search(r'[.?!…]$', out[-1][1]):   # ролик кончился раньше предложения («…весь процесс — от интервью») — с точкой
            out[-1][1] = re.sub(r'\s*[—–,;:]*$', '', out[-1][1]) + '.'
        res.append(out)
    return res


def heads_js():
    cs = {lang: cues(lang) for lang in CUTS}
    rows = []
    for k, (sid, ru, en) in enumerate(SCREENS):
        rows.append('    %s: { label: { ru: %s, en: %s }, src: { ru: %s, en: %s },\n      cues: { ru: %s,\n              en: %s } }' % (
            sid, json.dumps(ru, ensure_ascii=False), json.dumps(en), json.dumps('/' + clip_path('ru', k)), json.dumps('/' + clip_path('en', k)),
            json.dumps(cs['ru'][k], ensure_ascii=False, separators=(',', ':')), json.dumps(cs['en'][k], ensure_ascii=False, separators=(',', ':'))))
    return ('  /* Собрано tools/cut_heads.py из assets/heads/*.srt и таблицы разрезов — правьте их, не этот участок */\n'
            '  var HEADS = {\n' + ',\n'.join(rows) + '\n  };\n')


def write_heads(check=False):
    s = open(INDEX, encoding='utf-8').read()
    i, j = s.index(START) + len(START), s.index(END)
    new = s[:i] + heads_js() + s[j:]
    if check:
        return new == s
    if new != s:
        open(INDEX, 'w', encoding='utf-8').write(new)
    return True


# ---------------------------------------------------------------- нарезка
def cut(lang, k):
    ld = lead(segs(lang, k))
    sg = [(f, a, duration(f) if b is None else b) for f, a, b, *_ in segs(lang, k)]
    big = SCREENS[k][0] in BIG
    size = min(960 if big else 720, side(sg[0][0]))
    out = os.path.join(ROOT, clip_path(lang, k))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    scale = 'scale=%d:%d:flags=lanczos,format=yuv420p' % (size, size)
    if len(sg) == 1:
        f, a, b = sg[0]
        d = round(b - a + ld, 3)
        pad = 'tpad=start_mode=clone:start_duration=%.2f,' % ld if ld else ''
        src = ['-ss', '%.3f' % a, '-i', src_path(f), '-t', '%.3f' % d, '-map', '0:v:0', '-map', '0:a:0', '-vf', pad + scale]
    else:                                        # куски встык с наплывом XF: картинка — xfade, звук — acrossfade
        src, flt, v, w, d = [], [], '[v0]', '[a0]', 0.0
        for i, (f, a, b) in enumerate(sg):
            src += ['-ss', '%.3f' % a, '-t', '%.3f' % (b - a), '-i', src_path(f)]
            flt.append('[%d:v]%s,fps=25,settb=AVTB,setpts=PTS-STARTPTS[v%d];[%d:a]asetpts=PTS-STARTPTS[a%d]' % (i, scale, i, i, i))
            if i:
                flt.append('%s[v%d]xfade=transition=fade:duration=%.2f:offset=%.3f[x%d];%s[a%d]acrossfade=d=%.2f[y%d]' % (
                    v, i, XF, d - XF, i, w, i, XF, i))
                v, w, d = '[x%d]' % i, '[y%d]' % i, d - XF
            d = round(d + b - a, 3)
        # xfade отдаёт 4:4:4 — iPhone такое не играет, возвращаем 4:2:0
        flt.append('%sformat=yuv420p[vout];%safade=t=in:d=0.03,afade=t=out:st=%.3f:d=0.06[aout]' % (v, w, max(0.0, d - 0.06)))
        src += ['-filter_complex', ';'.join(flt), '-map', '[vout]', '-map', '[aout]']
    fade = ['-af', 'afade=t=in:d=0.03%s,afade=t=out:st=%.3f:d=0.06' % (',adelay=%d:all=1' % (ld * 1000) if ld else '', max(0.0, d - 0.06))
            ] if len(sg) == 1 else []
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + src + [
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '22' if big else '23', '-profile:v', 'high', '-level', '4.0',
                    '-g', '50', '-x264-params', 'aq-mode=3'] + fade + [
                    '-c:a', 'aac', '-b:a', '96k', '-ac', '1', '-ar', '48000',
                    '-movflags', '+faststart', '-map_metadata', '-1', '-map_chapters', '-1', out], check=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--check', action='store_true', help='ничего не писать; упасть, если HEADS или ролики разошлись')
    ap.add_argument('--cues', action='store_true', help='только HEADS (субтитры), без нарезки')
    ap.add_argument('--only', default='', help='нарезать только этот экран: ' + ', '.join(s[0] for s in SCREENS))
    a = ap.parse_args()
    if a.only and a.only not in [s[0] for s in SCREENS]:
        sys.exit('нет такого экрана: ' + a.only)
    if a.check:
        bad = [clip_path(lang, k) for lang in CUTS for k in range(len(SCREENS)) if not os.path.isfile(os.path.join(ROOT, clip_path(lang, k)))]
        if bad:
            sys.exit('нет роликов: ' + ', '.join(bad))
        if not write_heads(check=True):
            sys.exit('HEADS в index.html разошёлся с assets/heads/*.srt и таблицей разрезов — запустите python3 tools/cut_heads.py --cues')
        print('HEADS OK')
        return
    if not a.cues:
        for lang in CUTS:
            for k in range(len(SCREENS)):
                if not a.only or SCREENS[k][0] == a.only:
                    print(cut(lang, k))
    write_heads()
    print('HEADS записан')


if __name__ == '__main__':
    main()

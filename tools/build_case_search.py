#!/usr/bin/env python3
"""Поиск кейсов по смыслу и по фразам людей (FR-SITE295).

Входы:
  tools/cases/q/<подсегмент>.json   — {id: {"ru": [фразы], "en": [phrases]}}: как люди своими словами ищут каждый кейс
                                      (10–14 фраз на язык; пишутся по инструкции в HANDOFF.md);
  assets/cases/{ru,en}.json         — индекс кейсов (собирает tools/build_cases.py).
Выходы (руками не правятся):
  assets/cases/q-{ru,en}.json       — {id: "фраза · фраза · …"}: подмешиваются в поиск по словам на главной и страницах кейсов —
                                      работает без воркера;
  assets/cases/vec-{ru,en}.i8       — векторы кейсов моделью bge-m3 (1024 int8 на кейс, по порядку ids);
  assets/cases/sem-{ru,en}.json     — модель, размерность, ids, масштаб каждого вектора, отпечатки текстов, хэш файла векторов;
  assets/cases/sem.js               — копия tools/case-search/sem.js (общий код поиска по смыслу);
  tools/case-search/near.json       — «Похожие кейсы» под каждым кейсом: ближайшие по смыслу (FR-SITE364), их берёт build_case_pages.py;
  tools/case-search/probe.json      — векторы трёх контрольных запросов: --probe сверяет с ними воркер.
Вектор запроса считает воркер tools/case-search (Workers AI, @cf/baai/bge-m3) — та же модель, поэтому косинусы сравнимы.

  python3 tools/build_case_search.py            фразы и sem.js; векторы — только проверить, что не устарели
  python3 tools/build_case_search.py --embed    пересчитать векторы изменившихся кейсов (нужны sentence-transformers и модель
                                                BAAI/bge-m3 ≈ 2,3 ГБ: pip install sentence-transformers; CPU — ≈ 10 мин на всё)
  python3 tools/build_case_search.py --keep     в текстах поменяли только слова, смысл тот же, а модели под рукой нет: оставить прежние
                                                векторы и записать эти кейсы в tools/case-search/kept.json — --embed их пересчитает
  python3 tools/build_case_search.py --near     пересчитать «похожие» по готовым векторам (нужен numpy; --embed делает это сам)
  python3 tools/build_case_search.py --check    всё собрано и векторы свежие (для тестов, без модели)
  python3 tools/build_case_search.py --probe https://case-search.<аккаунт>.workers.dev
                                                воркер отвечает той же моделью: косинус с контрольными векторами ≥ 0,98
"""
import hashlib
import json
import os
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q_DIR = os.path.join(ROOT, 'tools', 'cases', 'q')
OUT = os.path.join(ROOT, 'assets', 'cases')
SEM_SRC = os.path.join(ROOT, 'tools', 'case-search', 'sem.js')
PROBE = os.path.join(ROOT, 'tools', 'case-search', 'probe.json')
KEPT = os.path.join(ROOT, 'tools', 'case-search', 'kept.json')   # {язык: {кейс: [отпечаток, с которого вектор, отпечаток нынешнего текста]}}
NEAR = os.path.join(ROOT, 'tools', 'case-search', 'near.json')   # {h: хэши обоих файлов векторов, near: {кейс: "id id …"}}
MODEL = '@cf/baai/bge-m3'
HF_MODEL = 'BAAI/bge-m3'
DIM = 1024
LANGS = ('ru', 'en')
PROBES = ['не успеваем отвечать клиентам', 'пациенты не приходят на приём', 'bank statements take forever']
LABELS = {'ru': ('Бизнес', 'Функция', 'Метрика', 'Как ищут'), 'en': ('Business', 'Function', 'Metric', 'How people search')}


def phrases():
    out = {}
    for name in sorted(os.listdir(Q_DIR)):
        if not name.endswith('.json'):
            continue
        sub = name[:-5]
        for cid, v in json.load(open(os.path.join(Q_DIR, name), encoding='utf-8')).items():
            if not cid.startswith(sub + '-'):
                sys.exit('%s: кейс %s не из этого подсегмента' % (name, cid))
            for lang in LANGS:
                ps = v.get(lang)
                if not isinstance(ps, list) or not ps or not all(isinstance(p, str) and p.strip() for p in ps):
                    sys.exit('%s: %s.%s — нужен непустой список фраз' % (name, cid, lang))
            out[cid] = v
    return out


def index(lang):
    return json.load(open(os.path.join(OUT, lang + '.json'), encoding='utf-8'))


def doc_text(lang, d, c, ps=(), story=True):
    """Что векторизуем: заголовок, вопрос, хук, вид бизнеса, функция, метрика и «как было» → «как стало» — так кейс ищется и по боли
    своими словами, и по названию процесса. Подобрано на 2000 отложенных фразах людей (tools/case-search/eval.py, 11.12): своё место
    в первых пяти — 59 % с «было/стало» против 51 % без; фразы людей в тексте кейса почти не помогают (52 %, а вместе с «было/стало» —
    57 %), поэтому они только в поиске по словам. ps и story=False — для сравнения в eval.py."""
    fn = {f[0]: f for f in d['funcs']}
    sb = d['subs'].get(c[0].split('-')[0], ['', ''])
    lb = LABELS[lang]
    t = '%s. %s %s %s: %s (%s). %s: %s. %s: %s.' % (c[2], c[3], c[15], lb[0], sb[0], sb[1], lb[1], fn.get(c[1], ['', '', ''])[2],
                                                 lb[2], c[11])
    if ps:
        t += ' %s: %s.' % (lb[3], '; '.join(ps))
    if story:
        t += ' ' + c[6] + ' ' + c[7]
    return t


def fp(text):
    return hashlib.sha1((MODEL + '\n' + text).encode('utf-8')).hexdigest()[:8]


def q_json(d, ph, lang):
    return json.dumps({c[0]: ' · '.join(ph[c[0]][lang]) for c in d['cases'] if c[0] in ph}, ensure_ascii=False,
                      separators=(',', ':'))


def read_vec(lang):
    """Уже посчитанные векторы: {id: (отпечаток, масштаб, 1024 байта)}."""
    mp, vp = os.path.join(OUT, 'sem-%s.json' % lang), os.path.join(OUT, 'vec-%s.i8' % lang)
    if not (os.path.exists(mp) and os.path.exists(vp)):
        return {}, None
    m = json.load(open(mp, encoding='utf-8'))
    raw = open(vp, 'rb').read()
    if len(raw) != len(m['ids']) * m['dim'] or m.get('model') != MODEL:
        return {}, m
    return {cid: (m['f'][i], m['s'][i], raw[i * m['dim']:(i + 1) * m['dim']]) for i, cid in enumerate(m['ids'])}, m


_model = None


def encode(texts):
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            sys.exit('нужен sentence-transformers: pip install sentence-transformers (и ≈ 2,3 ГБ на модель BAAI/bge-m3)')
        _model = SentenceTransformer(HF_MODEL, device='cpu')
        _model.max_seq_length = 1024
    return _model.encode(texts, batch_size=8, normalize_embeddings=True, show_progress_bar=len(texts) > 50, convert_to_numpy=True)


def quant(v):
    """int8 с масштабом на вектор: косинус = (запрос · байты) × масштаб; потеря точности — в третьем знаке."""
    mx = float(max(abs(float(x)) for x in v)) or 1.0
    s = mx / 127
    return s, bytes((int(round(float(x) / s)) & 0xFF) for x in v)


def kept():
    return json.load(open(KEPT, encoding='utf-8')) if os.path.exists(KEPT) else {}


def keep():
    """Вычитка 29.12 (FR-SITE354) поменяла слова в заголовках и вопросах, а модель из облачной сессии не скачать. Вектор от прежних слов
    того же текста почти тот же — оставляем его, но честно: кейс — в списке, отпечаток в sem-*.json прежний."""
    out = {}
    for lang in LANGS:
        d, (have, _) = index(lang), read_vec(lang)
        for c in d['cases']:
            f = fp(doc_text(lang, d, c))
            if c[0] in have and have[c[0]][0] != f:
                out.setdefault(lang, {})[c[0]] = [have[c[0]][0], f]
    if out:
        open(KEPT, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
    elif os.path.exists(KEPT):
        os.remove(KEPT)
    print('векторы от прежних слов: %s' % (', '.join('%s %d' % (k, len(v)) for k, v in out.items()) or 'нет'))


def vectors(lang, d, ph, embed):
    have, _ = read_vec(lang)
    old = {} if embed else kept().get(lang, {})
    ids, texts = [], []
    for c in d['cases']:
        ids.append(c[0])
        texts.append(doc_text(lang, d, c))
    fps = [fp(t) for t in texts]
    stale = [i for i, cid in enumerate(ids) if cid not in have or (have[cid][0] != fps[i] and old.get(cid) != [have[cid][0], fps[i]])]
    for i, cid in enumerate(ids):
        if cid in old and i not in stale:
            fps[i] = have[cid][0]
    if stale and not embed:
        return None, len(stale)
    rows = {}
    if stale:
        print('%s: векторы %d кейсов…' % (lang, len(stale)), flush=True)
        vs = encode([texts[i] for i in stale])
        for i, v in zip(stale, vs):
            rows[ids[i]] = (fps[i],) + quant(v)
    scales, buf = [], bytearray()
    for i, cid in enumerate(ids):
        f, s, b = rows.get(cid) or have[cid]
        scales.append(float('%.6g' % s))
        buf += b
    raw = bytes(buf)
    meta = {'model': MODEL, 'dim': DIM, 'h': hashlib.sha1(raw).hexdigest()[:10], 'ids': ids, 's': scales, 'f': fps}
    return (json.dumps(meta, ensure_ascii=False, separators=(',', ':')), raw), 0


def near_hash():
    return ' '.join(json.load(open(os.path.join(OUT, 'sem-%s.json' % lang), encoding='utf-8'))['h'] for lang in LANGS)


def near(n=24, own=.04, same=.2):
    """Что показать под кейсом (FR-SITE364). Раньше сначала шли девять кейсов того же вида бизнеса, какими бы они ни были, и трое из семи
    персон 29.12 читали под своим кейсом чужое: под ответами покупателям — магазины и химчистки, под складами запчастей — карьеры, а звонков
    в клинику под неявками не было вовсе. Теперь — ближайшие по смыслу: среднее косинусов русского и английского текста; своему бизнесу —
    небольшая надбавка (own), а почти одинаковым между собой — вычет (same), иначе под «отвечать за 5 минут» стоят двадцать четыре «отвечать за N
    минут». Порядок один на оба языка."""
    import numpy as np
    ids = json.load(open(os.path.join(OUT, 'sem-ru.json'), encoding='utf-8'))['ids']
    cos = 0
    for lang in LANGS:
        v = np.frombuffer(open(os.path.join(OUT, 'vec-%s.i8' % lang), 'rb').read(), dtype=np.int8).reshape(len(ids), -1).astype(np.float64)
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        cos = cos + v @ v.T / len(LANGS)
    sub, out = np.array([x.split('-')[0] for x in ids]), {}
    for i, cid in enumerate(ids):
        score, far, got = cos[i] + own * (sub == sub[i]), np.zeros(len(ids)), []
        score[i] = -9
        for _ in range(n):
            v = np.round(score - same * far, 6)
            v[got] = -9
            got.append(int(np.argmax(v)))
            far = np.maximum(far, cos[got[-1]])
        out[cid] = ' '.join(ids[j] for j in got)
    open(NEAR, 'w', encoding='utf-8').write(json.dumps({'h': near_hash(), 'near': out}, ensure_ascii=False, indent=0, sort_keys=True) + '\n')
    print('похожие: %d кейсов → tools/case-search/near.json' % len(out))


def near_fresh():
    if not os.path.exists(NEAR):
        return False
    d = json.load(open(NEAR, encoding='utf-8'))
    return d['h'] == near_hash() and set(d['near']) == {c[0] for c in index('ru')['cases']}


def probe_json():
    vs = encode(PROBES)
    return json.dumps({'model': MODEL, 'q': PROBES, 'v': [[round(float(x), 5) for x in v] for v in vs]}, separators=(',', ':'))


def outputs(embed):
    ph = phrases()
    out, stale = {}, {}
    out['assets/cases/sem.js'] = open(SEM_SRC, encoding='utf-8').read()
    for lang in LANGS:
        d = index(lang)
        miss = [c[0] for c in d['cases'] if c[0] not in ph]
        if miss:
            sys.exit('нет фраз у %d кейсов: %s…' % (len(miss), ', '.join(miss[:5])))
        out['assets/cases/q-%s.json' % lang] = q_json(d, ph, lang)
        v, n = vectors(lang, d, ph, embed)
        if v:
            out['assets/cases/sem-%s.json' % lang], out['assets/cases/vec-%s.i8' % lang] = v
        else:
            stale[lang] = n
    if embed and not os.path.exists(PROBE):
        out['tools/case-search/probe.json'] = probe_json()
    return out, stale


def same(path, body):
    p = os.path.join(ROOT, path)
    if not os.path.exists(p):
        return False
    mode = 'rb' if isinstance(body, bytes) else 'r'
    kw = {} if mode == 'rb' else {'encoding': 'utf-8'}
    return open(p, mode, **kw).read() == body


def probe(url):
    pr = json.load(open(PROBE, encoding='utf-8'))
    worst = 1.0
    for q, ref in zip(pr['q'], pr['v']):
        # свой User-Agent: с «Python-urllib» Cloudflare отвечает 403 (error 1010, проверка браузера), до воркера запрос не доходит
        req = urllib.request.Request(url.rstrip('/') + '/embed?q=' + urllib.parse.quote(q),
                                     headers={'Origin': 'https://andre.technology', 'User-Agent': 'case-search-probe/1.0'})
        v = json.load(urllib.request.urlopen(req, timeout=30))['v']
        cos = sum(a * b for a, b in zip(v, ref)) / (sum(a * a for a in v) ** 0.5 * sum(b * b for b in ref) ** 0.5)
        worst = min(worst, cos)
        print('%-40s косинус с контрольным %.4f' % (q, cos))
    print('OK: воркер считает той же моделью' if worst >= 0.98 else 'ВНИМАНИЕ: воркер отвечает не так, как модель сборки (%.3f)' % worst)
    return worst >= 0.98


def main():
    a = sys.argv[1:]
    if a[:1] == ['--probe']:
        sys.exit(0 if probe(a[1]) else 1)
    check, embed = '--check' in a, '--embed' in a
    if '--keep' in a:
        keep()
    out, stale = outputs(embed)
    bad = [p for p, b in out.items() if not same(p, b)]
    if check:
        msg = ['устарел %s' % p for p in bad] + ['векторы %s устарели у %d кейсов' % (k, n) for k, n in stale.items()]
        if msg:
            sys.exit('\n'.join(msg) + '\n→ python3 tools/build_case_search.py --embed')
        if not near_fresh():
            sys.exit('«похожие» посчитаны по другим векторам\n→ python3 tools/build_case_search.py --near')
        n = sum(map(len, kept().values()))
        print('build_case_search: OK — фразы, векторы и sem.js свежие' + (' (у %d векторов слова текста с тех пор поправлены, kept.json)' % n if n else ''))
        return
    for p in bad:
        fp_ = os.path.join(ROOT, p)
        os.makedirs(os.path.dirname(fp_), exist_ok=True)
        if isinstance(out[p], bytes):
            open(fp_, 'wb').write(out[p])
        else:
            open(fp_, 'w', encoding='utf-8').write(out[p])
    if embed and os.path.exists(KEPT):
        os.remove(KEPT)
    print('build_case_search: записано %d файлов' % len(bad))
    if not stale and (embed or '--near' in a or not near_fresh()):
        near()
    if stale:
        sys.exit('векторы устарели: %s → python3 tools/build_case_search.py --embed' % ', '.join('%s %d' % kv for kv in stale.items()))


if __name__ == '__main__':
    main()

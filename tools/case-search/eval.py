#!/usr/bin/env python3
"""Оценка поиска кейсов (FR-SITE295): какой текст кейса векторизовать и как смешивать смысл со словами.

Запросы — по 2 случайные нечётные фразы людей на кейс (tools/cases/q), их нет в тексте кейса; чётные фразы входят в текст кейса
(варианты C и D) и в словарный поиск. Меряет место своего кейса в выдаче:
  A — заголовок, вопрос, хук, бизнес, функция, метрика;  B — A + «как было» и «как стало» (как на сайте);  C — A + фразы людей;
  D — C + «было/стало».
Потом для варианта --var: словарный поиск (порт главной, вес фраз 0 и 3), только смысл с порогами FLOOR/DELTA, смесь с LEX —
отсюда числа в tools/case-search/sem.js. FLOOR — ещё и отсечка мусора: посторонние запросы (OFF: погода, рецепты, набор букв)
не должны находить кейсы, их место — «Такого кейса пока нет — напишите Андрею»; «мусор» — доля таких запросов, у которых лучший
кейс выше FLOOR, «пусто» — доля настоящих запросов, у которых по смыслу не нашлось ничего.

Запросы «вид бизнеса + задача» («стоматология запись пациентов») — слово из описания компании и отложенная фраза: ими 29.12 подобраны
веса компании в словах и OWN — прибавка своему бизнесу (sem.js).

  python3 tools/case-search/eval.py [ru|en] [--var B] [--vars ABCD] [--cache <папка>]   (нужны numpy и sentence-transformers, BAAI/bge-m3; ~15 мин на CPU)
"""
import argparse, glob, json, math, os, random, re, sys, time

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_case_search as BS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('lang', nargs='?', default='ru')
ap.add_argument('--var', default='B')
ap.add_argument('--vars', default='ABCD')
ap.add_argument('--cache', default=os.path.join(os.environ.get('TMPDIR', '/tmp'), 'case-search-eval'))
a = ap.parse_args()
LANG = a.lang
os.makedirs(a.cache, exist_ok=True)

d = json.load(open(os.path.join(ROOT, 'assets', 'cases', LANG + '.json'), encoding='utf-8'))
cases = d['cases']
fn = {f[0]: f for f in d['funcs']}
phr = {}
for p in glob.glob(os.path.join(ROOT, 'tools', 'cases', 'q', '*.json')):
    for k, v in json.load(open(p, encoding='utf-8')).items():
        phr[k] = v[LANG]

# ---- запросы: по 2 нечётные фразы на кейс
random.seed(7)
qs = []
for i, c in enumerate(cases):
    ps = phr.get(c[0]) or []
    for p in random.sample(ps[1::2], min(2, len(ps[1::2]))):
        qs.append((p, i))
print('запросов', len(qs), '| кейсов с фразами', len(phr), flush=True)
OFF = {
    'ru': ['погода в москве', 'рецепт борща', 'купить iphone 15', 'футбол счёт матча', 'ъъъ щщщ', 'asdf qwer', 'котики',
           'как выучить английский', 'смешные видео', 'гороскоп на завтра', 'билеты в кино', 'курс доллара', 'как похудеть',
           'песни 90-х', 'привет как дела', 'новости политики', 'лучший фильм года', 'как завязать галстук', 'тест', 'ааааа',
           'сколько лет луне', 'рыбалка на щуку', 'сериалы онлайн', 'игры для детей', 'пицца рядом', 'ремонт ноутбука самому',
           'что подарить маме', 'расписание электричек', 'анекдоты', 'стихи пушкина'],
    'en': ['weather in london', 'borscht recipe', 'buy iphone 15', 'football score', 'asdf qwer', 'cute cats',
           'how to learn spanish', 'funny videos', 'horoscope tomorrow', 'movie tickets', 'dollar exchange rate', 'how to lose weight',
           '90s songs', 'hi how are you', 'politics news', 'best movie of the year', 'how to tie a tie', 'test', 'aaaaa',
           'how old is the moon', 'pike fishing', 'tv series online', 'games for kids', 'pizza near me', 'fix my laptop myself',
           'gift for mom', 'train schedule', 'jokes', 'shakespeare poems'],
}[LANG]


def doc(c, var):
    """Текст кейса: B — ровно как на сайте (build_case_search.doc_text); C и D — с чётными фразами."""
    return BS.doc_text(LANG, d, c, (phr.get(c[0]) or [])[0::2] if var in 'CD' else (), story=var in 'BD')


_m = []


def enc(texts, name):
    fp = os.path.join(a.cache, '%s-%s-%d.npy' % (LANG, name, len(texts)))
    if os.path.exists(fp):
        return np.load(fp)
    if not _m:
        from sentence_transformers import SentenceTransformer
        m = SentenceTransformer(BS.HF_MODEL, device='cpu')
        m.max_seq_length = 1024
        _m.append(m)
    t = time.time()
    v = _m[0].encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False, convert_to_numpy=True)
    np.save(fp, v)
    print('  векторы', name, len(texts), '%.0f с' % (time.time() - t), flush=True)
    return v


def rank_of(order, i):
    pos = np.where(order == i)[0]
    return pos[0] + 1 if len(pos) else math.inf


def report(name, ranks, lens=None):
    r = np.array(ranks, dtype=float)
    rr = np.where(np.isinf(r), 0, 1 / r)
    tail = ' | список p50 %d p90 %d' % (np.median(lens), np.percentile(lens, 90)) if lens is not None else ''
    print('%-30s MRR %.3f R@1 %.2f R@5 %.2f R@24 %.2f мимо %.2f%s' % (
        name, rr.mean(), (r <= 1).mean(), (r <= 5).mean(), (r <= 24).mean(), np.isinf(r).mean(), tail), flush=True)


QV = enc([q for q, _ in qs], 'q')
OV = enc(OFF, 'off')
S = {}
for var in sorted(set(a.vars + a.var)):
    DV = enc([doc(c, var) for c in cases], 'doc' + var)
    # как на сайте: int8 с масштабом на кейс
    sc = np.abs(DV).max(1, keepdims=True) / 127
    S[var] = QV @ (np.round(DV / sc).astype(np.int8).astype(np.float32) * sc).T
    s = S[var]
    report('смысл ' + var, [int((s[k] > s[k][i]).sum()) + 1 for k, (_, i) in enumerate(qs)])
    pos = np.array([s[k][i] for k, (_, i) in enumerate(qs)])
    print('   косинус своего: p10 %.3f p50 %.3f p90 %.3f | лучший p5 %.3f p10 %.3f p50 %.3f | все p50 %.3f p99 %.3f' % (
        np.percentile(pos, 10), np.median(pos), np.percentile(pos, 90), np.percentile(s.max(1), 5), np.percentile(s.max(1), 10),
        np.median(s.max(1)), np.median(s), np.percentile(s, 99)))
    O = OV @ DV.T
    print('   посторонние запросы, лучший кейс: p50 %.3f p90 %.3f max %.3f' % (
        np.median(O.max(1)), np.percentile(O.max(1), 90), O.max()))
    S['off' + var] = O

# ---- словарный поиск главной (index.html, cxIndex/score): основа, стоп-слова, поля и веса
RU_END = re.compile(r'(иями|ями|ами|ого|его|ому|ему|ыми|ими|ией|ают|яют|уют|ать|ять|ить|еть|уть|ешь|ет|ит|ют|ут|ат|ят|ла|ли|ло|ся|сь|ия|ие|ий|ый|ой|ая|яя|ое|ее|ые|ии|ов|ев|ей|ам|ям|ах|ях|ом|ем|ую|юю|а|я|о|е|ы|и|у|ю|ь)$')
STOP = set('и в на с по не для как что у из за к от о об мы наш нас мой мне это все при или но а the a an and to of in for on with my our we is are it at by be not no how'.split())


def words(s):
    out = []
    for w in re.sub(r'[^a-zа-я0-9+#]+', ' ', str(s or '').lower().replace('ё', 'е')).split():
        if w in STOP:
            continue
        if len(w) > 3:
            x = RU_END.sub('', w) if re.search('[а-я]', w) else re.sub(r'(ing|ed|es|s)$', '', w)
            w = x if len(x) >= 3 else w
        out.append(w)
    return out


def ws(s):
    return ' ' + ' '.join(words(s)) + ' '


IDX = []
for c in cases:
    sb = d['subs'].get(c[0].split('-')[0], ['', ''])
    f = fn.get(c[1], ['', '', ''])
    o = dict(t=ws(c[2]), c=ws(c[4]), n=ws(sb[0]), x=ws(sb[1]), g=ws(' '.join([f[1], f[2], ' '.join(c[9]), c[11]])), p=ws(' '.join([c[3], c[15]])),
             w=ws(c[6] + ' ' + c[7]), r=ws(' '.join([c[8], c[10], c[5]])), q=ws(' · '.join((phr.get(c[0]) or [])[0::2])))
    o['a'] = ''.join(o.values())
    o['h'] = ws(re.split(r'[,:;(]| [—–] ', c[4])[0])          # кто компания — для прибавки «свой бизнес» (OWN в sem.js)
    IDX.append(o)
N = len(IDX)


def lex(q, wq):
    qw = words(q)
    out = np.zeros(N)
    if not qw:
        return out
    W = {w: math.log(1 + N / (1 + sum(1 for o in IDX if ' ' + w in o['a']))) for w in set(qw)}
    for i, o in enumerate(IDX):
        s = hit = al = 0
        for w in qw:
            p, k = ' ' + w, W[w]
            al += k
            h = (4 if p in o['t'] else 0) + (5 if p in o['c'] else 0) + (1.5 if p in o['n'] else 0) + (0.7 if p in o['x'] else 0) + \
                (2 if p in o['g'] else 0) + (2 if p in o['p'] else 0) + (1.5 if p in o['w'] else 0) + (0.7 if p in o['r'] else 0) + (wq if p in o['q'] else 0)
            if h:
                hit += k
            s += h * k
        if wq and len(qw) > 1 and ' ' + ' '.join(qw) in o['q']:
            s += 4 * al                              # запрос целиком — фраза людей кейса (как на главной)
        out[i] = s * (0.4 + hit / al) if hit else 0
    if out.max() > 0:
        out[out < out.max() * 0.34] = 0
    return out


def own(q):
    """Доля запроса — слова о том, кто компания кейса (cxOwn на главной): свой бизнес выше чужого с тем же делом."""
    qw = words(q)
    W = {w: math.log(1 + N / (1 + sum(1 for o in IDX if ' ' + w in o['a']))) for w in set(qw)}
    al = sum(W[w] for w in qw) or 1
    return np.array([sum(W[w] for w in qw if ' ' + w in o['h']) / al for o in IDX])


print('\nсловарный поиск и смесь, вариант', a.var)
Sv = S[a.var]
LX = {}
for wq in (0, 1, 3):
    L = [lex(q, wq) for q, _ in qs]
    ranks, lens = [], []
    for k, (_, i) in enumerate(qs):
        idx = np.where(L[k] > 0)[0]
        order = idx[np.argsort(-L[k][idx], kind='stable')]
        ranks.append(rank_of(order, i))
        lens.append(len(order))
    report('слова, вес фраз %d' % wq, ranks, lens)
    LX[wq] = L
# запрос, слово в слово совпавший с фразой людей из поиска (чётная фраза): свой кейс должен быть первым
random.seed(11)
qi = [(random.choice((phr.get(c[0]) or [''])[0::2]), i) for i, c in enumerate(cases) if phr.get(c[0])]
for wq in (0, 1, 3):
    ranks = []
    for q, i in qi:
        l = lex(q, wq)
        idx = np.where(l > 0)[0]
        ranks.append(rank_of(idx[np.argsort(-l[idx], kind='stable')], i))
    report('слова, фраза из поиска, вес %d' % wq, ranks)
for delta in (0.08, 0.12, 0.16):
    for floor in (0.40, 0.45, 0.48, 0.50, 0.52):
        ranks, lens = [], []
        for k, (_, i) in enumerate(qs):
            s = Sv[k]
            idx = np.where(s >= max(floor, s.max() - delta))[0]
            order = idx[np.argsort(-s[idx])]
            ranks.append(rank_of(order, i))
            lens.append(len(order))
        report('смысл DELTA %.2f FLOOR %.2f' % (delta, floor), ranks, lens)
        print('   пусто %.3f мусор %.2f' % ((Sv.max(1) < floor).mean(), (S['off' + a.var].max(1) >= floor).mean()))
OW = [own(q) for q, _ in qs]
for wq, A, B, delta, floor in [(w, x, b, 0.1, f) for w in (0, 1, 3) for x in (0.1, 0.2, 0.3, 0.5, 1.0) for b in (0, 0.05, 0.1) for f in (0.48, 0.50)]:
    ranks, lens = [], []
    for k, (_, i) in enumerate(qs):
        s, l = Sv[k], LX[wq][k]
        inc = (s >= max(floor, s.max() - delta)) | (l > 0)
        f = s + A * l / (l.max() or 1) + B * OW[k]
        idx = np.where(inc)[0]
        order = idx[np.argsort(-f[idx])]
        ranks.append(rank_of(order, i))
        lens.append(len(order))
    report('смесь фразы %d LEX %.2f OWN %.2f DELTA %.2f FLOOR %.2f' % (wq, A, B, delta, floor), ranks, lens)

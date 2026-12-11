#!/usr/bin/env python3
"""Картинки кейсов (FR-SITE289): по одной на каждый из 1000 сценариев каталога — на титуле страницы кейса, в окне кейса на
главной и в превью ссылки (og:image).

Источник — репозиторий andre-ai-cases рядом, ветка claude/relaxed-meitner-m15wmv: reels/covers/scenarios/out/<id>.jpg
(2048 × 1152, без текста; человек справа, левые ~40 % кадра тёмные — место под заголовок; что на каждой — prompts.json там же).
Сайту исходник велик (≈216 КБ, вместе ≈216 МБ), поэтому здесь — 1600 × 900 JPEG q70, прогрессивный (≈100 КБ): один файл
и на обложку (ноутбук и телефон), и для превью в мессенджерах (WebP там понимают не везде).

Миниатюра для карточек поиска и лент похожих (FR-SITE290) — assets/cases/thumb/<id>.jpg, 640 × 360 (≈ 30 КБ): карточка шириной
до ~350 px, на экране с двойной плотностью — как раз; полная картинка на карточку (их в поиске десятки) — лишние мегабайты.

  python3 tools/build_case_images.py            # пересжать новые и изменившиеся → assets/cases/img/<id>.jpg и thumb/<id>.jpg (нужен Pillow)
  python3 tools/build_case_images.py --check    # у каждого сценария есть картинка; при andre-ai-cases рядом — и свежая

Отпечатки исходников — tools/cases/img.json: по ним видно, что картинку в andre-ai-cases переделали и её пора пересжать.
"""
import argparse, hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '..', 'andre-ai-cases')
SRC_DIR = os.path.join('reels', 'covers', 'scenarios', 'out')
OUT_DIR = os.path.join(ROOT, 'assets', 'cases', 'img')
THUMB_DIR = os.path.join(ROOT, 'assets', 'cases', 'thumb')
MANIFEST = os.path.join(ROOT, 'tools', 'cases', 'img.json')
W, H, Q = 1600, 900, 70
TW, TH, TQ = 640, 360, 72


def ids():
    d = json.load(open(os.path.join(ROOT, 'assets', 'cases', 'ru.json'), encoding='utf-8'))
    return [c[0] for c in d['cases']]


def out_path(cid):
    return os.path.join(OUT_DIR, cid + '.jpg')


def thumb_path(cid):
    return os.path.join(THUMB_DIR, cid + '.jpg')


def make_thumb(cid):
    from PIL import Image
    im = Image.open(out_path(cid)).convert('RGB').resize((TW, TH), Image.LANCZOS)
    tmp = thumb_path(cid) + '.tmp'
    im.save(tmp, 'JPEG', quality=TQ, optimize=True, progressive=True, subsampling=2)
    os.replace(tmp, thumb_path(cid))


def src_path(src, cid):
    return os.path.join(src, SRC_DIR, cid + '.jpg')


def sha(p):
    return hashlib.sha1(open(p, 'rb').read()).hexdigest()[:12]


def load_manifest():
    return json.load(open(MANIFEST, encoding='utf-8')) if os.path.exists(MANIFEST) else {}


def encode(src_file, dst_file):
    from PIL import Image
    im = Image.open(src_file).convert('RGB')
    w, h = im.size
    if abs(w * H - h * W) > w:   # не 16:9 — кадр по центру
        nw, nh = (round(h * W / H), h) if w * H > h * W else (w, round(w * H / W))
        im = im.crop(((w - nw) // 2, (h - nh) // 2, (w - nw) // 2 + nw, (h - nh) // 2 + nh))
    im = im.resize((W, H), Image.LANCZOS)
    tmp = dst_file + '.tmp'
    im.save(tmp, 'JPEG', quality=Q, optimize=True, progressive=True, subsampling=2)
    os.replace(tmp, dst_file)


def run(src, check=False):
    all_ids, man = ids(), load_manifest()
    have_src = os.path.isdir(os.path.join(src, SRC_DIR))
    problems, made = [], 0
    if not check:
        os.makedirs(OUT_DIR, exist_ok=True)
        os.makedirs(THUMB_DIR, exist_ok=True)
    for cid in all_ids:
        sp = src_path(src, cid)
        if have_src and os.path.exists(sp):
            h = sha(sp)
            fresh = man.get(cid) == h and os.path.exists(out_path(cid))
            if check:
                if not fresh:
                    problems.append('%s: картинка не пересжата (python3 tools/build_case_images.py)' % cid)
            elif not fresh:
                encode(sp, out_path(cid))
                make_thumb(cid)
                man[cid] = h
                made += 1
        elif not os.path.exists(out_path(cid)):
            problems.append('%s: нет картинки (andre-ai-cases %s)' % (cid, SRC_DIR + '/' + cid + '.jpg'))
        if os.path.exists(out_path(cid)) and not os.path.exists(thumb_path(cid)):
            if check:
                problems.append('%s: нет миниатюры (python3 tools/build_case_images.py)' % cid)
            else:
                make_thumb(cid)
    for d, what in ((OUT_DIR, 'картинка'), (THUMB_DIR, 'миниатюра')):
        extra = sorted(set(os.path.splitext(f)[0] for f in os.listdir(d) if f.endswith('.jpg')) - set(all_ids)) if os.path.isdir(d) else []
        problems += ['%s: %s без сценария' % (x, what) for x in extra]
    if not check:
        man = {k: man[k] for k in sorted(man) if k in set(all_ids)}
        with open(MANIFEST, 'w', encoding='utf-8') as f:
            json.dump(man, f, ensure_ascii=False, indent=0, sort_keys=True)
            f.write('\n')
    return problems, made, have_src


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=SRC)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    problems, made, have_src = run(a.src, a.check)
    if problems:
        print('\n'.join(problems[:20]) + ('\n… ещё %d' % (len(problems) - 20) if len(problems) > 20 else ''))
        sys.exit(1)
    n = len(ids())
    if a.check:
        print('CASE IMAGES OK — %d cases%s' % (n, '' if have_src else ' (без andre-ai-cases — без сравнения с исходниками)'))
    else:
        print('✓ %d case images → assets/cases/img/, thumb/ (пересжато %d)' % (n, made))


if __name__ == '__main__':
    main()

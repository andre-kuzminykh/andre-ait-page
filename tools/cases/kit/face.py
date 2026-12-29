# -*- coding: utf-8 -*-
"""Где лицо на картинке сценария — для титула кейса (FR-SITE352): на компьютере рамка почти квадратная, от широкого кадра видна половина,
и лицо должно попасть в неё целиком. Пишет tools/cases/face.json: {id: [середина x, середина y, ширина]} — доли кадра 16 : 9.

    pip install --target /tmp/cv "opencv-python-headless<5" && PYTHONPATH=/tmp/cv python3 tools/cases/kit/face.py [id …]

Без id — только те, кого в файле ещё нет. Ищет по миниатюрам assets/cases/thumb; лицо у всех снимков в одной зоне (x 47–81 %, y до 53 %),
поэтому дальше неё не смотрит — иначе «лица» находились на полках и экранах. Не нашёл — напишет: впишите три числа руками."""
import json
import os
import statistics
import sys

import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, IMG = os.path.join(ROOT, 'tools', 'cases', 'face.json'), os.path.join(ROOT, 'assets', 'cases', 'thumb')
W, H = 640, 360
NETS = ('haarcascade_frontalface_default.xml', 'haarcascade_frontalface_alt.xml', 'haarcascade_frontalface_alt2.xml')


def find(cid):
    im, got = cv2.imread(os.path.join(IMG, cid + '.jpg'), 0)[0:190, 300:520], []
    for g in (im, cv2.equalizeHist(im)):
        for n in NETS:
            for x, y, w, h in cv2.CascadeClassifier(cv2.data.haarcascades + n).detectMultiScale(g, 1.06, 3, minSize=(56, 56), maxSize=(150, 150)):
                c = ((300 + x + w / 2) / W, (y + h / 2) / H, w / W)
                if .53 < c[0] < .75 and .09 < c[1] < .33:
                    got.append(c)
    return [round(float(statistics.median(c[i] for c in got)), 3) for i in range(3)] if got else None


def main():
    data = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
    ids = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(IMG) if f.endswith('.jpg') and f[:-4] not in data)
    for cid in ids:
        f = find(cid)
        if f:
            data[cid] = f
        print(cid, f or 'лицо не найдено — впишите руками')
    json.dump(dict(sorted(data.items())), open(OUT, 'w', encoding='utf-8'), separators=(',', ':'))


if __name__ == '__main__':
    main()

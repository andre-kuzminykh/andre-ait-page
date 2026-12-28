# -*- coding: utf-8 -*-
"""Все тесты репозитория параллельно: около двух минут вместо восьми, упавший тест не останавливает остальные.

    PYTHONPATH=/tmp/pw python3 tools/qa/run_tests.py                          # всё
    PYTHONPATH=/tmp/pw python3 tools/qa/run_tests.py --only "faq|ai_os_tiers"   # по имени теста
    PYTHONPATH=/tmp/pw python3 tools/qa/run_tests.py --files test_site,test_pages

/tmp/pw — папка с Python-Playwright той же версии, что у предустановленного Chromium (HANDOFF-SITE.md, раздел 6). Без него
браузерные тесты пропускаются. Обычный запуск `python3 tests/test_site.py` остаётся главным — это лишь быстрый способ."""
import argparse
import importlib
import io
import itertools
import json
import multiprocessing as mp
import os
import re
import sys
import tempfile
import time
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TESTS = os.path.join(ROOT, "tests")
CACHE = os.path.join(tempfile.gettempdir(), "ait-test-times.json")   # самые долгие — первыми: иначе они остаются на конец
# пишет в privacy/ и terms/, пока соседи их читают: рядом с ними давал ложные падения — запускается один, до остальных
SOLO = ("test_legal_pages_are_built_from_the_generator",)
sys.path[:0] = [TESTS, ROOT]
os.chdir(ROOT)


def one(job):
    mod, name = job
    t0, out = time.time(), sys.stdout
    try:
        sys.stdout = io.StringIO()
        try:
            getattr(importlib.import_module(mod), name)()
            st, msg = "ok", ""
        except BaseException as e:   # SystemExit из сборщиков — тоже падение теста, а не всего прогона
            line = traceback.extract_tb(e.__traceback__)[-1].line or ""
            st = "skip" if type(e).__name__ == "Skip" else "FAIL"
            msg = "".join(traceback.format_exception_only(type(e), e)).strip()[:600] + " @ " + line[:200]
    finally:
        sys.stdout = out
    return mod, name, st, msg, time.time() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--files", default="", help="test_site,test_cases — только эти файлы")
    ap.add_argument("--only", default="", help="регулярное выражение по имени теста")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    jobs = []
    for f in sorted(os.listdir(TESTS)):
        mod = f[:-3]
        if not re.match(r"test_\w+\.py$", f) or (a.files and mod not in a.files.split(",")):
            continue
        src = open(os.path.join(TESTS, f), encoding="utf-8").read()
        jobs += [(mod, n) for n in re.findall(r"^def (test_\w+)\(\s*\)", src, re.M) if not a.only or re.search(a.only, n)]
    times = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    jobs.sort(key=lambda j: -times.get(".".join(j), 20 if "render" in j[1] else 0.5))
    solo, rest = [j for j in jobs if j[1] in SOLO], [j for j in jobs if j[1] not in SOLO]
    t0, n = time.time(), {"ok": 0, "skip": 0, "FAIL": 0}
    with mp.get_context("spawn").Pool(a.jobs) as pool:
        for mod, name, st, msg, dt in itertools.chain((pool.apply(one, (j,)) for j in solo), pool.imap_unordered(one, rest)):
            n[st] += 1
            times[mod + "." + name] = round(dt, 2)
            if st != "ok":
                print(st, mod + "." + name, "%.0f c" % dt, msg.replace("\n", " | "), flush=True)
    json.dump(times, open(CACHE, "w"))
    print("ИТОГО: прошло %(ok)d, пропущено %(skip)d, упало %(FAIL)d" % n, "за %.0f c" % (time.time() - t0))
    sys.exit(1 if n["FAIL"] else 0)


if __name__ == "__main__":
    main()

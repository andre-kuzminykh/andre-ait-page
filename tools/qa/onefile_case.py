# -*- coding: utf-8 -*-
"""Страница кейса нового вида (FR-SITE351) одним HTML-файлом, оба языка — показать владельцу до выкладки (29.12: «покажешь мне, как этот кейс
в итоге сделал, HTML»).

    python3 tools/qa/onefile_case.py md18-02 /tmp/case.html

Внутри — та же страница из cases/, её стили и скрипт, шрифт, значки и картинки. Открывается двойным щелчком и без интернета; язык
переключается в шапке. Отличия от сайта: остальные кейсы открываются на действующем сайте, поиск берёт список оттуда же и ищет по словам.
Нужен доступ к Google Fonts. Готовый файл в репозиторий не кладём."""
import json
import os
import re
import sys
import tempfile

import onefile as O

SHELL = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>%s</title>
<link rel="icon" type="image/png" href="%s">
<style>html,body{margin:0;height:100%%;background:#050505;overflow:hidden}iframe{position:fixed;inset:0;width:100%%;height:100%%;border:0;background:#050505}</style>
</head>
<body>
<script type="application/json" id="files">%s</script>
<script type="application/json" id="docs">%s</script>
<script>
/* страница кейса одним файлом (tools/qa/onefile_case.py): оба языка и картинки — здесь же */
var F = JSON.parse(document.getElementById('files').textContent), D = JSON.parse(document.getElementById('docs').textContent);
function show(l) {
  var old = document.querySelector('iframe'), f = document.createElement('iframe');
  f.title = document.title; f.srcdoc = D[l].replace(/@@([\\w./-]+)@@/g, function (m, k) { return F[k] || m; });
  if (old) old.remove(); document.body.appendChild(f); document.documentElement.lang = l;
}
addEventListener('message', function (e) { if (e.data && D[e.data.one]) show(e.data.one); });
show('ru');
</script>
</body>
</html>
"""
CLICK = """<script>
document.addEventListener('click', function (e) {
  var a = e.target.closest('a[href]'); if (!a) return;
  if (a.dataset.one) { e.preventDefault(); parent.postMessage({ one: a.dataset.one }, '*'); }
  else if (/^https?:/.test(a.getAttribute('href'))) { a.target = '_blank'; a.rel = 'noopener'; }
}, true);
</script>
"""


def doc(lang, cid, files):
    s = O.read('cases/%s%s/index.html' % ('ru/' if lang == 'ru' else '', cid))

    def pic(p):
        files[p] = O.uri(p, 'image/png' if p.endswith('.png') else 'image/jpeg')
        return '@@%s@@' % p
    s = re.sub(r'<noscript>.*?</noscript>\n?', '', s, flags=re.S)
    s = re.sub(r'<link [^>]*>\n?', '', s)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', s, flags=re.S)
    s = O.swap(s, '</head>', '<style>@@font@@</style>\n<style>@@icons@@</style>\n<style>@@css@@</style>\n</head>')
    s = re.sub(r'src="/(assets/[\w./-]+\.(?:jpg|png))"', lambda m: 'src="%s"' % pic(m.group(1)), s)
    # язык — в этом же файле; остальные ссылки — на действующий сайт
    s = re.sub(r'<a href="/cases/(?:ru/)?%s/" hreflang="(\w\w)"' % re.escape(cid), r'<a href="#" data-one="\1"', s)
    s = s.replace('href="/', 'href="%s/' % O.SITE)
    js = O.read('cases/cases.js')
    js = O.swap(js, "fetch(base + 'search.json')", "fetch('%s' + base + 'search.json')" % O.SITE)
    js = O.swap(js, "a.href = base +", "a.href = '%s' + base +" % O.SITE)
    js = O.swap(js, "'<img src=\"/assets/cases/thumb/'", "'<img src=\"%s/assets/cases/thumb/'" % O.SITE)
    js = O.swap(js, "s.src = '/assets/cases/sem.js'", "s.src = 'data:text/javascript,'")
    s = O.swap(s, '<script src="/cases/story/page.js"></script>', '<script>%s</script>' % O.read('cases/story/page.js'))
    s = O.swap(s, '<script src="/cases/cases.js" defer></script>', '<script>%s</script>\n%s' % (js, CLICK))
    left = [y for x in re.findall(r"""(?:src|href)=["'](/[^"']*)|url\(["']?(/[^)"']*)""", s) for y in x if y]
    assert not left, 'остались пути своего домена: %s' % sorted(set(left))[:5]
    return s


def build(cid):
    icons = re.sub(r'@font-face\{[^}]*Brands[^}]*\}', '', O.icons())   # логотипов соцсетей на странице кейса нет
    files = {'font': O.fonts(), 'icons': icons, 'css': O.read('cases/story/page.css')}
    docs = {lang: doc(lang, cid, files) for lang in ('ru', 'en')}
    title = re.search(r'<title>(.*?)</title>', docs['ru']).group(1)
    pack = lambda x: json.dumps(x, ensure_ascii=False).replace('</', '<\\/').replace('<!--', '<\\u0021--')  # noqa: E731
    return SHELL % (title, O.uri('favicon-32x32.png', 'image/png'), pack(files), pack(docs))


if __name__ == '__main__':
    case = sys.argv[1] if len(sys.argv) > 1 else 'md18-02'
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(tempfile.gettempdir(), 'case-%s.html' % case)
    html = build(case)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(html)
    print('%s — %.1f МБ' % (dst, os.path.getsize(dst) / 1e6))

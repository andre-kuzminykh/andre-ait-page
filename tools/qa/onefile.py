# -*- coding: utf-8 -*-
"""Главная одним HTML-файлом — посмотреть до выкладки, без сервера (владелец 24.12, к версии «за один платёж»: «где хтмл дай мне»).

    python3 tools/qa/onefile.py /tmp/andre-technology.html

Это та же index.html, а внутри — всё, что она берёт со своего домена: шрифт, значки, логотип, портрет, ролики на обоих языках, список
кейсов, «Условия» и «Политика». Открывается двойным щелчком и без интернета. Отличия от сайта:
- ролики пережаты (оригиналы — 31 МБ, файл вышел бы за 40);
- картинки в поиске и страницы кейсов — с действующего сайта, без сети карточки там остаются с одними заголовками;
- форма «Написать» не отправляет: ретранслятор принимает заявки только со страниц сайта (tools/contact-relay, ALLOWED_ORIGINS);
- язык по умолчанию — русский: файл смотрит владелец.
Нужны ffmpeg и доступ к Google Fonts. Готовый файл в репозиторий не кладём."""
import base64
import concurrent.futures
import os
import re
import subprocess
import sys
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://andre.technology"
FONT_CSS = "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700;800&display=swap"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"  # без него — ttf вместо woff2
CACHE = os.path.join(tempfile.gettempdir(), "ait-onefile")


def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def b64(raw):
    return base64.b64encode(raw).decode()


def uri(p, mime):
    return "data:%s;base64,%s" % (mime, b64(open(os.path.join(ROOT, p), "rb").read()))


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read()


def swap(s, a, b, n=1):
    """Замена с проверкой: главная изменилась — падаем здесь, а не отдаём владельцу страницу без роликов."""
    assert s.count(a) == n, "ждали %d раз, нашли %d: %s" % (n, s.count(a), a[:120])
    return s.replace(a, b)


def fonts():
    css, out, seen = get(FONT_CSS).decode(), [], set()
    for name, block in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", css, re.S):
        url = re.search(r"url\((https://[^)]+)\)", block).group(1)
        if name not in ("cyrillic-ext", "cyrillic", "latin-ext", "latin") or url in seen:
            continue   # файл один на все пять насыщенностей (вариативный) — повторять его пять раз незачем
        seen.add(url)
        out.append("@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:400 800;font-display:block;src:url(data:font/woff2;base64,%s) "
                   "format('woff2');unicode-range:%s}" % (b64(get(url)), re.search(r"unicode-range: ([^;]+);", block).group(1)))
    assert len(out) == 4, "Google Fonts отдал не то, что ждали: %d" % len(out)
    return "".join(out)


def icons():
    css = read("assets/fa/css/all.min.css")
    css = re.sub(r"@font-face\{[^}]*\}", lambda m: m.group(0) if "Font Awesome 6" in m.group(0) else "", css)   # семейства v4 и v5 не нужны
    css = re.sub(r"url\(\.\./webfonts/([\w-]+\.woff2)\)", lambda m: "url(%s)" % uri("assets/fa/webfonts/" + m.group(1), "font/woff2"), css)
    css = re.sub(r",\s*url\(\.\./webfonts/[\w-]+\.ttf\)\s*format\([^)]*\)", "", css)
    assert "../webfonts" not in css, "в значках осталась ссылка на файл"
    return css


def clip(p):
    """Экраны во всё лицо (первый и финал) — 720 px, кружки — 480: кружок на экране не больше 325 px."""
    src, out = os.path.join(ROOT, p.lstrip("/")), os.path.join(CACHE, p.strip("/").replace("/", "_"))
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        big = re.search(r"/(01-hero|10-start)\.mp4$", p)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "scale=%d:-2:flags=lanczos" % (720 if big else 480), "-c:v", "libx264", "-preset", "slow",
                        "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "72k", "-ac", "1", "-movflags", "+faststart", "-map_metadata", "-1", out],
                       check=True)
    return open(out, "rb").read()


# «Условия» и «Политика» — новые, из этой же ветки: на действующем сайте пока прежние. Открываются поверх страницы, логотип возвращает
ONE = """<script>
/* страница одним файлом (tools/qa/onefile.py): ролики, список кейсов и юридические страницы лежат здесь же */
window.ONE = {
  bytes: function (id) { var s = atob(document.getElementById(id).textContent.trim()), a = new Uint8Array(s.length), i; for (i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a; },
  clip: function (id) { var u = URL.createObjectURL(new Blob([ONE.bytes(id)], { type: 'video/mp4' })); document.getElementById(id).remove(); return u; },
  list: function (L) { return Promise.resolve({ ok: true, json: function () { return JSON.parse(new TextDecoder().decode(ONE.bytes('c-' + L))); } }); },
  doc: function (href) {
    var m = href.match(/^\\/(terms|privacy)\\/(ru\\/)?(?:#([\\w-]+))?$/), box = document.getElementById('one-doc'), vs = document.querySelectorAll('.head video');
    if (!m) { if (box) { box.remove(); vs.forEach(function (v) { if (v._one) { v._one = 0; v.play().catch(function () {}); } }); } return; }
    if (!box) {
      vs.forEach(function (v) { if (!v.paused) { v._one = 1; v.pause(); } });
      box = document.createElement('iframe'); box.id = 'one-doc'; box.title = 'Andre AI Technologies';
      box.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;border:0;z-index:99999;background:#050505'; document.body.appendChild(box);
    }
    box.srcdoc = new TextDecoder().decode(ONE.bytes('d-' + m[1] + (m[2] ? '-ru' : '-en'))).replace('</head>', function () { return '<style>' + document.getElementById('one-font').textContent + '</style></head>'; })
      .replace('ONE_HASH', m[3] || '');
  }
};
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[href]'), h = a ? a.getAttribute('href') : '';
  if (/^\\/(terms|privacy)\\//.test(h)) { e.preventDefault(); e.stopPropagation(); ONE.doc(h); }
  else if (h.indexOf('https://andre.technology/') === 0) { a.target = '_blank'; a.rel = 'noopener'; }
}, true);
window.addEventListener('message', function (e) { if (e.data && typeof e.data.one === 'string') ONE.doc(e.data.one); });
/* «Условия» открыты поверх окна «Узнать больше» — Esc закрывает их, а не окно под ними */
document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && document.getElementById('one-doc')) { e.preventDefault(); e.stopImmediatePropagation(); ONE.doc('/'); } }, true);
</script>
"""
DOC = """<script>
document.addEventListener('click', function (e) { var a = e.target.closest('a[href]'), h = a ? a.getAttribute('href') : ''; if (h.charAt(0) === '/') { e.preventDefault(); parent.postMessage({ one: h }, '*'); } });
document.addEventListener('keydown', function (e) { if (e.key === 'Escape') parent.postMessage({ one: '/' }, '*'); });
document.fonts.ready.then(function () { var t = document.getElementById('ONE_HASH'); if (t) t.scrollIntoView(); });
</script>
</body>"""


def legal(p):
    s = re.sub(r"<link [^>]*(?:rel=\"(?:preconnect|icon|apple-touch-icon|manifest|canonical|alternate)\"|fonts\.googleapis\.com)[^>]*>\n?", "", read(p))
    s = s.replace('src="/assets/ait-logo.png"', 'src="%s"' % uri("assets/ait-logo.png", "image/png"))
    assert "<link" not in s and 'src="/' not in s and "url(/" not in s, p + ": осталась ссылка на файл сайта"
    return swap(s, "</body>", DOC)


def build():
    os.makedirs(CACHE, exist_ok=True)
    s = read("index.html")
    clips = sorted(set(re.findall(r'"(/assets/heads/(?:ru|en)/[\w-]+\.mp4)"', s)))
    assert len(clips) == 20, "роликов %d, ждали 20" % len(clips)
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        media = dict(zip(clips, ex.map(clip, clips)))
    vid = {p: "v-" + p.split("/")[3] + "-" + os.path.basename(p)[:-4] for p in clips}
    parts = ['<script type="text/plain" id="%s">%s</script>' % (vid[p], b64(media[p])) for p in clips]
    parts += ['<script type="text/plain" id="c-%s">%s</script>' % (L, b64(open(os.path.join(ROOT, f), "rb").read()))
              for L, f in (("ru", "cases/ru/search.json"), ("en", "cases/search.json"))]
    parts += ['<script type="text/plain" id="d-%s">%s</script>' % (k, b64(legal(f).encode()))
              for k, f in (("terms-ru", "terms/ru/index.html"), ("terms-en", "terms/index.html"), ("privacy-ru", "privacy/ru/index.html"), ("privacy-en", "privacy/index.html"))]

    # голова: шрифт и значки — внутри, лишние ссылки — долой; поисковикам этот файл не нужен
    s = re.sub(r'<link rel="(?:preload|icon|apple-touch-icon|manifest|preconnect)"[^>]*>\n', "", s)
    s = re.sub(r'<noscript>\s*<link href="https://fonts.*?</noscript>\n', "", s, flags=re.S)
    s = re.sub(r'<link [^>]*(?:fonts\.googleapis\.com|/assets/fa/css/all\.min\.css)[^>]*>\n', "", s)
    s = swap(s, "<!-- page:meta:end -->\n", '<!-- page:meta:end -->\n<link rel="icon" type="image/png" href="%s">\n<style id="one-font">%s</style>\n<style>%s</style>\n'
             % (uri("favicon-32x32.png", "image/png"), fonts(), icons()))
    s = swap(s, 'content="index, follow, max-image-preview:large"', 'content="noindex"')
    s = swap(s, ", viewport-fit=cover", "")
    s = swap(s, "((navigator.language || '').toLowerCase().indexOf('ru') === 0 ? 'ru' : 'en')", "'ru'")

    # портрет в файле один раз — переменной: он и фон лица, и кружок в окне методологии; роликам его передаёт строка скрипта ниже
    s = swap(s, "<style id=\"one-font\">", '<style>:root{--one-face:url("%s")}</style>\n<style id="one-font">' % uri("andre_ai.jpg", "image/jpeg"))
    s = swap(s, 'url("/andre_ai.jpg")', "var(--one-face)")
    s = swap(s, "url(/andre_ai.jpg)", "var(--one-face)")
    s = swap(s, 'poster="/andre_ai.jpg"', "data-one-poster", 2)
    s = swap(s, 'src="/assets/ait-logo.png"', 'src="%s"' % uri("assets/ait-logo.png", "image/png"), 2)   # шапка и обложка книги в окне плейбука

    # ролики и список кейсов — из файла; картинки и страницы кейсов, полная база — с действующего сайта
    for p in clips:
        s = swap(s, '"%s"' % p, 'ONE.clip("%s")' % vid[p])
    s = swap(s, "fetch('/cases/' + (L === 'ru' ? 'ru/' : '') + 'search.json')", "ONE.list(L)")
    s = swap(s, "fetch('/assets/cases/' + L + '.json')", "fetch('%s/assets/cases/' + L + '.json')" % SITE)
    s = swap(s, "if (window.caseSem) return ok(window.caseSem);\n", "return no(new Error('one'));   /* в одном файле ищем по словам */\n")
    s = swap(s, "'<img src=\"/assets/cases/thumb/'", "'<img onerror=\"this.style.visibility=\\'hidden\\'\" src=\"%s/assets/cases/thumb/'" % SITE)
    # снимки двух лент на экране кейсов (FR-SITE374) — внутри: их видит каждый, и без интернета экран не пустой
    s, n = re.subn(r'data-src="/(assets/cases/thumb/[\w-]+\.jpg)"', lambda m: 'data-src="%s"' % uri(m[1], "image/jpeg"), s)
    assert n == 25, "снимков в лентах %d, ждали 25" % n
    s = swap(s, "return '/cases/' + ", "return '%s/cases/' + " % SITE)
    s = re.sub(r'((?:href|data-href-ru|data-href-en)=")/cases/', r"\1%s/cases/" % SITE, s)
    s = re.sub(r"(['\"])/assets/(Andre_AIT_video_compressed(?:_ru)?\.mp4)", r"\1%s/assets/\2" % SITE, s)

    i = s.rindex("<script>", 0, s.index("/* heads:start */"))
    js = ("<script>document.querySelectorAll('[data-one-poster]').forEach(function (v) { "
          "v.poster = getComputedStyle(document.getElementById('head')).backgroundImage.slice(5, -2); });</script>\n")
    s = s[:i] + "\n".join(parts) + "\n" + js + ONE + s[i:]
    code = re.sub(r'<script type="text/plain".*?</script>', "", s, flags=re.S)
    left = re.findall(r"""(?:src|href|poster)=["'](/[^"']*)|url\(["']?(/[^)"']*)|fetch\('(/[^']*)|\.src = '(/[^']*)""", code)
    left = [y for x in left for y in x if y and not re.match(r"/(terms|privacy)/", y) and y != "/assets/cases/sem.js"]
    assert not left, "остались пути своего домена: %s" % sorted(set(left))[:5]
    return s


if __name__ == "__main__":
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "andre-technology.html")
    html = build()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(html)
    print("%s — %.1f МБ" % (dst, os.path.getsize(dst) / 1e6))

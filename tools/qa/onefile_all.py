# -*- coding: utf-8 -*-
"""Весь новый сайт одним HTML-файлом — посмотреть до выкладки (владелец 30.12: «как мне все посмотреть? хтмл дашь?»).

    python3 tools/qa/onefile_all.py /tmp/andre-technology-all.html

В onefile.py одна главная: кейс оттуда открывался на действующем сайте, то есть прежний, а «Обо мне» и ИИ-стратегии не было вовсе. Здесь
внутри всё из этой ветки, на двух языках: главная, 1000 кейсов и их оглавление, ИИ-стратегия, «Обо мне», «Условия», «Политика». Файл открывается
списком «Что посмотреть», каждая страница — поверх главной; назад к списку — язычок у левого края или «назад» браузера.
Отличия от сайта — как у onefile.py, и ещё:
- картинки кейсов и ролики «Обо мне» и ИИ-стратегии — с действующего сайта (там те же самые файлы), без сети их нет;
- поиск кейсов — по словам и фразам людей, без вектора: воркер отвечает только страницам сайта.
Страницы лежат сжатыми (gzip, по 50 кейсов в куске) и распаковываются в браузере: 44 МБ кейсов занимают шесть. Готовый файл в репозиторий не кладём."""
import base64
import glob
import gzip
import json
import os
import re
import sys
import tempfile

import onefile as O

N = 50   # кейсов в куске: больше — плотнее сжатие, но дольше распаковка на телефоне
KINDS = ("about", "ai-strategy")

# в каждой странице поверх главной: ссылки сайта — просьба к главной открыть страницу, данные — тоже у неё
CHILD = """<script>
/* страница внутри одного файла (tools/qa/onefile_all.py) */
window.ONE_GET = function (k) { return new Promise(function (ok) { var id = Math.random(); window.addEventListener('message', function f(e) {
  if (e.data && e.data.oneId === id) { window.removeEventListener('message', f); ok(e.data.v); } }); parent.postMessage({ oneGet: k, oneId: id }, '*'); }); };
/* после обработчиков самой страницы: лупа — тоже ссылка, её нажатие страница забирает себе */
window.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[href]'), h = a ? a.getAttribute('href') : ''; if (!a || e.defaultPrevented) return;
  if (h.indexOf('https://andre.technology/') === 0) h = h.slice(24);
  if (h.charAt(0) === '/') { e.preventDefault(); parent.postMessage({ one: h }, '*'); }
  else if (h.charAt(0) === '#') { e.preventDefault(); var t = document.getElementById(h.slice(1)); if (t) t.scrollIntoView({ behavior: 'smooth' }); }
  else if (/^https?:/.test(h)) { a.target = '_blank'; a.rel = 'noopener'; }
});
</script>
"""

LIST = """<style>
#one-start{position:fixed;inset:0;z-index:99990;overflow:auto;background:#050505;color:#fff;font-family:'JetBrains Mono',monospace;display:grid;place-items:center;padding:28px 22px;box-sizing:border-box}
#one-start[hidden]{display:none}
#one-start>div{width:min(430px,100%)}
#one-start h1{margin:0 0 20px;font-size:23px;line-height:1.25;font-weight:800;letter-spacing:0}
#one-start button{display:flex;width:100%;align-items:center;justify-content:space-between;gap:14px;min-height:56px;padding:0 2px;border:0;border-top:1px solid rgba(255,255,255,.14);background:none;color:#fff;
  font:600 16px/1.3 'JetBrains Mono',monospace;text-align:left;cursor:pointer}
#one-start button i{color:#9d6bff;font-size:14px}
#one-start button:hover i{color:#F97316}
#one-start .ol{display:flex;gap:18px;margin:0 0 26px}
#one-start .ol button{width:auto;min-height:44px;border:0;padding:0;font-size:14px;color:#8b93a3}
#one-start .ol button.on{color:#fff;box-shadow:inset 0 -2px #8854F3}
#one-tab{position:fixed;left:0;top:50%;z-index:99995;width:16px;height:64px;margin-top:-32px;padding:0;border:0;border-radius:0 9px 9px 0;background:rgba(136,84,243,.85);color:#fff;font:700 13px/64px monospace;cursor:pointer}
#one-tab::before{content:"";position:absolute;inset:-8px -14px -8px 0}
</style>
<div id="one-start" role="dialog" aria-label="Что посмотреть"><div>
  <div class="ol"><button type="button" data-ol="ru" class="on">Русский</button><button type="button" data-ol="en">English</button></div>
  <h1>Что посмотреть</h1>
  <button type="button" data-op="home">Главная<i class="fa-solid fa-arrow-right"></i></button>
  <button type="button" data-op="/cases/@m09-01/">Кейс: стоматология<i class="fa-solid fa-arrow-right"></i></button>
  <button type="button" data-op="/cases/@">Все 1000 кейсов<i class="fa-solid fa-arrow-right"></i></button>
  <button type="button" data-op="/ai-strategy/@">ИИ-стратегия<i class="fa-solid fa-arrow-right"></i></button>
  <button type="button" data-op="/about/@">Обо мне<i class="fa-solid fa-arrow-right"></i></button>
  <button type="button" data-op="/terms/@">Условия<i class="fa-solid fa-arrow-right"></i></button>
  <button type="button" data-op="/privacy/@">Политика<i class="fa-solid fa-arrow-right"></i></button>
</div></div>
<button type="button" id="one-tab" aria-label="К списку «Что посмотреть»" title="К списку" hidden>&#8249;</button>
"""

ROUTER = """<script>
/* весь сайт одним файлом (tools/qa/onefile_all.py): список «Что посмотреть» и страницы поверх главной */
(function () {
  var W = JSON.parse(document.getElementById('one-where').textContent), $ = function (id) { return document.getElementById(id); }, list = $('one-start'), tab = $('one-tab'), L = 'ru', at = 0;
  var F = { font: function () { return $('one-font').textContent; }, icons: function () { return $('one-icons').textContent; }, face: function () { return getComputedStyle(document.documentElement).getPropertyValue('--one-face').trim().slice(5, -2); } };
  function text(id) {
    if (!window.DecompressionStream) return Promise.reject(new Error('Браузер старый: откройте файл в свежем Chrome или Safari'));
    return new Response(new Blob([ONE.bytes(id)]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
  }
  var J = {}; ONE.json = function (k) { return J[k] || (J[k] = text('j-' + k).then(JSON.parse)); };
  var P = null, parts = function () { return P || (P = text('p-parts').then(JSON.parse)); };
  function close() { var b = $('one-doc'); if (!b) return; b.remove(); document.querySelectorAll('.head video').forEach(function (v) { if (v._one) { v._one = 0; v.play().catch(function () {}); } }); }
  function home(q) {
    close(); list.hidden = true; tab.hidden = false;
    var l = /[?&]lang=(ru|en)/.exec(q || ''), h = /#([\\w-]+)/.exec(q || ''), b = document.querySelector('.lang-m [data-lang="' + (l ? l[1] : L) + '"]');
    L = l ? l[1] : L; if (b && document.documentElement.lang !== L) b.click();
    if (h) location.hash = h[1];
  }
  /* true — страница наша */
  function show(url, back) {
    var u = String(url).replace(/^https:\\/\\/andre\\.technology/, '');
    if (/^\\/(?:[?#]|$)/.test(u)) { if (!back) push(''); home(u); return true; }
    var m = /^\\/(cases|about|ai-strategy|terms|privacy)\\/(ru\\/)?(?:([a-z]+\\d+-\\d+)\\/)?(?:\\?[^#]*)?(?:#([\\w-]+))?$/.exec(u); if (!m) return false;
    var l = m[2] ? 'ru' : 'en', n = ++at, get;
    if (m[1] === 'terms' || m[1] === 'privacy') get = Promise.resolve(new TextDecoder().decode(ONE.bytes('d-' + m[1] + '-' + l)).replace('</head>', function () { return '<style>' + F.font() + '</style></head>'; }).replace('ONE_HASH', m[4] || ''));
    else if (m[3]) { if (!(m[3] in W)) return false; get = text('k-' + l + '-' + Math.floor(W[m[3]] / %(n)d)).then(function (t) { return t.split('\\x01')[W[m[3]] %% %(n)d]; }); }
    else get = text('p-' + m[1] + '-' + l);
    Promise.all([get, parts()]).then(function (r) {
      if (n !== at) return;
      var s = r[0].replace(/@@([\\w.-]+)@@/g, function (x, k) { return F[k] ? F[k]() : k in r[1] ? r[1][k] : x; }), f = document.createElement('iframe'), old = $('one-doc');
      if (!old) document.querySelectorAll('.head video').forEach(function (v) { if (!v.paused) { v._one = 1; v.pause(); } });
      f.id = 'one-doc'; f.title = 'Andre AI Technologies'; f.allow = 'autoplay'; f.style.cssText = 'position:fixed;inset:0;width:100%%;height:100%%;border:0;z-index:99980;background:#050505'; f.srcdoc = s;
      if (old) old.remove(); document.body.appendChild(f); list.hidden = true; tab.hidden = false; L = l;
      if (!back) push(u);
    }).catch(function (e) { alert(e.message); });
    return true;
  }
  function push(u) { try { history.pushState({ oneU: u }, ''); } catch (e) {} }
  function start() { at++; close(); tab.hidden = true; list.hidden = false; marks(); }
  function marks() { list.querySelectorAll('[data-ol]').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-ol') === L); }); }
  ONE.doc = function (h) { if (!h || h === '/') { close(); return; } show(h); };
  list.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.ol) { L = b.dataset.ol; marks(); return; }
    if (b.dataset.op === 'home') { push(''); home(''); } else show(b.dataset.op.replace('@', L === 'ru' ? 'ru/' : ''));
  });
  tab.addEventListener('click', function () { try { history.pushState({ oneS: 1 }, ''); } catch (e) {} start(); });
  /* раньше обработчика onefile.py: он отправлял кейсы на действующий сайт */
  window.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]'); if (!a || !/^(https:\\/\\/andre\\.technology)?\\//.test(a.getAttribute('href'))) return;
    if (show(a.getAttribute('href'))) { e.preventDefault(); e.stopPropagation(); }
  }, true);
  window.addEventListener('message', function (e) {
    var d = e.data || {}; if (typeof d.one === 'string') { if (!show(d.one)) window.open(/^\\//.test(d.one) ? 'https://andre.technology' + d.one : d.one, '_blank'); }
    if (typeof d.oneGet === 'string') ONE.json(d.oneGet).then(function (v) { e.source.postMessage({ oneId: d.oneId, v: v }, '*'); });
  });
  window.addEventListener('popstate', function (e) {
    var s = e.state || {}; if (s.oneS || !e.state && !list.hidden) return start();
    if (s.oneU) show(s.oneU, true); else if ('oneU' in s) home(''); else if ($('one-doc')) home(''); else if (!location.hash) start();
  });
  list.hidden = false;
})();
</script>
"""


def z(raw):
    return base64.b64encode(gzip.compress(raw if isinstance(raw, bytes) else raw.encode(), 9, mtime=0)).decode()


def blob(name, raw):
    return '<script type="text/plain" id="%s">%s</script>' % (name, z(raw))


def clean(s):
    """Голова страницы: ссылки на файлы, разметка для поисковиков — долой, шрифт, значки и скрипт переходов — свои."""
    s = re.sub(r"<noscript>.*?</noscript>\n?", "", s, flags=re.S)
    s = re.sub(r"<link [^>]*>\n?", "", s)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", s, flags=re.S)
    s = re.sub(r'<meta (?:property|name)="(?:og|twitter|robots|description)[^>]*>\n?', "", s)
    s = s.replace('src="/assets/ait-logo.png"', 'src="@@logo@@"')
    return s.replace('src="/assets/cases/', 'src="%s/assets/cases/' % O.SITE)


def check(s, what):
    code = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    left = [y for x in re.findall(r"""(?:src|poster)=["'](/[^"']*)|url\(["']?(/[^)"']*)|fetch\('(/[^']*)|\.src = '(/[^']*)|["'](/assets/(?!heads/)[\w./-]+\.\w+)["']""", code) for y in x if y]
    assert not left, "%s: остались пути своего домена: %s" % (what, sorted(set(left))[:5])
    return s


def case(s, css):
    s = O.swap(clean(s), "</head>", "<style>@@font@@</style>\n<style>@@icons@@</style>\n<style>@@%s@@</style>\n@@child@@</head>" % css)
    s = s.replace('<script src="/cases/story/page.js"></script>', "<script>@@page.js@@</script>")
    return O.swap(s, '<script src="/cases/cases.js" defer></script>', "<script>@@sem.js@@</script>\n<script>@@cases.js@@</script>")


def sem():
    """Поиск кейсов: фразы — из файла, вектор — никогда (воркер принимает только страницы сайта)."""
    s = O.read("assets/cases/sem.js")
    return O.swap(s, "return fetch(u).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return buf ? r.arrayBuffer() : r.json(); });",
                  "var m = /\\/(q-(?:ru|en))\\.json$/.exec(u); return m ? (window.ONE_GET || ONE.json)(m[1]) : Promise.reject(new Error('one'));")


def engine(rel):
    """«Обо мне» и ИИ-стратегия: движок главной, поэтому и подмены те же, что в onefile.build()."""
    s = clean(O.read(rel))
    s = O.swap(s, "</head>", "<style>@@font@@</style>\n<style>@@icons@@</style>\n@@child@@<script>@@sem.js@@</script>\n</head>")
    s = s.replace('url("/andre_ai.jpg")', 'url("@@face@@")').replace('poster="/andre_ai.jpg"', 'poster="@@face@@"')
    s = re.sub(r"(['\"])/assets/(\w+\.mp4)", r"\1%s/assets/\2" % O.SITE, s)   # ролик «Обо мне» и свой ролик ИИ-стратегии
    s = O.swap(s, "location.href = PAGE.paths[lang] + location.search.replace(/[?&]lang=(ru|en)\\b/, '') + location.hash; return;", "parent.postMessage({ one: PAGE.paths[lang] }, '*'); return;")
    s = O.swap(s, "fetch('/cases/' + (L === 'ru' ? 'ru/' : '') + 'search.json').then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })", "ONE_GET('list-' + L)")
    s = O.swap(s, "fetch('/assets/cases/' + L + '.json').then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })", "ONE_GET('full-' + L)")
    s = O.swap(s, "s.src = '/assets/cases/sem.js'", "s.src = 'data:text/javascript,'")
    s = re.sub(r"\['https://telegram\.org/js/telegram-web-app\.js', '/assets/tg-miniapp\.js'\]", "[]", s)   # мини-апп Telegram здесь не нужен
    return check(s, rel)


def build():
    s = O.build()
    # главная: поиск — с фразами людей, полные данные кейсов — свои, а не прежние с действующего сайта
    s = O.swap(s, "return no(new Error('one'));   /* в одном файле ищем по словам */\n", "if (window.caseSem) return ok(window.caseSem);\n")
    s = O.swap(s, "fetch('%s/assets/cases/' + L + '.json').then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })" % O.SITE, "ONE.json('full-' + L)")
    s = O.swap(s, "</style>\n<style>/*!", "</style>\n<style id=\"one-icons\">/*!")
    ids = sorted(f.split("/")[-2] for f in glob.glob(os.path.join(O.ROOT, "cases/ru/*/index.html")))
    assert len(ids) == 1000, "кейсов %d" % len(ids)
    out = ['<script type="application/json" id="one-where">%s</script>' % json.dumps({c: i for i, c in enumerate(ids)}, separators=(",", ":"))]
    js = O.read("cases/cases.js")
    js = O.swap(js, "fetch(base + 'search.json').then(function (r) { return r.json(); })", "ONE_GET('list-' + L)")
    js = O.swap(js, "'<img src=\"/assets/cases/thumb/'", "'<img src=\"%s/assets/cases/thumb/'" % O.SITE)
    js = O.swap(js, "s.src = '/assets/cases/sem.js'", "s.src = 'data:text/javascript,'")
    parts = {"logo": O.uri("assets/ait-logo.png", "image/png"), "child": CHILD, "sem.js": sem(), "cases.js": js, "page.js": O.read("cases/story/page.js"),
             "page.css": O.read("cases/story/page.css"), "cases.css": O.read("cases/cases.css")}
    out.append(blob("p-parts", json.dumps(parts, ensure_ascii=False)))
    for L, d in (("ru", "ru/"), ("en", "")):
        t = [check(case(O.read("cases/%s%s/index.html" % (d, c)), "page.css"), c) for c in ids]
        out += [blob("k-%s-%d" % (L, i // N), "\x01".join(t[i:i + N])) for i in range(0, len(t), N)]
        out.append(blob("p-cases-" + L, check(case(O.read("cases/%sindex.html" % d), "cases.css"), "cases " + L)))
        out += [blob("p-%s-%s" % (k, L), engine("%s/%sindex.html" % (k, d))) for k in KINDS]
        out += [blob("j-" + k + "-" + L, O.read(f)) for k, f in (("list", "cases/%ssearch.json" % d), ("q", "assets/cases/q-%s.json" % L), ("full", "assets/cases/%s.json" % L))]
    i = s.index("<script>\n/* страница одним файлом (tools/qa/onefile.py)")
    j = s.index("</script>\n", i) + len("</script>\n")
    s = s[:i] + LIST + "\n".join(out) + "\n" + s[i:j] + "<script>%s</script>\n" % sem() + ROUTER % {"n": N} + s[j:]
    return s


if __name__ == "__main__":
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "andre-technology-all.html")
    html = build()
    with open(dst, "w", encoding="utf-8") as f:
        f.write(html)
    print("%s — %.1f МБ" % (dst, os.path.getsize(dst) / 1e6))

/* FR-SITE287: поиск по кейсам и стрелки ленты «Похожие кейсы»; собрано tools/build_case_pages.py — правьте там, не здесь */
(function () {
  var L = document.documentElement.lang === 'ru' ? 'ru' : 'en', base = L === 'ru' ? '/cases/ru/' : '/cases/';
  function norm(s) { return (s || '').toLowerCase().replace(/ё/g, 'е').replace(/[^0-9a-zа-я%]+/g, ' ').trim(); }
  /* окончание не мешает: «стоматологии» находит «стоматология» — сравниваем начало слова без последних букв */
  function words(q) { return norm(q).split(' ').filter(function (w) { return w.length > 1; })
    .map(function (w) { return ' ' + (w.length > 5 ? w.slice(0, w.length - 2) : w); }); }
  /* стрелки ленты — для мыши; пальцем и тачпадом лента листается сама */
  [].forEach.call(document.querySelectorAll('.strip'), function (s) {
    var row = s.querySelector('.row');
    [].forEach.call(s.querySelectorAll('[data-d]'), function (b) {
      b.addEventListener('click', function () { row.scrollBy({ left: +b.getAttribute('data-d') * row.clientWidth * 0.8, behavior: 'smooth' }); });
    });
    /* с клавиатуры — стрелками влево-вправо по карточке (владелец 09.12: «листать влево-вправо свайпом… клавишами тоже») */
    row.addEventListener('keydown', function (ev) {
      var d = ev.key === 'ArrowRight' ? 1 : ev.key === 'ArrowLeft' ? -1 : 0, li = row.querySelector('li');
      if (!d || !li) return;
      ev.preventDefault();
      row.scrollBy({ left: d * (li.offsetWidth + parseFloat(getComputedStyle(row).columnGap || 0)), behavior: 'smooth' });
    });
  });
  /* язык — список у кнопки, как на главной (владелец 10.12: «Ru/En поле со списком») */
  var lb = document.getElementById('lang-b'), lm = document.getElementById('lang-m');
  if (lb && lm) {
    var open = function (o) { lm.hidden = !o; lb.setAttribute('aria-expanded', String(o)); };
    lb.addEventListener('click', function (ev) { ev.stopPropagation(); open(lm.hidden); });
    lm.querySelector('button').addEventListener('click', function () { open(false); });
    document.addEventListener('click', function (ev) { if (!lm.hidden && !ev.target.closest('#lang')) open(false); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') open(false); });
  }
  var inp = document.getElementById('cq'), none = document.getElementById('cnone'), res = document.getElementById('cres'),
    ov = document.getElementById('cso'), qb = document.getElementById('cq-b'), qx = document.getElementById('cso-x');
  if (!inp || !ov) return;
  /* поиск по смыслу и фразы людей к кейсам (FR-SITE295) — общий с главной код /assets/cases/sem.js, грузится при первом вводе;
     не загрузился или воркер не ответил — ищем по словам, как раньше */
  var semP = null, ph = null;
  var sem = function () {
    return semP || (semP = new Promise(function (ok, no) {
      if (window.caseSem) return ok(window.caseSem);
      var s = document.createElement('script'); s.src = '/assets/cases/sem.js'; s.async = true;
      s.onload = function () { if (window.caseSem) ok(window.caseSem); else no(new Error('sem')); };
      s.onerror = function () { no(new Error('sem')); };
      document.head.appendChild(s);
    }).catch(function (e) { semP = null; throw e; }));
  };
  var phrases = function () {
    return sem().then(function (S) { return S.phrases(L); }).then(function (p) { ph = p; return p; }, function () { return ph || {}; });
  };
  /* по смыслу — через четверть секунды тишины; done(порядок id) — только если запрос всё тот же */
  var deep = function (q, ids, lex, own, done) {
    clearTimeout(deep.t);
    if (q.length < 3) return;
    deep.t = setTimeout(function () {
      sem().then(function (S) {
        return S.scores(L, q).then(function (sc) { if (inp.value.trim() === q) done(S.blend(ids, lex, sc, own)); });
      }).catch(function () {});
    }, 250);
  };
  /* найденное — карточками (картинка сценария и заголовок, FR-SITE290), индекс — search.json, грузится при открытии поиска */
  var idx = null, wait = null, t = 0;
  var load = function () {
    if (!wait) wait = Promise.all([fetch(base + 'search.json').then(function (r) { return r.json(); }), phrases()]).then(function (r) {
      var d = r[0], p = r[1] || {};
      idx = d.c.map(function (x) { return { x: x, t: ' ' + norm(x[2]), k: ' ' + norm(x[3] + ' ' + d.subs[x[0].split('-')[0]]), h: ' ' + norm(x[3].split(/[,:;(]| [—–] /)[0]), q: ' ' + norm(p[x[0]] || '') }; });
    }, function (e) { wait = null; throw e; });
    return wait;
  };
  /* все кейсы, порциями по 24: листаешь окно поиска — следующая порция подгружается сама, без «Показать ещё» и без потолка
     (владелец 11.12: «не надо "показать еще" при листании - просто пагинация листай»). Метку в конце списка ловим в окне поиска —
     прокручивается оно. Нет IntersectionObserver — весь список сразу */
  var list = [], shown = 0, io = null, tail = document.createElement('li');
  tail.className = 'tail'; tail.setAttribute('aria-hidden', 'true');
  var card = function (h) {
    var li = document.createElement('li'), a = document.createElement('a');
    a.href = base + h[2][0] + '/'; a.innerHTML = '<img src="/assets/cases/thumb/' + h[2][0] + '.jpg" alt="" width="640" height="360" loading="lazy" decoding="async"><span></span>';
    a.lastChild.textContent = h[2][2]; li.appendChild(a); return li;
  };
  var more = function () {
    var n = Math.min(list.length, shown + 24);
    for (; shown < n; shown++) res.insertBefore(card(list[shown]), tail.parentNode === res ? tail : null);
    if (shown >= list.length) { if (tail.parentNode) { if (io) io.unobserve(tail); tail.remove(); } return; }
    if (!('IntersectionObserver' in window)) return more();
    if (!io) io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) more(); },
      { root: ov, rootMargin: '0px 0px 600px 0px' });
    res.appendChild(tail);
    /* заново следим — иначе метка, оставшаяся в зоне после порции, второго сигнала не даст */
    io.unobserve(tail); io.observe(tail);
  };
  var hide = function () { if (io) io.disconnect(); res.innerHTML = ''; list = []; shown = 0; res.hidden = true; none.hidden = true; };
  var put = function (hits) {
    if (io) io.disconnect();
    res.innerHTML = ''; list = hits; shown = 0; more();
    res.hidden = !hits.length; none.hidden = !!hits.length;
    if (bk) { while (shown < Math.min(list.length, bk.cn)) more(); ov.scrollTop = bk.cy; }
  };
  /* «назад» из кейса, открытого из найденного, — к тому же списку на то же место (FR-SITE359): встроенный браузер Telegram грузит страницу
     заново, запрос и место держит запись истории */
  var bk = null, kept = false;
  try { if (history.state && history.state.cq) bk = history.state; } catch (e) {}
  res.addEventListener('click', function (ev) { if (ev.target.closest('a')) try { kept = true; history.replaceState({ cq: inp.value.trim(), cn: shown, cy: ov.scrollTop }, ''); } catch (e) {} });
  ['wheel', 'touchstart', 'keydown', 'pointerdown', 'input'].forEach(function (ev) { ov.addEventListener(ev, function () { bk = null; }, { passive: true }); });
  /* каждое слово запроса — начало слова в заголовке (весит больше), в компании, виде бизнеса или во фразах людей */
  var run = function () {
    var q = inp.value.trim();
    if (!words(q).length) return hide();
    load().then(function () {
      if (inp.value.trim() !== q) return;
      /* «ватсап», «авито», «осаго» — словами кейсов (say в sem.js, FR-SITE357) */
      var ws = words(window.caseSem ? caseSem.say(q) : q);
      var hits = [], lex = {}, own = {}, byId = {}, all = 0;
      /* редкое слово решает больше: «стоматология» важнее, чем «запись» и «пациенты» (как на главной, weights) */
      var W = ws.map(function (w) { var n = 0; idx.forEach(function (o) { if ((o.t + o.k + o.q).indexOf(w) >= 0) n++; }); n = Math.log(1 + idx.length / (1 + n)); all += n; return n; });
      idx.forEach(function (o, i) {
        var s = 0;
        byId[o.x[0]] = o.x;
        /* доля слов запроса, которые называют бизнес кейса, — свой бизнес выше (blend в sem.js, FR-SITE295) */
        own[o.x[0]] = ws.reduce(function (a, w, j) { return o.h.indexOf(w) >= 0 ? a + W[j] : a; }, 0) / all;
        for (var j = 0; j < ws.length; j++) { if (o.t.indexOf(ws[j]) >= 0) s += 2; else if (o.k.indexOf(ws[j]) >= 0 || o.q.indexOf(ws[j]) >= 0) s += 1; else return; }
        hits.push([s, i, o.x]); lex[o.x[0]] = s;
      });
      hits.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
      put(hits);
      deep(q, idx.map(function (o) { return o.x[0]; }), lex, own, function (order) {
        put(order.map(function (id, i) { return [0, i, byId[id]]; }));
      });
    }, function () { inp.form.submit(); });
  };
  /* окно поиска: лупа открывает, крестик и Esc закрывают — страница под окном не двигается, после закрытия ты там же, где был */
  var openS = function (q) {
    ov.hidden = false; document.documentElement.classList.add('cso-on');
    if (q) inp.value = q;
    load().catch(function () {});
    if (!bk) try { inp.focus({ preventScroll: true }); } catch (e) { inp.focus(); }
    if (inp.value.trim()) run();
  };
  var closeS = function () {
    ov.hidden = true; document.documentElement.classList.remove('cso-on');
    clearTimeout(t); clearTimeout(deep.t); inp.value = ''; hide(); inp.blur(); bk = null;
    if (kept) { kept = false; try { history.replaceState(null, ''); } catch (e) {} }
    if (qb) try { qb.focus({ preventScroll: true }); } catch (e) {}
  };
  if (qb) qb.addEventListener('click', function (ev) { ev.preventDefault(); openS(''); });
  qx.addEventListener('click', closeS);
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && !ov.hidden) closeS(); });
  inp.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 90); });
  inp.form.addEventListener('submit', function (ev) { ev.preventDefault(); run(); inp.blur(); });
  /* пришли с запросом (?q= — форма без скрипта, ссылки) — сразу окно поиска с найденным */
  var q0 = /[?&]q=([^&#]*)/.exec(location.search);
  if (bk) { kept = true; openS(bk.cq); }
  else if (q0) { try { q0 = decodeURIComponent(q0[1].replace(/\+/g, ' ')).trim(); } catch (e) { q0 = ''; } if (q0) openS(q0); }
})();

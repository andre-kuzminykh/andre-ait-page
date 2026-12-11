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
  /* язык — список у кнопки, как на главной (владелец 10.12: «Ru/En поле со списком»); у скроллителлинга — в его page.js */
  var lb = document.getElementById('lang-b'), lm = document.getElementById('lang-m');
  if (lb && lm && !document.querySelector('main.sc')) {
    var open = function (o) { lm.hidden = !o; lb.setAttribute('aria-expanded', String(o)); };
    lb.addEventListener('click', function (ev) { ev.stopPropagation(); open(lm.hidden); });
    lm.querySelector('button').addEventListener('click', function () { open(false); });
    document.addEventListener('click', function (ev) { if (!lm.hidden && !ev.target.closest('#lang')) open(false); });
    document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') open(false); });
  }
  var inp = document.getElementById('cq'), none = document.getElementById('cnone');
  if (!inp) return;
  var subs = [].slice.call(document.querySelectorAll('.cs-sub')), t = 0, run;
  if (subs.length) {
    /* оглавление: прячем кейсы без слов запроса */
    subs.forEach(function (s) { s._k = ' ' + norm(s.getAttribute('data-k'));
      [].forEach.call(s.querySelectorAll('li'), function (li) { li._t = ' ' + norm(li.textContent); }); });
    run = function () {
      var ws = words(inp.value), any = false;
      subs.forEach(function (s) {
        var n = 0;
        [].forEach.call(s.querySelectorAll('li'), function (li) {
          var ok = ws.every(function (w) { return li._t.indexOf(w) >= 0 || s._k.indexOf(w) >= 0; });
          li.hidden = !ok; if (ok) n++;
        });
        s.hidden = !n; if (n) any = true;
      });
      none.hidden = any;
    };
    var q = /[?&]q=([^&#]*)/.exec(location.search);
    if (q) { try { inp.value = decodeURIComponent(q[1].replace(/\+/g, ' ')); } catch (e) {} run(); }
  } else {
    /* страница кейса: найденное — списком вместо кейса; пустой запрос — снова кейс */
    var res = document.getElementById('cres'), art = document.getElementById('case'), idx = null, wait = null;
    var load = function () {
      if (!wait) wait = fetch(base + 'search.json').then(function (r) { return r.json(); }).then(function (d) {
        idx = d.c.map(function (x) { return { x: x, t: ' ' + norm(x[2]), k: ' ' + norm(x[3] + ' ' + d.subs[x[0].split('-')[0]]) }; });
      });
      return wait;
    };
    /* найденное — все кейсы, порциями по 24: листаешь — следующая порция подгружается сама, без «Показать ещё» и без потолка
       (владелец 11.12: «не надо "показать еще" при листании - просто пагинация листай»). Метка в конце списка ловится в том, что
       прокручивается: у выпадающего списка в шапке — в нём самом, иначе — в окне. Нет IntersectionObserver — весь список сразу */
    var list = [], shown = 0, io = null, tail = document.createElement('li');
    tail.className = 'tail'; tail.setAttribute('aria-hidden', 'true');
    var card = function (h) {
      var li = document.createElement('li'), a = document.createElement('a');
      /* карточка — картинка сценария и заголовок (FR-SITE290) */
      a.href = base + h[2][0] + '/'; a.innerHTML = '<img src="/assets/cases/thumb/' + h[2][0] + '.jpg" alt="" width="640" height="360" loading="lazy" decoding="async"><span></span>';
      a.lastChild.textContent = h[2][2]; li.appendChild(a); return li;
    };
    var more = function () {
      var n = Math.min(list.length, shown + 24);
      for (; shown < n; shown++) res.insertBefore(card(list[shown]), tail.parentNode === res ? tail : null);
      if (shown >= list.length) { if (tail.parentNode) { if (io) io.unobserve(tail); tail.remove(); } return; }
      if (!('IntersectionObserver' in window)) return more();
      if (!io) io = new IntersectionObserver(function (es) { if (es.some(function (x) { return x.isIntersecting; })) more(); },
        { root: /auto|scroll/.test(getComputedStyle(res).overflowY) ? res : null, rootMargin: '0px 0px 600px 0px' });
      res.appendChild(tail);
      /* заново следим — иначе метка, оставшаяся в зоне после порции, второго сигнала не даст */
      io.unobserve(tail); io.observe(tail);
    };
    /* страница-скроллителлинг (FR-SITE288): кейса-блока нет — найденное списком под строкой в шапке, кейс остаётся на месте */
    var hide = function () { res.hidden = true; none.hidden = true; if (art) art.hidden = false; };
    run = function () {
      var ws = words(inp.value);
      if (!ws.length) return hide();
      load().then(function () {
        var hits = [];
        idx.forEach(function (o, i) {
          var s = 0;
          for (var j = 0; j < ws.length; j++) { if (o.t.indexOf(ws[j]) >= 0) s += 2; else if (o.k.indexOf(ws[j]) >= 0) s += 1; else return; }
          hits.push([s, i, o.x]);
        });
        hits.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
        if (io) io.disconnect();
        res.innerHTML = ''; list = hits; shown = 0; more();
        res.hidden = !hits.length; none.hidden = !!hits.length; if (art) art.hidden = true;
      }, function () { inp.form.submit(); });
    };
    inp.addEventListener('focus', load);
    if (!art) {
      inp.addEventListener('focus', function () { if (inp.value) run(); });
      document.addEventListener('click', function (ev) { if (!ev.target.closest('.cs')) { res.hidden = true; none.hidden = true; } });
      inp.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') { inp.value = ''; hide(); inp.blur(); } });
    }
  }
  inp.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 90); });
  inp.form.addEventListener('submit', function (ev) { ev.preventDefault(); run(); });
})();

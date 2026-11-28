/* ============================================================
   FR-SITE41 — поведение лендинга AI Strategy.
   Листание экранами устроено так же, как в биографии: экраны сменяют друг
   друга анимацией, один жест = один экран, колесо не перехватывается внутри
   прокручиваемых лент. Все тексты — в разметке, скрипт общий на оба языка.
   ============================================================ */
(function () {
  "use strict";

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var mqDesk = window.matchMedia('(min-width: 1024px)');
  var lang = document.documentElement.lang === 'ru' ? 'ru' : 'en';
  try { localStorage.setItem('ait_lang', lang); } catch (e) {}

  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var deck = $('#deck');
  var screens = $$('.screen');
  var navTabs = $$('.nav-tab');
  var nav = $('#nav');
  var menuIcon = $('#menu-icon');
  var head = $('#head');
  var video = $('#head-video');
  var progress = document.getElementById('progress');

  /* ---------- лента прогресса внизу (FR-SITE93) ----------
     Заменила точки сбоку (правка владельца «вместо кружочков сбоку»):
     заполняется до текущего экрана — на первом 1/N, на последнем целиком.
     Ставится в начале перехода, чтобы лента ехала вместе со сменой экрана. */
  function setProgress(i) {
    if (progress) progress.style.setProperty('--p', ((i + 1) / screens.length * 100).toFixed(2) + '%');
  }

  /* ---------- большое окно в мобильной вёрстке: всё крупнее ----------
     FR-SITE84: окно 600–1023px (не телефон) масштабируется целиком, --z
     читают стили (zoom шапки, экранов и точек). */
  function bandZoom() {
    var w = window.innerWidth, h = window.innerHeight;
    var z = (w >= 600 && w <= 1023 && h > 520) ? Math.max(1, Math.min(w / 600, h / 880, 1.8)) : 1;
    document.documentElement.style.setProperty('--z', z.toFixed(3));
  }
  bandZoom();
  window.addEventListener('resize', bandZoom);

  /* ---------- заголовки в одну строку ----------
     h2.one-line и строки заголовка первого экрана набраны с nowrap. Кегль в
     vw их не спасает: ширина колонки зависит и от масштаба, и от языка, и на
     1280–1366px строка вылезала за экран. Подбираем кегль по факту. */
  function shrinkToFit(els) {
    /* сравнивать надо scrollWidth с clientWidth САМОГО элемента: у блочного
       элемента scrollWidth никогда не меньше его ширины, поэтому проверка
       против ширины колонки срабатывала всегда и кегль падал до минимума */
    els.forEach(function (el) { el.style.fontSize = ''; });
    var live = els.filter(function (el) { return el.clientWidth > 0; });
    if (!live.length) return;                   /* экран ещё скрыт */
    var size = parseFloat(getComputedStyle(live[0]).fontSize);
    /* нижний предел в 9px: без него подпись метрики на узкой карточке ужималась
       до 5.5px и читать её было нельзя */
    var min = Math.max(size * 0.4, 9);
    function overflows() {
      return live.some(function (el) { return el.scrollWidth > el.clientWidth; });
    }
    while (size > min && overflows()) {
      size = Math.max(min, size - 0.5);
      live.forEach(function (el) { el.style.fontSize = size + 'px'; });
      if (size <= min) break;
    }
  }
  function fitHeadings(root) {
    /* Без аргумента (растягивание окна, загрузка шрифтов) подгоняем ТЕКУЩИЙ
       экран. Раньше корнем становился весь документ, и панелью для цепочки
       считалась первая по порядку — скрытая панель шага 01 с нулевой рамкой:
       любой ряд казался шире неё, и кегль блоков при растягивании окна
       падал до 9px (жалоба владельца «шрифт мелкий на вебе», «при
       растягивании что-то не так»). */
    if (!root || !root.querySelectorAll) root = $('.screen.active') || document;
    /* МОБИЛКА — отдельная вёрстка, а не ужатая настольная: подгонка кегля
       здесь не работает вовсе. Она существует, чтобы строка влезла в одну
       строку на широком экране; на телефоне тот же расчёт зажимал заголовки,
       блоки процессов и подписи кейсов до 8–10px, и всё выглядело мелким.
       На телефоне строки просто переносятся, а размеры задаёт CSS. */
    if (!mqDesk.matches) {
      $$('h1, h1 .l, h2, h2 .l, .biz h3, .biz-metric, .opnode, .pnode, .fnode, .node', root)
        .forEach(function (el) { el.style.fontSize = ''; });
      return;
    }
    /* строки одного заголовка ужимаются ВМЕСТЕ — иначе вторая строка выходит
       заметно мельче первой */
    $$('h1', root).forEach(function (h) {
      var lines = $$('.l', h);
      /* на мобилке строка заголовка переносится и кегль задаёт CSS: подгонка
         под nowrap в узкой колонке зажимала его до размера обычных заголовков */
      if (!mqDesk.matches) {
        lines.forEach(function (el) { el.style.fontSize = ''; });
        h.style.fontSize = '';
        return;
      }
      shrinkToFit(lines.length ? lines : [h]);
    });
    $$('h2.one-line, h2.d-head', root).forEach(function (h) { shrinkToFit([h]); });
    /* названия кейсов и подписи метрик держим в одну строку и ОДНОГО кегля:
       иначе длинные русские подписи обрезались многоточием */
    var titles = $$('.biz h3', root);
    if (titles.length) shrinkToFit(titles);
    var metrics = $$('.biz-metric', root);
    if (metrics.length) shrinkToFit(metrics);
    /* блоки возможностей стоят такими же рядами, как цепочки на соседних
       сценах, поэтому и кегль им подбирается вместе с ними — с проверкой
       ширины всего ряда, а не каждого блока по отдельности */
    var chain = $$('.pnode, .fnode, .node, .opnode', root);
    function fitChain() {
      shrinkToFit(chain);
      /* ряд целиком тоже не должен вылезать за колонку: у блоков nowrap, и
         переполнение видно только на самом ряду */
      var box = $('.stage-card .ui-body', root) || $('.stage-card', root);
      var rows = $$('.frow, .prow', root).filter(function (r) { return r.clientWidth > 0; });
      /* флекс-ряд не «прокручивается», поэтому переполнение ловим сравнением
         рамок ряда и панели, а не scrollWidth */
      /* Считаем по СОДЕРЖИМОМУ панели и оставляем ещё воздух по краям:
         сравнение с внешней рамкой разрешало ряду встать вплотную к ней и
         даже залезть в её падинг — цепочка почти упиралась в края (жалоба
         владельца «почти за края выходит»). */
      var AIR = 14;
      function tooWide() {
        if (!box) return false;
        var lim = box.getBoundingClientRect(), cs = getComputedStyle(box);
        var padL = parseFloat(cs.paddingLeft) || 0, padR = parseFloat(cs.paddingRight) || 0;
        var left = lim.left + padL + AIR, right = lim.right - padR - AIR;
        return rows.some(function (r) {
          var rr = r.getBoundingClientRect();
          return rr.width > right - left || rr.right > right || rr.left < left;
        });
      }
      /* и по высоте: на вебе цепочки идут рядами по два (FR-SITE83), и на
         низком окне (1366×640) четыре ряда шага 05 вылезали за панель на
         16px. Высота меряется offset-размером — без transform появления. */
      var flow = box && $('.pchain, .fflow, .opchain', box);
      function tooTall() {
        if (!flow) return false;
        var cs = getComputedStyle(box);
        var room = box.clientHeight - (parseFloat(cs.paddingTop) || 0) - (parseFloat(cs.paddingBottom) || 0);
        return flow.offsetHeight > room;
      }
      var size = chain[0] ? parseFloat(getComputedStyle(chain[0]).fontSize) : 0;
      var min = Math.max(size * 0.6, 9);
      while (size > min && (tooWide() || tooTall())) {
        size -= 0.5;
        chain.forEach(function (el) { el.style.fontSize = size + 'px'; });
      }
      return size;
    }
    if (chain.length) {
      /* Шаг 05 на вебе — ряды по два (2+2+2+1). На низком окне (1366×657 —
         обычный ноутбук) четыре ряда влезают в панель только при 9px, а в
         три ряда (2+2+3) — заметно крупнее. Берём раскладку, при которой
         кегль больше. */
      var ff = $$('.fflow', root).filter(function (f) { return f.clientWidth > 0; })[0];
      if (ff) ff.classList.remove('m3');
      var best = fitChain();
      if (ff) {
        ff.classList.add('m3');
        if (fitChain() <= best) { ff.classList.remove('m3'); fitChain(); }
      }
    }
  }
  fitHeadings();
  window.addEventListener('resize', fitHeadings);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitHeadings);

  /* ---------- экран целиком в окне ----------
     Внутри экрана не листают, а окно владелец тянет как угодно: на ~1000×766
     восемь кейсов уходили под точки и за нижний край (жалоба «при
     растягивании что-то не так»). Если колонка экрана выше свободного
     места, она уменьшается ЦЕЛИКОМ (zoom): вёрстка та же, просто мельче.
     Высота меряется без уменьшения offset-размерами — они не видят
     transform-анимаций появления. Подвал финала занимает своё место. */
  function fitScreen(s) {
    var w = s && s.querySelector(':scope > .wrap');
    if (!w) return;
    w.style.zoom = '';
    var cs = getComputedStyle(s);
    var room = s.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    $$(':scope > *', s).forEach(function (el) {
      if (el !== w && getComputedStyle(el).position !== 'absolute') room -= el.offsetHeight;
    });
    var ws = getComputedStyle(w);
    room -= parseFloat(ws.paddingTop) + parseFloat(ws.paddingBottom);
    var kids = $$(':scope > *', w).filter(function (el) { return getComputedStyle(el).position !== 'absolute'; });
    if (!kids.length || room <= 0) return;
    var first = kids[0], last = kids[kids.length - 1];
    var h = last.offsetTop + last.offsetHeight + parseFloat(getComputedStyle(last).marginBottom)
          - first.offsetTop + parseFloat(getComputedStyle(first).marginTop);
    if (s.id === 'pricing') return;      /* координатор 29.11: тарифы не ужимаются (текст не мельче 12 px) — экран листается внутри */
    if (h > room + 1) w.style.zoom = (room / h * 0.99).toFixed(4);
  }
  window.addEventListener('resize', function () { fitScreen(screens[cur]); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { fitScreen(screens[cur]); });

  /* ---------- запуск анимаций сцены ----------
     Переход НЕ стартует для элемента, который в этом же кадре был display:none —
     браузеру не от чего анимировать, и он сразу ставит конечное значение.
     Поэтому конечное состояние повешено на класс .lit, а класс ставится через
     два кадра после показа экрана. */
  function sceneIn(screen) {
    if (!screen || !screen.classList) return;
    screen.classList.remove('lit');
    if (reduce) { screen.classList.add('lit'); return; }
    void screen.offsetWidth;
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { screen.classList.add('lit'); });
    });
  }

  /* ---------- цитата печатается, когда экран показан ----------
     Владелец просил, чтобы фраза «We get most leads through the website…»
     именно набиралась, а не появлялась целиком. Печатаем один раз на экран;
     при prefers-reduced-motion текст ставится сразу. */
  var typeT;
  function typeIn(root) {
    if (!root || !root.querySelectorAll) return;
    $$('.typing[data-type]', root).forEach(function (el) {
      var out = $('.typed', el);
      if (!out) return;
      var text = el.getAttribute('data-type');
      if (reduce) { out.textContent = text; return; }
      if (el.dataset.typed === '1') return;
      el.dataset.typed = '1';
      out.textContent = '';
      var i = 0;
      clearInterval(typeT);
      typeT = setInterval(function () {
        out.textContent = text.slice(0, ++i);
        if (i >= text.length) clearInterval(typeT);
      }, 22);
    });
  }

  /* ---------- перелёт оранжевых блоков между шагами 03 → 04 → 05 ----------
     Считаем позиции через offsetLeft/offsetTop: смещения не зависят от transform,
     которым экран въезжает, поэтому FLIP получается точным. Ключ data-flip="oN"
     нумерует оранжевые (человеческие) блоки по порядку внутри каждой сцены. */
  var FLIP_MS = 760;
  var FLIP_EASE = 'cubic-bezier(0.65, 0.02, 0.25, 1)';
  function offsetIn(el, root) {
    var x = 0, y = 0, n = el;
    while (n && n !== root) { x += n.offsetLeft; y += n.offsetTop; n = n.offsetParent; }
    return { x: x, y: y, w: el.offsetWidth, h: el.offsetHeight };
  }
  function captureFlip(screen) {
    if (!screen || !screen.classList.contains('step-screen')) return null;
    var map = null;
    $$('[data-flip]', screen).forEach(function (el) {
      (map = map || {})[el.getAttribute('data-flip')] = offsetIn(el, screen);
    });
    return map;
  }
  function playFlip(screen, from) {
    if (!from || !screen || !screen.classList.contains('step-screen')) return false;
    var moved = [];
    $$('[data-flip]', screen).forEach(function (el) {
      var was = from[el.getAttribute('data-flip')];
      if (!was) return;
      var now = offsetIn(el, screen);
      var dx = was.x - now.x, dy = was.y - now.y;
      /* только перенос, без масштаба: блоки на всех сценах одного размера, а
         scale() визуально «раздувал» их в полёте (жалоба владельца) */
      if (Math.abs(dx) < 2 && Math.abs(dy) < 2) return;
      el.style.transition = 'none';
      el.style.opacity = '1';
      el.style.transformOrigin = 'top left';
      el.style.transform = 'translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px)';
      el.style.zIndex = '3';
      el.classList.add('flying');
      moved.push(el);
    });
    if (!moved.length) return false;
    deck.classList.add('morph');
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        moved.forEach(function (el) {
          el.style.transition = 'transform ' + FLIP_MS + 'ms ' + FLIP_EASE;
          el.style.transform = '';
        });
      });
    });
    clearTimeout(flipT);
    flipT = setTimeout(function () {
      deck.classList.remove('morph');
      moved.forEach(function (el) {
        el.classList.remove('flying');
        el.style.transition = el.style.transform = el.style.transformOrigin = '';
        el.style.opacity = el.style.zIndex = '';
      });
    }, FLIP_MS + 120);
    return true;
  }

  /* ---------- переключение экранов ---------- */
  var cur = 0, swapT, enterT, flipT, busy = false;
  function paint() {
    screens.forEach(function (s, i) { s.classList.toggle('active', i === cur); });
    var chapter = screens[cur].getAttribute('data-chapter');
    navTabs.forEach(function (t) { t.classList.toggle('active', t.getAttribute('data-go') === chapter); });
    setProgress(cur);
    screens[cur].scrollTop = 0;
    fitHeadings(screens[cur]);
    fitCalcPrice();
    fitScreen(screens[cur]);
    sceneIn(screens[cur]);
    typeIn(screens[cur]);
    countUpIn(screens[cur]);
  }
  function go(i) {
    if (i < 0 || i >= screens.length || i === cur || busy) return;
    closeMenu();
    busy = true;
    clearTimeout(swapT); clearTimeout(enterT);
    setProgress(i);
    if (reduce) { cur = i; paint(); busy = false; return; }
    /* соседние шаги процесса связаны перелётом блоков, а не сменой экрана */
    var from = Math.abs(i - cur) === 1 && screens[i].classList.contains('step-screen')
      ? captureFlip(screens[cur]) : null;
    deck.classList.add('leaving');
    if (from) deck.classList.add('morph-out');
    swapT = setTimeout(function () {
      cur = i;
      paint();
      deck.classList.remove('leaving');
      deck.classList.remove('morph-out');
      if (!playFlip(screens[cur], from)) deck.classList.add('entering');
      enterT = setTimeout(function () { deck.classList.remove('entering'); busy = false; }, 520);
    }, 240);
  }
  function step(dir) { go(cur + dir); }
  function goChapter(key) {
    for (var i = 0; i < screens.length; i++) {
      if (screens[i].getAttribute('data-chapter') === key) { go(i); return; }
    }
  }

  /* цифры набегают один раз, когда экран показан */
  function countUpIn(screen) {
    if (reduce) return;
    $$('.num-val, .idx-val', screen).forEach(function (el) {
      if (el.dataset.done) return;
      var m = /^(\D*)([\d.]+)([\s\S]*)$/.exec(el.textContent.trim());
      if (!m) return;
      var pre = m[1], target = parseFloat(m[2]), post = m[3];
      var decimals = (m[2].split('.')[1] || '').length;
      if (!isFinite(target) || target < 2) return;
      el.dataset.done = '1';
      var t0 = 0, dur = 1100;
      requestAnimationFrame(function tick(ts) {
        if (!t0) t0 = ts;
        var p = Math.min(1, (ts - t0) / dur);
        el.textContent = pre + (target * (1 - Math.pow(1 - p, 3))).toFixed(decimals) + post;
        if (p < 1) requestAnimationFrame(tick);
      });
    });
  }

  /* ---------- колесо, свайп, клавиши ---------- */
  function innerScroll(node, horizontal) {
    while (node && node !== document.body) {
      if (node.nodeType === 1) {
        var span = horizontal ? (node.scrollWidth - node.clientWidth) : (node.scrollHeight - node.clientHeight);
        if (span > 4) {
          var ov = getComputedStyle(node)[horizontal ? 'overflowX' : 'overflowY'];
          if (ov === 'auto' || ov === 'scroll') return node;
        }
      }
      node = node.parentElement;
    }
    return null;
  }
  var lastWheel = 0;
  window.addEventListener('wheel', function (e) {
    if (nav.classList.contains('open')) return;
    var sc = innerScroll(e.target, false);
    if (sc) {
      var canDown = sc.scrollTop + sc.clientHeight < sc.scrollHeight - 2;
      var canUp = sc.scrollTop > 2;
      if ((e.deltaY > 0 && canDown) || (e.deltaY < 0 && canUp)) return;
    }
    if (Math.abs(e.deltaY) < 30) return;
    var now = Date.now();
    if (now - lastWheel < 900) return;    /* один жест = один экран */
    lastWheel = now;
    step(e.deltaY > 0 ? 1 : -1);
  }, { passive: true });

  var ty = null, tx = null, lastSwipe = 0;
  window.addEventListener('touchstart', function (e) {
    if (e.touches && e.touches[0]) { ty = e.touches[0].clientY; tx = e.touches[0].clientX; }
  }, { passive: true });
  window.addEventListener('touchend', function (e) {
    if (nav.classList.contains('open') || ty == null) return;
    var t = e.changedTouches && e.changedTouches[0];
    if (!t) return;
    var dy = t.clientY - ty, dx = t.clientX - tx;
    if (Math.abs(dy) < 45 || Math.abs(dx) > Math.abs(dy)) return;
    var sc = innerScroll(e.target, false);
    if (sc) {
      var canDown = sc.scrollTop + sc.clientHeight < sc.scrollHeight - 2;
      var canUp = sc.scrollTop > 2;
      if ((dy < 0 && canDown) || (dy > 0 && canUp)) return;
    }
    var now = Date.now();
    if (now - lastSwipe < 700) return;
    lastSwipe = now;
    step(dy < 0 ? 1 : -1);
  }, { passive: true });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { closeMenu(); return; }
    if (nav.classList.contains('open')) return;
    /* FR-SITE102: в поле ввода (ползунок тарифов) клавиши — его, экран не листается */
    if (/^(INPUT|TEXTAREA|SELECT)$/.test((e.target && e.target.tagName) || '')) return;
    if (e.key === 'ArrowDown' || e.key === 'PageDown' || e.key === ' ') { e.preventDefault(); step(1); }
    else if (e.key === 'ArrowUp' || e.key === 'PageUp') { e.preventDefault(); step(-1); }
    else if (e.key === 'Home') { go(0); }
    else if (e.key === 'End') { go(screens.length - 1); }
  });

  /* ---------- меню ---------- */
  function openMenu() { nav.classList.add('open'); menuIcon.className = 'fa-solid fa-xmark'; }
  function closeMenu() { nav.classList.remove('open'); menuIcon.className = 'fa-solid fa-bars'; }
  $('#menu-btn').addEventListener('click', function () {
    nav.classList.contains('open') ? closeMenu() : openMenu();
  });
  var navClose = $('#nav-close');
  if (navClose) navClose.addEventListener('click', closeMenu);
  $$('[data-go]').forEach(function (el) {
    el.addEventListener('click', function () { goChapter(el.getAttribute('data-go')); });
  });

  /* «Назад» — обычная ссылка на главную, по овалу на каждом экране; скрипту
     тут делать нечего (правка владельца: стрелка всегда ведёт на главную) */

  /* ---------- лицо: звук по клику; на мобилке кружок ещё и перетаскивается ---------- */
  function setPlaying(on) {
    if (!video) return;
    video.muted = !on;
    head.classList.toggle('playing', on);
    var mic = $('#head-mic');
    if (mic) mic.className = on ? 'fa-solid fa-microphone-lines' : 'fa-solid fa-microphone-lines-slash';
    var p = video.play && video.play();
    if (p && p.catch) p.catch(function () {});
  }
  if (head) {
  /* Кружок с роликом можно ТАСКАТЬ (правка владельца: «с хуя ли я не могу
     кружок двигать»). Точка хранится как отступы от ПРАВОГО-НИЖНЕГО угла, а не
     как `top`: у мобильного браузера при показе адресной строки видимая
     область и координаты position:fixed расходятся, и сохранённый `top`
     выбрасывал кружок на середину экрана. Снизу-справа он ведёт себя так же,
     как заданный в CSS, и остаётся на месте. Любая точка прижимается к окну,
     поэтому с широкого окна на узком кружок не пропадает.
     FR-SITE94: кружок живёт СПРАВА (правка владельца «чтобы голова-кружок
     была всегда справа»); ключ новый — прежние места, сохранённые от левого
     края, сбрасываются, и у всех кружок встаёт вправо. */
  var POS_KEY = 'ait_strategy_head_r';
  var drag = null;
  function clampPos(p) {
    if (!p || typeof p.r !== 'number' || typeof p.b !== 'number') return null;
    var w = head.offsetWidth || 120, h = head.offsetHeight || 120;
    return { r: Math.min(Math.max(8, window.innerWidth - w - 8), Math.max(8, p.r)),
             b: Math.min(Math.max(8, window.innerHeight - h - 8), Math.max(8, p.b)) };
  }
  function clearPos() { head.style.right = ''; head.style.bottom = ''; head.style.top = ''; }
  function applyPos(p) {
    if (mqDesk.matches) { clearPos(); return; }
    p = clampPos(p);
    if (!p) return;
    head.style.right = p.r + 'px';
    head.style.bottom = p.b + 'px';
    head.style.top = 'auto';
  }
  function savedPos() { try { return JSON.parse(localStorage.getItem(POS_KEY)); } catch (e) { return null; } }
  head.addEventListener('pointerdown', function (e) {
    if (mqDesk.matches) return;
    var r = head.getBoundingClientRect();
    drag = { dx: r.right - e.clientX, dy: r.bottom - e.clientY, moved: 0,
             sx: e.clientX, sy: e.clientY, w: r.width, h: r.height };
    head.setPointerCapture(e.pointerId);
  });
  head.addEventListener('pointermove', function (e) {
    if (!drag) return;
    /* путь считаем ОТ ТОЧКИ КАСАНИЯ, а не по movementX: у событий пальца
       movementX всегда 0, поэтому жест не засчитывался и кружок стоял на
       месте (жалоба владельца «кружочки нихуя не двигаются») */
    drag.moved = Math.abs(e.clientX - drag.sx) + Math.abs(e.clientY - drag.sy);
    if (drag.moved < 8) return;
    drag.last = { r: window.innerWidth - e.clientX - drag.dx, b: window.innerHeight - e.clientY - drag.dy };
    applyPos(drag.last);
  });
  head.addEventListener('pointerup', function () {
    if (drag && drag.moved < 8) setPlaying(video.muted);
    else if (drag && drag.last) { try { localStorage.setItem(POS_KEY, JSON.stringify(clampPos(drag.last))); } catch (err) {} }
    drag = null;
  });
  if (!mqDesk.matches) applyPos(savedPos());
  window.addEventListener('resize', function () { applyPos(savedPos()); });
    head.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setPlaying(video.muted); }
    });
  }

  /* ---------- тарифы — цены v4 (FR-SITE162, FR-SITE163) ----------
     Те же позиции и кнопки, что на главной: ИИ-интервью, экспертная проверка (таблица уровней), Нейроний, стартовый пакет с Lead, «по смете».
     Суммы собраны из partners/program.json сборщиком (tools/build_strategy.py) на языке страницы; скрипт дописывает к адресам кнопок
     промокод партнёра, ставит пакеты каталога v4, раскрывает таблицу уровней и ужимает длинные строки. */
  var calc = $('#calc'), CD = calc && JSON.parse(calc.getAttribute('data-calc')), calcV4 = false;
  /* FR-SITE140, FR-SITE141: кнопка позиции ведёт прямо в продукт — адрес контракта входа (Andre AI, §1): пакет и язык страницы; продукт
     запоминает выбор и ведёт гостя во вход стратегии, а не в тест зрелости. Промокод и партнёр из адреса страницы (ссылка партнёра) идут
     дальше — только латиница, цифры, «_» и «-», до 64 знаков, как на главной */
  var calcRef = (function () {
    var out = '';
    ['promo', 'partner'].forEach(function (k) {
      var m = new RegExp('[?&]' + k + '=([^&#]*)').exec(location.search), v = '';
      if (m) { try { v = decodeURIComponent(m[1].replace(/\+/g, ' ')); } catch (e) {} }
      if (/^[A-Za-z0-9_-]{1,64}$/.test(v)) out += '&' + k + '=' + encodeURIComponent(v);
    });
    return out;
  })();
  /* FR-SITE166…169 (владелец 29.11, ред. 4–5): Нейроний Workforce — ступени рабочих сил (data-calc.team из program.json; каталог продукта со
     ступенями их заменяет): чип — цена «от» и «≈ за рабочую силу», адрес кнопок — с employees=<рабочих сил>; «больше N» — письмо «Связаться» */
  var calcTeam = CD && CD.team && CD.team.tiers && CD.team.tiers.length ? CD.team : { tiers: [{ employees: 10, price: 9900 }], def: 10 },
      calcEmp = calcTeam.def, calcPicked = false;
  function calcTier(n) { for (var i = 0; i < calcTeam.tiers.length; i++) if (calcTeam.tiers[i].employees === n) return calcTeam.tiers[i]; return null; }
  function calcSteps() { return calcTeam.steps && calcTeam.steps.length ? calcTeam.steps : calcTeam.tiers.map(function (x) { return x.employees; }); }
  /* ступень или шаг между ступенями (ред. 7): цена — функцией partners/workforce.js (её копия — #workforce-fn), как у продукта */
  function calcCur() {
    var t = calcTier(calcEmp), W = window.AndreWorkforce;
    if (t) return t;
    if (W && calcSteps().indexOf(calcEmp) >= 0) {
      return { employees: calcEmp, price: W.price(calcEmp, calcTeam.tiers.map(function (x) { return [x.employees, x.price]; })), pu: null };
    }
    return calcTier(calcTeam.def) || calcTeam.tiers[0];
  }
  /* NFR-SITE114: «$9,90», «$2 999» по-русски, «$9.90», «$2,999» по-английски; целые — без центов, always — центы всегда (как у главной) */
  function usd(c, always) {
    var d = Math.floor(c / 100), r = c % 100, sep = lang === 'en' ? ',' : '\u00a0';
    return '$' + String(d).replace(/\B(?=(\d{3})+(?!\d))/g, sep) + (r || always ? (lang === 'en' ? '.' : ',') + (r < 10 ? '0' : '') + r : '');
  }
  function calcEntry(key) { return CD.entry + '?pkg=' + (calcV4 ? CD.pkg4 : CD.pkg3)[key] + '&employees=' + calcCur().employees + '&lang=' + lang + calcRef; }
  function renderCalc() {
    var t = calcCur(), last = calcTeam.tiers[calcTeam.tiers.length - 1].employees,
        val = { price: usd(t.price), pu: usd(t.pu != null ? t.pu : Math.floor((2 * t.price + t.employees) / (2 * t.employees))), max: String(last) };
    if (calcTeam.topup) val.topup = usd(calcTeam.topup);     /* докупка рабочей силы — цена каталога продукта (addon) или program.json */
    $$('[data-tv]', calc).forEach(function (el) { var h = val[el.getAttribute('data-tv')]; if (h != null && el.textContent !== h) el.textContent = h; });
    $$('[data-emp]', calc).forEach(function (b) { b.setAttribute('aria-pressed', +b.getAttribute('data-emp') === t.employees ? 'true' : 'false'); });
    var n = $('#wf-n', calc), i = calcSteps().indexOf(t.employees);
    if (n) { n.textContent = String(t.employees); $$('.wf-step', calc).forEach(function (b) { b.disabled = +b.getAttribute('data-step') < 0 ? i <= 0 : i >= calcSteps().length - 1; }); }
    var more = $('[data-more]', calc);
    if (more) more.setAttribute('href', 'mailto:' + (CD.mail || 'admin@andre.technology') + '?subject=' + encodeURIComponent('Pricing: Neuronium Workforce over ' + last));
    $$('.pk-go', calc).forEach(function (a) { a.setAttribute('href', calcEntry(a.getAttribute('data-pick'))); });
    fitCalcPrice();
  }
  /* чипы — из ступеней (data-calc или каталог продукта); «больше N» остаётся последним */
  function calcChips() {
    var box = $('#team-chips', calc); if (!box) return;
    var more = $('[data-more]', box), old = $$('[data-emp]', box);
    for (var i = 0; i < old.length; i++) old[i].parentNode.removeChild(old[i]);
    calcTeam.tiers.forEach(function (t) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'chip'; b.setAttribute('data-emp', String(t.employees));
      b.setAttribute('aria-pressed', 'false'); b.textContent = String(t.employees); box.insertBefore(b, more || null);
    });
  }
  /* каталог продукта: team: {tiers: [{employees, platform_cents, currency, contact?}], default_employees} — проверяется так же, как на главной */
  function calcTeamOf(t) {
    if (!t || typeof t !== 'object' || Object.prototype.toString.call(t.tiers) !== '[object Array]' || !t.tiers.length || t.tiers.length > 12) return null;
    var out = [], last = 0;
    for (var i = 0; i < t.tiers.length; i++) {
      var x = t.tiers[i] || {}, e = x.employees, c = x.platform_cents, pu = x.per_employee_cents;
      if (x.contact === true) { if (i !== t.tiers.length - 1) return null; continue; }
      if (typeof e !== 'number' || e !== Math.floor(e) || e <= last || e > 100000) return null;
      if (typeof c !== 'number' || c !== Math.floor(c) || c < 0 || (x.currency && x.currency !== 'usd')) return null;
      last = e; out.push({ employees: e, price: c, pu: typeof pu === 'number' && pu >= 0 && pu === Math.floor(pu) ? pu : null });
    }
    if (!out.length) return null;
    var def = out[0].employees, add = t.addon && t.addon.unit_cents;
    for (var k = 0; k < out.length; k++) if (out[k].employees === t.default_employees) def = t.default_employees;
    /* ред. 7: шаги каталога (team.steps — числа по возрастанию, все ступени среди них); нет или с ошибкой — только ступени */
    var steps = [], prev = 0, raw = Object.prototype.toString.call(t.steps) === '[object Array]' ? t.steps : [];
    for (var j = 0; j < raw.length && steps; j++) {
      var v = raw[j]; if (typeof v !== 'number' || v !== Math.floor(v) || v <= prev || v > last || raw.length > 200) steps = null; else { steps.push(v); prev = v; }
    }
    for (var q = 0; q < out.length && steps; q++) if (steps.indexOf(out[q].employees) < 0) steps = null;
    return { tiers: out, def: def, topup: typeof add === 'number' && add > 0 && add === Math.floor(add) ? add : calcTeam.topup,
             steps: steps && steps.length ? steps : out.map(function (x) { return x.employees; }) };
  }
  if (calc) calc.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-emp]') : null; if (!b) return;
    e.stopPropagation(); calcEmp = +b.getAttribute('data-emp'); calcPicked = true; renderCalc();
  });
  /* ред. 7: −/+ — к соседнему шагу списка (1…10, 20…100 через 10, 150…1000 через 50); на краях кнопка неактивна */
  function calcStep(dir) {
    var st = calcSteps(), cur = calcCur().employees, i = st.indexOf(cur);
    if (i < 0) { i = 0; while (i < st.length - 1 && st[i] < cur) i++; }
    calcEmp = st[Math.min(Math.max(i + dir, 0), st.length - 1)]; calcPicked = true; renderCalc();
  }
  if (calc) $$('.wf-step', calc).forEach(function (b) {
    b.addEventListener('click', function (e) { e.stopPropagation(); calcStep(+b.getAttribute('data-step')); });
    b.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') e.stopPropagation(); });
  });
  /* значок «i»: нажатие открывает и закрывает подсказку (телефон), Esc закрывает; Пробел и Enter не листают экраны */
  var wfI = calc && $('.wf-i', calc), wfTip = calc && $('#wf-tip', calc);
  if (wfI && wfTip) {
    wfI.addEventListener('click', function (e) { e.stopPropagation(); var on = !wfTip.classList.contains('open'); wfTip.classList.toggle('open', on); wfI.setAttribute('aria-expanded', on ? 'true' : 'false'); });
    wfI.addEventListener('keydown', function (e) { if (e.key === 'Escape' || e.key === 'Esc') { wfTip.classList.remove('open'); wfI.setAttribute('aria-expanded', 'false'); } if (e.key === ' ' || e.key === 'Enter') e.stopPropagation(); });
    document.addEventListener('click', function (e) { if (!wfI.contains(e.target)) { wfTip.classList.remove('open'); wfI.setAttribute('aria-expanded', 'false'); } });
  }
  var chipsBox = calc && $('#team-chips', calc);
  if (chipsBox) chipsBox.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Enter') e.stopPropagation(); });
  /* FR-SITE163, NFR-SITE121: каталог продукта — GET /api/pricing/catalog без кук, не дольше 4 с; пришло v: 4 (сервер продукта писал и
     version: 4 — понимаем оба) — кнопки шлют пакеты v4
     (interview, review, platform, starter); нет ответа, ошибка, не JSON, не v4 — всё как сейчас. Адрес продукта — data-calc.api; подменить
     его может только скрипт страницы строкой window.AIT_API (стенд и тесты), из адреса страницы он не берётся */
  var calcApi = (typeof window.AIT_API === 'string' && /^https?:\/\/[^\s"'<>]+$/.test(window.AIT_API) ? window.AIT_API : (CD && CD.api) || '').replace(/\/+$/, '');
  function calcCatalog() {
    if (!calc || !calcApi || !window.fetch || location.protocol === 'file:') return;
    var ctl = window.AbortController ? new AbortController() : null, t = setTimeout(function () { if (ctl) ctl.abort(); }, 4000);
    var opt = { method: 'GET', mode: 'cors', credentials: 'omit', headers: { 'Accept': 'application/json' } };
    if (ctl) opt.signal = ctl.signal;
    fetch(calcApi + '/api/pricing/catalog', opt)
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (j) {
        clearTimeout(t); if (!j || !(Number(j.v) === 4 || Number(j.version) === 4)) return;
        calcV4 = true;
        var tm = calcTeamOf(j.team);     /* FR-SITE169: ступени продукта главнее; выбор посетителя остаётся, если такая ступень есть */
        if (tm) { calcTeam = tm; if (!calcPicked || !calcTier(calcEmp)) calcEmp = calcTeam.def; calcChips(); }
        renderCalc();
      }, function () { clearTimeout(t); });
  }
  /* FR-SITE154/162, NFR-SITE117: «Цены по уровням» раскрывает таблицу поверх строк позиций (aria-expanded), фокус — на «Свернуть», под
     таблицей строки неактивны (inert); крестик и Esc сворачивают, фокус возвращается на кнопку; Пробел и Enter нажимают кнопку, а не
     листают экраны */
  var lvBtn = calc && $('.pk-lv', calc), lvPanel = calc && $('#pk-levels', calc);
  function levels(open, focus) {
    if (!lvBtn || !lvPanel) return;
    var was = lvBtn.getAttribute('aria-expanded') === 'true';
    lvBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    lvPanel.hidden = !open; lvPanel.parentNode.classList.toggle('lv-on', open);
    $$(':scope > :not(.pk-levels)', lvPanel.parentNode).forEach(function (el) { if (open) el.setAttribute('inert', ''); else el.removeAttribute('inert'); });
    if (open && focus) { try { $('.pk-lv-x', lvPanel).focus({ preventScroll: true }); } catch (e) {} }
    else if (!open && was && focus) { try { lvBtn.focus({ preventScroll: true }); } catch (e) {} }
  }
  function keepKey(e) { if (e.key === ' ' || e.key === 'Enter') e.stopPropagation(); }
  if (lvBtn && lvPanel) {
    lvBtn.addEventListener('click', function (e) { e.stopPropagation(); levels(lvBtn.getAttribute('aria-expanded') !== 'true', true); });
    lvBtn.addEventListener('keydown', keepKey);
    $('.pk-lv-x', lvPanel).addEventListener('click', function (e) { e.stopPropagation(); levels(false, true); });
    lvPanel.addEventListener('keydown', function (e) { if (e.key === 'Escape' || e.key === 'Esc') { e.preventDefault(); e.stopPropagation(); levels(false, true); } else keepKey(e); });
  }
  /* Длинная строка не переносится и не распирает строку позиции — ужимается по ширине (NFR-SITE103). Скрытый экран (display: none) мерить
     нечем — поэтому ещё и в paint(), когда экран показан. */
  /* координатор 29.11: строки ужимаются не мельче 12,6 px (телефон — 12); не влезло и так — переносятся (fit-wrap) */
  function fitFloor() { return window.innerWidth < 768 ? 12 : 12.6; }
  function fitLine(el) {
    el.style.fontSize = ''; el.style.minHeight = ''; el.classList.remove('fit-wrap');
    var h = el.offsetHeight;
    for (var k = 0; k < 3; k++) {
      var over = el.scrollWidth - el.clientWidth;
      if (over <= 0) break;
      var fs = parseFloat(getComputedStyle(el).fontSize), f = Math.max(fs * 0.6, fs * (el.scrollWidth - over - 1) / el.scrollWidth);
      if (f < fitFloor()) { el.style.fontSize = Math.min(fs, fitFloor()) + 'px'; el.classList.add('fit-wrap'); return; }
      el.style.fontSize = f.toFixed(2) + 'px';
    }
    /* высота строки прежняя — строка позиции не прыгает */
    if (el.style.fontSize) el.style.minHeight = h + 'px';
  }

  /* FR-SITE161, FR-SITE162: надпись кнопки — внутри её отступов: длинная («Подключить Нейроний — $100/мес») ужимается тем же расчётом, мерится
     по содержимому (центрированное переполнение уходит в обе стороны) */
  function fitGo(a) {
    var label = a.firstElementChild, icon = a.lastElementChild; if (!label) return;
    label.style.fontSize = ''; a.classList.remove('fit-wrap');
    for (var k = 0; k < 3; k++) {
      var cs = getComputedStyle(a), room = a.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight),
          w = Math.max(label.offsetWidth, label.scrollWidth), over = w + (icon && icon !== label ? icon.offsetWidth + (parseFloat(cs.columnGap) || 0) : 0) - room;
      if (over <= 1) return;     /* ширины округлены до пикселя — перебор в 1 px не ужимаем */
      var fs = parseFloat(getComputedStyle(label).fontSize), f = Math.max(fs * 0.7, fs * (w - over - 1) / w);
      if (f < fitFloor()) { label.style.fontSize = Math.min(fs, fitFloor()) + 'px'; a.classList.add('fit-wrap'); return; }
      label.style.fontSize = f.toFixed(2) + 'px';
    }
  }
  function fitCalcPrice() {
    if (!calc || !calc.clientWidth) return;
    $$('.pk-price, .pk-next, .pk-name, .pk-free, .calc-gift', calc).forEach(fitLine);
    $$('.pk-go', calc).forEach(fitGo);
  }
  if (calc) {
    window.addEventListener('resize', fitCalcPrice);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fitCalcPrice);
    renderCalc();
    calcCatalog();
  }

  setPlaying(false);

  paint();
})();

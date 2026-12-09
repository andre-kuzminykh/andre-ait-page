/* FR-SITE288: страница кейса — скроллителлинг по шаблону andre-ai-cases (reels/scrolly/page.html, v1): титул уходит с размытием, блок
   статьи, дошедший до линии чтения, проигрывает свой кусок схемы (ноутбук — кадр движка рилса, телефон — веб-схема лентой), в конце —
   экран-оффер. Источник — tools/cases/scrolly/page.js; tools/build_case_pages.py копирует его в cases/scrolly/ — правьте источник. */
{
  const J = (id) => JSON.parse(document.getElementById(id).textContent);
  // данные кейса: тайминг блоков статьи (D), модель веб-схемы (M) и данные ролика (CJ) — их страница вставляет в общий движок
  const D = J("data"), M = J("model"), CJ = J("case-js");
  const root = document.documentElement;
  const wideQ = matchMedia("(min-width: 860px), (min-width: 560px) and (min-aspect-ratio: 5/4)");
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const pp = document.querySelector(".pl .panel"), dg = Diagram(pp, M, { horizontal: () => true });
  const S0 = M.states.push({ k: "start", n: -1 }) - 1;   // контур процесса «Было» — только для перехода, не блок статьи
  // титул телефона: весь процесс издалека — «Стало» целиком, без строки цифр (цифры — крупно над ним); владелец 09.12: «схему
  // всегда видать и с первого блока, как и было, только стрелки норм» — связи общего плана правит build_case_flows (DIAG_PATCH)
  const cvp = document.querySelector(".intro .panel"), cv = Diagram(cvp, M, { horizontal: () => true });
  const fr = document.getElementById("reel"), pl = document.querySelector(".pl"), box = document.querySelector(".frame");
  const hdr = document.getElementById("hdr"), intro = document.querySelector(".intro"), offer = document.getElementById("offer");
  const up = document.getElementById("up"), bar = document.querySelector(".progress"), glow = bar.querySelector("b");
  const steps = [...document.querySelectorAll(".step")], tail = document.querySelector(".tail");
  let ready = false, loading = false, line = 0, tops = [], th = [], raf = 0, idx = -2, showAt = 0, hideAt = Infinity, outH = 1, maxY = 1;
  let cur = D.poster, goal = D.poster, speed = 1, play = 0, lastTs = 0, sentT = null, sentM = null, cutT = 0, pidx = -2, pT = 0;

  // итоги титула: число докручивается от «было» к «стало», старое зачёркивается — теми же словами, что в схеме; первая цифра — метрика
  // кейса (модель ведёт её от 0 к 1, DiagramFmt докручивает 14% → 8%)
  {
    const FM = DiagramFmt(M), A0 = [M.SA.days, M.SA.h, M.SA.usd, 0], A1 = [M.SB.days, M.SB.h, M.SB.usd, M.SB.auto];
    document.querySelectorAll(".kpi").forEach((el, k) => {
      const n = el.querySelector(".kn"), fin = n.textContent;
      if (calm.matches || !FM[k] || !isFinite(A0[k]) || !isFinite(A1[k])) { el.classList.add("go"); return; }
      n.textContent = FM[k](A0[k]);
      setTimeout(() => {
        el.classList.add("go");
        const s0 = performance.now();
        const tick = (now) => {
          const q = Math.min(1, (now - s0) / 1400), e = 1 - Math.pow(1 - q, 3);
          n.textContent = q < 1 ? FM[k](A0[k] + (A1[k] - A0[k]) * e) : fin;
          if (q < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      }, 760 + k * 150);
    });
  }

  // язык — список у кнопки, как на главной
  {
    const lb = document.getElementById("lang-b"), lm = document.getElementById("lang-m");
    const open = (o) => { lm.hidden = !o; lb.setAttribute("aria-expanded", String(o)); };
    lb.addEventListener("click", (e) => { e.stopPropagation(); open(lm.hidden); });
    lm.querySelector("button").addEventListener("click", () => open(false));
    document.addEventListener("click", (e) => { if (!lm.hidden && !e.target.closest("#lang")) open(false); });
    addEventListener("keydown", (e) => { if (e.key === "Escape") open(false); });
  }

  // проявление блоков статьи и финала — как экраны теста: снизу из размытия, один раз
  const seen = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("on"); seen.unobserve(e.target); }
  }), { rootMargin: "0px 0px -8% 0px" });
  steps.forEach((s) => seen.observe(s));
  seen.observe(offer);   // финал — так же, как только дошёл до экрана (владелец 09.12: без растворения статьи перед ним)

  // схема проявляется снизу из размытия, когда кадр рилса готов (или если он так и не ответил)
  function reveal() {
    if (pl.classList.contains("on")) return;
    pl.classList.add("boot", "on");
    setTimeout(() => pl.classList.remove("boot"), 1100);   // дальше без перехода: приближение идёт ровно за прокруткой
  }
  setTimeout(reveal, 3500);
  // кадр рилса нужен только на ноутбуке — на телефоне его не грузим. Движок один на все кейсы (cases/scrolly/reel.html): данные кейса
  // встают на место /*CASE-DATA*/, и кадр открывается из blob — как одиночный файл шаблона
  function loadReel() {
    if (!wideQ.matches || fr.hasAttribute("src") || loading) return;
    loading = true;
    fetch(fr.dataset.src).then((r) => (r.ok ? r.text() : Promise.reject(r.status))).then((t) => {
      fr.src = URL.createObjectURL(new Blob([t.replace("/*CASE-DATA*/", () => CJ)], { type: "text/html" }));
    }, () => { loading = false; reveal(); });
  }
  const absTop = (el) => el.getBoundingClientRect().top + scrollY;
  function measure() {   // линия чтения: блок, который её пересёк, ведёт схему
    const wide = wideQ.matches, hh = hdr.offsetHeight, ph = wide ? 0 : pl.offsetHeight;   // телефон: панель со схемой под шапкой
    root.style.setProperty("--ph", ph + "px");
    line = Math.round(wide ? innerHeight * 0.45 : hh + ph + (innerHeight - hh - ph) * 0.32);
    root.style.setProperty("--line", line + "px");
    tops = steps.map(absTop);
    // порог блока — когда он дошёл до линии чтения; блоки, что сразу под титулом и уже выше линии,
    // включаются по очереди с первых пикселей прокрутки: без пустого экрана под шапкой
    const t0 = tops[0] - line, R = innerHeight * 0.5;
    th = tops.map((t) => (t0 < 30 && t - line < R ? 30 + (t - line - t0) * (R - 30) / (R - t0) : t - line));
    const ib = intro.getBoundingClientRect().bottom + scrollY;
    outH = Math.max(1, ib * 0.6);   // титул растворяется за первые 60 % своей высоты
    // телефон: панель выезжает, когда от титула осталась полоса чуть выше самой панели — она её и закрывает, а первая
    // строка статьи уже ниже затемнения под панелью
    showAt = wide ? 0 : Math.max(1, ib - hh - ph - 44);
    // и не позже, чем схема титула начала уходить под шапку: схему видно всё время, панель её подхватывает (владелец 09.12)
    if (!wide && cvp.offsetHeight) showAt = Math.max(1, Math.min(showAt, absTop(cvp) - hh));
    // без пустого хвоста после статьи (владелец 09.12: чёрных пустот нет нигде; так же в шаблоне andre-ai-cases). Ноутбук: схема
    // прилипла справа, пока низ статьи не дошёл до низа экрана, — последние блоки включаются по очереди раньше линии чтения, пока
    // схема ещё на месте; телефон: место дочитать дают лента похожих и финал — хвост, только если их не хватает
    const E = steps[steps.length - 1].getBoundingClientRect().bottom + scrollY, rel = document.querySelector(".rel") || offer;
    if (wide) {
      const lim = E - innerHeight - 24, a = lim - innerHeight * 0.5, last = th[th.length - 1];
      if (last > lim) th = th.map((t) => (t > a ? a + (t - a) * (lim - a) / (last - a) : t));
    }
    // телефон: панель уезжает, когда лента «Похожие кейсы» дошла до неё снизу (за лентой — финал). На высоком экране лента и финал
    // могут не дать столько прокрутки — тогда финал выше ровно на недостающее, иначе панель так и висела бы над концом статьи
    hideAt = wide ? Infinity : absTop(rel) - hh - ph - 16;
    offer.style.minHeight = "";
    if (!wide) {
      const short = innerHeight - hh - ph - 16 + 2 - (root.scrollHeight - tail.offsetHeight - absTop(rel));
      if (short > 0) offer.style.minHeight = offer.offsetHeight + short + "px";
    }
    const thL = th[th.length - 1], rest = root.scrollHeight - E - tail.offsetHeight;
    root.style.setProperty("--tail", (wide ? 0 : Math.max(0, Math.ceil(thL + innerHeight - E - rest))) + "px");
    maxY = Math.max(1, root.scrollHeight - innerHeight);
  }
  function send(t) {
    if (!wideQ.matches) return;   // на телефоне кадр рилса не показывается
    const m = 0;
    t = Math.round(t * 1000) / 1000;
    if (ready && (t !== sentT || m !== sentM)) {
      fr.contentWindow.postMessage({ k: "t", t: t, m: m, w: box.clientWidth, h: box.clientHeight }, "*");
      sentT = t; sentM = m;
    }
  }
  // схема играет сама, в темпе ролика: от того места, где стоит, до конца куска активного блока
  function tick(ts) {
    const dt = lastTs ? Math.min(0.05, (ts - lastTs) / 1000) : 0;
    lastTs = ts;
    cur = Math.min(goal, cur + dt * speed);
    send(cur);
    play = cur < goal ? requestAnimationFrame(tick) : 0;
  }
  function run(from, to, sp) {
    cur = from; goal = to; speed = sp;
    send(cur);
    if (!play) { lastTs = 0; play = requestAnimationFrame(tick); }
  }
  function stop(t) { cancelAnimationFrame(play); play = 0; cur = goal = t; send(t); }
  // скачок по времени ролика: кадр растворяется, схема встаёт на новое место и проявляется — без резкого наезда
  function jump(t, fn) {
    clearTimeout(cutT);
    if (calm.matches || (Math.abs(t - cur) < 0.35 && !box.classList.contains("cut"))) { box.classList.remove("cut"); return fn(); }
    cancelAnimationFrame(play); play = 0;
    box.classList.add("cut");
    cutT = setTimeout(() => { fn(); requestAnimationFrame(() => requestAnimationFrame(() => box.classList.remove("cut"))); }, 320);
  }
  // телефон: состояние веб-схемы по блоку; с общего плана в шаги и обратно — растворение, а в шаги — ещё и с контура процесса,
  // откуда камера сама плавно наезжает на первый шаг (как в кадре рилса на ноутбуке)
  const lead = (i) => i < D.lead;
  function phone(i) {
    if (i === pidx) return;
    const was = pidx;
    pidx = i;
    clearTimeout(pT);
    if (calm.matches || was === -2 || lead(was) === lead(i)) { pp.classList.remove("cut"); return dg.set(i); }
    pp.classList.add("cut");
    pT = setTimeout(() => {
      pp.classList.add("nt");
      dg.set(lead(i) ? i : S0, true);
      void pp.offsetWidth;
      pp.classList.remove("nt", "cut");
      if (!lead(i)) pT = setTimeout(() => dg.set(i), 450);
    }, 300);
  }
  function activeIdx() {
    let i = -1;
    for (let k = 0; k < th.length; k++) if (scrollY >= th[k]) i = k;
    return i;
  }
  function update() {
    raf = 0;
    const y = scrollY, wide = wideQ.matches, p = Math.min(1, Math.max(0, y / maxY));
    bar.style.setProperty("--p", p.toFixed(4));
    glow.style.transform = "translateX(" + (p * root.clientWidth).toFixed(1) + "px)";
    hdr.classList.toggle("sc", y > 8);
    // титул уходит, как экран теста: вверх, в прозрачность и размытие
    intro.style.setProperty("--out", calm.matches ? "0" : Math.min(1, Math.max(0, y / outH)).toFixed(3));
    up.classList.toggle("on", wide ? y > innerHeight * 0.6 : y >= showAt);   // телефон — вместе с панелью
    // и в самом низу страницы — даже если замер разошёлся на пиксели (титул чуть выше, пока докручиваются цифры)
    if (!wide) pl.classList.toggle("in", y >= showAt && y < hideAt && y < root.scrollHeight - innerHeight - 2);
    // ноутбук: на титуле схема издалека — приближается, пока листаешь до первого блока статьи
    else pl.style.setProperty("--near", calm.matches ? "1" : Math.min(1, Math.max(0, y / Math.max(1, th[0]))).toFixed(3));
    const i = activeIdx();
    if (!wide) { idx = -2; return phone(i); }   // телефон: состояние веб-схемы по блоку
    pidx = -2;
    if (i === idx) return;
    idx = i;
    // титул и вступление статьи — итоговый кадр, общий план; схема собирается с «Как было», с первого шага
    if (i < 0 || D.steps[i][0] >= D.poster) return jump(D.poster, () => stop(D.poster));
    const a = D.steps[i][0], end = Math.max(a, D.steps[i][1] - 0.4);   // до наезда на следующий шаг
    if (calm.matches) return stop(end);
    clearTimeout(cutT); box.classList.remove("cut");
    if (cur >= a - 0.6 && cur <= end) run(cur, end, 1);                  // дочитали прошлый блок — схема идёт дальше
    else if (cur < a) run(cur, end, Math.max(1, (end - cur) / 2.5));     // перескочили вперёд — догоняет быстрее
    else {                                                              // назад или с общего плана — кусок блока с начала
      // первый блок после вступления: с контура процесса — камера сама плавно наезжает на первый шаг
      const from = i === D.lead && cur >= D.poster - 0.05 ? Math.min(D.s0, a) : a;
      jump(from, () => run(from, end, 1));
    }
  }
  // телефон: титул — отдельный первый экран, ровно 100svh (владелец 09.12: «титул — страница отдельная, хорошо выровненная»).
  // Схема под цифрами берёт всё свободное место (не больше половины экрана), её окно — по высоте самого общего плана (без пустоты
  // внутри), остаток — поровну над содержимым и под ним (CSS: по центру). Не влезает и 72 px (320 × 568) — схемы на титуле нет,
  // процесс сразу покажет панель под шапкой. Высоты — без transform (offsetHeight): строки титула ещё поднимаются анимацией
  const inC = intro.querySelector(".in-c");
  function fitCover() {
    const vp = cvp.querySelector(".vp");
    if (!vp) return;
    vp.style.height = ""; cvp.style.display = "";
    if (wideQ.matches) return;
    const cs = getComputedStyle(intro), room = parseFloat(cs.minHeight) - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom);
    const h = Math.min(vp.offsetHeight + room - inC.offsetHeight - 4, room * 0.5);
    if (h < 72) cvp.style.display = "none";
    else vp.style.height = Math.floor(h) + "px";
  }
  function trimCover() {   // после раскладки: окно схемы — по её общему плану, лишнее уходит в поля титула
    const vp = cvp.querySelector(".vp"), svg = cvp.querySelector(".ph.act svg");
    if (wideQ.matches || !vp || !svg || !cvp.offsetHeight) return;
    const used = Math.ceil(svg.getBoundingClientRect().height) + 12;
    if (vp.clientHeight - used > 10) { vp.style.height = used + "px"; cv.relayout(); }
  }
  const later = () => { if (!raf) raf = requestAnimationFrame(update); };
  const relayout = () => { loadReel(); fitCover(); dg.relayout(); cv.relayout(); trimCover(); measure(); sentT = null; send(cur); later(); };
  const glide = (top) => scrollTo({ top: top, behavior: calm.matches ? "auto" : "smooth" });
  // начало статьи: первый блок — у верха (на ноутбуке под шапкой, на телефоне сразу под выехавшей панелью со схемой), титул ушёл
  // целиком — без его полупрозрачного следа над статьёй; схема — уже на первом блоке, но ещё не на втором
  const first = () => {
    const hh = hdr.offsetHeight, want = wideQ.matches ? tops[0] - hh - 48 : Math.max(showAt, tops[0] - hh - pl.offsetHeight - 20);
    return Math.ceil(Math.max(th[0] + 2, Math.min(th.length > 1 ? th[1] - 2 : Infinity, want)));
  };
  // титул — отдельный экран (владелец 09.12: «титул — страница отдельная, хорошо выровненная, потом её листать начинаем
  // красиво»): между титулом и статьёй не останавливаемся — прокрутка, что кончилась посередине, плавно доезжает туда, куда шла:
  // вниз — к началу статьи (туда же ведёт «Читать кейс»), вверх — на титул. Пока палец на экране — не вмешиваемся
  let lastY = scrollY, dir = 1, touching = false, settleT = 0;
  function settle() {
    const y = scrollY, a = first();
    if (!touching && y > 2 && y < a - 2) glide(dir > 0 ? a : 0);
  }
  const soon = () => { clearTimeout(settleT); settleT = setTimeout(settle, 160); };
  addEventListener("scroll", () => { const y = scrollY; if (y !== lastY) dir = y > lastY ? 1 : -1; lastY = y; soon(); }, { passive: true });
  addEventListener("touchstart", () => { touching = true; clearTimeout(settleT); }, { passive: true });
  for (const k of ["touchend", "touchcancel"]) addEventListener(k, () => { touching = false; soon(); }, { passive: true });

  addEventListener("scroll", later, { passive: true });
  addEventListener("resize", relayout);
  wideQ.addEventListener("change", relayout);
  const obs = new ResizeObserver(relayout);
  obs.observe(intro);
  obs.observe(box);
  obs.observe(pl);
  addEventListener("message", (e) => {
    if (e.source !== fr.contentWindow || !e.data || e.data.k !== "ready") return;
    ready = true; relayout();
    requestAnimationFrame(() => requestAnimationFrame(reveal));
  });
  // «Читать кейс» — к первому блоку статьи: на ноутбуке он на линии чтения, на телефоне — сразу под панелью
  document.querySelector(".more").addEventListener("click", (e) => {
    e.preventDefault();
    glide(first());
  });
  up.addEventListener("click", () => glide(0));
  if (document.fonts) document.fonts.ready.then(relayout);
  loadReel(); fitCover(); dg.relayout(); cv.set(-1); cv.relayout(); trimCover(); measure(); later();
}

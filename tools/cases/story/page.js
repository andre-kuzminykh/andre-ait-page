/* FR-SITE351…353: страница кейса. Прокрутка ведёт процесс по шагам: какой шаг сейчас — считается по месту на
   странице, без таймеров, поэтому назад он идёт так же, как вперёд. Источник — tools/cases/story/page.js */
{
  const $ = (s, el) => (el || document).querySelector(s), $$ = (s, el) => [...(el || document).querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches, root = document.documentElement;
  const S = JSON.parse($("#data").textContent), run = $("#run"), lis = $$(".sx li"), A = $$(".wk-a .b"), B = $$(".wk-b .b"), lp = $$(".lp");
  const num = $(".ct b"), word = $(".ct span"), up = $("#up"), rel = $(".rel"), bar = $(".progress"), glow = $("b", bar);
  const box = num.parentNode, LEN = Math.max(...S.st.map((s) => s.u ? s.n.length : 1)), WLEN = Math.max(20, ...S.st.map((s) => s.u ? s.w.length : 0));
  let k = -1, v = 0, raf = 0, tick = 0;

  const thou = (x) => String(x).replace(/\B(?=(\d{3})+$)/g, S.sep);
  /* вид и размер того, что стоит крупно: --len — знаков в числе, --wl — в подписи (одна строка на любом телефоне) */
  function dress(el, st) {
    const kind = el.dataset.k = st.q ? "q" : st.i ? "i" : st.k ? "k" : st.h ? "h" : "n";
    el.classList.toggle("ai", st.c === "ai"); el.style.setProperty("--wl", st.k ? st.w.length : WLEN);
    el.style.setProperty("--len", st.q ? Math.max(...st.q.split(" ").map((x) => x.length)) : st.k ? Math.max(3, st.n.length) : LEN);
    return kind;
  }
  /* «4%»: у шрифта знак процента шире цифр и касался их — ему свой просвет */
  const big = (st) => (st.q || st.n).replace("%", "<em>%</em>");
  /* счётчик: досчитывает от прошлого шага; единица своя у каждого шага (минуты → часы → день), в кейсе с равными клетками — часы людей
     в месяц. Не время — вопрос («Спорный случай?»), значок исполнителя или цифра результата — встаёт сразу */
  function count(st) {
    const kind = dress(box, st);
    cancelAnimationFrame(tick); word.textContent = st.w || "";
    if (kind === "i") { num.innerHTML = '<i class="fa-solid ' + st.i + '"></i>'; return; }
    if (kind === "q" || kind === "k") { num.innerHTML = big(st); if (st.k) v = 0; return; }
    const from = v / st.u, to = st.v / st.u, t0 = performance.now(), dec = /[.,]\d$/.test(st.n) ? 1 : 0;
    v = st.v;
    if (calm) { num.textContent = st.n; return; }
    (function go(now) {
      const p = Math.min(1, Math.max(0, (now - t0) / 650)), x = from + (to - from) * (1 - Math.pow(1 - p, 3));
      const [a, b] = x.toFixed(dec).split(".");
      num.textContent = p < 1 ? thou(a) + (b ? S.dot + b : "") : st.n;
      if (p < 1) tick = requestAnimationFrame(go);
    })(t0);
  }
  function show(j) {
    if (j === k) return; k = j;
    const na = A.length, ph = j < na ? "a" : j === na ? "m" : "b", n = j - na - 1;
    run.className = "run is-" + ph;
    A.forEach((b, i) => b.classList.toggle("on", ph !== "a" || i <= j));
    B.forEach((b, i) => b.classList.toggle("on", ph === "m" || ph === "b" && i <= n));
    lp.forEach((l) => l.classList.toggle("on", j >= +l.dataset.s));
    lis.forEach((l, i) => l.classList.toggle("on", i === j));
    count(S.st[j]);
  }
  /* имя шага стоит в бруске, если помещается целиком, иначе там только значок: имя и так — заголовком ниже. Шрифт моноширинный, поэтому место
     считаем по числу знаков, а не меряем: у бруска в это время может идти переход */
  function names() {
    const wk = $(".wk"), rem = parseFloat(getComputedStyle(root).fontSize), pw = parseFloat(getComputedStyle(wk).getPropertyValue("--pw")) * rem;
    const get = (e, n) => parseFloat(e.style.getPropertyValue(n)) || 0;
    A.concat(B).forEach((b) => {
      const W = wk.clientWidth - get(b.parentNode, "--P") * pw, H = wk.clientHeight / rem / (get(b, "--L") || 1);
      const cols = Math.floor(((W * get(b, "--w") / 100 - 6) / rem - 1.4) / 0.572);
      let ok = W > 600 && !b.classList.contains("p"), lines = 1, c = 0;
      $("em", b).textContent.split(/[ \u00a0]/).forEach((x) => { if (x.length > cols) ok = false; if (c && c + 1 + x.length > cols) { lines++; c = x.length; } else c += (c ? 1 : 0) + x.length; });
      b.classList.toggle("nm", ok && lines * 1.24 + 3.15 <= H);
    });
    /* подписи времени: сколько встаёт без наезда — каждая, каждая вторая, третья… */
    $$(".wk-g").forEach((g) => {
      const T = $$("span", g), L = T.filter((s) => s.firstElementChild), W = g.clientWidth, day = L[0] && L[0].className === "d";
      const X = L.map((s) => s.offsetLeft), need = L.map((s) => s.firstElementChild.offsetWidth + 0.8 * rem);
      const on = (m) => L.map((s, i) => day ? i % m === 0 : (i + 1) % m === 0), fits = (i, m) => need[i] <= (day ? (i + m < L.length ? X[i + m] : W) - X[i] : X[i] - (i >= m ? X[i - m] : 0));
      const m = [1, 2, 3, 4, 5, 10].find((m) => { const s = on(m), all = s.filter(Boolean).length; return s.filter((o, i) => o && fits(i, m)).length >= all * 0.7; }) || 10;
      on(m).forEach((o, i) => L[i].firstElementChild.classList.toggle("no", !o || !fits(i, m)));
    });
  }
  /* шаг помещается целиком на любом экране. Крупно у шагов стоит разное: число с подписью, вопрос в две-три строки, значок; место берём по самому
     высокому — иначе на таком шаге число поднималось на подписи времени, а подпись ложилась на исполнителя (владелец 29.12: «все друг на друга
     находит»). Самый длинный не влез — число, имя и текст чуть мельче у всех шагов сразу, чтобы размер не прыгал */
  const kinds = [...new Map(S.st.map((s) => [[s.q, s.k && s.n + s.w, s.i && "i", !s.q && !s.k && !s.i && "n"].join("|"), s])).values()];
  function fit() {
    const tx = $(".tx"), sx = $(".sx"), px = (n) => parseFloat(getComputedStyle(tx)[n]) || 0, one = getComputedStyle(tx).gridTemplateColumns.split(" ").length < 2;
    const try1 = box.cloneNode(true); try1.style.cssText += ";position:absolute;visibility:hidden;min-height:0;width:" + box.offsetWidth + "px"; tx.append(try1);
    for (const f of [1, 0.96, 0.92, 0.88, 0.84, 0.8, 0.76, 0.72]) {
      tx.style.setProperty("--fs", f);
      const ch = Math.max(...kinds.map((s) => {
        const kind = dress(try1, s), b = try1.firstElementChild;
        b.innerHTML = kind === "i" ? '<i class="fa-solid ' + s.i + '"></i>' : big(s);
        try1.lastElementChild.textContent = s.w || ""; return try1.offsetHeight;
      }));
      tx.style.setProperty("--ch", ch + "px");
      if ((one ? ch + px("rowGap") + sx.offsetHeight : Math.max(sx.offsetHeight, ch)) <= tx.clientHeight - px("paddingTop") - px("paddingBottom")) break;
    }
    try1.remove();
  }
  function frame() {
    raf = 0;
    const y = scrollY, h = innerHeight, max = root.scrollHeight - h, r = run.getBoundingClientRect(), N = S.st.length;
    show(Math.max(0, Math.min(N - 1, Math.floor(-r.top / (r.height - h) * N))));
    const p = max > 0 ? Math.min(1, y / max) : 0;
    bar.style.setProperty("--p", p); glow.style.transform = "translateX(" + p * innerWidth + "px)";
    $("#hdr").classList.toggle("sc", y > 8); up.classList.toggle("on", rel.getBoundingClientRect().top < h);   /* «наверх» — у похожих кейсов: выше оно закрывало бы текст */
  }
  run.addEventListener("step", (e) => show(e.detail));   /* сразу к шагу, без прокрутки — проверка вёрстки (tools/qa/case-fit.js) */
  const ask = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener("scroll", ask, { passive: true }); addEventListener("resize", () => { ask(); names(); fit(); dots.fit(); });

  /* часы людей: точка — час (или десять, сто); освободившиеся гаснут волной, оставшиеся — на месте */
  const dots = (() => {
    const c = $(".dots"), g = c.getContext("2d"), n = S.n, left = S.left, cols = S.cols, rows = Math.ceil(n / cols), o = $(".n1");
    let q = calm ? 1 : 0, W = 0, d = 1;
    function draw() {
      const s = W / cols, R = s * 0.33;
      g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, s * rows);
      for (let i = 0; i < n; i++) {
        /* волна — с конца к началу; каждая точка сжимается за десятую долю пути */
        const f = i < left ? 0 : Math.max(0, Math.min(1, (q - (1 - (i - left) / (n - left)) * 0.85) / 0.15)), r = R * (1 - f * 0.68);
        g.fillStyle = f < 1 ? "#ff8a33" : "#5b5868"; g.beginPath(); g.arc((i % cols + 0.5) * s, (Math.floor(i / cols) + 0.5) * s, r, 0, 7); g.fill();
      }
      o.textContent = q < 1 ? thou(Math.round(S.h[0] - (S.h[0] - S.h[1]) * q)) : S.hn;
    }
    function fit() { W = c.clientWidth; d = Math.min(2, devicePixelRatio || 1); c.width = W * d; c.height = c.clientHeight * d; draw(); }
    function play() {
      if (calm) return; const t0 = performance.now() + 500;
      (function go(now) { const p = Math.min(1, Math.max(0, (now - t0) / 2100)); q = p < 0.5 ? 2 * p * p : 1 - Math.pow(2 - 2 * p, 2) / 2; draw(); if (p < 1) requestAnimationFrame(go); })(t0);
    }
    fit(); return { fit, play, c };
  })();

  /* появление: один раз, когда блок вошёл в экран */
  const seen = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("on"); seen.unobserve(e.target); } }), { rootMargin: "0px 0px -12% 0px" });
  /* титул — сразу весь: кнопка у нижнего края телефона иначе ждала бы прокрутки */
  requestAnimationFrame(() => $$(".hero .r").forEach((e) => e.classList.add("on")));
  $$(".r").forEach((e) => seen.observe(e));
  const hit = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { hit.disconnect(); dots.play(); } }), { threshold: 0.6 });
  hit.observe(dots.c);

  /* язык и поиск в шапке — общий /cases/cases.js: второй обработчик тут закрывал бы список в тот же щелчок */
  up.addEventListener("click", () => scrollTo({ top: 0, behavior: calm ? "auto" : "smooth" }));
  names(); fit(); frame(); if (document.fonts) document.fonts.ready.then(() => { names(); fit(); });
}

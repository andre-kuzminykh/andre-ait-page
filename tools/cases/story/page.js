/* FR-SITE351: страница кейса, новый вид (образец — md18-02). Прокрутка ведёт процесс по шагам: какой шаг сейчас — считается по месту на
   странице, без таймеров, поэтому назад он идёт так же, как вперёд. Источник — tools/cases/story/page.js */
{
  const $ = (s, el) => (el || document).querySelector(s), $$ = (s, el) => [...(el || document).querySelectorAll(s)];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches, root = document.documentElement;
  const S = JSON.parse($("#data").textContent), run = $("#run"), lis = $$(".sx li"), A = $$(".wk-a .b"), B = $$(".wk-b .b"), lp = $$(".lp");
  const num = $(".ct b"), word = $(".ct span"), up = $("#up"), bar = $(".progress"), glow = $("b", bar);
  let k = -1, v = 0, raf = 0, tick = 0;

  /* счётчик: досчитывает от прошлого шага; единица своя у каждого шага (минуты → часы → день) */
  function count(st) {
    const from = v / st.u, to = st.v / st.u, t0 = performance.now(), dec = String(st.n).match(/[.,](\d+)/) ? 1 : 0;
    cancelAnimationFrame(tick); v = st.v; word.textContent = st.w;
    if (calm) { num.textContent = st.n; return; }
    (function go(now) {
      const p = Math.min(1, Math.max(0, (now - t0) / 650)), x = from + (to - from) * (1 - Math.pow(1 - p, 3));
      num.textContent = p < 1 ? x.toFixed(dec).replace(".", S.dot) : st.n;
      if (p < 1) tick = requestAnimationFrame(go);
    })(t0);
  }
  function show(j) {
    if (j === k) return; k = j;
    const na = A.length, ph = j < na ? "a" : j === na ? "m" : "b", n = j - na - 1;
    run.className = "run is-" + ph;
    A.forEach((b, i) => b.classList.toggle("on", ph !== "a" || i <= j));
    B.forEach((b, i) => b.classList.toggle("on", ph === "m" || ph === "b" && i <= n));
    lp.forEach((l) => l.classList.toggle("on", ph === "a" && j >= +l.dataset.s));
    lis.forEach((l, i) => l.classList.toggle("on", i === j));
    count(S.st[j]);
  }
  /* имя шага стоит в бруске, если помещается целиком, иначе там только значок: имя и так — заголовком ниже. Шрифт моноширинный, поэтому место
     считаем по числу знаков, а не меряем: у бруска в это время может идти переход */
  function names() {
    const wk = $(".wk"), rem = parseFloat(getComputedStyle(root).fontSize), W = wk.clientWidth, H = wk.clientHeight / rem;
    A.concat(B).forEach((b) => {
      const cols = Math.floor(((W * parseFloat(b.style.getPropertyValue("--w")) / 100 - 6) / rem - 1.4) / 0.572);
      let ok = W > 600, lines = 1, c = 0;
      $("em", b).textContent.split(/[ \u00a0]/).forEach((x) => { if (x.length > cols) ok = false; if (c && c + 1 + x.length > cols) { lines++; c = x.length; } else c += (c ? 1 : 0) + x.length; });
      b.classList.toggle("nm", ok && lines * 1.24 + 3.15 <= H);
    });
  }
  function frame() {
    raf = 0;
    const y = scrollY, h = innerHeight, max = root.scrollHeight - h, r = run.getBoundingClientRect(), N = S.st.length;
    show(Math.max(0, Math.min(N - 1, Math.floor(-r.top / (r.height - h) * N))));
    const p = max > 0 ? Math.min(1, y / max) : 0;
    bar.style.setProperty("--p", p); glow.style.transform = "translateX(" + p * innerWidth + "px)";
    $("#hdr").classList.toggle("sc", y > 8); up.classList.toggle("on", r.bottom < h);   /* «наверх» — после сцены: на ней оно закрывало бы текст шага */
  }
  const ask = () => { if (!raf) raf = requestAnimationFrame(frame); };
  addEventListener("scroll", ask, { passive: true }); addEventListener("resize", () => { ask(); names(); dots.fit(); });

  /* часы людей: точка — час; освободившиеся гаснут волной, оставшиеся — на месте */
  const dots = (() => {
    const c = $(".dots"), g = c.getContext("2d"), n = S.h[0], left = S.h[1], cols = S.cols, rows = Math.ceil(n / cols), o = $(".n1");
    let q = calm ? 1 : 0, W = 0, d = 1;
    function draw() {
      const s = W / cols, R = s * 0.33;
      g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, s * rows);
      for (let i = 0; i < n; i++) {
        /* волна — с конца к началу; каждая точка сжимается за десятую долю пути */
        const f = i < left ? 0 : Math.max(0, Math.min(1, (q - (1 - (i - left) / (n - left)) * 0.85) / 0.15)), r = R * (1 - f * 0.68);
        g.fillStyle = f < 1 ? "#ff8a33" : "#5b5868"; g.beginPath(); g.arc((i % cols + 0.5) * s, (Math.floor(i / cols) + 0.5) * s, r, 0, 7); g.fill();
      }
      o.textContent = thou(Math.round(n - (n - left) * q));
    }
    const thou = (x) => String(x).replace(/\B(?=(\d{3})+$)/g, S.sep);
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
  names(); frame();
}

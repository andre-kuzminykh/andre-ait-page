/* FR-SITE288: собрано tools/build_case_flows.py из andre-ai-cases/reels/scrolly — правьте там */
// Веб-схема процесса «было → стало» по данным движка рилса (модель — scrolly/build.py, window.__MODEL).
//   const dg = Diagram(panel, M, { horizontal: () => bool });   dg.set(i) — состояние по блоку статьи i (-1 — шапка)
// Ноутбук: схема колонкой сверху вниз, плашки в карточках. Телефон (horizontal): лентой слева направо, счётчики над
// ней; в карточке только операция, плашки срока, часов и денег выпрыгивают из неё наружу, с эмодзи.
// Шапка: итог «Стало» и итоговые цифры; дальше цифры не повторяются — докручиваются вслед за схемой.
// Состояния: контур «Было» → шаги по одному (наезд, плашки всплывают, счётчики докручиваются) → общий план →
// перестройка (карточки переезжают, сливаются, новые появляются) → шаги «Стало» → люди → «Итог» крупно → общий план.
// ── числа — как в движке рилса (FMT.ru): сроки в единице ролика, часы людей, деньги, шаги агентов («4 из 8») ──
// Отдельно от Diagram — ими же докручивает итоги обложка страницы (page.html)
function DiagramFmt(M) {   // FR-SITE288: язык страницы, $ на обоих языках (FR-SITE302, 303), первая цифра — метрика кейса (tools/build_case_flows.py)
  const en = M.lang === "en", dot = en ? "." : ",";
  const F = {
    num(v, f) { const fl = Math.floor(v), n = Math.round(v), a = n % 10, b = n % 100;
      if (fl > 0 && Math.abs(v - fl - 0.5) < 0.15) return fl + dot + "5 " + f[1];
      if (en) return n + " " + f[n === 1 ? 0 : 1];
      return n + " " + f[a === 1 && b !== 11 ? 0 : a >= 2 && a <= 4 && (b < 12 || b > 14) ? 1 : 2]; },
    days(d) { return d > 0 && d < 0.75 ? F.durHour(d * 8) : F.num(d, en ? ["day", "days"] : ["день", "дня", "дней"]); },
    weeks(d) { return d < 4.5 ? F.days(d) : F.num(d / 5, en ? ["week", "weeks"] : ["неделя", "недели", "недель"]); },
    durHour(h) { return h < 1 ? Math.round(h * 60) + (en ? " min" : " мин") : String(Math.round(h * 10) / 10).replace(".", dot) + (en ? " h" : " ч"); },
    durMin(m) { return m < 1 ? Math.round(m * 60) + (en ? " s" : " с") : String(Math.round(m * (m < 10 ? 10 : 1)) / (m < 10 ? 10 : 1)).replace(".", dot) + (en ? " min" : " мин"); },
    th(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, en ? "," : "\u00a0"); },   // тысячи — как у денег (FR-SITE320)
    hours(h) { const fl = Math.floor(h);
      return (h > 0 && h < 1 ? String(Math.round(h * 10) / 10).replace(".", dot) : Math.abs(h - fl - 0.5) < 0.15 ? F.th(fl) + dot + "5" : F.th(Math.round(h))) + (en ? " h" : " ч"); },
    money(v) { return "$" + F.th(Math.round(v / 80)); }
  };
  // метрика кейса: модель страницы ведёт её от 0 («было») к 1 («стало») — число докручивается, если у обоих одна запись (14% → 8%)
  const KP = M.kpi && M.kpi.map((s) => /^(\D*?)(\d+(?:[.,]\d+)?)(\D*)$/.exec(s)),
    KI = KP && KP[0] && KP[1] && KP[0][1] === KP[1][1] && KP[0][3] === KP[1][3],
    kn = (x) => parseFloat(x.replace(",", ".")), kd = (x) => (x.split(/[.,]/)[1] || "").length;
  const KPI = (v) => {
    if (v <= 0.001 || v >= 0.999 || !KI) return M.kpi[v < 0.5 ? 0 : 1];
    const a = kn(KP[0][2]), b = kn(KP[1][2]), d = Math.max(kd(KP[0][2]), kd(KP[1][2]));
    return KP[0][1] + (a + (b - a) * v).toFixed(d).replace(".", KP[0][2].indexOf(",") >= 0 || KP[1][2].indexOf(",") >= 0 ? "," : ".") + KP[0][3];
  };
  const DUR = M.kpi ? KPI : M.unit === "hour" ? F.durHour : M.unit === "min" ? F.durMin : M.unit === "week" ? F.weeks : F.days;
  const HRS = M.unit === "min" ? F.durMin : F.hours;
  return [(v) => DUR(v), (v) => HRS(v), (v) => F.money(v), (v) => Math.round(v) + M.of + M.SB.n];
}
function Diagram(panel, M, opts) {
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  panel.innerHTML = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><linearGradient id="gAI" x1="0" y1="0" x2="1" y2="1">' +
    '<stop offset="0" stop-color="#8854F3"/><stop offset="1" stop-color="#F97316"/></linearGradient></defs></svg>' +
    '<div class="bar" aria-hidden="true"></div><div class="vp"><div class="world"></div></div><div class="board" aria-hidden="true"></div>';
  const bar = panel.querySelector(".bar"), vp = panel.querySelector(".vp"), world = panel.querySelector(".world"), board = panel.querySelector(".board");

  const FMT = DiagramFmt(M);

  const ICON = {
    human: '<circle cx="12" cy="7.2" r="4.4"/><path d="M3.6 21.4c0-4.9 3.8-8 8.4-8s8.4 3.1 8.4 8c0 .6-.4.9-.9.9H4.5c-.5 0-.9-.3-.9-.9z"/>',
    ai: '<rect x="11" y="1.6" width="2" height="4" rx="1"/><circle cx="12" cy="2.4" r="1.6"/><path fill-rule="evenodd" d="M6.6 6.4h10.8c1.9 0 3.4 1.5 3.4 3.4v7.6c0 1.9-1.5 3.4-3.4 3.4H6.6c-1.9 0-3.4-1.5-3.4-3.4V9.8c0-1.9 1.5-3.4 3.4-3.4zm2.6 5.1a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4zm5.6 0a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4zM9 17.2h6v1.4H9z"/><rect x="0.6" y="11" width="1.8" height="5" rx=".9"/><rect x="21.6" y="11" width="1.8" height="5" rx=".9"/>'
  };
  const BOLT = '<svg viewBox="0 0 24 24"><path fill="#fff" d="M13.4 2 4.6 13.3h6.2L9.9 22l9.5-12.4h-6.4z"/></svg>';

  // ── карточки: одна на шаг «Было» (едет на место своего шага «Стало», сливается или исчезает) и по одной на новый шаг ──
  const ents = [], entB = [];
  M.A.forEach((o, i) => ents.push({ a: i, b: o.carry, fuse: o.fuse }));
  M.B.forEach((s, j) => { if (s.isNew) ents.push({ a: -1, b: j, fuse: -1 }); });
  function face(cls, s, x) {
    return '<div class="face ' + cls + '"><span class="ic"><svg viewBox="0 0 24 24">' + ICON[x] + '</svg></span><span class="tx"><b class="nm">' + esc(s.ru) +
      '</b><span class="who">' + esc(s.w) + "</span>" + (s.chips ? '<span class="chips">' + s.chips.map((c, k) =>
        '<span class="c ' + "thm"[k] + '"><i>' + c[0] + "</i>" + esc(c[1]) + "</span>").join("") + "</span>" : "") + "</span></div>";
  }
  ents.forEach((e) => {
    const A = e.a >= 0 ? M.A[e.a] : null, B = e.b >= 0 ? M.B[e.b] : null;
    const el = document.createElement("div");
    el.className = "card" + (B && B.x !== "human" ? " ai" : "") + (A && A.alt ? " alta" : "") + (B && B.alt ? " altb" : "");
    el.innerHTML = (A ? face("fa", A, "human") : "") + (B ? face("fb", B, B.x) : "") + (A && A.auto ? '<i class="mk">' + BOLT + "</i>" : "") +
      (B && (B.merged || (B.isNew && !B.alt)) ? '<i class="tag">' + esc(B.merged ? B.from.length + " " + M.merged : M.added) + "</i>" : "");
    e.el = el;
    if (e.b >= 0) entB[e.b] = e;
  });
  const frs = M.stages.map((name) => { const f = document.createElement("div"); f.className = "fr"; f.innerHTML = "<b>" + esc(name) + "</b>"; return f; });
  const phs = [0, 1, 2, 3].map((k) => { const p = document.createElement("div"); p.className = "ph" + (k > 1 ? " w" : ""); return p; });
  frs.forEach((f) => world.appendChild(f));
  phs.forEach((p) => world.appendChild(p));
  ents.forEach((e) => world.appendChild(e.el));

  // ── итоги: строка счётчиков над схемой и крупный «Итог» ──
  bar.innerHTML = M.caps.map(() => '<div class="mt"><b class="mv">—</b><s class="mo"></s><span class="mc"></span></div>').join("");
  const mts = [...bar.children].map((m) => ({ v: m.querySelector(".mv"), o: m.querySelector(".mo"), c: m.querySelector(".mc") }));
  const SAv = [M.SA.days, M.SA.h, M.SA.usd], SBv = [M.SB.days, M.SB.h, M.SB.usd];
  mts.forEach((m, k) => { m.o.textContent = k < 3 ? FMT[k](SAv[k]) : ""; });
  board.innerHTML = '<p class="bh">' + (M.lang === "en" ? "Result" : "Итог") + '</p>' + M.mets.map((m, k) => '<div class="br">' + (M.em && M.em[k] ? '<i class="be">' + M.em[k] + "</i>" : "") + '<div class="bv">' + (m.old ? '<s class="bo">' + esc(m.old) + "</s>" : "") +
    '<b class="bn">' + esc(m.now) + '</b></div><span class="bc">' + esc(m.caps[1] || m.caps[0]) + "</span></div>").join("");
  const brs = [...board.querySelectorAll(".br")].map((el) => ({ el, n: el.querySelector(".bn"), shown: false }));

  // ── раскладка ──
  // колонка (ноутбук): этапы сверху вниз, шаги колонкой; связи — по «хребту» через значки исполнителей,
  //   одновременные шаги и ветка — со сдвигом вправо, вход в них — по правой линии;
  // лента (телефон): этапы слева направо, ряд шагов — столбик; связи — по линии через значки, одновременные шаги
  //   и ветка — под первым шагом ряда, циклы — дугой сверху.
  let hz = false, Wd = 520, G = {}, lay = [null, null], wl = [null, null], cur = null, sweep = 0;
  const lanes = (rows) => { const k = []; rows.forEach((r) => r.forEach((i, q) => { k[i] = q; })); return k; };
  const LN = [lanes(M.rowsA), lanes(M.rowsB)];
  const xOf = (ph, i) => (LN[ph][i] ? G.LG + G.IND : G.LG);
  const wOf = (ph, i) => (hz ? G.CW : Wd - G.RG - xOf(ph, i));
  const hOf = (ph, i) => (ph ? entB[i].h[1] : ents[i].h[0]);
  const CHIPS = 34;   // лента: полоса плашек под карточкой
  const hhOf = (ph, i) => hOf(ph, i) + (hz && (ph ? M.B : M.A)[i].chips ? CHIPS : 0);

  function layoutV(ph) {
    const items = ph ? M.B : M.A, rows = ph ? M.rowsB : M.rowsA, pos = [], frames = [];
    let y = 0, any = false;
    M.stages.forEach((name, si) => {
      const rs = rows.filter((r) => items[r[0]].stage === si);
      if (!rs.length) return;
      if (any) y += 22;
      any = true;
      const top = y;
      y += 40;
      rs.forEach((row, r) => {
        const fork = row.length > 1, alt = row.some((i) => items[i].alt), loop = items[row[0]].loop && row[0] > 0;
        if (r) y += alt ? 68 : fork ? 46 : loop ? 56 : 36;
        else if (fork) y += alt ? 30 : 18;
        row.forEach((i, k) => {
          if (k) y += items[i].alt ? 34 : 42;
          pos[i] = { x: xOf(ph, i), y: y, w: wOf(ph, i), h: hOf(ph, i) };
          y += hOf(ph, i);
        });
      });
      y += 16;
      frames[si] = { x: -10, y: top, w: Wd + 20, h: y - top };
    });
    return { pos: pos, frames: frames, w: Wd, h: y };
  }
  function layoutH(ph) {
    const items = ph ? M.B : M.A, rows = ph ? M.rowsB : M.rowsA, pos = [], frames = [];
    let x = 0, any = false, maxY = 0;
    M.stages.forEach((name, si) => {
      const rs = rows.filter((r) => items[r[0]].stage === si);
      if (!rs.length) return;
      if (any) x += 20;
      any = true;
      const left = x;
      x += 14;
      rs.forEach((row, r) => {
        const fork = row.length > 1;
        if (r) x += 46 + (fork ? 24 : 0);
        else if (fork) x += 16;
        let y = G.TOP;
        row.forEach((i, k) => {
          if (k) y += 36;
          pos[i] = { x: x, y: y, w: G.CW, h: hOf(ph, i), hh: hhOf(ph, i) };
          y += hhOf(ph, i);
        });
        maxY = Math.max(maxY, y);
        x += G.CW;
      });
      x += 14;
      frames[si] = { x: left, y: 0, w: x - left };
    });
    frames.forEach((f) => { if (f) f.h = maxY + 14; });
    return { pos: pos, frames: frames, w: x, h: maxY + 14 };
  }

  // лента целиком: та же лента, порезанная на строки по ширине окна (цикл со своим шагом не разрывается);
  // масштаб — самый крупный, при котором все строки помещаются в окно
  function wrapAt(ph, lw) {
    const S = lay[ph], items = ph ? M.B : M.A, rows = ph ? M.rowsB : M.rowsA, gap = 34, lh = S.h;
    const units = [];
    rows.forEach((row, r) => {
      const x = S.pos[row[0]].x;
      if (r && items[row[0]].loop) { const u = units[units.length - 1]; u.push(r); u.r = x + G.CW + 36; }
      else { const u = [r]; u.l = x - 36; u.r = x + G.CW + 36; units.push(u); }
    });
    const lines = [];
    units.forEach((u) => {
      const ln = lines[lines.length - 1];
      if (ln && u.r - ln.l <= lw) { ln.u.push(u); ln.r = u.r; } else lines.push({ l: u.l, r: u.r, u: [u] });
    });
    const pos = [], segs = [];
    lines.forEach((ln, k) => {
      const dx = -ln.l, dy = k * (lh + gap);
      ln.u.forEach((u) => u.forEach((r) => rows[r].forEach((i) => { const p = S.pos[i]; pos[i] = { x: p.x + dx, y: p.y + dy, w: p.w, h: p.h, hh: p.hh }; })));
      M.stages.forEach((nm, si) => {   // рамки этапов — кусками по строкам
        const xs = [];
        ln.u.forEach((u) => u.forEach((r) => { if (items[rows[r][0]].stage === si) xs.push(S.pos[rows[r][0]].x + dx); }));
        if (xs.length) segs.push({ x: Math.min(...xs) - 14, y: dy, w: Math.max(...xs) - Math.min(...xs) + G.CW + 28, h: lh });
      });
    });
    return { pos: pos, frames: [], segs: segs, n: lines.length, w: Math.max(...lines.map((ln) => ln.r - ln.l)), h: lines.length * lh + (lines.length - 1) * gap, lh: lh, gap: gap };
  }
  // на каждое число строк — самая узкая раскладка (строки ровнее), из них — та, что даёт самый крупный масштаб
  function wrapH(ph, VW, H) {
    let best = null;
    for (let n = 1; n <= 6; n++) {
      let lo = 0, hi = lay[ph].w + 60;
      for (let it = 0; it < 22; it++) { const mid = (lo + hi) / 2; if (wrapAt(ph, mid).n <= n) hi = mid; else lo = mid; }
      const w = wrapAt(ph, hi);
      w.s = Math.min(1, (VW - 16) / w.w, (H - 6) / w.h);
      if (!best || w.s > best.s + 0.005) best = w;
    }
    return best;
  }

  function buildPhase(ph, wr) {
    const L = wr ? wl[ph] : lay[ph], items = ph ? M.B : M.A, rows = ph ? M.rowsB : M.rowsA, hs = wr ? 2 : 1;
    const col = (j) => (ph && items[j].x !== "human" ? "#F97316" : "#8854F3");
    const bot = (i) => L.pos[i].y + L.pos[i].h, right = (i) => L.pos[i].x + L.pos[i].w;
    const pts = (a) => a.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
    const out = [], lbl = [];
    const g = (j, inner) => out.push('<g class="e" data-j="' + j + '" style="--c:' + col(j) + '">' + inner + "</g>");
    const a = 5.5 * hs, b = 9 * hs;
    const head = (x, y, dir) => (dir === "d" ? [[x - a, y - b], [x + a, y - b], [x, y]] : dir === "r" ? [[x - b, y - a], [x - b, y + a], [x, y]]
      : [[x + b, y - a], [x + b, y + a], [x, y]]);
    const line = (d, ah, j) => g(j, '<path class="bs" d="' + d + '"/><path class="hi" pathLength="1" d="' + d + '"/><polygon class="ah" points="' + pts(ah) + '"/>');
    // общий план: углы ломаной — дугами (радиус не больше половины соседних отрезков, короткие изломы развилок остаются)
    const R = wr ? 18 : 0, xy = (q) => q[0].toFixed(1) + " " + q[1].toFixed(1);
    const path = (p) => {
      let d = "M" + xy(p[0]);
      for (let k = 1; k < p.length - 1; k++) {
        const a = p[k - 1], b = p[k], c = p[k + 1], l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1]);
        const r = Math.min(R, l1 / 2, l2 / 2);
        if (r < 1) { d += " L" + xy(b); continue; }
        d += " L" + xy([b[0] - (b[0] - a[0]) / l1 * r, b[1] - (b[1] - a[1]) / l1 * r]) + " Q" + xy(b) + " " +
          xy([b[0] + (c[0] - b[0]) / l2 * r, b[1] + (c[1] - b[1]) / l2 * r]);
      }
      return d + (p.length > 1 ? " L" + xy(p[p.length - 1]) : "");
    };
    const edge = (p, j, dir) => {
      const last = p[p.length - 1];
      line(path(p), head(last[0], last[1], dir), j);
    };
    const diamond = (x, y, j) => g(j, '<rect class="dm" x="' + (x - a) + '" y="' + (y - a) + '" width="' + 2 * a + '" height="' + 2 * a + '" transform="rotate(45 ' + x + " " + y + ')"/>');
    if (wr) L.segs.forEach((f) => out.push('<rect class="frw" x="' + f.x + '" y="' + f.y + '" width="' + f.w + '" height="' + f.h + '" rx="18"/>'));
    const label = (x, y, text, j, cls) => lbl.push('<span class="lb ' + cls + '" data-j="' + j + '" style="left:' + x.toFixed(1) + "px;top:" + y.toFixed(1) +
      "px;--c:" + col(j) + '">' + esc(text) + "</span>");
    rows.forEach((row, r) => {
      const first = L.pos[row[0]], prev = r ? rows[r - 1] : null, alt = row.find((i) => items[i].alt), j0 = row[0];
      if (!hz) {
        const SX = G.SX, BX = Wd - G.RG / 2, same = prev && items[prev[0]].stage === items[j0].stage;
        const mid = same ? (bot(prev[prev.length - 1]) + first.y) / 2 : first.y - (alt != null ? 24 : 16);
        // выходы из ряда выше: верхний шаг — вниз по хребту, одновременные — влево на хребет; ветка дальше не идёт
        const outs = prev ? prev.filter((i) => !items[i].alt).map((i) => (i === prev[0] ? [[SX, bot(i)], [SX, mid]]
          : [[L.pos[i].x, bot(i) - 16], [SX, bot(i) - 16], [SX, mid]])) : [[[SX, mid]]];
        row.forEach((j, k) => {
          const p = L.pos[j];
          if (!k && !prev) return;
          const into = !k ? [[SX, p.y - 1]] : [[BX, mid], [BX, p.y + 22], [p.x + p.w + 1, p.y + 22]];
          outs.forEach((o) => edge(o.concat(into), j, k ? "l" : "d"));
          if (k && items[j].par) label(SX + 14, (bot(row[k - 1]) + p.y) / 2, M.par, j, "");
        });
        if (alt != null) {   // развилка: вопрос на хребте, «нет» — вниз к первому шагу, «да» — к ветке
          diamond(SX, mid, alt);
          label(SX + 14, mid, items[alt].alt, alt, "");
          label(SX - 7, (mid + first.y) / 2 + 2, M.no, j0, "t r");
          label(BX - 6, mid - 4, M.yes, alt, "t r b");
        }
        if (items[j0].loop && j0 > 0) {   // цикл: дуга слева — от шага обратно к шагу над ним
          const a = L.pos[j0], b = L.pos[j0 - 1], x1 = a.x, y1 = a.y + 20, x0 = b.x, y0 = bot(j0 - 1) - 20, xc = Math.min(x0, x1) - 27;
          line("M" + x1 + " " + y1 + " C" + xc + " " + y1 + " " + xc + " " + y0 + " " + x0 + " " + y0, head(x0, y0, "r"), j0);
          label(SX + 14, (bot(j0 - 1) + a.y) / 2, "↻ " + items[j0].loop, j0, "");
        }
      } else {
        const SY = first.y + G.IY, mid = prev ? (right(prev[0]) + first.x) / 2 : first.x - 14;
        if (prev && first.x < right(prev[0])) {   // перенос строки: из конца строки вниз, под строкой влево, в начало следующей
          const SYp = L.pos[prev[0]].y + G.IY, ex = right(prev[0]) + 28, en = first.x - 28, yb = L.pos[prev[0]].y - G.TOP + L.lh + L.gap / 2;
          const outs = prev.filter((i) => !items[i].alt).map((i) => (i === prev[0] ? [[right(i), SYp], [ex, SYp]] : [[right(i), L.pos[i].y + G.IY], [ex, L.pos[i].y + G.IY]]));
          row.forEach((j, k) => {
            const p = L.pos[j], into = !k ? [[en, SY], [p.x - 1, SY]] : [[en, p.y + G.IY], [p.x - 1, p.y + G.IY]];
            outs.forEach((o) => edge(o.concat([[ex, yb], [en, yb]], into), j, "r"));
          });
          if (alt != null) diamond(en, SY, alt);
          return;
        }
        // выходы из столбика слева: первый шаг — прямо по линии, одновременные — вправо и вверх на линию
        const outs = prev ? prev.filter((i) => !items[i].alt).map((i) => (i === prev[0] ? [[right(i), SY], [mid, SY]]
          : [[right(i), L.pos[i].y + G.IY], [mid - 7, L.pos[i].y + G.IY], [mid - 7, SY], [mid, SY]])) : [[[mid, SY]]];
        row.forEach((j, k) => {
          const p = L.pos[j];
          if (!k && !prev) return;
          const into = !k ? [[p.x - 1, SY]] : [[mid + 7, SY], [mid + 7, p.y + G.IY], [p.x - 1, p.y + G.IY]];
          outs.forEach((o) => edge(o.concat(into), j, "r"));
          if (k) label(p.x + 10, (L.pos[row[k - 1]].y + L.pos[row[k - 1]].hh + p.y) / 2, items[j].alt ? items[j].alt + " — " + M.yes : M.par, j, "");
        });
        if (alt != null) { diamond(mid, SY, alt); label(mid + 7, SY - 6, M.no, j0, "t b"); }
        if (items[j0].loop && j0 > 0) {   // цикл: дуга сверху — от шага обратно к шагу слева
          const a = L.pos[j0], b = L.pos[j0 - 1], x1 = a.x + 26, y1 = a.y, x0 = b.x + b.w - 26, y0 = b.y, yc = Math.min(y0, y1) - 32;
          line("M" + x1 + " " + y1 + " C" + x1 + " " + yc + " " + x0 + " " + yc + " " + x0 + " " + y0, head(x0, y0, "d"), j0);
          label((x0 + x1) / 2, yc - 6, "↻ " + items[j0].loop, j0, "c");
        }
      }
    });
    phs[ph + (wr ? 2 : 0)].innerHTML = '<svg width="' + L.w + '" height="' + L.h + '">' + out.join("") + "</svg>" + (wr ? "" : lbl.join(""));
  }

  const fitNm = (e) => {
    e.el.style.width = Math.min(e.a >= 0 ? wOf(0, e.a) : 1e4, e.b >= 0 ? wOf(1, e.b) : 1e4) + "px";
    e.el.querySelectorAll(".nm").forEach((n) => {
      n.style.fontSize = "";
      let f = parseFloat(getComputedStyle(n).fontSize);
      while (f > 10 && n.scrollWidth > n.clientWidth + 0.5) { f -= 0.5; n.style.fontSize = f + "px"; }
    });
  };
  function relayout() {
    hz = !!opts.horizontal();
    panel.classList.toggle("hz", hz);
    if (!vp.clientWidth) return;   // панель скрыта — разложим, когда покажется
    G = hz ? { CW: Math.round(Math.min(220, Math.max(190, vp.clientWidth * 0.56))), TOP: 56, IY: 22 }
      : { LG: 24, RG: 24, IND: 46, SX: 24 + 25.5 };
    Wd = hz ? G.CW : Math.max(260, Math.min(600, vp.clientWidth - 28));
    world.classList.add("nt");
    ents.forEach((e) => {   // высота карточки — по самому высокому лицу при её ширине в каждой схеме
      e.h = [0, 0];
      e.el.style.transform = "none";
      fitNm(e);
      if (e.a >= 0) { e.el.style.width = wOf(0, e.a) + "px"; e.h[0] = e.el.offsetHeight; }
      if (e.b >= 0) { e.el.style.width = wOf(1, e.b) + "px"; e.h[1] = e.el.offsetHeight; }
    });
    lay = hz ? [layoutH(0), layoutH(1)] : [layoutV(0), layoutV(1)];
    // лента: окно ровно по высоте схемы в натуральную величину (не больше 40% экрана) — без пустоты вокруг
    if (hz) panel.style.setProperty("--vph", Math.round(Math.min(Math.max(lay[0].h, lay[1].h) + 10, Math.max(150, innerHeight * 0.4))) + "px");
    else panel.style.removeProperty("--vph");
    buildPhase(0); buildPhase(1);
    wl = hz ? [wrapH(0, vp.clientWidth, vp.clientHeight), wrapH(1, vp.clientWidth, vp.clientHeight)] : [null, null];
    if (hz) { buildPhase(0, true); buildPhase(1, true); } else { phs[2].innerHTML = phs[3].innerHTML = ""; }
    frs.forEach((f) => { const b = f.querySelector("b"); b.style.left = (hz ? 12 : G.SX + 24) + "px"; });
    if (cur) apply();
    void world.offsetWidth;
    world.classList.remove("nt");
  }

  // ── состояние схемы по блоку статьи ──
  const lastA = M.A.length - 1, lastB = M.B.length - 1;
  function derive(st) {
    const n = st ? st.n : -1;
    switch (st ? st.k : "hero") {
      case "ops": return { ph: 0, a: n, b: -1, focus: n };
      case "overview": return { ph: 0, a: lastA, b: -1, whole: true };
      case "switch": return { ph: 1, a: lastA, b: -1, whole: true };
      case "tobe": return { ph: 1, a: lastA, b: n, focus: n };
      case "tobeall": return { ph: 1, a: lastA, b: lastB, whole: true };
      case "human": return { ph: 1, a: lastA, b: lastB, hum: true, old: true, whole: true };
      case "totals": return { ph: 1, a: lastA, b: lastB, board: Math.max(0, n), old: true, whole: true };
      case "end": return { ph: 1, a: lastA, b: lastB, old: true, pass: true };   // в конце камера проезжает ленту и снова показывает её целиком
      case "start": return { ph: 0, a: -1, b: -1, whole: true };   // вступление: контур процесса «Было», счётчики с нуля
      default: return { ph: 1, a: lastA, b: lastB, old: true, whole: true };   // шапка: итог «Стало» и итоговые цифры
    }
  }
  function totals(S) {   // как счётчики ролика: «Было» копится по шагам, «Стало» — от «Было» минус то, что забрал шаг
    if (S.ph === 0) {
      const v = [0, 0, 0, 0];
      M.A.forEach((o, i) => { if (i <= S.a) { v[0] += o.days; v[1] += o.h; v[2] += o.usd; if (o.auto) v[3]++; } });
      return { v: v, cap: 0 };
    }
    const v = [M.SA.days - M.goneD.days, M.SA.h - M.goneD.h, M.SA.usd - M.goneD.usd, 0];
    M.B.forEach((s, j) => { if (j <= S.b) { v[0] -= s.dlt.days; v[1] -= s.dlt.h; v[2] -= s.dlt.usd; if (s.auto) v[3]++; } });
    if (S.b >= lastB) { v[0] = SBv[0]; v[1] = SBv[1]; v[2] = SBv[2]; }
    return { v: v.map((x) => Math.max(0, x)), cap: 1 };
  }

  // счётчики плавно докручиваются до новой цифры и подпрыгивают
  let shown = [null, null, null, null], from = [], tgt = [null, null, null, null], capI = 0, t0 = 0, cnt = 0;
  const txt = (k, x) => (x == null ? "—" : k < 3 ? FMT[k](x) : capI ? Math.round(x) + M.of + M.SB.n : String(Math.round(x)));
  function countTick(now) {
    const q = calm.matches ? 1 : Math.min(1, (now - t0) / 850), e = 1 - Math.pow(1 - q, 3);
    mts.forEach((m, k) => {
      const f = from[k] == null ? 0 : from[k];
      shown[k] = tgt[k] == null ? null : f + (tgt[k] - f) * e;
      m.v.textContent = txt(k, shown[k]);
    });
    cnt = q < 1 ? requestAnimationFrame(countTick) : 0;
  }
  let fitW = 0;
  const fitBar = () => {
    const W = bar.clientWidth;
    if (!W || W === fitW) return;
    fitW = W;
    const keep = mts.map((m) => m.v.textContent);
    const L = mts.map((m, k) => (k < 3 ? [SAv[k], SBv[k]].flatMap((x) => [FMT[k](x), FMT[k](Math.floor(x) + 0.5)]) : [])
      .concat([M.mets[k].now || "", M.mets[k].old || ""])
      .reduce((a, b) => (b.length > a.length ? b : a), ""));
    bar.style.gridTemplateColumns = L.map((s) => "minmax(0," + Math.max(7, s.length) + "fr)").join(" ");
    mts.forEach((m, k) => { m.v.textContent = L[k]; m.v.style.fontSize = ""; });
    let f = parseFloat(getComputedStyle(mts[0].v).fontSize);
    while (f > 9 && mts.some((m) => m.v.scrollWidth > m.v.clientWidth + 0.5)) {
      f -= 0.5; mts.forEach((m) => { m.v.style.fontSize = f + "px"; });
    }
    mts.forEach((m, k) => { m.v.textContent = keep[k]; });
  };
  if (document.fonts) document.fonts.ready.then(() => { fitW = 0; fitBar(); });
  function setBar(T) {
    fitBar();
    const nt = T ? T.v : [null, null, null, null];
    if (T) capI = T.cap;
    mts.forEach((m, k) => {
      m.c.textContent = M.caps[k][capI] || M.caps[k][0];
      if (nt[k] !== tgt[k] && nt[k] != null && !calm.matches) { m.v.classList.remove("bump"); void m.v.offsetWidth; m.v.classList.add("bump"); }
    });
    from = shown.slice(); tgt = nt; t0 = performance.now();
    if (!cnt) cnt = requestAnimationFrame(countTick);
  }
  function countUp(b, k) {   // «Итог»: новая цифра докручивается от старой
    const a0 = k < 3 ? SAv[k] : 0, a1 = k < 3 ? SBv[k] : M.SB.auto, s0 = performance.now();
    const fm = (x) => (k < 3 ? FMT[k](x) : Math.round(x) + M.of + M.SB.n);
    const go = (now) => {
      const q = calm.matches ? 1 : Math.min(1, (now - s0) / 1100), e = 1 - Math.pow(1 - q, 3);
      b.n.textContent = q < 1 ? fm(a0 + (a1 - a0) * e) : M.mets[k].now;
      if (q < 1) requestAnimationFrame(go);
    };
    requestAnimationFrame(go);
  }

  function burst(e) {
    if (calm.matches) return;
    const face = e.el.querySelector(e.lit === "b" ? ".fb" : ".fa");
    if (!face) return;
    face.querySelectorAll(".c").forEach((c, k) => {
      const em = c.querySelector("i").textContent;
      for (let n = 0; n < 3; n++) {
        const pt = document.createElement("i");
        pt.className = "pt";
        pt.textContent = em;
        pt.style.setProperty("--dx", Math.round((Math.random() - 0.5) * 70) + "px");
        pt.style.setProperty("--dy", Math.round((hz ? 1 : -1) * (22 + Math.random() * 30)) + "px");
        pt.style.setProperty("--r", Math.round((Math.random() - 0.5) * 80) + "deg");
        pt.style.animationDelay = (0.7 + k * 0.17 + n * 0.06).toFixed(2) + "s";
        c.appendChild(pt);
        setTimeout(() => pt.remove(), 2600);
      }
    });
  }

  function apply() {
    const S = cur;
    const wr = hz && !!S.whole && !!wl[S.ph], LY = wr ? wl : lay, L = LY[S.ph];
    if (!L) return;
    phs.forEach((p, k) => p.classList.toggle("act", k === S.ph + (wr ? 2 : 0)));
    frs.forEach((f, si) => {
      const fr = L.frames[si];
      f.style.opacity = fr ? 1 : 0;
      if (fr) { f.style.transform = "translate(" + fr.x + "px," + fr.y + "px)"; f.style.width = fr.w + "px"; f.style.height = fr.h + "px"; }
    });
    ents.forEach((e) => {
      let p, on = false, sb = false, op = 1, sc = 1, fz = false;
      const was = e.lit;
      if (S.ph === 0) {
        if (e.a >= 0) { p = LY[0].pos[e.a]; on = e.a <= S.a; }
        else { p = LY[1].pos[e.b]; op = 0; sc = 0.92; sb = true; }   // нового шага в «Было» нет
      } else if (e.b >= 0) { p = LY[1].pos[e.b]; on = e.b <= S.b; sb = on || e.a < 0; }
      else if (e.fuse >= 0) { p = LY[1].pos[e.fuse]; op = 0; fz = true; }   // сливается с шагом «Стало»
      else { p = LY[0].pos[e.a]; op = 0; sc = 0.85; }                      // шага больше нет
      const el = e.el, hum = !!S.hum && e.b >= 0 && M.B[e.b].hum;
      el.style.width = p.w + "px";
      el.style.transform = "translate(" + p.x + "px," + p.y + "px) scale(" + sc + ")";
      el.style.opacity = op === 1 ? "" : op;
      el.style.zIndex = fz ? 0 : 1;
      el.classList.toggle("on", on);
      el.classList.toggle("sb", sb);
      el.classList.toggle("fz", fz);
      el.classList.toggle("f", S.focus != null && op === 1 && (S.ph ? e.b : e.a) === S.focus);
      el.classList.toggle("hum", hum);
      el.classList.toggle("dim", !!S.hum && !hum && op === 1);
      e.lit = on ? (sb ? "b" : "a") : "";
      if (e.lit && e.lit !== was && el.classList.contains("f")) burst(e);
    });
    [S.ph === 0 ? S.a : lastA, S.ph === 1 ? S.b : -1, S.ph === 0 ? S.a : lastA, S.ph === 1 ? S.b : -1].forEach((lim, k) =>
      phs[k].querySelectorAll("[data-j]").forEach((x) => x.classList.toggle("on", +x.dataset.j <= lim)));
    // камера: шаг в фокусе — в натуральную величину посередине окна; иначе — общий план. Лента общим планом —
    // целиком, строками; в конце камера проезжает её в натуральную величину слева направо и снова показывает целиком.
    // Колонка, если целиком выходит мельче читаемого, — общий план крупнее, камера ездит сверху вниз и обратно
    const H = vp.clientHeight, VW = vp.clientWidth;
    const cam = (s, tx, ty) => "translate(" + tx.toFixed(1) + "px," + ty.toFixed(1) + "px) scale(" + s.toFixed(4) + ")";
    let s = 1, tx, ty, end = null;
    clearTimeout(sweep);
    world.style.transition = "";
    const focus = S.focus != null && S.board == null ? L.pos[S.focus] : null;
    let pass = false;
    if (hz && wr) {
      s = L.s; tx = (VW - L.w * s) / 2; ty = (H - L.h * s) / 2;
    } else if (hz) {
      s = Math.min(1, Math.max((H - 10) / L.h, 0.86));
      ty = L.h * s + 8 <= H ? (H - L.h * s) / 2 : focus ? Math.min(4, Math.max(H - L.h * s - 4, H / 2 - (focus.y + focus.hh / 2) * s)) : 4;
      if (focus) {
        tx = VW / 2 - (focus.x + focus.w / 2) * s;
        tx = L.w * s + 28 > VW ? Math.min(14, Math.max(VW - L.w * s - 14, tx)) : (VW - L.w * s) / 2;
      } else if (L.w * s + 28 <= VW) tx = (VW - L.w * s) / 2;
      else { tx = 14; end = [VW - L.w * s - 14, ty]; pass = !!S.pass; }
    } else {
      tx = (VW - Wd) / 2;
      if (focus) {
        ty = H * 0.42 - (focus.y + focus.h / 2);
        ty = L.h + 40 > H ? Math.min(20, Math.max(H - L.h - 20, ty)) : (H - L.h) / 2;
      } else {
        s = Math.min(1, (VW - 8) / (Wd + 22), Math.max((H - 40) / L.h, 0.42));
        tx = (VW - Wd * s) / 2;
        if (L.h * s + 40 <= H) ty = (H - L.h * s) / 2;
        else { ty = 20; end = [tx, H - L.h * s - 20]; }
      }
    }
    world.style.transform = cam(s, tx, ty);
    if (pass && !calm.matches) {   // проезд слева направо, пауза — и снова вся лента
      const dur = Math.abs(end[0] - tx) / 100;
      sweep = setTimeout(() => {
        world.style.transition = "transform " + dur.toFixed(1) + "s cubic-bezier(.45,0,.55,1),opacity .6s,filter .6s";
        world.style.transform = cam(s, end[0], end[1]);
        sweep = setTimeout(() => { if (cur === S) { S.whole = true; S.pass = false; apply(); } }, dur * 1000 + 1600);
      }, 1300);
    } else if (pass) { S.whole = true; S.pass = false; return apply(); }
    else if (end && S.board == null && !calm.matches) {
      const ends = [end, [tx, ty]], dur = Math.max(3, (Math.abs(end[0] - tx) + Math.abs(end[1] - ty)) / (hz ? 90 : 48));
      let k = 0;
      const leg = () => {   // туда — пауза — обратно, пока блок на экране
        const to = ends[k++ % 2];
        world.style.transition = "transform " + dur.toFixed(1) + "s cubic-bezier(.45,0,.55,1),opacity .6s,filter .6s";
        world.style.transform = cam(s, to[0], to[1]);
        sweep = setTimeout(leg, dur * 1000 + 1800);
      };
      sweep = setTimeout(leg, 1500);
    }
    const bd = S.board != null;
    world.classList.toggle("bd", bd);
    board.classList.toggle("on", bd);
    bar.classList.toggle("off", bd);
    bar.classList.toggle("old", !!S.old);
    brs.forEach((b, k) => {
      const st = !bd ? "wait" : S.board >= brs.length ? "all" : k < S.board ? "done" : k === S.board ? "cur" : "wait";
      b.el.className = "br " + st;
      if (st !== "wait" && !b.shown) countUp(b, k);
      b.shown = st !== "wait";
    });
  }

  let idx = -2;
  return {
    set(i, force) {
      if (i === idx && !force) return;
      idx = i;
      cur = derive(i < 0 ? null : M.states[i]);
      if (!lay[0]) relayout();
      apply();
      setBar(totals(cur));
    },
    relayout: relayout
  };
}

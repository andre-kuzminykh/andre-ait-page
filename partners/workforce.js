/* Нейроний Workforce — цена за любое целое число рабочих сил (FR-SITE166 ред. 2, владелец 29.11, ред. 6: «но можно и 2 и 4 взять и тд
   верно?»). Опорные точки — ступени program.json (team.tiers) или каталога продукта (team.tiers при team.any): между соседними — линейно,
   округлено до доллара (половина — вверх); в опорной точке — её цена. Одна функция для главной, лендинга ИИ-стратегии и проверки сборки:
   страницы получают копию этого файла от сборщиков (tools/build_partners.py, tools/build_strategy.py), сборка сверяет её с точками владельца
   (team.examples: 2 → $34, 4 → $56, 15 → $149, 50 → $499 …). ES5, без зависимостей. */
(function (root) {
  /* anchors — [[рабочих сил, центы], …] по возрастанию; n — целое от первой до последней опорной точки; ответ — центы (целые доллары) */
  function price(n, anchors) {
    if (!anchors || !anchors.length) return null;
    n = Math.round(n);
    if (n <= anchors[0][0]) return anchors[0][1];
    for (var i = 1; i < anchors.length; i++) {
      var e0 = anchors[i - 1][0], c0 = anchors[i - 1][1], e1 = anchors[i][0], c1 = anchors[i][1];
      if (n === e1) return c1;
      if (n < e1) {
        var num = c0 * (e1 - e0) + (c1 - c0) * (n - e0), den = e1 - e0;      /* цена в центах = num / den */
        return Math.floor((2 * num + 100 * den) / (200 * den)) * 100;        /* до доллара, половина — вверх */
      }
    }
    return anchors[anchors.length - 1][1];
  }
  /* «≈ $X за рабочую силу» — цена ÷ рабочие силы, до цента */
  function perUnit(cents, n) { return Math.floor((2 * cents + n) / (2 * n)); }
  var api = { price: price, perUnit: perUnit };
  if (typeof module === 'object' && module.exports) module.exports = api; else root.AndreWorkforce = api;
})(this);

/* FR-SITE295: поиск кейсов по смыслу — общий для главной и страниц кейсов. Источник — tools/case-search/sem.js,
   на сайт его копирует tools/build_case_search.py (assets/cases/sem.js) — правьте источник.
   Владелец 11.12: «можно поиск на сайте семантический сделать? … и так и так должно работать»:
   - по смыслу: запрос → вектор (воркер case-search, модель bge-m3 в Workers AI) → косинус с векторами 1000 кейсов, которые лежат
     на сайте (vec-<язык>.i8, int8 + масштаб на кейс в sem-<язык>.json; посчитаны той же моделью);
   - без воркера: фразы, которыми люди ищут каждый кейс (q-<язык>.json), подмешиваются в поиск по словам — его страница ведёт сама.
   Воркер не ответил, лимит на сутки кончился, векторов нет — страница остаётся с поиском по словам и фразам; минуту воркер
   не дёргаем, чтобы не ждать его на каждой букве. */
(function () {
  var API = 'https://case-search.purple-leaf-2f6b.workers.dev';
  var BASE = '/assets/cases/';
  /* смешивание (подобрано на 2000 отложенных фразах людей и 30 посторонних запросах, tools/case-search/eval.py, 11.12): по смыслу
     показываем кейсы не дальше DELTA от лучшего и не ниже FLOOR, плюс всё, что нашлось по словам; порядок — косинус + LEX × доля
     словарного счёта. LEX 0,1, а не 0,3, хотя на отложенных фразах 0,3 чуть лучше (свой кейс первым 55 % против 52 %): фразы писали
     агенты по тексту кейса, слов кейса в них больше, чем у живых людей. На живом воркере 11.12 с 0,3 «менеджеры забывают перезвонить»
     давало первым «подключать магазины», «пациенты не приходят» — косметологию; с 0,1 первые — конверсия звонка в запись и неявки
     в стоматологии. Мимо — 5 % (только по словам — 9 %). FLOOR — ещё и
     отсечка мусора: у настоящих запросов лучший кейс выше 0,5 в 88 %, у «погода в москве», «котики», «asdf» — в 17 %; ниже — только
     найденное по словам или «Такого кейса пока нет — напишите Андрею» (владелец 11.12: «кейс мы всегда какой-нибудь да найдём
     по семантике?») */
  /* свой бизнес (ред. 29.12, персона Ольга: «стоматология запись пациентов» — первой шла гинекология): слова запроса о том, кто компания
     кейса, прибавляют до OWN. На 280 отложенных запросах «вид бизнеса + задача» с живым воркером свой кейс первым: по-русски 84 % против
     78 %, по-английски 75 % против 65 %; на 360 просто фразах — почти как было (48 % и 45 % против 48 % и 48 %). Больше — хуже фразам */
  var FLOOR = 0.5, DELTA = 0.1, LEX = 0.1, OWN = 0.05;
  var qs = {}, vs = {}, memo = {}, down = 0;
  function get(u, buf) {
    return fetch(u).then(function (r) { if (!r.ok) throw new Error(String(r.status)); return buf ? r.arrayBuffer() : r.json(); });
  }
  function once(box, k, make) {
    if (!box[k]) { box[k] = make(); box[k].catch(function () { delete box[k]; }); }
    return box[k];
  }
  /* фразы людей к кейсам: {id: "фраза · фраза · …"} */
  function phrases(L) { return once(qs, L, function () { return get(BASE + 'q-' + L + '.json'); }); }
  function vectors(L) {
    return once(vs, L, function () {
      return get(BASE + 'sem-' + L + '.json').then(function (m) {
        return get(BASE + 'vec-' + L + '.i8?v=' + m.h, true).then(function (b) {
          m.v = new Int8Array(b);
          if (m.v.length !== m.ids.length * m.dim) throw new Error('size');
          return m;
        });
      });
    });
  }
  function clean(q) { return String(q || '').replace(/\s+/g, ' ').trim().toLowerCase().slice(0, 200); }
  /* слова посетителя → слова кейсов (FR-SITE357). В кейсах и фразах нет названий сервисов и местных бумаг (владелец 29.12: «ничего про
     русское, обобщены инструменты»), а ищут люди так, как говорят: «запись в ватсапе», «заявки с авито», «осаго», “quickbooks”. Подменяем в
     запросе и для поиска по словам (say зовут обе страницы), и для вектора. Справа — слово, которое в кейсах есть (сторожит test_cases) */
  var SAY = [
    ['(?:ватс|вацц?|вотс|воцц?)ап[а-я]*|вайбер[а-я]*|whats ?app|viber|wechat', 'telegram'],
    ['инстаграм[а-я]*|инст[аеуы]|вконтакте|вк|тик ?ток[а-я]*|фейсбук[а-я]*', 'соцсети'],
    ['авито|циан[а-я]*|юл[аеуы]|домклик[а-я]*|avito|cian', 'площадка объявлений'],
    ['озон[а-я]*|в[аи]йлдберри?[а-я]*|вб|мегамаркет[а-я]*|яндекс ?маркет[а-я]*|ozon|wildberries|wb', 'маркетплейс'],
    ['[эе]ксел[а-я]*|гугл ?таблиц[а-я]*', 'таблица'],
    ['1 ?[сc]', 'учетная система'],
    ['битрикс[а-я]*(?: ?24)?|амо ?(?:срм|crm)|bitrix(?: ?24)?|amo ?crm|hubspot|salesforce|pipedrive|zoho', 'crm'],
    ['юклаентс|юклиентс|дикиди|yclients|dikidi', 'онлайн-запись'],
    ['2 ?гис|2 ?gis|(?:яндекс|гугл) ?карт[а-я]*', 'карты'],
    ['хедхантер[а-я]*|хх|hh(?:\\.ru)?', 'сайт вакансий'],
    ['яндекс ?директ[а-я]*|(?:в|из) директ[ае]', 'контекстная реклама'],
    ['осаго|каско', 'автострахование'],
    ['егэ|огэ', 'экзамен'],
    ['егаис', 'учет алкоголя'],
    ['честн[а-я]+ знак[а-я]*|маркировк[а-я]*', 'этикетки и штрихкоды'],
    ['(?:мед|сан)книжк[а-я]*', 'допуск к работе с продуктами'],
    ['эдо|диадок[а-я]*|сбис[а-я]*', 'электронная подпись'],
    ['упд|ттн', 'накладная'],
    ['путев[а-я]+ лист[а-я]*', 'маршрутный лист'],
    ['госуслуг[а-я]*', 'городской портал'],
    ['самозанят[а-я]*', 'фрилансер'],
    ['юр ?лиц[а-я]*|юридическ[а-я]+ лиц[а-я]*', 'компания'],
    ['тсж|жкх|ук', 'управляющая компания'],
    ['кп', 'коммерческое предложение'],
    ['дтп', 'авария'],
    ['google sheets?|excel', { ru: 'таблица', en: 'spreadsheet' }],
    ['instagram|facebook|tik ?tok', { ru: 'соцсети', en: 'social media' }],
    ['google maps', { ru: 'карты', en: 'maps' }],
    ['yelp|trustpilot', { ru: 'отзывы на картах', en: 'review sites' }],
    ['amazon|ebay|etsy', { ru: 'маркетплейс', en: 'marketplace' }],
    ['quickbooks|xero|netsuite', 'accounting software'],
    ['shopify|woocommerce', 'online store'],
    ['doordash|uber ?eats|grubhub|deliveroo', 'delivery apps'],
    ['zillow|realtor\\.com|rightmove', 'listing sites'],
    ['indeed|glassdoor', 'job boards'],
    ['airbnb|vrbo', 'short-term rental'],
    ['mindbody|calendly', 'online booking'],
    ['trello|jira|asana', 'task tracker']
  ].map(function (x) { return [new RegExp('(^|[^a-zа-я0-9])(?:' + x[0] + ')(?![a-zа-я0-9])', 'g'), x[1]]; });
  function say(q) {
    q = String(q || '').toLowerCase().replace(/ё/g, 'е');
    var L = /[а-я]/.test(q) ? 'ru' : 'en';
    SAY.forEach(function (x) { q = q.replace(x[0], '$1' + (x[1][L] || x[1])); });
    return q;
  }
  function embed(q) {
    q = clean(say(q));
    if (memo[q]) return memo[q];
    if (Date.now() < down) return Promise.reject(new Error('down'));
    var p = new Promise(function (ok, no) {
      var t = setTimeout(function () { no(new Error('timeout')); }, 6000);
      get(API + '/embed?q=' + encodeURIComponent(q)).then(function (r) {
        clearTimeout(t);
        if (!r || !r.v || !r.v.length) throw new Error('shape');
        ok(r.v);
      }).catch(function (e) { clearTimeout(t); no(e); });
    });
    memo[q] = p;
    p.catch(function () { delete memo[q]; down = Date.now() + 60000; });
    return p;
  }
  /* близость запроса к каждому кейсу: {id: косинус} */
  function scores(L, q) {
    return Promise.all([vectors(L), embed(q)]).then(function (r) {
      var m = r[0], v = r[1], D = m.v, dim = m.dim, out = {};
      if (v.length !== dim) throw new Error('dim');
      for (var i = 0, o = 0; i < m.ids.length; i++, o += dim) {
        var s = 0;
        for (var j = 0; j < dim; j++) s += v[j] * D[o + j];
        out[m.ids[i]] = s * m.s[i];
      }
      return out;
    });
  }
  /* порядок выдачи: ids — все кейсы, lex — {id: счёт по словам} (только прошедшие порог страницы), sem — {id: косинус},
     own — {id: доля слов запроса, которые называют бизнес кейса} */
  function blend(ids, lex, sem, own) {
    var top = -1, lt = 0, k;
    for (k in sem) if (sem[k] > top) top = sem[k];
    for (k in lex) if (lex[k] > lt) lt = lex[k];
    var th = Math.max(FLOOR, top - DELTA), out = [];
    ids.forEach(function (id, i) {
      var s = sem[id] || 0, l = lex[id] || 0;
      if (s >= th || l > 0) out.push([s + (lt ? LEX * l / lt : 0) + OWN * (own && own[id] || 0), i, id]);
    });
    out.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
    return out.map(function (x) { return x[2]; });
  }
  window.caseSem = { api: API, phrases: phrases, vectors: vectors, scores: scores, blend: blend, clean: clean, say: say };
})();

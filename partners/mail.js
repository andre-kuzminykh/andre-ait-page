/* «Написать Андрею» на сайте партнёров — тот же конверт справа внизу, что на andre.technology и neuronium.ai (владелец 30.11:
   «сообщение всегда должно быть справа внизу — везде»). Сообщение уходит в FormSubmit (почта) и, если задан RELAY, в ретранслятор
   tools/contact-relay (Telegram). Язык — по <html lang> (английский подставляет partners.js). Пути — только относительные (NFR-SITE110).
   Вид — как на главной (FR-SITE191, владелец 04.12): серый конверт, однотонная карточка без цветной рамки вырастает из конверта
   и встаёт на его место; под заголовком больше нет строки про то, где отвечу. */
(function () {
  'use strict';
  var RELAY = '';
  var MAIL = 'https://formsubmit.co/ajax/admin@andre.technology';
  var T = {
    ru: { l: 'Написать', t: 'Написать Андрею', c: 'Telegram или email', cph: '@username или you@company.com',
          m: 'Сообщение', mph: 'Расскажите о задаче', send: 'Отправить', ok: 'Отправлено. Отвечу лично.', again: 'Написать ещё', close: 'Закрыть',
          fail: 'Не отправилось: сервис отправки сейчас не отвечает. Напишите на admin@andre.technology — кнопка откроет письмо с вашим текстом.', mail: 'Открыть письмо', back: 'Назад к тексту' },
    en: { l: 'Message', t: 'Message Andre', c: 'Telegram or email', cph: '@username or you@company.com',
          m: 'Message', mph: 'Tell me about your task', send: 'Send', ok: 'Sent. I’ll reply personally.', again: 'Write another', close: 'Close',
          fail: 'Not sent: the sending service isn’t responding. Email admin@andre.technology — the button opens a message with your text.', mail: 'Open email', back: 'Back to the text' }
  };
  var css = '.amw{position:fixed;right:calc(18px + env(safe-area-inset-right,0px));bottom:calc(18px + env(safe-area-inset-bottom,0px));z-index:900;--amwb:46px;display:flex;flex-direction:column;align-items:flex-end;font-family:"JetBrains Mono",ui-monospace,monospace;pointer-events:none}' +
    '.amw>*{pointer-events:auto}.amw-l{display:inline-flex;align-items:center;justify-content:center;gap:0;height:var(--amwb);min-width:var(--amwb);padding:0 14px;border:1px solid rgba(255,255,255,.14);border-radius:999px;cursor:pointer;color:#fff;font-size:15px;' +
    'background:rgba(38,38,42,.72);box-shadow:0 10px 30px -14px rgba(0,0,0,.7);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);transition:opacity .25s ease,transform .2s ease}' +
    '.amw.open .amw-l{opacity:0;visibility:hidden;transform:scale(.7);transition:opacity .18s ease,transform .18s ease,visibility 0s linear .18s}' +
    '.amw-l svg{width:18px;height:18px}.amw-c{position:absolute;right:0;bottom:0;width:min(340px,calc(100vw - 36px));box-sizing:border-box;padding:20px 20px 18px;border:1px solid rgba(255,255,255,.13);border-radius:22px;color:#fff;' +
    'background:#151518;box-shadow:0 40px 100px -40px rgba(0,0,0,.9);animation:amwGrow .42s cubic-bezier(.22,1,.36,1)}' +
    '@keyframes amwGrow{from{opacity:.4;clip-path:inset(calc(100% - var(--amwb)) 0 0 calc(100% - var(--amwb)) round calc(var(--amwb) / 2))}to{opacity:1;clip-path:inset(0 round 22px)}}' +
    '.amw-h{display:flex;justify-content:space-between;gap:12px;margin-bottom:14px}.amw-t{margin:0;font-size:15px;font-weight:800;text-transform:uppercase;letter-spacing:.02em}' +
    '.amw-x{width:32px;height:32px;margin:-6px -8px 0 0;border:0;border-radius:50%;background:none;color:rgba(255,255,255,.6);cursor:pointer;font-size:18px}.amw form{display:flex;flex-direction:column;gap:10px}' +
    '.amw label{display:flex;flex-direction:column;gap:6px}.amw label span{font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:rgba(255,255,255,.55)}' +
    '.amw input,.amw textarea{width:100%;box-sizing:border-box;padding:11px 14px;border:1px solid rgba(255,255,255,.12);border-radius:12px;outline:none;background:rgba(255,255,255,.04);font:15px/1.35 inherit;font-family:inherit;color:#fff;caret-color:#fff;resize:none}' +
    '.amw input:focus,.amw textarea:focus{border-color:rgba(255,255,255,.42);background:rgba(255,255,255,.06);box-shadow:0 0 0 4px rgba(255,255,255,.06)}' +
    '.amw textarea{height:88px}.amw .bad input,.amw .bad textarea{border-color:#F97316}.amw-send{height:46px;border:0;border-radius:999px;background:#fff;color:#0d0b12;cursor:pointer;font:700 12px inherit;font-family:inherit;letter-spacing:.12em;text-transform:uppercase;transition:background .2s ease}.amw-send:hover{background:#e4e4e7}.amw-send:disabled{opacity:.6;cursor:progress}.amw-mail{display:flex;align-items:center;justify-content:center;margin-bottom:12px;padding:0 18px;text-decoration:none}' +
    '.amw-done p{margin:0 0 12px;font-size:14px;line-height:1.5}.amw-again{padding:0;border:0;border-bottom:1px solid rgba(255,255,255,.25);background:none;color:rgba(255,255,255,.6);cursor:pointer;font:10.5px inherit;font-family:inherit;letter-spacing:.14em;text-transform:uppercase}' +
    '.amw .hp{position:absolute;left:-5000px;width:1px;height:1px;opacity:0}@media (max-width:600px){.amw{right:14px;bottom:14px;--amwb:42px}.amw-c{width:calc(100vw - 28px)}}';
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>';
  function L() { return document.documentElement.lang === 'en' ? 'en' : 'ru'; }
  function el(tag, cls, txt) { var n = document.createElement(tag); if (cls) n.className = cls; if (txt != null) n.textContent = txt; return n; }
  function validEmail(v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v); }
  function init() {
    var st = el('style'); st.textContent = css; document.head.appendChild(st);
    var w = el('div', 'amw'), c = el('div', 'amw-c'), b = el('button', 'amw-l');
    c.hidden = true; c.setAttribute('role', 'dialog'); b.type = 'button'; b.innerHTML = ICON; b.setAttribute('aria-expanded', 'false');
    w.appendChild(c); w.appendChild(b); document.body.appendChild(w);
    function render() {
      var t = T[L()]; c.innerHTML = '';
      var h = el('div', 'amw-h'); h.appendChild(el('p', 'amw-t', t.t));
      var x = el('button', 'amw-x', '×'); x.type = 'button'; x.setAttribute('aria-label', t.close); x.onclick = close; h.appendChild(x); c.appendChild(h);
      var f = el('form'); f.noValidate = true;
      var l1 = el('label'), l2 = el('label'), ci = el('input'), ti = el('textarea'), hp = el('input', 'hp'), sb = el('button', 'amw-send', t.send);
      l1.appendChild(el('span', '', t.c)); ci.placeholder = t.cph; ci.autocomplete = 'email'; l1.appendChild(ci);
      l2.appendChild(el('span', '', t.m)); ti.placeholder = t.mph; ti.rows = 3; l2.appendChild(ti);
      hp.tabIndex = -1; hp.setAttribute('aria-hidden', 'true'); sb.type = 'submit';
      f.appendChild(l1); f.appendChild(l2); f.appendChild(hp); f.appendChild(sb); c.appendChild(f);
      var done = el('div', 'amw-done'); done.hidden = true; done.appendChild(el('p', '', t.ok)); var ag = el('button', 'amw-again', t.again); ag.type = 'button';
      ag.onclick = function () { done.hidden = true; f.hidden = false; }; done.appendChild(ag); c.appendChild(done);
      /* FR-SITE282: не ушло ни одним путём — честно и с письмом, где уже стоит текст; текст в форме остаётся */
      var fl = el('div', 'amw-done'); fl.hidden = true; fl.setAttribute('role', 'alert'); fl.appendChild(el('p', '', t.fail));
      var ma = el('a', 'amw-send amw-mail', t.mail), bk = el('button', 'amw-again', t.back); ma.href = 'mailto:admin@andre.technology'; bk.type = 'button';
      bk.onclick = function () { fl.hidden = true; f.hidden = false; ti.focus(); }; fl.appendChild(ma); fl.appendChild(bk); c.appendChild(fl);
      f.onsubmit = function (e) {
        e.preventDefault();
        var cv = ci.value.trim(), mv = ti.value.trim(), ok = validEmail(cv) || /^@?[A-Za-z0-9_]{4,32}$/.test(cv);
        l1.classList.toggle('bad', !ok); l2.classList.toggle('bad', !mv); if (!ok || !mv) return;
        if (hp.value) { f.hidden = true; done.hidden = false; return; }
        var p = { site: 'partners.andre.technology', kind: 'message', _subject: 'Сообщение Андрею с сайта партнёров', contact: cv, message: mv, lang: L(), page: location.href,
                  submitted_at: new Date().toISOString(), _template: 'table', _captcha: 'false' };
        /* ждём ответа (FR-SITE282): ушло хоть одним путём — «Отправлено»; FormSubmit и отказ отдаёт с кодом 200 и success: "false" —
           верим полю. Не ушло — честно «Не отправилось», письмо с тем же текстом, а сообщение ждёт в очереди главной (ait_lead_queue:
           её отправит partners.js или главная при следующем заходе) */
        var jobs = [fetch(MAIL, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(p) })
          .then(function (r) { if (!r.ok) throw new Error('mail ' + r.status); return r.json().then(function (d) { if (d && String(d.success) === 'false') throw new Error('mail refused'); }, function () {}); })];
        if (RELAY) jobs.push(fetch(RELAY.replace(/\/$/, '') + '/message', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(p) })
          .then(function (r) { if (!r.ok) throw new Error('relay ' + r.status); }));
        var left = jobs.length, ok = false; sb.disabled = true;
        jobs.forEach(function (j) { j.then(function () { ok = true; }, function () {}).then(function () { if (--left) return; sb.disabled = false;
          if (ok) { f.hidden = true; done.hidden = false; f.reset(); return; }
          try { var q = JSON.parse(localStorage.getItem('ait_lead_queue') || '[]'); q.push(p); localStorage.setItem('ait_lead_queue', JSON.stringify(q)); } catch (e) {}
          ma.href = 'mailto:admin@andre.technology?subject=' + encodeURIComponent(L() === 'ru' ? p._subject : 'Message to Andre — partners.andre.technology') + '&body=' + encodeURIComponent((mv + '\n\n' + cv).slice(0, 1800));
          f.hidden = true; fl.hidden = false; }); });
      };
      b.setAttribute('aria-label', t.t); b.title = t.l;
    }
    function open() { render(); c.hidden = false; w.classList.add('open'); b.setAttribute('aria-expanded', 'true'); var i = c.querySelector('input'); if (i) i.focus(); }
    function close() { c.hidden = true; w.classList.remove('open'); b.setAttribute('aria-expanded', 'false'); }
    b.onclick = function () { if (c.hidden) open(); else close(); };
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    /* карточка закрывает конверт — закрыть её можно крестиком, Esc или нажатием мимо */
    document.addEventListener('pointerdown', function (e) { if (!c.hidden && !w.contains(e.target)) close(); });
    render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

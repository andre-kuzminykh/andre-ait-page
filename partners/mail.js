/* «Написать Андрею» на сайте партнёров — тот же конверт справа внизу, что на andre.technology и neuronium.ai (владелец 30.11:
   «сообщение всегда должно быть справа внизу — везде»). Сообщение уходит в FormSubmit (почта) и, если задан RELAY, в ретранслятор
   tools/contact-relay (Telegram). Язык — по <html lang> (английский подставляет partners.js). Пути — только относительные (NFR-SITE110). */
(function () {
  'use strict';
  var RELAY = '';
  var MAIL = 'https://formsubmit.co/ajax/admin@andre.technology';
  var T = {
    ru: { l: 'Написать', t: 'Написать Андрею', s: 'Отвечу лично — в Telegram или на почту.', c: 'Telegram или email', cph: '@username или you@company.com',
          m: 'Сообщение', mph: 'Расскажите о задаче', send: 'Отправить', ok: 'Отправлено. Отвечу лично.', again: 'Написать ещё', close: 'Закрыть' },
    en: { l: 'Message', t: 'Message Andre', s: 'I reply personally — on Telegram or by email.', c: 'Telegram or email', cph: '@username or you@company.com',
          m: 'Message', mph: 'Tell me about your task', send: 'Send', ok: 'Sent. I’ll reply personally.', again: 'Write another', close: 'Close' }
  };
  var css = '.amw{position:fixed;right:calc(18px + env(safe-area-inset-right,0px));bottom:calc(18px + env(safe-area-inset-bottom,0px));z-index:900;display:flex;flex-direction:column;align-items:flex-end;gap:12px;font-family:"JetBrains Mono",ui-monospace,monospace;pointer-events:none}' +
    '.amw>*{pointer-events:auto}.amw-l{display:inline-flex;align-items:center;justify-content:center;gap:0;height:46px;min-width:46px;padding:0 14px;border:1px solid transparent;border-radius:999px;cursor:pointer;color:#fff;font-size:15px;' +
    'background:linear-gradient(rgba(17,13,26,.82),rgba(17,13,26,.82)) padding-box,linear-gradient(140deg,rgba(160,113,255,.85),rgba(224,106,216,.55) 50%,rgba(255,138,51,.75)) border-box;box-shadow:0 18px 50px -22px rgba(160,113,255,.8);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px)}' +
    '.amw-l svg{width:18px;height:18px}.amw-c{width:min(340px,calc(100vw - 36px));padding:20px 20px 18px;border:1px solid transparent;border-radius:22px;color:#fff;' +
    'background:linear-gradient(rgba(14,12,21,.97),rgba(14,12,21,.97)) padding-box,linear-gradient(140deg,#8a62f0,#c25cb8 50%,#e07a3a) border-box;box-shadow:0 40px 100px -40px rgba(0,0,0,.9),0 30px 80px -40px rgba(160,113,255,.55)}' +
    '.amw-h{display:flex;justify-content:space-between;gap:12px;margin-bottom:14px}.amw-t{margin:0;font-size:15px;font-weight:800;text-transform:uppercase;letter-spacing:.02em}.amw-s{margin:4px 0 0;font-size:12.5px;line-height:1.45;color:rgba(255,255,255,.58)}' +
    '.amw-x{width:32px;height:32px;margin:-6px -8px 0 0;border:0;border-radius:50%;background:none;color:rgba(255,255,255,.6);cursor:pointer;font-size:18px}.amw form{display:flex;flex-direction:column;gap:10px}' +
    '.amw label{display:flex;flex-direction:column;gap:6px}.amw label span{font-size:10px;letter-spacing:.12em;text-transform:uppercase;color:rgba(255,255,255,.55)}' +
    '.amw input,.amw textarea{width:100%;box-sizing:border-box;padding:11px 14px;border:1px solid rgba(255,255,255,.12);border-radius:12px;outline:none;background:rgba(255,255,255,.04);font:15px/1.35 inherit;font-family:inherit;color:#fff;resize:none}' +
    '.amw textarea{height:88px}.amw .bad input,.amw .bad textarea{border-color:#F97316}.amw-send{height:46px;border:0;border-radius:999px;background:#fff;color:#0d0b12;cursor:pointer;font:700 12px inherit;font-family:inherit;letter-spacing:.12em;text-transform:uppercase}' +
    '.amw-done p{margin:0 0 12px;font-size:14px;line-height:1.5}.amw-again{padding:0;border:0;border-bottom:1px solid rgba(255,255,255,.25);background:none;color:rgba(255,255,255,.6);cursor:pointer;font:10.5px inherit;font-family:inherit;letter-spacing:.14em;text-transform:uppercase}' +
    '.amw .hp{position:absolute;left:-5000px;width:1px;height:1px;opacity:0}@media (max-width:600px){.amw{right:14px;bottom:14px}.amw-l{height:42px;min-width:42px}}';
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
      var h = el('div', 'amw-h'), hd = el('div'); hd.appendChild(el('p', 'amw-t', t.t)); hd.appendChild(el('p', 'amw-s', t.s)); h.appendChild(hd);
      var x = el('button', 'amw-x', '×'); x.type = 'button'; x.setAttribute('aria-label', t.close); x.onclick = close; h.appendChild(x); c.appendChild(h);
      var f = el('form'); f.noValidate = true;
      var l1 = el('label'), l2 = el('label'), ci = el('input'), ti = el('textarea'), hp = el('input', 'hp'), sb = el('button', 'amw-send', t.send);
      l1.appendChild(el('span', '', t.c)); ci.placeholder = t.cph; ci.autocomplete = 'email'; l1.appendChild(ci);
      l2.appendChild(el('span', '', t.m)); ti.placeholder = t.mph; ti.rows = 3; l2.appendChild(ti);
      hp.tabIndex = -1; hp.setAttribute('aria-hidden', 'true'); sb.type = 'submit';
      f.appendChild(l1); f.appendChild(l2); f.appendChild(hp); f.appendChild(sb); c.appendChild(f);
      var done = el('div', 'amw-done'); done.hidden = true; done.appendChild(el('p', '', t.ok)); var ag = el('button', 'amw-again', t.again); ag.type = 'button';
      ag.onclick = function () { done.hidden = true; f.hidden = false; }; done.appendChild(ag); c.appendChild(done);
      f.onsubmit = function (e) {
        e.preventDefault();
        var cv = ci.value.trim(), mv = ti.value.trim(), ok = validEmail(cv) || /^@?[A-Za-z0-9_]{4,32}$/.test(cv);
        l1.classList.toggle('bad', !ok); l2.classList.toggle('bad', !mv); if (!ok || !mv) return;
        if (hp.value) { f.hidden = true; done.hidden = false; return; }
        var p = { site: 'partners.andre.technology', kind: 'message', _subject: 'Сообщение Андрею с сайта партнёров', contact: cv, message: mv, lang: L(), page: location.href,
                  submitted_at: new Date().toISOString(), _template: 'table', _captcha: 'false' };
        var jobs = [fetch(MAIL, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(p) })];
        if (RELAY) jobs.push(fetch(RELAY.replace(/\/$/, '') + '/message', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(p) }));
        jobs.forEach(function (j) { j.catch(function () {}); });
        f.hidden = true; done.hidden = false; f.reset();
      };
      b.setAttribute('aria-label', t.t); b.title = t.l;
    }
    function open() { render(); c.hidden = false; b.setAttribute('aria-expanded', 'true'); var i = c.querySelector('input'); if (i) i.focus(); }
    function close() { c.hidden = true; b.setAttribute('aria-expanded', 'false'); }
    b.onclick = function () { if (c.hidden) open(); else close(); };
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();

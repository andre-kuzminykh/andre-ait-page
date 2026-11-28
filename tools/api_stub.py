# -*- coding: utf-8 -*-
"""NFR-SITE113 — заглушка публичного API партнёров продукта Andre AI для проверок сайта на столе.

Договорённость сайтов и продукта 26.11 (§2–§3). Продукт strategy.andre.technology отдаёт:

  GET  /api/partners/public?lang=ru|en → 200 {ok: true, partners: [...]} — формат partners/partners.json, только
       активные партнёры; без флага — пустой список;
  POST /api/partners/requests          → 201 {ok, id} — {partner_slug, name, email, company, message, lang};
  POST /api/partners/applications      → 201 {ok, id} — {name, email, linkedin, experience, rate_usd, lang};
       без флага — 404;

и открывает CORS двум адресам сайта (andre.technology, partners.andre.technology): GET, POST, OPTIONS. Заглушка
делает то же на 127.0.0.1 — сайт и она на разных портах, поэтому браузер проверяет CORS по-настоящему, с
предзапросом у POST с JSON. И ломается так, как может сломаться продукт:

  stub.mode       — каталог: "ok" | "empty" | "error" (500) | "slow" (ответ позже тайм-аута страницы) |
                    "nocors" (без Access-Control-Allow-Origin) | "badjson" | "notok" ({ok: false});
  stub.catalog_mode — каталог цен (GET /api/pricing/catalog): "v3" (прежний, без v: 4 — продукт без флага PRICING_V4; по
                    умолчанию) | "off" (404 — ручки нет) | "v4" ({v: 4, levels, interview, platform, starter, ops_per_unit, commission_bp}) | "v4_product" (то же
                    с version: 4 вместо v — так писал сервер продукта в 73b9ff3; с da992a3 он пишет оба) | "error" | "badjson" | "slow" |
                    "nocors";
  stub.post_mode  — заявки: "ok" | "error" (500) | "off" (404, флаг выключен) | "nocors" (предзапрос без CORS) |
                    "notok" (200 {ok: false}) | "slow" | "nomultipart" (заявка с CV формой multipart — 400, JSON — 201).
  Заявка с CV приходит формой multipart (FR-SITE157): в stub.seen — поля строками и cv = {filename, size, type}.

Страница партнёров берёт адрес продукта из строки window.AIT_API, если она задана до загрузки скрипта
(в Playwright — add_init_script); из адреса страницы он не подменяется.

    stub = ApiStub(origins=[site, sub])   # без origins — любой Origin
    stub.partners = [...]; stub.mode = "empty"
    stub.seen      # [(метод, путь, Origin, тело JSON или None)] — запросы API партнёров, без предзапросов
    stub.catalogs  # [(путь, Origin, Cookie)] — запросы каталога цен (GET /api/pricing/catalog); Cookie — None, если кук не прислали
    stub.preflights  # [(путь, Origin, запрошенные заголовки)] — предзапросы CORS (с перехватом запросов Playwright их не шлёт)
    stub.url       # http://127.0.0.1:N
    stub.stop()

Вручную — заглушка на порту 8787 (любой Origin) с обоими видами профилей (FR-SITE160, demo_partners): консультант с уровнем
(поле level продукта под флагом PRICING_V4 — карточка показывает уровень и цену за процесс) и без уровня (ставка в час):

    python3 tools/api_stub.py [порт]
"""
import http.server
import json
import os
import socketserver
import sys
import threading
import time
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLIC = "/api/partners/public"
POSTS = ("/api/partners/requests", "/api/partners/applications")
CATALOG = "/api/pricing/catalog"   # FR-SITE163…165: каталог цен продукта (контракт andre-ai-strategy 73b9ff3)


class ApiStub:
    def __init__(self, origins=None, partners=None, delay=5.0, port=0):
        self.origins = set(origins) if origins else None
        self.partners = list(partners or [])
        self.mode, self.post_mode, self.delay = "ok", "ok", delay
        self.catalog_mode = "v3"    # как продукт без флага PRICING_V4: прежний каталог, без v: 4
        self.seen, self.preflights, self.catalogs, self._ids, self._lock = [], [], [], 0, threading.Lock()
        stub = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _allow(self, mode):
                """CORS как у продукта: свой Origin — разрешён, чужой и режим nocors — без заголовка (браузер ответ не отдаст)."""
                origin = self.headers.get("Origin")
                if mode == "nocors" or not origin or (stub.origins is not None and origin not in stub.origins):
                    return
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Vary", "Origin")

            def _reply(self, code, body, mode):
                data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self._allow(mode)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(data)

            def _path(self):
                return urllib.parse.urlsplit(self.path).path

            def do_OPTIONS(self):
                mode = stub.post_mode if self._path() in POSTS else stub.catalog_mode if self._path() == CATALOG else stub.mode
                with stub._lock:
                    stub.preflights.append((self._path(), self.headers.get("Origin"), self.headers.get("Access-Control-Request-Headers")))
                self.send_response(204)
                self._allow(mode)
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Max-Age", "0")
                self.send_header("Content-Length", "0")
                self.end_headers()

            def do_GET(self):
                path, mode = self._path(), stub.mode
                if path == CATALOG:
                    return self._catalog(stub.catalog_mode)
                stub._note("GET", self.path, self.headers.get("Origin"), None)
                if path != PUBLIC:
                    return self._reply(404, {"ok": False, "error": "not found"}, mode)
                if mode == "slow":
                    time.sleep(stub.delay)
                if mode == "error":
                    return self._reply(500, {"ok": False, "error": "boom"}, mode)
                if mode == "badjson":
                    return self._reply(200, b"<html>not json</html>", mode)
                if mode == "notok":
                    return self._reply(200, {"ok": False}, mode)
                return self._reply(200, {"ok": True, "partners": [] if mode == "empty" else stub.partners}, mode)

            def _catalog(self, mode):
                """FR-SITE165: каталог цен продукта — v4 (как в договорённости: v: 4; как в коде продукта: version: 4), прежний (без
                v: 4), без флага цен — 404, и сбои: 500, не JSON, молчание дольше ожидания, закрытый CORS. Запрос — в stub.catalogs, с Cookie:
                сайт спрашивает каталог без кук (NFR-SITE121)."""
                with stub._lock:
                    stub.catalogs.append((self.path, self.headers.get("Origin"), self.headers.get("Cookie")))
                if mode == "slow":
                    time.sleep(stub.delay)
                if mode == "off":
                    return self._reply(404, {"ok": False, "error": "not found"}, mode)
                if mode == "error":
                    return self._reply(500, {"ok": False, "error": "boom"}, mode)
                if mode == "badjson":
                    return self._reply(200, b"<html>not json</html>", mode)
                body = catalog_v3() if mode == "v3" else catalog_v4("version" if mode == "v4_product" else "v")   # v4 / v4_product
                return self._reply(200, body, mode)

            def do_POST(self):
                path, mode = self._path(), stub.post_mode
                n = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(n) if n else b""
                ctype = self.headers.get("Content-Type") or ""
                multipart = ctype.startswith("multipart/form-data")
                try:
                    body = form_fields(ctype, raw) if multipart else (json.loads(raw.decode("utf-8")) if raw else None)
                except ValueError:
                    body = raw.decode("utf-8", "replace")
                stub._note("POST", path, self.headers.get("Origin"), body)
                if path not in POSTS or mode == "off":
                    return self._reply(404, {"ok": False, "error": "not found"}, mode)
                if mode == "nomultipart" and multipart:     # продукт без приёма файлов (флаг IMPL_V1 выключен): форма с CV — 400
                    return self._reply(400, {"ok": False, "error": "form", "field": "form"}, mode)
                if mode == "slow":
                    time.sleep(stub.delay)
                if mode == "error":
                    return self._reply(500, {"ok": False, "error": "boom"}, mode)
                if mode == "notok":
                    return self._reply(200, {"ok": False, "error": "rejected"}, mode)
                with stub._lock:
                    stub._ids += 1
                    i = stub._ids
                return self._reply(201, {"ok": True, "id": i}, mode)

        class Server(socketserver.ThreadingTCPServer):
            allow_reuse_address = True
            daemon_threads = True

            def handle_error(self, *a):
                pass

        self._srv = Server(("127.0.0.1", port), Handler)
        self.url = "http://127.0.0.1:%d" % self._srv.server_address[1]
        threading.Thread(target=self._srv.serve_forever, daemon=True).start()

    def _note(self, method, path, origin, body):
        with self._lock:
            self.seen.append((method, path, origin, body))

    def posts(self, path=None):
        """Тела принятых POST (по пути, если задан)."""
        with self._lock:
            return [b for m, p, o, b in self.seen if m == "POST" and (path is None or p == path)]

    def reset(self, mode="ok", post_mode="ok", catalog="v3"):
        with self._lock:
            self.seen, self.preflights, self.catalogs = [], [], []
        self.mode, self.post_mode, self.catalog_mode = mode, post_mode, catalog

    def stop(self):
        self._srv.shutdown()
        self._srv.server_close()


def form_fields(ctype, raw):
    """FR-SITE157: заявка с CV — multipart, как её принимает продукт: текстовые поля — строками, файл — {filename, size, type}."""
    from email.parser import BytesParser
    from email.policy import HTTP
    msg = BytesParser(policy=HTTP).parsebytes(b"Content-Type: " + ctype.encode("latin-1") + b"\r\n\r\n" + raw)
    out = {}
    for part in msg.iter_parts():
        name, data = part.get_param("name", header="content-disposition"), part.get_payload(decode=True) or b""
        out[name] = {"filename": part.get_filename(), "size": len(data), "type": part.get_content_type()} if part.get_filename() else data.decode("utf-8")
    return out


def _program():
    with open(os.path.join(ROOT, "partners", "program.json"), encoding="utf-8") as f:
        return json.load(f)


def catalog_v4(key="v"):
    """FR-SITE165: каталог цен v4 в виде продукта (andre-ai-strategy 73b9ff3, GET /api/pricing/catalog под PRICING_V4) — числа из
    partners/program.json. key — как называется номер версии: «v» (договорённость) или «version» (так писал сервер продукта в 73b9ff3;
    с da992a3 — оба ключа)."""
    prog = _program()
    return {"ok": True, key: 4,
            "levels": [{"id": lv["id"], "rank": i + 1, "name": lv["name"], "price_cents": lv["client"]["eur"], "price10_cents": lv["client10"]["eur"],
                        "payout10_cents": lv["payout10"]["eur"], "payout_cents": lv["payout10"]["eur"] // 10,
                        "work": {"ru": "", "en": ""}, "raises": {"ru": "", "en": ""}}
                       for i, lv in enumerate(prog["levels"])],
            "interview": {"cents": prog["interview"]["price"]["eur"], "block": prog["interview"]["processes"]},
            "platform": {"cents": prog["neuronium"]["price"]["usd"], "block": prog["neuronium"]["processes"]},
            "starter": {"cents": prog["starter"]["price"]["eur"], "level": prog["starter"]["level"]},
            "ops_per_unit": 12, "commission_bp": prog["commission"]["percent"] * 100}


def catalog_v3():
    """Прежний каталог продукта (без PRICING_V4): цены «от» по размеру компании, без номера версии 4."""
    return {"ok": True, "currency": "usd", "bands": [], "packages": ["strategy", "platform", "transformation"], "min_rate_cents": 5000,
            "review_maps_per_hour": 10}


def demo_partners(examples):
    """FR-SITE160, FR-SITE165: каталог «продукта» с обоими видами профилей — как отдаёт продукт под флагом PRICING_V4 (73b9ff3,
    decorate_card): у Ники уровень — level (id), level_name, price_per_process_eur и номер сертификата, и промокод; у Лукаса уровня
    нет — ставка в час, как прежде. Пометки примера у профилей продукта нет."""
    def one(src, slug, **extra):
        p = json.loads(json.dumps(src))
        p.update(slug=slug, example=False)
        p.update(extra)
        return p
    return [one(examples[0], "nika-vetrova", level="middle_plus", level_name="Middle+", price_per_process_eur=10.9, certificate="AAI-2026-0001",
                promo_code="NIKA10"), one(examples[1], "lukas-brenner")]


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8787
    with open(os.path.join(ROOT, "partners", "partners.json"), encoding="utf-8") as f:
        partners = demo_partners(json.load(f))
    stub = ApiStub(partners=partners, port=port)
    print("заглушка продукта: %s%s (на странице: window.AIT_API = '%s')" % (stub.url, PUBLIC, stub.url))
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        stub.stop()


if __name__ == "__main__":
    main()

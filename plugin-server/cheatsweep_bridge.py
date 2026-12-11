#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CheatSweep - puente HTTP local -> API (HTTPS).

PARA QUE SIRVE
    El plugin de CS 1.6 (AMX Mod X, archivo cheatsweep.amxx) NO sabe hablar HTTPS: el modulo "sockets" de
    AMX Mod X no tiene TLS. Si tu API de CheatSweep vive en HTTPS (por ejemplo en Render u cualquier hosting),
    este puentecito corre al lado del servidor de juego, escucha en 127.0.0.1 por HTTP y reenvia los pedidos
    a tu API por HTTPS. El plugin apunta cs_api_host a 127.0.0.1 y cs_api_port al puerto del puente.

    Para CS 2 NO hace falta: el plugin de CounterStrikeSharp (C#) usa HttpClient y habla HTTPS directo.

COMO SE USA
    # Linux (en la misma maquina del servidor de CS 1.6)
    python3 cheatsweep_bridge.py --api https://tu-api.onrender.com

    # Windows
    py cheatsweep_bridge.py --api https://tu-api.onrender.com

    Opciones:
      --api    URL base de tu API (obligatorio). Ej: https://cheatsweep.onrender.com
      --bind   IP local donde escuchar (por defecto 127.0.0.1; NO lo expongas a internet)
      --port   puerto local (por defecto 27888; el mismo cs_api_port del plugin)
      --timeout segundos maximos por pedido a la API (por defecto 15)

    Dejalo corriendo (o pone un servicio/tarea al inicio). No necesita dependencias: solo Python 3.
    La llave de servidor (X-Server-Key) viaja en cada pedido del plugin; el puente la reenvia tal cual: no
    guarda ni necesita la llave de admin, asi que el puente no puede leer ni borrar reportes.
"""
import argparse
import json
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = ""
TIMEOUT = 15
HOP_BY_HOP = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
              "te", "trailers", "transfer-encoding", "upgrade", "host", "content-length"}


class BridgeHandler(BaseHTTPRequestHandler):
    server_version = "CheatSweepBridge/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # silencio el log por defecto (ruidoso)
        pass

    def _log(self, msg):
        sys.stdout.write("[cheatsweep-bridge] %s\n" % msg)
        sys.stdout.flush()

    def _proxy(self):
        # cuerpo del pedido original (si hay)
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length > 0 else None

        # armar la URL destino: api_base + path (con su query)
        target = UPSTREAM + self.path
        req = urllib.request.Request(target, data=body, method=self.command)

        # copiar headers relevantes (menos los hop-by-hop): asi viaja X-Server-Key, Content-Type, Accept...
        for key, value in self.headers.items():
            if key.lower() in HOP_BY_HOP:
                continue
            req.add_header(key, value)
        if body is not None and not req.has_header("Content-Type"):
            req.add_header("Content-Type", "application/json")
        req.add_header("X-CheatSweep-Bridge", "1")

        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                data = resp.read()
                self._reply(resp.status, resp.headers.get("Content-Type", "application/octet-stream"), data)
                self._log("%s %s -> %d" % (self.command, self.path, resp.status))
        except urllib.error.HTTPError as e:
            data = e.read()
            self._reply(e.code, e.headers.get("Content-Type", "application/json"), data)
            self._log("%s %s -> %d (respuesta de la API)" % (self.command, self.path, e.code))
        except Exception as e:  # noqa: BLE001
            payload = json.dumps({"error": "el puente no pudo llegar a la API: %s" % e}).encode("utf-8")
            self._reply(502, "application/json", payload)
            self._log("ERROR %s %s: %s" % (self.command, self.path, e))

    def _reply(self, code, ctype, data):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Connection", "close")
        self.end_headers()
        if data:
            self.wfile.write(data)

    # todos los metodos van al mismo proxy
    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = _proxy


def main():
    global UPSTREAM, TIMEOUT
    ap = argparse.ArgumentParser(description="Puente HTTP local -> API de CheatSweep (HTTPS).")
    ap.add_argument("--api", required=True, help="URL base de tu API, ej: https://tu-api.onrender.com")
    ap.add_argument("--bind", default="127.0.0.1", help="IP local donde escuchar (por defecto 127.0.0.1)")
    ap.add_argument("--port", type=int, default=27888, help="puerto local (por defecto 27888)")
    ap.add_argument("--timeout", type=int, default=15, help="segundos maximos por pedido a la API")
    args = ap.parse_args()

    UPSTREAM = args.api.rstrip("/")
    TIMEOUT = max(1, args.timeout)

    srv = ThreadingHTTPServer((args.bind, args.port), BridgeHandler)
    print("[cheatsweep-bridge] escuchando en http://%s:%d  ->  %s" % (args.bind, args.port, UPSTREAM))
    print("[cheatsweep-bridge] en el plugin: cs_api_host \"%s\"  cs_api_port \"%d\"" % (args.bind, args.port))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[cheatsweep-bridge] cortado.")
        srv.server_close()


if __name__ == "__main__":
    main()

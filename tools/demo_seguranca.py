"""Repete os testes de seguranca do relatorio do Teste Cruzado contra o servidor.

Uso:
    python tasks.py run                    # em um terminal
    python tools/demo_seguranca.py         # em outro terminal

Para mostrar o "antes", rode o mesmo script com o servidor na versao antiga
(veja docs/melhorias-teste-cruzado.md).
"""

import json
import sys
from urllib import error, request

BASE_URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")


def call(method, path, body=None, headers=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = request.Request(BASE_URL + path, data=data, method=method, headers={
        "Content-Type": "application/json",
        **(headers or {}),
    })
    try:
        with request.urlopen(req, timeout=30) as response:
            return response.status, response.headers
    except error.HTTPError as exc:
        return exc.code, exc.headers


def show(ok, title, result, before):
    print(f"[{'OK   ' if ok else 'FALHA'}] {title}")
    print(f"        agora: {result}")
    print(f"        antes: {before}\n")


print(f"Servidor: {BASE_URL}\n")

status, _ = call("POST", "/catalog/rebuild", {})
show(status in (401, 403), "S01 - recriar o catalogo sem login", f"HTTP {status}",
     "HTTP 200 'Catalogo local recriado com sucesso'")

status, _ = call("POST", "/simulate/analyze", {"message": 123})
show(status == 400, "P06 - JSON com numero no campo message", f"HTTP {status}", "HTTP 500")

status, _ = call("POST", "/simulate/analyze", ["teste"])
show(status == 400, "P06 - JSON em formato de lista", f"HTTP {status}", "HTTP 500")

status, _ = call("POST", "/simulate/analyze", {"message": "x" * 200_000})
show(status in (400, 413), "S02 - mensagem com 200 mil caracteres", f"HTTP {status}",
     "aceita e processada")

_, headers = call("GET", "/health", headers={"Origin": "http://origem-teste.invalid"})
cors = headers.get("Access-Control-Allow-Origin")
show(cors is None, "S07 - CORS para um site desconhecido",
     f"Access-Control-Allow-Origin: {cors or '(ausente, navegador bloqueia)'}",
     "Access-Control-Allow-Origin: * (qualquer site)")

_, headers = call("GET", "/")
frame = headers.get("X-Frame-Options")
show(frame == "DENY", "Extra - impedir que outro site embuta o DreamPC",
     f"X-Frame-Options: {frame}", "sem protecao")

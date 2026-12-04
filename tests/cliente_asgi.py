"""Cliente ASGI mínimo para testar a API sem dependências extras (sem httpx)."""

from __future__ import annotations

import asyncio
import json
from typing import Any
from urllib.parse import urlencode


class Resposta:
    """Resposta HTTP simplificada."""

    def __init__(self, status_code: int, corpo: bytes) -> None:
        self.status_code = status_code
        self.corpo = corpo

    def json(self) -> Any:
        return json.loads(self.corpo) if self.corpo else None


class ClienteAsgi:
    """Executa requisições direto no app ASGI."""

    def __init__(self, app) -> None:
        self._app = app

    def request(self, metodo: str, caminho: str, json_corpo: Any = None, params: dict | None = None) -> Resposta:
        return asyncio.run(self._chamar(metodo, caminho, json_corpo, params))

    def get(self, caminho, params=None):
        return self.request("GET", caminho, params=params)

    def post(self, caminho, json=None):
        return self.request("POST", caminho, json)

    def put(self, caminho, json=None):
        return self.request("PUT", caminho, json)

    def patch(self, caminho, json=None):
        return self.request("PATCH", caminho, json)

    def delete(self, caminho):
        return self.request("DELETE", caminho)

    async def _chamar(self, metodo, caminho, json_corpo, params) -> Resposta:
        corpo = json.dumps(json_corpo).encode() if json_corpo is not None else b""
        cabecalhos = [(b"host", b"testserver"), (b"content-length", str(len(corpo)).encode())]
        if json_corpo is not None:
            cabecalhos.append((b"content-type", b"application/json"))
        escopo = {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
            "method": metodo, "scheme": "http", "path": caminho, "raw_path": caminho.encode(),
            "query_string": urlencode(params or {}).encode(), "root_path": "",
            "headers": cabecalhos, "client": ("testclient", 5000), "server": ("testserver", 80),
        }
        enviado = False
        resposta = {"status": 500, "corpo": b""}

        async def receive():
            nonlocal enviado
            if not enviado:
                enviado = True
                return {"type": "http.request", "body": corpo, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(mensagem):
            if mensagem["type"] == "http.response.start":
                resposta["status"] = mensagem["status"]
            elif mensagem["type"] == "http.response.body":
                resposta["corpo"] += mensagem.get("body", b"")

        await self._app(escopo, receive, send)
        return Resposta(resposta["status"], resposta["corpo"])

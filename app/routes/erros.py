"""Tradução das exceções de negócio para respostas HTTP."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.models.excecoes import ErroDeNegocio


def registrar_tratadores(app: FastAPI) -> None:
    """Registra o handler que converte ErroDeNegocio no STATUS_HTTP da própria exceção."""

    @app.exception_handler(ErroDeNegocio)
    async def tratar_erro_de_negocio(_: Request, erro: ErroDeNegocio) -> JSONResponse:
        return JSONResponse(status_code=erro.STATUS_HTTP, content={"detail": erro.mensagem})

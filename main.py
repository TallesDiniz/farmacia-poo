
"""Ponto de entrada da API: uvicorn main:app"""

from __future__ import annotations

from fastapi import FastAPI

from app.routes import produtos, vendas
from app.routes.erros import registrar_tratadores

app = FastAPI(
    title="Farmácia de Bairro — API",
    description="Controle de estoque e vendas (POO · FATEC Mogi das Cruzes).",
    version="1.0.0",
)

registrar_tratadores(app)

app.include_router(produtos.router)
app.include_router(vendas.router)


@app.get("/")
def inicio():
    return {
        "mensagem": "API da Farmácia de Bairro funcionando!",
        "versao": "1.0.0",
        "documentacao": "/docs"
    }

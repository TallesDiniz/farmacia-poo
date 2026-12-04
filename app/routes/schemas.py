"""Schemas Pydantic: validam apenas o FORMATO; as regras ficam nos models."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ProdutoCriar(BaseModel):
    """Corpo do POST /produtos."""

    model_config = ConfigDict(extra="forbid")

    categoria: Literal["medicamento", "controlado", "higiene"]
    nome: str
    preco: Decimal
    estoque: int
    fabricante: str
    validade: date


class ProdutoSubstituir(BaseModel):
    """Corpo do PUT /produtos/{id}: todos os campos editáveis (categoria não muda)."""

    model_config = ConfigDict(extra="forbid")

    nome: str
    preco: Decimal
    estoque: int
    fabricante: str
    validade: date


class ProdutoParcial(BaseModel):
    """Corpo do PATCH /produtos/{id}: qualquer subconjunto dos campos editáveis."""

    model_config = ConfigDict(extra="forbid")

    nome: str | None = None
    preco: Decimal | None = None
    estoque: int | None = None
    fabricante: str | None = None
    validade: date | None = None


class ProdutoResposta(BaseModel):
    """Produto devolvido pela API."""

    id: int
    categoria: str
    nome: str
    preco: Decimal
    estoque: int
    fabricante: str
    validade: date


class ItemVendaEntrada(BaseModel):
    """Item enviado no POST /vendas."""

    produto_id: int
    quantidade: int


class VendaCriar(BaseModel):
    """Corpo do POST /vendas."""

    itens: list[ItemVendaEntrada]
    numero_receita: str | None = None


class ItemVendaResposta(BaseModel):
    """Item de venda devolvido pela API."""

    produto_id: int
    quantidade: int
    preco_unitario: Decimal
    subtotal: Decimal


class VendaResposta(BaseModel):
    """Venda devolvida pela API."""

    id: int
    data_hora: datetime
    numero_receita: str | None
    itens: list[ItemVendaResposta]
    total: Decimal


class TotalVendaResposta(BaseModel):
    """Resposta da rota de cálculo GET /vendas/{id}/total."""

    venda_id: int
    total: Decimal


class ErroResposta(BaseModel):
    """Formato dos erros de negócio."""

    detail: str


class Mensagens:
    """Documentação das respostas de erro no Swagger."""

    E404 = {404: {"model": ErroResposta, "description": "Recurso não encontrado"}}
    E409 = {409: {"model": ErroResposta, "description": "Conflito com o estado atual"}}
    E422 = {422: {"description": "Dado inválido (formato ou regra de negócio)"}}

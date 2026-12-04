"""Rotas de /produtos: só formato HTTP; regra fica em controllers/models."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status

from app.controllers import ProdutoController
from app.dependencias import get_produto_controller
from app.routes.schemas import (
    Mensagens,
    ProdutoCriar,
    ProdutoParcial,
    ProdutoResposta,
    ProdutoSubstituir,
)

router = APIRouter(prefix="/produtos", tags=["Produtos"])


@router.get("", response_model=list[ProdutoResposta], responses={**Mensagens.E422})
def listar_produtos(tipo: str | None = None, ctrl: ProdutoController = Depends(get_produto_controller)):
    """Lista produtos; `tipo` filtra por categoria (medicamento, controlado, higiene)."""
    return ctrl.listar(tipo)


@router.get("/{id}", response_model=ProdutoResposta, responses={**Mensagens.E404})
def buscar_produto(id: int, ctrl: ProdutoController = Depends(get_produto_controller)):
    """Busca produto por id."""
    return ctrl.buscar(id)


@router.post(
    "",
    response_model=ProdutoResposta,
    status_code=status.HTTP_201_CREATED,
    responses={**Mensagens.E422},
)
def criar_produto(corpo: ProdutoCriar, ctrl: ProdutoController = Depends(get_produto_controller)):
    """Cria produto (produto vencido é recusado)."""
    return ctrl.criar(corpo.model_dump())


@router.put(
    "/{id}",
    response_model=ProdutoResposta,
    responses={**Mensagens.E404, **Mensagens.E422},
)
def substituir_produto(
    id: int, corpo: ProdutoSubstituir, ctrl: ProdutoController = Depends(get_produto_controller)
):
    """Altera todos os campos editáveis do produto."""
    return ctrl.substituir(id, corpo.model_dump())


@router.patch(
    "/{id}",
    response_model=ProdutoResposta,
    responses={**Mensagens.E404, **Mensagens.E422},
)
def alterar_produto(
    id: int, corpo: ProdutoParcial, ctrl: ProdutoController = Depends(get_produto_controller)
):
    """Altera parcialmente o produto: só os campos enviados mudam."""
    return ctrl.alterar_parcial(id, corpo.model_dump(exclude_unset=True))


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**Mensagens.E404, **Mensagens.E409},
)
def remover_produto(id: int, ctrl: ProdutoController = Depends(get_produto_controller)):
    """Remove produto; recusa se já foi vendido (RN06)."""
    ctrl.remover(id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

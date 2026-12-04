"""Rotas de /vendas: só formato HTTP; regra fica em controllers/models."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from app.controllers import VendaController
from app.dependencias import get_venda_controller
from app.routes.schemas import Mensagens, TotalVendaResposta, VendaCriar, VendaResposta

router = APIRouter(prefix="/vendas", tags=["Vendas"])


@router.post(
    "",
    response_model=VendaResposta,
    status_code=status.HTTP_201_CREATED,
    responses={**Mensagens.E404, **Mensagens.E409, **Mensagens.E422},
)
def registrar_venda(corpo: VendaCriar, ctrl: VendaController = Depends(get_venda_controller)):
    """Registra venda validando estoque, validade e receita."""
    return ctrl.registrar([item.model_dump() for item in corpo.itens], corpo.numero_receita)


@router.get("/{id}", response_model=VendaResposta, responses={**Mensagens.E404})
def buscar_venda(id: int, ctrl: VendaController = Depends(get_venda_controller)):
    """Busca venda por id."""
    return ctrl.buscar(id)


@router.get("/{id}/total", response_model=TotalVendaResposta, responses={**Mensagens.E404})
def total_da_venda(id: int, ctrl: VendaController = Depends(get_venda_controller)):
    """Rota de cálculo do tema: total da venda com desconto polimórfico."""
    return ctrl.total(id)

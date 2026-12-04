"""Montagem dos repositórios e controllers (injeção de dependência do FastAPI)."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from app.controllers import ProdutoController, VendaController
from app.repositories import RepositorioJson

PASTA_DADOS = Path(__file__).resolve().parent / "data"


@lru_cache
def _repo_produtos() -> RepositorioJson:
    return RepositorioJson(PASTA_DADOS / "produtos.json", "Produto")


@lru_cache
def _repo_vendas() -> RepositorioJson:
    return RepositorioJson(PASTA_DADOS / "vendas.json", "Venda")


def get_produto_controller() -> ProdutoController:
    """Controller de produtos com o repositório JSON padrão."""
    return ProdutoController(_repo_produtos(), _repo_vendas())


def get_venda_controller() -> VendaController:
    """Controller de vendas com o repositório JSON padrão."""
    return VendaController(_repo_vendas(), _repo_produtos())

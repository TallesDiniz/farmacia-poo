"""Fixtures compartilhadas dos testes."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from app.controllers import ProdutoController, VendaController
from app.repositories import RepositorioJson


@pytest.fixture
def futuro() -> date:
    """Data de validade segura (não vencida)."""
    return date.today() + timedelta(days=365)


@pytest.fixture
def repos(tmp_path):
    """Repositórios JSON isolados em pasta temporária."""
    return (
        RepositorioJson(tmp_path / "produtos.json", "Produto"),
        RepositorioJson(tmp_path / "vendas.json", "Venda"),
    )


@pytest.fixture
def produtos_ctrl(repos) -> ProdutoController:
    return ProdutoController(repos[0], repos[1])


@pytest.fixture
def vendas_ctrl(repos) -> VendaController:
    return VendaController(repos[1], repos[0])

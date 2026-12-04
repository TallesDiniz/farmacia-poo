"""Testes dos controllers (fluxo da aplicação sem HTTP)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from app.models import Conflito, DadoInvalido, NaoEncontrado


def _produto(futuro, **extra):
    base = dict(categoria="medicamento", nome="Dipirona", preco="10.00", estoque=10,
                fabricante="Lab", validade=futuro)
    base.update(extra)
    return base


def test_registrar_venda_baixa_estoque_e_calcula_total(produtos_ctrl, vendas_ctrl, futuro):
    produto = produtos_ctrl.criar(_produto(futuro))
    venda = vendas_ctrl.registrar([{"produto_id": produto["id"], "quantidade": 4}], None)
    assert produtos_ctrl.buscar(produto["id"])["estoque"] == 6
    assert vendas_ctrl.total(venda["id"])["total"] == Decimal("36.00")


def test_venda_de_produto_inexistente_levanta_nao_encontrado(vendas_ctrl):
    with pytest.raises(NaoEncontrado):
        vendas_ctrl.registrar([{"produto_id": 99, "quantidade": 1}], None)


def test_venda_invalida_nao_altera_nenhum_estoque(produtos_ctrl, vendas_ctrl, futuro):
    a = produtos_ctrl.criar(_produto(futuro, estoque=5))
    b = produtos_ctrl.criar(_produto(futuro, nome="Outro", estoque=1))
    with pytest.raises(Conflito):
        vendas_ctrl.registrar(
            [{"produto_id": a["id"], "quantidade": 2}, {"produto_id": b["id"], "quantidade": 2}], None
        )
    assert produtos_ctrl.buscar(a["id"])["estoque"] == 5


def test_excluir_produto_ja_vendido_levanta_conflito(produtos_ctrl, vendas_ctrl, futuro):
    produto = produtos_ctrl.criar(_produto(futuro))
    vendas_ctrl.registrar([{"produto_id": produto["id"], "quantidade": 1}], None)
    with pytest.raises(Conflito):
        produtos_ctrl.remover(produto["id"])


def test_excluir_produto_nunca_vendido(produtos_ctrl, futuro):
    produto = produtos_ctrl.criar(_produto(futuro))
    produtos_ctrl.remover(produto["id"])
    with pytest.raises(NaoEncontrado):
        produtos_ctrl.buscar(produto["id"])


def test_alterar_parcial_muda_so_o_informado(produtos_ctrl, futuro):
    produto = produtos_ctrl.criar(_produto(futuro))
    novo = produtos_ctrl.alterar_parcial(produto["id"], {"estoque": 99})
    assert novo["estoque"] == 99
    assert novo["nome"] == "Dipirona"
    assert novo["preco"] == "10.00"


def test_alterar_parcial_sem_campos_levanta_dado_invalido(produtos_ctrl, futuro):
    produto = produtos_ctrl.criar(_produto(futuro))
    with pytest.raises(DadoInvalido):
        produtos_ctrl.alterar_parcial(produto["id"], {})


def test_listar_filtra_por_tipo_e_rejeita_tipo_invalido(produtos_ctrl, futuro):
    produtos_ctrl.criar(_produto(futuro))
    produtos_ctrl.criar(_produto(futuro, categoria="higiene", nome="Sabonete"))
    assert [p["nome"] for p in produtos_ctrl.listar("higiene")] == ["Sabonete"]
    assert len(produtos_ctrl.listar()) == 2
    with pytest.raises(DadoInvalido):
        produtos_ctrl.listar("outro")

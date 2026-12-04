"""Testes das regras de venda: RN01, RN02, RN04 e RN05."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.models import Conflito, Controlado, DadoInvalido, Higiene, Medicamento, Venda


def _med(futuro, **extra):
    base = dict(nome="Dipirona", preco="10.00", estoque=10, fabricante="Lab", validade=futuro, id=1)
    base.update(extra)
    return Medicamento(**base)


def test_controlado_sem_receita_levanta_dado_invalido(futuro):
    controlado = Controlado(nome="Rivotril", preco="50", estoque=5, fabricante="Lab", validade=futuro, id=1)
    venda = Venda(numero_receita="   ")
    venda.adicionar_item(controlado, 1)
    with pytest.raises(DadoInvalido):
        venda.confirmar()
    assert controlado.estoque == 5


def test_controlado_com_receita_e_vendido(futuro):
    controlado = Controlado(nome="Rivotril", preco="50", estoque=5, fabricante="Lab", validade=futuro, id=1)
    venda = Venda(numero_receita=" 12345 ")
    venda.adicionar_item(controlado, 2)
    venda.confirmar()
    assert controlado.estoque == 3
    assert venda.numero_receita == "12345"


def test_venda_maior_que_estoque_levanta_conflito_e_nao_altera_saldo(futuro):
    produto = _med(futuro, estoque=2)
    venda = Venda()
    with pytest.raises(Conflito):
        venda.adicionar_item(produto, 3)
    assert produto.estoque == 2


def test_itens_repetidos_somam_e_respeitam_estoque(futuro):
    produto = _med(futuro, estoque=5)
    venda = Venda()
    venda.adicionar_item(produto, 3)
    with pytest.raises(Conflito):
        venda.adicionar_item(produto, 3)


def test_total_agrupa_itens_repetidos_com_desconto_polimorfico(futuro):
    med = _med(futuro, preco="10.00", id=1)
    hig = Higiene(nome="Sabonete", preco="20.00", estoque=10, fabricante="Lab", validade=futuro, id=2)
    venda = Venda()
    venda.adicionar_item(med, 2)
    venda.adicionar_item(hig, 1)
    venda.adicionar_item(med, 3)
    assert len(venda.itens) == 2
    assert venda.itens[0].quantidade == 5
    # medicamento: 10,00 - 10% = 9,00 x 5 = 45,00 | higiene: 20,00 - 7% = 18,60
    assert venda.total() == Decimal("63.60")


def test_produto_vencido_nao_pode_ser_vendido(futuro):
    vencido = Medicamento(
        nome="Velho", preco="5", estoque=5, fabricante="L",
        validade=date.today() - timedelta(days=1), id=1, permitir_vencido=True,
    )
    with pytest.raises(Conflito):
        Venda().adicionar_item(vencido, 1)


def test_quantidade_invalida_levanta_dado_invalido(futuro):
    with pytest.raises(DadoInvalido):
        Venda().adicionar_item(_med(futuro), 0)


def test_venda_sem_itens_levanta_dado_invalido():
    with pytest.raises(DadoInvalido):
        Venda().confirmar()


def test_preco_unitario_fica_congelado_apos_mudanca_de_preco(futuro):
    produto = _med(futuro, preco="10.00")
    venda = Venda()
    venda.adicionar_item(produto, 1)
    produto.preco = "100.00"
    assert venda.total() == Decimal("9.00")

"""Testes do domínio de produtos: classe abstrata, RN03, RN05, estoque e atualização."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from app.models import Conflito, Controlado, DadoInvalido, Higiene, Medicamento, Produto


def _dados(futuro, **extra):
    base = dict(nome="Produto", preco="100.00", estoque=10, fabricante="Lab", validade=futuro)
    base.update(extra)
    return base


def test_produto_abstrato_nao_pode_ser_instanciado(futuro):
    with pytest.raises(TypeError):
        Produto(**_dados(futuro))


@pytest.mark.parametrize(
    "classe, desconto, categoria",
    [
        (Medicamento, Decimal("0.10"), "medicamento"),
        (Controlado, Decimal("0.05"), "controlado"),
        (Higiene, Decimal("0.07"), "higiene"),
    ],
)
def test_desconto_polimorfico_por_categoria(futuro, classe, desconto, categoria):
    produto = classe(**_dados(futuro))
    assert produto.desconto() == desconto
    assert produto.categoria() == categoria


def test_preco_com_desconto_usa_decimal(futuro):
    assert Medicamento(**_dados(futuro)).preco_com_desconto() == Decimal("90.00")
    assert Controlado(**_dados(futuro)).preco_com_desconto() == Decimal("95.00")
    assert Higiene(**_dados(futuro)).preco_com_desconto() == Decimal("93.00")


def test_somente_controlado_exige_receita(futuro):
    assert Controlado(**_dados(futuro)).exige_receita() is True
    assert Medicamento(**_dados(futuro)).exige_receita() is False
    assert Higiene(**_dados(futuro)).exige_receita() is False


def test_cadastro_de_produto_vencido_levanta_dado_invalido():
    ontem = date.today() - timedelta(days=1)
    with pytest.raises(DadoInvalido):
        Medicamento(nome="X", preco="1", estoque=1, fabricante="L", validade=ontem)


def test_baixar_estoque_alem_do_saldo_levanta_conflito(futuro):
    produto = Higiene(**_dados(futuro, estoque=2))
    with pytest.raises(Conflito):
        produto.baixar_estoque(3)
    assert produto.estoque == 2


def test_estoque_negativo_levanta_dado_invalido(futuro):
    with pytest.raises(DadoInvalido):
        Higiene(**_dados(futuro, estoque=-1))


def test_atualizar_campos_parcial_mantem_os_demais(futuro):
    produto = Medicamento(**_dados(futuro))
    produto.atualizar_campos({"estoque": 3})
    assert produto.estoque == 3
    assert produto.nome == "Produto"
    assert produto.preco == Decimal("100.00")


def test_atualizar_campos_rejeita_campo_desconhecido(futuro):
    produto = Medicamento(**_dados(futuro))
    with pytest.raises(DadoInvalido):
        produto.atualizar_campos({"categoria": "higiene"})


def test_atualizar_campos_valida_cada_valor(futuro):
    produto = Medicamento(**_dados(futuro))
    with pytest.raises(DadoInvalido):
        produto.atualizar_campos({"preco": "0"})
    with pytest.raises(DadoInvalido):
        produto.atualizar_campos({"validade": date.today() - timedelta(days=1)})

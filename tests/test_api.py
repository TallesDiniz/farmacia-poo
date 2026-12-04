"""Testes da API: 201/204, 404, 409, 422, rota de cálculo, PUT, PATCH e persistência."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from app.controllers import ProdutoController, VendaController
from app.dependencias import get_produto_controller, get_venda_controller
from app.repositories import RepositorioJson
from main import app
from tests.cliente_asgi import ClienteAsgi


def _ligar(tmp_path) -> ClienteAsgi:
    """Aponta a API para repositórios JSON em pasta temporária (novos objetos = 'reinício')."""
    produtos = RepositorioJson(tmp_path / "produtos.json", "Produto")
    vendas = RepositorioJson(tmp_path / "vendas.json", "Venda")
    app.dependency_overrides[get_produto_controller] = lambda: ProdutoController(produtos, vendas)
    app.dependency_overrides[get_venda_controller] = lambda: VendaController(vendas, produtos)
    return ClienteAsgi(app)


@pytest.fixture
def api(tmp_path):
    cliente = _ligar(tmp_path)
    yield cliente
    app.dependency_overrides.clear()


def _corpo(**extra):
    base = {
        "categoria": "medicamento", "nome": "Dipirona", "preco": "10.00", "estoque": 10,
        "fabricante": "Lab", "validade": (date.today() + timedelta(days=365)).isoformat(),
    }
    base.update(extra)
    return base


def test_criar_produto_retorna_201(api):
    resposta = api.post("/produtos", json=_corpo())
    assert resposta.status_code == 201
    assert resposta.json()["id"] == 1


def test_buscar_inexistente_retorna_404(api):
    assert api.get("/produtos/99").status_code == 404
    assert api.get("/vendas/99").status_code == 404
    assert api.get("/vendas/99/total").status_code == 404


def test_produto_vencido_retorna_422(api):
    ontem = (date.today() - timedelta(days=1)).isoformat()
    assert api.post("/produtos", json=_corpo(validade=ontem)).status_code == 422


def test_formato_invalido_retorna_422(api):
    assert api.post("/produtos", json=_corpo(estoque="abc")).status_code == 422


def test_venda_acima_do_estoque_retorna_409(api):
    api.post("/produtos", json=_corpo(estoque=2))
    resposta = api.post("/vendas", json={"itens": [{"produto_id": 1, "quantidade": 3}]})
    assert resposta.status_code == 409


def test_controlado_sem_receita_retorna_422(api):
    api.post("/produtos", json=_corpo(categoria="controlado"))
    resposta = api.post("/vendas", json={"itens": [{"produto_id": 1, "quantidade": 1}]})
    assert resposta.status_code == 422


def test_venda_e_rota_de_calculo(api):
    api.post("/produtos", json=_corpo())
    venda = api.post("/vendas", json={"itens": [{"produto_id": 1, "quantidade": 2},
                                               {"produto_id": 1, "quantidade": 3}]})
    assert venda.status_code == 201
    assert len(venda.json()["itens"]) == 1
    total = api.get("/vendas/1/total")
    assert total.status_code == 200
    assert total.json() == {"venda_id": 1, "total": "45.00"}
    assert api.get("/produtos/1").json()["estoque"] == 5


def test_excluir_produto_vendido_retorna_409_e_nao_vendido_204(api):
    api.post("/produtos", json=_corpo())
    api.post("/produtos", json=_corpo(nome="Outro"))
    api.post("/vendas", json={"itens": [{"produto_id": 1, "quantidade": 1}]})
    assert api.delete("/produtos/1").status_code == 409
    assert api.delete("/produtos/2").status_code == 204
    assert api.delete("/produtos/2").status_code == 404


def test_put_altera_todos_os_campos(api):
    api.post("/produtos", json=_corpo())
    corpo = _corpo()
    corpo.pop("categoria")
    corpo.update(nome="Novo", preco="20.00", estoque=1)
    resposta = api.put("/produtos/1", json=corpo)
    assert resposta.status_code == 200
    assert resposta.json()["nome"] == "Novo"


def test_put_incompleto_retorna_422(api):
    api.post("/produtos", json=_corpo())
    assert api.put("/produtos/1", json={"nome": "So o nome"}).status_code == 422


def test_patch_altera_so_o_campo_enviado(api):
    api.post("/produtos", json=_corpo())
    resposta = api.patch("/produtos/1", json={"estoque": 50})
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["estoque"] == 50
    assert dados["nome"] == "Dipirona"
    assert dados["preco"] == "10.00"
    assert api.get("/produtos/1").json()["estoque"] == 50


def test_patch_erros_404_422(api):
    assert api.patch("/produtos/99", json={"estoque": 1}).status_code == 404
    api.post("/produtos", json=_corpo())
    assert api.patch("/produtos/1", json={}).status_code == 422
    assert api.patch("/produtos/1", json={"estoque": -5}).status_code == 422
    assert api.patch("/produtos/1", json={"preco": "0"}).status_code == 422
    assert api.patch("/produtos/1", json={"nome": None}).status_code == 422
    assert api.patch("/produtos/1", json={"categoria": "higiene"}).status_code == 422
    ontem = (date.today() - timedelta(days=1)).isoformat()
    assert api.patch("/produtos/1", json={"validade": ontem}).status_code == 422


def test_listar_com_filtro_de_tipo(api):
    api.post("/produtos", json=_corpo())
    api.post("/produtos", json=_corpo(categoria="higiene", nome="Sabonete"))
    assert len(api.get("/produtos").json()) == 2
    assert [p["nome"] for p in api.get("/produtos", params={"tipo": "higiene"}).json()] == ["Sabonete"]
    assert api.get("/produtos", params={"tipo": "xyz"}).status_code == 422


def test_dados_persistem_apos_reiniciar(tmp_path):
    try:
        _ligar(tmp_path).post("/produtos", json=_corpo())
        reiniciado = _ligar(tmp_path)  # novos repositórios lendo os mesmos arquivos
        assert reiniciado.get("/produtos/1").json()["nome"] == "Dipirona"
    finally:
        app.dependency_overrides.clear()

"""Controller de vendas: orquestra models e repositórios."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from app.models.excecoes import DadoInvalido
from app.models.produto import Produto, produto_from_dict
from app.models.venda import Venda
from app.repositories.repositorio import Repositorio


class VendaController:
    """Casos de uso de venda: registrar, buscar e calcular total."""

    def __init__(self, repo_vendas: Repositorio, repo_produtos: Repositorio) -> None:
        self._vendas = repo_vendas
        self._produtos = repo_produtos

    def registrar(self, itens: list[dict[str, Any]], numero_receita: str | None) -> dict[str, Any]:
        """Monta a venda, deixa o model validar (RN01/02/04/05) e persiste estoque e venda."""
        if not itens:
            raise DadoInvalido("A venda precisa ter ao menos um item.")
        venda = Venda(numero_receita=numero_receita)
        produtos: dict[int, Produto] = {}
        for item in itens:
            produto_id = item["produto_id"]
            if produto_id not in produtos:
                registro = self._produtos.buscar_por_id(produto_id)
                produtos[produto_id] = produto_from_dict(registro, restaurar=True)
            venda.adicionar_item(produtos[produto_id], item["quantidade"])
        venda.confirmar()
        for produto in produtos.values():
            self._produtos.atualizar(produto.id, produto.to_dict())
        return self._vendas.salvar(venda.to_dict())

    def _carregar(self, id: int) -> Venda:
        dados = self._vendas.buscar_por_id(id)
        venda = Venda(
            numero_receita=dados["numero_receita"],
            id=dados["id"],
            data_hora=datetime.fromisoformat(dados["data_hora"]),
        )
        for item in dados["itens"]:
            produto = produto_from_dict(self._produtos.buscar_por_id(item["produto_id"]), restaurar=True)
            venda.restaurar_item(produto, item["quantidade"], Decimal(item["preco_unitario"]))
        return venda

    def buscar(self, id: int) -> dict[str, Any]:
        """Busca venda por id (NaoEncontrado -> 404)."""
        return self._vendas.buscar_por_id(id)

    def total(self, id: int) -> dict[str, Any]:
        """Rota de cálculo do tema: total da venda calculado pelo model."""
        venda = self._carregar(id)
        return {"venda_id": id, "total": venda.total()}

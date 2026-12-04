"""Controller de produtos: orquestra models e repositórios."""

from __future__ import annotations

from typing import Any

from app.models.excecoes import Conflito, DadoInvalido
from app.models.produto import PRODUTOS_POR_CATEGORIA, Produto, produto_from_dict
from app.repositories.repositorio import Repositorio


class ProdutoController:
    """Casos de uso de produto (CRUD, PUT e PATCH)."""

    def __init__(self, repo_produtos: Repositorio, repo_vendas: Repositorio) -> None:
        self._produtos = repo_produtos
        self._vendas = repo_vendas

    def _carregar(self, id: int) -> Produto:
        return produto_from_dict(self._produtos.buscar_por_id(id), restaurar=True)

    def listar(self, tipo: str | None = None) -> list[dict[str, Any]]:
        """Lista produtos; o filtro opcional é a categoria."""
        if tipo is not None and tipo not in PRODUTOS_POR_CATEGORIA:
            raise DadoInvalido(f"Tipo inválido. Use um de: {', '.join(PRODUTOS_POR_CATEGORIA)}.")
        registros = self._produtos.listar()
        return [r for r in registros if tipo is None or r["categoria"] == tipo]

    def buscar(self, id: int) -> dict[str, Any]:
        """Busca produto por id (NaoEncontrado -> 404)."""
        return self._carregar(id).to_dict()

    def criar(self, dados: dict[str, Any]) -> dict[str, Any]:
        """Cria produto; o model valida os dados e a RN05."""
        produto = produto_from_dict(dados)
        return self._produtos.salvar(produto.to_dict())

    def substituir(self, id: int, dados: dict[str, Any]) -> dict[str, Any]:
        """PUT: altera todos os campos editáveis."""
        produto = self._carregar(id)
        produto.atualizar_campos(dados)
        return self._produtos.atualizar(id, produto.to_dict())

    def alterar_parcial(self, id: int, dados: dict[str, Any]) -> dict[str, Any]:
        """PATCH: altera somente os campos informados."""
        if not dados:
            raise DadoInvalido("Informe ao menos um campo para alterar.")
        produto = self._carregar(id)
        produto.atualizar_campos(dados)
        return self._produtos.atualizar(id, produto.to_dict())

    def remover(self, id: int) -> None:
        """RN06: recusa a exclusão de produto que já aparece em alguma venda."""
        self._produtos.buscar_por_id(id)
        for venda in self._vendas.listar():
            if any(item["produto_id"] == id for item in venda["itens"]):
                raise Conflito("Produto já vendido não pode ser excluído (preserva o histórico).")
        self._produtos.remover(id)

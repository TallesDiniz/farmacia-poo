"""Venda e ItemVenda: composição com agrupamento de itens e total polimórfico."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

from app.models.excecoes import Conflito, DadoInvalido
from app.models.produto import Produto

CASAS_DECIMAIS = Decimal("0.01")


class ItemVenda:
    """Item de uma venda: produto, quantidade e preço unitário congelado na venda."""

    def __init__(self, produto: Produto, quantidade: int, preco_unitario: Decimal | None = None) -> None:
        """Se o preço não for informado, congela o preço já com o desconto da categoria (RN03)."""
        self._produto = produto
        self.quantidade = quantidade
        self._preco_unitario = (
            produto.preco_com_desconto() if preco_unitario is None else Decimal(preco_unitario)
        )

    @property
    def produto(self) -> Produto:
        """Produto vendido neste item."""
        return self._produto

    @property
    def quantidade(self) -> int:
        """Quantidade vendida (inteiro positivo)."""
        return self._quantidade

    @quantidade.setter
    def quantidade(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
            raise DadoInvalido("A quantidade do item deve ser um inteiro maior que zero.")
        self._quantidade = valor

    @property
    def preco_unitario(self) -> Decimal:
        """Preço unitário líquido (com desconto) congelado no momento da venda."""
        return self._preco_unitario

    def subtotal(self) -> Decimal:
        """Preço unitário congelado × quantidade."""
        return (self._preco_unitario * self._quantidade).quantize(CASAS_DECIMAIS, rounding=ROUND_HALF_UP)

    def to_dict(self) -> dict[str, Any]:
        """Dicionário serializável do item para persistência e resposta."""
        return {
            "produto_id": self._produto.id,
            "quantidade": self._quantidade,
            "preco_unitario": str(self._preco_unitario),
            "subtotal": str(self.subtotal()),
        }


class Venda:
    """Venda que compõe ItemVenda, agrupa itens repetidos e calcula o total (RN01, RN02, RN04, RN05)."""

    def __init__(
        self,
        numero_receita: str | None = None,
        id: int | None = None,
        data_hora: datetime | None = None,
    ) -> None:
        self._id = id
        self._itens: list[ItemVenda] = []
        self._numero_receita = numero_receita.strip() if isinstance(numero_receita, str) else None
        self._data_hora = data_hora if data_hora is not None else datetime.now()

    @property
    def id(self) -> int | None:
        """Identificador sequencial da venda (definido ao persistir)."""
        return self._id

    @id.setter
    def id(self, valor: int | None) -> None:
        self._id = valor

    @property
    def itens(self) -> list[ItemVenda]:
        """Cópia da lista de itens (já agrupados por produto)."""
        return list(self._itens)

    @property
    def numero_receita(self) -> str | None:
        """Número da receita informado (sem espaços nas pontas) ou None."""
        return self._numero_receita or None

    @property
    def data_hora(self) -> datetime:
        """Momento do registro da venda."""
        return self._data_hora

    def _item_do_produto(self, produto: Produto) -> ItemVenda | None:
        for item in self._itens:
            if item.produto.id == produto.id:
                return item
        return None

    def adicionar_item(self, produto: Produto, quantidade: int) -> None:
        """Adiciona item validando quantidade, validade (RN05) e estoque (RN02).

        Itens repetidos do mesmo produto são agrupados somando as quantidades (RN04).
        """
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise DadoInvalido("A quantidade do item deve ser um inteiro maior que zero.")
        if produto.esta_vencido():
            raise Conflito(f"Produto '{produto.nome}' está vencido e não pode ser vendido.")
        existente = self._item_do_produto(produto)
        total_pedido = quantidade + (existente.quantidade if existente else 0)
        if total_pedido > produto.estoque:
            raise Conflito(
                f"Estoque insuficiente para '{produto.nome}': "
                f"disponível {produto.estoque}, solicitado {total_pedido}."
            )
        if existente is not None:
            existente.quantidade = total_pedido
        else:
            self._itens.append(ItemVenda(produto, quantidade))

    def restaurar_item(self, produto: Produto, quantidade: int, preco_unitario: Decimal) -> None:
        """Recoloca um item já vendido (leitura do JSON), preservando o preço congelado."""
        self._itens.append(ItemVenda(produto, quantidade, preco_unitario))

    def validar_receita(self) -> None:
        """RN01: se algum produto exigir receita, o número da receita é obrigatório."""
        if any(item.produto.exige_receita() for item in self._itens) and not self.numero_receita:
            raise DadoInvalido("Medicamento controlado exige o número da receita na venda.")

    def confirmar(self) -> None:
        """Valida a venda e baixa o estoque de todos os itens (tudo ou nada)."""
        if not self._itens:
            raise DadoInvalido("A venda precisa ter ao menos um item.")
        self.validar_receita()
        for item in self._itens:
            if item.quantidade > item.produto.estoque:
                raise Conflito(f"Estoque insuficiente para '{item.produto.nome}'.")
        for item in self._itens:
            item.produto.baixar_estoque(item.quantidade)

    def total(self) -> Decimal:
        """RN04: soma dos subtotais (preço unitário com desconto × quantidade)."""
        return sum((item.subtotal() for item in self._itens), Decimal("0.00")).quantize(
            CASAS_DECIMAIS, rounding=ROUND_HALF_UP
        )

    def to_dict(self) -> dict[str, Any]:
        """Dicionário serializável da venda."""
        return {
            "id": self._id,
            "data_hora": self._data_hora.isoformat(),
            "numero_receita": self.numero_receita,
            "itens": [item.to_dict() for item in self._itens],
            "total": str(self.total()),
        }

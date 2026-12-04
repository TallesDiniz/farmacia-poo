"""Hierarquia de produtos da Farmácia de Bairro com desconto polimórfico."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any

from app.models.excecoes import Conflito, DadoInvalido

CASAS_DECIMAIS = Decimal("0.01")


class Produto(ABC):
    """Classe abstrata base para todos os produtos comercializados na farmácia."""

    CAMPOS_EDITAVEIS: tuple[str, ...] = ("nome", "preco", "estoque", "fabricante", "validade")

    def __init__(
        self,
        nome: str,
        preco: Decimal | str | int,
        estoque: int,
        fabricante: str,
        validade: date,
        id: int | None = None,
        *,
        permitir_vencido: bool = False,
    ) -> None:
        """Inicializa o produto validando todos os atributos via setters."""
        self.id = id
        self.nome = nome
        self.preco = preco
        self.estoque = estoque
        self.fabricante = fabricante
        self._definir_validade(validade, permitir_vencido=permitir_vencido)

    @property
    def id(self) -> int | None:
        """Identificador inteiro sequencial do produto."""
        return self._id

    @id.setter
    def id(self, valor: int | None) -> None:
        if valor is None:
            self._id = None
            return
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 1:
            raise DadoInvalido("O id do produto deve ser um inteiro maior ou igual a 1.")
        self._id = valor

    @property
    def nome(self) -> str:
        """Nome comercial do produto."""
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalido("O nome do produto é obrigatório e não pode ser vazio.")
        self._nome = valor.strip()

    @property
    def preco(self) -> Decimal:
        """Preço unitário bruto do produto em Decimal."""
        return self._preco

    @preco.setter
    def preco(self, valor: Decimal | str | int) -> None:
        if isinstance(valor, bool) or isinstance(valor, float):
            raise DadoInvalido("O preço deve ser informado como Decimal, inteiro ou string numérica.")
        try:
            convertido = Decimal(valor)
        except (InvalidOperation, TypeError, ValueError) as exc:
            raise DadoInvalido("Preço inválido para o produto.") from exc
        if not convertido.is_finite() or convertido <= Decimal("0"):
            raise DadoInvalido("O preço do produto deve ser maior que zero.")
        self._preco = convertido.quantize(CASAS_DECIMAIS, rounding=ROUND_HALF_UP)

    @property
    def estoque(self) -> int:
        """Quantidade disponível em estoque (nunca negativa)."""
        return self._estoque

    @estoque.setter
    def estoque(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise DadoInvalido("O estoque deve ser um número inteiro.")
        if valor < 0:
            raise DadoInvalido("O estoque do produto não pode ser negativo.")
        self._estoque = valor

    @property
    def fabricante(self) -> str:
        """Fabricante ou laboratório responsável pelo produto."""
        return self._fabricante

    @fabricante.setter
    def fabricante(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise DadoInvalido("O fabricante do produto é obrigatório e não pode ser vazio.")
        self._fabricante = valor.strip()

    @property
    def validade(self) -> date:
        """Data de validade do produto."""
        return self._validade

    @validade.setter
    def validade(self, valor: date) -> None:
        self._definir_validade(valor, permitir_vencido=False)

    def _definir_validade(self, valor: date, *, permitir_vencido: bool) -> None:
        """Valida a data de validade aplicando a RN05 no cadastro/atualização."""
        if not isinstance(valor, date) or isinstance(valor, datetime):
            raise DadoInvalido("A validade deve ser uma data válida (datetime.date).")
        if not permitir_vencido and valor < date.today():
            raise DadoInvalido("Não é permitido cadastrar produto com data de validade vencida.")
        self._validade = valor

    @abstractmethod
    def desconto(self) -> Decimal:
        """Retorna o percentual de desconto da categoria (RN03)."""

    @abstractmethod
    def categoria(self) -> str:
        """Retorna o identificador textual da categoria do produto."""

    def preco_com_desconto(self) -> Decimal:
        """Calcula o preço unitário líquido aplicando o desconto polimórfico (RN03)."""
        fator = Decimal("1") - self.desconto()
        return (self._preco * fator).quantize(CASAS_DECIMAIS, rounding=ROUND_HALF_UP)

    def exige_receita(self) -> bool:
        """Indica se o produto exige número de receita na venda (sobrescrito em Controlado)."""
        return False

    def esta_vencido(self, referencia: date | None = None) -> bool:
        """Retorna True se a validade for anterior à data de referência (RN05)."""
        hoje = referencia if referencia is not None else date.today()
        return self._validade < hoje

    def baixar_estoque(self, quantidade: int) -> None:
        """Debita a quantidade vendida do estoque impedindo saldo negativo (RN02)."""
        if isinstance(quantidade, bool) or not isinstance(quantidade, int) or quantidade <= 0:
            raise DadoInvalido("A quantidade para baixa de estoque deve ser um inteiro positivo.")
        if quantidade > self._estoque:
            raise Conflito(
                f"Estoque insuficiente para '{self._nome}': "
                f"disponível {self._estoque}, solicitado {quantidade}."
            )
        self._estoque -= quantidade

    def atualizar_campos(self, dados: dict[str, Any]) -> None:
        """Atualiza campos editáveis reutilizando os setters (valida tudo ou nada)."""
        for campo in dados:
            if campo not in self.CAMPOS_EDITAVEIS:
                raise DadoInvalido(f"Campo não editável ou desconhecido: '{campo}'.")
        anterior = {
            "_nome": self._nome,
            "_preco": self._preco,
            "_estoque": self._estoque,
            "_fabricante": self._fabricante,
            "_validade": self._validade,
        }
        try:
            for campo, valor in dados.items():
                if campo == "validade" and isinstance(valor, str):
                    try:
                        valor = date.fromisoformat(valor)
                    except ValueError as exc:
                        raise DadoInvalido("Data de validade inválida (use YYYY-MM-DD).") from exc
                setattr(self, campo, valor)
        except Exception:
            for atributo, valor_antigo in anterior.items():
                setattr(self, atributo, valor_antigo)
            raise

    def to_dict(self) -> dict[str, Any]:
        """Converte o produto em dicionário serializável para persistência JSON."""
        return {
            "id": self._id,
            "nome": self._nome,
            "preco": str(self._preco),
            "estoque": self._estoque,
            "fabricante": self._fabricante,
            "validade": self._validade.isoformat(),
            "categoria": self.categoria(),
        }


class Medicamento(Produto):
    """Medicamento comum vendido na farmácia de bairro.

    DESCONTO_MEDICAMENTO (10%): carro-chefe da farmácia de bairro, com desconto
    competitivo para fidelização de moradores em compras recorrentes.
    """

    DESCONTO_MEDICAMENTO: Decimal = Decimal("0.10")

    def __init__(
        self,
        nome: str,
        preco: Decimal | str | int,
        estoque: int,
        fabricante: str,
        validade: date,
        id: int | None = None,
        *,
        permitir_vencido: bool = False,
    ) -> None:
        super().__init__(
            nome=nome,
            preco=preco,
            estoque=estoque,
            fabricante=fabricante,
            validade=validade,
            id=id,
            permitir_vencido=permitir_vencido,
        )

    def desconto(self) -> Decimal:
        """Retorna o desconto padrão de 10% para medicamentos comuns (RN03)."""
        return self.DESCONTO_MEDICAMENTO

    def categoria(self) -> str:
        """Retorna a categoria 'medicamento'."""
        return "medicamento"


class Controlado(Medicamento):
    """Medicamento controlado com exigência de receita médica na venda.

    DESCONTO_CONTROLADO (5%): margem regulada e maior custo operacional na
    dispensação controlada (conferência e retenção de receita).
    """

    DESCONTO_CONTROLADO: Decimal = Decimal("0.05")

    def __init__(
        self,
        nome: str,
        preco: Decimal | str | int,
        estoque: int,
        fabricante: str,
        validade: date,
        id: int | None = None,
        *,
        permitir_vencido: bool = False,
    ) -> None:
        super().__init__(
            nome=nome,
            preco=preco,
            estoque=estoque,
            fabricante=fabricante,
            validade=validade,
            id=id,
            permitir_vencido=permitir_vencido,
        )

    def desconto(self) -> Decimal:
        """Sobrescreve o desconto para 5% em medicamentos controlados (RN03)."""
        return self.DESCONTO_CONTROLADO

    def categoria(self) -> str:
        """Sobrescreve a categoria para 'controlado'."""
        return "controlado"

    def exige_receita(self) -> bool:
        """Medicamentos controlados sempre exigem número de receita (RN01)."""
        return True


class Higiene(Produto):
    """Produto de higiene pessoal comercializado na farmácia.

    DESCONTO_HIGIENE (7%): margem intermediária para estimular giro de estoque
    e compra complementar no balcão, aumentando o ticket médio.
    """

    DESCONTO_HIGIENE: Decimal = Decimal("0.07")

    def __init__(
        self,
        nome: str,
        preco: Decimal | str | int,
        estoque: int,
        fabricante: str,
        validade: date,
        id: int | None = None,
        *,
        permitir_vencido: bool = False,
    ) -> None:
        super().__init__(
            nome=nome,
            preco=preco,
            estoque=estoque,
            fabricante=fabricante,
            validade=validade,
            id=id,
            permitir_vencido=permitir_vencido,
        )

    def desconto(self) -> Decimal:
        """Retorna o desconto padrão de 7% para produtos de higiene (RN03)."""
        return self.DESCONTO_HIGIENE

    def categoria(self) -> str:
        """Retorna a categoria 'higiene'."""
        return "higiene"


PRODUTOS_POR_CATEGORIA: dict[str, type[Produto]] = {
    "medicamento": Medicamento,
    "controlado": Controlado,
    "higiene": Higiene,
}


def produto_from_dict(dados: dict[str, Any], *, restaurar: bool = False) -> Produto:
    """Reconstrói a subclasse correta de Produto a partir de um dicionário."""
    categoria = dados.get("categoria")
    classe = PRODUTOS_POR_CATEGORIA.get(categoria) if isinstance(categoria, str) else None
    if classe is None:
        opcoes = ", ".join(PRODUTOS_POR_CATEGORIA)
        raise DadoInvalido(f"Categoria inválida. Use uma de: {opcoes}.")

    validade = dados.get("validade")
    if isinstance(validade, str):
        try:
            validade = date.fromisoformat(validade)
        except ValueError as exc:
            raise DadoInvalido("Data de validade inválida (use YYYY-MM-DD).") from exc

    return classe(
        nome=dados.get("nome"),
        preco=dados.get("preco"),
        estoque=dados.get("estoque"),
        fabricante=dados.get("fabricante"),
        validade=validade,
        id=dados.get("id"),
        permitir_vencido=restaurar,
    )

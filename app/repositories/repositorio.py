"""Contrato abstrato de persistência."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Repositorio(ABC):
    """Interface de acesso a dados; trabalha com dicionários, sem regra de negócio."""

    @abstractmethod
    def listar(self) -> list[dict[str, Any]]:
        """Retorna todos os registros."""

    @abstractmethod
    def buscar_por_id(self, id: int) -> dict[str, Any]:
        """Retorna o registro ou levanta NaoEncontrado."""

    @abstractmethod
    def salvar(self, dados: dict[str, Any]) -> dict[str, Any]:
        """Grava novo registro atribuindo id sequencial e o devolve."""

    @abstractmethod
    def atualizar(self, id: int, dados: dict[str, Any]) -> dict[str, Any]:
        """Substitui o registro existente ou levanta NaoEncontrado."""

    @abstractmethod
    def remover(self, id: int) -> None:
        """Remove o registro ou levanta NaoEncontrado."""

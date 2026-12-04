"""Camada de persistência em arquivos JSON (sem banco de dados)."""

from app.repositories.repositorio import Repositorio
from app.repositories.repositorio_json import RepositorioJson

__all__ = ["Repositorio", "RepositorioJson"]

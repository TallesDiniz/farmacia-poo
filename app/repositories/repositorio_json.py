"""Persistência em arquivo JSON (biblioteca padrão apenas)."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from threading import Lock
from typing import Any

from app.models.excecoes import NaoEncontrado
from app.repositories.repositorio import Repositorio


class RepositorioJson(Repositorio):
    """Grava uma lista de registros em um arquivo JSON, com escrita atômica."""

    def __init__(self, caminho: str | Path, nome_recurso: str = "Registro") -> None:
        self._caminho = Path(caminho)
        self._nome_recurso = nome_recurso
        self._lock = Lock()
        self._caminho.parent.mkdir(parents=True, exist_ok=True)

    def _carregar(self) -> list[dict[str, Any]]:
        if not self._caminho.exists():
            return []
        texto = self._caminho.read_text(encoding="utf-8").strip()
        return json.loads(texto) if texto else []

    def _gravar(self, registros: list[dict[str, Any]]) -> None:
        """Escreve em arquivo temporário e troca com replace (evita arquivo pela metade)."""
        descritor, temporario = tempfile.mkstemp(dir=self._caminho.parent, suffix=".tmp")
        try:
            with os.fdopen(descritor, "w", encoding="utf-8") as arquivo:
                json.dump(registros, arquivo, ensure_ascii=False, indent=2)
            os.replace(temporario, self._caminho)
        except BaseException:
            Path(temporario).unlink(missing_ok=True)
            raise

    def _nao_encontrado(self, id: int) -> NaoEncontrado:
        return NaoEncontrado(f"{self._nome_recurso} com id {id} não encontrado.")

    def listar(self) -> list[dict[str, Any]]:
        with self._lock:
            return self._carregar()

    def buscar_por_id(self, id: int) -> dict[str, Any]:
        with self._lock:
            for registro in self._carregar():
                if registro["id"] == id:
                    return registro
        raise self._nao_encontrado(id)

    def salvar(self, dados: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            registros = self._carregar()
            novo = {**dados, "id": max((r["id"] for r in registros), default=0) + 1}
            registros.append(novo)
            self._gravar(registros)
            return novo

    def atualizar(self, id: int, dados: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            registros = self._carregar()
            for posicao, registro in enumerate(registros):
                if registro["id"] == id:
                    registros[posicao] = {**dados, "id": id}
                    self._gravar(registros)
                    return registros[posicao]
        raise self._nao_encontrado(id)

    def remover(self, id: int) -> None:
        with self._lock:
            registros = self._carregar()
            restantes = [r for r in registros if r["id"] != id]
            if len(restantes) == len(registros):
                raise self._nao_encontrado(id)
            self._gravar(restantes)

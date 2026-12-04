"""Testes da persistência JSON."""

from __future__ import annotations

import pytest

from app.models import NaoEncontrado
from app.repositories import Repositorio, RepositorioJson


def test_repositorio_abstrato_nao_instancia():
    with pytest.raises(TypeError):
        Repositorio()


def test_ids_sequenciais_e_persistencia_apos_reiniciar(tmp_path):
    caminho = tmp_path / "dados.json"
    repo = RepositorioJson(caminho, "Item")
    assert repo.salvar({"nome": "a"})["id"] == 1
    assert repo.salvar({"nome": "b"})["id"] == 2

    reiniciado = RepositorioJson(caminho, "Item")
    assert [r["nome"] for r in reiniciado.listar()] == ["a", "b"]


def test_atualizar_e_remover(tmp_path):
    repo = RepositorioJson(tmp_path / "d.json", "Item")
    repo.salvar({"nome": "a"})
    assert repo.atualizar(1, {"nome": "novo"})["nome"] == "novo"
    repo.remover(1)
    assert repo.listar() == []


def test_id_inexistente_levanta_nao_encontrado(tmp_path):
    repo = RepositorioJson(tmp_path / "d.json", "Item")
    for acao in (lambda: repo.buscar_por_id(9), lambda: repo.atualizar(9, {}), lambda: repo.remover(9)):
        with pytest.raises(NaoEncontrado):
            acao()

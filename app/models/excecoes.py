"""Exceções próprias do domínio da Farmácia de Bairro."""

from __future__ import annotations


class ErroDeNegocio(Exception):
    """Exceção base para todas as violações de regra de negócio do domínio."""

    STATUS_HTTP: int = 400

    def __init__(self, mensagem: str) -> None:
        super().__init__(mensagem)
        self.mensagem = mensagem


class NaoEncontrado(ErroDeNegocio):
    """Recurso solicitado não existe (traduzido para HTTP 404)."""

    STATUS_HTTP: int = 404


class Conflito(ErroDeNegocio):
    """Operação conflita com o estado atual do domínio (traduzido para HTTP 409)."""

    STATUS_HTTP: int = 409


class DadoInvalido(ErroDeNegocio):
    """Dados informados violam validação ou regra de entrada (traduzido para HTTP 422)."""

    STATUS_HTTP: int = 422

"""Camada de controllers: orquestração entre models e repositórios."""

from app.controllers.produto_controller import ProdutoController
from app.controllers.venda_controller import VendaController

__all__ = ["ProdutoController", "VendaController"]

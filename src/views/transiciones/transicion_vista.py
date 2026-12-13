"""Contrato base (ABC) para las estrategias de transición entre vistas."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Callable

import customtkinter as ctk


class TransicionVista(ABC):
    """Interfaz base para cualquier estrategia de transición entre vistas."""

    @abstractmethod
    def ejecutar(
        self,
        vista_origen: ctk.CTkFrame | None,
        vista_destino: ctk.CTkFrame,
        al_finalizar: Callable[[], None],
    ) -> None:
        """Ejecuta la transición hacia `vista_destino` y llama a `al_finalizar`."""

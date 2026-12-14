"""Estrategia concreta de transición simple sin animación."""

from __future__ import annotations

import tkinter
from typing import Callable

import customtkinter as ctk

from src.views.transiciones.transicion_vista import TransicionVista


class TransicionSimple(TransicionVista):
    """Muestra inmediatamente `vista_destino` y destruye `vista_origen`."""

    def ejecutar(
        self,
        vista_origen: ctk.CTkFrame | None,
        vista_destino: ctk.CTkFrame,
        al_finalizar: Callable[[], None],
    ) -> None:
        vista_destino.grid(row=0, column=0, sticky="nsew")
        vista_destino.lift()
        vista_destino.update_idletasks()

        if vista_origen is not None:
            try:
                if vista_origen.winfo_exists():
                    vista_origen.destroy()
            except tkinter.TclError:
                pass

        al_finalizar()

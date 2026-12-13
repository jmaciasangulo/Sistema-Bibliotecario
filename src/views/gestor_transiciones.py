"""Contexto del patrón Strategy para coordinar transiciones entre vistas."""

from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk

from src.views.transiciones import TransicionSimple, TransicionVista


class GestorTransiciones:
    """Coordina el cambio de vistas delegando la transición a una estrategia."""

    def __init__(self, estrategia: TransicionVista | None = None) -> None:
        self._en_transicion: bool = False
        self.establecer_estrategia(
            TransicionSimple() if estrategia is None else estrategia
        )

    @property
    def estrategia(self) -> TransicionVista:
        """Retorna la estrategia de transición configurada por defecto."""
        return self._estrategia

    @property
    def en_transicion(self) -> bool:
        """Indica si hay una transición en curso."""
        return self._en_transicion

    @staticmethod
    def _validar_estrategia(estrategia: Any) -> TransicionVista:
        if not isinstance(estrategia, TransicionVista):
            raise TypeError(
                "La estrategia debe ser una instancia de TransicionVista"
            )
        return estrategia

    def establecer_estrategia(self, estrategia: TransicionVista) -> None:
        """Define o reemplaza la estrategia de transición por defecto."""
        self._estrategia = self._validar_estrategia(estrategia)

    def cambiar_vista(
        self,
        vista_origen: ctk.CTkFrame | None,
        vista_destino: ctk.CTkFrame,
        estrategia: TransicionVista | None = None,
        al_finalizar: Callable[[], None] | None = None,
    ) -> bool:
        """Ejecuta una transición de `vista_origen` a `vista_destino`."""
        if vista_destino is None:
            raise ValueError("vista_destino no puede ser None")

        if self._en_transicion or vista_destino is vista_origen:
            return False

        if al_finalizar is not None and not callable(al_finalizar):
            raise TypeError("al_finalizar debe ser invocable o None")

        estrategia_activa = (
            self._estrategia
            if estrategia is None
            else self._validar_estrategia(estrategia)
        )
        origen_valido = vista_origen if self._vista_viva(vista_origen) else None

        self._en_transicion = True
        finalizada = False

        def al_terminar() -> None:
            nonlocal finalizada
            if finalizada:
                return
            finalizada = True
            self._en_transicion = False
            if al_finalizar is not None:
                al_finalizar()

        try:
            estrategia_activa.ejecutar(origen_valido, vista_destino, al_terminar)
        except Exception:
            if not finalizada:
                self._en_transicion = False
            raise

        return True

    @staticmethod
    def _vista_viva(vista: Any) -> bool:
        """Comprueba si la instancia de vista sigue existiendo."""
        if vista is None:
            return False
        winfo_exists = getattr(vista, "winfo_exists", None)
        if not callable(winfo_exists):
            return True
        try:
            return bool(winfo_exists())
        except Exception:
            return False

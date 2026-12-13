"""Contexto del patrón Strategy para coordinar transiciones entre vistas."""

from __future__ import annotations

from typing import Any, Callable

import customtkinter as ctk

from src.views.transiciones import TransicionSimple, TransicionVista


class GestorTransiciones:
    """Coordina el cambio de vistas delegando la transición a una estrategia."""

    def __init__(self, estrategia: TransicionVista | None = None) -> None:
        self._estrategia: TransicionVista = TransicionSimple()
        self._vista_actual: ctk.CTkFrame | None = None
        self._en_transicion: bool = False

        if estrategia is not None:
            self.establecer_estrategia(estrategia)

    @property
    def estrategia(self) -> TransicionVista:
        """Retorna la estrategia de transición configurada por defecto."""
        return self._estrategia

    @property
    def vista_actual(self) -> ctk.CTkFrame | None:
        """Retorna la vista activa actual."""
        return self._vista_actual

    @property
    def en_transicion(self) -> bool:
        """Indica si hay una transición en curso."""
        return self._en_transicion

    def establecer_estrategia(self, estrategia: TransicionVista) -> None:
        """Define o reemplaza la estrategia de transición por defecto."""
        if not isinstance(estrategia, TransicionVista):
            raise TypeError(
                "La estrategia debe ser una instancia de TransicionVista"
            )
        self._estrategia = estrategia

    def cambiar_vista(
        self,
        nueva_vista: ctk.CTkFrame,
        estrategia: TransicionVista | None = None,
        al_finalizar: Callable[[], None] | None = None,
    ) -> bool:
        """Ejecuta una transición hacia `nueva_vista` usando la estrategia activa."""
        if self._en_transicion or nueva_vista is self._vista_actual:
            return False

        if al_finalizar is not None and not callable(al_finalizar):
            raise TypeError("al_finalizar debe ser invocable o None")

        estrategia_activa = self._estrategia if estrategia is None else estrategia
        if not isinstance(estrategia_activa, TransicionVista):
            raise TypeError(
                "La estrategia debe ser una instancia de TransicionVista"
            )

        vista_origen = (
            self._vista_actual
            if self._vista_actual is not None and self._vista_viva(self._vista_actual)
            else None
        )

        self._en_transicion = True
        finalizada = False

        def al_terminar() -> None:
            nonlocal finalizada
            if finalizada:
                return
            finalizada = True
            self._vista_actual = nueva_vista
            self._en_transicion = False
            if al_finalizar is not None:
                al_finalizar()

        try:
            estrategia_activa.ejecutar(vista_origen, nueva_vista, al_terminar)
        except Exception:
            if not finalizada:
                self._en_transicion = False
            raise

        return True

    @staticmethod
    def _vista_viva(vista: Any) -> bool:
        """Comprueba si la instancia de vista sigue existiendo."""
        winfo_exists = getattr(vista, "winfo_exists", None)
        if callable(winfo_exists):
            try:
                return bool(winfo_exists())
            except Exception:
                return False
        return True

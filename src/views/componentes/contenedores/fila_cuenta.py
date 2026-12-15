"""Componente de fila individual para el selector de cuentas guardadas."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from src.views.estilos import (
    COLOR_ACENTO,
    COLOR_FONDO,
    COLOR_SELECCION_CUENTA,
    COLOR_TEXTO_CLARO,
)

ANCHO_SELECTOR = 300
ALTO_FILA = 60
RADIO_FILA = 10
MAX_CARACTERES_NOMBRE = 26


class FilaCuenta(ctk.CTkFrame):
    """Fila individual que representa una cuenta guardada en el selector."""

    def __init__(
        self,
        master,
        nombre_completo: str,
        avatar: ctk.CTkImage,
        al_seleccionar: Callable[[], None],
        fuente_normal: ctk.CTkFont,
        fuente_activa: ctk.CTkFont,
    ) -> None:
        super().__init__(
            master,
            width=ANCHO_SELECTOR,
            height=ALTO_FILA,
            corner_radius=RADIO_FILA,
            border_width=1,
            fg_color=COLOR_FONDO,
            border_color=COLOR_FONDO,
            bg_color=COLOR_FONDO,
            cursor="hand2",
        )
        self.pack_propagate(False)

        self._fuente_normal = fuente_normal
        self._fuente_activa = fuente_activa

        etiqueta_avatar = ctk.CTkLabel(
            self,
            text="",
            image=avatar,
            fg_color="transparent",
            cursor="hand2",
        )
        etiqueta_avatar.pack(side="left", padx=(12, 12), pady=10)

        texto_nombre = (
            nombre_completo
            if len(nombre_completo) <= MAX_CARACTERES_NOMBRE
            else f"{nombre_completo[:MAX_CARACTERES_NOMBRE - 1]}…"
        )
        self._etiqueta_nombre = ctk.CTkLabel(
            self,
            text=texto_nombre,
            font=self._fuente_normal,
            text_color=COLOR_TEXTO_CLARO,
            fg_color="transparent",
            anchor="w",
            cursor="hand2",
        )
        self._etiqueta_nombre.pack(side="left", fill="x", expand=True, padx=(0, 12))

        for widget in (self, etiqueta_avatar, self._etiqueta_nombre):
            widget.bind("<Button-1>", lambda _e: al_seleccionar())

    def establecer_seleccionada(self, seleccionada: bool) -> None:
        """Actualiza el estilo visual de la fila según su estado de selección."""
        if seleccionada:
            self._etiqueta_nombre.configure(font=self._fuente_activa)
            self.configure(fg_color=COLOR_SELECCION_CUENTA, border_color=COLOR_ACENTO)
        else:
            self._etiqueta_nombre.configure(font=self._fuente_normal)
            self.configure(fg_color=COLOR_FONDO, border_color=COLOR_FONDO)

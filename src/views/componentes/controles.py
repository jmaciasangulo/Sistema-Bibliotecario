"""Controles reutilizables estilizados para los formularios de PyLibrary."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from src.views.estilos import (
    ALTO_CAMPO,
    ANCHO_CONTENIDO_TARJETA,
    COLOR_BLANCO,
    COLOR_BOTON_PRIMARIO,
    COLOR_BOTON_PRIMARIO_HOVER,
    COLOR_TARJETA,
    FUENTE_NEGRITA,
    RADIO_CAMPO,
)


class BotonPrimario(ctk.CTkButton):
    """Botón primario estándar de las tarjetas de acceso."""

    def __init__(
        self,
        master,
        texto: str,
        comando: Callable[[], None],
        *,
        ancho: int = ANCHO_CONTENIDO_TARJETA,
    ) -> None:
        super().__init__(
            master,
            text=texto,
            width=ancho,
            height=ALTO_CAMPO,
            corner_radius=RADIO_CAMPO,
            fg_color=COLOR_BOTON_PRIMARIO,
            hover_color=COLOR_BOTON_PRIMARIO_HOVER,
            bg_color=COLOR_TARJETA,
            text_color=COLOR_BLANCO,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=14),
            cursor="hand2",
            command=comando,
        )

"""Controles reutilizables estilizados para los formularios de PyLibrary."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from src.views.estilos import (
    ALTO_CAMPO,
    ANCHO_CONTENIDO_TARJETA,
    COLOR_BLANCO,
    COLOR_BORDE_CAMPO,
    COLOR_BOTON_PRIMARIO,
    COLOR_BOTON_PRIMARIO_HOVER,
    COLOR_TARJETA,
    COLOR_TEXTO_OSCURO,
    COLOR_TEXTO_SECUNDARIO,
    FUENTE_NEGRITA,
    FUENTE_NORMAL,
    PADDING_X_CAMPO,
    RADIO_CAMPO,
)


class CampoTexto(ctk.CTkEntry):
    """Campo de texto estándar con relleno horizontal nativo y borde reactivo al foco."""

    _minimum_x_padding = PADDING_X_CAMPO

    def __init__(
        self,
        master,
        placeholder: str,
        *,
        oculto: bool = False,
        ancho: int = ANCHO_CONTENIDO_TARJETA,
    ) -> None:
        super().__init__(
            master,
            width=ancho,
            height=ALTO_CAMPO,
            corner_radius=RADIO_CAMPO,
            border_width=1,
            border_color=COLOR_BORDE_CAMPO,
            fg_color=COLOR_BLANCO,
            bg_color=COLOR_TARJETA,
            text_color=COLOR_TEXTO_OSCURO,
            placeholder_text=placeholder,
            placeholder_text_color=COLOR_TEXTO_SECUNDARIO,
            font=ctk.CTkFont(family=FUENTE_NORMAL, size=13),
            show="•" if oculto else "",
        )
        self.bind(
            "<FocusIn>",
            lambda _e: self.configure(border_color=COLOR_BOTON_PRIMARIO),
            add="+",
        )
        self.bind(
            "<FocusOut>",
            lambda _e: self.configure(border_color=COLOR_BORDE_CAMPO),
            add="+",
        )

    def limpiar(self) -> None:
        """Borra el contenido actual y restablece el placeholder si no tiene foco."""
        self.delete(0, "end")
        if self.focus_get() is not self._entry:
            self._is_focused = False
            self._activate_placeholder()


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

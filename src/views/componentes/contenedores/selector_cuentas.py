"""Componente selector de cuentas guardadas para la pantalla de desbloqueo."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Callable

import customtkinter as ctk

from src.views.componentes.contenedores.fila_cuenta import (
    ALTO_FILA,
    ANCHO_SELECTOR,
    FilaCuenta,
    RADIO_FILA,
)
from src.views.estilos import (
    ALTO_CAMPO,
    COLOR_ACENTO,
    COLOR_FONDO,
    COLOR_SELECCION_CUENTA,
    COLOR_TEXTO_CLARO,
    FUENTE_MEDIA,
    FUENTE_NEGRITA,
    FUENTE_NORMAL,
)

TAMANO_AVATAR_CUENTA = 40
SEPARACION_SELECTOR = 6
MAX_FILAS_VISIBLES = 4


class SelectorCuentas(ctk.CTkFrame):
    """Lista de cuentas guardadas con desplazamiento y botón para agregar cuenta."""

    def __init__(
        self,
        master,
        nombres_y_avatares: Sequence[tuple[str, ctk.CTkImage]],
        al_seleccionar: Callable[[int], None],
        al_agregar_cuenta: Callable[[], None],
    ) -> None:
        super().__init__(
            master,
            width=ANCHO_SELECTOR,
            fg_color=COLOR_FONDO,
            bg_color=COLOR_FONDO,
            corner_radius=0,
        )
        self._indice_seleccionado: int | None = None
        self._fuente_fila = ctk.CTkFont(family=FUENTE_NORMAL, size=15)
        self._fuente_fila_activa = ctk.CTkFont(family=FUENTE_NEGRITA, size=15)

        ctk.CTkLabel(
            self,
            text="Cuentas guardadas",
            height=18,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=11),
            text_color=COLOR_TEXTO_CLARO,
            fg_color="transparent",
            anchor="w",
        ).pack(fill="x", padx=(12, 0), pady=(0, SEPARACION_SELECTOR))

        self._contenedor_filas = self._crear_contenedor_filas(len(nombres_y_avatares))
        self._contenedor_filas.pack(fill="x", pady=(0, SEPARACION_SELECTOR))

        self._filas: list[FilaCuenta] = []
        total = len(nombres_y_avatares)
        for indice, (nombre, avatar) in enumerate(nombres_y_avatares):
            fila = FilaCuenta(
                self._contenedor_filas,
                nombre_completo=nombre,
                avatar=avatar,
                al_seleccionar=lambda i=indice: al_seleccionar(i),
                fuente_normal=self._fuente_fila,
                fuente_activa=self._fuente_fila_activa,
            )
            fila.pack(pady=(0, SEPARACION_SELECTOR) if indice < total - 1 else 0)
            self._filas.append(fila)

        self._boton_agregar = ctk.CTkButton(
            self,
            text="+  Agregar cuenta",
            width=ANCHO_SELECTOR,
            height=ALTO_CAMPO,
            corner_radius=RADIO_FILA,
            border_width=1,
            border_color=COLOR_ACENTO,
            fg_color=COLOR_FONDO,
            hover_color=COLOR_SELECCION_CUENTA,
            bg_color=COLOR_FONDO,
            text_color=COLOR_ACENTO,
            font=ctk.CTkFont(family=FUENTE_MEDIA, size=15),
            cursor="hand2",
            command=al_agregar_cuenta,
        )
        self._boton_agregar.pack(fill="x")

    @property
    def filas(self) -> tuple[FilaCuenta, ...]:
        """Retorna las filas construidas en el selector."""
        return tuple(self._filas)

    @property
    def contenedor_filas(self) -> ctk.CTkFrame | ctk.CTkScrollableFrame:
        """Retorna el contenedor que agrupa las filas de cuentas."""
        return self._contenedor_filas

    @property
    def boton_agregar(self) -> ctk.CTkButton:
        """Retorna el botón '+ Agregar cuenta'."""
        return self._boton_agregar

    def _crear_contenedor_filas(
        self, total_cuentas: int
    ) -> ctk.CTkFrame | ctk.CTkScrollableFrame:
        if total_cuentas > MAX_FILAS_VISIBLES:
            alto = (
                MAX_FILAS_VISIBLES * ALTO_FILA
                + (MAX_FILAS_VISIBLES - 1) * SEPARACION_SELECTOR
            )
            return ctk.CTkScrollableFrame(
                self,
                width=ANCHO_SELECTOR,
                height=alto,
                fg_color=COLOR_FONDO,
                bg_color=COLOR_FONDO,
                corner_radius=0,
            )
        return ctk.CTkFrame(
            self,
            width=ANCHO_SELECTOR,
            fg_color=COLOR_FONDO,
            bg_color=COLOR_FONDO,
            corner_radius=0,
        )

    def seleccionar(self, indice: int) -> None:
        """Marca visualmente la fila indicada y desmarca la anterior."""
        if (
            self._indice_seleccionado is not None
            and self._indice_seleccionado != indice
        ):
            self._filas[self._indice_seleccionado].establecer_seleccionada(False)
        self._indice_seleccionado = indice
        self._filas[indice].establecer_seleccionada(True)

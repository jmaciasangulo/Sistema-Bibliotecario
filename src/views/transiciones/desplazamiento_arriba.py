"""Estrategia concreta de transición con desplazamiento hacia arriba."""

from __future__ import annotations

from collections.abc import Sequence
import time
import tkinter
from typing import Callable

import customtkinter as ctk

from src.views.estilos import COLOR_FONDO
from src.views.transiciones.transicion_vista import TransicionVista
from src.views.vistas.vista_base import VistaBase

FPS_POR_DEFECTO = 60
DURACION_SALIDA_MS = 340
DURACION_ENTRADA_MS = 280
DESPLAZAMIENTO_SALIDA_PX = 120
DESPLAZAMIENTO_ENTRADA_PX = 44
UMBRAL_OCULTAR_TEXTO = 0.08


def ease_out(t: float, potencia: int = 3) -> float:
    """Curva de desaceleración `(0.0 -> 1.0)` configurable por potencia."""
    progreso = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - progreso) ** potencia


def _hex_a_rgb(color_hex: str) -> tuple[int, int, int]:
    """Convierte un color hexadecimal `#RRGGBB` en una tupla RGB."""
    limpio = color_hex.lstrip("#")
    if len(limpio) != 6:
        raise ValueError(f"Color hexadecimal inválido: {color_hex!r}")
    return int(limpio[0:2], 16), int(limpio[2:4], 16), int(limpio[4:6], 16)


def interpolar_color(color_inicio: str, color_fin: str, factor: float) -> str:
    """Interpola linealmente entre dos colores hexadecimales `#RRGGBB`."""
    t = max(0.0, min(1.0, factor))
    r, g, b = (
        round(c1 + (c2 - c1) * t)
        for c1, c2 in zip(_hex_a_rgb(color_inicio), _hex_a_rgb(color_fin))
    )
    return f"#{r:02X}{g:02X}{b:02X}"


def _widget_vivo(widget: ctk.CTkBaseClass | ctk.CTkCanvas | None) -> bool:
    if widget is None:
        return False
    try:
        return bool(widget.winfo_exists())
    except tkinter.TclError:
        return False


def _destruir_seguro(vista: ctk.CTkFrame | None) -> None:
    if _widget_vivo(vista):
        assert vista is not None
        vista.destroy()


class TransicionDesplazamientoArriba(TransicionVista):
    """Desplaza hacia arriba y desvanece la vista origen para dar paso al destino."""

    def __init__(
        self,
        duracion_salida_ms: int = DURACION_SALIDA_MS,
        duracion_entrada_ms: int = DURACION_ENTRADA_MS,
        desplazamiento_salida: int = DESPLAZAMIENTO_SALIDA_PX,
        desplazamiento_entrada: int = DESPLAZAMIENTO_ENTRADA_PX,
        fps: int = FPS_POR_DEFECTO,
    ) -> None:
        self.duracion_salida_ms = max(1, duracion_salida_ms)
        self.duracion_entrada_ms = max(0, duracion_entrada_ms)
        self.desplazamiento_salida = desplazamiento_salida
        self.desplazamiento_entrada = desplazamiento_entrada
        self._intervalo_ms = max(8, round(1000 / max(1, fps)))

    @staticmethod
    def _obtener_items_animables(lienzo: ctk.CTkCanvas) -> list[int]:
        """Retorna los IDs de los elementos del lienzo excluyendo el fondo."""
        return [
            item_id
            for item_id in lienzo.find_all()
            if "fondo" not in lienzo.gettags(item_id)
        ]

    @staticmethod
    def _obtener_textos_animables(lienzo: ctk.CTkCanvas) -> list[tuple[int, str]]:
        """Retorna `(item_id, color_hex)` de los textos animables con color hexadecimal."""
        textos: list[tuple[int, str]] = []
        for item_id in TransicionDesplazamientoArriba._obtener_items_animables(lienzo):
            if lienzo.type(item_id) != "text":
                continue
            color_actual = str(lienzo.itemcget(item_id, "fill"))
            if color_actual.startswith("#") and len(color_actual) == 7:
                textos.append((item_id, color_actual))
        return textos

    @staticmethod
    def _desplazar_items(
        lienzo: ctk.CTkCanvas,
        items: Sequence[int],
        delta_y: float,
    ) -> None:
        """Desplaza verticalmente los elementos indicados dentro del lienzo."""
        for item_id in items:
            lienzo.move(item_id, 0, delta_y)

    @staticmethod
    def _ocultar_items(lienzo: ctk.CTkCanvas, items: Sequence[int]) -> None:
        """Oculta los elementos indicados dentro del lienzo."""
        for item_id in items:
            lienzo.itemconfigure(item_id, state="hidden")

    @staticmethod
    def _colorear_item(lienzo: ctk.CTkCanvas, item_id: int, color: str) -> None:
        """Asigna color y asegura visibilidad a un elemento del lienzo."""
        lienzo.itemconfigure(item_id, fill=color, state="normal")

    def ejecutar(
        self,
        vista_origen: ctk.CTkFrame | None,
        vista_destino: ctk.CTkFrame,
        al_finalizar: Callable[[], None],
    ) -> None:
        if not _widget_vivo(vista_origen):
            self._montar_y_animar_entrada(None, vista_destino, al_finalizar)
            return

        if isinstance(vista_origen, VistaBase):
            items_movibles = self._obtener_items_animables(vista_origen.lienzo)
            if items_movibles:
                self._animar_salida_lienzo(
                    vista_origen, vista_destino, items_movibles, al_finalizar
                )
                return

        assert vista_origen is not None
        self._animar_salida_marco(vista_origen, vista_destino, al_finalizar)

    def _animar_salida_lienzo(
        self,
        vista_origen: VistaBase,
        vista_destino: ctk.CTkFrame,
        items_movibles: list[int],
        al_finalizar: Callable[[], None],
    ) -> None:
        textos = self._obtener_textos_animables(vista_origen.lienzo)
        self._animar_movimiento_lienzo(
            vista_origen,
            items_movibles,
            self.desplazamiento_salida,
            self.duracion_salida_ms,
            lambda: self._finalizar_salida_lienzo(
                vista_origen, vista_destino, items_movibles, al_finalizar
            ),
            textos=textos,
        )

    def _finalizar_salida_lienzo(
        self,
        vista_origen: VistaBase,
        vista_destino: ctk.CTkFrame,
        items_movibles: Sequence[int],
        al_finalizar: Callable[[], None],
    ) -> None:
        if _widget_vivo(vista_origen):
            self._ocultar_items(vista_origen.lienzo, items_movibles)
        self._montar_y_animar_entrada(vista_origen, vista_destino, al_finalizar)

    def _animar_salida_marco(
        self,
        vista_origen: ctk.CTkFrame,
        vista_destino: ctk.CTkFrame,
        al_finalizar: Callable[[], None],
    ) -> None:
        """Respaldo genérico para vistas `CTkFrame` sin `VistaBase`."""
        vista_destino.grid(row=0, column=0, sticky="nsew")
        vista_destino.update_idletasks()
        vista_origen.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
        vista_origen.lift()

        def al_terminar_salida() -> None:
            _destruir_seguro(vista_origen)
            al_finalizar()

        self._ejecutar_bucle_animacion(
            vista_origen,
            self.duracion_salida_ms,
            lambda t: vista_origen.place_configure(rely=-ease_out(t, 3)),
            al_terminar_salida,
        )

    def _montar_y_animar_entrada(
        self,
        vista_origen: ctk.CTkFrame | None,
        vista_destino: ctk.CTkFrame,
        al_finalizar: Callable[[], None],
    ) -> None:
        if not _widget_vivo(vista_destino):
            _destruir_seguro(vista_origen)
            al_finalizar()
            return

        # Montar el destino detrás del origen para evitar parpadeos del fondo compartido.
        vista_destino.grid(row=0, column=0, sticky="nsew")
        if _widget_vivo(vista_origen):
            assert vista_origen is not None
            vista_origen.lift()

        if isinstance(vista_destino, VistaBase):
            vista_destino.renderizar()
        else:
            vista_destino.update_idletasks()

        if not _widget_vivo(vista_destino):
            _destruir_seguro(vista_origen)
            al_finalizar()
            return

        items_entrada: list[int] = []
        if (
            isinstance(vista_destino, VistaBase)
            and self.duracion_entrada_ms > 0
            and self.desplazamiento_entrada > 0
        ):
            items_entrada = self._obtener_items_animables(vista_destino.lienzo)
            if items_entrada:
                self._desplazar_items(
                    vista_destino.lienzo, items_entrada, self.desplazamiento_entrada
                )

        vista_destino.lift()
        _destruir_seguro(vista_origen)

        if isinstance(vista_destino, VistaBase) and items_entrada:
            self._animar_movimiento_lienzo(
                vista_destino,
                items_entrada,
                self.desplazamiento_entrada,
                self.duracion_entrada_ms,
                al_finalizar,
            )
        else:
            al_finalizar()

    def _animar_movimiento_lienzo(
        self,
        vista: VistaBase,
        items: Sequence[int],
        distancia: int,
        duracion_ms: int,
        al_terminar: Callable[[], None],
        textos: Sequence[tuple[int, str]] = (),
    ) -> None:
        """Desplaza ítems del lienzo hacia arriba y, opcionalmente, desvanece textos."""
        ultimo_dy = 0.0

        def en_paso(t: float) -> None:
            nonlocal ultimo_dy
            nuevo_dy = -distancia * ease_out(t, 3)
            delta_y = nuevo_dy - ultimo_dy
            ultimo_dy = nuevo_dy

            self._desplazar_items(vista.lienzo, items, delta_y)

            if textos:
                opacidad = max(0.0, 1.0 - ease_out(t, 2))
                if opacidad <= UMBRAL_OCULTAR_TEXTO:
                    self._ocultar_items(vista.lienzo, [item_id for item_id, _ in textos])
                else:
                    for item_id, color_base in textos:
                        color = interpolar_color(color_base, COLOR_FONDO, 1.0 - opacidad)
                        self._colorear_item(vista.lienzo, item_id, color)

        self._ejecutar_bucle_animacion(vista, duracion_ms, en_paso, al_terminar)

    def _ejecutar_bucle_animacion(
        self,
        widget: ctk.CTkFrame,
        duracion_ms: int,
        en_paso: Callable[[float], None],
        al_terminar: Callable[[], None],
    ) -> None:
        """Ejecuta un bucle de animación basado en reloj usando `widget.after`."""
        if not _widget_vivo(widget):
            al_terminar()
            return

        if duracion_ms <= 0:
            en_paso(1.0)
            al_terminar()
            return

        inicio = time.perf_counter()
        duracion_s = duracion_ms / 1000.0
        planificador = widget.winfo_toplevel()

        def paso() -> None:
            if not _widget_vivo(widget):
                al_terminar()
                return
            t = min(1.0, (time.perf_counter() - inicio) / duracion_s)
            en_paso(t)
            if t < 1.0:
                if _widget_vivo(planificador):
                    planificador.after(self._intervalo_ms, paso)
                else:
                    al_terminar()
            else:
                al_terminar()

        paso()

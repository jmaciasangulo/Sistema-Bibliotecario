"""Superficie redondeada sobre `VistaBase` con contenedor interior."""

from __future__ import annotations

import customtkinter as ctk
from PIL import ImageTk

from src.views.utilidades_imagen import renderizar_superficie
from src.views.vistas.vista_base import VistaBase

_FACTORES_ANCLAJE: dict[str, tuple[int, int]] = {
    "center": (0, 0),
    "n": (0, 1),
    "s": (0, -1),
    "w": (1, 0),
    "e": (-1, 0),
    "nw": (1, 1),
    "ne": (-1, 1),
    "sw": (1, -1),
    "se": (-1, -1),
}


class PanelLienzo:
    """Superficie redondeada en `CTkCanvas` con un `CTkFrame` interior."""

    def __init__(
        self,
        vista: VistaBase,
        relleno: int,
        ancho_minimo: int,
        radio: int,
        color_relleno: str,
        color_borde: str,
        anclaje: str = "center",
    ) -> None:
        if anclaje not in _FACTORES_ANCLAJE:
            raise ValueError(f"Anclaje no soportado para PanelLienzo: {anclaje!r}")

        self._vista = vista
        self._relleno = relleno
        self._ancho_minimo = ancho_minimo
        self._radio = radio
        self._color_relleno = color_relleno
        self._color_borde = color_borde
        self._anclaje = anclaje
        self._img: ImageTk.PhotoImage | None = None
        self._tamano: tuple[int, int] = (0, 0)

        lienzo = vista.lienzo
        self._id_fondo = lienzo.create_image(0, 0, anchor=anclaje)
        self.marco = ctk.CTkFrame(
            lienzo,
            width=ancho_minimo,
            fg_color=color_relleno,
            corner_radius=0,
            border_width=0,
        )
        self.id_ventana = lienzo.create_window(0, 0, window=self.marco, anchor=anclaje)

    @property
    def dibujado(self) -> bool:
        """Indica si el panel ya fue renderizado al menos una vez."""
        return self._tamano != (0, 0)

    def actualizar(self, x: float, y: float) -> None:
        """Recalcula la superficie si cambió el tamaño y actualiza sus coordenadas."""
        self.marco.update_idletasks()
        escala = self._vista.obtener_escala_widget()
        relleno_px = round(self._relleno * escala)
        borde_px = max(1, round(escala))
        extra = relleno_px + borde_px

        ancho_int = max(self.marco.winfo_reqwidth(), round(self._ancho_minimo * escala))
        alto_int = self.marco.winfo_reqheight()
        tamano = (ancho_int + 2 * extra, alto_int + 2 * extra)

        lienzo = self._vista.lienzo
        if tamano != self._tamano:
            self._tamano = tamano
            self._img = ImageTk.PhotoImage(
                renderizar_superficie(
                    tamano[0],
                    tamano[1],
                    round(self._radio * escala),
                    borde_px,
                    self._color_relleno,
                    self._color_borde,
                )
            )
            lienzo.itemconfigure(self._id_fondo, image=self._img)

        lienzo.coords(self._id_fondo, x, y)
        factor_x, factor_y = _FACTORES_ANCLAJE[self._anclaje]
        lienzo.coords(self.id_ventana, x + factor_x * extra, y + factor_y * extra)

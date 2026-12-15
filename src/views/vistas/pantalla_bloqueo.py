"""Pantalla de bloqueo: fondo, marca, fecha/hora en tiempo real e instrucción."""

from __future__ import annotations

from datetime import datetime
from typing import Callable

from PIL import Image, ImageTk

from src.views.estilos import (
    ALTO_DISENO,
    ANCHO_DISENO,
    COLOR_TEXTO_CLARO,
    FUENTE_MEDIA,
    FUENTE_NEGRITA,
    RUTA_ICONO_LIBRO,
    RUTA_INSTRUCCION,
    TITULO_APLICACION,
)
from src.views.utilidades_imagen import cargar_imagen
from src.views.vistas.vista_base import VistaBase

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


class PantallaBloqueo(VistaBase):
    """Vista inicial. Se desbloquea con un clic en cualquier parte o con Enter."""

    def __init__(self, master, al_desbloquear: Callable[[], object]) -> None:
        super().__init__(master)
        self._al_desbloquear = al_desbloquear
        self._icono_libro = cargar_imagen(RUTA_ICONO_LIBRO, "RGBA")
        self._instruccion = cargar_imagen(RUTA_INSTRUCCION, "RGBA")
        self._imagenes: list[ImageTk.PhotoImage] = []
        self._id_reloj: str | None = None
        self._desbloqueado: bool = False

        for evento in ("<Button-1>", "<Return>", "<KP_Enter>"):
            self.lienzo.bind(evento, lambda _e: self.desbloquear())
        self.lienzo.bind("<Map>", lambda _e: self.lienzo.focus_set())

        self._actualizar_reloj()

    def desbloquear(self) -> None:
        """Ejecuta el callback de desbloqueo una sola vez."""
        if self._desbloqueado:
            return
        self._desbloqueado = True
        self._al_desbloquear()

    def destroy(self) -> None:
        if self._id_reloj is not None:
            self.after_cancel(self._id_reloj)
            self._id_reloj = None
        super().destroy()

    @staticmethod
    def _formatear_fecha(ahora: datetime) -> str:
        return f"{DIAS[ahora.weekday()]}, {ahora.day} de {MESES[ahora.month - 1]} de {ahora.year}"

    def _actualizar_reloj(self) -> None:
        ahora = datetime.now()
        self.lienzo.itemconfigure("hora", text=ahora.strftime("%H:%M"))
        self.lienzo.itemconfigure("fecha", text=self._formatear_fecha(ahora))
        espera = 1000 - ahora.microsecond // 1000
        self._id_reloj = self.after(espera, self._actualizar_reloj)

    def _agregar_imagen(
        self, imagen: Image.Image, ancho_objetivo: int, x: float, y: float, anclaje: str
    ) -> None:
        alto_objetivo = round(ancho_objetivo * imagen.height / imagen.width)
        foto = ImageTk.PhotoImage(
            imagen.resize((ancho_objetivo, alto_objetivo), Image.Resampling.LANCZOS)
        )
        self._imagenes.append(foto)
        self.lienzo.create_image(x, y, image=foto, anchor=anclaje, tags="contenido")

    def _redibujar_contenido(self, ancho: int, alto: int) -> None:
        escala = max(0.5, min(1.0, alto / ALTO_DISENO, ancho / ANCHO_DISENO * 1.2))
        self.lienzo.delete("contenido")
        self._imagenes.clear()

        # Marca (icono de imagen + nombre).
        margen_x, margen_y = round(52 * escala), round(40 * escala)
        ancho_icono = round(24 * escala)
        self._agregar_imagen(
            self._icono_libro, ancho_icono, margen_x, margen_y + round(10 * escala), "nw"
        )
        self.lienzo.create_text(
            margen_x + ancho_icono + round(12 * escala),
            margen_y + round(22 * escala),
            text=TITULO_APLICACION,
            font=(FUENTE_NEGRITA, -round(30 * escala)),
            fill=COLOR_TEXTO_CLARO,
            anchor="w",
            tags="contenido",
        )

        # Fecha y hora centradas.
        centro_x = ancho / 2
        y_fecha = round(172 * escala) + round(max(0, alto - ALTO_DISENO * escala) * 0.12)
        ahora = datetime.now()
        self.lienzo.create_text(
            centro_x, y_fecha, tags=("contenido", "fecha"), anchor="n", fill=COLOR_TEXTO_CLARO,
            font=(FUENTE_MEDIA, -round(24 * escala)),
            text=self._formatear_fecha(ahora),
        )
        self.lienzo.create_text(
            centro_x, y_fecha + round(30 * escala), tags=("contenido", "hora"), anchor="n",
            fill=COLOR_TEXTO_CLARO,
            font=(FUENTE_NEGRITA, -round(156 * escala)),
            text=ahora.strftime("%H:%M"),
        )

        # Imagen de instrucción de desbloqueo (abajo al centro).
        self._agregar_imagen(
            self._instruccion, round(362 * escala), centro_x, alto - round(65 * escala), "s"
        )
        self.lienzo.focus_set()

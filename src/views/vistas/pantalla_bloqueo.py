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

ESCALA_MINIMA = 0.5
ESCALA_MAXIMA = 1.0
FACTOR_ANCHO_ESCALA = 1.2

MARGEN_MARCA_X = 52
MARGEN_MARCA_Y = 40
OFFSET_Y_ICONO = 10
OFFSET_Y_TITULO = 22
SEPARACION_ICONO_TITULO = 12
ANCHO_ICONO_LIBRO = 24
TAMANO_FUENTE_MARCA = 30

POS_Y_FECHA_BASE = 172
FACTOR_COMPENSACION_ALTO = 0.12
TAMANO_FUENTE_FECHA = 24
OFFSET_Y_HORA = 30
TAMANO_FUENTE_HORA = 156

ANCHO_INSTRUCCION = 362
MARGEN_INFERIOR_INSTRUCCION = 65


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
    def _obtener_fecha_y_hora(ahora: datetime | None = None) -> tuple[str, str]:
        """Retorna `(fecha_formateada, hora_hh_mm)` para el instante dado."""
        instante = datetime.now() if ahora is None else ahora
        fecha = (
            f"{DIAS[instante.weekday()]}, {instante.day} de "
            f"{MESES[instante.month - 1]} de {instante.year}"
        )
        return fecha, instante.strftime("%H:%M")

    def _actualizar_reloj(self) -> None:
        ahora = datetime.now()
        fecha, hora = self._obtener_fecha_y_hora(ahora)
        self.lienzo.itemconfigure("hora", text=hora)
        self.lienzo.itemconfigure("fecha", text=fecha)
        espera_ms = 1000 - ahora.microsecond // 1000
        self._id_reloj = self.after(espera_ms, self._actualizar_reloj)

    @staticmethod
    def _calcular_escala(ancho: int, alto: int) -> float:
        return max(
            ESCALA_MINIMA,
            min(ESCALA_MAXIMA, alto / ALTO_DISENO, ancho / ANCHO_DISENO * FACTOR_ANCHO_ESCALA),
        )

    def _agregar_imagen(
        self,
        imagen: Image.Image,
        ancho_objetivo: int,
        x: float,
        y: float,
        anclaje: str,
    ) -> None:
        alto_objetivo = round(ancho_objetivo * imagen.height / imagen.width)
        foto = ImageTk.PhotoImage(
            imagen.resize((ancho_objetivo, alto_objetivo), Image.Resampling.LANCZOS)
        )
        self._imagenes.append(foto)
        self.lienzo.create_image(x, y, image=foto, anchor=anclaje, tags="contenido")

    def _dibujar_marca(self, escala: float) -> None:
        margen_x = round(MARGEN_MARCA_X * escala)
        margen_y = round(MARGEN_MARCA_Y * escala)
        ancho_icono = round(ANCHO_ICONO_LIBRO * escala)

        self._agregar_imagen(
            self._icono_libro,
            ancho_icono,
            margen_x,
            margen_y + round(OFFSET_Y_ICONO * escala),
            "nw",
        )
        self.lienzo.create_text(
            margen_x + ancho_icono + round(SEPARACION_ICONO_TITULO * escala),
            margen_y + round(OFFSET_Y_TITULO * escala),
            text=TITULO_APLICACION,
            font=(FUENTE_NEGRITA, -round(TAMANO_FUENTE_MARCA * escala)),
            fill=COLOR_TEXTO_CLARO,
            anchor="w",
            tags="contenido",
        )

    def _dibujar_reloj(self, ancho: int, alto: int, escala: float) -> None:
        centro_x = ancho / 2
        compensacion = round(max(0, alto - ALTO_DISENO * escala) * FACTOR_COMPENSACION_ALTO)
        y_fecha = round(POS_Y_FECHA_BASE * escala) + compensacion
        fecha, hora = self._obtener_fecha_y_hora()

        self.lienzo.create_text(
            centro_x,
            y_fecha,
            tags=("contenido", "fecha"),
            anchor="n",
            fill=COLOR_TEXTO_CLARO,
            font=(FUENTE_MEDIA, -round(TAMANO_FUENTE_FECHA * escala)),
            text=fecha,
        )
        self.lienzo.create_text(
            centro_x,
            y_fecha + round(OFFSET_Y_HORA * escala),
            tags=("contenido", "hora"),
            anchor="n",
            fill=COLOR_TEXTO_CLARO,
            font=(FUENTE_NEGRITA, -round(TAMANO_FUENTE_HORA * escala)),
            text=hora,
        )

    def _dibujar_instruccion(self, ancho: int, alto: int, escala: float) -> None:
        self._agregar_imagen(
            self._instruccion,
            round(ANCHO_INSTRUCCION * escala),
            ancho / 2,
            alto - round(MARGEN_INFERIOR_INSTRUCCION * escala),
            "s",
        )

    def _redibujar_contenido(self, ancho: int, alto: int) -> None:
        escala = self._calcular_escala(ancho, alto)
        self.lienzo.delete("contenido")
        self._imagenes.clear()

        self._dibujar_marca(escala)
        self._dibujar_reloj(ancho, alto, escala)
        self._dibujar_instruccion(ancho, alto, escala)
        self.lienzo.focus_set()

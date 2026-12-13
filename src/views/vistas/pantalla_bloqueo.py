"""Pantalla de bloqueo: fondo, marca, fecha/hora en tiempo real e instrucción de desbloqueo."""

from datetime import datetime
from typing import Callable

import customtkinter as ctk
from PIL import Image, ImageTk

from src.views.estilos import (
    ALTO_DISENO,
    ANCHO_DISENO,
    COLOR_FONDO,
    COLOR_TEXTO_CLARO,
    FUENTE_MEDIA,
    FUENTE_NEGRITA,
    RUTA_ICONO_LIBRO,
    RUTA_INSTRUCCION,
    RUTA_WALLPAPER,
)

DIAS = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")
MESES = (
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
)


class PantallaBloqueo(ctk.CTkFrame):
    """Vista inicial. Se desbloquea con un clic en cualquier parte o con Enter."""

    def __init__(self, master, al_desbloquear: Callable) -> None:
        super().__init__(master, fg_color=COLOR_FONDO, corner_radius=0)
        self._al_desbloquear = al_desbloquear

        self._wallpaper = Image.open(RUTA_WALLPAPER).convert("RGB")
        self._icono_libro = Image.open(RUTA_ICONO_LIBRO).convert("RGBA")
        self._instruccion = Image.open(RUTA_INSTRUCCION).convert("RGBA")

        self._imagenes: list[ImageTk.PhotoImage] = []
        self._id_reloj: str | None = None
        self._id_redibujo: str | None = None
        self._tamano_dibujado: tuple[int, int] = (0, 0)
        self._desbloqueado: bool = False

        self._lienzo = ctk.CTkCanvas(self, highlightthickness=0, bd=0, bg=COLOR_FONDO)
        self._lienzo.pack(fill="both", expand=True)

        self._vincular_eventos()
        self._actualizar_reloj()

    def _vincular_eventos(self) -> None:
        self._lienzo.bind("<Configure>", self._al_cambiar_tamano)
        self._lienzo.bind("<Button-1>", lambda _e: self._desbloquear())
        self._lienzo.bind("<Return>", lambda _e: self._desbloquear())
        self._lienzo.bind("<KP_Enter>", lambda _e: self._desbloquear())
        self._lienzo.bind("<Map>", lambda _e: self._lienzo.focus_set())

    def _desbloquear(self) -> None:
        if self._desbloqueado:
            return
        self._desbloqueado = True
        self._al_desbloquear()

    def _al_cambiar_tamano(self, evento) -> None:
        if (evento.width, evento.height) == self._tamano_dibujado:
            return
        if self._id_redibujo is not None:
            self.after_cancel(self._id_redibujo)
        self._id_redibujo = self.after(60, self._dibujar)

    def destroy(self) -> None:
        for id_tarea in (self._id_reloj, self._id_redibujo):
            if id_tarea is not None:
                self.after_cancel(id_tarea)
        self._id_reloj = self._id_redibujo = None
        super().destroy()

    @staticmethod
    def _formatear_fecha(ahora: datetime) -> str:
        return f"{DIAS[ahora.weekday()]}, {ahora.day} de {MESES[ahora.month - 1]} de {ahora.year}"

    def _actualizar_reloj(self) -> None:
        ahora = datetime.now()
        self._lienzo.itemconfigure("hora", text=ahora.strftime("%H:%M"))
        self._lienzo.itemconfigure("fecha", text=self._formatear_fecha(ahora))
        espera = 1000 - ahora.microsecond // 1000
        self._id_reloj = self.after(espera, self._actualizar_reloj)

    def _ajustar_fondo(self, ancho: int, alto: int) -> Image.Image:
        """Recorta y escala el fondo para cubrir toda la ventana sin deformarlo."""
        origen_w, origen_h = self._wallpaper.size
        escala = max(ancho / origen_w, alto / origen_h)
        nuevo = (max(ancho, round(origen_w * escala)), max(alto, round(origen_h * escala)))
        foto = self._wallpaper.resize(nuevo, Image.Resampling.BILINEAR)
        izq = (nuevo[0] - ancho) // 2
        sup = (nuevo[1] - alto) // 2
        return foto.crop((izq, sup, izq + ancho, sup + alto))

    def _dibujar(self) -> None:
        self._id_redibujo = None
        ancho = self._lienzo.winfo_width()
        alto = self._lienzo.winfo_height()
        if ancho < 2 or alto < 2:
            return
        self._tamano_dibujado = (ancho, alto)

        escala = max(0.5, min(1.0, alto / ALTO_DISENO, ancho / ANCHO_DISENO * 1.2))
        self._lienzo.delete("all")
        self._imagenes.clear()

        def agregar_imagen(imagen: Image.Image, x: float, y: float, anclaje: str) -> None:
            foto = ImageTk.PhotoImage(imagen)
            self._imagenes.append(foto)
            self._lienzo.create_image(x, y, image=foto, anchor=anclaje)

        # Fondo con velo ya aplicado.
        agregar_imagen(self._ajustar_fondo(ancho, alto), 0, 0, "nw")

        # Marca (icono de imagen + nombre).
        margen_x, margen_y = round(52 * escala), round(40 * escala)
        ancho_icono = round(24 * escala)
        alto_icono = round(ancho_icono * self._icono_libro.height / self._icono_libro.width)
        icono = self._icono_libro.resize((ancho_icono, alto_icono), Image.Resampling.LANCZOS)
        agregar_imagen(icono, margen_x, margen_y + round(10 * escala), "nw")

        self._lienzo.create_text(
            margen_x + ancho_icono + round(12 * escala),
            margen_y + round(22 * escala),
            text="PyLibrary.",
            font=(FUENTE_NEGRITA, -round(30 * escala)),
            fill=COLOR_TEXTO_CLARO,
            anchor="w",
        )

        # Fecha y hora centradas.
        centro_x = ancho / 2
        y_fecha = round(172 * escala) + round(max(0, alto - ALTO_DISENO * escala) * 0.12)
        ahora = datetime.now()
        self._lienzo.create_text(
            centro_x, y_fecha, tags="fecha", anchor="n", fill=COLOR_TEXTO_CLARO,
            font=(FUENTE_MEDIA, -round(24 * escala)),
            text=self._formatear_fecha(ahora),
        )
        self._lienzo.create_text(
            centro_x, y_fecha + round(30 * escala), tags="hora", anchor="n", fill=COLOR_TEXTO_CLARO,
            font=(FUENTE_NEGRITA, -round(156 * escala)),
            text=ahora.strftime("%H:%M"),
        )

        # Imagen de instrucción de desbloqueo (abajo al centro).
        ancho_inst = round(362 * escala)
        alto_inst = round(ancho_inst * self._instruccion.height / self._instruccion.width)
        inst = self._instruccion.resize((ancho_inst, alto_inst), Image.Resampling.LANCZOS)
        agregar_imagen(inst, centro_x, alto - round(65 * escala), "s")

        self._lienzo.focus_set()

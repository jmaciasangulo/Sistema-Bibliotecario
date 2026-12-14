"""Componentes compartidos para las vistas basadas en lienzo de PyLibrary."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk
from PIL import ImageTk

from src.views.estilos import (
    ALTO_CAMPO,
    ANCHO_CONTENIDO_TARJETA,
    COLOR_BLANCO,
    COLOR_BORDE_CAMPO,
    COLOR_BOTON_PRIMARIO,
    COLOR_BOTON_PRIMARIO_HOVER,
    COLOR_FONDO,
    COLOR_TARJETA,
    COLOR_TEXTO_OSCURO,
    COLOR_TEXTO_SECUNDARIO,
    FUENTE_NEGRITA,
    FUENTE_NORMAL,
    PADDING_X_CAMPO,
    RADIO_CAMPO,
)
from src.views.utilidades_imagen import ajustar_fondo, renderizar_superficie

RETARDO_REDIBUJO_MS = 60


class VistaBase(ctk.CTkFrame):
    """Vista base con fondo de pantalla responsivo dibujado en un CTkCanvas."""

    def __init__(self, master) -> None:
        super().__init__(master, fg_color=COLOR_FONDO, corner_radius=0)
        self._lienzo = ctk.CTkCanvas(self, highlightthickness=0, bd=0, bg=COLOR_FONDO)
        self._lienzo.pack(fill="both", expand=True)

        self._id_fondo = self._lienzo.create_image(0, 0, anchor="nw", tags="fondo")
        self._img_fondo: ImageTk.PhotoImage | None = None
        self._id_redibujo: str | None = None
        self._tamano_dibujado: tuple[int, int] = (0, 0)

        self._lienzo.bind("<Configure>", self._al_cambiar_tamano)

    @property
    def lienzo(self) -> ctk.CTkCanvas:
        """Retorna el lienzo principal de la vista."""
        return self._lienzo

    @property
    def tamano_dibujado(self) -> tuple[int, int]:
        """Retorna las últimas dimensiones `(ancho, alto)` renderizadas."""
        return self._tamano_dibujado

    def obtener_escala_widget(self) -> float:
        """Retorna el factor de escala DPI vigente para este widget."""
        return float(ctk.ScalingTracker.get_widget_scaling(self))

    def renderizar(self) -> None:
        """Fuerza el cálculo de geometría y dibuja inmediatamente si hay tamaño válido."""
        if self._id_redibujo is not None:
            self.after_cancel(self._id_redibujo)
            self._id_redibujo = None

        self.update_idletasks()
        ancho = self._lienzo.winfo_width()
        alto = self._lienzo.winfo_height()
        if (ancho < 2 or alto < 2) and self.master is not None:
            ancho = self.master.winfo_width()
            alto = self.master.winfo_height()

        if ancho >= 2 and alto >= 2:
            self._dibujar_en_dimensiones(ancho, alto)

    def actualizar_contenido(self) -> None:
        """Redibuja el contenido sobre el lienzo si ya fue renderizado previamente."""
        if self._tamano_dibujado != (0, 0):
            self._redibujar_contenido(*self._tamano_dibujado)

    def _al_cambiar_tamano(self, evento) -> None:
        if (evento.width, evento.height) == self._tamano_dibujado:
            return
        if self._id_redibujo is not None:
            self.after_cancel(self._id_redibujo)
            self._id_redibujo = None
        if self._tamano_dibujado == (0, 0):
            self._dibujar_desde_lienzo()
        else:
            self._id_redibujo = self.after(RETARDO_REDIBUJO_MS, self._dibujar_desde_lienzo)

    def _dibujar_desde_lienzo(self) -> None:
        self._id_redibujo = None
        ancho = self._lienzo.winfo_width()
        alto = self._lienzo.winfo_height()
        if ancho >= 2 and alto >= 2:
            self._dibujar_en_dimensiones(ancho, alto)

    def _dibujar_en_dimensiones(self, ancho: int, alto: int) -> None:
        self._tamano_dibujado = (ancho, alto)
        self._img_fondo = ImageTk.PhotoImage(ajustar_fondo(ancho, alto))
        self._lienzo.itemconfigure(self._id_fondo, image=self._img_fondo)
        self._lienzo.tag_lower(self._id_fondo)
        self._redibujar_contenido(ancho, alto)

    def _redibujar_contenido(self, ancho: int, alto: int) -> None:
        """Subclases posicionan o redibujan su contenido sobre el fondo."""

    def destroy(self) -> None:
        if self._id_redibujo is not None:
            self.after_cancel(self._id_redibujo)
            self._id_redibujo = None
        super().destroy()


class PanelLienzo:
    """Superficie redondeada en CTkCanvas con un CTkFrame interior centrado o anclado."""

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
        self._vista = vista
        self._relleno = relleno
        self._ancho_minimo = ancho_minimo
        self._radio = radio
        self._color_relleno = color_relleno
        self._color_borde = color_borde
        self._anclaje = anclaje
        self._img: ImageTk.PhotoImage | None = None
        self._tamano: tuple[int, int] = (0, 0)

        self._id_fondo = vista._lienzo.create_image(0, 0, anchor=anclaje)
        self.marco = ctk.CTkFrame(
            vista._lienzo,
            width=ancho_minimo,
            fg_color=color_relleno,
            corner_radius=0,
            border_width=0,
        )
        self.id_ventana = vista._lienzo.create_window(
            0, 0, window=self.marco, anchor=anclaje
        )

    def actualizar(self, x: float, y: float) -> None:
        """Recalcula el tamaño de la superficie si cambió y actualiza sus coordenadas."""
        self.marco.update_idletasks()
        escala = self._vista.obtener_escala_widget()
        relleno_px = round(self._relleno * escala)
        borde_px = max(1, round(escala))
        extra = relleno_px + borde_px

        ancho_int = max(self.marco.winfo_reqwidth(), round(self._ancho_minimo * escala))
        alto_int = self.marco.winfo_reqheight()
        tamano = (ancho_int + 2 * extra, alto_int + 2 * extra)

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
            self._vista._lienzo.itemconfigure(self._id_fondo, image=self._img)

        self._vista._lienzo.coords(self._id_fondo, x, y)
        pos_ventana = (x + extra, y - extra) if self._anclaje == "sw" else (x, y)
        self._vista._lienzo.coords(self.id_ventana, *pos_ventana)


def crear_campo(
    master: ctk.CTkFrame,
    placeholder: str,
    *,
    oculto: bool = False,
    ancho: int = ANCHO_CONTENIDO_TARJETA,
) -> ctk.CTkEntry:
    """Crea un campo de texto estilizado con cambio de borde al recibir foco."""
    campo = ctk.CTkEntry(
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
    escala = master._get_widget_scaling()
    campo._entry.grid_configure(padx=round(PADDING_X_CAMPO * escala))
    campo._entry.bind(
        "<FocusIn>",
        lambda _e, c=campo: c.configure(border_color=COLOR_BOTON_PRIMARIO),
        add="+",
    )
    campo._entry.bind(
        "<FocusOut>",
        lambda _e, c=campo: c.configure(border_color=COLOR_BORDE_CAMPO),
        add="+",
    )
    return campo


def crear_boton_primario(
    master: ctk.CTkFrame,
    texto: str,
    comando: Callable[[], None],
    *,
    ancho: int = ANCHO_CONTENIDO_TARJETA,
) -> ctk.CTkButton:
    """Crea el botón primario estándar de las tarjetas de acceso."""
    return ctk.CTkButton(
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

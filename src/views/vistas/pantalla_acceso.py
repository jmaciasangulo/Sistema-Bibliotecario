"""Pantalla de acceso: formulario para iniciar sesión y añadir una nueva cuenta."""

from typing import Callable

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

from src.views.estilos import (
    COLOR_BLANCO,
    COLOR_BORDE_CAMPO,
    COLOR_BORDE_TARJETA,
    COLOR_BOTON_PRIMARIO,
    COLOR_BOTON_PRIMARIO_HOVER,
    COLOR_ERROR,
    COLOR_FONDO,
    COLOR_TARJETA,
    COLOR_TEXTO_OSCURO,
    COLOR_TEXTO_SECUNDARIO,
    FUENTE_MEDIA,
    FUENTE_NEGRITA,
    FUENTE_NORMAL,
    RUTA_WALLPAPER,
)

# Dimensiones base de la tarjeta y campos según el diseño en Figma.
ANCHO_CONTENIDO_TARJETA = 382
RELLENO_TARJETA = 36
RADIO_TARJETA = 12
ALTO_CAMPO = 46
RADIO_CAMPO = 8
PADDING_X_CAMPO = 13


class PantallaAcceso(ctk.CTkFrame):
    """Vista de inicio de sesión tradicional con correo electrónico y contraseña."""

    def __init__(
        self,
        master,
        al_iniciar_sesion: Callable[[str, str], None] | None = None,
    ) -> None:
        super().__init__(master, fg_color=COLOR_FONDO, corner_radius=0)
        self._al_iniciar_sesion = al_iniciar_sesion

        self._wallpaper = Image.open(RUTA_WALLPAPER).convert("RGB")
        self._img_fondo: ImageTk.PhotoImage | None = None
        self._img_tarjeta: ImageTk.PhotoImage | None = None

        self._id_fondo: int | None = None
        self._id_tarjeta_fondo: int | None = None
        self._id_ventana_tarjeta: int | None = None
        self._id_redibujo: str | None = None
        self._tamano_dibujado: tuple[int, int] = (0, 0)
        self._error_visible: bool = False

        self._lienzo = ctk.CTkCanvas(self, highlightthickness=0, bd=0, bg=COLOR_FONDO)
        self._lienzo.pack(fill="both", expand=True)

        self._construir_tarjeta()
        self._vincular_eventos()

    def _construir_tarjeta(self) -> None:
        """Crea los controles internos de la tarjeta de acceso."""
        self._contenedor = ctk.CTkFrame(
            self._lienzo,
            width=ANCHO_CONTENIDO_TARJETA,
            fg_color=COLOR_TARJETA,
            corner_radius=0,
            border_width=0,
        )

        # Identidad y encabezado de acceso.
        ctk.CTkLabel(
            self._contenedor,
            text="PyLibrary.",
            height=30,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=22),
            text_color=COLOR_TEXTO_OSCURO,
            fg_color="transparent",
            anchor="w",
        ).pack(fill="x", pady=(0, 24))

        ctk.CTkLabel(
            self._contenedor,
            text="Iniciar sesión",
            height=38,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=30),
            text_color=COLOR_TEXTO_OSCURO,
            fg_color="transparent",
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        ctk.CTkLabel(
            self._contenedor,
            text="Accede al sistema de gestión de tu biblioteca.",
            height=21,
            font=ctk.CTkFont(family=FUENTE_NORMAL, size=14),
            text_color=COLOR_TEXTO_SECUNDARIO,
            fg_color="transparent",
            anchor="w",
        ).pack(fill="x", pady=(0, 24))

        # Campos del formulario.
        self._campo_correo = self._agregar_campo(
            "Correo electrónico",
            "tu.correo@ejemplo.com",
        )
        self._campo_contrasena = self._agregar_campo(
            "Contraseña",
            "Introduce tu contraseña",
            oculto=True,
            pady_inferior=24,
        )

        # Etiqueta de error inline (oculta hasta que se invoque mostrar_error).
        self._etiqueta_error = ctk.CTkLabel(
            self._contenedor,
            text="",
            height=18,
            font=ctk.CTkFont(family=FUENTE_NORMAL, size=12),
            text_color=COLOR_ERROR,
            fg_color="transparent",
            anchor="w",
            justify="left",
            wraplength=ANCHO_CONTENIDO_TARJETA,
        )

        # Botón Iniciar sesión.
        self._boton_iniciar = ctk.CTkButton(
            self._contenedor,
            text="Iniciar sesión",
            width=ANCHO_CONTENIDO_TARJETA,
            height=ALTO_CAMPO,
            corner_radius=RADIO_CAMPO,
            fg_color=COLOR_BOTON_PRIMARIO,
            hover_color=COLOR_BOTON_PRIMARIO_HOVER,
            bg_color=COLOR_TARJETA,
            text_color=COLOR_BLANCO,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=14),
            cursor="hand2",
            command=self._enviar,
        )
        self._boton_iniciar.pack(fill="x")

        self._id_ventana_tarjeta = self._lienzo.create_window(
            0, 0, window=self._contenedor, anchor="center"
        )

    def _agregar_campo(
        self,
        titulo: str,
        placeholder: str,
        oculto: bool = False,
        pady_inferior: int = 16,
    ) -> ctk.CTkEntry:
        """Agrega una etiqueta y un campo de texto al contenedor de la tarjeta."""
        ctk.CTkLabel(
            self._contenedor,
            text=titulo,
            height=18,
            font=ctk.CTkFont(family=FUENTE_MEDIA, size=13),
            text_color=COLOR_TEXTO_OSCURO,
            fg_color="transparent",
            anchor="w",
        ).pack(fill="x", pady=(0, 7))

        campo = self._crear_campo(self._contenedor, placeholder, oculto=oculto)
        campo.pack(fill="x", pady=(0, pady_inferior))
        return campo

    def _crear_campo(
        self,
        master: ctk.CTkFrame,
        placeholder: str,
        oculto: bool = False,
    ) -> ctk.CTkEntry:
        """Crea un campo de texto estilizado según el diseño de la tarjeta."""
        campo = ctk.CTkEntry(
            master,
            width=ANCHO_CONTENIDO_TARJETA,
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
        escala = self._get_widget_scaling()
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
        campo._entry.bind("<KeyRelease>", self._al_escribir, add="+")
        return campo

    def _vincular_eventos(self) -> None:
        self._lienzo.bind("<Configure>", self._al_cambiar_tamano)
        for tecla in ("<Return>", "<KP_Enter>"):
            self._campo_correo._entry.bind(tecla, self._al_presionar_enter_correo)
            self._campo_contrasena._entry.bind(tecla, lambda _e: self._enviar())

    def _al_presionar_enter_correo(self, _evento) -> None:
        if self._campo_contrasena.get():
            self._enviar()
        else:
            self._campo_contrasena.focus_set()

    def _al_escribir(self, evento) -> None:
        if self._error_visible and evento.keysym not in ("Return", "KP_Enter", "Tab"):
            self.limpiar_error()

    def _al_cambiar_tamano(self, evento) -> None:
        if (evento.width, evento.height) == self._tamano_dibujado:
            return
        if self._id_redibujo is not None:
            self.after_cancel(self._id_redibujo)
        if self._tamano_dibujado == (0, 0):
            self._dibujar()
        else:
            self._id_redibujo = self.after(60, self._dibujar)

    def destroy(self) -> None:
        if self._id_redibujo is not None:
            self.after_cancel(self._id_redibujo)
            self._id_redibujo = None
        super().destroy()

    def _ajustar_fondo(self, ancho: int, alto: int) -> Image.Image:
        """Recorta y escala el fondo para cubrir toda la ventana sin deformarlo."""
        origen_w, origen_h = self._wallpaper.size
        escala = max(ancho / origen_w, alto / origen_h)
        nuevo = (
            max(ancho, round(origen_w * escala)),
            max(alto, round(origen_h * escala)),
        )
        foto = self._wallpaper.resize(nuevo, Image.Resampling.BILINEAR)
        izq = (nuevo[0] - ancho) // 2
        sup = (nuevo[1] - alto) // 2
        return foto.crop((izq, sup, izq + ancho, sup + alto))

    @staticmethod
    def _renderizar_tarjeta(
        ancho: int,
        alto: int,
        radio: int,
        grosor_borde: int,
    ) -> Image.Image:
        """Genera la superficie redondeada de la tarjeta con bordes suavizados."""
        factor = 4
        img = Image.new("RGBA", (ancho * factor, alto * factor), (0, 0, 0, 0))
        dibujo = ImageDraw.Draw(img)
        dibujo.rounded_rectangle(
            (0, 0, ancho * factor - 1, alto * factor - 1),
            radius=radio * factor,
            fill=COLOR_TARJETA,
            outline=COLOR_BORDE_TARJETA,
            width=grosor_borde * factor,
        )
        return img.resize((ancho, alto), Image.Resampling.LANCZOS)

    def _actualizar_tarjeta_fondo(self) -> None:
        """Recalcula y posiciona la superficie redondeada detrás del formulario."""
        ancho, alto = self._tamano_dibujado
        if ancho < 2 or alto < 2:
            return
        centro_x, centro_y = ancho / 2, alto / 2

        self._contenedor.update_idletasks()
        escala_ui = self._get_widget_scaling()
        relleno_px = round(RELLENO_TARJETA * escala_ui)
        borde_px = max(1, round(1 * escala_ui))
        radio_px = round(RADIO_TARJETA * escala_ui)

        ancho_interior = max(
            self._contenedor.winfo_reqwidth(),
            round(ANCHO_CONTENIDO_TARJETA * escala_ui),
        )
        alto_interior = self._contenedor.winfo_reqheight()

        ancho_tarjeta = ancho_interior + 2 * (relleno_px + borde_px)
        alto_tarjeta = alto_interior + 2 * (relleno_px + borde_px)

        tarjeta_img = self._renderizar_tarjeta(
            ancho_tarjeta, alto_tarjeta, radio_px, borde_px
        )
        self._img_tarjeta = ImageTk.PhotoImage(tarjeta_img)

        if self._id_tarjeta_fondo is None:
            self._id_tarjeta_fondo = self._lienzo.create_image(
                centro_x, centro_y, image=self._img_tarjeta, anchor="center"
            )
        else:
            self._lienzo.itemconfigure(self._id_tarjeta_fondo, image=self._img_tarjeta)
            self._lienzo.coords(self._id_tarjeta_fondo, centro_x, centro_y)

        if self._id_ventana_tarjeta is not None:
            self._lienzo.coords(self._id_ventana_tarjeta, centro_x, centro_y)
            self._lienzo.tag_raise(self._id_tarjeta_fondo)
            self._lienzo.tag_raise(self._id_ventana_tarjeta)

    def _dibujar(self) -> None:
        self._id_redibujo = None
        ancho = self._lienzo.winfo_width()
        alto = self._lienzo.winfo_height()
        if ancho < 2 or alto < 2:
            return
        self._tamano_dibujado = (ancho, alto)

        self._img_fondo = ImageTk.PhotoImage(self._ajustar_fondo(ancho, alto))
        if self._id_fondo is None:
            self._id_fondo = self._lienzo.create_image(
                0, 0, image=self._img_fondo, anchor="nw"
            )
        else:
            self._lienzo.itemconfigure(self._id_fondo, image=self._img_fondo)

        self._lienzo.tag_lower(self._id_fondo)
        self._actualizar_tarjeta_fondo()

    def _enviar(self) -> None:
        if self._al_iniciar_sesion is None:
            return
        correo, contrasena = self.obtener_datos()
        self._al_iniciar_sesion(correo, contrasena)

    def obtener_datos(self) -> tuple[str, str]:
        """Retorna el correo electrónico (sin espacios extremos) y la contraseña."""
        return self._campo_correo.get().strip(), self._campo_contrasena.get()

    def mostrar_error(self, mensaje: str) -> None:
        """Muestra un mensaje de error debajo de los campos del formulario."""
        self._etiqueta_error.configure(text=mensaje)
        if not self._error_visible:
            self._error_visible = True
            self._campo_contrasena.pack_configure(pady=(0, 10))
            self._etiqueta_error.pack(
                fill="x",
                before=self._boton_iniciar,
                pady=(0, 14),
            )
        self._actualizar_tarjeta_fondo()

    def limpiar_error(self) -> None:
        """Oculta el mensaje de error si está visible."""
        if not self._error_visible:
            return
        self._error_visible = False
        self._etiqueta_error.pack_forget()
        self._etiqueta_error.configure(text="")
        self._campo_contrasena.pack_configure(pady=(0, 24))
        self._actualizar_tarjeta_fondo()

    def limpiar_campos(self) -> None:
        """Limpia los campos de texto y cualquier error visible."""
        self._campo_correo.delete(0, "end")
        self._campo_contrasena.delete(0, "end")
        self.limpiar_error()

    def establecer_cargando(self, cargando: bool) -> None:
        """Habilita o deshabilita el formulario mientras se valida el acceso."""
        estado = "disabled" if cargando else "normal"
        self._campo_correo.configure(state=estado)
        self._campo_contrasena.configure(state=estado)
        self._boton_iniciar.configure(
            state=estado,
            text="Iniciando sesión..." if cargando else "Iniciar sesión",
        )

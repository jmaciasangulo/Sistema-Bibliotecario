"""Pantalla de acceso: formulario para iniciar sesión y añadir una nueva cuenta."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from src.views.componentes import BotonPrimario, CampoTexto, PanelLienzo
from src.views.estilos import (
    ANCHO_CONTENIDO_TARJETA,
    COLOR_BORDE_TARJETA,
    COLOR_ERROR,
    COLOR_TARJETA,
    COLOR_TEXTO_OSCURO,
    COLOR_TEXTO_SECUNDARIO,
    FUENTE_MEDIA,
    FUENTE_NEGRITA,
    FUENTE_NORMAL,
    RADIO_TARJETA,
    RELLENO_TARJETA,
    TITULO_APLICACION,
)
from src.views.vistas.vista_base import VistaBase


class PantallaAcceso(VistaBase):
    """Vista de inicio de sesión tradicional con correo electrónico y contraseña."""

    def __init__(
        self,
        master,
        al_iniciar_sesion: Callable[[str, str], None] | None = None,
    ) -> None:
        super().__init__(master)
        self._al_iniciar_sesion = al_iniciar_sesion
        self.error_visible: bool = False

        self._panel_tarjeta = PanelLienzo(
            self,
            RELLENO_TARJETA,
            ANCHO_CONTENIDO_TARJETA,
            RADIO_TARJETA,
            COLOR_TARJETA,
            COLOR_BORDE_TARJETA,
        )
        self._contenedor = self._panel_tarjeta.marco

        self._construir_tarjeta()
        self._vincular_eventos()

    @property
    def mensaje_error(self) -> str:
        """Retorna el texto actual del mensaje de error."""
        return str(self._etiqueta_error.cget("text"))

    def _crear_etiqueta(
        self,
        texto: str,
        *,
        fuente: str,
        tamano: int,
        color: str,
        alto: int,
        margen_inferior: int,
    ) -> ctk.CTkLabel:
        etiqueta = ctk.CTkLabel(
            self._contenedor,
            text=texto,
            height=alto,
            font=ctk.CTkFont(family=fuente, size=tamano),
            text_color=color,
            fg_color="transparent",
            anchor="w",
        )
        etiqueta.pack(fill="x", pady=(0, margen_inferior))
        return etiqueta

    def _construir_encabezado(self) -> None:
        self._crear_etiqueta(
            TITULO_APLICACION,
            fuente=FUENTE_NEGRITA,
            tamano=22,
            color=COLOR_TEXTO_OSCURO,
            alto=30,
            margen_inferior=24,
        )
        self._crear_etiqueta(
            "Iniciar sesión",
            fuente=FUENTE_NEGRITA,
            tamano=30,
            color=COLOR_TEXTO_OSCURO,
            alto=38,
            margen_inferior=6,
        )
        self._crear_etiqueta(
            "Accede al sistema de gestión de tu biblioteca.",
            fuente=FUENTE_NORMAL,
            tamano=14,
            color=COLOR_TEXTO_SECUNDARIO,
            alto=21,
            margen_inferior=24,
        )

    def _construir_tarjeta(self) -> None:
        """Crea los controles internos de la tarjeta de acceso."""
        self._construir_encabezado()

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

        self._boton_iniciar = BotonPrimario(
            self._contenedor, "Iniciar sesión", self._enviar
        )
        self._boton_iniciar.pack(fill="x")

    def _agregar_campo(
        self,
        titulo: str,
        placeholder: str,
        oculto: bool = False,
        pady_inferior: int = 16,
    ) -> ctk.CTkEntry:
        """Agrega una etiqueta y un campo de texto al contenedor de la tarjeta."""
        self._crear_etiqueta(
            titulo,
            fuente=FUENTE_MEDIA,
            tamano=13,
            color=COLOR_TEXTO_OSCURO,
            alto=18,
            margen_inferior=7,
        )
        campo = CampoTexto(self._contenedor, placeholder, oculto=oculto)
        campo._entry.bind("<KeyRelease>", self._al_escribir, add="+")
        campo.pack(fill="x", pady=(0, pady_inferior))
        return campo

    def _vincular_eventos(self) -> None:
        for tecla in ("<Return>", "<KP_Enter>"):
            self._campo_correo._entry.bind(tecla, self._al_presionar_enter_correo)
            self._campo_contrasena._entry.bind(tecla, lambda _e: self._enviar())

    def _al_presionar_enter_correo(self, _evento) -> None:
        if self._campo_contrasena.get():
            self._enviar()
        else:
            self._campo_contrasena.focus_set()

    def _al_escribir(self, evento) -> None:
        if self.error_visible and evento.keysym not in ("Return", "KP_Enter", "Tab"):
            self.limpiar_error()

    def _redibujar_contenido(self, ancho: int, alto: int) -> None:
        self._panel_tarjeta.actualizar(ancho / 2, alto / 2)

    def _enviar(self) -> None:
        if self._al_iniciar_sesion is None:
            return
        self._al_iniciar_sesion(*self.obtener_datos())

    def obtener_datos(self) -> tuple[str, str]:
        """Retorna el correo electrónico (sin espacios extremos) y la contraseña."""
        return self._campo_correo.get().strip(), self._campo_contrasena.get()

    def mostrar_error(self, mensaje: str) -> None:
        """Muestra un mensaje de error debajo de los campos del formulario."""
        self._etiqueta_error.configure(text=mensaje)
        if not self.error_visible:
            self.error_visible = True
            self._campo_contrasena.pack_configure(pady=(0, 10))
            self._etiqueta_error.pack(
                fill="x",
                before=self._boton_iniciar,
                pady=(0, 14),
            )
        self.actualizar_contenido()

    def limpiar_error(self) -> None:
        """Oculta el mensaje de error si está visible."""
        if not self.error_visible:
            return
        self.error_visible = False
        self._etiqueta_error.pack_forget()
        self._etiqueta_error.configure(text="")
        self._campo_contrasena.pack_configure(pady=(0, 24))
        self.actualizar_contenido()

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

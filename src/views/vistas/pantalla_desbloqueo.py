"""Pantalla de desbloqueo (Caso A): selector de cuentas guardadas y acceso con PIN."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Callable

import customtkinter as ctk

from src.models.administrador import Administrador
from src.views.componentes import (
    BotonPrimario,
    CampoTexto,
    PanelLienzo,
    SelectorCuentas,
)
from src.views.componentes.contenedores.selector_cuentas import (
    ANCHO_SELECTOR,
    TAMANO_AVATAR_CUENTA,
)
from src.views.estilos import (
    ANCHO_CONTENIDO_TARJETA,
    COLOR_BORDE_SELECTOR,
    COLOR_BORDE_TARJETA,
    COLOR_FONDO,
    COLOR_TARJETA,
    COLOR_TEXTO_OSCURO,
    FUENTE_NEGRITA,
    RADIO_TARJETA,
    RELLENO_TARJETA,
)
from src.views.utilidades_imagen import RepositorioAvatares
from src.views.vistas.vista_base import VistaBase

TAMANO_AVATAR_TARJETA = 112
RELLENO_SELECTOR = 16
RADIO_SELECTOR = 12
MARGEN_SELECTOR = 40


class PantallaDesbloqueo(VistaBase):
    """Vista de desbloqueo: muestra las cuentas guardadas y pide el PIN de la elegida."""

    def __init__(
        self,
        master,
        administradores: Sequence[Administrador],
        al_agregar_cuenta: Callable[[], None] | None = None,
        al_acceder: Callable[[Administrador, str], None] | None = None,
    ) -> None:
        lista_administradores = list(administradores)
        if not lista_administradores:
            raise ValueError(
                "Se requiere al menos un administrador para la pantalla de desbloqueo"
            )
        super().__init__(master)

        self._administradores: list[Administrador] = lista_administradores
        self._al_agregar_cuenta = al_agregar_cuenta
        self._al_acceder = al_acceder
        self._indice: int = 0
        self._avatares = RepositorioAvatares()

        self._panel_tarjeta = PanelLienzo(
            self,
            RELLENO_TARJETA,
            ANCHO_CONTENIDO_TARJETA,
            RADIO_TARJETA,
            COLOR_TARJETA,
            COLOR_BORDE_TARJETA,
        )
        self._panel_selector = PanelLienzo(
            self,
            RELLENO_SELECTOR,
            ANCHO_SELECTOR,
            RADIO_SELECTOR,
            COLOR_FONDO,
            COLOR_BORDE_SELECTOR,
            anclaje="sw",
        )

        self._construir_tarjeta()
        self._construir_selector()
        self._aplicar_seleccion()

    @property
    def administrador_seleccionado(self) -> Administrador:
        """Administrador cuya cuenta está seleccionada actualmente."""
        return self._administradores[self._indice]

    @property
    def nombre_mostrado(self) -> str:
        """Retorna el nombre completo visible actualmente en la tarjeta."""
        return str(self._etiqueta_nombre.cget("text"))

    @property
    def selector_cuentas(self) -> SelectorCuentas:
        """Retorna el componente selector de cuentas guardadas."""
        return self._selector

    @property
    def boton_acceder(self) -> BotonPrimario:
        """Retorna el botón principal de acceso con PIN."""
        return self._boton_acceder

    @staticmethod
    def _nombre_completo(admin: Administrador) -> str:
        return f"{admin.nombre} {admin.apellidos}".strip()

    def _construir_tarjeta(self) -> None:
        contenedor = self._panel_tarjeta.marco
        self._etiqueta_avatar = ctk.CTkLabel(
            contenedor,
            text="",
            image=self._avatares.obtener(
                0,
                self._administradores[0].imagen_perfil,
                TAMANO_AVATAR_TARJETA,
            ),
            fg_color="transparent",
        )
        self._etiqueta_avatar.pack(pady=(0, 24))

        self._etiqueta_nombre = ctk.CTkLabel(
            contenedor,
            text="",
            height=36,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=28),
            text_color=COLOR_TEXTO_OSCURO,
            fg_color="transparent",
            justify="center",
            wraplength=ANCHO_CONTENIDO_TARJETA,
        )
        self._etiqueta_nombre.pack(fill="x", pady=(0, 24))

        self._campo_pin = CampoTexto(contenedor, "PIN de 4 dígitos", oculto=True)
        self._campo_pin.pack(fill="x", pady=(0, 12))
        for tecla in ("<Return>", "<KP_Enter>"):
            self._campo_pin.bind(tecla, lambda _e: self._enviar_pin())

        self._boton_acceder = BotonPrimario(contenedor, "Acceder", self._enviar_pin)
        self._boton_acceder.pack(fill="x")

    def _construir_selector(self) -> None:
        nombres_y_avatares = [
            (
                self._nombre_completo(admin),
                self._avatares.obtener(indice, admin.imagen_perfil, TAMANO_AVATAR_CUENTA),
            )
            for indice, admin in enumerate(self._administradores)
        ]
        self._selector = SelectorCuentas(
            self._panel_selector.marco,
            nombres_y_avatares=nombres_y_avatares,
            al_seleccionar=self.seleccionar_administrador,
            al_agregar_cuenta=self.solicitar_agregar_cuenta,
        )
        self._selector.pack(fill="x")

    def _enviar_pin(self) -> None:
        if self._al_acceder is not None:
            self._al_acceder(self.administrador_seleccionado, self.obtener_pin())

    def obtener_pin(self) -> str:
        """Retorna el PIN escrito en el campo."""
        return self._campo_pin.get()

    def establecer_pin(self, pin: str) -> None:
        """Reemplaza el contenido del campo PIN con el valor indicado."""
        self.limpiar_pin()
        if pin:
            self._campo_pin.insert(0, pin)

    def limpiar_pin(self) -> None:
        """Limpia el campo de PIN y restablece el placeholder si corresponde."""
        self._campo_pin.limpiar()

    def solicitar_agregar_cuenta(self) -> None:
        """Invoca el callback para agregar una nueva cuenta si fue configurado."""
        if self._al_agregar_cuenta is not None:
            self._al_agregar_cuenta()

    def seleccionar_administrador(self, indice: int) -> None:
        """Selecciona una cuenta guardada y actualiza la tarjeta de desbloqueo."""
        if not 0 <= indice < len(self._administradores):
            raise IndexError("Índice de administrador fuera de rango")
        if indice == self._indice and self._panel_tarjeta.dibujado:
            return
        self._indice = indice
        self._aplicar_seleccion()
        self.actualizar_contenido()

    def _aplicar_seleccion(self) -> None:
        self._selector.seleccionar(self._indice)
        admin = self._administradores[self._indice]
        self._etiqueta_avatar.configure(
            image=self._avatares.obtener(
                self._indice,
                admin.imagen_perfil,
                TAMANO_AVATAR_TARJETA,
            )
        )
        self._etiqueta_nombre.configure(text=self._nombre_completo(admin))
        if self.obtener_pin():
            self.limpiar_pin()

    def _redibujar_contenido(self, ancho: int, alto: int) -> None:
        self._panel_tarjeta.actualizar(ancho / 2, alto / 2)
        margen = round(MARGEN_SELECTOR * self.obtener_escala_widget())
        self._panel_selector.actualizar(margen, alto - margen)

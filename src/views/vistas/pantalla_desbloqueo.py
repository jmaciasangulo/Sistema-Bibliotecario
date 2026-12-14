"""Pantalla de desbloqueo (Caso A): selector de cuentas guardadas y acceso con PIN."""

from functools import lru_cache
import io
from typing import Callable

import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps

from src.models.administrador import Administrador
from src.views.estilos import (
    ALTO_CAMPO,
    ANCHO_CONTENIDO_TARJETA,
    COLOR_ACENTO,
    COLOR_BORDE_SELECTOR,
    COLOR_BORDE_TARJETA,
    COLOR_FONDO,
    COLOR_SELECCION_CUENTA,
    COLOR_TARJETA,
    COLOR_TEXTO_CLARO,
    COLOR_TEXTO_OSCURO,
    FUENTE_MEDIA,
    FUENTE_NEGRITA,
    FUENTE_NORMAL,
    RADIO_TARJETA,
    RELLENO_TARJETA,
    RUTA_AVATAR_DEFECTO,
)
from src.views.utilidades_imagen import cargar_imagen
from src.views.vistas.vista_base import (
    PanelLienzo,
    VistaBase,
    crear_boton_primario,
    crear_campo,
)

# Dimensiones específicas de la pantalla de desbloqueo.
TAMANO_AVATAR_TARJETA = 112
TAMANO_AVATAR_CUENTA = 40
ANCHO_SELECTOR = 300
ALTO_FILA = 60
RADIO_FILA = 10
RELLENO_SELECTOR = 16
RADIO_SELECTOR = 12
MARGEN_SELECTOR = 40
SEPARACION_SELECTOR = 6
MAX_FILAS_VISIBLES = 4


def _recortar_avatar_circular(imagen: Image.Image) -> Image.Image:
    """Recorta una imagen a formato circular supermuestreado."""
    lado = 4 * TAMANO_AVATAR_TARJETA
    recortada = ImageOps.fit(imagen, (lado, lado), Image.Resampling.LANCZOS)
    mascara = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, lado - 1, lado - 1), fill=255)
    recortada.putalpha(mascara)
    return recortada


@lru_cache(maxsize=1)
def _avatar_defecto_circular() -> Image.Image:
    """Retorna el avatar circular por defecto cacheado."""
    return _recortar_avatar_circular(cargar_imagen(RUTA_AVATAR_DEFECTO, "RGBA"))


class PantallaDesbloqueo(VistaBase):
    """Vista de desbloqueo: muestra las cuentas guardadas y pide el PIN de la elegida."""

    def __init__(
        self,
        master,
        administradores: list[Administrador],
        al_agregar_cuenta: Callable[[], None] | None = None,
    ) -> None:
        if not administradores:
            raise ValueError(
                "Se requiere al menos un administrador para la pantalla de desbloqueo"
            )
        super().__init__(master)

        self._administradores: list[Administrador] = list(administradores)
        self._al_agregar_cuenta = al_agregar_cuenta
        self._indice: int = 0
        self._avatares_base: dict[int, Image.Image] = {}
        self._avatares_ctk: dict[tuple[int, int], ctk.CTkImage] = {}

        self._fuente_fila = ctk.CTkFont(family=FUENTE_NORMAL, size=15)
        self._fuente_fila_activa = ctk.CTkFont(family=FUENTE_NEGRITA, size=15)

        self._filas: list[ctk.CTkFrame] = []
        self._etiquetas_fila: list[ctk.CTkLabel] = []

        self._panel_tarjeta = PanelLienzo(
            self,
            RELLENO_TARJETA,
            ANCHO_CONTENIDO_TARJETA,
            RADIO_TARJETA,
            COLOR_TARJETA,
            COLOR_BORDE_TARJETA,
        )
        self._contenedor_tarjeta = self._panel_tarjeta.marco

        self._panel_selector = PanelLienzo(
            self,
            RELLENO_SELECTOR,
            ANCHO_SELECTOR,
            RADIO_SELECTOR,
            COLOR_FONDO,
            COLOR_BORDE_SELECTOR,
            anclaje="sw",
        )
        self._contenedor_selector = self._panel_selector.marco

        self._construir_tarjeta()
        self._construir_selector()
        self._aplicar_seleccion()

    # ------------------------------------------------------------------ avatar
    def _avatar_base(self, indice: int) -> Image.Image:
        """Retorna el avatar circular (supermuestreado) del administrador indicado."""
        if indice in self._avatares_base:
            return self._avatares_base[indice]

        datos = self._administradores[indice].imagen_perfil
        imagen: Image.Image | None = None
        if datos:
            try:
                with Image.open(io.BytesIO(datos)) as img:
                    imagen = _recortar_avatar_circular(img.convert("RGBA"))
            except Exception:
                imagen = None

        self._avatares_base[indice] = (
            imagen if imagen is not None else _avatar_defecto_circular()
        )
        return self._avatares_base[indice]

    def _avatar_ctk(self, indice: int, tamano: int) -> ctk.CTkImage:
        clave = (indice, tamano)
        if clave not in self._avatares_ctk:
            img = self._avatar_base(indice)
            self._avatares_ctk[clave] = ctk.CTkImage(
                light_image=img, dark_image=img, size=(tamano, tamano)
            )
        return self._avatares_ctk[clave]

    @staticmethod
    def _nombre_completo(admin: Administrador) -> str:
        return f"{admin.nombre} {admin.apellidos}".strip()

    # ----------------------------------------------------------------- tarjeta
    def _construir_tarjeta(self) -> None:
        self._etiqueta_avatar = ctk.CTkLabel(
            self._contenedor_tarjeta,
            text="",
            image=self._avatar_ctk(0, TAMANO_AVATAR_TARJETA),
            fg_color="transparent",
        )
        self._etiqueta_avatar.pack(pady=(0, 24))

        self._etiqueta_nombre = ctk.CTkLabel(
            self._contenedor_tarjeta,
            text="",
            height=36,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=28),
            text_color=COLOR_TEXTO_OSCURO,
            fg_color="transparent",
            justify="center",
            wraplength=ANCHO_CONTENIDO_TARJETA,
        )
        self._etiqueta_nombre.pack(fill="x", pady=(0, 24))

        self._campo_pin = crear_campo(
            self._contenedor_tarjeta, "PIN de 4 dígitos", oculto=True
        )
        self._campo_pin.pack(fill="x", pady=(0, 12))

        self._boton_acceder = crear_boton_primario(
            self._contenedor_tarjeta, "Acceder", self._al_acceder
        )
        self._boton_acceder.pack(fill="x")

    def _al_acceder(self) -> None:
        # TODO: Validar el PIN con el controlador (lógica pendiente).
        pass

    # ---------------------------------------------------------------- selector
    def _construir_selector(self) -> None:
        ctk.CTkLabel(
            self._contenedor_selector,
            text="Cuentas guardadas",
            height=18,
            font=ctk.CTkFont(family=FUENTE_NEGRITA, size=11),
            text_color=COLOR_TEXTO_CLARO,
            fg_color="transparent",
            anchor="w",
        ).pack(fill="x", padx=(12, 0), pady=(0, SEPARACION_SELECTOR))

        if len(self._administradores) > MAX_FILAS_VISIBLES:
            alto = MAX_FILAS_VISIBLES * ALTO_FILA + (MAX_FILAS_VISIBLES - 1) * SEPARACION_SELECTOR
            self._contenedor_filas = ctk.CTkScrollableFrame(
                self._contenedor_selector,
                width=ANCHO_SELECTOR,
                height=alto,
                fg_color=COLOR_FONDO,
                bg_color=COLOR_FONDO,
                corner_radius=0,
            )
        else:
            self._contenedor_filas = ctk.CTkFrame(
                self._contenedor_selector,
                width=ANCHO_SELECTOR,
                fg_color=COLOR_FONDO,
                bg_color=COLOR_FONDO,
                corner_radius=0,
            )
        self._contenedor_filas.pack(fill="x", pady=(0, SEPARACION_SELECTOR))

        for i in range(len(self._administradores)):
            self._crear_fila(i)

        self._boton_agregar = ctk.CTkButton(
            self._contenedor_selector,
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
            command=self._agregar_cuenta,
        )
        self._boton_agregar.pack(fill="x")

    def _agregar_cuenta(self) -> None:
        if self._al_agregar_cuenta is not None:
            self._al_agregar_cuenta()

    def _crear_fila(self, indice: int) -> None:
        fila = ctk.CTkFrame(
            self._contenedor_filas,
            width=ANCHO_SELECTOR,
            height=ALTO_FILA,
            corner_radius=RADIO_FILA,
            border_width=1,
            fg_color=COLOR_FONDO,
            border_color=COLOR_FONDO,
            bg_color=COLOR_FONDO,
            cursor="hand2",
        )
        fila.pack_propagate(False)
        fila.pack(pady=(0, SEPARACION_SELECTOR) if indice < len(self._administradores) - 1 else 0)

        avatar = ctk.CTkLabel(
            fila,
            text="",
            image=self._avatar_ctk(indice, TAMANO_AVATAR_CUENTA),
            fg_color="transparent",
            cursor="hand2",
        )
        avatar.pack(side="left", padx=(12, 12), pady=10)

        nombre = self._nombre_completo(self._administradores[indice])
        etiqueta = ctk.CTkLabel(
            fila,
            text=nombre if len(nombre) <= 26 else nombre[:25] + "…",
            font=self._fuente_fila,
            text_color=COLOR_TEXTO_CLARO,
            fg_color="transparent",
            anchor="w",
            cursor="hand2",
        )
        etiqueta.pack(side="left", fill="x", expand=True, padx=(0, 12))

        for widget in (fila, avatar, etiqueta):
            widget.bind("<Button-1>", lambda _e, i=indice: self.seleccionar_administrador(i))

        self._filas.append(fila)
        self._etiquetas_fila.append(etiqueta)

    # --------------------------------------------------------------- selección
    @property
    def administrador_seleccionado(self) -> Administrador:
        """Administrador cuya cuenta está seleccionada actualmente."""
        return self._administradores[self._indice]

    def obtener_pin(self) -> str:
        """Retorna el PIN escrito en el campo."""
        return self._campo_pin.get()

    def seleccionar_administrador(self, indice: int) -> None:
        """Selecciona una cuenta guardada y actualiza la tarjeta de desbloqueo."""
        if not 0 <= indice < len(self._administradores):
            raise IndexError("Índice de administrador fuera de rango")
        if indice == self._indice and self._panel_tarjeta._tamano != (0, 0):
            return
        anterior = self._indice
        self._indice = indice
        self._aplicar_seleccion(anterior)
        if self._tamano_dibujado != (0, 0):
            self._panel_tarjeta.actualizar(
                self._tamano_dibujado[0] / 2, self._tamano_dibujado[1] / 2
            )

    def _aplicar_estilo_fila(self, indice: int, seleccionada: bool) -> None:
        fila = self._filas[indice]
        etiqueta = self._etiquetas_fila[indice]
        if seleccionada:
            etiqueta.configure(font=self._fuente_fila_activa)
            fila.configure(fg_color=COLOR_SELECCION_CUENTA, border_color=COLOR_ACENTO)
        else:
            etiqueta.configure(font=self._fuente_fila)
            fila.configure(fg_color=COLOR_FONDO, border_color=COLOR_FONDO)

    def _aplicar_seleccion(self, indice_anterior: int | None = None) -> None:
        if indice_anterior is not None and indice_anterior != self._indice:
            self._aplicar_estilo_fila(indice_anterior, False)
        self._aplicar_estilo_fila(self._indice, True)

        admin = self._administradores[self._indice]
        self._etiqueta_avatar.configure(
            image=self._avatar_ctk(self._indice, TAMANO_AVATAR_TARJETA)
        )
        self._etiqueta_nombre.configure(text=self._nombre_completo(admin))
        if self.obtener_pin():
            self._campo_pin.delete(0, "end")
            self._campo_pin._activate_placeholder()

    # ------------------------------------------------------------------ dibujo
    def _redibujar_contenido(self, ancho: int, alto: int) -> None:
        self._panel_tarjeta.actualizar(ancho / 2, alto / 2)
        margen = round(MARGEN_SELECTOR * self._get_widget_scaling())
        self._panel_selector.actualizar(margen, alto - margen)
